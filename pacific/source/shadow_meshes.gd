extends SceneTree
## Bake a shared depth-only mesh for each static prop. One material and no
## surface attributes in the shadow pass. Keep the colour meshes untouched.
const PROPS=["home_blue","home_rose","home_yellow","diner","pickup","barricade","worksign","streetscape","ark_liner","ark_bridge","ark_pier"]
func _initialize():
    for key in PROPS:
        var object=load("res://art/"+key+".glb").instantiate()
        var surface=SurfaceTool.new()
        surface.begin(Mesh.PRIMITIVE_TRIANGLES)
        var before=0
        var after=0
        var cutoff=.014 if key.begins_with("home_") else (.001 if key=="pickup" else .004)
        for part in object.find_children("*","MeshInstance3D",true,false):
            if part.name.begins_with("Inside") or part.name in ["Garden","bridge_glass","gulls"] or part.name.begins_with("detail"):continue
            var t=part.transform
            var parent=part.get_parent()
            while parent and parent!=object:
                if parent is Node3D:t=parent.transform*t
                parent=parent.get_parent()
            for s in part.mesh.get_surface_count():
                var mat=part.mesh.surface_get_material(s)
                if mat and mat is BaseMaterial3D and mat.transparency!=BaseMaterial3D.TRANSPARENCY_DISABLED:continue
                var arr=part.mesh.surface_get_arrays(s)
                var verts:PackedVector3Array=t*arr[Mesh.ARRAY_VERTEX]
                var indices=arr[Mesh.ARRAY_INDEX]
                var n=verts.size() if indices==null else indices.size()
                for i in range(0,n,3):
                    var a=verts[i if indices==null else indices[i]]
                    var b=verts[i+1 if indices==null else indices[i+1]]
                    var c=verts[i+2 if indices==null else indices[i+2]]
                    before+=1
                    if (b-a).cross(c-a).length_squared()<4.*cutoff*cutoff:continue
                    surface.add_vertex(a)
                    surface.add_vertex(b)
                    surface.add_vertex(c)
                    after+=1
        surface.index()
        var mesh=surface.commit()
        var m=StandardMaterial3D.new()
        m.cull_mode=BaseMaterial3D.CULL_DISABLED
        mesh.surface_set_material(0,m)
        var err=ResourceSaver.save(mesh,"res://art/shadow_"+key+".res",ResourceSaver.FLAG_COMPRESS)
        print(key," ",before," -> ",after," ",err)
        object.free()
        if err!=OK:
            quit(2)
            return
    quit()
