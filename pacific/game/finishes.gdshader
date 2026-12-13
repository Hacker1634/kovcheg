shader_type spatial;
// Use the original per-vertex pigment and baked recess shadows. The UV
// scale of the houses is 0.63 repeats/metre on all three projection planes.
uniform sampler2D stone:source_color,repeat_enable,filter_linear_mipmap_anisotropic;
uniform sampler2D pits:hint_normal,repeat_enable,filter_linear_mipmap_anisotropic;
uniform sampler2D aggregate:repeat_enable,filter_linear_mipmap;
uniform sampler2D grain:source_color,repeat_enable,filter_linear_mipmap_anisotropic;
uniform sampler2D fibres:hint_normal,repeat_enable,filter_linear_mipmap_anisotropic;
uniform sampler2D polish:repeat_enable,filter_linear_mipmap;
uniform bool interior=false;
uniform bool diner=false;
uniform vec3 pigment:source_color=vec3(1.);
varying float timber;
void vertex(){
    // Siding, painted trim and hardwood stay distinct from the grey
    // driveway, foundation blocks and plaster. Avoid a pixel-dependent
    // branch through texture gradients in grazing views.
    float sat=max(COLOR.r,max(COLOR.g,COLOR.b))-min(COLOR.r,min(COLOR.g,COLOR.b));
    float warm=smoothstep(.04,.137,COLOR.r-COLOR.b);
    float floor_board=smoothstep(.55,.95,abs(NORMAL.y))*warm;
    float deck=smoothstep(1.34,1.52,VERTEX.y);
    timber=interior ? max(floor_board,warm*(1.-smoothstep(.31,.62,COLOR.b))) :
        max(deck*.92,smoothstep(.12,.34,sat));
    if(diner)timber=0.;
}
void fragment(){
    vec2 p=UV*(diner?1.32:1.04);
    // Keep the gradients continuous across material boundaries. A pure
    // timber or plaster pixel only needs one set of texture lookups.
    vec2 st=UV*vec2(.89,1.26);
    vec2 dx=dFdx(p), dy=dFdy(p);
    vec2 sx=dFdx(st), sy=dFdy(st);
    vec3 dye=diner?pigment:COLOR.rgb;
    vec3 n=vec3(0.);
    float rough=0.,ao=0.,stone_tone=0.,grain_tone=0.;
    if(timber<1.){
        vec3 chips=textureGrad(stone,p,dx,dy).rgb;
        vec3 s=textureGrad(aggregate,p,dx,dy).rgb;
        n=textureGrad(pits,p,dx,dy).rgb;
        rough=.58+.33*s.g;
        ao=.57+.43*s.r;
        stone_tone=clamp(.17+1.23*dot(chips,vec3(.31,.48,.21)),.44,1.22);
    }
    if(timber>0.){
        vec3 rings=textureGrad(grain,st,sx,sy).rgb;
        vec3 arm=textureGrad(polish,st,sx,sy).rgb;
        grain_tone=clamp(.603+2.18*rings.r+1.85*rings.g,.58,1.24);
        rough=mix(rough,.355+.432*arm.g,timber);
        ao=mix(ao,.66+.34*arm.r,timber);
        n=mix(n,textureGrad(fibres,st,sx,sy).rgb,timber);
    }
    ALBEDO=dye*mix(stone_tone,grain_tone,timber)*(OUTPUT_IS_SRGB?.85:1.);
    ROUGHNESS=rough;
    SPECULAR=.265;
    AO=ao;
    NORMAL_MAP=n;
    NORMAL_MAP_DEPTH=mix(diner?.51:.43,.64,timber);
}
