extends Node3D
## Sample both authored clips at the same footfall. A full cycle advances by distance.
const Suit=preload("res://suit_mesh.gd")
var suit_mesh=Suit.new()
var template_actor
var rig:Skeleton3D
var bones={}
var body:Node3D
var phase=0.
var weight=0.
var pace=0.
var pitch=0.
var compression=0.
var lean=0.
var push=0.
var age=0.
var roll=0.
var aerial=0.
const Turns=preload("res://turn_curves.gd")
const DEFAULT_PROFILE=1  # Drive (key 2)
var profile=DEFAULT_PROFILE
var profiles=[]
var jump_rows={}
var jump_clip=[]
var leap_speed=0.
var reversed_lead=false
var last_stand_right=true
var neck_response=0.
var loot_time=2.
var aim_goal=0.
const Footwork=preload("res://art/footwork.res")
var facing_lock=false
var foot_turn=preload("res://shoe_turn.gd").new()
var track=0.
var travel_axis=Vector2.UP
var aim=0.
var pulse=0.
var carrying=false
var loot_turn=0.
var loot_pose={}
var loot_left=false
var launch_left=0.
var launch_span=0.
var landing=1.
var turn_kind=0
var turn_sense=0.
var turn_size=0.
var turn_t=1.
var turn_span=.34
var power=Vector3.ZERO
var previous=[]
var transition=1.
var swivel=0.

func cache_profiles():
    var library=preload("res://art/packs.res")
    for pair in [["Drive","DriveFast"],["Light","LightFast"]]:
        profiles.append([sample(library.get_animation(pair[0])),sample(library.get_animation(pair[1]))])
    for label in ["Vault","VaultR","Standing","Leap","LeapR","Hop","HopR","Short","Vertical","VerticalR","Cut","CutR","Pivot","PivotR"]:
        jump_rows[label]=sample(library.get_animation(label),false)

func select_profile(index:int):
    if index==profile or index<0 or index>=profiles.size():return
    plants.fill(null)
    previous.clear()
    for i in binds.size():previous.append(rig.get_bone_pose(i))
    transition=0.
    apply_profile(index)

func apply_profile(index:int):
    profile=index
    jog=profiles[profile][0]
    dash=profiles[profile][1]
    choose_jump()

func clear_motion():
    plants.fill(null)
    push=0.
    cut_blend=0.
    toe_pin=null
    on_exit=0.
    contact_remainder=-1.
    landing=1.
    last_stand_right=true
    reversed_lead=false
    leap_speed=0.
    neck_response=0.
    loot_time=2.
    aim_goal=0.
    aim=0.
    facing_lock=false
    foot_turn.reset()
    track=0.
    travel_axis=Vector2.UP
    pulse=0.
    choose_jump()
    launch_left=0.
    transition=1.
    aerial=0.
    turn_t=1.
    power=Vector3.ZERO
    swivel=0.

func choose_jump():
    var label=["Vault","Leap","Hop"][profile]
    if leap_speed<1.6:label=["Standing","VerticalR" if reversed_lead else "Vertical","Short"][profile]
    elif reversed_lead:label+="R"
    jump_clip=jump_rows[label]

func windup(speed:float):
    leap_speed=speed
    launch_span=.036 if speed>1.6 else (.057 if profile==1 else .05)
    launch_left=launch_span
    landing=1.
    # Preserve the leading leg when the jump interrupts a stride.
    # Estimate the rising knee just after the support foot crosses mid-stance.
    var left=rig.get_bone_global_pose(bones.LeftLeg).origin
    var right=rig.get_bone_global_pose(bones.RightLeg).origin
    reversed_lead=left.z<right.z
    if profile==1 and speed<1.6:
        # Keep the lead from the last stride when still slowing down. For a
        # repeated jump out of rest, push from the leg that caught the landing.
        if speed<.25:reversed_lead=not last_stand_right
        last_stand_right=reversed_lead
    if profile==1 and speed>2.2:
        var after_push=fposmod(phase+.07,1.)
        reversed_lead=after_push<.5
    choose_jump()

var contact_remainder=-1.
var cut_rows=[]
var cut_blend=0.
var rotation_cache=[]
var toe_pin=null
var aligned_turn=false
var held_step=0.
var on_exit=0.

func free_side():
    # Turn away from the swing leg so it can reach across to brake.
    var left=rig.get_bone_global_pose(bones.LeftFoot).origin
    var right=rig.get_bone_global_pose(bones.RightFoot).origin
    return -1. if left.y>right.y else 1.

func release_turn():
    turn_t=1.
    turn_size=0.

func touch_down(remainder=0.):
    landing=0.
    contact_remainder=remainder
    launch_left=0.
    if profile==1 and leap_speed>=1.6:
        phase=.419 if reversed_lead else .919

func redirect(angle:float,speed:float):
    if speed<1.9 or aerial>.1:return
    var magnitude=absf(angle)
    if turn_t<.68 and (profile!=1 or magnitude<2.32):return
    aligned_turn=false
    toe_pin=null
    turn_kind=0 if magnitude<.01 else (180 if magnitude>2.32 else 90)
    turn_sense=signf(angle)
    turn_t=0.
    turn_span=(.345 if turn_kind==0 else (.39 if turn_kind==180 else .286))*[1.,.96,.89][profile]
    turn_size=smoothstep(.8,5.15,speed)
    if turn_kind==90:turn_size*=smoothstep(.42,1.56,magnitude)
    if profile==1:
        if turn_kind==180:
            turn_span=clampf(speed/28.+.175,.32,.43)
            turn_size=lerpf(.78,1.,smoothstep(2.,6.,speed))
            cut_rows=jump_rows["Pivot" if angle<0. else "PivotR"]
        elif turn_kind==90:
            turn_span=clampf(.20+.014*speed,.235,.312)
            cut_rows=jump_rows["Cut" if angle>0. else "CutR"]
        else:
            on_exit=.522
            held_step=smoothstep(1.7,3.98,pace)

var neutral=[]
var binds=[]
var gait=[]
var dash=[]
var jog=[]
var soles=[]
var grip={}
var hand_rot={}
var finger_curl={}
var finger_spread={}
var finger_index={}
var local_rig:Transform3D
const N=64

func sample(clip:Animation,loop=true):
    # Interpolate the imported local tracks, preserving constant channels removed on import.
    var keys=[]
    var loc={}
    var rot={}
    for t in clip.get_track_count():
        var path=clip.track_get_path(t)
        if path.get_subname_count()==0:continue
        var name_key=path.get_subname(0)
        if not bones.has(name_key):continue
        var b=bones[name_key]
        match clip.track_get_type(t):
            Animation.TYPE_POSITION_3D:loc[b]=t
            Animation.TYPE_ROTATION_3D:rot[b]=t
    for j in N:
        var time=clip.length*j/float(N if loop else N-1)
        var row=[]
        for i in binds.size():
            var p=clip.position_track_interpolate(loc[i],time) if loc.has(i) else binds[i].origin
            var q=clip.rotation_track_interpolate(rot[i],time) if rot.has(i) else binds[i].basis.get_rotation_quaternion()
            row.append(Transform3D(Basis(q.normalized()),p))
        keys.append(row)
    return keys

func _ready():
    var custom_body=body!=null
    if not custom_body:body=suit_mesh.instantiate(template_actor==null)
    add_child(body)
    rig=body.find_children("*","Skeleton3D",true,false)[0]
    var anim=body.find_children("*","AnimationPlayer",true,false)[0]
    anim.stop()
    local_rig=body.global_transform.affine_inverse()*rig.global_transform
    for i in rig.get_bone_count():
        bones[rig.get_bone_name(i)]=i
        binds.append(rig.get_bone_rest(i))
        rotation_cache.append(Quaternion.IDENTITY)
        var joint=rig.get_bone_name(i)
        if joint.contains("Grip"):
            var left=joint.begins_with("Left")
            var direction=-1. if left else 1.
            var phalanx=joint.right(1).to_int()
            var digit=joint.trim_prefix("Left" if left else "Right").split("Grip")[0]
            var normal={"Index":[.57,.82,.42],"Middle":[.63,.93,.49],"Ring":[.66,.97,.52],"Little":[.72,.99,.47],"Thumb":[.13,.19,.16]}
            grip[i]=direction*normal[digit][phalanx]
            finger_index[i]=Vector3i(["Index","Middle","Ring","Little","Thumb"].find(digit),phalanx,0 if left else 2)
            finger_curl[i]=grip[i]
            finger_spread[i]=0.
            hand_rot[i]=0.
    if template_actor:
        gait=template_actor.gait
        profiles=template_actor.profiles
        jump_rows=template_actor.jump_rows
    else:
        gait=sample(anim.get_animation("walk"))
        var clips=preload("res://art/stride.res")
        profiles.append([sample(clips.get_animation("Jog")),sample(clips.get_animation("Sprint"))])
        cache_profiles()
    apply_profile(DEFAULT_PROFILE)
    for i in binds.size():
        var b=rig.get_bone_name(i)
        var blend=.0
        if b.begins_with("Spine") or b=="neck":blend=.10
        var mid=gait[4][i].interpolate_with(gait[36][i],.5)
        neutral.append(binds[i].interpolate_with(mid,blend))
        neutral[i].origin=binds[i].origin
    for side in ["Left","Right"]:
        rest_arm(side,1. if side=="Left" else -1.)
        legs.append(Vector3i(bones[side+"UpLeg"],bones[side+"Leg"],bones[side+"Foot"]))
        for end in ["Foot","ToeBase"]:
            var index=bones[side+end]
            var base=local_rig*rig.get_bone_global_rest(index)
            # Ground markers under the heel and the ball of the foot in the bind pose.
            var point=Vector3(base.origin.x,.007,base.origin.z+(.043 if end=="ToeBase" else -.041))
            soles.append([index,base.affine_inverse()*point])
    if custom_body:return
    outfit()

func rest_arm(side:String,s:float):
    # The walking clip rolls the collarbones forwards. Set a separate relaxed stance
    # in model space so the upper arm angle is independent of the shoulder roll.
    var parent=rig.get_bone_global_rest(bones["Spine"]).basis.orthonormalized()
    var targets=[
        Vector3(s,-.094,-.046), Vector3(s*.228,-1.,-.081),
        Vector3(s*.034,-1.,.265),Vector3(-s*.069,-1.,.205)
    ]
    var k=0
    for part in ["Shoulder","Arm","ForeArm","Hand"]:
        var idx=bones[side+part]
        var rest=rig.get_bone_global_rest(idx).basis.orthonormalized()
        var direct=Basis(Quaternion(rest.y,targets[k].normalized()))*rest
        neutral[idx].basis=parent.inverse()*direct
        parent=direct
        k+=1

    # The receiver on the suit draws supplies in. Reach with the nearer hand
    # while keeping the shoulder and both feet in their original positions.
    parent=parent_for_reach(side)
    for part in ["Arm","ForeArm","Hand"]:
        var idx=bones[side+part]
        var rest=rig.get_bone_global_rest(idx).basis.orthonormalized()
        var target={"Arm":Vector3(s*.26,-.79,.58),"ForeArm":Vector3(-s*.08,-.24,.97),"Hand":Vector3(-s*.11,-.29,.94)}[part]
        var direct=Basis(Quaternion(rest.y,target.normalized()))*rest
        loot_pose[idx]=[parent.inverse()*direct,s>0.]
        parent=direct

func parent_for_reach(side):
    return rig.get_bone_global_rest(bones.Spine).basis.orthonormalized()*neutral[bones[side+"Shoulder"]].basis

func collect(yaw:float,stopping=false):
    if absf(yaw)>1.47 or launch_left>0. or (pace>2. and not stopping):return
    loot_turn=clampf(yaw,-.66,.66)
    loot_left=yaw>0.
    loot_time=0.

var wardrobe_available=ResourceLoader.exists("res://art/district.glb")
var alternate=false
var original=[]
var coastal=[]
func set_look(value):
    if alternate==value or template_actor or not wardrobe_available:return
    if coastal.is_empty():
        # Both sets of meshes use the same named skin. Only one skeleton evaluates
        # motion, so swapping a look never resets the current stride or fingers.
        original=body.find_children("*","MeshInstance3D",true,false)
        var model=load("res://art/district.glb").instantiate()
        for part in model.find_children("*","MeshInstance3D",true,false):
            if not part.skin:continue
            var skin=part.skin
            var remapped=Skin.new()
            for index in skin.get_bind_count():
                var name_key=skin.get_bind_name(index)
                var id=rig.find_bone(name_key)
                if id<0:
                    push_error("Wardrobe binding missing "+name_key)
                    model.free()
                    return
                remapped.add_bind(id,(local_rig*rig.get_bone_global_rest(id)).affine_inverse())
            part.owner=null
            part.get_parent().remove_child(part)
            part.skin=remapped
            part.skeleton=NodePath("..")
            part.transform=Transform3D.IDENTITY
            rig.add_child(part)
            part.extra_cull_margin=.75
            part.lod_bias=.86 if OS.has_feature("mobile") or "--mobile-test" in OS.get_cmdline_user_args() else 1.65
            if part.name=="Portrait":
                for surface in part.mesh.get_surface_count():
                    var mat=part.mesh.surface_get_material(surface)
                    if mat and mat.resource_name=="Coast":
                        var complexion=ShaderMaterial.new()
                        complexion.shader=preload("res://portrait.gdshader")
                        complexion.set_shader_parameter("skin_map",mat.albedo_texture)
                        complexion.set_shader_parameter("detail",mat.normal_texture)
                        part.set_surface_override_material(surface,complexion)
                    elif mat and mat.resource_name in ["Skin","Ear fold"]:
                        var neck_mat=mat.duplicate()
                        neck_mat.albedo_color=Color.WHITE
                        neck_mat.emission_enabled=true
                        neck_mat.emission=Color(.251,.171,.143) if mat.resource_name=="Skin" else Color(.18,.108,.087)
                        part.set_surface_override_material(surface,neck_mat)
            coastal.append(part)
        model.free()
    alternate=value
    for part in original:part.visible=not value
    for part in coastal:part.visible=value

func suit_shadow(part:MeshInstance3D):
    # Both sun cascades otherwise submit the full close-up suit. The caster
    # inherits its transform and visibility from that suit, including when
    # the wardrobe is switched. Only skin the vertices used by the depth
    # indices. Sharing the main mesh animated all 184k vertices twice.
    if not part.skin or part.get_node_or_null(part.skeleton)!=rig:return
    var caster=MeshInstance3D.new()
    caster.name="SuitShadow"
    caster.mesh=preload("res://art/suit_depth.res")
    caster.skin=part.skin
    caster.skeleton=NodePath("../"+String(part.skeleton))
    caster.extra_cull_margin=part.extra_cull_margin
    caster.lod_bias=.32
    caster.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY
    part.add_child(caster,false,Node.INTERNAL_MODE_BACK)
    part.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF

func outfit():
    for m in body.find_children("*","MeshInstance3D",true,false):
        var suit=ShaderMaterial.new()
        suit.shader=preload("res://agent.gdshader")
        suit.set_shader_parameter("diffuse_map",load("res://art/player_rig_basecolor.jpg"))
        suit.set_shader_parameter("normal_tex",load("res://art/player_rig_normal.jpg"))
        suit.set_shader_parameter("metal_rough",load("res://art/player_rig_metallic-rig_roughness.jpg"))
        m.material_override=suit
        m.extra_cull_margin=.65
        m.lod_bias=.86 if OS.has_feature("mobile") or "--mobile-test" in OS.get_cmdline_user_args() else 1.65
        if OS.has_feature("web") or OS.has_feature("mobile") or "--web-test" in OS.get_cmdline_user_args() or "--mobile-test" in OS.get_cmdline_user_args():
            suit_shadow(m)

    var socket=BoneAttachment3D.new()
    rig.add_child(socket)
    socket.bone_name="Spine"
    var relay=preload("res://art/relay.glb").instantiate()
    socket.add_child(relay)
    relay.transform=(local_rig*rig.get_bone_global_rest(bones["Spine"])).affine_inverse()
    for part in relay.find_children("*","MeshInstance3D",true,false):
        var mat=part.mesh.surface_get_material(0)
        if mat.resource_name.begins_with("signal"):
            mat.emission_enabled=true
            mat.emission=Color(.13,.96,.91)
            mat.emission_energy_multiplier=1.3

func read_key(rows:Array,x:float,i:int)->Transform3D:
    var k=floori(x)
    return rows[k%N][i].interpolate_with(rows[(k+1)%N][i],x-k)

func animate(dt:float,speed:float,bank:float,grade_f:float,grade_s:float,rise:float,upspeed:float=0.):
    age+=dt
    aim=lerpf(aim,aim_goal,1.-exp(-dt*(19. if aim_goal>aim else 11.)))
    pulse=maxf(0.,pulse-dt*7.3)
    var ease=1.-exp(-dt*13.) if dt>0. else 1.
    # The velocity gap gives a short, frame-rate independent drive on takeoff.
    # Release the forward lean as the character brakes or leaves the ground.
    var accel=clampf((speed-pace)/1.70,-.82,1.)
    push=lerpf(push,accel,1.-exp(-dt*(18. if accel>push else 10.))) if dt>0. else 0.
    pace=lerpf(pace,speed,ease)
    weight=lerpf(weight,smoothstep(.03,1.26,speed),1.-exp(-dt*(13. if profile==1 and on_exit>0. else 19.)))
    lean=lerpf(lean,bank,1.-exp(-dt*(13. if absf(bank)>absf(lean) else 7.)))
    var running=smoothstep(1.7,3.98,pace)
    var sprint=smoothstep(4.14,6.53,pace)
    var stride=lerpf(1.53,lerpf(2.79,3.63,sprint),running)
    # Kinematic height stays with the controller. The clip supplies knee tuck,
    # counterbalance and impact, with timings tied to the actual vertical speed.
    var drive=profile==1
    var clip_time=0.
    var leap=0.
    var airborne=0.
    var extension=0.
    var moving_jump=smoothstep(1.35,5.,leap_speed)
    var enter=.447-.088*moving_jump
    var takeoff=.028
    var full=1.-.1*moving_jump
    if drive:
        takeoff=.048
        enter=lerpf(.72,.33,moving_jump)
        full=1.
    if launch_left>0.:
        var anticipation=1.-launch_left/launch_span
        clip_time=anticipation*takeoff
        extension=smoothstep(.57,1.,anticipation)
        leap=smoothstep(0.,.97,anticipation)*enter
    elif rise>0. or upspeed>0.:
        var flight=clampf((5.43-upspeed)/10.86,0.,1.)
        clip_time=lerpf(takeoff,.74,pow(flight,.98))
        extension=1.-smoothstep(.0,.049,flight)
        leap=lerpf(enter,full,smoothstep(0.,.19,flight))
        airborne=smoothstep(0.,.18,flight)*(1.-smoothstep(.82,1.,flight))
    elif landing<1.:
        if drive:
            # Release the leading foot as the next running stride passes it.
            var duration=lerpf(.39,.181,smoothstep(.1,6.6,speed))
            landing=minf(1.,landing+(contact_remainder if contact_remainder>=0. else dt)/duration)
            contact_remainder=-1.
        else:
            landing=minf(1.,landing+dt/(.36-.064*moving_jump))
        clip_time=.74+.26*landing
        leap=full*(1.-smoothstep(.15 if speed>1. else .40,1.,landing))
    var settle=0.
    if drive and leap_speed>=1.6:
        settle=(1.-smoothstep(.42,3.8,pace))*smoothstep(.47,.735,clip_time)
    aerial=airborne
    var clip_key=clip_time*(N-1)
    if drive and on_exit>0.:
        on_exit=maxf(0.,on_exit-dt)
        if speed<pace:running=maxf(running,held_step*smoothstep(.0,.115,on_exit))
        elif speed>1.3:on_exit=0.
    var step_rate=(1.-aerial*.86)
    if turn_t<1.:
        turn_t=minf(1.,turn_t+dt/turn_span)
    var cut_goal=0.
    if drive and turn_kind!=0 and cut_rows and turn_t<1.:
        cut_goal=turn_size*smoothstep(.0,.35,turn_t)*(1.-smoothstep(.63,1.,turn_t))*(1.-leap)
    cut_blend=move_toward(cut_blend,cut_goal,dt*14.)
    if drive and turn_kind!=0 and turn_t<1.:
        # Keep the cadence through braking instead of passing through a walk cycle.
        running=maxf(running,smoothstep(.04,.40,turn_t)*(1.-smoothstep(.72,1.,turn_t))*turn_size)
    var balance=Turns.sample(turn_kind,turn_t)*turn_size*(1.-leap)
    var effort=Vector3(balance.x*turn_sense,balance.y*turn_sense,balance.z)
    power=power.lerp(effort,1.-exp(-dt*38.))
    var bank_angle=lean*(1.-leap*.85)
    var turn_in=(.59*bank_angle+.65*power.x)*[1.,1.16,.85][profile]
    var lead=clampf(.119*bank_angle+.237*power.y+swivel*.17,-.37,.37)*(1.-leap*.7)
    var pivot=power.z if turn_kind==180 else 0.
    compression=.133*power.z+absf(bank_angle)*.04+.061*pivot
    if drive:
        compression*=1.-cut_blend*.92
        turn_in*=1.-.28*cut_blend
        lead*=1.-.31*cut_blend
        pivot*=1.-cut_blend
    if turn_kind==180:step_rate*=1.-.54*power.z
    # Facing and travel are independent. Blend by local velocity, keeping the
    # current support foot through changes of direction and camera transitions.
    var parent=get_parent()
    foot_turn.update(dt,parent.heading,parent.orbit,facing_lock,maxf(speed,weight*2.),leap>.001)
    var want_track=1. if facing_lock else 0.
    track=lerpf(track,want_track,1.-exp(-dt*(18. if facing_lock else 16.))) if dt>0. else want_track
    var directional=track*(1.-leap)*smoothstep(.0,.08,weight)
    var motion=directional*weight
    var side_weight=0.
    if directional>.001:
        var controller=get_parent()
        var vector=controller.velocity.rotated(controller.heading)
        if vector.length_squared()>.013:
            var response=1. if weight<.18 else 1.-exp(-dt*22.)
            travel_axis=travel_axis.lerp(vector.normalized(),response)
        side_weight=travel_axis.x*travel_axis.x
        var distance=lerpf(1.70,1.49,side_weight)+.52*smoothstep(2.40,3.98,pace)
        distance-=.23*maxf(0.,travel_axis.y)
        # Match analogue stick speeds by shortening the step as well as slowing it.
        distance*=lerpf(.52,1.,smoothstep(.25,2.13,pace))
        stride=lerpf(stride,distance,directional)
    var frequency=speed*step_rate/stride
    if drive and turn_kind==180 and turn_t<1. and turn_size>.77:
        # Recover into the correct half-cycle. At the middle of the cut the
        # outside leg supports the body, while the other knee is moving forward.
        if turn_t>=.405 and not aligned_turn and leap<.1:
            phase=(.5 if turn_sense>0. else .0)+.082
            aligned_turn=true
        if aligned_turn:frequency=maxf(frequency,1.37)
    phase=fposmod(phase+dt*frequency,1.)
    transition=minf(1.,transition+dt/.19)
    var breathe=sin(age*2.35)
    var still=(1.-weight)*(1.-leap)
    pitch=lerpf(pitch,atan(grade_f)*(1.-aerial),ease)
    roll=lerpf(roll,atan(grade_s)*(1.-aerial),ease)
    var slope=pitch*(1.-.81*still)
    body.basis=Basis(Vector3.RIGHT,slope)*Basis(Vector3.BACK,roll)*Basis(Vector3.UP,PI)
    var flex=lerpf(.16+.12*weight,.86+.13*sprint,running*weight)
    flex=lerpf(flex,.82,cut_blend)
    flex=lerpf(flex,.63 if drive else .38,leap)
    if carrying:flex=1.18
    var surge=weight*(1.-leap)*(push*.164+running*(pitch*.60+.023))
    if drive:surge*=1.-cut_blend
    # Let the gaze settle after accelerating or braking, independently
    # of the camera and of the foot-synchronised motion baked into Drive.
    var response=push*weight*(1.-leap)*(.028 if drive else 0.)
    neck_response=lerpf(neck_response,response,1.-exp(-dt*11.)) if dt>0. else 0.
    loot_time=minf(2.,loot_time+dt)
    var reach=smoothstep(.03,.46,loot_time)*(1.-smoothstep(.72,1.22,loot_time))*still*(1.-aim)
    # All bones use the same pair of samples. Walk/jog and jog/sprint
    # transitions never overlap, so a second pair is needed only in a blend.
    var walking=running<1.
    var rows:Array=gait if walking else (dash if sprint>=1. else jog)
    var key_time:float=(phase+.48)*N if walking else phase*N
    var key_index=floori(key_time)
    var key_fraction=key_time-key_index
    var first:Array=rows[key_index%N]
    var second:Array=rows[(key_index+1)%N]
    var blend:float=running if walking else sprint
    var mixing=blend>0. and blend<1.
    var blend_first
    var blend_second
    var blend_fraction=0.
    if mixing:
        var blend_rows:Array=jog if walking else dash
        var run_time=phase*N
        var run_index=floori(run_time)
        blend_fraction=run_time-run_index
        blend_first=blend_rows[run_index%N]
        blend_second=blend_rows[(run_index+1)%N]
    var shift=Footwork.sample_at(travel_axis,2,phase) if motion>.001 else Vector4.ZERO
    for i in binds.size():
        var tr=neutral[i]
        if weight>.0005:
            var pose_a:Transform3D=first[i]
            var moving=pose_a.interpolate_with(second[i],key_fraction)
            if mixing:
                var pose_b:Transform3D=blend_first[i]
                moving=moving.interpolate_with(pose_b.interpolate_with(blend_second[i],blend_fraction),blend)
            tr=moving if weight>=1. else tr.interpolate_with(moving,weight)
        if cut_blend>.001:
            var cut_pose=read_key(cut_rows,minf(turn_t,.9999)*(N-1),i)
            # A 90 degree cut crosses the support leg without a full stop.
            # Keep its rolling stride and transfer the lateral motion of the cut.
            if turn_kind==90 and i>0 and i<bones.Spine02:
                if i==bones.LeftUpLeg or i==bones.RightUpLeg:
                    var spread=clampf(cut_pose.basis.y.x-tr.basis.y.x,-.192,.192)
                    tr.basis=Basis(Vector3.BACK,-spread*cut_blend*.61)*tr.basis
                tr=tr.interpolate_with(cut_pose,cut_blend*.13)
            else:
                tr=tr.interpolate_with(cut_pose,cut_blend)
        if leap>.001:
            var jump_tr=read_key(jump_clip,clip_key,i)
            if settle>.001:
                var rest_clip=jump_rows.VerticalR if reversed_lead else jump_rows.Vertical
                jump_tr=jump_tr.interpolate_with(read_key(rest_clip,clip_key,i),settle)
            tr=tr.interpolate_with(jump_tr,leap)
        if grip.has(i):
            var close=1. if carrying else 0.
            hand_rot[i]=lerpf(hand_rot[i],close,1.-exp(-dt*29.)) if dt>0. else close
            if finger_spread[i]!=0.:tr.basis*=Basis(Vector3.RIGHT,finger_spread[i]*hand_rot[i])
            tr.basis*=Basis(Vector3.BACK,lerpf(grip[i]*flex,finger_curl[i],hand_rot[i]))
        elif i==bones["Spine02"]:
            var bend=slope*.89+.013*still*breathe+.76*compression+.035*still-.031*weight+surge*.81
            tr.basis=Basis(Vector3.BACK,roll-.24*turn_in)*Basis(Vector3.UP,lead*.43)*Basis(Vector3.RIGHT,bend)*tr.basis
        elif i==bones["Spine01"]:
            tr.basis=Basis(Vector3.UP,lead*.57)*Basis(Vector3.RIGHT,surge*.19)*tr.basis
        elif i==bones["Head"]:
            tr.basis=Basis(Vector3.BACK,.136*turn_in)*Basis(Vector3.RIGHT,-surge*.55+neck_response)*tr.basis*Basis(Vector3.UP,still*.072*sin(age*1.04)+lead*.68)
        elif i==bones["Spine"]:
            tr.origin.y+=.86
            tr.basis*=Basis(Vector3.RIGHT,.012*still*breathe-.036*still)
        elif i==bones["neck"]:
            tr.origin.y+=1.02
            tr.origin.z-=1.28*still+.58*weight
            tr.basis*=Basis(Vector3.RIGHT,-.028*still+.013*weight-.24*surge)
        elif i==bones["LeftShoulder"] or i==bones["RightShoulder"]:
            tr.origin.x*=1.105 if alternate else 1.24
            tr.origin.y+=weight*.95
            tr.origin.z-=weight*.8
        elif i==bones["RightFoot"] or i==bones["LeftFoot"]:
            tr.basis=Basis(Vector3.RIGHT,pitch-slope)*tr.basis
        elif i==bones["Hips"]:
            tr.origin.x+=.85*still*sin(age*1.24)+turn_in*3.1
            tr.basis=Basis(Vector3.UP,-lead*.19)*tr.basis
        elif i==bones["LeftLeg"] or i==bones["RightLeg"]:
            tr.basis*=Basis(Vector3.RIGHT,compression*3.1)
        elif i==bones["LeftUpLeg"] or i==bones["RightUpLeg"]:
            tr.basis*=Basis(Vector3.RIGHT,-compression*1.55)
            var outer=(i==bones["RightUpLeg"])==(turn_sense>0.)
            var out_dir=1. if i==bones["LeftUpLeg"] else -1.
            tr.basis=Basis(Vector3.BACK,out_dir*(.158*pivot+.072*absf(turn_in)))*tr.basis
            if outer:tr.basis*=Basis(Vector3.RIGHT,-.21*pivot)
        if drive and turn_kind==180 and turn_t<1. and turn_size>.35:
            var swing_left=turn_sense<0.
            var stepping=sin(PI*smoothstep(.02,.31,turn_t))*turn_size*(1.-leap)
            var back_step=sin(PI*smoothstep(.015,.84,turn_t))*turn_size*(1.-leap)
            if i==(bones.RightLeg if swing_left else bones.LeftLeg):tr.basis*=Basis(Vector3.RIGHT,.29*back_step)
            if i==(bones.RightUpLeg if swing_left else bones.LeftUpLeg):tr.basis*=Basis(Vector3.RIGHT,-.13*back_step)
            if i==(bones.LeftLeg if swing_left else bones.RightLeg):tr.basis*=Basis(Vector3.RIGHT,.32*stepping)
            if i==(bones.LeftUpLeg if swing_left else bones.RightUpLeg):tr.basis*=Basis(Vector3.RIGHT,-.18*stepping)
        if carrying:
            var turn=(.23+.34*aim-.095*sprint)*(1.-.55*leap)
            var lean_in=(.061+.232*aim)*(1.-.72*running)*(1.-leap)
            if i==bones.Spine02:
                tr.basis=Basis(Vector3.RIGHT,lean_in*.68)*Basis(Vector3.UP,-turn*.55)*tr.basis
            if i==bones.Spine01:
                tr.basis=Basis(Vector3.RIGHT,lean_in*.32)*Basis(Vector3.UP,-turn*.45)*tr.basis
            if i==bones.neck:
                tr.basis=Basis(Vector3.BACK,.20*aim)*Basis(Vector3.UP,.27*turn)*tr.basis
                tr.origin.x-=aim*3.18
                tr.origin.y-=aim*(1.84 if alternate else 2.45)
                tr.origin.z+=aim*1.05
            if i==bones.Head:
                tr.basis=Basis(Vector3.UP,turn*.65)*Basis(Vector3.RIGHT,-lean_in*.86)*tr.basis
        if reach>.0001:
            if i==bones.Spine02:
                tr.basis=Basis(Vector3.UP,loot_turn*.46*reach)*Basis(Vector3.RIGHT,.15*reach)*tr.basis
            elif i==bones.Head:
                tr.basis=Basis(Vector3.UP,loot_turn*.46*reach)*Basis(Vector3.RIGHT,.17*reach)*tr.basis
            elif loot_pose.has(i) and loot_pose[i][1]==loot_left:
                tr.basis=tr.basis.slerp(loot_pose[i][0],reach)
        if directional>.001:
            if i>0 and i<bones.Spine02:
                tr=tr.interpolate_with(neutral[i],directional)
            elif i==bones.Hips:
                var lower=neutral[i]
                lower.origin.x+=(shift.w*1.35+travel_axis.x*1.48)*weight
                lower.basis=Basis(Vector3.UP,shift.y*weight)*Basis(Vector3.BACK,shift.z*.041*weight)*lower.basis
                tr=tr.interpolate_with(lower,directional)
            elif i==bones.Spine02:
                tr.basis=Basis(Vector3.UP,-shift.y*motion*.87)*tr.basis
        if foot_turn.moving:
            if i==bones.Hips:
                tr.basis=Basis(Vector3.UP,foot_turn.waist)*tr.basis
                tr.origin.x+=(foot_turn.lift.x-foot_turn.lift.y)*19.
            if i==bones.Spine02:tr.basis=Basis(Vector3.UP,-foot_turn.waist)*tr.basis
        if aim>.001:
            if i==bones.Spine:
                tr.basis=Basis(Vector3.UP,-.14*aim)*Basis(Vector3.RIGHT,aim*(-.05-.059*pulse))*tr.basis
            if i==bones.Head:tr.basis=Basis(Vector3.UP,.14*aim)*Basis(Vector3.RIGHT,(.237-get_parent().elevation*.72)*aim)*tr.basis
        if transition<1.:tr=previous[i].interpolate_with(tr,smoothstep(0.,1.,transition))
        rig.set_bone_pose_position(i,tr.origin)
        var q=tr.basis.get_rotation_quaternion().normalized()
        if dt>0. and drive:
            # Keep the angular velocity bound continuous across state changes.
            var rate=lerpf(18.2,13.2,clampf(cut_blend+smoothstep(.0,.26,on_exit),0.,1.))
            var max_angle=dt*(rate if i<bones.Spine02 else 10.96)
            var gap=rotation_cache[i].angle_to(q)
            if gap>max_angle:q=rotation_cache[i].slerp(q,max_angle/gap)
        rotation_cache[i]=q
        rig.set_bone_pose_rotation(i,q)
    var clearance=2.
    for marker in soles:
        var pos=local_rig*rig.get_bone_global_pose(marker[0])*marker[1]
        clearance=minf(clearance,pos.y)
    # Allow a brief unsupported interval on fast strides. Maintain clearance at rest.
    var carry=(1.-power.z)*(1.-cut_blend)
    if drive and turn_kind==90:carry=1.-.33*power.z
    if drive and turn_kind==180 and turn_t<.4:carry=maxf(carry,1.-smoothstep(.2,.40,turn_t))
    var lift=clampf(.007-clearance+running*(1.-leap)*carry*maxf(0.,clearance-.018)*.975,-.45,.16)
    lift=lerpf(lift,0.,aerial)
    # Finish extending the legs into the impulse before both feet lose contact.
    lift+=.039*extension*(1.-moving_jump)
    if motion>.001:
        var track_y=.004-weight*(.070+side_weight*.012-shift.x*.026)
        lift=lerpf(lift,track_y,directional)
    if foot_turn.moving:lift-=.054*absf(foot_turn.waist)+.091*(foot_turn.lift.x+foot_turn.lift.y)
    body.position=Vector3(0.,lift,0.)
    if foot_turn.moving:pivot_steps()
    elif motion>.001:stance_step(motion,stride,side_weight)
    settle_feet(dt,rise,leap,running,motion)
    if drive and turn_kind==180 and turn_t<1. and rise<.001:
        lift_planted_sole()

# Two-link IK operates in the skeleton's local space. Preserve ankle orientation
# and derive the knee plane from the authored pose, including its lateral bias.
var plants=[null,null]
var contact_span=.1
var legs=[]
# Translate the support foot at ground speed. During the swing the source
# curves restore heel roll, foot clearance, timing and fore/aft stagger.
func stance_step(motion:float,stride:float,side_weight:float):
    var controller=get_parent()
    var fast=smoothstep(1.4,3.8,pace)
    contact_span=clampf(.140/maxf(.01,stride*absf(travel_axis.x)),.064,.135)
    for side in 2:
        var line=legs[side]
        var s=-1. if side==0 else 1.
        var key=Footwork.sample_at(travel_axis,side,phase)
        var t=wrapf(phase-side*.5,-.5,.5)
        var u=absf(t)
        var swing=smoothstep(contact_span,contact_span+.17,u)
        var clearing=smoothstep(contact_span-.044,contact_span+.072,u)
        var support=-t*stride
        # The side cycle is a closing step. Keep the two ankles in separate
        # lanes even during a sprint-to-strafe or a diagonal stick flick.
        var reach=clampf(support,-.164,.164)*(1.-smoothstep(contact_span,.487,u))
        var along=lerpf(support,key.x*minf(.324,.183*stride),swing)
        var lateral=travel_axis.x*lerpf(reach,.145*key.x,swing*.28)
        var lane=lerpf(.118,.181,absf(travel_axis.x))
        var x=s*clampf(lane+s*lateral,.078,.315)
        var z=travel_axis.y*along-.01
        if side_weight>.0:
            var planted=Footwork.sample_at(travel_axis,side,side*.5)
            z-=lerpf(planted.w,key.w,swing)*side_weight
        var tilt=key.z*swing*lerpf(.31,.60,fast)*(1.-side_weight*.42)
        var yaw=-travel_axis.x*(.32+.105*s*travel_axis.x)
        var ankle=rig.get_bone_global_pose(line.z)
        var rest=rig.get_bone_global_rest(line.z).basis
        var sole=Basis(Vector3.UP,yaw)*Basis(Vector3.RIGHT,tilt)*rest
        var shin=rig.get_bone_global_pose(line.y)
        var local=shin.basis.inverse()*ankle.basis.slerp(sole,motion)
        rig.set_bone_pose_rotation(line.z,local.get_rotation_quaternion().normalized())
        # Sole markers account for the longer toe lever as the heel rolls up.
        var heel=soles[side*2]
        var toe=soles[side*2+1]
        var sole_axis=rig.global_basis*sole
        var low=minf((sole_axis*heel[1]).y,(sole_axis*(rig.get_bone_rest(toe[0])*toe[1])).y)
        var lift=(.054+.068*fast)*clearing*(.51+.49*key.y)
        var target=to_global(Vector3(x,.006-low+lift,z))
        target.y+=clampf(controller.ground(Vector2(target.x,target.z),controller.level_id)-position.y,-.16,.16)
        var foot=rig.to_global(ankle.origin)
        solve_leg(line,(target-foot)*motion,motion)

func pivot_steps():
    var street=get_parent()
    for side in 2:
        var line=legs[side]
        var angle=foot_turn.offset[side]
        var toe_roll=foot_turn.lift[side]
        var rest=rig.get_bone_global_rest(line.z)
        var ankle=rig.get_bone_global_pose(line.z)
        var turn=Basis(Vector3.UP,angle)
        var sole=turn*Basis(Vector3.RIGHT,toe_roll*1.65)*rest.basis
        var shin=rig.get_bone_global_pose(line.y)
        rig.set_bone_pose_rotation(line.z,(shin.basis.inverse()*sole).get_rotation_quaternion().normalized())
        var start=local_rig*rest.origin
        var target=to_global(turn*Vector3(-start.x,start.y+toe_roll,-start.z))
        target.y=street.ground(Vector2(target.x,target.z),street.level_id)+start.y+toe_roll
        var influence=smoothstep(.0,.105,absf(angle)+toe_roll*6.+absf(foot_turn.waist))
        solve_leg(line,target-rig.to_global(ankle.origin),influence,angle)

func solve_leg(joints,delta:Vector3,directional:float=0.,pivot_angle:float=0.):
    var thigh=rig.get_bone_global_pose(joints.x)
    var calf=rig.get_bone_global_pose(joints.y)
    var foot=rig.get_bone_global_pose(joints.z)
    var a=calf.origin-thigh.origin
    var b=foot.origin-calf.origin
    var target=a+b+rig.global_basis.inverse()*delta
    var axis=target.normalized()
    var total=clampf(target.length(),absf(a.length()-b.length())+.01,a.length()+b.length()-.08)
    if profile==1 and directional<=0.:
        # Keep a softly bent knee at full reach, avoiding a sudden straight
        # leg when the heel is on the outside of an arc.
        var minimum=maxf(.134,a.angle_to(b)-.17)
        total=minf(total,sqrt(a.length_squared()+b.length_squared()+2.*a.length()*b.length()*cos(minimum)))
    var pole=a-(a+b).normalized()*a.dot((a+b).normalized())
    if pole.length_squared()<.3:pole=Vector3.BACK-axis*axis.z
    if directional>0.:
        var out=.12 if joints.x==bones.LeftUpLeg else -.12
        var forward=Vector3(out-.50*travel_axis.x,0.,1.)
        if foot_turn.moving:forward=Vector3(out,0.,1.).rotated(Vector3.UP,pivot_angle)
        var aim_pole=forward-axis*axis.dot(forward)
        pole=pole.normalized().lerp(aim_pole.normalized(),directional)
    var reach=(total*total+a.length_squared()-b.length_squared())/(2.*total)
    var mid=axis*reach+pole.normalized()*sqrt(maxf(.0,a.length_squared()-reach*reach))
    var top=Basis(Quaternion(a.normalized(),mid.normalized()))*thigh.basis
    var bottom=Basis(Quaternion(b.normalized(),(axis*total-mid).normalized()))*calf.basis
    var parent=rig.get_bone_global_pose(bones.Hips).basis
    rig.set_bone_pose_rotation(joints.x,(parent.inverse()*top).get_rotation_quaternion().normalized())
    rig.set_bone_pose_rotation(joints.y,(top.inverse()*bottom).get_rotation_quaternion().normalized())
    rig.set_bone_pose_rotation(joints.z,(bottom.inverse()*foot.basis).get_rotation_quaternion().normalized())

func lift_planted_sole():
    # A toe pivot changes the road elevation underneath the trailing heel.
    var street=get_parent()
    var penetration=0.
    for marker in soles:
        var foot=rig.global_transform*rig.get_bone_global_pose(marker[0])*marker[1]
        penetration=maxf(penetration,street.ground(Vector2(foot.x,foot.z),street.level_id)+.002-foot.y)
    body.position.y+=minf(penetration,.042)

func settle_feet(dt:float,rise:float,leap:float,running:float,motion:float):
    if dt<=0. or rise>.001:
        plants.fill(null)
        return
    var street=get_parent()
    for side in 2:
        var heel=soles[side*2]
        var toe=soles[side*2+1]
        var a=rig.global_transform*rig.get_bone_global_pose(heel[0])*heel[1]
        var b=rig.global_transform*rig.get_bone_global_pose(toe[0])*toe[1]
        var ha=a.y-street.ground(Vector2(a.x,a.z),street.level_id)
        var hb=b.y-street.ground(Vector2(b.x,b.z),street.level_id)
        var height=minf(ha,hb)
        var lateral=Vector2((a.x+b.x)*.5,(a.z+b.z)*.5)
        var contact=1.-smoothstep(.017,.085,height)
        var correction=Vector2.ZERO
        var stance=wrapf(phase-side*.5,-.5,.5)
        var step_end=lerpf(.17,.067,running)
        var in_step=stance>=-lerpf(.21,.135,running) and stance<step_end
        var turning=clampf(absf(power.x)+power.z,0.,1.)
        var pivot=turn_kind==180 and turn_t>.24 and turn_t<.78
        if not in_step and not pivot and weight>.45:contact*=1.-running
        if motion>.001:
            # Release before a swinging foot starts to travel. Acquiring
            # contact too early drags the next foot backwards at touchdown.
            var pin=1.-smoothstep(contact_span-.04,contact_span,absf(stance))
            contact=lerpf(contact,pin,motion)
            step_end=lerpf(step_end,contact_span+.032,motion)
        if foot_turn.moving:contact*=1.-smoothstep(.0,.018,foot_turn.lift[side])
        if leap>.03 and pace>1.6:contact*=1.-leap
        if contact>.04 and plants[side]!=null:
            var offset=plants[side]-lateral
            # Release before a long reach can pull the knee through extension.
            var max_shift=.083+.041*turning
            var lock=contact*(1.-smoothstep(max_shift,max_shift*2.35,offset.length()))
            if not pivot:lock*=1.-smoothstep(step_end-.068,step_end,stance)*weight
            correction=offset.limit_length(max_shift)*lock*.91
        if height<.047 and contact>.32 and plants[side]==null:plants[side]=lateral
        if contact<=.04 or weight<.015:plants[side]=null
        var dy=clampf(.006-height,-.054,.107)
        if dy<0.:dy*=contact*smoothstep(0.,.08,1.-running+turning+leap)
        if profile==1 and turn_kind==180 and turn_t<1. and leap<.02 and turn_size>.35:
            var outside=(side==0)==(turn_sense<0.)
            if outside:
                # The ball of the foot is the pivot. Roll the heel around it,
                # then give the foot back to the running cycle during push-off.
                var point=Vector2(b.x,b.z)
                if turn_t>.345 and turn_t<.65 and toe_pin==null and height<.10:toe_pin=point
                if toe_pin!=null:
                    var strength=smoothstep(.319,.404,turn_t)*(1.-smoothstep(.648,.82,turn_t))
                    correction=correction.lerp((toe_pin-point).limit_length(.291),strength)
                if turn_t<.36:
                    dy=maxf(dy,.115*sin(PI*smoothstep(.0,.36,turn_t))-height)
            else:
                var passing=sin(PI*smoothstep(.005,.991,turn_t))
                dy=maxf(dy,minf(.125,.132*passing-height))
                correction*=1.-smoothstep(.0,.19,turn_t)
        if profile==1:
            if turn_kind==90 and turn_t<1. and running>.1:
                var swing=absf(stance)
                var arc=smoothstep(.110,.25,swing)*.096*running*turn_size*(1.-smoothstep(.62,1.,turn_t))
                dy=maxf(dy,arc-height)
            if on_exit>0.:
                correction*=smoothstep(.04,.75,weight)
            var floor_delta=0. if correction.is_zero_approx() else clampf(street.ground(lateral+correction,street.level_id)-street.ground(lateral,street.level_id),-.27,.27)
            dy+=floor_delta
            if height+dy-floor_delta<.004:dy=.004-height+floor_delta
        var delta=Vector3(correction.x,dy,correction.y)
        if delta.length_squared()>.000001:solve_leg(legs[side],delta)
