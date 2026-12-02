"""Render the festive shop composition as a transparent 3D still."""
from math import cos, sin, tau, copysign
from pathlib import Path
import argparse
import os
import moderngl as gl
import numpy as np
from PIL import Image
from build_custom_models import Mesh,box,ellipsoid,tube,norm,material

PITCH=.35
RIGHT=np.array((1.,0.,0.))
UP=np.array((0.,cos(PITCH),-sin(PITCH)))
EYE=np.array((0.,sin(PITCH),cos(PITCH)))
WIDTH,HEIGHT=790,790*563/1100
KEY=np.array(norm((-.64,.76,.62)))

def pixel(x,y,depth=0.):
    return RIGHT*((x-WIDTH/2)/100)+UP*((HEIGHT/2-y)/100)+EYE*depth

def mat(color,rough,texture=0):
    return (*material(color,0,rough)[:8],texture)

snow=mat("#edeeff",.85,1)
wool=mat("#fff3fa",.84,2)
cord=mat("#edac4c",.80,2)
red=mat("#e52530",.68,3)

def transform(target,src,offset,yaw=0,roll=0,lean=0):
    a,b=cos(yaw),sin(yaw)
    c,d=cos(roll),sin(roll)
    e,f=cos(lean),sin(lean)
    rot=np.array(((c,-d,0),(d,c,0),(0,0,1)))@np.array(((a,0,b),(0,1,0),(-b,0,a)))@np.array(((1,0,0),(0,e,-f),(0,f,e)))
    start=len(target.vertices)
    target.vertices.extend((rot@p+offset,rot@n,s) for p,n,s in src.vertices)
    target.indices.extend(start+i for i in src.indices)

def surface(mesh,rings,finish,sides):
    rings=np.asarray(rings)
    start=len(mesh.vertices)
    end=len(rings)-1
    for j in range(len(rings)):
        for i in range(sides):
            along=rings[min(j+1,end),i]-rings[max(j-1,0),i]
            across=rings[j,(i+1)%sides]-rings[j,(i-1)%sides]
            normal=norm(np.cross(along,across))
            mesh.vertex(rings[j,i],normal,finish)
    for j in range(end):
        for i in range(sides):
            a=start+j*sides+i
            b=start+j*sides+(i+1)%sides
            mesh.quad(a,a+sides,b+sides,b)

def loft(mesh,profile,finish,sides=48,power=.67,waves=0,bend=False):
    rings=[]
    for j,(cx,y,cz,rx,rz) in enumerate(profile):
        prev=profile[max(0,j-1)]
        after=profile[min(len(profile)-1,j+1)]
        tx,ty,_=norm(tuple(after[i]-prev[i] for i in range(3)))
        ring=[]
        for i in range(sides):
            a=tau*i/sides
            u,v=(copysign(abs(q)**power,q) for q in (cos(a),sin(a)))
            s=1+waves*(.62*sin(7*a+j*.38)+.38*cos(11*a-j*.21))
            u*=rx*s;v*=rz*s
            ring.append((cx+u*(ty if bend else 1),y-(u*tx if bend else 0),cz+v))
        rings.append(ring)
    surface(mesh,rings,finish,sides)

def pig(mesh):
    """Design a crouching, four-legged voxel mascot for the winter counter."""
    model = Mesh()
    body_tint = mat("#f5949d", .62, 3)
    head_tint = mat("#ffa0a7", .60, 3)
    snout_tint = mat("#ffb0b3", .53, 3)
    pupil_tint = mat("#3d2534", .59)
    eye_tint = mat("#fff6ef", .65)
    inner_ear = mat("#de788b", .69, 3)
    hoof_tint = mat("#995e6d", .70, 3)

    # Keep the body low so the head and hat remain the focus. All four
    # legs attach beneath the body with their soles near the snow.
    box(model, (0, -.276, -.825), (1.47, 1.036, 1.96), body_tint, bevel=.052)
    for side in (-1, 1):
        rear_x = side*.545
        box(model, (rear_x, -.755, -1.41), (.374, .501, .416),
            body_tint, bevel=.042)
        box(model, (rear_x, -.982, -1.403), (.369, .130, .412),
            hoof_tint, bevel=.039)
        # Set the front legs forward under the chest and leave the paws
        # visible at either side of the nose when viewed from the counter.
        front_x = side*.635
        box(model, (front_x, -.726, .335), (.383, .503, .711),
            body_tint, bevel=.042)
        box(model, (front_x, -.955, .432), (.378, .142, .536),
            hoof_tint, bevel=.037)
    # A tiny stepped tail is visible only in the open space by the sack.
    tail = mat("#ee8b99", .63, 3)
    box(model, (.26, -.12, -1.827), (.115, .114, .28), tail, bevel=.024)
    box(model, (.27, -.037, -1.942), (.115, .235, .107), tail, bevel=.023)

    box(model, (0, -.015, .312), (1.445, 1.113, 1.235), head_tint, bevel=.057)
    for sign in (-1, 1):
        ear = Mesh()
        box(ear, (0,0,0), (.233, .358, .245), head_tint, bevel=.044)
        box(ear, (0,.021,.129), (.132, .226, .019), inner_ear, bevel=.008)
        transform(model, ear, np.array((sign*.620,.497,.373)), sign*.11, -sign*.29)
        # Recessed, flat color blocks avoid glassy highlights at phone size.
        x = sign*.472
        box(model, (x,-.049,.932), (.263,.185,.021), eye_tint, bevel=.008)
        box(model, (x-sign*.024,-.048,.945), (.142,.186,.018), pupil_tint, bevel=.007)
        box(model, (x-.040,-.015,.956), (.028,.031,.009), eye_tint, bevel=.004)
        box(model, (sign*.564,-.225,.934), (.139,.071,.016), inner_ear, bevel=.006)

    box(model, (0,-.275,.998), (.659,.341,.282), snout_tint, bevel=.029)
    for x in (-.157,.157):
        box(model, (x,-.271,1.142), (.110,.079,.012), mat("#a95362", .82), bevel=.005)

    # The hat has squared shoulders and a folded tip, echoing the mascot's
    # blocky proportions while retaining soft cloth and fleece materials.
    trim = [(-.02,.443,.277,.685,.563),(-.02,.452,.277,.776,.677),
            (-.02,.503,.277,.820,.735),(-.02,.631,.277,.830,.737),
            (-.02,.712,.277,.783,.690),(-.02,.722,.277,.741,.635)]
    loft(model, trim, wool, sides=32, power=.31, waves=.013)
    cap = [(-.07,.624,.247,.700,.624),(-.07,.803,.247,.732,.638),
           (-.116,1.014,.226,.660,.605),(-.064,1.202,.200,.591,.517),
           (.16,1.417,.151,.428,.392),(.351,1.485,.147,.343,.315),
           (.545,1.472,.142,.286,.265),(.732,1.340,.161,.234,.224),
           (.921,1.238,.197,.167,.177),(1.003,1.193,.197,.015,.022)]
    loft(model, cap, red, sides=24, power=.43, waves=.024, bend=True)
    pom = Mesh()
    box(pom, (0,0,0), (.410,.430,.426), wool, bevel=.082)
    transform(model, pom, np.array((1.031,1.237,.207)), .23, -.28, .17)
    transform(mesh, model, pixel(492,185,.50), -.53, -.072, .077)

def sack(mesh):
    o=Mesh()
    loft(o,[(0,-.57,0,.03,.03),(-.013,-.558,0,.62,.48),(-.009,-.482,0,.79,.555),
        (.005,-.295,-.02,.85,.58),(.014,-.078,-.059,.811,.542),(.015,.133,-.099,.678,.469),
        (.035,.360,-.12,.512,.363),(.036,.512,-.142,.446,.357)],mat("#b91a2d",.83,2),64,.93,.115)
    loft(o,[(.035,.435,-.13,.433,.343),(.039,.541,-.148,.488,.357),
        (.055,.659,-.196,.590,.419),(.066,.772,-.236,.655,.498),(.068,.868,-.271,.602,.442),
        (.071,.844,-.272,.488,.343),(.058,.748,-.241,.401,.273),(.055,.638,-.186,.322,.221),
        (.051,.529,-.146,.163,.143),(.047,.53,-.147,.01,.01)],red,64,.95,.175)
    gift=Mesh()
    gold=mat("#ffc046",.38,4)
    ribbon=mat("#d92d39",.49,4)
    box(gift,(0,0,0),(.475,.413,.47),gold,bevel=.031)
    box(gift,(0,.198,0),(.495,.062,.49),gold,bevel=.016)
    box(gift,(0,0,0),(.108,.44,.486),ribbon,bevel=.011)
    box(gift,(0,.237,0),(.488,.016,.105),ribbon,bevel=.006)
    transform(o,gift,np.array((-.33,.789,-.247)),.325,-.171,-.19)
    bound=[(.031+.457*cos(tau*i/64),.493+.032*sin(tau*i/64),-.127+.374*sin(tau*i/64)) for i in range(65)]
    tube(o,bound,.057,cord,12)
    ellipsoid(o,(.418,.502,.11),(.102,.103,.124),cord,16,12)
    for points in [
        [(.421,.516,.12),(.483,.454,.212),(.482,.350,.298),(.461,.225,.369),(.462,.153,.391)],
        [(.426,.524,.105),(.511,.499,.188),(.574,.451,.216),(.626,.381,.258),(.655,.337,.262)]
    ]:
        tube(o,points,.057,cord,12)
    for i in range(11):
        a=-1.52+i*.225
        ellipsoid(o,(.07+cos(a)*.564,.828+.044*sin(i*.88),-.263+sin(a)*.400),
            (.133+.034*sin(i*.7)**2,.077+.017*cos(i)**2,.150),snow,20,12)
    transform(mesh,o,pixel(670,241,-.26),.23,-.27,.1)

def snowdrift(mesh):
    control=np.array([(12,310,322),(23,294,325),(36,282,309),(49,271,310),(70,258,310),
        (91,258,308),(115,273,308),(146,279,307),(174,276,302),(197,271,298),
        (226,276,300),(249,263,301),(284,240,301),(313,245,297),(341,258,292),
        (373,272,290),(402,273,291),(425,274,299),(462,277,300),(498,279,296),
        (539,280,295),(573,279,302),(600,278,305),(624,272,307),(648,265,305),
        (672,267,309),(693,275,309),(709,275,320),(727,276,318),(749,285,320),
        (766,302,325),(774,313,328),(775,325,325)],dtype="f4")
    sections=[]
    for i in range(len(control)-1):
        a,b,c,d=control[[max(0,i-1),i,i+1,min(len(control)-1,i+2)]]
        for j in range(6):
            t=j/6
            sections.append(b+.5*t*((c-a)+t*((2*a-5*b+4*c-d)+t*(3*b-3*c+d-a))))
    sections.append(control[-1])
    rings=[]
    for x,top,bottom in sections:
        ring=[]
        for i in range(32):
            a=tau*i/32
            cy=(top+bottom)/2
            radius=(bottom-top)/2*(1+.016*sin(x*.13+i*1.31))
            # Tuck the drift behind the forelegs while keeping its front
            # profile aligned with the rim of the shop card.
            heel_clearance = max(0., 1 - abs(x - 470) / 135) ** .75
            under_paw = .72 * max(0., 1 - abs(x - 365) / 83) ** .65 + .52*heel_clearance
            ring.append(pixel(x, cy + radius * cos(a), .79*sin(a) + .21 + .068*cos(x*.021) - under_paw))
        rings.append(ring)
    surface(mesh,rings,snow,32)
    for x,y,p in [(49,296,1),(760,306,.76),(707,299,.99),(23,298,.49)]:
        o=Mesh()
        loft(o,[(-.019,-.47*p,0,.007,.012),(-.026,-.426*p,0,.037,.039),
             (-.021,-.231*p,0,.065,.060),(-.011,-.132*p,0,.092,.084),
             (0,.004,0,.134,.119),(0,.042,0,.130,.115)],snow,24,.93,.071)
        transform(mesh,o,pixel(x,y,.62),.2,.06,.12)
    for x,y,d,w,h,z in [(243,280,.56,.26,.12,.43),
                        (285,266,.46,.34,.23,.49),(417,284,.31,.31,.11,.44),
                        (502,285,.27,.35,.13,.51),(666,284,.61,.41,.13,.50),
                        (721,291,.56,.39,.18,.55)]:
        ellipsoid(mesh,pixel(x,y,d),(w,h,z),snow,sides=30,rows=18)

VERT="""#version 330
in vec3 p;in vec3 n;in vec3 tint;in vec2 props;
uniform mat4 view; out vec3 pos;out vec3 normal;out vec3 color;out vec2 surface;
void main(){pos=p;normal=n;color=tint;surface=props;gl_Position=view*vec4(p,1);}
"""
DEPTH="""#version 330
in vec3 p;uniform mat4 view;void main(){gl_Position=view*vec4(p,1);}
"""
FRAG="""#version 330
in vec3 pos;in vec3 normal;in vec3 color;in vec2 surface;
uniform vec3 key;uniform vec3 eye;uniform mat4 sun;uniform sampler2D shadows;
out vec4 ink;
float hash(vec3 p){ return fract(sin(dot(p,vec3(12.9898,78.233,31.419)))*43758.5453); }
float noise(vec3 p){
 vec3 i=floor(p),f=fract(p); f=f*f*(3.-2.*f);
 return mix(mix(mix(hash(i),hash(i+vec3(1,0,0)),f.x),mix(hash(i+vec3(0,1,0)),hash(i+vec3(1,1,0)),f.x),f.y),
            mix(mix(hash(i+vec3(0,0,1)),hash(i+vec3(1,0,1)),f.x),mix(hash(i+vec3(0,1,1)),hash(i+vec3(1,1,1)),f.x),f.y),f.z);
}
float shade(vec3 P,float facing){
 vec3 nd=(sun*vec4(P,1)).xyz*.5+.5;
 float depth=nd.z-.00073-.00115*(1.-facing);float visible=0.;
 for(int i=0;i<24;i++){
   float rad=sqrt((float(i)+.5)/24.)*.0085;
   vec2 offset=vec2(cos(float(i)*2.39996),sin(float(i)*2.39996))*rad;
   visible+=smoothstep(-.00029,.00029,texture(shadows,nd.xy+offset).r-depth);
 }
 return visible/24.;
}
void main() {
 vec3 N=normalize(normal);
 float rough=surface.x;
 float facing=max(0.,dot(N,key));
 float vis=shade(pos,facing);
 vec3 albedo=pow(color,vec3(2.2));
 if(surface.y>2.5 && surface.y<3.5)albedo*=1.+(hash(floor(pos*6.6))-.51)*.21;
 float grain=surface.y>1.5 && surface.y<2.5 ? .15 : .055;
 albedo*=1.+(noise(pos*104.)-.5+(noise(pos*211.)-.5)*.49)*grain;
 float fill=max(0.,dot(N,normalize(vec3(.82,.47,.20))));
 float rim=max(0.,dot(N,normalize(vec3(.36,.52,-.65))));
 vec3 bounce=vec3(.39,.43,.58)*(.73+.22*N.y);
 vec3 light=bounce+vec3(1.0,.925,.86)*facing*(.22+.78*vis)*.94;
 light+=vec3(.60,.75,1.)*fill*.30+vec3(.78,.86,1.)*rim*.22;
 vec3 H=normalize(key+eye);
 float sheen=pow(max(0.,dot(N,H)),mix(62.,16.,rough))*(.019+(1.-rough)*.065)*vis;
 float fresnel=pow(1.-clamp(dot(N,eye),0.,1.),4.)*.041*max(0.,N.y+.18);
 vec3 rgb=pow(max(vec3(0.),albedo*light+vec3(sheen+fresnel)),vec3(1./2.2));
 ink=vec4(clamp(rgb,0.,1.),1.);
}
"""

def projection(x,y,z,half_w,half_h,half_depth):
    m=np.eye(4,dtype="f4")
    m[0,:3]=x/half_w;m[1,:3]=y/half_h;m[2,:3]=-z/half_depth
    return m.T.tobytes()

def camera():
    """Match the source art's opaque outline and its inset from the card."""
    matrix = np.frombuffer(projection(RIGHT,UP,EYE,WIDTH/200,HEIGHT/200,5),dtype="f4").reshape(4,4).T.copy()
    sx, sy = 1050 / 1066, 449 / 451
    matrix[0, :3] *= sx
    matrix[1, :3] *= sy
    matrix[0, 3] = ((550 - 13) * sx + 25 - 550) / 550
    matrix[1, 3] = (281.5 - ((281.5 - 24) * sy + 36)) / 281.5
    return matrix.T.tobytes()


def render(path,preview):
    mesh=Mesh()
    snowdrift(mesh)
    sack(mesh)
    pig(mesh)
    values=np.array([(*p,*n,*(v/255 for v in m[:3]),m[6]/255,m[8]) for p,n,m in mesh.vertices],dtype="f4")
    triangles=np.array(mesh.indices,dtype="u4")
    opts={"backend":"egl"}
    if lib:=os.environ.get("KOVBOX_LIBEGL"):opts["libegl"]=lib
    ctx=gl.create_standalone_context(**opts)
    ctx.enable(gl.DEPTH_TEST)
    vbo=ctx.buffer(values.tobytes()); ibo=ctx.buffer(triangles.tobytes())
    studio=ctx.program(vertex_shader=VERT,fragment_shader=FRAG)
    depth=ctx.program(vertex_shader=DEPTH,fragment_shader="#version 330\nvoid main(){}")
    beauty=ctx.vertex_array(studio,[(vbo,"3f 3f 3f 2f","p","n","tint","props")],ibo)
    geo=ctx.vertex_array(depth,[(vbo,"3f 32x","p")],ibo)
    shadow=ctx.depth_texture((1568,1568))
    shadow.compare_func="";shadow.repeat_x=shadow.repeat_y=False
    shadow.filter=(gl.LINEAR,gl.LINEAR)
    shadow_target=ctx.framebuffer(depth_attachment=shadow)
    right=np.array(norm(np.cross((0,1,0),KEY)));up=np.cross(KEY,right)
    sun=projection(right,up,KEY,5.3,4.,6.)
    shadow_target.use();shadow_target.clear(depth=1)
    depth["view"].write(sun);geo.render()
    size=(880,450) if preview else (2200,1126)
    target=ctx.simple_framebuffer(size,components=4)
    target.use();target.clear(0,0,0,0,depth=1)
    studio["view"].write(camera())
    studio["sun"].write(sun);studio["key"].value=tuple(KEY);studio["eye"].value=tuple(EYE)
    shadow.use(0);studio["shadows"].value=0
    beauty.render()
    image=Image.frombytes("RGBA",size,target.read(components=4,alignment=1)).transpose(Image.FLIP_TOP_BOTTOM)
    image=image.resize((1100,563),Image.LANCZOS)
    path.parent.mkdir(parents=True,exist_ok=True)
    image.save(path,quality=95,method=6,alpha_quality=100)
    print(path,len(mesh.vertices),"vertices",image.getbbox())

if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("output",type=Path)
    cli.add_argument("--preview",action="store_true")
    args=cli.parse_args()
    render(args.output,args.preview)
