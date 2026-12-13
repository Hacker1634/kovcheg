shader_type spatial;
render_mode cull_disabled;
uniform vec3 launch=vec3(500.,500.,0.);
varying vec3 world;
void vertex(){world=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;}
float rect_dist(vec2 a,vec2 size){
    vec2 d=abs(a)-size;
    return length(max(d,vec2(0.)))+min(max(d.x,d.y),0.);
}
void fragment(){
    vec2 p=world.xz*vec2(1.,-1.);
    float t=TIME;
    float rip=sin(dot(p,vec2(.73,1.42))+sin(p.x*.62+t*.37)+t*.91);
    float chop=sin(dot(p,vec2(.92,-3.56))-rip-t*.87);
    float crosswave=sin(dot(p,vec2(-2.31,5.75))+chop+t*1.36);
    float v=.56*rip+.26*chop+.18*crosswave;
    vec2 d=p-vec2(2.,114.);
    float hull=length(vec2(d.x*.28,d.y)) - 11.6 - 1.75*(1.-smoothstep(17.,42.,abs(d.x)))*(1.-smoothstep(27.,38.,abs(d.x)));
    hull=max(hull,abs(d.y)-11.56);
    float pier=min(rect_dist(p-vec2(0.,94.),vec2(31.,4.)),rect_dist(p-vec2(0.,83.),vec2(6.,7.)));
    float gap=min(min(hull,pier),p.y-76.);
    float tide=.77+.23*sin(p.y*11.+chop*1.6+t*1.5);
    float shallow=1.-smoothstep(1.,24.,gap+v*1.8);
    vec3 dye=mix(vec3(.012,.173,.322),vec3(.014,.373,.371),shallow);
    float horizon=smoothstep(35.,170.,distance(world,CAMERA_POSITION_WORLD));
    dye=mix(dye,vec3(.025,.20,.374),horizon);
    float shine=smoothstep(.70,.97,v)*(1.-horizon);
    float foam=(1.-smoothstep(.0,.48,abs(gap+.12+v*.45)))*tide;
    float wake=0.;
    if(launch.z>0.){
        vec2 trail=p-launch.xy;
        trail=mix(trail,trail.yx,smoothstep(0.,10.,43.-launch.x));
        float l=length(trail);
        wake=(1.-smoothstep(.07,.53,abs(abs(trail.y)-1.05-.23*trail.x+.23*chop)))*smoothstep(-2.,1.,trail.x)*(1.-smoothstep(3.,14.,l))*launch.z;
    }
    vec3 water=dye*(.9+.16*v)*(.4+.60*smoothstep(-1.,4.,gap+v));
    water+=vec3(.54,.89,.87)*(.27*shine+foam*.61+wake*tide*.74);
    vec3 n=normalize(vec3(.105*v+.043*crosswave,1.,.073*chop+.045*rip));
    NORMAL=normalize(mat3(VIEW_MATRIX)*mix(n,vec3(0.,1.,0.),.92*horizon));
    ALBEDO=water;
    ROUGHNESS=.278+.072*chop+.14*horizon;
    SPECULAR=.42;
}