shader_type canvas_item;
render_mode unshaded;
void fragment() {
    vec2 p=abs(UV*2.-1.);
    vec2 t=p*p;
    float rim=pow(t.x*t.x+t.y*t.y,0.25);
    float h=1.-rim;
    float spec=pow(max(0.,1.-abs(h-.12)),24.);
    float edge=pow(clamp(rim,0.,1.),8.);
    float sheen=spec*.39*pow(abs(sin(p.x*11.+p.y*7.)),21.);
    vec4 c=vec4(.008,.04,.092,.63*edge);
    c=mix(c,vec4(.66,.92,1.,.51),sheen);
    float rx=abs(sin(h*401.));
    float light=sin(9.*p.x+5.*p.y)*.5+.5;
    if(h<.042){
        vec3 surface=vec3(.014,.047,.097)+vec3(.08,.16,.19)*(light+.21*rx);
        if(h>.037)surface=vec3(.2,.52,.62)*(.57+light*.64);
        else if(h>.024)surface*=.16;
        else if(h>.017)surface+=vec3(.35,.52,.6)*light;
        else if(h<.006)surface*=.33;
        if(p.x>.66 && p.x<.783 && h<.019 && h>.003)surface=vec3(.95,.64,.26);
        if(p.y<.083 && h<.024 && h>.014)surface=vec3(.43,.99,.98);
        c=vec4(surface,1.);
    }
    float hood=smoothstep(.57,.91,p.x)*smoothstep(.06,.68,1.-UV.y*2.);
    if(h>=.042){
        c.rgb=mix(c.rgb,vec3(.008,.04,.092),hood);
        c.a=max(c.a,hood*.57);
    }
    COLOR=c;
}
