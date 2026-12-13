shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never, shadows_disabled;
uniform float strength=.6;
void fragment() {
    float d=length(UV*2.-1.);
    ALBEDO=vec3(.014,.009,.023);
    ALPHA=strength*pow(max(0.,1.-d*d),3.);
}
