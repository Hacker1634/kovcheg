"""Outlying light station for the wheelhouse vista. Blender, metre scale."""
import sys
from pathlib import Path
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).parent))
from forms import *

sea=-10.65
X,Y=175.,159.
LIGHT=(174.,151.,16.48)
red,vermilion,cream,white='bf3022','e34428','e7d5b3','fff5dc'
iron,green,gold,wood='173741','22534b','f2af43','714639'
slate=['545761','6e6a68','797777','71696b','878585']
granite=['a39184','978275','cbb59a','b9a796','a99a8b']
grass=['8b9b48','839745','749444','89954d','a1a954']
random.seed(1407)

def rock(x,y,z,w,d,h,colour,cap,n=6):
    a=R(0,tau)
    ang=[a+tau*(j+R(-.19,.19))/n for j in range(n)]
    ring=[(w*cos(t)*R(.84,1.08),d*sin(t)*R(.84,1.08)) for t in ang]
    dx,dy=R(-.24,.24)*w,R(-.19,.19)*d
    low=[(x+u,y+v,z) for u,v in ring]
    mid=[(x+u+dx,y+v+dy,z+h*R(.48,.82)) for u,v in ring]
    top=[(x+u*.58+dx,y+v*.58+dy,z+h*R(.90,1.07)) for u,v in ring]
    for i in range(n):
        j=(i+1)%n
        quad(low[i],low[j],mid[j],mid[i],tint(colour,R(.48,.85)))
        quad(mid[i],mid[j],top[j],top[i],tint(colour,R(.81,1.19)))
    g.add(top,[tuple(range(n))],cap)

# Tilted granite strata with a recessed dark tide line, then a soft
# transition from scree to the crown of the island.
count=49
profiles=[]
for j in range(count):
    a=(j+R(-.21,.21))*tau/count
    scallop=.99+.079*sin(5*a)+.035*sin(11*a)+R(-.07,.04)
    profile=[]
    bias=-.38+.68*sin(a*4)+.44*sin(a*7)
    for k,(r,h) in enumerate([(1.04,-13.),(1.,-10.14),(.95,-9.41),(.83,-5.19),
                               (.72,-4.18),(.64,-3.69),(.46,-3.22)]):
        f=r*scallop*R(.976,1.024)
        height=h+bias*min(k*.28,1.)*min((7-k)*.56,1.)+R(-.17,.17)
        profile.append((X+18.5*cos(a)*f,Y+34*sin(a)*f,height))
    profiles.append(profile)
for i,ring in enumerate(profiles):
    nxt=profiles[(i+1)%count]
    for j,pal in enumerate([['273f49','304c51'],slate,granite,granite,grass,grass]):
        quad(ring[j],nxt[j],nxt[j+1],ring[j+1],C(pal))
    g.add([ring[-1],nxt[-1],(X,Y,-2.62)],[(0,1,2)],C(grass))
    for j in range(2):
        x,y,h=ring[1]
        r=R(.79,3.69)
        z=sea-R(.45,1.78)
        base=C(slate if j else granite)
        rock(x+R(-1.85,1.85),y+R(-1.77,1.77),z,r,r*R(.71,1.26),
             sea-z+r*R(.43,1.68),base,tint(base,1.36),5)
    if i%2==0:
        x,y,h=ring[4]
        rock(x,y,h-2.,R(1.5,2.7),R(1.4,2.7),R(2.,2.83),C(granite),C(grass),5)

def pine(x,y,floor,h):
    # Lean toward the mainland, with broken, overlapping windswept boughs.
    bend=R(-.13,-.04)
    tilt=R(-.08,.12)
    pipe((x,y,floor-1.6),(x+bend*h,y+tilt*h,floor+.91*h),h*.026,wood,'base',6,h*.005)
    for k in range(5):
        f=.215+.138*k
        radius=h*(.221-.029*k)
        root=Vector((x+bend*h*f,y+tilt*h*f,floor+f*h))
        angle=R(0,tau)
        tip=root+Vector((bend*h*.32,tilt*h*.37,h*R(.235,.317)))
        points=[]
        for i in range(12):
            a=angle+i*tau/12
            r=radius*R(.87,1.14)*(1. if i%2 else .67)
            points.append(tuple(root+Vector((r*cos(a),r*sin(a),h*R(-.025,.036)))))
        g.add(points,[tuple(reversed(range(12)))],'163e37')
        color=C(['214c40','24564a','30674a','345e3b','2b5b40'])
        for i,p in enumerate(points):
            c=tint(color,R(.69,1.34)*(.86+.082*k))
            g.add([p,points[(i+1)%12],tuple(tip)],[(0,1,2)],c)

for i in [*range(1,11),*range(13,17),*range(27,34),*range(38,43,2)]:
    x,y,z=profiles[i][5]
    pine(x,y,z,R(3.35,8.35))
for x,y,h in [(180.,164.,6.9),(179.,170.,7.95),(166.,178.,4.7),(174.,176.,6.83),(179.,139.,5.22)]:
    pine(x,y,-3.33,h)
for i in range(31):
    x,y,z=C(profiles)[5]
    rock(x+R(-1,1),y+R(-1,1),z-.47,1.26,1.34,R(.91,1.67),'46653a',C(grass),5)

# Whitewashed keeper's quarters with a shaded porch facing the ship.
def cottage(x,y,z):
    box(x,y,z-.35,6.55,9.34,1.46,'79695a')
    box(x,y,z+1.79,6.12,9.12,3.21,cream)
    for d in (-1,1):
        # Two joined roof planes with a broad cream bargeboard.
        box(x+1.72*d,y,z+4.265,9.77,3.46,.21,vermilion,'paint',angle=pi/2,slope=.602*d)
        box(x+3.38*d,y,z+3.136,.16,9.78,.254,white)
        box(x+3.07*d,y,z+3.02,.16,9.32,.16,'87553f')
        face=y+d*4.558
        pts=[(x-3.1,face,z+3.29),(x+3.1,face,z+3.29),(x,face,z+5.33)]
        g.add(pts,[(0,1,2) if d<0 else (0,2,1)],white)
        for s in (-1,1):
            pipe((x,face+d*.31,z+5.33),(x+3.51*s,face+d*.31,z+3.19),.124,white,'base',5)
            box(x+3.064*d,y+s*4.49,z+1.85,.13,.16,3.12,white)
        box(x,face+d*.09,z+1.54,1.82,.146,1.74,green)
        box(x,face+d*.17,z+1.54,1.33,.052,1.48,'ffd17e')
        box(x,face+d*.21,z+1.54,.12,.064,1.58,white)
    for j in (-3.05,0,3.05):
        xx=x-3.089
        box(xx,y+j,z+1.67,.124,1.65,2.16,white)
        door=j==0
        box(xx-.089,y+j,z+(1.45 if door else 1.77),.086,1.32,2.34 if door else 1.63,green if door else iron)
        box(xx-.14,y+j,z+1.93,.038,1.08,.75 if door else 1.16,'f5c074')
        box(xx-.16,y+j,z+1.93,.042,.087,1.25,white)
        for d in (-1,1):
            box(xx-.062,y+j+d*1.,z+1.79,.139,.337,1.74,green)
    box(x,y,z+5.34,.32,9.86,.19,red,'paint')
    box(x+.88,y+2.86,z+5.15,.88,.86,2.53,'b96748')
    box(x+.88,y+2.86,z+6.436,1.04,1.09,.24,cream)
    box(x-3.99,y,z-.36,2.17,8.62,1.24,'766453')
    box(x-3.99,y,z+.31,2.21,8.69,.13,wood)
    for k in range(4):
        box(x-5.22-k*.29,y,z-.026-.137*k,.306,2.21,.651,cream)
    for j in (-4.2,-1.47,1.47,4.2):
        box(x-4.91,y+j,z+1.53,.146,.146,2.57,white)
    box(x-4.04,y,z+2.83,9.,2.31,.16,red,'paint',angle=pi/2,slope=-.23)
    for j in range(15):
        a=y+(j-7)*.64
        pipe((x-3.44,a,z+3.312),(x,a,z+5.366),.039,red,'base',4)

cottage(174.,166.,-2.95)
for i in range(15):
    y=145.+1.87*i
    x=166.61+.022*(y-159.)**2
    h=-3.19+.108*sin(i)
    box(x,y,h+.12,.172,.165,2.09,white)
    y2=y+1.87
    if i<14 and i not in (10,11):
        for z in (.48,1.04):
            pipe((x,y,h+z),(166.61+.022*(y2-159.)**2,y2,-3.19+.108*sin(i+1)+z),.073,white,'base',4)

# The taper is continuous across the paint bands. Windows are oriented
# along the radius, with the brightest cap reserved for the signal lens.
lx,ly,lz=LIGHT
def turn(low,high,r,colour,taper=None,n=18):
    zpipe(lx,ly,low,high,r,colour,'base' if high<=13.58 else 'paint',n,taper)
turn(-4.65,-2.45,3.736,'716b63',3.65,12)
turn(-2.45,-2.16,3.72,'d6c5a5',3.64,12)
turn(-2.16,-1.06,3.23,iron,2.92)
turn(-1.06,-.83,3.06,cream,3.)
def radius(z):return 2.93-.084*(z+.83)
for a,b,col in [(-.83,2.87,white),(2.87,6.44,red),(6.44,10.05,white),(10.05,13.58,red)]:
    turn(a,b,radius(a),col,radius(b))
    for angle in (pi+.31,pi*.5,pi*1.5):
        z=(a+b)*.5
        def pitch(offset,w,h,c):
            r=radius(z)+offset
            box(lx+r*cos(angle),ly+r*sin(angle),z,.23,w,h,c,angle=angle)
        pitch(-.016,.831,1.646,cream)
        pitch(.037,.567,1.334,iron)
        pitch(.082,.066,1.354,'eab956')
        pitch(.093,.624,.08,white)
box(171.,151.,-.792,.31,1.68,2.68,cream)
box(170.832,151.,-.841,.22,1.28,2.572,green)
for i in range(12):
    a=i*tau/12
    pipe((lx+1.78*cos(a),ly+1.78*sin(a),12.78),
         (lx+2.701*cos(a),ly+2.701*sin(a),14.031),.14,iron,'paint',5)
turn(13.58,13.87,1.912,iron,2.034)
turn(13.87,14.13,2.785,cream,2.871)
turn(14.13,14.39,2.917,iron)
for i in range(18):
    a=i*tau/18
    b=(i+1)*tau/18
    def rim(t,h):return lx+2.74*cos(t),ly+2.74*sin(t),h
    pipe(rim(a,14.39),rim(a,15.46),.055,iron,'paint',5)
    for h in (14.916,15.46):pipe(rim(a,h),rim(b,h),.062,iron,'paint',5)
turn(14.39,15.22,1.79,red)
turn(15.22,15.51,1.958,iron)
turn(15.51,15.61,1.886,gold)
for i in range(10):
    a=i*tau/10
    zpipe(lx+1.58*cos(a),ly+1.58*sin(a),15.6,17.42,.075,iron,'paint',5)
turn(15.593,15.888,.62,gold,.795)
turn(15.888,17.062,.812,'fff8bd')
for i in range(4):
    a=lz+(i-1.5)*.251
    turn(a,a+.059,.884,'ffd16d')
turn(17.062,17.43,.809,gold,.61)
turn(17.39,17.593,2.037,iron,2.171)
turn(17.593,18.066,2.114,vermilion,1.52)
turn(18.066,18.89,1.52,red,.298)
turn(18.89,19.114,.308,iron,.208)
turn(19.114,19.404,.227,gold,.043)

# Scree fans break up the exposed outer cliff at the tide line.
for i in range(14,36):
    a,b=profiles[i][1],profiles[i][3]
    color=C(slate if i%2 else granite)
    rock(a[0]-.24,a[1]+R(-1.6,1.6),-11.84,R(1.,3.12),R(1.42,3.54),
         R(2.31,5.63),color,tint(color,1.35),5)
    if i%2:
        rock(b[0]-.42,b[1],-9.998,R(1.45,2.33),R(1.13,3.19),R(4.3,6.15),
             C(granite),C(grass),6)

print('Island triangles',sum(len(f)-2 for _,faces,_,_ in g.geo.values() for f in faces))
g.flush('lighthouse')
