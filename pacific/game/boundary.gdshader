shader_type spatial;
render_mode cull_disabled, unshaded, depth_draw_never, shadows_disabled, fog_disabled;

uniform bool destination = false;
uniform float radius = 1.;
varying vec3 world;
varying float height;

void vertex(){
    world = (MODEL_MATRIX * vec4(VERTEX, 1.)).xyz;
    float s = -world.z;
    float ground = -0.125*(min(s,25.) + max(0.,s-35.));
    float path = smoothstep(4.895,5.2,abs(world.x))*smoothstep(4.92,5.21,abs(world.z+30.));
    if(s>76.){
        path = 0.;
        ground = -8.25 + .60*clamp(s-98.,0.,4.);
        float d = abs(s-114.);
        if(d<=8.)ground += 3.6 * (d<1.8?clamp((19.-abs(world.x))/6.,0.,1.):step(abs(world.x),13.));
        if(d<=5. && world.x<=7.)ground += 3.6 * (d<1.6?clamp((world.x+12.)/5.,0.,1.):step(-7.,world.x));
    }
    height = world.y - ground - 0.154*path;
}
void fragment(){
    float h = max(0.,height);
    float lane = UV.x * round(6.283185*radius/1.6);
    float fall = smoothstep(-.16,0.,height);
    if(destination){
        float band = abs(h - .091);
        float ticks = smoothstep(.405,.445,abs(fract(lane)-.5));
        float bar = (1.-smoothstep(.015,.044,band)) + ticks*(1.-smoothstep(.1,.31,h));
        ALBEDO = vec3(.15,1.9,1.3)+bar*.85;
        ALPHA = fall * min(1., bar + exp(-4.3*h)*(.36+.14*sin(TIME*3.)));
    } else {
        float t = TIME*1.6;
        float front = exp(-12.*abs(fract(h*.27-t*.21)-.5));
        float ribs = pow(.5+.5*cos(lane*6.283185+t+h*.28),18.);
        float arc = sin(world.x*.97+world.z*.64+t)+sin(world.z*1.7-t*.85)*.35;
        float wave = exp(-11.*abs(h-.59-arc*.17));
        float foot = exp(-h*4.);
        ALBEDO = mix(vec3(.024,.19,.95),vec3(.08,1.11,2.),.38+arc*.16+front*.27);
        ALBEDO += vec3(.58,1.,1.)*(foot + wave*.45);
        ALPHA = min(.94,(.215 + ribs*.16 + front*.195 + foot*.79 + wave*.39)*fall*(1.-smoothstep(2.,11.,h)));
    }
}
