shader_type spatial;
render_mode diffuse_burley, specular_schlick_ggx;

uniform sampler2D diffuse_map : source_color, filter_linear_mipmap_anisotropic;
uniform sampler2D normal_tex : hint_normal, filter_linear_mipmap_anisotropic;
uniform sampler2D metal_rough : filter_linear_mipmap_anisotropic;

uniform vec4 team : source_color = vec4(0.0);
uniform float impact = 0.0;
// Keep the suit readable in shade. The lens and jacket piping share their cyan dye.
void fragment() {
    vec3 dye = texture(diffuse_map, UV).rgb;
    vec2 rm = texture(metal_rough, UV).gb;
    float signal = smoothstep(0.022, 0.145, min(dye.g,dye.b) - dye.r*1.35);
    float warmth = smoothstep(.003,.052,dye.r - dye.b*1.25);
    float textile = (1.0-warmth)*(1.0-signal)*(1.0-smoothstep(.04,.18,dye.g))*(1.0-rm.y);
    vec3 ink = dye * vec3(1.43,2.13,3.0) + vec3(.002,.003,.004);
    ALBEDO = mix(dye,ink,textile);
    ROUGHNESS = clamp(rm.x - .087*textile, .27, .88);
    METALLIC = rm.y;
    NORMAL_MAP = texture(normal_tex, UV).rgb;
    NORMAL_MAP_DEPTH = 1.0+.19*textile;
    float edge = pow(1.0-clamp(dot(NORMAL,VIEW),0.0,1.0),3.0);
    float upper = .5 + .5*NORMAL.y;
    vec3 bounce = mix(vec3(.12,.12,.17),vec3(.39,.50,.66),upper);
    EMISSION = ALBEDO*bounce*(.31+.64*textile+.14*warmth) + (.016+.045*upper)*edge*vec3(.51,.68,.94);
    ALBEDO = mix(ALBEDO,team.rgb*(.25+3.0*dye.g),team.a*textile*.84);
    EMISSION += signal*mix(vec3(.015,.75,.66),team.rgb,team.a);
    EMISSION += team.rgb*team.a*textile*(.075+.27*edge) + vec3(.74,.2,.08)*impact;
}
