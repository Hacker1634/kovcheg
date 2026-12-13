shader_type spatial;
// Shared tangent-space material. Both palm hulls and the crown mesh use UVs
// unwrapped along each branch, including the split on the back of the trunk.
uniform sampler2D skin:source_color,repeat_enable,filter_linear_mipmap_anisotropic;
uniform sampler2D bumps:hint_normal,repeat_enable,filter_linear_mipmap_anisotropic;
uniform sampler2D channels:repeat_enable,filter_linear_mipmap_anisotropic;
uniform bool palm=true;
varying float height;
void vertex(){
    height=VERTEX.y;
}
void fragment(){
    vec2 p = palm ? UV : UV * vec2(2.,2.05);
    vec3 paint = texture(skin,p).rgb;
    vec3 mask = texture(channels,p).rgb;
    vec3 n=texture(bumps,p).rgb;
    float foot = smoothstep(-.03,.86,height);
    vec3 tint = palm ? vec3(.96,.85,.77) : mix(vec3(.76,.80,.83),COLOR.rgb*vec3(3.2,5.1,7.3),.47);
    vec3 grain = texture(skin,p*vec2(.427,.294)+.36).rgb;
    ALBEDO=paint*tint*(.85+.61*grain)*mix(vec3(.49,.45,.36),vec3(1.),foot);
    AO=mix(.26,1.,mask.r);
    ROUGHNESS=clamp(.24+.67*mask.g,.63,.95);
    SPECULAR=.26;
    NORMAL_MAP=n;
    NORMAL_MAP_DEPTH=palm ? 1.12 : .92;
}
