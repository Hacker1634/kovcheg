shader_type canvas_item;
render_mode unshaded;
uniform vec3 field;
uniform vec3 goal;
uniform vec2 player;
uniform vec2 look;
uniform sampler2D homes : source_color, filter_linear;
uniform bool training;
uniform bool danger;

float box(vec2 p, vec2 extent){
    vec2 d=abs(p)-extent;
    return length(max(d,0.))+min(max(d.x,d.y),0.);
}
float edge(float d, float half_width){
    return 1.-smoothstep(half_width,half_width+.32,abs(d));
}
void fragment(){
    vec2 v=(UV-.5)*184.;
    float frame=box(v,vec2(83.1))-8.4;
    vec2 p=v+vec2(0.,-47.);
    float main=box(p-vec2(.24,-20.63),vec2(8.08,54.63));
    float cross_st=box(p-vec2(0.,-30.), vec2(52.,5.67));
    float road=min(main,cross_st);
    float curb=step(-1.6,main)*(1.-step(0.,main))*step(.05,cross_st);
    vec3 col=vec3(.052,.109,.147);
    vec2 blocks=mod(vec2(abs(p.x)-7.,p.y+23.),vec2(13.5,13.))-vec2(6.75,6.5);
    float house=box(blocks,vec2(5.,4.38));
    col+=.048*(1.-smoothstep(-.1,.2,house))+.038*edge(house,.06);
    col=mix(col,vec3(.237,.309,.349)+.068*curb,1.-smoothstep(-.3,0.,road));
    col+=.17*edge(road,.03);
    if(road<0. && abs(p.x)<5.2 && abs(p.y+30.)>6. && fract(p.y*.34)>.48)col+=vec3(.32,.23,.04)*edge(p.x,.07);
    if(box(p-vec2(6.88,-18.34),vec2(1.2,2.52))<.0)col=vec3(.6,.32,.2);
    if(p.y> -75.26 && p.y< -62.14 && abs(p.x)<(p.y> -71.22?9.92:11.28))col=vec3(.29,.38,.43);
    if(p.y< -76.)col=vec3(.029,.157,.23)+.019*sin(p.y*.82+p.x*.15);
    vec4 lots=texture(homes,UV);
    col=mix(col,lots.rgb,lots.a);
    float beacon=distance(p,vec2(4.,-114.));
    col=mix(col,vec3(.32,1.,.83),max(1.-smoothstep(1.1,2.1,beacon),edge(beacon-3.5,.56)));
    float d=distance(p,field.xy)-field.z;
    if(training){
    float target=distance(p,goal.xy)-goal.z;
    col=mix(col,vec3(.17,.34,.82),.45*smoothstep(-.3,.12,d));
    col=mix(col,vec3(.27,.75,1.),edge(d,.14));
    col=mix(col,vec3(.18,.95,.73),.15*(1.-smoothstep(-.25,.04,target))+.82*edge(target,.16));
    }
    vec2 offset=p-player;
    float x=abs(dot(offset,vec2(-look.y,look.x)));
    float y=dot(offset,look);
    if(x<y*.6)col=mix(col,vec3(.97,.98,1.),.29*(1.-smoothstep(.0,13.,length(offset))));
    float arrow=max(x+.46*y-3.45,-2.36-x*.44-y);
    col=mix(col,vec3(.02,.05,.09),1.-smoothstep(.45,.86,arrow));
    col=mix(col,vec3(1.),1.-smoothstep(-.15,.22,arrow));
    col=mix(col,danger?vec3(1.,.42,.25):vec3(.65,.773,.83),edge(frame+.46,.12)*.77);
    COLOR=vec4(col,.955*(1.-smoothstep(-.24,.12,frame)));
}
