shader_type spatial;
render_mode cull_back, diffuse_burley, specular_schlick_ggx;
uniform sampler2D gravel : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D patchy : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D norms : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D arm : filter_linear_mipmap_anisotropic, repeat_enable;
uniform bool asphalt = true;
varying vec3 world;
varying vec3 plane;
void vertex(){
    plane = abs(NORMAL);
    world = (MODEL_MATRIX * vec4(VERTEX,1.)).xyz;
}
float rect(float q,float w) {
    float grad = max(.001, .6*fwidth(q));
    return 1.0-smoothstep(w-grad,w+grad,abs(q));
}
float stripe(float q,float half_width) {
    // Measure the continuous phase. Differentiating fract introduces
    // a second bright line in the middle of every gap.
    float grad=max(.001,.6*fwidth(q));
    return 1.-smoothstep(half_width-grad,half_width+grad,abs(fract(q)-.5));
}
void fragment(){
    vec2 p = vec2(world.x,-world.z);
    vec2 uv = p/(asphalt?4.7:2.6);
    if (plane.x>.7) uv = vec2(p.y,world.y)/2.;
    if (plane.z>.7) uv = vec2(p.x,world.y)/2.;
    vec3 n=texture(norms,uv).rgb;
    vec3 color=texture(gravel,uv).rgb;
    vec3 orm=texture(arm,uv).rgb;
    vec3 fine=texture(patchy,mat2(vec2(.73,.68),vec2(-.68,.73))*uv*1.53).rgb;
    if(asphalt){
        float gap = abs(p.y-30.);
        float d = abs(p.x);
        float mark = rect(d-.154,.064)*(1.-rect(gap,8.85));
        float crossing = rect(gap-7.03,1.42)*rect(d,4.91)*stripe((p.x+.1)/.92,.248);
        crossing+=rect(d-6.57,1.18)*rect(gap,4.8)*stripe(p.y/.92,.246);
        float stop = rect(gap-9.16,.154)*rect(d-2.37,2.1)*step(0.,(30.-p.y)*p.x);
        float sides=rect(gap-.146,.065)*step(8.43,d);
        vec3 asphalt_tint=OUTPUT_IS_SRGB?vec3(.59,.59,.63):vec3(.34,.36,.46);
        vec3 base=mix(color,fine,.27)*asphalt_tint;
        base*= (1.0-.17*rect(d-3.78,.021))*(1.-.24*smoothstep(4.23,4.86,d));
        float streak=smoothstep(.15,.43,abs(abs(d-2.3)-.77));
        base*=mix(.85,1.015,streak);
        float wear=clamp(.19+fine.r*3.1+1.23*(n.b-.9),.06,.955);
        wear*=smoothstep(.03,.095,color.r+.042);
        vec3 yellow=OUTPUT_IS_SRGB?vec3(.99,.706,.32):vec3(.98,.409,.013);
        base=mix(base,yellow,max(mark,sides)*wear);
        base=mix(base,vec3(.83,.81,.76),min(1.,crossing+stop)*wear*.91);
        ALBEDO=base;
        ROUGHNESS=clamp(.82*orm.g+.09,.48,.95);
    }else if (abs(p.x)>11.965 && COLOR.b<COLOR.g*.58 && COLOR.g>.15){
        // The olive vertex tint marks garden plots beyond the pavement.
        // Keep the walkable slabs, gutters and cross-street kerbs intact.
        float edge=abs(p.x)-12.24;
        vec2 st=p*vec2(.079,.111);
        float shade=texture(gravel,st).r;
        float grain=texture(patchy,p*.926).r;
        float worn=1.-smoothstep(.02,.44,edge+grain*.19);
        float dry=smoothstep(.15,.43,shade*.58+fine.r*.46+grain*.23);
        vec3 lawn=mix(vec3(.067,.098,.029),vec3(.236,.247,.097),dry);
        lawn*=clamp(.65+color.r*.68+1.16*grain,.62,1.45);
        vec3 ochre=vec3(.245,.184,.127)*(.71+fine.r);
        float flecks=smoothstep(.13,.25,abs(shade-color.g)+grain*.37);
        ALBEDO=mix(lawn,ochre,max(worn*.74,flecks*.38));
        ROUGHNESS=.96;
    }else{
        vec2 d=p-vec2(6.91,18.3);
        d=mat2(vec2(.9962,-.08716),vec2(.08716,.9962))*d;
        d.y*=1.0078;
        float wheels=1.-smoothstep(.055,.455,length((abs(d)-vec2(.82,1.49))*vec2(1.34,.83)));
        float undercar=1.-smoothstep(.0,.79,length(max(abs(d)-vec2(.468,1.75),vec2(0))));
        float base=1.-smoothstep(.025,.4,length(p-vec2(5.65,11.38)));
        float flowerbeds=smoothstep(7.78,8.52,abs(p.x))*(1.-smoothstep(22.8,24.8,p.y));
        ALBEDO=COLOR.rgb*(.29+color*1.09)*(.81+fine*.58)*(1.-.86*wheels)*(1.-.68*undercar)*(1.-.65*base)*(1.-.48*flowerbeds);
        ROUGHNESS=.85;
    }
    NORMAL_MAP=n;
    NORMAL_MAP_DEPTH=asphalt?.94:.62;
    AO=orm.r;
    SPECULAR=.34;
}
