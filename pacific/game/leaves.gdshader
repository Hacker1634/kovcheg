shader_type spatial;
render_mode cull_disabled;
uniform sampler2D blades:source_color,filter_linear_mipmap_anisotropic,repeat_disable;
varying float shade;
void vertex(){
    shade=smoothstep(2.4,7.6,VERTEX.y);
    // Keep the stem fixed. Motion is phased in local space and varies by tree.
    float phase=TIME*1.3+dot(MODEL_MATRIX[3].xz,vec2(.52,.92))+VERTEX.x*.95;
    float bend=shade*.47;
    VERTEX.xz+=bend*vec2(.064*sin(phase),.041*cos(phase*1.22));
}
void fragment(){
    vec3 c=COLOR.rgb;
    // Map the folded blades to a photographed leaf on the Island Tree atlas.
    vec2 st=vec2(.002,.006)+vec2(.161,.519)*UV;
    vec4 leaf=texture(blades,st);
    float l=clamp(.65+leaf.g*3.4,.69,1.77);
    c=mix(c*vec3(.69,1.04,.89),leaf.rgb*vec3(1.47,1.87,1.38),.32)*l;
    c+=vec3(.011,.026,.004)*shade;
    ALPHA=leaf.a;
    ALPHA_SCISSOR_THRESHOLD=.38;
    ALBEDO=c;
    EMISSION=c*.181;
    BACKLIGHT=c*vec3(.46,.51,.28);
    ROUGHNESS=.71;
    SPECULAR=.21;
}
