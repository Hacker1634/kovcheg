shader_type spatial;
render_mode unshaded, cull_disabled;
varying vec3 world;
uniform sampler2D crags : source_color, repeat_enable,filter_linear_mipmap;
void vertex(){ world=VERTEX; }
void fragment(){
    vec2 p=world.xy+vec2(.21*world.z,.0);
    float soil=texture(crags,p*.025).r;
    float scrub=texture(crags,p*.009).r;
    float shade=dot(NORMAL,normalize(vec3(.84,.34,.15)));
    ALBEDO=mix(vec3(.066,.075,.059),vec3(.242,.169,.103),smoothstep(.19,.42,scrub+soil+.025*shade));
    ALBEDO=ALBEDO*(.73+.27*shade)*(.48+soil*3.1);
}
