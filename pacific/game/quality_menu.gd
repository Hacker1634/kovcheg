extends Control
## The street owns simulation time. This overlay only owns its input and display.
const PANEL=Vector2(700,508)
const CLOSE=Rect2(606,20,66,64)
const BALANCED=Rect2(32,153,311,78)
const HIGH=Rect2(357,153,311,78)
const COUNTER=Rect2(32,306,311,78)
const LAYOUT=Rect2(357,306,311,78)
const EXIT=Rect2(32,397,272,81)
const RESUME=Rect2(318,397,350,81)
const INK=Color("#081728")
const TEXT=Color("#f8fcff")
const DIM=Color("#c1d3df")
const MINT=Color("#69f4c8")
const GOLD=Color("#ffc457")
const TRIM=Color("#ffffff25")
const HOT=Color("#355169")
var street
var hud
var opened=false
var touches={}
var mouse_down=false
var recapture=false
var hover=Vector2.INF
var closed_at=-1000
var close_position=Vector2.INF

func setup(world):
    street=world
    hud=world.matchplay.hud
    mouse_filter=Control.MOUSE_FILTER_IGNORE
    set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
    z_index=60
    resized.connect(queue_redraw)
    queue_redraw()

func button_rect()->Rect2:
    var side=86. if street.mobile else 62.
    var left=hud.radar.position.x if hud.is_inside_tree() else size.x-320.
    return Rect2(left-side-18.,hud.pad.y,side,side)

func panel_scale()->float:
    var safe=size-hud.pad*2.
    return clampf(minf(safe.x/PANEL.x,safe.y/PANEL.y),.1,1.27 if street.mobile else 1.)

func origin()->Vector2:
    return ((size-PANEL*panel_scale())*.5).round()

func _notification(what):
    if what==NOTIFICATION_APPLICATION_FOCUS_OUT:
        touches.clear()
        mouse_down=false
        recapture=false
        hover=Vector2.INF
        queue_redraw()

func set_open(value:bool):
    if value==opened:return
    opened=value
    hover=Vector2.INF
    if opened:
        recapture=Input.mouse_mode==Input.MOUSE_MODE_CAPTURED and street.pilot.follow_on and not street.mobile
        Input.mouse_mode=Input.MOUSE_MODE_VISIBLE
        street.mouse_look=false
        street.stick=Vector2.ZERO
        street.velocity=Vector2.ZERO
        street.touch_left=-1
        street.touch_right=-1
        if street.gestures:street.gestures.taps.clear()
        if street.pilot.available:
            street.pilot.clear_input()
            street.matchplay.arena.stop_input()
            street.selector._reset_input()
            hud.taps.clear()
            hud.duel.owned.clear()
            hud.duel.mouse_owned=false
            hud.bag.taps.clear()
            hud.bag.mouse_down=false
    elif recapture:
        Input.mouse_mode=Input.MOUSE_MODE_CAPTURED
    queue_redraw()

func _quality(high:bool):
    if street.high_quality!=high:
        street.set_quality(high)
        queue_redraw()

func _exit_game():
    if street.web:
        for kind in ["AudioStreamPlayer","AudioStreamPlayer3D"]:
            for audio in street.find_children("*",kind,true,false):
                if audio.playing:audio.stop()
    get_tree().quit()

func _counter_rect()->Rect2:
    return COUNTER if street.mobile else COUNTER.merge(LAYOUT)

func _press(pos:Vector2):
    if not opened:
        set_open(true)
        return
    var p=(pos-origin())/panel_scale()
    if CLOSE.has_point(p) or RESUME.has_point(p):
        closed_at=Time.get_ticks_msec()
        close_position=pos
        set_open(false)
    elif BALANCED.has_point(p):_quality(false)
    elif HIGH.has_point(p):_quality(true)
    elif street.mobile and LAYOUT.has_point(p):
        # The editor receives the release of the contact that opened it.
        touches.clear()
        mouse_down=false
        hover=Vector2.INF
        street.touch_layout.begin_edit()
        queue_redraw()
    elif _counter_rect().has_point(p):
        street.meter.visible=not street.meter.visible
        queue_redraw()
    elif EXIT.has_point(p):_exit_game()

func _repeat(pos:Vector2)->bool:
    # A second tap on Continue must not reach gameplay underneath the panel.
    return not opened and Time.get_ticks_msec()-closed_at<260 and pos.distance_squared_to(close_position)<42.*42.

func handle(e:InputEvent)->bool:
    if not street:return false
    if street.touch_layout.editing:
        street.touch_layout.handle(e)
        if not street.touch_layout.editing:queue_redraw()
        return true
    if not is_visible_in_tree():return false
    if e is InputEventKey:
        var k=e.physical_keycode if e.physical_keycode else e.keycode
        if k==KEY_ESCAPE:
            if not opened and hud.bag.opened:return false
            if e.pressed and not e.echo:set_open(not opened)
            return true
        if not opened:return false
        if e.pressed and not e.echo:
            match k:
                KEY_ENTER,KEY_KP_ENTER:set_open(false)
                KEY_LEFT:_quality(false)
                KEY_RIGHT:_quality(true)
                KEY_F3:
                    street.meter.visible=not street.meter.visible
                    queue_redraw()
        return true
    # One physical contact can also produce a synthetic mouse/touch pair.
    if e.device==InputEvent.DEVICE_ID_EMULATION:
        if e is InputEventMouseButton or e is InputEventScreenTouch:
            if button_rect().has_point(e.position) or _repeat(e.position):return true
        return opened or not touches.is_empty() or mouse_down
    if e is InputEventScreenTouch:
        if e.canceled or not e.pressed:return touches.erase(e.index) or opened
        if _repeat(e.position):
            touches[e.index]=true
            return true
        if not opened and not button_rect().has_point(e.position):return false
        var primary=touches.is_empty() and not mouse_down
        touches[e.index]=true
        if primary:_press(e.position)
        return true
    if e is InputEventScreenDrag:return opened or touches.has(e.index)
    if e is InputEventMouseButton and e.button_index==MOUSE_BUTTON_LEFT:
        if not e.pressed:
            var consumed=mouse_down or opened
            mouse_down=false
            return consumed
        if _repeat(e.position) or (e.double_click and not opened and Time.get_ticks_msec()-closed_at<260):
            mouse_down=true
            return true
        if not opened and (Input.mouse_mode==Input.MOUSE_MODE_CAPTURED or not button_rect().has_point(e.position)):
            return false
        if not mouse_down and touches.is_empty():
            mouse_down=true
            _press(e.position)
        return true
    if e is InputEventMouseMotion:
        var next=e.position if Input.mouse_mode!=Input.MOUSE_MODE_CAPTURED else Vector2.INF
        if opened or button_rect().has_point(next)!=button_rect().has_point(hover):
            hover=next
            queue_redraw()
        return opened or mouse_down
    return opened

func plate(rect:Rect2,color:Color,r:int):
    hud.plate(rect,color,r,self)

func label(p:Vector2,s:String,points:int,col:Color,bold=true,center=false):
    hud.label_at(p,s,points,col,bold,center,self)

func _pause_icon(c:Vector2,r:float,col:Color):
    for sign_x in [-1.,1.]:
        var p=c+Vector2(r*.52*sign_x,0.)
        draw_line(p-Vector2(0,r),p+Vector2(0,r),col,r*.51,true)

func _option(rect:Rect2,high:bool,p:Vector2):
    var selected=street.high_quality==high
    var fill=MINT if selected else TRIM
    if rect.has_point(p):fill=MINT.lightened(.15) if selected else HOT
    plate(rect,fill,13)
    var c=rect.get_center()
    var col=INK if selected else TEXT
    for i in 3:
        var base=c+Vector2(-85+i*10,12)
        var tint=col if high or i<2 else Color(col,.25)
        draw_line(base,base-Vector2(0,10+8*i),tint,6.,true)
    label(c+Vector2(24,0),"Высокая" if high else "Баланс",26,col,true,true)

func _draw():
    if not street or street.touch_layout.editing:return
    if not opened:
        var button=button_rect()
        var hot=button.has_point(hover)
        plate(button,HOT if hot else hud.GLASS,15)
        _pause_icon(button.get_center(),button.size.x*.205,MINT if hot else TEXT)
        return
    draw_rect(Rect2(Vector2.ZERO,size),Color("#030b18ac"))
    draw_set_transform(origin(),0.,Vector2.ONE*panel_scale())
    var p=(hover-origin())/panel_scale()
    plate(Rect2(Vector2(-1,-1),PANEL+Vector2(2,2)),Color("#7895ac"),22)
    plate(Rect2(Vector2.ZERO,PANEL),Color("#09192bf9"),21)
    _pause_icon(Vector2(51,52),15.,GOLD)
    label(Vector2(87,51),"Пауза",37,TEXT)
    if not street.mobile:label(Vector2(554,52),"Esc",19,DIM,false)
    plate(CLOSE,HOT if CLOSE.has_point(p) else TRIM,12)
    for s in [-1.,1.]:
        var v=Vector2(10,10*s)
        draw_line(CLOSE.get_center()-v,CLOSE.get_center()+v,TEXT,3.3,true)
    draw_line(Vector2(32,102),Vector2(668,102),TRIM,1.5)
    label(Vector2(33,127),"Графика",23,TEXT)
    _option(BALANCED,false,p)
    _option(HIGH,true,p)
    label(Vector2(34,259),"Высокая графика добавляет тени, повышает разрешение",20,DIM,false)
    label(Vector2(34,286),"и дальность прорисовки. FPS может снизиться.",20,DIM,false)
    if _counter_rect().has_point(p):plate(_counter_rect(),TRIM,11)
    var c=Vector2(55,345)
    var checked=street.meter.visible
    plate(Rect2(c-Vector2(16,16),Vector2(32,32)),MINT if checked else DIM,7)
    if checked:
        draw_polyline(PackedVector2Array([c+Vector2(-9,0),c+Vector2(-2,7),c+Vector2(10,-8)]),INK,3.7,true)
    else:
        plate(Rect2(c-Vector2(14,14),Vector2(28,28)),INK,5)
    label(Vector2(90,345),"Показывать FPS",23,TEXT,false)
    if street.mobile:
        plate(LAYOUT,HOT if LAYOUT.has_point(p) else TRIM,13)
        var icon=LAYOUT.get_center()-Vector2(92,0)
        for i in 3:
            var start=icon+Vector2(-13,(i-1)*11)
            draw_line(start,start+Vector2(26,0),MINT,2.4,true)
            draw_circle(start+Vector2(18 if i==1 else 8,0),4.,MINT,true,-1.,true)
        label(LAYOUT.get_center()+Vector2(20,0),"Раскладка",24,TEXT,true,true)
    plate(EXIT,HOT if EXIT.has_point(p) else TRIM,13)
    label(EXIT.get_center(),"В меню игр" if street.web else "Выйти",24,TEXT,true,true)
    plate(RESUME,MINT.lightened(.15) if RESUME.has_point(p) else MINT,13)
    c=RESUME.get_center()
    draw_colored_polygon(PackedVector2Array([c+Vector2(-112,-13),c+Vector2(-112,13),c+Vector2(-91,0)]),INK)
    label(c+Vector2(18,0),"Продолжить",26,INK,true,true)
