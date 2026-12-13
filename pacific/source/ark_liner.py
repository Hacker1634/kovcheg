"""Ark expedition liner, hull and boat deck. Blender 5, metres, harbour datum.
Run with blender -b --factory-startup --python source/ark_liner.py
"""
import sys
sys.dont_write_bytecode=True
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from forms import *
from math import hypot,ceil

D=-5.85
M=114.
ink='0b2333'
petrol='103954'
blue='185875'
teal='168d90'
mint='70d6bc'
coral='e64d37'
gold='e6b65f'
ivory='f7eed6'
oak='955332'
black='0b1c28'
steel='95b7bb'
rail='e6e3d3'
cream='ffecc0'
glass='397592'
shadow='112835'
# Sections go from the transom to the stem. Extra stations bound embarkation gates.
stations=[(-40,6),(-38,9),(-34,11),(-28,12),(-20,12),(-16,12),
          (16,12),(20,12),(24,12),(30,11.3),(36,9.3),(42,6),(46,2),(47,.2)]
rim=[(x,M-w) for x,w in stations]+[(x,M+w) for x,w in reversed(stations)]

def segments(loop):
    return zip(loop,loop[1:]+loop[:1])

def curtain(low,high,col,ma='base',f=(.84,1.)):
    for (a,b),(c,d) in zip(segments(low),segments(high)):
        quad(a,b,d,c,col,ma)
        g.geo[ma][2][-4:]=[(*tint(col,k),1.) for k in (f[0],f[0],f[1],f[1])]

def face(pts,c,m='base'):
    g.add(pts,[tuple(range(len(pts)))],c,False,m)

def band(loop,z0,z1,col,ma='base',cap=False):
    a=[(x,y,z0) for x,y in loop]
    b=[(x,y,z1) for x,y in loop]
    curtain(a,b,col,ma)
    if cap:
        face(b,col,ma)
        face(a[::-1],col,ma)

def hull_rim(z,push=0):
    depth=max(0.,-z-2.95)
    return [(x*(1+.022*push-.012*depth),M+(y-M)*(1+push/12-.024*depth),D+z) for x,y in rim]

rows=[(-6,0,ink),(-4.7,0,'952e26'),(-4.4,0,coral),(-3.86,0,coral),(-3.8,0,ivory),
      (-3.68,0,ink),(-3.5,0,teal),(-3.42,0,ink),(-2.87,0,petrol),(-2.68,.06,blue),
      (-.75,.06,petrol),(-.69,.06,gold),(-.55,.06,blue),(-.52,.11,ivory),(-.39,.11,ivory),
      (-.34,.08,'a8b8ba'),(-.22,.08,teal),(-.18,.1,gold),(-.04,.1,ivory),(0.,0.,ivory)]
for (za,pa,_),(zb,pb,col) in zip(rows,rows[1:]):
    curtain(hull_rim(za,pa),hull_rim(zb,pb),col,'paint',(.8,1.15))
face(hull_rim(-6)[::-1],ink)
face(hull_rim(-.018),'523f35')
# Hand-drawn geometric capitals. Looking across the water from the mole.
def title(height,y,z):
    def slab(a,b,c,d):
        box((a+b)*height/2,y,z+(c+d)*height/2,(b-a)*height,.042,(d-c)*height,ivory,'paint')
    def annular(x,h,rx,ry,half):
        def p(a,t):
            return ((x+(rx+t)*cos(a))*height,y-.022,z+(h+(ry+t)*sin(a))*height)
        n=14 if half else 36
        offset=-pi/2 if half else 0
        for i in range(n):
            a=offset+(pi if half else tau)*i/n
            b=offset+(pi if half else tau)*(i+1)/n
            quad(p(a,0),p(b,0),p(b,-.155),p(a,-.155),ivory,'paint')
    def diag(x0,h0,x1,h1):
        a,b=(x0*height,y-.023,z+h0*height),(x1*height,y-.023,z+h1*height)
        t=.19*height
        quad(a,(a[0]+t,a[1],a[2]),(b[0]+t,b[1],b[2]),b,ivory,'paint')
    slab(-3.03,-2.86,0,1)
    diag(-2.91,.46,-2.51,1)
    diag(-2.49,0,-2.86,.55)
    annular(-1.575,.50,.455,.51,False)
    slab(-.79,-.62,0,1)
    for i in range(3):slab(-.62,-.33,.4225*i,.4225*i+.155)
    annular(-.33,.71,.30,.29,True)
    annular(-.33,.29,.329,.29,True)
    slab(.33,.50,.43,1)
    slab(.5,.925,.43,.59)
    slab(.925,1.095,0,1)
    slab(1.43,1.60,0,1)
    for i in range(3):slab(1.60,2.1 if i!=1 else 2.03,.4225*i,.4225*i+.155)
    slab(2.42,2.59,0,1)
    slab(2.59,3.03,.845,1)
    for s in (-1,1):
        for i in range(3):
            x=s*(4.88-.19*i)*height
            box(x,y,z+(.62-.135*i)*height,(3.0-.38*i)*height,.044,.061*height,gold,'paint')
title(1.61,101.90,D-2.42)

def crest(x,y,z,k,side=-1):
    # A segmented sunrise over two crests, also inlaid into the cabin hatch.
    u=-side
    def p(i,j):return (x+i*k*u,y,z+j*k)
    for i in range(18):
        t=i*pi/18
        a,b=.62*cos(t),.62*sin(t)
        t+=pi/18
        face([p(0,0),p(a,b),p(.62*cos(t),.62*sin(t))],gold,'paint')
    for i in range(9):
        t=i*pi/8
        pipe(p(.735*cos(t),.735*sin(t)),p(.94*cos(t),.94*sin(t)),k*.038,gold,'paint',5)
    for j in range(2):
        for i in range(20):
            def wave(t):return -.19-j*.24+.062*sin(t*pi*2.)
            a=i/10.-1.
            b=a+.1
            quad(p(a,wave(a)-.117),p(b,wave(b)-.117),p(b,wave(b)),p(a,wave(a)),mint,'paint')
for x in (-12.,12.):crest(x,101.89,D-1.95,.94)
crest(0,126.105,D-1.95,.95,1)

# Hull openings sit in graduated collars. Keep the rings and recessed faces
# in one mesh so a distant ship doesn't cost a draw per porthole.
def port(x,y,z,normal,r,ma='paint',n=12):
    nx,ny=normal
    def p(t,i,d):
        a=t*tau/n
        return (x+nx*d-ny*i*r*cos(a),y+ny*d+nx*i*r*cos(a),z+i*r*sin(a))
    for (a,f),(b,h),col in [((1.,0),(.93,.05),ink),((.93,.05),(.71,.056),gold),((.71,.056),(.65,.023),ink)]:
        for i in range(n):
            quad(p(i,a,f),p(i+1,a,f),p(i+1,b,h),p(i,b,h),col,ma)
    face([p(i,.65,.023) for i in range(n)],glass,ma)
    g.geo[ma][2][-n:]=[(*tint(glass,1.+.8*sin(tau*i/n)),1.) for i in range(n)]

for a,b in segments(rim):
    dx,dy=b[0]-a[0],b[1]-a[1]
    length=hypot(dx,dy)
    nx,ny=dy/length,-dx/length
    if length<3.:continue
    for i in range(max(1,round(length/2.06))):
        t=(i+.5)/round(length/2.06)
        x,y=a[0]+dx*t,a[1]+dy*t
        if abs(x)<14 and (y<114 or abs(x)<2.):continue
        port(x*1.00132,M+(y-M)*1.005,D-1.55,(nx,ny),.386)

# Teak planking laid to the full hull outline. Bake contact shadows into the
# board ends around the deckhouse, stair carriages and rescue equipment.
cargo=[(-33,-24,105.5,108.5),(-29,-24,118,121),(23,27,106,109),(27,31,118,120)]
def limits(y):
    d=abs(y-M)
    ks=[x+(v-x)*(d-w)/(u-w) for (x,w),(v,u) in zip(stations,stations[1:]) if w!=u and min(w,u)<=d<=max(w,u)]
    return -40 if d<=6 else min(ks),47 if d<=.2 else max(ks)
def fade(x,y):
    cover=min(hypot(max(0,abs(x)-11.2),max(0,abs(y-M)-6.2))-1.8,
              max(abs(x)-19,abs(y-M)-1.8),
              *(max(l-x,x-r,f-y,y-b) for l,r,f,b in cargo))
    return min(1.,.51+.7*max(cover,0),.57+1.6*(12-abs(y-M)))

for j in range(120):
    a,b=102+j*.2+.0045,102+j*.2+.1955
    l,r=limits(a)
    ll,rr=limits(b)
    cuts=[-45+i*4.3+(j*1.64)%4.3 for i in range(23)]
    cuts=[x for x in cuts if x>max(l,ll)+.04 and x<min(r,rr)-.04]
    if 106<a<121:cuts=sorted([x for x in cuts if abs(x)>10.05]+[-10.,10.])
    u,v=[l]+cuts+[r],[ll]+cuts+[rr]
    for i in range(len(u)-1):
        x1,x2=u[i]+.006,u[i+1]-.006
        if -10.<x1 and x2<10. and 106<a<121:continue
        color=tint('c78c5c',R(.78,1.15))
        verts=[(x1,a,D),(x2,a,D),(v[i+1]-.006,b,D),(v[i]+.006,b,D)]
        face(verts,color,'teak')
        g.geo['teak'][2][-4:]=[(*tint(color,fade(x,y)),1) for x,y,h in verts]


# Gilded toe rails, horizontal safety cables, timber hand grips.
for a,b in segments(rim):
    if a[1]==102 and b[1]==102 and abs((a[0]+b[0])*.5)==18:continue
    dx,dy=b[0]-a[0],b[1]-a[1]
    length=hypot(dx,dy)
    nx,ny=-dy/length,dx/length
    theta=atan2(dy,dx)
    middle=lambda p: ((a[0]+b[0])*.5+nx*p,(a[1]+b[1])*.5+ny*p)
    def edge_box(z,w,h,col,ma='paint'):
        x,y=middle(.105)
        box(x,y,D+z,length+.042,w,h,col,ma,theta)
    edge_box(.073,.22,.146,ivory)
    edge_box(.157,.24,.028,gold)
    edge_box(1.09,.12,.046,rail)
    edge_box(1.145,.147,.072,oak)
    for h in (.404,.63,.858):
        edge_box(h,.024,.024,steel,'detailRail')
    n=ceil(length/2.)
    for j in range(n+int(b[1]==102 and b[0] in (-20,16))):
        x=a[0]+dx*j/n+nx*.105
        y=a[1]+dy*j/n+ny*.105
        box(x,y,D+.63,.084,.085,.944,rail,'paint',theta)
        box(x,y,D+.218,.141,.129,.114,petrol,'detailRail',theta)
        box(x,y,D+1.031,.109,.098,.081,gold,'detailRail',theta)

def torus(x,y,z,r,thick,c,ma='detailRail',bands=False,n=24,m=6,axis='y'):
    # Mesh ring, optionally striped with four retroreflective tapes.
    def p(i,j):
        a,b=i*tau/n,j*tau/m
        u=r+thick*cos(b)
        xx,yy,zz=u*cos(a),thick*sin(b),u*sin(a)
        if axis=='z':return (x+xx,y+zz,z-yy)
        return x+xx,y+yy,z+zz
    for i in range(n):
        col=ivory if bands and i%(n//4) in (0,1) else c
        g.add([p(i+k,j) for k in (0,1) for j in range(m)],
              [(j,(j+1)%m,(j+1)%m+m,j+m) for j in range(m)],col,True,ma)
for s in (-1,1):
    for x in (-21.5,21.5,-8,8):
        y=M+s*11.85
        box(x,y,D+.76,.40,.093,.704,petrol,'detailRail')
        box(x,y-s*.082,D+.99,.15,.182,.123,gold,'detailRail')
        torus(x,y-s*.15,D+.70,.345,.098,coral,'paint',True)
        torus(x,y+s*.18,D+.70,.35,.093,coral,'paint',True)
# Stern flag with a rolled metallic finial and a stitched swallowtail.
zpipe(-39.84,M,D,D+5.73,.079,rail,'paint',9,.051)
for h,r,l in ((0,.17,.22),(1.1,.094,.1),(5.63,.085,.12),(5.75,.053,.035)):
    zpipe(-39.84,M,D+h,D+h+l,r,gold,'paint',10)
for j,(lo,hi,col) in enumerate(((0,.18,gold),(.18,.67,teal),(.67,.87,ivory),(.87,1.,coral))):
    def flag(t,u):
        d=t*(1.-max(0.,.26-abs(.5-u)*.52))
        return (-39.84-d*3.13,M+.29*sin(d*7.)-.14*d,D+5.52-u*1.65-d*.30+.105*sin(d*11.))
    for k in range(18):
        t=k/18.
        face([flag(t,lo),flag(t,hi),flag(t+1/18.,hi),flag(t+1/18.,lo)],tint(col,.9+.2*sin(t*16.)),'sign')

# Rounded casing of the promenade. A continuous smoked ribbon sits behind
# segmented panels and very shallow external window frames.
def cabin(p):
    radius=1.8+p
    sides=((1,-1),(1,1),(-1,1),(-1,-1))
    return [(11.2*i+radius*cos((n-1+k/8.)*pi/2),M+6.2*j+radius*sin((n-1+k/8.)*pi/2))
            for n,(i,j) in enumerate(sides) for k in range(9)]
# A single stepped extrusion. Connecting ledges span only the difference
# between adjacent offsets. No horizontal cap ever spans the occupied room.
profile=[(-.04,.046,petrol),(.16,.046,petrol),(.16,.024,teal),(.28,.024,teal),
         (.28,.018,gold),(.31,.018,gold),(.31,0,ivory),(.965,0,ivory),
         (.965,.055,gold),(1.04,.055,gold),(1.04,.04,ink),(1.149,.04,ink),
         (1.149,.048,ink),(2.55,.048,glass),(2.55,.04,ink),(2.676,.04,ink),
         (2.676,.079,gold),(2.731,.079,gold),(2.731,.055,teal),(2.85,.055,teal),
         (2.85,.018,ivory),(3.15,.018,ivory),(3.15,.059,petrol),(3.204,.059,petrol),
         (3.204,.091,gold),(3.31,.091,gold),(3.31,.151,ivory),(3.482,.151,ivory)]
for (h0,p0,_),(h1,p1,c) in zip(profile,profile[1:]):
    ma='glass' if c==glass else 'base' if c==ivory else 'paint'
    low=[(x,y,D+h0) for x,y in cabin(p0)]
    high=[(x,y,D+h1) for x,y in cabin(p1)]
    for k in range(len(low)):
        a,b,v,w=low[k-1],low[k],high[k-1],high[k]
        if k==0 and h0<2.85:
            parts=((a,(-1.5,a[1],a[2]),(-1.5,v[1],v[2]),v),
                   ((1.5,b[1],b[2]),b,w,(1.5,w[1],w[2])))
        else:
            parts=((a,b,w,v),)
        for pts in parts:
            face(pts,c,ma)
            shade=(.28,1.48) if c==glass else (.84,1.)
            g.geo[ma][2][-4:]=[(*tint(c,i),1.) for i in (shade[0],shade[0],shade[1],shade[1])]

for sign in (-1,1):
    y=M+8.*sign
    for i in range(-5,6):
        x=2.24*i
        if not i:continue
        box(x,y+.051*sign,D+1.844,.195,.133,1.707,ivory,'paint')
        box(x,y+.12*sign,D+1.844,.049,.015,1.62,gold,'detailGlass')
        for s in (-1,1):
            box(x+.119*s,y+.081*sign,D+1.836,.047,.034,1.59,steel,'detailGlass')
        # Inlaid slanted glints at the edges of the sea glass.
        if i not in (-1,0):
            for a,w in ((.196,.237),(.506,.055)):
                pts=[(x+u,y+.055*sign,D+v) for u,v in [(a,1.15),(a+w,1.15),(a+w+.77,2.545),(a+.77,2.545)]]
                if sign==1:pts.reverse()
                face(pts,'4e8d9f','detailGlass')
                g.geo['detailGlass'][2][-4:]=[(*tint('508c9f',.36 if p[2]<D+1.3 else 1.36),1.) for p in pts]
        if i in (-4,-2,2,4):
            box(x,y+.097*sign,D+2.999,.598,.165,.196,petrol,'paint')
            box(x,y+.198*sign,D+2.999,.482,.065,.114,cream,'paint')
    for s in (-1,1):
        for i in range(3):
            y1=M+(3.1+1.55*i)*s
            box(13.04*sign,y1,D+1.844,.143,.175,1.727,ivory,'paint')
    for p in [i*.5*pi/3 for i in (1,2)]:
        for i in (-1,1):
            x=i*(11.2+1.848*cos(p))
            y1=M+sign*(6.2+1.848*sin(p))
            box(x,y1,D+1.85,.158,.147,1.71,ivory,'paint',i*sign*p)
    def casing(x,z,w,h,col,p=.16,f=.028,ma='paint'):
        box(x,y+p*sign,D+z,w,f,h,col,ma)
    if sign<0:
        # Open 3 m watertight hatch with sliding leaves recessed in the
        # bulkhead. Port-side exit is still closed on the opposite side.
        for side in (-1,1):
            casing(side*1.831,1.426,.662,2.853,ivory,.055,.344)
            casing(side*1.609,1.411,.217,2.827,petrol,.221,.133)
            casing(side*1.547,1.412,.083,2.825,gold,.289,.027)
            casing(side*1.911,1.408,.299,2.768,teal,.253,.086)
            for h in (.28,.55,2.32,2.59):
                casing(side*1.909,h,.342,.085,petrol,.311,.126)
            casing(side*1.908,1.44,.101,1.056,cream,.321,.062,'detail_lamp')
        casing(0,3.004,4.282,.308,petrol,.104,.347)
        casing(0,2.878,3.13,.052,gold,.286,.054)
        crest(0,y-.31,D+2.964,.159)
        for a in (-1,1):
            casing(a*1.04,3.017,1.313,.054,mint,.32,.052,'detail_lamp')
        continue
    # A closed pair of pressure doors into the ship's stores.
    casing(0,1.414,3.67,2.826,ivory,.097,.154)
    casing(0,1.37,2.966,2.73,petrol,.188,.09)
    casing(0,1.31,2.69,2.56,black,.258,.066)
    for s in (-1,1):
        x=.666*s
        casing(x,1.28,1.294,2.471,teal,.29)
        casing(x,1.61,1.218,1.309,petrol,.314)
        casing(x,.521,1.017,.538,petrol,.314)
        port(x,y+sign*.338,D+1.64,(0,sign),.416,'paint',20)
        casing(s*.118,1.058,.061,.477,gold,.399,.083)
        for h in (.56,2.06):
            casing(1.333*s,h,.218,.088,steel,.347,.123)
    casing(0,2.974,2.766,.393,petrol,.154,.094)
    crest(0,y+.23*sign,D+2.939,.199,sign)
    for i in (-1,1):
        for j in range(2):
            casing(i*.771,2.953+j*.067,.834-.081*j,.025,gold,.214)

# Seed vault. Local fronts point into the passenger compartment. Both the
# decorative panels and service conduits have a maximum depth of 18 cm.
def bulkhead(a,b,n,side=False):
    dx,dy=b[0]-a[0],b[1]-a[1]
    span=hypot(dx,dy)
    tx,ty=dx/span,dy/span
    angle=atan2(ty,tx)
    def p(u,v,h):
        return (a[0]+u*tx+v*ty,a[1]+u*ty-v*tx,D+h)
    def trim(u,v,h,w,d,l,c,ma='detailVault'):
        box(*p(u,v,h),w,d,l,c,ma,angle)
    def sheet(left,right,bottom,top,depth,c,ma='detailVault',ao=(.69,1.)):
        quad(p(left,depth,bottom),p(right,depth,bottom),
             p(right,depth,top),p(left,depth,top),c,ma)
        g.geo[ma][2][-4:]=[(*tint(c,k),1.) for k in (ao[0],ao[0],ao[1],ao[1])]
    sheet(0,span,.0,3.25,0,petrol,'base')
    for z,h,d,c in [(.084,.16,.085,ink),(.183,.043,.082,gold),
                    (.968,.139,.11,'9a5434'),(1.05,.039,.127,'d99e55'),
                    (2.91,.121,.112,teal),(2.982,.04,.133,gold),
                    (3.13,.25,.145,ivory)]:
        trim(span/2,d*.5,z,span-.008,d,h,c)
    unit=span/n
    for i in range(n):
        u=unit*(i+.5)
        w=unit-.184
        # Veneered wainscoting with raised milled corners.
        sheet(u-w/2,u+w/2,.196,.904,.019,'814937','teak',(.45,.93))
        sheet(u-w/2+.11,u+w/2-.11,.287,.808,.023,'a16740','teak')
        for s in (-1,1):
            trim(u+s*(.5*w-.07),.03,.557,.022,.021,.575,'d0a672')
        for j in range(2):
            trim(u,.033,.263+.575*j,w-.121,.025,.023,'d0a672')
        # Fluted framing, continuous indirectly lit cove and ribbed lenses.
        sheet(u-w*.5,u+w*.5,1.071,2.875,.021,'306478',ao=(.56,1.06))
        trim(u,.096,2.796,w-.12,.116,.111,ink)
        trim(u,.143,2.789,w-.261,.04,.043,cream,'detail_lamp')
        for j in range(n+1) if i==0 else ():
            x=min(span-.087,max(.087,j*unit))
            trim(x,.07,1.53,.168,.135,2.844,ivory)
            trim(x,.145,1.591,.033,.022,2.777,gold)
            for h in (.28,.96,2.701):
                trim(x,.086,h,.171,.156,.059,teal)
        if side and i%2==0:
            # Backlit deep-sea viewing ports. Inset trim rather than a hole
            # through the three-metre service void between hull and salon.
            port(*p(u,.027,1.949),(ty,-tx),.672,'detailVault',24)
            port(*p(u,.059,1.949),(ty,-tx),.481,'detailVault',24)
            for j in range(8):
                t=tau*j/8
                v=u+.549*cos(t)
                h=1.949+.549*sin(t)
                pipe(p(v,.071,h),p(v,.112,h),.032,steel,'detailVault',6)
            continue
        if not side and n==7 and i in (1,5):
            sheet(u-1.071,u+1.071,1.155,2.731,.036,ink)
            crest(a[0]+u,120.93,D+1.783,.882)
            continue
        if not side and n==7 and i==3:continue
        if not side and n==4:
            # Smoke-coloured interior blinds mirror the long bank of glass
            # on the seaward facade without any extra transparent surfaces.
            sheet(u-w*.5+.043,u+w*.5-.043,1.13,2.59,.055,glass,ao=(.37,1.68))
            for h in (1.139,2.549):
                trim(u,.087,h,w-.06,.063,.078,steel)
            for j in range(3):
                trim(u,.092,2.389-j*.115,w-.128,.053,.058,ivory)
            trim(u,.087,1.86,.043,.085,1.416,petrol)
            continue
        # A series of illuminated botanical specimens behind brass frames.
        # The shape of each stem and its colours vary from bay to bay.
        width=min(1.618,w-.252)
        trim(u,.057,1.936,width,.065,1.381,'c09b62')
        sheet(u-width/2+.045,u+width/2-.045,1.29,2.586,.096,ink,ao=(.92,1.58))
        v=u-width*.25
        for j in range(7):
            q=1.462+j*.155
            k=v+sin(j*.498+i)*.094
            if j:pipe(last,p(k,.114,q),.012,ivory,'detailVault',5)
            last=p(k,.114,q)
            s=(-1)**j
            pts=[p(k,.128,q),p(k+.14*s,.128,q+.198),p(k+.262*s,.128,q+.143),
                 p(k+.19*s,.128,q+.027)]
            face(pts[::-1] if s>0 else pts,(teal,mint,'bddb87')[j%3],'detailVault')
        for j in range(7):
            length=width*(.206+.082*sin(i*1.396+j*2))
            trim(u+.105+length*.5,.11,2.353-j*.112,length,.016,.027,
                 gold if not j else 'b4ccbc','detailVault')
        trim(u+.277,.109,1.476,.379,.02,.092,mint,'detail_lamp')

bulkhead((-10,106),(-10,121),5,True)
bulkhead((10,121),(10,106),5,True)
bulkhead((-10,121),(10,121),7)
bulkhead((10,106),(1.5,106),4)
bulkhead((-1.5,106),(-10,106),4)
quad((1.5,106,D+2.85),(-1.5,106,D+2.85),(-1.5,106,D+3.25),(1.5,106,D+3.25),ivory)
box(0,106.109,D+2.959,3.,.099,.214,petrol,'detailVault')
box(0,106.162,D+2.938,2.377,.028,.034,cream,'detail_lamp')

# The threshold is flush with the keel-side deck. A dark substrate already
# exists 18 mm below the main deck, under the caulked joints.
def floor_board(x0,x1,y0,y1,z,col,ma='teak'):
    quad((x0,y0,D+z),(x1,y0,D+z),(x1,y1,D+z),(x0,y1,D+z),col,ma)
for row in range(75):
    a=106+.2*row
    edges=[-10.]+[x for x in (-11.6+3.14*i+(row%4)*.785 for i in range(7)) if -9.83<x<9.83]+[10.]
    for x0,x1 in zip(edges,edges[1:]):
        c=tint('d99c67',R(.82,1.22))
        floor_board(x0+.005,x1-.005,a+.003,a+.197,.012,c)
        g.geo['teak'][2][-4:]=[(*tint(c,min(1.,.51+min(x+10,10-x,y-106,121-y)*.57)),1.)
                               for x,y in ((x0,a),(x1,a),(x1,a+.2),(x0,a+.2))]
for side in (-1,1):
    for x,w,c in ((1.38,.092,teal),(1.477,.032,gold)):
        u=x*side
        floor_board(u-w/2,u+w/2,106,120.93,.017,c,'detailVault')
for k in range(5):
    floor_board(-1.5,1.5,105.69+.06*k,105.73+.06*k,.007,steel,'paint')

# Coffered ceiling and paired luminaires. Keep the centreline clear for
# the view along the entry aisle, with shallow fittings above the exhibits.
roof=D+3.25
quad((-10,106,roof),(-10,121,roof),(10,121,roof),(10,106,roof),ink)
for i in range(8):
    for j in range(6):
        x,y=-8.75+2.5*i,107.25+2.5*j
        box(x,y,roof-.026,2.463,2.463,.044,'d3c7ae' if i in (0,7) or j in (0,5) else 'e6d9bb','detailVault')
        if j%2==0 and i in (1,2,5,6):
            box(x,y,roof-.077,.694,1.702,.058,petrol,'detailVault')
            box(x,y,roof-.11,.566,1.531,.044,gold,'detailVault')
            box(x,y,roof-.139,.462,1.438,.021,cream,'detail_lamp')
            for k in range(4):
                box(x,y+(k-1.5)*.371,roof-.153,.518,.026,.015,ivory,'detailVault')
for x in (-5,-2.5,2.5,5):
    box(x,113.5,roof-.046,.144,14.85,.098,petrol,'detailVault')
    box(x,113.5,roof-.099,.046,14.8,.019,gold,'detailVault')

# Grow light above the old seed tree, concentric opal glass rings with a
# fluted brass diffuser. The casing sits just below the ceiling coffers.
def sun_dome():
    cx,cy=0.,114.4
    def at(t,r,z):return (cx+r*cos(t),cy+r*sin(t),roof-z)
    zpipe(cx,cy,roof-.101,roof-.039,2.1,petrol,'detailVault',48)
    zpipe(cx,cy,roof-.119,roof-.10,2.047,gold,'detailVault',48)
    zpipe(cx,cy,roof-.132,roof-.118,2.011,ink,'detailVault',48)
    for r0,r1,h,c,mat in ((.233,.402,.145,gold,'detailVault'),(.422,.618,.14,ivory,'detail_lamp'),
                         (.63,.683,.15,gold,'detailVault'),(.7,1.5,.15,'d9fff6','detail_lamp'),
                         (1.51,1.61,.156,gold,'detailVault'),(1.67,1.823,.14,cream,'detail_lamp')):
        for i in range(48):
            a,b=i*tau/48,(i+1)*tau/48
            quad(at(a,r0,h),at(b,r0,h),at(b,r1,h),at(a,r1,h),c,mat)
    for i in range(24):
        a=i*tau/24
        box(*at(a,1.162,.154),1.136,.045,.028,petrol,'detailVault',a)
        zpipe(*at(a,1.913,.17)[:2],roof-.17,roof-.13,.041,gold,'detailVault',6)
    zpipe(cx,cy,roof-.175,roof-.13,.233,teal,'detailVault',24)
sun_dome()

# Both stair runs are identical, including the flat sill at the upper deck.
for s in (-1,1):
    for n in range(20):
        x=s*(18.85-.3*n)
        top=D+.18*(n+1)
        z=top-D
        box(x,M,D+z*.5-.023,.30,3.563,z-.046,ivory)
        box(x,M,top-.036,.319,3.61,.072,oak,'teak')
        box(x+s*.152,M,top-.015,.035,3.612,.029,gold,'paint')
        for j in (-1,1):
            box(x,M+j*1.779,D+z*.5-.021,.30,.043,z-.043,teal,'paint')
            box(x,M+j*1.806,D+.093,.3,.034,.186,petrol,'paint')
        if n%4==0:
            for j in (-1,1):
                box(x+s*.155,M+j*1.255,top-.122,.026,.419,.042,cream,'detailRail')
    for i in (-1,1):
        def step(u,h,y=1.762):
            return s*(19.-u*6.),M+i*y,D+h+u*3.6
        for offset,r,c in ((.152,.099,ivory),(.53,.019,steel),(.832,.019,steel),(1.16,.071,oak)):
            pipe(step(0.,offset),step(1.,offset),r,c,'paint',8)
        for j in range(6):
            pipe(step(j/5,.16),step(j/5,1.16),.048,ivory,'paint',8)
            pipe(step(j/5,.971),step(j/5,1.101),.051,gold,'detailRail',8)
        for j in range(3):
            y=M+i*1.817
            a=13.7+j*.52
            h=D+(19.-a)*.3
            # A row of cooling louvres on the carriage.
            for k in range(5):
                box(a*s,y,h+k*.111-.43,.399,.034,.055,petrol,'detailGlass')


# Cradled rescue tender with a stepped wheelhouse, windows, running lights,
# hanging painter ropes and the two retrieval davits.
tx,ty=-28.5,107
def tender(cx,cy):
    plan=[(-3.73,-.84),(-3.17,-1.),(1.63,-1.),(2.84,-.81),(3.55,-.39),(3.9,.0)]
    plan+= [(x,-y) for x,y in plan[-2::-1]]
    def ring(xscale,yscale,h,rake=0.):
        return [(cx+x*xscale,cy+y*yscale,D+h+max(0.,x-2.)*rake) for x,y in plan]
    sections=[(.7,.44,.28,0.,ink),(.92,.9,.57,.07,'b63826'),(.97,1.,.89,.14,coral),
              (1.,1.08,1.04,.14,black),(.999,1.08,1.131,.14,ink),(.99,1.,1.21,.14,gold),
              (.99,1.,1.37,.14,coral),(.92,.96,1.38,.14,ivory),(.88,.9,1.19,.06,teal)]
    for i in range(len(sections)-1):
        a,b=sections[i:i+2]
        curtain(ring(*a[:4]),ring(*b[:4]),b[-1],'paint')
    face(ring(*sections[-1][:4]),'645445')
    box(cx+.42,cy,D+1.543,2.875,1.492,.85,coral,'paint')
    box(cx+.42,cy,D+1.847,3.012,1.564,.755,petrol,'paint')
    box(cx+.42,cy,D+2.251,3.19,1.805,.136,ivory,'paint')
    box(cx+.35,cy,D+2.327,2.664,1.478,.086,coral,'paint')
    zpipe(cx+.92,cy,D+2.34,D+2.49,.18,black,'paint',10)
    zpipe(cx+.92,cy,D+2.49,D+2.64,.148,mint,'paint',10)
    zpipe(cx+.92,cy,D+2.64,D+2.68,.161,black,'paint',10)
    for i in (-1,1):
        x=cx+2.97*i
        box(cx+.42+1.526*i,cy,D+1.836,.043,1.29,.521,glass,'glass')
        box(cx+.42+1.556*i,cy,D+1.836,.056,.069,.521,ivory,'detailBoat')
        y=cy+i*.8
        for j in range(3):
            box(cx-.511+j*.946,y,D+1.849,.79,.055,.507,glass,'glass')
        for k in (-1,1):
            box(cx+.42+k*1.436,y,D+1.857,.104,.081,.773,ivory,'paint')
        for j in range(3):
            pipe((cx-2.67+2.16*j,cy+i*.98,D+1.30),(cx-2.67+2.16*j,cy+i*1.11,D+.82),.061,ivory,'detailBoat',6)
        # Capstans, cradles and an arched hoisting arm.
        box(x,cy,D+.09,.747,2.937,.18,petrol,'paint')
        box(x,cy,D+.317,.32,1.756,.449,ink,'paint')
        zpipe(x,cy+.995,D+.12,D+.79,.365,teal,'paint',10)
        zpipe(x,cy+.995,D+.74,D+.89,.382,gold,'paint',10)
        frame=((x,cy+1.16,D+.79),(x,cy+1.21,D+2.84),(x,cy+.78,D+3.46),(x,cy-.281,D+3.589))
        line(frame,.19,ivory,'paint',6)
        pipe((x,cy+1.21,D+1.78),(x,cy+.62,D+3.418),.106,steel,'paint',8)
        pipe((x-.249,cy+1.21,D+2.84),(x+.249,cy+1.21,D+2.84),.212,teal,'paint',10)
        pipe((x-.177,cy-.28,D+3.59),(x+.177,cy-.28,D+3.59),.209,coral,'paint',10)
        for t in (-1,1):
            pipe((x,cy-.28,D+3.594),(x,cy+.73*t,D+1.358),.029,ink,'detailBoat',5)
        for j in (-1,1):
            box(x,cy+1.26*j,D+.29,.447,.441,.338,coral,'paint')
            zpipe(x,cy+1.26*j,D+.454,D+.67,.138,steel,'paint',8)
            zpipe(x,cy+1.26*j,D+.643,D+.721,.176,petrol,'paint',8)
tender(tx,ty)

# Strapped expedition supplies. Split handles and stencil bars use the same
# accent colours as the medical station and rescue tender.
def packing(x,y,z,w,l,h,col):
    z+=h*.5
    box(x,y,z,w-.051,l-.051,h-.083,col,'paint')
    for s in (-1,1):
        box(x,y,z+s*(h*.5-.057),w,l,.113,ink,'paint')
        box(x,y,z+s*(h*.5-.122),w-.017,l-.017,.025,gold,'detailCargo')
        box(x+s*w*.338,y,z,.092,l+.016,h+.015,'ac8e58','paint')
        for t in (-1,1):
            box(x+s*w*.338,y+t*(l/2+.011),z+.11,.141,.032,.176,petrol,'detailCargo')
            box(x+s*w*.338,y+t*(l/2+.03),z+.11,.089,.025,.115,steel,'detailCargo')
            box(x+s*(w*.5-.044),y+t*(l*.5-.04),z,.084,.093,h-.072,petrol,'paint')
        box(x+s*(w*.5-.019),y,z+.129,.058,.478,.217,ink,'paint')
        box(x+s*(w*.5+.013),y,z+.13,.054,.308,.071,steel,'detailCargo')
        box(x,y+s*(l*.5-.018),z,.55,.033,.316,ivory,'paint')
        for i in range(4):
            box(x+i*.097-.145,y+s*l*.5,z,.042,.026,.186,ink,'detailCargo')
    box(x,y,z+.5*h,w*.58,l*.76,.019,tint(col,.77),'paint')
for i in range(2):
    for j in range(2):
        x,y=-27.753+i*2.489,118.76+j*1.483
        packing(x,y,D,2.45,1.456,1.22,teal if i==j else blue)
        if i or j:packing(x,y,D+1.238,2.439,1.454,1.128,coral if i==j else 'cca25e')
        packing(24.006+i*1.988,106.76+j*1.483,D,1.95,1.453,1.328,'c98439' if i else '458186')

# Foredeck drum and warping ends.
x,y=29,119
box(x,y,D+.106,3.985,1.966,.212,ink,'paint')
box(x,y,D+.204,3.893,1.884,.091,teal,'paint')
pipe((x-1.955,y,D+.89),(x+1.955,y,D+.89),.243,steel,'paint',12)
pipe((x-.914,y,D+.89),(x+.914,y,D+.89),.583,'a27748','paint',16)
for j in range(17):
    q=x-.85+.10*j
    pipe((q,y,D+.89),(q+.077,y,D+.89),.604,tint('d1ac76',.8+.055*(j%3)),'detailCargo',14)
for s in (-1,1):
    for u,r,c in ((.93,.715,teal),(.98,.711,gold),(1.04,.669,petrol),(1.72,.35,coral),(1.85,.322,gold)):
        q=x+u*s
        pipe((q-.046,y,D+.89),(q+.046,y,D+.89),r,c,'paint',14)
    box(x+s*1.455,y,D+.51,.303,1.13,.689,petrol,'paint')
    pipe((x+s*1.287,y,D+.89),(x+s*1.623,y,D+.89),.489,petrol,'paint',12)
    zpipe(x+s*1.463,y-.758,D+.219,D+.404,.098,steel,'detailCargo',8)
    zpipe(x+s*1.463,y+.758,D+.219,D+.404,.098,steel,'detailCargo',8)

# Brass compass laid into the planks at the bow and a painted aid insignia
# on the aft loading square. Both keep the centres free for expedition cases.
def rose(x,y,r):
    def p(i,d,z=.008):return (x+r*d*cos(i*tau/64.),y+r*d*sin(i*tau/64.),D+z)
    for i in range(64):
        for a,b,c in ((.937,1.,teal),(.902,.937,ivory),(.741,.762,petrol)):
            quad(p(i,a),p(i,b),p(i+1,b),p(i+1,a),c,'paint')
        d=.76 if i%4==0 else .837
        quad(p(i-.128,d,.012),p(i-.128,.90,.012),p(i+.128,.90,.012),p(i+.128,d,.012),ivory,'paint')
    for i in range(0,64,4):
        rr=.896 if i%16==0 else (.716 if i%8==0 else .527)
        for s,col in ((-1,petrol),(1,gold)):
            q=[p(i,.263,.015),p(i,rr,.015),p(i+s*2,.352,.015)]
            face(q if s==1 else q[::-1],col,'paint')
rose(34.,114.,4.878)
for side in (-1,1):
    box(-34.+side*3.071,114,D+.009,.135,6.237,.012,ivory,'paint')
    box(-34.,114.+3.071*side,D+.009,6.003,.135,.012,ivory,'paint')
for i in range(32):
    def p(a,r):return -34+r*cos(tau*a/32),114+r*sin(tau*a/32),D+.013
    quad(p(i,2.38),p(i,2.595),p(i+1,2.595),p(i+1,2.38),coral,'paint')
    quad(p(i,2.18),p(i,2.379),p(i+1,2.379),p(i+1,2.18),ivory,'paint')
# Arrowheads aligned with the two stair flights.
for side in (-1,1):
    for q in range(3):
        x=side*(20.1+q*.785)
        for r in (-1,1):
            box(x,114+r*.523,D+.011,.193,1.318,.015,gold if q==1 else ivory,'paint',-r*side*.552)

# Paired mooring bitts and long pressure fenders. The fittings sit over
# the toe rail, outside the path used by people crossing the boat deck.
for side in (-1,1):
    for x in (-26.5,-14.5,14.5,22.94):
        y=M+side*11.922
        box(x,y,D+.194,1.485,.413,.108,ink,'paint')
        box(x,y,D+.24,1.362,.383,.052,teal,'paint')
        for i in (-1,1):
            u=x+.46*i
            zpipe(u,y,D+.26,D+.66,.13,petrol,'paint',10,.109)
            zpipe(u,y,D+.581,D+.728,.159,gold,'paint',10)
            zpipe(u,y,D+.734,D+.749,.094,ink,'detailRail',8)
            for j in range(2):
                torus(u,y,D+.338+j*.098,.153,.045,'d5b686','detailRail',False,12,5,'z')
        for j in range(2):
            start=(x-.46,y-.137*side,D+.338+j*.094)
            end=(x+.46,y+.137*side,D+.43-j*.094)
            pipe(start,end,.041,'ceac73','detailRail',6)
            # Loops drop over the edge with a visible return, leaving all
            # boarding lanes and the central nameplate clear.
            line([end,(x+.266,y+.243*side,D+.389),(x+.129,y+.42*side,D-.284),
                  (x+.12*j,y+.42*side,D-.803)],.036,'b79360','paint',6)
        p,q=x+.052,y+.42*side
        for lo,hi,r1,r2,c in ((-3.04,-2.83,.12,.319,ink),(-2.831,-2.685,.319,.347,teal),
                              (-2.687,-1.23,.347,.347,ivory),(-1.232,-1.1,.347,.319,teal),
                              (-1.103,-.86,.319,.116,ink),(-.862,-.78,.116,.116,petrol)):
            zpipe(p,q,D+lo,D+hi,r1,c,'paint',10,r2)
        for h in (-2.624,-2.537,-1.39,-1.301):
            zpipe(p,q,D+h,D+h+.052,.361,steel,'detailRail',10)

# Swept stem termination in brass, seen from either promenade.
for i in (-1,1):
    for j in range(3):
        h=D-.94-j*.221
        t=j*.36
        line([(44+t,M+i*(4.08-t),h),(46.107,M+i*2.013,h),
              (47.117,M+i*.22,h+.461)],.052,gold,'paint',6)
zpipe(46.807,M,D,D+1.356,.176,petrol,'paint',12,.104)
zpipe(46.807,M,D+1.324,D+1.406,.174,gold,'paint',12)
zpipe(46.807,M,D+1.407,D+1.531,.141,gold,'paint',12,.03)

def check():
    count=0
    for m,(v,f,c,sm) in g.geo.items():
        n=sum(len(face)-2 for face in f)
        count+=n
        assert len(v)==len(c) and len(f)==len(sm) and all(math.isfinite(x) for p in v for x in p)
        print(f'{m:<19} {n:6} tris')
    print('Total liner geometry:',count,'triangles')
check()
g.flush('ark_liner')
