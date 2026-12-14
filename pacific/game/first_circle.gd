extends Node3D
## Training round. Positions are (x, z) in metres, shared with the street controller.
enum State { ROAM, APPROACH, FINAL, WON, LOST }
const CROSS=Vector2(0.,-30.)
const FIELD=Vector2(0.,-48.)
const OPEN_RADIUS=92.
const END_RADIUS=3.45
const HOLD=3.
const REACH=2.12
const GRACE=50.
const FIRST=120.
const LAST=60.
var hero
var street
const Item=preload("res://loot.gd")
const BONUS=preload("res://art/bonus.glb")
var cases=[]
var drops=[]
var bots=preload("res://rivals.gd").new()
var melee=preload("res://melee.gd").new()
var windows=preload("res://windows.gd").new()
var contact_time=0.
var bonuses=[]
var arena=preload("res://arena.gd").new()
var nearby=null
var sounds={}
var state=State.ROAM
var elapsed=0.
var shield=0.
var health=100.
var kits=0
var count=0
var opened_revision=0
var active_drops=[]
var animating=[]
var by_entry={}
var guide_revision=-1
var available_doors={}
var no_cases=[]
var progress=0.
var center=FIELD
var radius=OPEN_RADIUS
var target=CROSS
var target_radius=21.5
var branch=-1.
var outside=false
var nearest=-1
var supply_door=Vector2.INF
var hint=""
var hint_time=0.
var flash=0.
var wall:MeshInstance3D
var ring:MeshInstance3D
var lamp=OmniLight3D.new()
var rescue=preload("res://rescue.gd").new()
var hud=preload("res://circle_hud.gd").new()

func setup(world):
    hero=world.pilot
    street=world
    hero.interiors.finish_cases()
    var coatings={}
    for key in ["Shell","Lid"]:
        var path="res://art/coating_"+key+".res"
        if ResourceLoader.exists(path):coatings[key]=load(path)
    for i in hero.interiors.cases.size():
        var pos=hero.interiors.cases[i]
        var model=street.place("cache",pos.x,-pos.z)
        model.reparent(self,false)
        model.position=pos
        model.basis=Basis(Vector3.UP,deg_to_rad(hero.interiors.case_yaws[i]))
        for part in model.get_children():
            if part is MeshInstance3D:
                if coatings.has(str(part.name)):part.mesh=coatings[str(part.name)]
                part.visibility_range_end=16. if street.mobile else 26.
                part.visibility_range_end_margin=2.
        hero.cases.append(Vector2(pos.x,pos.z))
        var pair=[Item.new(self,model.get_node("Medkit"),false),Item.new(self,model.get_node("Shield"),true)]
        drops.append_array(pair)
        cases.append({"mesh":model,"lid":model.get_node("Lid"),"items":pair,"age":-1.,"entry":hero.interiors.entry_for(hero.cases.back())})
        var entry=cases.back().entry
        if not by_entry.has(entry):by_entry[entry]=[]
        by_entry[entry].append(i)
    for side in [-1.,1.]:
        for offset in [-4.44,-1.96,0.,1.96,4.44]:
            var key="worksign" if offset==0. else "barricade"
            put(key,side*(hero.interiors.CROSS.end.x+.75),-30.+offset,-90.*side)
        if side<0.:continue
        var z=hero.interiors.MAIN.end.y+.75
        for offset in [-6.25,-3.75,-1.25,1.25,3.75,6.25]:
            put("barricade",offset,z,180. if side>0. else 0.)
    wall=ribbon(false)
    ring=ribbon(true)
    lamp.light_color=Color("#73fff2")
    lamp.omni_range=1.48
    lamp.visible=false
    add_child(lamp)
    for cue in ["cache_open","sector","heal","success","timeout","pickup"]:
        var audio=AudioStreamPlayer.new()
        audio.stream=load("res://art/"+cue+".wav")
        audio.volume_db=-3.
        add_child(audio)
        sounds[cue]=audio
    for cue in ["swish","glass","impact"]:
        if ResourceLoader.exists("res://art/"+cue+".wav"):
            var fx=AudioStreamPlayer.new()
            fx.stream=load("res://art/"+cue+".wav")
            fx.volume_db={"swish":-12.,"glass":-7.5,"impact":-5.}[cue]
            add_child(fx)
            sounds[cue]=fx
    add_child(arena)
    arena.setup(self)
    add_child(windows)
    windows.setup(self)
    melee.setup(self)
    add_child(bots)
    bots.setup(self)
    add_child(rescue)
    rescue.setup(self)
    street.add_child(hud)
    hud.setup(self)
    reset()

func put(key,x,z,yaw):
    var m=street.place(key,x,-z)
    m.reparent(self,false)
    var p=Vector2(x,z)
    m.position.y=hero.ground(p)
    var grade=(hero.ground(p+Vector2(0.,.2))-hero.ground(p-Vector2(0.,.2)))/.4
    m.basis=Basis(Vector3.RIGHT,-atan(grade))*Basis(Vector3.UP,deg_to_rad(yaw))
    return m

func ribbon(goal:bool):
    var node=MeshInstance3D.new()
    var mesh=CylinderMesh.new()
    mesh.top_radius=1.
    mesh.bottom_radius=1.
    mesh.radial_segments=160
    mesh.rings=0
    mesh.cap_top=false
    mesh.cap_bottom=false
    mesh.height=15. if goal else 28.
    var mat=ShaderMaterial.new()
    mat.shader=preload("res://boundary.gdshader")
    mat.set_shader_parameter("destination",goal)
    mesh.material=mat
    node.mesh=mesh
    node.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
    add_child(node)
    return node

func set_ribbon(node,point,r):
    node.position=Vector3(point.x,-2. if node==ring else 1.,point.y)
    node.scale=Vector3(r,1.,r)
    node.mesh.material.set_shader_parameter("radius",r)

func reset():
    rescue.reset()
    melee.reset()
    arena.reset()
    bots.reset()
    windows.reset()
    contact_time=0.
    for bonus in bonuses:
        drops.erase(bonus)
        bonus.mark.queue_free()
        bonus.model.queue_free()
    bonuses.clear()
    state=State.ROAM
    opened_revision+=1
    active_drops.clear()
    animating.clear()
    elapsed=0.
    progress=0.
    hint_time=0.
    flash=0.
    radius=OPEN_RADIUS
    target_radius=21.5
    center=FIELD
    target=CROSS
    health=100.
    shield=0.
    kits=0
    count=0
    outside=false
    wall.hide()
    ring.hide()
    lamp.hide()
    for sound in sounds.values():sound.stop()
    for c in cases:
        c.age=-1.
        c.lid.rotation.x=0.
    for item in drops:item.reset()
    sync()

var exit_point=Vector3.INF
var stairs_hint=""

func sync():
    visible=hero.follow_on and not hero.trial
    hud.visible=visible
    if street.selector.training!=(state!=State.ROAM):
        street.selector.training=state!=State.ROAM
        street.selector.queue_redraw()
    if done():
        street.selector.pinned=false
        street.selector.peek=0.
    rescue.guide(hero.at)
    exit_point=hero.interiors.entry_for(hero.at)
    nearest=-1
    supply_door=Vector2.INF
    var guide=state==State.ROAM and arena.active<0
    var best=INF
    var entrance_distance=INF
    var door_target=Vector3.INF
    var ground_y=hero.ground(hero.at,hero.level_id) if exit_point.is_finite() else 0.
    var candidates=by_entry.get(exit_point,no_cases)
    for i in candidates:
        if cases[i].age>=0. or hero.interiors.case_levels[i]!=hero.level_id:continue
        if absf(cases[i].mesh.position.y-ground_y)>.84:continue
        var distance=hero.at.distance_squared_to(hero.cases[i])
        if distance>=best:continue
        best=distance
        nearest=i
    if guide and nearest<0:
        # Keep the first unopened case per entrance in the original order.
        # Only the player or a bot opening a case or reset invalidates it.
        if guide_revision!=opened_revision:
            guide_revision=opened_revision
            available_doors.clear()
            for i in cases.size():
                if cases[i].age>=0.:continue
                var floor_id=hero.interiors.case_levels[i]
                if not available_doors.has(floor_id):available_doors[floor_id]={}
                available_doors[floor_id][cases[i].entry]=true
        for door in available_doors.get(hero.level_id,no_cases):
            if door==exit_point:continue
            if exit_point.is_finite():
                supply_door=Vector2(exit_point.x,exit_point.z)
                break
            var point=Vector2(door.x,door.z)
            var d=hero.at.distance_squared_to(point)
            if d<entrance_distance:
                entrance_distance=d
                door_target=door
                supply_door=point
    if entrance_distance<2.25:
        # The registered entrance sits just outside the threshold. Point
        # farther in as the player arrives so the marker never stalls there.
        if exit_point==Vector3.INF:
            var idx=hero.interiors.entries.find(door_target)
            if idx>=0:supply_door+=hero.interiors.inwards[idx]*2.1
    nearby=null
    best=INF
    for item in active_drops:
        if item.can_take(hero) and (not item.shield or shield<100.):
            var distance=hero.at.distance_squared_to(item.place)
            if item.core>=0:
                if (item.ammo or arena.unlocked[item.core]) and arena.reserve[item.core]>=arena.CAP[item.core]*6:continue
                distance-=6. if item.ammo else 12.
            if distance<best:
                best=distance
                nearby=item
    stairs_hint=""
    var home=hero.interiors.lot_for(hero.at)
    if home and not home.diner and exit_point==hero.interiors.entries[home.first]:
        var local=home.inverse*hero.at
        var waiting=cases[home.upper_case].age<0.
        if hero.level_id==1:
            stairs_hint="Ящик на втором этаже" if waiting else "Спуститесь по лестнице"
            if not waiting:
                var landing=Vector2(-11.89,2.38) if local.x> -11.54 else Vector2(-11.89,4.57)
                if local.y>4.18 and local.x< -11.20:landing=Vector2(-10.34,4.57)
                supply_door=home.transform*landing
        elif waiting and (nearest<0 or home.stairs(local)):
            stairs_hint="Поднимитесь на второй этаж"
            supply_door=home.transform*(Vector2(-11.85,4.57) if local.y>4.1 else Vector2(-6.48,4.57))
    if hero.level_id==2:
        rescue.task="Осмотрите хранилище" if nearest>=0 else "Вернитесь на палубу"
        if nearest<0:supply_door=hero.interiors.harbor.LAB_DOOR
        if state==State.ROAM:
            rescue.task="Терминал готов" if can_dive() else "Войдите в батискаф"
    if nearby!=null:supply_door=Vector2.INF
    hud.queue_redraw()

func playing():
    return state==State.APPROACH or state==State.FINAL

func done():
    return state==State.WON or state==State.LOST

func close_enough():
    return nearest>=0 and hero.interiors.case_levels[nearest]==hero.level_id and hero.at.distance_to(hero.cases[nearest])<=REACH and hero.rise<.12 and absf(hero.ground(hero.at,hero.level_id)-cases[nearest].mesh.position.y)<.64

func note(message):
    hint=message
    hint_time=1.65

func take(item):
    if done() or not visible or not item.can_take(hero):return
    if item.core>=0:
        var slot=item.core
        if item.ammo or arena.unlocked[slot]:
            var amount=arena.add_ammo(slot,arena.CAP[slot])
            if amount==0:
                note("Запас полный")
                return
            note("%s   ·   Патроны  +%d"%[arena.NAMES[slot],amount])
        else:
            arena.equip(slot)
            note(arena.NAMES[slot]+"   ·   В руках")
    elif item.shield:
        if shield>=100.:
            note("Щит уже полный")
            return
        var gain=minf(100.-shield,35.)
        shield+=gain
        note("+%d к щиту"%ceili(gain))
    else:
        kits+=1
        note("Аптечка  +1")
    item.take()
    hero.actor.collect(angle_difference(hero.heading,hero.goal_yaw(item.place-hero.at)))
    sounds.pickup.pitch_scale=1.12 if item.shield else .96
    sounds.pickup.play()
    sync()

func can_dive():
    return state==State.ROAM and hero.level_id==2 and hero.at.y<=-117.62 and absf(hero.at.x)<1.07 and hero.rise<.12

func visit_pod():
    if state!=State.ROAM or windows.vaulting or hero.trial:return
    arena.stop_input()
    hero.clear_input()
    hero.actor.clear_motion()
    hero.rise=0.
    hero.upspeed=0.
    var boarding=hero.level_id!=2
    hero.level_id=2 if boarding else 0
    hero.at=Vector2(1.05,-116.8) if boarding else Vector2(-1.32,-2.47)
    hero.heading=.47 if boarding else 0.
    hero.orbit=hero.heading
    hero.elevation=-.12 if boarding else -.197
    rescue.remaining=0.
    hero.pose(0.,0.)
    hero.follow(0.,true)
    street.selector.pinned=false
    street.selector.peek=0.
    street.selector._sync()
    sync()
    street.update_lights()

func interact():
    if done() or not visible:return
    if can_dive():
        street.explore()
        return
    if rescue.can_signal:
        rescue.activate()
        return
    if nearby!=null:
        take(nearby)
        return
    if not close_enough():
        if nearest!=-1:note("Подойдите ближе к ящику")
        elif supply_door!=Vector2.INF:note("Ищите ящики в зданиях")
        return
    if hero.auto_run and hero.left_id==-1:
        hero.auto_run=false
        hero.stick=Vector2.ZERO
    hero.actor.collect(angle_difference(hero.heading,hero.goal_yaw(hero.cases[nearest]-hero.at)))
    open_at(nearest,hero)
    count+=1
    sounds.cache_open.play()
    hint_time=0.
    sync()

func open_at(id,opener):
    var c=cases[id]
    if c.age>=0. or hero.interiors.case_levels[id]!=opener.level_id:return
    c.age=0.
    animating.append(c)
    opened_revision+=1
    lamp.global_position=c.mesh.to_global(Vector3(0.,.79,.07))
    lamp.show()
    lamp.light_energy=0.
    if c.items.size()==2:
        var slot=id%2
        for ammo in [false,true]:
            var obj=BONUS.instantiate() if ammo else arena.make_core(slot)
            c.mesh.add_child(obj)
            obj.position=Vector3(0.,.48,0.)
            obj.hide()
            var prize=Item.new(self,obj,false,slot,ammo)
            c.items.append(prize)
            drops.append(prize)
    var used=[]
    for item in c.items:
        item.launch(opener,hero.cases[id],used)
        active_drops.append(item)

func leave_bonus(where,slot,level_id=0):
    var model=BONUS.instantiate()
    add_child(model)
    model.position=Vector3(where.x,hero.ground(where,level_id)+.54,where.y)
    var bonus=Item.new(self,model,false,slot,true)
    drops.append(bonus)
    bonuses.append(bonus)
    active_drops.append(bonus)
    bonus.phase=Item.Phase.FALLING
    bonus.level_id=level_id
    bonus.place=where
    bonus.floor_pos=model.position-Vector3.UP*.54
    bonus.mark.position=bonus.floor_pos+Vector3.UP*.024
    bonus.time=.018

func melee_hit():
    if windows.punch():
        contact_time=.22
    elif bots.enabled and bots.melee_target():
        contact_time=.25
        if sounds.has("impact"):sounds.impact.play()

func start_circle(opponents=true):
    if state!=State.ROAM or not visible:return
    state=State.APPROACH
    if opponents:bots.begin()
    street.selector.pinned=false
    street.selector.peek=0.
    set_ribbon(wall,center,radius)
    set_ribbon(ring,target,target_radius)
    wall.show()
    ring.show()
    sounds.sector.play()
    sync()

func heal():
    if not playing() or kits<1:return
    if health>=100.:
        note("Здоровье уже полное")
        return
    var restored=minf(100.-health,50.)
    health+=restored
    kits-=1
    sounds.heal.play()
    note("+%d к здоровью"%ceili(restored))

func show_loot(dt):
    for index in range(animating.size()-1,-1,-1):
        var c=animating[index]
        if c.age>=1.61:
            animating.remove_at(index)
            continue
        c.age+=dt
        var t=c.age
        var open=smoothstep(.04,.44,t)
        c.lid.rotation.x=deg_to_rad(-106.*open-3.8*sin(PI*smoothstep(.39,.58,t)))
        lamp.light_energy=2.35*open*(1.-smoothstep(.59,1.06,t))
        if t>=1.06:lamp.hide()
    for i in range(active_drops.size()-1,-1,-1):
        var item=active_drops[i]
        item.step(dt,hero)
        if item.phase==Item.Phase.TAKEN and not item.model.visible:active_drops.remove_at(i)

func end_round(win):
    state=State.WON if win else State.LOST
    outside=false
    hint_time=0.
    hero.clear_input()
    arena.stop_input()
    if win:sounds.success.play()
    else:sounds.timeout.play()
    Input.mouse_mode=Input.MOUSE_MODE_VISIBLE

func zone_rate():
    if elapsed>FIRST+LAST+18.:return 16.
    return 3. if state==State.APPROACH else 7.

func step(dt):
    if hero.follow_on and not hero.trial and not done():show_loot(dt)
    sync()
    if not visible:return
    if not done():
        rescue.step(dt)
        windows.step(dt)
        if windows.vaulting:hero.follow(dt,false)
        arena.update(dt)
        melee.step(dt)
        contact_time=maxf(0.,contact_time-dt)
        if bots.enabled:bots.step(dt)
    hint_time=maxf(0.,hint_time-dt)
    flash=maxf(0.,flash-dt)
    if not playing():return
    elapsed+=dt
    if state==State.APPROACH:
        var u=clampf((elapsed-GRACE)/(FIRST-GRACE),0.,1.)
        center=FIELD.lerp(CROSS,u)
        radius=lerpf(OPEN_RADIUS,21.5,u)
        if u>=1.:
            state=State.FINAL
            target=CROSS+Vector2(branch*17.5,0.)
            branch=-branch
            target_radius=END_RADIUS
            set_ribbon(ring,target,target_radius)
            sounds.sector.play()
            note("Финальная зона открыта")
    if state==State.FINAL:
        var u=clampf((elapsed-FIRST)/LAST,0.,1.)
        center=CROSS.lerp(target,u)
        radius=lerpf(21.5,END_RADIUS,u)
        if bots.enabled:
            radius=lerpf(radius,.08,smoothstep(FIRST+LAST+4.,FIRST+LAST+22.,elapsed))
        elif hero.at.distance_to(target)<=target_radius:
            progress+=dt
        else:progress=0.
        if progress>=HOLD:
            end_round(true)
            return
    set_ribbon(wall,center,radius)
    var danger=hero.at.distance_to(center)>radius
    if danger and not outside:flash=.42
    outside=danger
    if danger:
        var loss=dt*zone_rate()
        var absorbed=minf(loss,shield)
        shield-=absorbed
        health=maxf(0.,health-(loss-absorbed))
        if health<=0.:end_round(false)

# Route the player through the junction instead of pointing through a building.
func guiding():
    return hero.level_id!=2 and rescue.active and not rescue.sent and not outside and (not playing() or elapsed<GRACE)

func waypoint():
    if hero.level_id==2 and (playing() or nearest<0):return hero.interiors.harbor.LAB_DOOR
    if guiding():return rescue.dest
    if hero.level_id==1 and supply_door.is_finite():return supply_door
    if state==State.ROAM:
        if nearest>=0:return hero.cases[nearest]
        if supply_door!=Vector2.INF:return supply_door
        return hero.at
    if exit_point==hero.interiors.harbor.GATE:
        var p=hero.at
        var side=-1. if p.x<0. else 1.
        if p.y> -96.5:
            return Vector2(0.,-94.) if absf(p.x)>4.95 else Vector2(0.,-73.)
        if p.y> -102. or (absf(absf(p.x)-18.)<1.6 and p.y>=-105.):
            return Vector2(18.*side,-94.)
        var h=hero.ground(p)
        if h> -2.251:
            if h> -2.24 or p.x<= -7.5:return Vector2(-14.,-114.)
            return Vector2(-10.,-107.7) if p.y> -114. else Vector2(-10.,-120.4)
        return Vector2(18.*side,-104.) if p.y> -108. else Vector2(21.*side,-104.)
    if exit_point!=Vector3.INF:return Vector2(exit_point.x,exit_point.z)
    if absf(hero.at.y-CROSS.y)>4.4 and absf(target.x)>7.:return Vector2(clampf(hero.at.x,-4.,4.),CROSS.y)
    return target
