extends Node3D
## The opponents share one navigation graph. All match events go through this node.
const Unit=preload("res://rival.gd")
const Starts=[Vector2(-3.44,-17.8),Vector2(3.84,-12.),Vector2(-3.,-41.),Vector2(14.,-29.4),Vector2(-13.,-29.)]
const Homes=[7,5,14,25,22]
const Stops=[Vector2(-2.2,-11.4),Vector2(3.,-18.5),Vector2(-1.,-29.5),Vector2(9.,-31.),Vector2(-8.,-29.)]
var g
var hero
var nav
var enabled=false
var units=[]
var alive=0
var kills=0
var hit_time=0.
var hit_from=Vector2.ZERO
var opened=0
var looted=0
var shots=0
var returns=0
var rng=RandomNumberGenerator.new()
var turn=0
var out_cause=""
var effects=[]
var tick=0
var trim_poses=false
var frustum:Array[Plane]=[]

func setup(game):
    g=game
    hero=g.hero
    trim_poses=g.street.web or g.street.mobile
    rng.randomize()
    for i in 12:
        var trail=MeshInstance3D.new()
        var line=BoxMesh.new()
        var m=g.arena.glow_material()
        line.size=Vector3.ONE
        line.material=m
        trail.mesh=line
        trail.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
        trail.hide()
        add_child(trail)
        effects.append([trail,0.])

func reset():
    enabled=false
    alive=0
    kills=0
    tick=0
    frustum.clear()
    hit_time=0.
    opened=0
    looted=0
    shots=0
    returns=0
    out_cause=""
    for b in units:b.shutdown()
    for item in effects:
        item[1]=0.
        item[0].hide()
    hide()

func prepare_units(warm_routes=false):
    if not nav:
        nav=preload("res://routes.gd").new()
        nav.setup(hero)
    if units.is_empty():
        for i in Starts.size():
            var u=Unit.new()
            add_child(u)
            u.setup(self,i)
            units.append(u)
    if warm_routes:_plan_starts(true)

func begin():
    reset()
    enabled=true
    show()
    prepare_units()
    _plan_starts(false)
    alive=units.size()
    for t in g.arena.targets:t.model.hide()
    g.arena.shards.hide()
    g.arena.sparkle=0.
    g.arena.hit_time=0.

func _plan_starts(warm_only:bool):
    # Reserve distinct upper rooms on opposite approaches. Other runners
    # start on the street level to keep early encounters varied.
    var claimed={}
    for i in units.size():
        var start=Starts[i]
        if start.distance_to(hero.at)<4.:start+=Vector2(0.,-5.)
        var first=Homes[i]
        if i==2:
            # One runner follows the quay to the liner before returning to town.
            start=Vector2(1.7,-79.)
            if start.distance_to(hero.at)<5.:start=Vector2(0.,-90.)
            first=hero.interiors.harbor.first+3
        if i==0 or i==4:
            var nearest=INF
            for lot in hero.interiors.homes:
                var id=lot.upper_case
                if id<0 or claimed.has(id) or not units[i].available_case(id):continue
                var door=hero.interiors.entries[lot.first]
                var cost=start.distance_squared_to(Vector2(door.x,door.z))
                if cost<nearest:
                    first=id
                    nearest=cost
        claimed[first]=true
        start=hero.clamp_obstacles(start)
        if warm_only:
            # Only seed the existing route cache. Re-evaluate the live hero
            # position and available loot on Start, even after a long roam.
            if units[i].available_case(first):
                nav.path(start,units[i].loot_point(first),0,hero.interiors.case_levels[first])
        else:
            units[i].spawn(start,first)

func clear(a:Vector3,b:Vector3)->bool:
    var n=ceili(a.distance_to(b)/.145)
    for i in range(1,n):
        var p=a.lerp(b,float(i)/n)
        if hero.occluded(p):return false
    return true

func flash_line(origin,finish):
    var line=effects[turn]
    turn=(turn+1)%effects.size()
    var node=line[0]
    var length=origin.distance_to(finish)
    if length<.05:return
    node.position=(origin+finish)*.5
    node.basis=Basis.looking_at(origin.direction_to(finish),Vector3.UP)
    node.scale=Vector3(.022,.022,length)
    node.show()
    line[1]=.105

func player_hurt(who,amount):
    if g.done():return
    hit_time=.69
    hit_from=who.at
    var blocked=minf(g.shield,amount)
    g.shield-=blocked
    g.health=maxf(0.,g.health-amount+blocked)
    if g.health<=0.:
        out_cause="Соперник  ·  "+who.title
        g.end_round(false)

func eliminated(unit,by):
    alive-=1
    if by==hero:
        kills+=1
        g.note(unit.title+"   ·   Выбыл")
        g.arena.sounds.burst.play()
    if alive==0 and not g.done():g.end_round(true)

func melee_target():
    var best=null
    var range_left=1.84
    var view=Vector2.UP.rotated(-hero.orbit)
    for b in units:
        if not b.alive:continue
        var v=b.at-hero.at
        if v.length()>range_left or view.dot(v.normalized())<.4:continue
        if absf(hero.actor.position.y-b.actor.position.y)>1.1:continue
        if not clear(hero.actor.position+Vector3.UP*1.35,b.actor.position+Vector3.UP*1.18):continue
        best=b
        range_left=v.length()
    if not best:return false
    best.damage(32.,hero)
    return true

# One rounded hit volume per avatar, independent of clothing and arm movement.
func ray(start,dir,limit):
    var best=null
    for b in units:
        if not b.alive:continue
        var foot=b.actor.position
        var v=foot+Vector3.UP-start
        var depth=v.dot(dir)
        if depth<.12 or depth>limit:continue
        var p=start+dir*depth
        var q=foot+Vector3.UP*clampf(p.y-foot.y,.32,1.58)
        depth=dir.dot(q-start)
        var r=.363+(minf(.112,depth*.007) if g.street.mobile else 0.)
        if depth<.1 or depth>limit or (start+dir*depth).distance_squared_to(q)>r*r:continue
        best=b
        limit=depth
    return [best,limit]

func near_screen(feet:Vector3)->bool:
    # A generous border covers the character, gear and short shadows. Test
    # against one shared frustum so a fast camera turn takes effect immediately.
    var torso=feet+Vector3.UP
    for plane in frustum:
        if plane.distance_to(torso)>3.2:return false
    return true

func step(dt):
    tick+=1
    var cutoff=0.
    if trim_poses:
        var cam=hero.cam
        frustum=cam.get_frustum()
        # At 1440 px and the tightest 35 degree view, Godot selects
        # 37k triangles or fewer from 7 m. Allow a generous margin.
        var pixels=get_viewport().size.y
        cutoff=4.+.00185*pixels/tan(deg_to_rad(cam.fov*.5))
    hit_time=maxf(0.,hit_time-dt)
    for item in effects:
        if item[1]<=0.:continue
        item[1]=maxf(0.,item[1]-dt)
        item[0].mesh.material.albedo_color=Color(1.7,.64,.27,item[1]*9.)
        item[0].visible=item[1]>0.
    for u in units:
        if g.done():break
        u.step(dt)
        if trim_poses and u.visible:u.update_costume(hero.cam,cutoff)
