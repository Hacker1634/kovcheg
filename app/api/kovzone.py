"""Private KOVZONE rooms, short-lived socket access and match broadcasting."""
from __future__ import annotations

import asyncio
from collections import deque
from dataclasses import dataclass, field
import json
import logging
from math import isfinite
import secrets
import time
from typing import Literal
from urllib.parse import urlsplit

from fastapi import APIRouter, Depends, HTTPException, WebSocket, WebSocketDisconnect
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy.orm import Session

from app import models
from app.api._helpers import require_open_section
from app.auth import current_user, require_admin
from app.db import get_db
from app.api.profile import _loadout_to_out
from app.kovzone import ACTIONS, DT, ITEMS, MODES, WEAPONS, Match, Player
from app.kovzone_world import world_payload

router = APIRouter(prefix="/api/arcade/kovzone", tags=["kovzone"],
                   dependencies=[Depends(require_admin), Depends(require_open_section("arcade"))])
socket_router = APIRouter()
logger = logging.getLogger(__name__)
RECONNECT = 55
ALPHABET = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"
BOT_NAMES = ("Скат", "Риф", "Блик", "Ветер", "Бриз", "Север", "Шторм", "Волна", "Маяк", "Янтарь", "Штиль")


@dataclass(slots=True)
class Member:
    uid: int
    id: str
    name: str
    team: int
    seen: float = field(default_factory=time.monotonic)
    socket: WebSocket | None = None
    updates: asyncio.Queue = field(default_factory=lambda: asyncio.Queue(maxsize=1))
    ack: int = -1
    wardrobe: dict[str,str] = field(default_factory=dict)

    def publish(self, payload):
        if self.updates.full():
            self.updates.get_nowait()
        self.updates.put_nowait(payload)


@dataclass(slots=True)
class Lobby:
    code: str
    mode: str
    owner: int
    bots: bool
    members: dict[int, Member] = field(default_factory=dict)
    battle: Match | None = None


class ZoneHub:
    def __init__(self):
        self.rooms = {}
        self.roster = {}
        self.tokens = {}
        self.task = None

    def running(self):
        if self.task is None or self.task.done():
            self.task = asyncio.create_task(self.loop(),name="kovzone-matches")

    def lobby(self, uid):
        return self.rooms.get(self.roster.get(uid))

    def state(self, lobby, uid, snapshot=None):
        own = lobby.members[uid]
        return {
            "type":"state","code":lobby.code,"mode":lobby.mode,
            "owner":lobby.owner == uid,"bots":lobby.bots,"me":own.id,"ack":own.ack,
            "members":[{"id":m.id,"name":m.name,"team":m.team,"ready":m.socket is not None,
                        "owner":m.uid==lobby.owner} for m in lobby.members.values()],
            "battle":lobby.battle.for_player(snapshot or lobby.battle.snapshot(),own.id) if lobby.battle else None,
        }

    def broadcast(self, lobby):
        active = [m for m in lobby.members.values() if m.socket is not None]
        if not active:
            return
        public = lobby.battle.snapshot() if lobby.battle else None
        for m in active:
            m.publish(self.state(lobby,m.uid,public))

    def create(self, uid, name, mode, bots, wardrobe=None):
        existing=self.lobby(uid)
        if existing:
            raise HTTPException(409,"Вы уже в комнате")
        if len(self.rooms)>=12:
            raise HTTPException(503,"Все комнаты заняты")
        code = "".join(secrets.choice(ALPHABET) for _ in range(6))
        while code in self.rooms:
            code = "".join(secrets.choice(ALPHABET) for _ in range(6))
        lobby=Lobby(code,mode,uid,bots)
        self.rooms[code]=lobby
        return self.join(uid,name,code,wardrobe)

    def join(self, uid, name, code, wardrobe=None):
        lobby=self.rooms.get(code)
        if lobby is None:
            raise HTTPException(404,"Комната не найдена")
        if uid in lobby.members:
            return lobby
        if self.lobby(uid):
            raise HTTPException(409,"Выйдите из предыдущей комнаты")
        if lobby.battle:
            raise HTTPException(409,"Матч уже начался")
        slots=MODES[lobby.mode]["slots"]
        if len(lobby.members)>=slots:
            raise HTTPException(409,"В комнате нет мест")
        used={member.id for member in lobby.members.values()}
        number=next(i for i in range(slots) if f"p{i}" not in used)
        counts=[sum(m.team==team for m in lobby.members.values()) for team in (0,1)]
        team=number if lobby.mode=="solo" else int(counts[1]<counts[0])
        lobby.members[uid]=Member(uid,f"p{number}",str(name or "Игрок")[:28],team,wardrobe=wardrobe or {})
        self.roster[uid]=code
        self.broadcast(lobby)
        return lobby

    def depart(self, uid):
        lobby=self.lobby(uid)
        if lobby is None:
            return
        member=lobby.members.pop(uid)
        self.roster.pop(uid,None)
        if member.socket is not None:
            member.publish({"type":"left"})
        if not lobby.members:
            self.rooms.pop(lobby.code,None)
            return
        if uid==lobby.owner:
            lobby.owner=next(iter(lobby.members))
        battle=lobby.battle
        if battle is not None and battle.phase!="finished":
            actor=battle.players.get(member.id)
            if actor is not None:
                actor.connected=False
                if lobby.bots and actor.stage!="out":
                    actor.bot=True
                    actor.name="Пилот"
                else:
                    battle.eliminate(actor)
        self.broadcast(lobby)

    def start(self,lobby):
        if lobby.battle:
            raise HTTPException(409,"Матч уже начался")
        humans=list(lobby.members.values())
        slots=MODES[lobby.mode]["slots"]
        if lobby.mode=="duo" and not lobby.bots and len(humans)!=4:
            raise HTTPException(409,"Для матча 2 × 2 нужны четыре игрока")
        if not lobby.bots and len(humans)<2:
            raise HTTPException(409,"Дождитесь соперника или включите ботов")
        players=[Player(m.id,m.name,m.team,False,m.socket is not None,wardrobe=m.wardrobe) for m in humans]
        if lobby.bots:
            used={p.team for p in players}
            for i in range(slots-len(players)):
                if lobby.mode=="solo":
                    team=next(x for x in range(slots) if x not in used)
                    used.add(team)
                else:
                    team=int(sum(p.team==1 for p in players)<sum(p.team==0 for p in players))
                players.append(Player(f"b{i}",BOT_NAMES[i],team,True,False))
        lobby.battle=Match(lobby.mode,players,secrets.randbits(32))
        self.broadcast(lobby)

    def require_room(self,uid,owner=False):
        lobby=self.lobby(uid)
        if lobby is None:
            raise HTTPException(404,"Вы не в комнате")
        if owner and lobby.owner!=uid:
            raise HTTPException(403,"Доступно организатору комнаты")
        return lobby

    def access_key(self,uid):
        lobby=self.require_room(uid)
        now=time.monotonic()
        self.tokens={k:v for k,v in self.tokens.items() if v[2]>now and v[0]!=uid}
        key=secrets.token_urlsafe(32)
        self.tokens[key]=(uid,lobby.code,now+30)
        return key

    def consume(self,key):
        data=self.tokens.pop(key,None)
        if data is None or data[2]<time.monotonic():
            return None,None
        uid,code,_=data
        lobby=self.rooms.get(code)
        return (lobby,lobby.members.get(uid)) if lobby else (None,None)

    def link(self,lobby,member,connected):
        battle=lobby.battle
        if battle and member.id in battle.players:
            actor=battle.players[member.id]
            actor.connected=connected
            actor.fire=actor.run=actor.aim=False
            actor.mx=actor.mz=0
            actor.moves.clear()
            if connected:
                actor.bot=False

    async def loop(self):
        next_frame=time.monotonic()
        frame=0
        while self.rooms:
            now=time.monotonic()
            for lobby in tuple(self.rooms.values()):
                for m in tuple(lobby.members.values()):
                    if m.socket is None and now-m.seen>RECONNECT:
                        self.depart(m.uid)
                if lobby.code not in self.rooms:
                    continue
                try:
                    if lobby.battle and lobby.battle.phase!="finished":
                        lobby.battle.advance()
                    if frame%2==0:
                        self.broadcast(lobby)
                except Exception:
                    logger.exception("KOVZONE match stopped")
                    if lobby.battle:
                        lobby.battle.finish(None,"Матч остановлен")
            self.tokens={k:v for k,v in self.tokens.items() if v[2]>now}
            frame+=1
            next_frame=max(now-.10,next_frame+DT)
            await asyncio.sleep(max(.002,next_frame-time.monotonic()))

    async def shutdown(self):
        if self.task:
            self.task.cancel()
            try:
                await self.task
            except asyncio.CancelledError:
                pass
        for lobby in self.rooms.values():
            for member in lobby.members.values():
                if member.socket is not None:
                    try:
                        await member.socket.close(1012)
                    except RuntimeError:
                        pass
        self.rooms.clear()
        self.roster.clear()
        self.tokens.clear()
        self.task=None


hub=ZoneHub()


class Create(BaseModel):
    model_config=ConfigDict(extra="forbid")
    mode: Literal["solo","duo"]
    bots: bool=True


class Join(BaseModel):
    model_config=ConfigDict(extra="forbid")
    code: str=Field(pattern="^[A-Z2-9]{6}$")


class BotSettings(BaseModel):
    model_config=ConfigDict(extra="forbid")
    bots: bool


@router.get("/status")
async def status(user: models.User=Depends(current_user)):
    lobby=hub.lobby(user.id)
    return {"map":world_payload(),"modes":MODES,"items":ITEMS,
            "weapons":{k:{"name":v["name"],"clip":v["clip"]} for k,v in WEAPONS.items()},
            "current":hub.state(lobby,user.id) if lobby else None}


def character_wardrobe(db:Session,user_id:int):
    loadout=db.query(models.UserSkinLoadout).filter_by(user_id=user_id).first()
    values=_loadout_to_out(db,loadout).model_dump(exclude_none=True)
    return {slot:values[slot] for slot in ("head","torso","legs","feet","cape") if slot in values}


@router.post("/rooms")
async def room(body:Create,user:models.User=Depends(current_user),db:Session=Depends(get_db)):
    lobby=hub.create(user.id,user.first_name,body.mode,body.bots,character_wardrobe(db,user.id))
    hub.running()
    return hub.state(lobby,user.id)


@router.post("/join")
async def join(body:Join,user:models.User=Depends(current_user),db:Session=Depends(get_db)):
    lobby=hub.join(user.id,user.first_name,body.code,character_wardrobe(db,user.id))
    hub.running()
    return hub.state(lobby,user.id)


class FlightAction(BaseModel):
    model_config=ConfigDict(extra="forbid")
    action: Literal["jump","chute"]


@router.post("/flight")
async def flight(body:FlightAction,user:models.User=Depends(current_user)):
    lobby=hub.require_room(user.id)
    battle=lobby.battle
    if battle is None or battle.phase=="finished":
        raise HTTPException(409,"Матч не идёт")
    p=battle.players[lobby.members[user.id].id]
    expected="plane" if body.action=="jump" else "fall"
    if p.stage==expected:
        p.moves.add(body.action)
    return {"stage":p.stage,"accepted":p.stage==expected}


@router.post("/ticket")
async def ticket(user:models.User=Depends(current_user)):
    return {"ticket":hub.access_key(user.id),"path":"/ws/kovzone"}


@router.post("/start")
async def start(user:models.User=Depends(current_user)):
    lobby=hub.require_room(user.id,owner=True)
    hub.start(lobby)
    return hub.state(lobby,user.id)


@router.post("/team")
async def team(user:models.User=Depends(current_user)):
    lobby=hub.require_room(user.id)
    m=lobby.members[user.id]
    if lobby.mode!="duo" or lobby.battle:
        raise HTTPException(409,"Команды меняются до старта")
    other=1-m.team
    if sum(v.team==other for v in lobby.members.values())>=2:
        raise HTTPException(409,"В команде нет мест")
    m.team=other
    hub.broadcast(lobby)
    return hub.state(lobby,user.id)


@router.post("/bots")
async def bots(body:BotSettings,user:models.User=Depends(current_user)):
    lobby=hub.require_room(user.id,owner=True)
    if lobby.battle:
        raise HTTPException(409,"Матч уже идёт")
    lobby.bots=body.bots
    hub.broadcast(lobby)
    return hub.state(lobby,user.id)


@router.post("/lobby")
async def next_round(user:models.User=Depends(current_user)):
    lobby=hub.require_room(user.id,owner=True)
    if lobby.battle and lobby.battle.phase!="finished":
        raise HTTPException(409,"Матч ещё идёт")
    lobby.battle=None
    hub.broadcast(lobby)
    return hub.state(lobby,user.id)


@router.post("/leave")
async def leave(user:models.User=Depends(current_user)):
    hub.depart(user.id)
    return {"ok":True}


def parse_input(packet):
    if not isinstance(packet,dict) or packet.get("type")!="input":
        raise ValueError("packet")
    seq=packet.get("seq")
    if type(seq) is not int or not 0<=seq<2**31:
        raise ValueError("sequence")
    axes={}
    for axis in ("x","z","yaw","pitch"):
        value=packet.get(axis,0)
        if type(value) not in (int,float) or not isfinite(value) or abs(value)>180:
            raise ValueError("axis")
        axes[axis]=float(value)
    actions=packet.get("actions",[])
    if not isinstance(actions,list) or len(actions)>len(ACTIONS) or any(type(a) is not str or a not in ACTIONS for a in actions):
        raise ValueError("action")
    for name in ("fire","run","aim"):
        value=packet.get(name,False)
        if type(value) is not bool:
            raise ValueError("flag")
        axes[name]=value
    return seq,{**axes,"actions":actions}


async def push(ws, queue):
    while True:
        state=await queue.get()
        await asyncio.wait_for(ws.send_json(state),4)
        if state.get("type")=="left":
            await ws.close()
            return


@socket_router.websocket("/ws/kovzone")
async def websocket(ws:WebSocket):
    try:
        origin=urlsplit(ws.headers.get("origin",""))
        valid=not origin.netloc or (origin.scheme in ("http","https") and origin.netloc==ws.headers.get("host"))
    except ValueError:
        valid=False
    if not valid:
        await ws.close(1008)
        return
    await ws.accept()
    sender=member=lobby=None
    try:
        raw=await asyncio.wait_for(ws.receive_text(),5)
        first=json.loads(raw) if len(raw)<256 else None
        token=first.get("ticket") if isinstance(first,dict) else None
        if not isinstance(token,str) or len(token)>64:
            raise ValueError("ticket")
        lobby,member=hub.consume(token)
        if not lobby or not member:
            raise ValueError("expired ticket")
        old=member.socket
        member.socket=ws
        member.updates=asyncio.Queue(maxsize=1)
        member.ack=-1
        hub.link(lobby,member,True)
        if old is not None and old is not ws:
            try:
                await old.close(4001)
            except RuntimeError:
                pass
        hub.running()
        hub.broadcast(lobby)
        sender=asyncio.create_task(push(ws,member.updates))
        window=deque()
        while member.socket is ws and lobby.members.get(member.uid) is member:
            raw=await asyncio.wait_for(ws.receive_text(),20)
            if member.socket is not ws:
                break
            now=time.monotonic()
            window.append(now)
            while window and window[0]<now-1:
                window.popleft()
            if len(window)>60 or len(raw)>768:
                raise ValueError("rate")
            packet=json.loads(raw)
            if isinstance(packet,dict) and packet.get("type")=="ping":
                continue
            seq, data=parse_input(packet)
            if seq>member.ack:
                member.ack=seq
                if lobby.battle and lobby.battle.phase!="finished":
                    lobby.battle.input(member.id,data)
    except (ValueError,TypeError,OverflowError,WebSocketDisconnect,asyncio.TimeoutError):
        try:
            await ws.close(1008)
        except RuntimeError:
            pass
    finally:
        if sender:
            sender.cancel()
            await asyncio.gather(sender,return_exceptions=True)
        if member and member.socket is ws:
            member.socket=None
            member.seen=time.monotonic()
            hub.link(lobby,member,False)
            hub.broadcast(lobby)
