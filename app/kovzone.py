"""Authoritative, deterministic KOVZONE match simulation."""
from __future__ import annotations

from collections import deque
from dataclasses import dataclass, field
from functools import lru_cache
from heapq import heappop, heappush
from math import atan2, cos, hypot, pi, sin
from random import Random

from app.kovzone_world import (
    Block, BUILDINGS, HOUSES, CARS, LIMIT, POI, blocked, block_ray, clamp, moving, obstruction, overhead, surface, terrain,
)

DT = .05
MAX_HP = 200
FLIGHT = 22.0
MODES = {"solo": {"label": "Соло", "slots": 12}, "duo": {"label": "Дуэты", "slots": 4}}
WEAPONS = {
    "spark": {"name": "Искра", "clip": 12, "damage": 23, "delay": .34, "spread": .022, "range": 49, "reload": 1.16},
    "vector": {"name": "Вектор", "clip": 25, "damage": 16, "delay": .13, "spread": .023, "range": 61, "reload": 1.44},
    "surge": {"name": "Импульс", "clip": 6, "damage": 14, "delay": .67, "spread": .136, "range": 24, "reload": 1.60},
    "horizon": {"name": "Горизонт", "clip": 7, "damage": 43, "delay": .81, "spread": .008, "range": 97, "reload": 1.83},
}
ITEMS = {"ammo": "Боезапас", "med": "Аптечка", "armor": "Броня", "heavy": "Усиленная броня",
         **{k: v["name"] for k,v in WEAPONS.items()}}
ACTIONS = frozenset(("jump", "chute", "interact", "heal", "reload", "switch", "hop"))
ZONE_STAGES = ((32,26,116,2),(23,25,74,3),(19,23,40,5),(14,18,18,8),(10,17,8,13),(10,30,1.8,22))


def near(a,b):
    return hypot(a.x-b.x,a.z-b.z)


def unit(x,z):
    d=max(1e-8,hypot(x,z))
    return x/d,z/d


@dataclass(slots=True)
class Gun:
    code: str
    clip: int


@dataclass(slots=True)
class Drop:
    id: int
    kind: str
    x: float
    z: float
    y: float
    charges: int = 0

    def data(self):
        return [self.id,self.kind,round(self.x,2),round(self.z,2),round(self.y,2)]


@dataclass(slots=True)
class Buggy:
    id: int
    x: float
    z: float
    y: float
    angle: float = 0
    speed: float = 0
    steering: float = 0
    seats: list[str] = field(default_factory=list)

    def data(self):
        return [self.id,round(self.x,2),round(self.y,2),round(self.z,2),round(self.angle,3),
                round(self.speed,1),len(self.seats),self.seats.copy(),round(self.steering,3)]


@dataclass(slots=True)
class Player:
    id: str
    name: str
    team: int
    bot: bool = False
    connected: bool = True
    x: float = 0.0
    z: float = 0.0
    y: float = 36.0
    vy: float = 0.0
    vx: float = 0.0
    vz: float = 0.0
    yaw: float = pi / 2
    pitch: float = 0.0
    stage: str = "plane"
    hp: float = MAX_HP
    armor: float = 0.0
    armor_max: int = 0
    med: int = 0
    ammo: int = 0
    weapons: list[Gun] = field(default_factory=list)
    active: int = 0
    vehicle: int = -1
    cooldown: float = 0.0
    reload: float = 0.0
    healing: float = 0.0
    stand: float = 0.0
    knock: float = 0.0
    once_knocked: bool = False
    kills: int = 0
    damage: int = 0
    place: int = 0
    last: float = -1.0
    mx: float = 0.0
    mz: float = 0.0
    fire: bool = False
    run: bool = False
    aim: bool = False
    moves: set[str] = field(default_factory=set)
    route: list[tuple[float,float]] = field(default_factory=list)
    route_goal: tuple[float,float] | None = None
    stuck: float = 0
    bypass_until: float = 0
    last_progress: tuple[float,float] | None = None
    helping: bool = False
    ai_at: float = 0.0
    target: tuple[float,float] | None = None
    reaction: float = 0.0
    current_target: str | None = None
    focus_since: float = 0
    rest_until: float = 0
    jump_time: float = 0.0
    exit_time: float = 0.0
    wants_canopy: bool = False
    wardrobe: dict[str,str] = field(default_factory=dict)

    @property
    def gun(self):
        return self.weapons[self.active] if self.weapons else None

    def public(self):
        return {
            "id":self.id,"name":self.name,"team":self.team,"bot":self.bot,"stage":self.stage,
            "x":round(self.x,3),"z":round(self.z,3),"y":round(self.y,3),"yaw":round(self.yaw,3),
            "pitch":round(self.pitch,3),"vx":round(self.vx,3),"vz":round(self.vz,3),"vy":round(self.vy,3),
            "maxHp":MAX_HP,"hp":max(1 if self.hp>0 else 0,round(self.hp)),"armor":round(self.armor),"weapon":self.gun.code if self.gun else "",
            "car":self.vehicle,"knock":round(self.knock,1),"kills":self.kills,"place":self.place,
            "healing":round(self.healing,2),"helping":self.helping,"loading":round(self.reload,2),"connected":self.connected,"wardrobe":self.wardrobe,
        }


def walkable(a,b):
    dx,dz=b[0]-a[0],b[1]-a[1]
    count=int(hypot(dx,dz)/.33)+1
    for i in range(1,count+1):
        x,z=a[0]+dx*i/count,a[1]+dz*i/count
        if blocked(x,z,terrain(x,z),.38): return False
    return True


@lru_cache(maxsize=48000)
def grid_edge(a,b):
    return walkable(a,b)


def car_clearance(car,x,z):
    dx,dz=x-car.x,z-car.z
    c,s=cos(car.angle),sin(car.angle)
    return max(abs(dx*c+dz*s)-1.4,abs(dz*c-dx*s)-2.13)


def path_to(start,end,cars=()):
    """Find a short detour around walls, through the same openings players use."""
    size = 1.0
    occupied=set()
    for car in cars:
        for i in range(round(car.x)-3,round(car.x)+4):
            for j in range(round(car.z)-3,round(car.z)+4):
                if car_clearance(car,i,j)<.24: occupied.add((i,j))
    start_grid=tuple(round(v/size) for v in start)
    target=tuple(round(v/size) for v in end)
    if blocked(*start_grid,terrain(*start_grid),.38):
        choices=[(start_grid[0]+a,start_grid[1]+b) for a in range(-1,2) for b in range(-1,2)]
        start_grid=min((q for q in choices if walkable(start,q)),key=lambda q:hypot(q[0]-start[0],q[1]-start[1]),default=start_grid)
    front=[(0,0,start_grid)]
    from_cell={start_grid:None}
    closest=start_grid
    while front and len(from_cell)<820:
        _,cost,cell=heappop(front)
        if hypot(cell[0]-target[0],cell[1]-target[1])<hypot(closest[0]-target[0],closest[1]-target[1]):
            closest=cell
        if cell==target:
            break
        for u,v in ((1,0),(-1,0),(0,1),(0,-1),(1,1),(-1,1),(1,-1),(-1,-1)):
            nxt=(cell[0]+u,cell[1]+v)
            x,z=nxt[0]*size,nxt[1]*size
            if nxt in from_cell or nxt in occupied or max(abs(x),abs(z))>LIMIT-1:
                continue
            if not grid_edge(cell,nxt):
                continue
            from_cell[nxt]=cell
            new_cost=cost+(1.4 if u*v else 1)
            heappush(front,(new_cost+hypot(nxt[0]-target[0],nxt[1]-target[1]),new_cost,nxt))
    steps=[]
    while from_cell[closest] is not None:
        steps.append((closest[0]*size,closest[1]*size))
        closest=from_cell[closest]
    reached=bool(steps and steps[0]==target)
    route=steps[::-1]
    if route and not walkable(start,route[0]):
        route.insert(0,start_grid)
    if reached and walkable(target,end): route.append(end)
    return route


class Match:
    def __init__(self, mode, players, seed):
        if mode not in MODES or not 2<=len(players)<=MODES[mode]["slots"]:
            raise ValueError("Invalid match population")
        self.mode=mode
        self.players={p.id:p for p in players}
        self.seed=seed
        self.rng=Random(seed)
        self.phase="flight"
        self.tick=0
        self.time=0.0
        self.winner=None
        self.reason=""
        self.events=deque(maxlen=40)
        self.serial=0
        self.drop_id=0
        self.drops={}
        self.vehicles={i:Buggy(i,x,z,terrain(x,z), .3 if i%2 else pi/2) for i,(x,z) in enumerate(CARS)}
        # Random chord, bounded length and a dry landing at both ends.
        bearing=self.rng.uniform(0,2*pi)
        offset=self.rng.uniform(-54,54)
        span=((LIMIT-22)**2-offset**2)**.5
        dx,dz=cos(bearing),sin(bearing)
        self.route=tuple(value for t in (-span,span)
                         for value in (dx*t-dz*offset, dz*t+dx*offset))
        self.plane=self.plane_position()
        self.circles=self.plan_zone()
        self.zone=self.circles[0][2:5]
        self.next_zone=self.circles[0][5:8]
        self.zone_clock=ZONE_STAGES[0][0] + FLIGHT
        self.zone_dps=0
        self.load_supplies()
        for slot,p in enumerate(players):
            p.x,p.z,p.y,self_heading=self.plane
            p.yaw=self_heading
            p.jump_time=2.3+(slot/max(1,len(players)-1))*(FLIGHT-5.3)+self.rng.uniform(0,.7)

    def plan_zone(self):
        x=z=0.0
        radius=194.0
        t=FLIGHT
        segments=[]
        self.last_surge=0
        for wait,shrink,new_radius,dps in ZONE_STAGES:
            theta=self.rng.uniform(0,2*pi)
            off=(radius-new_radius)*self.rng.uniform(.18,.52)
            xx=clamp(x+cos(theta)*off,-66,66)
            zz=clamp(z+sin(theta)*off,-66,66)
            segments.append((t+wait,t+wait+shrink,x,z,radius,xx,zz,new_radius,dps))
            t+=wait+shrink
            x,z,radius=xx,zz,new_radius
        self.last_surge=t+17
        return segments

    def plane_position(self):
        t=clamp(self.time/FLIGHT,0,1)
        a,b,c,d=self.route
        return a+(c-a)*t,b+(d-b)*t,38.,atan2(c-a,b-d)

    def add_drop(self, kind, x, z, charges=0, height=None):
        y=surface(x,z,terrain(x,z) if height is None else height)
        if height is not None and height>y+2 and not blocked(x,z,height,.2):
            y=height
        if blocked(x,z,y,.21):
            for i in range(1,65):
                radius=.39*(1+(i-1)//8)
                tx,tz=x+radius*cos(i*pi/4),z+radius*sin(i*pi/4)
                ty=surface(tx,tz,y)
                if not blocked(tx,tz,ty,.21):
                    x,z,y=tx,tz,ty
                    break
        self.drop_id+=1
        self.drops[self.drop_id]=Drop(self.drop_id,kind,x,z,y,charges)

    def load_supplies(self):
        types=list(WEAPONS)
        for i,b in enumerate(BUILDINGS):
            self.add_drop(self.rng.choices(types,[31,40,19,10])[0],b.x-b.w*.21,b.z-b.d*.19)
            self.add_drop("ammo",b.x+b.w*.22,b.z-b.d*.22)
            self.add_drop(self.rng.choice(("med","armor","med","heavy")),b.x+b.w*.20,b.z+b.d*.22)
            if i%4==0:
                self.add_drop("med",b.x+b.w*.72,b.z+b.d*.48)
        for _,x,z,_ in POI:
            self.add_drop(self.rng.choice(types),x+3,z+1)
            self.add_drop("armor",x-3,z-2)
        for x,z in CARS:
            self.add_drop("ammo",x+2,z-2)

    def emit(self,kind,p=None,**data):
        self.serial+=1
        if p is not None:
            data.update(actor=p.id,x=round(p.x,2),z=round(p.z,2),y=round(p.y,2))
        self.events.append({"id":self.serial,"kind":kind,**data})

    def input(self,pid,data):
        p=self.players.get(pid)
        if p is None or p.stage=="out":
            return
        p.last=self.time
        p.mx,p.mz=clamp(data["x"],-1,1),clamp(data["z"],-1,1)
        p.yaw=(data["yaw"]+pi)%(2*pi)-pi
        p.pitch=clamp(data["pitch"],-1.38,1.24)
        p.run,p.fire,p.aim=data["run"],data["fire"],data["aim"]
        p.moves.update(data["actions"])

    def finish(self,team,reason=""):
        self.winner=team
        self.reason=reason
        self.phase="finished"
        for p in self.players.values():
            if p.team==team and p.stage!="out":
                p.place=1

    def jump_plane(self,p):
        p.stage="fall"
        p.exit_time=self.time
        p.wants_canopy=False
        p.y-=2.95
        p.x-=sin(p.yaw)*.78
        p.z+=cos(p.yaw)*.78
        p.vx,p.vz=sin(p.yaw)*3.4,-cos(p.yaw)*3.4
        p.vy=-3.7
        self.emit("dive",p)

    def tick_air(self,p,actions):
        if p.stage=="plane":
            p.x,p.z,p.y,_=self.plane
            if "jump" in actions or self.time>=FLIGHT:
                self.jump_plane(p)
            return
        airborne=p.y-surface(p.x,p.z,p.y)
        if "chute" in actions:
            p.wants_canopy=True
        clear_of_plane=self.time-p.exit_time>.68
        if p.stage=="fall" and (p.wants_canopy and clear_of_plane or airborne<11.5):
            p.stage="chute"
            p.vy=max(p.vy,-4.2)
            self.emit("canopy",p)
        speed=10.2 if p.stage=="fall" else 7.3
        n=max(1,hypot(p.mx,p.mz))
        fx,fz=sin(p.yaw),-cos(p.yaw)
        dx=(cos(p.yaw)*p.mx+fx*p.mz)/n
        dz=(sin(p.yaw)*p.mx+fz*p.mz)/n
        p.vx=(p.vx+(dx*speed-p.vx)*.18)
        p.vz=(p.vz+(dz*speed-p.vz)*.18)
        if p.stage=="fall":
            p.vy=max(-12.5,p.vy-16*DT)
        else:
            p.vy=max(-3.15,min(-2.5,p.vy+5.5*DT))
        if p.y < 25:
            p.x,p.z=moving(p.x,p.z,p.y,p.vx*DT,p.vz*DT,.32)
        else:
            p.x=clamp(p.x+p.vx*DT,-LIMIT+.45,LIMIT-.45)
            p.z=clamp(p.z+p.vz*DT,-LIMIT+.45,LIMIT-.45)
        floor=surface(p.x,p.z,p.y)
        p.y+=p.vy*DT
        if p.y<=floor:
            p.y=floor
            p.vy=0
            p.stage="ground"
            self.emit("land",p)

    def nearest(self,p):
        if p.vehicle>=0:
            return "leave_car",p.vehicle
        if p.stage!="ground" or p.knock:
            return None
        if self.mode=="duo":
            for mate in self.players.values():
                if mate.team==p.team and mate.knock and near(p,mate)<1.95 and abs(mate.y-p.y)<1.6:
                    if obstruction((p.x,p.y+.65,p.z),(mate.x-p.x,mate.y-p.y,mate.z-p.z))>=.96:
                        return "revive",mate.id
        best=(2.6,None)
        for car in self.vehicles.values():
            if (not car.seats or self.players[car.seats[0]].team==p.team) and len(car.seats)<2 and abs(car.y-p.y)<1.6 and near(p,car)<best[0]:
                delta=(car.x-p.x,car.y-p.y,car.z-p.z)
                if obstruction((p.x,p.y+.85,p.z),delta)>=.96:
                    best=near(p,car),("car",car.id)
        for drop in self.drops.values():
            d=near(p,drop)
            if d<min(1.95,best[0]) and abs(drop.y-p.y)<1.34:
                delta=(drop.x-p.x,drop.y-p.y-.65,drop.z-p.z)
                if obstruction((p.x,p.y+.65,p.z),delta)>=.95:
                    best=d,("supply",drop.id)
        return best[1]

    def leave_buggy(self,p):
        car=self.vehicles.get(p.vehicle)
        if car is None:
            p.vehicle=-1
            return
        for i in range(32):
            theta=car.angle+(i%2)*pi+(i//2%8)*pi/8
            radius=1.65+abs(sin(theta-car.angle))*.8+(i//16)*.55
            x,z=car.x+radius*cos(theta),car.z+radius*sin(theta)
            y=surface(x,z,car.y)
            if (max(radius*abs(cos(theta-car.angle))-1.4,radius*abs(sin(theta-car.angle))-2.13)>0 and max(abs(x),abs(z))<LIMIT-.5 and not blocked(x,z,y)
                    and obstruction((car.x,car.y+.9,car.z),(x-car.x,y-car.y,z-car.z))>=.999
                    and all(c is car or car_clearance(c,x,z)>.05 for c in self.vehicles.values())
                    and all(o is p or o.stage!="ground" or hypot(x-o.x,z-o.z)>.72 for o in self.players.values())):
                p.x,p.z,p.y=x,z,y
                break
        else:
            if p.hp>0: return
        p.vx=p.vz=p.vy=0
        if p.id in car.seats:
            car.seats.remove(p.id)
        if not car.seats: car.speed=car.steering=0
        p.vehicle=-1
        self.emit("dismount",p)

    def take(self,p,drop):
        kind=drop.kind
        if kind=="med":
            if p.med>=4:
                return
            p.med+=1
        elif kind=="ammo":
            if p.ammo>=180:
                return
            p.ammo=min(180,p.ammo+33)
        elif kind in ("armor","heavy"):
            level=50 if kind=="armor" else 80
            if p.armor>=level:
                return
            p.armor=p.armor_max=level
        elif kind in WEAPONS:
            loaded=WEAPONS[kind]["clip"] if not drop.charges else max(0,drop.charges-1)
            gun=Gun(kind,loaded)
            if len(p.weapons)<2:
                p.weapons.append(gun)
                p.active=len(p.weapons)-1
            else:
                old=p.gun
                self.add_drop(old.code,p.x+.52,p.z,old.clip+1,p.y)
                p.weapons[p.active]=gun
            p.reload,p.cooldown=0,.29
            p.ammo=max(p.ammo,WEAPONS[kind]["clip"])
        self.drops.pop(drop.id,None)
        self.emit("pickup",p,item=kind)

    def interact(self,p):
        target=self.nearest(p)
        if not target:
            return
        tag,value=target
        if tag=="leave_car":
            self.leave_buggy(p)
        elif tag=="car":
            car=self.vehicles[value]
            if not car.seats or self.players[car.seats[0]].team==p.team:
                car.seats.append(p.id)
                p.vehicle=car.id
                p.healing=p.reload=0
                self.emit("mount",p)
        elif tag=="supply":
            self.take(p,self.drops[value])
        elif tag=="revive":
            mate=self.players[value]
            mate.stand=3.2
            mate.current_target=p.id
            self.emit("revive_begin",p,other=mate.id)

    def tick_buggy(self,p):
        car=self.vehicles[p.vehicle]
        if car.seats[0]==p.id:
            throttle=clamp(p.mz,-1,1)
            steer=clamp(p.mx,-1,1)
            car.steering+=(steer-car.steering)*(.26 if abs(steer)>.1 else .42)
            target=throttle*(17 if throttle>=0 else 6)
            braking=target*car.speed<0
            limit=DT*(22 if braking else 7 if not throttle else 11)
            car.speed+=clamp(target-car.speed,-limit,limit)
            if abs(car.speed)<.04: car.speed=0
            old_angle=car.angle
            yaw_rate=clamp(car.speed*.31,-1.62,1.62)
            car.angle+=car.steering*yaw_rate*DT
            dx,dz=sin(car.angle)*car.speed*DT,-cos(car.angle)*car.speed*DT
            x,z=car.x,car.z
            slices=1+int(hypot(dx,dz)/.18)
            for _ in range(slices):
                tx,tz=x+dx/slices,z+dz/slices
                if (any(other is not car and hypot(other.x-tx,other.z-tz)<3.05 for other in self.vehicles.values())
                        or any(o.stage=="ground" and o.vehicle<0 and abs(o.y-car.y)<1.9
                               and hypot(o.x-tx,o.z-tz)<2.05 and hypot(o.x-tx,o.z-tz)<near(o,car)
                               for o in self.players.values())):
                    car.angle=old_angle
                    break
                if any(blocked(tx+sin(car.angle)*k,tz-cos(car.angle)*k,terrain(tx,tz),1.10)
                       for k in (-.96,0,.96)) or max(abs(tx),abs(tz))>LIMIT-2.1:
                    if (x,z)==(car.x,car.z): car.angle=old_angle
                    break
                x,z=tx,tz
            if hypot(x-car.x,z-car.z)<hypot(dx,dz)*.42:
                if abs(car.speed)>4:
                    self.emit("bump",p)
                car.speed=0
            car.x,car.z,car.y=x,z,terrain(x,z)
        side=-.42 if car.seats[0]==p.id else .42
        p.yaw=car.angle
        p.x,p.z,p.y=car.x+cos(car.angle)*side,car.z+sin(car.angle)*side,car.y+.14
        p.vx,p.vz=sin(car.angle)*car.speed,-cos(car.angle)*car.speed

    def hurt(self,p,amount,attacker=None,bypass=False):
        if p.stage=="out":
            return
        if p.knock:
            p.knock-=amount*.15
            if p.knock<=0:
                self.eliminate(p,attacker)
            return
        if not bypass:
            absorbed=min(p.armor,amount*.66)
            p.armor-=absorbed
            amount-=absorbed
        p.hp=max(0,p.hp-amount)
        p.healing=0
        if attacker:
            attacker.damage+=round(amount)
            self.emit("hit",p,source=attacker.id,amount=round(amount))
        if p.hp>0:
            return
        rescue=self.mode=="duo" and not p.once_knocked and any(
            mate.id!=p.id and mate.team==p.team and mate.stage!="out" and not mate.knock for mate in self.players.values())
        if rescue:
            if p.vehicle>=0:
                self.leave_buggy(p)
            p.knock=24.
            p.once_knocked=True
            self.emit("knock",p,source=attacker.id if attacker else None)
        else:
            self.eliminate(p,attacker)

    def eliminate(self,p,attacker=None):
        if p.stage=="out":
            return
        if p.vehicle>=0:
            self.leave_buggy(p)
        p.knock=p.hp=0
        p.stage="out"
        p.place=1+len({a.team for a in self.players.values() if a.stage!="out" and a.team!=p.team})
        for i,gun in enumerate(p.weapons):
            self.add_drop(gun.code,p.x-.4+i*.8,p.z,gun.clip+1,p.y)
        if p.med:
            self.add_drop("med",p.x,p.z+.5,height=p.y)
        if p.ammo:
            self.add_drop("ammo",p.x,p.z-.5,height=p.y)
        if attacker is not None:
            attacker.kills+=1
        self.emit("out",p,source=attacker.id if attacker else None)

    def shoot(self,p):
        gun=p.gun
        if not gun or p.reload or p.cooldown or p.healing:
            return
        stats=WEAPONS[gun.code]
        if not gun.clip:
            if p.ammo:
                p.reload=stats["reload"]
                self.emit("reload",p)
            return
        p.cooldown=stats["delay"]
        gun.clip-=1
        origin=(p.x,p.y+1.48,p.z)
        spread=stats["spread"]*(.65 if p.aim else 1.15)*(1.3 if p.run else 1)
        impacts={}
        ex,ey,ez=origin
        for i in range(6 if gun.code=="surge" else 1):
            ax=p.yaw+self.rng.uniform(-spread,spread)
            ay=p.pitch+self.rng.uniform(-spread,spread)
            d=stats["range"]*cos(ay)
            delta=(sin(ax)*d,sin(ay)*stats["range"],-cos(ax)*d)
            length=obstruction(origin,delta)
            # Terrain is only checked for the few samples along a shot.
            steps=max(2,int(length*stats["range"]/1.65))
            for step in range(1,steps+1):
                t=length*step/steps
                if terrain(origin[0]+delta[0]*t,origin[2]+delta[2]*t)>origin[1]+delta[1]*t:
                    length=t
                    break
            target=None
            critical=False
            for other in self.players.values():
                if other.id==p.id or other.team==p.team or other.stage=="out":
                    continue
                if other.stage=="plane" or near(p,other)>stats["range"]+1.5:
                    continue
                height=.65 if other.knock else 1.7
                body=Block(other.x,other.z,.74,.70,other.y+.12,other.y+height)
                hit=block_ray(origin,delta,body)
                if hit is not None and hit<length:
                    length=hit
                    target=other
                    critical=not other.knock and origin[1]+delta[1]*hit>other.y+1.39
            if i==0:
                ex,ey,ez=(a+b*length for a,b in zip(origin,delta))
            if target is not None:
                amount=stats["damage"]*(1.45 if critical else 1)*(1-.26*length)
                impacts[target.id]=impacts.get(target.id,0)+amount
        self.emit("fire",p,item=gun.code,end=[round(ex,2),round(ey,2),round(ez,2)])
        for pid,amount in impacts.items():
            self.hurt(self.players[pid],amount,attacker=p)

    def ground(self,p,actions):
        if p.knock:
            p.knock-=DT
            reviver=self.players.get(p.current_target) if p.stand>0 else None
            if reviver is not None and reviver.hp>0 and near(p,reviver)<2.2 and not reviver.knock and reviver.stage=="ground" and reviver.vehicle<0 and abs(reviver.y-p.y)<1.6 and obstruction((p.x,p.y+.65,p.z),(reviver.x-p.x,reviver.y-p.y,reviver.z-p.z))>=.96:
                p.stand-=DT
                if p.stand<=0:
                    p.knock=0
                    p.hp=36
                    p.current_target=None
                    self.emit("revived",p)
            else:
                p.stand=0
            if p.hp<=0 and p.knock<=0:
                self.eliminate(p)
                return
            actions.clear()
        if p.vehicle>=0:
            if "interact" in actions:
                self.leave_buggy(p)
            else:
                self.tick_buggy(p)
            return
        if "interact" in actions:
            self.interact(p)
            if p.vehicle>=0:
                return
        norm=max(1,hypot(p.mx,p.mz))
        base_speed=1.46 if p.knock else 7.5 if p.run and not p.aim and not p.healing else 4.95
        if p.aim:
            base_speed*=.63
        if p.healing:
            base_speed*=.48
        if terrain(p.x,p.z)<-.12:
            base_speed*=.7
        mx,mz=p.mx/norm,p.mz/norm
        p.vx=base_speed*(cos(p.yaw)*mx+sin(p.yaw)*mz)
        p.vz=base_speed*(sin(p.yaw)*mx-cos(p.yaw)*mz)
        if p.knock and p.stand:
            p.vx=p.vz=0
        old_x,old_z,old_y=p.x,p.z,p.y
        p.x,p.z=moving(p.x,p.z,p.y,p.vx*DT,p.vz*DT)
        for car in self.vehicles.values():
            if abs(p.y-car.y)>1.85 or near(p,car)>2.6: continue
            limit=min(0,car_clearance(car,old_x,old_z))
            if car_clearance(car,p.x,p.z)<limit:
                if car_clearance(car,p.x,old_z)>=limit: p.z=old_z
                elif car_clearance(car,old_x,p.z)>=limit: p.x=old_x
                else: p.x,p.z=old_x,old_z
        p.vx,p.vz=(p.x-old_x)/DT,(p.z-old_z)/DT
        floor=surface(p.x,p.z,old_y)
        if p.vy>=0 and "hop" in actions and p.y<=floor+.09 and not p.healing:
            p.vy=4.7
            self.emit("hop",p)
        p.vy=max(-15,p.vy-14*DT)
        p.y+=p.vy*DT
        if p.vy>0:
            limit=overhead(p.x,p.z,old_y)
            if p.y>limit: p.y,p.vy=limit,0
        if p.y<=floor:
            p.y,p.vy=floor,0
        if p.knock:
            return
        if "switch" in actions and len(p.weapons)>1:
            p.active=1-p.active
            p.reload=0
            p.cooldown=max(p.cooldown,.21)
            self.emit("switch",p)
        gun=p.gun
        if gun and "reload" in actions and not p.reload and p.ammo and gun.clip<WEAPONS[gun.code]["clip"]:
            p.reload=WEAPONS[gun.code]["reload"]
            self.emit("reload",p)
        if "heal" in actions and p.med and p.hp<MAX_HP and not p.healing:
            p.med-=1
            p.healing=2.65
            self.emit("med",p)
        if p.fire:
            if not p.bot or (p.current_target in self.players and self.can_see(p,self.players[p.current_target])):
                self.shoot(p)

    def update_zone(self):
        last=self.circles[-1]
        for start,end,x,z,r,xx,zz,rr,dps in self.circles:
            if self.time<=end:
                f=clamp((self.time-start)/(end-start),0,1)
                self.zone=(x+(xx-x)*f,z+(zz-z)*f,r+(rr-r)*f)
                self.next_zone=(xx,zz,rr)
                self.zone_clock=max(0,(start if f==0 else end)-self.time)
                self.zone_dps=dps if self.time>FLIGHT else 0
                return
        xx,zz,r=last[5:8]
        r*=1-clamp((self.time-last[1])/17,0,1)
        self.next_zone=(xx,zz,0.0)
        self.zone=(xx,zz,r)
        self.zone_clock=max(0,self.last_surge-self.time)
        self.zone_dps=last[-1]+7

    @staticmethod
    def can_see(p,o):
        if o.stage!="ground" or o.team==p.team:return False
        dx,dz=o.x-p.x,o.z-p.z
        distance=hypot(dx,dz)
        if distance>30 or (distance>3 and dx*sin(p.yaw)-dz*cos(p.yaw)<distance*.28):
            return False
        y=p.y+1.48
        dy=o.y+(.46 if o.knock else 1.32)-y
        if obstruction((p.x,y,p.z),(dx,dy,dz))<1:return False
        steps=int(distance/.85)+1
        for i in range(1,steps):
            t=i/steps
            if terrain(p.x+dx*t,p.z+dz*t)>y+dy*t:return False
        return True

    def ai(self,p):
        if p.stage=="plane":
            if self.time>=p.jump_time:
                p.moves.add("jump")
            return
        if p.stage in ("fall","chute"):
            if p.target is None:
                nearby=sorted(BUILDINGS,key=lambda b: hypot(b.x-p.x,b.z-p.z))[:6]
                b=self.rng.choice(nearby)
                p.target=(b.x,b.z-b.d/2-2.55)
            tx,tz=p.target
            p.yaw=atan2(tx-p.x,p.z-tz)
            p.mx=0
            p.mz=min(1,hypot(tx-p.x,tz-p.z)/2.7)
            return
        if p.knock:
            p.mx,p.mz=0,0
            return
        p.fire=False
        if p.helping:
            p.mx=p.mz=0
            return
        if self.time>=p.ai_at:
            p.ai_at=self.time+self.rng.uniform(.42,.73)
            if p.last_progress and not p.healing and hypot(p.x-p.last_progress[0],p.z-p.last_progress[1])<.19:
                p.stuck+=1
                p.route.clear()
                p.bypass_until=self.time+1.25
            else:
                p.stuck=0
            p.last_progress=(p.x,p.z)
            # A pickup inside a house can have the same XZ as a bot on the roof.
            for house in HOUSES.query(p.x,p.z,p.x,p.z):
                if (abs(p.x-house.x)<=house.w/2+.46 and abs(p.z-house.z)<=house.d/2+.46
                        and p.y>=house.y+house.height-.1):
                    edge=house.z+(house.d/2+1.6)*(1 if p.z>=house.z else -1)
                    p.route=[(p.x,edge)]
                    p.route_goal=None
                    p.mx,p.mz=0,1
                    p.yaw=pi if edge>p.z else 0
                    p.current_target=None
                    return
            target=self.nearest(p)
            if target and target[0]=="revive":
                mate=self.players[target[1]]
                if not mate.stand:
                    p.moves.add("interact")
                p.mx=p.mz=0
                return
            if p.current_target and self.time-p.focus_since>6:
                p.rest_until=self.time+self.rng.uniform(1.1,2.1)
            visible=None
            if self.time>=p.rest_until:
                candidates=sorted(self.players.values(),key=lambda o:near(p,o)+(4 if o.knock else 0))
                visible=next((o for o in candidates if self.can_see(p,o)),None)
            if visible and visible.id!=p.current_target:
                p.focus_since=self.time
                p.reaction=self.time+self.rng.uniform(.39,.76)
            p.current_target=visible.id if visible else None
            if p.ammo and p.gun and p.gun.clip<=2:
                p.moves.add("reload")
            if p.med and p.hp<MAX_HP*.54:
                p.moves.add("heal")
            z_x,z_z,r=self.zone
            ring=hypot(p.x-z_x,p.z-z_z)>=r-5
            mate=next((o for o in self.players.values() if o.team==p.team and o.knock and not o.stand),None)
            if mate and near(p,mate)<38 and (not ring or near(p,mate)<6):
                end=(mate.x,mate.z)
                p.current_target=None
            elif ring or self.time>FLIGHT+92 and r<45:
                end=(self.next_zone[0]+self.rng.uniform(-4,4),self.next_zone[1]+self.rng.uniform(-4,4))
            elif visible is not None and p.gun:
                # Choose a local position instead of tracking a remote player.
                end=(p.x+self.rng.uniform(-3,3),p.z+self.rng.uniform(-3,3))

            else:
                desired=[d for d in self.drops.values() if (d.kind in WEAPONS and not p.gun)
                         or (d.kind in ("armor","heavy") and p.armor<31) or (d.kind=="med" and p.med<2)
                         or (d.kind=="ammo" and p.ammo<25)]
                nearby=sorted(desired,key=lambda d:near(p,d))[:3]
                if nearby:
                    prize=nearby[min(int(p.stuck),len(nearby)-1)]
                    end=(prize.x,prize.z)
                else:
                    end=(z_x+self.rng.uniform(-r*.37,r*.37),z_z+self.rng.uniform(-r*.37,r*.37))
            self.set_bot_course(p,end)
        target=self.players.get(p.current_target)
        if target and not self.can_see(p,target):
            p.current_target=None
            target=None
            p.route.clear()
            p.route_goal=None
        usable=self.nearest(p) if self.tick%4==0 else None
        if usable and usable[0]=="supply":
            drop=self.drops[usable[1]]
            if (drop.kind in WEAPONS and not p.gun or drop.kind=="ammo" and p.ammo<100 or
                drop.kind=="med" and p.med<3 or drop.kind in ("armor","heavy") and p.armor<44):
                p.moves.add("interact")
        while p.route and hypot(p.route[0][0]-p.x,p.route[0][1]-p.z)<.31:
            p.route.pop(0)
        if p.route:
            tx,tz=p.route[0]
            p.mz=.90
            p.yaw=atan2(tx-p.x,p.z-tz)
            p.mx=0
        else:
            p.mx=p.mz=0
        if p.stuck>=2 and self.time<p.bypass_until:
            p.mx=1 if (int(p.jump_time)+int(p.stuck)//2)%2 else -1
            p.mz=-.35
        p.pitch=0
        if self.time>=p.bypass_until and hypot(p.x-self.zone[0],p.z-self.zone[1])<self.zone[2] and target is not None and p.gun and target.stage=="ground" and self.time>=p.reaction:
            distance=near(p,target)
            if distance<30:
                p.yaw=atan2(target.x-p.x,p.z-target.z)+self.rng.uniform(-.046,.046)
                p.pitch=atan2(target.y-p.y-(.98 if target.knock else .16),distance)
                p.mz=.18 if distance>9 else -.13
                p.mx=.28 if int(self.time*2+p.jump_time)%2 else -.28
                p.fire=self.rng.random()<.54
        p.run=not p.fire

    def set_bot_course(self,p,target):
        if p.route and p.route_goal and hypot(target[0]-p.route_goal[0],target[1]-p.route_goal[1])<2:
            return
        p.route_goal=target
        cars=[c for c in self.vehicles.values() if near(p,c)<12]
        if not cars and walkable((p.x,p.z),target):
            p.route=[target]
        else:
            p.route=path_to((p.x,p.z),target,cars)

    def advance(self):
        if self.phase=="finished":
            return
        self.tick+=1
        self.time=self.tick*DT
        if self.time>=FLIGHT:
            self.phase="ground"
        self.plane=self.plane_position()
        self.update_zone()
        helpers={o.current_target for o in self.players.values() if o.knock and o.stand>0}
        for actor in self.players.values():
            actor.helping=actor.id in helpers
        for p in self.players.values():
            if p.stage=="out":
                continue
            if p.bot:
                self.ai(p)
            elif self.time-p.last>.33:
                p.mx=p.mz=0
                p.fire=p.run=False
            actions,p.moves=p.moves,set()
            if p.stage in ("plane","fall","chute"):
                self.tick_air(p,actions)
                continue
            p.cooldown=max(0,p.cooldown-DT)
            gun=p.gun
            if p.reload:
                p.reload=max(0,p.reload-DT)
                if not p.reload and gun:
                    amount=min(p.ammo,WEAPONS[gun.code]["clip"]-gun.clip)
                    p.ammo-=amount
                    gun.clip+=amount
                    self.emit("reloaded",p)
            if p.healing:
                p.healing=max(0,p.healing-DT)
                if not p.healing:
                    p.hp=min(MAX_HP,p.hp+43)
                    self.emit("healed",p)
            self.ground(p,actions)
            dist=hypot(p.x-self.zone[0],p.z-self.zone[1])
            if dist>self.zone[2] and self.time>FLIGHT+6:
                self.hurt(p,self.zone_dps*DT,bypass=True)
        alive={p.team for p in self.players.values() if p.stage!="out"}
        if len(alive)<=1:
            self.finish(next(iter(alive),None))
        elif self.time>=self.last_surge:
            finalists=sorted((p for p in self.players.values() if p.stage!="out"),
                             key=lambda p:(p.hp+p.armor,-hypot(p.x-self.zone[0],p.z-self.zone[1])),reverse=True)
            team=finalists[0].team
            for actor in finalists:
                if actor.team!=team:
                    self.eliminate(actor)
            self.finish(team,"Зона закрылась")

    def personal(self,p):
        target=self.nearest(p) if self.phase!="finished" else None
        hint=None
        if target:
            tag,value=target
            hint=self.drops[value].kind if tag=="supply" else tag
        return {"armorMax":p.armor_max,"ammo":p.ammo,"med":p.med,"hint":hint,"reload":round(p.reload,2),
                "healing":round(p.healing,2),"stand":round(p.stand,2),"damage":p.damage,"active":p.active,
                "weapons":[[g.code,g.clip] for g in p.weapons]}

    def snapshot(self):
        return {"phase":self.phase,"tick":self.tick,"time":round(self.time,2),"plane":[round(v,3) for v in self.plane],
                "route":self.route,"flightDuration":FLIGHT,"zone":[round(v,2) for v in self.zone],"next":[round(v,2) for v in self.next_zone],
                "timer":round(self.zone_clock,1),"winner":self.winner,"reason":self.reason,
                "alive":sum(p.stage!="out" for p in self.players.values()),
                "players":[p.public() for p in self.players.values()],"cars":[c.data() for c in self.vehicles.values()],
                "events":list(self.events)[-18:]}

    def for_player(self,public,pid):
        p=self.players.get(pid)
        if p is None:
            return {**public,"personal":None,"drops":[]}
        p_view=p
        if p.stage=="out":
            targets=[a for a in self.players.values() if a.stage!="out"]
            if targets:
                p_view=min(targets,key=lambda a:(a.team!=p.team,near(a,p)))
        close=sorted((d for d in self.drops.values() if near(d,p_view)<40),key=lambda d:near(d,p_view))[:39]
        return {**public,"personal":self.personal(p),"view":p_view.id,"drops":[d.data() for d in close]}
