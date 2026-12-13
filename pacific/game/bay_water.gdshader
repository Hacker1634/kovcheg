shader_type spatial;
render_mode cull_disabled;
varying vec3 world;
void vertex(){world=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;}
void fragment(){
    float x=world.x;
    float y=world.z;
    float v=.56*sin(y*1.28+sin(x*.68)+TIME*.78)+.43*sin(x*.34-y*2.32-TIME*.85);
    NORMAL=normalize(NORMAL + vec3(.14*v,.105*sin(x*.36+y+TIME*.65),.058*v));
    ALBEDO=vec3(.013,.18,.35)+.037*v;
    ROUGHNESS=.27;
    SPECULAR=.33;
}
