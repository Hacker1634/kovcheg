"""Game-rule tests. SQLite is in memory; the model transport never leaves this process."""
from __future__ import annotations

import asyncio
import json
from collections import OrderedDict
from types import SimpleNamespace
from unittest.mock import AsyncMock

import httpx
import pytest
from fastapi import Depends, FastAPI, HTTPException
from fastapi.testclient import TestClient
from pydantic import ValidationError
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

from app import models
from app.api import depth
from app.auth import current_user
from app.db import Base, get_db


@pytest.fixture(autouse=True)
def offline(monkeypatch):
    """No response cache, quotas, model settings or live HTTP shared across cases."""
    monkeypatch.setattr(depth, "_cache", OrderedDict())
    monkeypatch.setattr(depth, "_buckets", OrderedDict())
    monkeypatch.setattr(depth, "_slots", asyncio.Semaphore(2))
    settings = SimpleNamespace(depth_ollama_model="test-model", depth_ollama_url="http://model.invalid/")
    monkeypatch.setattr(depth, "get_settings", lambda: settings)

    client = httpx.AsyncClient

    def unexpected_http(request):
        pytest.fail(f"Unexpected model request: {request.url}")

    def use_transport(responder):
        def fake_client(**kwargs):
            return client(transport=httpx.MockTransport(responder), **kwargs)

        monkeypatch.setattr(httpx, "AsyncClient", fake_client)

    use_transport(unexpected_http)
    return use_transport


def answer(station, word, identity=1):
    attempt = depth.Attempt(station=station, answer=word)
    return asyncio.run(depth.judge(attempt, identity))


def verdict(name, decision="yes", score=3):
    return depth.Assessment(fact="Морское млекопитающее", decision=decision, name=name, score=score)


def test_api_keeps_game_rewards_separate_from_wallet():
    engine = create_engine("sqlite://", poolclass=StaticPool, connect_args={"check_same_thread": False})
    sessions = sessionmaker(bind=engine, expire_on_commit=False)
    Base.metadata.create_all(engine)
    with sessions.begin() as db:
        db.add(models.User(id=1, first_name="Игрок", telegram_id=101, xp=13))
        db.flush()
        db.add(models.Wallet(user_id=1, balance=100))

    def test_db():
        with sessions() as db:
            yield db

    def player(db: Session = Depends(get_db)):
        return db.get(models.User, 1)

    app = FastAPI()
    app.include_router(depth.router)
    app.dependency_overrides[get_db] = test_db
    app.dependency_overrides[current_user] = player
    try:
        with TestClient(app) as client:
            response = client.post("/api/depth/judge", json={"station": "whale_song", "answer": "  ДЕЛЬФИНЫ "})
            assert response.status_code == 200
            assert response.json() == answer("whale_song", "Дельфин")
            assert response.json()["name"] == "Дельфин"
            assert client.post("/api/depth/judge", json={"station": "prime", "answer": "  "}).status_code == 422
            assert client.post("/api/depth/judge", json={"station": "unknown", "answer": "кит"}).status_code == 404
        with sessions() as db:
            assert db.get(models.User, 1).xp == 13
            assert db.query(models.Wallet).filter_by(user_id=1).one().balance == 100
    finally:
        engine.dispose()


@pytest.mark.parametrize("word", ["", "  ", "---", "а" * 65, "раз " * 11])
def test_one_short_answer(word):
    with pytest.raises(ValidationError):
        depth.Attempt(station="whale_song", answer=word)


def test_dictionary_uses_canonical_name_and_exact_rank():
    row = next(r for r in depth.questions()["water_world"]["answers"] if r[0] == "Чёрное")
    expected = {"decision": "yes", "name": row[0], "rank": row[1]}
    assert answer("water_world", "ЧЁРНОЕ") == expected
    assert answer("water_world", "черное   море") == expected
    assert not depth._buckets


@pytest.mark.parametrize(("station", "wrong"), [
    ("prime", "21"), ("clock", "21:13"), ("museum", "a9"), ("alphabet", "б"),
    ("roman", "II"), ("code", "113"), ("mirror", "112"), ("cables", "7"),
    ("battery", "32"), ("whale_song", "123"),
])
def test_exact_puzzles_never_consult_model(station, wrong):
    assert answer(station, wrong) == {"decision": "no"}
    assert not depth._buckets


@pytest.mark.parametrize(("word", "target", "is_typo"), [
    ("делфьин", "дельфин", True), ("дильфын", "дельфин", True),
    ("акула", "аклуа", True), ("акула", "аколы", False),
    ("кит", "кот", False), ("Тунец", "тунец", False),
    ("Вояджер-1", "Вояджер-2", False), ("чайка", "альбатрос", False),
])
def test_typo_distance(word, target, is_typo):
    assert depth.close_typo(word, target) is is_typo


@pytest.mark.parametrize(("station", "word", "result"), [
    ("planets", "Плутон", verdict("Плутон")),
    ("planets", "Плутон", verdict("Марс")),
    ("fossils", "Архей", verdict("Архей")),
    ("ice", "Триас", verdict("Триас")),
    ("whale_song", "Карась", verdict("Дельфин")),
    ("whale_song", "Карась", verdict("Индийская афалина")),
    ("whale_song", "Карась", verdict("  ")),
    ("whale_song", "Карась", verdict("Карась", "no", 5)),
    ("whale_song", "Карась", verdict("Дельфин", "typo")),
    ("whale_song", "Кот", verdict("Кит", "typo")),
])
def test_model_cannot_substitute_a_different_answer(station, word, result):
    assert depth.verify(depth.questions()[station], word, result) == {"decision": "no"}


def test_typo_requires_confirmation_and_preserves_catalog_rank(monkeypatch):
    expected = answer("planets", "Юпитер")
    infer = AsyncMock(return_value=verdict("Юпитер", "typo", 5))
    monkeypatch.setattr(depth, "infer", infer)
    assert answer("planets", "Юпитре") == {**expected, "decision": "typo"}
    infer.assert_awaited_once()


def test_open_answer_model_contract_and_normalized_cache(offline):
    seen = []

    def respond(request):
        assert request.url.path == "/api/chat"
        payload = json.loads(request.content)
        assert payload["stream"] is False
        assert payload["format"] == depth.Assessment.model_json_schema()
        seen.append(json.loads(payload["messages"][-1]["content"]))
        body = verdict("Индийская афалина", score=4).model_dump_json()
        return httpx.Response(200, json={"message": {"content": body}})

    offline(respond)
    original = answer("whale_song", "Индийская афалина")
    assert original == {"decision": "yes", "name": "Индийская афалина", "rank": 79}
    assert answer("whale_song", "индийская  АФАЛИНА", identity=2) == original
    q = depth.questions()["whale_song"]
    assert seen == [{"вопрос": q["text"], "условие": q["hint"], "ответ": "Индийская афалина"}]


def test_no_is_cached_only_for_that_station(monkeypatch):
    word = "Индийская афалина"
    infer = AsyncMock(side_effect=[verdict("", "no"), verdict(word)])
    monkeypatch.setattr(depth, "infer", infer)
    assert answer("reef", word) == {"decision": "no"}
    assert answer("reef", word.lower()) == {"decision": "no"}
    assert answer("whale_song", word)["decision"] == "yes"
    assert infer.await_count == 2


@pytest.mark.parametrize("body", [
    {}, {"message": {"content": "not json"}},
    {"message": {"content": '{"fact":"вид","decision":"yes","name":"Индийская афалина","score":6}'}},
])
def test_unreadable_model_response_is_not_a_wrong_answer(offline, body):
    offline(lambda request: httpx.Response(200, json=body))
    with pytest.raises(HTTPException) as exc:
        answer("whale_song", "Индийская афалина")
    assert exc.value.status_code == 503
    assert not depth._cache


def test_timeout_allows_retry(monkeypatch):
    word = "Индийская афалина"
    infer = AsyncMock(side_effect=[TimeoutError(), verdict(word)])
    monkeypatch.setattr(depth, "infer", infer)
    with pytest.raises(HTTPException) as exc:
        answer("whale_song", word)
    assert exc.value.status_code == 503
    assert not depth._cache
    assert answer("whale_song", word)["decision"] == "yes"
    assert infer.await_count == 2


def test_cloud_budget_cache_and_no_paid_checks_for_closed_lists(offline, monkeypatch):
    cfg = depth.get_settings()
    cfg.depth_api_key = "transport-test"
    cfg.depth_api_model = "test-model"
    cfg.depth_api_daily_limit = 1
    monkeypatch.setattr(depth, "_day", -1)
    monkeypatch.setattr(depth, "_used", 0)
    calls = []

    def fixture(request):
        calls.append(request)
        assert request.url.host == "openrouter.ai"
        payload = json.loads(request.content)
        assert payload["max_tokens"] == 64
        assert payload["provider"]["data_collection"] == "deny"
        assert len(payload["messages"]) == 2
        assert "transport-test" not in request.content.decode()
        assert "telegram" not in request.content.decode().lower()
        body = json.dumps({"kind": "mammal", "v": 2, "w": "полосатик Идена", "r": 5})
        return httpx.Response(200, json={"choices": [{"message": {"content": body}}]})

    offline(fixture)
    assert answer("reef", "дельфин") == {"decision": "no"}
    assert answer("whale_song", "скат") == {"decision": "no"}
    assert answer("planets", "дельфин") == {"decision": "no"}
    assert answer("whale_song", "дельфин")["decision"] == "yes"
    assert not calls
    assert answer("whale_song", "полосатик Идна")["decision"] == "typo"
    assert answer("whale_song", "Полосатик Идена", 2)["decision"] == "yes"
    with pytest.raises(HTTPException) as exc:
        answer("whale_song", "индийская афалина")
    assert exc.value.status_code == 503
    assert len(calls) == 1
