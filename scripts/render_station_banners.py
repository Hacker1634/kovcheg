"""Supersampled 3D illustrations for the station home carousel and KOVZONE."""
import argparse
from math import cos, sin, tau
import os
from pathlib import Path
from random import Random
import struct

import moderngl as gl
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from build_custom_models import Mesh, VERTEX as KBOX_VERTEX, box, ellipsoid, lathe, material, norm, plate, tube
from render_shop_pig import DEPTH, FRAG, VERT, projection

SNOW=material("#c8ddf1",0,.89)
FROST=material("#deebfa",0,.74)
INK=material("#142538",.2,.37)
GOLD=material("#e3b15d",.74,.22,.07)
PINE=material("#19645d",0,.74)

def local(dst,source,position,scale=1,yaw=0,tilt=0):
    c,s=cos(tilt),sin(tilt)
    rotated=Mesh()
    def rotate(p): return (p[0]*c-p[1]*s,p[0]*s+p[1]*c,p[2])
    rotated.vertices=[(rotate(p),rotate(n),m) for p,n,m in source.vertices]
    rotated.indices=source.indices
    dst.extend(rotated,position,scale,yaw)

def load_box(path):
    raw=path.read_bytes()
    magic,version,parts,_=struct.unpack_from("<4sHHf",raw)
    assert magic==b"KBOX" and version in (2,3)
    stride=18 if version==2 else 22
    mesh=Mesh()
    offset=12
    for _ in range(parts):
        nv,ni=struct.unpack_from("<II",raw,offset)
        offset+=8
        start=len(mesh.vertices)
        for _ in range(nv):
            data=KBOX_VERTEX.unpack_from(raw,offset)
            offset+=stride
            n=norm(tuple(x/127 for x in data[3:6]))
            mesh.vertex(tuple(x/8192 for x in data[:3]),n,data[6:])
        mesh.indices.extend(start+i[0] for i in struct.iter_unpack("<H",raw[offset:offset+ni*2]))
        offset+=ni*2
    assert offset==len(raw)
    return mesh

def fir(scene,x,z,y,scale,phase=0):
    trunk=material("#59493f",0,.87)
    lathe(scene,(x,y,z),[(0,.08*scale),(.69*scale,.047*scale)],trunk,10)
    for j in range(4):
        base=(.29+j*.225)*scale+y
        w=(.40-.067*j)*scale
        peak=(.45-j*.028)*scale
        lathe(scene,(x,base,z),[(-.052*scale,.15*w),(0,w),(.13*peak,.89*w),
              (.49*peak,.47*w),(peak,.015)],PINE,18)
        lathe(scene,(x,base+.075*scale,z),[(0,.86*w),(.12*peak,.80*w),(.53*peak,.42*w),
              (.88*peak,.13*w),(peak,.015)],FROST,18)

def snow_floor(scene,rnd,width,depth,alpine=False):
    points=[]
    for j in range(54):
        z=(j/53-.5)*depth
        for i in range(86):
            x=(i/85-.5)*width
            h=(.13*sin(x*.53+z*.74)+.08*cos(z*1.28-x*.47)) if alpine else (.07*sin(x*1.74+z)*cos(z*.71))
            if alpine: h+=.20*sin(z*.44)*cos(x*.64)
            tint=max(0,min(4,int(2+2*sin(x*.19+z*.57)+rnd.uniform(-.72,.72))))
            pale=("#b0c9e6","#c0d8ed","#c7dded","#d3e6f4","#d8eaf5")[tint]
            pos=(x,h-.06,z)
            points.append(pos)
            scene.vertex(pos,(0,1,0),material(pale,0,.85))
            if i and j:
                k=len(points)-1
                scene.quad(k-87,k-1,k,k-86)

def wrapped(position=(0,0,0),size=.52):
    gift=Mesh()
    red=material("#bc263d",.36,.24)
    cream=material("#ffdc99",.55,.29)
    x,y,z=position
    box(gift,(x,y,z),(size,size*.83,size),red,bevel=.034)
    box(gift,(x,y,z),(size*.17,size*.86,size*1.02),cream,bevel=.016)
    box(gift,(x,y,z),(size*1.02,size*.86,size*.14),cream,bevel=.016)
    for side in (-1,1):
        tube(gift,[(x+side*.27*size*sin(t*tau/20),y+size*(.45+.13*sin(t*tau/20)**2),
                    z+.14*size*sin(t*tau/20)) for t in range(11)],size*.038,cream,8)
    return gift

def box_pile(scene,root,rnd):
    snow_floor(scene,rnd,30,30)
    for j in range(34):
        fir(scene,rnd.uniform(-11,11),rnd.uniform(-12,-4),-.10,rnd.uniform(.92,3.8))
    for x,z,k in ((-3.8,-1.2,2.2),(3.8,-1.6,2.4),(-4.4,1.8,1.49),(4.5,2.1,1.76)):
        fir(scene,x,z,0,k)
    for j in range(21):
        x,z=rnd.uniform(-8,8),rnd.uniform(-5,5)
        if abs(x)<2.78 and abs(z)<2: continue
        ellipsoid(scene,(x,-.02,z),(.27+rnd.random()*.32,.085+rnd.random()*.10,.27+rnd.random()*.36),SNOW,20,10)
    for x,z,w,h,d in ((0,-.52,2.1,.35,.81),(-1.51,-.08,.67,.16,.74),(1.39,-.08,.72,.16,.72)):
        ellipsoid(scene,(x,-.12,z),(w,h,d),FROST,40,20)
    for x,z in ((-2.67,.82),(2.65,.96)):
        tube(scene,[(x,0,z),(x,.82,z)],.036,INK,10)
        box(scene,(x,.77,z),(.20,.24,.20),material("#ffe9c9",.08,.27,.87),bevel=.021)
        box(scene,(x,.91,z),(.24,.063,.24),INK,bevel=.022)
        box(scene,(x,.63,z),(.24,.031,.24),INK,bevel=.012)
    layouts=[
        ("bronze",(-1.23,.42,.76),.43,-.29,-.08),
        ("gold",(-.04,.40,1.04),.46,.06,-.035),
        ("silver",(1.14,.43,.70),.42,.19,.05),
        ("festive",(-.76,.66,-.28),.49,-.24,.09),
        ("ice",(.40,.66,-.39),.49,.23,-.08),
        ("rainbow",(-.16,1.45,-.49),.46,-.17,.055),
    ]
    for name,p,size,yaw,tilt in layouts:
        mesh=load_box(root/"kovboxes"/f"{name}.bin")
        extent=max(abs(v[0][i]) for v in mesh.vertices for i in (0,1,2))
        local(scene,mesh,p,size/extent,yaw,tilt)

def winter_kovboxes(scene, root, rng):
    snow_floor(scene, rng, 30, 30)
    for i in range(34):
        fir(scene,rng.uniform(-12,12),rng.uniform(-13,-4.5),-.11,rng.uniform(1.3,4.0))
    for x,z,size in ((-3.1,-.28,2.7),(3.1,-.61,2.9),(-2.44,-2.36,2.38),(2.49,-2.5,2.54)):
        fir(scene,x,z,-.08,size)
        for tier in range(3):
            y=(.42+tier*.24)*size
            radius=(.39-tier*.074)*size
            path=[(x+sin(i*tau/48)*radius,y+.047*cos(i*tau/16),z+cos(i*tau/48)*radius) for i in range(49)]
            tube(scene,path,.012,INK,7)
            for i,(px,py,pz) in enumerate(path[::4]):
                color=("#ffb67b","#ff738e","#96efff","#d7ffd2","#cfb1ff")[(i+tier)%5]
                ellipsoid(scene,(px,py,pz),(.034,.044,.034),material(color,.12,.19,.95),12,8)
    for x,z,w,h,d in ((0,.0,2.8,.26,1.31),(-2.7,.76,.54,.11,.41),(2.68,.54,.50,.10,.46)):
        ellipsoid(scene,(x,-.12,z),(w,h,d),FROST,40,20)
    for x,z in ((-2.85,.78),(2.84,.57)):
        box(scene,(x,.23,z),(.11,.46,.11),INK,bevel=.024)
        box(scene,(x,.48,z),(.24,.26,.23),material("#ffe9c9",.08,.27,.87),bevel=.026)
        box(scene,(x,.63,z),(.29,.067,.29),INK,bevel=.022)
    for name,p,size,yaw,tilt in (
        ("ice",(-1.07,.91,.16),.92,-.34,.045),
        ("festive",(1.06,.96,-.14),.96,.29,-.042),
    ):
        model=load_box(root/"kovboxes"/f"{name}.bin")
        extent=max(abs(v[0][i]) for v in model.vertices for i in (0,1,2))
        local(scene,model,p,size/extent,yaw,tilt)


def tree_preview(scene, root):
    import json
    from tempfile import TemporaryDirectory
    directory=json.loads((root/"custom"/"models.json").read_text())
    content=(root/"custom"/"models.bin").read_bytes()
    with TemporaryDirectory() as tmp:
        path=Path(tmp)/"part.bin"
        for code in ("tree", "tree_stand"):
            offset,length=directory[code]
            path.write_bytes(content[offset:offset+length])
            local(scene,load_box(path),(0,0,0))


def conductor_train():
    train=Mesh()
    scarlet=material("#bd2c41",.28,.30)
    dark=material("#232b3c",.39,.31)
    light=material("#ffe19e",.18,.24,.71)
    box(train,(0,.24,0),(1.59,.23,.62),dark,bevel=.045)
    box(train,(-.39,.65,0),(.72,.67,.67),scarlet,bevel=.061)
    box(train,(-.39,.98,0),(.88,.16,.75),dark,bevel=.057)
    box(train,(-.39,1.04,0),(.90,.075,.77),FROST,bevel=.033)
    for side in (-1,1):
        box(train,(-.41,.72,side*.341),(.37,.31,.03),light,bevel=.023)
        for x in (-.55,.02,.56):
            ellipsoid(train,(x,.23,side*.326),(.19,.19,.056),dark,24,16)
            ellipsoid(train,(x,.23,side*.371),(.095,.095,.026),GOLD,16,12)
        tube(train,[(.12,.75,side*.25),(.67,.75,side*.25)],.020,GOLD,8)
    ellipsoid(train,(.31,.53,0),(.56,.29,.29),scarlet,32,20)
    ellipsoid(train,(.82,.54,0),(.069,.129,.129),light,24,12)
    lathe(train,(.55,.69,0),[(0,.085),(.23,.081),(.27,.115),(.32,.107),(.33,.041)],dark,24)
    for j in range(5):
        ellipsoid(train,(.56-j*.13,1.07+j*.105,-.02-j*.07),(.09+j*.027,.060+j*.017,.080+j*.027),
                  material(("#a1c5dd","#90acc9","#7794b7","#6687ae","#53739a")[j],0,.87),18,10)
    return train

def frost_guard():
    mesh=Mesh()
    for y,r in ((.24,.28),(.60,.24),(.89,.188)):
        ellipsoid(mesh,(0,y,0),(r,r*.94,r),FROST,24,16)
    blue=material("#286aaf",.16,.41)
    lathe(mesh,(0,.965,0),[(0,.229),(.045,.22),(.051,.155),(.17,.14),(.196,.14),(.196,0)],INK,24)
    lathe(mesh,(0,.726,0),[(0,.185),(.074,.21),(.13,.185)],blue,20)
    for x in (-.064,.061):
        ellipsoid(mesh,(x,.903,.181),(.021,.024,.016),INK,12,8)
    tube(mesh,[(0,.853,.177),(.038,.84,.285)],[.035,.006],material("#f48a39",0,.54),12)
    for sign in (-1,1):
        tube(mesh,[(sign*.19,.616,0),(sign*.32,.733,.025),(sign*.43,.78,.13)],.024,
             material("#88614a",0,.83),8)
    ellipsoid(mesh,(.445,.824,.161),(.089,.089,.089),FROST,16,12)
    return mesh

def winter_games(scene,rnd):
    snow_floor(scene,rnd,27,22)
    for x,z,k in [(-4,-2,2.4),(-2.0,-3.3,1.56),(.38,-3.7,1.9),(3.2,-2.8,2.0),(4.4,-1.8,2.8)]:
        fir(scene,x,z,-.05,k)
    local(scene,conductor_train(),(-1.58,.04,-.79),1.03,-.36)
    for dz in (-.93,-.62):
        tube(scene,[(-2.94,.04,dz-.38),(-.42,.04,dz+.40)],.035,INK,9)
    for j in range(10):
        box(scene,(-2.82+j*.242,.025,-.88+j*.072),(.09,.07,.63),
            material("#684638",.06,.82),bevel=.018)
    # The courier's sled carries a gold-ribbon parcel.
    sled=Mesh()
    red=material("#9b3558",.45,.31)
    box(sled,(0,.23,0),(1.23,.10,.53),red,bevel=.033)
    for z in (-.22,.22):
        tube(sled,[(-.63,.085,z),(.42,.085,z),(.61,.15,z),(.69,.31,z),(.62,.42,z)],.045,GOLD,12)
        for x in (-.39,.35):
            tube(sled,[(x,.091,z),(x,.23,z)],.033,red,9)
    sled.extend(wrapped((.05,.44,0),.55))
    local(scene,sled,(-1.15,.01,1.14),1.05,.22,-.02)
    # Snowball duel and Thin Ice have distinct props in the same scene.
    local(scene,frost_guard(),(1.09,.01,-.65),1.04,-.18,.02)
    local(scene,frost_guard(),(2.15,.03,-.71),.61,.13,-.033)
    for j in range(6):
        x=.30+j*.28
        ellipsoid(scene,(x,.65+.63*sin(j/6*2.35),-.45+j*.029),(.037,.037,.037),FROST,10,8)
    deep=material("#2675a6",.33,.25,.13)
    for j,(x,z) in enumerate(((.86,1.25),(1.58,1.40),(2.21,1.45),(2.61,.91),(1.40,.75))):
        box(scene,(x,.07,z),(.61,.19,.55),deep,bevel=.067)
        box(scene,(x,.161,z),(.579,.053,.52),material("#7dd5ed",.38,.26,.18),bevel=.022)
        tube(scene,[(x-.24,.19,z+.15),(x-.08,.19,z+.015),(x+.07,.19,z+.04),(x+.22,.19,z-.18)],
             .007,material("#d7fafa",0,.26,.10),5)
        if j==3: fir(scene,3.58,1.69,.06,.80)
    for i in range(12):
        ellipsoid(scene,(rnd.uniform(-3.4,3.5),-.048,rnd.uniform(-2.7,2.1)),
                  (.23,.094,.28),SNOW,16,9)

def play_disk(mesh,x,y,z,r,colors):
    for i,tint in enumerate(colors):
        a,b=i*tau/len(colors),(i+1)*tau/len(colors)
        center=mesh.vertex((x,y,z),(0,1,0),material(tint,.21,.34,.08))
        strip=[mesh.vertex((x+r*cos(a+(b-a)*t/10),y,z+r*sin(a+(b-a)*t/10)),(0,1,0),
                            material(tint,.21,.34,.08)) for t in range(11)]
        for j in range(10): mesh.indices.extend((center,strip[j+1],strip[j]))
    lathe(mesh,(x,y,z),[(-.06,r),(-.027,r*1.05),(.022,r*1.05),(.033,r*.985),(.015,r*.967)],GOLD,64)
    ellipsoid(mesh,(x,y+.025,z),(.08,.06,.08),GOLD,22,12)

def casino(scene,rnd):
    plum=material("#35223e",.31,.33)
    pad=material("#174742",.12,.67)
    emerald=material("#2b836f",.37,.31,.09)
    blue=material("#335baf",.38,.25,.14)
    ruby=material("#b94c71",.33,.35,.08)
    slate=material("#55657d",.57,.28)
    box(scene,(0,-.31,0),(9,.42,5.9),material("#21162e",.15,.39),bevel=.18)
    box(scene,(0,-.07,0),(7.7,.26,4.2),plum,bevel=.14)
    box(scene,(0,.07,0),(7.35,.052,3.90),GOLD,bevel=.023)
    box(scene,(0,.10,0),(7.22,.070,3.82),pad,bevel=.031)
    # Reels and gold-trimmed casing.
    box(scene,(-.98,.93,-.47),(1.64,1.60,.67),plum,bevel=.126)
    box(scene,(-.98,1.01,-.117),(1.48,1.06,.059),GOLD,bevel=.057)
    box(scene,(-.98,1.02,-.078),(1.35,.88,.043),INK,bevel=.035)
    for i,base in enumerate((ruby,emerald,blue)):
        x=-1.42+i*.44
        box(scene,(x,1.02,-.039),(.38,.60,.085),base,bevel=.037)
        for j in range(2):
            a=.11 if j==0 else .058
            obj=Mesh()
            plate(obj,[(a*cos(k*tau/8),a*sin(k*tau/8)) for k in range(8)],(0,0,0),.025,GOLD)
            local(scene,obj,(x,1.04,-.0002),1,-.1,j*.14)
    for i in range(4):
        ellipsoid(scene,(-1.43+i*.28,.40,-.091),(.079,.045,.059),GOLD,16,10)
    tube(scene,[(-.09,.64,-.36),(.04,.87,-.29),(.13,1.17,-.28)],.038,GOLD,10)
    ellipsoid(scene,(.13,1.18,-.279),(.088,.09,.08),ruby,20,12)
    # Roulette, dice, safe, and the blue rocket.
    play_disk(scene,-1.98,.33,1.03,.82,("#265645","#a9465a","#262637","#b74b58")*7)
    ellipsoid(scene,(-1.46,.37,1.20),(.053,.053,.053),material("#f8ecd1",.10,.23),20,12)
    for x,y,z,rot in ((-.12,.36,1.30,.3),(.43,.34,1.06,-.28)):
        die=Mesh()
        box(die,(0,0,0),(.42,.42,.42),ruby,bevel=.053)
        for xx,zz in ((-.108,-.106),(0,0),(.105,.106)):
            ellipsoid(die,(xx,.213,zz),(.041,.009,.041),FROST,14,9)
        for xx,yy in ((-.10,.10),(.10,-.10)):
            ellipsoid(die,(xx,yy,.213),(.034,.034,.010),FROST,14,9)
        local(scene,die,(x,y,z),1,rot,.064)
    box(scene,(1.98,.68,.78),(1.39,1.04,.94),slate,bevel=.10)
    box(scene,(1.98,.68,1.26),(1.15,.85,.063),INK,bevel=.057)
    box(scene,(1.98,.68,1.296),(1.06,.76,.048),slate,bevel=.040)
    ring=[(1.91+.18*cos(t*tau/48),.70+.18*sin(t*tau/48),1.33) for t in range(49)]
    tube(scene,ring,.024,GOLD,10)
    for i in range(3):
        a=i*tau/3
        tube(scene,[(1.91,.70,1.33),(1.91+.153*cos(a),.70+.153*sin(a),1.33)],.019,GOLD,8)
    rocket=Mesh()
    lathe(rocket,(0,0,0),[(-.09,.18),(0,.22),(.49,.25),(.83,.19),(1.07,.091),(1.20,.005)],blue,44)
    ellipsoid(rocket,(0,.54,.24),(.107,.115,.029),material("#8feaff",.28,.25,.36),24,16)
    for i in range(3):
        fin=Mesh()
        plate(fin,[(-.08,-.14),(.22,-.18),(.083,.30)],(.13,.04,0),.06,GOLD)
        rocket.extend(fin,yaw=i*tau/3)
    lathe(rocket,(0,-.13,0),[(-.20,.025),(-.15,.053),(-.05,.093),(0,.126)],
          material("#ffa260",.14,.28,.84),24)
    local(scene,rocket,(1.39,.79,-.67),1.06,.16,-.32)
    for j in range(17):
        x,z=rnd.uniform(-3,3),rnd.uniform(-1.5,1.72)
        if j%3 or abs(x)>2.3:
            lathe(scene,(x,.16,z),[(0,.079),(.039,.079),(.039,0)],GOLD,18)

def chalet(scene,x,z,width,depth,h,tint,flat=False):
    wall=material(tint,.04,.79)
    roof=material("#445875",.12,.66)
    glow=material("#f1c47b",.04,.44,.28)
    box(scene,(x,h/2,z),(width,h,depth),wall,bevel=.025)
    if flat:
        box(scene,(x,h,z),(width+.09,.15,depth+.08),roof,bevel=.038)
        box(scene,(x,h+.10,z),(width+.115,.10,depth+.10),FROST,bevel=.029)
    else:
        for sign in (-1,1):
            part=Mesh()
            box(part,(0,0,0),(width*.61,.13,depth+.16),roof,bevel=.014)
            box(part,(0,.095,0),(width*.62,.08,depth+.18),FROST,bevel=.036)
            local(scene,part,(x+sign*width*.26,h+.19,z),1,0,-sign*.53)
    for j in range(max(1,round(h/.60))):
        for i in (-1,0,1):
            if i==0 and j==0: continue
            box(scene,(x+i*width*.28,.47+j*.62,z+depth*.503),(.16,.18,.025),glow,bevel=.016)
        for side in (-1,1):
            box(scene,(x+side*width*.506,.44+j*.62,z+.11),(.025,.16,.24),glow,bevel=.018)
    box(scene,(x,.23,z+depth*.506),(.21,.46,.03),roof,bevel=.018)

def kovzone(scene,rnd):
    snow_floor(scene,rnd,46,57,True)
    # A road and a small cluster of winterized buildings.
    road=material("#758ba6",.02,.92)
    for z in range(-9,9):
        x=.39*z
        part=Mesh()
        box(part,(0,0,0),(1.82,.074,1.15),road,bevel=.018)
        local(scene,part,(x,.075,z),1,.36)
        if z%2==0:
            box(scene,(x,.12,z),(.072,.01,.32),FROST,bevel=.003)
    for x,z,w,d,h,t,flat in [
        (-2.32,1.50,2.17,1.23,1.30,"#8e5662",False),(2.20,-.61,1.62,1.40,1.83,"#607ea0",True),
        (-3.50,-2.05,1.86,1.41,1.69,"#838da9",True),(2.95,2.33,1.70,1.33,1.18,"#659693",False),
        (-.29,-4.06,1.39,1.26,1.09,"#9f806e",False),(4.58,-2.92,1.56,1.23,1.69,"#586b84",True),
        (-4.65,.58,1.23,.93,.84,"#998173",False)]:
        chalet(scene,x,z,w,d,h,t,flat)
    for j in range(38):
        x=rnd.uniform(-10,10)
        z=rnd.uniform(-8,6)
        if abs(x)<5.4 and z>-4.4 and z<4:continue
        fir(scene,x,z,-.06,rnd.uniform(.72,2.48))
    for x,z in ((-5.0,3.3),(4.25,4.4),(-3.2,3.55),(5.5,.4)):
        fir(scene,x,z,0,2.05)
    for x,y,z,u,v in ((-7,.1,-11,6,5),(5,.1,-13,7,5),(.1,.0,-16,7,8)):
        ellipsoid(scene,(x,y,z),(u,v,4.7),SNOW,42,26)
    # Cold stone outcrops and flakes.
    for j in range(14):
        x,z=rnd.uniform(-10,10),rnd.uniform(3.2,6)
        ellipsoid(scene,(x,0,z),(.28,.11+rnd.random()*.11,.27),FROST,18,10)

VERTEX=VERT.replace("in vec2 props;","in vec2 props; in vec3 lum;").replace("out vec2 surface;","out vec2 surface; out vec3 glow;").replace("surface=props;","surface=props;glow=lum;")
FRAGMENT=FRAG.replace("in vec2 surface;","in vec2 surface; in vec3 glow;").replace("vec3 rgb=pow","float metal=surface.y;\n vec3 rgb=pow").replace("albedo*light+vec3(sheen+fresnel)","albedo*light+glow*glow*.58+vec3(sheen*(1.+metal*.8)+fresnel)")
FRAGMENT=FRAGMENT.replace("out vec4 ink;","out vec4 ink; uniform float night;")
FRAGMENT=FRAGMENT.replace(" ink=vec4(clamp(rgb,0.,1.),1.);", """
 float camp = exp(-.125*(pos.x*pos.x + (pos.z-.20)*(pos.z-.20)));
 vec3 moonlight=vec3(.22,.31,.52);
 vec3 clearing=vec3(.63,.73,.96);
 vec3 dusk=rgb*mix(moonlight,clearing,camp)+pow(glow,vec3(1.7))*.32;
 rgb=mix(rgb,dusk,night);
 ink=vec4(clamp(rgb,0.,1.),1.);
""")
VIEWS={
    "winter-kovboxes":((.035,.23,1),(0,1.04,0),3.7,(165,203,235),(95,135,182)),
    "tree-preview":((-.36,.19,1),(0,0,0),2.68,(0,0,0),(0,0,0)),
    "kovboxes":((.12,.25,1), (0,.91,0), 3.59, (27,39,73), (10,15,37)),
    "games":((.14,.51,1),(0,.37,0),3.97,(36,69,106),(15,36,70)),
    "casino":((.13,.53,1),(0,.61,0),3.45,(72,34,72),(23,11,45)),
    "kovzone":((.18,.58,1),(0,.49,0),6.9,(130,176,213),(51,80,123)),
}

def camera(eye,center,halfwidth,aspect):
    eye=np.array(norm(eye))
    right=np.array(norm(np.cross((0,1,0),eye)))
    up=np.cross(eye,right)
    m=np.frombuffer(projection(right,up,eye,halfwidth,halfwidth/aspect,42),dtype="f4").reshape(4,4).T.copy()
    m[:3,3]=-m[:3,:3]@center
    return eye,m.T.tobytes()

def render(mesh,target,kind,width,height):
    rng=Random(170+len(kind))
    direction,center,extent,sky,horizon=VIEWS[kind]
    eye,view=camera(direction,center,extent,width/height)
    key,view_light=camera((-.61,.74,.43),(0,0,0),18,1)
    opts={"backend":"egl"}
    if lib:=os.environ.get("KOVBOX_LIBEGL"): opts["libegl"]=lib
    ctx=gl.create_standalone_context(**opts)
    ctx.enable(gl.DEPTH_TEST)
    data=np.array([(*p,*n,*(v/255 for v in m[:3]),m[6]/255,m[7]/255,*(v/255 for v in m[3:6])) for p,n,m in mesh.vertices],dtype="f4")
    vbo,ibo=ctx.buffer(data.tobytes()),ctx.buffer(np.array(mesh.indices,dtype="u4").tobytes())
    p=ctx.program(vertex_shader=VERTEX,fragment_shader=FRAGMENT)
    d=ctx.program(vertex_shader=DEPTH,fragment_shader="#version 330\nvoid main(){}")
    vao=ctx.vertex_array(p,[(vbo,"3f 3f 3f 2f 3f","p","n","tint","props","lum")],ibo)
    shadow=ctx.depth_texture((1792,1792));shadow.compare_func=""
    shadow.repeat_x=shadow.repeat_y=False
    frame=ctx.framebuffer(depth_attachment=shadow)
    frame.use();frame.clear(depth=1)
    caster=ctx.vertex_array(d,[(vbo,"3f 44x","p")],ibo)
    d["view"].write(view_light);caster.render()
    size=(width*2,height*2)
    frame=ctx.simple_framebuffer(size,components=4)
    frame.use();frame.clear(0,0,0,0,depth=1)
    p["view"].write(view);p["sun"].write(view_light)
    p["eye"].value=tuple(eye);p["key"].value=tuple(key)
    p["night"].value=float(kind=="kovboxes")
    shadow.use(0);p["shadows"].value=0
    vao.render()
    result=Image.frombytes("RGBA",size,frame.read(components=4,alignment=1)).transpose(getattr(Image,"Transpose",Image).FLIP_TOP_BOTTOM)
    result=result.resize((width,height),getattr(Image,"Resampling",Image).LANCZOS)
    if kind=="tree-preview":
        result.save(target,"WEBP",quality=92,method=6)
        ctx.release()
        return
    ys,xs=np.ogrid[:height,:width]
    glow=np.exp(-(((xs-width*.52)/(width*.56))**2+((ys-height*.39)/(height*.48))**2))
    t=np.clip(glow*.81+(1-ys/height)*.09,0,1)
    sky_array=np.zeros((height,width,3),dtype=np.uint8)
    for i in range(3): sky_array[:,:,i]=horizon[i]+(sky[i]-horizon[i])*t
    backdrop=Image.fromarray(sky_array,"RGB").convert("RGBA")
    backdrop.alpha_composite(result)
    if kind!="casino":
        flakes=Image.new("RGBA",(width,height))
        pen=ImageDraw.Draw(flakes)
        for i in range(98):
            x,y=rng.uniform(0,width),rng.uniform(0,height)
            r=rng.uniform(.36,2.1) if i<89 else rng.uniform(2.2,3.7)
            pen.ellipse((x-r,y-r,x+r,y+r),fill=(227,244,255,rng.randint(35,145)))
        backdrop.alpha_composite(flakes.filter(ImageFilter.GaussianBlur(.37)))
    dark=np.asarray(backdrop.convert("RGB"),dtype=np.float32)
    falloff=.29 if kind=="casino" else .19
    vignette=1-falloff*np.clip(((xs-width*.5)/(width*.57))**2+((ys-height*.44)/(height*.61))**2,0,1)
    final=Image.fromarray(np.uint8(dark*vignette[:,:,None]),"RGB")
    final.save(target,"WEBP",quality=93,method=6)
    ctx.release()
    print(kind,target,len(mesh.vertices),flush=True)

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("release",type=Path)
    parser.add_argument("--scene",choices=VIEWS,action="append")
    args=parser.parse_args()
    root=args.release/"media"
    for name in args.scene or VIEWS:
        rng=Random(7629+len(name))
        mesh=Mesh()
        if name=="kovboxes": box_pile(mesh,root,rng)
        elif name=="winter-kovboxes": winter_kovboxes(mesh,root,rng)
        elif name=="tree-preview": tree_preview(mesh,root)
        elif name=="games": winter_games(mesh,rng)
        elif name=="casino": casino(mesh,rng)
        else: kovzone(mesh,rng)
        if name=="tree-preview":
            render(mesh,root/"custom"/"tree-preview.webp",name,640,640)
            continue
        wide=name=="kovzone"
        render(mesh,root/("arcade" if wide else "home")/f"{name}.webp",
               name,1440,720 if wide else 810)

if __name__=="__main__":
    main()
