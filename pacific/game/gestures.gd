extends Control
## The movement stick, camera and action buttons own independent contacts.
const WHITE=Color("#fffcf2e8")
const DIM=Color("#f6fbff98")
const GOLD=Color("#ffc457")
const STICK_RADIUS=111. # Outer edge of the thumb at full travel.
const SPRINT_RADIUS=52.
var scene
var pilot
var taps={}

func setup(world,controller):
    scene=world
    pilot=controller
    set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
    mouse_filter=Control.MOUSE_FILTER_IGNORE

func _process(_dt):
    if pilot:queue_redraw()

func _notification(what):
    if what==NOTIFICATION_APPLICATION_FOCUS_OUT:taps.clear()

func base_point(id:String)->Vector2:
    match id:
        "jump":return Vector2(size.x-157,size.y-169)
        "camera":return Vector2(size.x-110,84)
        "eye":return Vector2(size.x-110,210) if scene.matchplay.arena.active>=0 else Vector2(size.x-116,size.y-367)
        "shoulder":return Vector2(size.x-332,size.y-135)
        "stick":return Vector2(229,size.y-250)
    return Vector2.ZERO

func center(id:String)->Vector2:
    return scene.touch_layout.point(id,base_point(id))

func jump_center():return center("jump")
func camera_center():return center("camera")
func eye_center():return center("eye")
func shoulder_center():return center("shoulder")
func home_center():return center("stick")

func stick_origin(pos:Vector2)->Vector2:
    var home=home_center()
    var scale_factor=scene.touch_layout.factor("stick")
    # The default stick floats under the first left-side touch. A customised
    # stick stays at its chosen position, freeing either side for camera drags.
    if home.is_equal_approx(base_point("stick")) and is_equal_approx(scale_factor,1.):
        return pos if pos.x<size.x*.45 else Vector2.INF
    return home if pos.distance_to(home)<=STICK_RADIUS*scale_factor else Vector2.INF

func sprint_center(c:Vector2)->Vector2:
    return c+Vector2.UP*pilot.LOCK_DISTANCE*scene.touch_layout.factor("stick")

func hit(pos:Vector2,id:String,radius:float)->bool:
    return pos.distance_to(center(id))<radius*scene.touch_layout.factor(id)

func handle(e):
    if e is InputEventScreenTouch:
        if e.canceled or not e.pressed:return taps.erase(e.index)
        if hit(e.position,"camera",54.):
            scene.switch_mode()
        elif not pilot.follow_on:return false
        elif pilot.left_id==-1 and e.position.distance_to(sprint_center(home_center()))<SPRINT_RADIUS*scene.touch_layout.factor("stick"):
            pilot.auto_run=not pilot.auto_run
            pilot.stick=Vector2.UP if pilot.auto_run else Vector2.ZERO
        elif hit(e.position,"jump",79.):
            pilot.jump()
        elif hit(e.position,"shoulder",56.):
            pilot.right=not pilot.right
        elif hit(e.position,"eye",61.):
            if pilot.eye_id==-1:pilot.eye_id=e.index
            # The pilot owns drag and release, even if this finger leaves the button.
            return true
        else:return false
        taps[e.index]=true
        return true
    if e is InputEventScreenDrag:return taps.has(e.index)
    return false

func rim(p,r,col,down=false):
    draw_circle(p,r,Color("#0818299e") if not down else Color("#132738d9"),true,-1.,true)
    draw_arc(p,r,0.,TAU,64,col,2.1,true)

func chevron(c,r,col):
    draw_polyline(PackedVector2Array([c+Vector2(-r,r*.48),c+Vector2(0,-r*.48),c+Vector2(r,r*.48)]),col,4.,true)

func joystick():
    var active=pilot.left_id>=0
    var c=pilot.origin if active else home_center()
    scene.touch_layout.begin_draw(self,"stick",c)
    var locked=pilot.auto_run
    var accent=GOLD if locked else WHITE
    draw_circle(c,98.,Color("#08182956"),true,-1.,true)
    draw_arc(c,98.,0.,TAU,72,GOLD if locked else DIM,2.,true)
    for i in 4:
        var d=Vector2.UP.rotated(i*PI*.5)
        draw_line(c+d*82.,c+d*94.,DIM,3.,true)
    var mark=c+Vector2.UP*pilot.LOCK_DISTANCE
    if sprint_center(c).y>=SPRINT_RADIUS*scene.touch_layout.factor("stick"):
        rim(mark,39.,GOLD if locked else DIM,locked)
        if locked:
            draw_arc(mark+Vector2.UP*4.,10.,PI,TAU,19,GOLD,4.,true)
            draw_rect(Rect2(mark-Vector2(15,4),Vector2(30,21)),GOLD)
            draw_circle(mark+Vector2(0,5),3.7,Color("#273950"))
        else:
            chevron(mark+Vector2.UP*8,15,WHITE)
            chevron(mark+Vector2.DOWN*6,15,WHITE)
    var grip=c+pilot.stick*74.
    draw_circle(grip,37.,Color("#09183283"),true,-1.,true)
    draw_circle(grip,33.,Color(accent,.70 if active or locked else .34),true,-1.,true)
    draw_arc(grip,33.,0.,TAU,48,accent,2.4,true)
    scene.touch_layout.end_draw(self)

func _draw():
    if not pilot or (pilot.follow_on and scene.matchplay.done()):return
    var c=camera_center()
    scene.touch_layout.begin_draw(self,"camera",c)
    rim(c,36,DIM)
    draw_rect(Rect2(c-Vector2(15,10),Vector2(30,21)),WHITE,false,2.7,true)
    draw_arc(c,5.5,0.,TAU,24,WHITE,2.4,true)
    draw_line(c-Vector2(7,14),c+Vector2(7,-14),WHITE,3.,true)
    scene.touch_layout.end_draw(self)
    if not pilot.follow_on:return
    joystick()
    c=jump_center()
    scene.touch_layout.begin_draw(self,"jump",c)
    rim(c,65.,GOLD if pilot.rise>0. else DIM)
    chevron(c+Vector2.UP*11.,21.,WHITE)
    draw_line(c-Vector2(0,18),c+Vector2(0,16),WHITE,5.,true)
    draw_line(c-Vector2(17,-25),c+Vector2(17,25),WHITE,3.,true)
    scene.touch_layout.end_draw(self)
    c=eye_center()
    scene.touch_layout.begin_draw(self,"eye",c)
    var held=pilot.eye_id!=-1
    rim(c,45.,GOLD if held else DIM,held)
    for side in [-1,1]:
        var contour=PackedVector2Array()
        for i in 17:
            contour.append(c+Vector2(i*2.85-22.8,sin(PI*i/16.)*side*13.8))
        draw_polyline(contour,WHITE,3.2,true)
    draw_circle(c,8.,GOLD if held else WHITE,true,-1.,true)
    scene.touch_layout.end_draw(self)
    c=shoulder_center()
    scene.touch_layout.begin_draw(self,"shoulder",c)
    rim(c,42.,DIM)
    var sign_x=1 if pilot.right else -1
    draw_circle(c+Vector2(-7*sign_x,-9),8.,WHITE,true,-1.,true)
    draw_arc(c+Vector2(-7*sign_x,17),13.,PI,TAU,28,WHITE,4.,true)
    draw_line(c+Vector2(6*sign_x,-1),c+Vector2(25*sign_x,-1),WHITE,3.3,true)
    draw_polyline(PackedVector2Array([c+Vector2(16*sign_x,-10),c+Vector2(25*sign_x,-1),c+Vector2(16*sign_x,8)]),WHITE,3.,true)
    scene.touch_layout.end_draw(self)
