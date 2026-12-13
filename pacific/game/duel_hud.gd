extends Control
## Touch ownership is local to the two actions. The movement stick and view
## keep receiving their own contacts while the player uses either button.
var ui
var g
var hero
var mobile=false
var owned={}
var window_text=""
var mouse_owned=false
const RIM=Color("#f6fbff98")
const RED=Color("#ff594c")

func setup(parent):
    ui=parent
    g=ui.matchplay
    hero=ui.hero
    mobile=ui.mobile
    mouse_filter=Control.MOUSE_FILTER_IGNORE
    set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)

func usable()->bool:
    return ui!=null and ui.visible and hero.follow_on and not hero.trial and not g.done() and not ui.bag.opened

func _process(_dt):
    if not ui:return
    visible=usable()
    if not visible:
        owned.clear()
        mouse_owned=false
        return
    window_text="" if g.windows.vaulting or g.melee.active else g.windows.prompt()
    queue_redraw()

func _notification(what):
    if what==NOTIFICATION_APPLICATION_FOCUS_OUT:
        owned.clear()
        mouse_owned=false

func base_point(id:String)->Vector2:
    if id=="fist":return size-Vector2(323,496)
    return Vector2.ZERO

func fist_center()->Vector2:
    if mobile:return g.street.touch_layout.point("fist",base_point("fist"))
    return size-ui.pad-Vector2(51,48)

func window_rect()->Rect2:
    var dims=Vector2(299,76) if mobile else Vector2(308,56)
    var center=Vector2(size.x*.5,size.y*.5+(129. if mobile else 107.))
    return Rect2((center-dims*.5).round(),dims)

func press(p:Vector2)->bool:
    if p.distance_to(fist_center())<=(66.*g.street.touch_layout.factor("fist") if mobile else 45.):
        g.melee.swing()
        return true
    if not window_text.is_empty() and window_rect().has_point(p):
        if window_text.begins_with("Прыгнуть"):hero.jump()
        else:g.melee.swing()
        return true
    return false

func handle(e)->bool:
    if e is InputEventScreenTouch and (not e.pressed or e.canceled):return owned.erase(e.index)
    if e is InputEventScreenDrag:return owned.has(e.index)
    if e is InputEventMouseButton and not e.pressed and e.button_index==MOUSE_BUTTON_LEFT and mouse_owned:
        mouse_owned=false
        return true
    if not usable() or g.windows.vaulting:return false
    if e is InputEventKey and (e.physical_keycode if e.physical_keycode else e.keycode)==KEY_G:
        if e.pressed and not e.echo:g.melee.swing()
        return true
    if e is InputEventScreenTouch and press(e.position):
        owned[e.index]=true
        return true
    if e is InputEventMouseButton and e.pressed and e.button_index==MOUSE_BUTTON_LEFT:
        if e.device==InputEvent.DEVICE_ID_EMULATION:return not owned.is_empty()
        if Input.mouse_mode==Input.MOUSE_MODE_CAPTURED:
            if g.arena.active>=0:return false
            g.melee.swing()
        elif not press(e.position):return false
        mouse_owned=true
        return true
    return false

func fist(c:Vector2):
    var down=g.melee.active
    var tint=ui.GOLD if down else ui.LETTER
    var r=55. if mobile else 38.
    if mobile:g.street.touch_layout.begin_draw(self,"fist",c)
    draw_circle(c,r,Color("#102439df") if down else Color("#081829ae"),true,-1.,true)
    draw_arc(c,r,0.,TAU,64,ui.GOLD if down else RIM,2.,true)
    var k=(1.03 if mobile else .78)*(.92 if down else 1.)
    # draw_set_transform replaces the canvas transform for the rotated glyph.
    if mobile:k*=g.street.touch_layout.factor("fist")
    draw_set_transform(c,-.18,Vector2.ONE*k)
    # Separate knuckles, folded thumb and a short cuff.
    for i in 4:
        var top=[-15.,-20.,-18.,-13.][i]
        ui.plate(Rect2(-19.+i*10.,top,8.2,2.-top),tint,4,self)
    ui.plate(Rect2(-19.,4.,38.,9.),tint,4,self)
    ui.plate(Rect2(-14.,10.,28.,8.),tint,3,self)
    ui.plate(Rect2(-14.,20.,28.,5.),tint,2,self)
    draw_polyline(PackedVector2Array([Vector2(-13,10),Vector2(-23,-2),Vector2(-16,-7),Vector2(-5,0)]),ui.INK,11.,true)
    draw_polyline(PackedVector2Array([Vector2(-13,10),Vector2(-23,-2),Vector2(-16,-7),Vector2(-5,0)]),tint,6.,true)
    if mobile:
        g.street.touch_layout.end_draw(self)
    else:
        draw_set_transform(Vector2.ZERO,0.,Vector2.ONE)
        ui.plate(Rect2(c+Vector2(-17,-54),Vector2(34,28)),ui.GLASS,6,self)
        ui.label_at(c-Vector2(0,40),"G",17,tint,true,true,self)

func window_hint():
    var vault=window_text.begins_with("Прыгнуть")
    var r=window_rect()
    var c=r.get_center()
    var tint=ui.MINT if vault else ui.GOLD
    ui.plate(r,ui.GLASS,12,self)
    if mobile:
        var p=c-Vector2(110,0)
        draw_rect(Rect2(p-Vector2(16,19),Vector2(32,38)),tint,false,2.4,true)
        draw_line(p+Vector2(-21,20),p+Vector2(21,20),tint,3.,true)
        var path=PackedVector2Array([p+Vector2(-8,9),p+Vector2(-8,-4),p+Vector2(7,-4)]) if vault else PackedVector2Array([p+Vector2(4,-17),p+Vector2(-6,1),p+Vector2(5,-1),p+Vector2(-4,17)])
        draw_polyline(path,tint,3.,true)
        if vault:
            draw_polyline(PackedVector2Array([p+Vector2(0,-11),p+Vector2(7,-4),p+Vector2(0,3)]),tint,3.,true)
            var jump_scale=g.street.touch_layout.factor("jump")
            draw_arc(g.street.gestures.jump_center(),69.*jump_scale,0.,TAU,64,tint,3.*jump_scale,true)
        ui.label_at(c+Vector2(23,0),window_text,23,ui.LETTER,true,true,self)
    else:
        ui.plate(Rect2(c-Vector2(141,17),Vector2(87,34)),Color("#ffffff24"),7,self)
        ui.label_at(c-Vector2(97,0),"Пробел" if vault else "G",17,tint,true,true,self)
        ui.label_at(c+Vector2(46,0),window_text,19,ui.LETTER,true,true,self)

func health_bars():
    var cam=hero.cam
    # A bot can have a clear line of sight to the player and still be hidden
    # by the player's shoulders in the offset camera.
    var feet=hero.actor.global_position
    var torso=feet+Vector3.UP*1.35
    var cover=Rect2()
    if not cam.is_position_behind(torso):
        var shoulder=cam.unproject_position(torso)
        var half=shoulder.distance_to(cam.unproject_position(torso+cam.global_basis.x*.32))
        var top=cam.unproject_position(feet+Vector3.UP*1.9)
        cover=Rect2(shoulder.x-half-26.,top.y,half*2.+52.,maxf(0.,cam.unproject_position(feet).y-top.y))
    for bot in g.bots.units:
        if not bot.alive or not bot.show_bar:continue
        var head=bot.actor.global_position+Vector3.UP*2.08
        if cam.is_position_behind(head):continue
        var p=cam.unproject_position(head).round()
        if cover.has_point(p):continue
        if p.x<67. or p.x>size.x-67. or p.y<24. or p.y>size.y-24.:continue
        var w=108. if mobile else 91.
        var bar=Rect2(p-Vector2(w*.5,4.),Vector2(w,8.))
        var shielded=bot.shield>0.
        ui.plate(Rect2(bar.position-Vector2(3,10 if shielded else 3),Vector2(w+6,21 if shielded else 14)),ui.GLASS,5,self)
        ui.plate(bar,Color("#ffffff27"),2,self)
        bar.size.x=w*clampf(bot.hp*.01,0.,1.)
        if bar.size.x>0.:
            ui.plate(bar,ui.LETTER if bot.hurt>.06 else ui.CORAL,2,self)
        if shielded:
            bar.position.y-=7.
            bar.size=Vector2(w*clampf(bot.shield*.01,0.,1.),4.)
            ui.plate(bar,ui.CYAN,2,self)

func damage_arc(c:Vector2):
    var dir=(g.bots.hit_from-hero.at).rotated(hero.camera_yaw())
    var angle=dir.angle()
    var power=smoothstep(0.,.26,g.bots.hit_time)
    var radius=75. if mobile else 68.
    for i in 16:
        var fade=sin((i+.5)*PI/16.)
        var t=angle+(i-8)*.064
        draw_arc(c,radius,t,t+.067,3,Color(RED,power*fade),3.+8.*fade,true)
    var tip=c+Vector2.from_angle(angle)*(radius+16.)
    var axis=Vector2.from_angle(angle)
    var side=axis.orthogonal()*8.
    draw_colored_polygon(PackedVector2Array([tip,tip-axis*12.+side,tip-axis*12.-side]),Color(RED,power))

func _draw():
    if not usable():return
    var center=size*.5
    if g.playing() and g.bots.enabled:
        health_bars()
        if g.bots.hit_time>0.:damage_arc(center)
    if g.contact_time>0.:
        var glow=smoothstep(0.,.16,g.contact_time)
        for i in 4:
            var d=Vector2.UP.rotated(PI*.25+i*PI*.5)
            var b=center+d*(18.+glow*9.)
            draw_line(center+d*11.,b,Color(ui.INK,glow),6.,true)
            draw_line(center+d*11.,b,Color(ui.GOLD,glow),3.,true)
    if g.windows.vaulting:return
    fist(fist_center())
    if not window_text.is_empty():window_hint()
