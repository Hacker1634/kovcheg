"""Joinery and furnishings for the playable Cedar Heights cottages.

The shell and window reveals remain visible from a distance. Only the removable
detail batches, named Inside in houses.py, need to be drawn at close range.
Coordinates are in metres, Blender Z up, the front stoop faces positive X.
"""
from math import sin, cos, tau
import bpy
from mathutils import Vector
from houses_mesh import (X,Y,Z,box,rail,face,tube,colour,rng,WALL,METAL,LIGHT)
from houses_yards import leaf

CLEAR=7
FLOOR=1.54
CEILING=4.49
FRONT=[(-.29,1.55,FLOOR,3.99),(2.2835,4.7965,2.166,4.140)]
SIDE=[(cx-.733,cx+.733,2.338,3.858) for cx in (7.270,10.984)]
REAR=[(cy-.725,cy+.725,2.394,3.874) for cy in (-3.778,-.75)]
CREAM='fff2d6'
MILK='ebe1c9'
DARK='303039'
BRONZE='b17f43'
OAK='b07b50'
WALNUT='664238'
INK='272a32'
CHROME='b1c2c1'
CLAY='c66641'
LEMON='edaf4c'
TEAL='387977'
SKY='89bbc4'
WALLS=('ecd8ba','ede9cc','e1decb')
BASES=('638780','96ae9a','97b4bb')
WOODS=('aa7452','c79760','985f49')
SIDES=(-1,1)


def glass():
    mat=bpy.data.materials.new('Clear residential sash')
    mat.use_nodes=True
    surf=mat.node_tree.nodes.get('Principled BSDF').inputs
    surf['Base Color'].default_value=(.51,.76,.93,1.)
    surf['Roughness'].default_value=.21
    surf['Metallic'].default_value=.13
    surf['Alpha'].default_value=.105
    mat.surface_render_method='BLENDED'
    return mat


def pieces(a,b,low,high,holes):
    # Split into vertical bands, skipping each aperture exactly.
    cuts={a,b}
    for l,r,z0,z1 in holes:
        if low<z1 and high>z0:cuts.update((l,r))
    cuts=sorted(cuts)
    for l,r in zip(cuts,cuts[1:]):
        z=low
        for u,v,z0,z1 in sorted(holes,key=lambda h:h[2]):
            if l>=u and r<=v and z<z1 and high>z0:
                if z0>z:yield l,r,z,z0
                z=max(z,z1)
        if z<high:yield l,r,z,high


def board(side,a,b,z,pitch,c,holes):
    p=side.p
    for l,r,bot,top in pieces(a,b,z,z+pitch,holes):
        if top-bot<.0001:continue
        d=.045-.026*(bot-z)/pitch
        u=.045-.026*(top-z)/pitch
        face([p(d,l,bot),p(d,r,bot),p(u,r,top),p(u,l,top)],c,ao=[1.,1.,.817,.817])
        face([p(d,l,bot),p(.015,l,bot),p(.015,r,bot),p(d,r,bot)],colour(c,.46))


def door(side,accent):
    # Door leaves fold all the way into the jambs. No glass across the entrance.
    b=side.box
    for i in SIDES:
        y=.63+i*.995
        b(.04,y,2.765,.34,.15,2.45,CREAM,bevel=.012)
        b(.218,y,2.765,.03,.067,2.44,accent,bevel=.006)
        for h in (1.69,3.87):
            b(.069,y,h,.362,.164,.18,MILK,bevel=.012)
        for h in (1.98,3.47):
            b(.197,y,h,.047,.09,.127,BRONZE,METAL,.009)
    b(.047,.63,4.075,.375,2.17,.169,CREAM,bevel=.012)
    b(.203,.63,4.172,.152,2.252,.054,MILK,bevel=.009)
    b(.245,.63,4.08,.022,1.85,.047,accent)
    b(-.027,.63,1.548,.393,1.84,.016,BRONZE,METAL)


def bay_frame(side):
    for i in SIDES:
        side.box(.104,3.54+i*1.36,3.153,.171,.218,2.188,MILK,bevel=.012)
        side.box(.104,3.54,3.153+i*1.063,.171,2.955,.146,MILK,bevel=.012)


def structure(elevation,idx,eave):
    global Elevation
    Elevation=elevation
    # The pierced ceiling and the staircase belong to houses_upper.
    walls=[(Elevation(-5.31,0),-.87,5.56,FRONT),
           (Elevation(-12.81,0,-X),-5.56,.87,REAR),
           (Elevation(0,5.56,Y),5.31,12.81,SIDE),
           (Elevation(0,-.87,-Y),-12.81,-5.31,[])]
    for n,(s,a,b,holes) in enumerate(walls):
        for l,r,z0,z1 in pieces(a,b,FLOOR,CEILING,holes):
            s.box(-.09,(l+r)*.5,(z0+z1)*.5,.18,r-l,z1-z0,WALLS[idx],ao=.67)
        spans=[(a,b)] if n else [(a,-.29),(1.55,b)]
        for l,r in spans:
            u=(r+l)/2
            s.box(-.191,u,1.80,.022,r-l,.515,BASES[idx])
            s.box(-.211,u,1.611,.053,r-l,.138,colour(BASES[idx],.64),bevel=.006)
            s.box(-.209,u,2.058,.064,r-l,.054,MILK,bevel=.007)
        for l,r,z0,z1 in holes:
            if z0==FLOOR:continue
            u=(l+r)/2
            for i in SIDES:
                k=l if i<0 else r
                s.box(-.043,k,(z0+z1)/2,.317,.055,z1-z0,MILK)
                s.box(-.211,k+i*.027,(z0+z1)/2,.075,.123,z1-z0+.17,CREAM,bevel=.006)
            s.box(-.045,u,z1,.313,r-l,.073,MILK)
            s.box(-.224,u,z1+.04,.084,r-l+.239,.124,CREAM,bevel=.008)
            s.box(-.081,u,z0,.491,r-l+.253,.077,CREAM,bevel=.009)
        if n!=2:
            s.box(-.221,(a+b)/2,4.393,.105,b-a,.176,CREAM,bevel=.012)
            s.box(-.244,(a+b)/2,4.455,.14,b-a,.063,MILK,bevel=.014)
    # A calm timber floor remains visible from the street when detail is culled.
    box(-9.06,2.345,1.542,7.16,6.09,.004,'563729')
    for j in range(32):
        y=-.69+(j+.5)*6.07/32
        x=-12.63
        while x< -5.491:
            end=min(-5.49,x+rng.uniform(1.37,2.55))
            face([(x,y-.093,1.546),(end-.005,y-.093,1.546),
                  (end-.005,y+.093,1.546),(x,y+.093,1.546)],
                 colour(WOODS[idx],rng.uniform(.85,1.13)))
            x=end


def pot(x,y,z,r,ceramic):
    tube((x,y,z),(x,y,z+r*1.35),r*.75,ceramic,WALL,10,r)
    tube((x,y,z+1.16*r),(x,y,z+r*1.39),r*1.04,ceramic,WALL,10)
    p=Vector((x,y,z+1.40*r))
    tube(p-Z*.01,p,r*.93,'493b2c',WALL,10)
    for i in range(19):
        az=i*2.4
        leaf(p,Vector((sin(az),cos(az),rng.uniform(.25,2.8))),r*rng.uniform(1.44,3.2),
             rng.choice(('71a253','3b7158','5b9248','487056')),wide=.169)


def shade(x,y,z,r,color):
    tube((x,y,z+.08),(x,y,z+.25),r,color,WALL,16,r*.67)
    tube((x,y,z+.055),(x,y,z+.09),r*1.04,BRONZE,METAL,16)
    tube((x,y,z+.05),(x,y,z+.06),r*.90,'fff6d5',LIGHT,12)
    tube((x,y,z+.248),(x,y,z+.291),r*.34,BRONZE,METAL,10)


def pendant(x,y,idx):
    tube((x,y,4.435),(x,y,4.488),.115,DARK,METAL,12)
    tube((x,y,4.338),(x,y,4.456),.022,BRONZE,METAL,8)
    shade(x,y,4.065,.31,(TEAL,'c57c3c','547187')[idx])
    tube((x,y,4.045),(x,y,4.119),.095,'fff5cc',LIGHT,12,.158)


def rug(x,y,w,d,border,field,mark):
    # Woven bands, end fringe and a repeating two-tone kilim motif.
    box(x,y,1.551,w,d,.009,border)
    box(x,y,1.557,w-.133,d-.138,.005,field)
    for s in SIDES:
        for i in range(32):
            box(x+s*(w/2+.034),y+d*(i+.5)/32-d/2,1.549,.082,.021,.005,MILK)
        for offset in (.107,.152):
            box(x,y+s*(d/2-offset),1.561,w-.23,.019,.003,mark)
            box(x+s*(w/2-offset),y,1.561,.019,d-.23,.003,mark)
    for i in range(9):
        for j in range(4):
            px=x+(w-.5)*(i-4)/9
            py=y+(d-.4)*(j-1.5)/4
            for k,c in enumerate((mark,field,border)):
                a=(w-.5)*(.46,.29,.12)[k]/9
                b=(d-.46)*(.45,.28,.11)[k]/4
                z=1.564+k*.0015
                face([(px-a,py,z),(px,py-b,z),(px+a,py,z),(px,py+b,z)],c)


def book_stack(x,y,z,n):
    for i in range(n):
        hue=rng.choice((DARK,LEMON,CLAY,TEAL,'8b473a',SKY))
        ox=rng.uniform(-.021,.021)
        box(x+ox,y,z+.021,.216,.294,.041,hue)
        box(x+ox,y-.001,z+.022,.218,.283,.027,MILK)
        box(x+ox,y-.14,z+.022,.217,.024,.043,hue)
        z+=.043
    return z


def books(side,u,z,n):
    for i in range(n):
        h=rng.uniform(.193,.324)
        w=rng.uniform(.036,.073)
        k=rng.choice(('4f9393','b45038','f1bd5d','8b453b','375365','b2b48a','e8c99a'))
        side.box(.122,u+w/2,z+h/2,.196,w-.003,h,k)
        side.box(.224,u+w/2,z+h*.75,.009,w-.013,.012,CREAM)
        if i%3==0:side.box(.224,u+w/2,z+h*.59,.009,w-.013,.006,CREAM)
        u+=w


def art(f,u,z,w,h,style):
    # A miniature framed screen print of Pacific's shoreline, drawn as polygons.
    f.box(.015,u,z,.048,w,h,WALNUT,bevel=.008)
    f.box(.042,u,z,.012,w-.077,h-.077,CREAM)
    w-=.174
    h-=.174
    sky,sea,sun,land=[('f4bb8c','4a888b','ffedb7','225464'),
                      ('9dc2c3','236b7c','fff1c8','305669'),
                      ('c56d5e','2e6077','efc872','233946')][style]
    f.patch(.052,u,z,w,h,sky)
    def patch(depth,c,pts):
        if sum(a*d-b*c0 for (a,b),(c0,d) in zip(pts,pts[1:]+pts[:1]))<0:
            pts=pts[::-1]
        face([f.p(depth,u+a*w,z+b*h) for a,b in pts],c)
    radius=min(w,h)*.15
    face([f.p(.054,u+.209*w+radius*cos(i*tau/24),z+.168*h+radius*sin(i*tau/24)) for i in range(24)],sun)
    patch(.056,sea,[(-.5,-.5),(.5,-.5),(.5,-.02),(-.5,-.02)])
    for i in range(9):
        f.patch(.058,u+(.212+.034*sin(i*3))*w,z-h*(.034+.037*i),w*(.18-.012*i),.009,sun)
    if style==1:
        patch(.060,land,[(-.404,-.147),(.046,-.147),(-.036,-.207),(-.345,-.207)])
        patch(.061,CREAM,[(-.382,-.125),(-.166,.35),(-.166,-.122)])
        patch(.062,LEMON,[(-.145,-.12),(-.145,.27),(.024,-.12)])
        patch(.063,land,[(-.166,.358),(-.166,.297),(-.254,.34)])
        for k in range(3):f.patch(.064,u-w*.183,z-h*(.24+k*.036),w*(.27-.056*k),.012,sky)
    else:
        patch(.060,land,[(-.5,-.38),(.053,-.17),(-.23,-.016),(-.37,.108),(-.5,.141)])
        if style==2:
            patch(.062,CREAM,[(-.312,-.028),(-.185,-.028),(-.213,.252),(-.28,.252)])
            patch(.064,CLAY,[(-.303,.079),(-.2,.079),(-.21,.152),(-.291,.152)])
            patch(.066,land,[(-.318,.245),(-.173,.245),(-.175,.277),(-.317,.277)])
            patch(.067,sun,[(-.277,.28),(-.213,.28),(-.215,.34),(-.276,.34)])
            patch(.068,land,[(-.317,.34),(-.174,.34),(-.249,.397)])
            return
    for i in (0,1,2):
        a,b=-.29+i*.109,.25+.07*sin(i*4)
        patch(.062,land,[(a-.054,b+.03),(a,b-.012),(a+.051,b+.037),(a,b+.007)])

def legs(x,y,z,w,d,h,wood=WALNUT):
    for u in SIDES:
        for v in SIDES:
            rail((x+u*w*.453,y+v*d*.437,z),(x+u*w*.401,y+v*d*.366,z+h),.064,wood,bevel=.008)


def tray(x,y,z,idx):
    # A shallow turned bowl and a handful of oranges.
    tube((x,y,z),(x,y,z+.098),.089,colour(TEAL,.63),WALL,14,.189)
    tube((x,y,z+.097),(x,y,z+.113),.198,CREAM,WALL,14)
    for j in range(5):
        a,b=x+.106*cos(j*tau/5),y+.106*sin(j*tau/5)
        tone=('f0a331','e68830','e3b742','c4432d','e5a545')[j]
        tube((a,b,z+.114),(a,b,z+.167),.042,tone,WALL,8,.068)
        tube((a,b,z+.167),(a,b,z+.214),.068,tone,WALL,8,.039)


def table(idx):
    x,y=-8.95,2.76
    height=(.446,.695,.521)[idx]
    z=1.564+height
    legs(x,y,1.563,1.42,.786,height)
    box(x,y,z-.084,1.354,.71,.12,WALNUT,b=.011)
    box(x,y,z-.026,1.512,.857,.062,(OAK,CREAM,'c19067')[idx],b=.021)
    if idx==1:
        for s in SIDES:
            u=x+s*.465
            tube((u,y,z+.006),(u,y,z+.033),.166,BASES[1],WALL,16,.195)
            tube((u,y,z+.033),(u,y,z+.038),.173,CREAM,WALL,16)
            tube((u+.176,y+.228,z+.005),(u+.176,y+.228,z+.153),.064,TEAL,WALL,12)
            tube((u+.176,y+.228,z+.154),(u+.176,y+.228,z+.158),.054,'4f362d',WALL,12)
            box(u-.246,y,z+.012,.021,.236,.012,CHROME,METAL)
        tray(x,y,z+.006,idx)
    elif idx==0:
        book_stack(x-.36,y-.09,z+.006,3)
        tray(x+.274,y,z+.006,idx)
        box(x+.56,y-.172,z+.019,.088,.213,.027,INK,b=.011)
    else:
        for i in range(3):
            box(x-.24+i*.047,y+.047*i,z+.008+.005*i,.562,.376,.004,CREAM)
        for i in range(5):
            box(x-.416+i*.073,y+.157,z+.026,.059,.19,.004,(CLAY,LEMON,TEAL,INK,SKY)[i])
        brushes(x+.373,y+.1,z+.005)
        book_stack(x+.534,y-.174,z+.006,2)


def brushes(x,y,z):
    tube((x,y,z),(x,y,z+.177),.081,'b7bda0',METAL,10,.094)
    tube((x,y,z+.135),(x,y,z+.164),.096,CLAY,WALL,10)
    for k in range(7):
        a=k*tau/7
        b=Vector((x,y,z+.049))
        d=Vector((.124*cos(a),.124*sin(a),rng.uniform(.276,.394)))
        tube(b,b+d,.009,OAK,WALL,5)
        tube(b+d,b+d*1.13,.019,(CLAY,DARK,LEMON,TEAL)[k%4],WALL,5,.008)


def sill_bench(idx):
    x,y=-5.783,2.995
    legs(x,y,1.546,.476,1.455,.353)
    box(x,y,1.844,.472,1.498,.274,OAK,b=.034)
    box(x,y,2.024,.507,1.51,.134,CREAM,b=.035)
    for k in (-1,1):
        box(x-.239,y+.365*k,1.834,.041,.710,.229,BASES[idx],b=.007)
        box(x-.271,y+.365*k,1.858,.039,.159,.025,BRONZE,METAL)
    pot(x,3.51,2.095,.096,CLAY)
    book_stack(x,2.536,2.095,2)


def drawers(f,u,z,w,h,body,knob=BRONZE):
    f.box(.018,u,z,.042,w-.017,h-.018,body,bevel=.009)
    f.box(.042,u,z,.016,w-.117,h-.102,colour(body,1.13))
    f.box(.077,u,z+h*.22,.052,min(w*.48,.187),.027,knob,METAL,bevel=.006)


def rear(idx):
    # The back wall houses a different fitted unit on each lot. Window sills
    # are kept clear to preserve daylight and the view from the street.
    x=-12.63
    c=(WALNUT,'8fa18a','a97950')[idx]
    height=(.762,.851,.839)[idx]
    z=FLOOR+height
    box(x+.304,2.345,1.645,.576,5.94,.194,'4d3d34')
    box(x+.323,2.345,1.63+height*.46,.645,5.964,height*.841,c)
    box(x+.356,2.345,z,.715,6.009,.068,(OAK,CREAM,'c99a6c')[idx],b=.012)
    f=Elevation(-11.98,0)
    for j in range(10):
        y=-.34+j*.597
        if idx==1 and j in (0,1):continue
        if j%3==1:
            for k in range(3):
                drawers(f,y,1.659+(k+.5)*(height-.164)/3,.592,(height-.164)/3,c)
        else:
            drawers(f,y,1.624+height*.435,.590,height-.149,c)
    if idx==0:
        # Alcove bookcases with warm brass shelf lighting.
        for center,width in [(-.307,.574),(2.24,1.223),(4.99,.558)]:
            box(x+.063,center,3.115,.102,width,1.646,'4c372d')
            for s in SIDES:
                box(x+.201,center+s*width*.5,3.114,.394,.049,1.649,c,b=.007)
            for i in range(5):
                h=z+.055+.399*i
                box(x+.206,center,h,.413,width+.09,.043,c,b=.005)
                if i<4:
                    books(Elevation(x+.119,0),center-width/2+.033,h+.023,int((width-.061)/.066))
                if i>0:
                    box(x+.364,center,h-.027,.019,width-.104,.014,'fbc477',LIGHT)
        pot(-12.28,.512,z+.034,.154,TEAL)
        book_stack(-12.245,4.144,z+.034,4)
        radio(-12.317,3.642,z+.034)
    elif idx==1:
        # Rounded enamel refrigerator with separate freezer, drip sink and tap.
        box(-12.269,-.053,2.625,.706,1.105,2.061,TEAL,b=.116)
        for mid,h in ((2.301,1.34),(3.319,.619)):
            box(-11.94,-.053,mid,.107,1.07,h,'559992',b=.057)
            box(-11.871,.353,mid+.046,.067,.062,h*.62,CHROME,METAL,b=.015)
        for i,col in enumerate((LEMON,CREAM,CLAY)):
            box(-11.878,-.407+i*.166,3.243+.058*(i%2),.019,.096,.135,col)
        box(-12.312,3.79,z+.036,.474,1.056,.027,CHROME,METAL,b=.011)
        box(-12.312,3.79,z+.052,.373,.884,.016,'385b5f',METAL,b=.006)
        rail((-12.528,3.79,z),(-12.528,3.79,z+.328),.031,CHROME,METAL)
        rail((-12.528,3.79,z+.325),(-12.264,3.79,z+.325),.032,CHROME,METAL)
        rail((-12.264,3.79,z+.325),(-12.264,3.79,z+.23),.033,CHROME,METAL)
        box(-12.256,2.185,z+.039,.577,1.189,.028,INK,b=.008)
        for a in SIDES:
            for b in SIDES:
                px=-12.259+a*.142
                py=2.183+b*.265
                tube((px,py,z+.052),(px,py,z+.071),.121,CHROME,METAL,12)
                tube((px,py,z+.072),(px,py,z+.078),.087,DARK,WALL,12)
        box(-12.462,2.185,3.687,.313,1.087,.498,BASES[1],b=.021)
        box(-12.346,2.185,3.408,.562,1.188,.108,CHROME,METAL,b=.011)
        box(-12.294,2.185,3.352,.166,.732,.022,CREAM,LIGHT)
        tray(-12.245,1.153,z+.037,idx)
        pot(-12.28,4.862,z+.036,.141,CLAY)
    else:
        # Ceramic glazes, rolled canvases and a brush station.
        for j in range(3):
            zh=z+.448+j*.382
            box(-12.423,2.23,zh,.381,1.214,.054,OAK,b=.009)
            for k in range(5):
                u=1.792+k*.215
                tone=(LEMON,TEAL,'c65545','9ab2a7','ba794a')[(k+j)%5]
                tube((-12.344,u,zh+.029),(-12.344,u,zh+.253),.092,tone,WALL,8)
                tube((-12.344,u,zh+.253),(-12.344,u,zh+.287),.096,CREAM,WALL,8)
        for j in range(3):
            brushes(-12.28,.13+j*.395,z+.035)
        for j in range(7):
            py=3.331+j*.231
            tube((-12.24,py,z+.035),(-12.24,py,z+.363+.263*sin(j*.7)),.097,MILK,WALL,8)
        pot(-12.287,4.984,z+.035,.147,'487e79')

def radio(x,y,z):
    box(x,y,z+.124,.224,.469,.246,'9f573a',b=.031)
    box(x+.114,y-.062,z+.111,.017,.302,.172,'d7bc91')
    for j in range(7):
        box(x+.128,y-.061,z+.046+.022*j,.018,.28,.009,WALNUT)
    for h in (.08,.17):
        tube((x+.116,y+.152,z+h),(x+.144,y+.152,z+h),.038,BRONZE,METAL,9)
    rail((x-.036,y-.14,z+.237),(x-.036,y-.34,z+.53),.011,CHROME,METAL)


def front_nook(idx):
    x,y=-8.94,-.395
    c=(OAK,'6d8e86','d49b6a')[idx]
    f=Elevation(0,-.644,Y)
    box(x,y,1.848,3.664,.438,.533,c,b=.018)
    box(x,y,2.139,3.786,.501,.073,(WALNUT,MILK,WALNUT)[idx],b=.009)
    for j in range(6):
        u=7.433+j*.604
        drawers(Elevation(0,-.188,Y),u,1.87,.59,.437,c)
    if idx==0:
        # Rounded cabinet radio, framed coastal print, a table lamp and linen.
        art(f,8.94,3.192,2.064,1.304,idx)
        tube((-7.55,y,2.176),(-7.55,y,2.245),.156,BRONZE,METAL,12)
        tube((-7.55,y,2.244),(-7.55,y,2.631),.039,BRONZE,METAL,10)
        shade(-7.55,y,2.555,.202,CREAM)
        book_stack(-9.861,y,2.176,3)
        pot(-10.447,y,2.176,.108,LEMON)
    elif idx==1:
        for i in range(3):
            u=7.73+i*1.196
            f.box(.159,u,3.453,.315,1.181,.931,BASES[1],bevel=.014)
            for s in SIDES:
                v=u+s*.281
                f.box(.328,v,3.447,.055,.544,.836,'c0c6a9',bevel=.009)
                f.box(.358,v,3.447,.019,.456,.725,'91a089')
                f.box(.379,v-s*.191,3.278,.036,.035,.153,BRONZE,METAL,bevel=.007)
            f.box(.211,u,2.979,.059,1.076,.033,CREAM,LIGHT)
        for i in range(5):
            for j in range(24):
                f.patch(.022,7.237+j*.148,2.267+i*.154,.145,.151,
                        (BASES[1],CREAM,'92a9ad',MILK)[(j+2*i)%4])
        for i in range(3):
            ux=-7.55-i*.279
            a=2.382+.047*i
            tube((ux,y,2.179),(ux,y,a),.107,(CLAY,TEAL,LEMON)[i],WALL,12)
            tube((ux,y,a),(ux,y,a+.057),.114,CREAM,WALL,12)
        pot(-10.43,y,2.179,.125,CREAM)
    else:
        for i in range(3):
            art(f,7.816+i*1.165,3.107+.156*(i%2),1.032,1.238,(i+2)%3)
        for k in range(4):
            x=-7.579-k*.824
            if k%2:brushes(x,y,2.177)
            else:book_stack(x,y,2.177,3+k)


def workshop(idx):
    # Floor stall lines and inset inspection covers lead up to the distant bench.
    for side in SIDES:
        y=-3.21+side*1.199
        for i in range(11):
            box(-4.872-i*.589,y,.945,.444,.061,.005,'e7c373')
    for cx in (-5.542,-8.32,-10.841):
        box(cx,-3.212,.944,.009,3.947,.005,'8f8171')
    box(-11.054,-3.212,.946,.624,1.803,.012,INK)
    for i in range(16):
        box(-11.054,-4+i*.103,.953,.589,.044,.005,'58575a')
    # Peg rail, simple spanners and hose loops in the rear workstation.
    for k in range(9):
        y=-4.453+k*.304
        a=2.609+.089*sin(k)
        tube((-12.306,y,2.828),(-12.21,y,2.828),.013,BRONZE,METAL,6)
        rail((-12.236,y,2.824),(-12.236,y,a-.248),.029,CHROME,METAL)
        tube((-12.236,y,a-.056),(-12.236,y,a-.264),.044,(CLAY,LEMON,TEAL)[(idx+k)%3],WALL,8)
    for i in range(3):
        y=-4.275+i*.764
        x=-12.045
        box(x,y,2.009,.35,.584,.212,('3c626d','985431','446861')[(i+idx)%3],b=.027)
        box(x,y,2.134,.344,.572,.043,INK)
        box(x+.171,y,2.062,.018,.107,.068,BRONZE,METAL)


def furnish(idx):
    for x,y in ((-7.36,1.03),(-10.48,3.25)):
        pendant(x,y,idx)
    for x in (-7.943,-10.191):
        box(x,1.565,4.424,.143,4.456,.124,(OAK,CREAM,WALNUT)[idx],b=.012)
    rug(-8.953,2.711,3.82,1.845,
        ('964630','2b5b5e','315664')[idx],
        ('c67950','97aba2','688d99')[idx],
        ('f0cd89','e7d5b6','f5bc68')[idx])
    table(idx)
    sill_bench(idx)
    rear(idx)
    front_nook(idx)
    workshop(idx)
