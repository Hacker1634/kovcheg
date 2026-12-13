shader_type spatial;
render_mode cull_disabled;
// The curved fronds are opaque geometry. An alpha test would prevent
// early depth rejection in both the sun pass and the main pass.
void vertex(){
    float phase=TIME*1.3+dot(MODEL_MATRIX[3].xz,vec2(.52,.92))+VERTEX.x*.95;
    float bend=clamp(length(VERTEX.xz)*.20,0.,1.);
    VERTEX.xz+=bend*vec2(.064*sin(phase),.041*cos(phase*1.22));
}
void fragment(){
    vec3 c=COLOR.rgb;
    float spine=abs(UV.x-.5);
    float fibre=sin(spine*124.+UV.y*4.)*.044+sin(spine*47.+1.2)*.049;
    float rib=1.-smoothstep(.0,.049,spine);
    float rim=smoothstep(.354,.502,spine);
    c*=mix(vec3(.42,.71,.67),vec3(.85,1.1,1.02),UV.y);
    c*=.93+fibre+rib*.49+.16*rim;
    c+=vec3(.041,.022,.005)*smoothstep(.88,.998,UV.y);
    ALBEDO=c;
    EMISSION=c*.042;
    BACKLIGHT=c*vec3(.46,.51,.28);
    ROUGHNESS=.71;
    SPECULAR=.21;
}
