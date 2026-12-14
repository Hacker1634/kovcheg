extends Node3D
## A private camera layer keeps the town, its fog and its lights off the dive.
const SEA=1<<13
const SPECIES=["whale","fish","ray","jelly","reef"]
var cam=Camera3D.new()
var water=ShaderMaterial.new()
var skins=[]
var shapes=[]
var bodies=[]
var whale
var calf
var ray
var reef=[]
var passing_shelf
var habitat=0.
var age=0.
var descent=0.
var travel=0.
var previous=0.
var target=0.
var rng=RandomNumberGenerator.new()
var ambient=AudioStreamPlayer.new()
var tone=AudioStreamPlayer.new()

func _ready():
    position.y=125.
    cam.cull_mask=SEA
    cam.environment=Environment.new()
    cam.environment.background_mode=Environment.BG_COLOR
    cam.environment.background_color=Color("#041328")
    cam.fov=60.
    cam.far=130.
    add_child(cam)
    cam.make_current()
    rng.seed=55127
    var noise=PackedByteArray()
    noise.resize(65536)
    for i in noise.size():noise[i]=rng.randi()%256
    var texture=ImageTexture.create_from_image(Image.create_from_data(256,256,false,Image.FORMAT_L8,noise))
    water.shader=preload("res://depth/water.gdshader")
    water.set_shader_parameter("random_field",texture)
    var screen=MeshInstance3D.new()
    screen.layers=SEA
    screen.mesh=QuadMesh.new()
    screen.mesh.size=Vector2(650,190)
    screen.material_override=water
    screen.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
    screen.position.z=-90.
    add_child(screen)
    for i in SPECIES.size():
        var skin=ShaderMaterial.new()
        skin.shader=preload("res://depth/creature.gdshader")
        skin.set_shader_parameter("pelagic_species",i)
        skins.append(skin)
        var path="res://art/dive_"+SPECIES[i]+".glb"
        if not ResourceLoader.exists(path):
            shapes.append(null)
            continue
        var model=load(path).instantiate()
        var part=model if model is MeshInstance3D else model.find_children("*","MeshInstance3D",true,false)[0]
        shapes.append(part.mesh)
        model.free()
    whale=create(0)
    calf=create(0)
    ray=create(2)
    for i in 2:reef.append(create(4))
    passing_shelf=create(4)
    for i in 7:
        var jelly=create(3)
        bodies.append([jelly,rng.randf_range(0.,1.),rng.randf_range(.43,1.3),rng.randf_range(6.,13.)])
    for i in 3:shoal(i)
    add_child(ambient)
    add_child(tone)
    ambient.volume_db=-12.
    tone.volume_db=-5.
    ambient.stream=load("res://art/dive_ambience.ogg")
    ambient.stream.loop=true

func sound(enabled):
    if enabled and not ambient.playing:ambient.play()
    if not enabled:
        ambient.stop()
        tone.stop()

func ping(ok):
    if not ambient.playing:return
    tone.stream=load("res://art/dive_ok.wav" if ok else "res://art/dive_retry.wav")
    tone.play()

func create(kind):
    var m=MeshInstance3D.new()
    m.mesh=shapes[kind]
    m.layers=SEA
    m.material_override=skins[kind]
    m.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
    m.extra_cull_margin=1.5
    add_child(m)
    return m

func shoal(index):
    var group=MultiMeshInstance3D.new()
    group.layers=SEA
    group.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
    group.material_override=skins[1]
    var batch=MultiMesh.new()
    batch.transform_format=MultiMesh.TRANSFORM_3D
    batch.mesh=shapes[1]
    batch.instance_count=24 if index==0 else 41
    for i in batch.instance_count:
        var f=rng.randf_range(.43,1.08)
        var basis=Basis.from_euler(Vector3(.0,(-.21 if index%2==0 else PI+.13)+rng.randf_range(-.24,.24),rng.randf_range(-.19,.17))).scaled(Vector3.ONE*f)
        var origin=Vector3(rng.randfn(0,1.42),rng.randfn(0,.39),rng.randfn(0,.72))
        origin.y+=.34*sin(origin.x*1.1)
        batch.set_instance_transform(i,Transform3D(basis,origin))
    group.multimesh=batch
    group.name="Shoal"+str(index)
    add_child(group)

func move_to(depth,initial=false):
    previous=depth if initial else target
    target=depth
    descent=1.
    if initial:travel=0.

func _process(dt):
    age+=minf(dt,.064)
    var before=descent
    descent=maxf(0.,descent-minf(dt,.08)*.55)
    travel+=smoothstep(0.,1.,before)-smoothstep(0.,1.,descent)
    var current=lerpf(target,previous,smoothstep(0.,1.,descent))
    habitat=pow(current/10920.,.55)
    water.set_shader_parameter("deep",habitat)
    water.set_shader_parameter("way",travel*PI)
    for skin in skins:skin.set_shader_parameter("deep",habitat)
    var dims=get_viewport().get_visible_rect().size
    var aspect=dims.x/dims.y
    var wide=minf(1.,aspect/1.56)
    var crest=sin(descent*PI)
    var sway=sin(age*.59)
    cam.rotation.z=.011*sway+.025*crest
    cam.position.y=.075*cos(age*.81)-crest*.79
    # Long arcs keep the animals moving even while the player is thinking.
    var route=age*.086+travel*.29-.365
    var x=sin(route)*5.35*wide
    var y=1.77+.39*sin(age*.54)
    whale.visible=habitat<.57
    calf.visible=habitat<.35
    whale.position=Vector3(x,y,-10.65-1.42*sin(route*.8))
    whale.rotation=Vector3(.16*sin(age*.71)+.13,-route-.32,.095*sin(age*.51)+.06)
    whale.scale=Vector3.ONE*wide
    calf.position=Vector3(x-5.31*wide*cos(route),4.96+.69*sin(age*.45),-19.)
    calf.rotation=Vector3(-.25,-route-.32,-.13)
    calf.scale=Vector3.ONE*.65*wide
    ray.visible=habitat<.76
    ray.position=Vector3(cos(age*.24+travel*.58)*5.35*wide,.39+sin(age*.63)*.56+(0. if whale.visible else 1.24),-6.6)
    ray.rotation=Vector3(.29*sin(age*1.07),-PI*.5-age*.24-travel*.58,-.16)
    ray.scale=Vector3.ONE*wide*(.78 if whale.visible else 1.53)
    for i in reef.size():
        var side=-1. if i==0 else 1.
        var rock=reef[i]
        rock.visible=habitat<.45
        rock.position=Vector3(side*aspect*3.2,-4.32+float(i)*.67+.33*sin(age*.47)+.56*crest,-6.5)
        rock.scale=Vector3(-side,1.,1.)*minf(1.16,wide+.16)
    # A nearby ledge passes the window while the pod is in motion.
    passing_shelf.visible=descent>.001 and habitat<.52
    if passing_shelf.visible:
        var side=1. if int(ceil(travel))%2 else -1.
        passing_shelf.position=Vector3(side*aspect*2.35,lerpf(3.2,-7.3,smoothstep(.0,1.,descent)),-4.7)
        passing_shelf.scale=Vector3(-side,1.,1.)*minf(1.,wide+.15)
    for i in bodies.size():
        var data=bodies[i]
        var jelly=data[0]
        jelly.visible=habitat>.2 or i<2
        var r=data[1]
        var z=data[3]
        var fx=(.44 if i==0 else -.42) if i<2 else sin(r*51.)*.36
        jelly.position=Vector3((fx+.06*sin(age*.3+i))*aspect*z,(fposmod(age*(.017+r*.013)+r+travel*.32,1.)-.42)*z*1.18,-z)
        jelly.scale=Vector3.ONE*data[2]*(1.32 if habitat>.62 else .63)
        jelly.rotation=Vector3(.2,.65*i,.22*sin(age*.75+i))
    for i in 3:
        var group=get_node("Shoal"+str(i))
        var d=9.+i*5.2
        var dx=fposmod(age*(.061-.011*i)+.23+i*.37+travel*.154,1.)-.5
        group.position=Vector3(dx*(d*aspect*1.17+8.)*(1. if i%2==0 else -1.),.14+d*i*.136+sin(age*.94+i)*.44+crest,-d)
