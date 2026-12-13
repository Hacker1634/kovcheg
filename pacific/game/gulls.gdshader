shader_type spatial;
render_mode cull_disabled;
void vertex(){
    float phase=UV.y*6.28318;
    float glide=TIME*(.27+.11*UV.y)+phase;
    float beat=sin(TIME*(9.1+2.0*UV.y)+phase)*smoothstep(.2,.8,sin(glide*2.7));
    VERTEX.x+=cos(glide)*1.8;
    VERTEX.z+=sin(glide)*4.2;
    VERTEX.y+=.53*sin(glide*1.7)+UV.x*beat*.32;
}
void fragment(){
    ALBEDO=COLOR.rgb;
    ROUGHNESS=.86;
    if(!FRONT_FACING)NORMAL=-NORMAL;
}
