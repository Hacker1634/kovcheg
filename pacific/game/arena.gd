extends Node3D
## Local training range. Each unlocked slot has an independent ammo pool.
const NAMES=["Риф","Шторм"]
const TINT=[Color("#72e3dc"),Color("#ffc457")]
const CAP=[30,8]
const CADENCE=[.060,.47]
const FILL=1.30
const MODELS=["reef","gale"]
const PROP_SCENES=[preload("res://art/reef.glb"),preload("res://art/gale.glb")]
var carry=preload("res://carry.gd").new()
var reserve=[0,0]
var draw_time=0.
const SITES=[Vector3(-.72,1.43,-17.5),Vector3(3.13,1.8,-23.9),
    Vector3(-3.2,1.65,-34.),Vector3(1.05,1.45,-44.7),
    Vector3(-10.,1.4,-28.95),Vector3(10.,1.65,-30.45),
    Vector3(-26.2,1.6,-31.85),Vector3(26.3,1.53,-28.6),Vector3(2.2,1.77,6.6)]
var game
var hero
var active=-1
var cells=[0,0]
var unlocked=[false,false]
var cooldown=0.
var fill=0.
var fingers={}
var mouse_fire=false
var tap_shot=false
var buffered=0.
var flash=MeshInstance3D.new()
var focus=false
var wait_pose=0.
var heat=0.
var elapsed=0.
var hit_time=0.
var just_broke=false
var hits=0
var broken=0
var throws=0
var targets=[]
var props=[]
var rays=[]
var sounds={}
var renew_audio=[preload("res://art/refill_reef.wav"),preload("res://art/refill_gale.wav")]
var swap_audio=[preload("res://art/swap_reef.wav"),preload("res://art/swap_gale.wav")]
var pending_sound=false
var pending_slot=-1
var holder=Node3D.new()
var pack=Node3D.new()
var flare=OmniLight3D.new()
var shards=MultiMeshInstance3D.new()
var sparkle=0.
var last_center=Vector3.ZERO

func make_core(slot):
    return PROP_SCENES[slot].instantiate()

func setup(g):
    game=g
    hero=g.hero
    add_child(holder)
    add_child(pack)
    for i in 2:
        var prop=make_core(i)
        holder.add_child(prop)
        props.append(prop)
    flare.omni_range=1.65
    flare.light_specular=.5
    add_child(flare)
    var spark=SphereMesh.new()
    spark.radial_segments=10
    spark.rings=4
    spark.material=glow_material()
    spark.material.albedo_color=Color(2.,1.4,.74,.92)
    flash.mesh=spark
    flash.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
    add_child(flash)
    flash.hide()
    for p in SITES:
        var model=preload("res://art/beacon.glb").instantiate()
        add_child(model)
        targets.append({"model":model,"base":p,"lives":3,"pause":0.,"blink":0.})
    for key in ["reef","gale","burst","refresh","swap"]:
        var audio=AudioStreamPlayer.new()
        audio.stream=load("res://art/"+key+".wav")
        audio.volume_db=-2. if key in ["refresh","swap"] else -3.4
        audio.max_polyphony=6 if key=="reef" else 3
        if key=="reef":audio.volume_db=-6.1
        add_child(audio)
        sounds[key]=audio
    var chip=PrismMesh.new()
    chip.size=Vector3(.085,.15,.059)
    var material=glow_material()
    material.albedo_color=Color(1.95,1.24,.35,.98)
    chip.material=material
    var mm=MultiMesh.new()
    mm.transform_format=MultiMesh.TRANSFORM_3D
    mm.mesh=chip
    mm.instance_count=22
    shards.multimesh=mm
    shards.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
    add_child(shards)
    shards.hide()
    for i in 4:
        var ray=MeshInstance3D.new()
        var line=BoxMesh.new()
        line.size=Vector3.ONE
        line.material=glow_material()
        ray.mesh=line
        ray.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
        add_child(ray)
        var circle=MeshInstance3D.new()
        var hoop=TorusMesh.new()
        hoop.inner_radius=.92
        hoop.outer_radius=1.
        hoop.rings=24
        hoop.ring_segments=6
        hoop.material=glow_material()
        circle.mesh=hoop
        circle.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
        add_child(circle)
        rays.append({"node":ray,"ring":circle,"time":0.,"length":0.,"kind":0})

func glow_material():
    var m=StandardMaterial3D.new()
    m.shading_mode=BaseMaterial3D.SHADING_MODE_UNSHADED
    m.transparency=BaseMaterial3D.TRANSPARENCY_ALPHA
    m.blend_mode=BaseMaterial3D.BLEND_MODE_ADD
    return m

func reset():
    stop_input()
    active=-1
    pending_slot=-1
    cells=[0,0]
    reserve=[0,0]
    hero.actor.carrying=false
    carry.reset()
    pending_sound=false
    draw_time=0.
    unlocked=[false,false]
    elapsed=0.
    hits=0
    throws=0
    broken=0
    cooldown=0.
    fill=0.
    hit_time=0.
    heat=0.
    sparkle=0.
    shards.hide()
    for t in targets:
        t.pause=0.
        t.lives=3
        t.blink=0.
    for r in rays:
        r.time=0.
        r.node.hide()
        r.ring.hide()
    for sound in sounds.values():sound.stop()
    hide()

func add_ammo(slot,amount):
    var gain=mini(amount,CAP[slot]*6-reserve[slot])
    reserve[slot]+=gain
    if active==slot and cells[slot]==0 and gain>0:refill()
    return gain

func equip(slot):
    if unlocked[slot]:return add_ammo(slot,CAP[slot])
    unlocked[slot]=true
    cells[slot]=CAP[slot]
    add_ammo(slot,2*CAP[slot])
    select(slot)
    return 0

func select(slot):
    if slot<0 or slot>=unlocked.size() or not unlocked[slot]:return
    # Change hands only once both items are seated, or after the attack.
    # A second tap can cancel the request before either item moves.
    pending_slot=-1
    if active==slot:return
    var docked=game.melee.active and game.melee.docked and active>=0
    if game.melee.active and not docked:
        pending_slot=slot
        return
    var first=active<0
    if docked:
        carry.reset()
        draw_time=0.
    else:
        carry.begin(self,slot)
    active=slot
    hero.actor.carrying=true
    if first:cooldown=.1
    fill=0.
    tap_shot=false
    heat=0.
    pending_sound=false
    sounds.refresh.stop()
    sounds.swap.stop()
    sounds.swap.stream=swap_audio[slot]
    if draw_time>.06:
        sounds.swap.pitch_scale=clampf(sounds.swap.stream.get_length()/draw_time,.8,1.58)
        sounds.swap.play()
    flare.light_color=Color("#ffbd73")
    for i in 2:
        var socket=holder if i==active else pack
        if props[i].get_parent()!=socket:props[i].reparent(socket,false)
        props[i].visible=unlocked[i]
    show()
    if cells[active]==0 and reserve[active]>0:refill()
    if docked:
        game.melee.stow(1.)
    else:
        carry.apply(self,0.)

func swap():
    if active<0:return
    var slot=1-(pending_slot if pending_slot>=0 else active)
    if not unlocked[slot]:
        game.note("Второй слот пуст  ·  Найдите ещё один кейс")
        return
    select(slot)

func refill():
    if active<0 or fill>0. or cells[active]>=CAP[active]:return
    if reserve[active]<=0:
        game.note("Патронов нет  ·  Ищите кейсы")
        return
    fill=FILL
    tap_shot=false
    pending_sound=true
    play_refill()

func play_refill():
    if pending_sound and draw_time<=0. and fill>0.:
        pending_sound=false
        sounds.refresh.stream=renew_audio[active]
        sounds.refresh.pitch_scale=minf(2.,FILL/fill)
        sounds.refresh.play()

func advance_fill(dt):
    if fill<=0.:return
    play_refill()
    fill=maxf(0.,fill-dt)
    if fill<=0.:
        pending_sound=false
        var qty=mini(CAP[active]-cells[active],reserve[active])
        cells[active]+=qty
        reserve[active]-=qty

func stop_input():
    fingers.clear()
    mouse_fire=false
    tap_shot=false
    focus=false
    wait_pose=0.
    if game and game.hud:game.hud.pulse.owned.clear()
    if hero and hero.available:
        hero.focus=false
        hero.actor.aim_goal=0.

func firing():
    return mouse_fire or fingers.has(0) or fingers.has(1)

func aim_enable(enable):
    focus=enable
    hero.focus=enable
    if enable:hero.actor.aim_goal=1.

func press_fire():
    if fill>0. or active<0:return
    buffered=maxf(.105,draw_time+.04)
    tap_shot=true
    hero.actor.aim_goal=1.
    wait_pose=.55

func target_step(dt):
    if game.bots.enabled:return
    var i=0
    for t in targets:
        var m=t.model
        var p=t.base
        var phase=elapsed*(.93+.11*(i%3))+i*1.93
        if absf(p.x)>8.:p.z+=sin(phase)*.93
        else:p.x+=sin(phase)*(.52 if i==0 else 1.12)
        i+=1
        p.y+=hero.street.level(-p.z)+.17*sin(phase*1.91)
        m.position=p
        t.pause=maxf(0.,t.pause-dt)
        t.blink=maxf(0.,t.blink-dt)
        m.visible=t.pause<=0. and p.distance_squared_to(hero.actor.position)<38.*38.
        if not m.visible:continue
        if t.lives<=0:t.lives=3
        var toward=hero.cam.position-p
        toward.y*=.32
        if toward.length_squared()>.04:
            m.basis=Basis.looking_at(toward,Vector3.UP,true)*Basis(Vector3.BACK,sin(phase)*.13+t.blink*1.36)
        m.scale=Vector3.ONE*(1.+t.blink*.93)

func can_see(point):
    if hero.occluded(point):return false
    return point.y>hero.street.level(-point.z)+.035

func fire():
    if active<0 or cooldown>0. or fill>0.:return
    if cells[active]<=0:
        refill()
        return
    throws+=1
    cells[active]-=1
    var sound=sounds[MODELS[active]]
    sound.pitch_scale=randf_range(.977,1.028)
    sound.play()
    cooldown=CADENCE[active]
    wait_pose=.58
    heat=minf(1.,heat+(.29 if active==0 else .60))
    hero.actor.pulse=1.
    var cam=hero.cam
    var start=cam.global_position
    var dir=-cam.global_basis.z
    var limit=36.
    var victim=null
    for t in targets:
        if not t.model.visible or t.pause>0.:continue
        var offset=t.model.position-start
        var depth=offset.dot(dir)
        if depth<.1 or depth>limit:continue
        var extent=.56
        if game.street.mobile:extent+=minf(.17,depth*.011)
        if (offset-dir*depth).length_squared()<=extent*extent:
            victim=t
            limit=depth
    var tagged=null
    if game.bots.enabled:
        var result=game.bots.ray(start,dir,36.)
        tagged=result[0]
        limit=result[1]
        victim=null
    var end=start+dir*limit
    var origin=carry.effect_point(self)
    var flight=end-origin
    # A camera peeking past the doorway cannot shoot through the near wall.
    var upper=hero.actor.position+Vector3.UP*1.28
    for step in 12:
        var probe=upper.lerp(origin,(step+1)/12.)
        if hero.occluded(probe):
            end=probe
            origin=upper
            flight=end-origin
            victim=null
            tagged=null
            game.windows.break_at(end)
            break
    var count=maxi(1,ceili(flight.length()/.12))
    for i in range(1,count+1):
        var pos=origin+flight*(float(i)/count)
        if not can_see(pos):
            end=pos
            victim=null
            tagged=null
            game.windows.break_at(end)
            break
    if tagged:
        hits+=1
        tagged.damage(26. if active==0 else 56.,hero)
        hit_time=.22
        just_broke=not tagged.alive
    if victim!=null:
        hits+=1
        victim.lives-=1 if active==0 else 3
        victim.blink=.18
        just_broke=victim.lives<=0
        hit_time=.22
        if just_broke:
            broken+=1
            sparkle=.53
            last_center=victim.model.position
            shards.show()
            victim.pause=3.35
            victim.model.hide()
            sounds.burst.play()
    if cells[active]==0:refill()
    if origin.distance_squared_to(end)<.00001:return
    var ray=rays[throws%rays.size()]
    ray.time=.12 if active==0 else .16
    ray.kind=active
    ray.length=origin.distance_to(end)
    ray.node.position=(origin+end)*.5
    ray.node.basis=Basis.looking_at((end-origin).normalized(),Vector3.UP)
    ray.ring.position=end
    ray.ring.basis=cam.global_basis*Basis(Vector3.RIGHT,PI*.5)

func effects(dt):
    if sparkle>0.:
        sparkle=maxf(0.,sparkle-dt)
        var u=1.-sparkle/.53
        var mm=shards.multimesh
        for i in mm.instance_count:
            var phi=TAU*i/22.
            var v=Vector3(cos(phi),sin(phi),.56*sin(17.*phi))
            var pos=last_center+hero.cam.global_basis*v*(.16+(1.45+.51*sin(i*1.52))*u)-Vector3.UP*u*u*.98
            var b=Basis.from_euler(Vector3(phi+u*5.,u*8.,phi+u*6.))
            mm.set_instance_transform(i,Transform3D(b.scaled(Vector3.ONE*maxf(.001,1.-u*u)),pos))
        if sparkle<=0.:shards.hide()
    for r in rays:
        if r.time<=0.:continue
        r.time=maxf(0.,r.time-dt)
        var f=r.time/(.12 if r.kind==0 else .16)
        var col=Color(1.75,1.38,.83,.85)
        col.a=smoothstep(.35,1.,f)
        r.node.mesh.material.albedo_color=col
        r.node.visible=f>.35
        var width=(.013 if r.kind==0 else .025)*f
        r.node.scale=Vector3(width,width,r.length)
        col.a=smoothstep(.0,.63,f)
        r.ring.mesh.material.albedo_color=col
        r.ring.visible=f>0.
        r.ring.scale=Vector3.ONE*(.079+(1.-f)*(.24 if r.kind==0 else .41))

func equipment_step(dt):
    cooldown=maxf(0.,cooldown-dt)
    draw_time=maxf(0.,draw_time-dt)
    advance_fill(dt)

func inventory_step(dt):
    if active<0 or (draw_time<=0. and fill<=0.):return
    equipment_step(dt)
    carry.apply(self,dt)

func update(dt):
    if pending_slot>=0 and (not game.melee.active or game.melee.docked):
        select(pending_slot)
    if active<0:return
    elapsed+=dt
    heat=maxf(0.,heat-dt*1.27)
    hit_time=maxf(0.,hit_time-dt)
    wait_pose=maxf(0.,wait_pose-dt)
    # Repay only the fractional frame after an automatic pulse. Idle time
    # never banks a second action when the button is pressed again.
    var carry_time=0.
    if active==0 and firing() and fill<=0. and cooldown>0. and (draw_time<=0. or carry.picking):
        carry_time=maxf(0.,dt-cooldown)
    equipment_step(dt)
    target_step(dt)
    carry.apply(self,dt)
    var ready=cooldown<=0. and (draw_time<=0. or carry.picking)
    if not game.melee.active and not game.windows.vaulting and ready and (tap_shot or (firing() and active==0 and (cells[0]>0 or reserve[0]>0))):
        fire()
        cooldown=maxf(0.,cooldown-carry_time)
        tap_shot=false
    buffered=maxf(0.,buffered-dt)
    if buffered<=0.:tap_shot=false
    flare.position=carry.effect_point(self)
    flare.light_energy=2.7*smoothstep(.58,1.,hero.actor.pulse)
    flare.visible=flare.light_energy>.01 and (draw_time<=0. or carry.picking)
    flash.visible=flare.visible
    if flash.visible:
        var w=smoothstep(.57,1.,hero.actor.pulse)*(.114 if active==0 else .154)
        flash.global_transform=Transform3D(holder.global_basis.scaled_local(Vector3(w,w,1.64*w)),flare.position-holder.global_basis.z*w*.6)
    hero.actor.aim_goal=1. if focus or ((firing() or wait_pose>0.) and fill<=0.) else 0.
    effects(dt)
