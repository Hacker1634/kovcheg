shader_type spatial;
render_mode unshaded, cull_disabled, fog_disabled, shadows_disabled;
uniform int pelagic_species;
uniform float deep;
varying vec3 local;
varying vec3 pos;
void vertex(){
    float x=VERTEX.x;
    float z=VERTEX.z;
    float y=VERTEX.y;
    float phase=MODEL_MATRIX[3].x*.24+MODEL_MATRIX[3].z*.66;
    local=VERTEX;
    if(pelagic_species==0) {
        float a=sin(TIME*1.66+phase+x*.58);
        VERTEX.y+=a*(.025+1.04*smoothstep(.65,6.,-x));
        VERTEX.z+=.24*sin(TIME*.76+phase+x*.41)*smoothstep(2.,6.,-x);
        VERTEX.y+=.17*sin(TIME*1.4+phase)*smoothstep(1.,3.2,abs(z));
        NORMAL.x-=.4*a*smoothstep(1.0,6.,-x)*NORMAL.y;
    } else if (pelagic_species==1) {
        VERTEX.z+=.067*sin(TIME*8.6+phase+x*14.)*smoothstep(.0,.42,.12-x);
    } else if (pelagic_species==2) {
        float bend=sin(TIME*2.3+phase-abs(z)*1.12+x*.36);
        VERTEX.y+=1.02*bend*pow(abs(z)*.4,1.8);
        VERTEX.z+=.3*sin(TIME*1.8+phase+x*1.9)*smoothstep(1.,2.85,-x);
        NORMAL.z-=sign(z)*bend*abs(z)*.41*NORMAL.y;
    } else if (pelagic_species==3) {
        float swim=sin(TIME*3.+phase-y*2.4);
        VERTEX.xz*=1.+.15*swim;
        VERTEX.y+=.069*swim;
        VERTEX.x+=.166*sin(y*5.+TIME*2.+phase)*smoothstep(.0,1.4,.28-y);
    } else {
        VERTEX.x+=.044*sin(TIME*1.75+phase+y*2.3+x)*smoothstep(1.7,4.,y);
    }
    pos=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;
}
void fragment(){
    vec3 n=normalize(NORMAL);
    float rim=pow(1.-abs(dot(n,VIEW)),3.);
    vec3 pigment=pow(max(COLOR.rgb,vec3(.00001)),vec3(.4545));
    float sun=clamp(dot(n,vec3(-.25,.84,.48))*.5+.5,0.,1.);
    vec2 q=pos.xz*.87+pos.xy*.64;
    float wave=.35*sin(q.y*8.+TIME*.9)+.4*sin(q.x*4.+q.y*2.-TIME*.72)+.32*sin(q.y*6.-q.x*3.+TIME*.78);
    float caustic=(.2+.65*smoothstep(.53,1.02,wave)+.08*sin(q.x*10.+TIME))*sun*sun;
    vec3 paint=pigment*mix(vec3(.18,.38,.48),vec3(.95,1.10,1.22),sun);
    paint+=vec3(.4,.96,1.)*(caustic*.47*(1.-deep)+rim*(.12+sun*.39));
    paint*=mix(vec3(1.),vec3(.49,.69,1.),deep);
    float haze=smoothstep(4.,31.,-VERTEX.z);
    vec3 water=mix(vec3(.0,.33,.50),vec3(.09,.095,.258),smoothstep(.05,.69,deep));
    paint=mix(paint,water,haze*.88);
    if(pelagic_species==3) {
        paint+=pigment*.43+vec3(.09,.57,.6)*rim;
        paint+=vec3(.3,.51,.51)*smoothstep(.84,1.,sin(TIME*2.7+local.y*10.+pos.z));
    }
    ALBEDO=OUTPUT_IS_SRGB?paint:pow(paint,vec3(2.2));
}
