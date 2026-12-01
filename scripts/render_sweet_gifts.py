"""Generate detailed printed cartons and studio renders for the sweet-gift shelf."""
import argparse
import gzip
from math import cos, sin, pi, tau
from pathlib import Path
from random import Random
from tempfile import TemporaryDirectory

from PIL import Image, ImageDraw, ImageFont
import numpy as np

from build_custom_models import Mesh, add, box, color, ellipsoid, material, mul, norm
from build_wardrobe import FACES
from render_winter_wheel import Renderer, LANCZOS

GIFTS = {
    # Bounds, corner bevel, top taper, grip span and rise, colorway, printed title
    "classic": ((1.04,1.15,.66), .055,.25, (.245,.268,.031,.061),
                ("#12366d","#336cb0","#e7f6ff","#eed192"), ("ЗИМНИЙ","ПОДАРОК")),
    "chocolate": ((1.38,.84,.83), .080,.037, (.282,.182,.042,.058),
                   ("#3f1b23","#7e3c47","#fff0d4","#edbb70"), ("ШОКОЛАДНЫЙ","ПОДАРОК")),
    "snacks": ((1.06,1.18,.74), .070,.105, (.210,.205,.029,.074),
                ("#12433b","#368772","#fff0ba","#eaba60"), ("ХРУСТЯЩИЙ","ПОДАРОК")),
    "large": ((1.27,1.31,.91), .085,.17, (.312,.281,.038,.084),
               ("#6e1730","#c23c4f","#fff0cf","#eec579"), ("БОЛЬШОЙ","ПОДАРОК")),
}
N = 768
FONT_ROOT = Path("/usr/share/fonts/truetype/dejavu")


def mix_color(a,b,amount):
    return tuple(round(x+(y-x)*amount) for x,y in zip(color(a),color(b)))


def letterpress(draw,text,top,width,face,tint):
    font_size = 100
    while True:
        font=ImageFont.truetype(str(FONT_ROOT/face),font_size)
        left,_,right,_ = font.getbbox(text)
        if right-left <= width:
            break
        font_size -= 2
    x=(N-(right-left))/2-left
    draw.text((x+1,top+3),text,font=font,fill="#0b182c")
    draw.text((x,top),text,font=font,fill=tint)


def snowflake(draw,x,y,r,tint):
    for i in range(6):
        a=i*tau/6
        dx,dy=cos(a),sin(a)
        draw.line(((x,y),(x+r*dx,y+r*dy)), fill=tint, width=max(1,round(r*.065)))
        bx,by=x+.58*r*dx,y+.58*r*dy
        for direction in (-1,1):
            t=a+direction*.75
            draw.line(((bx,by),(bx+.29*r*cos(t),by+.29*r*sin(t))),fill=tint,width=max(1,round(r*.058)))


def fir(draw,x,y,h,c):
    for i in range(3):
        part=h*(i+3)/9
        start=y+h*(.12+i*.22)
        draw.polygon(((x,start-part*.65),(x-part*.74,start+part*.48),(x+part*.74,start+part*.48)),fill=c)


def town(draw,tones):
    base,middle,ink,foil=tones
    draw.ellipse((469,394,610,535),fill=mix_color(foil,ink,.43))
    draw.polygon(((0,625),(0,548),(144,485),(275,552),(361,518),(573,581),(768,506),(768,735),(0,735)),fill="#4b80ae")
    draw.polygon(((0,704),(0,609),(218,573),(420,639),(606,553),(768,608),(768,735),(0,735)),fill="#b1d1e5")
    for x,y,h in ((110,575,104),(169,565,88),(654,551,112),(609,583,85),(494,613,67)):
        fir(draw,x,y,h,base)
    for x,y,w in ((247,593,66),(333,618,93),(418,590,65),(519,639,54)):
        draw.rectangle((x,y,x+w,y+65),fill="#203b59")
        draw.polygon(((x-11,y+2),(x+w/2,y-44),(x+w+11,y+2)),fill=ink)
        for k in (.24,.65):
            draw.rounded_rectangle((x+w*k,y+21,x+w*k+12,y+41),radius=2,fill=foil)


def cacao(draw,tones):
    base,middle,ink,foil=tones
    for x,y,rx,ry in ((275,590,112,64),(487,568,128,63),(421,648,119,51)):
        draw.ellipse((x-rx,y-ry,x+rx,y+ry),fill="#351822",outline=foil,width=4)
        for i in range(-2,3):
            h=y+i*ry*.19
            draw.arc((x-rx+10,h-ry*.38,x+rx-10,h+ry*.58),0,180,fill="#bc794e",width=4)
        draw.ellipse((x-rx*.58,y-ry*.55,x-rx*.19,y-ry*.24),fill="#9a5945")
    for x,y in ((191,512),(579,517),(553,652),(215,654)):
        snowflake(draw,x,y,39,foil)


def snacks(draw,tones):
    _,middle,ink,foil=tones
    for x,y in ((250,536),(473,588)):
        draw.ellipse((x-98,y-52,x+16,y+60),outline="#d79841",width=22)
        draw.ellipse((x-16,y-52,x+98,y+60),outline="#edbc5f",width=20)
        draw.line(((x-50,y+25),(x+18,y-24),(x+47,y+44)),fill=foil,width=14)
    rng=Random(81)
    for x,y in ((229,665),(354,614),(447,680),(591,486)):
        size=rng.randrange(30,49)
        draw.rounded_rectangle((x-size,y-size,x+size,y+size),radius=9,fill="#daae61",outline=ink,width=3)
        for ix in (-1,0,1):
            for iy in (-1,0,1):
                draw.ellipse((x+ix*12-2,y+iy*12-2,x+ix*12+2,y+iy*12+2),fill="#885e36")


def winter_emblem(draw,tones):
    base,middle,ink,foil=tones
    x,y=384,557
    for radius,weight in ((111,5),(100,2),(92,4)):
        draw.ellipse((x-radius,y-radius,x+radius,y+radius),outline=foil,width=weight)
    fir(draw,x,y-60,114,ink)
    draw.rectangle((x-10,y+41,x+10,y+60),fill=foil)
    for i in range(16):
        a=i*tau/16
        bx,by=x+130*cos(a),y+130*sin(a)
        draw.ellipse((bx-5,by-5,bx+5,by+5),fill=foil)
    for px,py,pr in ((166,570,43),(602,570,43),(237,441,30),(529,441,30)):
        snowflake(draw,px,py,pr,ink)


def artwork(code,face,tones,title):
    base,middle,ink,foil=tones
    pixels=np.empty((N,N,3),dtype=np.uint8)
    rows,cols=np.ogrid[:N,:N]
    halo=np.exp(-(((cols-N*.40)/(N*.66))**2+((rows-N*.31)/(N*.74))**2))
    grain=np.random.default_rng(16+len(face)).normal(0,.72,(N,N))
    for channel,(low,high) in enumerate(zip(color(base),color(middle))):
        pixels[:,:,channel]=np.clip(low+(high-low)*halo+grain,0,255)
    image=Image.fromarray(pixels,"RGB")
    draw=ImageDraw.Draw(image)
    if face in ("top","bottom"):
        for margin in range(40,350,48):
            draw.rounded_rectangle((margin,margin,N-margin,N-margin),radius=22,outline=middle,width=3)
        return image
    rng=Random(2256+len(code)*31+len(face))
    for _ in range(105):
        x,y=rng.randint(35,734),rng.randint(33,735)
        r=rng.choice((1,2,3,5))
        draw.ellipse((x-r,y-r,x+r,y+r),fill=mix_color(middle,ink,rng.uniform(.31,.77)))

    accent=mix_color(middle,foil,.77)
    if face=="front":
        draw.rounded_rectangle((34,38,734,728),radius=34,outline=foil,width=6)
        draw.rounded_rectangle((46,50,722,715),radius=25,outline=accent,width=2)
        for x in (100,668):
            snowflake(draw,x,108,32,foil)
        first,second=title
        font="DejaVuSans-Bold.ttf" if code=="snacks" else "DejaVuSerif-Bold.ttf"
        letterpress(draw,first,145,592,font,foil)
        letterpress(draw,second,245,555,font,ink)
        draw.line((210,374,558,374),fill=foil,width=3)
        {"classic":town,"chocolate":cacao,"snacks":snacks,"large":winter_emblem}[code](draw,tones)
    else:
        draw.rounded_rectangle((51,54,717,714),radius=31,outline=accent,width=6)
        count=4 if face=="back" else 3
        for i in range(count):
            y=(i+1)*N/(count+1)
            for x in range(130,690,128):
                if code=="snacks":
                    draw.polygon(((x-18,y),(x,y-18),(x+18,y),(x,y+18)),outline=accent)
                else:
                    snowflake(draw,x,y,24 if face=="back" else 31,accent)
        for y in (95,671):
            draw.line((104,y,N-104,y),fill=foil,width=4)
    return image


def coated_shell(mesh, code, dims, radius, taper, tones, title):
    half=tuple(size/2 for size in dims)
    for name,n,u,v in FACES:
        cols,rows={
            "front":(216,218), "back":(108,124), "top":(56,44), "bottom":(32,28),
        }.get(name,(77,132))
        image=artwork(code,name,tones,title).resize((cols+1,rows+1),LANCZOS)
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
    dims,radius,taper,handle,tones,title=spec
    m=Mesh()
    coated_shell(m,code,dims,radius,taper,tones,title)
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
