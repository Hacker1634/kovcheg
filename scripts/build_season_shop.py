"""Build lightweight tree ornaments and render the four holiday cartons."""
import argparse
import gzip
import json
from math import cos, sin, tau
from pathlib import Path
from tempfile import TemporaryDirectory

from PIL import Image, ImageDraw, ImageFont

from build_custom_models import Mesh, box, color, material, plate, tube, lathe, hanging_cap, wrap_point
from build_wardrobe import thumbnail
from render_winter_wheel import Renderer, LANCZOS

BOXES = {
    "bronze": ("#b86a43","#feb281","#6d372d"),
    "silver": ("#a9c2de","#edf8ff","#5a78a1"),
    "gold": ("#df9f33","#fff0a5","#ac5f18"),
    "legend": ("#ae62ce","#ffe6f4","#369dd2"),
    "ice": ("#54c9f8","#e2f8ff","#146cc5"),
    "festive": ("#bd364f","#fff0dc","#365b3c"),
}
CARTONS = {
    "classic": ((.92,.98,.61), "#2054ad", "#e7f6ff", "#6fbae6", "НОВОГОДНИЙ"),
    "large": ((1.24,1.08,.83), "#c7354c", "#fff1bd", "#eca245", "БОЛЬШОЙ"),
    "chocolate": ((1.00,.91,.69), "#6e3740", "#fff0ce", "#c5844c", "ШОКОЛАДНЫЙ"),
    "snacks": ((1.09,.86,.72), "#238061", "#fff1c8", "#ecc167", "СНЕКОВЫЙ"),
}


def miniature(code, palette):
    face, trim, shade = palette
    m = Mesh()
    box(m,(0,0,0),(.38,.38,.38),material(shade,.37,.31,.06),bevel=.021)

    rainbow=("#fc6d57","#ffd065","#65dcb0","#54b6f8","#beaaff","#f267a4")
    panel_bases={
        "ice": ("#6bdaf6","#275fd4","#c7f7ff"),
        "festive": ("#f35762","#8e1638","#fa9f98"),
    }
    surfaces=panel_bases.get(code,(face,shade,trim))
    orientations=(
        ((0,0,1),(1,0,0),(0,1,0)), ((1,0,0),(0,0,-1),(0,1,0)),
        ((0,0,-1),(-1,0,0),(0,1,0)), ((-1,0,0),(0,0,1),(0,1,0)),
        ((0,1,0),(1,0,0),(0,0,-1)), ((0,-1,0),(1,0,0),(0,0,1)),
    )

    def rgb_mix(a,b,t):
        return "#"+"".join(f"{round(u+(v-u)*t):02x}" for u,v in zip(color(a),color(b)))

    bezel=material(trim,.53,.26,.09)
    accent=material("#fff0d6" if code in ("gold","festive","bronze") else "#e2f5ff",.4,.28,.14)
    for face_index,(normal,right,up) in enumerate(orientations):
        def place(x,y,z):
            return tuple(x*right[i]+y*up[i]+z*normal[i] for i in range(3))

        ring=[(-.139,-.159),(.139,-.159),(.159,-.139),(.159,.139),(.139,.159),
              (-.139,.159),(-.159,.139),(-.159,-.139),(-.139,-.159)]
        tube(m,[place(x,y,.191) for x,y in ring],.006,bezel,6)
        start=len(m.vertices)
        steps=8
        for j in range(steps+1):
            t=j/steps
            for i in range(steps+1):
                u=i/steps
                x,y=(u-.5)*.303,(t-.5)*.303
                inset=max(0,abs(x)+abs(y)-.282)/2
                x-=inset if x>0 else -inset
                y-=inset if y>0 else -inset
                if code=="legend":
                    tint=rgb_mix(rainbow[face_index],rainbow[(face_index+1)%6],.15+.68*(.62*u+.38*t))
                    tint=rgb_mix(tint,"#fff2e4",.20*max(0,1-abs(t-.81)*2-abs(u-.20)*1.5))
                else:
                    bright=.25+.55*t+.15*(1-u)
                    tint=rgb_mix(surfaces[1],surfaces[0],bright)
                    tint=rgb_mix(tint,surfaces[2],.18*(1-abs(u-t)))
                bulge=.005*(1-(abs(x)/.153)**2)*(1-(abs(y)/.153)**2)
                m.vertex(place(x,y,.191+bulge),normal,material(tint,.34,.29,.15))
        for j in range(steps):
            for i in range(steps):
                k=start+j*(steps+1)+i
                m.quad(k,k+1,k+steps+2,k+steps+1)

        if face_index<4:
            if code=="ice":
                for i in range(6):
                    a=i*tau/6
                    x,y=cos(a),sin(a)
                    tube(m,[place(0,0,.203),place(x*.103,y*.103,.203)],.005,accent,5)
                    for sign in (-1,1):
                        b=a+sign*.99
                        tube(m,[place(x*.069,y*.069,.203),
                          place(x*.069+cos(b)*.035,y*.069+sin(b)*.035,.203)],.004,accent,5)
            else:
                outline=[(-.074,-.068),(0,-.106),(.074,-.068),(.074,.042),(0,.086),(-.074,.042),(-.074,-.068)]
                tube(m,[place(x,y,.201) for x,y in outline],.005,accent,5)
                for points in (((-.029,-.05),(-.029,.045)),
                               ((-.028,-.005),(.032,.038)),
                               ((-.015,.002),(.034,-.047))):
                    tube(m,[place(x,y,.203) for x,y in points],.007,accent,5)
        elif face_index==4:
            for a in (0,tau/4):
                tube(m,[place(.111*cos(a),.111*sin(a),.201),place(-.111*cos(a),-.111*sin(a),.201)],
                     .006,bezel,6)

    for x in (-.177,.177):
        for y in (-.177,.177):
            for z in (-.177,.177):
                box(m,(x,y,z),(.062,.062,.062),bezel,bevel=.011)
    hanging_cap(m,.202)
    loop=material("#f0c876" if code in ("bronze","gold","festive") else "#d2e7fa",.55,.29)
    tube(m,[(.039*cos(i*tau/24),.296+.040*sin(i*tau/24),0) for i in range(25)],.005,loop,6)
    return m


def add_tree_objects(directory):
    specs=json.loads((directory/"models.json").read_text())
    payload=(directory/"models.bin").read_bytes()
    models={code:payload[offset:offset+length] for code,(offset,length) in specs.items()}

    stand=Mesh()
    stand.lights=lambda p,n:(0,0,0,0)
    lathe(stand,(0,0,0),[(-2.66,.35),(-2.64,.39),(-2.60,.39),(-2.50,.33),(-2.47,.31),(-2.47,0)],
          material("#183851",.27,.39),40)
    lathe(stand,(0,0,0),[(-2.62,.39),(-2.60,.395),(-2.58,.383)],material("#afc4ce",.54,.27),40)
    models["tree_stand"] = stand.encoded()

    for index,(code,palette) in enumerate(BOXES.items()):
        toy=miniature(code,palette)
        layer=Mesh()
        for i in range(5):
            tier=(index+i*2)%9
            y=-1.85+tier*.43
            r=(1.59-(y+1.9)*.32)
            angle=i*2.39996+index*.93
            layer.extend(toy,wrap_point(angle,y-.09,r+.065), .66 if tier<5 else .58, tau/4-angle+.12)
        name="tree_box_"+code
        models[name]=layer.encoded()
        thumbnail(directory/"thumb"/f"{name}.webp",[toy])
    merged=bytearray()
    for code,mesh in models.items():
        specs[code]=[len(merged),len(mesh)]
        merged.extend(mesh)
    (directory/"models.bin").write_bytes(merged)
    (directory/"models.bin.gz").write_bytes(gzip.compress(merged,compresslevel=7,mtime=0))
    (directory/"models.json").write_text(json.dumps(specs,separators=(",",":")))


def foil_text(mesh, message, y, z, width, tint):
    font=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",19)
    bounds=font.getbbox(message)
    w,h=bounds[2]-bounds[0],bounds[3]-bounds[1]
    bitmap=Image.new("L",(w,h))
    ImageDraw.Draw(bitmap).text((-bounds[0],-bounds[1]),message,font=font,fill=255)
    pixels=bitmap.load()
    unit=width/w
    for row in range(h):
        x=0
        while x<w:
            if pixels[x,row]<96:
                x+=1
                continue
            end=x+1
            while end<w and pixels[end,row]>=96:
                end+=1
            x0,x1=(x-w/2)*unit,(end-w/2)*unit
            y0,y1=y+(h/2-row-1)*unit,y+(h/2-row)*unit
            mesh.quad(*(mesh.vertex((u,v,z),(0,0,1),tint) for u,v in
                       ((x0,y0),(x1,y0),(x1,y1),(x0,y1))))
            x=end


def carton(shape, base, light, metallic, label):
    width,height,depth=shape
    panel=material(base,.11,.44)
    trim=material(light,.29,.34)
    foil=material(metallic,.56,.27)
    mesh=Mesh()
    box(mesh,(0,-.06,0),shape,panel,bevel=.019)
    top=height/2-.06
    roof=[(-width*.5,-.106),(width*.5,-.106),(width*.34,.099),(-width*.34,.099)]
    plate(mesh,roof,(0,top+.087,0),depth*.98,material(base,.17,.36))
    loop=[(-width*.26,top+.17,0),(-width*.23,top+.34,0),(-width*.14,top+.41,0),
          (width*.14,top+.41,0),(width*.23,top+.34,0),(width*.26,top+.17,0)]
    tube(mesh,loop,(.024 if width<1.1 else .030),foil,12)
    z=depth/2+.001
    edge_x=width*.43
    edge_y=height*.419
    tube(mesh,[(-edge_x,-edge_y-.06,z),(-edge_x,edge_y-.06,z),(edge_x,edge_y-.06,z),
                (edge_x,-edge_y-.06,z),(-edge_x,-edge_y-.06,z)],.006,foil,6)
    for y,r in ((.215,.10),(.111,.145),(.008,.181)):
        plate(mesh,[(-r,-.055),(r,-.055),(0,.105)],(0,y,z+.004),.006,trim)
    box(mesh,(0,-.052,z+.006),(.042,.072,.012),foil,bevel=.004)
    for x,y,r in ((-.27,.24,.028),(.24,.175,.038),(.25,-.032,.021),(-.29,.005,.024)):
        outline=[(r*(1 if i%2==0 else .30)*sin(i*tau/8),r*(1 if i%2==0 else .30)*cos(i*tau/8)) for i in range(8)]
        plate(mesh,outline,(x,y,z+.008),.006,foil)
    foil_text(mesh,label,-.19,z+.012,width*.68,trim)
    foil_text(mesh,"ПОДАРОК",-.292,z+.012,width*.44,trim)
    for sign in (-1,1):
        tube(mesh,[(sign*width/2,-.26,-depth*.38),(sign*width/2,-.26,depth*.38)],.009,foil,5)
        tube(mesh,[(sign*width/2,-.31,-depth*.38),(sign*width/2,-.31,depth*.38)],.004,trim,5)
    return mesh


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("release",type=Path)
    args=parser.parse_args()
    assets=args.release/"media"
    add_tree_objects(assets/"custom")
    target=assets/"sweet-gifts"
    target.mkdir(exist_ok=True)
    with TemporaryDirectory() as tmp:
        tmp=Path(tmp)
        studio=Renderer((args.release/"games"/"kovbox-view.js").read_text(),tmp)
        for code, carton_spec in CARTONS.items():
            raw=tmp/"preview.webp"
            studio.render(carton(*carton_spec),raw,960,(-.49,.265,0,1))
            source=Image.open(raw).convert("RGBA")
            cropped=source.crop(source.getchannel("A").getbbox())
            cropped.thumbnail((430,430) if code=="large" else (397,397),LANCZOS)
            image=Image.new("RGBA",(480,480))
            image.paste(cropped,((480-cropped.width)//2,(480-cropped.height)//2))
            image.save(target/f"{code}.webp",quality=93,method=6)
        studio.ctx.release()


if __name__=="__main__":
    main()
