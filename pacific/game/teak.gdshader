shader_type spatial;
uniform sampler2D fibres:source_color,repeat_enable,filter_linear_mipmap_anisotropic;
uniform sampler2D bumps:hint_normal,repeat_enable,filter_linear_mipmap_anisotropic;
varying vec2 board;
varying vec3 world;
void vertex(){
    world=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;
    board=(world.z > -102. && world.z < -76. && (world.z > -90. || world.z < -98.)) ? world.zx : world.xz;
    board.y+=world.y;
}
void fragment(){
    vec2 p=board*vec2(.195,.62);
    float tone=dot(texture(fibres,p).rgb,vec3(2.45,1.63,.69));
    float ao=1.;
    if(world.z< -102.){
        vec2 hull=abs(world.xz+vec2(0.,114.));
        vec2 gap=hull-(world.y< -4.?vec2(13.,8.):vec2(7.,5.));
        if(world.y<1.3)ao=.71+.29*smoothstep(.03,1.46,length(max(gap,vec2(0.))));
    }
    ALBEDO=COLOR.rgb*clamp(.555+tone,.55,1.2)*ao;
    NORMAL_MAP=texture(bumps,p).xyz;
    NORMAL_MAP_DEPTH=.47;
    ROUGHNESS=.52+.17*clamp(tone,.0,1.);
    SPECULAR=.31;
}
