extends Node3D

const GRADE = .125
const VIEWS = [
    [-0.67, 0., 0.0, -4.5, 51.5, 1.84],
    [0.37, 5.2, -44., 3.2, 52., 1.55],
    [-1.56, 7.94, 49., 4., 52., 1.58],
    [2.3, 13.26, -42., -8.8, 39., 1.29],
    [-1.57, 19.8, 0., -3.1, 38., 1.87],
    [-1.68, 6.0, -17.5, 1., 52., 1.67]
]
var cam = Camera3D.new()
var selector=preload("res://selector.gd").new()
# Rendering cost and the input layout are independent in browser builds.
var web = OS.has_feature("web") or "--web-test" in OS.get_cmdline_user_args()
var mobile = OS.has_feature("mobile") or "--mobile-test" in OS.get_cmdline_user_args() or OS.has_feature("web_android") or OS.has_feature("web_ios")
var touch_layout=preload("res://touch_layout.gd").new()
var quality_menu
var high_quality=false
var quality_meshes=[]
var district_render=preload("res://block_render.gd").new()
var current_view = 0
var catalog = {}
var materials = {}
var velocity = Vector2.ZERO
var touch_left = -1
var touch_right = -1
var stick = Vector2.ZERO
var stick_origin = Vector2.ZERO
var look_origin = Vector2.ZERO
var look_start = 0
var walking = false
var meter = Label.new()
var checking = "--capture" in OS.get_cmdline_user_args()
var mouse_look = false
var cam_y = 1.8
var sun:DirectionalLight3D
var env:Environment
var pilot=preload("res://pilot.gd").new()
var bench="--runner-movie" in OS.get_cmdline_user_args() or "--runner-check" in OS.get_cmdline_user_args() or "--runner-photo" in OS.get_cmdline_user_args()
var gestures:Control
var matchplay=preload("res://first_circle.gd").new()

func level(s:float)->float:
    return -GRADE*(minf(s,25.)+maxf(0.,s-35.))

func road_material(road):
    var m = ShaderMaterial.new()
    m.shader = load("res://road.gdshader")
    m.set_shader_parameter("asphalt",road)
    var base = "res://art/"+("asphalt_04" if road else "worn_concrete_floor")+"_"
    for pair in [["gravel","color"],["norms","normal"],["arm","arm"]]:
        m.set_shader_parameter(pair[0],load(base+pair[1]+".jpg"))
    m.set_shader_parameter("patchy",load("res://art/asphalt_02_color.jpg"))
    return m

func place(key:String,x:float=0,s:float=0,dy:float=0,yaw:float=0,size:float=1)->Node3D:
    if not catalog.has(key):
        catalog[key] = load("res://art/"+key+".glb")
    var obj:Node3D = catalog[key].instantiate()
    add_child(obj)
    obj.position=Vector3(x,level(s)+dy,-s)
    obj.rotation.y=deg_to_rad(yaw)
    obj.scale=Vector3.ONE*size
    for part in obj.find_children("*","MeshInstance3D",true,false):
        if key == "coast" or ((mobile or web) and (s>44. or key=="oak" or key=="willow" or x>13. or x < -12.)):
            part.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
        if mobile or web:
            if key=="palm_far":
                part.lod_bias=.92
            elif key in ["oak","willow"]:
                part.lod_bias=.62 if s<44. else .22
            elif key in ["hedge","garden"]:
                part.lod_bias=.26
            elif key.begins_with("house_") and abs(s-16.)>17.:
                part.lod_bias=.24
            if key=="oak" and s>42.:
                part.visibility_range_end=91.
        for i in part.mesh.get_surface_count():
            var mat=part.mesh.surface_get_material(i)
            if not mat: continue
            var id=mat.resource_name.get_slice(".",0)
            if key=="canopy":
                part.set_surface_override_material(i,materials.wood if id=="Fluted bark" else materials.crown)
                part.lod_bias=1.36 if mobile else 1.64
            elif id=="Garden" and (key.begins_with("home_") or key.begins_with("house_")) and not part.name.begins_with("Inside"):
                part.set_surface_override_material(i,materials.hedgerow)
            elif id=="Brushed paint and masonry" and (key.begins_with("home_") or key.begins_with("house_")):
                part.set_surface_override_material(i,materials.rooms if part.name.begins_with("Inside") else materials.siding)
            elif key=="diner" and id in ["Warm cast concrete","Weathered sand"]:
                part.set_surface_override_material(i,materials[id])
            elif materials.has(id) and key in ["streetscape","coast","palm","palm_far"]:
                part.set_surface_override_material(i,materials[id])
            elif id.contains("leaves") or id.begins_with("shrub"):
                mat.transparency=BaseMaterial3D.TRANSPARENCY_ALPHA_SCISSOR
                mat.alpha_scissor_threshold=.43
                mat.cull_mode=BaseMaterial3D.CULL_DISABLED
                mat.backlight_enabled=true
                mat.backlight=Color(.23,.29,.068)
            elif id=="light" and key=="streetscape":
                mat.emission_enabled=true
                mat.emission=Color(.07,1.,.51)
                mat.emission_energy_multiplier=3.0
        if key not in ["ark_liner","ark_bridge","ark_pier","ark_garden","cache"]:
            part.layers=2
        if key=="ark_garden":part.layers=4
        if web:
            web_detail(part,key)
        if (mobile or web) and key!="coast":
            var casts=key in ["oak","willow","palm_far","hedge","garden","cache"]
            var shadow_lod=0.
            if key in ["palm","palm_far","oak"]:shadow_lod=.16
            elif key=="willow" or (key=="cache" and part.name in ["Lid","Shell"]):shadow_lod=.32
            quality_meshes.append([part,0.,0.,0,casts,shadow_lod,null])
    if web or mobile or key.begins_with("home_"):district_render.prepare(obj,key,not web,web or mobile)
    return obj

func web_detail(part:MeshInstance3D,key:String):
    # Keep the skyline, street and walls intact. Cull detail hidden inside
    # buildings or too small to see across the district.
    var reach=0.
    if key in ["oak","willow"]:
        part.lod_bias=minf(part.lod_bias,.29)
        reach=80.
    elif key=="palm_far":
        part.lod_bias=.36
        reach=96.
    elif key in ["hedge","garden"]:
        reach=40.
    elif key=="canopy":
        part.lod_bias=.72
    elif key in ["hydrant","pickup","diner"]:
        part.lod_bias=.56
    elif key.begins_with("home_") or key.begins_with("house_"):
        if part.name=="Garden":
            part.lod_bias=.28
            reach=42.
        elif part.name in ["Enamel and hardware","Lit fixtures","Amber practical bounce"]:
            reach=39.
    if reach>0.:
        part.visibility_range_end=reach
        part.visibility_range_end_margin=2.
    if key in ["palm_far","hedge","garden","cache","barricade","worksign"] or part.name.begins_with("Inside"):
        part.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF

func lighting():
    var node=WorldEnvironment.new()
    env=Environment.new()
    node.environment=env
    add_child(node)
    env.background_mode=Environment.BG_SKY
    env.sky=Sky.new()
    var panorama=PanoramaSkyMaterial.new()
    panorama.panorama=load("res://art/pacific.hdr")
    panorama.energy_multiplier=1.85 if web else .68
    env.sky.sky_material=panorama
    env.sky.radiance_size=Sky.RADIANCE_SIZE_64 if web else Sky.RADIANCE_SIZE_256
    env.sky_rotation=Vector3(0,1.58,0)
    env.ambient_light_source=Environment.AMBIENT_SOURCE_COLOR if web else Environment.AMBIENT_SOURCE_SKY
    env.ambient_light_sky_contribution=.74
    env.ambient_light_color=Color(.84,.9,1.) if web else Color(.84,.80,.83)
    env.ambient_light_energy=.55 if web else .73
    env.reflected_light_source=Environment.REFLECTION_SOURCE_SKY
    env.tonemap_mode=Environment.TONE_MAPPER_LINEAR if web else Environment.TONE_MAPPER_ACES
    env.tonemap_exposure=1. if web else .92
    env.tonemap_white=4.8
    env.ssao_enabled=not (mobile or web)
    env.ssao_radius=1.7
    env.ssao_intensity=4.4
    env.ssao_power=1.55
    env.ssao_detail=.72
    env.ssil_enabled=not (mobile or web)
    env.ssil_intensity=.45
    env.ssil_radius=2.9
    env.glow_enabled=not web
    env.glow_intensity=.39
    env.glow_bloom=.021
    env.glow_hdr_threshold=1.4
    env.fog_enabled=true
    env.fog_light_color=Color(.49,.646,.865)
    env.fog_density=.00082
    env.fog_sky_affect=.005
    env.fog_light_energy=1.03
    env.adjustment_enabled=not web
    env.adjustment_contrast=1.035
    env.adjustment_saturation=1.19
    sun=DirectionalLight3D.new()
    add_child(sun)
    sun.light_color=Color(1.,.89,.746)
    sun.light_energy=.88 if web else 2.19
    sun.light_angular_distance=.59
    sun.shadow_enabled=not (web and mobile)
    sun.directional_shadow_max_distance=58 if mobile else 96
    sun.shadow_bias=.31 if web else .046
    sun.shadow_normal_bias=1.48 if web else .85
    sun.directional_shadow_blend_splits=true
    sun.look_at(Vector3(-.71,-.79,-.74),Vector3.UP)
    if web:
        # A single nearby shadow map on desktop. Touch devices use the
        # contact shadows under the runner and street props.
        sun.directional_shadow_mode=DirectionalLight3D.SHADOW_ORTHOGONAL
        sun.directional_shadow_max_distance=18.
        sun.directional_shadow_split_1=.36
    elif not mobile:
        var probe=ReflectionProbe.new()
        add_child(probe)
        probe.position=Vector3(4.,1.,-14.)
        probe.size=Vector3(28.,15.,32.)
        probe.max_distance=118
        probe.box_projection=true
        probe.enable_shadows=true

var buildings=[]
var floor_banks={}
var room_lights=[]
var light_grid={}
var lit=[]
var last_light_pos=Vector3.INF

func register_house(model,key):
    var base=pilot.interiors.entries.size()
    pilot.register_building(model,key)
    for i in range(base,pilot.interiors.entries.size()):
        var door=pilot.interiors.entries[i]
        var local=model.to_local(door)
        floor_banks[door]=7 if key=="diner" or local.z>1.45 else 4
    buildings.append([model,key])
    for part in model.find_children("*","MeshInstance3D",true,false):
        if part.name.begins_with("Inside"):
            part.visibility_range_end=18. if web else (27. if mobile else 48.)
            part.visibility_range_end_margin=2.
        if not (mobile or web) and key.begins_with("home_") and not part.name.begins_with("Inside"):
            part.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_ON

func furnish_lights():
    for spot in pilot.interiors.lamps:
        var light=OmniLight3D.new()
        light.position=spot
        light.light_color=Color("#93ffe3") if spot.z< -100. else Color("#ffce93")
        light.light_energy=1.65
        light.omni_range=4.75
        light.light_specular=.52
        light.hide()
        add_child(light)
        room_lights.append(light)
        var range_m=17. if not (mobile or web) else 12.5
        for i in range(floori((spot.x-range_m)/12.),floori((spot.x+range_m)/12.)+1):
            for j in range(floori((spot.z-range_m)/12.),floori((spot.z+range_m)/12.)+1):
                var idx=i*256+j
                if not light_grid.has(idx):light_grid[idx]=[]
                light_grid[idx].append(light)
    update_lights()

func update_lights():
    # The street and sky light the exteriors. Only switch on fixtures
    # within a room or two of the camera to limit mobile light lists.
    # The seed bank is fully enclosed except for its port-side hatch.
    # Reject the city or the lab only when a whole aperture misses the view.
    var inside=cam.position.z< -106. and cam.position.z> -121. and absf(cam.position.x)<10. and cam.position.y< -2.55
    var hatch=inside or (cam.position.z> -106. and cam.position.z< -69. and cam.position.y< -.8)
    if hatch:
        for edge in cam.get_frustum():
            var center=Vector3(0.,-4.4,-106.)
            if edge.distance_to(center)>edge.normal.abs().dot(Vector3(1.71,1.63,.37)):
                hatch=false
                break
    var mask=1|(2 if not inside or hatch else 0)|(4 if inside or hatch else 0)
    if cam.cull_mask!=mask:cam.cull_mask=mask
    if last_light_pos.distance_squared_to(cam.position)<.09:return
    last_light_pos=cam.position
    var idx=floori(cam.position.x/12.)*256+floori(cam.position.z/12.)
    var group=light_grid.get(idx)
    for old in lit:
        if group==null or not group.has(old):old.hide()
    lit.clear()
    if group==null:return
    for light in group:
        var d=light.position.distance_squared_to(cam.position)
        var fade=1.-smoothstep(55.,105. if web else (152. if mobile else 285.),d)
        light.visible=fade>0. and (light.position.z> -100. or cam.position.y< -2.55)
        if light.visible:
            lit.append(light)
            light.light_energy=(2.25 if light.position.z< -100. else 1.65)*fade

func surfaces():
    materials.hedgerow=ShaderMaterial.new()
    materials.hedgerow.shader=load("res://hedgerow.gdshader")
    materials.hedgerow.set_shader_parameter("foliage",load("res://art/hedgerow_color.png"))
    materials.hedgerow.set_shader_parameter("relief",load("res://art/hedgerow_normal.png"))
    for id in ["siding","rooms","Warm cast concrete","Weathered sand"]:
        var finish=ShaderMaterial.new()
        finish.shader=load("res://finishes.gdshader")
        finish.set_shader_parameter("interior",id=="rooms")
        finish.set_shader_parameter("diner",id in ["Warm cast concrete","Weathered sand"])
        finish.set_shader_parameter("pigment",Color("#c6baa8") if id=="Warm cast concrete" else Color("#dbd0b9"))
        for channel in [["stone","grain","color"],["pits","fibres","normal"],["aggregate","polish","arm"]]:
            finish.set_shader_parameter(channel[0],load("res://art/rough_concrete_"+channel[2]+".jpg"))
            finish.set_shader_parameter(channel[1],load("res://art/fine_grained_wood_"+channel[2]+".jpg"))
        materials[id]=finish

func district():
    surfaces()
    materials.asphalt=road_material(true)
    materials.paving=road_material(false)
    materials.curb=materials.paving
    for pair in [["city","city"],["surf","bay_water"]]:
        var shader=ShaderMaterial.new()
        shader.shader=load("res://"+pair[1]+".gdshader")
        materials[pair[0]]=shader
    for palm in [true,false]:
        var bark=ShaderMaterial.new()
        bark.shader=load("res://bark.gdshader")
        var prefix="res://art/"+("palm_tree_bark_" if palm else "bark_brown_01_")
        bark.set_shader_parameter("palm",palm)
        bark.set_shader_parameter("skin",load(prefix+"color.jpg"))
        bark.set_shader_parameter("bumps",load(prefix+"normal.jpg"))
        bark.set_shader_parameter("channels",load(prefix+"arm.jpg"))
        materials["trunk" if palm else "wood"]=bark
        var leaves=ShaderMaterial.new()
        leaves.shader=load("res://palm.gdshader" if palm else "res://leaves.gdshader")
        if not palm:leaves.set_shader_parameter("blades",load("res://art/oak_island_tree_02_leaves_diff_1k.png"))
        materials["leaf" if palm else "crown"]=leaves
    materials.hills=ShaderMaterial.new()
    materials.hills.shader=load("res://ridge.gdshader")
    materials.hills.set_shader_parameter("crags",load("res://art/asphalt_04_color.jpg"))
    materials.teak=ShaderMaterial.new()
    materials.teak.shader=load("res://teak.gdshader")
    materials.teak.set_shader_parameter("fibres",load("res://art/fine_grained_wood_color.jpg"))
    materials.teak.set_shader_parameter("bumps",load("res://art/fine_grained_wood_normal.jpg"))
    place("streetscape")
    for vessel in ["ark_liner","ark_bridge","ark_pier","ark_garden","lighthouse"]:
        if not ResourceLoader.exists("res://art/"+vessel+".glb"):continue
        var structure=place(vessel)
        for part in structure.find_children("*","MeshInstance3D",true,false):
            if vessel=="ark_garden":
                part.visibility_range_end=35.
                part.visibility_range_end_margin=3.
                part.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
            elif vessel=="lighthouse":
                part.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
            elif part.name.begins_with("detail"):
                part.visibility_range_end=54. if web or mobile else 92.
                part.visibility_range_end_margin=3.
                part.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
            for i in part.mesh.get_surface_count():
                var mat=part.mesh.surface_get_material(i)
                match mat.resource_name.get_slice(".",0):
                    "teak":part.set_surface_override_material(i,materials.teak)
                    "gulls":
                        var flock=ShaderMaterial.new()
                        flock.shader=preload("res://gulls.gdshader")
                        part.set_surface_override_material(i,flock)
                        part.extra_cull_margin=4.5
                        part.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
                    "bioglass":
                        mat.transparency=BaseMaterial3D.TRANSPARENCY_ALPHA
                        mat.albedo_color=Color(1.,1.,1.,.25)
                        mat.cull_mode=BaseMaterial3D.CULL_DISABLED
                        mat.metallic_specular=.7
                        mat.roughness=.12
                        part.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
                    "biolight":
                        mat.emission_enabled=true
                        mat.emission=Color(.10,.59,.42)
                    "bridge_glass":
                        mat.transparency=BaseMaterial3D.TRANSPARENCY_ALPHA
                        mat.albedo_color=Color(1.,1.,1.,.18)
                        mat.cull_mode=BaseMaterial3D.CULL_DISABLED
                        part.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
                    "detail_lamp":
                        mat.emission_enabled=true
                        mat.emission=Color(.13,.5,.5)
                        mat.emission_energy_multiplier=1.4
    floor_banks[pilot.interiors.harbor.GATE]=4
    var panorama=place("coast")
    panorama.scale=Vector3(1.,.91,1.)
    panorama.position.y=-1.64
    register_house(place("diner",8.55,15.92,.154),"diner")
    for lot in [[-8.01,17.7,"blue"],[-8.01,4.7,"yellow"],[-8.01,-8.3,"rose"],[-8.01,42.1,"yellow"],[-8.01,55.1,"rose"],[8.55,42.1,"rose"],[8.55,-4.68,"blue"]]:
        var home = place("home_"+lot[2],lot[0],lot[1],.154,0 if lot[0]<0 else 180)
        if lot[0]>0:home.scale.z=-1.
        register_house(home,"home_"+lot[2])
    var truck=place("pickup",6.91,18.3,.143, -5.)
    truck.basis=Basis(Vector3.RIGHT,-atan(GRADE))*Basis(Vector3.UP,deg_to_rad(-5.0))
    place("hydrant",5.65,11.38,.157,35)
    place("hydrant",-5.61,38.5,.157,85)
    if ResourceLoader.exists("res://art/canopy.glb"):
        place("canopy",-5.95,2.55,.14)
    for pair in [[-6.3,21.,1.24,205.],[6.88,3.2,2.1,125.],[-27.,56.2,1.65,-20.],[6.5,51.6,1.82,64.]]:
        place("willow",pair[0],pair[1],.134,pair[3],pair[2])
    for pair in [[-30.,-2.,1.62],[31.,-3.,1.55],[-19.1,24.08,.70],[23.65,36.42,.76],[-29.,6.,.76],[27.,5.43,1.04],[-23.6,36.42,.65],[20.8,24.08,.74]]:
        place("oak",pair[0],pair[1],.11,randf_range(0,360),pair[2])
    for pair in [[7.16,22.68,1.17],[-7.24,7.63,.93],[-8.23,37.7,1.21],[8.05,47.7,.72],[-7.55,49.8,.89]]:
        place("palm",pair[0],pair[1],.14,randf_range(-120,120),pair[2])
    for side in [-1,1]:
        place("palm",6.87*side,63.9,.15,side*33.,.95)
        place("hedge",side*11.3,73.7,.1,65.,1.47)
        place("palm_far",side*9.1,74.,.15,side*45.,1.08)
        for seed_pos in ([10.22,22.,47.] if side<0 else [5.3,6.2,22.12,23.]):
            place("hedge",side*7.54,seed_pos,.13,randf_range(-150,150),randf_range(.54,.91))
            place("garden",side*7.08,seed_pos-.42,.14,randf_range(-150,150),randf_range(.81,1.47))


    # The four cross-street lots on each side share the same sidewalk grade.
    for sign_x in [-1,1]:
        for lot in [[26.,22.2,90.,"rose"],[40.,22.3,90.,"blue"],[30.,38.,-90.,"yellow"],[47.,38.,-90.,"blue"],[60.,29.,0. if sign_x<0 else 180.,"rose"]]:
            if lot[0] in [26.,30.,40.,47.]:
                var home=place("home_"+lot[3],sign_x*lot[0],lot[1],.12,lot[2])
                home.position.y=-3.029
                register_house(home,"home_"+lot[3])
                continue
            var backdrop=place("house_"+lot[3],sign_x*lot[0],lot[1],.12,lot[2])
            for item in backdrop.find_children("*","MeshInstance3D",true,false):
                item.lod_bias=.14
                item.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
        for distance in [17.,36.,52.]:
            place("palm_far",distance*sign_x,24.62 if distance==17. else 23.5,.14,distance*6.,1.)
            place("palm_far",(distance+5.)*sign_x,36.57,.14,distance*22.,.79)
    var crest=place("house_rose",.05,-39.9,.05,90.)
    for mesh in crest.find_children("*","MeshInstance3D",true,false):
        mesh.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
        mesh.lod_bias=.18
    # Extend the playable blocks to the crest and the bay overlook.
    for lot in [[-8.01,-21.3,"yellow"],[8.55,-17.68,"rose"],[8.55,-30.68,"yellow"],[8.55,55.1,"blue"]]:
        var home=place("home_"+lot[2],lot[0],lot[1],.154,0 if lot[0]<0 else 180)
        if lot[0]>0:home.scale.z=-1.
        register_house(home,"home_"+lot[2])
    for p in [[-6.15,-5.95,.98],[6.68,-10.,.79],[-6.72,-22.,.81],[6.24,-26.,1.07],[-5.68,-32.5,.75]]:
        place("palm_far",p[0],p[1],.145,p[1]*18.,p[2])
    for p in [[-6.88,-14.5,1.66],[7.09,-20.4,1.7],[-5.92,-36.8,2.1],[6.71,-32.7,1.62]]:
        var tree=place("oak",p[0],p[1],.04,30.-p[0]*15,p[2])
        for mesh in tree.find_children("*","MeshInstance3D",true,false):
            mesh.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
            mesh.lod_bias=.3

func view(i):
    if matchplay.is_inside_tree():matchplay.arena.stop_input()
    pilot.leave()
    if matchplay.is_inside_tree():matchplay.sync()
    if Input.mouse_mode==Input.MOUSE_MODE_CAPTURED:Input.mouse_mode=Input.MOUSE_MODE_VISIBLE
    mouse_look=false
    current_view = i
    var a=VIEWS[i]
    cam_y=a[5]
    cam.position=Vector3(a[0],level(a[1])+cam_y,-a[1])
    cam.rotation_degrees=Vector3(a[3],a[2],0.)
    cam.fov=a[4]
    walking=false
    velocity=Vector2.ZERO

func fit_detail():
    # Keep the HUD at device resolution. Only the 3D framebuffer scales.
    var pixels=get_window().size
    if web and not mobile and pixels.y>0:
        # A narrow desktop sidebar stays upright. Scale only the canvas
        # controls, keeping the 3D framebuffer at its actual pixel size.
        var ratio=float(pixels.x)/pixels.y
        var ui_scale=lerpf(1.55,1.,smoothstep(.65,1.18,ratio))
        if not is_equal_approx(get_window().content_scale_factor,ui_scale):
            get_window().content_scale_factor=ui_scale
    var budget=540000. if mobile else 1100000.
    if not web:budget=1458000.
    if high_quality:budget=2350000. if mobile else 3456000.
    get_viewport().scaling_3d_scale=clampf(sqrt(budget/maxf(1.,pixels.x*pixels.y)),.25,1.)

func set_quality(high:bool,save=true):
    high_quality=high
    var viewport=get_viewport()
    fit_detail()
    viewport.mesh_lod_threshold=1.48 if high else (6. if web and mobile else (4.5 if web else 3.))
    viewport.msaa_3d=(Viewport.MSAA_2X if web else Viewport.MSAA_4X) if high else (Viewport.MSAA_DISABLED if web else Viewport.MSAA_2X)
    sun.shadow_enabled=high or not (web and mobile)
    sun.directional_shadow_mode=DirectionalLight3D.SHADOW_ORTHOGONAL if web and not high else DirectionalLight3D.SHADOW_PARALLEL_2_SPLITS
    sun.directional_shadow_max_distance=(39. if web else 65.) if high else (18. if web else 39.)
    for row in quality_meshes:
        var mesh=row[0]
        if not is_instance_valid(mesh):continue
        mesh.lod_bias=(maxf(row[1],1.) if high else row[1])
        if high and web and row[1]<.5:
            # Keep fine silhouettes on nearby foliage. The fine detail of
            # trees a block away projects to less than one pixel.
            mesh.lod_bias=maxf(.48,row[1]*1.65)
        if row[2]>0.:mesh.visibility_range_end=row[2]*1.65 if high else row[2]
        mesh.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_ON if high and row[4] else row[3]
        if row[6]!=null:row[6].hide()
        if row[5]>0. and mesh.cast_shadow==GeometryInstance3D.SHADOW_CASTING_SETTING_ON:
            # Keep all visible surfaces and use their imported lower-detail
            # indices only when rendering into the smaller sun depth map.
            if row[6]==null:
                var caster=mesh.duplicate(0)
                caster.name="SunDepth"
                caster.transform=Transform3D.IDENTITY
                caster.lod_bias=row[5]
                caster.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY
                mesh.add_child(caster,false,Node.INTERNAL_MODE_BACK)
                row[6]=caster
            mesh.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
            row[6].visibility_range_end=mesh.visibility_range_end
            row[6].show()
    if save and not bench and not "--web-test" in OS.get_cmdline_user_args():
        var prefs=ConfigFile.new()
        prefs.set_value("video","high",high_quality)
        prefs.save("user://graphics.cfg")

func setup_quality():
    add_child(touch_layout)
    touch_layout.hide()
    if not (web or mobile) or not pilot.available:return
    if mobile:touch_layout.setup(self)
    var prefs=ConfigFile.new()
    var saved=prefs.load("user://graphics.cfg")!=OK or prefs.get_value("video","high",true)
    if bench or "--web-test" in OS.get_cmdline_user_args():saved=true
    set_quality(saved or "--high-quality" in OS.get_cmdline_user_args(),false)
    get_viewport().size_changed.connect(fit_detail)
    quality_menu=preload("res://quality_menu.gd").new()
    add_child(quality_menu)
    quality_menu.setup(self)

func _ready():
    seed(213)
    if not web:get_viewport().use_occlusion_culling=true
    if web:
        var viewport=get_viewport()
        viewport.msaa_3d=Viewport.MSAA_DISABLED
        viewport.screen_space_aa=Viewport.SCREEN_SPACE_AA_DISABLED
        viewport.mesh_lod_threshold=6. if mobile else 4.5
    add_child(cam)
    cam.near=.045
    cam.far=1850
    cam.current=true
    lighting()
    add_child(pilot)
    district()
    pilot.setup(self,cam)
    if not pilot.available or checking or "--verify" in OS.get_cmdline_user_args():view(0)
    if pilot.available:
        add_child(matchplay)
        matchplay.setup(self)
    furnish_lights()
    if mobile:
        if pilot.available:
            gestures=preload("res://gestures.gd").new()
            add_child(gestures)
            gestures.setup(self,pilot)
    if pilot.available:
        add_child(selector)
        selector.setup(pilot,mobile)
    meter.position=Vector2(34,220 if mobile else 179)
    meter.add_theme_color_override("font_shadow_color",Color.BLACK)
    meter.add_theme_constant_override("shadow_offset_x",1)
    meter.add_theme_constant_override("shadow_offset_y",2)
    meter.visible=false
    add_child(meter)
    # Building setup may refine visibility after placement.
    for row in quality_meshes:
        row[1]=row[0].lod_bias
        row[2]=row[0].visibility_range_end
        row[3]=row[0].cast_shadow
    setup_quality()
    if bench and not pilot.available:
        print("No player model selected")
        get_tree().quit(2)
        return
    if bench:
        var qa=preload("res://review.gd").new()
        add_child(qa)
        if "--runner-movie" in OS.get_cmdline_user_args():
            qa.film(self,pilot)
        else:
            qa.test(self,pilot,"--runner-photo" in OS.get_cmdline_user_args())
    elif checking:
        capture()
    elif "--verify" in OS.get_cmdline_user_args():
        verify()

func capture():
    for i in range(VIEWS.size()):
        view(i)
        for unused in (35 if i==0 else 10):
            await RenderingServer.frame_post_draw
        var path = ProjectSettings.globalize_path("res://../proof/")+("mobile" if mobile else "bay")+str(i+1)+".jpg"
        var shot = get_viewport().get_texture().get_image()
        print(path," ",shot.save_jpg(path,.97)," ",shot.get_size()," ",RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME)," triangles")
    get_tree().quit()

func look(delta: Vector2):
    cam.rotation.y-=delta.x
    cam.rotation.x=clampf(cam.rotation.x-delta.y,-1.13,1.27)

func switch_mode():
    if not pilot.available:return
    touch_left=-1
    touch_right=-1
    stick=Vector2.ZERO
    if pilot.follow_on:
        view(0)
    else:
        mouse_look=false
        pilot.enter()
        matchplay.sync()

func _notification(what):
    if what==NOTIFICATION_APPLICATION_FOCUS_OUT and is_node_ready():
        Input.mouse_mode=Input.MOUSE_MODE_VISIBLE
        mouse_look=false
        if matchplay.is_inside_tree():matchplay.arena.stop_input()
        pilot.clear_input()
        stick=Vector2.ZERO
        touch_left=-1
        touch_right=-1

func _input(e):
    if checking or bench: return
    route_event(e)

var dive
var hidden_displays=[]
var resuming_mouse=false

func explore():
    if dive or not matchplay.can_dive():return
    dive=load("res://depth/dive.gd").new()
    matchplay.rescue.surf.stop()
    matchplay.rescue.horn.stop()
    selector.peek=0.
    selector.pinned=false
    selector._sync()
    resuming_mouse=Input.mouse_mode==Input.MOUSE_MODE_CAPTURED
    Input.mouse_mode=Input.MOUSE_MODE_VISIBLE
    mouse_look=false
    pilot.clear_input()
    matchplay.arena.stop_input()
    matchplay.hud.taps.clear()
    if gestures:gestures.taps.clear()
    for display in [pilot,matchplay.hud,selector,gestures,quality_menu,meter]:
        if display and display.visible:
            hidden_displays.append(display)
            display.hide()
    add_child(dive)
    dive.begin(self)

func surface():
    if not dive:return
    cam.make_current()
    dive.queue_free()
    dive=null
    for display in hidden_displays:display.show()
    hidden_displays.clear()
    pilot.clear_input()
    matchplay.sync()
    if resuming_mouse and not mobile:Input.mouse_mode=Input.MOUSE_MODE_CAPTURED

func route_event(e):
    if dive:
        dive.handle(e)
        return
    if quality_menu and quality_menu.handle(e):return
    if web and mobile and e is InputEventMouse and e.device==InputEvent.DEVICE_ID_EMULATION:
        return
    if pilot.follow_on:
        if matchplay.hud.bag.handle(e):return
        if matchplay.hud.duel.handle(e):return
        if matchplay.hud.handle(e):
            if dive:get_viewport().set_input_as_handled()
            return
        if matchplay.hud.pulse.handle(e):return
        if matchplay.done() and not (e is InputEventKey and e.keycode in [KEY_ESCAPE,KEY_F3,KEY_F11]):return
    if selector.handle(e):
        if pilot.trial:matchplay.arena.stop_input()
        matchplay.sync()
        return
    if gestures and gestures.handle(e):return
    if e is InputEventKey and e.pressed and not e.echo:
        if e.physical_keycode==KEY_V:
            switch_mode()
            return
        if e.keycode==KEY_ESCAPE and Input.mouse_mode==Input.MOUSE_MODE_CAPTURED:
            Input.mouse_mode=Input.MOUSE_MODE_VISIBLE
            mouse_look=false
            return
    if pilot.follow_on and not (e is InputEventKey and (e.keycode in [KEY_ESCAPE,KEY_F3,KEY_F11] or (e.keycode>=KEY_1 and e.keycode<=KEY_6))):
        pilot.action(e)
        return
    if e is InputEventKey and e.pressed and not e.echo:
        if e.keycode>=KEY_1 and e.keycode<=KEY_6:
            view(e.keycode-KEY_1)
        if e.keycode==KEY_SPACE:
            view((current_view+1)%VIEWS.size())
        if e.keycode==KEY_R:
            view(0)
        if e.keycode==KEY_F3:
            meter.visible=not meter.visible
        if e.keycode==KEY_F11:
            var full=DisplayServer.window_get_mode()==DisplayServer.WINDOW_MODE_FULLSCREEN
            DisplayServer.window_set_mode(DisplayServer.WINDOW_MODE_WINDOWED if full else DisplayServer.WINDOW_MODE_FULLSCREEN)
        if e.keycode==KEY_ESCAPE:
            if mouse_look:
                mouse_look=false
                Input.mouse_mode=Input.MOUSE_MODE_VISIBLE
            else:
                if web:
                    if matchplay.is_inside_tree():matchplay.arena.stop_input()
                    if pilot.available:pilot.clear_input()
                    # Release any active sample before the browser tears down audio.
                    for kind in ["AudioStreamPlayer","AudioStreamPlayer3D"]:
                        for audio in find_children("*",kind,true,false):
                            if audio.playing:audio.stop()
                get_tree().quit()
    if e is InputEventMouseButton and not OS.has_feature("mobile"):
        if e.button_index in [MOUSE_BUTTON_LEFT,MOUSE_BUTTON_RIGHT]:
            mouse_look=e.pressed
            Input.mouse_mode=Input.MOUSE_MODE_CAPTURED if mouse_look else Input.MOUSE_MODE_VISIBLE
        if e.pressed and e.button_index in [MOUSE_BUTTON_WHEEL_UP,MOUSE_BUTTON_WHEEL_DOWN]:
            cam.fov=clampf(cam.fov+(-3 if e.button_index==MOUSE_BUTTON_WHEEL_UP else 3),31.,72.)
    if e is InputEventMouseMotion and mouse_look:
        look(e.relative*.0021)
    if e is InputEventScreenTouch:
        var w=get_viewport().get_visible_rect().size.x
        if e.pressed:
            if e.position.x<w*.45:
                touch_left=e.index
                stick_origin=e.position
            else:
                touch_right=e.index
                look_origin=e.position
                look_start=Time.get_ticks_msec()
        else:
            if e.index==touch_left:
                stick=Vector2.ZERO
                touch_left=-1
            if e.index==touch_right:
                touch_right=-1
                if e.position.distance_to(look_origin)<14. and Time.get_ticks_msec()-look_start<230:
                    view((current_view+1)%VIEWS.size())
    if e is InputEventScreenDrag:
        if e.index==touch_left:stick=((e.position-stick_origin)/86.).limit_length()
        if e.index==touch_right:look(e.relative*.0027)

func _process(dt):
    if dive:return
    if quality_menu and quality_menu.opened:return
    update_lights()
    if checking or bench:return
    if pilot.follow_on:
        if matchplay.hud.bag.opened:
            matchplay.arena.inventory_step(minf(.074,dt))
            return
        if not matchplay.done() and not matchplay.windows.vaulting:pilot.step(minf(.074,dt))
        matchplay.step(minf(.074,dt))
        if meter.visible:
            meter.text="%s FPS  ·  %.1f m/s" % [Engine.get_frames_per_second(),pilot.speed]
        return
    var dir=Vector2(float(Input.is_physical_key_pressed(KEY_D))-float(Input.is_physical_key_pressed(KEY_A)),float(Input.is_physical_key_pressed(KEY_S))-float(Input.is_physical_key_pressed(KEY_W)))
    dir=(dir+stick).limit_length()
    if dir.length_squared()>.002:walking=true
    var turn=Vector2(float(Input.is_key_pressed(KEY_RIGHT))-float(Input.is_key_pressed(KEY_LEFT)),float(Input.is_key_pressed(KEY_DOWN))-float(Input.is_key_pressed(KEY_UP)))
    look(turn*dt*1.25)
    velocity=velocity.lerp(dir.rotated(-cam.rotation.y)*(5.7 if Input.is_key_pressed(KEY_SHIFT) else 3.25),1.-exp(-dt*12.))
    if walking:
        var p=Vector2(cam.position.x,cam.position.z)+velocity*dt
        p.x=clampf(p.x,-5.1,5.1)
        p.y=clampf(p.y,-32.,4.8)
        cam_y=lerpf(cam_y,1.72,1.-exp(-dt*5.))
        var step=0.15*smoothstep(4.87,5.1,absf(p.x)) if p.y> -25. else 0.
        cam.position=Vector3(p.x,level(-p.y)+cam_y+step,p.y)
    if meter.visible:
        meter.text="%s FPS  ·  %.1f ms" % [Engine.get_frames_per_second(),dt*1000.]

func verify():
    var ok=true
    for i in range(VIEWS.size()):
        var e=InputEventKey.new()
        e.keycode=KEY_1+i
        e.pressed=true
        _input(e)
        ok=ok and current_view==i and absf(cam.fov-VIEWS[i][4])<.001
        for frame in 3:
            await get_tree().process_frame
    view(0)
    var ev=InputEventScreenTouch.new()
    ev.index=1
    ev.pressed=true
    ev.position=Vector2(80,400)
    _input(ev)
    var move=InputEventScreenDrag.new()
    move.index=1
    move.position=Vector2(80,290)
    move.relative=Vector2(0,-110)
    _input(move)
    for i in 45: _process(1./60.)
    ok=ok and cam.position.z< -1.7 and cam.position.y<1.6
    ev.pressed=false
    _input(ev)
    ok=ok and stick==Vector2.ZERO
    ev.index=2
    ev.pressed=true
    ev.position=Vector2(1330,350)
    _input(ev)
    ev.pressed=false
    _input(ev)
    ok=ok and current_view==1
    var skyline=catalog.coast.get_state()
    var layers=[]
    for i in skyline.get_node_count():layers.append(str(skyline.get_node_name(i)))
    for layer in ["city","hills","surf"]:
        if not layers.has(layer):
            push_error("Bay panorama missing layer "+layer)
            ok=false
    print("BAYVIEW_SMOKE ", "PASS" if ok else "FAILED"," views=",VIEWS.size()," models=",catalog.keys()," api=",RenderingServer.get_current_rendering_method())
    get_tree().quit(0 if ok else 1)
