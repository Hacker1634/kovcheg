"""Pier 07, Bayview. Blender 5, run with --background --python source/ark_pier.py.

Work in metres relative to the dock surface, then lower the complete assembly
to the foot of the hill. World +Y in Blender points out into the harbour.
"""
import sys
from pathlib import Path
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).parent))
from forms import *

ink,blue,teal,mint='132f39','165064','168183','78d8c6'
coral,red,gold,brass='f05530','be3823','f1bd61','b77b35'
linen,cream,rope='fff4d0','ede0c3','bf985d'
wood,dark,seal='996542','67412d','302729'
fine='detail_pier'
FLOOR=-8.25

def tube(pts,r,c,ma='base',n=6):
    """Uncapped swept cable. Keep joins watertight even on the deep sags."""
    ps=list(map(Vector,pts))
    vertices=[]
    for i,p in enumerate(ps):
        tangent=(ps[min(i+1,len(ps)-1)]-ps[max(i-1,0)]).normalized()
        if not i:u=tangent.orthogonal().normalized()
        u=(u-tangent*tangent.dot(u)).normalized()
        v=tangent.cross(u)
        vertices.extend(tuple(p+r*(u*cos(tau*j/n)+v*sin(tau*j/n))) for j in range(n))
    faces=[]
    for i in range(len(ps)-1):
        for j in range(n):
            a,b=i*n+j,i*n+(j+1)%n
            faces.append((a,b,b+n,a+n))
    g.add(vertices,faces,c,True,ma)

def spin(x,y,profile,col,ma='base',n=10):
    vs=[(x+r*cos(a*tau/n),y+r*sin(a*tau/n),z) for z,r in profile for a in range(n)]
    fs=[]
    for i in range(len(profile)-1):
        for j in range(n):
            a,b=i*n+j,i*n+(j+1)%n
            fs.append((a,b,b+n,a+n))
    fs.append(tuple(range(len(vs)-n,len(vs))))
    g.add(vs,fs,col,True,ma)

def decal(x,y,w,d,c,z=.006,ma='paint',angle=0):
    cs,sn=cos(angle),sin(angle)
    pts=[(x+i*w*cs-j*d*sn,y+i*w*sn+j*d*cs,z) for i,j in [(-.5,-.5),(.5,-.5),(.5,.5),(-.5,.5)]]
    quad(*pts,c,ma)

def arc_band(x,y,z,inner,outer,c,n=32):
    for i in range(n):
        def pt(step,r):
            t=tau*step/n
            return (x+cos(t)*r,y+sin(t)*r,z)
        quad(pt(i,inner),pt(i,outer),pt(i+1,outer),pt(i+1,inner),c,'paint')

# The sign uses hand-drawn Cyrillic strokes to keep identical spacing and
# a round monoline zero on Linux, Windows and headless build machines.
def sign_letters(y,z):
    strokes={
        'П':[[(0,0),(0,1),(.72,1),(.72,0)]],
        'Р':[[(0,0),(0,1),(.47,1),(.62,.95),(.72,.83),(.72,.67),(.62,.55),(.47,.5),(0,.5)]],
        'И':[[(0,1),(0,0),(.72,1),(.72,0)]],
        'Ч':[[(0,1),(0,.68),(.08,.55),(.23,.49),(.72,.49)],[(.72,1),(.72,0)]],
        'А':[[(0,0),(.36,1),(.72,0)],[(.128,.33),(.59,.33)]],
        'Л':[[(0,0),(.1,.04),(.17,.18),(.23,1),(.72,1),(.72,0)]],
        '0':[[(.36+.36*cos(i*tau/20),.5+.5*sin(i*tau/20)) for i in range(21)]],
        '7':[[(0,1),(.72,1),(.23,0)]]
    }
    for i,char in enumerate('ПРИЧАЛ07'):
        x=(i-3.5)*.84+(-.19 if i<6 else .19)
        col=linen if i<6 else gold
        for points in strokes[char]:
            path=[(x+(a-.36)*.76,y,z+(b-.5)*.75) for a,b in points]
            tube(path,.075,col,'paint',8)
            if char!='0':
                for px,py,pz in (path[0],path[-1]):
                    pipe((px,py+.009,pz),(px,py-.009,pz),.073,col,'paint',8)

# Staggered boards, recessed caulking and edge darkening.
# Planks contribute only a top face and a highlight, no internal box walls.
def deck(x,y,w,d,n,across):
    box(x,y,-.235,w,d,.417,'5b4233')
    box(x,y,-.411,w+.02,d+.02,.168,blue,'paint')
    box(x,y,-.145,w+.048,d+.048,.126,wood,'teak')
    def coord(a,b,z):
        return (x+a,y+b,z) if across else (x-b,y+a,z)
    length,span=(w,d) if across else (d,w)
    for i in range(n):
        b=-span*.5+span*i/n+.004
        end=b+span/n-.008
        cuts=[-length*.5]
        while cuts[-1] < length*.5:
            cuts.append(min(length*.5,cuts[-1]+R(3.35,5.87)))
            if length*.5-cuts[-1]<1.1:cuts[-1]=length*.5
        for left,right in zip(cuts,cuts[1:]):
            l,r=left+.004,right-.004
            tone=R(.85,1.08)*(.72 if i in (0,n-1) else 1.)
            col=C(['c69869','c49263','cf9e70','d8a775','c78f61'])
            quad(coord(l,b,-.006),coord(r,b,-.006),coord(r,b+.013,0),coord(l,b+.013,0),tint(col,tone*.76),'teak')
            quad(coord(l,b+.013,0),coord(r,b+.013,0),coord(r,end,0),coord(l,end,0),tint(col,tone),'teak')
            if i%4==0:
                for a in (l+.06,r-.06):
                    quad(coord(a-.012,b+.056,.004),coord(a+.012,b+.056,.004),
                         coord(a+.012,b+.08,.004),coord(a-.012,b+.08,.004),dark,fine)

deck(0,83,12,14,56,True)
deck(0,94,62,8,248,False)
for side in [-1,1]:
    # Toe boards, inset orange lane tape, two lines of inset brass.
    for size,delta,c in [(.24,.13,blue),(.06,.32,gold),(.148,2.38,linen),(.054,2.57,coral)]:
        decal(side*(6-delta),83,size,13.98,c)
    decal(side*18.5,90.13,25.,.245,blue)
    decal(side*30.87,94,.24,7.44,blue)
    decal(side*23.5,90.34,14,.06,gold)
    for s in (92.34,95.66):
        decal(side*10.48,s,13.92,.1,linen)
    for x in (side*18.-1.6,side*18.+1.6):
        decal(x,96.8,.118,2.39,linen)
    for s in range(77,90,3):
        decal(side*3.06,s,.093,1.87,gold)
    for s in range(78,90,4):
        decal(side*3.06,s+.96,.22,.22,linen,.012,angle=pi*.25)

# A faded inlaid compass doubles as the fork in the boarding route.
for rad,w,c in [(2.63,.045,linen),(2.49,.119,blue),(1.39,.062,linen),(.48,.25,blue)]:
    arc_band(0,94,.006,rad-w,rad,c,n=64)
for i in range(32):
    a=i*tau/32
    decal(2.223*cos(a),94+2.223*sin(a),.30 if i%4==0 else .156,.06,linen,.007,angle=a)
for i in range(8):
    a=tau*i/8
    def ray(r,t=0):
        return (r*cos(a)-t*sin(a),94+r*sin(a)+t*cos(a),.011)
    for d in (-1,1):
        pts=[ray(0),ray(1.97 if i%2==0 else 1.14),ray(.48,.198*d)]
        g.add(pts,[(0,1,2) if d==1 else (0,2,1)],linen if d<0 else coral,False,'paint')
for side in (-1,1):
    for i in (5,13,22):
        for step in (0,.52):
            for k in (-1,1):
                pts=[(side*(i+step+u),94+k*v,.007) for u,v in
                     ((.13,0),(.39,0),(-.21,.74),(-.47,.74))]
                quad(*(pts if side==k else pts[::-1]),cream,'paint')

# A small Deco ticket gate with three nested sheet-metal fascias and an
# enamel sun crest. Keep the span clear above the third-person camera.
Y=76.9
for side in (-1,1):
    x=side*5.35
    box(x,Y,.22,1.18,1.18,.44,ink)
    box(x,Y,.46,1.19,1.18,.098,brass,'paint')
    box(x,Y,.68,1.056,1.06,.36,blue)
    box(x,Y,3.54,.881,.837,5.36,cream)
    for off in (-.442,.442):
        box(x+off,Y,3.45,.105,.924,5.22,teal,'paint')
    for k in (-1,1):
        box(x,Y+.425*k,3.32,.56,.05,4.52,blue)
        for off in (-.165,0,.165):
            box(x+off,Y+.474*k,3.235,.055,.05,4.035,gold,'paint')
        # Opal glass and amber ribs in the pilasters.
        box(x,Y+.507*k,3.12,.353,.145,1.36,ink)
        box(x,Y+.546*k,3.12,.289,.148,1.23,'fff7bd','paint')
        for dz in (-.6,-.46,.46,.6):
            box(x,Y+.562*k,3.12+dz,.406,.163,.052,brass,'paint')
    for h,w,c in [(.926,1.135,teal),(5.236,1.07,blue),(5.416,1.145,gold),(6.16,1.144,blue)]:
        box(x,Y,h,w,w,.17,c,'paint')
    box(x,Y,6.35,.76,.76,.214,coral,'paint')
    # Curved braces below the marquee.
    for i in range(13):
        def curve(j,w):
            a=j*pi/26
            return side*(3.25+w*cos(a)),Y,3.54+w*sin(a)
        p,q=curve(i,1.527),curve(i+1,1.527)
        tube([p,q],.094,blue,'paint',6)
        if i%3==0:pipe(p,(p[0],Y,5.19),.04,brass,'paint',6)
for z,w,d,h,c in [(5.79,10.48,.65,1.395,ink),(5.79,9.21,.704,1.279,teal),
                  (5.79,8.35,.779,1.196,blue),(5.055,11.06,.742,.109,gold),
                  (6.546,10.48,.764,.111,gold),(6.691,8.97,.735,.174,coral),
                  (6.833,7.97,.612,.127,cream),(6.954,5.76,.504,.119,teal)]:
    box(0,Y,z,w,d,h,c,'paint')
for side in (-1,1):
    for i in range(5):
        box(side*4.44,Y,5.39+i*.196,.49,.805,.07,gold,'paint')
sign_letters(Y-.465,5.79)
crest=7.433
for side in (-1,1):
    for i in range(13):
        x=-4.5+.75*i
        pipe((x,Y+.365*side,5.058),(x,Y+.414*side,5.058),.044,linen,'paint',8)
    for r,offset,c in [(1.116,.44,blue),(1.039,.475,gold),(.971,.487,ink)]:
        pipe((0,Y,crest),(0,Y+offset*side,crest),r,c,'paint',40)
    for i in range(11):
        a=i*pi/10
        line([(r*cos(a),Y+.536*side,crest+r*sin(a)) for r in (.644,.828)],.026,gold,'paint',5)
    pipe((0,Y+.49*side,crest-.05),(0,Y+.537*side,crest-.05),.55,coral,'paint',32)
    for j in range(3):
        z=crest-.074-j*.174
        r=.814-.12*j
        pts=[(r*(i/6.-1),Y+.589*side,z+.047*sin(i*1.04)) for i in range(13)]
        tube(pts,.043,cream if j==0 else mint,'paint')

# Timberwork. Three bundled fenders at each salt-stained outside corner.
def pile(x,y,h=.95,r=.158):
    zpipe(x,y,-3.96,-1.93,r*1.04,'493e36','base',8)
    zpipe(x,y,-1.93,h,r,wood,'teak',8)
    spin(x,y,[(h-.118,r+.015),(h,r+.015),(h+.051,r-.015)],blue,'paint',8)
    zpipe(x,y,h-.125,h-.083,r+.02,gold,'paint',8)

def fence(a,b,n,high=True):
    A=Vector(a);B=Vector(b)
    for i in range(n+1):
        start=A.lerp(B,i/n)
        x,y=start
        pile(x,y,1.02 if high else .78,.14)
        if i==n:continue
        end=A.lerp(B,(i+1)/n)
        for h in ([.94,.535] if high else [.68]):
            pts=[(*start.lerp(end,j/6),h-.195*sin(j*pi/6)) for j in range(7)]
            tube(pts,.035,rope,'base',5)
        for h in (.40,.49,.85):
            if high:zpipe(x,y,h,h+.047,.151,rope,fine,8)
for side in (-1,1):
    fence((5.852*side,77.92),(5.852*side,89.975),4)
    fence((6.19*side,90.15),(30.84*side,90.15),8)
    fence((30.84*side,90.58),(30.84*side,97.42),2)
    fence((30.77*side,97.846),(20.28*side,97.846),3,False)
    fence((15.72*side,97.846),(3.3*side,97.846),4,False)
    for i in range(1,9):
        x=3.41*i*side
        pile(x,94,-.49,.19)
        pipe((x,90.22,-2.62),(x,93.94,-.483),.117,dark,'base',6)
        pipe((x,94,-.434),(x,97.88,-2.62),.117,dark,'base',6)
    for y in (78,81,84,87):
        pipe((5.8*side,y,-2.66),(2.4*side,y,-.468),.115,dark,'base',6)
        pile(2.4*side,y,-.43,.198)
for x in (-1.6,1.6):
    pile(x,97.85,.64)
    spin(x,97.85,[(0,.204),(.07,.196),(.157,.113),(.34,.113),(.4,.193),(.482,.184)],ink,'paint')
    zpipe(x,97.85,.477,.514,.194,gold,'paint')
    for side in (-1,1):
        offset=1.6 if side<0 else 3.3
        target=0 if side<0 else offset*(1 if x>0 else -1)
        tube([(x+(target-x)*j/6,97.85,.51-.12*sin(j*pi/6)) for j in range(7)],.036,rope)

# Double boarding bridges rise 2.4 m in 4 m. The shear reaches the landing
# exactly so the collision profile can stay linear under the tread caps.
for side in (-1,1):
    x=side*18
    box(x,100,1.055,3.99,4,.258,ink,'paint',slope=.6)
    for i in range(20):
        y=98.1+i*.2
        h=(y-98)*.6
        box(x,y,h-.034,3.94,.193,.068,C(['4d7776','4a7274','446a70']),'paint',slope=.6)
        box(x,y,h+.01,3.46,.042,.024,cream if i%4 else gold,'paint',slope=.6)
        for dx in (-1.726,1.726):
            box(x+dx,y,h+.01,.116,.186,.024,gold if i%2==0 else ink,'paint',slope=.6)
    for k in (-1,1):
        a=x+1.903*k
        box(a,100,1.16,.19,4,.428,blue,'paint',slope=.6)
        for i in range(6):
            y=98+i*.8
            h=.6*(y-98)
            zpipe(a,y,h,h+1.04,.053,cream,'paint',8)
            zpipe(a,y,h+.08,h+.26,.098,coral,'paint',8)
        for h in (.43,.709,1.033):
            pipe((a,98,h),(a,102,2.4+h),.064 if h>1 else .034,gold if h>1 else cream,'paint',8)

# Mesh lamps with warm opal diffusers, extending over the dock. A plated
# orange band cues the two boarding points from across the promenade.
def light(x,y,dx,dy):
    p,q=x+.79*dx,y+.79*dy
    spin(x,y,[(0,.15),(.237,.138),(.301,.091),(2.62,.059),(2.651,.092),(2.76,.082),(3.36,.047)],blue,'paint')
    for z in (.229,2.71,3.271):
        zpipe(x,y,z,z+.045,.10 if z>1 else .148,gold,'paint',8)
    line([(x,y,3.2),(p,q,3.2),(p,q,3.04)],.048,blue,'paint',7)
    tube([(x,y,2.722),(x+.19*dx,y+.19*dy,3.0),(x+.39*dx,y+.39*dy,3.151),
          (x+.63*dx,y+.63*dy,3.2)],.03,brass,fine,5)
    spin(p,q,[(2.618,.068),(2.729,.147),(2.953,.162)],'fff7c5','paint',10)
    spin(p,q,[(2.91,.307),(2.98,.249),(3.026,.111),(3.09,.088)],coral,'paint',10)
    zpipe(p,q,2.896,2.934,.304,gold,fine,10)
    zpipe(p,q,2.593,2.662,.074,ink,fine,8)
    for i in range(4):
        a=i*pi/2
        pipe((p+.073*cos(a),q+.073*sin(a),2.646),(p+.189*cos(a),q+.189*sin(a),2.914),.013,blue,fine,5)
for side in (-1,1):
    light(side*5.856,83.946,-side,0)
    light(side*5.856,89.976,-side,0)
    light(side*30.84,94,-side,0)
    light(side*20.28,97.846,0,-1)
    def bunting(u):
        return (side*(20.28+10.56*u),97.846-3.846*u,3.319-.237*sin(u*pi))
    for i in range(7):
        # Pennants span the high points of the lanterns. Maintain enough
        # headroom for the camera and never cross a player's eye line.
        u=(i+.5)/7
        x,y,z=bunting(u)
        col=[coral,linen,teal][i%3]
        pts=[bunting(u-.025),bunting(u+.025),(x+.086,y+.05,z-.43)]
        g.add(pts,[(0,1,2)],col,False,'sign')
    tube([bunting(i/14) for i in range(15)],.016,seal,'base',4)

# Maritime equipment. Ring faces keep the white wraps in the same mesh so
# there is no coplanar overdraw when the rings get small in a phone viewport.
def life_ring(x,y,z,axis):
    def pt(u,v,d=0):
        return (x+u*axis[0]-d*axis[1],y+u*axis[1]+d*axis[0],z+v)
    def boundary(i,j):
        a=i*tau/32
        r=.337+.081*cos(j*tau/7)
        return pt(r*cos(a),r*sin(a),.081*sin(j*tau/7))
    for i in range(32):
        col=linen if i%8 in (7,0) else coral
        vs=[boundary(ii,j) for ii in (i,i+1) for j in range(7)]
        g.add(vs,[(j,(j+1)%7,7+(j+1)%7,7+j) for j in range(7)],col,True,'paint')
    for j in range(4):
        ps=[]
        for i in range(7):
            a=pi*.5*(j+i/6)
            r=.41+.095*sin(i*pi/6)
            ps.append(pt(r*cos(a),r*sin(a)))
        tube(ps,.014,rope,fine,4)
for side in (-1,1):
    life_ring(5.641*side,86.961,.735,(0,1))
    life_ring(15.72*side,97.628,.704,(1,0))
    life_ring(30.615*side,94,.735,(0,1))

def freight(x,y,z,w,d,h,colour):
    box(x,y,z+h*.5,w-.066,d-.066,h,colour,'teak')
    for k in (-1,1):
        # Steel corner shoes and slats. All seams sit below the frame.
        for j in (-1,1):
            box(x+k*(w*.5-.043),y+j*(d*.5-.043),z+h*.5,.087,.087,h+.004,blue)
        for i in range(3):
            box(x,y+k*(d*.5-.032),z+h*(.25+.25*i),w-.151,.014,.014,dark,fine)
            box(x+k*(w*.5-.032),y,z+h*(.25+.25*i),.014,d-.151,.014,dark,fine)
        for t in (z+.046,z+h-.046):
            box(x,y+k*(d*.5-.036),t,w-.16,.072,.088,cream)
            box(x+k*(w*.5-.036),y,t,.072,d-.16,.088,cream)
        for t in (-1,1):
            box(x+k*w*.265,y+t*(d*.5-.015),z+h*.5,.047,.048,h+.014,ink,fine)
        box(x+k*w*.265,y,z+h+.007,.047,d+.004,.014,ink,fine)
        # Shipping stencil. Paired arrows indicate which way up.
        box(x,y+k*(d*.5-.012),z+h*.5,.291,.019,.221,'eee3c5',fine)
        for sign in (-1,1):
            a=x+.057*sign
            box(a,y+k*(d*.5+.002),z+h*.5-.02,.022,.014,.107,ink,fine)
            pts=[(a+u,y+k*(d*.5+.008),z+h*.5+v) for u,v in ((-.045,.029),(.045,.029),(0,.084))]
            g.add(pts,[(0,1,2) if k<0 else (0,2,1)],red,False,fine)

def drum(x,y,col):
    spin(x,y,[(.01,.31),(.045,.356),(.779,.356),(.834,.324)],col,'paint',14)
    for low,high,c in [(.012,.065,ink),(.24,.28,cream),(.548,.59,cream),(.79,.853,blue)]:
        zpipe(x,y,low,high,.368,c,fine,14)
    zpipe(x,y,.851,.86,.307,col,fine,14)
    zpipe(x+.205,y,.86,.893,.047,ink,fine,7)
    zpipe(x+.205,y,.891,.899,.038,gold,fine,7)

def fishing(x,y,side):
    # Open lobster pot, lead line and five cork floats.
    box(x,y,.077,1.02,.64,.102,blue)
    for k in (-1,1):
        box(x,y+k*.292,.279,1.,.049,.367,teal)
        box(x+k*.475,y,.279,.048,.604,.367,teal)
        for i in range(-4,5):
            box(x+i*.101,y+k*.319,.288,.049,.012,.22,blue,fine)
        box(x,y+k*.293,.448,1.02,.088,.06,blue)
        box(x+k*.473,y,.448,.081,.647,.06,blue)
    for i in range(5):
        a=x+(i-2)*.176
        zpipe(a,y,.13,.379,.078,cream,'base',7)
        spin(a,y,[(.363,.084),(.457,.081),(.525,.023)],coral if i%2 else gold,'paint',8)
        zpipe(a,y,.512,.59,.017,ink,fine,6)
    a,b=x-.432*side,y+.1
    line([(a,b,.147),(a,b,.879),(a+.44*side,b+.062,1.884)],.018,ink,fine)
    pipe((a,b,.559),(a,b,.842),.041,wood,fine,7)
    pipe((a,b-.06,.767),(a,b+.06,.767),.108,brass,fine,9)
    tube([(a+.44*side,b+.062,1.886),(a+.375*side,b-.13,1.267),(a+.328*side,b-.175,.622)],.006,cream,fine,4)

freight(4.702,82.814,0,1.891,1.511,.891,'aa7048')
freight(4.741,82.814,.913,1.476,1.273,.852,'bb8859')
fishing(4.267,85.554,1)
drum(4.227,84.419,coral)
drum(5.153,84.491,blue)
drum(5.29,85.418,teal)
for side in (-1,1):
    freight(side*8.859,91.051,0,1.559,1.465,.943,C(['c49861','b97743']))
    freight(side*9.041,91.113,.961,1.036,1.127,.799,C(['c49861','b97743']))
    freight(side*10.343,91.014,0,1.179,1.373,.814,'ac7349')
    drum(side*11.511,90.793,coral if side>0 else teal)
    drum(side*11.377,91.595,teal if side>0 else gold)
    freight(side*24.124,96.824,0,1.662,1.558,.736,'ba8758')
    freight(side*24.194,96.745,.762,1.163,1.221,.812,'daac77')
    drum(side*22.597,97.36,coral)
    drum(side*22.601,96.499,blue)
    # Neatly coiled messenger line on the spare crate.
    tube([(10.33*side+(.09+.00154*j)*cos(j*pi/7),91.+(.09+.00154*j)*sin(j*pi/7),
           .862+.00135*j) for j in range(118)],.024,rope,fine,5)

# A few gulls wheeling above the two outer piers. Model the wings with a
# folded leading edge, separate black tips and a fan of primary feathers.
flock_uv=[]
def gull(x,y,z,heading,fold,scale):
    pts=g.geo['gulls'][0]
    start=len(pts)
    def bird(u,v,h):
        return (x+scale*(u*cos(heading)-v*sin(heading)),y+scale*(u*sin(heading)+v*cos(heading)),z+scale*h)
    pipe(bird(0,-.224,-.06),bird(0,.134,.025),.092,linen,'gulls',7,.067)
    pipe(bird(0,.114,.022),bird(0,.207,.061),.068,linen,'gulls',7,.039)
    pipe(bird(0,.173,.047),bird(0,.291,.033),.029,gold,'gulls',6,.003)
    for side in (-1,1):
        sections=[(.035,.124,-.151,0),(.28,.183,-.052,.137),(.477,.107,-.091,.191),
                  (.631,.072,-.104,.123+fold*.16),(.853,-.033,-.124,.049+fold*.29)]
        for i in range(4):
            pts=[]
            for u,lead,tail,h in sections[i:i+2]:
                pts.extend([bird(side*u,lead,h),bird(side*u,.36*tail+.64*lead,h+.033),bird(side*u,tail,h-.051)])
            g.add(pts,[(0,1,4,3),(1,2,5,4)],'f9f6ec' if i<3 else '414e57',False,'gulls')
        for k in range(3):
            off=k*.047
            h=.056+fold*.29
            g.add([bird(side*.742,-.029-off,h),bird(side*(.903-.025*k),-.061-off,h-.036),
                   bird(side*.742,-.081-off,h-.034)],[(0,1,2)],'393e44',False,'gulls')
        g.add([bird(0,-.122,-.048),bird(side*.12,-.327,-.02),bird(0,-.371,-.04)],[(0,1,2)],cream,False,'gulls')
    phase=(x*.7331+y*.3194)%1
    for px,py,_ in g.geo['gulls'][0][start:]:
        wing=abs((px-x)*cos(heading)+(py-y)*sin(heading))/scale
        weight=max(0,min(1,(wing-.12)/.723))
        flock_uv.append((weight,1.-phase))
for side in (-1,1):
    for k in range(6):
        gull(side*(8.4+k*3.93),R(78,88),R(3.92,7.263),R(-1.,1.),R(-1.,1.),R(.68,1.1))
    for k in range(4):
        gull(side*(32.+2.9*k),R(89,96),R(-.2,3.4),R(-2.,2.),R(-1.,1.),R(.76,1.18))

def attributes(ma,me):
    # One draw call for the flock. glTF reverses Blender's V coordinate.
    # UV.x bends the wing tips, UV.y seeds an individual glide cycle.
    if ma!='gulls':return
    assert len(me.vertices)==len(flock_uv)
    uv=me.uv_layers.new(name='Glide')
    for loop in me.loops:
        uv.data[loop.index].uv=flock_uv[loop.vertex_index]

triangle_count=0
for label,(vertices,faces,colors,sm) in g.geo.items():
    vertices[:]=[(x,y,h+FLOOR) for x,y,h in vertices]
    triangle_count+=sum(len(f)-2 for f in faces)
print('Pier triangle count',triangle_count,flush=True)
g.flush('ark_pier',attributes)
