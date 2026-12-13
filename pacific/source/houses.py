"""Cedar Heights. Run with blender --background --factory-startup --python houses.py"""
from pathlib import Path
import sys
import os

import bpy
import numpy as np
from mathutils import Vector
from math import sin,cos,pi,tau,ceil,hypot

HERE=Path(__file__).resolve().parent
sys.dont_write_bytecode=True
sys.path.insert(0,str(HERE))
from houses_mesh import (
    begin,finish,create_materials,face,rail,tube,box,namesign,colour,rng,
    X,Y,Z,AXES,WALL,ROOF,GLASS,METAL,LIGHT,LEAVES,INTERIOR
)
from houses_yards import parcel,hanger,bouquet,vine

# The background models retain their original sealed facades. Build the playable
# variants with "blender -b --factory-startup -P houses.py -- --interiors".
LIVE = '--interiors' in sys.argv
if LIVE:
    import houses_rooms as rooms
    import houses_upper as upper
    import houses_parcels as cartons

OUT=HERE.parent/"game"/"art"
OUT.mkdir(exist_ok=True,parents=True)
TRIM="faf4e5"
IVORY="e9dfc8"
SHADOW="43392e"
INK="242932"
BRASS="daaf64"
SILVER="b9c5c6"
CEDAR="956246"
SIDES=(-1,1)
STYLES=(
    # Name, weatherboards, stain, slate, eaves, ridge, garage, street number
    ("blue","86aec2","294b5d","565361",4.87,7.18,4.49,"1528"),
    ("yellow","edc27a","49564e","66564f",7.31,9.49,4.62,"1532"),
    ("rose","d97978","344858","565662",5.21,7.46,4.37,"1540"),
)
LANDING=1.54
GROUND=.94
GATE=-4.41
FRONT=-5.31
PORCH=-3.27
END=-12.81
L=-.87
R=5.56
GL=-5.53
GJ=-.89
YDOOR=.63


class Elevation:
    """Coordinates measured outwards from wall, along the facade and upwards."""
    def __init__(self,x,y,normal=X):
        self.base=Vector((x,y,0.))
        self.axes=(normal,Z.cross(normal),Z)
    def p(self,a,b,z):
        n,u,v=self.axes
        return self.base+n*a+u*b+v*z
    def box(self,a,b,z,w,d,h,c,mat=WALL,bevel=0,ao=.87):
        box(*self.p(a,b,z),w,d,h,c,mat,bevel,self.axes,ao)
    def patch(self,a,u,z,w,h,c,material=WALL,shade=(.7,.7,.98,.98)):
        face([self.p(a,u-w/2,z-h/2),self.p(a,u+w/2,z-h/2),
              self.p(a,u+w/2,z+h/2),self.p(a,u-w/2,z+h/2)],c,material,
             [(0.,0.),(1.,0.),(1.,1.),(0.,1.)],shade)
    def siding(self,left,right,bottom,top,paint,ridge=0,openings=()):
        """Actual projecting lips. Each board catches a slender contact shadow."""
        count=max(1,round((top+ridge-bottom)/.155))
        pitch=(top+ridge-bottom)/count
        point=self.p
        for i in range(count):
            z=bottom+pitch*i
            inset=lambda h:max(0.,h-top)*(right-left)/2/ridge if ridge else 0
            k0,k1=inset(z),inset(z+pitch)
            c=colour(paint,rng.uniform(.94,1.05))
            if i>=count-2:c=colour(c,.83 if i==count-2 else .63)
            if openings and any(z < z1 and z+pitch > z0 for _,_,z0,z1 in openings):
                rooms.board(self,left,right,z,pitch,c,openings)
                continue
            a,b=point(.045,left+k0,z),point(.045,right-k0,z)
            m,n=point(.019,left+k1,z+pitch),point(.019,right-k1,z+pitch)
            if right-left-2*k1>.0001:face([a,b,n,m],c,ao=[1.,1.,.817,.817])
            else:face([a,b,n],c,ao=[1,1,.71])
            face([a,point(.015,left+k0,z),point(.015,right-k0,z),b],colour(c,.46))


def window(side,u,z,width,height,count=1,shutters=False,glass="fbfaff",panes=True,clear=False):
    """Double-hung timber sash, rebated jambs, transom and projecting sill."""
    b=side.box
    tbot=z-height/2
    if not clear:
        b(.047,u,z,.074,width+.236,height+.259,colour(TRIM,.47))
        b(.087,u,z,.032,width+.121,height+.183,"283440")
    for s in SIDES:
        b(.126,u+s*(width*.5+.039),z,.115,.118,height+.241,TRIM,bevel=.012)
        b(.143,u+s*(width*.5-.036),z,.052,.04,height+.029,IVORY)
        if shutters:
            pos=u+s*(width*.5+.296)
            b(.086,pos,z,.057,.333,height+.058,colour(accent,.72))
            for j in range(10):
                b(.122,pos,tbot+.08+height*(j+.16)/10,.033,.269,height*.065,accent)
            for k in SIDES:b(.134,pos,z+height*.485*k,.045,.335,.087,accent)
    b(.132,u,z+height*.5+.046,.131,width+.268,.153,TRIM,bevel=.009)
    b(.144,u,z+height*.5+.128,.184,width+.344,.043,IVORY,bevel=.006)
    b(.117,u,tbot-.116,.11,width+.183,.12,IVORY)
    b(.161,u,tbot-.029,.233,width+.352,.086,TRIM,bevel=.009)
    if clear:
        # Playable panes belong to windows.gd, individually removable without
        # changing the house mesh shared by the other lots. Keep the wide
        # picture window free of fixed mullions through the traversal arc.
        b(.095,u,tbot+.019,.047,width,.039,accent)
        if width>2.0:
            for s in SIDES:
                v=u+s*(width*.5-.061)
                b(.122,v,z,.046,.039,height,'327f83',METAL)
                for dz in (.153,height-.153):
                    b(.159,v,tbot+dz,.052,.066,.213,BRASS,METAL,.006)
        else:
            b(.138,u,z+.38*height,.073,width,.061,TRIM)
            for s in SIDES:
                b(.138,u+s*width*.173,z+.44*height,.053,.036,height*.12,IVORY)
        return
    step=width/count
    for j in range(count):
        q=u+(j+.5-count/2)*step
        side.patch(.111,q,z,step-.021,height-.031,glass,rooms.CLEAR if clear else GLASS)
        b(.143,q,z-.014,.045,step,.057,TRIM)
        if j:b(.138,q-step/2,z,.073,.092,height+.017,TRIM)
        if panes:
            b(.144,q,z+height*.242,.031,.023,height*.486,TRIM)
            b(.144,q,z+height*.231,.03,step,.026,TRIM)
    b(.147,u,tbot+.036,.061,width,.052,IVORY)


def front_door(side):
    b=side.box
    z=LANDING
    b(.104,YDOOR,z+1.222,.116,1.894,2.44,accent)
    for s in SIDES:
        b(.18,YDOOR+s*.916,z+1.22,.177,.132,2.47,TRIM,bevel=.012)
        b(.19,YDOOR+s*.565,z+1.12,.132,.095,2.29,TRIM)
        q=YDOOR+s*.739
        side.patch(.178,q,z+1.172,.258,1.944,"f4e3ba",GLASS)
        for k in range(4):b(.208,q,z+.533+.419*k,.037,.268,.03,TRIM)
    b(.185,YDOOR,z+2.46,.178,2.055,.141,TRIM,bevel=.009)
    b(.213,YDOOR,z+2.139,.183,1.92,.109,TRIM,bevel=.009)
    side.patch(.171,YDOOR,z+2.289,1.71,.19,"ffdeb3",GLASS)
    for j in range(-2,3):b(.193,YDOOR+j*.31,z+2.291,.048,.036,.201,TRIM)
    stain=("643128","384943","784039")[index]
    b(.172,YDOOR,z+1.05,.093,1.038,2.08,stain)
    side.patch(.224,YDOOR,z+1.675,.804,.564,"dfebcb",GLASS)
    for j in range(-1,2):b(.236,YDOOR+j*.251,z+1.672,.028,.021,.596,IVORY)
    for j in (-1,1):
        for h in (.386,.99):
            b(.219,YDOOR+.204*j,z+h,.057,.344,.53,colour(stain,.58))
            b(.246,YDOOR+.204*j,z+h,.028,.28,.451,colour(stain,1.18),bevel=.011)
    b(.261,YDOOR+.432,z+1.025,.036,.074,.267,BRASS,METAL,.008)
    tube(side.p(.267,YDOOR+.435,z+1.042),side.p(.347,YDOOR+.435,z+1.042),.044,BRASS,METAL,10)


def wing_shell(xa,xb,ya,yb,base,eave,paint):
    if LIVE:
        rooms.structure(Elevation,index,eave)
        upper.structure(Elevation,index,eave)
    else:
        box((xa+xb)/2,(ya+yb)/2,(base+eave)/2,xb-xa,yb-ya,eave-base,paint)
    box((xa+xb)/2,(ya+yb)/2,(base-1.6)/2,xb-xa+.061,yb-ya+.069,base+1.6,"afa18d")
    for y in (ya,yb):
        box((xa+xb)/2,y,base-.17,xb-xa+.12,.166,.243,IVORY)
        for x in (xa,xb):box(x,y,(base+eave)*.5,.165,.173,eave-base+.02,TRIM,b=.007)


def gable_roof(origin,normal,span,run,eave,peak,colourRoof,over=.39):
    """Weathered shingle planes. The rake, verge and eave boards are solid."""
    x,y=origin
    f=Elevation(x,y,normal)
    half=span*.5+over
    low=eave-(peak-eave)*over*2/span
    # The garage rake must stop outside the upper bedroom wall.
    left,right=(-run+.04 if LIVE and normal==-Y else -run-.32),.454
    sl=hypot(half,peak-low)
    for s in SIDES:
        a,b=f.p(left,0,peak),f.p(right,0,peak)
        c,d=f.p(right,s*half,low),f.p(left,s*half,low)
        top=[a,b,c,d]
        uv=[(left/2.54,sl/2.03),(right/2.54,sl/2.03),(right/2.54,0),(left/2.54,0)]
        if s<0:top.reverse();uv.reverse()
        face(top,colourRoof,ROOF,uv)
        face([p-.106*Z for p in top[::-1]],"ac8865")
        for p,q in ((a,d),(b,c)):
            rail(p-Z*.112,q-Z*.112,.152,TRIM,d=.232,bevel=.012)
            rail(p+Z*.009,q+Z*.009,.197,IVORY,d=.045)
        f.box((left+right)*.5,s*half,low-.104,right-left,.131,.217,TRIM,bevel=.008)
        f.box((left+right)*.5,s*(half+.08),low-.112,right-left,.091,.119,IVORY,METAL,.018)
        # Thin shadow at the butt of each shingle course.
        for j in range(1,int(sl/.145)+1):
            t=.145*j/sl
            if t>.998:continue
            u=s*half*(1-t)
            v=low+(peak-low)*t
            f.box((left+right)*.5,u,v,right-left,.015,.013,colour(colourRoof,.61))
    f.box((left+right)*.5,0,peak+.024,right-left+.14,.215,.084,colourRoof,ROOF,.02)


def rainpipe(x,y,z0,z1):
    tube((x,y,z0),(x,y,z1),.052,"d4ccb9")
    for z in (z0+.29,z1-.27):tube((x,y,z),(x,y,z+.035),.061,accent)
    tube((x,y,z1),(x,y+.21,z1+.18),.055,IVORY)


def main_wing():
    mid=(L+R)/2
    wing_shell(END,FRONT,L,R,LANDING,eave,paint)
    f=Elevation(FRONT,0)
    f.siding(L,R,LANDING,eave,paint,peak-eave,rooms.FRONT+upper.FRONT if LIVE else ())
    if LIVE:rooms.door(f,accent)
    else:front_door(f)
    # Street-facing division widths differ in each variant.
    if LIVE:
        if index==2:rooms.bay_frame(f)
        window(f,3.54,3.153,2.513,1.974,clear=True)
    elif index!=2:
        window(f,3.54,LANDING+1.479,2.513,1.706,3,panes=index!=2)
    if LIVE:
        upper.frames(f,upper.FRONT,window,index,True)
    elif index==1:
        for y in (.63,3.95):window(f,y,5.87,1.676,1.693,2,True)
    if index==2 and not LIVE:
        win=Elevation(FRONT+.206,0)
        f.box(.136,3.54,LANDING+1.487,.215,2.956,2.244,IVORY)
        window(win,3.54,LANDING+1.487,2.696,1.755,3)
    window(f,mid,eave+.526,1.074,.985,panes=True)
    for s in SIDES:
        y=mid+s*(R-L)*.48
        for j in range(3):f.box(.102,y-s*j*.124,eave-.066,.091,.072,.118,IVORY)
    for s,y in ((1,R),(-1,L)):
        side=Elevation(0,y,Y*s)
        lo,hi=sorted((-FRONT*s,-END*s))
        side.siding(lo,hi,LANDING,eave,paint,openings=rooms.SIDE+upper.SIDE if LIVE and s==1 else ())
        if s==1:
            for x in (-7.27,-10.984):
                window(side,-x,LANDING+1.558,1.466,1.52,2,shutters=True,clear=LIVE)
        if LIVE and s==1:
            upper.frames(side,upper.SIDE,window,index)
        elif not LIVE and index==1:
            for x in (-7.38,-10.733):
                window(side,-x*s,5.89,1.404,1.531,2,shutters=False)
    rear=Elevation(END,0,-X)
    rear.siding(-R,-L,LANDING,eave,paint,peak-eave,rooms.REAR+upper.REAR if LIVE else ())
    if LIVE:upper.frames(rear,upper.REAR,window,index)
    for y in (.75,3.778):
        window(rear,-y,LANDING+1.594,1.45,1.48,2,clear=LIVE)
        if not LIVE and index==1:window(rear,-y,5.897,1.361,1.345,2)
    gable_roof((FRONT,mid),X,R-L,FRONT-END,eave,peak,slate)
    # Raised roof returns, brackets and flashed vents.
    for s in SIDES:
        for x in [FRONT,END]:
            box(x,mid+s*(R-L)/2,eave-.302,.63,.391,.113,TRIM,b=.01)
    for x in (FRONT-.418,END+.368):
        rainpipe(x,R+.139,LANDING-.616,eave-.583)
    # Weathered red-brown brick flue and terracotta chimney pots.
    x,y=-10.89,3.737
    for j in range(15):
        u=peak-1.345+j*.118
        box(x,y,u,.706,.601,.114,colour("95523c",rng.uniform(.83,1.2)),b=.008)
    for z,w,h,c in [(peak+.383,.835,.132,"c7b9a2"),(peak+.48,.892,.07,"e2d4b8")]:
        box(x,y,z,w,w*.9,h,c,b=.01)
    for sign in SIDES:
        a=x+sign*.17
        tube((a,y,peak+.486),(a,y,peak+.764),.132,"996141",WALL,12,.105)
        tube((a,y,peak+.764),(a,y,peak+.769),.089,"2a1c17",WALL,12)


def porch():
    left,right=L+.056,R-.083
    mid=(left+right)*.5
    width=right-left
    for i in range(12):
        box(PORCH-(i+.5)*(PORCH-FRONT)/12,mid,LANDING-.038,(PORCH-FRONT)/12-.004,
            width,.083,colour("a97d57",rng.uniform(.87,1.09)),b=.004)
    box((FRONT+PORCH)*.5,mid,LANDING-.22,PORCH-FRONT,width,.308,"857060")
    box(PORCH,mid,LANDING-.147,.145,width+.104,.264,TRIM,b=.012)
    for s in SIDES:
        box((FRONT+PORCH)*.5,mid+s*width*.5,LANDING-.138,PORCH-FRONT,.135,.252,TRIM)
    top=4.33 if index!=2 else 4.472
    columnX=PORCH-.11
    columns=[left+.111,-.221,1.483,3.561,right-.111]
    pedestal=("ede7d7","c7a687","efe3cf")[index]
    for j,u in enumerate(columns):
        # Tapered Tuscan or square Craftsman columns and shadowed capitals.
        if index==1:
            box(columnX,u,LANDING+.43,.355,.355,.859,pedestal,b=.012)
            box(columnX,u,LANDING+.89,.407,.407,.089,TRIM,b=.007)
            box(columnX,u,(top+LANDING+.874)*.5,.216,.216,top-LANDING-.904,TRIM,b=.018)
        else:
            tube((columnX,u,LANDING+.161),(columnX,u,top-.213),.103,TRIM,WALL,12,.086)
        for v,r,d,c in [(LANDING+.081,.26,.162,IVORY),(LANDING+.192,.226,.06,TRIM),
                        (top-.234,.212,.076,IVORY),(top-.164,.276,.067,TRIM),(top-.087,.308,.081,IVORY)]:
            box(columnX,u,v,r,r,d,c,b=.005)
        if j in (1,3):
            hanger(columnX+.278,u,top-.173,index+j)
        if index==2:
            for s in SIDES:
                rail((columnX,u,top-.68),(columnX,u+s*.414,top-.142),.075,TRIM,bevel=.009)
    for a,b in zip(columns,columns[1:]):
        if a<YDOOR<b:continue
        for dz in (.139,.965):
            box(columnX,(a+b)*.5,LANDING+dz,.088,b-a,.084,TRIM,b=.009)
        n=max(1,int((b-a)/.136))
        for i in range(1,n):box(columnX,a+(b-a)*i/n,LANDING+.552,.041,.046,.779,IVORY)
    # Side rails keep the front stair as the single open passage.
    for u in (left+.102,right-.102):
        for dz in (.139,.966):box((FRONT+PORCH)*.5,u,LANDING+dz,PORCH-FRONT,.083,.073,TRIM)
        for i in range(12):box(FRONT+.21+.139*i,u,LANDING+.555,.047,.048,.786,IVORY)
    # Open rafters under a shallow standing-seam cover.
    for i in range(13):
        box((FRONT+PORCH)*.5,mid+width*(i/12-.5),top+.021,PORCH-FRONT+.61,.084,.144,IVORY)
    box(PORCH-.04,mid,top+.033,.265,width+.439,.243,IVORY,b=.022)
    box(PORCH+.245,mid,top+.078,.161,width+.442,.251,TRIM,b=.018)
    box(PORCH+.272,mid,top+.244,.139,width+.517,.066,IVORY)
    a=Vector((PORCH+.336,left-.257,top+.213))
    b=Vector((FRONT-.046,left-.257,top+.514))
    off=Y*(width+.514)
    face([a,a+off,b+off,b],slate,ROOF)
    face([a,b,b+off,a+off],IVORY)
    for j in range(14):rail(a+off*j/13,b+off*j/13,.028,slate,d=.035)
    for v in (0,1):rail(a+off*v-Z*.067,b+off*v-Z*.067,.137,TRIM,d=.172)
    # Brass number plaque, bell and entrance sconce.
    x=FRONT+.124
    box(x,-.489,3.41,.138,.392,.216,accent,b=.014)
    namesign(number,x+.076,-.489,3.406,.113,TRIM)
    box(x,-.489,2.788,.124,.088,.16,BRASS,METAL)
    box(x+.065,2.038,3.429,.236,.153,.127,INK,METAL)
    box(x+.135,2.038,3.257,.137,.138,.212,"fff9cb",LIGHT,b=.009)
    for v in (3.125,3.39):box(x+.135,2.038,v,.202,.195,.05,INK,METAL,.009)
    # Keep the landing clear under the picture window on playable homes.
    if LIVE:
        for u in (2.261,4.81):
            box(FRONT+.221,u,1.941,.283,.364,.417,accent,b=.014)
            box(FRONT+.221,u,2.134,.326,.403,.061,IVORY,b=.008)
            bouquet(FRONT+.251,u,2.16,.172,index)
        return
    # Balcony planter, trailing blooms in front of the bay.
    box(FRONT+.417,3.51,2.069,.336,2.356,.233,accent,b=.017)
    box(FRONT+.422,3.51,2.188,.388,2.431,.056,IVORY,b=.008)
    for j in range(6):bouquet(FRONT+.483,2.565+j*.371,2.197,.209,j+index)



def garage():
    """Hollow garage, continuous raised door, rails, workbench and paint shelves."""
    x=(END+GATE)/2
    y=(GL+GJ)/2
    w=GATE-END
    d=GJ-GL
    low,high=-4.981,-1.45
    openH=3.532
    z=(GROUND+garageHeight)/2
    h=garageHeight-GROUND
    box(x,y,(GROUND-1.6)/2,w,d,GROUND+1.6,"9a958e",ao=.65)
    box(x,y,GROUND-.063,w+.087,d,.127,"c8c0af")
    box(x,y,garageHeight-.116,w,d,.201,"c6b89f")
    for s,ed in [(-1,GL),(1,GJ)]:
        side=Elevation(0,ed,s*Y)
        a,b=sorted((-GATE*s,-END*s))
        side.siding(a,b,GROUND,garageHeight,paint,1.82)
        box(x,ed-.091*s,z,w,.182,h,"968977",INTERIOR,ao=.48)
        for t in (GATE,END):box(t,ed,z,.179,.153,h+.014,TRIM,b=.013)
        if s==-1:
            for t in (END+1.998,END+5.867):
                window(side,t,2.788,1.286,1.061,2,index!=2)
            v=garageHeight+.611
            if index!=2:window(side,x,v,1.057,.817)
            else:
                side.box(.076,x,v,.172,1.259,.822,TRIM,bevel=.014)
                side.box(.173,x,v,.071,1.129,.731,INK)
                for j in range(8):side.box(.215,x,v+j*.086-.292,.044,1.112,.042,IVORY)
    back=Elevation(END,0,-X)
    back.siding(-GJ,-GL,GROUND,garageHeight,paint)
    box(END+.099,y,z,.198,d,h,"c3a884")
    window(back,-y,2.71,1.49,1.29,2)
    f=Elevation(GATE,0)
    for a,b in [(GL,low),(high,GJ)]:
        f.siding(a,b,GROUND,openH,paint)
        f.box(-.12,(a+b)*.5,z,.24,b-a,h,IVORY)
        q=(a+b)*.5
        f.box(.119,q,2.803,.132,.134,.412,INK,METAL,.012)
        f.box(.201,q,2.779,.12,.143,.228,"ffefcb",LIGHT,.014)
        for v in (2.647,2.906):f.box(.21,q,v,.213,.192,.054,INK,METAL,.009)
        for sign in SIDES:f.box(.27,q+.068*sign,2.777,.018,.019,.214,INK,METAL)
    f.siding(GL,GJ,openH,garageHeight,paint)
    f.box(-.121,y,(openH+garageHeight)/2,.244,d,garageHeight-openH,IVORY)
    for t,s in ((low,1),(high,-1)):
        f.box(-.044,t,(GROUND+openH)/2,.392,.136,openH-GROUND+.027,TRIM,bevel=.013)
        f.box(.105,t-.084*s,(GROUND+openH)/2,.12,.078,openH-GROUND+.097,IVORY)
        f.box(-.347,t,2.329,.087,.067,2.775,SILVER,METAL)
        f.box(-1.715,t,3.682,2.825,.086,.093,SILVER,METAL)
    f.box(.019,y,openH,.344,high-low+.313,.191,TRIM,bevel=.011)
    f.box(.088,y,openH+.123,.319,high-low+.45,.07,IVORY,bevel=.009)
    for i in range(6):
        f.box(-.578-.442*i,y,3.698,.428,high-low,.11,"a99a88",bevel=.012)
    if index==0:
        f.box(.085,y,openH+.352,.071,.849,.238,accent,bevel=.014)
        namesign(number,GATE+.132,y,openH+.341,.188,"f6ebd0")
    elif index==1:
        for j in range(7):f.box(.136,y+(j-3)*.153,openH+.367,.087,.08,.137,accent,bevel=.006)
    else:
        for j in range(14):
            f.box(.233,y+(j-6.5)*.303,openH+.344,.71,.076,.112,TRIM,bevel=.008)
        for j in range(4):f.box(.116+j*.134,y,openH+.43,.045,4.164,.061,IVORY,bevel=.004)
    gable_roof((x,GL),-Y,w,d,garageHeight,garageHeight+1.82,slate)
    if LIVE:
        rainpipe(GATE+.12,GL+.133,.892,garageHeight-.557)
    else:
        garage_fit()


def garage_fit():
    # Plywood wall, shelves and an enamel tool chest.
    y=(GL+GJ)/2
    d=GJ-GL
    x=-12.31 if LIVE else -9.963
    box(x-.223,y,2.705,.127,d-.328,3.51,"65584c",INTERIOR)
    box(x-.121,y,2.531,.141,3.24,1.248,"a6815e",INTERIOR)
    for k in range(14):
        box(x-.044,y-1.523+k*.234,2.559,.041,.039,1.091,"826146",INTERIOR)
    for i in range(3):
        q=y+(i-1)*1.111
        box(x+.167,q,1.383,.734,1.081,.886,("414a4d","b6472f","414a4d")[i],INTERIOR,b=.018)
        for k in range(3):
            box(x+.533,q,1.174+.221*k,.053,.936,.199,("657173","bf4f36","657173")[i],INTERIOR,b=.008)
            box(x+.57,q,1.223+.221*k,.053,.536,.027,SILVER,METAL)
    for z in (1.862,3.091):box(x+.181,y,z,.844,3.398,.089,"af7c4c",b=.01)
    for i in range(8):
        q=y+(i-3.5)*.371
        h=rng.uniform(.193,.396)
        tube((x+.167,q,3.137),(x+.167,q,3.137+h),.131,["8b4333","ab803f","306274"][i%3],METAL,10)
        tube((x+.167,q,3.193),(x+.167,q,3.293),.134,"e8d294",WALL,10)
    box(x+.493,y,3.016,.093,2.587,.059,"fff7d1",LIGHT)
    for i in range(4):
        for pair,x in enumerate((-7.278,-8.495)):
            z=1.171+i*.568
            box(x,-5.073,z,1.214,.574,.068,"524535")
            if LIVE:
                cartons.deep_shelf(x,z+.034,i,pair,index)
                continue
            for s in (-1,1):
                box(x+.286*s,-5.093,z+.247,.533,.416,.427,rng.choice(["a2835c","394e5a","7d654a"]),INTERIOR,b=.014)
                box(x+.286*s,-4.88,z+.282,.111,.008,.077,"d7bda0")
    for x in (-6.22,-7.795,-9.207):
        box(x,-4.797,2.174,.065,.065,2.472,SILVER,METAL)
    # Return shelving on the downhill side, with folded tarps and paint cans.
    for i in range(4):
        z=1.149+i*.565
        box(-8.082,-1.323,z,2.482,.458,.064,"795635",b=.01)
        for j in range(5):
            x=-9.084+j*.504
            if LIVE and (i+j)%3:
                cartons.shallow_shelf(x,z+.032,i,j,index)
            elif (i+j)%3:
                box(x,-1.315,z+.211,.451,.401,.347,("938573","576e72","ad6e32")[(i+j)%3],INTERIOR,b=.009)
                box(x,-1.519,z+.247,.197,.021,.054,"cec7ac",INTERIOR)
            else:
                tube((x,-1.319,z+.032),(x,-1.319,z+.325),.148,"8c6451",INTERIOR,10)
                tube((x,-1.319,z+.137),(x,-1.319,z+.231),.15,"dfc091",WALL,10)
    uprights=(-9.298,-8.083,-6.875) if LIVE else (-9.307,-8.083,-6.865)
    for x in uprights:
        box(x,-1.532,1.964,.048,.053,2.019,SILVER,METAL)
    # Suspended shop light and the painted metal roll-up catch.
    for sign in (-1,1):
        tube((-5.839,y+sign*.611,3.333),(-5.839,y+sign*.611,3.666),.011,INK,n=6)
    box(-5.839,y,3.338,.218,1.486,.081,"9c866c",METAL,b=.009)
    box(-5.839,y,3.272,.145,1.368,.061,"ffe381",LIGHT,b=.009)
    for x in (-8.051,-9.77):
        box(x,y,garageHeight-.279,.274,2.473,.121,INK,METAL)
        box(x,y,garageHeight-.347,.224,2.32,.031,"fff6ce",LIGHT)
    if not LIVE:rainpipe(GATE+.12,GL+.133,.892,garageHeight-.557)


if __name__=="__main__":
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete()
    mats=create_materials()
    if LIVE:mats.extend([rooms.glass(),cartons.material()])
    for index,(name,paint,accent,slate,eave,peak,garageHeight,number) in enumerate(STYLES):
        if LIVE:
            eave,peak=upper.ROOFS[index]
        begin(mats,index)
        main_wing()
        porch()
        garage()
        parcel(index,LIVE)
        models=finish()
        if LIVE:
            begin(mats,index+50)
            garage_fit()
            rooms.furnish(index)
            upper.furnish(Elevation,index)
            details=finish()
            for m in details:
                m.name='Inside '+m.name
                m.data.name=m.name
            models+=details
        print(name,sum(len(p.vertices)-2 for m in models for p in m.data.polygons),"triangles")
        bpy.ops.export_scene.gltf(
            filepath=str(OUT/(("home_" if LIVE else "house_")+name+".glb")),export_format="GLB",
            export_yup=True,export_animations=False,export_vertex_color="ACTIVE",
            export_all_vertex_colors=False)
        for m in models:bpy.data.objects.remove(m,do_unlink=True)
