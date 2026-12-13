"""Stepped hillside gardens and accessible garage aprons for Cedar Heights."""
from math import sin,cos,tau,pi,sqrt
from mathutils import Vector
from houses_mesh import (
    face,rail,tube,box,namesign,colour,rng,X,Y,Z,AXES,
    WALL,ROOF,GLASS,METAL,LIGHT,LEAVES
)
IVORY="ede5d7"
TRIM="faf4e5"
IRON="28303a"
BLOOM=("fd527a","fe6b52","f97caa","ffd0df","fe3176")
BLUE=("839eff","8385d7","afbbf9","96bbfc","dcdafb")
GREEN=("61853b","527537","739638","45682c","899948")


def leaf(p,dir,length,color,wide=.28):
    """Folded, tapered individual blades, including undersides."""
    v=dir.normalized()
    t=v.cross(Z).normalized()*length*wide
    end=p+v*length
    m=p+v*length*.46
    edge=[p,m+t,end,m-t]
    shade=[.47,.85,1.08,.82]
    face(edge,color,LEAVES,ao=shade)
    face(edge[::-1],colour(color,.8),LEAVES,ao=shade[::-1])


def blossom(pos,r,c):
    """Florets with curled edges catching the light."""
    p=Vector(pos)
    rot=rng.random()*tau
    axis=Vector((cos(rot)*.68,sin(rot)*.68,1.)).normalized()
    u,v=axis.orthogonal().normalized(),None
    v=axis.cross(u)
    ring=[p+(u*cos(i*tau/6)+v*sin(i*tau/6)+axis*(.27 if i%2 else .48))*r for i in range(6)]
    for i in range(6):
        face([p,ring[i],ring[(i+1)%6]],c,LEAVES,ao=[.54,1.,1.16])
    face(ring[::-1],colour(c,.64),LEAVES)


def bouquet(x,y,z,r,seed,palette=BLOOM):
    p=Vector((x,y,z))
    for j in range(24):
        a=j*2.399
        d=Vector((cos(a),sin(a),rng.uniform(-.45,1.7)))
        leaf(p,d,r*rng.uniform(.77,1.42),rng.choice(GREEN))
    for i in range(10):
        a=i*2.399
        q=p+Vector((cos(a),sin(a),rng.uniform(.5,1.34)))*r*rng.uniform(.51,.96)
        leaf(p,q-p,(q-p).length,"688137",.081)
        c=palette[(seed+i//4)%len(palette)]
        for j in range(5):
            u=tau*j/5
            v=q+Vector((cos(u),sin(u),rng.uniform(.15,.83)))*r*.228
            blossom(v,r*rng.uniform(.179,.273),colour(c,rng.uniform(.72,1.34)))


def hanger(x,y,z,index):
    h=z-.596
    tube((x-.312,y,z),(x,y,z),.014,IRON,n=6)
    for j in range(3):
        a=j*tau/3
        tube((x,y,z),(x+.216*cos(a),y+.216*sin(a),h),.006,IRON,n=5)
    tube((x,y,h-.211),(x,y,h),.109,"9d5833",WALL,12,.226)
    tube((x,y,h-.04),(x,y,h+.006),.239,"cd8761",WALL,12)
    bouquet(x,y,h,.258,index)
    for i in range(9):
        a=i*tau/9
        s=Vector((x+cos(a)*.215,y+sin(a)*.215,h+.049))
        for j in range(rng.randrange(3,8)):
            q=s+Vector((cos(a)*.02,sin(a)*.02,-.045))
            leaf(s,q-s,.107,rng.choice(GREEN))
            if j%2==0:blossom(q,.048,rng.choice(BLOOM))
            s=q


def vine(x,y,z):
    p=Vector((x,y,z))
    for i in range(13):
        v=p+Vector((.008,.082*sin(i*.93)+max(i-9,0)*.119,.272 if i<11 else .055))
        tube(p,v,.036,"624331",WALL,6)
        for j in range(12):
            q=p+Vector((.22,rng.uniform(-.39,.33),rng.uniform(-.06,.27)))
            leaf(p,q-p,(q-p).length,rng.choice(GREEN))
            for k in range(3):blossom(q+Vector((.02,rng.random()*.107,rng.random()*.154)),.056,rng.choice(BLOOM))
        p=v


def hedge(x,y,z,w,d,h):
    """Rounded evergreen hedge with an outer layer of glinting leaves."""
    box(x,y,z+h*.5,w,d,h,"709040",LEAVES,.133,ao=.46)
    for j in range(int((w+d)*136)):
        a,b=rng.uniform(-.5,.5),rng.uniform(-.5,.5)
        c=rng.random()
        if j%3==0:a=.497
        elif j%3==1:b=.495 if a<0 else -.495
        else:c=1
        p=Vector((x+w*a,y+d*b,z+h*c-.032))
        ang=rng.random()*tau
        leaf(p,Vector((sin(ang),cos(ang),rng.uniform(.36,1.43))),rng.uniform(.068,.149),
             colour(rng.choice(GREEN),.68+c*.69),.38)


def solid(x1,x2,y1,y2,top,c,bottom=-1.69,mat=WALL):
    pts=[Vector((x,y,top(x,y) if callable(top) else top)) for x,y in
         ((x1,y1),(x2,y1),(x2,y2),(x1,y2))]
    face(pts,c,mat)
    for a,b in zip(pts,pts[1:]+pts[:1]):
        face([(a.x,a.y,bottom),(b.x,b.y,bottom),b,a],c,mat,ao=[.36,.36,1,1])


def driveway():
    def z(x,y):
        return -.125*y-(.94+y*.125)*x/4.41
    y1,y2=-5.116,-1.318
    solid(-4.41,0,y1,y2,lambda x,y:z(x,y)-.009,"968777")
    for j in range(5):
        for i in range(4):
            x1,x2=-4.41+i*1.1025+.0045,-4.41+(i+1)*1.1025-.0045
            a,b=y1+j*(y2-y1)/5+.004,y1+(j+1)*(y2-y1)/5-.004
            pts=[(x,y,z(x,y)) for x,y in ((x1,a),(x2,a),(x2,b),(x1,b))]
            face(pts,colour("dacaba",rng.uniform(.94,1.02)),ao=[.91,.99,1.,.96])
    solid(-.491,0,-.146,1.409,lambda x,y:-.125*y+(.125*y-.07875)*(-x/.47),"cfbfaf")


def steps():
    landing=1.54
    y=.63
    dz=(landing+y*.125)/10
    for i in range(9):
        x=-3.27+(.28*10/9)*(i+.5)
        top=landing-dz*(i+1)
        box(x,y,(top-1.071)*.5,.3111,1.554,top+1.00,"a89583")
        box(x+.012,y,top-.036,.331,1.57,.072,"d9d0c3",b=.01)
    for s in (-1,1):
        q=y+s*.776
        for j in range(3):
            x=-3.198+j*1.333
            z=landing-(x+3.27)/.28*dz-dz*.5
            box(x,q,z+.364,.129,.125,1.022,IVORY,b=.009)
            box(x,q,z+.904,.163,.161,.064,TRIM,b=.008)
        for off,w in ((.83,.083),(.154,.055)):
            rail((-3.266,q,landing+off-dz*.5),(-.467,q,landing+off-dz*10.5),w,TRIM,bevel=.012)
        for i in range(15):
            x=-3.044+.157*i
            z=landing-(x+3.27)/.28*dz-dz*.5
            box(x,q,z+.497,.036,.034,.689,IVORY)


def mailbox(x,y,z):
    post="926243"
    box(x,y,z-.636,.121,.133,1.252,post,b=.009)
    box(x,y,z-.029,.61,.205,.066,post,b=.009)
    rail((x,y,z-.275),(x+.244,y,z-.063),.071,post)
    box(x,y,z+.092,.608,.277,.189,IRON,METAL,.017)
    tube((x-.304,y,z+.172),(x+.304,y,z+.172),.141,IRON,METAL,18)
    tube((x+.299,y,z+.172),(x+.321,y,z+.172),.148,"414852",METAL,18)
    box(x+.31,y,z+.093,.022,.286,.179,"414852",METAL,.007)
    box(x+.352,y,z+.272,.093,.067,.017,"c5b59f",METAL)
    box(x+.112,y-.154,z+.217,.026,.023,.294,"c53531",METAL)
    box(x+.053,y-.154,z+.363,.144,.028,.083,"d83422",METAL)
    namesign("U.S.",x+.322,y,z+.171,.071,"cfb585")


def masonry(a,b,z0,z1,t=.186):
    a=Vector((a[0],a[1],0))
    b=Vector((b[0],b[1],0))
    v=b-a
    l=v.length
    v.normalize()
    u=v.cross(Z)
    n=round(l/.455)
    m=round((z1-z0)/.181)
    box(*((a+b)*.5+Z*(z0+z1)*.5),t-.04,l,z1-z0,"817467",axes=(u,v,Z))
    for k in range(m):
        h=(z1-z0)/m
        for j in range(n+(k%2)):
            lo=max(0,(j-.5*(k%2))*l/n)
            hi=min(l,(j+1-.5*(k%2))*l/n)
            c=rng.choice(("ada493","cab6a0","bfb2a3","ddd2ba","c3b4a1"))
            p=a+v*(lo+hi)*.5+Z*(z0+h*(k+.5))
            box(*p,t+rng.uniform(-.006,.017),hi-lo-.008,h-.007,c,b=.012,axes=(u,v,Z))
    for j in range(n):
        pos=a+v*((j+.5)*l/n)+Z*(z1+.038)
        box(*pos,t+.058,l/n-.006,.076,"d7cbb8",b=.01,axes=(u,v,Z))


def parcel(index,opening=False):
    solid(-14,0,-6.5,6.5,lambda x,y:-.125*y-.014,"6e833c",mat=LEAVES)
    solid(-14,-4.411,-6.5,6.5,.923,"74853a",mat=LEAVES)
    solid(-4.41,-.36,-6.499,-5.215,1.044,"829240",mat=LEAVES)
    solid(-4.41,-.365,-1.22,-.246,.811,"7b8b37",mat=LEAVES)
    solid(-4.41,-.401,1.556,6.499,.402,"7a8c3d",mat=LEAVES)
    solid(-5.31,-3.275,-.788,5.453,1.381,"a59680")
    driveway()
    steps()
    masonry((-.364,-6.478),(-.364,-5.13),.557,1.083)
    masonry((-4.39,-5.197),(-.478,-5.197),.38,1.072)
    masonry((-4.39,-1.218),(-.357,-1.218),.089,.968)
    masonry((-.365,-1.103),(-.365,-.192),-.23,.971)
    masonry((-.401,1.459),(-.401,6.451),-.868,.47)
    masonry((-3.17,1.574),(-.515,1.574),-.42,.46)
    masonry((-3.193,-.263),(-.478,-.263),-.083,.987)
    masonry((-3.399,1.666),(-3.399,5.482),.38,1.307)
    hedge(-1.026,3.994,.406,.834,4.24,(.69,.583,.732)[index])
    hedge(-1.852,-5.841,1.039,1.773,.82,.592)
    for j in range(7):
        bouquet(-2.893+j*.376,-.733,.878,rng.uniform(.276,.406),j+index)
    for j in range(8):
        y=1.991+j*.524
        bouquet(-1.839,y,.842,rng.uniform(.396,.537),j+index,BLUE if index!=1 else BLOOM)
        for k in range(10):
            v=Vector((rng.uniform(-.38,.26),rng.uniform(-.28,.28),rng.uniform(.31,.67)))
            leaf(Vector((-1.839,y,.402)),v,v.length,rng.choice(GREEN))
    for j in range(4):
        bouquet(-3.749,-5.927+j*.161,1.395,.371,j+index,BLUE)
        for k in range(10):
            v=Vector((rng.uniform(-.45,.32),rng.uniform(-.192,.191),rng.uniform(.36,.604)))
            leaf(Vector((-3.749,-5.882+j*.152,1.043)),v,v.length,rng.choice(GREEN))
    if index==0:vine(-4.214,-5.624,1.146)
    if index==2:vine(-4.163,-1.249 if opening else -1.455,.972)
    mailbox(-.646,-5.647,1.741)
