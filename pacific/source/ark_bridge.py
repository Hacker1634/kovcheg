"""Kovcheg • refuge deck, wheelhouse, radar tower and twin exhausts.

Blender coordinates are metres. Model about the ship's centreline and then
translate the whole group to Bayview's s=114. Each material is one batch.
"""
import sys
from pathlib import Path
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).parent))
from forms import *

D,H=-2.25,1.35
IV='f7eed6'; WHITE='fffdf3'; CREAM='d9cdb5'; NAVY='103954'; INK='0a2132'
GOLD='e6b65f'; TEAL='168d90'; MINT='64dbce'; CORAL='e64d37'; RED='a62a24'
WOOD='834834'; TAN='c68856'; BRASS='b77b35'; STEEL='839aa1'; DARK='1f4656'
SMALL='detail_brass'; LIT='detail_lamp'; PAINT='paint'; EDGE='detail_trim'
SIDES=(-1,1)

def rod(a,b,r,c,ma=SMALL,n=7):
    pipe(a,b,r,c,ma,n)

def rounded(x,y,z,w,d,r,n=5):
    return [(x+sx*(w*.5-r)+r*cos((j+i/n)*pi/2),
             y+sy*(d*.5-r)+r*sin((j+i/n)*pi/2),z)
            for j,(sx,sy) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1))) for i in range(n+1)]

def loft(bottom,top,c,ma='base',shade=.77,smooth=False,caps=True):
    n=len(top)
    f=[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)]
    if caps:f.extend([tuple(reversed(range(n))),tuple(range(n,n*2))])
    g.add(bottom+top,f,c,smooth,ma)
    g.geo[ma][2][-n*2:-n]=[(*tint(c,shade),1.)]*n

def slab(x,y,z,w,d,h,r,c,ma='base',n=5):
    loft(rounded(x,y,z-h,w,d,r,n),rounded(x,y,z,w,d,r,n),c,ma)

def plank_deck(x,y,z,w,d,r):
    slab(x,y,z-.012,w,d,.108,r,INK)
    # Caulked plank joints, varied end grains and contact shading at the walls.
    rows=round(d/.185)
    def half(v):
        t=max(0,abs(v)-d*.5+r)
        return w*.5-r+sqrt(max(0.,r*r-t*t))
    for j in range(rows):
        v=-d/2+j*d/rows
        u=v+d/rows-.008
        a,b=half(v),half(u)
        left,right=x-a,x-b
        first=True
        while left<x+a-.01:
            end=left+(R(.8,2.4) if first else R(2.4,4.2))
            first=False
            l,m=(x+a,x+b) if end>min(x+a,x+b)-.67 else (end,end)
            col=tint(TAN,R(.73,1.16))
            pts=[(left,y+v,z),(l-.007,y+v,z),(m-.007,y+u,z),(right,y+u,z)]
            quad(*pts,col,'teak')
            # Dark undercuts where planks tuck under the superstructure.
            for k,(px,py,_) in enumerate(pts):
                distance=max(abs(px)-7.,abs(py)-5.) if z==D else 2.
                fade=.63+.37*min(1.,max(.0,distance)/.78)
                g.geo['teak'][2][k-4]=(*tint(col,fade*(1 if k<2 else .94)),1.)
            left=right=l

rail_posts=set()
def railing(a,b,base,posts=0):
    p,q=Vector(a),Vector(b)
    length=(q-p).length
    posts=posts or max(1,round(length/1.49))
    for i in range(posts+1):
        x,y=p.lerp(q,i/posts)
        key=(round(x,3),round(y,3),base)
        if key in rail_posts:continue
        rail_posts.add(key)
        zpipe(x,y,base,base+.102,.099,NAVY,EDGE,8)
        zpipe(x,y,base+.1,base+1.045,.037,IV,'base',7)
        zpipe(x,y,base+.941,base+1.024,.055,GOLD,SMALL,7)
    for h,r,c,ma in [(.22,.017,STEEL,EDGE),(.47,.018,IV,EDGE),(.72,.022,IV,'base'),(1.035,.051,WOOD,PAINT)]:
        rod((*p,base+h),(*q,base+h),r,c,ma,7)

def rescue(x,y,z,sign,r=.39):
    # Four taped sectors and a loose grab line around a foam buoy.
    def torus(rad,tube,count,m,tape):
        vs=[];fs=[]
        for i in range(count):
            a=tau*i/count
            for j in range(m):
                b=tau*j/m
                ri=rad+tube*cos(b)
                vs.append((x+ri*cos(a),y+tube*sin(b),z+ri*sin(a)))
                a0=i*m+j;a1=i*m+(j+1)%m
                fs.append((a0,a1,(a1+m)%(count*m),(a0+m)%(count*m)))
        g.add(vs,fs,CORAL if tape else CREAM,True,EDGE)
        if tape:
            for i in range(count):
                if i%(count//4) in (2,3):
                    g.geo[EDGE][2][len(g.geo[EDGE][2])-len(vs)+i*m:len(g.geo[EDGE][2])-len(vs)+(i+1)*m]=[(*linear(WHITE),1.)]*m
    torus(r,.098,32,8,True)
    torus(r+.135,.012,24,4,False)
    for i in range(4):
        t=pi/6+pi*.5*i
        rod((x+r*cos(t),y,z+r*sin(t)),(x+(r+.14)*cos(t),y,z+(r+.14)*sin(t)),.017,IV,EDGE,5)

def rails():
    for s in SIDES:
        railing((-11.2,s*7.86),(11.2,s*7.86),D)
        for t in SIDES:
            railing((t*12.86,s*1.8),(t*12.86,s*6.2),D)
            def corner(a):return t*(11.2+1.66*cos(a)),s*(6.2+1.66*sin(a))
            for i in range(3):railing(corner(i*pi/6),corner((i+1)*pi/6),D,1)
            rescue(t*8.15,s*7.715,D+.59,s,.31)
        railing((-6.88,s*1.6),(-6.88,s*4.85),H)
        railing((-6.89,s*4.85),(-4.52,s*4.85),H)
        for x in (-11.1,11.1):
            # Bronze mushroom lights on the bulwark.
            zpipe(x,s*7.86,D+.98,D+1.24,.058,BRASS,SMALL,8)
            zpipe(x,s*7.86,D+1.19,D+1.42,.09,'ffdb8d',LIT,10)
            zpipe(x,s*7.86,D+1.41,D+1.49,.145,NAVY,PAINT,10,.07)
        for w,c,d in ((.09,IV,7.44),(.027,NAVY,7.32),(.07,IV,5.55)):
            box(0,s*d,D+.007,22,w,.008,c,EDGE)

def stair():
    count=20
    step=5/count
    rise=(H-D)/count
    for i in range(count):
        x=-12+(i+.5)*step
        z=D+(i+1)*rise
        box(x,0,z-rise*.5-.005,step,3.2,rise+.01,IV)
        box(x-.012,0,z-.019,step+.009,3.192,.042,TEAL,PAINT)
        box(x-.141,0,z-.008,.034,3.19,.028,GOLD,PAINT)
        for k in (.007,.054):box(x-k,0,z+.003,.014,3.133,.008,DARK,EDGE)
        if i%4==0:
            for side in SIDES:
                box(x-.126,1.26*side,z-.096,.014,.225,.043,'fff4bf',LIT)
    # Stringers close the base. Copper railing rises continuously on each side.
    for s in SIDES:
        y=s*1.595
        a=(-12,y,D);b=(-7,y,H)
        g.add([a,b,(-7,y,D)],[(0,1,2) if s==1 else (0,2,1)],NAVY)
        for i in range(6):
            x=-12+i;z=D+.72*i
            zpipe(x,y,z,z+1.065,.044,IV,'base',7)
            zpipe(x,y,z+.92,z+1.049,.057,GOLD,SMALL,7)
        for h,r,c in ((.072,.095,IV),(.41,.023,IV),(.69,.023,IV),(1.069,.058,WOOD)):
            rod((-12,y,D+h),(-7,y,H+h),r,c,PAINT,8)
        for i in range(4):
            x=-9.81+.72*i
            top=D+(x+12)*.72-.43
            box(x,y+s*.012,(top+D+.14)/2,.59,.032,top-D-.14,TEAL,EDGE)
            box(x,y+s*.041,D+.257,.59,.028,.074,GOLD,EDGE)
    for x,z in ((-12.31,D),(-6.68,H)):
        for y in range(-4,5):
            box(x,y*.34,z+.009,.135,.253,.016,GOLD,EDGE,angle=.32)

def refuge():
    # Shadow band, rolled gunwale, enamel stripe and a central aid-station badge.
    slab(0,0,H-.15,14,10,3.47,.69,IV)
    for z,extra,h,c in [(D+.23,.07,.22,NAVY),(D+.26,.069,.036,GOLD),(D+.4,.07,.11,TEAL),
                        (D+1.24,.08,.096,TEAL),(D+2.94,.04,.026,GOLD),(H-.19,.18,.23,NAVY),
                        (H-.142,.25,.05,GOLD),(H-.042,.3,.083,IV)]:
        slab(0,0,z,14+extra,10+extra,h,.69+extra*.5,c,PAINT)
    for s in SIDES:
        for i in (-5.06,-3.04,3.04,5.06):
            # Gasketed windows with a sky gradient, sun stripe and brass corners.
            y=s*5.055
            z=D+2.037
            box(i,y,z,1.79,.138,1.354,NAVY,PAINT)
            box(i,y+s*.061,z,1.663,.038,1.236,GOLD,EDGE)
            box(i,y+s*.081,z,1.61,.031,1.183,'388197','glass')
            for n in range(4,8):g.geo['glass'][2][n-8]=(*linear('12304c'),1.)
            box(i,y+s*.101,z+.171,1.567,.009,.038,'63b7c0',EDGE)
            box(i-.4,y+s*.11,z,.067,.067,1.207,NAVY,PAINT)
            box(i,y+s*.01,z+.744,1.95,.2,.074,IV)
            for side in SIDES:
                box(i+side*.8,y+s*.052,z-.66,.071,.061,.079,GOLD,SMALL)
        # Recessed sliding doors with pill-shaped lights and a central medical cross.
        box(0,s*5.026,D+1.392,3.15,.095,2.786,NAVY,PAINT)
        for side in SIDES:
            box(side*.701,s*5.073,D+1.333,1.369,.036,2.598,TEAL,PAINT)
            box(side*.701,s*5.091,D+.45,1.369,.015,.29,DARK,EDGE)
            for u in (-.11,0,.11):
                box(side*.701,s*5.104,D+.45+u,.866,.02,.025,IV,EDGE)
            for z,c,r in ((D+1.749,GOLD,.442),(D+1.749,NAVY,.394),(D+1.749,'498499',.347)):
                y=s*(5.107+(.442-r)*.36)
                rod((side*.768,y,z),(side*.768,y+s*.021,z),r,c,PAINT,16)
            box(side*.152,5.155*s,D+1.086,.053,.08,.48,IV,SMALL)
            box(side*1.72,s*5.094,D+2.49,.182,.123,.33,GOLD,PAINT)
            box(side*1.72,s*5.149,D+2.49,.106,.048,.253,'ffeb9d',LIT)
        box(0,s*5.134,D+1.58,.87,.054,.87,CORAL,PAINT)
        for w,h in ((.64,.204),(.204,.64)):box(0,s*5.164,D+1.58,w,.023,h,WHITE,EDGE)
        # Portholes, ventilator grilles and a brass handrail on the end walls.
        for j in (-3.54,-2.14,0.,2.14,3.54):
            if s==-1 and j==0:continue
            for i,(r,c) in enumerate(((.53,NAVY),(.455,GOLD),(.405,'29677d'))):
                rod((s*(7+i*.035),j,D+2.04),(s*(7.04+i*.035),j,D+2.04),r,c,PAINT,18)
            for q in range(5):box(s*7.052,j,D+.542+.084*q,.98,.038,.045,NAVY,EDGE,angle=pi/2)
        for t in SIDES:
            rod((t*1.85,s*5.124,D+1.043),(t*6.12,s*5.124,D+1.043),.036,GOLD,PAINT)
            for j in (2.,3.4,4.7,6.):rod((t*j,s*5,D+1.04),(t*j,s*5.133,D+1.04),.024,NAVY,SMALL)
def crest(x,y,z,r,side):
    # Sun above stylised swells, repeated on the stacks and on the companionway.
    def disk(d,rad,c):
        rod((x,y+side*d,z),(x,y+side*(d+.026),z),rad,c,PAINT,24)
    disk(0.,r,GOLD)
    disk(.026,r*.902,NAVY)
    disk(.053,r*.55,CORAL)
    for k in range(3):
        y1=y+side*(.092+.015*k)
        half=(.76-.132*k)*r
        for sign in SIDES:
            box(x+sign*.5*half,y1,z-r*(.053+k*.229),half+.005,.059,r*.153,
                [WHITE,MINT,TEAL][k],PAINT)

def bridge():
    # The glazing leans out fifteen degrees, keeping the deck visible at the helm.
    for sign in SIDES:
        box(-4.42,sign*3.294,H+1.677,.16,3.396,3.355,IV)
        # Seal the triangular returns where the inclined glass meets the aft wall.
        g.add([(-4.5,sign*4.925,2.273),(-4.5,sign*5.48,4.805),(-4.5,sign*4.925,4.805)],
              [(0,1,2)],IV,False,'sign')
        box(-4.439,sign*3.31,H+.252,.19,3.371,.488,NAVY)
        box(-4.44,sign*3.316,H+.577,.2,3.349,.088,GOLD,PAINT)
        box(-4.44,sign*1.654,2.788,.24,.122,2.882,TEAL,PAINT)
        box(-4.46,sign*1.652,2.799,.245,.097,2.773,GOLD,EDGE)
        y=sign*3.14
        for i,(r,c) in enumerate(((.855,NAVY),(.729,GOLD),(.636,'285475'))):
            rod((-4.506-i*.02,y,3.11),(-4.527-i*.02,y,3.11),r,c,PAINT,24)
        for t in (0.,pi/2):
            c=.609*cos(t);s=.609*sin(t)
            rod((-4.58,y-c,3.11-s),(-4.58,y+c,3.11+s),.036,IV,EDGE)
        for i in range(12):
            t=tau*i/12
            a,b=y+.788*cos(t),3.11+.788*sin(t)
            rod((-4.514,a,b),(-4.549,a,b),.031,GOLD,EDGE,6)
        for y in (sign*2.15, sign*4.05):
            box(-4.312,y,H+1.65,.065,.08,3.27,TEAL,EDGE)
    box(-4.415,0,4.522,.17,3.212,.55,IV)
    box(-4.534,0,4.322,.13,3.467,.144,TEAL,PAINT)
    box(-4.612,0,4.397,.088,1.396,.123,'b5ffdf',LIT)
    # Ring of window bays with radiused front corners, coaming and gasket details.
    sections=[((-4.5,-4.925),(6.1,-4.925),(-4.5,-5.48),(6.34,-5.48),6),
              ((6.1,-4.925),(6.925,-4.1),(6.34,-5.48),(7.48,-4.34),1),
              ((6.925,-4.1),(6.925,4.1),(7.48,-4.34),(7.48,4.34),5),
              ((6.925,4.1),(6.1,4.925),(7.48,4.34),(6.34,5.48),1),
              ((6.1,4.925),(-4.5,4.925),(6.34,5.48),(-4.5,5.48),6)]
    for p,q,u,v,bays in sections:
        p,q,u,v=(Vector(i) for i in (p,q,u,v))
        L=(q-p).length
        a=atan2((q-p).y,(q-p).x)
        def beam(w,z,h,d,c,ma='base',e=.0):
            mid=(p+q)*.5+Vector((sin(a),-cos(a)))*e
            box(*mid,z,w,d,h,c,ma,a)
        beam(L+.04,1.823,.932,.15,IV)
        beam(L+.051,1.483,.241,.179,NAVY,PAINT)
        beam(L+.059,1.641,.041,.19,GOLD,PAINT)
        beam(L+.061,2.107,.197,.193,TEAL,PAINT)
        beam(L+.072,2.276,.116,.281,WOOD,PAINT)
        beam(L+.078,2.327,.037,.244,GOLD,PAINT)
        beam(L+.071,2.192,.042,.212,'ffe7b0',LIT)
        top=4.805
        for i in range(bays):
            t=i/bays;f=(i+1)/bays
            lo,hi=p.lerp(q,t),p.lerp(q,f)
            up,dn=u.lerp(v,t),u.lerp(v,f)
            quad((*lo,2.309),(*hi,2.309),(*dn,top),(*up,top),'8bdae2','bridge_glass')
            # Solid extruded mullions. A brass facing is visible from both sides.
            for j in ([t] if i<bays-1 else [t,f]):
                l=p.lerp(q,j);h=u.lerp(v,j)
                rod((*l,2.281),(*h,top+.115),.093 if j in (0,1) else .071,NAVY,PAINT,8)
                for side in SIDES:
                    bias=Vector((sin(a),-cos(a)))*side*.068
                    rod((*(l+bias),2.314),(*(h+bias),top),.021,GOLD,EDGE,6)
            # Narrow transoms and staggered motors on the forward windscreen.
            rod((*lo.lerp(up,.876),4.435),(*hi.lerp(dn,.876),4.435),.033,NAVY,PAINT)
            if a==pi/2:
                side=(up+dn)*.5
                box(side.x-.098,side.y,4.524,.353,.389,.132,NAVY,EDGE)
                rod((7.375,side.y,4.455),(7.04,side.y+.338,2.853),.024,INK,EDGE)
                rod((7.04,side.y+.338,2.853),(7.04,side.y-.322,2.853),.033,INK,EDGE)
    # Coved ceiling, recessed radio displays and long luminaires.
    slab(1.38,0,4.941,12.79,11.38,.141,.951,IV)
    slab(1.38,0,5.158,13.,11.56,.227,.955,NAVY,PAINT)
    slab(1.38,0,5.214,13.119,11.633,.072,.963,GOLD,PAINT)
    slab(1.38,0,5.409,13.064,11.603,.192,.959,IV,PAINT)
    slab(1.38,0,5.46,12.571,11.047,.062,.891,TEAL,PAINT)
    for j in range(9):
        x=-4.+1.274*j
        box(x,0,4.766,.054,10.664,.074,CREAM,EDGE)
    for j in range(-2,3):
        z=4.728
        y=j*1.96
        for i in range(3):
            if j==0 and i==2:continue
            x=-2.673+3.839*i
            box(x,y,z,1.686,.235,.073,NAVY,EDGE)
            box(x,y,z-.04,1.498,.159,.044,'ffecb8',LIT)
    # Central compass rose engraved in the cabin sole.
    x,y=1.148,0.
    zpipe(x,y,H+.003,H+.012,1.732,NAVY,PAINT,48)
    zpipe(x,y,H+.012,H+.015,1.666,GOLD,PAINT,48)
    zpipe(x,y,H+.015,H+.019,1.623,TEAL,PAINT,48)
    zpipe(x,y,H+.019,H+.024,1.361,NAVY,PAINT,48)
    for i in range(32):
        a=tau*i/32
        box(x+cos(a)*1.489,y+sin(a)*1.489,H+.027,.19 if i%4==0 else .094,.026,.008,IV,EDGE,a)
    for i in range(8):
        a=tau*i/8
        def pt(t,l):return x+l*cos(t),y+l*sin(t),H+.028
        tip=pt(a,1.319 if i%2==0 else .855)
        ctr=pt(a,0.)
        g.add([ctr,pt(a-pi/8,.367),tip,pt(a+pi/8,.367)],[(0,1,2)],CORAL if not i else GOLD,False,EDGE)
        g.add([ctr,tip,pt(a+pi/8,.367)],[(0,1,2)],IV,False,EDGE)
    zpipe(x,y,H+.028,H+.042,.169,GOLD,EDGE,16)

def maps():
    # Map drawers, brass pulls, rolled charts, signal book and a portable receiver.
    x,y=-1.6,4.505
    box(x,y,H+.451,4.27,.727,.882,WOOD)
    slab(x,y,H+.981,4.382,.78,.093,.081,TAN,PAINT,3)
    for j in range(4):
        u=x+(j-1.5)*1.058
        for i in range(3):
            h=H+.209+i*.249
            box(u,y-.379,h,1.037,.026,.229,TAN,EDGE)
            box(u,y-.404,h,.172,.037,.059,GOLD,SMALL)
            box(u,y-.425,h,.115,.013,.028,IV,SMALL)
    for i in range(3):
        q=y-.19+i*.151
        rod((x-1.743+i*.091,q,H+1.055),(x-.819+i*.083,q,H+1.055),.07,IV,EDGE,12)
        rod((x-1.197,q,H+1.055),(x-1.115,q,H+1.055),.073,RED,EDGE,12)
    for j,c in enumerate((TEAL,NAVY,GOLD,RED)):
        a=j*.15
        box(x+.309,y,H+1.01+j*.063,.464,.32,.061,c,EDGE,a)
        box(x+.302,y,H+1.01+j*.063,.462,.33,.041,CREAM,EDGE,a)
    box(x+1.643,y,H+1.226,.799,.371,.482,DARK,PAINT)
    box(x+1.743,y-.189,H+1.283,.439,.021,.131,'ffe1a4',LIT)
    for j in range(7):
        box(x+1.337+j*.019,y-.193,H+1.231,.012,.018,.273,STEEL,EDGE)
    for j in range(4):
        rod((x+1.55+j*.114,y-.227,H+1.116),(x+1.55+j*.114,y-.201,H+1.116),.041,GOLD,EDGE)
    rod((x+1.929,y,H+1.367),(x+2.123,y,H+1.99),.011,STEEL,EDGE)

def helm():
    # Chart table with a raised glass navigation target and twin curved wings.
    slab(5.43,0,H+.157,2.181,5.456,.157,.363,INK)
    slab(5.488,0,H+.838,1.873,5.183,.694,.342,TEAL,PAINT)
    slab(5.488,0,H+.852,1.941,5.252,.144,.358,NAVY,PAINT)
    slab(5.39,0,H+.919,2.254,5.479,.106,.37,GOLD,PAINT)
    slab(5.39,0,H+1.021,2.283,5.479,.105,.369,WOOD,PAINT)
    slab(5.39,0,H+1.039,2.199,5.389,.031,.351,INK,PAINT)
    for c,r,z,h in ((GOLD,.512,2.388,.041),(NAVY,.475,2.429,.043),(MINT,.429,2.472,.016),(DARK,.387,2.488,.018),
                    (GOLD,.285,2.506,.032),(TEAL,.256,2.538,.057),('7effed',.224,2.595,.015)):
        zpipe(4.8,0,z,z+h,r,c,LIT if c in (MINT,'7effed') else PAINT,28)
    for i in range(16):
        a=tau*i/16
        box(4.8+.344*cos(a),.344*sin(a),2.514,.044,.024,.021,IV,SMALL,a)
    for side in SIDES:
        y=side*1.549
        box(5.825,y,2.582,1.013,1.924,.365,NAVY,PAINT)
        # Recessed radar, range rings, bearings and bank of rocker keys.
        x=5.302
        box(x,y,2.606,.061,1.827,.409,DARK,PAINT)
        box(x-.036,y,2.606,.026,1.734,.324,'115462',LIT)
        for j in range(4):
            q=y+side*(-.106+j*.252)
            for k in range(4):
                box(x-.053,q,2.509+.058*k,.009,R(.069,.184),.023,C([MINT,IV,GOLD]),LIT)
        yy=y-side*.536
        for r in (.135,.068):
            line([(x-.055,yy+cos(tau*i/16)*r,2.612+sin(tau*i/16)*r) for i in range(17)],.005,MINT,LIT,4)
        rod((x-.055,yy,2.612),(x-.055,yy+.072,2.711),.011,IV,LIT,6)
        for j in range(5):
            for i in range(3):
                u=4.57+.187*i
                v=side*(.723+j*.131)
                box(u,v,2.411,.147,.089,.045,STEEL,SMALL)
                box(u,v,2.441,.127,.072,.024,C([IV,TEAL,GOLD,RED]),LIT)
        for i in range(3):
            u,v=4.765,side*(1.59+i*.295)
            box(u,v,2.418,.617,.232,.053,NAVY,PAINT)
            box(u,v,2.45,.521,.048,.021,STEEL,EDGE)
            p=4.82-.077*i
            rod((p,v,2.455),(p-.104,v,2.649),.03,GOLD,SMALL)
            rod((p-.104,v-.071,2.649),(p-.104,v+.071,2.649),.054,RED if i==2 else IV,PAINT,9)
        box(4.613,y,H+.727,.124,1.041,.039,'ffe9a9',LIT)
    # Etched backlit coastline under glass.
    x=5.88
    box(x,0,2.455,.832,1.118,.114,NAVY,PAINT)
    box(x,0,2.522,.761,1.04,.022,'216777',LIT)
    for j in range(-3,4):
        box(x+.086*j,0,2.537,.006,.988,.005,'4cb7bb',LIT)
        box(x,j*.12,2.537,.719,.007,.005,'4cb7bb',LIT)
    line([(x+.14*cos(j*.39),j*.039,2.547) for j in range(-11,12)],.009,IV,LIT,4)
    for j in (-7,0,5):
        zpipe(x+.14*cos(j*.39),j*.039,2.549,2.563,.028,GOLD,LIT,8)
def funnels():
    # Copper-banded twin funnels, swept aft over the deckhouse.
    for sign in SIDES:
        y=sign*2.892
        def stack(z0,z1,r,b,c):
            def ring(z,w):
                return [(-2.51-.258*(z-5.46)+1.407*w*cos(tau*i/28),
                         y+w*sin(tau*i/28),z) for i in range(28)]
            loft(ring(z0,r),ring(z1,b),c,PAINT,.81,True)
        for z0,z1,a,b,c in [(5.43,5.86,1.58,1.523,NAVY),(5.86,6.037,1.524,1.47,GOLD),
               (6.037,6.39,1.47,1.347,IV),(6.39,10.392,1.347,1.254,CORAL),
               (6.735,6.912,1.363,1.352,IV),(9.574,9.78,1.296,1.298,IV),
               (9.78,9.867,1.317,1.328,GOLD),(9.867,10.932,1.326,1.23,NAVY),
               (10.932,11.081,1.28,1.268,INK)]:
            stack(z0,z1,a,b,c)
        for i in range(3):stack(10.03+.292*i,10.088+.292*i,1.329-.026*i,1.329-.026*i,TEAL)
        for sx in SIDES:
            for j in SIDES:
                x=-3.96+.638*sx
                zpipe(x,y+j*.414,11.08,11.419,.409,INK,'base',12)
                zpipe(x,y+j*.414,11.41,11.529,.443,DARK,'base',12)
                zpipe(x,y+j*.414,11.52,11.533,.337,'09151f','base',12)
        # Seal stem connects disk to curved stack.
        rod((-3.219,y+sign*1.059,8.243),(-3.219,y+sign*1.369,8.243),.82,NAVY,PAINT,24)
        crest(-3.219,y+sign*1.362,8.243,1.026,sign)
        for j in range(12):
            z=6.56+j*.281
            x=-4.422-.221*(z-5.46)
            rod((x,y-.269,z),(x,y+.269,z),.023,IV,EDGE)
        for j in SIDES:
            rod((-4.563,y+j*.253,6.03),(-5.628,y+j*.253,10.782),.033,STEEL,EDGE)

def signal_flag():
    def pt(t,v):
        lift=.256*sin(t*4.44)+.166*sin(t*8.46)
        return (.761-4.71*t,.036+t*.296+.685*sin(t*7.003),
                18.497+t*.228-2.156*v+lift-.23*v*sin(5.516*t))
    # A two-sided bicolour burgee with a white hoist and a gold rising sun.
    for i in range(32):
        for j in range(17):
            t=(i+.5)/32;v=(j+.5)/17
            c=NAVY if j<=11 else TEAL
            if (t-.468)**2*4.65+(v-.472)**2<.079:c=GOLD
            if j in (10,12) and .262<t<.717:c=IV
            if i<2:c=IV
            if j in (0,16):c=CORAL
            quad(pt(i/32,j/17),pt((i+1)/32,j/17),pt((i+1)/32,(j+1)/17),pt(i/32,(j+1)/17),c,'sign')

def radar():
    # Latticed tripod with tension stays. The live beacon is spawned by Godot.
    x=.8
    for z,b,t,r,c in [(5.454,6.287,1.482,1.27,NAVY),(6.287,6.467,1.37,1.379,GOLD),
                      (6.467,9.54,.573,.39,IV),(9.54,10.012,1.363,1.403,NAVY),
                      (10.012,10.147,1.454,1.44,GOLD),(10.147,13.139,.298,.24,IV),
                      (13.139,13.52,.864,.87,TEAL),(13.52,13.61,.894,.902,GOLD),
                      (13.61,15.486,.217,.151,IV),(15.486,15.667,.48,.494,NAVY),
                      (15.667,18.947,.11,.08,IV),(18.947,19.337,.145,.269,TEAL),
                      (19.337,19.49,.426,.404,GOLD)]:
        zpipe(x,0,z,b,t,c,PAINT,16,r)
    for i in range(4):
        a=tau*(i+.5)/4
        def frame(t):
            r=3.217-t*2.492
            return x+r*cos(a),r*sin(a),5.46+t*4.239
        rod(frame(0.),frame(1.),.097,IV,'base',9)
        for k in range(4):
            t=(k+1)/5
            v=frame(t)
            p=frame(t-.2)
            rod(p,(x,0,v[2]),.043,TEAL,'base')
            rod(v,(x,0,v[2]),.036,GOLD,'base')
        rod((x+math.copysign(1.93,cos(a)),math.copysign(3.98,sin(a)),5.46),(x,0,13.45),.013,INK,EDGE)
    for s in SIDES:
        rod((x,0,12.266),(x,s*3.747,12.266),.107,NAVY,'base')
        rod((x,0,11.146),(x,s*3.047,12.266),.068,IV,'base')
        rod((x,0,14.918),(x,s*3.69,12.266),.015,GOLD,EDGE)
        for j in range(3):
            y=(3.608-j*.713)*s
            zpipe(x,y,12.31,13.079+.42*j,.039,STEEL,EDGE,6)
            zpipe(x,y,13.037+.42*j,13.228+.42*j,.056,CORAL,PAINT,7)
        rod((x,0,14.637),(x+s*2.19,0,14.637),.061,IV,'base')
        rod((x,0,13.817),(x+s*1.979,0,14.637),.041,TEAL,'base')
    for z in (10.617,15.962):
        # Long white scanner bars with inset centre band.
        h=4.529 if z>11 else 5.964
        a=.501 if z>11 else -.74
        box(x,0,z,h,.301,.417,IV,PAINT,a)
        box(x,0,z-.1,h+.039,.312,.061,TEAL,PAINT,a)
        for side in SIDES:
            box(x+side*(h*.5-.128)*cos(a),side*(h*.5-.128)*sin(a),z,.256,.32,.443,CORAL,PAINT,a)
    signal_flag()

def radomes():
    for s in SIDES:
        x,y=4.236,s*3.465
        zpipe(x,y,5.46,5.836,.973,NAVY,PAINT,16,.838)
        zpipe(x,y,5.82,5.963,.78,GOLD,PAINT,16)
        zpipe(x,y,5.96,6.691,.633,IV,PAINT,16)
        for i in range(10):
            t=pi*(i/10-.5)
            b=t+pi/10
            zpipe(x,y,7.303+.942*sin(t),7.303+.942*sin(b),max(.01,.942*cos(t)),IV,'base',20,max(.01,.942*cos(b)))
        zpipe(x,y,7.178,7.296,.951,TEAL,PAINT,20)
        zpipe(x,y,7.304,7.339,.953,GOLD,PAINT,20)
        for j in range(3):
            q=5.71+.631*j
            zpipe(q,s*4.296,5.46,5.806,.099,IV,PAINT,9)
            zpipe(q,s*4.296,5.8,7.7+j*.498,.029,STEEL,'base',6)
        for j in range(4):
            u,v=6.714,(j*.658+.316)*s
            base=5.974 if j<2 else 5.795
            zpipe(u,v,5.452,base,.063,NAVY,PAINT,8)
            pipe((u-.256,v,base),(u+.325,v,base),.176,IV,PAINT,12,.253)
            rod((u+.31,v,base),(u+.359,v,base),.254,GOLD,PAINT,12)
            rod((u+.359,v,base),(u+.392,v,base),.197,INK,'base',12)
        # Raised navigation lights.
        y=s*5.09
        zpipe(-.032,y,5.45,5.861,.114,NAVY,PAINT,8)
        zpipe(-.032,y,5.831,6.317,.169,CORAL if s==1 else MINT,LIT,12)
        zpipe(-.032,y,6.311,6.438,.21,NAVY,PAINT,12,.09)

def brasswork():
    for s in SIDES:
        y=s*3.47
        # The boat seal and decorative brass inlay on the chart-table pedestal.
        for j in range(3):
            box(4.543,s*(1.281+j*.287),H+.372,.042,.022,.371,GOLD,SMALL)
        box(4.532,s*1.181,H+.384,.016,1.31,.048,GOLD,SMALL)
        for t in SIDES:
            box(4.534,s*1.166,H+.392+t*.079,.021,.971,.017,IV,SMALL)
        for j in (-3.54,-2.14,0.,2.14,3.54):
            if s==-1 and j==0:continue
            for i in range(8):
                t=tau*(i+.5)/8
                a,b=j+.493*cos(t),D+2.04+.493*sin(t)
                rod((s*7.039,a,b),(s*7.065,a,b),.027,STEEL,EDGE,6)
            # Polished glass highlight and twin hinge lugs.
            for k in SIDES:
                box(7.077*s,j+.44*k,D+2.04,.061,.092,.183,GOLD,SMALL)
            line([(s*7.114,j+.31*cos(.604+.177*i),D+2.04+.31*sin(.604+.177*i)) for i in range(6)],
                 .014,'69b4c8',EDGE,5)
    for x,r,c in ((4.518,.291,GOLD),(4.492,.262,NAVY),(4.462,.151,CORAL)):
        rod((x+.026,0,H+.424),(x-.014,0,H+.424),r,c,PAINT,24)
    for i in range(3):
        box(4.441,0,H+.373-.067*i,.031,.424-.083*i,.048,[IV,MINT,TEAL][i],EDGE)
    # A conductor's semicircular telegraph dial on the chart-table edge.
    for s in SIDES:
        x=6.01
        y=s*2.351
        h=2.607
        rod((x+.071,y,h),(x-.084,y,h),.236,GOLD,PAINT,20)
        rod((x-.084,y,h),(x-.097,y,h),.201,IV,EDGE,20)
        for j in range(13):
            t=pi*j/12
            c=NAVY if j<=9 else RED
            rod((x-.106,y+.137*cos(t),h+.137*sin(t)),(x-.106,y+.171*cos(t),h+.171*sin(t)),.008,c,EDGE,5)
        rod((x-.123,y,h),(x-.123,y+s*.049,h+.13),.011,CORAL,EDGE,6)
        rod((x-.131,y,h),(x-.107,y,h),.021,GOLD,EDGE,9)

def signal_room():
    # The overhead clock and a pair of flanking indicator banks leave the
    # centreline clear for the player's camera.
    for s in SIDES:
        y=s*1.146
        box(5.963,y,4.569,.651,1.631,.399,NAVY,PAINT)
        box(5.621,y,4.569,.034,1.573,.348,GOLD,EDGE)
        box(5.599,y,4.569,.022,1.539,.31,DARK,EDGE)
        for j in range(8):
            box(5.582,y+(j-3.5)*.177,4.621,.018,.129,.114,
                [MINT,TEAL,IV,GOLD,GOLD,MINT,CORAL,TEAL][j],LIT)
            box(5.582,y+(j-3.5)*.177,4.487,.02,.079,.036,STEEL,EDGE)
    for x,c,r in ((5.893,NAVY,.334),(5.586,GOLD,.309),(5.532,IV,.259)):
        rod((x+.371,0,4.5),(x,0,4.5),r,c,PAINT,28)
    for j in range(12):
        t=tau*j/12
        rod((5.52,.184*cos(t),4.5+.184*sin(t)),(5.52,.227*cos(t),4.5+.227*sin(t)),.009,NAVY,EDGE,5)
    for y,z in ((.043,.159),(-.116,-.037)):
        rod((5.514,0,4.5),(5.514,y,4.5+z),.012,RED if y<0 else INK,EDGE)
    # Port and starboard faces of the aft bulkhead: framing, pinstriping,
    # large chart showing the bay's evacuation route and its signal station.
    for s in SIDES:
        y=s*3.253
        box(-4.305,y,3.063,.073,1.66,1.817,WOOD,PAINT)
        box(-4.261,y,3.063,.024,1.597,1.752,GOLD,EDGE)
        box(-4.241,y,3.063,.023,1.545,1.702,NAVY,EDGE)
        if s==1:
            rod((-4.229,y,3.071),(-4.167,y,3.071),.662,TEAL,EDGE,28)
            rod((-4.168,y,3.071),(-4.142,y,3.071),.626,NAVY,EDGE,28)
            # A commemorative ship wheel.
            for j in range(8):
                t=tau*j/8
                def p(r):return (-4.105,y+r*sin(t),3.071+r*cos(t))
                rod(p(.101),p(.698),.038,TAN,EDGE)
                rod(p(.586),p(.64),.049,GOLD,EDGE)
            for x,r,c in ((-4.103,.104,GOLD),(-4.094,.071,BRASS)):
                rod((x+.061,y,3.071),(x-.073,y,3.071),r,c,EDGE,14)
            line([(-4.105,y+.499*sin(tau*i/32),3.071+.499*cos(tau*i/32)) for i in range(33)],.048,TAN,EDGE,7)
        else:
            for i in range(-4,5):
                box(-4.225,y+i*.151,3.067,.01,.006,1.496,TEAL,EDGE)
                box(-4.225,y,3.067+i*.166,.01,1.421,.006,TEAL,EDGE)
            for side in SIDES:
                def coast(j):
                    return (-4.215,y+.164*cos(j*.533)+side*.32,3.064+j*.05)
                line([coast(j) for j in range(-15,16)],.014,GOLD,EDGE,5)
                for i in range(13):
                    x,b,z=coast(2*i-12)
                    box(x,b+side*.074,z,.009,.121,.016,MINT,EDGE)
            def route(j):
                return (-4.207,y+.137*cos(j*.533),3.064+j*.05)
            line([route(j) for j in range(-14,15)],.016,IV,LIT,5)
            for j in (-14,-2,7,14):
                x,b,z=route(j)
                rod((x,b,z),(x+.028,b,z),.052,CORAL,EDGE,12)
    # Signal symbol on the approach and small backlit path markers.
    box(-4.586,0,4.58,.079,1.138,.368,NAVY,PAINT)
    x=-4.637
    rod((x,0,4.533),(x,0,4.645),.018,GOLD,LIT,6)
    rod((x-.009,0,4.646),(x+.016,0,4.646),.031,GOLD,LIT,10)
    for s in SIDES:
        for i in range(3):
            r=.083+i*.056
            line([(x,s*r*cos(j*.144),4.634+r*sin(j*.144)) for j in range(-6,5)],.011,MINT,LIT,5)
        for j in range(3):
            y=s*(.956+.244*j)
            box(-4.541,y,4.627,.035,.126,.094,GOLD,EDGE)
    for s in SIDES:
        for j in range(4):
            x=-6.472+.448*j
            line([(x,s*1.447,H+.021),(x+.163,s*1.222,H+.021),(x,s*.997,H+.021)],.022,GOLD,EDGE,5)

plank_deck(0.,0.,D,26.06,16.06,1.82)
plank_deck(0.,0.,H,14.07,10.07,.428)
rails()
stair()
refuge()
bridge()
maps()
helm()
brasswork()
signal_room()
funnels()
radar()
radomes()
tris=0
for ma,(vs,fs,cs,sm) in g.geo.items():
    vs[:]=[(x,y+114.,z) for x,y,z in vs]
    tris+=sum(len(f)-2 for f in fs)
    assert len(cs)==len(vs) and len(sm)==len(fs)
print("Wheelhouse triangles:",tris)
g.flush("ark_bridge")
