shader_type spatial;
render_mode unshaded, cull_disabled, blend_add, depth_draw_never, shadows_disabled;
uniform vec3 tint:source_color=vec3(.11,.95,.8);
uniform float gain=1.;
void vertex(){
    MODELVIEW_MATRIX=VIEW_MATRIX*mat4(INV_VIEW_MATRIX[0],INV_VIEW_MATRIX[1],INV_VIEW_MATRIX[2],MODEL_MATRIX[3]);
}
void fragment(){
    vec2 p=UV-.5;
    float d=length(p);
    float ray=exp(-abs(p.y)*105.)*(1.-smoothstep(.0,.48,abs(p.x)));
    float halo=exp(-d*11.)+.53*ray+1.9*exp(-d*32.);
    ALBEDO=tint*(1.9+.9*sin(TIME*3.9))*gain;
    ALPHA=clamp(halo,0.,1.)*(1.-smoothstep(.39,.5,d));
}
