"""Cedar Heights, upper rooms. All positions are in the lot's Blender axes.

The stairs, open walls and floor slab are structural geometry. Furnishings
and fittings use the existing Inside material batches for distance culling.
"""
from math import cos,sin,tau
from mathutils import Vector
from houses_mesh import X,Y,Z,box,rail,face,tube,colour,rng,WALL,METAL,LIGHT
from houses_rooms import (pieces,art,pot,radio,book_stack,books,brushes,drawers,
                          shade,legs,tray,BRONZE,WALNUT,OAK,CREAM,MILK,INK,CLAY,
                          LEMON,TEAL,SIDES,FLOOR as BASE,CEILING as SOFFIT)

FLOOR,CEILING=4.72,7.57
LOWER,UPPER=-6.98,-11.22
NEAR,FAR=3.82,5.32
COUNT=18
RUN=(LOWER-UPPER)/COUNT
RISE=(FLOOR-BASE)/COUNT
ROOFS=((7.93,10.21),(7.88,10.06),(8.03,10.51))
FRONT=[(y-.78,y+.78,5.47,7.02) for y in (.73,3.94)]
REAR=[(-b,-a,l,h) for a,b,l,h in FRONT]
SIDE=[(x-.78,x+.78,5.47,7.02) for x in (7.38,10.73)]
PLASTER=('eee7d2','fff0d3','f7e1d1')
FLOORING=('c78d59','b37746','c18967')
TRIM=('779c9c','9ca979','9badab')
FEATURE=('3c737e','315665','884f50')
FABRIC=('588d9e','b7653f','7c9f96')
PIPE=('ffe7b0','ffda93','f6dab7')
ACCENT=('d6894e','d9a64b','be7353')


def frames(side,holes,window,idx,front=False):
    """Keep the panes empty here. Godot owns each individual sheet of glass."""
    for l,r,z0,z1 in holes:
        u=(l+r)/2
        window(side,u,(z0+z1)/2,r-l,z1-z0,2,shutters=front,clear=True)
        if front:
            for sign in SIDES:
                v=u+sign*.609
                side.box(.119,v,z0-.201,.148,.085,.244,MILK,bevel=.012)
                rail(side.p(.116,v,z0-.284),side.p(.25,v,z0-.078),.067,CREAM)
            if idx==2:
                side.box(.181,u,z1+.176,.297,2.184,.084,CREAM,bevel=.012)
    if front:
        side.box(.061,2.345,5.117,.114,6.272,.119,CREAM,bevel=.009)
        side.box(.073,2.345,5.179,.147,6.313,.037,MILK)
    else:
        side.box(.062,(-2.345 if side.axes[0]==-X else 9.06),4.604,.126,
                 6.318 if side.axes[0]==-X else 7.378,.141,CREAM,bevel=.014)


def structure(E,idx,eave):
    # Three rectangular pours leave a continuous open well over all 18 steps.
    deck=[(-12.63,-5.49,-.69,NEAR),(-12.63,UPPER,NEAR,5.38),(LOWER,-5.49,NEAR,5.38)]
    for a,b,c,d in deck:
        box((a+b)/2,(c+d)/2,(SOFFIT+FLOOR-.006)/2,b-a,d-c,FLOOR-SOFFIT-.006,CREAM)
        face([(a,c,4.715),(b,c,4.715),(b,d,4.715),(a,d,4.715)],'543f34')
        n=round((d-c)/.172)
        for j in range(n):
            low=c+j*(d-c)/n
            high=low+(d-c)/n-.003
            x=a
            while x<b-.002:
                end=min(b,x+rng.uniform(1.37,2.46))
                if b-end<.33:end=b
                face([(x,low,FLOOR),(end-.004,low,FLOOR),(end-.004,high,FLOOR),(x,high,FLOOR)],
                     colour(FLOORING[idx],rng.uniform(.83,1.11)),ao=[.88,.93,1.,.98])
                x=end
    box(-9.06,2.345,(CEILING+eave)/2,7.50,6.43,eave-CEILING,PLASTER[idx])
    walls=[(E(-5.31,0),-.87,5.56,FRONT),(E(-12.81,0,-X),-5.56,.87,REAR),
           (E(0,5.56,Y),5.31,12.81,SIDE),(E(0,-.87,-Y),-12.81,-5.31,[])]
    for n,(s,a,b,holes) in enumerate(walls):
        for l,r,z0,z1 in pieces(a,b,SOFFIT,CEILING,holes):
            s.box(-.09,(l+r)/2,(z0+z1)/2,.18,r-l,z1-z0,PLASTER[idx] if n!=3 else FEATURE[idx],ao=.76)
        # A continuous picture rail above the lintels and a painted cornice.
        for z,depth,h,tint in [(7.242,.062,.047,TRIM[idx]),(7.495,.108,.141,CREAM),
                                (7.538,.166,.057,MILK)]:
            s.box(-.179-depth*.5,(a+b)/2,z,depth,b-a,h,tint,bevel=.007)
        for l,r in ([(a,-LOWER),(-UPPER,b)] if n==2 else [(a,b)]):
            s.box(-.202,(l+r)/2,4.808,.047,r-l,.176,TRIM[idx],bevel=.009)
            s.box(-.206,(l+r)/2,4.884,.06,r-l,.039,CREAM)
        for l,r,z0,z1 in holes:
            for sign in SIDES:
                k=l if sign<0 else r
                s.box(-.042,k,6.245,.314,.044,1.55,MILK)
                s.box(-.212,k+sign*.05,6.245,.081,.117,1.668,CREAM,bevel=.009)
            s.box(-.039,(l+r)/2,z1,.311,1.56,.052,MILK)
            s.box(-.224,(l+r)/2,z1+.055,.087,1.828,.133,CREAM,bevel=.008)
            s.box(-.219,(l+r)/2,z0-.106,.065,1.727,.152,TRIM[idx])
            s.box(-.083,(l+r)/2,z0-.021,.497,1.847,.093,CREAM,bevel=.01)
    stairs(idx)


def stairs(idx):
    mid=(NEAR+FAR)/2
    wood=FLOORING[idx]
    for j in range(COUNT):
        x=LOWER-j*RUN
        z=BASE+(j+1)*RISE
        box(x-.016,mid,z-RISE/2-.021,.034,1.494,RISE+.007,CREAM)
        box(x-.5*RUN+.004,mid,z-.027,RUN+.024,1.50,.054,colour(wood,.91+.09*cos(j*2.7)),b=.008)
        box(x+.016,mid,z-.028,.027,1.508,.046,colour(wood,.65),b=.009)
        box(x-.028,mid,z-.043,.109,1.491,.035,MILK)
        box(x-.036,mid,z+.001,.016,1.468,.003,colour(wood,.44))
    for y in (NEAR+.047,FAR-.05):
        rail((LOWER-.072,y,BASE-.074),(UPPER-.026,y,FLOOR-.111),.093,TRIM[idx],d=.251,bevel=.011)
    rail((LOWER-.087,mid,BASE-.128),(UPPER-.024,mid,FLOOR-.18),1.365,MILK,d=.054)
    # Thin hardwood rails on the ascent and the two edges of the well.
    y=NEAR+.043
    top=lambda n:BASE+(n+1)*RISE+.913
    for j in range(COUNT):
        x=LOWER-(j+.48)*RUN
        base=BASE+(j+1)*RISE
        if j==0 or j==COUNT-1:
            box(x,y,(base+top(j))/2,.086,.084,top(j)-base,CREAM,b=.008)
            box(x,y,base+.126,.114,.112,.25,TRIM[idx],b=.009)
            box(x,y,top(j)-.062,.103,.101,.052,BRONZE,METAL)
        else:
            box(x,y,(base+top(j))/2,.031,.038,top(j)-base,'433e37',METAL)
    for off,w,col,d in [(0,.077,WALNUT,.073),(-.082,.031,BRONZE,.025)]:
        rail((LOWER-.044,y,top(-.29)+off),(UPPER+.031,y,top(COUNT-.65)+off),w,col,d=d,bevel=.009)
    # The upper landing is deliberately open on the -X side.
    for a,b,steps in [((UPPER,NEAR-.012),(LOWER,NEAR-.012),22),
                      ((LOWER,NEAR-.012),(LOWER,5.38),8)]:
        p,q=Vector((*a,FLOOR)),Vector((*b,FLOOR))
        rail(p+Z*.958,q+Z*.958,.092,WALNUT,d=.084,bevel=.014)
        rail(p+Z*.896,q+Z*.896,.044,BRONZE,METAL,d=.039)
        rail(p+Z*.113,q+Z*.113,.058,TRIM[idx],d=.062,bevel=.007)
        rail(p-Z*.094,q-Z*.094,.079,OAK,d=.222,bevel=.006)
        for j in range(steps):
            c=p.lerp(q,j/steps)
            if j%(steps//2)==0:
                box(*(c+Z*.465),.095,.095,.934,CREAM,b=.008)
                box(*(c+Z*.118),.127,.127,.236,TRIM[idx],b=.008)
                box(*(c+Z*.88),.12,.12,.084,BRONZE,METAL,b=.009)
            else:box(*(c+Z*.519),.028,.028,.804,'514939',METAL)


def stair_cupboard(E,idx):
    # Tucked under the tall end of the stair, clear of the lower passage.
    f=E(0,3.933,-Y)
    for j in range(6):
        x=UPPER+.269+.517*j
        h=2.485-.387*j
        c=colour(TRIM[idx],.9+.08*(j%2))
        f.box(-.225,x,1.563+h*.5,.512,.514,h,c)
        f.box(.067,x,1.563+h*.5,.069,.494,h-.031,CREAM,bevel=.01)
        f.box(.107,x,1.566+h*.5,.025,.413,h-.134,c)
        if j<4:
            for k in range(3):
                f.box(.128,x,1.563+h-.135-.043*k,.033,.32,.017,colour(c,.48))
        f.box(.143,x+.159,1.56+min(.891,h*.57),.048,.025,min(.17,h*.21),BRONZE,METAL,bevel=.006)
    for j in (1,5,9,13,16):
        x=LOWER-(j+.47)*RUN
        z=BASE+(j+.53)*RISE
        box(x+.007,4.11,z,.016,.143,.065,BRONZE,METAL)
        box(x+.017,4.11,z,.009,.12,.026,'ffe796',LIGHT)


def lighting(x,y,z,idx,stair=False):
    # Short suspension with a spun metal diffuser or a slatted bamboo shade.
    r=.23 if stair else .35
    tube((x,y,7.517),(x,y,7.57),.101,BRONZE,METAL,12)
    tube((x,y,z+.168),(x,y,7.53),.018,INK,METAL,7)
    tube((x,y,z+.043),(x,y,z+.221),r,CREAM if idx==1 else FEATURE[idx],WALL,20,r*.622)
    tube((x,y,z+.019),(x,y,z+.058),r+.004,BRONZE,METAL,20)
    tube((x,y,z+.009),(x,y,z+.022),r*.931,'fff7d3',LIGHT,20)
    tube((x,y,z+.203),(x,y,z+.244),r*.651,BRONZE,METAL,16)
    if idx==1:
        for j in range(16):
            a=tau*j/16
            p=Vector((x,y,z))
            u=Vector((cos(a),sin(a),0))*r
            rail(p+u+Z*.051,p+u*.635+Z*.214,.017,OAK)


def drapery(E,idx):
    # Front and rear pairs use gathered panels on bronze poles. The side
    # lights over the stairs get shorter folding Roman blinds.
    for f,windows in [(E(-5.49,0,-X),REAR),(E(-12.63,0,X),FRONT)]:
        for l,r,z0,z1 in windows:
            tube(f.p(.184,l-.28,7.175),f.p(.184,r+.28,7.175),.018,BRONZE,METAL,8)
            for sign in SIDES:
                u=(r+l)/2+sign*.83
                tube(f.p(.184,u+sign*.19,7.175),f.p(.184,u+sign*.28,7.175),.044,BRONZE,METAL,8)
                front=[]
                for z,w,bias in [(5.51,.287,.03),(5.961,.151,.02),(6.93,.35,-.054),(7.165,.355,-.057)]:
                    row=[]
                    for j in range(9):
                        row.append(f.p(.192+.022*(j%2)+.021*cos(j*.75),u+sign*bias+w*(j/8-.5),z))
                    if front:
                        for k in range(8):
                            face([front[k],front[k+1],row[k+1],row[k]],colour(PIPE[idx],.75 if k%2 else 1.))
                    front=row
                f.box(.243,u+sign*.02,5.961,.032,.162,.061,BRONZE,METAL,bevel=.008)
    f=E(0,5.38,-Y)
    for x in (-7.38,-10.73):
        for n in range(4):f.box(.108+n*.007,x,7.109-.058*n,.087,1.668,.073,PIPE[idx],bevel=.013)
        f.box(.114,x,6.88,.086,1.703,.035,OAK)


def soft(x,y,z,w,d,h,c,yaw=0.,pitch=0.):
    """Rounded linen pillows. Closely spaced rings give the edge a welt."""
    ax=Vector((cos(yaw),sin(yaw),0))
    ay=Z.cross(ax)
    up=Z*cos(pitch)-ay*sin(pitch)
    ay=ay*cos(pitch)+Z*sin(pitch)
    center=Vector((x,y,z))
    signed=lambda v:(abs(v)**.36)*(1 if v>0 else -1)
    rim=[ax*(w*.5*signed(cos(j*tau/16)))+ay*(d*.5*signed(sin(j*tau/16))) for j in range(16)]
    last=[]
    for level,width,brightness in [(-.48,.61,.8),(-.31,.91,.85),(-.043,1.,1.),
                                   (.022,1.013,1.25),(.285,.944,.96),(.48,.685,1.)]:
        row=[center+up*(level*h)+v*width for v in rim]
        if not last:face(row[::-1],colour(c,.64))
        else:
            for i in range(len(rim)):
                face([last[i-1],last[i],row[i],row[i-1]],colour(c,brightness),ao=[.88,.88,1.,1.])
        last=row
    face(last,c)


def upper_rug(x,y,w,d,idx):
    edge,field,thread=[('2b5660','598690','f2d3ab'),('8e4130','c26d45','f4ce90'),
                       ('5d706a','9bb29b','fbdeba')][idx]
    def rectangle(cx,cy,a,b,h,c):
        x0,x1,y0,y1=cx-a/2,cx+a/2,cy-b/2,cy+b/2
        z=FLOOR+h
        face([(x0,y0,z),(x1,y0,z),(x1,y1,z),(x0,y1,z)],c)
    box(x,y,FLOOR+.005,w,d,.009,edge)
    for sign in SIDES:
        for i in range(36):
            rectangle(x+sign*(w*.5+.031),y+((i+.5)/36-.5)*d,.082,.026,.008,thread)
    for inset,h,c in [(.065,.011,thread),(.082,.013,edge),(.137,.015,thread),(.159,.017,field)]:
        rectangle(x,y,w-inset*2,d-inset*2,h,c)
    for i in range(-4,5):
        a=x+i*(w-.42)/9
        for j in range(-2,3):
            b=y+j*(d-.44)/5
            k=(i+j+idx)%2
            if idx==0:
                # Woven herringbone repeat.
                for sign in SIDES:
                    u=sign*(w-.38)/18
                    verts=[(a,b-.05,4.739),(a+u,b+.10,4.739),(a+u,b+.157,4.739),(a,b+.007,4.739)]
                    face(verts if sign>0 else verts[::-1],thread if k else edge)
            elif idx==1:
                t=(w-.58)/18
                base=Vector((a,b,4.739))
                v=Vector((t,0,0))
                u=Vector((0,.145,0))
                face([base-v,base-u,base+v,base+u],edge if k else thread)
                rectangle(a,b,.12,.038,.021,field)
            else:
                for sign in SIDES:
                    rectangle(a+sign*.083,b,.027,.275,.019,thread if k else edge)
                    rectangle(a,b+sign*.081,.283,.027,.02,thread if k else edge)


def cabinets(E,idx):
    # Built-ins across the short return, next to the window and away from loot.
    x=-7.03
    f=E(0,-.212,Y)
    case=(WALNUT,'8b5636','678583')[idx]
    box(x,-.415,4.79,1.96,.437,.14,colour(case,.56))
    box(x,-.456,5.866,2.067,.4,2.034,colour(case,.55))
    for i in range(4):
        box(x+(i-1.5)*.675,-.405,5.856,.046,.506,2.066,case,b=.006)
    for z in (4.883,6.908):box(x,-.396,z,2.098,.548,.098,case,b=.015)
    for j in range(3):
        u=-x+(j-1)*.675
        if (idx==0 and j!=2) or (idx==2 and j!=0):
            shade_c=('e5d7b6',OAK,'d6b38b')[idx]
            f.box(.016,u,5.873,.056,.615,1.856,shade_c,bevel=.012)
            for sign in SIDES:
                f.box(.052,u+sign*.27,5.886,.026,.069,1.833,case)
            if idx==0:
                for z in (5.254,6.119):
                    f.box(.057,u,z,.027,.532,.058,case)
                for n in range(12):
                    f.box(.066,u,6.168+.048*n,.028,.473,.029,colour(shade_c,.74))
            else:
                for n in range(13):
                    f.box(.058,u+(n-6)*.036,5.873,.021,.015,1.747,'9c734f')
                for z in (5.026,5.691,6.719):
                    f.box(.062,u,z,.032,.49,.064,case)
            f.box(.087,u+(.211 if j==0 else -.211),5.734,.039,.037,.303,BRONZE,METAL,.012)
        else:
            for k in range(4):
                z=4.954+k*.463
                f.box(-.04,u,z,.421,.655,.049,case,bevel=.005)
                if (k+j)%3==0:
                    # Cloth archive box with a brass-rimmed card holder.
                    f.box(-.05,u,z+.158,.329,.568,.272,TRIM[idx],bevel=.016)
                    f.box(-.045,u,z+.295,.354,.587,.041,CREAM,bevel=.008)
                    f.box(.121,u,z+.18,.02,.162,.065,BRONZE,METAL)
                    f.box(.135,u,z+.18,.009,.124,.039,MILK)
                elif idx==1 and k==2:
                    # Vintage speaker cones.
                    f.box(-.051,u,z+.212,.291,.5,.386,'29292c')
                    for du,r in ((-.109,.122),(.127,.087)):
                        for level,rad,col in ((.1,r,BRONZE),(.116,r*.88,INK),(.125,r*.47,'665346')):
                            tube(f.p(level,u+du,z+.207),f.p(level+.017,u+du,z+.207),rad,col,METAL,12)
                elif idx==2:
                    for h in range(3):
                        f.box(-.043,u,z+.087+.098*h,.292,.486,.105,(PIPE[idx],FABRIC[idx],ACCENT[idx])[h],bevel=.035)
                else:
                    books(E(0,-.422,Y),u-.244,z+.025,8)
                if k>=1:f.box(.07,u,z-.029,.022,.517,.019,'ffe6ba',LIGHT)


def nightstands(E,idx):
    for sign in SIDES:
        x=-9.845+sign*1.404
        wood=(WALNUT,'9c5935','83978c')[idx]
        legs(x,-.411,FLOOR,.465,.396,.181,wood)
        box(x,-.428,5.061,.533,.426,.423,wood,b=.016)
        box(x,-.404,5.297,.571,.493,.061,OAK,b=.008)
        for i in range(2):drawers(E(0,-.236,Y),-x,4.959+i*.206,.529,.201,wood)
        if sign==-1 or idx==0:
            tube((x,-.4,5.329),(x,-.4,5.397),.124,BRONZE,METAL,12)
            tube((x,-.4,5.384),(x,-.4,5.641),.039,BRONZE,METAL,9)
            shade(x,-.4,5.592,.168,PIPE[idx])
        elif idx==1:book_stack(x,-.406,5.329,4)
        else:pot(x,-.39,5.329,.124,'d6905e')


def bedroom(E):
    x=-9.845
    legs(x,.463,FLOOR,2.04,1.996,.197)
    box(x,.419,4.973,2.095,2.134,.239,WALNUT,b=.047)
    box(x,.407,5.143,1.995,2.032,.208,CREAM,b=.082)
    box(x,-.589,5.395,2.121,.167,1.131,WALNUT,b=.034)
    for j in range(11):
        box(x+(j-5)*.183,-.477,5.628,.177,.133,.552,FEATURE[0],b=.064)
    # The duvet drapes over the sides and foot of the mattress. Colour bands
    # follow the same mesh so the embroidered stripes bend with the linen.
    yz=[(.027,-.03),(.067,.041),(.123,.067),(.232,.044),(.41,.026),(.72,.035),
        (.953,.017),(.975,.023),(1.044,.022),(1.085,.024),(1.212,.019),
        (1.318,.032),(1.414,.021),(1.483,-.019),(1.516,-.078),(1.522,-.193),(1.546,-.335)]
    tones=['e8ddc1',CREAM,PIPE[0],FABRIC[0],FABRIC[0],FABRIC[0],CREAM,'214b60',LEMON,
           '235667','327285',CREAM,FABRIC[0],'336379','326c80','548b94']
    last=[]
    for k,(y,h) in enumerate(yz):
        row=[]
        for i in range(25):
            u=(i-12)/12
            a=abs(u)
            offset=(.011*cos(i*2.03+y*5)+.008*sin(i*1.42+y*3))*(1+h)
            v=(.021 if a>.8 else .003)*cos(i*3+.4)
            xx=u*1.253 if a<=.75 else (1 if u>0 else -1)*(.94+.117*sin((a-.75)*5.97))
            dip=.342*(max(0.,a-.75)*4)**2.5
            row.append(Vector((x+xx+v,y+.014*sin(i*2.1),5.295+h-dip+offset)))
        if last:
            for j in range(24):
                loss=.84 if j%4==1 else 1.
                face([last[j],last[j+1],row[j+1],row[j]],colour(tones[k-1],loss))
        last=row
    for sign in SIDES:
        soft(x+sign*.471,-.139,5.403,.884,.571,.247,CREAM,sign*.044,-.19)
        soft(x+sign*.432,.096,5.473,.729,.432,.188,'a2c6c6',sign*.06,-.52)
    soft(x,.275,5.475,.478,.406,.202,'d69356',-.12,-.72)
    art(E(0,-.658,Y),-x,6.624,1.797,.917,1)


def salon(E):
    # A walnut baby grand with visible string bed, rim, keyboard and stool.
    x=-9.845
    outline=[(-.856,.803),(-.859,-.279),(-.799,-.458),(-.637,-.566),(-.38,-.604),
             (-.164,-.576),(.031,-.481),(.221,-.296),(.367,-.197),(.674,-.129),
             (.79,-.024),(.856,.131),(.856,.803)]
    p=[Vector((x+a,b,5.318)) for a,b in outline]
    face(p[::-1],'30252b')
    face([v+.185*Z for v in p],'a56838')
    for a,b in zip(p,p[1:]+p[:1]):
        d=.185 if a.y>.8 and b.y>.8 else .294
        face([a,b,b+d*Z,a+d*Z],'452a27')
        rail(a+Z*d,b+Z*d,.054,'2e2429',d=.047)
        rail(a+Z*.069,b+Z*.069,.013,BRONZE,METAL)
    for a,b in ((-.715,.641),(.715,.641),(-.469,-.297)):
        tube((x+a,b,4.754),(x+a,b,5.361),.033,'422f2c',WALL,8,.073)
        tube((x+a,b,FLOOR),(x+a,b,4.775),.063,BRONZE,METAL,8)
    for j in range(22):
        v=-.723+j*.069
        end=-.421+max(0.,v+.112)*.823
        rail((x+v,.561,5.539),(x+v,end,5.539),.008,BRONZE,METAL)
    for v in (-.68,-.236,.195,.622):
        rail((x+v,.559,5.543),(x+v*.78,-.365+max(0.,v+.263)*.606,5.543),.036,'c58742',METAL)
    box(x,.877,5.371,1.727,.251,.112,'362527',b=.017)
    box(x,.692,5.532,1.713,.092,.183,'2b2327',b=.014)
    box(x,.744,5.517,1.67,.019,.017,'c88549',METAL)
    for i in range(49):
        u=x+(i-24)*.033
        box(u,.879,5.452,.031,.216,.062,CREAM)
        if i%7 not in (2,6):
            box(u+.0165,.849,5.499,.018,.134,.043,INK)
    for sign in SIDES:
        box(x+sign*.841,.888,5.494,.069,.226,.182,WALNUT,b=.014)
        box(x+sign*.053,.691,4.975,.027,.032,.466,BRONZE,METAL)
        box(x+sign*.053,.788,4.765,.057,.207,.04,BRONZE,METAL,b=.009)
    legs(x,1.309,FLOOR,.851,.377,.385)
    box(x,1.302,5.067,.887,.414,.111,WALNUT,b=.023)
    soft(x,1.305,5.183,.924,.423,.157,'2c3b4e')
    for i in range(3):
        art(E(0,-.659,Y),-x+(i-1)*.956,6.525,.817,1.049,(i+2)%3)


def reading(E):
    x=-9.845
    legs(x,-.089,FLOOR,2.02,.919,.208)
    box(x,-.072,4.979,2.053,.912,.217,FEATURE[2],b=.064)
    box(x,-.499,5.329,2.059,.234,.885,FEATURE[2],b=.063)
    for sign in SIDES:
        soft(x+sign*.423,-.024,5.154,.823,.756,.227,'c78068')
        soft(x+sign*.411,-.271,5.511,.834,.56,.248,'c77b63',0,-1.34)
        box(x+sign*.931,-.064,5.203,.239,.927,.599,'9d4c40',b=.077)
        soft(x+sign*.651,.071,5.441,.406,.45,.207,PIPE[2] if sign>0 else TRIM[2],sign*.45,-1.05)
    # Low coffee table with smoked enamel insert, books and ceramic tea set.
    legs(x,1.191,FLOOR,1.67,.488,.357)
    box(x,1.191,5.104,1.774,.611,.084,WALNUT,b=.021)
    box(x,1.191,5.148,1.614,.473,.016,TRIM[2],b=.006)
    book_stack(x-.521,1.178,5.157,3)
    tray(x+.488,1.18,5.157,2)
    for j in range(2):
        u=x+j*.225-.214
        tube((u,1.155,5.156),(u,1.155,5.276),.063,TEAL,WALL,12,.079)
        tube((u,1.155,5.276),(u,1.155,5.281),.064,'563123',WALL,12)
    art(E(0,-.659,Y),-x,6.526,1.661,1.046,2)


def desk(E,idx):
    x=-12.328
    c=(TRIM[0],'84543a',OAK)[idx]
    legs(x,.65,FLOOR,.549,2.24,.759,c)
    box(x,.65,5.489,.604,2.374,.086,OAK,b=.017)
    box(x,-.162,5.149,.507,.649,.617,c,b=.018)
    for j in range(3):
        drawers(E(-12.108,0),-.162,4.946+j*.201,.637,.202,c)
    box(x,1.354,5.348,.504,.752,.202,c)
    drawers(E(-12.108,0),1.354,5.347,.722,.195,c)
    if idx==0:
        # A chart table, brass dividers and a miniature sailboat.
        box(x,.602,5.539,.468,.814,.012,CREAM)
        for i in range(6):
            box(x,.314+.112*i,5.548,.401,.005,.004,TRIM[0])
        for i in range(4):
            box(x-.173+i*.107,.602,5.55,.006,.704,.004,TRIM[0])
        for j in range(3):
            rail((x-.037,.288+j*.168,5.56),(x+.059,.459+j*.168,5.56),.021,TEAL)
        x0,y=-12.357,1.445
        box(x0,y,5.578,.139,.445,.087,FEATURE[idx],b=.029)
        box(x0,y,5.628,.145,.453,.019,CREAM)
        tube((x0,y,5.62),(x0,y,6.005),.009,OAK,WALL,6)
        for s in SIDES:
            pts=[(x0,y+s*.017,5.663),(x0,y+s*.181,5.663),(x0,y+s*.017,5.976 if s>0 else 5.881)]
            for vertices in (pts,pts[::-1]):face(vertices,CLAY if s<0 else CREAM)
        book_stack(x,-.202,5.532,4)
    elif idx==1:
        radio(x,1.232,5.534)
        # Bakelite record player with spindle and articulated tonearm.
        box(x,.36,5.604,.467,.613,.137,WALNUT,b=.022)
        for z,r,h,tint in [(5.675,.208,.018,BRONZE),(5.696,.201,.008,INK),(5.706,.059,.004,LEMON),(5.708,.01,.025,BRONZE)]:
            tube((x,.36,z),(x,.36,z+h),r,tint,METAL,18)
        tube((x-.154,.124,5.668),(x-.154,.124,5.754),.032,BRONZE)
        rail((x-.154,.124,5.752),(x+.035,.196,5.75),.017,BRONZE,METAL)
        pot(x,-.218,5.532,.111,CREAM)
    else:
        brushes(x,-.199,5.531)
        brushes(x,.032,5.531)
        for j in range(4):
            box(x+.025*sin(j),.731+.067*cos(j),5.535+.007*j,.449,.62,.006,CREAM)
        for j in range(6):
            box(x+.061*(j-2.5),.658,5.566,.05,.22,.006,(INK,TEAL,'78a68b',LEMON,CLAY,FEATURE[2])[j])
        pot(x,1.53,5.531,.142,TRIM[2])


def window_seat(idx):
    x,y=-6.166,4.791
    legs(x,y,FLOOR,1.18,.967,.158)
    box(x,y,5.004,1.263,1.019,.328,TRIM[idx],b=.024)
    for j in range(2):
        pos=x+(j-.5)*.615
        box(pos,y-.51,5.012,.586,.047,.264,OAK,b=.007)
        box(pos,y-.544,5.027,.129,.041,.039,BRONZE,METAL,b=.009)
    soft(x,y,5.19,1.309,1.058,.191,PIPE[idx])
    soft(x+.299,y+.222,5.41,.456,.453,.202,FABRIC[idx],-1.11,-.95)
    book_stack(x-.325,y-.173,5.298,3)


def clock_face(f,u,z,idx):
    for depth,radius,shade_c in ((.04,.367,WALNUT),(.079,.347,BRONZE),(.1,.311,CREAM)):
        tube(f.p(depth,u,z),f.p(depth+.039,u,z),radius,shade_c,WALL,32)
    for j in range(12):
        t=j*tau/12
        f.box(.144,u+.263*cos(t),z+.263*sin(t),.012,.024,.024,FEATURE[idx])
    for t,r in ((.605,.241),(2.47,.177)):
        rail(f.p(.157,u,z),f.p(.157,u+r*cos(t),z+r*sin(t)),.022,INK)
    tube(f.p(.158,u,z),f.p(.183,u,z),.028,BRONZE,METAL,9)


def furnish(E,idx):
    stair_cupboard(E,idx)
    lighting(-9.03,1.98,7.15,idx)
    lighting(-8.64,4.59,7.20,idx,True)
    drapery(E,idx)
    upper_rug(-9.711,1.495,3.951,2.571,idx)
    cabinets(E,idx)
    nightstands(E,idx)
    (bedroom,salon,reading)[idx](E)
    desk(E,idx)
    window_seat(idx)
    clock_face(E(0,5.354,-Y),-9.05,6.239,idx)
    # A gallery wall at both ends of the room and a low-reading wall light.
    art(E(-5.507,0,-X),-2.359,6.247,1.107,1.351,(idx+2)%3)
    art(E(-12.619,0),2.358,6.191,.898,1.146,idx)
    for x in (-11.55,-6.451):
        box(x,2.353,7.514,.116,5.912,.104,CREAM,b=.009)
    for x in (-11.406,-8.284):
        box(x,-.652,6.379,.146,.067,.267,BRONZE,METAL,b=.012)
        box(x,-.563,6.379,.109,.115,.196,'fff3d4',LIGHT,b=.009)
        for s in SIDES:box(x,-.57,6.379+s*.116,.161,.147,.044,BRONZE,METAL,b=.006)
