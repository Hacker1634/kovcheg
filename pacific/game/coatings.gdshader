shader_type spatial;
render_mode cull_disabled;
uniform sampler2D enamel:source_color,repeat_enable,filter_linear_mipmap_anisotropic;
void fragment(){
    vec3 solid=COLOR.rgb;
    if(!OUTPUT_IS_SRGB)solid=mix(solid/12.92,pow((solid+.055)/1.055,vec3(2.4)),step(vec3(.04045),solid));
    vec3 scuffed=texture(enamel,UV).rgb;
    ALBEDO=mix(scuffed,solid,step(.25,COLOR.a));
    METALLIC=UV2.x;
    ROUGHNESS=UV2.y;
    EMISSION=solid*(COLOR.a>.25 && COLOR.a<.75?2.3:0.);
    if(!FRONT_FACING)NORMAL=-NORMAL;
}
