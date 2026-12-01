"""Generate detailed printed cartons and studio renders for the sweet-gift shelf."""
import argparse
import gzip
from math import cos, sin, pi, tau
from pathlib import Path
from random import Random
from tempfile import TemporaryDirectory

from PIL import Image, ImageDraw
import numpy as np

from build_custom_models import Mesh, add, box, color, ellipsoid, material, mul, norm
from build_wardrobe import FACES
from render_winter_wheel import Renderer, LANCZOS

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


def snowflake(draw, x, y, radius, tint):
    for i in range(6):
        angle = i*tau/6
        dx, dy = cos(angle), sin(angle)
        draw.line(((x,y),(x+radius*dx,y+radius*dy)), fill=tint, width=max(1,round(radius*.046)))
        bx, by = x+.62*radius*dx, y+.62*radius*dy
        for direction in (-1,1):
            t = angle+direction*.75
            draw.line(((bx,by),(bx+.26*radius*cos(t),by+.26*radius*sin(t))), fill=tint,
                      width=max(1,round(radius*.045)))


def candy(size, style):
    canvas = Image.new("RGBA", (256, 256))
    draw = ImageDraw.Draw(canvas)
    if style in ("ribbon", "caramel", "berry", "marshal", "gummy", "drops"):
        hues = {
            "ribbon": ("#c85176","#f3a5bf","#fff0de"),
            "caramel": ("#af6135","#efa65e","#ffe3ae"),
            "berry": ("#712d92","#cc71be","#ffb5d3"),
            "marshal": ("#d879a8","#ffb0ca","#fff0e3"),
            "gummy": ("#3b8f79","#84cc9d","#dbefa2"),
            "drops": ("#366dab","#73b5ec","#cbeafb"),
        }
        deep, mid, light = hues[style]
        if style in ("ribbon", "caramel", "berry"):
            for wing in (-1, 1):
                def reflect(points):
                    return [(128 + wing*x, y) for x, y in points]
                draw.polygon(reflect(((43,117),(105,84),(117,105),(110,121),(120,142),(109,167),(44,139))),
                             fill=deep)
                draw.polygon(reflect(((51,121),(109,90),(102,109),(74,126),(111,117),(106,131),(62,135))),
                             fill=mid)
                draw.line(reflect(((58,124),(95,111),(104,105))), fill=light, width=3)
            draw.ellipse((63,78,193,179),fill=deep,outline=light,width=3)
            for i in range(10):
                draw.ellipse((68+i,83+i,188-i,172-i),fill=mix_color(deep,mid,.76+i*.019))
            for rise in (0,15,30):
                draw.arc((80,87+rise,182,154+rise),189,315,fill=light,width=4)
        else:
            for i in range(26, -1, -1):
                tint = mix_color(deep,mid,1-i/32)
                draw.rounded_rectangle((47+i//3,61+i,211-i//3,160+i),radius=38,fill=tint)
            draw.rounded_rectangle((52,59,206,149),radius=37,fill=mid)
            draw.rounded_rectangle((61,65,194,139),radius=34,outline=light,width=4)
            for x in range(73,186,12):
                draw.arc((x,63,x+29,148),80,245,fill=mix_color(mid,light,.59),width=3)
    elif style in ("cocoa", "wafer", "praline", "buttons", "nougat"):
        if style == "buttons":
            for x,y,col in ((85,127,"#96736b"),(150,133,"#785746"),(121,87,"#ba7662")):
                draw.ellipse((x-40,y-24,x+42,y+32),fill="#442422")
                draw.ellipse((x-40,y-30,x+42,y+21),fill=col,outline="#e4a77d",width=2)
                draw.arc((x-34,y-25,x+35,y+18),200,318,fill="#f3bd94",width=4)
        elif style == "praline":
            for i in range(30, -1, -1):
                draw.rounded_rectangle((51,72+i,204,174+i),radius=45,
                                       fill=mix_color("#3e1e1e","#8c4838",1-i/36))
            draw.ellipse((53,58,203,169),fill="#8d4a39",outline="#d79871",width=3)
            for k in range(4):
                draw.arc((55+k*9,65+k*7,199-k*3,170-k*7),195,340,fill="#e1a36f",width=3)
        else:
            deep,mid,highlight = ("#4c2624","#884a39","#cd8a62")
            if style == "wafer":
                deep,mid,highlight = ("#81492a","#cc8f4b","#f3c387")
            if style == "nougat":
                deep,mid,highlight = ("#60322c","#a95d46","#f3c58f")
            draw.polygon(((32,86),(157,55),(223,114),(223,142),(99,178),(32,118)),fill=deep)
            draw.polygon(((32,86),(157,55),(223,114),(99,149)),fill=mid,outline=highlight,width=3)
            for j in range(3):
                for i in range(2):
                    x=44+j*40+i*28
                    y=87-j*10+i*27
                    draw.polygon(((x,y),(x+32,y-8),(x+57,y+14),(x+25,y+23),
                                  (x+25,y+29),(x,y+6)),fill=deep)
                    shaped=((x,y),(x+31,y-8),(x+56,y+13),(x+25,y+22))
                    draw.polygon(shaped,fill=mid,outline=highlight,width=2)
            draw.line(((40,109),(98,162),(215,130)),fill=highlight,width=3)
    else:
        rng = Random({"pretzel":32,"cracker":42,"chips":52,"popcorn":62,"sticks":72}.get(style,82))
        if style == "pretzel":
            wire = Image.new("L", canvas.size)
            path = ImageDraw.Draw(wire)
            path.arc((40,72,148,177),170,475,fill=255,width=20)
            path.arc((108,72,216,177),65,372,fill=255,width=20)
            path.line(((62,152),(162,89),(192,149),(93,102)),fill=255,width=16,joint="curve")
            shadow = Image.new("RGBA", canvas.size, "#8b4627")
            canvas.paste(shadow,(0,4),wire)
            canvas.paste(Image.new("RGBA",canvas.size,"#d59647"),(0,0),wire)
            gloss = ImageDraw.Draw(canvas)
            for _ in range(52):
                x,y = rng.randrange(45,212),rng.randrange(76,174)
                if wire.getpixel((x,y)):
                    gloss.rounded_rectangle((x,y,x+3,y+1),radius=1,fill="#ffdfa1")
        elif style in ("cracker", "sticks"):
            for i in range(3):
                inset = 11*i
                rect=(52+inset,69+inset,184+inset,153+inset)
                if style == "sticks":
                    rect=(46+inset,89+20*i,191+inset,104+20*i)
                draw.rounded_rectangle((rect[0],rect[1]+6,rect[2],rect[3]+6),radius=8,fill="#a35f2c")
                draw.rounded_rectangle(rect,radius=8,fill="#dbab60",outline="#f7cf8b",width=3)
                for _ in range(19):
                    x,y=rng.randint(rect[0]+8,rect[2]-7),rng.randint(rect[1]+4,rect[3]-3)
                    draw.ellipse((x,y,x+2,y+2),fill="#aa6939")
        elif style == "popcorn":
            for x,y,r in ((82,128,38),(161,133,39),(121,87,42)):
                for a in range(0,6):
                    angle=a*tau/6
                    u,v=x+cos(angle)*r*.49,y+sin(angle)*r*.43
                    draw.ellipse((u-r*.67,v-r*.53,u+r*.67,v+r*.53),fill="#e0a960",outline="#f0bc78",width=2)
                    draw.ellipse((u-r*.64,v-r*.65,u+r*.57,v+r*.39),fill="#ffe4a8")
                draw.ellipse((x-14,y-10,x+12,y+11),fill="#c68440")
        else:
            for x,y in ((118,128),(136,97)):
                points = [(x+cos(i*tau/96)*(75+5*sin(i*.93)),y+sin(i*tau/96)*(38+5*cos(i*.62))) for i in range(96)]
                draw.polygon(points,fill="#eeb762",outline="#ffe49f",width=3)
                for w in range(-2,3):
                    draw.arc((x-60,y-23+w*9,x+60,y+16+w*9),2,178,fill="#c48040",width=2)
    crop = canvas.crop(canvas.getbbox())
    crop.thumbnail((size, size), LANCZOS)
    return crop


def emblem(size, code):
    image = Image.new("RGBA", (size,size))
    draw = ImageDraw.Draw(image)
    x = y = size/2
    radius = size*.41
    if code == "north":
        base,mid,foil = "#152e59","#edf8fd","#96d5ef"
    else:
        base,mid,foil = "#81283d","#fff1d2","#edbb70"
    draw.ellipse((x-radius,y-radius,x+radius,y+radius),fill=base,outline=foil,width=max(2,size//41))
    inner=radius*.86
    draw.ellipse((x-inner,y-inner,x+inner,y+inner),outline=foil,width=max(1,size//97))
    if code=="north":
        snowflake(draw,x,y,radius*.62,mid)
    else:
        for i in range(24):
            a=i*tau/24
            rr=radius*(.54 if i%2==0 else .30)
            if i==0:
                points=[]
            points.append((x+cos(a)*rr,y+sin(a)*rr))
        draw.polygon(points,fill=mid,outline=foil,width=max(1,size//72))
    return image


def place(image, motif, x, y, angle=0):
    if angle:
        motif=motif.rotate(angle, resample=getattr(Image, "Resampling", Image).BICUBIC, expand=True)
    image.paste(motif,(round(x-motif.width/2),round(y-motif.height/2)),motif)


def artwork(code,face,tones):
    base,middle,ink,foil=tones
    grid_y,grid_x=np.ogrid[:N,:N]
    halo=np.exp(-(((grid_x-N*.42)/(N*.62))**2+((grid_y-N*.34)/(N*.69))**2))
    texture=np.sin(grid_x*3.1)*np.sin(grid_y*3.1)*.52
    texture=texture+np.random.default_rng(len(face)*41+len(code)).normal(0,.64,(N,N))
    pixels=np.empty((N,N,3),dtype=np.uint8)
    for channel,(low,high) in enumerate(zip(color(base),color(middle))):
        pixels[:,:,channel]=np.clip(low+(high-low)*halo+texture,0,255)
    image=Image.fromarray(pixels,"RGB")
    draw=ImageDraw.Draw(image)
    rng=Random(len(code)*63+len(face))
    accent=mix_color(middle,foil,.65)
    fine=mix_color(middle,ink,.38)
    for _ in range(380):
        x,y=rng.randrange(24,745),rng.randrange(24,745)
        r=rng.choice((1,1,1,2,3))
        draw.ellipse((x-r,y-r,x+r,y+r),fill=mix_color(middle,fine,rng.uniform(.25,.78)))

    if code=="large":
        for margins,width in ((29,7),(48,2),(61,2)):
            draw.rounded_rectangle((margins,margins,N-margins,N-margins),radius=37,outline=accent,width=width)
        draw.rounded_rectangle((329,0,439,N),radius=8,fill=mix_color(base,foil,.40))
        for i in range(334,435):
            draw.line((i,0,i,N),fill=mix_color(foil,ink,.46*sin(pi*(i-334)/100)))
        for x in (347,421):
            draw.line((x,0,x,N),fill=foil,width=3)
        if face=="front":
            place(image,emblem(337,"solstice"),384,382)
            for x,y,r in ((167,180,60),(603,182,58),(170,598,61),(590,600,62)):
                snowflake(draw,x,y,r,ink)
        elif face!="bottom":
            for x,y in ((172,191),(594,191),(175,578),(593,578)):
                snowflake(draw,x,y,48,accent)
        return image

    for margin,width in ((35,7),(49,2)):
        draw.rounded_rectangle((margin,margin,N-margin,N-margin),radius=36,outline=accent,width=width)
    for x,y in ((112,117),(656,117),(112,651),(656,651)):
        if code=="chocolate":
            draw.polygon(((x,y-24),(x+26,y),(x,y+24),(x-26,y)),outline=foil,width=3)
        else:
            snowflake(draw,x,y,32,foil)
    if face == "front":
        key = {"classic": (("caramel",188,285,182,30),("ribbon",384,375,429,-18),("marshal",584,531,195,27)),
               "chocolate": (("buttons",553,214,178,15),("cocoa",405,373,440,-17),("wafer",230,542,225,19)),
               "snacks": (("chips",516,299,295,-16),("pretzel",339,394,344,19),("cracker",490,547,192,-28))}
        draw.ellipse((124,126,644,646),outline=fine,width=3)
        draw.ellipse((151,153,617,619),outline=accent,width=3)
        for style,x,y,s,a in key[code]:
            place(image,candy(s,style),x,y,a)
    elif face in ("back", "left", "right"):
        key={"classic":"ribbon","chocolate":"cocoa","snacks":"pretzel"}
        motif=candy(89,key[code])
        for i in range(3):
            y=(i+1)*N/4
            for x in (171,384,597):
                place(image,motif,x,y,22*(-1 if i%2==0 else 1))
    else:
        for x in (266,502):
            snowflake(draw,x,384,53,accent)
    return image


def reward_icons(target):
    for code in ("caramel","berry","marshal","gummy","drops","cocoa","wafer","praline","buttons","nougat",
                 "pretzel","cracker","chips","popcorn","sticks","north","solstice"):
        image=Image.new("RGBA",(192,192))
        art=emblem(180,code) if code in ("north","solstice") else candy(162,code)
        place(image,art,96,96)
        image.save(target/f"prize-{code}.webp",quality=95,method=6)


def coated_shell(mesh, code, dims, radius, taper, tones):
    half=tuple(size/2 for size in dims)
    for name,n,u,v in FACES:
        cols,rows={
            "front":(216,218), "back":(108,124), "top":(56,44), "bottom":(32,28),
        }.get(name,(77,132))
        image=artwork(code,name,tones).resize((cols+1,rows+1),LANCZOS)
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


def carton(code,spec):
    dims,radius,taper,handle,tones=spec
    m=Mesh()
    coated_shell(m,code,dims,radius,taper,tones)
    grip(m,dims[1]*.5-.016,handle,tones,code)
    seals(m,dims,tones,code)
    y=[p[1] for p,_,_ in m.vertices]
    pivot=(max(y)+min(y))/2
    m.vertices=[((p[0],p[1]-pivot,p[2]),n,s) for p,n,s in m.vertices]
    return m


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("release",type=Path)
    args=parser.parse_args()
    target=args.release/"media"/"sweet-gifts"
    target.mkdir(exist_ok=True)
    reward_icons(target)
    with TemporaryDirectory() as working:
        folder=Path(working)
        source=(args.release/"games"/"kovbox-view.js").read_text()
        studio=Renderer(source,folder)
        for code,spec in GIFTS.items():
            mesh=carton(code,spec)
            packed=mesh.encoded()
            (target/f"{code}.bin").write_bytes(packed)
            (target/f"{code}.bin.gz").write_bytes(gzip.compress(packed,compresslevel=7,mtime=0))
            preview=folder/f"{code}.webp"
            studio.render(mesh,preview,1200,(-.54,.26,0,1))
            source=Image.open(preview).convert("RGBA")
            cropped=source.crop(source.getchannel("A").getbbox())
            cropped.thumbnail((666,666) if code=="large" else (620,620),LANCZOS)
            image=Image.new("RGBA",(720,720))
            image.paste(cropped,((720-cropped.width)//2,(720-cropped.height)//2))
            image.save(target/f"{code}.webp",quality=95,method=6)
            print(f"{code}: {len(mesh.vertices):,} vertices",flush=True)
        studio.ctx.release()


if __name__=="__main__":
    main()
