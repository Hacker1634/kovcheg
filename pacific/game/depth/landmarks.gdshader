shader_type spatial;
render_mode unshaded, cull_disabled, fog_disabled, shadows_disabled, depth_prepass_alpha;
uniform int kind;
uniform float weight=1.;
varying float style;
varying vec3 original;

void vertex() {
    style=UV2.x;
    original=VERTEX;
    if (kind==1) {
        float a=VERTEX.x*.83+TIME*1.215+VERTEX.y*.59;
        VERTEX.x+=(.22*sin(a)+.21*cos(a*.47))*smoothstep(-9.,2.,VERTEX.y);
    } else if (kind==2) {
        VERTEX.y+=.21*sin(TIME*.31);
    } else if (kind==3) {
        float a=TIME*.72+VERTEX.x*.59+VERTEX.y*.45;
        VERTEX.xy+=vec2(.73*sin(a),.44*cos(.77*a));
    } else if (style>5.5 && style<6.5) {
        VERTEX.y+=UV.x*2.7*sin(TIME*.91+VERTEX.z*.4);
    }
}
void fragment() {
    float m=style;
    float alpha=weight;
    vec3 paint=COLOR.rgb;
    vec2 p=UV*2.-1.;
    float d=length(p);
    if(m<.5) {
        vec3 n=normalize(NORMAL);
        float diffuse=.57+.48*abs(dot(n,vec3(-.38,.74,.54)));
        float vein=.036*sin(original.y*23.+sin(original.x*8.6+original.z*3.));
        float facet=sin(TIME*.76+original.y*3.+original.z+sin(original.x*2.5-TIME*.59));
        paint=paint*(diffuse+vein+.14*facet)+vec3(.025,.037,.103);
        float patina=sin(9.7*original.x+6.25*original.y)+cos(original.z*9.1+original.y*9.3);
        paint*=.957+.059*patina;
        if(kind==5) {
            paint=mix(paint,vec3(.18,.059,.235),.16+.2*smoothstep(-1.,1.,-original.y));
            paint+=.066*vec3(1.,.4,.15)*smoothstep(1.34,1.91,patina);
        }
    } else if(m<1.5) {
        float light=.67+.22*cos(original.y*.65+original.x*2.1+TIME*.5);
        paint=paint*light+vec3(.03,.138,.152);
        alpha*=.76;
    } else if(m<2.5) {
        float flicker=.84+.16*sin(TIME*2.6+original.x*4.+original.y*1.8);
        float spike=exp(-abs(p.x*p.y)*106.)*max(0.,1.-d)*.52;
        float core=(1.-smoothstep(.06,.206,d))+.51*exp(-d*3.2);
        paint*=1.24;
        alpha*=clamp((spike+core)*flicker,0.,1.);
    } else if(m<3.5) {
        alpha*=.68*(1.-smoothstep(.29,1.,abs(p.y)));
    } else if(m<4.5) {
        float pulse=.5+.5*sin(TIME*1.86+original.y*2.+original.z);
        float radius=.33+.055*pulse+.035*sin(atan(p.y,p.x)*6.+TIME*1.2);
        float shell=1.-smoothstep(.017,.077,abs(d-radius));
        paint+=vec3(.12,.22,.33)*(1.-smoothstep(.05,.23,d));
        alpha*=min(1.,.51*shell+.41*exp(-d*2.2)+.89*(1.-smoothstep(.0,.194,d)))*(.69+.31*pulse);
    } else if(m<5.5) {
        paint*=1.09+.18*sin(TIME*3.);
    } else if(m<6.5) {
        float mist=1.-smoothstep(.15,.98,abs(p.y));
        alpha*=mist*.71*(1.-UV.x)*(.75+.25*cos(TIME*1.75));
    } else {
        alpha*=max(0.,1.-d)*(.81+.18*sin(TIME*1.6));
        paint+=vec3(.28,.29,.43)*(1.-smoothstep(.08,.51,d));
    }
    if(kind>=4) {
        float veil=1.-smoothstep(-10.,-7.78,original.y);
        alpha*=1.-veil;
    }
    ALBEDO=OUTPUT_IS_SRGB?paint:pow(max(paint,vec3(0.)),vec3(2.2));
    ALPHA=clamp(alpha,0.,1.);
}
