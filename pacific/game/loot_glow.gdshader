shader_type spatial;
render_mode cull_disabled, unshaded, depth_draw_never, shadows_disabled;
uniform vec3 tint : source_color;
void fragment(){
    vec2 delta = UV*2.-1.;
    float d = length(delta);
    float core=1.-smoothstep(.06,.91,d);
    float arc=1.-smoothstep(.013,.035,abs(d-.71));
    float sweep=.5+.5*cos(atan(delta.y,delta.x)*2.-TIME*2.6);
    ALBEDO=tint*(1.28+arc*.95)+arc*vec3(.27);
    ALPHA=core*core*.62+arc*(.26+.54*sweep);
}
