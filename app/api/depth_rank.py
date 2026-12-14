"""Solo Depth standings. One best per player and theme, no client-supplied scores."""
from __future__ import annotations

import json
from functools import lru_cache
from typing import Literal

from fastapi import APIRouter, Depends
from pydantic import BaseModel, ConfigDict, Field, model_validator
from sqlalchemy import CheckConstraint, ForeignKey, Index, String, func, select
from sqlalchemy.orm import Mapped, Session, mapped_column

from app.api import depth
from app.api._helpers import require_open_section
from app.auth import current_user
from app.db import Base, begin_game_write, get_db
from app.models import User

router = APIRouter(prefix="/api/depth", tags=["depth"], dependencies=[Depends(require_open_section("arcade"))])
Mode = Literal["ocean", "atlas", "orbit", "lab", "cipher", "archive"]
STREAK_MODES = {"orbit", "lab", "archive"}
STREAK_RANKS = (50, 65, 78, 89, 100)


class DepthBest(Base):
    """Registered before the normal application startup calls Base.metadata.create_all."""

    __tablename__ = "depth_bests"
    __table_args__ = (
        CheckConstraint("score BETWEEN 0 AND 35000", name="ck_depth_best_score"),
        Index("ix_depth_bests_mode_score", "mode", "score"),
    )

    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), primary_key=True)
    mode: Mapped[str] = mapped_column(String(12), primary_key=True)
    score: Mapped[int] = mapped_column(nullable=False)


@lru_cache(maxsize=1)
def modes():
    data = json.loads(depth.DATA.with_name("modes.json").read_text(encoding="utf-8"))
    return {mode: frozenset(stations) for mode, stations in data.items()}


class Round(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)
    station: str = Field(pattern=r"^[a-z_]{1,36}$")
    word: str = Field(max_length=64)


class Match(BaseModel):
    model_config = ConfigDict(extra="forbid")
    mode: Mode
    rounds: list[Round] = Field(max_length=5)

    @model_validator(mode="after")
    def check_questions(self):
        if self.rounds:
            ids = {turn.station for turn in self.rounds}
            if len(ids) != 5 or not ids.issubset(modes()[self.mode]) or not ids.issubset(depth.questions()):
                raise ValueError("Нужно пять разных вопросов выбранной темы")
        return self


def rarity(turn: Round) -> int:
    if not turn.word:
        return 0
    for name, value, *_ in depth.questions()[turn.station]["answers"]:
        if name == turn.word:
            return value
    # Only open questions can earn credit for entries outside the catalogue.
    # Reuse an existing positive adjudication. Ranking never runs the model.
    if turn.station in depth.OPEN:
        key = depth.norm(turn.word)
        result = depth._cache.get((turn.station, key))
        if result and result["decision"] == "yes" and depth.norm(result["name"]) == key:
            return result["rank"]
    return 0


def reward(rank: int) -> int:
    # Godot roundi, for a positive value, before converting metres to points.
    step = min(80, max(0, rank - 20))
    return (12 + (688 * step**3 + 80**3 // 2) // 80**3) * 10


def score_match(match: Match) -> int:
    score = streak = 0
    for turn in match.rounds:
        rank = rarity(turn)
        if not rank:
            streak = 0
            continue
        if match.mode in STREAK_MODES:
            rank = STREAK_RANKS[streak]
            streak += 1
        score += reward(rank)
    return score


def save_best(db: Session, uid: int, mode: Mode, score: int):
    begin_game_write(db)
    if db.get_bind().dialect.name != "sqlite":
        # Lock an existing row even when this is the player's first submission.
        db.execute(select(User.id).where(User.id == uid).with_for_update())
    record = db.get(DepthBest, (uid, mode))
    if record is None:
        db.add(DepthBest(user_id=uid, mode=mode, score=score))
    elif score > record.score:
        record.score = score
    db.commit()


def summary(score: int | None, count: int, higher: int):
    rank = 0 if score is None else 1 + higher
    top = (100 * rank + count - 1) // count if count > 1 else 0
    return {"rank": rank, "count": count, "top": top, "score": score or 0}


def standings(db: Session, scores, uid: int, submitted: int | None = None):
    """Compare this run against everyone else's best. The board always shows records."""
    players = scores.subquery()
    player, points = players.c.user_id, players.c.score
    score = submitted if submitted is not None else db.scalar(select(points).where(player == uid))
    count, higher = db.execute(
        select(func.count(), func.count().filter(player != uid, points > (score or 0))).select_from(players)
    ).one()
    leaders = db.execute(
        select(User.first_name, points, player, func.rank().over(order_by=points.desc()))
        .select_from(players)
        .join(User, User.id == player)
        .order_by(points.desc(), player)
        .limit(5)
    )
    board = [
        {"name": " ".join((name or "").split())[:48] or "Игрок", "score": best, "rank": rank, "mine": pid == uid}
        for name, best, pid, rank in leaders
    ]
    return summary(score, count, higher), board


@router.post("/rank")
def ranking(body: Match, user: User = Depends(current_user), db: Session = Depends(get_db)):
    uid = user.id
    submitted = None
    if body.rounds:
        submitted = score_match(body)
        save_best(db, uid, body.mode, submitted)

    theme = select(DepthBest.user_id, DepthBest.score).where(DepthBest.mode == body.mode)
    totals = select(DepthBest.user_id, func.sum(DepthBest.score).label("score")).group_by(DepthBest.user_id)
    match, board = standings(db, theme, uid, submitted)
    game, overall = standings(db, totals, uid)
    return {"match": match, "game": game, "board": board, "overall": overall}
