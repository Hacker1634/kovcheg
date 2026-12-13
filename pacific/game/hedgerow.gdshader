shader_type spatial;
render_mode cull_back, diffuse_burley, specular_schlick_ggx;

// Garden uses planar metre UVs and vertex pigment. The same surface also
// holds the flower heads, leaf cards and the flat turf beneath the shrubs.
uniform sampler2D foliage : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D relief : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
varying vec3 along_u;
varying vec3 along_v;
varying float turf;

void vertex() {
    // Match houses_mesh.Geometry.poly() plane selection. Blender +Y maps
    // to Godot -Z. Reconstruct the UV frame for meshes without tangents.
    vec3 n=abs(NORMAL);
    bool side=n.x>max(n.y,n.z);
    bool top=n.y>max(n.x,n.z);
    along_u=MODELVIEW_NORMAL_MATRIX*(side?vec3(0.,0.,-1.):vec3(1.,0.,0.));
    along_v=MODELVIEW_NORMAL_MATRIX*(top?vec3(0.,0.,-1.):vec3(0.,1.,0.));
    turf=step(.987,n.y)*step(.659*COLOR.g,COLOR.r);
}

void fragment() {
    vec3 dye=COLOR.rgb;
    bool green=dye.g>dye.r*1.07 && dye.g>dye.b*1.34;
    vec2 uv=UV*mix(1.28,2.52,turf);
    vec3 leaf=texture(foliage,uv).rgb;
    vec2 tilt=texture(relief,uv).rg*2.-1.;
    if(green) {
        float shade=clamp(.29+dye.g*2.07,.42,.99);
        vec3 cut=(leaf*vec3(.87,.97,1.11)+vec3(.003,.007,.002))*shade;
        vec3 grass=dye*(.37+leaf.g*1.55);
        ALBEDO=mix(cut,grass,turf);
        BACKLIGHT=ALBEDO*.57;
        EMISSION=ALBEDO*.051;
        ROUGHNESS=mix(.73,.96,turf);
        SPECULAR=.26;
        vec3 delta=tilt.x*along_u+tilt.y*along_v;
        delta-=NORMAL*dot(delta,NORMAL);
        NORMAL=normalize(NORMAL+delta*mix(.83,.45,turf));
    }else{
        // Keep the original rose, ivory and violet pigments. The leaf
        // texture contributes fine relief but never tints the blooms green.
        float petal=clamp(.47+leaf.g*.96,.49,.95);
        ALBEDO=dye*petal;
        BACKLIGHT=ALBEDO*.46;
        EMISSION=ALBEDO*.025;
        NORMAL=normalize(NORMAL+.18*(tilt.x*along_u+tilt.y*along_v));
        ROUGHNESS=.84;
        SPECULAR=.22;
    }
}
