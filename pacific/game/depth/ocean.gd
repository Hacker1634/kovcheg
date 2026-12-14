extends Node3D
## A private camera layer keeps the town, its fog and its lights off the dive.
const SEA=1<<13
const SPECIES=["whale","fish","ray","jelly","reef"]
const SCHOOL_Z=[8.5,13.2,13.2,8.5]
const SCHOOL_Y=[.14,2.1,-10.9,-7.86]
const SCHOOL_HALF_PERIOD=[8.,13.,13.,8.]
var cam=Camera3D.new()
var water=ShaderMaterial.new()
var skins=[]
var shapes=[]
var bodies=[]
var whale
var calf
var ray
var reef=[]
var rocks=[]
var shoals=[]
var screen=MeshInstance3D.new()
var bubbles=MultiMeshInstance3D.new()
var bubble_shader=ShaderMaterial.new()
var plunge=AudioStreamPlayer.new()
var duration=0.
var start_travel=0.
var leg=0.
var habitat=0.
var age=0.
var descent=0.
var travel=0.
var previous=0.
var target=0.
var rng=RandomNumberGenerator.new()
var ambient=AudioStreamPlayer.new()
var tone=AudioStreamPlayer.new()

# Palette entries are shadow, water and transmitted light, in display space.
const THEME_IDS=["ocean","atlas","orbit","lab","cipher","archive"]
const PALETTES=[
    [Vector3.ZERO,Vector3.ZERO,Vector3.ZERO],
    [Vector3(.007,.09,.13),Vector3(.02,.84,.59),Vector3(1.,1.,.58)],
    [Vector3(.024,.012,.105),Vector3(.39,.196,.78),Vector3(.89,.68,1.)],
    [Vector3(.009,.076,.085),Vector3(.22,.6,.21),Vector3(.84,1.,.24)],
    [Vector3(.077,.035,.092),Vector3(.91,.357,.066),Vector3(1.,.862,.395)],
    [Vector3(.085,.028,.14),Vector3(.75,.245,.37),Vector3(1.,.786,.593)]
]
var palette_id=0
var palette_mix=[1.,0.,0.,0.,0.,0.]
var palette_origin=[]
var palette_time=1.
var landmark_start=0.
var landmark_target=0.
var landmarks=[]
var scenery_rng=RandomNumberGenerator.new()

func set_theme_id(id:String):
    var destination=maxi(0,THEME_IDS.find(id))
    if destination==palette_id:return
    palette_origin=palette_mix.duplicate()
    palette_id=destination
    palette_time=1. if age==0. else 0.
    if is_node_ready():
        prepare_theme(destination)
        shade_water(0.)

func shade_water(dt):
    palette_time=minf(1.,palette_time+dt*1.6)
    var shade=Vector3.ZERO
    var light=Vector3.ZERO
    var mid=Vector3.ZERO
    for i in THEME_IDS.size():
        var goal=1. if palette_id==i else 0.
        palette_mix[i]=lerpf(palette_origin[i],goal,smoothstep(0.,1.,palette_time)) if palette_time<1. else goal
        shade+=PALETTES[i][0]*palette_mix[i]
        mid+=PALETTES[i][1]*palette_mix[i]
        light+=PALETTES[i][2]*palette_mix[i]
    var amount=1.-palette_mix[0]
    var normalizer=maxf(amount,.0001)
    water.set_shader_parameter("tint_weight",amount)
    water.set_shader_parameter("hue_dark",shade/normalizer)
    water.set_shader_parameter("hue_water",mid/normalizer)
    water.set_shader_parameter("hue_sun",light/normalizer)
    for skin in skins:
        skin.set_shader_parameter("tint_weight",amount)
        skin.set_shader_parameter("hue_water",mid/normalizer)
        skin.set_shader_parameter("hue_sun",light/normalizer)
    for data in landmarks:
        var w=palette_mix[data.id]
        data.material.set_shader_parameter("weight",w)
        for instance in data.copies:
            instance.visible=w>.001

func prepare_theme(id):
    if id==0:return
    for data in landmarks:
        if data.id==id:return
    scenery_rng.seed=7861+id
    var build=SurfaceTool.new()
    build.begin(Mesh.PRIMITIVE_TRIANGLES)
    match id:
        1:lagoon(build)
        2:constellations(build)
        3:plankton(build)
        4:beacons(build)
        5:ruins(build)
    var mesh=build.commit()
    var material=ShaderMaterial.new()
    material.shader=preload("res://depth/landmarks.gdshader")
    material.set_shader_parameter("kind",id)
    var copies=[]
    for i in 3:
        var m=MeshInstance3D.new()
        m.layers=SEA
        m.mesh=mesh
        m.material_override=material
        m.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
        m.extra_cull_margin=1.3
        add_child(m)
        copies.append(m)
    landmarks.append({"id":id,"material":material,"copies":copies})

func place_landmarks(path,aspect):
    for data in landmarks:
        if palette_mix[data.id]<.001:continue
        var span=19.8
        var offset=path
        if data.id>=4 or data.id==2:
            # At every station, frame the next arch, beacon or star chart.
            # In transit they pass the window with the same ease as the reef.
            offset=span*lerpf(landmark_start,landmark_target,smoothstep(0.,1.,1.-descent))
        var scale_x=clampf(aspect/1.76,.46,1.36)
        for i in 3:
            var h=wrapf(offset-i*span,-span*1.5,span*1.5)
            var m=data.copies[i]
            var flip=-1. if i==1 else 1.
            m.position=Vector3(0.,h-path,-13.)
            m.scale=Vector3(scale_x*flip,1.,1.)

func quad(build,a,b,c,d,pigment,mode=0.):
    # UV2.x selects shading within one batch. UVs also encode the leaf tips.
    var normal=(b-a).cross(c-a).normalized()
    build.set_normal(normal)
    build.set_uv2(Vector2(mode,0.))
    build.set_color(pigment)
    build.set_uv(Vector2(0,0))
    build.add_vertex(a)
    build.set_uv(Vector2(1,0))
    build.add_vertex(b)
    build.set_uv(Vector2(1,1))
    build.add_vertex(c)
    build.set_uv(Vector2(0,0))
    build.add_vertex(a)
    build.set_uv(Vector2(1,1))
    build.add_vertex(c)
    build.set_uv(Vector2(0,1))
    build.add_vertex(d)

func gleam(build,p,r,c,mode):
    var u=Vector3.RIGHT*r
    var v=Vector3.UP*r
    quad(build,p-u-v,p+u-v,p+u+v,p-u+v,c,mode)

func lagoon(build):
    # Two groves of giant kelp, including the distant crowns of the canopy.
    for i in 85:
        var side=-1. if i%2 else 1.
        var base=Vector3(side*scenery_rng.randf_range(4.2,12.),-9.,scenery_rng.randf_range(-4.,2.))
        var drift=scenery_rng.randf_range(-1.6,1.6)
        var height=scenery_rng.randf_range(6.,17.)
        var sprig=base
        var hue=Color(.037,.271,.156).lerp(Color(.38,.85,.21),scenery_rng.randf())
        for j in 17:
            var f=float(j+1)/17.
            var tip=base+Vector3(drift*f+.32*sin(7.*f+i),height*f,.22*sin(f*6.))
            var w=Vector3(.041,0.,0.)
            quad(build,sprig-w,sprig+w,tip+w,tip-w,hue*.63,1.)
            var leaf=tip+Vector3((1. if j%2 else -1.)*scenery_rng.randf_range(.27,.96),.55,.09)
            var mid=tip.lerp(leaf,.44)+Vector3.UP*.1
            var spread=Vector3(0.,scenery_rng.randf_range(.08,.265),0.)
            quad(build,tip,mid-spread,leaf,mid+spread,hue*(.63+.37*f),1.)
            sprig=tip

func constellations(build):
    # Twinkling pinpoints, a dipper, a zigzag and an original whale asterism.
    for i in 258:
        var p=Vector3(scenery_rng.randf_range(-13.,13.),scenery_rng.randf_range(-8.4,8.4),-2.)
        gleam(build,p,scenery_rng.randf_range(.026,.143),Color(.76,.71,1.),2.)
    var charts=[
        [Vector2(-9,3.8),Vector2(-7.3,4.8),Vector2(-5.3,4.6),Vector2(-3.9,3.6),Vector2(-1.3,4.1),Vector2(-1.65,2.1),Vector2(-3.64,1.82),Vector2(-3.9,3.6)],
        [Vector2(1.7,2.2),Vector2(3.43,4.3),Vector2(4.75,3.02),Vector2(6.6,5.25),Vector2(8.27,3.5)],
        [Vector2(-5,-1.7),Vector2(-3.6,-2.81),Vector2(-.5,-1.11),Vector2(2.2,-1.),Vector2(3.67,-2.25),Vector2(2.5,-3.96),Vector2(-.5,-4.),Vector2(-3.6,-2.81),Vector2(-5.2,-3.95)]]
    for chart in charts:
        var prev=null
        for star in chart:
            var p=Vector3(star.x,star.y,0.)
            if prev!=null:
                var w=(p-prev).cross(Vector3.BACK).normalized()*.022
                quad(build,prev-w,p-w,p+w,prev+w,Color(.66,.62,1.),3.)
            gleam(build,p,.58,Color(.95,.86,1.),2.)
            prev=p

func plankton(build):
    for i in 34:
        var center=Vector3(scenery_rng.randf_range(-11.,11.),scenery_rng.randf_range(-8.1,8.1),scenery_rng.randf_range(-4.,2.3))
        for j in 16:
            var a=float(j)*2.399
            var p=center+Vector3(sin(a),cos(a),.04)*(.136*sqrt(j))
            var c=Color(.42,1.,.22).lerp(Color(1.,1.,.29),scenery_rng.randf())
            gleam(build,p,scenery_rng.randf_range(.086,.285) if j else .81,c,4.)

func drum(build,p,r1,r2,h,n,c,mode=0.):
    # Tapered block with optional fluting on classical shafts.
    for i in n:
        var a=TAU*(i+.5)/n
        var b=a+TAU/n
        var u=Vector3(cos(a),0.,sin(a))
        var v=Vector3(cos(b),0.,sin(b))
        if n==36:
            if i%2:u*=.925
            else:v*=.925
        var t=p+Vector3.UP*h
        quad(build,p+u*r1,p+v*r1,t+v*r2,t+u*r2,c,mode)
        if r2>.02 and h>.16:quad(build,t,t+u*r2,t+v*r2,t,c,mode)

func beacons(build):
    var slate=Color(.19,.132,.178)
    var copper=Color(.68,.32,.13)
    for i in 2:
        var f=1. if i==0 else .63
        var p=Vector3(4.6 if i==0 else -5.3,3.2 if i==0 else .38,-i*2.7)
        drum(build,p-Vector3.UP*13.,1.66*f,.78*f,12.41,16,slate)
        for j in 5:
            var y=-.99-j*1.95
            var r=f*(.93+j*.13)
            drum(build,p+Vector3.UP*y,r,r-.04,.135,16,copper)
            drum(build,p+Vector3(0.,y-1.11,r-.044),.16*f,.16*f,.6,8,Color(1.,.59,.18),5.)
        for k in 8:
            var a=TAU*k/8
            var offset=Vector3(sin(a)*.74,-.65,cos(a)*.74)*f
            drum(build,p+offset,.058*f,.058*f,1.32*f,6,slate)
        drum(build,p-Vector3.UP*.79*f,1.14*f,1.14*f,.24*f,16,copper)
        drum(build,p-Vector3.UP*.55*f,.72*f,.72*f,1.22*f,16,Color(1.,.79,.24),5.)
        drum(build,p+Vector3.UP*.66*f,1.07*f,.056*f,.87*f,16,slate)
        drum(build,p+Vector3.UP*1.5*f,.052*f,.052*f,.64*f,6,copper)
        var end=p+Vector3((-1. if i==0 else 1.)*11.7,.0,.94)
        var source=p+Vector3.BACK*f*.82
        quad(build,source-.11*Vector3.UP,end-Vector3.UP*1.52,end+Vector3.UP*1.52,source+.11*Vector3.UP,Color(1.,.68,.22),6.)
        gleam(build,source,2.76*f,Color(1.,.75,.25),7.)

func ruins(build):
    var brick=Color(.67,.292,.321)
    var edge=Color(1.,.608,.407)
    for i in 6:
        var s=-1. if i%2 else 1.
        var level=floori(i/2.)
        var x=s*(2.82+level*2.7)
        var p=Vector3(x,.41+level*1.52-(2.56 if i==4 else 0.),level*.46)
        drum(build,p-Vector3.UP*13.,.84,.62,12.6,36,brick)
        for j in 4:
            drum(build,p-Vector3.UP*(.24+j*.119),1.-.103*j,1.03-.103*j,.1,12,edge if j%2 else brick)
        drum(build,p-Vector3.UP*.14,1.34,1.34,.235,4,brick)
        for j in 4:
            drum(build,p-Vector3.UP*(2.1+j*2.41),.76,.74,.112,16,edge)
        if level>0 and i!=4:
            drum(build,p+.071*Vector3.UP,.97,.86,.54,8,brick)
            drum(build,p+.62*Vector3.UP,.78,.26,1.35,8,brick)
    for j in 19:
        var a=PI*j/19.+.004
        var b=PI*(j+1)/19.-.004
        var u=Vector3(cos(a),sin(a),0.)
        var v=Vector3(cos(b),sin(b),0.)
        var origin=Vector3(0.,.481,.72)
        var front=[origin+u*2.33,origin+u*3.35,origin+v*3.35,origin+v*2.33]
        quad(build,front[0],front[1],front[2],front[3],brick*(.91+.24*sin(j*3.91)))
        quad(build,origin+u*3.36,origin+u*3.48,origin+v*3.48,origin+v*3.36,edge)
        for n in 4:
            var p=front[n]
            var q=front[(n+1)%4]
            quad(build,p,q,q+Vector3.FORWARD,p+Vector3.FORWARD,brick*.66)
    # Worn voussoirs and an engraved three-tiered keystone.
    for j in 17:
        var a=.22+j*.167
        var stone=Vector3(2.94*cos(a),.48+2.94*sin(a),.79)
        var ext=Vector3(.099,0.,0.)
        var up=Vector3(0.,.135,0.)
        quad(build,stone-up,stone+ext,stone+up,stone-ext,edge)
    drum(build,Vector3(0.,3.16,.85),.27,.41,.69,4,edge)
    gleam(build,Vector3(0.,3.4,1.27),1.16,Color(1.,.615,.364),7.)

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
    # Recycle the same three cliff meshes and coral colonies outside the frustum.
    var stone_skin=skins[4].duplicate()
    stone_skin.set_shader_parameter("pelagic_species",5)
    skins.append(stone_skin)
    var stones=[basalt(0),basalt(1),basalt(2)]
    for i in 10:
        var rock=create(4)
        rock.mesh=stones[i%3]
        rock.material_override=stone_skin
        rocks.append(rock)
        if i<6:reef.append(create(4))
    for i in 10:
        var jelly=create(3)
        bodies.append([jelly,rng.randf_range(0.,1.),rng.randf_range(.43,1.3),rng.randf_range(6.,13.)])
    for i in SCHOOL_Z.size():shoal(i)
    bubble_field()
    add_child(plunge)
    plunge.volume_db=-7.
    if ResourceLoader.exists("res://art/dive_plunge.wav"):
        plunge.stream=load("res://art/dive_plunge.wav")
    add_child(ambient)
    add_child(tone)
    ambient.volume_db=-12.
    tone.volume_db=-5.
    ambient.stream=load("res://art/dive_ambience.ogg")
    ambient.stream.loop=true
    prepare_theme(palette_id)
    shade_water(0.)

func sound(enabled):
    if enabled and not ambient.playing:ambient.play()
    if not enabled:
        ambient.stop()
        tone.stop()
        plunge.stop()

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
    batch.instance_count=21 if index%2==0 else 33
    for i in batch.instance_count:
        var f=rng.randf_range(.43,1.08)
        var basis=Basis.from_euler(Vector3(.0,(-.21 if index%2==0 else PI+.13)+rng.randf_range(-.24,.24),rng.randf_range(-.19,.17))).scaled(Vector3.ONE*f)
        var origin=Vector3(rng.randfn(0,1.42),rng.randfn(0,.39),rng.randfn(0,.72))
        origin.y+=.34*sin(origin.x*1.1)
        batch.set_instance_transform(i,Transform3D(basis,origin))
    group.multimesh=batch
    group.name="Shoal"+str(index)
    add_child(group)
    shoals.append(group)

func basalt(seed_index):
    # A ledge has a wide coral-bearing top, sheer fractured sides and
    # a tapered toe. Close the top and the underside for overhead passes.
    var build=SurfaceTool.new()
    build.begin(Mesh.PRIMITIVE_TRIANGLES)
    var rows=[]
    var profile=[Vector2(.025,.013),Vector2(.94,.018),Vector2(1.02,-.48),
            Vector2(.84,-1.23),Vector2(.79,-1.45),Vector2(.71,-3.15),
            Vector2(.86,-4.18),Vector2(.49,-6.76),Vector2(.07,-8.25)]
    for j in profile.size():
        var row=[]
        var section=profile[j]
        for k in 20:
            var phi=TAU*k/20.+sin(j*3.4)*.06
            var r=section.x*(1.+.094*cos(phi*5.+seed_index)+.047*sin(7.*phi+j)+rng.randf_range(-.047,.047))
            var edge=Vector3(2.58*r*cos(phi),section.y,1.52*r*sin(phi))
            if j>1:
                edge.x+=minf(1.,.35*(j-1))
                edge.y+=.14*sin(phi*4.+j)+rng.randf_range(-.19,.13)
                edge.z-=j*.075
            row.append(edge)
        rows.append(row)
    for j in range(1,rows.size()):
        for k in 20:
            var n=(k+1)%20
            var a=rows[j-1][k]
            var b=rows[j-1][n]
            var c=rows[j][n]
            var d=rows[j][k]
            var value=rng.randf_range(.66,1.19)*(.64+.36*sin(j*2.7+.3))
            for p in [a,c,b,a,d,c]:
                build.set_color(Color(.014,.071,.122)*value)
                build.add_vertex(p)
    build.generate_normals()
    return build.commit()

func bubble_field():
    # One draw call, flow and collision-free vertical recycling on the GPU.
    bubble_shader.shader=preload("res://depth/bubbles.gdshader")
    bubbles.layers=SEA
    bubbles.material_override=bubble_shader
    bubbles.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
    var batch=MultiMesh.new()
    batch.transform_format=MultiMesh.TRANSFORM_3D
    batch.use_custom_data=true
    batch.mesh=QuadMesh.new()
    batch.instance_count=170
    batch.custom_aabb=AABB(Vector3(-40,-20,-22),Vector3(80,40,22))
    for i in batch.instance_count:
        batch.set_instance_custom_data(i,Color(rng.randf(),rng.randf(),rng.randf(),rng.randf()))
        batch.set_instance_transform(i,Transform3D.IDENTITY)
    bubbles.multimesh=batch
    add_child(bubbles)

func move_to(depth,initial=false):
    # Game depth is literal. The visual distance is compressed on long
    # legs so that a rare find crosses more strata without becoming a blur.
    previous=displayed_depth()
    target=clampf(float(depth),0.,10920.)
    if initial or target<=previous:
        if initial or target<previous:
            travel=0.
            landmark_start=0.
            landmark_target=0.
        previous=target
        start_travel=travel
        leg=0.
        duration=0.
        descent=0.
        plunge.stop()
        if is_node_ready():_process(0.)
        return
    var rarity=pow(clampf((target-previous-10.)/690.,0.,1.),.58)
    duration=2.+2.2*rarity
    start_travel=travel
    leg=1.+3.9*rarity
    landmark_start=landmark_target
    landmark_target+=maxi(1,roundi(leg*.5))
    descent=1.
    if ambient.playing and plunge.stream:
        plunge.pitch_scale=plunge.stream.get_length()/duration
        plunge.play()

func displayed_depth() -> float:
    return lerpf(previous,target,smoothstep(0.,1.,1.-descent))

func _process(dt):
    age+=minf(dt,.1)
    if descent>0.:
        descent=maxf(0.,descent-minf(dt,.125)/duration)
        travel=start_travel+leg*smoothstep(0.,1.,1.-descent)
    var current=displayed_depth()
    habitat=pow(clampf(current/2300.,0.,1.),.58)
    water.set_shader_parameter("trench_depth",smoothstep(1850.,6800.,current))
    var dims=get_viewport().get_visible_rect().size
    var aspect=dims.x/maxf(1.,dims.y)
    var wide=minf(1.,aspect/1.56)
    var flow=sin(descent*PI)
    var path=travel*10.
    if palette_time<1.:shade_water(dt)
    place_landmarks(path,aspect)
    # Only horizontal drift at rest. The camera never climbs back up.
    cam.position=Vector3(.119*sin(age*.37)+.15*sin(path*.115),-path,0.)
    cam.rotation=Vector3(0.,.009*sin(age*.411),.009*sin(age*.59)+.013*flow*sin(path*.29))
    cam.fov=60.+flow*3.
    screen.position.y=-path
    bubbles.position.y=-path
    bubble_shader.set_shader_parameter("way",path)
    bubble_shader.set_shader_parameter("flow",flow)
    bubble_shader.set_shader_parameter("frame_ratio",aspect)
    water.set_shader_parameter("deep",habitat)
    water.set_shader_parameter("way",path)
    water.set_shader_parameter("flow",flow)
    for skin in skins:
        skin.set_shader_parameter("deep",habitat)
        skin.set_shader_parameter("flow",flow)

    # Every vertical wrap takes place above and below the visible window.
    # Shared 3D coordinates keep crevices and light patterns nailed to stone.
    for i in rocks.size():
        var far_wall=i>=6
        var side=-1. if i%2==0 else 1.
        var span=19. if far_wall else 11.6
        var period=span*(2. if far_wall else 3.)
        var base=-7.8-(i-6)*span*.5 if far_wall else -4.18-i*span*.5
        var h=wrapf(base+path,-period*.36,period*.64)
        var d=13.+1.2*sin(7.7*i) if far_wall else 6.04+.75*cos(4.5*i)
        var k=minf(1.19,wide+.16)
        var radius=.475+.048*sin(i*1.93) if far_wall else .483+.036*cos(i*2.63)
        var x=side*aspect*d*(radius+(1.-palette_mix[0])*.073)
        var rock=rocks[i]
        rock.position=Vector3(x,h-path,-d)
        rock.scale=Vector3(side*k*(1.72 if far_wall else .94),1.53 if far_wall else 1.17,1.)
        rock.visible=h>-d*.8 and h<d*.8+(13. if far_wall else 10.)
        if not far_wall:
            var coral=reef[i]
            coral.visible=h>-d*.8-4.9 and h<d*.8
            if coral.visible:
                coral.position=rock.position
                coral.scale=Vector3(-side*k,(.91+.145*cos(i*7.3))*k,1.)
                coral.rotation.y=side*.16*sin(i*3.61)

    var route=age*.086-.365
    var x=sin(route)*5.35*wide
    var y=wrapf(path+1.77+.39*sin(age*.54),-16.,16.)-path
    var life=(1.-smoothstep(.285,.475,habitat))*palette_mix[0]
    whale.visible=life>.005
    calf.visible=life>.005
    whale.position=Vector3(x,y,-10.65-1.42*sin(route*.8))
    whale.rotation=Vector3(.16*sin(age*.71)+.13,-route-.32,.095*sin(age*.51)+.06)
    whale.scale=Vector3.ONE*maxf(.001,wide*life)
    calf.position=Vector3(x-5.31*wide*cos(route),wrapf(path+4.96+.69*sin(age*.45),-19.,19.)-path,-19.)
    calf.rotation=Vector3(-.25,-route-.32,-.13)
    calf.scale=whale.scale*.65
    var wings=(1.-smoothstep(.42,.68,habitat))*(palette_mix[0]+palette_mix[1])
    ray.visible=wings>.005
    var manta_turn=age*.24+palette_mix[1]*.82
    ray.position=Vector3(cos(manta_turn)*(5.35-2.37*palette_mix[1])*wide,wrapf(path+.39+sin(age*.63)*.56+1.24*(1.-life),-10.,10.)-path,-6.6)
    ray.rotation=Vector3(.29*sin(age*1.07),-PI*.5-manta_turn,-.16)
    ray.scale=Vector3.ONE*wide*(.78+.65*(1.-life))*maxf(wings,.001)
    for i in bodies.size():
        var data=bodies[i]
        var jelly=data[0]
        var r=data[1]
        var z=data[3]
        var fx=(.37 if i==0 else -.36) if i<2 else sin(r*51.)*.35
        var drift=path+age*(.145+r*.091)+r*z*2.6
        var bloom=smoothstep(.096,.62,habitat)
        jelly.position=Vector3((fx+.06*sin(age*.3+i))*aspect*z,wrapf(drift,-z*1.1,z*1.1)-path,-z)
        jelly.scale=Vector3.ONE*data[2]*(.61+.82*bloom if i<2 else .18+1.29*bloom)
        jelly.visible=absf(jelly.position.y+path)<z*.68+2.25
        jelly.rotation=Vector3(.2,.65*i,.22*sin(age*.75+i))
    # Stagger the pairs so a school is always in view when the pod stops.
    # The tangent to each orbit turns all fish smoothly at the edges.
    for i in shoals.size():
        var d=SCHOOL_Z[i]
        var half=SCHOOL_HALF_PERIOD[i]
        var turning=age*(.214-.022*i)+i*1.9-.83
        var reach=d*aspect*.317
        var arc=d*.124
        var band=wrapf(path+SCHOOL_Y[i]+sin(age*.94+i)*.44,-half,half)
        shoals[i].position=Vector3(reach*sin(turning),band-path,arc*cos(turning)-d)
        shoals[i].rotation.y=atan2(arc*sin(turning),reach*cos(turning))+PI*(i%2)
