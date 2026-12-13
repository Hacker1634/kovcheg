extends Control
## The editor and gameplay share the same logical, landscape canvas.
const PATH="user://touch_layout.cfg"
const NAMES={"stick":"Движение","jump":"Прыжок","shoulder":"Плечо","eye":"Обзор",
    "camera":"Камера","primary":"Огонь","secondary":"Огонь Л","aim":"Прицел","fist":"Удар",
    "loot":"Подбор","bag":"Рюкзак","med":"Аптечка","slots":"Оружие"}
const RADII={"stick":98.,"jump":65.,"shoulder":42.,"eye":45.,"camera":36.,
    "primary":71.,"secondary":56.,"aim":49.,"fist":55.,"loot":73.}
const PANELS={"slots":Vector2(486,94),"bag":Vector2(82,82),"med":Vector2(115,82)}
const BG=Color("#081728f2")
const MINT=Color("#71f7cd")
const TEXT=Color("#f8fcff")
const DIM=Color("#ccddee")
const TRIM=Color("#456276")
const CORAL=Color("#ff9072")
var street
var hud
var editing=false
var selected="stick"
var centers={}
var scales={}
var saved_centers={}
var saved_scales={}
var drag=-1
var anchor=Vector2.ZERO
var old_pos
var warning=""
var layers=[]

func setup(world):
    street=world
    hud=world.matchplay.hud
    mouse_filter=Control.MOUSE_FILTER_IGNORE
    set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
    z_index=85
    resized.connect(queue_redraw)
    hide()
    if street.bench or "--web-test" in OS.get_cmdline_user_args():return
    var cfg=ConfigFile.new()
    if cfg.load(PATH)!=OK:return
    for id in NAMES:
        var p=cfg.get_value("positions",id,null)
        if p is Vector2 and p.is_finite():centers[id]=p.clamp(Vector2.ZERO,Vector2.ONE)
        var k=cfg.get_value("sizes",id,1.)
        if (k is float or k is int) and is_finite(k):scales[id]=clampf(k,.75,1.4)

func factor(id:String)->float:
    return scales.get(id,1.)

func half_size(id):
    if PANELS.has(id):return PANELS[id]*.5*factor(id)
    return Vector2.ONE*(RADII[id]+10.)*factor(id)

func limit_pos(id,p):
    var margin=half_size(id)+Vector2(18,18)
    var lower=margin
    if id=="stick":lower.y=217.*factor(id)+14.
    return p.clamp(lower,size-margin)

func point(id:String,fallback:Vector2)->Vector2:
    if not centers.has(id) or size.x<=0.:return fallback
    return limit_pos(id,centers[id]*size)

func begin_draw(canvas,id,p):
    var k=factor(id)
    canvas.draw_set_transform(p*(1.-k),0.,Vector2.ONE*k)

func end_draw(canvas):
    canvas.draw_set_transform(Vector2.ZERO,0.,Vector2.ONE)

func center(id):
    var home
    match id:
        "primary","secondary","aim","slots":home=hud.pulse.base_point(id)
        "fist":home=hud.duel.base_point(id)
        "eye":home=Vector2(size.x-110,210)
        "med":home=Vector2(hud.pad.x+360.5,size.y-hud.pad.y-41.)
        "bag":home=Vector2(hud.pad.x+472.,size.y-hud.pad.y-41.)
        "loot":home=size-Vector2(362,335)
        _:home=street.gestures.base_point(id)
    return point(id,home)

func begin_edit():
    if editing or not street.mobile:return
    saved_centers=centers.duplicate()
    saved_scales=scales.duplicate()
    drag=-1
    warning=""
    editing=true
    for layer in [hud,street.gestures,street.selector,street.meter]:
        layers.append([layer,layer.modulate])
        layer.modulate=Color.TRANSPARENT
    street.quality_menu.queue_redraw()
    show()
    queue_redraw()

func finish_edit(commit):
    if commit and not street.bench and not "--web-test" in OS.get_cmdline_user_args():
        var cfg=ConfigFile.new()
        cfg.set_value("layout","version",1)
        for id in centers:cfg.set_value("positions",id,centers[id])
        for id in scales:cfg.set_value("sizes",id,scales[id])
        if cfg.save(PATH)!=OK:
            warning="Не удалось сохранить раскладку"
            queue_redraw()
            return
    if not commit:
        centers=saved_centers
        scales=saved_scales
    for layer in layers:
        layer[0].modulate=layer[1]
        layer[0].queue_redraw()
    layers.clear()
    hud.bag.queue_redraw()
    editing=false
    drag=-1
    hide()
    street.quality_menu.queue_redraw()

func toolbar():
    return Rect2(roundf(size.x*.5-484.),22.,968.,140.)

func actions():
    var p=toolbar().position
    return {"minus":Rect2(p+Vector2(222,14),Vector2(74,70)),
        "plus":Rect2(p+Vector2(396,14),Vector2(74,70)),
        "reset":Rect2(p+Vector2(490,14),Vector2(134,70)),
        "cancel":Rect2(p+Vector2(636,14),Vector2(134,70)),
        "save":Rect2(p+Vector2(782,14),Vector2(170,70))}

func conflict():
    var c=center(selected)
    var r=half_size(selected)
    var rect=Rect2(c-r,2.*r)
    if toolbar().grow(5.).has_point(c) or street.quality_menu.button_rect().grow(15.).has_point(c):
        return true
    if hud.radar.get_rect().has_point(c) or Rect2(hud.pad,Vector2(414,168)).has_point(c):return true
    if Rect2(Vector2(hud.pad.x,size.y-hud.pad.y-82),Vector2(290,82)).has_point(c):return true
    for id in NAMES:
        if id==selected:continue
        var p=center(id)
        var h=half_size(id)
        if PANELS.has(id) or PANELS.has(selected):
            if rect.grow(-6.).intersects(Rect2(p-h,h*2.).grow(-6.)):return true
        elif c.distance_to(p)<r.x+h.x-12.:return true
        var mark=center("stick")-Vector2(0,165.)*factor("stick")
        if id=="stick" and c.distance_to(mark)<r.x+40.*factor("stick"):return true
        if selected=="stick" and p.distance_to(mark)<h.x+40.*factor("stick"):return true
    return false

func restore(id,old):
    if old==null:centers.erase(id)
    else:centers[id]=old

func resize_button(delta):
    var k=factor(selected)
    var c=center(selected)
    var before=centers.get(selected)
    scales[selected]=clampf(snappedf(k+delta,.05),.75,1.40)
    centers[selected]=limit_pos(selected,c)/size
    if conflict():
        scales[selected]=k
        restore(selected,before)
        warning="Сначала освободите место для кнопки"
    queue_redraw()

func press(pos,id):
    if drag!=-1:return
    warning=""
    var controls=actions()
    for key in controls:
        if not controls[key].has_point(pos):continue
        match key:
            "minus":resize_button(-.05)
            "plus":resize_button(.05)
            "cancel":finish_edit(false)
            "save":finish_edit(true)
            "reset":
                centers.clear()
                scales.clear()
                queue_redraw()
        return
    for key in NAMES:
        var c=center(key)
        var r=half_size(key).max(Vector2(50,50))
        if not Rect2(c-r,2.*r).has_point(pos):continue
        selected=key
        anchor=pos-c
        old_pos=centers.get(key)
        drag=id
        break
    queue_redraw()

func move_button(pos,id):
    if id!=drag:return
    centers[selected]=limit_pos(selected,pos-anchor)/size
    queue_redraw()

func release(id,canceled=false):
    if id!=drag:return
    if canceled or conflict():
        restore(selected,old_pos)
        if not canceled:warning="Кнопки пересекаются. Выберите свободное место"
    drag=-1
    queue_redraw()

func _notification(what):
    if what==NOTIFICATION_APPLICATION_FOCUS_OUT and editing and drag!=-1:release(drag,true)

func handle(e):
    if e is InputEventKey and e.pressed and not e.echo:
        if e.keycode==KEY_ESCAPE:finish_edit(false)
        elif e.keycode==KEY_ENTER:finish_edit(true)
    if e.device==InputEvent.DEVICE_ID_EMULATION:return true
    if e is InputEventScreenTouch:
        if e.pressed and not e.canceled:press(e.position,e.index)
        else:release(e.index,e.canceled)
    elif e is InputEventScreenDrag:move_button(e.position,e.index)
    elif e is InputEventMouseButton and e.button_index==MOUSE_BUTTON_LEFT:
        if e.pressed:press(e.position,-2)
        else:release(-2)
    elif e is InputEventMouseMotion and drag==-2:move_button(e.position,-2)
    return true

func label(p,s,n,col=TEXT):
    hud.label_at(p,s,n,col,true,true,self)

func draw_control(id):
    var chosen=selected==id
    var c=center(id)
    var accent=(CORAL if drag!=-1 and conflict() else MINT) if chosen else TEXT
    var fill=Color("#143d47f5") if chosen else Color("#091c2bcb")
    begin_draw(self,id,c)
    if PANELS.has(id):
        var rect=Rect2(c-PANELS[id]*.5,PANELS[id])
        hud.plate(rect,accent if chosen else TRIM,15,self)
        hud.plate(rect.grow(-3.),fill,13,self)
        if id=="slots":
            draw_line(c-Vector2(0,31),c+Vector2(0,31),TRIM,2,true)
            for i in 2:
                var pos=c+Vector2(242*i-121,0)
                draw_texture_rect(hud.bag.icons[i],Rect2(pos-Vector2(98,19),Vector2(98,38)),false)
                label(pos+Vector2(54,0),hud.matchplay.arena.NAMES[i],23,accent)
        else:label(c,NAMES[id],19 if id=="med" else 17,accent)
    else:
        var r=RADII[id]
        draw_circle(c,r,fill,true,-1.,true)
        draw_arc(c,r,0.,TAU,64,accent,4. if chosen else 2.,true)
        label(c,NAMES[id],clampi(int(r*.37),16,24),accent)
        if id=="stick":
            var p=c-Vector2(0,165.)
            draw_circle(p,39.,fill,true,-1.,true)
            draw_arc(p,39.,0.,TAU,48,accent,2.,true)
            label(p,"Бег",21,accent)
    end_draw(self)

func _draw():
    if not editing:return
    draw_rect(Rect2(Vector2.ZERO,size),Color("#02101e85"))
    var radar=hud.radar.get_rect()
    hud.plate(radar,Color("#08172899"),16,self)
    label(radar.get_center(),"Карта",23,DIM)
    for id in NAMES:
        if id!=selected:draw_control(id)
    draw_control(selected)
    var bar=toolbar()
    hud.plate(bar,BG,17,self)
    var pos=bar.position
    label(pos+Vector2(112,49),NAMES[selected],27)
    label(pos+Vector2(346,49),"%d%%"%roundi(factor(selected)*100.),24,MINT)
    var controls=actions()
    var words={"minus":"−","plus":"+","reset":"Сброс","cancel":"Отмена","save":"Сохранить"}
    for key in controls:
        var rect=controls[key]
        hud.plate(rect,MINT if key=="save" else Color("#253e54"),12,self)
        label(rect.get_center(),words[key],34 if key in ["plus","minus"] else 23,BG if key=="save" else TEXT)
    label(pos+Vector2(484,111),warning if warning else "Перетащите кнопку или измените её размер с помощью − и +",21,CORAL if warning else DIM)
