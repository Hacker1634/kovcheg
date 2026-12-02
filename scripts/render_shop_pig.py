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
pink=mat("#ff9190",.59,3)
cheek=mat("#ef7a82",.58,3)
nose=mat("#ff9a99",.54,3)
hoof=mat("#905963",.70,3)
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

def foreleg():
    """A rounded ankle and two separate toes with a visible cloven groove."""
    paw = Mesh()
    box(paw, (0, .018, -.086), (.527, .548, .805), pink, bevel=.104)
    box(paw, (0, -.024, .274), (.496, .445, .243), hoof, bevel=.094)
    for side in (-1, 1):
        toe = Mesh()
        toe_color = mat("#8c5760", .70, 3)
        box(toe, (0, 0, 0), (.243, .336, .248), toe_color, bevel=.081)
        transform(paw, toe, np.array((side*.132, -.050, .405)),
                  yaw=side*.044, roll=side*.036)
    return paw


def pig(mesh):
    o = Mesh()
    box(o, (0, -.08, -.06), (1.60, 1.30, 1.41), pink, bevel=.099)
    for side in (-1, 1):
        cx = side*.485
        box(o, (cx, -.013, .650), (.414, .286, .050), cheek, bevel=.020)
        box(o, (cx, -.018, .684), (.389, .253, .034), mat("#fff6ef", .56), bevel=.012)
        eye_x = cx + side*.061 + .020
        iris = mat("#402635", .42)
        box(o, (eye_x, -.028, .716), (.240, .243, .048), iris, bevel=.021)
        ellipsoid(o, (eye_x-.044, .030, .744), (.039, .049, .008),
                  mat("#fff9f3", .42), sides=16, rows=10)
        ellipsoid(o, (eye_x+.036, -.062, .743), (.018, .019, .008),
                  mat("#dfa4a6", .58), sides=12, rows=8)
        ellipsoid(o, (side*.585, -.245, .653), (.127, .052, .017),
                  mat("#ef7d87", .77), sides=20, rows=12)
        box(o, (side*.813, -.079, .252), (.026, .275, .13), cheek, bevel=.020)

    box(o, (0, -.469, .775), (.743, .419, .508), nose, bevel=.077)
    for x in (-.173, .173):
        box(o, (x, -.478, 1.033), (.124, .094, .021), mat("#aa565b", .78), bevel=.009)

    smile = [(-.39, -.606, .658), (-.30, -.654, .657),
             (0, -.695, .658), (.30, -.654, .657), (.39, -.606, .658)]
    tube(o, smile, .013, mat("#b36a70", .80), 9)
    trim=[(-.074,.379,0,.736,.562),(-.081,.392,0,.849,.680),(-.086,.490,0,.958,.748),
        (-.080,.662,0,.963,.755),(-.070,.786,-.016,.867,.703),(-.062,.806,-.016,.790,.654)]
    loft(o,trim,wool,power=.42,waves=.024)
    cap=[(-.052,.681,-.04,.775,.630),(-.071,.81,-.078,.802,.638),(-.110,1.036,-.10,.772,.621),
        (-.056,1.25,-.145,.643,.540),(.098,1.48,-.197,.48,.431),(.31,1.652,-.18,.36,.351),
        (.513,1.629,-.108,.325,.31),(.788,1.526,-.001,.274,.261),(.982,1.413,.045,.201,.207),
        (1.121,1.359,.055,.129,.15),(1.191,1.341,.087,.014,.025)]
    cap=[(x,.70+(y-.70)*.85,z,r,depth) for x,y,z,r,depth in cap]
    loft(o,cap,red,sides=36,power=.54,waves=.035,bend=True)
    pom=Mesh()
    box(pom,(0,0,0),(.514,.51,.521),wool,bevel=.128)
    transform(o,pom,np.array((1.205,1.287,.073)),.28,-.38,.22)
    paw = foreleg()
    for side in (-1, 1):
        offset = np.array((side*1.005, -.753 if side < 0 else -.543,
                           .860 if side < 0 else .333))
        transform(o, paw, offset, side*.14, side*.095, .31)
    transform(mesh,o,pixel(503,193,.44),-.51,-.14,.033)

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
            under_paw = .72 * max(0., 1 - abs(x - 365) / 83) ** .65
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
                        (285,266,.46,.34,.23,.49),(417,284,.68,.31,.11,.44),
                        (502,285,.58,.35,.13,.51),(666,284,.61,.41,.13,.50),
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
