extends Node
var world
var hero
var good=true
var photos=false
func expect(flag,description):
    if not flag:
        push_error(description)
        good=false

func snap(label):
    if not photos:return
    for i in range(13):
        await RenderingServer.frame_post_draw
    var filename=ProjectSettings.globalize_path("res://../proof/runner/")+("touch_" if world.mobile else "")+label+".jpg"
    var shot=get_viewport().get_texture().get_image()
    print("SAVED ",label," ",shot.save_jpg(filename,.96), " at ",hero.at, " phase ",hero.actor.phase)
func tick(n):
    for frame in n:hero.step(1./60.)
# Measure the visible cross-body motion, independent of the model's bone axes.
func check_run(speed):
    var actor=hero.actor
    var sk=actor.rig
    var yaw=[]
    var roll=[]
    var twist=[]
    var total=0.
    var flex={"Left":[],"Right":[]}
    var energy=Vector2.ZERO
    for frame in 120:
        actor.phase=frame/120.
        actor.pace=speed
        actor.weight=1.
        actor.animate(0.,speed,0.,0.,0.,0.)
        var p=(sk.get_bone_global_pose(actor.bones.LeftUpLeg).origin-sk.get_bone_global_pose(actor.bones.RightUpLeg).origin).normalized()
        var s=(sk.get_bone_global_pose(actor.bones.LeftArm).origin-sk.get_bone_global_pose(actor.bones.RightArm).origin).normalized()
        for side in flex:
            var arm=sk.get_bone_global_pose(actor.bones[side+"Arm"]).origin
            var elbow=sk.get_bone_global_pose(actor.bones[side+"ForeArm"]).origin
            var hand=sk.get_bone_global_pose(actor.bones[side+"Hand"]).origin
            flex[side].append(rad_to_deg((elbow-arm).angle_to(hand-elbow)))
        var shoulder=rad_to_deg(atan2(s.z,s.x))
        var pelvis=rad_to_deg(atan2(p.z,p.x))
        roll.append(rad_to_deg(asin(p.y)))
        yaw.append(shoulder)
        twist.append(shoulder-pelvis)
        total+=shoulder*pelvis
        energy+=Vector2(shoulder*shoulder,pelvis*pelvis)
    for side in flex:
        var angles=flex[side]
        expect(angles.max()-angles.min()>(50. if speed>5. else 36.) and angles.max()<115. and angles.min()>50.,"Drive elbow excursion "+side)
        for j in angles.size():expect(absf(angles[j]-angles[j-1])<4.2,"Drive elbow discontinuity")
        print("ELBOW ",speed," ",side," ",angles.min()," … ",angles.max())
    var coupling=total/sqrt(maxf(energy.x*energy.y,.001))
    var tilt=roll.max()-roll.min()
    var turn=yaw.max()-yaw.min()
    print("RUN_CYCLE %.2f m/s | pelvis roll %.2f | shoulders yaw %.2f | relative yaw %.2f | coupling %.3f"%[speed,tilt,turn,twist.max()-twist.min(),coupling])
    expect(tilt<6.,"Pelvis rocking")
    expect(turn>24. and turn<46.,"Shoulder turn")
    expect(coupling<-.62,"Missing torso counter-rotation")
    hero.home()

func chest_pitch():
    var actor=hero.actor
    var sk=actor.rig
    var shoulders=(sk.get_bone_global_pose(actor.bones.LeftArm).origin+sk.get_bone_global_pose(actor.bones.RightArm).origin)*.5
    var line=sk.global_basis*(shoulders-sk.get_bone_global_pose(actor.bones.Hips).origin)
    return rad_to_deg(atan2(line.dot(actor.global_basis*Vector3.FORWARD),line.y))

func check_lean():
    var actor=hero.actor
    for grade in [-.125,0.,.125]:
        var pitch=[]
        for speed in [4.12,6.6]:
            var mean=0.
            actor.weight=1.
            actor.pace=speed
            for i in 64:
                actor.phase=i/64.
                actor.animate(0.,speed,0.,grade,0.,0.)
                mean+=chest_pitch()/64.
            pitch.append(mean)
        print("LEAN grade %.3f | jog %.2f | sprint %.2f"%[grade,pitch[0],pitch[1]])
        expect(pitch[0]>9. and pitch[0]<16.,"Jog posture")
        expect(pitch[1]>pitch[0]+7. and pitch[1]<27.,"Sprint posture")
    hero.home()
    hero.virtual=Vector2.UP
    hero.virtual_dash=true
    var peak=0.
    for i in 42:
        hero.step(1./60.)
        peak=maxf(peak,chest_pitch())
    print("DRIVE peak %.2f | cruise %.2f"%[peak,chest_pitch()])
    expect(peak>chest_pitch()+.8 and peak<33.,"Acceleration")
    hero.virtual=Vector2.ZERO
    tick(50)
    expect(absf(chest_pitch())<6.,"Return to upright")
    hero.home()

func check_drive():
    var actor=hero.actor
    var sk=actor.rig
    var b=actor.bones
    var rest=sk.get_bone_global_rest(b.Head).basis.inverse()
    for fps in [30,60]:
        hero.home()
        var lead=0.
        for repeat in 2:
            hero.jump()
            for f in roundi(.383*fps):hero.step(1./fps)
            var ankle=sk.get_bone_global_pose(b.LeftFoot).origin.y-sk.get_bone_global_pose(b.RightFoot).origin.y
            var wrist=sk.get_bone_global_pose(b.LeftHand).origin.z-sk.get_bone_global_pose(b.RightHand).origin.z
            expect(absf(ankle)>11. and absf(wrist)>25. and ankle*wrist<0.,"Missing contralateral jump motion")
            if repeat:expect(ankle*lead<0.,"Standing jump did not change lead")
            lead=ankle
            for f in fps:hero.step(1./fps)
            expect(hero.rise==0. and actor.landing>=1.,"Incomplete standing landing")
        var ranges=[]
        for fast in [false,true]:
            hero.home()
            hero.virtual=Vector2.UP
            hero.virtual_dash=fast
            for f in fps:hero.step(1./fps)
            var tilt=[]
            for f in fps:
                hero.step(1./fps)
                var face=sk.get_bone_global_pose(b.Head).basis*rest
                tilt.append(rad_to_deg(asin(clampf(face.z.y,-1.,1.))))
            var span=tilt.max()-tilt.min()
            expect(span>1.5 and span<6.,"Drive head pitch outside range")
            ranges.append(span)
        expect(ranges[1]>ranges[0],"Missing head response to sprint")
        print("DRIVE jump leads OK | head pitch ranges at ",fps," Hz ",ranges)
    hero.home()

func check_profiles():
    var shots=[]
    var places=[]
    for slot in 3:
        var key=InputEventKey.new()
        key.keycode=KEY_1+slot
        key.pressed=true
        expect(world.selector.handle(key) and hero.actor.profile==slot,"Profile hotkey")
        key.physical_keycode=KEY_T
        expect(world.selector.handle(key) and hero.trial,"Start preview")
        var peaks=[0.,0.]
        var span=[0.,0.]
        var pivot_angle=0.
        var body_turn=0.
        var brace=0.
        var airborne_pose=[]
        var least_ground=1.
        for f in 432:
            hero.step(1./60.)
            var p=hero.actor
            var sk=p.rig
            var index=0 if f<330 else 1
            peaks[index]=maxf(peaks[index],hero.rise)
            if f>145 and f<178:
                body_turn=maxf(body_turn,absf(p.power.x))
                brace=maxf(brace,p.power.z)
            if slot==1:
                if hero.rise>.001:
                    var distance=sk.get_bone_global_pose(p.bones.LeftHand).origin-sk.get_bone_global_pose(p.bones.RightHand).origin
                    span[index]=maxf(span[index],absf(distance.x))
                if f==161:pivot_angle=absf(rad_to_deg(angle_difference(-PI*.5,hero.heading)))
            if f==241 or f==365:
                var hand=sk.get_bone_global_pose(p.bones.RightHand).origin
                var foot=sk.get_bone_global_pose(p.bones.LeftFoot).origin
                airborne_pose.append(hand.distance_to(foot))
            if hero.rise<=.001:
                for m in p.soles:
                    var pt=sk.global_transform*sk.get_bone_global_pose(m[0])*m[1]
                    least_ground=minf(least_ground,pt.y-hero.ground(Vector2(pt.x,pt.z)))
        print("PRESET ",slot+1," | jump peaks ",peaks," | turn ",snappedf(body_turn,.01)," | plant ",snappedf(brace,.01)," | floor ",snappedf(least_ground,.001)," | pose ",airborne_pose)
        if slot==1:
            print("DRIVE wrist span cm ",span," | pivot degrees at braking ",snappedf(pivot_angle,.1))
            expect(span.max()<68. and span.min()>20.,"Lost compact arm swing in Drive")
            expect(pivot_angle>87. and pivot_angle<126.,"Pelvis spins before outside foot plants")
        expect(not hero.trial and hero.speed<.015 and hero.rise==0.,"Preview did not stop")
        expect(body_turn>.58 and brace>.55,"Missing pivot response")
        expect(peaks.min()>.84 and peaks.max()<.9,"Jump height changes between profiles")
        expect(least_ground>-.042,"Foot sank into road")
        for pose in shots:expect(absf(airborne_pose[0]-pose[0])>1.,"Identical moving jumps")
        shots.append(airborne_pose)
        places.append(hero.at)
        expect(hero.at.distance_to(places[0])<.001,"Test routes differ")
        hero.home()
        hero.virtual=Vector2.UP
        hero.virtual_dash=true
        for f in 45:hero.step(1./30.)
        hero.jump()
        for f in 7:hero.step(1./30.)
        var before=hero.rise
        key.physical_keycode=KEY_TAB
        key.keycode=KEY_TAB
        expect(world.selector.handle(key) and hero.actor.profile==(slot+1)%3,"Cycle during flight")
        hero.step(1./30.)
        expect(hero.rise>before and hero.speed>6.49,"Switch reset jump or momentum")
        for f in 25:hero.step(1./30.)
        expect(hero.rise==0. and hero.actor.transition>=1.,"Landing failed at 30Hz")
    var tap=InputEventScreenTouch.new()
    tap.position=world.selector.get_global_transform_with_canvas()*Vector2(185,32)
    tap.index=5
    tap.pressed=true
    expect(world.selector.handle(tap) and hero.actor.profile==1,"Touch selection")
    tap.pressed=false
    expect(world.selector.handle(tap),"Touch release")
    hero.home()
    expect(hero.actor.profile==1,"Reset lost Drive selection")

func check_roads():
    var saved=hero.cases
    var test_cases:Array[Vector2]=[]
    hero.cases=test_cases
    hero.home()
    hero.at=Vector2(4.,-18.3)
    hero.virtual=Vector2.RIGHT
    tick(60)
    expect(hero.at.x<5.4 and hero.at.x>5.1,"Truck boundary")
    # Reach all four ends from the middle, including both former end stops.
    var junction=Vector2(0.,-30.)
    for finish in [Vector2(0.,-97.35),Vector2(0.,34.),Vector2(-52.,-30.),Vector2(52.,-30.)]:
        hero.home()
        hero.at=junction
        hero.virtual=junction.direction_to(finish)
        hero.virtual_dash=true
        tick(ceili(junction.distance_to(finish)/6.6*60.)+20)
        expect(hero.at.distance_to(finish)<.01,"Unreachable exit "+str(finish))
        if finish.y< -76.:continue
        var barrier=finish+hero.virtual*.75
        var foot=Vector3(barrier.x,hero.ground(barrier),barrier.y)
        var lateral=absf(finish.x)>30.
        expect(hero.blocked(foot+Vector3.UP) and not hero.blocked(foot+Vector3.UP*(2.1 if lateral else 1.6)),"Barricade camera "+str(finish))
        if lateral:
            expect(hero.blocked(foot+Vector3.UP*1.6) and not hero.blocked(foot+Vector3.UP*1.6+Vector3.BACK*2.),"Sign height")
    for side in [-1.,1.]:
        for z in [-22.5,-37.5]:
            var sidewalk=hero.ground(Vector2(6.*side,z))-hero.ground(Vector2(0.,z))
            expect(absf(sidewalk-.154)<.001,"Sidewalk height")
            var corner=Vector2((33.2 if z> -30. else 38.1)*side,z)
            expect(hero.clamp_obstacles(corner).distance_to(corner)>1.3,"Entered a yard")
            expect(hero.blocked(Vector3(corner.x,1.,corner.y)),"Camera entered a yard")
        for x in [6.,12.,31.]:
            expect(absf(hero.ground(Vector2(side*x,-30.))+3.125)<.001,"Uneven junction")
    for tree in [Vector2(-6.15,5.95),Vector2(6.58,-51.67),Vector2(6.68,10.)]:
        expect(hero.clamp_obstacles(tree).distance_to(tree)>.65,"Through trunk "+str(tree))
        expect(hero.blocked(Vector3(tree.x,hero.ground(tree)+1.4,tree.y)),"Trunk camera "+str(tree))
    hero.home()
    test_cases.append(junction)
    hero.at=junction+Vector2.LEFT*3.
    hero.virtual=Vector2.RIGHT
    tick(60)
    expect(absf(hero.at.x+.971)<.003,"Case boundary")
    var base=Vector3(0.,hero.ground(junction),-30.)
    expect(hero.blocked(base+Vector3.UP) and not hero.blocked(base+Vector3.UP*1.6),"Case height")
    hero.orbit=PI*.5
    hero.elevation=.32
    hero.follow(0.,true)
    expect(hero.arm_len<.5 and not hero.blocked(hero.cam.position),"Short arm inside case")
    hero.cases=saved
    hero.home()
    print("STREET_CHECK four exits | sidewalks | trees | truck | cases | camera")

func contact(index,point,down=true):
    var e=InputEventScreenTouch.new()
    e.position=point
    e.index=index
    e.pressed=down
    world.route_event(e)

func swipe(index,point,delta):
    var e=InputEventScreenDrag.new()
    e.index=index
    e.position=point
    e.relative=delta
    world.route_event(e)

func button(code):
    var e=InputEventKey.new()
    e.pressed=true
    e.physical_keycode=code
    e.keycode=code
    world.route_event(e)

func tap_button(point):
    contact(4,point)
    contact(4,point,false)

func check_controls():
    var ui=world.gestures
    var g=world.matchplay
    g.hud.restart()
    tap_button(g.hud.profile_rect().get_center())
    expect(world.selector.visible,"Motion options hidden")
    tap_button(g.hud.profile_rect().get_center())
    expect(not world.selector.visible,"Motion options still pinned")
    var start=ui.home_center()
    var right=ui.size*Vector2(.68,.46)
    contact(1,start)
    swipe(1,start+Vector2.UP*96.,Vector2.UP*96.)
    contact(2,right)
    swipe(2,right+Vector2(80,0),Vector2(80,0))
    tick(22)
    contact(3,ui.jump_center())
    tick(12)
    expect(hero.left_id==1 and hero.right_id==2 and hero.speed>5. and hero.rise>.35 and hero.orbit<-.2,"Jump disrupted steering")
    contact(3,ui.jump_center(),false)
    contact(2,right,false)
    swipe(1,start+Vector2.UP*172.,Vector2.UP*76.)
    contact(1,start,false)
    tick(31)
    var pos=hero.at
    var yaw=hero.orbit
    contact(2,ui.eye_center())
    swipe(2,ui.eye_center()+Vector2(360,0),Vector2(360,0))
    tick(11)
    expect(hero.auto_run and hero.speed>6.49 and absf(hero.camera_yaw()-yaw)>1. and hero.orbit==yaw,"Sprint lock or free look")
    expect((hero.at-pos).normalized().dot(Vector2.UP.rotated(-yaw))>.99,"Look changed sprint heading")
    contact(2,ui.eye_center(),false)
    tick(24)
    expect(hero.glance.length()<.015,"Free look return")
    tap_button(start)
    tick(25)
    expect(not hero.auto_run and hero.speed<.01,"Touch to cancel run")
    tap_button(ui.shoulder_center())
    expect(not hero.right,"Shoulder button")
    tap_button(start+Vector2.UP*hero.LOCK_DISTANCE)
    expect(hero.auto_run,"Sprint button")
    tap_button(ui.camera_center())
    expect(not hero.auto_run and not hero.visible and not g.visible,"Sprint survived gallery")
    tap_button(ui.camera_center())
    expect(hero.follow_on and hero.left_id==-1 and hero.right_id==-1 and hero.eye_id==-1,"Finger leaked")
    print("MOBILE_CHECK three fingers | sprint | free look | shoulder | gallery")

func check_supplies():
    var g=world.matchplay
    var nav=preload("res://routes.gd").new()
    nav.setup(hero)
    var start=hero.at
    expect(hero.interiors.cases.size()==75 and hero.cases.size()==75 and g.cases.size()==75,"Supply count")
    for pass_id in 2:
        var residential={}
        var upstairs=0
        var garage=0
        var diner=0
        expect(g.nearest==-1 and g.supply_door.is_finite() and g.waypoint()!=start,"Missing entrance guidance")
        for i in g.cases.size():
            var p=hero.cases[i]
            var c=g.cases[i]
            var msg="case "+str(i)
            expect(c.age<0. and is_zero_approx(c.lid.rotation.x),"Not reset "+msg)
            expect(c.mesh.global_position.is_equal_approx(hero.interiors.cases[i]),"Model mismatch "+msg)
            expect(c.entry.is_finite() and c.entry==hero.interiors.entry_for(p) and (hero.interiors.overhead(p)<INF or (p.y<=-76. and c.entry==hero.interiors.harbor.GATE)),"Outdoor "+msg)
            for other in i:expect(c.mesh.position.distance_to(g.cases[other].mesh.position)>2.,"Overlapping "+msg)
            for pair in world.buildings:
                var local=pair[0].to_local(c.mesh.global_position)
                if pair[1]=="diner":
                    if local.x>2.43 and local.x<10.05 and absf(local.z)<8.04:diner+=1
                elif local.x< -5.49 and local.x> -12.63 and local.z> -5.38 and local.z<.69:
                    if local.y>4.:upstairs+=1
                    else:residential[pair[0]]=residential.get(pair[0],0)+1
                elif local.x< -4.65 and local.x> -12.63 and local.z>1.07 and local.z<5.35:
                    garage+=1
            var level=hero.interiors.case_levels[i]
            var route=nav.path(start,p,0,level)
            var at=start
            hero.level_id=0
            for goal in route:
                var n=maxi(1,ceili(at.distance_to(goal)/.11))
                var from=at
                for j in range(1,n+1):
                    var q=from.lerp(goal,float(j)/n)
                    hero.level_id=hero.interiors.advance(at,q,hero.level_id)
                    var actual=hero.clamp_obstacles(q,hero.level_id)
                    expect(actual.distance_to(q)<.002,"Blocked route to "+msg+" at "+str(q))
                    at=actual
            expect(hero.level_id==level,"Wrong floor "+msg)
            hero.at=at
            hero.pose(0.,0.)
            g.sync()
            expect(g.nearest==i and g.close_enough() and hero.clamp_obstacles(at,level).is_equal_approx(at),"Inaccessible "+msg)
            if pass_id==0:g.interact()
        expect(upstairs==19 and garage==19 and diner==2 and residential.size()==19 and residential.values().count(2)==5 and residential.values().count(1)==14,"Wrong indoor distribution")
        if pass_id==0:
            expect(g.count==75 and g.state==g.State.ROAM,"Not all supplies can open during warm-up")
            g.show_loot(1.5)
        button(KEY_BACKSPACE)
    print("SUPPLY_CHECK 24 residential | 19 upper | 19 garage | 2 diner | 9 port | 2 seed bank | 75 reachable before and after restart")

func check_upper():
    var g=world.matchplay
    for n in [0,5,7,9,17]:
        var lot=hero.interiors.homes[n]
        var id=lot.upper_case
        var item=g.cases[id]
        var lane=preload("res://routes.gd").AISLE
        hero.home()
        hero.at=lot.transform*lane[0]
        hero.orbit=hero.goal_yaw(lot.transform.basis_xform(Vector2.LEFT))
        hero.elevation=-.12
        hero.heading=hero.orbit
        hero.pose(0.,0.)
        hero.follow(0.,true)
        var height=hero.actor.position.y
        hero.virtual=Vector2.UP
        for i in 55:
            hero.step(1./30.)
            var delta=hero.actor.position.y-height
            expect(delta<.21 and delta>=-.001,"Discontinuous stair rise "+str(delta))
            height=hero.actor.position.y
        expect(hero.level_id==1 and absf(height-lot.base-4.72)<.01,"Missed upper landing")
        hero.clear_input()
        hero.at=lot.transform*lane.back()
        hero.pose(0.,0.)
        g.sync()
        expect(g.nearest==id and g.close_enough(),"Missing upper interaction")
        g.interact()
        g.show_loot(1.47)
        g.sync()
        expect(g.nearby!=null and item.age>0.,"Missing upstairs loot")
        for drop in item.items:
            expect(absf(drop.floor_pos.y-height)<.012 and drop.level_id==1,"Loot fell through floor")
            hero.level_id=0
            expect(not drop.can_take(hero),"Collected through ceiling")
            hero.level_id=1
        g.interact()
        expect(item.items.any(func(d):return d.phase==d.Phase.TAKEN),"No upstairs pickup")
        hero.at=lot.transform*lane[2]
        hero.orbit=hero.goal_yaw(lot.transform.basis_xform(Vector2.RIGHT))
        hero.heading=hero.orbit
        hero.virtual=Vector2.UP
        for i in 55:
            hero.step(1./30.)
            var delta=hero.actor.position.y-height
            expect(delta>-.21 and delta<=.001,"Discontinuous stair descent "+str(delta))
            height=hero.actor.position.y
        expect(hero.level_id==0 and absf(height-lot.base-1.54)<.01,"Missed ground landing")
        button(KEY_BACKSPACE)
    print("UPPER_CHECK continuous climb | upper loot | slab separation | descent | reset")

func check_ark():
    var g=world.matchplay
    var harbor=hero.interiors.harbor
    var pilot_routes=preload("res://routes.gd").new()
    pilot_routes.setup(hero)
    for side in [-1.,1.]:
        hero.home()
        hero.at=Vector2(0.,-73.)
        var marks=[Vector2(0,-94.),Vector2(side*18.,-94.),Vector2(side*18.,-104.),
            Vector2(side*20.8,-104.),Vector2(side*20.8,-114.),Vector2(side*12.25,-114.)]
        if side>0.:
            marks.append_array([Vector2(12.,-107.68),Vector2(-12.23,-107.68),Vector2(-12.23,-114.)])
        marks.append(Vector2(3.42,-114.))
        for end in marks:
            var start=hero.at
            var total=ceili(start.distance_to(end)/.075)
            for i in range(1,total+1):
                var p=start.lerp(end,float(i)/total)
                var level=hero.interiors.advance(hero.at,p,hero.level_id)
                var actual=hero.clamp_obstacles(p,level)
                expect(actual.distance_to(p)<.003 and level==0,"Gangway or staircase blocked at "+str(p))
                expect(absf(hero.ground(actual)-hero.ground(hero.at))<.10,"Height jump at "+str(p))
                hero.at=actual
        hero.pose(0.,0.)
        g.step(.02)
        expect(g.rescue.can_signal and absf(hero.actor.position.y-harbor.HELM)<.01,"Unreachable beacon")
        if world.gestures:tap_button(g.hud.action_rect().get_center())
        else:button(KEY_E)
        expect(g.rescue.sent and g.rescue.beacon.visible and g.shield==50.,"No radio signal")
        button(KEY_E)
        expect(g.shield==50.,"Duplicate beacon reward")
        for i in 145:g.step(.1)
        expect(g.rescue.arrived and g.rescue.boat.visible and absf(g.rescue.boat.position.x-32.55)<.02,"Rescue failed to dock")
        button(KEY_BACKSPACE)
        expect(not g.rescue.sent and not g.rescue.boat.visible and not g.rescue.beacon.visible,"Radio reset")
    hero.level_id=harbor.LAB
    hero.at=Vector2(3.42,-114.)
    g.sync()
    expect(not g.rescue.can_signal,"Beacon accessible through the laboratory ceiling")
    hero.level_id=0
    for x in [-8.,8.]:
        var src=Vector2(0.,-104.)
        var dest=Vector2(x,-113.)
        var path=pilot_routes.path(src,dest,0,2)
        expect(path.size()>=2,"No route into seed vault")
        if path.is_empty():continue
        var route_back=pilot_routes.path(path[-1],src,2,0)
        expect(route_back.size()>=2 and route_back[-1].distance_to(src)<.02,"No return from seed vault")
        hero.at=src
        for line in [path,route_back]:
            for end in line:
                var start=hero.at
                var total=ceili(start.distance_to(end)/.065)
                for i in range(1,total+1):
                    var p=start.lerp(end,float(i)/total)
                    hero.level_id=hero.interiors.advance(hero.at,p,hero.level_id)
                    hero.at=hero.clamp_obstacles(p,hero.level_id)
                    expect(hero.at.distance_to(p)<.003 and absf(hero.ground(hero.at,hero.level_id)-harbor.LAB_FLOOR)<.02,"Seed vault floor mismatch")
        expect(hero.level_id==0 and hero.at.distance_to(src)<.02,"Stuck under promenade")
    hero.home()
    g.reset()
    print("ARK_CHECK 2 gangways | stairs | signal | rescue | seed vault | return | replay")

func check_circle():
    var g=world.matchplay
    button(KEY_BACKSPACE)
    if world.gestures:check_controls()
    button(KEY_BACKSPACE)
    g.step(.1)
    button(KEY_E)
    expect(g.state==g.State.ROAM and g.count==0,"Out of range pickup")
    check_supplies()
    check_ark()
    check_upper()
    # Reach the case, take the contents exactly once and test pause/reset.
    var demo=10
    hero.at=hero.cases[demo]+Vector2.RIGHT*1.48
    hero.orbit=hero.goal_yaw(hero.cases[demo]-hero.at)
    hero.heading=hero.orbit
    hero.pose(0.,0.)
    hero.follow(0.,true)
    hero.step(1./60.)
    g.step(1./60.)
    tap_button(g.hud.action_rect().get_center())
    button(KEY_E)
    expect(g.state==g.State.ROAM and g.count==1 and g.kits==0 and g.shield==0.,"Opening should not start the zone or auto-loot")
    g.start_circle(false)
    expect(g.state==g.State.APPROACH,"Zone start")
    for i in 40:g.step(1./30.)
    var items=g.cases[demo].items
    expect(g.nearby!=null and items[0].can_take(hero) and items[1].can_take(hero) and g.cases[demo].lid.rotation.x< -1.8,"Loot animation")
    expect(g.nearby.core==0,"First case gives Reef")
    button(KEY_E)
    var cap=g.arena.CAP[0]
    expect(g.arena.active==0 and g.arena.cells[0]==cap and not g.arena.unlocked[1],"First slot not equipped")
    expect(g.nearby.ammo and g.arena.reserve[0]==2*cap,"Separate ammo pickup")
    button(KEY_E)
    expect(g.arena.reserve[0]==3*cap,"Reserve gained")
    var first=g.nearby
    if world.gestures:
        var alternative=items[0] if first==items[1] else items[1]
        tap_button(hero.cam.unproject_position(alternative.model.global_position))
        expect(g.nearby==first and not alternative.mark.visible,"Selecting the other item by touch")
        first=alternative
    else:
        tap_button(g.hud.action_rect().get_center())
    var second=g.nearby
    expect(first!=second and int(g.kits)+int(g.shield/35.)==1,"Take one object")
    var start=hero.at
    hero.at+=Vector2.RIGHT*5.
    for i in 21:g.step(1./30.)
    expect(g.nearby==null and not first.model.visible and second.model.visible and second.mark.visible,"Leftovers should remain")
    var h=second.model.global_position.y
    hero.at=start
    for i in 15:g.step(1./30.)
    expect(absf(h-second.model.global_position.y)>.002 and second.model.global_position.y>second.floor_pos.y+.2,"Floating item")
    if world.gestures:tap_button(g.hud.action_rect().get_center())
    else:button(KEY_E)
    button(KEY_E)
    expect(g.nearby==null and g.kits==1 and g.shield==35.,"Pickup or duplicate reward")
    var clock=g.elapsed
    button(KEY_V)
    g.step(1.)
    expect(g.elapsed==clock and not g.hud.visible,"Gallery continued training")
    button(KEY_V)
    button(KEY_T)
    expect(not hero.trial and g.elapsed==clock,"Trial interrupted training")
    # Check damage at a fixed point on the street, independent of the room
    # used for the pickup test and its distance from the shrinking zone.
    hero.at=Vector2(0.,-7.)
    for i in int((g.FIRST+7.2)*10.):g.step(.1)
    expect(g.outside and g.health<100. and g.shield==0. and g.health>0.,"Outside damage")
    var old=g.health
    button(KEY_H)
    expect(g.health>old and g.kits==0,"Healing")
    for i in 500:g.step(.1)
    expect(g.state==g.State.LOST and g.health==0.,"Loss")
    tap_button(g.hud.again_rect().get_center())
    expect(g.state==g.State.ROAM and g.kits==0 and g.health==100. and not items[0].model.visible and not items[0].mark.visible and is_zero_approx(g.cases[demo].lid.rotation.x),"Replay did not restore cases")
    for rate in [30,60]:
        hero.at=hero.cases[1]+Vector2.RIGHT*1.5
        g.step(1./rate)
        button(KEY_E)
        expect(g.count==1 and g.cases[1].age>=0.,"Residential supply on replay")
        g.start_circle(false)
        hero.at=g.CROSS
        for i in int(g.FIRST+1)*rate:g.step(1./rate)
        expect(g.state==g.State.FINAL and g.target.x>0. if rate==30 else g.state==g.State.FINAL and g.target.x<0.,"Alternate route")
        hero.at=g.target
        for i in rate*2:g.step(1./rate)
        hero.at+=Vector2.UP*4.
        g.step(1./rate)
        expect(g.progress==0. and not g.done(),"Interrupted capture")
        hero.at=g.target
        for i in rate*3+2:g.step(1./rate)
        expect(g.state==g.State.WON and g.health==100.,"Victory")
        button(KEY_BACKSPACE)
    g.branch=-1.
    print("CIRCLE_CHECK cache | bounce | separate pickups | gallery | shield | heal | loss | both routes | reset")

func simulate(n):
    for i in n:
        if not world.matchplay.done() and not world.matchplay.windows.vaulting:hero.step(1./60.)
        world.matchplay.step(1./60.)

func mouse_button(id,down):
    var e=InputEventMouseButton.new()
    e.position=world.get_viewport().get_visible_rect().size*.5
    e.button_index=id
    e.pressed=down
    world.route_event(e)

func check_touch_slots():
    var g=world.matchplay
    var a=g.arena
    var pad=g.hud.pulse
    var movement=world.gestures.home_center()
    button(KEY_BACKSPACE)
    a.equip(0)
    var first=pad.slot_rect(0)
    var second=pad.slot_rect(1)
    expect(first.end.x<second.position.x and first.position.x>g.hud.med_rect().end.x,"Equipment overlaps supplies")
    expect(second.end.x<world.gestures.shoulder_center().x-56.,"Equipment overlaps shoulder")
    expect(pad.panel_rect()==first and pad.region(3)==second.get_center(),"Initial equipment layout")
    contact(1,movement)
    swipe(1,movement+Vector2.UP*74.,Vector2.UP*74.)
    simulate(21)
    var held=hero.stick
    var start=hero.at
    var orbit=hero.orbit
    contact(4,second.get_center())
    swipe(4,second.get_center()+Vector2(80,0),Vector2(80,0))
    contact(4,second.get_center(),false)
    expect(a.active==0 and not a.unlocked[1] and hero.right_id==-1 and hero.orbit==orbit,"Empty slot captured camera or selected an item")
    a.equip(1)
    for wanted in [0,1]:
        var card=first if wanted==0 else second
        tap_button(card.get_center())
        simulate(6)
        expect(a.active==wanted and card==pad.panel_rect() and card.get_center()==pad.region(4),"Wrong item after direct tap")
        expect(hero.left_id==1 and hero.stick==held and hero.speed>1. and hero.right_id==-1,"Item selection stole movement")
    expect(hero.at.distance_to(start)>.12 and pad.owned.is_empty() and not a.firing(),"Movement stalled or equipment contact leaked")
    contact(1,movement,false)
    simulate(48)
    a.cells[1]-=1
    var stock=a.reserve[1]
    tap_button(pad.region(4))
    expect(a.fill>0. and a.active==1,"Active slot did not start refill")
    simulate(83)
    expect(a.cells[1]==a.CAP[1] and a.reserve[1]==stock-1 and a.fill<=0.,"Active slot refill did not finish")
    button(KEY_BACKSPACE)
    print("SLOTS_CHECK direct selection | empty slot | independent movement | active refill")

func check_reticle():
    button(KEY_BACKSPACE)
    var a=world.matchplay.arena
    a.equip(0)
    simulate(54)
    for near in [false,true]:
        a.aim_enable(near)
        for side in [true,false]:
            hero.right=side
            simulate(36)
            var camera=hero.cam
            var hand_side=1. if side else -1.
            var chest=hero.actor.position+Vector3.UP*1.38
            var separation=(camera.position-chest).dot(camera.basis.x)*hand_side
            expect(separation>(.39 if near else .44) and hero.actor.visible,"Reticle too close to player")
            var mid=get_viewport().get_visible_rect().size*.5
            expect(camera.project_ray_normal(mid).dot(-camera.basis.z)>.9999,"Off-centre HUD")
    a.aim_enable(false)
    hero.right=true
    hero.virtual=Vector2.RIGHT
    simulate(32)
    expect(absf(angle_difference(hero.heading,hero.orbit))<.04 and hero.speed>4.,"Side-step framing")
    hero.virtual=Vector2.ZERO
    var saved=hero.cases
    hero.cases=saved.duplicate()
    hero.cases.append(Vector2(0.,-30.))
    hero.at=Vector2(-.973,-30.)
    hero.orbit=PI*.5
    hero.elevation=.32
    hero.pose(0.,0.)
    hero.follow(0.,true)
    expect(hero.close_view and not hero.actor.visible and not a.holder.visible and not a.pack.visible,"Inside avatar")
    hero.cases=saved
    hero.home()
    expect(not hero.close_view and hero.actor.visible and a.holder.visible and a.pack.visible,"Camera did not recover")
    button(KEY_BACKSPACE)
    print("RETICLE_CHECK both shoulders | focus | lateral movement | wall | recovery")

func check_arena():
    var g=world.matchplay
    var a=g.arena
    var pad=g.hud.pulse
    button(KEY_BACKSPACE)
    expect(hero.interiors.entries.size()==39 and g.cases.size()==75,"Accessible district")
    for i in hero.interiors.cases.size():
        var pos=hero.interiors.cases[i]
        expect(absf(hero.ground(Vector2(pos.x,pos.z),hero.interiors.case_levels[i])-pos.y)<.03,"Floating interior case")
    a.equip(0)
    var bag=g.hud.bag
    if world.gestures:tap_button(bag.button_rect().get_center())
    else:button(KEY_B)
    expect(bag.opened,"Open inventory")
    button(KEY_2)
    expect(a.active==0 and not a.unlocked[1],"Locked slot")
    button(KEY_ESCAPE)
    expect(not bag.opened,"Close inventory")
    var finger=pad.region(0)
    if world.gestures:
        tap_button(pad.region(2))
        contact(7,finger)
        swipe(7,finger+Vector2(45,0),Vector2(45,0))
        expect(hero.orbit<-.07,"Drag on pulse")
    else:
        mouse_button(MOUSE_BUTTON_RIGHT,true)
        mouse_button(MOUSE_BUTTON_LEFT,true)
    var cap=a.CAP[0]
    var presses=6
    simulate(27)
    expect(a.throws==presses and a.focus and hero.cam.fov<38.,"Held fire and focus")
    if world.gestures:
        contact(7,finger,false)
        tap_button(pad.region(2))
    else:
        mouse_button(MOUSE_BUTTON_LEFT,false)
        mouse_button(MOUSE_BUTTON_RIGHT,false)
        Input.mouse_mode=Input.MOUSE_MODE_VISIBLE
    simulate(18)
    expect(not a.focus and a.throws==presses and hero.cam.fov>45.,"Release focus")
    button(KEY_R)
    simulate(83)
    expect(a.fill==0. and a.cells[0]==cap and a.reserve[0]==2*cap-presses,"Reload consumes reserve")
    a.equip(1)
    simulate(9)
    # A controlled target in the diner is visible through the entry, but not the wall.
    var base=hero.interiors.entries[0]
    var inside=base+Vector3(5.,1.81,0.)
    var t=a.targets[0]
    for obj in a.targets:obj.model.hide()
    t.model.show()
    t.lives=3
    for closed in [true,false]:
        var aim=inside+Vector3(0.,0.,1.36 if closed else 0.)
        hero.cam.position=aim-Vector3.RIGHT*6.
        hero.cam.look_at(aim)
        hero.actor.position=hero.cam.position-Vector3.UP*1.28
        a.holder.global_transform=Transform3D(hero.cam.global_basis,hero.cam.position+Vector3.RIGHT*.5)
        a.cooldown=0.
        t.model.position=aim
        a.fire()
        expect(a.broken==(0 if closed else 1),"Pulse line of sight")
    a.cells[1]=1
    a.cooldown=0.
    a.fire()
    expect(a.fill>0. and a.cells[1]==0,"Empty core")
    simulate(83)
    expect(a.cells[1]==8 and a.reserve[1]==8,"Auto refill")
    if world.gestures:tap_button(pad.region(3))
    else:button(KEY_X)
    expect(a.active==0 and a.cells[0]==cap,"Slot swap")
    button(KEY_I)
    tap_button(bag.origin()+bag.panel_scale()*bag.action_rect(1).get_center())
    expect(a.active==1 and bag.opened,"Change by card")
    tap_button(bag.origin()+bag.panel_scale()*bag.CLOSE.get_center())
    expect(not bag.opened,"Dismiss bag")
    a.cells[1]=0
    a.reserve[1]=2
    button(KEY_R)
    simulate(10)
    button(KEY_X)
    expect(a.fill==0. and a.reserve[1]==2 and a.cells[1]==0,"Cancelled reload")
    button(KEY_X)
    simulate(84)
    expect(a.cells[1]==2 and a.reserve[1]==0,"Partial reload")
    a.cells[1]=0
    a.fire()
    expect(a.fill==0. and a.cells[1]==0,"Empty reserve")
    a.add_ammo(1,8)
    simulate(85)
    expect(a.cells[1]==8 and a.reserve[1]==0,"Ammo recovery")
    # Move while focused. Keep the view heading and independent leg targets.
    a.aim_enable(true)
    var sk=hero.actor.rig
    for direction in [Vector2.RIGHT,Vector2.DOWN,Vector2.LEFT,Vector2.UP]:
        hero.virtual=direction
        for frame in 35:
            simulate(1)
            var across=hero.actor.global_basis.inverse()*(a.carry.point(sk,hero.actor.bones.RightFoot)-a.carry.point(sk,hero.actor.bones.LeftFoot))
            expect(across.x>.102 and across.x<.68,"Unnatural lateral stride at frame "+str(frame))
        expect(absf(angle_difference(hero.heading,hero.orbit))<.035,"Strafe facing")
        expect(hero.speed>1.5 and hero.speed<=2.50,"Strafe speed")
        var l=hero.actor.to_local(a.carry.point(sk,hero.actor.bones.LeftFoot))
        var r=hero.actor.to_local(a.carry.point(sk,hero.actor.bones.RightFoot))
        expect(l.x<r.x and a.holder.transform.is_finite(),"Feet crossing")
    hero.jump()
    simulate(24)
    expect(hero.rise>.32 and a.focus and a.holder.transform.is_finite(),"Jump with item")
    simulate(45)
    expect(hero.rise==0. and hero.actor.carrying,"Landing with item")
    a.aim_enable(false)
    hero.virtual_dash=true
    simulate(33)
    expect(hero.speed>6. and a.props[0].get_parent()==a.pack,"Sprint and back slot")
    hero.virtual=Vector2.ZERO
    hero.virtual_dash=false
    a.mouse_fire=true
    a.press_fire()
    var total=a.throws
    simulate(54)
    expect(a.throws==total+1,"One press for Gale")
    button(KEY_I)
    expect(not a.firing() and not hero.focus and bag.opened,"Inventory releases input")
    button(KEY_ESCAPE)
    button(KEY_V)
    expect(not a.firing() and not hero.focus and not g.visible,"Stop on gallery")
    button(KEY_V)
    button(KEY_BACKSPACE)
    expect(a.active<0 and a.broken==0 and a.hits==0 and a.throws==0,"Reset arena")
    print("PULSE_CHECK district | aim | input | hold | door | wall | refill | swap | bag | reserve | strafe | jump | sprint")

func check_windows():
    var g=world.matchplay
    var glass=g.windows
    var pad=g.hud.duel
    button(KEY_BACKSPACE)
    var lot=hero.interiors.homes[0]
    var pane=lot.panes[0]
    var center=pane.view.global_position
    hero.at=lot.transform*(pane.center+pane.normal*.94)
    hero.orbit=hero.goal_yaw(lot.transform.basis_xform(-pane.normal))
    hero.heading=hero.orbit
    hero.pose(0.,0.)
    hero.follow(0.,true)
    simulate(3)
    expect(pane.vault and not pane.broken and pane.view.visible and hero.occluded(center),"Missing picture window")
    expect(glass.prompt()=="Разбить стекло","No window interaction")
    if world.gestures:tap_button(pad.fist_center())
    else:button(KEY_G)
    expect(g.melee.active and not pane.broken,"Window changed before contact")
    simulate(16)
    expect(g.contact_time>0. and glass.fragments.size()==1,"No glass impact")
    expect(pane.broken and not pane.view.visible and not hero.occluded(center),"Broken window still blocks sight")
    for other in hero.interiors.homes:
        for unit in other.panes:
            if unit!=pane:expect(not unit.broken and unit.view.visible,"Window damage leaked between panes")
    simulate(23)
    pad._process(0.)
    expect(not g.melee.active and pad.window_text=="Прыгнуть в окно","No vault prompt after strike")
    if world.gestures:tap_button(pad.window_rect().get_center())
    else:button(KEY_SPACE)
    expect(glass.vaulting,"Vault input ignored")
    simulate(26)
    expect(glass.vaulting and hero.rise>.6,"Missing vault lift")
    simulate(40)
    var inside=lot.inverse*hero.at
    expect(not glass.vaulting and hero.rise==0. and inside.x< -6. and absf(inside.y-pane.center.y)<.32,"Vault did not land inside")
    expect(absf(hero.actor.position.y-lot.base-1.54)<.04 and hero.clamp_obstacles(hero.at).is_equal_approx(hero.at),"Unsafe vault landing")
    # Jump straight back through the same opening using the normal jump control.
    hero.orbit=hero.goal_yaw(lot.transform.basis_xform(pane.normal))
    hero.heading=hero.orbit
    if world.gestures:tap_button(world.gestures.jump_center())
    else:button(KEY_SPACE)
    expect(glass.vaulting,"Return vault input ignored")
    simulate(60)
    expect(not glass.vaulting and (lot.inverse*hero.at).x> -4.95,"Return vault failed")
    button(KEY_BACKSPACE)
    expect(not pane.broken and pane.view.visible and hero.occluded(center),"Reset left broken glass")
    expect(glass.fragments.is_empty() and not glass.vaulting and not g.melee.active and g.contact_time==0.,"Window state survived restart")
    print("WINDOW_CHECK ", "touch" if world.gestures else "keyboard", " | strike | pane isolation | sight | vault in and out | reset")

func check_action_timing():
    var g=world.matchplay
    var a=g.arena
    var m=g.melee
    var counts=[]
    for fps in [30,60]:
        button(KEY_BACKSPACE)
        hero.at=Vector2(1.38,-17.8)
        hero.heading=0.
        hero.orbit=0.
        hero.pose(0.,0.)
        a.equip(0)
        simulate(30)
        expect(a.cells[0]==30 and a.reserve[0]==60 and a.CAP[1]==8,"Incorrect slot sizes")
        var dt=1./fps
        a.mouse_fire=true
        for i in range(roundi(1.2*fps)):
            hero.step(dt)
            g.step(dt)
        counts.append(a.throws)
        expect(a.throws==20 and a.cells[0]==10,"Automatic input timing drift")
        for i in range(roundi(.64*fps)):
            hero.step(dt)
            g.step(dt)
        a.mouse_fire=false
        expect(a.throws==30 and a.fill>0. and a.cells[0]==0,"Empty first slot did not refill")
        simulate(80)
        expect(a.throws==30 and a.cells[0]==30 and a.reserve[0]==30,"Automatic reload count")
        for gear in [false,true]:
            button(KEY_BACKSPACE)
            if gear:a.equip(0)
            simulate(30)
            var seen=[]
            var previous=-1
            var motion=0.
            var wrist=hero.actor.bones.LeftHand
            var pos=a.carry.point(hero.actor.rig,wrist)
            for i in range(2*fps):
                if i in [0,roundi(.26*fps),roundi(.72*fps)]:m.swing()
                hero.step(dt)
                g.step(dt)
                if m.hit and m.index!=previous and m.active:
                    previous=m.index
                    seen.append(previous)
                motion=maxf(motion,pos.distance_to(a.carry.point(hero.actor.rig,wrist)))
            expect(seen==[0,1,2] and motion>.3,"Missed a buffered melee animation")
            expect(not m.active and not m.stowed and not m.queued,"Stuck melee state")
            if gear:
                var snap=a.holder.global_transform*a.carry.socket(hero.actor,0,0).origin
                expect(snap.distance_to(a.carry.point(hero.actor.rig,wrist))<.002,"Grip lost after combo")
                expect(a.cells[0]==a.CAP[0],"Combo consumed ranged inventory")
        a.equip(1)
        simulate(48)
        a.swap()
        simulate(9)
        m.swing()
        a.swap()
        expect(a.active==0 and a.pending_slot==1,"Slot changed mid-reach")
        for i in range(fps):
            hero.step(dt)
            g.step(dt)
            if m.docked:
                for slot in 2:
                    var mount=a.carry.rack_pose(hero.actor,slot)
                    expect(a.props[slot].global_transform.is_equal_approx(mount),"Loose item during combo")
        expect(a.active==1 and a.draw_time<=0. and not m.active and a.pending_slot<0,"Wrong item returned after interrupted swap")
    print("TIMING_CHECK 30 and 60 fps | 1.2 s ",counts," | three linked takes | two loadouts")
    button(KEY_BACKSPACE)

func check_equipment():
    var a=world.matchplay.arena
    var c=a.carry
    var actor=hero.actor
    var sk=actor.rig
    var peak_error=0.
    var distance=0.
    var angle=0.
    var bend=0.
    var fin_travel=[0.,0.]
    var angles=[actor.bones.LeftForeArm,actor.bones.RightForeArm,actor.bones.LeftHand,actor.bones.RightHand]
    for fps in [60,30]:
        button(KEY_BACKSPACE)
        hero.at=Vector2(-3.,-27.)
        hero.orbit=0.
        hero.heading=0.
        hero.pose(0.,0.)
        a.equip(0)
        simulate(24)
        a.equip(1)
        simulate(48)
        var old=[]
        var joints=[]
        var dt=1./fps
        for n in 8*fps:
            var i=n*60/fps
            if i in [8,120,212,350]:
                a.cells[a.active]=1
                a.refill()
            if i in [100,232,248,316]:a.swap()
            if i==96:a.aim_enable(true)
            if i==164:a.aim_enable(false)
            if i==198:hero.virtual=Vector2.UP
            if i==302:hero.virtual=Vector2.ZERO
            hero.step(dt)
            world.matchplay.step(dt)
            var now=[]
            var pose=[]
            for j in 2:
                var prop=actor.global_transform.affine_inverse()*a.props[j].global_transform
                now.append(prop)
                if old.size():
                    distance=maxf(distance,prop.origin.distance_to(old[j].origin)*fps/60.)
                    var gap=prop.basis.get_rotation_quaternion().angle_to(old[j].basis.get_rotation_quaternion())
                    angle=maxf(angle,rad_to_deg(gap)*fps/60.)
                if c.energy[j]:fin_travel[j]=maxf(fin_travel[j],c.energy[j].position.length())
            for k in angles.size():
                var q=sk.get_bone_global_pose(angles[k]).basis.orthonormalized().get_rotation_quaternion()
                pose.append(q)
                if joints.size():bend=maxf(bend,rad_to_deg(q.angle_to(joints[k]))*fps/60.)
            if a.fill<=0. and a.draw_time<=0.:
                for side in [0,2]:
                    var goal=a.holder.global_transform*c.socket(actor,a.active,side).origin
                    var id=actor.bones.LeftHand if side==0 else actor.bones.RightHand
                    peak_error=maxf(peak_error,goal.distance_to(c.point(sk,id)))
            old=now
            joints=pose
        expect(a.draw_time<=0. and a.fill<=0. and c.energy.all(func(e):return e and e.transform.is_equal_approx(Transform3D.IDENTITY)),"Unfinished equipment motion")
        a.swap()
        a.press_fire()
        var count=a.throws
        simulate(25)
        expect(a.throws==count,"Buffered action played too soon")
        simulate(20)
        expect(a.throws==count+1,"Dropped buffered action")
        a.cells[1-a.active]=0
        a.swap()
        for i in 83:a.inventory_step(1./60.)
        expect(a.fill<=0. and a.draw_time<=0. and a.cells[a.active]>0,"Inventory transition stalled")
    print("EQUIPMENT_CHECK 30 and 60 fps | socket mm ",snappedf(peak_error*1000.,.01)," | peak cm ",snappedf(distance*100.,.1)," | prop deg ",snappedf(angle,.1)," | arm deg ",snappedf(bend,.1)," | motion ",fin_travel)
    expect(peak_error<.002,"Hands drifted away from the contact pose")
    expect(fin_travel.min()>.10,"Missing animated detail")
    expect(distance<.13 and angle<30. and bend<48.,"Equipment animation discontinuity")
    button(KEY_BACKSPACE)

func check_footwork():
    var arena=world.matchplay.arena
    button(KEY_BACKSPACE)
    hero.at=Vector2(-3.,-30.)
    hero.orbit=0.
    hero.heading=0.
    hero.pose(0.,0.)
    arena.equip(0)
    simulate(42)
    var sk=hero.actor.rig
    var bones=hero.actor.bones
    var points=[bones.LeftFoot,bones.RightFoot,bones.LeftLeg,bones.RightLeg]
    var rest=points.map(func(i):return arena.carry.point(sk,i))
    var peak=0.
    var start=arena.throws
    for i in 106:
        if i==0:arena.press_fire()
        if i==56:arena.aim_enable(true)
        if i==85:arena.aim_enable(false)
        simulate(1)
        for k in points.size():
            peak=maxf(peak,rest[k].distance_to(arena.carry.point(sk,points[k])))
    expect(arena.throws>start and peak<.026,"Idle leg movement on action")
    hero.virtual=Vector2.RIGHT
    simulate(70)
    arena.press_fire()
    var width=0.
    for i in 36:
        simulate(1)
        var span=hero.actor.global_basis.inverse()*(arena.carry.point(sk,bones.RightFoot)-arena.carry.point(sk,bones.LeftFoot))
        width=maxf(width,span.x)
        expect(span.x>.093 and span.x<.68,"Transition step width")
    expect(width>.35,"Missing side step")
    print("FOOTWORK_CHECK idle max cm ",snappedf(peak*100.,.1)," strafe max cm ",snappedf(width*100.,.1))
    hero.virtual=Vector2.ZERO
    button(KEY_BACKSPACE)
    # The body can rotate without translating the capsule. Verify support
    # exchange and the final foot angle at both mobile frame budgets.
    for hz in [30,60]:
        for yaw in [.055,PI*.5,-PI*.5,PI-.01,-PI+.01]:
            button(KEY_BACKSPACE)
            hero.heading=0.
            hero.orbit=0.
            arena.equip(0)
            simulate(18)
            arena.aim_enable(true)
            var origin=hero.at
            hero.orbit=yaw
            var plant_count=0
            var cleared=Vector2.ZERO
            var min_width=1.
            for f in hz:
                hero.step(1./hz)
                world.matchplay.step(1./hz)
                if hero.actor.foot_turn.planted:plant_count+=1
                for foot in 2:
                    var heel=hero.actor.soles[foot*2]
                    var at=sk.global_transform*sk.get_bone_global_pose(heel[0])*heel[1]
                    cleared[foot]=maxf(cleared[foot],at.y-hero.ground(Vector2(at.x,at.z)))
                var spread=hero.actor.global_basis.inverse()*(arena.carry.point(sk,bones.RightFoot)-arena.carry.point(sk,bones.LeftFoot))
                min_width=minf(min_width,spread.x)
            expect(hero.at.distance_to(origin)<.001 and min_width>.21,"Pivot moved the actor or crossed legs")
            if absf(yaw)<.1:
                expect(plant_count==0 and cleared.length()<.046,"Small camera drift triggered steps")
            else:
                expect(minf(cleared.x,cleared.y)>.05 and plant_count>=2 and plant_count<=4,"Pivot failed to exchange support")
                expect(hero.actor.foot_turn.offset.length()<.08,"Feet left behind after turning")
    print("PIVOT_CHECK 30 and 60 fps | micro movement | quarter turn | half turn")
    button(KEY_BACKSPACE)

func check_bots():
    var g=world.matchplay
    var b=g.bots
    button(KEY_BACKSPACE)
    var rng_seed=b.rng.seed
    var rng_state=b.rng.state
    b.rng.seed=1211
    hero.at=Vector2(0.,-27.)
    hero.pose(0.,0.)
    hero.follow(0.,true)
    if world.gestures:tap_button(g.hud.start_rect().get_center())
    else:button(KEY_F)
    expect(g.playing() and b.enabled and b.alive==5 and b.units.size()==5,"Rival round did not spawn five opponents")
    for bot in b.units:
        expect(bot.visible and bot.alive and bot.active<0 and bot.pickups==0,"Rival carried inventory into a new round")
    # With both suit buffers, the material and skin must survive a swap.
    if b.trim_poses:
        var subject=b.units[0]
        var suit=subject.costume
        expect(suit!=null,"Missing rival suit mesh")
        if suit:
            var skin=suit.skin
            var shader=suit.material_override
            subject.update_costume(hero.cam,-1000.)
            expect(suit.mesh==subject.DISTANT,"Missing distant suit")
            subject.update_costume(hero.cam,1000.)
            expect(suit.mesh==subject.full_suit and skin==suit.skin and shader==suit.material_override,"Broken close-up suit")
    # Let the real navigation, pickup animation and perception updates run on a fixed clock.
    var entered={}
    var climbed={}
    var descended={}
    var armed={}
    var hit=false
    for frame in 720:
        if g.done():break
        var health=g.health
        hero.step(1./30.)
        g.step(1./30.)
        for bot in b.units:
            if bot.level_id==1 and bot.pickups>0:climbed[bot]=true
            if bot.level_id==0 and climbed.has(bot):descended[bot]=true
            if bot.entered>0 and not entered.has(bot):
                for lot in hero.interiors.homes:
                    var local=lot.inverse*bot.at
                    if local.x< -5.49 and local.y> -.69 and lot.contains(local,0.):
                        entered[bot]=true
                        break
            if bot.pickups>0 and bot.active>=0 and bot.unlocked[bot.active]:armed[bot]=true
        if b.hit_time>0. and g.health<health and not g.outside:hit=true
        if hit and entered.size()>0 and armed.size()==5 and descended.size()>0:break
    print("BOT_PLAY ",snappedf(g.elapsed,.01)," s | home ",entered.size()," | equipped ",armed.size()," | cases ",b.opened," | loot ",b.looted," | returns ",b.returns," | HP ",g.health)
    expect(entered.size()>0,"No rival entered a home")
    expect(not descended.is_empty(),"No rival looted upstairs and descended")
    expect(b.opened>=5 and b.looted>=5 and armed.size()==5,"Rivals failed to collect their equipment")
    expect(hit and b.returns>0 and b.shots>=b.returns,"Missing rival damage to player")
    expect(g.playing() and g.health>0.,"Rival match ended before the elimination check")
    # Isolate match accounting from the randomly timed encounters above.
    var remaining=b.alive
    var credited=b.kills
    var drops=g.bonuses.size()
    for bot in b.units:
        if not bot.alive:continue
        if bot.active>=0:drops+=1
        bot.damage(bot.hp+bot.shield,hero)
        bot.damage(1.,hero)
        remaining-=1
        credited+=1
        expect(not bot.alive and b.alive==remaining and b.kills==credited,"Duplicate or missing rival elimination")
        expect(g.bonuses.size()==drops,"Incorrect drop count on elimination")
        expect(g.done()==(remaining==0),"Round ended at the wrong remaining count")
    expect(g.state==g.State.WON and b.alive==0 and b.kills>0,"Last rival did not end round")
    if world.gestures:tap_button(g.hud.again_rect().get_center())
    else:button(KEY_BACKSPACE)
    expect(g.state==g.State.ROAM and g.health==100. and g.bonuses.is_empty(),"Replay did not clear rival match")
    expect(not b.enabled and b.alive==0 and b.kills==0 and b.shots==0 and b.looted==0 and b.opened==0 and b.returns==0,"Rival counters survived restart")
    for bot in b.units:expect(not bot.visible and not bot.alive,"Rival remained after restart")
    for cache in g.cases:expect(cache.age<0.,"Rival cache remained open")
    # The second round reuses the same opponents. Verify fresh inventories and
    # the loss path independently of which side won the previous round.
    if world.gestures:tap_button(g.hud.start_rect().get_center())
    else:button(KEY_F)
    expect(b.alive==5 and b.units.size()==5 and g.playing(),"Missing opponents on replay")
    for bot in b.units:
        expect(bot.alive and bot.active<0 and bot.pickups==0 and bot.shield==0. and bot.hp==100.,"Rival inventory survived replay")
    if not b.units.is_empty():
        b.player_hurt(b.units[0],g.health)
        expect(g.state==g.State.LOST and g.health==0. and b.out_cause.contains(b.units[0].title),"Missing rival loss result")
        button(KEY_BACKSPACE)
        expect(g.state==g.State.ROAM and b.out_cause.is_empty() and b.hit_time==0.,"Loss marker survived restart")
    # A player can open every lid in warm-up and leave loot on the floor.
    for i in g.cases.size():
        hero.level_id=hero.interiors.case_levels[i]
        if hero.level_id==1:hero.at=hero.interiors.lot_for(hero.cases[i]).transform*Vector2(-7.52,1.66)
        elif hero.level_id==2:hero.at=hero.cases[i]+Vector2.DOWN*1.35
        g.open_at(i,hero)
    hero.home()
    simulate(112)
    b.rng.seed=1211
    if world.gestures:tap_button(g.hud.start_rect().get_center())
    else:button(KEY_F)
    for k in 540:
        hero.step(1./30.)
        g.step(1./30.)
        if g.done():break
        if b.units.all(func(bot):return bot.active>=0):break
    expect(b.opened==0 and b.looted>=5 and b.units.all(func(bot):return bot.active>=0),"Rivals ignored the remaining floor loot")
    print("FLOOR_LOOT_CHECK ",b.looted," pickups from ",g.cases.size()," open cases")
    button(KEY_BACKSPACE)
    b.rng.seed=rng_seed
    b.rng.state=rng_state
    print("BOT_CHECK ", "touch" if world.gestures else "keyboard", " | five spawns | home | pickups | return damage | elimination | win | replay | loss | reset")

func check_video_menu():
    var panel=world.quality_menu
    if not panel:return
    expect(world.high_quality,"High graphics must be the new default")
    world.set_quality(false,false)
    var base_scale=world.get_viewport().scaling_3d_scale
    var base_lod=world.get_viewport().mesh_lod_threshold
    tap_button(panel.button_rect().get_center())
    expect(panel.opened,"Cannot pause from HUD")
    tap_button(panel.origin()+panel.HIGH.get_center()*panel.panel_scale())
    expect(world.high_quality and world.sun.shadow_enabled,"High quality lighting missing")
    expect(world.get_viewport().mesh_lod_threshold<base_lod and world.get_viewport().scaling_3d_scale>=base_scale,"Quality selection did not restore detail")
    tap_button(panel.origin()+panel.BALANCED.get_center()*panel.panel_scale())
    if world.mobile:
        var editor=world.touch_layout
        var enter=panel.origin()+panel.LAYOUT.get_center()*panel.panel_scale()
        tap_button(enter)
        expect(editor.editing and panel.opened,"Cannot edit the controls from pause")
        var home=world.gestures.jump_center()
        var blocked=world.gestures.shoulder_center()
        contact(8,home)
        swipe(8,blocked,blocked-home)
        contact(8,blocked,false)
        expect(world.gestures.jump_center()==home,"Allowed two controls to overlap")
        var dest=home+Vector2(-33,34)
        contact(8,home)
        swipe(8,dest,dest-home)
        contact(8,dest,false)
        tap_button(editor.actions().plus.get_center())
        tap_button(editor.actions().save.get_center())
        expect(not editor.editing and world.gestures.jump_center().distance_to(dest)<1. and editor.factor("jump")>1.,"Custom control bounds not applied")
        tap_button(enter)
        tap_button(editor.actions().reset.get_center())
        tap_button(editor.actions().cancel.get_center())
        expect(world.gestures.jump_center().distance_to(dest)<1.,"Cancel lost the custom layout")
        tap_button(enter)
        tap_button(editor.actions().reset.get_center())
        tap_button(editor.actions().save.get_center())
        expect(world.gestures.jump_center()==home and editor.factor("jump")==1.,"Reset did not restore original controls")
        print("LAYOUT_CHECK drag | resize | save | cancel | reset")
    tap_button(panel.origin()+panel.RESUME.get_center()*panel.panel_scale())
    expect(not panel.opened and not world.high_quality and is_equal_approx(base_lod,world.get_viewport().mesh_lod_threshold),"Cannot restore balanced quality")
    print("QUALITY_CHECK pause | high | balance | resume")

func check_relay():
    # Probe both strokes in model space. An inverted cap exposes the back
    # of the inlay at exactly the same depth as the painted outer shell.
    var relay=hero.actor.rig.find_children("*","BoneAttachment3D",true,false)[0].get_child(0)
    var base=relay.get_node("base")
    var faces=base.mesh.get_faces()
    # Work in mm so the smallest triangles clear the intersection epsilon.
    for i in faces.size():faces[i]*=1000.
    for mark in [Vector2(-39,38),Vector2(-22,38)]:
        var p=Vector3(-mark.x,1350.+mark.y,-260.-.076*mark.y)
        var distance=INF
        for i in range(0,faces.size(),3):
            var a=faces[i]
            var b=faces[i+1]
            var c=faces[i+2]
            if (b-a).cross(c-a).z<=0.:continue
            var hit=Geometry3D.segment_intersects_triangle(p,p+Vector3.BACK*25.,a,b,c)
            if hit!=null:distance=minf(distance,hit.z-p.z)
        expect(distance<10.,"Backpack emblem overlaps the shell or faces inward")
    print("RELAY_CHECK outward emblem | both strokes above shell")

func test(street,runner,save):
    world=street
    hero=runner
    photos=save
    for f in 18:await get_tree().process_frame
    # Dynamic texture paths may load in the editor yet be filtered on export.
    var maps=0
    for key in world.materials:
        var material=world.materials[key]
        if not material is ShaderMaterial:continue
        for param in material.shader.get_shader_uniform_list():
            if param.type!=TYPE_OBJECT or param.hint_string!="Texture2D":continue
            var tex=material.get_shader_parameter(param.name)
            expect(tex is Texture2D and tex.get_width()>0,"Missing texture on %s.%s"%[key,param.name])
            maps+=1
    expect(maps>=34,"Missing district material bindings")
    print("MATERIAL_CHECK ",maps," texture bindings")
    expect(hero.actor.bones.size()==54 and hero.actor.grip.size()==30,"Missing hand joints")
    expect(hero.follow_on,"Third person not active at launch")
    check_relay()
    check_video_menu()
    var actor=hero.actor
    expect(actor.profile==1 and is_same(actor.jog,actor.profiles[1][0]) and is_same(actor.dash,actor.profiles[1][1]) and is_same(actor.jump_clip,actor.jump_rows["Vertical"]),"Expected Drive at launch")
    print("START_PROFILE ",actor.profile+1)
    var sk=hero.actor.rig
    var pelvis=sk.to_global(sk.get_bone_global_pose(sk.find_bone("Hips")).origin)
    var head=sk.to_global(sk.get_bone_global_pose(sk.find_bone("Head")).origin)
    var left=sk.to_global(sk.get_bone_global_pose(sk.find_bone("LeftArm")).origin)
    var right=sk.to_global(sk.get_bone_global_pose(sk.find_bone("RightArm")).origin)
    expect(absf(head.z-pelvis.z)<.06 and head.y-pelvis.y>.54,"Upright rest pose")
    expect(absf(left.y-right.y)<.018 and left.distance_to(right)>.42,"Shoulder alignment")
    print("BONES ",hero.actor.bones.keys())
    check_run(4.12)
    check_run(6.6)
    check_lean()
    check_profiles()
    check_drive()
    await snap("start")
    hero.zoom=1.65
    tick(80)
    await snap("back")
    hero.orbit=PI-.34
    tick(45)
    await snap("front")
    hero.home()
    hero.virtual=Vector2.UP
    tick(72)
    await snap("jog")
    expect(hero.at.y< -6. and hero.speed>3.9,"Jog did not reach speed")
    hero.virtual_dash=true
    tick(32)
    await snap("sprint")
    expect(hero.speed>6.38,"Dash")
    hero.jump()
    tick(18)
    await snap("air")
    expect(hero.rise>.65,"Jump")
    tick(33)
    expect(hero.rise<.001,"Landing")
    hero.orbit=-1.24
    hero.virtual=Vector2.UP.rotated(hero.orbit)
    tick(19)
    await snap("side")
    hero.orbit=PI
    hero.virtual=Vector2.DOWN
    tick(6)
    await snap("reverse")
    check_roads()
    var touch=InputEventScreenTouch.new()
    touch.position=Vector2(199,478)
    touch.pressed=true
    touch.index=3
    hero.action(touch)
    var drag=InputEventScreenDrag.new()
    drag.position=Vector2(199,360)
    drag.index=3
    hero.action(drag)
    tick(60)
    expect(hero.speed>6.35 and hero.at.y< -7.,"Virtual stick sprint")
    touch.pressed=false
    hero.action(touch)
    tick(24)
    expect(hero.speed<.001,"Stick return")
    world.switch_mode()
    expect(not hero.visible,"Gallery switch")
    world.switch_mode()
    expect(hero.visible,"Return to hero")
    if world.gestures:
        var jump_press=InputEventScreenTouch.new()
        jump_press.position=world.gestures.jump_center()
        jump_press.pressed=true
        jump_press.index=2
        world.gestures.handle(jump_press)
        tick(8)
        expect(hero.rise>.32,"Touch jump")
        jump_press.pressed=false
        world.gestures.handle(jump_press)
        tick(40)
        expect(hero.rise<.001,"Touch landing")
    hero.jump()
    tick(9)
    hero.home()
    expect(hero.actor.aerial==0. and hero.rise==0.,"Reset during a jump")
    await get_tree().process_frame
    check_circle()
    if world.gestures:check_touch_slots()
    check_reticle()
    check_arena()
    check_windows()
    button(KEY_BACKSPACE)
    var hud=world.matchplay.hud
    var style=hero.actor
    if style.wardrobe_available:
        if style.alternate:
            if world.gestures:tap_button(hud.hero_rect().get_center())
            else:button(KEY_J)
            expect(not style.alternate,"Cannot select scout")
        if world.gestures:tap_button(hud.hero_rect().get_center())
        else:button(KEY_J)
        expect(style.alternate and style.coastal.size()>=5,"Missing coastal look")
        for piece in style.coastal:
            expect(piece.visible and piece.skin and piece.skin.get_bind_count()==54,"Missing avatar skin")
        for piece in style.original:expect(not piece.visible,"Original suit still drawn")
        world.matchplay.arena.equip(0)
        simulate(36)
        button(KEY_BACKSPACE)
        expect(style.alternate,"Respawn changed wardrobe")
        if world.gestures:tap_button(hud.hero_rect().get_center())
        else:button(KEY_J)
        expect(not style.alternate and not style.original.is_empty(),"Cannot restore scout")
        print("WARDROBE_CHECK ",style.coastal.size())
    check_footwork()
    check_equipment()
    check_action_timing()
    check_bots()
    # Headless frames can finish before the audio thread has consumed stop().
    for i in 3:await get_tree().process_frame
    await get_tree().create_timer(.18).timeout
    print("RUNNER_SMOKE ", "PASS" if good else "FAIL", " using ", RenderingServer.get_current_rendering_method())
    get_tree().quit(0 if good else 1)

# Record at fixed simulation time. This exercises the same stride, steering and camera as input.
func film(street,runner):
    world=street
    hero=runner
    var folder=ProjectSettings.globalize_path("res://../proof/runner/frames")
    DirAccess.make_dir_recursive_absolute(folder)
    for i in 35:await RenderingServer.frame_post_draw
    for frame in 540:
        var t=frame/60.
        var yaw=-1.24*smoothstep(1.72,3.37,t)+1.27*smoothstep(4.14,5.87,t)+2.72*smoothstep(6.55,8.81,t)
        hero.orbit=yaw
        hero.elevation=-.197+.071*smoothstep(1.42,3.14,t)-.063*smoothstep(4.,5.9,t)+.114*smoothstep(6.72,8.73,t)
        hero.zoom=2.65+.20*smoothstep(1.65,3.9,t)+.01*smoothstep(4.1,5.7,t)-1.22*smoothstep(6.8,8.78,t)
        var path=Vector2(.146*sin(t*1.6),-1.).normalized()
        hero.virtual=path.rotated(yaw)*smoothstep(.59,.96,t)*(1.-smoothstep(6.53,7.24,t))
        hero.virtual_dash=t>1.82 and t<4.02
        if frame==316:hero.jump()
        hero.step(1./60.)
        await RenderingServer.frame_post_draw
        var shot=get_viewport().get_texture().get_image()
        if shot.save_jpg(folder+"/frame_%04d.jpg"%frame,.96)!=OK:
            get_tree().quit(2)
            return
    print("RUNNER_MOVIE_OK ",hero.at)
    get_tree().quit()
