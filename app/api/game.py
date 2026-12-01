from __future__ import annotations

import asyncio
from html import escape
import json
import math
from datetime import datetime, timedelta, timezone
from threading import Lock

from fastapi import APIRouter, Depends, HTTPException
from starlette.responses import StreamingResponse
from sqlalchemy.orm import Session

from app import games_checkers as checkers
from app import models, schemas
from app.access import is_section_closed
from app.api import arena, thin_ice, polar_express
from app.auth import current_user
from app.config import get_settings
from app.db import begin_game_write, get_db

router = APIRouter(prefix="/api/game", tags=["game"])

MSK = timezone(timedelta(hours=3))
ONLINE_WINDOW = timedelta(minutes=2)

ROOM_GAMES = {
    "arena": (arena.hub, "teams"),
    "ice": (thin_ice.hub, thin_ice.MODE),
    "train": (polar_express.hub, polar_express.MODE),
}
GAME_NAMES = {
    "tictactoe": "Крестики-нолики", "checkers": "Шашки", "pingpong": "Пинг-понг",
    "arena": "Фрост-пост", "ice": "Хрустопад", "train": "Полярный экспресс",
}
INVITE_COOLDOWN = timedelta(minutes=1)
INVITE_LIFETIME = timedelta(minutes=10)
PONG_WIN_SCORE = 5
SUPPORTED_GAMES = frozenset(GAME_NAMES)


def _finite_number(value, *, low: float, high: float, field: str) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise HTTPException(400, f"Некорректное поле {field}")
    result = float(value)
    if not math.isfinite(result) or result < low or result > high:
        raise HTTPException(400, f"Некорректное поле {field}")
    return result


def _is_online(u: models.User) -> bool:
    return u.last_seen is not None and (models.now_utc() - u.last_seen) <= ONLINE_WINDOW


def _to_msk(dt: datetime) -> str:
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(MSK).strftime("%H:%M")


def _new_session_state(game: str) -> tuple[str, str | None]:
    """Возвращает (board, state_json) для начального состояния игры."""
    if game == "checkers":
        return checkers.initial_board(), None
    if game == "pingpong":
        st = {"ball": {"x": 0.5, "y": 0.5, "vx": 0.012, "vy": 0.009}, "px": 0.5, "po": 0.5, "sx": 0, "so": 0}
        return "", json.dumps(st)
    return "_________", None  # tictactoe


def _session_view(session: models.GameSession, user: models.User, db: Session) -> dict:
    my_symbol = "X" if session.player_x_id == user.id else "O" if session.player_o_id == user.id else None
    opponent_id = session.player_o_id if my_symbol == "X" else session.player_x_id
    opponent = db.query(models.User).filter(models.User.id == opponent_id).first()
    view = {
        "id": session.id,
        "game": session.game,
        "board": session.board,
        "current_turn": session.current_turn,
        "status": session.status,
        "my_symbol": my_symbol,
        "winner_id": session.winner_id,
        "player_x_id": session.player_x_id,
        "player_o_id": session.player_o_id,
        "opponent_name": opponent.first_name if opponent else "Игрок",
        "opponent_id": opponent_id,
        "state": json.loads(session.state) if session.state else None,
    }
    if session.game == "checkers" and session.status == "playing":
        side = "x" if session.current_turn == "X" else "o"
        # ключи делаем строками — так корректно сериализуется в JSON-объект
        view["legal"] = {str(k): v for k, v in checkers.legal_moves(session.board, side).items()}
    return view


# ----------------------------- Приглашения -----------------------------

subscribers: dict[int, set[tuple[asyncio.AbstractEventLoop, asyncio.Event]]] = {}
subscriber_lock = Lock()


def _publish(user_id: int) -> bool:
    with subscriber_lock:
        listeners = tuple(subscribers.get(user_id, ()))
    notified = False
    for loop, event in listeners:
        try:
            loop.call_soon_threadsafe(event.set)
        except RuntimeError:
            continue
        notified = True
    return notified


@router.get("/events")
async def invite_events(user: models.User = Depends(current_user), db: Session = Depends(get_db)):
    # Do not keep a request database transaction open for the life of a stream.
    user_id = user.id
    db.close()
    signal = asyncio.Event()
    observer = (asyncio.get_running_loop(), signal)

    async def stream():
        with subscriber_lock:
            subscribers.setdefault(user_id, set()).add(observer)
        try:
            yield "data: refresh\n\n"
            while True:
                try:
                    await asyncio.wait_for(signal.wait(), timeout=18)
                except asyncio.TimeoutError:
                    yield ": heartbeat\n\n"
                else:
                    signal.clear()
                    yield "data: refresh\n\n"
        finally:
            with subscriber_lock:
                listeners = subscribers[user_id]
                listeners.discard(observer)
                if not listeners:
                    del subscribers[user_id]

    return StreamingResponse(
        stream(), media_type="text/event-stream",
        headers={"Cache-Control": "private, no-store", "X-Accel-Buffering": "no"},
    )


def _send_invite(game: str, user: models.User, recipient: models.User, db: Session):
    if game in ROOM_GAMES and any(is_section_closed(player, "arcade") for player in (user, recipient)):
        raise HTTPException(403, "Игры временно недоступны для одного из участников")
    if db.get_bind().dialect.name != "sqlite":
        db.query(models.User.id).filter_by(id=user.id).with_for_update().one()
    pair = db.query(models.GameInvite).filter(
        models.GameInvite.from_user_id == user.id, models.GameInvite.to_user_id == recipient.id,
    )
    now = models.now_utc()
    recent = pair.filter(models.GameInvite.created_at > now - INVITE_COOLDOWN).order_by(
        models.GameInvite.created_at.desc()
    ).first()
    if recent:
        seconds = max(1, math.ceil((recent.created_at + INVITE_COOLDOWN - now).total_seconds()))
        raise HTTPException(429, f"Этому игроку можно отправить приглашение через {seconds} сек.",
                            headers={"Retry-After": str(seconds)})
    pair.filter(models.GameInvite.status == "pending").update({"status": "cancelled"}, synchronize_session=False)
    invite = models.GameInvite(from_user_id=user.id, to_user_id=recipient.id, game=game,
                               status="pending", created_at=now)
    db.add(invite)
    db.flush()
    invite_id = invite.id
    name = escape(user.first_name or "Игрок")
    telegram_id = recipient.telegram_id
    recipient_id = recipient.id
    db.commit()

    delivered = "app"
    if not _publish(recipient_id):
        from app.notify import notify_user_bg
        notify_user_bg(
            telegram_id,
            f"<b>{name}</b> приглашает в «<b>{GAME_NAMES[game]}</b>».\nОткройте Ковчег, чтобы принять приглашение.",
            web_app_url=get_settings().public_url,
        )
        delivered = "telegram"
    return {"id": invite_id, "status": "pending", "delivered": delivered}


@router.post("/invite")
def send_invite(
    payload: schemas.GameInviteRequest,
    user: models.User = Depends(current_user),
    db: Session = Depends(get_db),
):
    begin_game_write(db)
    if payload.game not in SUPPORTED_GAMES:
        raise HTTPException(400, "Неизвестная игра")
    if payload.to_user_id == user.id:
        raise HTTPException(400, "Нельзя пригласить самого себя")
    recipient = db.get(models.User, payload.to_user_id)
    if recipient is None:
        raise HTTPException(404, "Игрок не найден")
    return _send_invite(payload.game, user, recipient, db)


@router.get("/state")
def game_state(
    user: models.User = Depends(current_user),
    db: Session = Depends(get_db),
):
    """Лёгкий эндпоинт для глобального поллера: входящие приглашения + активные сессии."""
    invites = (
        db.query(models.GameInvite)
        .filter(models.GameInvite.to_user_id == user.id, models.GameInvite.status == "pending",
                models.GameInvite.created_at >= models.now_utc() - INVITE_LIFETIME)
        .order_by(models.GameInvite.created_at.desc())
        .all()
    )
    sessions = (
        db.query(models.GameSession)
        .filter(
            (models.GameSession.player_x_id == user.id) | (models.GameSession.player_o_id == user.id),
            (models.GameSession.status == "playing") | (
                (models.GameSession.status == "room")
                & (models.GameSession.created_at >= models.now_utc() - INVITE_LIFETIME)
            ),
        )
        .order_by(models.GameSession.id.desc())
        .all()
    )
    active_sessions = []
    for session in sessions:
        room = None
        if session.status == "room":
            room = json.loads(session.state)["room"]
            hub, _ = ROOM_GAMES[session.game]
            current = hub.room_for(user.id)
            if current is None or current.code != room:
                continue
        active_sessions.append({"id": session.id, "game": session.game,
                                "status": session.status, "room": room})
    return {
        "incoming_invites": [
            {
                "id": i.id,
                "game": i.game,
                "game_name": GAME_NAMES.get(i.game, i.game),
                "from_user_id": i.from_user_id,
                "from_user_name": i.from_user.first_name if i.from_user else "Игрок",
            }
            for i in invites
        ],
        "sessions": active_sessions,
    }


@router.post("/accept")
async def accept_invite(
    payload: schemas.GameInviteAction,
    user: models.User = Depends(current_user),
    db: Session = Depends(get_db),
):
    begin_game_write(db)
    invite = db.query(models.GameInvite).filter(
        models.GameInvite.id == payload.invite_id,
        models.GameInvite.to_user_id == user.id,
        models.GameInvite.created_at >= models.now_utc() - INVITE_LIFETIME,
    ).with_for_update().first()
    if invite is None or invite.status not in {"pending", "accepted"}:
        raise HTTPException(404, "Приглашение не найдено или уже истекло")
    existing = db.query(models.GameSession).filter_by(invite_id=invite.id).first()
    if existing is not None:
        room = json.loads(existing.state)["room"] if existing.status == "room" else None
        return {"status": "accepted", "game": existing.game, "session_id": existing.id, "room": room}

    inviter = invite.from_user
    if inviter is None:
        raise HTTPException(404, "Игрок не найден")
    hub = None
    room = None
    created_room = False
    joined_room = False
    game = invite.game
    inviter_id, recipient_id = inviter.id, user.id
    inviter_tg = inviter.telegram_id
    recipient_name = escape(user.first_name or "Игрок")
    try:
        if game in ROOM_GAMES:
            if any(is_section_closed(player, "arcade") for player in (user, inviter)):
                raise HTTPException(403, "Игры временно недоступны для одного из участников")
            hub, mode = ROOM_GAMES[game]
            current = hub.room_for(inviter_id)
            recipient_room = hub.room_for(recipient_id)
            if recipient_room is not None and recipient_room is not current:
                raise HTTPException(409, "Сначала выйдите из текущей комнаты этой игры")
            if current is not None and current.owner != inviter_id:
                raise HTTPException(409, "Отправитель уже в другой комнате")
            hub.ensure_running()
            if current is None:
                current = hub.create(inviter_id, inviter.first_name, mode, False)
                created_room = True
            room = current.code
            hub.join(recipient_id, user.first_name, room)
            joined_room = recipient_room is None
            board, state, status = "", json.dumps({"room": room}), "room"
        else:
            board, state = _new_session_state(game)
            status = "playing"
        invite.status = "accepted"
        session = models.GameSession(
            invite_id=invite.id, game=game, player_x_id=inviter_id, player_o_id=recipient_id,
            board=board, current_turn="X", status=status, state=state,
        )
        db.add(session)
        db.flush()
        session_id = session.id
        db.commit()
    except Exception:
        if hub is not None:
            if joined_room:
                hub.leave(recipient_id)
            if created_room:
                hub.leave(inviter_id)
        raise

    _publish(recipient_id)
    if not _publish(inviter_id):
        from app.notify import notify_user_bg
        notify_user_bg(
            inviter_tg,
            f"<b>{recipient_name}</b> принял приглашение в «<b>{GAME_NAMES[game]}</b>».",
            web_app_url=get_settings().public_url,
        )
    return {"status": "accepted", "game": game, "session_id": session_id, "room": room}


@router.post("/decline")
def decline_invite(
    payload: schemas.GameInviteAction,
    user: models.User = Depends(current_user),
    db: Session = Depends(get_db),
):
    begin_game_write(db)
    invite = db.query(models.GameInvite).filter(
        models.GameInvite.id == payload.invite_id,
        models.GameInvite.to_user_id == user.id,
        models.GameInvite.status == "pending",
    ).first()
    if not invite:
        raise HTTPException(404, "Приглашение не найдено")
    invite.status = "declined"
    db.commit()
    return {"status": "declined"}


@router.get("/my-invites")
def get_my_invites(
    user: models.User = Depends(current_user),
    db: Session = Depends(get_db),
):
    invites = db.query(models.GameInvite).filter(
        (models.GameInvite.to_user_id == user.id) | (models.GameInvite.from_user_id == user.id)
    ).order_by(models.GameInvite.created_at.desc()).limit(20).all()
    return {"invites": [
        {
            "id": i.id,
            "game": i.game,
            "game_name": GAME_NAMES.get(i.game, i.game),
            "from_user_id": i.from_user_id,
            "from_user_name": i.from_user.first_name if i.from_user else "Игрок",
            "to_user_id": i.to_user_id,
            "to_user_name": i.to_user.first_name if i.to_user else "Игрок",
            "status": i.status,
            "created_at_msk": _to_msk(i.created_at),
        }
        for i in invites
    ]}


# ----------------------------- Сессии -----------------------------

def _get_session_for(session_id: int, user: models.User, db: Session) -> models.GameSession:
    session = db.query(models.GameSession).filter(models.GameSession.id == session_id).first()
    if not session:
        raise HTTPException(404, "Сессия не найдена")
    if user.id not in (session.player_x_id, session.player_o_id):
        raise HTTPException(403, "Вы не участник этой игры")
    return session


@router.get("/session/{session_id}")
def get_game_session(
    session_id: int,
    user: models.User = Depends(current_user),
    db: Session = Depends(get_db),
):
    return _session_view(_get_session_for(session_id, user, db), user, db)


@router.get("/session/{session_id}/poll")
def poll_session(
    session_id: int,
    user: models.User = Depends(current_user),
    db: Session = Depends(get_db),
):
    return _session_view(_get_session_for(session_id, user, db), user, db)


@router.post("/session/{session_id}/move")
def make_move(
    session_id: int,
    payload: dict,
    user: models.User = Depends(current_user),
    db: Session = Depends(get_db),
):
    """Ход в крестики-нолики."""
    begin_game_write(db)
    session = _get_session_for(session_id, user, db)
    if session.game != "tictactoe":
        raise HTTPException(400, "Не та игра")
    if session.status != "playing":
        raise HTTPException(400, "Игра завершена")
    my_symbol = "X" if session.player_x_id == user.id else "O"
    if session.current_turn != my_symbol:
        raise HTTPException(400, "Не ваш ход")

    pos = payload.get("position")
    if isinstance(pos, bool) or not isinstance(pos, int) or pos < 0 or pos > 8:
        raise HTTPException(400, "Неверная позиция")
    board = list(session.board)
    if board[pos] != "_":
        raise HTTPException(400, "Клетка занята")
    board[pos] = my_symbol
    session.board = "".join(board)

    wins = [(0, 1, 2), (3, 4, 5), (6, 7, 8), (0, 3, 6), (1, 4, 7), (2, 5, 8), (0, 4, 8), (2, 4, 6)]
    for a, b, c in wins:
        if board[a] == board[b] == board[c] and board[a] != "_":
            session.status = "x_won" if board[a] == "X" else "o_won"
            session.winner_id = session.player_x_id if board[a] == "X" else session.player_o_id
            break
    else:
        if "_" not in board:
            session.status = "draw"
        else:
            session.current_turn = "O" if my_symbol == "X" else "X"
    session.updated_at = models.now_utc()
    db.commit()
    return _session_view(session, user, db)


@router.post("/session/{session_id}/checkers-move")
def checkers_move(
    session_id: int,
    payload: dict,
    user: models.User = Depends(current_user),
    db: Session = Depends(get_db),
):
    """Ход в шашки: {from, to}. При продолжении боя ход остаётся за тем же игроком."""
    begin_game_write(db)
    session = _get_session_for(session_id, user, db)
    if session.game != "checkers":
        raise HTTPException(400, "Не та игра")
    if session.status != "playing":
        raise HTTPException(400, "Игра завершена")
    my_symbol = "X" if session.player_x_id == user.id else "O"
    if session.current_turn != my_symbol:
        raise HTTPException(400, "Не ваш ход")

    frm, to = payload.get("from"), payload.get("to")
    if not all(isinstance(v, int) for v in (frm, to)):
        raise HTTPException(400, "Неверный ход")
    side = "x" if my_symbol == "X" else "o"
    try:
        res = checkers.apply_move(session.board, side, frm, to)
    except ValueError as exc:
        raise HTTPException(400, str(exc)) from exc

    session.board = res["board"]
    if res["status"] != "playing":
        session.status = res["status"]
        session.winner_id = session.player_x_id if res["status"] == "x_won" else session.player_o_id
    elif not res["more"]:
        session.current_turn = "O" if my_symbol == "X" else "X"
    session.updated_at = models.now_utc()
    db.commit()
    out = _session_view(session, user, db)
    out["more"] = res["more"]
    return out


@router.post("/session/{session_id}/pong")
def pong_sync(
    session_id: int,
    payload: dict,
    user: models.User = Depends(current_user),
    db: Session = Depends(get_db),
):
    """Синхронизация пинг-понга. Хост (X) шлёт полное состояние, гость (O) — свою ракетку."""
    begin_game_write(db)
    session = _get_session_for(session_id, user, db)
    if session.game != "pingpong":
        raise HTTPException(400, "Не та игра")
    if session.status != "playing":
        raise HTTPException(400, "Игра завершена")
    st = json.loads(session.state) if session.state else {}
    is_host = session.player_x_id == user.id

    if is_host:
        ball = payload.get("ball")
        if isinstance(ball, dict):
            st["ball"] = {
                "x": _finite_number(ball.get("x"), low=0, high=1, field="ball.x"),
                "y": _finite_number(ball.get("y"), low=0, high=1, field="ball.y"),
                "vx": _finite_number(ball.get("vx"), low=-0.05, high=0.05, field="ball.vx"),
                "vy": _finite_number(ball.get("vy"), low=-0.05, high=0.05, field="ball.vy"),
            }
        if "px" in payload:
            st["px"] = _finite_number(payload["px"], low=0.08, high=0.92, field="px")
        old_sx, old_so = int(st.get("sx", 0)), int(st.get("so", 0))
        new_sx = payload.get("sx", old_sx)
        new_so = payload.get("so", old_so)
        if isinstance(new_sx, bool) or not isinstance(new_sx, int):
            raise HTTPException(400, "Некорректный счёт")
        if isinstance(new_so, bool) or not isinstance(new_so, int):
            raise HTTPException(400, "Некорректный счёт")
        if not (old_sx <= new_sx <= min(PONG_WIN_SCORE, old_sx + 1)):
            raise HTTPException(400, "Невозможное изменение счёта")
        if not (old_so <= new_so <= min(PONG_WIN_SCORE, old_so + 1)):
            raise HTTPException(400, "Невозможное изменение счёта")
        if (new_sx > old_sx) and (new_so > old_so):
            raise HTTPException(400, "Оба игрока не могут получить очко одновременно")
        score_changed = new_sx > old_sx or new_so > old_so
        last_score_at = st.get("last_score_at")
        if score_changed and last_score_at:
            try:
                previous_score_time = datetime.fromisoformat(last_score_at)
            except (TypeError, ValueError) as exc:
                raise HTTPException(409, "Состояние матча повреждено") from exc
            if (models.now_utc() - previous_score_time).total_seconds() < 0.35:
                raise HTTPException(429, "Счёт изменяется слишком быстро")
        if score_changed:
            st["last_score_at"] = models.now_utc().isoformat()
        st["sx"], st["so"] = new_sx, new_so
    else:
        if "po" in payload:
            st["po"] = _finite_number(payload["po"], low=0.08, high=0.92, field="po")

    # Победа по очкам (авторитет — хост, он шлёт счёт).
    if session.status == "playing":
        if st.get("sx", 0) >= PONG_WIN_SCORE:
            session.status = "x_won"
            session.winner_id = session.player_x_id
        elif st.get("so", 0) >= PONG_WIN_SCORE:
            session.status = "o_won"
            session.winner_id = session.player_o_id

    session.state = json.dumps(st)
    session.updated_at = models.now_utc()
    db.commit()
    return _session_view(session, user, db)


@router.post("/session/{session_id}/rematch")
def rematch(
    session_id: int,
    user: models.User = Depends(current_user),
    db: Session = Depends(get_db),
):
    """Реванш: создаём новое pending-приглашение тому же сопернику в ту же игру.
    Соперник увидит приглашение через глобальный поллер; при accept создастся новая сессия."""
    begin_game_write(db)
    session = _get_session_for(session_id, user, db)
    opponent_id = session.player_o_id if session.player_x_id == user.id else session.player_x_id
    opponent = db.query(models.User).filter(models.User.id == opponent_id).first()
    if not opponent:
        raise HTTPException(404, "Соперник не найден")

    if session.game in ROOM_GAMES:
        raise HTTPException(409, "Начните следующий раунд в комнате игры")
    return _send_invite(session.game, user, opponent, db)


@router.get("/my-sessions")
def get_my_sessions(
    user: models.User = Depends(current_user),
    db: Session = Depends(get_db),
):
    sessions = db.query(models.GameSession).filter(
        (models.GameSession.player_x_id == user.id) | (models.GameSession.player_o_id == user.id),
        models.GameSession.status == "playing",
    ).all()
    return {"sessions": [{"id": s.id, "game": s.game, "status": s.status} for s in sessions]}


# Совместимость: старый клиент мог создавать сессию вручную после accept.
@router.post("/session/create")
def create_game_session(
    payload: dict,
    user: models.User = Depends(current_user),
    db: Session = Depends(get_db),
):
    begin_game_write(db)
    invite_id = payload.get("invite_id")
    if isinstance(invite_id, bool) or not isinstance(invite_id, int) or invite_id <= 0:
        raise HTTPException(400, "invite_id обязателен")
    invite = db.query(models.GameInvite).filter(models.GameInvite.id == invite_id).first()
    if not invite:
        raise HTTPException(404, "Приглашение не найдено")
    if user.id not in (invite.from_user_id, invite.to_user_id):
        raise HTTPException(403, "Вы не участник этого приглашения")
    if invite.status != "accepted":
        raise HTTPException(400, "Приглашение ещё не принято")
    existing = db.query(models.GameSession).filter(models.GameSession.invite_id == invite_id).first()
    if existing:
        return {"session_id": existing.id, "game": existing.game}
    if invite.game in ROOM_GAMES:
        raise HTTPException(409, "Комната создаётся при принятии приглашения")
    board, state = _new_session_state(invite.game)
    session = models.GameSession(
        invite_id=invite_id, game=invite.game, player_x_id=invite.from_user_id,
        player_o_id=invite.to_user_id, board=board, current_turn="X", status="playing", state=state,
    )
    db.add(session)
    db.commit()
    db.refresh(session)
    return {"session_id": session.id, "game": session.game}


@router.get("/online")
def get_online_players(
    user: models.User = Depends(current_user),
    db: Session = Depends(get_db),
):
    cutoff = models.now_utc() - ONLINE_WINDOW
    players = (
        db.query(models.User)
        .filter(models.User.id != user.id, models.User.last_seen.isnot(None), models.User.last_seen >= cutoff)
        .all()
    )
    return {"online": [{"id": p.id, "first_name": p.first_name} for p in players]}
