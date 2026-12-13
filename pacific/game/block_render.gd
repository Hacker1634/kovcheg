extends RefCounted
## Only the depth pass uses this batch. The textured model and its normal
## maps, window apertures, room lighting and all gameplay stay independent.
const BAKE=["home_blue","home_rose","home_yellow","diner","pickup","barricade","worksign","streetscape","ark_liner","ark_bridge","ark_pier"]
var shades={}
var occluders={}
const BLOCKS=[
    # Floor slabs and opaque sections between openings. Never span a window.
    [-12.61,-5.51,-.66,3.8,4.50,4.70],
    [-12.58,-5.55,-.66,5.25,7.58,7.72],
    [-12.60,-5.53,-.85,-.71,1.56,7.52],
    [-12.59,-4.68,-5.49,-5.38,.96,4.09],
    [-12.78,-12.66,-5.31,-1.12,.96,4.11],
    [-12.60,-5.55,-5.29,-1.11,4.05,4.12],
    [-5.47,-5.33,1.64,5.25,4.19,5.42],
    [-12.77,-12.66,1.62,2.95,1.6,7.49],
    [-10.17,-8.19,5.41,5.51,1.57,7.52],
    [-12.57,-5.52,-.65,5.26,1.40,1.53]
]

func prepare(obj:Node3D,key:String,volumes:bool,depth_batch=true):
    if not key in BAKE:return
    var path="res://art/shadow_"+key+".res"
    if not ResourceLoader.exists(path):return
    if depth_batch:bake_shadows(obj,key,path)
    if not volumes or not key.begins_with("home_"):return
    occluder(obj)

func bake_shadows(obj,key,path):
    if not shades.has(key):shades[key]=load(path)
    for part in obj.find_children("*","MeshInstance3D",true,false):
        part.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
    var caster=MeshInstance3D.new()
    caster.name="DepthOnly"
    caster.mesh=shades[key]
    caster.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY
    obj.add_child(caster)

func occluder(obj):
    if occluders.is_empty():
        # Merge the boxes into one reusable set of occluder triangles.
        var verts=PackedVector3Array()
        var idx=PackedInt32Array()
        for b in BLOCKS:
            var shape=BoxMesh.new()
            shape.size=Vector3(b[1]-b[0],b[5]-b[4],b[3]-b[2])
            var midpoint=Vector3(b[0]+b[1],b[4]+b[5],-b[2]-b[3])*.5
            for v in shape.get_faces():
                idx.append(verts.size())
                verts.append(midpoint+v)
        var hull=ArrayOccluder3D.new()
        hull.set_arrays(verts,idx)
        occluders["home"]=hull
    var volume=OccluderInstance3D.new()
    volume.occluder=occluders["home"]
    obj.add_child(volume)
