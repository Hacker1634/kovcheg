extends Node3D
## Street preview controls. Horizontal coordinates are (x, z) in Godot metres.
const Actor=preload("res://stride.gd")
const PLAYER_RADIUS=.365
const CASE_RADIUS=.606
const EYE_RADIUS=.155
# x, z, radius, height above pavement. Trunks follow the centre at torso height.
const POSTS=[
    Vector4(-5.95,-2.55,.47,8.),
    Vector4(6.01,15.,.18,7.),Vector4(-6.88,14.5,.39,8.),Vector4(7.09,20.4,.4,8.),
    Vector4(-6.72,22.,.35,8.),Vector4(6.24,26.,.36,8.),Vector4(-5.68,32.5,.33,8.),
    Vector4(6.71,32.7,.44,8.),Vector4(-6.87,-63.9,.37,8.),Vector4(6.87,-63.9,.37,8.),
    Vector4(-6.4,-21.,.33,8.),Vector4(6.84,-3.26,.36,8.),
    Vector4(6.58,-51.67,.33,8.),
    Vector4(-7.24,-7.63,.4,8.),Vector4(7.16,-22.68,.45,8.),
    Vector4(-6.15,5.95,.39,8.),Vector4(6.68,10.,.35,8.),
    Vector4(-7.55,-49.8,.4,8.),Vector4(8.05,-47.7,.35,8.),
    Vector4(-5.64,-23.44,.21,5.),Vector4(5.69,-36.64,.21,5.),
    # Projecting signal heads are low enough to catch the runner's head.
    Vector4(-5.28,-23.3,.34,2.7),Vector4(5.33,-36.5,.34,3.05),
    Vector4(6.01,-4.,.18,7.),Vector4(6.01,-23.7,.18,7.),Vector4(6.01,-46.,.18,7.),
    Vector4(-5.71,-3.66,.32,1.45),Vector4(-5.90,-16.64,.32,1.45),Vector4(-5.63,-41.05,.32,1.45),
    Vector4(5.65,-11.38,.2,.9),Vector4(-5.61,-38.5,.2,.9),
    # Plantings and fixtures along the widened public pavements.
    Vector4(-8.23,-37.7,.45,8.),Vector4(6.01,-72.,.18,7.),
    Vector4(-7.54,-10.22,.42,1.08),Vector4(-7.54,-22.,.42,1.08),Vector4(-7.54,-47.,.42,1.08),
    Vector4(7.54,-5.3,.42,1.08),Vector4(7.54,-6.2,.42,1.08),
    Vector4(7.54,-22.12,.42,1.08),Vector4(7.54,-23.,.42,1.08),
    Vector4(-17.,-24.62,.38,8.),Vector4(17.,-24.62,.38,8.),
    Vector4(-36.,-23.5,.38,8.),Vector4(36.,-23.5,.38,8.),
    Vector4(-22.,-36.57,.29,8.),Vector4(22.,-36.57,.29,8.),
    Vector4(-41.,-36.57,.29,8.),Vector4(41.,-36.57,.29,8.),
    Vector4(-19.1,-24.08,.29,5.),Vector4(20.8,-24.08,.31,5.),
    Vector4(-23.6,-36.42,.27,5.),Vector4(23.65,-36.42,.31,5.),
    Vector4(-9.1,-74.,.39,8.),Vector4(9.1,-74.,.39,8.),
    Vector4(-11.30,-73.70,.6,1.96),Vector4(11.30,-73.70,.6,1.96),
    Vector4(-10.32,-65.972,.528,1.85),Vector4(-10.32,-67.408,.528,1.85),
    Vector4(10.32,-65.972,.528,1.85),Vector4(10.32,-67.408,.528,1.85)
]
const Paving=preload("res://sidewalks.gd")
var sidewalks=Paving.new(POSTS)
var level_id:int=0
var cases:Array[Vector2]=[]
var interiors=preload("res://interiors.gd").new()
var actor:Node3D
var footfalls=preload("res://footsteps.gd").new()
var available=false
var cam:Camera3D
var street:Node3D
var at=Vector2(-1.32,-2.47)
var velocity=Vector2.ZERO
var orbit=0.0
var elevation=-.197
var stair_pitch=0.
var heading=0.
var zoom=2.65
var arm_len=2.65
var wall_blend=0.
var shoulder=.18
var close_view=false
var rise=0.
var upspeed=0.
var walking=false
var follow_height=1.28
var right=true
var focus=false
var left_id=-1
var right_id=-1
var stick=Vector2.ZERO
var origin=Vector2.ZERO
var stick_scale=1.
var auto_run=false
var eye_id=-1
var glance=Vector2.ZERO
const LOCK_DISTANCE=165.
const TOUCH_GAIN=Vector2(.0034,.00275)

func camera_yaw():
    return orbit+glance.x
var virtual=Vector2.ZERO
var virtual_dash=false
var follow_on=false
var speed=0.0
var contact:MeshInstance3D
var running_time=0.
var moving_time=0.
var trial=false
var trial_time=0.
var previous_input=Vector2.ZERO
var reversal=0.
var sense=1.
var reversal_origin=0.
var reversal_angle=0.
var reversal_goal=0.
var pivot_span=.4
var braking_time=.19

func goal_yaw(v:Vector2):
    return atan2(-v.x,-v.y)

func toggle_trial():
    if trial:
        end_trial()
        return
    home()
    trial=true
    trial_time=0.
    zoom=2.88
    elevation=-.114
    orbit=-.57
    follow(0.,true)

func end_trial():
    trial=false
    virtual=Vector2.ZERO
    virtual_dash=false

func demo_step(dt:float):
    var t=trial_time
    trial_time+=dt
    if t>=7.15:
        end_trial()
        return
    # Fixed world-space inputs. Each profile traverses exactly the same street.
    var travel=Vector2.ZERO
    if t>=.24 and t<1.78:travel=Vector2.UP
    elif t>=1.78 and t<2.48:travel=Vector2.RIGHT
    elif t>=2.48 and t<3.12:travel=Vector2.LEFT
    elif t>=3.12 and t<5.12:travel=Vector2.UP
    orbit=-.57+.65*smoothstep(1.02,1.88,t)-1.33*smoothstep(2.94,3.83,t)+.75*smoothstep(4.5,5.63,t)
    if (t<3.69 and trial_time>=3.69) or (t<5.76 and trial_time>=5.76):jump(true)
    virtual=travel.rotated(orbit)
    virtual_dash=t>=1.06 and t<5.12

func setup(world:Node3D,camera:Camera3D):
    street=world
    cam=camera
    visible=false
    if not Actor.Suit.available():return
    actor=Actor.new()
    add_child(actor)
    if not actor.rig:
        actor.queue_free()
        return
    available=true
    actor.name="Scout"
    if "--coast" in OS.get_cmdline_user_args():actor.set_look(true)
    add_child(footfalls)
    contact=MeshInstance3D.new()
    var plane=PlaneMesh.new()
    plane.size=Vector2(1.16,.89)
    var m=ShaderMaterial.new()
    m.shader=preload("res://contact.gdshader")
    plane.material=m
    contact.mesh=plane
    contact.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
    add_child(contact)
    home()

func home():
    level_id=0
    at=Vector2(-1.32,-2.47)
    velocity=Vector2.ZERO
    orbit=0.
    heading=0.
    elevation=-.197
    zoom=2.65
    shoulder=.18
    right=true
    rise=0.
    upspeed=0.
    speed=0.
    actor.phase=0.
    actor.weight=0.
    actor.pace=0.
    actor.pitch=0.
    actor.compression=0.
    actor.lean=0.
    actor.age=0.
    actor.clear_motion()
    previous_input=Vector2.ZERO
    reversal=0.
    sense=1.
    actor.roll=0.
    running_time=0.
    moving_time=0.
    enter()

func enter():
    if not available:return
    follow_on=true
    visible=true
    clear_input()
    pose(0.,0.)
    follow(0.,true)

func clear_input():
    footfalls.reset()
    end_trial()
    previous_input=Vector2.ZERO
    virtual=Vector2.ZERO
    virtual_dash=false
    left_id=-1
    right_id=-1
    eye_id=-1
    auto_run=false
    glance=Vector2.ZERO
    focus=false
    stick=Vector2.ZERO
    stick_scale=1.
    velocity=Vector2.ZERO
    speed=0.

func leave():
    set_close_view(false)
    clear_input()
    follow_on=false
    visible=false

func register_building(obj:Node3D,key:String):
    interiors.register_building(obj,key,EYE_RADIUS)

func ground(pt:Vector2,level:int=0)->float:
    if level==interiors.harbor.LAB:return interiors.harbor.LAB_FLOOR
    if pt.y< -75.26:return interiors.harbor.height(pt)
    var sidewalk=.154*smoothstep(4.895,5.2,absf(pt.x))*smoothstep(4.92,5.21,absf(pt.y+30.))
    var floor_y=street.level(-pt.y)+sidewalk
    if pt.y< -61.9:return sidewalks.terrace(pt,floor_y)
    if absf(pt.x)>8.34 and absf(pt.y+30.)<6.11:
        floor_y=-3.125+.096*smoothstep(4.91,5.10,absf(pt.y+30.))
    return interiors.ground(pt,floor_y,level)

func look(delta:Vector2):
    orbit=wrapf(orbit-delta.x,-PI,PI)
    elevation=clampf(elevation-delta.y,-1.03,.47)

func jump(automatic=false):
    if not automatic and not trial and street.matchplay.is_inside_tree():
        var game=street.matchplay
        if game.windows.vaulting or game.melee.active:return
        if game.windows.try_jump():
            game.arena.stop_input()
            return
    if trial and not automatic:end_trial()
    if rise<=.001 and upspeed==0. and actor.launch_left<=0.:
        actor.windup(speed)

func move_stick(pos:Vector2):
    # Work in unscaled stick coordinates for the deadzone, running speed
    # and both thresholds of the sprint lock.
    var offset=(pos-origin)/stick_scale
    if -offset.y>LOCK_DISTANCE and absf(offset.x)<63.:auto_run=true
    if -offset.y<116. or absf(offset.x)>88.:auto_run=false
    stick=Vector2.UP if auto_run else (offset/108.).limit_length()

func action(e:InputEvent):
    if e is InputEventKey and e.pressed and not e.echo:
        if e.keycode==KEY_SPACE:jump()
        if e.physical_keycode==KEY_Q:right=not right
        if e.keycode==KEY_HOME:
            orbit=heading
            elevation=-.197
    if e is InputEventMouseButton and not OS.has_feature("mobile"):
        if e.button_index==MOUSE_BUTTON_LEFT and e.pressed:
            Input.mouse_mode=Input.MOUSE_MODE_CAPTURED
        if e.button_index==MOUSE_BUTTON_RIGHT:
            focus=e.pressed
        if e.pressed and e.button_index in [MOUSE_BUTTON_WHEEL_UP,MOUSE_BUTTON_WHEEL_DOWN]:
            zoom=clampf(zoom+(-.19 if e.button_index==MOUSE_BUTTON_WHEEL_UP else .19),1.46,4.27)
    if e is InputEventMouseMotion and (Input.mouse_mode==Input.MOUSE_MODE_CAPTURED or focus):
        look(e.relative*(.0018 if focus else .00265))
    if e is InputEventScreenTouch:
        if e.pressed and not e.canceled:
            var start=Vector2.INF
            if street.gestures:
                start=street.gestures.stick_origin(e.position)
            elif e.position.x<get_viewport().get_visible_rect().size.x*.45:
                start=e.position
            if start.is_finite():
                if left_id!=-1:return
                left_id=e.index
                auto_run=false
                origin=start
                stick_scale=street.touch_layout.factor("stick") if street.gestures else 1.
                move_stick(e.position)
            elif right_id==-1 and eye_id==-1:
                right_id=e.index
        else:
            if e.index==left_id:
                left_id=-1
                if e.canceled:auto_run=false
                stick=Vector2.UP if auto_run else Vector2.ZERO
            if e.index==right_id:right_id=-1
            if e.index==eye_id:eye_id=-1
    if e is InputEventScreenDrag:
        if e.index==left_id:
            move_stick(e.position)
        elif e.index==eye_id:
            glance-=e.relative*TOUCH_GAIN
            glance=glance.clamp(Vector2(-2.87,-1.03-elevation),Vector2(2.87,.47-elevation))
        elif e.index==right_id and eye_id==-1:look(e.relative*TOUCH_GAIN*(.62 if focus else 1.))

func street_bounds(pt:Vector2,level:int=0)->Vector2:
    if level==interiors.harbor.LAB:return interiors.harbor.lab_limit(pt)
    if level==1:return interiors.project(pt,pt,level)
    var limit=sidewalks.project(pt)
    if pt==limit:return pt
    if pt.y< -75.26:return interiors.harbor.project(pt,limit)
    if pt.y< -62.13:return limit
    return interiors.project(pt,limit)

func outside_circle(pt:Vector2,center:Vector2,radius:float,level:int=0)->Vector2:
    var delta=pt-center
    if delta.length_squared()>=radius*radius:return pt
    if delta==Vector2.ZERO:delta=Vector2.LEFT if center.x>0. else Vector2.RIGHT
    var projected=center+delta.normalized()*radius
    var q=street_bounds(projected,level)
    # A trunk near a wall can pin the runner inside its radius. Slide to the tangent.
    if q.x!=projected.x:
        var dz=sqrt(maxf(0.,radius*radius-(q.x-center.x)**2))
        q.y=center.y+(dz if delta.y>0. else -dz)
    elif q.y!=projected.y:
        var dx=sqrt(maxf(0.,radius*radius-(q.y-center.y)**2))
        q.x=center.x+(dx if delta.x>0. else -dx)
    q=street_bounds(q,level)
    if q.distance_squared_to(center)<radius*radius-.0001:
        # A crate in a corner can touch two limits. Pick the nearest free tangent.
        var dx=sqrt(maxf(0.,radius*radius-(q.y-center.y)**2))
        var dz=sqrt(maxf(0.,radius*radius-(q.x-center.x)**2))
        var best=INF
        for candidate in [Vector2(center.x+dx,q.y),Vector2(center.x-dx,q.y),Vector2(q.x,center.y+dz),Vector2(q.x,center.y-dz)]:
            var boundary=street_bounds(candidate,level)
            var d=pt.distance_squared_to(boundary)
            if d<best and boundary.distance_squared_to(center)>=radius*radius-.0001:
                q=boundary
                best=d
    return q

func clamp_obstacles(pt:Vector2,level:int=0)->Vector2:
    var q=street_bounds(pt,level)
    # Close pairs of posts need more passes than single contacts.
    for pass_idx in 10:
        var last=q
        if level==0 and absf(q.x)>4.5 and q.y> -76.:
            var group=sidewalks.bins.get(interiors.key(q))
            if group!=null:
                for post:Vector4 in group:
                    q=outside_circle(q,Vector2(post.x,post.y),post.z+PLAYER_RADIUS)
            if absf(q.x-6.91)<1.9 and absf(q.y+18.18)<3.15:q=sidewalks.van_limit(q)
        if cases.size()!=interiors.cases.size():
            for center in cases:
                if q.distance_squared_to(center)<1.:q=outside_circle(q,center,CASE_RADIUS+PLAYER_RADIUS,level)
        elif absf(q.x)>8. or q.y< -76.:
            var nearby=interiors.case_cells.get(interiors.key(q))
            if nearby!=null:
                for i:int in nearby:
                    if interiors.case_levels[i]!=level:continue
                    var center=cases[i]
                    if q.distance_squared_to(center)<1.:q=outside_circle(q,center,CASE_RADIUS+PLAYER_RADIUS,level)
        q=street_bounds(q,level)
        if last.is_equal_approx(q):break
    return q

func step(dt:float):
    var axes=Vector2(float(Input.is_physical_key_pressed(KEY_D))-float(Input.is_physical_key_pressed(KEY_A)),float(Input.is_physical_key_pressed(KEY_S))-float(Input.is_physical_key_pressed(KEY_W)))
    var turn=Vector2(float(Input.is_key_pressed(KEY_RIGHT))-float(Input.is_key_pressed(KEY_LEFT)),float(Input.is_key_pressed(KEY_DOWN))-float(Input.is_key_pressed(KEY_UP)))
    look(turn*dt*1.72)
    if trial:
        if axes.length_squared()>.01 or turn.length_squared()>.01 or stick.length()>.08:end_trial()
        else:demo_step(dt)
    var dash=Input.is_key_pressed(KEY_SHIFT) or virtual_dash
    var walk=Input.is_key_pressed(KEY_CTRL)
    var desired=(axes+virtual).limit_length()*(1.72 if walk else (6.6 if dash else 4.12))
    if stick.length()>.08:
        desired=stick.normalized()*lerpf(0.,6.6,(stick.length()-.08)/.92)
    var aiming=actor.aim_goal>0. or (focus and actor.carrying) or (street.matchplay.is_inside_tree() and street.matchplay.melee.active)
    if aiming:
        var backward=maxf(0.,desired.normalized().y)
        desired=desired.limit_length((2.46 if focus else 3.75)*(1.-.22*backward))
    elif actor.carrying and street.matchplay.arena.fill>0.:
        desired=desired.limit_length(3.84)
    # Use the existing side-step cycle at normal pace so the arms do not
    # sweep across the centre during lateral movement. Sprint still turns.
    var tracking_speed=5.1 if actor.facing_lock else 4.65
    actor.facing_lock=aiming or (actor.carrying and desired.length()<tracking_speed and speed<5.1)
    if actor.facing_lock:
        if reversal>0. or actor.turn_t<1.:actor.release_turn()
        reversal=0.
    desired=desired.rotated(-orbit)
    var steer=0.
    if actor.profile==1 and reversal>0. and desired.length()>.18 and absf(angle_difference(reversal_goal,goal_yaw(desired)))>.52:
        reversal=0.
        actor.release_turn()
    if actor.facing_lock:
        steer=angle_difference(heading,orbit)
    elif desired.length()>.18:
        var goal=goal_yaw(desired)
        steer=angle_difference(heading,goal)
        # A keyboard reversal can have an empty frame between key releases.
        # Carry the braking direction across that gap while the runner still moves.
        var prior=previous_input
        if actor.profile==1 and prior.length()<=.18 and speed>2.1:prior=velocity
        if prior.length()>.18 and rise<=.0:
            var delta_angle=angle_difference(goal_yaw(prior),goal)
            if absf(delta_angle)>.65:
                if absf(delta_angle)>PI-.035:
                    if actor.profile==1:sense=actor.free_side()
                    delta_angle=PI*sense
                sense=signf(delta_angle)
                actor.redirect(delta_angle,speed)
                if absf(delta_angle)>2.32 and speed>1.8:
                    reversal=.31
                    if actor.profile==1:
                        braking_time=speed/28.
                        pivot_span=actor.turn_span
                        reversal=pivot_span
                        reversal_origin=heading
                        reversal_goal=goal
                        reversal_angle=angle_difference(heading,goal)
                        if absf(reversal_angle)>PI-.05:reversal_angle=absf(reversal_angle)*sense
    elif previous_input.length()>.18 and rise<=0.:actor.redirect(0.,speed)
    previous_input=desired
    if reversal>0. and absf(steer)>3.:steer=absf(steer)*sense
    actor.swivel=lerpf(actor.swivel,clampf(steer*1.36,-1.,1.),1.-exp(-dt*17.))
    var old=at
    # Short substeps keep contact with the curb and thin posts even at low frame rates.
    var pieces=clampi(ceili(dt*90.),1,9)
    var h=dt/pieces
    for i in pieces:
        velocity=velocity.move_toward(desired,h*(13. if rise>0. else (28. if desired!=Vector2.ZERO else 34.)))
        var candidate=at+velocity*h
        level_id=interiors.advance(at,candidate,level_id)
        var new=clamp_obstacles(candidate,level_id)
        if h>0.:velocity=(new-at)/h
        at=new
        var air_dt=h
        if actor.launch_left>0.:
            air_dt=maxf(0.,h-actor.launch_left)
            actor.launch_left=maxf(0.,actor.launch_left-h)
            if actor.launch_left<=0.:upspeed=5.43
        if (upspeed!=0. or rise>0.) and air_dt>0.:
            rise+=upspeed*air_dt-8.4*air_dt*air_dt
            upspeed-=16.8*air_dt
            var roof=interiors.overhead(at,level_id)
            if roof<INF:
                var room=maxf(0.,roof-ground(at,level_id)-1.96)
                if rise>room:
                    rise=room
                    upspeed=minf(0.,upspeed)
            if rise<=0.:
                actor.touch_down(maxf(0.,-rise/maxf(.1,-upspeed)))
                rise=0.
                upspeed=0.
    var move=at-old
    speed=move.length()/maxf(dt,.00001)
    var bank=0.
    var drive=actor.profile==1
    var reversed=false
    if drive and reversal>0. and rise>0.:
        reversal=0.
        actor.release_turn()
    if drive and reversal>0.:
        var still_reversing=desired.length()>.18 and absf(angle_difference(reversal_goal,goal_yaw(desired)))<.52
        if still_reversing:
            var u=clampf(1.-(reversal-dt)/pivot_span,0.,1.)
            # The planted outside foot bears weight before the pelvis has
            # finished rotating. Reach ~110 degrees at zero forward velocity.
            var stop_u=clampf(braking_time/pivot_span,.495,.61)
            var k=lerpf(0.,.60,smoothstep(0.,1.,u/stop_u)) if u<=stop_u else lerpf(.60,1.,smoothstep(stop_u,1.,u))
            var planned=reversal_origin+reversal_angle*k
            var yaw_before=heading
            var yaw_step=clampf(angle_difference(heading,planned),-12.15*dt,12.15*dt)
            heading=wrapf(heading+yaw_step,-PI,PI)
            bank=clampf(angle_difference(yaw_before,heading)*.23/maxf(.001,dt),-1.,1.)*smoothstep(.85,5.3,speed)
            reversed=true
        else:
            reversal=0.
            actor.release_turn()
    if drive and not actor.facing_lock and rise>0. and desired.length()>.18:
        # In flight the body can turn before horizontal velocity changes sign.
        # Keep angular travel continuous as the feet prepare for contact.
        var air_angle=angle_difference(heading,goal_yaw(desired))
        if absf(air_angle)>PI-.027:air_angle=sense*absf(air_angle)
        var air_rate=lerpf(7.7,5.75,smoothstep(.04,.44,rise))
        heading=wrapf(heading+clampf(air_angle,-air_rate*dt,air_rate*dt),-PI,PI)
        reversed=true
    if actor.facing_lock:
        heading=rotate_toward(heading,orbit,dt*11.8)
        bank=clampf(velocity.dot(Vector2.RIGHT.rotated(-heading))*.087,-.42,.42)
        reversed=true
        reversal=0.
    if not reversed and (speed>.13 or (desired.length()>.18 and reversal>0.)):
        var target=atan2(-move.x,-move.y)
        var error=angle_difference(heading,target)
        if reversal>0. and desired.length()>.18:
            # Commit to one side across the +/- PI boundary. Begin the pivot
            # during the braking step, before velocity crosses zero.
            error=steer
        var max_turn=(10.8+3.*absf(error)) if reversal<=0. else 11.6
        if drive:max_turn=minf(max_turn,10.6)
        var next=wrapf(heading+clampf(error,-max_turn*dt,max_turn*dt),-PI,PI)
        # Lean with the actual turn, even when tracking a smooth arc with the stick.
        var yaw_rate=angle_difference(heading,next)/maxf(.001,dt)
        bank=clampf(yaw_rate*.31,-1.,1.)*smoothstep(.85,5.3,speed)
        heading=next
    reversal=maxf(0.,reversal-dt)
    running_time+=dt
    moving_time+=dt if speed>.07 else 0.
    pose(dt,bank)
    footfalls.update(self,dt)
    follow(dt,false)

func pose(dt:float,bank:float):
    var floor_y=ground(at,level_id)
    var forward=Vector2.UP.rotated(-heading)
    var side=Vector2.RIGHT.rotated(-heading)
    var lot=interiors.lot_for(at)
    var local:Vector2=lot.inverse*at if lot and not lot.diner else Vector2.ZERO
    var stair_lane=local.y>=3.82 and local.y<=5.38 and local.x<=interiors.STAIR_BASE+.42 and local.x>=interiors.STAIR_TOP-.42
    var gradient=Vector2.ZERO
    var grade_f=0.
    var grade_s=0.
    if stair_lane and (level_id==1 or local.x>=interiors.STAIR_TOP-.001):
        # A foot sample beyond the last riser belongs to the landing, never
        # the room three metres below. Keep the tangent in the stair plane.
        floor_y=lot.base+lot.stair_y(local.x)
        var pitch=(lot.stair_y(local.x+.28)-lot.stair_y(local.x-.28))/.56
        gradient=lot.transform.basis_xform(Vector2(pitch,0.))
        grade_f=clampf(gradient.dot(forward),-.26,.26)
        grade_s=clampf(gradient.dot(side),-.27,.27)
    else:
        grade_f=clampf((ground(at+forward*.375,level_id)-ground(at-forward*.375,level_id))/.75,-.26,.26)
        grade_s=clampf((ground(at+side*.27,level_id)-ground(at-side*.27,level_id))/.54,-.27,.27)
    actor.position=Vector3(at.x,floor_y+rise,at.y)
    actor.rotation.y=heading
    actor.animate(dt,speed,bank,grade_f,grade_s,rise,upspeed)
    contact.position=Vector3(at.x,floor_y+.011,at.y)
    if stair_lane:
        contact.rotation=Vector3(-atan(gradient.y),0.,atan(gradient.x))
    elif absf(at.x)>7. or at.y< -75.:
        var sx=(ground(at+Vector2(.16,0.),level_id)-ground(at-Vector2(.16,0.),level_id))/.32
        var sz=(ground(at+Vector2(0.,.16),level_id)-ground(at-Vector2(0.,.16),level_id))/.32
        contact.rotation=Vector3(-atan(sz),0.,atan(sx))
    else:
        contact.rotation=Vector3(-atan(.125*smoothstep(4.9,5.1,absf(at.y+30.))),0.,0.)
    contact.mesh.material.set_shader_parameter("strength",.63/(1.+rise*4.))

func blocked(p:Vector3)->bool:
    return solid_point(p,EYE_RADIUS)

func occluded(p:Vector3)->bool:
    return solid_point(p,0.)

func solid_point(p:Vector3,r:float)->bool:
    var v=Vector2(p.x,p.z)
    var horizon=r>0. and absf(p.x)>8.56 and absf(p.z+30.)>6.04 and p.z> -61.63
    if p.z< -61.3 and sidewalks.coastal_solid(v,p.y,r):return true
    if p.z< -69.9:
        if interiors.harbor.blocked(p,r):return true
    elif interiors.blocked(p,r,horizon):return true
    # Barricade feet extend .30 m from the centre. Taller signs cap the cross street.
    if absf(absf(p.x)-interiors.CROSS.end.x-.75)<.30+r and absf(p.z+30.)<5.68+r:
        var height=1.778 if absf(p.z+30.)<.66+r else 1.24
        if p.y< -3.125+height+r:return true
    if absf(p.x)<7.50+r and absf(p.z-interiors.MAIN.end.y-.75)<.30+r:
        var base=Vector2(6.25 if absf(p.x)>5. else 0.,interiors.MAIN.end.y+.75 if p.z>0. else interiors.MAIN.position.y-.75)
        if p.y<ground(base)+1.24+r:return true
    var radius=CASE_RADIUS+r
    if cases.size()!=interiors.cases.size():
        for center in cases:
            if v.distance_squared_to(center)<radius*radius and p.y<ground(center)+1.15+r:return true
    elif absf(v.x)>8. or v.y< -76.:
        var nearby=interiors.case_cells.get(interiors.key(v))
        if nearby!=null:
            for i:int in nearby:
                var c=interiors.cases[i]
                if p.y>c.y-r and p.y<c.y+1.15+r and v.distance_squared_to(Vector2(c.x,c.z))<radius*radius:return true
    if absf(p.x)<4.6 or p.z< -76.:return false
    if absf(p.x-6.91)<1.9 and absf(p.z+18.18)<3.15 and Paving.TRUCK.grow(r).has_point(v*Paving.PARKING) and p.y<ground(v)+1.85+r:return true
    var posts=sidewalks.bins.get(interiors.key(v))
    if posts==null:return false
    for post:Vector4 in posts:
        var center=Vector2(post.x,post.y)
        if v.distance_squared_to(center)<(post.z+r)**2 and p.y<ground(center)+post.w+r:return true
    return false

func _clear_fraction(pivot:Vector3,delta:Vector3,samples:int)->float:
    var stride=1./samples
    for i in range(1,samples+1):
        if not blocked(pivot+delta*(i*stride)):continue
        var lo=(i-1)*stride
        var hi=i*stride
        for j in 4:
            var middle=(lo+hi)*.5
            if blocked(pivot+delta*middle):hi=middle
            else:lo=middle
        return lo
    return 1.

# In a corner there may be no legal third-person viewpoint. Hide only the
# local avatar and its attachments until the camera clears the silhouette.
func set_close_view(enabled:bool):
    if enabled==close_view:return
    close_view=enabled
    actor.visible=not enabled
    street.matchplay.arena.holder.visible=not enabled
    street.matchplay.arena.pack.visible=not enabled

func follow(dt:float,snap:bool):
    var fade=1. if snap else 1.-exp(-dt*9.3)
    var fast=smoothstep(.35,6.45,speed)
    var lot=interiors.lot_for(at)
    var local:Vector2=lot.inverse*at if lot and not lot.diner else Vector2.ZERO
    var inside=local.x<=-5.31 and local.y>=-.69
    var on_stair=inside and lot.stairs(local)
    var slope=0.
    if on_stair:
        slope=lot.inverse.basis_xform(Vector2.UP.rotated(-camera_yaw())).x
        slope*=smoothstep(0.,.77,minf(local.x-interiors.STAIR_TOP,interiors.STAIR_BASE-local.x))
    if level_id==interiors.harbor.LAB:
        inside=true
    elif at.y< -76.:
        inside=interiors.harbor.ceiling(at)<INF
        var f=Vector2.UP.rotated(-camera_yaw())
        var diff=ground(at+f*.42)-ground(at-f*.42)
        if absf(diff)>.04 and absf(diff)<.75:
            on_stair=true
            slope=-diff/.65
    stair_pitch=lerpf(stair_pitch,-slope*.36,1. if snap else 1.-exp(-dt*9.))
    var desired_len=1.73 if focus else zoom+fast*.41
    var framed=actor.carrying
    var target_y=actor.position.y+1.285+(.125 if focus else 0.)-rise*.29
    if framed:
        # Clear the swinging hands as the runner turns into a sprint.
        target_y+=.03 if focus else .09+.33*smoothstep(4.12,5.78,speed)
    # Track the overall slope and jump without coupling camera pitch to footfall.
    follow_height=lerpf(follow_height,target_y,1. if snap else 1.-exp(-dt*21.))
    var pivot=Vector3(at.x,follow_height,at.y)
    if eye_id==-1:glance=glance.lerp(Vector2.ZERO,1. if snap else 1.-exp(-dt*13.))
    var camera_pitch=clampf(elevation+glance.y+stair_pitch,-1.03,.47)
    var arm=Basis(Vector3.UP,camera_yaw())*Basis(Vector3.RIGHT,camera_pitch)
    var offset=.36 if focus else clampf(zoom*.063,.095,.21)
    var narrow=0.
    var pixels=get_window().size
    var aspect=float(pixels.x)/maxi(1,pixels.y)
    if street.web or street.mobile:
        narrow=1.-smoothstep(.44,1.03,aspect)
    if framed:
        # Preserve the lane beside the elbow even on stairs. On narrow
        # screens pull back instead of pushing the avatar under the cursor.
        offset=(.45 if focus else .51) if right else (.41 if focus else .46)
        var fit=1.-smoothstep(.48,1.58,aspect)
        desired_len=maxf(desired_len,1.46+fit*.52)+fit*(.87 if focus else .44)
    else:
        offset*=1.-narrow*(.54 if focus else .59)
        if on_stair:offset*=.48
    offset*=1. if right else -1.
    shoulder=lerpf(shoulder,offset,fade if snap or not framed else 1.-exp(-dt*17.))
    var full=arm.z*desired_len+arm.x*shoulder
    var limit=desired_len*_clear_fraction(pivot,full,21)
    if snap or limit<arm_len:arm_len=limit
    else:
        var follow_len=lerpf(arm_len,limit,fade)
        arm_len=minf(follow_len,arm_len+dt*3.35) if inside else follow_len
    var desired=pivot+full*(arm_len/desired_len)
    # In a tight room the short boom otherwise fills the frame with the
    # backpack. Rise above it and use the free space on the selected side.
    var pressure=1.-smoothstep(.58,1.98,arm_len) if inside else 0.
    if framed:pressure=1.-smoothstep(.58,minf(1.98,desired_len),arm_len)
    wall_blend=lerpf(wall_blend,pressure,1. if snap else 1.-exp(-dt*(17. if pressure>wall_blend else 8.)))
    if wall_blend>.001 or (framed and arm_len<desired_len-.002):
        var height=actor.position.y+2.244-.32*maxf(0.,camera_pitch)
        var lift=maxf(0.,height-desired.y)*wall_blend
        var up=Vector3.UP*lift
        if lift>.001:desired+=up*_clear_fraction(desired,up,8)
        var lateral=shoulder*(1.-arm_len/desired_len) if framed else wall_blend*(.136 if right else -.136)
        var shift=arm.x*lateral
        desired+=shift*_clear_fraction(desired,shift,5)
        desired=pivot+(desired-pivot)*_clear_fraction(pivot,desired-pivot,14)
        if not framed:camera_pitch=maxf(-1.11,camera_pitch-.147*wall_blend)
    if not lot:
        var nearby_floor=ground(Vector2(desired.x,desired.z),level_id)
        if nearby_floor<actor.position.y+2.:desired.y=maxf(desired.y,nearby_floor+.22)
    var clearance=absf((desired-pivot).dot(arm.x))
    var squeezed=arm_len<desired_len-.06 and clearance<(.40 if close_view else .36)
    set_close_view(framed and (squeezed or arm_len<(.58 if close_view else .42)))
    cam.position=desired
    cam.rotation=Vector3(camera_pitch,camera_yaw(),0.)
    var lens=(35. if actor.aim_goal>0. else 45.) if focus else 51.5+fast*4.45+wall_blend*15.
    cam.fov=lerpf(cam.fov,lens+narrow*(13. if focus else 17.),fade)
    if street.web:actor.suit_mesh.follow(cam,actor.position)
