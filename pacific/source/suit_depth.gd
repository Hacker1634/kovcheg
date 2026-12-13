extends SceneTree
## Run headless after importing player.glb. Keep the suit's authored LOD
## topology and its original bone order. No animation or skeleton is baked.
const DEPTH="res://art/suit_depth.res"
const DISTANT="res://art/suit_range.res"

func _initialize():
    var model=load("res://art/player.glb").instantiate()
    var body=model.find_children("*","MeshInstance3D",true,false)[0]
    var ok="--range-only" in OS.get_cmdline_user_args() or bake(body.mesh,DEPTH,18748)
    if ok:ok=bake(body.mesh,DISTANT,37498)
    model.free()
    quit(0 if ok else 1)

func indices(lod:Dictionary,count:int)->PackedInt32Array:
    var bytes:PackedByteArray=lod.index_data
    if count>65536:return bytes.to_int32_array()
    var out=PackedInt32Array()
    out.resize(bytes.size()/2)
    for i in out.size():out[i]=bytes.decode_u16(i*2)
    return out

func gather(data:PackedByteArray,order:PackedInt32Array,stride:int,offset:int=0)->PackedByteArray:
    var packed=PackedByteArray()
    for old in order:
        var start=old*stride+offset
        packed.append_array(data.slice(start,start+stride))
    return packed

func bake(source:ArrayMesh,output:String,budget:int)->bool:
    var surface=RenderingServer.mesh_get_surface(source.get_rid(),0)
    var arrays=source.surface_get_arrays(0)
    var count:int=surface.vertex_count
    var stride:int=arrays[Mesh.ARRAY_BONES].size()/count
    if not stride in [4,8] or surface.lods.is_empty():return false
    var best=-1
    var error=INF
    for i in surface.lods.size():
        var size=indices(surface.lods[i],count).size()/3
        if abs(size-budget)<error:
            best=i
            error=abs(size-budget)
    var result=[]
    result.resize(Mesh.ARRAY_MAX)
    var remap={}
    var order=PackedInt32Array()
    var lods={}
    for i in range(best,surface.lods.size()):
        var lod=surface.lods[i]
        var ids=indices(lod,count)
        for j in ids.size():
            var old=ids[j]
            if not remap.has(old):
                remap[old]=order.size()
                order.append(old)
            ids[j]=remap[old]
        if i==best:result[Mesh.ARRAY_INDEX]=ids
        else:lods[lod.edge_length]=ids
    var points=PackedVector3Array()
    var bones=PackedInt32Array()
    var weights=PackedFloat32Array()
    var packed=gather(surface.skin_data,order,stride*4)
    for old in order:
        points.append(arrays[Mesh.ARRAY_VERTEX][old])
        for j in stride:
            bones.append(arrays[Mesh.ARRAY_BONES][old*stride+j])
            weights.append(arrays[Mesh.ARRAY_WEIGHTS][old*stride+j])
    result[Mesh.ARRAY_VERTEX]=points
    result[Mesh.ARRAY_BONES]=bones
    result[Mesh.ARRAY_WEIGHTS]=weights
    var mesh=ArrayMesh.new()
    mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,result,[],lods,
            Mesh.ARRAY_FLAG_USE_8_BONE_WEIGHTS if stride==8 else 0)
    # Float conversion can change a quantized weight by one unit. Copy the
    # exact imported packed channel back after Godot computes the bone bounds.
    var baked=mesh.get("_surfaces")[0]
    if baked.skin_data.size()!=packed.size():return false
    baked.skin_data=packed
    if output==DISTANT:
        # The suit's uncompressed position stream precedes the packed normal
        # and tangent pairs. UVs occupy their own attribute buffer. Repacking
        # these vectors through floating point would change angular precision.
        if surface.vertex_data.size()!=20*count or surface.attribute_data.size()!=8*count:
            push_error("Unexpected vertex format in player.glb")
            return false
        var original=source.get("_surfaces")[0].duplicate()
        original.erase("material")
        for field in ["index_data","index_count","vertex_count","lods","skin_data"]:
            original[field]=baked[field]
        var verts=gather(surface.vertex_data,order,12)
        verts.append_array(gather(surface.vertex_data,order,8,12*count))
        original.vertex_data=verts
        original.attribute_data=gather(surface.attribute_data,order,8)
        baked=original
    mesh=ArrayMesh.new()
    mesh.set("_surfaces",[baked])
    var err=ResourceSaver.save(mesh,output,ResourceSaver.FLAG_COMPRESS)
    if err!=OK:return false
    var check=ResourceLoader.load(output,"ArrayMesh",ResourceLoader.CACHE_MODE_IGNORE)
    var reduced=RenderingServer.mesh_get_surface(check.get_rid(),0)
    if reduced.skin_data!=packed or reduced.lods.size()!=lods.size():return false
    var channels=check.surface_get_arrays(0)
    if channels[Mesh.ARRAY_VERTEX]!=points:return false
    if output==DISTANT:
        if reduced.aabb!=surface.aabb or reduced.bone_aabbs!=surface.bone_aabbs:return false
        if check.surface_get_material(0)!=null:return false
        if reduced.vertex_data!=baked.vertex_data or reduced.attribute_data!=baked.attribute_data:return false
        for i in order.size():
            var old=order[i]
            for slot in [Mesh.ARRAY_NORMAL,Mesh.ARRAY_TEX_UV]:
                if channels[slot][i]!=arrays[slot][old]:return false
            for j in 4:
                if channels[Mesh.ARRAY_TANGENT][4*i+j]!=arrays[Mesh.ARRAY_TANGENT][4*old+j]:return false
    for i in range(best,surface.lods.size()):
        var original=surface.lods[i]
        var target=reduced if i==best else reduced.lods[i-best-1]
        if i!=best and target.edge_length!=original.edge_length:return false
        var expected=indices(original,count)
        var actual=indices(target,reduced.vertex_count)
        if actual.size()!=expected.size():return false
        for j in actual.size():
            if order[actual[j]]!=expected[j]:return false
    for s in [surface,reduced]:
        var bytes=s.vertex_data.size()+s.skin_data.size()+s.index_data.size()+s.get("attribute_data",PackedByteArray()).size()
        for lod in s.lods:bytes+=lod.index_data.size()
        print("Suit ",s.vertex_count," verts, ",s.index_count/3," tris, ",s.lods.size()," lower LODs, ",s.skin_data.size()," skin bytes, ",bytes," total bytes")
    return true
