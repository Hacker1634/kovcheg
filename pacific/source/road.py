import sys
sys.dont_write_bytecode=True
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from forms import *
def floor(y):return -.125*(min(25,y)+max(0,y-35))
G='8d8882'
silver='a9a7a4'
black='282c33'
def strip(x,y,z,w,d,color,mat,slope=0.):
    """Top of flush inlays and grates. No hidden sides under the pavement."""
    a,b=w*.5,d*.5
    quad((x-a,y-b,z-b*slope),(x+a,y-b,z-b*slope),
         (x+a,y+b,z+b*slope),(x-a,y+b,z+b*slope),color,mat)

# Extend the existing cul-de-sac under the crest house. The level rear
# shelf hides the old end of the road from the upstairs windows.
for lo,hi in ((-100,-5.),(-5.,5.),(5.,100)):
    shade='dfd1bd' if lo==-5. else '99905c'
    quad((lo,-39.9,4.9875),(hi,-39.9,4.9875),(hi,-38,4.75),(lo,-38,4.75),shade,'paving')
    quad((lo,-60,4.9875),(hi,-60,4.9875),(hi,-39.9,4.9875),(lo,-39.9,4.9875),shade,'paving')

# The upper street terminates at the rose cottage. Fill under its rotated
# drive instead of exposing the tall end of the garage slab to the street.
def crest_apron(x0,x1):
    def pt(x,t):
        start=floor(-39.9)+.05+.125*(x-.05)
        return (x,-39.9+1.88*t,start*(1.-t)+4.765*t)
    for i in range(4):
        a=x0+(x1-x0)*i/4
        b=x0+(x1-x0)*(i+1)/4
        for j in range(3):
            c=j/3
            d=(j+1)/3
            quad(pt(a,c),pt(b,c),pt(b,d),pt(a,d),tint('dccabb',.94+.015*((i+j)%3)),'paving')
    for x in (x0,x1):
        a,b=pt(x,0),pt(x,1)
        a,b=(a,b) if x==x1 else (b,a)
        quad(b,a,(a[0],a[1],4.6),(b[0],b[1],4.6),'b9a794','paving')

crest_apron(1.368,5.166)
crest_apron(-1.359,.196)
def patch(a,b,y,u,z,c,ma):
    if y==25:
        quad((a,y,floor(y)+z),(b,y,floor(y)+z),(b,u,floor(u)+z),(a,u,floor(u)+z),c,ma)
        return
    # Godot places the cross-street gardens on a shared datum at -3.029.
    # Cut back the north hill and support the downhill basements, keeping
    # the fill below both dynamic aprons. Road and soil use identical seams.
    north=u==25
    folds=(19.67,20.4,31.65,32.5,33.5,46.56,48.5) if north else (21.5,23.42,36.57,40.44,53.56,56.)
    xs=[a]+sorted(v*d for v in folds for d in (-1,1) if a<v*d<b)+[b]
    ys=[y,5.6,8.0,22.2,22.3,23.9,u] if north else [y,36.1,38.,41.,52.1,58.,u]
    def pt(x,s):
        d=abs(x)
        h=floor(s)
        if north and 20.4<=d<=46.56 and 8<=s<u:
            h=-3.30 if s<=22.3 else -3.125
        elif not north and 23.42<=d<=53.56 and 36.1<=s<=52.1:
            h=-3.125 if s<=36.1 else -3.30-.108*max(0.,s-41.)
        return (x,s,h+z)
    for l,r in zip(xs,xs[1:]):
        for n,f in zip(ys,ys[1:]):
            quad(pt(l,n),pt(r,n),pt(r,f),pt(l,f),c,ma)
for s,t in ((-38,25),(25,35),(35,76)):
    patch(-100,100,s,t,0,'ffffff','asphalt')
    if s==25:continue
    for side in (-1,1):
        for y in range(s,t,2):
            end=min(t,y+2)
            cen=(end+y)/2
            # Recessed expansion joints, chipped kerbs and edging along gutter.
            h=floor(cen)
            n=end-y
            corner=abs(cen-30)<7
            pavement=tint('e7dbd1',R(.91,1.08))
            box(8.65*side,cen,h+.058,7.28,n,.12,'746a62','paving',slope=-.125)
            for x1,x2 in [(5.17,6.53),(6.54,8.35),(8.36,12.25)]:
                box((x1+x2)*.5*side,cen,h+.115,x2-x1,n-.014,.078,pavement,'paving',slope=-.125)
            c=C(['b44738','bd4336','b94033']) if (y%6 in (0,1,3,4) and y<43) else 'e6d9cd'
            box(side*5.076,cen,h+.073,.18,n-.011,.159,c,'curb',slope=-.125)
            box(side*4.86,cen,h-.026,.26,n-.012,.067,'bdb6af','paving',slope=-.125)
            if corner:
                box(5.47*side,cen,h+.155,.56,n-.05,.02,'df9b32',slope=-.125)
                for i in range(7):
                    for j in range(int(n*10)):
                        x=(5.23+.076*i)*side
                        ss=cen-n*.5+.07+.1*j
                        zpipe(x,ss,floor(ss)+.16,floor(ss)+.174,.018,'f9c143','base',6,.014)
        patch(*sorted((11.97*side,100*side)),s,t,.034,'99905c','paving')
        for s0 in ([-29.5,-11.,7.5,20.3] if s<0 else [42,65]):
            x=4.785*side;h=floor(s0)
            strip(x,s0,h+.021,.38,.84,'252423','base',-.125)
            for i in range(-8,9):
                z=s0+i*.046
                strip(x,z,floor(z)+.031,.36,.021,'78675a','chrome',-.125)
            for dx in (-.185,0,.185):
                box(x+dx,s0,h+.023,.025,.84,.02,'837967','chrome',slope=-.125)
    for i in range(390):
        x=R(3.2,5)*C([-1,1]);y=R(s,t if s<0 else 71)
        z=floor(y)+(.017 if abs(x)>4.72 else .005)
        a=R(0,tau);r=R(.025,.073)
        if abs(x)>4.95:continue
        vs=[(x+r*cos(a+u)*p,y+r*sin(a+u)*p,z-.125*r*sin(a+u)*p) for u,p in ((0,1),(pi/2,.4),(pi,1),(-pi/2,.4))]
        g.add(vs+[(x,y,z+.014)],[(i,(i+1)%4,4) for i in range(4)],C(['a05b25','b39131','7a622c','d99b37','987e3b','cc9130','e6ba58']))
# Continuous cross-street curb at top -3.029, where the generated entry
# ramps meet it. Recessed mortar joints are backed with concrete.
for side in (-1,1):
    for bank in (-1,1):
        y=30+bank*5.60
        box(side*31.5,y,-3.124,45,1,.15,'907f73','paving')
        for i in range(25):
            x=side*(9.9+i*1.8)
            strip(x,y+bank*.094,-3.029,1.79,.812,tint('e7dbd1',R(.91,1.06)),'paving')
            curb=C(['b34239','b0423a','bd4641']) if i in (0,1,2,12,13,23,24) else 'e6d9cd'
            box(x,y-bank*.458,-3.081,1.792,.166,.104,curb,'curb')
            strip(x,y-bank*.68,-3.118,1.794,.275,'c3bab0','paving')
def road_paint(x,y,w,d,slope=0.,color='dedcd1',height=.007):
    strip(x,y,floor(y)+height,w,d,color,'base',slope)

def reflector(x,y,across):
    # Low amber raised markers inside the centre stripe pair, bevelled so
    # they read even at a very shallow viewing angle.
    h=floor(y)+.004
    ring=[(-.046,-.06),(.046,-.06),(.046,.06),(-.046,.06)]
    shape=[]
    for level,size in ((0.,1.),(.019,.66)):
        for i,j in ring:
            dx,dy=(j,-i) if across else (i,j)
            shape.append((x+dx*size,y+dy*size,h+level-(0 if across else .125*dy*size)))
    g.add(shape,[(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,6,7)],'e1aa3b',False,'paint')

for i in [*range(-32,21,5),*range(41,74,5)]:
    reflector(0,i,False)
for side in (-1,1):
    # Narrow parking T marks, kept clear of signals and crosswalks.
    for s in (-30.,-23.7,-17.4,-11.1,52.,58.3,64.6):
        road_paint(4.47*side,s,.80,.087,-.125,'c5c2b9')
        road_paint(4.03*side,s,.081,.87,-.125,'d4cfc5')
    for i in range(10,55,5):
        reflector(side*i,30.,True)
    road_paint(side*8.92,30+side*2.39,.24,4.05,color='ccc9be')
    for bank in (-1,1):
        for i in (15.5,32.8,50.2):
            x,y=i*side,30+4.828*bank
            strip(x,y,-3.111,.823,.351,'353a3a','base')
            for j in range(-7,8):
                strip(x+j*.052,y,-3.102,.019,.329,'737770','chrome')
            for dy in (-.165,.165):
                box(x,y+dy,-3.106,.84,.022,.019,'938c80','chrome')
        for i in (21.5,27.8,34.1,40.4,46.7):
            road_paint(i*side,30+bank*4.44,.083,.82,color='c8c3b9')
            road_paint(i*side,30+bank*3.99,.82,.078,color='cdc8bb')

def overlook(side):
    # Three level platforms overlooking the bay, behind the public walking
    # corridor. All solid details begin more than 8.5 m from the centre.
    ivory,blue,iron='e9d8bd','318e8e','254755'
    for i in range(3):
        s=63.55+i*3.14
        h=floor(s)+.385
        box(side*10.63,s,h-.27,3.,3.128,.51,'bca88c','paving')
        box(side*10.63,s,h-.037,3.04,3.126,.074,ivory,'paving')
        # Two short risers run into the gradient rather than leaving a
        # single tall step under the downhill end of each overlook.
        box(side*8.985,s+.46,h-.34,.287,2.185,.395,'ccbcab','paving')
        box(side*8.69,s+1.,h-.411,.305,1.095,.252,'c9b9a2','paving')
        # Slate border and small brass inlays.
        box(side*9.39,s,h+.004,.13,3.113,.009,blue,'paving')
        for sign in (-1,1):
            box(side*9.39,s+sign*1.12,h+.014,.16,.16,.015,'d8a657','paint',angle=pi/4)
        # Thin cast-iron balustrade on a continuous stucco plinth.
        x=side*11.83
        box(x,s,h+.106,.34,3.13,.212,'cfb89e','paving')
        box(x,s,h+.234,.408,3.13,.068,ivory,'paving')
        for sign in (-1,1):
            y=s+sign*1.435
            box(x,y,h+.642,.237,.235,.782,'d8cbb5','paving')
            box(x,y,h+1.041,.316,.311,.071,ivory,'paving')
            box(x,y,h+1.105,.234,.236,.062,blue,'paint')
        for z in (.37,.926):
            box(x,s,h+z,.047,2.707,.039,iron,'paint')
        box(x,s,h+.977,.109,2.704,.066,'885339','paint')
        for j in range(-6,7):
            box(x,s+j*.195,h+.65,.026,.026,.568,iron,'paint')
        if i==1:
            # Low terracotta pots and folded agave leaves, vertex shaded.
            for j in (-1,1):
                x=side*10.32
                y=s+.718*j
                zpipe(x,y,h,h+.61,.307,'ae603f','base',12,.493)
                zpipe(x,y,h+.545,h+.648,.527,'e9a47b','base',12)
                zpipe(x,y,h+.649,h+.658,.451,'4e392e','base',12)
                for n in range(29):
                    a=n*2.399
                    dx,dy=cos(a),sin(a)
                    t=n/29
                    r=.69-.55*t
                    rise=.27+.81*t+R(-.12,.12)
                    base=(x+.1*dx,y+.1*dy,h+.644)
                    apex=(x+r*dx,y+r*dy,h+.66+rise)
                    mx,my,mz=x+r*.62*dx,y+r*.62*dy,h+.79+rise*.55
                    mid=(mx,my,mz-.041)
                    a1=(mx-.089*dy,my+.089*dx,mz)
                    a2=(mx+.089*dy,my-.089*dx,mz)
                    c=C(['67957b','347765','508876','7bb199','46715e'])
                    g.add([base,a1,mid,a2,apex],[(0,2,1),(1,2,4)],tint(c,.73),False,'sign')
                    g.add([base,mid,a2,apex],[(0,2,1),(1,2,3)],c,False,'sign')
            continue
        # Slatted seats with sand-cast feet, inlaid pins and tapered backs.
        x=10.62
        for j in (-1,1):
            y=s+j*.79
            box(side*x,y,h+.39,.648,.074,.081,iron,'paint')
            for d in (-1,1):
                xx=side*(x+d*.21)
                box(xx,y,h+.192,.067,.088,.384,iron,'paint')
                box(xx,y,h+.031,.153,.143,.061,iron,'paint')
            pipe((side*(x+.238),y,h+.32),(side*(x+.379),y,h+.947),.038,iron,'paint',6)
            box(side*x,y,h+.693,.545,.063,.059,'7a4531','paint')
            box(side*(x-.216),y,h+.56,.043,.063,.256,iron,'paint')
        for j in range(5):
            wood=C(['a9603e','b47045','975334','c47f49'])
            box(side*(x+(j-2)*.108),s,h+.461,.097,2.026,.061,wood,'paint')
        for j in range(4):
            wood=C(['b97749','994b30','ad5e37','be7246'])
            box(side*(x+.23+j*.025),s,h+.585+j*.111,.054,2.026,.096,wood,'paint')
        for dy in (-.79,.79):
            for j in (0,3):
                xx=side*(x+.199+j*.025)
                z=h+.585+j*.111
                pipe((xx, s+dy,z),(xx-side*.012,s+dy,z),.014,'bda37d','chrome',6)

for d in (-1,1):
    overlook(d)

# A small manhole cover with steel tread and inset rings.
x=-2.94;y=8.1
for h,r,c in ((.002,.416,'382e2c'),(.006,.391,'78635b'),(.008,.376,'362f2d'),(.011,.358,'594e43')):
    pipe((x,y,floor(y)-.09),(x,y+.125*(.09+h),floor(y)+h),r,c,'chrome',36)
for i in range(-5,6):
    for j in range(-5,6):
        if i*i+j*j>27:continue
        s=y+.058*j
        box(x+.058*i,s,floor(s)+.015,.043,.018,.009,'776758','chrome',angle=pi/4*(1-2*(i%2)))
# Vintage cast metal traffic signals with shades and a tapered mast arm.
def signal(x,y,d):
    z=floor(y)+.151
    for a,b,r,xr,c in [(0,.18,.21,.21,'53525a'),(.18,.31,.2,.153,'585960'),(.31,.9,.155,.135,'62636a'),(.9,1,.165,.165,'74757b'),(1,5.92,.1,.074,'85898c'),(5.92,6.03,.095,.075,'acada5')]:
        zpipe(x,y,z+a,z+b,r,c,'chrome',12,xr)
    for i in [1.32,2.52,2.9,5.12]:
        zpipe(x,y,z+i,z+i+.047,.121,'a5a7a9','chrome')
    pts=[(x+d*i*.48,y,z+5.23+.72*(1-(1.-i/10)**2)) for i in range(11)]
    line(pts,.082,'899396','chrome',10)
    for xx,h in [(x+4.64*d,z+5.46),(x+.36*d,z+2.25)]:
        pipe((xx-.3*d,y,h),(xx,y,h),.05,'666761','chrome')
        box(xx,y,h,.45,.245,1.16,'444135','paint')
        box(xx,y-.134,h,.395,.06,1.105,'191f24')
        for i,col in enumerate(('7c2621','684420','3af5b3')):
            zz=h+.34*(1-i)
            pipe((xx,y-.18,zz),(xx,y-.199,zz),.142,col,'light' if i==2 else 'glass',16)
            for j in range(12):
                a=pi*(j/12-.07);b=pi*((j+1)/12-.07)
                def point(u,l):return xx+.164*cos(u),y-.16-l,zz+.164*sin(u)
                quad(point(a,0),point(b,0),point(b,.198+.066*sin(b)),point(a,.198+.066*sin(a)),black,'sign')
    box(x,y-.2,z+1.5,.19,.16,.25,'d4953d','paint')
    pipe((x,y-.28,z+1.5),(x,y-.315,z+1.5),.05,'3f3c33','chrome')
signal(-5.64,23.44,1)
signal(5.69,36.64,-1)
# Douglas fir utility poles with braces, metal straps and separated ceramic caps.
poles=[-15,4,23.7,46,72]
for i,y in enumerate(poles):
    x=6.01
    z=floor(y)+.149
    zpipe(x,y,z,z+9.84,.166,'76503b','base',14,.108)
    box(x,y,z+9.45,2.44,.151,.184,'84563c')
    for s in (-1,1):
        pipe((x,y-.09,z+8.66),(x+.92*s,y-.09,z+9.43),.026,silver,'chrome')
        for x1 in (.53,.996):
            xx=x+x1*s
            zpipe(xx,y,z+9.51,z+9.79,.028,'42423b')
            for k in range(3):zpipe(xx,y,z+9.65+.048*k,z+9.695+.048*k,.068,'5f493e','paint',9,.04)
            if i<len(poles)-1:
                t=poles[i+1]
                def wire(a):
                    return (xx,y+(t-y)*a,z+9.79+(floor(t)-floor(y))*a-4*a*(1-a)*(t-y)*(.035 if x1>.8 else .046))
                line([wire(j/22) for j in range(23)],.016,'302b27','base',5)
    for h in (.28,.4,1.6,6.8,7.22,8.92):
        zpipe(x,y,z+h,z+h+.047,.17 if h<2 else .137,'75716f','chrome')
    if i%2==0:
        zpipe(x-.328,y,z+7.13,z+8.03,.25,'98a1a0','paint',18)
        for h in [7.17,7.92,8.02]:zpipe(x-.328,y,z+h,z+h+.034,.27,silver,'chrome')
# Mailboxes and wooden posts.
for x,y in [(-5.88,3.66),(-6.07,16.64),(-5.8,41.05)]:
    z=floor(y)+.154
    box(x,y,z+.6,.136,.136,1.2,'ad8964')
    box(x+.1,y,z+1.02,.58,.106,.1,'ac875e')
    z+=1.17
    box(x+.16,y,z,.555,.267,.235,'38404a','paint')
    pipe((x-.118,y,z+.099),(x+.44,y,z+.099),.136,'394352','paint',24)
    box(x+.449,y,z,.02,.27,.222,'686664','chrome')
    pipe((x+.443,y,z+.1),(x+.461,y,z+.1),.137,'666566','chrome',20)
    box(x+.471,y,z+.222,.029,.052,.027,'a5a09a','chrome')
    box(x+.18,y-.143,z+.153,.025,.017,.24,'c53932','paint')
    box(x+.23,y-.143,z+.245,.109,.017,.063,'df4535','paint')

# Low seawall-style masonry closes the public pavement only where a yard
# does not already have a wall. Leave each stair apron and driveway open.
def parapet(a,b,z1,z2,h=.7):
    p,q=Vector((*a,z1)),Vector((*b,z2))
    span=Vector((q.x-p.x,q.y-p.y,0))
    count=max(1,round(span.length/.67))
    normal=span.normalized().cross(Vector((0,0,1)))
    def ledge(t,u,lo,hi,r,c):
        x,y=p.lerp(q,t),p.lerp(q,u)
        a,b=x+normal*r,y+normal*r
        z=Vector((0,0,lo))
        k=Vector((0,0,hi))
        if t==0:quad(a+z,a+k,x-normal*r+k,x-normal*r+z,c,'paving')
        if u==1:quad(b+z,y-normal*r+z,y-normal*r+k,b+k,c,'paving')
        quad(a+z,b+z,b+k,a+k,c,'paving')
        quad(a+k,b+k,y-normal*r+k,x-normal*r+k,c,'paving')
        quad(y-normal*r+z,x-normal*r+z,x-normal*r+k,y-normal*r+k,c,'paving')
    ledge(0,1,-.62,h,.111,'a28e77')
    for j in range(3):
        for i in range(count+j%2):
            lo=max(0,(i-.5*(j%2))/count)
            hi=min(1.,(i+1-.5*(j%2))/count)
            col=C(['c1a684','c1a78e','d9c7aa','d4b597','ceaf8f'])
            x,y=p.lerp(q,lo+.004/(count*.67)),p.lerp(q,hi-.004/(count*.67))
            z=Vector((0,0,h*j/3))
            k=Vector((0,0,h*(j+1)/3-.012))
            for side in (-1,1):
                aa,bb=(x,y) if side>0 else (y,x)
                u,v=aa+normal*.12*side,bb+normal*.12*side
                quad(u+z,v+z,v+k,u+k,col,'paving')
    ledge(0,1,h,h+.038,.135,'28666a')
    ledge(0,1,h+.038,h+.106,.16,'e9d8bd')

for d in (-1,1):
    # Close the ends of the upland sidewalk against the striped gates.
    parapet((7.42*d,-34.53),(8.64*d,-34.53),floor(-34.53)+.15,floor(-34.53)+.15)
    if d<0:
        parapet((-8.33,-34.53),(-8.33,-27.8),floor(-34.53)+.15,floor(-27.8)+.15)
    else:
        parapet((8.69,1.82),(8.69,7.88),floor(1.82)+.15,floor(7.88)+.15)
    for bank,lots in [(-1,(26,40)),(1,(30,47))]:
        # Front pavement corners at the junction, up to the crosswalk.
        y=30+5.6*bank
        box(8.67*d,y,-3.124,.681,1.,.15,'907f73','paving')
        strip(8.67*d,y+bank*.094,-3.029,.674,.812,'ded5c7','paving')
        box(8.67*d,y-bank*.458,-3.081,.68,.166,.104,'e6d9cd','curb')
        y=30+6.19*bank
        end=8.44 if d<0 else 8.78
        gaps=[]
        for lot in lots:
            for lower,upper in [(-5.116,-1.318),(-.146,1.409)]:
                a,b=sorted((lot+d*bank*lower,lot+d*bank*upper))
                gaps.append((a-.08,b+.08))
        for lo,hi in sorted(gaps)+[(52.68,52.68)]:
            if lo>end+.02:parapet((d*end,y),(d*lo,y),-3.029,-3.029)
            end=hi
        parapet((52.65*d,30+5.64*bank),(52.65*d,y),-3.029,-3.029)
    # Steps up to the waterfront outlooks and a return at the end of the lawns.
    parapet((d*8.15,61.63),(d*11.83,61.63),floor(61.63)+.15,floor(61.63)+.15)
    parapet((d*11.83,61.63),(d*11.83,62.12),floor(61.63)+.15,floor(62.12)+.15)
    for s in (65.12,68.26,71.4):
        box(d*10.46,s+.125,floor(s)+.078,2.7,.243,.602,'ddc8aa','paving')
        box(d*10.46,s+.121,floor(s)+.38,2.7,.243,.038,'efdec0','paving')

# Retaining wall and quay cap, built out to meet the timber pier.
box(0,75.44,-10.16,200,1.12,3.8,'9e9a87','paving')
for d in (-1,1):
    for i in range(24):
        x=d*(8+4*i)
        box(x,76,-9.6,3.98,.4,2.77,'948877','paving')
        box(x,76,-8.10,3.99,.72,.24,'e0cba6','paving')
        for s in (-1,1):
            box(x+s*1.88,76.26,-9.36,.19,.26,2.43,'624e3d')
        box(x,76.22,-9.99,3.99,.08,.54,'657165','paving')
        if i<9:
            for a in (-1.,1.):
                zpipe(x+a,76.,-8.,-6.93,.058,'204651','paint')
            for z in (-7.68,-7.41,-6.96):
                box(x,76.,z,4.,.074,.082,'245566' if z<-7 else 'f3d9b8','paint')
    parapet((d*11.83,71.32),(d*11.83,76.),floor(71.32)+.154,floor(76.)+.154)
    for i in range(6):
        x=d*(.37+.8*i)
        strip(x,73.75,floor(73.75)+.012,.38,1.8,'ecdcb3','paint',-.125)
g.flush('streetscape')
