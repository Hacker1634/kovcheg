"""Bayview • the ship's seed archive.

Local height starts at the finished floor. The pressed-metal beds, herbarium
trays and glass specimen vessels share batches across the room. Leaves are
folded geometry, so there is no alpha overdraw inside the transparent jars.
"""
import sys
from pathlib import Path
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).parent))
from forms import *
IV='f7eed6'; WHITE='fffdf3'; CREAM='d9cdb5'; NAVY='103954'; INK='0a2132'
GOLD='e6b65f'; TEAL='168d90'; MINT='64dbce'; CORAL='e64d37'; RED='a62a24'
WOOD='834834'; TAN='c68856'; BRASS='b77b35'; STEEL='839aa1'; DARK='1f4656'
LIGHT='biolight'; GLASS='bioglass'; LEAF='sign'; E='paint'
SIDES=(-1,1)
Z=Vector((0,0,1))
random.seed(694)
def radial(a):return Vector((cos(a),sin(a),0))

def tint_vertices(colors,ma):
    g.geo[ma][2][-len(colors):]=[(*linear(c),1.) for c in colors]

def cyl(x,y,z,t,r,c,ma=E,n=16,b=None,cap=True):
    b=b if b is not None else r
    v=[(x+rr*cos(tau*i/n),y+rr*sin(tau*i/n),h) for h,rr in ((z,r),(t,b)) for i in range(n)]
    f=[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)]
    g.add(v,f,c,True,ma)
    tint_vertices([tint(c,.73)]*n+[c]*n,ma)
    if cap:g.add(v[n:],[tuple(range(n))],c,False,ma)

def ring(x,y,r,z,width,c,ma=E,n=48,span=tau,begin=0.,pitch=0.):
    v=[]
    for i in range(n+1):
        a=begin+span*i/n
        for d in (r-width*.5,r+width*.5):
            v.append((x+d*cos(a),y+d*sin(a),z+pitch*cos(a)))
    g.add(v,[(i,i+1,i+3,i+2) for i in range(0,n*2,2)],c,False,ma)

def shoot(p,q,r,b,c,n=6):
    p,q=Vector(p),Vector(q)
    axis=(q-p).normalized()
    a=axis.cross(Z if abs(axis.z)<.87 else Vector((0,1,0))).normalized()
    v=axis.cross(a)
    points=[u+rad*(cos(tau*i/n)*a+sin(tau*i/n)*v) for u,rad in ((p,r),(q,b)) for i in range(n)]
    col=[tint(c,(1 if i%2 else .81)*s) for s in (.76,1.) for i in range(n)]
    g.add(points,[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)],c,True)
    tint_vertices(col,'base')

def fruit(p,r,c,l=1.):
    p=Vector(p)
    if r>.046:
        orb(p,r,c,l,7)
        return
    g.add([p+radial(i*pi/2)*r for i in range(4)]+[p-Z*r*l,p+Z*r*l],
          [(i,(i+1)%4,5) for i in range(4)]+[((i+1)%4,i,4) for i in range(4)],c,True)
    tint_vertices([c]*4+[tint(c,.4),tint(c,1.35)],'base')

def orb(p,r,c,l,n=10):
    rings=[-.958,-.561,0.,.561,.958]
    points=[p+radial(tau*i/n)*r*sqrt(1.-u*u)+Z*r*u*l for u in rings for i in range(n)]
    f=[(n*j+i,n*j+(i+1)%n,n*(j+1)+(i+1)%n,n*(j+1)+i) for j in range(4) for i in range(n)]
    f.extend([tuple(reversed(range(n))),tuple(range(n*4,n*5))])
    g.add(points,f,c,True)
    tint_vertices([tint(c,.84+.26*u) for u in rings for i in range(n)],'base')

def leaf(p,ang,length,width,lift,droop,c,broad=False):
    p=Vector(p)
    f=radial(ang);side=radial(ang+pi*.5)
    tip=p+length*f+Z*lift
    mid=p+(tip-p)*.51+Z*droop
    crease=mid-Z*width*.27
    if broad:
        v=[p,p.lerp(mid,.62)+side*width*.8,mid.lerp(tip,.29)+side*width,
           tip,mid.lerp(tip,.29)-side*width,p.lerp(mid,.62)-side*width*.8,crease]
        ao=(.52,.83,1.,1.24,.93,.74,.71)
    else:
        v=[p,mid+side*width,tip,mid-side*width,crease]
        ao=(.54,.95,1.11,.82,.68)
    n=len(v)-1
    g.add(v,[(n,(i+1)%n,i) for i in range(n)],c,False,LEAF)
    tint_vertices([tint(c,k) for k in ao],LEAF)

def flower(p,r,c,k=6):
    for i in range(k):
        a=tau*i/k
        v=[p+radial(a)*r*.05,p+radial(a-.43)*r*.79+Z*.013,p+radial(a)*r+Z*.042,
           p+radial(a+.43)*r*.79+Z*.013]
        quad(*v,c,LEAF)
    fruit(p+Z*.019,r*.282,'ffd05c',.76)

def tuft(x,y,z,s,kind,count=12):
    palette=[('328951','84bc48','b3d752'),('0f6658','28a888','87d591'),
             ('337d42','55873a','bcca49'),('164f47','419852','89bd50')][kind%4]
    p=Vector((x,y,z))
    for i in range(count):
        u=(i+1)/(count+1)
        a=i*2.399+kind
        leaf(p,a,s*(1.-u*.73)*R(.84,1.05),s*R(.109,.192),s*(u+.19),s*.13,C(palette),kind%2)
    if kind in (0,1):
        q=p+Z*s*1.17
        shoot(p,q,s*.029,s*.017,'9bbb51',4)
        flower(q,s*.275,'ff8457' if kind==0 else 'ffe0ed')

def crown(p,w,scale):
    palette=('46934b','62aa46','409e4d','84c941','bed557','98c245','22886a')
    # Short branchlets are deliberately visible below the drip line.
    for j in range(6):
        a=j*2.399+scale
        q=p+radial(a)*R(.13,.254)*w+Z*R(.043,.212)*w
        shoot(p,q,.021,.011,'79613a',4)
        for k in range(12):
            b=a+k*2.399
            pt=q+radial(b)*R(.046,.133)*w+Z*R(.02,.156)*w
            leaf(pt,b,R(.158,.324)*w,.104*w,R(-.164,.102)*w,.072*w,C(palette),True)
        if j%2==0:
            anchor=q+radial(a)*.144
            shoot(q,anchor-Z*.119,.009,.006,'566b34',4)
            fruit(anchor-Z*.144,.072*w,C(['ffa837','ef6926','f18727']),1.28)
    for k in range(28):
        b=2.399*k+scale
        leaf(p+Z*(.056+.014*k)*w,b,w*R(.256,.453),.11*w,R(.035,.156)*w,.067*w,C(palette),True)

def tree(x,y):
    # The twisted trunk branches into several light-catching, tiered crowns.
    center=Vector((x,y,.51))
    for i in range(8):
        a=tau*i/8
        q=center+radial(a)*R(.44,.77)
        shoot(center+Z*.29,q,.165,.029,'865434',7)
        shoot(q,center.lerp(q,1.35)-Z*.045,.042,.016,'735535',5)
    path=[center+Vector(k) for k in [(0,0,0),(-.118,.014,.283),(-.103,.026,.606),
                                    (.116,.014,.867),(.209,-.01,1.112),(.128,.067,1.418),(-.132,.047,1.724)]]
    radii=[.296,.205,.178,.139,.108,.075,.026]
    for i in range(6):
        shoot(path[i],path[i+1],radii[i],radii[i+1]+.026,'95603a',10)
        orb(path[i],radii[i]+.024,'95603a',1.)
    tips=[(-.929,-.284,1.66),(.791,-.458,1.863),(.838,.411,1.753),
          (-.716,.511,1.948),(.099,.683,2.081),(-.434,-.552,2.098),
          (.552,-.116,2.325),(-.181,.016,2.454)]
    for i,(dx,dy,z) in enumerate(tips):
        p=path[min(2+i//2,5)]
        q=Vector((x+dx,y+dy,z))
        b=p.lerp(q,.69)-Z*.145
        shoot(p,b,.102-i*.005,.054,'875333',7)
        shoot(b,q,.059,.028,'997048',6)
        orb(b,.058,'875333',1.03,7)
        crown(q,.953 if i<6 else .82,i)
        for j in range(5):
            anchor=b.lerp(q,.31+j*.122)
            leaf(anchor,j*2.399,.143,.049,.112,.053,C(['337e3e','6cac34','a0c63f']),True)
    # Moss and small flowering descendants form a coloured ring at the roots.
    for j in range(21):
        a=tau*j/21
        r=R(.723,.996)
        tuft(x+cos(a)*r,y+sin(a)*r,.495,R(.166,.328),j%4,11)
    for j in range(44):
        a=j*2.399
        r=R(.66,1.158)
        orb(center+radial(a)*r,R(.043,.106),C(['948068','b3ae92','709b42']),.684,5)

def orrery(x,y):
    for a,b,r,t,c in [(0.,.122,1.861,1.798,INK),(.122,.171,1.809,1.807,GOLD),
                      (.171,.252,1.777,1.648,NAVY),(.252,.287,1.652,1.638,MINT),
                      (.287,.437,1.556,1.486,TEAL),(.436,.494,1.499,1.515,GOLD)]:
        cyl(x,y,a,b,r,c,LIGHT if c==MINT else E,48,t,False)
    cyl(x,y,.49,.5,1.495,NAVY,E,48)
    cyl(x,y,.501,.515,1.232,'5b6837','base',40)
    ring(x,y,1.28,.512,.033,MINT,LIGHT)
    for i in range(32):
        a=tau*i/32
        box(x+1.393*cos(a),y+1.393*sin(a),.513,.15 if i%4==0 else .081,.025,.014,
            GOLD if i%4 else IV,E,a)
    # An open meridian frame around the tree, with a luminous equatorial band.
    for side in SIDES:
        a=side*.516+pi*.5
        pts=[]
        for i in range(25):
            t=pi*i/24
            pts.append((x+1.548*cos(t)*cos(a),y+1.548*cos(t)*sin(a),.446+2.449*sin(t)))
        line(pts,.026,GOLD,E,6)
    for i in range(6):
        a=tau*i/6
        for r,z,c in [(1.585,2.,MINT),(1.605,2.055,'66ecce')]:
            ring(x,y,r,z,.029,c,LEAF if c==MINT else LIGHT,12,.85,a,.43)
            for j in range(12):
                u=a+.85*j/12
                v=a+.85*(j+1)/12
                def point(t,h):return x+r*cos(t),y+r*sin(t),z+.43*cos(t)+h
                quad(point(u,0.),point(v,0.),point(v,.019),point(u,.019),c,LIGHT)
        fruit(Vector((x+1.58*cos(a),y+1.58*sin(a),2.02+.43*cos(a))),.045,'fad05c')
    for j in range(53):
        a=j*2.399
        r=R(1.191,1.476)
        pt=Vector((x+r*cos(a),y+r*sin(a),R(.731,2.494)))
        w=R(.008,.025)
        pipe(pt-Z*w*1.77,pt+Z*w*1.77,w,'cffff1',LIGHT,4,w*.306)
    for radius,z,width in [(1.762,2.942,.054),(1.706,2.914,.025),(1.48,2.876,.018)]:
        cyl(x,y,z,z+width,radius,MINT,LIGHT,52,None,False)
    for i in range(12):
        a=tau*i/12
        box(x+1.746*cos(a),y+1.746*sin(a),3.051,.095,.191,.179,BRASS,E,a)
        box(x+1.746*cos(a),y+1.746*sin(a),2.988,.127,.148,.067,'98ffdb',LIGHT,a)
    tree(x,y)
def specimen(x,y,k):
    p=Vector((x,y,.552))
    if k==0:
        # Red heliconia, plane leaves cupped towards the lamp.
        for j in range(10):
            a=2.399*j
            tip=p+radial(a)*R(.112,.293)+Z*(.267+j*.089)
            shoot(p,tip,.022,.01,'78b84e',5)
            leaf(tip,a,.193,.112,.519,.084,C(['56b958','65a237','a9d05d']),True)
        for i in range(2):
            q=p+Vector((.124*i,-.133,1.197+i*.288))
            shoot(p,q,.021,.011,'b9c84e',5)
            for u in range(8):
                leaf(q-Z*.057*u,pi*(u%2),.107,.055,.12,.021,C([CORAL,'ff992c','ff472f']))
    elif k==1:
        # Desert prickly pear.
        for a,w,h,r in [(0,0,.722,.124),(.491,.303,.992,.085),(2.17,.339,.644,.081),
                        (3.957,.239,1.128,.099),(5.295,.294,.614,.086)]:
            q=p+radial(a)*w
            cyl(q.x,q.y,.538,.55+h,r,'54bb73','base',9,r*.92)
            cyl(q.x,q.y,.55+h,.62+h,r*.92,'83c36b','base',9,r*.55)
            for u in range(4):
                b=u*pi*.5
                start=q+radial(b)*r
                shoot(start,start+Z*h,.011,.008,'e0d576',4)
            flower(q+Z*(h+.068),.118,'ff4889')
    elif k==2:
        # A dwarf palm, preserved from the bay waterfront.
        q=p+Vector((.071,.019,1.27))
        shoot(p,q,.086,.055,WOOD,8)
        for j in range(7):
            a=p.lerp(q,(j+.36)/7)
            cyl(a.x,a.y,a.z,a.z+.038,.096-j*.003,TAN,'base',7)
        for j in range(9):
            a=j*2.399
            leaf(q,a,.484,.075,R(-.601,.234),.245,C(['46bf74','9bcb54','2c9c4a']),True)
        for j in range(4):fruit(q+radial(j*1.57)*.107-Z*.144,.078,'ff9746',1.31)
    elif k==3:
        # Young crop of wheat with staggered ears of grain.
        for j in range(11):
            a=j*2.399
            q=p+radial(a)*R(.084,.282)
            t=q+Z*R(.612,1.282)+radial(a)*.078
            shoot(q,t,.012,.008,'b8c160',4)
            for u in range(4):
                b=a+u*1.98
                leaf(q.lerp(t,u*.18),b,.147,.028,.271,.073,'a6c357')
            for n in range(5):fruit(t+Z*(.044*n)+radial(n*pi)*.022,.032,'ffcb59',2.07)
    elif k==4:
        # Water lilies, light petals arranged in two tiers.
        cyl(x,y,.551,.631,.513,'227b8d',E,16)
        for i in range(7):
            a=2.399*i
            q=p+radial(a)*.31+Z*R(.237,.818)
            shoot(p+Z*.046,q,.017,.012,'63ac69',4)
            cyl(q.x,q.y,q.z,q.z+.024,.183,'379575','base',9)
            if i%2==0:
                flower(q+Z*.062,.184,'ff68a3',8)
                flower(q+Z*.083,.12,'ffd0f4',6)
        for i in range(3):
            q=p+Z*(1.106+.113*i)+radial(i*2.3)*.199
            shoot(p,q,.016,.009,'448f6e',4)
            flower(q,.131,'ff93c4')
    else:
        # Climbing tomatoes.
        for i in range(3):
            a=i*2.399
            b=p+radial(a)*.149
            t=b+Z*R(1.163,1.51)
            shoot(b,t,.021,.012,'6b9b49',5)
            for j in range(11):
                u=j*2.399
                q=b.lerp(t,.2+.082*j)
                leaf(q,u,.282,.107,.099,.056,C(['509839','64b539','9bc849']),True)
                if j%3==0:fruit(q+radial(u)*.139-Z*.116,.089,'ff5128')
    for j in range(5):
        a=j*2.399
        tuft(x+.347*cos(a),y+.347*sin(a),.537,R(.104,.145),3,5)

def pod(x,y,k):
    # A complete shelf of individually protected climate cells.
    c=[CORAL,'faba4d',TEAL,'ffbd4c','fb93bb','b0d45c'][k]
    for h,t,r,u,col in [(0.,.179,.712,.705,NAVY),(.177,.224,.707,.675,GOLD),
                      (.221,.436,.662,.691,IV),(.432,.501,.72,.72,TEAL),(.499,.537,.696,.694,MINT),
                      (2.326,2.411,.645,.704,MINT),(2.403,2.516,.721,.721,GOLD),
                      (2.507,2.693,.711,.592,IV),(2.692,2.761,.605,.535,TEAL)]:
        cyl(x,y,h,t,r,col,LIGHT if col==MINT else E,18,u,h in (.499,2.507,2.692))
    cyl(x,y,.537,.543,.541,'503c26','base',18)
    cyl(x,y,.528,2.38,.618,'98dfff',GLASS,20,None,False)
    for s in SIDES:
        cyl(x+.637*s,y,.504,2.403,.044,GOLD,E,7)
        cyl(x+.629*s,y+.086,.499,2.34,.023,MINT,LIGHT,6)
    box(x,y+.646,1.436,.277,.121,2.017,NAVY)
    box(x,y+.58,1.435,.154,.03,1.791,MINT,LIGHT)
    for j in range(3):
        q=y-.641
        box(x-.142+j*.142,q,.337,.109,.114,.072,c if j==0 else TEAL,E)
    box(x,y-.706,2.569,.489,.083,.237,NAVY,E)
    for j in range(k+1):
        box(x-.169+j*.068,y-.752,2.571,.036,.014,.119,c,LIGHT)
    specimen(x,y,k)

def bench(x,y,s):
    # Moisture gauges, sample dishes, propagator trays and small LCD panels.
    for sign in SIDES:
        box(x+sign*1.817,y,.439,.586,1.589,.873,TEAL,E)
        for j in range(3):
            z=.219+j*.238
            box(x+sign*1.817,y+.794,z,.522,.039,.216,IV,E)
            box(x+sign*1.817,y+.835,z,.144,.048,.036,GOLD,E)
    box(x,y,.841,4.52,1.93,.155,NAVY,E)
    box(x,y,.947,4.65,2.,.102,IV)
    box(x,y,.979,4.66,2.011,.036,GOLD,E)
    box(x,y,1.,4.329,1.736,.021,DARK,E)
    # Work lamp and seedling bay.
    a=x+s*1.041
    for j in SIDES:
        box(a+j*.943,y-.63,1.637,.074,.133,1.306,TEAL,E)
        box(a+j*.943,y-.274,2.249,.097,.88,.096,GOLD,E)
    box(a,y-.228,2.32,2.137,1.116,.134,IV,E)
    box(a,y-.228,2.218,1.967,1.078,.065,MINT,LIGHT)
    for j in range(2):
        u=a-.497+j*.994
        box(u,y-.03,1.087,.898,1.236,.171,TEAL,E)
        box(u,y-.03,1.186,.83,1.175,.041,'554336')
        for k in range(6):
            v=u+(k%2-.5)*.381
            t=y-.422+(k//2)*.391
            tuft(v,t,1.197,R(.181,.363),(k+int(s>0)+j)%4,8)
        box(u,y+.583,1.089,.451,.023,.087,IV,E)
    # Data display with a bar chart and a soil-moisture trace.
    a=x-s*1.153
    box(a,y-.342,1.537,.193,.179,1.047,TEAL,E)
    box(a,y-.298,1.888,1.627,.136,.938,IV,E)
    box(a,y-.219,1.888,1.542,.033,.849,NAVY,E)
    box(a,y-.189,1.899,1.469,.013,.744,'19546d')
    for j in range(16):
        h=.149+.083*sin(j*.64)+.031*sin(j*2.184)
        box(a-.63+j*.084,y-.165,1.601+h*.5,.062,.015,h,MINT if j<12 else GOLD,LIGHT)
    line([(a-.638+i*.043,y-.166,2.061+.063*cos(.71*i)+.052*sin(i*1.015)) for i in range(31)],.009,'eeffac',LIGHT,4)
    for j in range(4):box(a-.584+j*.274,y-.17,1.907,.213,.015,.013,IV,LIGHT)
    box(a,y+.212,1.038,1.026,.413,.057,NAVY)
    for j in range(4):
        for i in range(9):
            box(a-.44+.112*i,y+.079+.089*j,1.074,.095,.075,.024,C([STEEL,IV,CREAM]))
    for j in range(4):
        u=a+s*(.317+j*.269)
        v=y+.664
        cyl(u,v,1.012,1.097,.094,IV,E,9)
        cyl(u,v,1.091,1.112,.083,C(['bfce4c',CORAL,'e4ab45','d0c680']),E,9)
    for j in range(3):
        u=x-.224+j*.228
        v=y-.294
        h=1.283+.087*j
        cyl(u,v,1.013,h,.096,C(['52b89b','68a9cf','ffaa61']),E,9)
        cyl(u,v,1.092,1.168,.097,IV,E,9)
        cyl(u,v,h,h+.047,.099,GOLD,E,9)
def seed_vault():
    # Long-term storage. Colour-coded drawer banks flank the central vault.
    y=120.387
    box(0,y,1.39,5.741,.923,2.77,NAVY,E)
    box(0,y,.098,5.8,1.052,.196,INK)
    box(0,y,2.781,5.793,1.034,.137,IV,E)
    box(0,y-.532,2.732,5.702,.033,.036,MINT,LIGHT)
    for s in SIDES:
        for x in (.996,2.78):box(s*x,y-.46,1.432,.061,.142,2.547,GOLD,E)
        for j in range(7):
            h=.417+j*.339
            shade=['51cc97','65d8d1','64afcd','84be4a','e4c04e','f79654','dd5d53'][j]
            for i in range(3):
                x=s*(1.343+i*.551)
                box(x,y-.483,h,.516,.074,.304,IV if (i+j)%3 else CREAM,E)
                box(x,y-.529,h,.437,.028,.131,TEAL,E)
                box(x,y-.549,h,.344,.019,.081,INK)
                box(x+s*.152,y-.562,h,.047,.021,.063,shade,LIGHT)
    # Bronze tree-of-life relief on the seal.
    for i,(r,c) in enumerate(((.902,GOLD),(.849,INK),(.768,MINT),(.714,TEAL),(.659,NAVY))):
        q=y-.472-.016*i
        pipe((0,q,1.447),(0,q-.029,1.447),r,c,LIGHT if c==MINT else E,32)
    q=y-.581
    for i in range(16):
        a=tau*i/16
        fruit(Vector((.807*cos(a),q,1.447+.807*sin(a))),.029,GOLD)
    for j in range(3):
        box(0,q,1.007+.058*j,.481+.107*j,.025,.029,MINT,LIGHT)
    for s in SIDES:
        line([(s*.076,q,1.168),(0,q,1.354),(s*.047,q,1.617),(s*.152,q,1.777)],.034,GOLD,E,6)
        for i in range(3):
            p=Vector((.032*s,q,1.319+.101*i))
            t=Vector((s*(.463-.133*i),q,1.475+.165*i))
            pipe(p,t,.025,GOLD,E,6,.015)
            quad((t.x,t.y,t.z),(t.x+s*.087,t.y,t.z+.011),(t.x+s*.138,t.y,t.z+.136),
                 (t.x-s*.013,t.y,t.z+.089),MINT,LEAF)
    box(0,q,2.536,1.406,.033,.035,GOLD,E)
    box(0,q,.347,1.406,.033,.035,GOLD,E)

orrery(0,114.4)
for s in SIDES:
    bench(s*5.875,109.35,s)
    for j in range(3):pod(s*(4.386+j*1.497),118.65,j+int(s>0)*3)
seed_vault()
count=0
for ma,(vs,fs,cs,sm) in g.geo.items():
    vs[:]=[(x,y,z-5.838) for x,y,z in vs]
    tris=sum(len(f)-2 for f in fs)
    count+=tris
    assert len(cs)==len(vs) and len(sm)==len(fs)
    print(ma,tris)
print("Seed archive triangles:",count)
g.flush('ark_garden')
