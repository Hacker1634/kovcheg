"""Render registered 3D wheel layers and a three-quarter thumbnail."""
import argparse
from math import cos, pi, sin, tau
import os
from pathlib import Path
from random import Random
import struct
from tempfile import TemporaryDirectory

import moderngl
import numpy as np
from PIL import Image

from build_custom_models import Mesh, add, ellipsoid, material, mul, norm, plate, tube
from render_kovbox_posters import DEPTH_VERTEX, VERSION, light_matrix, load_batches, shaders, unit

SIZE = 1920
ART_SIZE = 1200
SPAN = 1.26
CENTER_SHIFT = .05
FACE_RADIUS = .866
KEY = unit((-.50,.70,.51))
PALETTE = ("#b1dae9", "#a9d8bd", "#f6d69d", "#ed9e93", "#d9afd1", "#bcb0df", "#afc1ef")
LANCZOS = getattr(Image, "Resampling", Image).LANCZOS


def polar(angle, radius, z):
    return radius*sin(angle), radius*cos(angle), z


def ring(mesh, radius, breadth, depth, z, surface, segments=176):
    start = len(mesh.vertices)
    sides = 16
    for i in range(segments):
        angle = tau*i/segments
        for j in range(sides):
            u = tau*j/sides
            n = polar(angle, cos(u), sin(u))
            mesh.vertex(polar(angle, radius+breadth*cos(u), z+depth*sin(u)), n, surface)
    for i in range(segments):
        a,b = start+i*sides, start+((i+1)%segments)*sides
        for j in range(sides):
            k = (j+1)%sides
            mesh.quad(a+j,b+j,b+k,a+k)


def needle(mesh, start, end, width, surface, tip_surface):
    dx,dy,_ = norm(tuple(b-a for a,b in zip(start,end)))
    axis = (-dy*width, dx*width, 0)
    middle = tuple(a*.53+b*.47 for a,b in zip(start,end))
    tip_normal = norm((dx*.17,dy*.17,.98))
    ridge = mesh.vertex(add(middle,(0,0,width*.85)), tip_normal, surface)
    left = mesh.vertex(add(middle,axis), norm((-dy*.65,dx*.65,.75)), surface)
    right = mesh.vertex(add(middle,mul(axis,-1)),norm((dy*.65,-dx*.65,.75)),surface)
    root = mesh.vertex(start,(0,0,1),surface)
    tip = mesh.vertex(end,tip_normal,tip_surface)
    mesh.indices.extend((root,left,ridge,left,tip,ridge,tip,right,ridge,right,root,ridge))


def evergreen(mesh, random):
    greens = [material(tint,.015,.64) for tint in ("#183f32","#24523b","#2c6244","#39714d","#557f55")]
    stem = material("#4b4933",.03,.70)
    for branch in range(114):
        angle = tau*(branch+random.uniform(-.48,.48))/114
        r = random.uniform(.928,1.005)
        z = random.uniform(.013,.113)
        base = polar(angle,r-.071,z)
        aim = angle + random.uniform(.45,1.52)
        length = random.uniform(.11,.226)
        tail = add(base,polar(aim,length,.028))
        tube(mesh,[base,tail],[.008,.0016],stem,5)
        for side in (-1,1):
            for point in range(1,17):
                along = point/18
                start = tuple(a+(b-a)*along for a,b in zip(base,tail))
                a = aim + side*random.uniform(.32,1.24)
                length = random.uniform(.030,.092)*(1-.60*along)
                end = add(start,polar(a,length,random.uniform(-.018,.031)))
                shade = random.randrange(0,4)
                needle(mesh,start,end,random.uniform(.005,.010),greens[shade],greens[shade+1])


def snow_patches(mesh, random):
    cold = material("#dcedff",.01,.71)
    ice = material("#a9c7e4",.02,.58)
    for angle in (.25, .79, 1.48, 2.01, 2.72, 3.64, 4.12, 4.95, 5.54, 6.03):
        for i in range(9):
            loc = angle + random.uniform(-.065,.066)
            center = polar(loc,random.uniform(.952,1.086),random.uniform(.093,.134))
            radius = random.uniform(.024,.068)
            ellipsoid(mesh,center,(radius,radius*random.uniform(.48,.92),radius*.47),
                      lambda row,col: cold if row>=3 else ice,sides=13,rows=7)
        for i in range(16):
            center = polar(angle+random.uniform(-.09,.09),random.uniform(.95,1.106),random.uniform(.135,.16))
            r = random.uniform(.0018,.005)
            ellipsoid(mesh,center,(r,r,r),cold,sides=6,rows=4)


def pinecone(mesh, angle):
    center = polar(angle,1.005,.168)
    ellipsoid(mesh,center,(.037,.078,.031),material("#44302a"),sides=18,rows=12)
    brown = [material(t,.02,.58) for t in ("#5f3827","#804b33","#a56b44","#bc8a5e")]
    for row in range(8):
        h = (row/7-.5)*.136
        breadth = .047 * sin(pi*(.17+.77*row/7))
        for index in range(7):
            a = tau*index/7+row*.74
            here = add(center,(breadth*cos(a),h,breadth*.73*sin(a)))
            ellipsoid(mesh,here,(.019,.011,.014),
                      lambda j,k: brown[1+(j>=3)+(j>=5)] if sin(a)>.14 else brown[j>=3],
                      sides=10,rows=6,yaw=-a)


def bauble(mesh, angle, color, size):
    center = polar(angle,1.025,.175)
    tint = material(color,.31,.16)
    gold = material("#d9aa67",.67,.24)
    ellipsoid(mesh,center,(size,size,size),tint,sides=34,rows=24)
    ellipsoid(mesh,add(center,(0,size*.93,0)),(size*.31,size*.21,size*.28),gold,sides=16,rows=7)
    tube(mesh,[add(center,(x*size,y*size,.0)) for x,y in ((-.17,1.09),(-.17,1.32),(0,1.43),(.16,1.32),(.16,1.09))],.005,gold,7)


def bow(mesh):
    satin = material("#ac2638",.14,.28)
    seam = material("#f69580",.22,.35)
    center = (0,-1.005,.196)
    for sign in (-1,1):
        for is_tail in (False,True):
            rows, cols = 30, 8
            first = len(mesh.vertices)
            for i in range(rows+1):
                t = i/rows
                if is_tail:
                    x = sign*(.029+.182*t+.024*sin(pi*t))
                    y = -1.02-.178*t
                    spread = .047*(.80+.20*t)
                    z = .194-.042*t+.022*sin(pi*t)
                else:
                    x = sign*(.015+.238*sin(pi*t))
                    y = -1.01+.073*sin(tau*t)+.024*sin(pi*t)
                    spread = .054*sin(pi*t)**.62
                    z = .200+.028*sin(pi*t)+.016*cos(tau*t)
                for j in range(cols+1):
                    u = j/cols*2-1
                    notch = .022*(1-abs(u))*t**28 if is_tail else 0
                    pos=(x+sign*spread*u*(.85 if is_tail else .20), y+spread*u*(.19 if is_tail else .94)+notch, z+.018*cos(u*pi/2))
                    mesh.vertex(pos,norm((sign*.22*u,-u*.72,1)),seam if j in (0,cols) else satin)
            for i in range(rows):
                for j in range(cols):
                    a=first+i*(cols+1)+j
                    mesh.quad(a,a+1,a+cols+2,a+cols+1)
    ellipsoid(mesh,center,(.052,.049,.039),material("#d55056",.29,.21),sides=30,rows=20)


def wheel_frame():
    mesh = Mesh()
    ring(mesh,.884,.038,.045,.028,material("#82604b",.48,.34))
    ring(mesh,.892,.023,.034,.064,material("#efc78d",.59,.23))
    ring(mesh,.871,.012,.014,.080,material("#fff0c8",.37,.19))
    ring(mesh,.936,.072,.037,.032,material("#284438",.04,.69))
    random = Random(9348)
    evergreen(mesh,random)
    snow_patches(mesh,random)
    for angle in (1.38,2.38,4.32,5.51):
        pinecone(mesh,angle)
    for angle,color,r in ((.93,"#c33842",.051),(1.89,"#bb343d",.053),
                           (3.87,"#f1bb6b",.045),(4.73,"#be2837",.050),(5.95,"#a73740",.045)):
        bauble(mesh,angle,color,r)
    path = [polar(tau*i/192,1.032+.037*sin(i*tau*9/192),.156+.024*cos(i*tau*7/192))
            for i in range(193)]
    tube(mesh,path,.005,material("#c39152",.53,.29),7)
    lamps = []
    for i in range(4,192,11):
        loc = add(path[i],(0,0,.026))
        lamps.append(loc)
        ellipsoid(mesh,loc,(.018,.018,.019),material("#ffcc72",.05,.23,.90),sides=18,rows=13)
        ellipsoid(mesh,add(loc,(0,0,-.013)),(.021,.021,.008),material("#b38653",.58,.30),sides=14,rows=8)
    bow(mesh)
    # Keep the fan origin inside the pointer so its cap is filled only
    # inside the outline, even when the frame is rendered at an angle.
    point = [(-.112,.057),(-.084,.079),(.084,.079),(.112,.057),
             (.103,.027),(.020,-.188),(0,-.205),(-.020,-.188),(-.103,.027)]
    plate(mesh,point,(0,1.08,.155),.068,material("#792c42",.51,.27))
    inset = [(x*.80,y*.83) for x,y in point]
    plate(mesh,inset,(0,1.083,.195),.022,material("#fff1d2",.33,.25))
    return mesh, lamps


def enamel(colors):
    mesh=Mesh()
    div = 180 if len(colors)==1 else 28
    rings = 86
    for number,color in enumerate(colors):
        surface=material(color,.17,.26)
        a = number*tau/len(colors)
        b = (number+1)*tau/len(colors)
        first=len(mesh.vertices)
        for ri in range(rings+1):
            r=FACE_RADIUS*ri/rings
            z=.016+.028*(1-(r/FACE_RADIUS)**3)
            for step in range(div+1):
                angle=a+(b-a)*step/div
                mesh.vertex(polar(angle,r,z),norm(polar(angle,r*.135,1)),surface)
        for ri in range(rings):
            for j in range(div):
                n=first+ri*(div+1)+j
                mesh.quad(n,n+1,n+div+2,n+div+1)
        if len(colors)>1:
            tube(mesh,[polar(a,0,.047),polar(a,.865,.025)],.0035,material("#eddbbc",.55,.29),8)
    return mesh


def hub():
    mesh=Mesh()
    ring(mesh,.126,.024,.021,.079,material("#c28b56",.77,.25),92)
    ring(mesh,.116,.016,.018,.101,material("#cff0ff",.24,.19),92)
    ellipsoid(mesh,(0,0,.082),(.111,.111,.038),material("#ecf5f5",.24,.22),40,24)
    frost = material("#5799cd",.30,.26,.055)
    for i in range(6):
        a = i*tau/6
        tube(mesh,[(0,0,.124),polar(a,.077,.111)],.006,frost,9)
        root=polar(a,.046,.119)
        for s in (-1,1):
            end=add(root,polar(a+s*.81,.025,-.005))
            tube(mesh,[root,end],.0053,frost,8)
    ellipsoid(mesh,(0,0,.123),(.012,.012,.009),frost,14,9)
    return mesh


class Renderer:
    def __init__(self,source,tmp):
        options={"backend":"egl"}
        if os.environ.get("KOVBOX_LIBEGL"):
            options["libegl"]=os.environ["KOVBOX_LIBEGL"]
        self.ctx=moderngl.create_standalone_context(**options)
        vertex,fragment=shaders(source)
        fragment=fragment.replace(
            "vec3 base = vColor * vColor;",
            """vec3 base = vColor * vColor;
            float enamelGrain = grain(vLocal*230.) - .5;
            base *= 1. + enamelGrain*.075;"""
        )
        self.program=self.ctx.program(vertex_shader=vertex,fragment_shader=fragment)
        self.shadow_program=self.ctx.program(vertex_shader=VERSION+DEPTH_VERTEX)
        self.framebuffer=self.ctx.simple_framebuffer((SIZE,SIZE),components=4)
        self.depth=self.ctx.depth_texture((1536,1536))
        self.depth.compare_func=""
        self.depth.repeat_x=self.depth.repeat_y=False
        self.shadow=self.ctx.framebuffer(depth_attachment=self.depth)
        self.ctx.enable(moderngl.DEPTH_TEST)
        self.tmp=tmp
        p=self.program
        p["uStudioDepth"].value=0
        p["uStudioKey"].value=tuple(KEY)
        p["uStudioColor"].value=(1,.94,.87)
        p["uStudioStrength"].value=(1.34,.32,.49)
        p["uPlacement"].value=(0,0,3)
        p["uLight"].value=.29
        p["uWhiteout"].value=0
        p["uCoreGlow"].value=.09
        p["uCharacter"].value=0
        p["uGroundShadow"].value=False
        p["uGarlandLight"].value=(1,.88)
        p["uInnerLight"].value=(0,0,0)
        p["uRainbow"].value=False
        p["uPanelCenterY"].value=0
        p["uProjection"].write(struct.pack(
            "<16f",1/SPAN,0,0,0, 0,1/SPAN,0,0, 0,0,-.10,0, 0,CENTER_SHIFT,-.30,1
        ))

    def render(self,mesh,target,size=ART_SIZE,pose=(0,0,0,1)):
        path=self.tmp/"mesh.bin"
        path.write_bytes(mesh.encoded())
        _,batches=load_batches(path)
        memory=[]
        for corners,indices in batches:
            vbo,ibo=self.ctx.buffer(corners),self.ctx.buffer(indices)
            scene=self.ctx.vertex_array(self.program,[(vbo,"3f 3f 3f 3f 3f 4f",
                "aPosition","aNormal","aColor","aEmission","aMaterial","aDecorLight")],ibo,index_element_size=2)
            caster=self.ctx.vertex_array(self.shadow_program,[(vbo,"3f 64x","aPosition")],ibo,index_element_size=2)
            memory.append((scene,caster,vbo,ibo))
        projection=light_matrix(pose,KEY,1.26)
        self.shadow.use()
        self.shadow.clear(depth=1)
        self.shadow_program["uStudioProject"].write(projection)
        for _,caster,_,_ in memory: caster.render()
        self.framebuffer.use()
        self.framebuffer.clear(0,0,0,0,depth=1)
        self.depth.use(0)
        self.program["uStudioProject"].write(projection)
        self.program["uPose"].value=pose
        for scene,_,_,_ in memory: scene.render()
        raw=np.frombuffer(self.framebuffer.read(components=4,alignment=1),dtype="u1").reshape(SIZE,SIZE,4)[::-1]
        image=Image.fromarray(raw,"RGBA").resize((size,size),LANCZOS)
        image.save(target,quality=94,method=6)
        for batch in memory:
            for entry in batch: entry.release()
        print(target,image.getchannel("A").getbbox(),flush=True)


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("release",type=Path)
    args=parser.parse_args()
    output=args.release/"media"
    frame,lamps=wheel_frame()
    core=hub()

    def lights(p,n):
        proximity=max((1-(sum((a-b)**2 for a,b in zip(p,l))/.016) for l in lamps),default=0)
        return (0,0,0,round(max(0,proximity)**3*135))

    frame.lights=lights
    face=enamel(("#eaf3f9",))
    thumbnail=enamel(PALETTE)
    thumbnail.extend(frame)
    thumbnail.extend(core)
    thumbnail.lights=lights
    with TemporaryDirectory() as tmp:
        render=Renderer((args.release/"games"/"kovbox-view.js").read_text(),Path(tmp))
        render.render(frame,output/"wheel-frame-3d.webp")
        render.render(face,output/"wheel-disc-3d.webp")
        render.render(core,output/"wheel-hub-3d.webp")
        render.render(thumbnail, output/"wheel-thumb.webp",480,(-.17,.18,0,1))
        render.ctx.release()


if __name__=="__main__":
    main()
