extends Node3D
## A participant has its own inventory, perception delay, navigation and animation clocks.
const NAMES=["Маяк","Кай","Ирис","Скай","Рио"]
const COLORS=[Color("#f65d3d"),Color("#eab657"),Color("#bb69eb"),Color("#69aefa"),Color("#8fc850")]
const FILL=1.30
var world
var g
var hero
var pilot
var interiors
var actor
var index=0
var title=""
var at=Vector2.ZERO
var level_id:int=0
var velocity=Vector2.ZERO
var heading=0.
var orbit=0.
var elevation=0.
var rise=0.
var shoulder=.4
var arm_len=2.
var alive=false
var hp=100.
var shield=0.
var hurt=0.
var show_bar=false
var on_screen=true
var refresh_pose=false
var active=-1
var unlocked=[false,false]
var ammo=[0,0]
var spare=[0,0]
var kits=0
var fill=0.
var draw_time=0.
var holder=Node3D.new()
var pack=Node3D.new()
var carry=preload("res://carry.gd").new()
var props=[]
var audio=[]
var route=PackedVector2Array()
var stop=0
var goal=Vector2.INF
var goal_level=0
var cache=-1
var wait=0.
var check_time=0.
var moving_time=0.
var stuck=0.
var target=null
var last_known=Vector2.INF
var last_level=0
var tracking=null
var memory=0.
var delay=0.
var next_shot=0.
var last_action=0.
var heal=0.
var move_time=0.
var intent=Vector2.ZERO
var roam_time=0.
var entered=0
var pickups=0
var scored=0
var age=0.
var defeated=0.
var tint=[]
const DISTANT=preload("res://art/suit_range.res")
const CAP=preload("res://art/cap.glb")
const BEANIE=preload("res://art/beanie.glb")
var costume:MeshInstance3D
var full_suit:Mesh
var fire_count=0

func ground(p,level=level_id):return pilot.ground(p,level)
func clamp_obstacles(p,level=level_id):return pilot.clamp_obstacles(p,level)
func camera_yaw():return heading
func occluded(p):return pilot.occluded(p)

func setup(owner_game,n):
    world=owner_game
    g=world.g
    pilot=g.hero
    hero=self
    interiors=pilot.interiors
    index=n
    title=NAMES[n]
    actor=preload("res://stride.gd").new()
    actor.template_actor=pilot.actor
    add_child(actor)
    for m in actor.body.find_children("*","MeshInstance3D",true,false):
        if m.material_override is ShaderMaterial:
            m.material_override.set_shader_parameter("team",COLORS[n])
            tint.append(m.material_override)
            m.lod_bias=.52 if g.street.mobile else .91
            if world.trim_poses and m.name=="char1":
                costume=m
                full_suit=m.mesh
                costume.mesh=DISTANT
    if n!=2:
        var anchor=BoneAttachment3D.new()
        actor.rig.add_child(anchor)
        anchor.bone_name="Head"
        var hat=(CAP if n in [0,3] else BEANIE).instantiate()
        anchor.add_child(hat)
        hat.transform=(actor.local_rig*actor.rig.get_bone_global_rest(actor.bones.Head)).affine_inverse()
    add_child(holder)
    add_child(pack)
    for i in 2:
        var prop=g.arena.make_core(i)
        holder.add_child(prop)
        props.append(prop)
    for stream in [g.arena.sounds.reef,g.arena.sounds.gale,g.sounds.cache_open,g.sounds.pickup,g.arena.sounds.refresh]:
        var player=AudioStreamPlayer3D.new()
        player.stream=stream.stream
        player.max_distance=33.
        player.unit_size=4.
        player.max_db=-4.
        player.max_polyphony=2
        add_child(player)
        audio.append(player)

func update_costume(cam:Camera3D,cutoff:float):
    if not costume:return
    # The distant mesh keeps the very same index levels and attributes.
    # Start beyond the last close-up transition and leave room for turns.
    var depth=(cam.position-actor.position-Vector3.UP).dot(cam.basis.z)
    if costume.mesh==DISTANT:
        if depth<cutoff:costume.mesh=full_suit
    elif depth>cutoff+2.:
        costume.mesh=DISTANT

func shutdown():
    target=null
    tracking=null
    level_id=0
    alive=false
    show_bar=false
    for player in audio:player.stop()
    hide()

func spawn(p,first_case):
    at=p
    level_id=0
    on_screen=true
    refresh_pose=false
    last_level=0
    tracking=null
    hp=100.
    shield=0.
    age=0.
    hurt=0.
    for mat in tint:mat.set_shader_parameter("impact",0.)
    alive=true
    defeated=0.
    show()
    actor.show()
    actor.rotation=Vector3.ZERO
    holder.hide()
    pack.hide()
    for mat in tint:mat.set_shader_parameter("impact",0.)
    velocity=Vector2.ZERO
    actor.carrying=false
    carry.reset()
    actor.clear_motion()
    actor.phase=index*.135
    actor.weight=0.
    actor.pace=0.
    actor.lean=0.
    actor.swivel=0.
    actor.position=Vector3(p.x,ground(p),p.y)
    active=-1
    ammo=[0,0]
    spare=[0,0]
    unlocked=[false,false]
    kits=0
    fill=0.
    heal=0.
    draw_time=0.
    last_action=0.
    move_time=0.
    moving_time=0.
    intent=Vector2.ZERO
    elevation=0.
    delay=0.
    memory=0.
    last_known=Vector2.INF
    pickups=0
    scored=0
    fire_count=0
    entered=0
    wait=.13*index
    defeated=0.
    check_time=.035*index
    next_shot=0.
    roam_time=0.
    cache=first_case
    if not available_case(cache):cache=choose_cache()
    seek_supplies()
    heading=pilot.goal_yaw(goal-at)
    orbit=heading
    actor.rotation.x=0.
    actor.rotation.y=heading
    actor.animate(0.,0.,0.,0.,0.,0.)

func head_for(p,level=0):
    goal=p
    goal_level=level
    stop=0
    stuck=0.
    route=world.nav.path(at,p,level_id,level)

func seek_supplies():
    if cache>=0:head_for(loot_point(cache),interiors.case_levels[cache])
    else:head_for(world.Stops[index])

# A lid records that a case opened, not that anyone claimed the contents.
# Use the actual floor point for scattered items and leave the room if contested.
func available_case(id):
    if id<0 or id>=g.cases.size():return false
    var c=g.cases[id]
    if c.age<0.:return true
    if c.items.size()<=2:return false
    var item=c.items[2]
    return item.phase in [item.Phase.FALLING,item.Phase.READY]

func loot_point(id):
    var c=g.cases[id]
    if c.age>=0. and available_case(id):return c.items[2].place
    return pilot.cases[id]

func choose_cache():
    var best=INF
    var which=-1
    for i in g.cases.size():
        if not available_case(i):continue
        var distance=at.distance_to(loot_point(i))
        if level_id!=interiors.case_levels[i]:distance+=8.
        if g.cases[i].age>=0.:distance-=1.5
        if pilot.cases[i].distance_to(g.center)>g.radius-1.:distance+=30.
        for other in world.units:
            if other!=self and other.alive and other.cache==i:distance+=19.
        if distance<best:
            best=distance
            which=i
    return which

func sound(i):
    audio[i].position=actor.position+Vector3.UP
    audio[i].play()

func equip(slot):
    if slot!=active:carry.begin(self,slot)
    active=slot
    unlocked[slot]=true
    actor.carrying=true
    holder.show()
    pack.show()
    fill=0.
    for i in 2:
        var dest=holder if i==slot else pack
        if props[i].get_parent()!=dest:props[i].reparent(dest,false)
        props[i].visible=unlocked[i]

func gather():
    if cache<0:return
    var c=g.cases[cache]
    var center=pilot.cases[cache]
    var level=interiors.case_levels[cache]
    var near=level==level_id and at.distance_to(center)<2.06 and interiors.entry_for(at)==c.entry and absf(ground(at)-interiors.cases[cache].y)<.64
    if near and level==1 and stop<route.size() and at.distance_squared_to(route[-1])>.10:return
    if c.age<0.:
        if near:
            if c.entry!=Vector3.INF:entered+=1
            g.open_at(cache,self)
            world.opened+=1
            sound(2)
            wait=1.35
            actor.collect(0.,true)
        elif stop>=route.size():
            cache=-1
        return
    if not near and stop<route.size():return
    if c.age<1.34 and near:return
    var loose=available_case(cache)
    if loose and not c.items[2].can_take(self):
        var pos=c.items[2].place
        if goal.distance_squared_to(pos)>.001:head_for(pos,level)
        if stop<route.size() or c.age<1.4:return
    if near or (loose and c.items[2].can_take(self)):
        # Each object can be claimed only once by either a bot or the player.
        for n in [2,3,1,0]:
            if n>=c.items.size():continue
            var item=c.items[n]
            if not item.can_take(self):continue
            if item.core>=0:
                var slot=item.core
                if item.ammo or unlocked[slot]:spare[slot]+=g.arena.CAP[slot]
                else:
                    ammo[slot]=g.arena.CAP[slot]
                    spare[slot]+=2*g.arena.CAP[slot]
                    if active<0 or ammo[active]+spare[active]==0:equip(slot)
                    else:
                        unlocked[slot]=true
                        equip(active)
            elif item.shield:shield=minf(100.,shield+35.)
            else:kits+=1
            item.take(self)
            sound(3)
            actor.collect(0.)
            pickups+=1
            world.looted+=1
            wait=.15
            return
    cache=-1
    if active<0 or ammo[active]+spare[active]<=0:
        cache=choose_cache()
    seek_supplies()
    roam_time=world.rng.randf_range(5.8,9.)

func perceive():
    var self_eye=actor.position+Vector3.UP*1.41
    var best=INF
    var seen=null
    for n in range(-1,world.units.size()):
        var other=pilot if n<0 else world.units[n]
        if other==self or (n>=0 and not other.alive):continue
        var delta=other.at-at
        var d=actor.position.distance_to(other.actor.position)
        if d>(25. if n<0 else 16.8) or d<.025:continue
        if n<0 and age<8. and other!=target:continue
        if d>5. and other!=target and Vector2.UP.rotated(-heading).dot(delta/d)<-.32:continue
        var score=d*(.71 if other==target else 1.)*(.92 if n<0 else 1.)
        if score>=best:continue
        if not world.clear(self_eye,other.actor.position+Vector3.UP*1.16):continue
        seen=other
        best=score
    if seen!=target:
        delay=world.rng.randf_range(.43,.88)
        move_time=0.
        if not seen and target and memory>0.:
            cache=-1
            head_for(last_known,last_level)
            roam_time=memory
    target=seen
    if target:
        tracking=target
        last_known=target.at
        last_level=target.level_id
        memory=6.5 if level_id!=0 or last_level!=0 else 2.85
    elif memory>0. and tracking and (tracking==pilot or tracking.alive):
        # A nearby runner on the stairs remains audible briefly after turning
        # the corner. No long-range position updates through walls.
        if at.distance_squared_to(tracking.at)<64. and (level_id!=0 or tracking.level_id!=0 or last_level!=0):
            var lot=interiors.lot_for(at)
            if lot and interiors.lot_for(tracking.at)==lot and (last_level!=tracking.level_id or last_known.distance_squared_to(tracking.at)>4.):
                last_known=tracking.at
                last_level=tracking.level_id
                cache=-1
                head_for(last_known,last_level)
                roam_time=memory

func engage():
    if next_shot>0. or delay>0. or fill>0. or heal>0. or draw_time>.0:return
    if not target or (target!=pilot and not target.alive):return
    if absf(angle_difference(heading,orbit))>.26:return
    if ammo[active]<=0:
        if spare[active]>0:
            fill=FILL
            audio[4].stream=g.arena.renew_audio[active]
            sound(4)
        elif unlocked[1-active] and ammo[1-active]+spare[1-active]>0:
            equip(1-active)
        else:
            target=null
            cache=choose_cache()
            seek_supplies()
        return
    var p=target.actor.position+Vector3.UP*1.14
    var origin=carry.effect_point(self)
    if not world.clear(actor.position+Vector3.UP*1.31,origin) or not world.clear(origin,p):return
    var d=actor.position.distance_to(target.actor.position)
    var chance=clampf(.56-d*.014,.22,.52)
    if target==pilot and age<18.:chance*=.58
    if target==pilot and pilot.speed>3.5:chance*=.73
    if target==pilot and pilot.rise>.12:chance*=.62
    var hit=world.rng.randf()<chance
    if not hit:
        var side=1. if world.rng.randi()%2==0 else -1.
        p+=Vector3.UP*world.rng.randf_range(-.47,.72)+Basis(Vector3.UP,heading).x*side*world.rng.randf_range(.73,1.52)
    world.flash_line(origin,p)
    ammo[active]-=1
    actor.pulse=1.
    sound(active)
    fire_count+=1
    world.shots+=1
    if target==pilot:world.returns+=1
    next_shot=world.rng.randf_range(.84,1.23) if active==1 or fire_count%3==0 else .25
    if not hit:return
    var amount=5. if active==0 else 11.
    if target==pilot:world.player_hurt(self,amount)
    else:target.damage(amount*.79,self)

func damage(points,who):
    if not alive:return
    var hit=minf(shield,points)
    shield-=hit
    hp=maxf(0.,hp-points+hit)
    hurt=.31
    if who:
        if who==pilot and target!=pilot:target=null
        last_known=who.at
        last_level=who.level_id
        tracking=who
        memory=6.5 if level_id!=0 or last_level!=0 else 3.
        if active>=0 and not target:
            orbit=pilot.goal_yaw(last_known-at)
            if world.clear(actor.position+Vector3.UP*1.38,who.actor.position+Vector3.UP*1.11):
                target=who
                delay=.38
                move_time=0.
            elif level_id!=last_level:
                cache=-1
                head_for(last_known,last_level)
                roam_time=memory
    if hp<=0.:
        alive=false
        show_bar=false
        target=null
        defeated=.66
        holder.hide()
        pack.hide()
        if active>=0:g.leave_bonus(at,active,level_id)
        world.eliminated(self,who)

func wander():
    if cache>=0:
        gather()
        return
    if stop<route.size() and (level_id!=0 or goal_level!=0):return
    if roam_time<=0. or stop>=route.size():
        roam_time=world.rng.randf_range(3.,6.)
        if memory>0. and (level_id!=last_level or last_known.distance_to(at)>1.):
            head_for(last_known,last_level)
            return
        if active<0 or (g.state==g.State.APPROACH and age<36. and world.rng.randf()<.32):
            cache=choose_cache()
            if cache>=0:
                seek_supplies()
                return
        var span=minf(16.,g.radius*.60)
        var dest=g.center+Vector2.RIGHT.rotated(world.rng.randf_range(-PI,PI))*world.rng.randf_range(1.,span)
        if g.state==g.State.APPROACH and age<28.:dest=world.Stops[world.rng.randi_range(0,4)]
        head_for(clamp_obstacles(dest,0))

func move_bot(dt):
    var to_center=g.center-at
    var danger=to_center.length()>g.radius-minf(2.2,g.radius*.23)
    var engaged=target!=null and active>=0 and heal<=0.
    var pursuit=engaged and not danger and level_id!=target.level_id
    var desired=Vector2.ZERO
    if danger and (goal_level!=0 or goal.distance_to(g.center)>g.radius*.74 or (stop>=route.size() and at.distance_to(goal)>.20)):
        cache=-1
        head_for(clamp_obstacles(g.center+Vector2.RIGHT.rotated(float(index)*1.4)*minf(g.radius*.4,2.4),0))
    if pursuit:
        if goal_level!=target.level_id or (move_time<=0. and goal.distance_squared_to(target.at)>2.25):
            cache=-1
            head_for(target.at,target.level_id)
            move_time=.65
    if engaged and not danger and not pursuit:
        var delta=target.at-at
        var d=delta.length()
        if move_time<=0.:
            move_time=world.rng.randf_range(.68,1.57)
            var k=world.rng.randf_range(-1.,1.)
            intent=delta.normalized()*clampf((d-9.)*.33,-1.3,1.4)+delta.normalized().orthogonal()*k*1.98
        desired=intent
        if not world.nav.clear_step(at,at+desired*.32,level_id):desired=Vector2.ZERO
    else:
        if wait<=0. and not danger and not pursuit:wander()
        if wait<=0.:
            while stop<route.size() and route[stop].distance_squared_to(at)<.035:stop+=1
            if stop<route.size():
                var delta=route[stop]-at
                desired=delta.normalized()*minf(delta.length()*9.,5.46 if danger else 4.12+.17*index)
    if heal>0.:desired*=.46
    if fill>0.:desired=desired.limit_length(3.2)
    for other in world.units:
        if other==self or not other.alive:continue
        if absf(actor.position.y-other.actor.position.y)>1.35:continue
        var away=at-other.at
        if away.length_squared()<.75:desired+=away.normalized()*(.87-away.length())*5.
    var gap=at-pilot.at
    if gap.length_squared()<.79 and absf(actor.position.y-pilot.actor.position.y)<=1.35:
        desired+=gap.normalized()*(.9-gap.length())*9.
    var prev=at
    velocity=velocity.move_toward(desired,dt*22.)
    var sub=maxi(1,ceili(velocity.length()*dt/.12))
    for i in sub:
        var proposed=at+velocity*dt/sub
        level_id=interiors.advance(at,proposed,level_id)
        at=clamp_obstacles(proposed,level_id)
    velocity=(at-prev)/maxf(.001,dt)
    if desired.length()>1. and velocity.length()<.48:
        stuck+=dt
        if stuck>.44:
            if engaged:move_time=0.
            head_for(goal,goal_level)
    else:stuck=0.
    if engaged:
        orbit=pilot.goal_yaw(target.at-at)
        elevation=clampf(atan2(target.actor.position.y-actor.position.y,maxf(.7,target.at.distance_to(at))),-.6,.46)
    elif velocity.length()>.24:orbit=pilot.goal_yaw(velocity)
    elif memory>0. and last_known.distance_to(at)>.2:orbit=pilot.goal_yaw(last_known-at)
    elif cache>=0:orbit=pilot.goal_yaw(pilot.cases[cache]-at)
    var turn=angle_difference(heading,orbit)
    heading=rotate_toward(heading,orbit,dt*(9.6 if engaged else 7.7))
    actor.facing_lock=engaged
    actor.aim_goal=1. if engaged and not danger else 0.
    actor.swivel=lerpf(actor.swivel,clampf(turn,-1.,1.),1.-exp(-dt*12.))
    actor.position=Vector3(at.x,ground(at),at.y)
    actor.rotation.y=heading
    moving_time+=dt
    var dist=at.distance_squared_to(pilot.at)
    var interval=.09 if dist>28.*28. else (.039 if dist>15.*15. else .0)
    if not on_screen:
        # Simulation, perception and interactions still run at full rate.
        # Keep a fresh pose when an effect will use the animated hand.
        interval=.135+.009*index
        if engaged and next_shot<=0. and delay<=0. and fill<=0. and draw_time<=0.:interval=0.
    elif engaged:interval=0.
    if refresh_pose or moving_time>=interval:
        var f=Vector2.UP.rotated(-heading)
        var grade=clampf((ground(at+f*.33)-ground(at-f*.33))/.66,-.24,.24)
        actor.animate(moving_time,velocity.length(),actor.swivel*.52,grade,0.,0.)
        if active>=0:carry.apply(self,moving_time)
        moving_time=0.
    if engaged and not danger:engage()

func step(dt):
    if not alive:
        if defeated>0.:
            defeated=maxf(0.,defeated-dt)
            actor.position.y-=dt*1.75
            actor.rotation.x=-1.24*(1.-defeated/.66)
            if defeated<=0.:hide()
        return
    age+=dt
    if hurt>0.:
        hurt=maxf(0.,hurt-dt)
        for mat in tint:mat.set_shader_parameter("impact",smoothstep(.0,.31,hurt))
    wait=maxf(0.,wait-dt)
    memory=maxf(0.,memory-dt)
    move_time-=dt
    roam_time-=dt
    delay-=dt
    next_shot-=dt
    draw_time=maxf(0.,draw_time-dt)
    if fill>0.:
        fill=maxf(0.,fill-dt)
        if fill<=0.:
            var count=mini(spare[active],g.arena.CAP[active]-ammo[active])
            spare[active]-=count
            ammo[active]+=count
    if heal>0.:
        heal=maxf(0.,heal-dt)
        if heal<=0.:
            hp=minf(100.,hp+50.)
            kits-=1
    elif hp<46. and kits>0 and hurt<=0. and fill<=0.:heal=1.35
    if at.distance_to(g.center)>g.radius:
        damage(dt*g.zone_rate(),null)
        if not alive:return
    if target and target!=pilot and not target.alive:target=null
    var visible_now=not world.trim_poses or world.near_screen(actor.position)
    refresh_pose=visible_now and not on_screen
    on_screen=visible_now
    if not on_screen:show_bar=false
    check_time-=dt
    var check_bar=refresh_pose or check_time<=0.
    var equipped=active>=0 and ammo[active]+spare[active]>0
    if check_time<=0.:
        check_time=world.rng.randf_range(.17,.26)
        if equipped:perceive()
    if on_screen and check_bar:
        var radius=26. if equipped else 24.
        show_bar=at.distance_squared_to(pilot.at)<radius*radius and world.clear(pilot.cam.position,actor.position+Vector3.UP*(1.41 if equipped else 1.))
    move_bot(dt)
