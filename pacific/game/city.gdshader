shader_type spatial;
varying vec3 world;
varying vec3 norm;
void vertex(){
    world=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;
    norm=MODEL_NORMAL_MATRIX*NORMAL;
}
float hash(vec2 p) {
    p=fract(p*vec2(.1031,.11369));
    p+=dot(p,p.yx+19.19);
    return fract((p.x+p.y)*p.x);
}
void fragment(){
    vec2 tangent=normalize(vec2(-norm.z,norm.x)+vec2(.0001));
    vec2 pane=vec2(dot(world.xz,tangent),world.y)/vec2(1.67,3.11);
    vec2 pixel=max(fwidth(pane),vec2(.001));
    vec2 distance_to_frame=abs(fract(pane)-.5);
    vec2 frame=smoothstep(vec2(.454)-pixel*.42,vec2(.454)+pixel*.42,distance_to_frame);
    float visibility=1.-smoothstep(.24,.89,max(pixel.x,pixel.y));
    float glass=hash(floor(pane));
    float band=hash(floor(pane*vec2(.12,.33)));
    float height=smoothstep(-21.,83.,world.y);
    float cloud=.5+.5*sin(pane.y*.62+pane.x*.09+norm.x*3.);
    vec3 sky=mix(vec3(.055,.107,.177),vec3(.35,.52,.67),.11+.54*height+.23*cloud);
    vec3 pane_color=mix(COLOR.rgb*.54,sky,.33);
    pane_color*=.61+.56*band+(glass-.5)*.54*visibility;
    // Glazing near the waterfront reflects the lower, shaded skyline.
    pane_color*=.46+.47*height;
    pane_color=mix(pane_color,vec3(.46,.312,.164),.51*step(.976,glass)*visibility);
    float grid=mix(.16,max(frame.x,frame.y),visibility);
    ALBEDO=mix(pane_color,vec3(.214,.245,.280),grid*.55);
    ROUGHNESS=.31+.23*grid;
    METALLIC=.49;
}
