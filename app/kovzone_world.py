"""The original island: shared terrain, districts and collision surfaces."""
from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass
from functools import lru_cache
from itertools import chain
from math import atan2, pi, cos, exp, floor, hypot, sin
from random import Random

LIMIT = 144
STEP = 3
GRID = 2 * LIMIT // STEP + 1
# Main roads follow the terraces. Buildable plots are levelled before sampling.
POI = (
    ("Маяк",-106,83,22), ("Старый город",-11,18,37), ("Док №7",99,29,30),
    ("Обсерватория",-86,-80,24), ("Оранжереи",69,-61,24),
    ("Лесопилка",-103,-8,24), ("Карьер",2,-99,25),
    ("Ривьера",17,98,27), ("Депо",94,92,21), ("Выселки",-49,54,17),
)
ROADS = (
    (-116,22,121,22,5.6),(-73,-98,-73,94,5), (46,-96,46,99,5.2),
    (-16,-28,-16,108,5.5),(-106,-37,108,-37,4.7),(-120,74,-73,74,4.5),
    (-45,5,39,5,4.1),(-73,39,46,39,4.1),(25,-18,25,55,4.1),(98,-55,98,60,5),
    (-73,-96,46,-96,4.6),(-106,-37,-106,22,4),(-16,88,111,88,5.1),
    (64,-37,64,-83,4.5),(46,58,98,58,4.8),(87,58,87,111,4.5),
    (-73,-54,-106,-54,4),(-46,39,-46,71,3.8),(7,-37,7,-96,4.1),
    (-16,109,46,109,4),(-90,74,-90,105,4),(-38,-37,-38,5,4.5),
)
# wall, roof, finish
PALETTES = (
    ("#f0d7b6","#a75034","stucco"),("#c0d0d5","#435877","stucco"),
    ("#a98159","#3b5354","timber"),("#d49070","#854335","stucco"),
    ("#779eaa","#324958","metal"),("#d4c6a9","#765043","metal"),
    ("#b86551","#423f43","brick"),("#e2ebe5","#4f9fa2","glass"),
    ("#e5e9e9","#54789f","ceramic"),("#7a4835","#505760","timber"),
    ("#adb2b8","#393f4a","concrete"),("#c9a477","#684738","brick"),
)
# x, z, width, depth, eaves, ridge rise, material
PLOTS = (
    # Old town: shops, town hall, workshop and residential lanes
    (-26,-12,9,10,5.6,1.3,6),(-7,-9,6,9,3.3,1.9,0),(4,-11,11,12,4.4,0,1),
    (16,-7,7,8,3.4,1.6,3),(34,-9,10,15,4.6,.65,11),
    (-32,13,7,8,3.5,1.3,3),(-23,13,6,9,4.1,0,1),(-7,13,8,8,3.8,1.7,0),
    (12,13,12,9,6.6,.85,6),(33,12,8,7,3.8,0,0),
    (-28,30,12,9,4.7,.8,11),(-8,31,7,8,3.2,1.8,2),(4,31,9,8,4.2,0,3),
    (17,31,6,9,3.5,1.6,1),(34,31,10,8,3.6,.9,6),
    # Hamlet and sawmill
    (-59,51,10,10,3.6,2.4,2),(-34,55,8,12,3.5,2.5,9),(-56,65,6,8,3,1.8,9),
    (-117,-18,10,17,5.8,1.6,9),(-91,-19,16,10,4.5,1.7,2),(-95,8,8,11,3.3,2,9),
    (-117,8,11,7,4,.5,5),
    # Lighthouse, radar campus
    (-111,87,9,11,3.4,2.2,8),(-99,99,8,10,3,1.9,0),(-100,63,7,8,4,0,8),
    (-96,-78,11,13,4.8,0,10),(-83,-63,9,9,3.6,.6,4),(-84,-92,8,10,3.6,0,10),
    # Glass growing houses and boiler house
    (54,-61,9,22,3.2,1.8,7),(76,-62,12,25,3.9,2,7),(90,-53,7,14,3.1,1.4,7),
    (74,-84,11,8,4.8,1,6),(55,-43,8,5,3.4,0,5),
    # Quarry
    (-9,-111,14,12,5,0,10),(19,-84,12,13,4.3,.7,5),(-7,-76,8,9,3.5,0,4),
    # Container terminal
    (81,10,18,13,5.4,1.3,4),(111,9,13,14,4.2,0,10),
    (79,40,13,21,5.9,.85,5),(111,48,13,10,3.6,0,4),(109,-12,9,11,4,1,6),
    # South coast
    (-5,99,9,10,4,0,8),(9,98,8,9,3.2,1,1),(36,99,11,11,5,0,8),
    (20,78,16,9,4.6,1.6,0),(3,77,8,9,3.6,0,8),(28,119,8,8,3.3,1.6,8),
    # Rail depot
    (103,75,20,13,6,1.5,6),(76,77,12,10,4.8,1,11),(75,102,12,15,5,1.5,4),
    (99,103,10,10,3.3,0,6),
    # Outlying cabins
    (-48,-24,8,11,3.5,2,2),(-49,-67,7,12,3.8,2.4,9),(28,-27,8,10,3.7,1.7,0),
    (58,10,8,9,3.4,0,10),(-37,95,9,12,3.2,1.7,2),(-29,72,8,11,3.7,2.3,9),
    (107,-73,8,11,3.4,2.1,2),(33,-109,10,12,3.6,1,5),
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


def _smooth(t):
    t = clamp(t, 0, 1)
    return t*t*(3-2*t)


def _relief(x,z):
    ridge=10.4*exp(-((x+87)**2+(z+80)**2)/1850)
    dunes=5.8*exp(-((x+56)**2+(z-88)**2)/930)
    knoll=6.9*exp(-((x-69)**2+(z+14)**2)/260)
    rim=hypot(x*.88,z+103)
    quarry=5.7*exp(-((rim-30)/10)**2)
    return .64+ridge+dunes+knoll+quarry


def _height_at_origin(x,z):
    rough=.95*sin(.079*x+.9)*cos(.083*z)+.44*sin(.18*x+.12*z)+.3*cos(.14*z-.11*x)
    factor=min(_smooth(_road_distance(x,z,r)/7) for r in ROADS)
    land=max(.19,_relief(x,z)+rough*factor)
    # Quays and the boulevard are flat. Other districts sit on different terraces.
    # Nearest foundations take precedence at shared borders.
    weight=total=blend=0.
    for cx,cz,w,d,*_ in PLOTS:
        gap=max(abs(x-cx)-w/2,abs(z-cz)-d/2)
        if gap<12:
            f=_smooth((12-gap)/8)
            strength=f**6/max(.2,gap-2.8)**2
            weight+=strength
            total+=_relief(cx,cz)*strength
            blend=max(blend,f)
    if weight:
        land+=(total/weight-land)*blend
    edge=max(abs(x),abs(z))+.65*sin(x*.129+z*.08)+2.4*cos(z*.145-x*.032)
    edge+=12*exp(-((x-132)**2+(z+44)**2)/600)+14*exp(-((x+56)**2+(z-137)**2)/450)
    beach=_smooth((edge-124)/19)
    return round(land*(1-beach)-1.48*beach,3)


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
    return tuple(Building(x,z,w,d,terrain(x,z)+.02,h,r,p,rng.randrange(-1,2))
                 for x,z,w,d,h,r,p in PLOTS)


BUILDINGS=_structures()
WALLS=tuple(chain.from_iterable(_building_wall_rows(b) for b in BUILDINGS))
CRATES=tuple(
    (b.x + (-1 if i%2 else 1)*b.w*.28,b.z + b.d*.23,b.y,
     .95 if b.palette<4 else 1.55,.75 if b.palette<4 else 1.2,
     .70 if b.palette<4 else 1.34,b.palette)
    for i,b in enumerate(BUILDINGS)
)
LANDMARKS=(
    (-101,85,2.6,2.6,11.8,0), (-83,-78,3.5,3.5,6.6,1),
    (118,31,2.5,2.5,8.2,2), (1,14,2,2,5.7,3),
)
# Each freestanding prop is shared by the client, navigation and collisions.
def _fixtures():
    rows=[]
    def place(kind,x,z,w,d,h,tone):
        rows.append((kind,x,z,w,d,h,terrain(x,z),tone))
    for i,(x,z) in enumerate(((84,26),(91,27),(92,38),(91,47),(105,30),(105,37),(112,37),(119,41),
                              (21,-108),(25,-108),(14,-105),(109,97),(110,105))):
        place('freight',x,z,2.55,6.2,4.9 if i in (0,5,9) else 2.45,i%4)
    for i,(x,z) in enumerate(((-116,-4),(-112,1),(-95,-8),(-87,-8),(-87,0),(-115,16))):
        place('logs',x,z,5.6,1.9,1.65,i%2)
    for i,(x,z) in enumerate(((-21,-98),(-20,-106),(-13,-89),(-5,-87),(16,-117),(28,-83))):
        place('stone',x,z,4.4,3.8,2+i%3,i%3)
    for x,z in ((-1,11),(2,9),(18,97),(27,96),(55,-78),(82,92)):
        place('stall',x,z,3.1,1.45,2.6,int(x)%3)
    for x,z in ((54,-82),(59,-82),(84,102),(-96,-66),(-90,-66)):
        place('tank',x,z,2.9,2.9,5,0)
    for x,z in ((66,66),(74,66),(104,114),(113,114)):
        place('coach',x,z,7.7,2.7,3.25,0)
    return tuple(rows)


FIXTURES=_fixtures()
PROPS=tuple(Block(x,z,w,d,y,y+h) for x,z,y,w,d,h,_ in CRATES)
PROPS+=tuple(Block(x,z,w,d,y,y+h) for _,x,z,w,d,h,y,_ in FIXTURES)
PROPS+=tuple(Block(x,z,w,d,terrain(x,z),terrain(x,z)+h) for x,z,w,d,h,_ in LANDMARKS)
CARS=((-28,22),(-72,27),(46,-38),(54,22),(98,47),(-73,-39),(18,39),
      (-90,74),(87,88),(7,-96),(-106,-29),(64,-53),(29,109))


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
                and all(abs(x-b.x-b.door*.24)>1.55+margin or abs(z-b.z)>b.d/2+3.1+margin for b in BUILDINGS)
                and all(hypot(x-a,z-b)>2.25+margin for a,b in CARS)
                and all(abs(x-b.x)>b.w/2+margin or abs(z-b.z)>b.d/2+margin for b in bounds+list(PROPS[len(CRATES):])))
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
    for _ in range(2200):
        x,z=rng.uniform(-132,132),rng.uniform(-132,132)
        if any(_road_distance(x,z,r)<1.55 for r in ROADS) or not clear(x,z,1.7): continue
        y=terrain(x,z)
        if len(trees)<345 and rng.random()<.58:
            h=rng.uniform(2.3,7.7)
            trees.append((x,z,y,h,rng.random()*2*pi))
            bounds.append(Block(x,z,h*.147,h*.147,y-.1,y+h*.74))
        elif len(stones)<180:
            h=rng.uniform(.37,1.09)
            stones.append((x,z,y,h,rng.random()*2*pi))
            bounds.append(Block(x,z,h*1.92,h*1.92,y-.1,y+h*.77))
        if len(trees)==345 and len(stones)==180: break
    return dict(trees=trees,stones=stones,poles=poles,benches=benches),tuple(bounds)


SCENERY,DETAILS=scenery()
SOLIDS=Spatial(WALLS+PROPS+DETAILS)
# The top of a gable is solid even when approached below the ridge.
EAVES=tuple(Block(b.x,b.z+j*b.d/2,b.w,.25,b.y+2.38,b.y+b.height)
            for b in BUILDINGS for j in (-1,1))
SUPPORTS=Spatial(PROPS+DETAILS+EAVES)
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
    for b in HOUSES.query(x-.46,z-.46,x+.46,z+.46):
        if abs(x-b.x)<=b.w/2+.45 and abs(z-b.z)<=b.d/2+.45:
            roof=b.ceiling(x)
            base=max(base,roof if roof<=from_y+.30 else b.y)
    for ob in SUPPORTS.query(x-.32,z-.32,x+.32,z+.32):
        if ob.hi<=from_y+.04 and max(0,abs(x-ob.x)-ob.w/2)**2+max(0,abs(z-ob.z)-ob.d/2)**2<=.32**2:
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
        "fixtures":FIXTURES, "sites":POI, "roads":ROADS, "houses":[b.wire() for b in BUILDINGS],
        "walls":[w.wire()+[b.palette] for b in BUILDINGS for w in _building_wall_rows(b)], "crates":CRATES, "landmarks":LANDMARKS,
        "palette":PALETTES, "scenery":SCENERY, "objects":[b.wire() for b in PROPS+DETAILS],
    }
