shader_type spatial;
render_mode diffuse_burley, specular_schlick_ggx;

uniform sampler2D skin_map : source_color, filter_linear_mipmap_anisotropic;
uniform sampler2D detail : hint_normal, filter_linear_mipmap_anisotropic;

// A soft cheek bounce keeps the features legible across open sun, shade
// and indoor lighting. Pores and clipped hair share the same UV patch.
void fragment(){
    vec3 dye=texture(skin_map, UV).rgb;
    // The narrow island below the chin uses a lower-contrast response.
    float throat=smoothstep(.884,.902,UV.y);
    float jaw=1.-smoothstep(.901,.978,UV.y);
    dye=mix(dye,mix(dye,vec3(.554,.278,.194),.82)*(.96-.24*jaw),throat);
    float hair=1.0-COLOR.r;
    vec3 fade=mix(dye,vec3(.027,.017,.013),smoothstep(.0,.94,hair));
    vec2 p=vec2(abs(UV.x-.507),UV.y);
    float eyes=1.0-smoothstep(.72,1.1,length((p-vec2(.115,.496))*vec2(17.,44.)));
    float edge=pow(1.0-clamp(dot(NORMAL,VIEW),0.0,1.0),3.);
    ALBEDO=fade*vec3(.94,.99,1.);
    ROUGHNESS=mix(.59+.15*hair,.27,eyes);
    SPECULAR=.29+.18*eyes;
    NORMAL_MAP=texture(detail,UV).rgb;
    NORMAL_MAP_DEPTH=.53*(1.-eyes)*(1.-.86*throat);
    EMISSION=ALBEDO*(1.-.43*throat)*(vec3(.179,.206,.245)+vec3(.06)*eyes)+vec3(.065,.049,.043)*edge;
}
