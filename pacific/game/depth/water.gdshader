shader_type spatial;
render_mode unshaded, cull_disabled, fog_disabled, depth_draw_never, shadows_disabled;
uniform sampler2D random_field : repeat_enable, filter_linear;
uniform float deep;
uniform float way;

float field(vec2 p) {
    vec2 i=floor(p);
    vec2 f=fract(p);
    return texture(random_field,(i+f*f*(3.-2.*f)+.5)/256.).r;
}
float cliff(vec2 uv, float k) {
    float x=uv.x*9.+k;
    float h=.53+.44*(1.-abs(uv.x*2.-1.))-.093*k;
    return h+.21*field(vec2(x,k))+.092*field(vec2(x*3.1,k))+.037*field(vec2(x*14.,k))+.013*field(vec2(x*61.,k));
}
void fragment() {
    vec2 uv=SCREEN_UV;
    float t=TIME*.19;
    float s=1.-smoothstep(.0,.85,deep);
    float ax=uv.x-.43;
    float y=uv.y+.03;
    float head=length(vec2(ax*1.6,y));
    float glow=exp(-2.87*head);
    float x=ax/(.68+y);
    float beam=.41*field(vec2(x*17.,t))+.37*field(vec2(x*42.+t,.41*t))+.22*field(vec2(x*136.,t*.74));
    // Waves on the underside of the surface, in perspective.
    vec2 p=vec2(ax*22.,3.)/(y+.04);
    float ripple=field(p+vec2(.1,t));
    float strip=field(.47*p+vec2(-t,.0)+ripple)+.39*field(1.7*p+vec2(-t,t));
    float lens=pow(max(0.,1.24-abs(strip-.64)*3.1),2.)*.55+.41*ripple;
    float rays=pow(beam,3.)*1.83;
    vec3 surface=vec3(.008,.139,.263)+vec3(.0,.49,.59)*exp(-1.68*y);
    surface+=vec3(.07,.59,.56)*(glow+.72*rays)*(1.-y*.85);
    surface+=vec3(.68,1.,.90)*glow*(.48+rays*1.32);
    surface+=vec3(.48,.78,.70)*(lens-.4)*exp(-12.*y);
    vec3 trench=mix(vec3(.016,.038,.115),vec3(.149,.062,.27),.7+.3*cos(deep*13.));
    trench+=mix(vec3(.00,.38,.54),vec3(.32,.08,.54),deep)*(glow+.34*rays)*exp(-y);
    vec3 sea=mix(trench,surface,s);
    // Distant terraces moving past the viewport at different speeds.
    float fall=.075*sin(way*2.);
    float terrace=smoothstep(-.003,.003,uv.y+fall-cliff(uv,2.1));
    float ledge=smoothstep(-.002,.002,uv.y+fall*1.65-cliff(uv,1.3));
    float close=smoothstep(-.002,.002,uv.y+fall*2.08-cliff(uv,.65));
    sea=mix(sea,vec3(.02,.102,.21)*(.58+s),terrace*.37);
    sea=mix(sea,vec3(.01,.093,.15),ledge*.61);
    sea=mix(sea,vec3(.007,.045,.112),close*.73);
    sea*=1.-.45*smoothstep(.35,.8,length(uv-.5));
    float noise=texture(random_field,(FRAGCOORD.xy+.5)/256.).r-.5;
    sea+=noise*.013;
    sea=max(sea,vec3(.0));
    ALBEDO=OUTPUT_IS_SRGB?sea:pow(sea,vec3(2.2));
}
