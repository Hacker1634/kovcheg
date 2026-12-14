"""Standings for the six Depth themes, using an isolated in-memory SQLite database."""
from __future__ import annotations

from collections import OrderedDict

import pytest
from fastapi import Depends, FastAPI, Request
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

from app.api import depth, depth_rank
from app.auth import current_user
from app.db import Base, get_db
from app.models import User

OCEAN = ["whale_song", "water_world", "reef", "crew", "cephalopod"]
ENDPOINT = "/api/depth/rank"


@pytest.fixture
def client(monkeypatch):
    engine = create_engine("sqlite://", poolclass=StaticPool, connect_args={"check_same_thread": False})
    Base.metadata.create_all(engine)
    sessions = sessionmaker(bind=engine, expire_on_commit=False)
    with sessions.begin() as db:
        db.add_all(User(id=i, telegram_id=1000 + i, first_name=f"Игрок {i}") for i in range(1, 8))

    def test_db():
        with sessions() as db:
            yield db

    def player(request: Request, db: Session = Depends(get_db)):
        return db.get(User, int(request.headers["X-Test-Player"]))

    def offline(*args, **kwargs):
        pytest.fail("Scoring must not run a model")

    monkeypatch.setattr(depth, "infer", offline)
    monkeypatch.setattr(depth, "_cache", OrderedDict())
    app = FastAPI()
    app.include_router(depth_rank.router)
    app.dependency_overrides[get_db] = test_db
    app.dependency_overrides[current_user] = player
    try:
        with TestClient(app) as test_client:
            yield test_client
    finally:
        engine.dispose()


def turns(mode="ocean", correct=5, index=0):
    stations = OCEAN if mode == "ocean" else sorted(depth_rank.modes()[mode])[:5]
    return [
        {"station": station, "word": depth.questions()[station]["answers"][index][0] if n < correct else ""}
        for n, station in enumerate(stations)
    ]


def rank(client, player=1, mode="ocean", rounds=None):
    response = client.post(ENDPOINT, headers={"X-Test-Player": str(player)}, json={"mode": mode, "rounds": rounds or []})
    assert response.status_code == 200, response.text
    return response.json()


def test_route_requires_an_existing_user(client):
    del client.app.dependency_overrides[current_user]
    assert client.post(ENDPOINT, json={"mode": "ocean", "rounds": []}).status_code == 401


def test_empty_read_does_not_register_a_player(client):
    empty = {"rank": 0, "count": 0, "top": 0, "score": 0}
    assert rank(client) == {"match": empty, "game": empty, "board": [], "overall": []}
    first = rank(client, 2, rounds=turns(correct=0))
    assert first["match"] == first["game"] == {"rank": 1, "count": 1, "top": 0, "score": 0}
    assert rank(client)["match"] == {"rank": 0, "count": 1, "top": 0, "score": 0}


def test_current_match_replaces_own_best_only_for_current_placement(client):
    old = rank(client, rounds=turns(index=-1))
    assert old["match"]["score"] == 35_000
    rank(client, 2, rounds=turns(correct=5))
    rank(client, 3, rounds=turns(correct=1))
    recent = rank(client, rounds=turns(correct=1))
    assert recent["match"] == {"rank": 2, "count": 3, "top": 67, "score": 120}
    assert recent["game"] == {"rank": 1, "count": 3, "top": 34, "score": 35_000}
    assert recent["board"][0] == {"name": "Игрок 1", "score": 35_000, "rank": 1, "mine": True}
    assert rank(client)["match"] == recent["game"]


def test_game_sums_only_personal_bests_and_counts_distinct_players(client):
    rank(client, 2, rounds=turns(correct=2))
    rank(client, 1, rounds=turns(correct=1))
    rank(client, 1, rounds=turns(correct=3))
    rank(client, 1, rounds=turns(correct=3))
    result = rank(client, 1, mode="lab", rounds=turns("lab", correct=2))
    assert result["match"] == {"rank": 1, "count": 1, "top": 0, "score": 480 + 1340}
    assert result["game"] == {"rank": 1, "count": 2, "top": 50, "score": 360 + 480 + 1340}
    assert result["overall"][1]["score"] == 240
    other = rank(client, 2, mode="lab")
    assert other["match"]["rank"] == 0
    assert other["game"]["rank"] == 2


def test_board_caps_at_five_and_ties_keep_competition_rank(client):
    for who, solved in enumerate([5, 5, 4, 3, 3, 2, 1], 1):
        result = rank(client, who, rounds=turns(correct=solved))
    for board in (result["board"], result["overall"]):
        assert [row["rank"] for row in board] == [1, 1, 3, 4, 4]
        assert all(set(row) == {"name", "rank", "score", "mine"} and not row["mine"] for row in board)
    assert result["match"] == {"rank": 7, "count": 7, "top": 100, "score": 120}


@pytest.mark.parametrize("mode", ["ocean", "atlas", "cipher"])
def test_rarity_modes_recompute_catalog_scores(client, mode):
    rounds = turns(mode, index=-1)
    scores = [depth.questions()[turn["station"]]["answers"][-1][1] for turn in rounds]
    expected = sum(int(12.5 + 688 * ((value - 20) / 80) ** 3) * 10 for value in scores)
    assert rank(client, mode=mode, rounds=rounds)["match"]["score"] == expected


@pytest.mark.parametrize("mode", ["orbit", "lab", "archive"])
def test_streak_uses_only_consecutive_successes_in_play_order(client, mode):
    rounds = turns(mode)
    assert rank(client, mode=mode, rounds=rounds)["match"]["score"] == 480 + 1340 + 2740 + 4530 + 7000
    rounds[2]["word"] = ""
    assert rank(client, mode=mode, rounds=rounds)["match"]["score"] == 2 * (480 + 1340)
    rounds[2]["word"] = "Неверно"
    assert rank(client, mode=mode, rounds=rounds)["match"]["score"] == 2 * (480 + 1340)


def test_open_entries_need_a_positive_cached_judgement_for_this_station(client):
    rounds = turns(correct=0)
    rounds[0]["word"] = "Индийская афалина"
    rounds[1]["word"] = rounds[0]["word"]
    rounds[2]["word"] = "Акула-меч"
    rounds[3]["word"] = "Капитна"
    rounds[4]["word"] = "спрут"  # Known alias, but the client must send the canonical name.
    assert rank(client, rounds=rounds)["match"]["score"] == 0
    depth._cache[("whale_song", "индийская афалина")] = {"decision": "yes", "name": rounds[0]["word"], "rank": 60}
    depth._cache[("reef", "акула меч")] = {"decision": "no"}
    depth._cache[("crew", "капитна")] = {"decision": "typo", "name": "Капитан", "rank": 20}
    assert rank(client, rounds=rounds)["match"]["score"] == 980


@pytest.mark.parametrize("case", ["missing", "extra", "duplicate", "other_mode", "unknown", "bad_mode", "score", "rank"])
def test_reject_invalid_rounds_and_claimed_points(client, case):
    rounds = turns()
    payload = {"mode": "ocean", "rounds": rounds}
    if case == "missing":
        rounds.pop()
    elif case == "extra":
        rounds.append({"station": "voyage", "word": ""})
    elif case == "duplicate":
        rounds[4] = rounds[0]
    elif case == "other_mode":
        rounds[4] = {"station": "planets", "word": "Марс"}
    elif case == "unknown":
        rounds[4] = {"station": "absent", "word": ""}
    elif case == "bad_mode":
        payload["mode"] = "unknown"
    elif case == "score":
        payload["score"] = 35000
    elif case == "rank":
        rounds[4]["rank"] = 100
    assert client.post(ENDPOINT, headers={"X-Test-Player": "1"}, json=payload).status_code == 422
    assert rank(client)["overall"] == []
