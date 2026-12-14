shader_type spatial;
render_mode unshaded, cull_disabled, fog_disabled, depth_draw_never, shadows_disabled;
uniform sampler2D random_field : repeat_enable, filter_linear;
uniform float deep;
uniform float trench_depth=0.0;
uniform float way;
uniform float flow;
uniform float tint_weight;
uniform vec3 hue_dark;
uniform vec3 hue_water;
uniform vec3 hue_sun;

float field(vec2 p) {
    vec2 i=floor(p);
    vec2 f=fract(p);
    return texture(random_field,(i+f*f*(3.-2.*f)+.5)/256.).r;
}
// Nested walls are cross-sections of a vertical canyon. Downward camera
// movement samples successively lower layers, without oscillating the seabed.
vec2 shelf(vec2 uv, float k) {
    vec2 p=vec2(uv.x*3.1+41.*k,uv.y+way*(.008+.009*k));
    p.y*=1.23+.46*k;
    float edge=abs(uv.x-.5)*2.;
    float broad=field(p);
    float rock=field(p*vec2(4.3,5.8)+broad*.78);
    float shard=field(p*vec2(22.,30.)+rock*.73);
    float distance_to_rock=edge+.63*broad+.21*rock+.075*shard-.72-.148*k;
    return vec2(smoothstep(-.004,.003,distance_to_rock),shard*.42+rock*.58);
}
void fragment() {
    vec2 uv=SCREEN_UV;
    float t=TIME*.19;
    float daylight=1.-smoothstep(.01,.49,deep);
    float abyss=smoothstep(.72,.975,deep);
    float ax=uv.x-.43;
    float y=uv.y+.03;
    float head=length(vec2(ax*1.6,y));
    float glow=exp(-2.87*head);
    float x=ax/(.68+y+.03*sin(way*.057));
    float beam=.41*field(vec2(x*17.,t))+.37*field(vec2(x*42.+t,.41*t))+.22*field(vec2(x*136.,t*.74));
    float rays=beam*beam*beam*1.83;
    vec3 surface=vec3(.008,.139,.263)+vec3(.0,.49,.59)*exp(-1.68*y);
    surface+=vec3(.07,.59,.56)*(glow+.72*rays)*(1.-y*.85);
    surface+=vec3(.68,1.,.90)*glow*(.48+rays*1.32);
    if(deep<.2) {
        vec2 p=vec2(ax*22.,3.)/(y+.04+.54*deep);
        float ripple=field(p+vec2(.1,t));
        float strip=field(.47*p+vec2(-t,.0)+ripple)+.39*field(1.7*p+vec2(-t,t));
        float lens=pow(max(0.,1.24-abs(strip-.64)*3.1),2.)*.55+.41*ripple;
        surface+=vec3(.48,.78,.70)*(lens-.4)*exp(-12.*y)*(1.-smoothstep(.0,.20,deep));
    }
    vec3 trench=mix(vec3(.015,.051,.157),vec3(.132,.043,.245),smoothstep(.53,.72,deep));
    trench=mix(trench,vec3(.017,.048,.092),abyss);
    vec3 biolight=mix(vec3(.02,.51,.73),vec3(.51,.16,.76),smoothstep(.47,.71,deep));
    biolight=mix(biolight,vec3(.03,.65,.56),abyss);
    float pool=field(vec2(uv.x*3.6,(uv.y+way*.016)*2.65));
    trench+=biolight*((glow+.35*rays)*exp(-y)+.29*pool*pool);
    vec3 sea=mix(trench,surface,daylight);
    vec2 far_rock=shelf(uv,.16);
    vec2 mid_rock=shelf(uv,1.35);
    vec2 near_rock=shelf(uv,2.4);
    vec3 tint=mix(vec3(.034,.052,.143),vec3(.02,.235,.344),daylight);
    sea=mix(sea,tint*(.48+.92*far_rock.y),far_rock.x*.38);
    sea=mix(sea,tint*(.41+.74*mid_rock.y),mid_rock.x*.67);
    sea=mix(sea,tint*(.24+.47*near_rock.y),near_rock.x*.8);
    // Warm plumes of light in the deepest volcanic section.
    float vent=field(vec2(uv.x*10.,uv.y*1.8+way*.056+t*.16));
    sea+=abyss*near_rock.x*vec3(.76,.255,.075)*smoothstep(.59,.98,vent)*pool;
    sea+=mix(biolight,vec3(.28,.92,.89),daylight)*(.18+.21*flow)*rays*pool;
    if(tint_weight>.001) {
        float exposure=dot(sea,vec3(.18,.59,.23));
        float brightness=clamp(exposure*(1.17+.54*deep)+.08*rays,0.,1.);
        vec3 colors=hue_dark+hue_water*brightness;
        colors=mix(colors,hue_sun,smoothstep(.72,1.52,exposure)*.89);
        colors+=hue_sun*(.145+.11*deep)*rays;
        sea=mix(sea,colors,tint_weight);
    }
    // Deep vents gradually give way to a cold current. Reuse existing wave fields.
    if (trench_depth > .001) {
        float cold=smoothstep(.24,.89,trench_depth);
        vec3 glow_tint=mix(vec3(.91,.18,.06),vec3(.09,.78,.96),cold);
        float plume=smoothstep(.41,.9,vent)*pool;
        sea*=1.-trench_depth*.47;
        sea+=smoothstep(0.,.42,trench_depth)*glow_tint*(plume*.73+.12*rays*pool);
    }
    sea*=1.-.45*smoothstep(.35,.8,length(uv-.5));
    float noise=texture(random_field,(FRAGCOORD.xy+.5)/256.).r-.5;
    sea=max(sea+noise*.013,vec3(.0));
    ALBEDO=OUTPUT_IS_SRGB?sea:pow(sea,vec3(2.2));
}
