extends Control
## The overlay owns input until dismissed. Inventory values stay with the match.
const PANEL=Vector2(914,574)
const CLOSE=Rect2(829,17,62,60)
const HEAL=Rect2(657,453,224,77)
const INK=Color("#081728")
const TEXT=Color("#f5fbff")
const MUTED=Color("#b7cddd")
const MINT=Color("#69f4c8")
const GOLD=Color("#ffc457")
const BLUE=Color("#61cbff")
const TRIM=Color("#ffffff28")
var ui
var g
var a
var opened=false
var previous_mouse=Input.MOUSE_MODE_VISIBLE
var icons:Array[Texture2D]=[]
var taps={}
var mouse_down=false
var hover=Vector2.INF
var last_state=[]

func setup(parent):
    ui=parent
    g=ui.matchplay
    a=g.arena
    mouse_filter=Control.MOUSE_FILTER_IGNORE
    set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
    for path in ["res://art/reef_icon.png","res://art/gale_icon.png"]:
        icons.append(load(path) if ResourceLoader.exists(path) else null)
    visibility_changed.connect(_check_visibility)
    resized.connect(queue_redraw)
    queue_redraw()

func _check_visibility():
    if not is_visible_in_tree() and opened:set_open(false)

func _exit_tree():
    if opened:Input.mouse_mode=previous_mouse

func _notification(what):
    if what==NOTIFICATION_APPLICATION_FOCUS_OUT:
        taps.clear()
        mouse_down=false
        hover=Vector2.INF

func set_open(value:bool):
    if opened==value:return
    opened=value
    hover=Vector2.INF
    if opened:
        previous_mouse=Input.mouse_mode
        a.stop_input()
        ui.taps.clear()
        if g.street.gestures:g.street.gestures.taps.clear()
        ui.hero.clear_input()
        Input.mouse_mode=Input.MOUSE_MODE_VISIBLE
        z_index=40
    else:
        Input.mouse_mode=previous_mouse
        z_index=0
    queue_redraw()

func _process(_dt):
    if not g:return
    if opened and (not is_visible_in_tree() or g.done()):set_open(false)
    if not is_visible_in_tree():return
    var state=[g.done(),g.playing(),g.count,ui.pad]
    if opened:
        state.append_array([a.active,a.unlocked[0],a.unlocked[1],a.cells[0],a.cells[1],
            a.reserve[0],a.reserve[1],a.fill>0.,g.kits,ceili(g.health),ceili(g.shield)])
    if state!=last_state:
        last_state=state
        queue_redraw()

func button_rect()->Rect2:
    var m=ui.med_default()
    var x=m.end.x+13. if g.playing() or g.count>0 else ui.pad.x
    var w=82. if ui.mobile else 102.
    # Keep clear of the centred equipment bar on narrower screens.
    if x+w>size.x*.5-194.:
        x=m.end.x-w
        m.position.y-=m.size.y+12.
    var rect=Rect2(x,m.position.y,w,m.size.y)
    if not ui.mobile:return rect
    var c=g.street.touch_layout.point("bag",rect.get_center())
    var d=rect.size*g.street.touch_layout.factor("bag")
    return Rect2(c-d*.5,d)

func panel_scale()->float:
    var usable=size-ui.pad*2.
    return minf(1.17 if ui.mobile else 1.,minf(usable.x/PANEL.x,usable.y/PANEL.y))

func origin()->Vector2:
    return ((size-PANEL*panel_scale())*.5).round()

func slot_rect(i:int)->Rect2:
    return Rect2(31+i*434,100,418,320)

func action_rect(i:int)->Rect2:
    return Rect2(49+i*434,345,382,58)

func can_heal()->bool:
    return g.playing() and g.kits>0 and g.health<100.

func can_refill(i:int)->bool:
    return a.active==i and a.fill<=0. and a.cells[i]<a.CAP[i] and a.reserve[i]>0

func press(screen:Vector2)->bool:
    if not opened:
        if not button_rect().has_point(screen):return false
        set_open(true)
        return true
    var p=(screen-origin())/panel_scale()
    if CLOSE.has_point(p) or not Rect2(Vector2.ZERO,PANEL).has_point(p):
        set_open(false)
    elif HEAL.has_point(p):
        if can_heal():g.heal()
    else:
        for i in 2:
            if not slot_rect(i).has_point(p) or not a.unlocked[i]:continue
            if a.active!=i:a.select(i)
            elif action_rect(i).has_point(p) and can_refill(i):a.refill()
    queue_redraw()
    return true

func handle(e)->bool:
    if e is InputEventScreenTouch and (not e.pressed or e.canceled):
        return taps.erase(e.index) or opened
    if e is InputEventScreenDrag:return opened or taps.has(e.index)
    if e is InputEventMouseButton and not e.pressed and e.button_index==MOUSE_BUTTON_LEFT and mouse_down:
        mouse_down=false
        return true
    if not is_visible_in_tree() or g.done():return false
    if e is InputEventKey:
        var k=e.physical_keycode if e.physical_keycode else e.keycode
        if k in [KEY_I,KEY_B]:
            if e.pressed and not e.echo:set_open(not opened)
            return true
        if not opened:return false
        if e.pressed and not e.echo:
            if k==KEY_ESCAPE:set_open(false)
            elif k in [KEY_1,KEY_2]:
                var slot=k-KEY_1
                if a.unlocked[slot] and a.active!=slot:a.select(slot)
            elif k==KEY_H and can_heal():g.heal()
            elif k in [KEY_R,KEY_C] and a.active>=0 and can_refill(a.active):a.refill()
            queue_redraw()
        return true
    if e is InputEventScreenTouch and press(e.position):
        taps[e.index]=true
        return true
    if e is InputEventMouseMotion and opened:
        hover=(e.position-origin())/panel_scale()
        queue_redraw()
    if e is InputEventMouseButton and e.pressed and e.button_index==MOUSE_BUTTON_LEFT:
        if e.device==InputEvent.DEVICE_ID_EMULATION:return opened or not taps.is_empty()
        if Input.mouse_mode!=Input.MOUSE_MODE_CAPTURED and press(e.position):
            mouse_down=true
            return true
    return opened

func plate(rect:Rect2,color:Color,r:int):
    ui.plate(rect,color,r,self)

func label(p:Vector2,s:String,points:int,col:Color,bold=true,center=false):
    ui.label_at(p,s,points,col,bold,center,self)

func backpack(c:Vector2,color:Color):
    draw_arc(c+Vector2(0,-12),7,PI,TAU,18,color,3.,true)
    plate(Rect2(c-Vector2(14,14),Vector2(28,32)),color,8)
    plate(Rect2(c+Vector2(-11,1),Vector2(22,14)),INK,4)
    draw_line(c+Vector2(-6,6),c+Vector2(6,6),color,2.,true)
    for side in [-1,1]:
        plate(Rect2(c+Vector2(side*17-2,-1),Vector2(4,14)),color,2)

func icon(i:int,rect:Rect2,owned:bool):
    var tex=icons[i]
    var col=Color.WHITE if owned else Color("#92a8bf80")
    if tex:
        var dims=tex.get_size()
        dims*=minf(rect.size.x/dims.x,rect.size.y/dims.y)
        var dest=Rect2((rect.get_center()-dims*.5).round(),dims)
        draw_texture_rect(tex,Rect2(dest.position+Vector2(0,5),dims),false,Color("#020a1444"))
        draw_texture_rect(tex,dest,false,col)

func draw_slot(i:int):
    var active=a.active==i
    var owned=a.unlocked[i]
    var tint=a.TINT[i] if owned else MUTED
    var r=slot_rect(i)
    var p=r.position
    var over=owned and r.has_point(hover)
    plate(r,tint if active else (Color("#759bb1") if over else TRIM),15)
    plate(r.grow(-2),Color("#183344") if active else Color("#12273b"),13)
    plate(Rect2(p+Vector2(18,16),Vector2(34,32)),tint if active else TRIM,7)
    label(p+Vector2(35,32),str(i+1),19,INK if active else TEXT,true,true)
    label(p+Vector2(65,32),a.NAMES[i],27,TEXT if owned else MUTED)
    if active:
        label(p+Vector2(343,32),"В РУКАХ",16,tint,true,true)
    elif not owned:
        var lock=p+Vector2(381,33)
        draw_arc(lock+Vector2(0,-2),7,PI,TAU,18,MUTED,2.7,true)
        plate(Rect2(lock+Vector2(-10,-2),Vector2(20,14)),MUTED,3)
    icon(i,Rect2(p+Vector2(39,56),Vector2(340,120)),owned)
    var cap=a.CAP[i]
    var amount=a.cells[i] if owned else 0
    var width=382./cap
    for n in cap:
        plate(Rect2(p+Vector2(18+n*width,186),Vector2(maxf(2.,width-2.),7)),tint if n<amount else TRIM,2)
    label(p+Vector2(19,219),"Патроны",18,MUTED,false)
    label(p+Vector2(114,219),"%d / %d"%[amount,cap] if owned else "—",22,TEXT)
    label(p+Vector2(241,219),"Резерв",19,MUTED,false)
    label(p+Vector2(359,219),str(a.reserve[i]) if owned else "—",22,TEXT,true,true)
    var enabled=owned and (not active or can_refill(i))
    var title="Выбрать" if owned else "Найдите в ящике"
    if active:
        if a.fill>0.:title="Перезарядка…"
        elif amount>=cap:title="Полный магазин"
        elif a.reserve[i]<=0:title="Резерв пуст"
        else:title="Перезарядить"
    var button=action_rect(i)
    plate(button,(tint.lightened(.13) if over else tint) if enabled else Color("#ffffff0f"),10)
    var center=button.get_center()
    if active and enabled and not ui.mobile:
        plate(Rect2(center-Vector2(107,17),Vector2(34,34)),INK,7)
        label(center-Vector2(90,0),"R",19,tint,true,true)
        center.x+=22.
    label(center,title,22,INK if enabled else MUTED,true,true)

func supplies():
    var c=Vector2(66,491)
    plate(Rect2(c-Vector2(32,32),Vector2(64,64)),Color("#153c3e"),13)
    for dim in [Vector2(32,10),Vector2(10,32)]:plate(Rect2(c-dim*.5,dim),MINT,2)
    label(Vector2(116,478),"Аптечки   %d"%g.kits,23,TEXT)
    label(Vector2(116,511),"+50 здоровья",18,MUTED,false)
    for i in 2:
        var amount=g.health if i==0 else g.shield
        var tint=MINT if i==0 else BLUE
        var p=Vector2(325,474+i*34)
        label(p,"Здоровье" if i==0 else "Щит",18,MUTED,false)
        var bar=Rect2(p+Vector2(105,-5),Vector2(137,10))
        plate(bar,TRIM,4)
        bar.size.x*=clampf(amount*.01,0.,1.)
        if bar.size.x>0.:plate(bar,tint,4)
        label(p+Vector2(275,0),str(ceili(amount)),20,tint,true,true)
    var enabled=can_heal()
    var word="Применить" if enabled else ("Нет аптечек" if g.kits==0 else ("В начале круга" if not g.playing() else "Здоровье 100"))
    plate(HEAL,(MINT.lightened(.15) if HEAL.has_point(hover) else MINT) if enabled else TRIM,11)
    label(HEAL.get_center(),word,21,INK if enabled else MUTED,true,true)

func _draw():
    if not g or g.done():return
    if not opened:
        var button=button_rect()
        var c=button.get_center()
        if ui.mobile:
            g.street.touch_layout.begin_draw(self,"bag",c)
            button=Rect2(c-Vector2(41,41),Vector2(82,82))
        plate(button,ui.GLASS,12)
        if not ui.mobile:
            plate(Rect2(c-Vector2(40,16),Vector2(30,32)),TRIM,6)
            label(c-Vector2(25,0),"I",18,TEXT,true,true)
            c.x+=18
        backpack(c,TEXT)
        if ui.mobile:g.street.touch_layout.end_draw(self)
        return
    draw_rect(Rect2(Vector2.ZERO,size),Color("#030b18ad"))
    draw_set_transform(origin(),0.,Vector2.ONE*panel_scale())
    plate(Rect2(Vector2(-1,-1),PANEL+Vector2(2,2)),Color("#7895ac"),21)
    plate(Rect2(Vector2.ZERO,PANEL),Color("#09192bf9"),20)
    backpack(Vector2(52,47),GOLD)
    label(Vector2(89,46),"Инвентарь",34,TEXT)
    label(Vector2(331,48),"Открыто ящиков    %d"%g.count,19,MUTED,false)
    if not ui.mobile:label(Vector2(777,47),"Esc",18,MUTED,false)
    plate(CLOSE,Color("#375069") if CLOSE.has_point(hover) else TRIM,11)
    for s in [-1.,1.]:
        var end=Vector2(10,10*s)
        draw_line(CLOSE.get_center()-end,CLOSE.get_center()+end,TEXT,3.3,true)
    for i in 2:draw_slot(i)
    draw_line(Vector2(32,437),Vector2(882,437),TRIM,1.5)
    supplies()
