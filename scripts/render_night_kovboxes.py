"""Render the station banner from game meshes in a night clearing."""
import argparse
from array import array
from math import cos, radians, sin, tan, tau
import os
from pathlib import Path
from random import Random

import moderngl as gl
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from build_custom_models import Mesh, ellipsoid, lathe, material, norm, tube
from render_station_banners import load_box

SPOT = (-1.25, 6.6, 2.4)
AIM = (0, .35, -.15)
BULBS = ("#ffa349", "#ff687f", "#67d2ff", "#9dffd6", "#c79cff")

VERTEX = """#version 330
in vec3 position, normal, pigment, emission;
in vec3 surface;
uniform mat4 viewProjection, lightProjection;
uniform vec3 center;
uniform float angle, size;
out vec3 p, n, base, emit, props, modelPoint;
out vec4 lightClip;
void main(){
    float c=cos(angle), s=sin(angle);
    mat3 rotation=mat3(c,0.,-s,0.,1.,0.,s,0.,c);
    modelPoint=position;
    p=rotation*position*size+center;
    n=rotation*normal;
    base=pigment;emit=emission;props=surface;
    lightClip=lightProjection*vec4(p,1.);
    gl_Position=viewProjection*vec4(p,1.);
}
"""
SHADOW_VERTEX = """#version 330
in vec3 position;
uniform mat4 lightProjection;
uniform vec3 center;
uniform float angle,size;
void main(){
    float c=cos(angle), s=sin(angle);
    vec3 p=mat3(c,0.,-s,0.,1.,0.,s,0.,c)*position*size+center;
    gl_Position=lightProjection*vec4(p,1.);
}
"""
FRAGMENT = """#version 330
in vec3 p,n,base,emit,props,modelPoint;
in vec4 lightClip;
uniform vec3 eye,spot,aim;
uniform vec3 inner;
uniform sampler2D shadows;
uniform vec4 lights[48];
uniform vec3 tints[48];
uniform int lightCount;
uniform float keyPower, coneOuter, panelOffset, mist;
out vec4 ink;

const vec2 taps[16]=vec2[](vec2(-.94,-.34),vec2(.35,-.73),vec2(.01,.17),vec2(-.28,.86),
 vec2(.93,.39),vec2(-.53,.61),vec2(.61,.01),vec2(-.19,-.28),vec2(.23,.94),vec2(.72,-.53),
 vec2(-.68,-.68),vec2(.07,-.98),vec2(-.9,.13),vec2(.56,.56),vec2(-.3,.33),vec2(.34,-.16));
vec3 linearLight(vec3 x){ return pow(max(vec3(0.),x),vec3(2.2)); }
float noise(vec3 p){
 vec3 i=floor(p), f=fract(p); f=f*f*(3.-2.*f);
 vec4 d=vec4(0.,1.,57.,58.)+dot(i,vec3(1.,57.,137.));
 vec4 a=fract(sin(d)*43758.5453), b=fract(sin(d+137.)*43758.5453);
 vec4 c=mix(a,b,f.z);
 return mix(mix(c.x,c.y,f.x),mix(c.z,c.w,f.x),f.y);
}
float visibility(float facing){
 vec3 uv=lightClip.xyz/lightClip.w*.5+.5;
 if(any(lessThan(uv,vec3(0.))) || any(greaterThan(uv,vec3(1.))))return 1.;
 float bias=.00020+.00052*(1.-facing);
 float blur=.0037+.0019*clamp(p.y*.35,0.,1.);
 float value=0.;
 for(int i=0;i<16;i++){
   float z=texture(shadows,uv.xy+taps[i]*blur).r;
   value+=smoothstep(-.00029,.00020,z-uv.z+bias);
 }
 return value/16.;
}
vec3 incident(vec3 albedo,vec3 normal,vec3 view,vec3 dir,vec3 irradiance,float rough,float metal){
 float ndl=max(0.,dot(normal,dir)), ndv=max(.002,dot(normal,view));
 vec3 h=normalize(dir+view);
 float ndh=max(0.,dot(normal,h)), vdh=max(0.,dot(view,h));
 float a=rough*rough; float a2=a*a;
 float d=a2/(3.14159265*pow(ndh*ndh*(a2-1.)+1.,2.)+.00001);
 float g1=2.*ndl/(ndl+sqrt(a2+(1.-a2)*ndl*ndl)+.0001);
 float g2=2.*ndv/(ndv+sqrt(a2+(1.-a2)*ndv*ndv));
 vec3 f0=mix(vec3(.045),albedo,metal);
 vec3 fresnel=f0+(1.-f0)*pow(1.-vdh,5.);
 return irradiance*((1.-metal)*(1.-fresnel)*albedo*ndl*.3183+fresnel*d*g1*g2/(4.*ndv+.001));
}
void main(){
 vec3 N=normalize(n), V=normalize(eye-p);
 vec3 C=linearLight(base);
 float rough=max(.27,props.x), metal=props.y;
 float materialBits=props.z*255.;
 float cavity=clamp(mod(materialBits,128.)/127.,.17,1.);
 float granules=noise(p*108.)*.42+noise(p*44.)*.58;
 if(inner.r==0.){
   C*=.85+.22*granules;
   rough=clamp(rough*(.82+.29*granules),.27,1.);
 }
 vec3 delta=spot-p;
 float distanceSq=dot(delta,delta);
 vec3 source=normalize(delta);
 float cone=smoothstep(coneOuter,.985,dot(-source,normalize(aim-spot)));
 cone=pow(cone,1.58);
 float shadow=visibility(max(0.,dot(N,source)));
 vec3 illumination=vec3(.79,.89,1.)*keyPower*cone*(.94+.06*shadow)/distanceSq;
 illumination*=.16+.84*shadow;
 vec3 rgb=incident(C,N,V,source,illumination,rough,metal);
 float sky=max(0.,N.y*.53+.47);
 vec3 ambient=vec3(.024,.041,.092)*sky+vec3(.007,.009,.019);
 rgb+=C*ambient*cavity;
 vec3 haloRim=normalize(vec3(.64,.62,-.69));
 rgb+=incident(C,N,V,haloRim,vec3(.018,.04,.12),max(.4,rough),metal)*cavity;
 rgb+=linearLight(emit)*1.12;
 for(int i=0;i<lightCount;i++){
   vec3 range=lights[i].xyz-p;
   float l2=dot(range,range);
   float cutoff=1.-smoothstep(lights[i].w*.13,lights[i].w,l2);
   if(cutoff<.002)continue;
   vec3 dir=range*inversesqrt(max(.002,l2));
   vec3 radiance=tints[i]*cutoff/(l2+.094);
   rgb+=incident(C,N,V,dir,radiance,rough,metal);
   // A narrow wrap approximates diffusion in the snow and needles.
   rgb+=C*radiance*.038*max(.0,dot(N,dir)*.67+.27);
 }
 if(inner.r>0.){
   vec3 q=modelPoint-vec3(0.,panelOffset,0.);
   vec3 a=abs(q);
   vec3 axis=a.x>=max(a.y,a.z)?vec3(1,0,0):a.y>=a.z?vec3(0,1,0):vec3(0,0,1);
   float boundary=dot(a,axis);
   vec3 sheet=a*(1.-axis);
   float edge=max(sheet.x,max(sheet.y,sheet.z));
   float backed=(1.-smoothstep(1.07,1.16,boundary))*(1.-.7*smoothstep(.76,1.02,edge));
   float foliage=smoothstep(.022,.14,C.g-C.r)*smoothstep(.028,.16,C.g-C.b);
   float colored=smoothstep(.10,.29,max(C.r,max(C.g,C.b))-min(C.r,min(C.g,C.b)));
   float facing=max(0.,dot(N,V));
   float innerPlate=1.-smoothstep(.67,.92,edge);
   float rim=smoothstep(.68,.77,edge)*(1.-smoothstep(.8,.90,edge));
   float uneven=.83+.17*noise(modelPoint*9.)+.07*sin(q.y*4.+q.z*2.);
   vec3 color=mix(inner,sqrt(C),.17);
   float amount=backed*(1.-foliage)*(.48+.52*colored)*(1.-.30*pow(1.-facing,2.));
   rgb+=color*amount*(.085+.49*innerPlate+rim*.12)*uneven;
   rgb+=incident(C,N,V,source,vec3(.13,.21,.33)*cone*shadow,.30,.32)*backed;
 }
 float depth=length(p-eye);
 float haze=1.-exp(-max(0.,depth-7.5)*.043);
 haze*=mist;
 float beam=exp(-dot((p.xz-vec2(-.32,.08))*vec2(.52,.46),(p.xz-vec2(-.32,.08))*vec2(.52,.46)));
 rgb=mix(rgb,vec3(.007,.014,.032),haze);
 rgb+=vec3(.043,.061,.099)*beam*smoothstep(.3,4.,p.y)*.62;
 ink=vec4(rgb,1.);
}
"""

FILM_VERTEX = """#version 330
out vec2 uv;
void main(){
 vec2 p=vec2((gl_VertexID<<1)&2,gl_VertexID&2);
 uv=p;gl_Position=vec4(p*2.-1.,0.,1.);
}
"""
FILM = """#version 330
in vec2 uv;
uniform sampler2D hdr;
uniform vec2 pixel;
uniform float exposure;
out vec4 film;
vec3 highlight(vec3 c){return c*smoothstep(.25,1.1,max(c.r,max(c.g,c.b)));}
vec3 sampleGlare(vec2 radius){
 vec3 glow=vec3(0.);
 for(int i=0;i<8;i++){
   float a=float(i)*.785398;
   glow+=highlight(texture(hdr,uv+vec2(cos(a),sin(a))*radius).rgb);
 }
 return glow*.125;
}
void main(){
 vec4 raw=texture(hdr,uv);
 vec2 center=uv-vec2(.5,.53);
 float halo=exp(-pow(center.x/.36,2.)-pow(center.y/.60,2.));
 vec3 bg=vec3(.005,.010,.025)+halo*vec3(.005,.012,.026);
 vec3 c=mix(bg,raw.rgb,raw.a);
 c+=sampleGlare(pixel*5.)*.095+sampleGlare(pixel*16.)*.047;
 float beam=exp(-pow((uv.x-.43+.075*uv.y)/(.115+.14*(1.-uv.y)),2.));
 c+=vec3(.017,.027,.049)*beam*smoothstep(.43,1.,uv.y)*.83;
 c*=exposure*(1.-.44*smoothstep(.14,.66,length(center*vec2(1.08,.94))));
 c=c/(1.+c*.81);
 c=pow(max(vec3(0.),c),vec3(1./2.2));
 float grain=fract(sin(dot(gl_FragCoord.xy,vec2(12.9898,78.233)))*43758.5453)-.5;
 film=vec4(clamp(c+grain*.010,0.,1.),1.);
}
"""

def camera(eye, center, aspect, fov):
    eye=np.asarray(eye)
    ahead=np.asarray(norm(np.asarray(center)-eye))
    right=np.asarray(norm(np.cross(ahead,(0,1,0))))
    up=np.cross(right,ahead)
    view=np.eye(4)
    view[:3,:3]=np.vstack((right,up,-ahead))
    view[:3,3]=-view[:3,:3]@eye
    near,far=.25,42.
    d=1./tan(radians(fov)/2.)
    proj=np.array(((d/aspect,0,0,0),(0,d,0,0),(0,0,(far+near)/(near-far),2.*far*near/(near-far)),(0,0,-1,0)))
    return (proj@view).T.astype("f4").tobytes()


def snowy_ground(scene):
    cols,rows=110,87
    snow=material("#c0d0e4",.02,.85)
    def height(x,z):
        distant=1-min(1.,np.exp(-.32*(x*x+z*z)))
        return -.06+distant*(.13*sin(1.3*x+.43*z)*cos(z*.78)+.07*cos(1.66*z-.54*x))
    for j in range(rows):
        z=7-j*.25
        for i in range(cols):
            x=(i-(cols-1)/2)*.24
            y=height(x,z)
            dx=(height(x+.04,z)-height(x-.04,z))/.08
            dz=(height(x,z+.04)-height(x,z-.04))/.08
            k=scene.vertex((x,y,z),norm((-dx,1.,-dz)),snow)
            if i and j:scene.quad(k-cols-1,k-cols,k,k-1)


def spruce(scene,x,z,scale,phase):
    trunk=material("#554437",.03,.86)
    lathe(scene,(x,-.045,z),[(0,.055*scale),(.88*scale,.019*scale)],trunk,10)
    greens=tuple(material(x,.015,.76) for x in ("#183c3c","#225050","#284f47","#32584b"))
    shades=tuple(material(x,.03,.77) for x in ("#b1c6db","#c5d5e5","#bccfe3"))
    for j in range(6):
        base=(.20+j*.137)*scale
        radius=(.367-.050*j)*scale
        peak=(.347-.026*j)*scale
        def foliage(row,i):
            return greens[(i*3+j+row)%len(greens)]
        def caps(row,i):
            return shades[(i//2+j+row//2)%len(shades)]
        lathe(scene,(x,base,z),[(-.036*scale,.22*radius),(0,radius),(.18*peak,.90*radius),
             (.53*peak,.54*radius),(peak,.015)],foliage,17)
        lathe(scene,(x,base+.048*scale,z),[(0,.93*radius),(.15*peak,.865*radius),
             (.54*peak,.46*radius),(.86*peak,.15*radius),(peak,.01)],caps,17)
        if scale<3.2: continue
        for i in range(10):
            a=phase+i*tau/10+j*.52
            c,s=cos(a),sin(a)
            out=radius*(.86+.13*cos(i*2.7+j))
            origin=(x+c*out*.72,base+.036*scale,z+s*out*.72)
            end=(x+c*out*1.12,base-.034*scale,z+s*out*1.12)
            tube(scene,[origin,end],[.048*scale,.009*scale],greens[i%len(greens)],5)
            if i%2==0:
                ellipsoid(scene,(x+c*out*.87,base+.037*scale,z+s*out*.87),
                    (.14*scale,.033*scale,.055*scale),shades[i%3],9,5,yaw=-a)


def decorate(scene,lights,x,z,scale,phase):
    wire=material("#1d2925",.24,.49)
    for j in range(3):
        y=(.30+j*.211)*scale
        radius=(.345-j*.062)*scale
        def path(i):
            a=phase+i*tau/54
            return (x+sin(a)*radius,y-.068*sin(a*3.+j),z+cos(a)*radius)
        pathPoints=[path(i) for i in range(55)]
        tube(scene,pathPoints,.008,wire,6)
        for i in (0,5,10,15,20,25,30,35,40,45,50):
            px,py,pz=path(i)
            if pz<z-.06:continue
            bulb=BULBS[(i//5+2*j+int(phase*3))%5]
            place=(px,py-.028,pz+.014)
            ellipsoid(scene,place,(.026,.041,.026),material(bulb,.05,.22,.93),12,8)
            rgb=tuple((int(bulb[k:k+2],16)/255.)**1.65*.48 for k in (1,3,5))
            lights.append((place,.19,rgb))


def build(media):
    rng=Random(471)
    world=Mesh()
    snowy_ground(world)
    for i in range(26):
        x=rng.uniform(-12,12);z=rng.uniform(-15,-4.8)
        spruce(world,x,z,rng.uniform(1.65,4.0),rng.random()*tau)
    lights=[]
    for x,z,scale,phase in ((-3.1,-.95,3.55,.22),(3.27,-1.85,3.73,.79)):
        spruce(world,x,z,scale,phase)
        decorate(world,lights,x,z,scale,phase)
    drift=material("#c8d8ec",.012,.81)
    for i in range(24):
        x=rng.uniform(-6,6);z=rng.uniform(-4,3.8)
        if abs(x)<2.57 and abs(z)<1.9:continue
        ellipsoid(world,(x,-.055,z),(rng.uniform(.24,.62),.068+rng.random()*.10,
            rng.uniform(.26,.65)),drift,16,8)
    packs=[(world,(0,0,0),0.,1.,(0.,0.,0.),0.)]
    for name,x,z,angle,size,inner,spill in (
       ("ice",-1.13,.24,-.39,.74,(.12,.60,1.),(.18,.65,1.0)),
       ("festive",1.07,-.14,.24,.75,(1.,.185,.14),(1.,.20,.10)),
    ):
        model=load_box(media/"kovboxes"/f"{name}.bin")
        low=min(p[1] for p,_,_ in model.vertices)*size
        packs.append((model,(x,-.045-low,z),angle,size,inner,-.165 if name=="festive" else 0.))
        lights.append(((x,.23,z+.79),1.75,tuple(c*.92 for c in spill)))
        lights.append(((x+(-.78 if x<0 else .78),.25,z+.15),1.52,tuple(c*.48 for c in spill)))
    return packs,lights


def scene_objects(ctx, packs, main, depth):
    objects=[]
    for mesh,center,angle,size,inner,panel in packs:
        buffer=array("f",(value for p,n,m in mesh.vertices for value in
            (*p,*n,*(v/255. for v in m[:3]),*(v/255. for v in m[3:6]),*(v/255. for v in m[6:9]))))
        vbo=ctx.buffer(buffer)
        ibo=ctx.buffer(array("I",mesh.indices))
        target=ctx.vertex_array(main,[(vbo,"3f 3f 3f 3f 3f","position","normal","pigment","emission","surface")],ibo)
        caster=ctx.vertex_array(depth,[(vbo,"3f 48x","position")],ibo)
        objects.append((target,caster,center,angle,size,inner,panel))
    return objects


def render(packs,bulbs,width,height,lighting,supersample):
    settings={
      "midnight":((.20,2.29,8.35),1.18,30.,129.,.850,1.12,1.0),
      "soft-spot":((.13,2.39,8.68),1.17,30.,152.,.816,1.16,1.0),
      "closer":((.70,2.12,7.85),1.10,30.5,122.,.853,1.22,.91),
    }
    eye,center,fov,power,cone,exposure,mist=settings[lighting]
    options={"backend":"egl"}
    if lib:=os.environ.get("KOVBOX_LIBEGL"):options["libegl"]=lib
    ctx=gl.create_standalone_context(**options)
    main=ctx.program(vertex_shader=VERTEX,fragment_shader=FRAGMENT)
    depth=ctx.program(vertex_shader=SHADOW_VERTEX,fragment_shader="#version 330\nvoid main(){}")
    film=ctx.program(vertex_shader=FILM_VERTEX,fragment_shader=FILM)
    filmPlan=ctx.vertex_array(film,[])
    objects=scene_objects(ctx,packs,main,depth)
    lightMatrix=camera(SPOT,AIM,1.,72.)
    main["lightProjection"].write(lightMatrix)
    depth["lightProjection"].write(lightMatrix)
    main["viewProjection"].write(camera(eye,(0,center,0),width/height,fov))
    shadow=ctx.depth_texture((2048,2048))
    shadow.compare_func=""
    shadow.repeat_x=shadow.repeat_y=False
    raster=ctx.framebuffer(depth_attachment=shadow)
    raster.use();raster.clear(depth=1)
    ctx.enable(gl.DEPTH_TEST)
    for _,caster,origin,angle,size,_,_ in objects:
        depth["center"].value=origin;depth["angle"].value=angle;depth["size"].value=size
        caster.render()
    size_px=(width*supersample,height*supersample)
    hdr=ctx.texture(size_px,4,dtype="f2")
    hdr.repeat_x=hdr.repeat_y=False
    frame=ctx.framebuffer(color_attachments=[hdr],depth_attachment=ctx.depth_renderbuffer(size_px))
    frame.use();frame.clear(0,0,0,0,depth=1)
    shadow.use(0);main["shadows"].value=0
    main["eye"].value=eye;main["spot"].value=SPOT;main["aim"].value=AIM
    main["keyPower"].value=power;main["coneOuter"].value=cone;main["mist"].value=mist
    main["lightCount"].value=len(bulbs)
    padding=[((0,0,0),0.,(0,0,0))]*(48-len(bulbs))
    main["lights"].write(array("f",(x for p,r,_ in bulbs+padding for x in (*p,r))))
    main["tints"].write(array("f",(x for _,_,c in bulbs+padding for x in c)))
    for target,_,origin,angle,size,inner,panel in objects:
        main["center"].value=origin;main["angle"].value=angle;main["size"].value=size
        main["inner"].value=inner;main["panelOffset"].value=panel
        target.render()
    frame=ctx.simple_framebuffer((width,height),components=3)
    frame.use();ctx.disable(gl.DEPTH_TEST)
    hdr.use(0);film["hdr"].value=0;film["pixel"].value=(1./size_px[0],1./size_px[1])
    film["exposure"].value=exposure
    if supersample==2: hdr.filter=(gl.LINEAR,gl.LINEAR)
    filmPlan.render(vertices=3)
    pixels=frame.read(components=3,alignment=1)
    ctx.release()
    result=Image.frombytes("RGB",(width,height),pixels).transpose(getattr(Image,"Transpose",Image).FLIP_TOP_BOTTOM).convert("RGBA")
    snow=Image.new("RGBA",result.size)
    pen=ImageDraw.Draw(snow)
    rng=Random(979)
    for i in range(70):
        x,y=rng.random()*width,rng.random()*height
        radius=(rng.uniform(.42,1.55) if i<61 else rng.uniform(1.7,3.9))*width/1440
        alpha=int(rng.uniform(20,103)*(1.-.42*abs(x/width-.5)))
        pen.ellipse((x-radius,y-radius,x+radius,y+radius),fill=(191,223,248,alpha))
    result.alpha_composite(snow.filter(ImageFilter.GaussianBlur(width/2850)))
    return result.convert("RGB")


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("release",type=Path)
    parser.add_argument("output",type=Path)
    parser.add_argument("--lighting",default="midnight",choices=("midnight","soft-spot","closer"))
    parser.add_argument("--width",type=int,default=1440)
    parser.add_argument("--samples",type=int,default=2,choices=(1,2))
    args=parser.parse_args()
    packs,lights=build(args.release/"media")
    result=render(packs,lights,args.width,round(args.width*9/16),args.lighting,args.samples)
    result.save(args.output,quality=95,method=6)
    print(f"{args.output}: {result.width}x{result.height}, {len(lights)} colored lights")


if __name__=="__main__":
    main()
