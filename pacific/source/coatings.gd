extends SceneTree
## Cache each moving part as a single surface. The source materials are
## constant except for one enamel map. Preserve UVs, hard edges and metalness.
func _initialize():
    var root_model=load("res://art/cache.glb").instantiate()
    var paint=ShaderMaterial.new()
    paint.shader=preload("res://coatings.gdshader")
    for node in root_model.get_children():
        if not node.name in ["Lid","Shell"]:continue
        var mesh=node.mesh
        var st=SurfaceTool.new()
        st.begin(Mesh.PRIMITIVE_TRIANGLES)
        st.set_material(paint)
        for surface in mesh.get_surface_count():
            var a=mesh.surface_get_arrays(surface)
            var mat=mesh.surface_get_material(surface)
            var dye=mat.albedo_color
            if mat.albedo_texture:
                dye.a=0.
                paint.set_shader_parameter("enamel",mat.albedo_texture)
            elif mat.emission_enabled:
                dye.a=.5
            for index in a[Mesh.ARRAY_INDEX]:
                st.set_uv(a[Mesh.ARRAY_TEX_UV][index] if a[Mesh.ARRAY_TEX_UV]!=null else Vector2.ZERO)
                st.set_uv2(Vector2(mat.metallic,mat.roughness))
                st.set_normal(a[Mesh.ARRAY_NORMAL][index])
                st.set_color(dye)
                st.add_vertex(a[Mesh.ARRAY_VERTEX][index])
        st.index()
        var merged=ImporterMesh.new()
        merged.add_surface(Mesh.PRIMITIVE_TRIANGLES,st.commit_to_arrays(),[],{},paint)
        merged.generate_lods(25.,60.,[])
        var baked=merged.get_mesh()
        print(node.name," ",baked.get_faces().size()/3," triangles, ",baked.get_surface_count()," surface")
        if ResourceSaver.save(baked,"res://art/coating_"+str(node.name)+".res",ResourceSaver.FLAG_COMPRESS)!=OK:
            quit(2)
            return
    root_model.free()
    quit()
