extends SceneTree
## After the WebGL staging import, store the suit's most common visible LOD
## once. Only the missing vertices and the original full-density index buffer
## go into the extension. The source rig and native exports remain untouched.
const Suit=preload("res://suit_mesh.gd")
const RIG="res://art/web_suit_rig.scn"
const MEDIUM="res://art/web_suit_medium.res"
const EXTENSION="res://art/web_suit_extension.res"
var original:ArrayMesh
var src:Dictionary
var count:int
var canonical=PackedInt32Array()
var source_arrays:Array

func _initialize():
    var root_path=ProjectSettings.globalize_path("res://").simplify_path().trim_suffix("/")
    if not FileAccess.file_exists(root_path.get_base_dir().path_join(".pacific-stage")) or not ResourceLoader.exists("res://art/player.glb"):
        push_error("Run after importing player.glb in the WebGL staging project.")
        quit(1)
        return
    var actor=load("res://art/player.glb").instantiate()
    var body=actor.find_children("*","MeshInstance3D",true,false)[0]
    original=body.mesh
    src=RenderingServer.mesh_get_surface(original.get_rid(),0)
    count=src.vertex_count
    source_arrays=original.surface_get_arrays(0)
    # This encoder handles the imported 32-bit index, position, normal/tangent,
    # UV and four-weight skin layout. Abort if a later authoring pass alters it.
    var ok=(original.get_surface_count()==1 and src.vertex_data.size()==count*20
        and src.skin_data.size()==count*16 and src.attribute_data.size()==count*8
        and count>65536 and src.lods.size()>1 and src.lods[0].index_data.size()==149998*12)
    if ok:
        canonical=deduplicate()
        ok=bake() and rig_only(actor,body)
    actor.free()
    if not ok:push_error("Web suit bake or lossless verification failed")
    quit(0 if ok else 1)

func rig_only(actor:Node3D,body:MeshInstance3D)->bool:
    actor.scene_file_path=""
    body.mesh=null
    var path=RIG
    var rig_scene=PackedScene.new()
    if rig_scene.pack(actor)!=OK:return false
    if ResourceSaver.save(rig_scene,path,ResourceSaver.FLAG_COMPRESS)!=OK:return false
    var restored=ResourceLoader.load(path,"PackedScene",ResourceLoader.CACHE_MODE_IGNORE).instantiate()
    var copy=restored.find_children("*","MeshInstance3D",true,false)[0]
    var anim=restored.find_children("*","AnimationPlayer",true,false)[0]
    print("Compressed rig .scn ",FileAccess.open(path,FileAccess.READ).get_length()," deps ",ResourceLoader.get_dependencies(path))

    var ok=copy.mesh==null and copy.skin.get_bind_count()==body.skin.get_bind_count() and anim.has_animation("walk") and ResourceLoader.get_dependencies(path).is_empty()
    restored.free()
    return ok

func signature(s:Dictionary,index:int)->PackedByteArray:
    var n:int=s.vertex_count
    var raw:PackedByteArray=s.vertex_data.slice(index*12,(index+1)*12)
    raw.append_array(s.skin_data.slice(index*16,(index+1)*16))
    raw.append_array(s.vertex_data.slice(n*12+index*8,n*12+(index+1)*8))
    raw.append_array(s.attribute_data.slice(index*8,(index+1)*8))
    return raw

func deduplicate()->PackedInt32Array:
    var unique={}
    var result=PackedInt32Array()
    for i in count:
        var key=signature(src,i)
        if not unique.has(key):unique[key]=i
        result.append(unique[key])
    return result

func gather(channel:PackedByteArray,order:PackedInt32Array,width:int,base=0)->PackedByteArray:
    var target=PackedByteArray()
    for old in order:
        var start=base+width*old
        target.append_array(channel.slice(start,start+width))
    return target

func bake()->bool:
    var order=PackedInt32Array()
    var remap=PackedInt32Array()
    remap.resize(count)
    remap.fill(-1)
    var levels=[]
    for level in src.lods:
        var ids:PackedInt32Array=level.index_data.to_int32_array()
        for j in ids.size():
            var master=canonical[ids[j]]
            if remap[master]<0:
                remap[master]=order.size()
                order.append(master)
            ids[j]=remap[master]
        levels.append(ids)
    var n=order.size()
    if n<=65536:return false
    var surface=original.get("_surfaces")[0].duplicate()
    surface.erase("material")
    surface.vertex_count=n
    var packed=gather(src.vertex_data,order,12)
    packed.append_array(gather(src.vertex_data,order,8,12*count))
    surface.vertex_data=packed
    surface.attribute_data=gather(src.attribute_data,order,8)
    surface.skin_data=gather(src.skin_data,order,16)
    surface.index_data=levels[0].to_byte_array()
    surface.index_count=levels[0].size()
    var lods=[]
    for i in range(1,levels.size()):
        lods.append(src.lods[i].edge_length)
        lods.append(levels[i].to_byte_array())
    surface.lods=lods
    var out=ArrayMesh.new()
    out.set("_surfaces",[surface])
    if ResourceSaver.save(out,MEDIUM,ResourceSaver.FLAG_COMPRESS)!=OK:return false
    out=ResourceLoader.load(MEDIUM,"ArrayMesh",ResourceLoader.CACHE_MODE_IGNORE)
    print("Web suit: ",n," vertices, ",FileAccess.open(MEDIUM,FileAccess.READ).get_length()," bytes")
    return verify(out,order,0) and extend(out,order,remap)

func verify(mesh:ArrayMesh,order:PackedInt32Array,first:int)->bool:
    var s=RenderingServer.mesh_get_surface(mesh.get_rid(),0)
    if s.aabb!=src.aabb or s.bone_aabbs!=src.bone_aabbs or s.lods.size()!=src.lods.size()-1-first:return false
    var channels=mesh.surface_get_arrays(0)
    if s.vertex_count!=order.size():return false
    for i in order.size():
        var old=order[i]
        if signature(s,i)!=signature(src,old):return false
        for slot in [Mesh.ARRAY_VERTEX,Mesh.ARRAY_NORMAL,Mesh.ARRAY_TEX_UV]:
            if channels[slot][i]!=source_arrays[slot][old]:return false
        for slot in [Mesh.ARRAY_BONES,Mesh.ARRAY_WEIGHTS,Mesh.ARRAY_TANGENT]:
            for j in 4:
                if channels[slot][4*i+j]!=source_arrays[slot][4*old+j]:return false
    for i in range(first,src.lods.size()):
        var previous=src if i<0 else src.lods[i]
        var current=s if i==first else s.lods[i-first-1]
        if i!=first and current.edge_length!=previous.edge_length:return false
        var check=current.index_data.to_int32_array()
        var ref=previous.index_data.to_int32_array()
        if check.size()!=ref.size():return false
        for j in check.size():
            if canonical[ref[j]]!=order[check[j]]:return false
    print("Verified ",s.index_count/3," triangles, attributes, bounds and ",s.lods.size()," lower levels")
    return true

func extend(medium:ArrayMesh,order:PackedInt32Array,remap:PackedInt32Array)->bool:
    var prefix=order.size()
    for i in count:
        if remap[canonical[i]]>=0:continue
        remap[canonical[i]]=order.size()
        order.append(canonical[i])
    var rest=order.slice(prefix)
    var base=src.index_data.to_int32_array()
    for i in base.size():base[i]=remap[canonical[base[i]]]
    var payload={"pos":gather(src.vertex_data,rest,12),"nt":gather(src.vertex_data,rest,8,12*count),
        "uv":gather(src.attribute_data,rest,8),"skin":gather(src.skin_data,rest,16),
        "index":base.to_byte_array(),"edge":src.lods[0].edge_length}
    var file=Resource.new()
    file.set_meta("tail",payload)
    if ResourceSaver.save(file,EXTENSION,ResourceSaver.FLAG_COMPRESS)!=OK:return false
    payload=ResourceLoader.load(EXTENSION,"",ResourceLoader.CACHE_MODE_IGNORE).get_meta("tail")
    print("Full-detail extension: ",FileAccess.open(EXTENSION,FileAccess.READ).get_length()," bytes")
    return verify(Suit.restore(medium,payload),order,-1)
