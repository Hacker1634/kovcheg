extends Node3D
## Breakable picture windows. A pane belongs to a lot, never to its shared GLB.
const Interiors=preload("res://interiors.gd")
const READY=.135
const FLIGHT=.626
const LIFT=.783
const SHARDS=34
const SETTLE=1.28

var game
var pilot
var vaulting=false
var elapsed=0.
var start=Vector2.ZERO
var takeoff=Vector2.ZERO
var landing=Vector2.ZERO
var yaw_from=0.
var yaw_to=0.
var traversal
var fragments=[]
var seed_rng=RandomNumberGenerator.new()
var shard:Mesh
var backing:Node3D

func setup(g):
    game=g
    pilot=g.hero
    seed_rng.seed=77203
    # Match HUD visibility is independent of the street's visibility.
    backing=Node3D.new()
    backing.name="HouseGlazing"
    g.street.add_child(backing)
    var pane_mesh=make_glass()
    shard=make_shard()
    for lot in pilot.interiors.homes:
        # Draw eleven independent windows in one instanced pass per house.
        var batch=MultiMesh.new()
        batch.transform_format=MultiMesh.TRANSFORM_3D
        batch.mesh=pane_mesh
        batch.instance_count=lot.panes.size()
        var panes=MultiMeshInstance3D.new()
        panes.multimesh=batch
        panes.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
        panes.visibility_range_end=48. if game.street.mobile else 72.
        panes.visibility_range_end_margin=3.
        backing.add_child(panes)
        for i in lot.panes.size():
            var pane=lot.panes[i]
            var view=Node3D.new()
            view.name="PictureWindow" if pane.vault else "Sash"
            backing.add_child(view)
            var n=lot.transform.basis_xform(pane.normal)
            view.position=lot.world(pane.center.x,pane.center.y,(pane.bottom+pane.top)*.5)
            view.rotation.y=atan2(n.x,n.y)
            view.scale=Vector3(pane.half*2.,pane.top-pane.bottom,1.)
            pane.view=view
            pane.batch=batch
            pane.index=i
            batch.set_instance_transform(i,view.transform)

func reset():
    if vaulting and pilot.at.distance_to(takeoff)<3.:
        pilot.at=takeoff if elapsed<READY+FLIGHT*.5 else landing
        pilot.rise=0.
        pilot.upspeed=0.
        pilot.actor.touch_down()
    vaulting=false
    traversal=null
    elapsed=0.
    for lot in pilot.interiors.homes:
        for pane in lot.panes:
            if pane.broken:pane.batch.set_instance_transform(pane.index,pane.view.transform)
            pane.broken=false
            pane.view.show()
    for batch in fragments:batch.node.queue_free()
    fragments.clear()

# The intact sheet and its two raking highlights are one transparent draw.
func make_glass()->Mesh:
    var mat=StandardMaterial3D.new()
    mat.transparency=BaseMaterial3D.TRANSPARENCY_ALPHA
    mat.cull_mode=BaseMaterial3D.CULL_DISABLED
    mat.vertex_color_use_as_albedo=true
    mat.roughness=.18
    mat.metallic=.23
    var st=SurfaceTool.new()
    st.begin(Mesh.PRIMITIVE_TRIANGLES)
    st.set_material(mat)
    sheet(st,-.5,.5,-.5,.5,0.,Color(.44,.8,.93,.12),Color(.45,.74,.92,.35))
    for offset in [-.42,.09]:
        sheet(st,offset,offset+.109,-.49,.49,.263,Color(.87,.99,1.,.025),Color(.83,.96,1.,.22))
        sheet(st,offset+.134,offset+.15,-.49,.49,.263,Color(.94,.99,1.,.07),Color(.95,.99,1.,.35))
    st.generate_normals()
    return st.commit()

func sheet(st:SurfaceTool,left,right,bottom,top,tilt,lo,hi):
    var a=Vector3(left,bottom,0.)
    var b=Vector3(right,bottom,0.)
    var c=Vector3(right+tilt,top,0.)
    var d=Vector3(left+tilt,top,0.)
    for v in [a,c,b,a,d,c]:
        st.set_color(lo if v.y==bottom else hi)
        st.add_vertex(v)

func make_shard()->Mesh:
    var mat=StandardMaterial3D.new()
    mat.vertex_color_use_as_albedo=true
    mat.cull_mode=BaseMaterial3D.CULL_DISABLED
    mat.roughness=.085
    mat.metallic=.55
    mat.emission_enabled=true
    mat.emission=Color(.13,.29,.36)
    mat.emission_energy_multiplier=.45
    var st=SurfaceTool.new()
    st.begin(Mesh.PRIMITIVE_TRIANGLES)
    st.set_material(mat)
    var a=Vector3(-.72,-.29,0.)
    var b=Vector3(.32,.68,0.)
    var c=Vector3(.53,-.42,0.)
    var tip=Vector3(.014,.02,.17)
    for v in [a,b,tip,b,c,tip,c,a,tip]:
        st.set_color(Color(1.,1.,1.) if v==tip else Color(.7,.9,1.))
        st.add_vertex(v)
    st.generate_normals()
    return st.commit()

func scatter(lot,pane,hit:Vector3):
    var pieces=MultiMesh.new()
    pieces.transform_format=MultiMesh.TRANSFORM_3D
    pieces.use_colors=true
    pieces.mesh=shard
    pieces.instance_count=SHARDS
    var node=MultiMeshInstance3D.new()
    node.multimesh=pieces
    node.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
    backing.add_child(node)
    var center=pane.view.position
    node.position=center
    var n=lot.transform.basis_xform(pane.normal)
    var normal=Vector3(n.x,0.,n.y)
    var tangent=Vector3.UP.cross(normal)
    var player_side=(Vector2(center.x,center.z)-pilot.at).dot(n)
    var forward=normal*signf(player_side)
    var specs=[]
    for i in SHARDS:
        var w=seed_rng.randf_range(-.94,.94)*pane.half
        var h=seed_rng.randf_range(-.45,.45)*(pane.top-pane.bottom)
        var at=tangent*w+Vector3.UP*h
        var outward=(center+at-hit).normalized()
        var velocity=forward*seed_rng.randf_range(-.48,2.1)+Vector3.UP*seed_rng.randf_range(-.3,1.84)+outward*1.14
        var axis=(tangent*seed_rng.randf_range(-1.,1.)+normal+Vector3.UP*seed_rng.randf()).normalized()
        var size=seed_rng.randf_range(.047,.212)
        var floor_level=lot.base+(4.728 if pane.bottom>4.49 else 1.548)-center.y
        # First impact with the floor, followed by a short diminishing bounce.
        var impact=(velocity.y+sqrt(velocity.y*velocity.y+23.*(at.y-floor_level)))/11.5
        specs.append([at,velocity,axis,size,impact,seed_rng.randf_range(8.,24.)])
        pieces.set_instance_color(i,Color(.55,.89,1.) if i%3 else Color(1.,.99,.91))
    fragments.append({"node":node,"specs":specs,"floor":lot.base+(4.728 if pane.bottom>4.49 else 1.548)-center.y,"time":0.})
    animate_fragments(fragments.back(),0.)

func animate_fragments(batch,dt):
    batch.time+=dt
    var t=batch.time
    var mm=batch.node.multimesh
    for i in SHARDS:
        var data=batch.specs[i]
        var contact=data[4]
        var span=minf(t,contact)
        var p=data[0]+data[1]*span-Vector3.UP*5.75*span*span
        var size=data[3]*(1.-smoothstep(.72+.011*i,SETTLE,t))
        var spin=Basis(data[2],data[5]*span)
        if t>=contact:
            var after=t-contact
            p.y=batch.floor+maxf(0.,after*(.935-5.75*after))
            p+=Vector3(data[1].x,0.,data[1].z)*minf(.19,after)*.35
            spin=Basis(Vector3.UP,data[5])*Basis(Vector3.RIGHT,PI*.5)
        mm.set_instance_transform(i,Transform3D(spin.scaled(Vector3.ONE*maxf(.0001,size)),p))

# Query the same wall records as Pilot.occluded, even for rotated and mirrored
# lots. A precise point test keeps impacts on adjacent plaster from breaking glass.
func break_at(point:Vector3)->bool:
    var world=Vector2(point.x,point.z)
    for lot in pilot.interiors.cells.get(pilot.interiors.key(world),[]):
        var local=lot.inverse*world
        for pane in lot.panes:
            if not pane.broken and pane.covers(local,point.y-lot.base):
                return shatter(lot,pane,point)
    return false

func shatter(lot,pane,point:Vector3)->bool:
    if pane.broken:return false
    pane.broken=true
    pane.view.hide()
    pane.batch.set_instance_transform(pane.index,Transform3D(Basis.IDENTITY.scaled(Vector3.ZERO),pane.view.position))
    scatter(lot,pane,point)
    var sound=game.sounds.get("glass")
    if sound:
        sound.pitch_scale=seed_rng.randf_range(.96,1.05)
        sound.play()
    return true

func nearby(jumping=false,unbroken=false):
    if vaulting or pilot.rise>.04 or pilot.actor.launch_left>0. or pilot.trial or game.done():return null
    var forward=Vector2.UP.rotated(-pilot.heading)
    var best=INF
    var pair=null
    for lot in pilot.interiors.cells.get(pilot.interiors.key(pilot.at),[]):
        var p=lot.inverse*pilot.at
        var facing=lot.inverse.basis_xform(forward)
        for pane in lot.panes:
            if absf(pilot.actor.position.y+1.35-lot.base-(pane.bottom+pane.top)*.5)>1.05:continue
            if jumping and not pane.vault:continue
            if pane.broken and (unbroken or not pane.vault):continue
            var delta=pane.center-p
            var dist=pane.normal.dot(delta)
            var lateral=absf(pane.tangent.dot(delta))
            if absf(dist)>1.56 or absf(dist)<.325:continue
            if lateral>(.799 if pane.vault else .72):continue
            if facing.dot(pane.normal)*signf(dist)<.42:continue
            var score=delta.length_squared()
            if score<best:
                best=score
                pair=[lot,pane]
    return pair

func prompt()->String:
    var pair=nearby()
    if not pair:return ""
    return "Прыгнуть в окно" if pair[1].broken else "Разбить стекло"

func punch()->bool:
    var pair=nearby(false,true)
    if not pair:return false
    var lot=pair[0]
    var pane=pair[1]
    var p=lot.inverse*pilot.at
    var hand=pane.center+pane.tangent*clampf((p-pane.center).dot(pane.tangent),-.54,.54)
    return shatter(lot,pane,lot.world(hand.x,hand.y,(pane.bottom+pane.top)*.5))

func try_jump()->bool:
    var pair=nearby(true)
    if not pair:return false
    var lot=pair[0]
    var pane=pair[1]
    var p=lot.inverse*pilot.at
    var outward=p.x<pane.center.x
    # Stay away from planters on the reveal and the two edges of the bench.
    var lateral=clampf(p.y,3.239,3.817)
    start=pilot.at
    takeoff=lot.transform*Vector2(-6.43 if outward else -4.46,lateral)
    landing=lot.transform*Vector2(-4.312 if outward else -6.651,lateral)
    if pilot.clamp_obstacles(landing).distance_squared_to(landing)>.0001:return false
    yaw_from=pilot.heading
    yaw_to=pilot.goal_yaw(landing-takeoff)
    traversal=pair
    elapsed=0.
    vaulting=true
    pilot.velocity=Vector2.ZERO
    pilot.previous_input=Vector2.ZERO
    pilot.reversal=0.
    pilot.actor.release_turn()
    pilot.actor.windup(4.3)
    pilot.actor.jump_clip=pilot.actor.jump_rows["VaultR" if pilot.actor.reversed_lead else "Vault"]
    pilot.actor.launch_span=READY
    pilot.actor.launch_left=READY
    return true

func step(dt:float):
    for i in range(fragments.size()-1,-1,-1):
        var batch=fragments[i]
        if batch.time+dt>=SETTLE:
            batch.node.queue_free()
            fragments.remove_at(i)
        else:
            animate_fragments(batch,dt)
    if not vaulting:return
    elapsed+=dt
    var f=clampf((elapsed-READY)/FLIGHT,0.,1.)
    var lead=smoothstep(0.,READY,elapsed)
    pilot.heading=lerp_angle(yaw_from,yaw_to,lead)
    pilot.actor.launch_left=maxf(READY-elapsed,0.)
    if elapsed<READY:
        pilot.at=start.lerp(takeoff,lead)
        pilot.speed=lerpf(pilot.speed,3.56,lead)
    else:
        if f>=.125 and not traversal[1].broken:
            shatter(traversal[0],traversal[1],traversal[1].view.position)
        var fraction=f+.073*sin(TAU*(f-.5))
        pilot.at=takeoff.lerp(landing,fraction)
        pilot.speed=3.56
        pilot.rise=4.*LIFT*f*(1.-f)
        # Drive's authored vault phase is keyed to vertical velocity.
        pilot.upspeed=5.43*(1.-2.*f)
    if f>=1.:
        pilot.at=landing
        pilot.rise=0.
        pilot.upspeed=0.
        pilot.speed=0.
        pilot.actor.touch_down(maxf(0.,elapsed-READY-FLIGHT))
        traversal=null
        vaulting=false
    pilot.pose(dt,0.)
