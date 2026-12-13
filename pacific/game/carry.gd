extends RefCounted
## Solve a coupled two-hand pose after the locomotion and foot contact pass.
const LEFT=[Vector3(0.,.038,-.249),Vector3(0.,.038,-.322)]
const FX=[Vector3(0.,.093,-.438),Vector3(0.,.093,-.605)]
const LIB=preload("res://art/carry_motion.res")
var idle=LIB.get_animation("Pistol_Idle_Loop")
var change=LIB.get_animation("Pistol_Reload")
var walk=LIB.get_animation("Walk_Carry_Loop")
var jog=LIB.get_animation("Jog_Fwd_Loop")
var dash=LIB.get_animation("Sprint_Loop")
var sway=0.
var lead=0.
var land=0.
var drift=Vector3.ZERO
var last_yaw=0.
var airborne=0.
var wall=0.
# Per-clip palm frames and 3 phalanges per digit, fitted to the skinned mesh.
var angles=[
    [[-0.1062,1.0257,0.6309],[0.0732,1.0541,0.6203],[0.2498,1.0299,0.6288],[0.7794,1.0578,0.5731],[0.8231,0.343,-0.0167]],
    [[-0.097,1.0638,0.6483],[0.0728,1.0963,0.6387],[0.2204,1.0928,0.6705],[0.753,1.1373,0.6134],[0.8152,0.3813,-0.0115]],
    [[0.0356,0.511,0.5085],[0.4732,0.5273,0.311],[0.7472,0.2197,0.4391],[0.9691,0.1747,0.0927],[1.0451,0.7521,0.6027]],
    [[0.0356,0.511,0.5085],[0.4732,0.5273,0.311],[0.7472,0.2197,0.4391],[0.9691,0.1747,0.0927],[1.0451,0.7521,0.6027]]]
var anchor=[
    Vector3(-106.238,3.181,84.904)*.001,
    Vector3(-108.713,15.542,81.263)*.001,
    Vector3(62.859,-67.244,97.257)*.001,
    Vector3(62.859,-67.244,97.257)*.001]
var pose_q=[
    Quaternion(0.5492285,0.7646816,-0.3369766,-0.0075412).normalized(),
    Quaternion(0.5636894,0.7472878,-0.3517016,0.011007).normalized(),
    Quaternion(-0.5568962,0.3783632,-0.1004486,0.7325421).normalized(),
    Quaternion(-0.5568962,0.3783632,-0.1004486,0.7325421).normalized()]
var energy_angles=[[[0.2768,0.9725,0.7101],[0.399,0.5682,0.7407],[0.5471,0.4593,0.7205],[1.0665,0.5667,0.426],[.21356,.50169,.1762]],[[0.0697,1.0342,0.7818],[0.3456,0.5164,0.7734],[0.5336,0.3637,0.7564],[0.9075,0.5264,0.6327],[0.4676,0.2588,0.01]]]
var energy_rotation=[Quaternion(0.551773,0.7807591,-0.2922824,0.0230822).normalized(),Quaternion(0.5319745,0.787892,-0.308502,-0.032495).normalized()]
var energy_offset=[Vector3(-124.493,-116.25,-83.167)*.001,Vector3(-117.974,-153.694,-113.795)*.001]
const LEFT_SPREAD=[[0.03048,0.00859,-0.02022,-0.0408,-0.23454],[0.02725,0.0091,-0.02215,-0.03712,-0.28917]]
const SPREAD=[-.04,.054,-.076,-.459,0.]
const SWAP=.72
const ARC_END=.568
const TAKE=.29
const CENTER=[Vector3(0.,.061,-.118),Vector3(0.,.064,-.165)]
var exchange=LIB.get_animation("PickUp_Table")
var reach=LIB.get_animation("Chest_Open")
var transfer=0.
var picking=false
var initial={}
var ends=[Transform3D.IDENTITY,Transform3D.IDENTITY]
var action_start=-1
var return_span=0.
var span=0.
var curled=-1
var energy=[]
var enamel=[]
var overlay=Vector3.ZERO
var return_overlay=Vector3.ZERO
var settling=-1
var return_from=Transform3D.IDENTITY
var return_t=0.
var start_hand=[Transform3D.IDENTITY,Transform3D.IDENTITY]
var last_hand=[Transform3D.IDENTITY,Transform3D.IDENTITY]
var arms_valid=false

func reset():
    for node in energy:
        if node:node.transform=Transform3D.IDENTITY
    for material in enamel:
        if material:material.emission_energy_multiplier=0.
    picking=false
    return_t=0.
    overlay=Vector3.ZERO
    return_overlay=Vector3.ZERO
    initial.clear()
    arms_valid=false
    curled=-1
    settling=-1
    span=0.
    sway=0.
    lead=0.
    land=0.
    wall=0.
    airborne=0.
    drift=Vector3.ZERO

func shoulder_frame(actor):
    var sk=actor.rig
    var m=(point(sk,actor.bones.RightArm)+point(sk,actor.bones.LeftArm))*.5
    return Transform3D(actor.global_basis.orthonormalized(),m)

# The game changes the active slot immediately. Both meshes continue along
# one reversible arc, in the moving shoulder frame, including on interruption.
func begin(a,slot):
    var actor=a.hero.actor
    if energy.is_empty():
        for i in a.props.size():
            var fin=a.props[i].find_child("Energy",true,false)
            energy.append(fin)
            # Instance only the coloured trim. No shared material changes
            # and no light or particles per character on the mobile renderer.
            var mat=null
            if fin:
                for surface in fin.mesh.get_surface_count():
                    var paint=fin.mesh.surface_get_material(surface)
                    if paint.resource_name in ["Reef enamel","Dune oxide"]:
                        mat=paint.duplicate()
                        mat.emission_enabled=true
                        mat.emission=Color("#31edd8") if i==0 else Color("#ff9433")
                        mat.emission_energy_multiplier=0.
                        fin.set_surface_override_material(surface,mat)
                        break
            enamel.append(mat)
    span=0.
    if a.active<0:
        picking=true
        a.draw_time=TAKE
        transfer=float(slot)
        for side in ["Left","Right"]:
            for name in ["Arm","ForeArm","Hand"]:
                var id=actor.bones[side+name]
                initial[id]=actor.rig.get_bone_pose_rotation(id)
        for id in actor.finger_index:initial[id]=actor.rig.get_bone_pose_rotation(id)
        return
    if picking or a.draw_time<=0.:
        action_start=a.active
        ends[a.active]=shoulder_frame(actor).affine_inverse()*a.holder.global_transform
        if arms_valid:
            start_hand=last_hand.duplicate()
            return_t=.135 if a.fill>0. else 0.
            initial.clear()
            if return_t>0.:
                for id in actor.finger_index:initial[id]=actor.rig.get_bone_pose_rotation(id)
            return_overlay=overlay
            settling=a.active
            if energy[settling]:return_from=energy[settling].transform
    picking=false
    a.draw_time=absf(float(slot)-transfer)*SWAP
    return_span=a.draw_time

func decorate(actor,busy,u,arc,t,restore):
    var sk=actor.rig
    var ids=actor.bones
    var lift=reach.position_track_interpolate(5,u)
    var arc_tilt=exchange.position_track_interpolate(5,t)
    var turn=.081*busy+lift.y*.48+arc_tilt.z*.94
    var dip=.095*busy-lift.z*.83+arc*.073
    overlay=Vector3(turn,dip,busy).lerp(return_overlay,restore)
    turn=overlay.x
    dip=overlay.y
    busy=overlay.z
    # Always sample the clean locomotion cache, including on zero-time input.
    for i in [ids.Spine02,ids.neck,ids.Head]:
        var base=Basis(actor.rotation_cache[i])
        if i==ids.Spine02:
            base=Basis(Vector3.UP,turn)*Basis(Vector3.RIGHT,dip*.52)*base
        elif i==ids.neck:
            base=Basis(Vector3.UP,-turn*.65)*Basis(Vector3.RIGHT,dip*.48)*base
        else:
            base=Basis(Vector3.RIGHT,.164*busy+.054*arc)*Basis(Vector3.UP,-turn*.37)*base
        sk.set_bone_pose_rotation(i,base.get_rotation_quaternion().normalized())

func curl(actor,slot,loose,other,grab):
    var sk=actor.rig
    for id in actor.finger_index:
        var key=actor.finger_index[id]
        var left=key.z==0
        var fade=loose if left else other
        var index=(0 if transfer<.5 else 1) if left else slot
        var angle=angles[index+key.z][key.x][key.y]
        if left and fade>.0:
            var blend=smoothstep(.36,.61,transfer)
            angle=lerpf(angles[0][key.x][key.y],angles[1][key.x][key.y],blend)
        var target=lerpf(angle,.18+.068*key.x,fade)*(-1. if left else 1.)
        if left and grab>0.:
            target=lerpf(target,-energy_angles[slot][key.x][key.y],smoothstep(.48,1.,grab))
        actor.finger_curl[id]=target
        actor.hand_rot[id]=1.
        var bone=actor.binds[id].basis
        if left and key.y==0:
            var blend=smoothstep(.36,.61,transfer)
            var spread=lerpf(LEFT_SPREAD[0][key.x],LEFT_SPREAD[1][key.x],blend)
            actor.finger_spread[id]=spread*(1.-fade)*(1.-smoothstep(.48,1.,grab))
            if key.x==4 and slot==0:actor.finger_spread[id]+=.20175*smoothstep(.48,1.,grab)
            bone*=Basis(Vector3.RIGHT,actor.finger_spread[id])
        if not left and key.y==0:
            actor.finger_spread[id]=SPREAD[key.x]*(1.-fade)
            bone*=Basis(Vector3.RIGHT,actor.finger_spread[id])
        var q=(bone*Basis(Vector3.BACK,target)).get_rotation_quaternion().normalized()
        actor.rotation_cache[id]=q
        sk.set_bone_pose_rotation(id,q)

func socket(actor,index,side):
    var offset=anchor[index+side]
    if side==0:
        offset+=Vector3(0.,-.0015,LEFT[index].z-.006)
        if actor.alternate and index==0:offset+=Vector3(.0002,.0002,-.0155)
    return Transform3D(Basis(pose_q[index+side]),offset)

func rack_pose(actor,slot):
    var sk=actor.rig
    var spine=sk.global_transform*sk.get_bone_global_pose(actor.bones.Spine)
    var back=spine.basis.orthonormalized()*Basis(Vector3.UP,PI)
    var rail=Transform3D(Basis(Vector3.FORWARD,Vector3.LEFT,Vector3.UP),Vector3(.267,-.025,.159)) if slot==0 else Transform3D(Basis(Vector3.BACK,Vector3.RIGHT,Vector3.UP),Vector3(-.278,-.052,.159))
    return Transform3D(back,spine.origin)*rail

# Lower one prop to the side and slide it onto its own rail. A common curve
# is sampled in reverse for draw. All positions are shoulder-local metres.
func arc_pose(front,back,idx,k):
    if k<=0.:return front
    if k>=1.:return back
    var s=1. if idx==0 else -1.
    var p=CENTER[idx]
    var t=k*k*(3.-2.*k)
    var start=front*p
    var dest=back*p
    var low=idx==0
    var exit=Vector3(.398,-.401,-.36) if low else Vector3(-.368,-.167,-.345)
    var dock=Vector3(.472,-.488,.20) if low else Vector3(-.434,-.253,.145)
    var center=start.bezier_interpolate(exit,dock,dest,t)
    var side=Basis(Vector3.UP,-.14 if low else -.11)*Basis(Vector3.RIGHT,-1.233 if low else -.96)*Basis(Vector3.BACK,-s*.088)
    var basis=front.basis.slerp(side,smoothstep(.0,.63,k))
    basis=basis.slerp(back.basis,smoothstep(.52 if low else .49,1.,k))
    return Transform3D(basis,center-basis*p)

func raise_prop(front,slot,k):
    var p=CENTER[slot]
    var origin=Vector3(.279,-.46,-.108)
    var start=Basis(Vector3.RIGHT,-1.02)
    var axis=start.slerp(front.basis,k)
    var center=origin.bezier_interpolate(Vector3(.271,-.403,-.349),
        Vector3(.136,-.192,-.407),front*p,k)
    return Transform3D(axis,center-axis*p)

func effect_point(a):
    return a.holder.global_transform*FX[a.active]

func point(sk,id):
    return sk.to_global(sk.get_bone_global_pose(id).origin)

func align_arm(sk,ids,side,root,wrist,pose,frame,pole,l1,l2,relax=.731):
    var upper=ids[side+"Arm"]
    var lower=ids[side+"ForeArm"]
    var hand=ids[side+"Hand"]
    var dir=(wrist-root).normalized()
    var d=clampf(root.distance_to(wrist),absf(l2-l1)+.004,(l1+l2)*.995)
    wrist=root+dir*d
    var projection=(l1*l1-l2*l2+d*d)/(2.*d)
    var plane=(pole-dir*pole.dot(dir)).normalized()
    var straight=dir*pose.y.dot(dir)-pose.y
    var correction=plane.cross(straight).dot(dir)/sqrt(.21+straight.length_squared())
    var normal=plane.rotated(dir,relax*correction)
    var elbow=root+dir*projection+normal*sqrt(maxf(0.,l1*l1-projection*projection))
    var parent=(sk.global_basis*sk.get_bone_global_pose(sk.get_bone_parent(upper)).basis).orthonormalized()
    var rest=frame*Basis(Vector3.RIGHT,PI)
    var arm=Basis(Quaternion(rest.y,(elbow-root).normalized()))*rest
    var reach_axis=frame*Basis(Vector3.RIGHT,-PI*.5)
    var fore=Basis(Quaternion(reach_axis.y,(wrist-elbow).normalized()))*reach_axis
    var radial=Basis(Quaternion(pose.y,fore.y))*pose
    var twist=fore.x.signed_angle_to(radial.x,fore.y)
    fore=fore.rotated(fore.y,(.54 if side=="Left" else .73)*sin(twist))
    sk.set_bone_pose_rotation(upper,(parent.transposed()*arm).get_rotation_quaternion().normalized())
    sk.set_bone_pose_rotation(lower,(arm.transposed()*fore).get_rotation_quaternion().normalized())
    sk.set_bone_pose_rotation(hand,(fore.transposed()*pose).get_rotation_quaternion().normalized())

func apply(a,dt):
    var h=a.hero
    var actor=h.actor
    var sk=actor.rig
    var ids=actor.bones
    var slot=a.active
    var drawing=a.draw_time>0.
    if not picking:transfer=float(slot)+(1. if slot==0 else -1.)*a.draw_time/SWAP
    var t=clampf(transfer,0.,1.)
    var arc=sin(PI*t) if drawing and not picking else 0.
    if a.fill<=0.:span=0.
    elif not drawing and span<=0.:span=a.fill
    var u=clampf(1.-a.fill/span,0.,1.) if span>0. else 0.
    var busy=smoothstep(.0,.234,u)*(1.-smoothstep(.72,1.,u))
    var draw=smoothstep(.0,TAKE,a.draw_time) if picking else 0.
    return_t=minf(a.draw_time,maxf(0.,return_t-dt))
    var restore=smoothstep(0.,.135,return_t)
    if busy>0. or arc>.0001 or dt==0. or not overlay.is_zero_approx():
        decorate(actor,busy,u,arc,t,restore)
    var root=shoulder_frame(actor)
    var frame=root.basis
    var inv=root.affine_inverse()
    var mid=root.origin
    var r=point(sk,ids.RightArm)
    var l=point(sk,ids.LeftArm)
    if a.unlocked[1-slot]:a.pack.global_transform=rack_pose(actor,1-slot)
    var run=smoothstep(1.6,4.4,actor.pace)
    var sprint=smoothstep(4.3,6.6,actor.pace)
    var cycle=fposmod(actor.phase+.035,1.)
    var recoil=actor.pulse*actor.pulse*(1. if a.active==0 else 1.55)
    var response=1.-exp(-dt*13.) if dt>0. else 1.
    var yaw_rate=clampf(angle_difference(last_yaw,h.orbit)/maxf(.001,dt),-5.,5.) if dt>0. else 0.
    last_yaw=h.orbit
    lead=lerpf(lead,yaw_rate*.024,response)
    sway=lerpf(sway,actor.lean*.18+actor.swivel*.074,response)
    airborne=lerpf(airborne,smoothstep(.02,.42,h.rise),response)
    land=lerpf(land,sin(PI*actor.landing),response)
    var check=mid+frame*Vector3(.14,-.11,-.26)
    var forward=frame*Basis(Vector3.RIGHT,h.elevation)*Vector3.FORWARD
    var close=false
    for i in [0.,.23,.43,.63]:
        if h.occluded(check+forward*i):
            close=true
            break
    wall=lerpf(wall,1. if close else 0.,response)
    var aim=actor.aim*(1.-busy)*(1.-draw)*(1.-wall)
    var rhythm=actor.weight*(1.-aim*.86)*(1.-airborne)
    var walk_offset=walk.position_track_interpolate(0,cycle)
    var stride=jog.position_track_interpolate(0,cycle).lerp(dash.position_track_interpolate(0,cycle),sprint)
    var elbows=jog.position_track_interpolate(2,cycle).lerp(dash.position_track_interpolate(2,cycle),sprint)
    var breath=idle.position_track_interpolate(0,fposmod(actor.age*.60,1.))
    var shift=change.position_track_interpolate(0,u)
    var support=change.position_track_interpolate(1,u)
    var follow=walk_offset.lerp(stride*Vector3(.32,.33,.138),run)*rhythm
    drift=drift.lerp(follow+breath*(1.-actor.weight*.7),1.-exp(-dt*22.) if dt>0. else 1.)
    var settle=smoothstep(.54,.629,u)*(1.-smoothstep(.629,.725,u))
    var flourish=reach.position_track_interpolate(0,u)
    var yaw=lerpf(.72-.34*run+.194*sprint+.42*wall,-.038,aim)
    yaw=lerpf(yaw,.186+.203*slot,busy)
    yaw+=.10*draw+sway*(1.-aim*.86)-lead*.58+drift.x*.91
    yaw+=clampf(angle_difference(h.heading,h.orbit),-.38,.38)*aim
    var tilt=lerpf(-.36+.254*run-.238*sprint+.094*airborne-.245*wall,h.elevation+.018,aim)
    tilt=lerpf(tilt,.464+.096*slot,busy)+.164*flourish.y
    tilt+=.064*recoil-.24*draw+drift.y*1.52-.096*land+.068*settle
    var roll=lerpf(-.064-.13*sprint-.17*airborne,-.015,aim)-(.48-.08*slot)*busy+.25*sway-drift.x*.92
    roll+=.115*settle
    var axis=frame*Basis(Vector3.UP,yaw)*Basis(Vector3.RIGHT,tilt)*Basis(Vector3.BACK,roll)
    var low=Vector3(.099+.024*sprint,-.19+.055*run-.021*land,-.277-.072*run)
    low+=Vector3(.04*sway,-.088*draw-.058*airborne-.03*wall,-.022*draw)
    low=low.lerp(Vector3(.222,-.072,-.297),busy)
    low+=shift*Vector3(.171,1.12,-.084)+flourish*Vector3(.05,.074,.076)
    low.y+=.018*settle
    var high=r+frame*Vector3(-.033,.099,-.164)-axis*Vector3(0.,.09,.204 if slot==0 else .233)
    var origin=(mid+frame*low).lerp(high,aim)
    origin+=frame*(drift+Vector3(.11*lead,.0,.029*recoil))
    var off_r=socket(actor,slot,2)
    var off_l=socket(actor,slot,0)
    var grab=0.
    var loose_l=0.
    var loose_r=0.
    if busy>0.:
        # The glowing fin and the palm use the same local track. Keep the
        # hand free on the two short arcs between the contact poses.
        grab=smoothstep(.049,.286,u)*(1.-smoothstep(.658,.927,u))
        var pull=smoothstep(.293,.447,u)*(1.-smoothstep(.465,.625,u))
        var lift=sin(PI*grab)
        var pivot=Vector3(0.,-.039,-.164 if slot==1 else -.134)
        var spin=Basis(Vector3.RIGHT,pull*(.34 if slot==0 else .48))*Basis(Vector3.UP,-.27*pull)
        var motion=Vector3(-.046,-.131,.037)*pull
        motion+=Vector3(-.026,.0,.035)*sin(PI*pull)
        var fin=Transform3D(spin,pivot+motion-spin*pivot)
        if energy[slot]:energy[slot].transform=fin
        if enamel[slot]:enamel[slot].emission_energy_multiplier=.32*pull+1.06*settle
        var contact=Transform3D(Basis(energy_rotation[slot]),energy_offset[slot])
        off_l=off_l.interpolate_with(fin*contact,grab)
        var release=Vector3(-.050,-.101,-.025 if slot==0 else -.031)
        var catch=Vector3(.028,-.080,-.005 if slot==0 else -.028)
        off_l.origin+=(release.lerp(catch,smoothstep(.19,.85,grab))+support*Vector3(.063,.145,.05))*lift
        loose_l=lift*.84+grab*.18
    elif curled<0:
        if energy[slot]:energy[slot].transform=Transform3D.IDENTITY
        if enamel[slot]:enamel[slot].emission_energy_multiplier=0.
    if settling>=0:
        if energy[settling]:energy[settling].transform=Transform3D.IDENTITY.interpolate_with(return_from,restore)
        if enamel[settling]:enamel[settling].emission_energy_multiplier=0.
        if return_t<=0.:settling=-1

    # Constrain the common prop first so neither wrist can slide or stretch.
    var offset_r=axis*off_r.origin
    var offset_l=axis*off_l.origin
    for i in 3:
        origin=r+(origin+offset_r-r).limit_length(.514)-offset_r
        origin=l+(origin+offset_l-l).limit_length(.465)-offset_l
    var held=Transform3D(axis,origin)
    if picking:held=root*raise_prop(inv*held,slot,1.-draw)
    var right=held*off_r
    var left=held*off_l
    if drawing and not picking:
        var endpoints=ends.duplicate()
        var arrive=1.-smoothstep(0.,minf(.30,return_span),a.draw_time)
        if slot!=action_start:
            ends[slot]=inv*held
            endpoints[slot]=ends[slot]
        else:
            endpoints[slot]=ends[slot].interpolate_with(inv*held,arrive)
        var first=arc_pose(endpoints[0],inv*rack_pose(actor,0),0,clampf(t/ARC_END,0.,1.))
        var second=arc_pose(endpoints[1],inv*rack_pose(actor,1),1,clampf((1.-t)/ARC_END,0.,1.))
        held=root*(first if slot==0 else second)
        a.pack.global_transform=root*(second if slot==0 else first)
        # One hand stays close to the moving prop. The free arm drops at
        # its own speed and comes back across the chest after the exchange.
        var motion=exchange.position_track_interpolate(1,t)
        var lm=Transform3D(Basis.from_euler(Vector3(-.84,.26,.061))*Basis(pose_q[0]),
            Vector3(-.311,-.313,-.164)+motion*Vector3(-.035,.051,.056))
        var rm=Transform3D(Basis.from_euler(Vector3(-.76,.10,-.18))*Basis(pose_q[2]),
            Vector3(.283,-.324,-.166)+motion*Vector3(.04,.081,.017))
        var l0=first*socket(actor,0,0)
        var r0=first*socket(actor,0,2)
        var l1=second*socket(actor,1,0)
        var r1=second*socket(actor,1,2)
        var loosen_l=smoothstep(.012,.245,t)
        var loosen_r=smoothstep(.296,.573,t)
        var close_l=smoothstep(.265,.526,t)
        var close_r=smoothstep(.711,.971,t)
        loose_l=loosen_l*(1.-close_l)
        loose_r=loosen_r*(1.-close_r)
        left=l0.interpolate_with(lm,loosen_l).interpolate_with(l1,close_l)
        right=r0.interpolate_with(rm,loosen_r).interpolate_with(r1,close_r)
        left=root*left.interpolate_with(start_hand[0],restore)
        right=root*right.interpolate_with(start_hand[1],restore)
    a.holder.global_transform=held
    last_hand[0]=inv*left
    last_hand[1]=inv*right
    arms_valid=true
    if picking or drawing or busy>0. or curled!=slot:
        curl(actor,slot,loose_l,loose_r,grab)
        curled=-1 if drawing or busy>0. else slot
    var elbow=Vector3(.51+.19*aim,-.99,.41)+elbows*rhythm*.75
    var under=Vector3(-.66-.14*sprint,-1.,.26)-elbows*rhythm*.76
    under+=change.position_track_interpolate(3,u)*.73
    elbow+=reach.position_track_interpolate(2,u)*.96
    under+=exchange.position_track_interpolate(3,t)*.95
    elbow+=exchange.position_track_interpolate(2,t)*.68
    var relax=1.-(1.-arc)*(1.-draw)
    elbow=elbow.lerp(Vector3(.49,-.12,1.43),relax)
    under=under.lerp(Vector3(-.94,-.03,.754),relax)
    align_arm(sk,ids,"Right",r,right.origin,right.basis,frame,frame*elbow,.25561,.26615)
    align_arm(sk,ids,"Left",l,left.origin,left.basis,frame,frame*under,.23007,.24484,.731+.51*aim*(1.-arc))
    if not initial.is_empty():
        var blend=draw if picking else restore
        for i in initial:
            sk.set_bone_pose_rotation(i,sk.get_bone_pose_rotation(i).slerp(initial[i],blend))
        if blend<=0.:
            picking=false
            initial.clear()
