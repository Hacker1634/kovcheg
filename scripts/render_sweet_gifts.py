"""Generate detailed printed cartons and studio renders for the sweet-gift shelf."""
from math import cos, exp, sin, pi, tau
from random import Random

from PIL import Image, ImageDraw, ImageFilter
import numpy as np

from build_custom_models import Mesh, add, box, color, ellipsoid, material, mul, norm
from build_wardrobe import FACES
from render_winter_wheel import LANCZOS

GIFTS = {
    # Bounds, corner bevel, top taper, grip span and rise, colorway
    "classic": ((1.04,1.15,.66), .055,.25, (.245,.268,.031,.061),
                ("#12366d","#336cb0","#e7f6ff","#eed192")),
    "chocolate": ((1.38,.84,.83), .080,.037, (.282,.182,.042,.058),
                   ("#3f1b23","#7e3c47","#fff0d4","#edbb70")),
    "snacks": ((1.06,1.18,.74), .070,.105, (.210,.205,.029,.074),
                ("#12433b","#368772","#fff0ba","#eaba60")),
    "large": ((1.27,1.31,.91), .085,.17, (.312,.281,.038,.084),
               ("#6e1730","#c23c4f","#fff0cf","#eec579")),
}
N = 768


def mix_color(a,b,amount):
    first = color(a) if isinstance(a, str) else a
    second = color(b) if isinstance(b, str) else b
    return tuple(round(x+(y-x)*amount) for x,y in zip(first,second))


def marshmallow(mesh, center, size, palette, angle):
    pale, pink = palette
    start = len(mesh.vertices)
    sides, rows = 54, 29
    for j in range(rows+1):
        a = pi*j/rows
        y = cos(a)
        radius = sin(a)**.46
        for i in range(sides):
            b = tau*i/sides
            d = radius * (1+.045*cos(5*b-2*a)+.019*sin(11*b+3*a))
            u,w = d*cos(b), d*sin(b)
            rot = (u*cos(angle)-y*sin(angle),u*sin(angle)+y*cos(angle),w)
            pos = add(center,(rot[0]*size,rot[1]*size*.9,rot[2]*size))
            normal = norm((rot[0],rot[1]*1.17,rot[2]))
            mix = .5+.5*cos(3*b+4.4*a+.22*sin(7*b))
            color = mix_color(pale,pink,mix*.9)
            mesh.vertex(pos,normal,(*color,0,0,0,170,7,128-1))
    for j in range(rows):
        for i in range(sides):
            a=start+j*sides+i
            b=start+j*sides+(i+1)%sides
            mesh.quad(a,b,b+sides,a+sides)


def chocolate(mesh, center, scale, angle):
    slab=Mesh()
    cacao=material("#5a2a23",.04,.42)
    box(slab,(0,-.015,0),(.62,.096,.43),cacao,bevel=.032)
    for i in range(3):
        for j in range(2):
            x,z=(i-1)*.178,(j-.5)*.177
            box(slab,(x,.043,z),(.165,.042,.167),material("#925645",.07,.36),bevel=.028)
            box(slab,(x,.062,z),(.105,.014,.101),material("#ab7159",.08,.41),bevel=.007)
    for x,z,w in ((-.23,.207,.04),(.10,.211,.024),(.258,.181,.045)):
        ellipsoid(slab,(x,-.008,z),(w,.026,.024),material("#ac7351",.03,.54),sides=20,rows=12)
    mesh.extend(slab,offset=center,scale=scale,yaw=angle)


def peanut(mesh, center, scale, angle):
    nut = Mesh()
    rows, sides = 26, 36
    for j in range(rows+1):
        a = pi*j/rows
        x = cos(a)
        shape = sin(a) * (1-.32*exp(-7*x*x))
        for i in range(sides):
            b = tau*i/sides
            groove = .93+.05*cos(6*b+2*a)+.025*sin(13*b-5*a)
            pos = (x*.17,shape*sin(b)*.077*groove,shape*cos(b)*.096*groove)
            normal = norm((x*.55, sin(b)*shape, cos(b)*shape))
            light = .55+.24*cos(a*5+b*7)+.09*sin(22*a-13*b)
            skin = mix_color("#ad6940","#eec28a",light)
            nut.vertex(pos,normal,(*skin,0,0,0,155,5,125))
    for j in range(rows):
        for i in range(sides):
            a=j*sides+i
            b=j*sides+(i+1)%sides
            nut.quad(b,a,a+sides,b+sides)
    mesh.extend(nut,offset=center,scale=scale,yaw=angle)


def dragee(mesh, center, tone, size, angle):
    ellipsoid(mesh,center,(size*.85,size*.55,size),material(tone,.06,.36),
              sides=34,rows=18,yaw=angle)


def front_still_life(code):
    mesh=Mesh()
    if code=="classic":
        marshmallow(mesh,(-.29,.155,.14),.195,("#fff1da","#ea668f"),-.36)
        marshmallow(mesh,(.20,.05,.22),.15,("#fff4d2","#ed8bb5"),.77)
        dragee(mesh,(.46,-.07,.21),"#d67cda",.114,.35)
        dragee(mesh,(.14,-.12,.47),"#f9ba56",.105,.67)
        dragee(mesh,(-.39,-.08,.42),"#e75867",.09,1.08)
        marshmallow(mesh,(.15,.22,-.20),.22,("#fff4ed","#fa946e"),.6)
        dragee(mesh,(-.53,-.06,.02),"#73c879",.10,.5)
    if code=="chocolate":
        chocolate(mesh,(-.17,.064,.06),1.22,-.32)
        chocolate(mesh,(.13,.185,-.23),1.02,.37)
        for x,y,z,tint in ((.42,.02,.37,"#cc4550"),(.28,.03,.44,"#e1ae47"),(.55,.02,.12,"#4a9d8d")):
            dragee(mesh,(x,y,z),tint,.105,.27)
        peanut(mesh,(-.38,-.045,.39),.72,-.8)
        peanut(mesh,(-.49,-.02,.31),.65,.4)
    if code=="snacks":
        for x,y,z,s,a in ((-.29,.06,.13,1.8,.33),(.11,.145,-.12,1.65,-.48),
                          (.32,-.01,.22,1.38,.66),(-.26,-.04,.46,.88,-.53),
                          (.22,.06,.46,.80,-1.7),(-.43,-.04,-.10,.82,.6),
                          (.48,-.01,-.06,1.12,-.75),(.04,.03,.05,1.15,.96)):
            peanut(mesh,(x,y,z),s,a)
        for i in range(19):
            rng=Random(902+i)
            x=rng.uniform(-.57,.57); z=rng.uniform(-.25,.49)
            c=rng.choice(("#ffe2ac","#ead1a2","#be9356"))
            dragee(mesh,(x,-.04+rng.random()*.04,z),c,.008+rng.random()*.025,x)
    return mesh


def large_gift_print():
    """A stamped snowflake seal on a gold ribbon, with no loose illustrations."""
    size=640
    y,x=np.ogrid[:size,:size]
    xx=(x+.5-size/2)/size
    yy=(y+.5-size/2)/size
    angle=np.arctan2(yy,xx)
    dist=np.hypot(xx,yy)
    petals=.338+.009*np.cos(12*angle)
    shade=.48+.30*np.cos(angle+2.35)+.14*np.sin(yy*20)+.056*np.cos(angle*12+.8)
    shade=np.clip(shade,0,1)
    image=np.zeros((size,size,4),dtype=np.uint8)
    for channel,(lo,hi) in enumerate(zip((111,52,21),(255,237,180))):
        image[:,:,channel]=lo+(hi-lo)*shade
    image[:,:,3]=255*np.clip((petals-dist)*size+.5,0,1)
    art=Image.fromarray(image,"RGBA")
    draw=ImageDraw.Draw(art)
    cx=cy=size/2
    for radius,fill,width in ((207,(246,192,113,255),3),(196,(100,35,26,255),5),
                              (188,(253,208,129,255),3)):
        draw.ellipse((cx-radius,cy-radius,cx+radius,cy+radius),outline=fill,width=width)
    draw.ellipse((134,134,506,506),fill=(83,31,42,255))
    surface=np.asarray(art).copy()
    center=dist<.289
    velvet=np.exp(-((xx+.10)**2+(yy+.09)**2)*14)
    flecks=np.sin(xx*541+yy*363)*np.cos(yy*769-xx*128)*1.5
    fade=np.clip((.29-dist)*size*.3,0,1)
    for channel,(lo,hi) in enumerate(zip((82,24,43),(143,55,67))):
        target=lo+(hi-lo)*velvet+flecks
        surface[:,:,channel]=np.where(center,surface[:,:,channel]*(1-fade)+target*fade,surface[:,:,channel])
    art=Image.fromarray(surface,"RGBA")
    draw=ImageDraw.Draw(art)
    draw.ellipse((152,152,488,488),outline=(189,115,75,255),width=2)

    def point(a,r):
        return (cx+r*cos(a),cy+r*sin(a))

    def stroke(points,width):
        draw.line([(a+2,b+4) for a,b in points],fill=(51,16,30,255),width=width+2,joint="curve")
        draw.line(points,fill=(207,145,73,255),width=width,joint="curve")
        draw.line([(a-1,b-1) for a,b in points],fill=(255,231,173,255),width=max(1,width//3),joint="curve")

    for i in range(6):
        a=tau*i/6-pi/2
        stroke([point(a,12),point(a,135)],9)
        for radius,length,width in ((79,35,6),(108,28,5)):
            bx,by=point(a,radius)
            for sign in (-1,1):
                tilt=a+sign*.99
                stroke([(bx,by),(bx+length*cos(tilt),by+length*sin(tilt))],width)
        end=point(a,145)
        draw.polygon([(end[0]+7*cos(a+j*pi/2),end[1]+7*sin(a+j*pi/2)) for j in range(4)],
                     fill=(255,220,157,255))
        star=point(a+pi/6,144)
        sx,sy=star
        draw.ellipse((sx-2.6,sy-2.6,sx+2.6,sy+2.6),fill=(248,195,120,255))
    gem=[point(-pi/2+tau*i/6,19) for i in range(6)]
    draw.polygon(gem,fill=(244,192,112,255))
    draw.polygon([point(-pi/2+tau*i/6,11) for i in range(6)],fill=(255,234,184,255))
    return art


def render_prints(studio, folder, codes=GIFTS):
    photos = {}
    for code in codes:
        if code=="large":
            photos[code]=large_gift_print()
            continue
        path=folder/f"print-{code}.webp"
        studio.render(front_still_life(code),path,1600,(-.12,.43,0,1.50))
        art=Image.open(path).convert("RGBA")
        art=art.crop(art.getchannel("A").getbbox())
        art.thumbnail((684,533),LANCZOS)
        photos[code]=art.copy()
    return photos


def artwork(code,face,tones,front):
    base,middle,ink,foil=tones
    y,x=np.ogrid[:N,:N]
    halo=np.exp(-(((x-N*.45)/(N*.73))**2+((y-N*.36)/(N*.69))**2))
    rag=np.sin(x*2.35)*np.sin(y*2.44)*.51 + np.sin(x*.67+y*1.72)*.36
    grain=np.random.default_rng(len(face)*41+len(code)).normal(0,.64,(N,N))
    bevel = np.minimum(np.minimum(x,N-1-x),np.minimum(y,N-1-y))/32
    edge = 1 - .16*np.exp(-bevel)
    pixels=np.empty((N,N,3),dtype=np.uint8)
    for channel,(low,high) in enumerate(zip(color(base),color(middle))):
        pixels[:,:,channel]=np.clip((low+(high-low)*halo)*edge+rag+grain,0,255)
    image=Image.fromarray(pixels,"RGB")
    draw=ImageDraw.Draw(image)
    edge_light=mix_color(foil,middle,.48)
    trim=mix_color(foil,base,.54)
    score=mix_color(base,middle,.22)

    if face in ("top","bottom"):
        fold = ((38, 40),(729,40),(736,729),(39,736))
        draw.line((*fold, fold[0]),fill=edge_light,width=5,joint="curve")
        inner = ((57,65),(707,65),(707,708),(62,708))
        draw.line((*inner,inner[0]),fill=score,width=8,joint="curve")
        draw.line((55,381,715,381),fill=score,width=5)
        draw.line((55,386,715,386),fill=mix_color(base,ink,.2),width=2)
        for corner in ((55,65,191,155),(577,615,706,705)):
            x1,y1,x2,y2=corner
            draw.line(((x1,y1),(x2,y2)),fill=score,width=3)
    else:
        draw.rounded_rectangle((24,29,744,739),radius=29,outline=trim,width=8)
        draw.rounded_rectangle((39,44,729,724),radius=25,outline=edge_light,width=2)
        if face!="front":
            draw.line((44,649,724,649),fill=score,width=6)
            draw.line((56,654,712,654),fill=mix_color(base,ink,.22),width=2)
            draw.line((53,98,714,98),fill=trim,width=2)
    if code=="large":
        if face in ("left","right"):
            draw.line((0,370,N,370),fill=trim,width=24)
            draw.line((0,368,N,368),fill=edge_light,width=9)
        else:
            for i in range(344,424):
                brightness=sin(pi*(i-344)/80) ** 2
                draw.line((i,0,i,N),fill=mix_color(trim,foil,.61+.39*brightness))
            for u in (349,417):
                draw.line((u,0,u,N),fill=edge_light,width=2)
    if face=="front":
        for rx,ry,shade in (() if code=="large" else ((272,202,trim),(253,185,edge_light))):
            draw.arc((384-rx,382-ry,384+rx,382+ry),14,346,fill=shade,width=2)
        alpha=front.getchannel("A")
        shadow=Image.new("RGBA",front.size,mix_color(base,"#20162e",.73))
        shadow.putalpha(alpha.filter(ImageFilter.GaussianBlur(12)).point(lambda a: round(a*.36)))
        left=(N-front.width)//2
        top=(N-front.height)//2 + 20
        image.paste(shadow,(left,top+15),shadow)
        image.paste(front,(left,top),front)
    return image


def coated_shell(mesh, code, dims, radius, taper, tones, front):
    half=tuple(size/2 for size in dims)
    for name,n,u,v in FACES:
        cols,rows={
            "front":(216,218), "back":(108,124), "top":(87,67), "bottom":(85,65),
        }.get(name,(77,132))
        image=artwork(code,name,tones,front).resize((cols+1,rows+1),LANCZOS)
        ink=np.asarray(image)
        offset=len(mesh.vertices)
        for j in range(rows+1):
            sy=j/rows*2-1
            for i in range(cols+1):
                sx=i/cols*2-1
                pos=tuple(half[k]*(n[k]+sx*u[k]+sy*v[k]) for k in range(3))
                core=tuple(max(-half[k]+radius,min(half[k]-radius,pos[k])) for k in range(3))
                normal=norm(tuple(pos[k]-core[k] for k in range(3)))
                x,y,z=add(core,mul(normal,radius))
                roof=max(0,(y/half[1]-.64)/.36)
                roof=roof*roof*(3-2*roof)
                x *= 1-taper*.44*roof
                z *= 1-taper*roof
                curved_normal=norm((normal[0],normal[1]+roof*taper*abs(normal[2])*.40,normal[2]))
                rgb=tuple(int(c) for c in ink[rows-j,i])
                rough=99 if code in ("classic","snacks") else 82
                metal=23 if code in ("classic","snacks") else 58
                ao=118+round(9*min(1,(y+half[1])*2.4))
                mesh.vertex((x,y,z),curved_normal,(*rgb,0,0,0,rough,metal,ao))
        for j in range(rows):
            for i in range(cols):
                a=offset+j*(cols+1)+i
                mesh.quad(a,a+1,a+cols+2,a+cols+1)


def grip(mesh,height,profile,tones,code):
    span,rise,width,depth=profile
    _,middle,ink,foil=tones
    offset=len(mesh.vertices)
    sides=24
    rows=92
    zshift=.012
    for j in range(rows+1):
        a=pi*j/rows
        x=-span*cos(a)
        y=height+rise*sin(a)
        tangent=norm((span*sin(a),rise*cos(a),0))
        side=(-tangent[1],tangent[0],0)
        for i in range(sides):
            b=tau*i/sides
            c,s=cos(b),sin(b)
            belt=(.91+.09*sin(a))*(1+.012*cos(j*1.7))
            p=(x+side[0]*c*width*belt,y+side[1]*c*width*belt,zshift+s*depth)
            n=norm((side[0]*c/width,side[1]*c/width,s/depth))
            surface = foil if code in ("large","chocolate") else (ink if code=="classic" else "#8cd7bf")
            saturation = .91+.08*sin(j*.91+i*.49)
            rgb=mix_color(surface,middle,1-saturation)
            mesh.vertex(p,n,(*rgb,0,0,0,84,89,127))
    for j in range(rows):
        for i in range(sides):
            a=offset+j*sides
            b=a+sides
            k=(i+1)%sides
            mesh.quad(a+i,a+k,b+k,b+i)

    for sign in (-1,1):
        ellipsoid(mesh,(sign*span,height-.008,zshift),(.065,.033,.096),
                  material(foil,.56,.30),sides=25,rows=18)
        ellipsoid(mesh,(sign*span,height+.009,.069),(.024,.024,.021),
                  material(ink,.52,.25),sides=20,rows=14)


def seals(mesh,dims,tones,code):
    w,h,d=dims
    _,middle,ink,foil=tones
    z=d/2
    # Raised foil clasps stand off the print at the lower front.
    for sign in (-1,1):
        center=(sign*w*.39,-h*.35,z+.005)
        ellipsoid(mesh,center,(.016,.016,.010),material(foil,.59,.22),sides=22,rows=15)
    if code=="chocolate":
        box(mesh,(0,-h*.45,z+.007),(.36,.036,.035),material(foil,.46,.24),bevel=.012)
    elif code=="large":
        for sign in (-1,1):
            ellipsoid(mesh,(sign*.094,-h*.395,z+.016),(.099,.041,.030),material("#f1c27d",.35,.28),
                      sides=24,rows=18,yaw=sign*.25)
        ellipsoid(mesh,(0,-h*.395,z+.035),(.059,.046,.039),material("#ffd6a2",.42,.25),sides=25,rows=19)


def carton(code,spec,front):
    dims,radius,taper,handle,tones=spec
    m=Mesh()
    coated_shell(m,code,dims,radius,taper,tones,front)
    grip(m,dims[1]*.5-.016,handle,tones,code)
    seals(m,dims,tones,code)
    y=[p[1] for p,_,_ in m.vertices]
    pivot=(max(y)+min(y))/2
    m.vertices=[((p[0],p[1]-pivot,p[2]),n,s) for p,n,s in m.vertices]
    return m
