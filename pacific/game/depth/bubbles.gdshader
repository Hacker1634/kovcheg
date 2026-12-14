shader_type spatial;
render_mode unshaded, cull_disabled, fog_disabled, shadows_disabled, depth_draw_never, blend_add;
uniform float flow;
uniform float way;
uniform float frame_ratio;
varying float strength;

void vertex() {
    // Suspended bubbles exist in world space. Passing close to a bubble
    // produces much stronger parallax than a school ten metres behind it.
    vec4 r=INSTANCE_CUSTOM;
    float z=1.25+8.8*r.z*r.z;
    float a=TIME*(.64+.57*r.w)+r.x*50.;
    float radius=.009+.048*r.w*r.w;
    float speed=.22+.51*r.w;
    float h=mod(way+TIME*speed+z*2.*r.y,1.66*z)-.83*z;
    float x=(r.x-.5)*frame_ratio*z*1.28+.09*sin(a)+.045*sin(a*1.67);
    VERTEX.xy*=radius*vec2(1.95,1.91+flow*.67);
    VERTEX+=vec3(x,h,-z);
    strength=(.25+flow*.68)*(.59+.41*r.w);
}
void fragment() {
    vec2 p=2.*UV-1.;
    float d=length(p);
    float ring=smoothstep(.57,.84,d)*(1.-smoothstep(.85,1.,d));
    float specular_spot=1.-smoothstep(.07,.31,length(p+vec2(.34,.48)));
    vec3 pearl=vec3(.18,.65,.95)*(.08+ring*(.62-.32*p.y));
    pearl+=vec3(.76,1.,1.)*specular_spot;
    ALBEDO=OUTPUT_IS_SRGB?pearl:pow(pearl,vec3(2.2));
    ALPHA=strength*(1.-smoothstep(.91,1.,d));
}
