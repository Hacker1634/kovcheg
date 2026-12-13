"""The original island: shared terrain, districts and collision surfaces."""
from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass
from functools import lru_cache
from itertools import chain
from math import atan2, pi, cos, exp, floor, hypot, sin
from random import Random

LIMIT = 96
STEP = 3
GRID = 2 * LIMIT // STEP + 1
POI = (
    ("Маяк", -66, 49, 18),
    ("Квартал", -9, 16, 36),
    ("Порт", 62, 32, 21),
    ("Радар", -53, -57, 19),
    ("Теплицы", 48, -48, 21),
)
ROADS = (
    (-79, 22, 78, 22, 5.6), (-57, -69, -57, 55, 4.6),
    (45, -64, 45, 42, 5.2), (-16, -16, -16, 57, 5.5),
    (-61, -37, 68, -37, 4.7), (-74, 51, -55, 51, 3.6),
    (-38, 5, 32, 5, 4.1), (-39, 39, 31, 39, 4.1),
    (25, -9, 25, 51, 4.1), (65, 15, 65, 50, 4.1),
)
PALETTES = (
    ("#d7c7a8", "#5b433d", "stucco"),
    ("#c7d1cf", "#485965", "stucco"),
    ("#aab7a0", "#435150", "timber"),
    ("#cfb1a1", "#6d413a", "stucco"),
    ("#bac9c3", "#536168", "metal"),
    ("#d4cec1", "#585c53", "metal"),
)


@dataclass(frozen=True, slots=True)
class Block:
    x: float
    z: float
    w: float
    d: float
    lo: float
    hi: float

    def wire(self):
        return [round(v, 3) for v in (self.x, self.z, self.w, self.d, self.lo, self.hi)]


@dataclass(frozen=True, slots=True)
class Building:
    x: float
    z: float
    w: float
    d: float
    y: float
    height: float
    roof: float
    palette: int
    door: int

    def wire(self):
        return [round(v, 3) for v in (self.x, self.z, self.w, self.d, self.y, self.height,
                                      self.roof, self.palette, self.door)]

    def ceiling(self, x):
        return self.y + self.height + self.roof * max(0, 1 - abs(x-self.x)/(self.w/2+.21))


def clamp(value, minimum, maximum):
    return min(max(value, minimum), maximum)


def _road_distance(x, z, road):
    x0,z0,x1,z1,width = road
    dx,dz=x1-x0,z1-z0
    t=clamp(((x-x0)*dx+(z-z0)*dz)/(dx*dx+dz*dz),0,1)
    return hypot(x-x0-t*dx,z-z0-t*dz)-width/2


def _height_at_origin(x, z):
    hills = 1.4 * sin(.047*x+.9) * cos(.053*z)
    hills += 3.8 * exp(-((x+24)**2 + (z+58)**2)/930)
    hills += 2.1 * exp(-((x-59)**2 + (z+74)**2)/390)
    hills += .42 * (sin(.18*x+.12*z) + cos(.11*z-.17*x))
    factor = min([clamp((hypot(x-px,z-pz)-r*.64)/11,0,1) for _,px,pz,r in POI]
                 + [clamp(_road_distance(x,z,road)/7,0,1) for road in ROADS])
    edge=max(abs(x),abs(z))+.95*sin(x*.129+z*.08)+1.8*cos(z*.145-x*.032)
    shore=clamp((edge-81)/15,0,1)
    land=max(.10,.60+hills*factor)
    return round(land*(1-shore*.76)-1.13*shore*shore,3)


HEIGHTS = tuple(_height_at_origin(ix*STEP-LIMIT, iz*STEP-LIMIT)
                for iz in range(GRID) for ix in range(GRID))


def terrain(x, z):
    tx,tz=clamp((x+LIMIT)/STEP,0,GRID-1.00001),clamp((z+LIMIT)/STEP,0,GRID-1.00001)
    ix,iz=floor(tx),floor(tz)
    u,v=tx-ix,tz-iz
    k=iz*GRID+ix
    a,b,c,d=HEIGHTS[k],HEIGHTS[k+1],HEIGHTS[k+GRID],HEIGHTS[k+GRID+1]
    # The client uses the same diagonal for each triangle.
    if u+v <= 1:
        return a+(b-a)*u+(c-a)*v
    return d+(c-d)*(1-u)+(b-d)*(1-v)


def _building_wall_rows(b):
    x,z,w,d,y,h,door=b.x,b.z,b.w,b.d,b.y,b.height,b.door
    thickness=.25
    # Two opposite doorways. That gives every interior a second way out.
    opening=2.9 if w>8 else 2.6
    for sign in (-1,1):
        zz=z+sign*d/2
        mid=x+door*.24
        for a,e in ((x-w/2,mid-opening/2),(mid+opening/2,x+w/2)):
            m=(a+e)/2
            span=min(.94,(e-a)*.43)
            left,right=m-span/2,m+span/2
            yield Block((a+left)/2,zz,left-a,thickness,y,y+h)
            yield Block((right+e)/2,zz,e-right,thickness,y,y+h)
            yield Block(m,zz,span,thickness,y,y+1.12)
            yield Block(m,zz,span,thickness,y+2.05,y+h)
        yield Block(mid,zz,opening,thickness,y+2.38,y+h)
        # The long walls have two low sills and open windows with solid piers.
        xx=x+sign*w/2
        span=min(1.56,d*.18)
        start=z-d/2
        for center in (z-d*.23,z+d*.23):
            left,right=center-span/2,center+span/2
            yield Block(xx,(start+left)/2,thickness,left-start,y,y+h)
            yield Block(xx,center,thickness,span,y,y+1.02)
            yield Block(xx,center,thickness,span,y+2.14,y+h)
            start=right
        end=z+d/2
        yield Block(xx,(start+end)/2,thickness,end-start,y,y+h)


def _structures():
    rng=Random(80073)
    bld=[]
    def add(x,z,w,d,h,roof,palette):
        bld.append(Building(x,z,w,d,terrain(x,z)+.02,h,roof,palette,rng.randrange(-1,2)))
    for row,z in enumerate((-10,12,31,48)):
        for col,x in enumerate((-33,-24,-8,4,16,32)):
            if (row,col) in ((0,0),(3,3),(1,5)):
                continue
            w,d=rng.uniform(5.4,7.6),rng.uniform(6.0,9.7)
            add(x,z,w,d,rng.uniform(3.1,4.65),rng.uniform(.90,1.53),rng.randrange(4))
    for x,z,w,d in ((57,11,10,12),(73,13,12,13),(56,33,13,15),(74,35,12,14),(56,51,12,9),(72,53,9,10)):
        add(x,z,w,d,4.45,.9,4+rng.randrange(2))
    for x,z in ((-71,46),(-69,61),(-79,61),(-43,54),(-66,-56),(-44,-64),
                (-44,-48),(-62,-72),(-70,-29),(-75,5),(40,-58),(55,-58),
                (51,-45),(65,-45),(57,-29),(32,-69),(-20,74),(8,73)):
        add(x,z,rng.uniform(5.8,8.0),rng.uniform(6.0,8.8),rng.uniform(2.95,3.95),1.18,rng.randrange(6))
    return tuple(bld)


BUILDINGS=_structures()
WALLS=tuple(chain.from_iterable(_building_wall_rows(b) for b in BUILDINGS))
CRATES=tuple(
    (b.x + (-1 if i%2 else 1)*b.w*.28,b.z + b.d*.23,b.y,
     .95 if b.palette<4 else 1.55,.75 if b.palette<4 else 1.2,
     .70 if b.palette<4 else 1.34,b.palette)
    for i,b in enumerate(BUILDINGS)
)
LANDMARKS=(
    (-72,50,2.0,2.0,7.6,0), (-53,-58,2.4,2.4,5.1,1),
    (76,26,2.5,2.5,8.2,2), (7,13,1.7,1.7,4.0,3),
)
PROPS=tuple(Block(x,z,w,d,y,y+h) for x,z,y,w,d,h,_ in CRATES)
PROPS+=tuple(Block(x,z,w,d,terrain(x,z),terrain(x,z)+h) for x,z,w,d,h,_ in LANDMARKS)
CARS=((-28,20),(-62,24),(42,-38),(54,22),(74,47),(-57,-39),(18,40))


class Spatial:
    def __init__(self, objects, cell=6):
        self.cell=cell
        self.pack=defaultdict(list)
        for o in objects:
            for iz in range(floor((o.z-o.d/2)/cell),floor((o.z+o.d/2)/cell)+1):
                for ix in range(floor((o.x-o.w/2)/cell),floor((o.x+o.w/2)/cell)+1):
                    self.pack[ix,iz].append(o)

    def query(self,x,z,ex,ez):
        cell=self.cell
        seen=set()
        for iz in range(floor(min(z,ez)/cell),floor(max(z,ez)/cell)+1):
            for ix in range(floor(min(x,ex)/cell),floor(max(x,ex)/cell)+1):
                for ob in self.pack.get((ix,iz),()):
                    if ob not in seen:
                        seen.add(ob)
                        yield ob


def scenery():
    """One placement list for the renderer, navigation and physics."""
    rng = Random(74201)
    trees, stones, poles, benches = [], [], [], []
    bounds = []
    def clear(x,z,margin):
        return (terrain(x,z) > .05
                and all(abs(x-b.x)>b.w/2+margin or abs(z-b.z)>b.d/2+margin for b in BUILDINGS)
                and all(hypot(x-a,z-b)>2.25+margin for a,b in CARS)
                and all(abs(x-b.x)>b.w/2+margin or abs(z-b.z)>b.d/2+margin for b in bounds+list(PROPS[-4:])))
    for road,(x,z,xx,zz,width) in enumerate(ROADS):
        length=hypot(xx-x,zz-z)
        count=int(length/19)
        for i in range(1,count):
            side=1 if (i+road)%2 else -1
            ox,oz=(zz-z)/length*side,(x-xx)/length*side
            px=x+(xx-x)*i/count+ox*(width/2+1.24)
            pz=z+(zz-z)*i/count+oz*(width/2+1.24)
            if not clear(px,pz,1.45): continue
            yaw=atan2(ox,oz)+pi
            y=terrain(px,pz)
            poles.append((px,y,pz,yaw))
            bounds.append(Block(px,pz,.21,.21,y-.08,y+4.56))
            bx,bz=px+ox*1.03+(xx-x)/length*3.3,pz+oz*1.03+(zz-z)/length*3.3
            if i%3==1 and clear(bx,bz,1.45):
                y=terrain(bx,bz)
                benches.append((bx,y,bz,yaw))
                bounds.append(Block(bx,bz,1.9*abs(oz)+.71*abs(ox),1.9*abs(ox)+.71*abs(oz),y-.08,y+.89))
    for _ in range(1400):
        x,z=rng.uniform(-92,92),rng.uniform(-92,92)
        if any(_road_distance(x,z,r)<1.55 for r in ROADS) or not clear(x,z,1.7): continue
        y=terrain(x,z)
        if len(trees)<175 and rng.random()<.58:
            h=rng.uniform(2.3,7.7)
            trees.append((x,z,y,h,rng.random()*2*pi))
            bounds.append(Block(x,z,h*.147,h*.147,y-.1,y+h*.74))
        elif len(stones)<95:
            h=rng.uniform(.37,1.09)
            stones.append((x,z,y,h,rng.random()*2*pi))
            bounds.append(Block(x,z,h*1.92,h*1.92,y-.1,y+h*.77))
        if len(trees)==175 and len(stones)==95: break
    return dict(trees=trees,stones=stones,poles=poles,benches=benches),tuple(bounds)


SCENERY,DETAILS=scenery()
SOLIDS=Spatial(WALLS+PROPS+DETAILS)
SUPPORTS=Spatial(PROPS+DETAILS)
HOUSES=Spatial(BUILDINGS)


def block_ray(origin, direction, bound, padding=0):
    near,far=0.0,1.0
    for p,d,c,r in zip(origin,direction,(bound.x,(bound.lo+bound.hi)/2,bound.z),
                        (bound.w/2+padding,(bound.hi-bound.lo)/2+padding,bound.d/2+padding)):
        if abs(d)<1e-8:
            if abs(p-c)>r:
                return None
        else:
            a,b=sorted(((c-r-p)/d,(c+r-p)/d))
            near,far=max(a,near),min(b,far)
            if near>far:
                return None
    return near


def obstruction(origin, delta):
    x,y,z=origin
    dx,dy,dz=delta
    best=1.0
    for solid in SOLIDS.query(x,z,x+dx,z+dz):
        hit=block_ray(origin,delta,solid)
        if hit is not None:
            best=min(best,hit)
    # Do not hit things on the other side of a closed pitched roof.
    if abs(dy)>.0001 or abs(dx)>.0001:
        for house in HOUSES.query(x,z,x+dx,z+dz):
            for side in (-1,1):
                slope=house.roof*2/house.w*-side
                den=dy-slope*dx
                if abs(den)<.0001:
                    continue
                t=(house.y+house.height+house.roof+slope*(x-house.x)-y)/den
                if not .002<t<best:
                    continue
                xx,zz=x+dx*t,z+dz*t
                if 0<=side*(xx-house.x)<=house.w/2 and abs(zz-house.z)<=house.d/2:
                    best=t
    return best


def blocked(x,z,y,r=.32):
    for ob in SOLIDS.query(x-r,z-r,x+r,z+r):
        if ob.lo>=y+1.77 or ob.hi<=y+.035:
            continue
        dx=max(0,abs(x-ob.x)-ob.w/2)
        dz=max(0,abs(z-ob.z)-ob.d/2)
        if dx*dx+dz*dz<r*r:
            return True
    return False


def moving(x,z,y,dx,dz,r=.32):
    # Subdivide diagonal motion so narrow posts cannot be skipped.
    count=1+int(hypot(dx,dz)/.21)
    edge=LIMIT-r-.03
    for _ in range(count):
        tx=clamp(x+dx/count,-edge,edge)
        tz=clamp(z+dz/count,-edge,edge)
        if not blocked(tx,z,y,r): x=tx
        if not blocked(x,tz,y,r): z=tz
    return x,z


def surface(x,z,from_y):
    base=terrain(x,z)
    for b in HOUSES.query(x,z,x,z):
        if abs(x-b.x)<=b.w/2+.21 and abs(z-b.z)<=b.d/2+.26:
            roof=b.ceiling(x)
            base=max(base,roof if roof<=from_y+.30 else b.y)
    for ob in SUPPORTS.query(x,z,x,z):
        if ob.hi<=from_y+.04 and abs(x-ob.x)<=ob.w/2 and abs(z-ob.z)<=ob.d/2:
            base=max(base,ob.hi)
    return base


def overhead(x,z,y,r=.32):
    limit=float("inf")
    for ob in SOLIDS.query(x-r,z-r,x+r,z+r):
        if ob.lo>=y+1.769 and abs(x-ob.x)<ob.w/2+r and abs(z-ob.z)<ob.d/2+r:
            limit=min(limit,ob.lo-1.77)
    return limit


@lru_cache(maxsize=1)
def world_payload():
    return {
        "boundary":LIMIT, "step":STEP, "grid":GRID, "heights":HEIGHTS,
        "sites":POI, "roads":ROADS, "houses":[b.wire() for b in BUILDINGS],
        "walls":[w.wire()+[b.palette] for b in BUILDINGS for w in _building_wall_rows(b)], "crates":CRATES, "landmarks":LANDMARKS,
        "palette":PALETTES, "scenery":SCENERY, "objects":[b.wire() for b in PROPS+DETAILS],
    }
