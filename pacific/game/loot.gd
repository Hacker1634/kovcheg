extends RefCounted
## An item keeps its own flight and pickup state after its container opens.
enum Phase { STOWED, FALLING, READY, TAKEN }
const REACH=2.24
const FLIGHT=.76
const THROW_RADII=[1.18,1.55,1.97,2.35]
const THROW_ANGLES=[1.04,.87,1.23,.67,1.44,.48,.29,.12,0.,-.36,-.61,-.95,-1.28,-1.54,-1.8,1.8]
var phase=Phase.STOWED
var level_id:int=0
var model:Node3D
var core=-1
var ammo=false
var shield:bool
var start:Transform3D
var mark:MeshInstance3D
var place=Vector2.ZERO
var floor_pos=Vector3.ZERO
var time=0.
var turn=0.
var delay=0.
var lift=.09
var spread=0.
var pull_from=Vector3.ZERO
var collector=null

func _init(world,mesh,is_shield,slot=-1,is_ammo=false):
    ammo=is_ammo
    core=slot
    model=mesh
    shield=is_shield
    start=model.global_transform
    lift=.17 if core>=0 else model.get_aabb().size.y*.5+.016
    delay=.38 if shield else .26
    turn=.73 if shield else -.54
    spread=1. if shield else -1.
    if core>=0:
        delay=.56 if ammo else .45
        if ammo:lift=.105
        spread=0.
        turn=0.
    mark=MeshInstance3D.new()
    var plane=PlaneMesh.new()
    plane.size=Vector2.ONE*.84
    var m=ShaderMaterial.new()
    m.shader=preload("res://loot_glow.gdshader")
    m.set_shader_parameter("tint",Color("#47bcff" if shield else "#66ffd4"))
    if core>=0:m.set_shader_parameter("tint",Color("#ffc457" if core==1 else "#72e3dc"))
    plane.material=m
    mark.mesh=plane
    mark.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
    mark.hide()
    world.add_child(mark)

func reset():
    collector=null
    phase=Phase.STOWED
    model.global_transform=start
    model.hide()
    mark.hide()

func launch(hero,center:Vector2,used:Array):
    if core<0:model.show()
    level_id=hero.level_id
    # Separate the landing points across the approach so the player can see both.
    var towards=center.direction_to(hero.at)
    var across=Vector2(towards.y,-towards.x)
    var side=spread if core<0 else (-1. if ammo else 1.)
    var alignment=across.dot(Vector2(start.origin.x,start.origin.z)-center)
    if core<0 and absf(alignment)>.001 and alignment*side<0.:side=-side
    # Prefer the usual short throw. On an oblique approach, widen the fan
    # until both items can be seen around the runner in the shoulder camera.
    var best=INF
    var axis=Vector2.RIGHT.rotated(-hero.camera_yaw())
    var front=Vector2.UP.rotated(-hero.camera_yaw())
    var shoulder=hero.shoulder/maxf(hero.arm_len,.75)
    var room=hero.interiors.entry_for(center)
    var ideal=1.04 if core<0 else .42
    # First try an open fan. In a narrow room, fan back across the available
    # floor rather than dropping the second object inside a wall or a shelf.
    for pass_idx in 2:
        for distance in THROW_RADII:
            # Radii are sorted and all remaining penalties are nonnegative.
            # Ties keep the earlier point, so these checks preserve the result.
            if distance>=best:break
            for angle in THROW_ANGLES:
                var lower_bound=distance+.67*absf(angle-ideal)
                if lower_bound>=best:continue
                var raw=center+(towards*cos(angle)+across*side*sin(angle))*distance
                var delta=raw-hero.at
                if pass_idx==0 and (delta.length()>REACH-.055 or delta.length()<.57):continue
                var p=hero.clamp_obstacles(raw,level_id)
                if pass_idx==0 and p.distance_squared_to(raw)>.001:continue
                if hero.interiors.entry_for(p)!=room:continue
                if absf(hero.ground(p,level_id)-start.origin.y+.51)>.44:continue
                delta=p-hero.at
                var overlap=false
                for other in used:
                    if p.distance_squared_to(other)<.56:overlap=true
                if overlap:continue
                var screen_dist=absf(delta.dot(axis)+delta.dot(front)*shoulder)
                var score=lower_bound+6.*maxf(0.,.79-screen_dist)
                score+=2.*p.distance_to(raw)+9.*maxf(0.,delta.length()-REACH)+6.*maxf(.53-delta.length(),0.)
                if score<best:
                    best=score
                    place=p
        if best<INF:break
    if best==INF:place=hero.at
    used.append(place)
    floor_pos=Vector3(place.x,hero.ground(place,level_id),place.y)
    mark.position=floor_pos+Vector3.UP*.021
    var dz=Vector2(0.,.20)
    mark.rotation.x=-atan((hero.ground(place+dz,level_id)-hero.ground(place-dz,level_id))/.4)
    phase=Phase.FALLING
    time=-delay

func can_take(hero):
    return phase==Phase.READY and level_id==hero.level_id and hero.at.distance_squared_to(place)<=REACH*REACH and hero.rise<.12 and absf(hero.ground(hero.at,level_id)-floor_pos.y)<.65 and hero.interiors.entry_for(place)==hero.interiors.entry_for(hero.at)

func take(who=null):
    collector=who
    phase=Phase.TAKEN
    time=0.
    pull_from=model.global_position
    mark.hide()

func step(dt,hero):
    if phase==Phase.STOWED or (phase==Phase.TAKEN and not model.visible):return
    time+=dt
    if time<0.:return
    if phase==Phase.FALLING and core>=0:
        model.visible=true
        model.scale=Vector3.ONE*maxf(.001,smoothstep(0.,.22,time))
    if phase==Phase.TAKEN:
        var w=smoothstep(.0,.24,time)
        model.global_position=pull_from.lerp((collector if collector else hero).actor.position+Vector3.UP*1.13,w)+Vector3.UP*.21*sin(PI*w)
        model.scale=Vector3.ONE*maxf(.001,1.-w*w)
        if w>=1.:model.hide()
        return
    if phase==Phase.FALLING and time<FLIGHT:
        # Keep the initial impulse vertical so the contents clear the rim.
        var u=time/FLIGHT
        var p=start.origin.lerp(floor_pos,smoothstep(.12,1.,u))
        p.y=lerpf(start.origin.y,floor_pos.y+lift,u)+6.25*u*(1.-u)
        model.global_position=p
        var rot=Basis(Vector3.UP,turn)*Basis(Vector3.RIGHT,-.08)
        if core>=0:rot=display_pose(hero,0.)
        model.global_basis=start.basis.slerp(rot,smoothstep(0.,1.,u))*Basis(Vector3.BACK,spread*.51*sin(PI*u))
        if core>=0:model.scale=Vector3.ONE*maxf(.001,smoothstep(0.,.22,time))
        return
    var t=time-FLIGHT
    if phase==Phase.FALLING:
        phase=Phase.READY
        mark.show()
    var settle=smoothstep(.14,.46,t)
    var bounce=clampf(t/.235,0.,1.)
    var h=lift+.49*bounce*(1.-bounce)+settle*(.245+.042*sin(3.2*t+spread))
    model.global_position=floor_pos+Vector3.UP*h
    model.global_basis=Basis(Vector3.UP,turn+spread*.71*t*settle)*Basis(Vector3.RIGHT,-.08-.22*settle)*Basis(Vector3.BACK,.05*sin(4.*t)*settle)
    if core>=0:model.global_basis=display_pose(hero,t)

func display_pose(hero,t):
    var toward=hero.cam.global_position-model.global_position
    toward.y=clampf(toward.y,0.,.48*toward.length())
    if toward.length_squared()<.001:return Basis.IDENTITY
    var b=Basis.looking_at(toward.normalized(),Vector3.UP,true)
    if ammo:return b*Basis(Vector3.UP,.27*sin(1.7*t))
    return b*Basis(Vector3.BACK,.13+.04*sin(t*2.7))*Basis(Vector3.UP,PI*.5+.29*sin(t*1.7))
