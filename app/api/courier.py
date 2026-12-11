"""Snow Courier: seeded routes, authoritative replay, daily records and reward."""
from datetime import timedelta, timezone
import hashlib
import json
import secrets
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field, StrictInt
from sqlalchemy import func
from sqlalchemy.orm import Session

from app import models, courier_runner as runner, winter_arcade as winter
from app.auth import current_user, require_admin
from app.db import begin_game_write, get_db
from app.api._helpers import ensure_wallet, require_open_section
from app.courier_engine import ENGINE_VERSION, TICKS, STEP_MS, replay
from app.courier_engine_v1 import replay as replay_v1
REPLAY_ENGINES = {1: replay_v1, ENGINE_VERSION: replay}

router = APIRouter(prefix="/api/arcade/courier", tags=["courier"],
                   dependencies=[Depends(require_admin), Depends(require_open_section("arcade"))])
GAME = "snow_courier"


daily_day = winter.today
_claimed = winter.claimed


def _board(db, user_id, day, version=ENGINE_VERSION):
    best = db.query(models.CourierRun.user_id.label("uid"),
                    func.max(models.CourierRun.score).label("score")).filter(
        models.CourierRun.day == day, models.CourierRun.status == "finished",
        models.CourierRun.engine_version == version
    ).group_by(models.CourierRun.user_id).subquery()
    rows = db.query(best.c.uid, best.c.score, models.User.first_name).join(
        models.User, models.User.id == best.c.uid
    ).order_by(best.c.score.desc(), best.c.uid).limit(10).all()
    mine = db.query(best.c.score).filter(best.c.uid == user_id).scalar()
    rank = None
    if mine is not None:
        rank = db.query(func.count()).select_from(best).filter(
            (best.c.score > mine) | ((best.c.score == mine) & (best.c.uid < user_id))
        ).scalar()+1
    return {"leaders": [dict(place=i+1, name=(name or "Курьер")[:40], score=score, is_me=uid==user_id)
                        for i, (uid, score, name) in enumerate(rows)],
            "best": mine or 0, "rank": rank}


@router.get("/status")
def status(user: models.User=Depends(current_user), db: Session=Depends(get_db)):
    day = daily_day()
    daily = winter.status(db, user.id, day)["games"][GAME]
    return dict(day=day, engine_version=runner.ENGINE_VERSION, player_id=user.id,
                daily_reward=daily["coins"], reward_claimed=daily["claimed"],
                active_seconds=daily["active_seconds"], snowflakes=daily["snowflakes"],
                **_board(db,user.id,day,runner.ENGINE_VERSION))


def _runner_payload(run, daily, **extra):
    stored = json.loads(run.result_json)
    return dict(token=run.token, seed=run.seed, engine_version=runner.ENGINE_VERSION,
                state=stored["state"], snowflakes=daily["snowflakes"],
                active_seconds=daily["active_seconds"], reward_claimed=daily["claimed"], **extra)


@router.post("/start")
def start(reset: bool=False, user: models.User=Depends(current_user), db: Session=Depends(get_db)):
    begin_game_write(db)
    now = models.now_utc()
    latest = db.query(models.CourierRun).filter_by(user_id=user.id).order_by(models.CourierRun.id.desc()).first()
    day = daily_day()
    daily = winter.status(db, user.id, day)["games"][GAME]
    if latest and latest.status == "started" and latest.engine_version == runner.ENGINE_VERSION and latest.expires_at > now:
        if not reset:
            return _runner_payload(latest, daily)
    db.query(models.CourierRun).filter_by(user_id=user.id,status="started").update(
        {"status":"abandoned"},synchronize_session=False)
    state = runner.initial()
    run = models.CourierRun(token=secrets.token_urlsafe(32),user_id=user.id,day=day,
        seed=secrets.randbits(31),engine_version=runner.ENGINE_VERSION,status="started",
        started_at=now,expires_at=now+timedelta(minutes=90),
        result_json=json.dumps(dict(state=state, saved=now.replace(tzinfo=timezone.utc).timestamp(), credit=1)))
    db.add(run)
    db.commit()
    return _runner_payload(run, daily)


class ProgressBody(BaseModel):
    token: str=Field(min_length=32,max_length=64,pattern=r"^[A-Za-z0-9_-]+$")
    from_tick: int=Field(ge=0)
    controls: list[Annotated[StrictInt,Field(ge=0,le=6)]]=Field(min_length=1,max_length=240)


@router.post("/progress")
def progress(body: ProgressBody, user: models.User=Depends(current_user), db: Session=Depends(get_db)):
    if any(control == 3 for control in body.controls):
        raise HTTPException(422, "Неизвестная полоса")
    begin_game_write(db)
    run = db.query(models.CourierRun).filter_by(token=body.token,user_id=user.id,
                                                engine_version=runner.ENGINE_VERSION).one_or_none()
    now = models.now_utc()
    if not run or run.status not in ("started","finished") or run.expires_at < now:
        raise HTTPException(409, "Заезд больше недоступен")
    stored = json.loads(run.result_json)
    state = stored["state"]
    day = daily_day()
    if run.status == "finished" or body.from_tick+len(body.controls) <= state["tick"]:
        return _runner_payload(run, winter.status(db, user.id, day)["games"][GAME], added=0, coins=0)
    if body.from_tick != state["tick"]:
        raise HTTPException(409, "Трасса рассинхронизировалась")
    credit = min(12.1, stored["credit"]+max(0,now.replace(tzinfo=timezone.utc).timestamp()-stored["saved"]))
    duration = len(body.controls) * .05
    if duration > credit:
        raise HTTPException(425, "Заезд ещё синхронизируется")
    row = winter.counter(db, user.id, GAME, day)
    count = 0
    for control in body.controls:
        events = runner.step(state, run.seed, control)
        if state["activity"]:
            row.active_ticks = min(winter.ACTIVE_TARGET, row.active_ticks+1)
            state["activity"] -= 1
        count += events.count("flake")
        if not state["lives"]:
            break
    added = winter.add_snow(db, row, count)
    coins = winter.award(db, user.id, GAME, day) if row.active_ticks >= winter.ACTIVE_TARGET else 0
    daily = dict(snowflakes=row.snowflakes, active_seconds=row.active_ticks//20,
                 claimed=bool(coins) or winter.claimed(db,user.id,GAME,day))
    run.result_json = json.dumps(dict(state=state,saved=now.replace(tzinfo=timezone.utc).timestamp(),credit=credit-duration))
    run.score,run.delivered = state["distance"]//100,state["gifts"]
    run.expires_at = now+timedelta(minutes=90)
    if not state["lives"]:
        run.status,run.finished_at,run.day = "finished",now,day
    db.commit()
    return _runner_payload(run, daily, added=added, coins=coins)


Control = Annotated[StrictInt,Field(ge=0,le=4048)]


class FinishBody(BaseModel):
    token: str=Field(min_length=32,max_length=64,pattern=r"^[A-Za-z0-9_-]+$")
    controls: list[Control]=Field(min_length=TICKS,max_length=TICKS)


@router.post("/finish")
def finish(body: FinishBody, user: models.User=Depends(current_user), db: Session=Depends(get_db)):
    if any((c & 2047)>2000 for c in body.controls):
        raise HTTPException(422,"Некорректная запись управления")
    digest = hashlib.sha256(json.dumps(body.controls,separators=(",",":")).encode()).hexdigest()
    begin_game_write(db)
    run = db.query(models.CourierRun).filter_by(token=body.token,user_id=user.id).one_or_none()
    if run is None:
        raise HTTPException(404,"Заезд не найден")
    if run.status == "finished":
        if run.input_hash != digest:
            raise HTTPException(409,"Этот заезд уже завершён с другим результатом")
        return dict(json.loads(run.result_json),engine_version=run.engine_version,replayed=True,balance=ensure_wallet(db,user).balance)
    now = models.now_utc()
    if run.status != "started" or run.expires_at < now:
        raise HTTPException(409,"Заезд истёк. Начните новый маршрут")
    if run.engine_version not in REPLAY_ENGINES:
        raise HTTPException(409,"Игра обновилась. Начните новый маршрут")
    if (now-run.started_at).total_seconds() < TICKS*STEP_MS/1000-.5:
        raise HTTPException(400,"Заезд ещё не мог завершиться")
    computed = REPLAY_ENGINES[run.engine_version](run.seed,body.controls)
    if computed["duration_ms"] != TICKS*STEP_MS:
        raise HTTPException(422,"Неполная запись заезда")
    run.status="finished";run.finished_at=now;run.score=computed["score"]
    run.delivered=computed["delivered"];run.deliveries=computed["deliveries"];run.input_hash=digest
    response=dict(**computed,day=run.day,engine_version=run.engine_version,eligible=False,reward=0,
                  reward_claimed=_claimed(db,user.id,GAME,run.day),
                  balance=ensure_wallet(db,user).balance)
    db.flush()
    response.update(_board(db,user.id,run.day,run.engine_version))
    run.result_json=json.dumps(response,ensure_ascii=False)
    db.commit()
    return dict(response,replayed=False)
