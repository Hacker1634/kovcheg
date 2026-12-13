extends RefCounted
## The web renderer deforms every vertex in a skinned buffer, including
## vertices outside the selected index level. Keep two views of the same
## suit. Full resolution is rebuilt once, before the match starts.
const RIG="res://art/web_suit_rig.scn"
const MODEL="res://art/player.glb"
static var scene:PackedScene
static var regular:ArrayMesh
static var close_up:ArrayMesh
var part:MeshInstance3D

static func available():
    return ResourceLoader.exists(RIG) or ResourceLoader.exists(MODEL)

func instantiate(is_player:bool):
    if not scene:
        if ResourceLoader.exists(RIG):
            scene=load(RIG)
            regular=load("res://art/web_suit_medium.res")
            close_up=restore(regular,load("res://art/web_suit_extension.res").get_meta("tail"))
        else:
            scene=load(MODEL)
    var root=scene.instantiate()
    if regular:
        var suit=root.find_children("*","MeshInstance3D",true,false)[0]
        suit.mesh=close_up
        if is_player:part=suit
    return root

func follow(cam:Camera3D,origin:Vector3):
    if not part:return
    var vp=cam.get_viewport()
    # Godot projects the imported error in model units into screen pixels.
    # Include the runner's full radius, even while leaning or jumping.
    var distance=(cam.position-origin-Vector3.UP).dot(cam.basis.z)
    var pixels=vp.size.y/(2.*tan(deg_to_rad(cam.fov*.5)))
    var cutoff=1.16+.00145*part.lod_bias*pixels/maxf(.01,vp.mesh_lod_threshold)
    if part.mesh==regular:
        if distance<cutoff:part.mesh=close_up
    elif distance>cutoff+.13:
        part.mesh=regular

# Compact mesh is a prefix of all four streams. No GDScript per-vertex loop at runtime.
static func restore(medium:ArrayMesh,tail:Dictionary)->ArrayMesh:
    var s=medium.get("_surfaces")[0].duplicate()
    var pos:PackedByteArray=s.vertex_data.slice(0,s.vertex_count*12)
    pos.append_array(tail.pos)
    pos.append_array(s.vertex_data.slice(s.vertex_count*12))
    pos.append_array(tail.nt)
    s.vertex_data=pos
    var attr:PackedByteArray=s.attribute_data
    attr.append_array(tail.uv)
    s.attribute_data=attr
    var skin:PackedByteArray=s.skin_data
    skin.append_array(tail.skin)
    s.skin_data=skin
    s.vertex_count+=tail.pos.size()/12
    s.lods=[tail.edge,s.index_data]+s.lods
    s.index_data=tail.index
    s.index_count=tail.index.size()/4
    var full=ArrayMesh.new()
    full.set("_surfaces",[s])
    return full
