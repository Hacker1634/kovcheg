extends Control
var ui
var street
var arena
var hero
var mobile=false
var owned={}
const SLOT=Vector2(236,94)
const GAP=14.
const SLOTS_SIZE=Vector2(SLOT.x*2.+GAP,SLOT.y)
const BUTTONS=["primary","secondary","aim"]

func setup(parent):
    ui=parent
    street=ui.matchplay.street
    arena=ui.matchplay.arena
    hero=ui.hero
    mobile=ui.mobile
    mouse_filter=Control.MOUSE_FILTER_IGNORE
    set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)

func base_point(id:String)->Vector2:
    match id:
        "primary":return Vector2(size.x-157,size.y-367)
        "secondary":return Vector2(124,362)
        "aim":return Vector2(size.x-110,size.y-548)
        "slots":
            # Use the original supply margin, independent of the edited medkit.
            var left=maxf((size.x-SLOTS_SIZE.x)*.5,ui.pad.x+418.+110.)
            return Vector2(roundf(left),size.y-ui.pad.y-SLOTS_SIZE.y)+SLOTS_SIZE*.5
    return Vector2.ZERO

func region(index:int)->Vector2:
    if index<3:
        var id=BUTTONS[index]
        return street.touch_layout.point(id,base_point(id)) if mobile else base_point(id)
    if mobile:
        var current=maxi(0,arena.active)
        return slot_rect(current if index==4 else 1-current).get_center()
    return Vector2(size.x*.5+(139 if index==3 else -54),size.y-76)

func panel_rect():
    if mobile:return slot_rect(maxi(arena.active,0))
    return Rect2(region(4)-Vector2(137,42),Vector2(274,84))

func _slots_center()->Vector2:
    var center=base_point("slots")
    return street.touch_layout.point("slots",center) if mobile else center

func _card(slot:int,center:Vector2,factor:float)->Rect2:
    var offset=Vector2((SLOT.x+GAP)*slot,0.)-SLOTS_SIZE*.5
    return Rect2(center+offset*factor,SLOT*factor)

func slot_rect(slot:int)->Rect2:
    return _card(slot,_slots_center(),street.touch_layout.factor("slots") if mobile else 1.)

func show_slots():
    return mobile and ui.visible and not arena.game.done() and (arena.active>=0 or arena.game.playing())

func press_slot(pos:Vector2)->int:
    for slot in 2:
        if not slot_rect(slot).has_point(pos):continue
        if not arena.unlocked[slot]:
            arena.game.note("Слот пуст  ·  Найдите кейс")
        elif slot==arena.active and arena.pending_slot<0:
            arena.refill()
        else:
            arena.select(slot)
        return slot
    return -1

func available():
    return arena.active>=0 and ui.visible and not arena.game.done()

func _process(_delta):
    if not ui:return
    visible=available() or show_slots()
    if visible:queue_redraw()

func handle(e):
    if e is InputEventScreenTouch:
        if e.canceled or not e.pressed:
            if not owned.has(e.index):return false
            arena.fingers.erase(owned[e.index])
            owned.erase(e.index)
            return true
        if show_slots():
            var slot=press_slot(e.position)
            if slot>=0:
                # Track the physical card, even when active changes on this press.
                owned[e.index]=3+slot
                return true
    if e is InputEventScreenDrag and owned.has(e.index):
        if owned[e.index]==0 or owned[e.index]==2:
            hero.look(e.relative*hero.TOUCH_GAIN*(.62 if arena.focus else 1.))
        return true
    if show_slots() and e is InputEventMouseButton and e.pressed and e.button_index==MOUSE_BUTTON_LEFT and e.device!=InputEvent.DEVICE_ID_EMULATION and Input.mouse_mode!=Input.MOUSE_MODE_CAPTURED:
        if press_slot(e.position)>=0:return true
    if not available():
        if not show_slots():owned.clear()
        return false
    if e is InputEventKey and not e.echo and e.pressed:
        var k=e.physical_keycode if e.physical_keycode else e.keycode
        if k==KEY_X:
            arena.swap()
            return true
        if k in [KEY_C,KEY_R]:
            arena.refill()
            return true
        if k==KEY_ESCAPE:arena.stop_input()
    if e is InputEventMouseButton and not OS.has_feature("mobile") and e.device!=InputEvent.DEVICE_ID_EMULATION:
        if e.button_index==MOUSE_BUTTON_RIGHT:
            arena.aim_enable(e.pressed)
            if e.pressed:Input.mouse_mode=Input.MOUSE_MODE_CAPTURED
            return true
        if e.button_index==MOUSE_BUTTON_LEFT:
            if e.pressed:
                if not mobile and Input.mouse_mode!=Input.MOUSE_MODE_CAPTURED:
                    if e.position.distance_to(region(3))<51.:
                        arena.swap()
                        return true
                    if panel_rect().has_point(e.position):
                        arena.refill()
                        return true
                Input.mouse_mode=Input.MOUSE_MODE_CAPTURED
                arena.press_fire()
            arena.mouse_fire=e.pressed
            return true
    if e is InputEventScreenTouch:
        for i in (3 if mobile else 5):
            if i==4:
                if not panel_rect().has_point(e.position):continue
            else:
                var radius=[84.,69.,61.,53.][i]
                if mobile:radius*=street.touch_layout.factor(BUTTONS[i])
                if e.position.distance_to(region(i))>radius:continue
            if arena.fingers.has(i):return true
            arena.fingers[i]=e.index
            owned[e.index]=i
            if i<2:arena.press_fire()
            elif i==2:arena.aim_enable(not arena.focus)
            elif i==3:arena.swap()
            else:arena.refill()
            return true
    return false

func plate(rect,color,r):
    ui.plate(rect,color,r,self)

func label_at(point,word,points,color,bold=true,center=false):
    ui.label_at(point,word,points,color,bold,center,self)

func rim(p,r,held):
    draw_circle(p,r,Color("#102439ce") if held else Color("#0818299e"),true,-1.,true)
    draw_arc(p,r,0.,TAU,64,arena.TINT[arena.active] if held else Color("#f6fbff98"),2.,true)

func cursor(p,r,col,width):
    for i in 4:
        var dir=Vector2.UP.rotated(i*PI*.5)
        draw_line(p+dir*r,p+dir*(r+10.),col,width,true)

func draw_slot(slot:int,center:Vector2):
    # The whole strip, including its gap and labels, is scaled by the canvas.
    var r=_card(slot,center,1.)
    var p=r.position
    var active=arena.active==slot
    var unlocked=arena.unlocked[slot]
    var tint=arena.TINT[slot]
    var accent=tint if active else ui.LETTER
    var pressed=owned.values().has(3+slot)
    if active or pressed:
        plate(r,tint if active else ui.DIM,14)
        plate(r.grow(-3.),Color("#143149") if pressed else Color("#0c1e30"),11)
    else:
        plate(r,ui.GLASS,14)
    var icon=ui.bag.icons[slot]
    if icon:
        var modulate_icon=Color.WHITE if unlocked else Color("#b5cddd50")
        draw_texture_rect(icon,Rect2(p+Vector2(12,10),Vector2(108,39)),false,modulate_icon)
    label_at(p+Vector2(65,61),arena.NAMES[slot],20,accent if unlocked else ui.DIM,true,true)
    var mark=p+Vector2(175,29)
    if not unlocked:
        draw_arc(mark-Vector2(0,3),8.,PI,TAU,20,ui.DIM,3.,true)
        plate(Rect2(mark-Vector2(12,4),Vector2(24,18)),ui.DIM,4)
        draw_circle(mark+Vector2(0,4),3.,ui.INK,true,-1.,true)
        label_at(p+Vector2(175,61),"Пусто",18,ui.DIM,false,true)
        return
    var qty=arena.cells[slot]
    var remaining=arena.reserve[slot]
    var progress=float(qty)/arena.CAP[slot]
    var caption="Сменить"
    if active:
        caption="В руках" if qty==arena.CAP[slot] else ("Пополнить" if remaining>0 else "Нет запаса")
        if arena.fill>0.:
            progress=clampf(1.-arena.fill/arena.FILL,0.,1.)
            caption="Зарядка"
        elif arena.draw_time>0.:
            progress=clampf(1.-arena.draw_time/(arena.carry.TAKE if arena.carry.picking else arena.carry.SWAP),0.,1.)
            caption="Выбор"
    elif arena.pending_slot==slot:
        caption="Выбор"
    label_at(mark-Vector2(26,0),str(qty),32,accent if qty>0 else ui.CORAL,true,true)
    label_at(mark+Vector2(0,3),"/ "+str(remaining),21,ui.DIM,false)
    label_at(p+Vector2(175,61),caption,18,accent,active,true)
    var bar=Rect2(p+Vector2(15,77),Vector2(SLOT.x-30,5))
    plate(bar,Color("#ffffff28"),3)
    if progress>0.:
        bar.size.x=maxf(5.,bar.size.x*progress)
        plate(bar,tint if active else Color(tint,.54),3)

func _draw():
    if show_slots():
        var center=_slots_center()
        street.touch_layout.begin_draw(self,"slots",center)
        for i in 2:draw_slot(i,center)
        street.touch_layout.end_draw(self)
    if not available():return
    var c=size*.5
    var accent=arena.TINT[arena.active]
    var white=ui.LETTER
    var wide=(5. if arena.focus else 11.+hero.speed*.7)+7.*arena.heat
    cursor(c,wide,ui.INK,4.7)
    cursor(c,wide,white,2.2)
    draw_circle(c,3.8,ui.INK,true,-1.,true)
    draw_circle(c,2.45,accent,true,-1.,true)
    if arena.hit_time>0.:
        var col=ui.GOLD if arena.just_broke else white
        for i in 4:
            var v=Vector2.UP.rotated(PI*.25+i*PI*.5)
            draw_line(c+v*13.,c+v*23.,ui.INK,5.,true)
            draw_line(c+v*13.,c+v*23.,col,3.,true)
    if not mobile:
        draw_desktop(accent,white)
        return
    for i in 3:
        var p=region(i)
        street.touch_layout.begin_draw(self,BUTTONS[i],p)
        var r=[71.,56.,49.][i]
        var held=arena.fingers.has(i) if i<2 else arena.focus
        var col=accent if held else white
        rim(p,r,held)
        if i==2:
            draw_arc(p,20.,0.,TAU,42,col,3.,true)
            cursor(p,17.,col,3.)
            draw_circle(p,4.,col,true,-1.,true)
        else:
            draw_arc(p,r*.55,0.,TAU,52,col,2.6,true)
            for k in 4:
                var a=k*PI*.5
                draw_arc(p,r*.32,a+.08,a+1.49,14,col,3.,true)
            draw_circle(p,r*.162,col,true,-1.,true)
        street.touch_layout.end_draw(self)

func draw_desktop(accent,white):
    var panel=region(4)
    plate(panel_rect(),ui.GLASS,14)
    var slot=arena.active
    var qty=arena.cells[slot]
    var reserve=arena.reserve[slot]
    var charge=float(qty)/arena.CAP[slot]
    var icon=ui.bag.icons[slot]
    if icon:draw_texture_rect(icon,Rect2(panel+Vector2(-126,-27),Vector2(112,40)),false)
    if arena.fill>0.:
        charge=1.-arena.fill/arena.FILL
        label_at(panel+Vector2(54,-10),"Перезарядка",18,accent,true,true)
    else:
        label_at(panel+Vector2(19,-10),str(qty),31,accent if qty>0 else ui.CORAL,true,true)
        label_at(panel+Vector2(47,-8),"/  "+str(reserve),22,white,false)
    plate(Rect2(panel+Vector2(-115,18),Vector2(230,6)),Color("#ffffff28"),3)
    if charge>0.:plate(Rect2(panel+Vector2(-115,18),Vector2(230*charge,6)),accent,3)
    var p=region(3)
    rim(p,41.,arena.fingers.has(3))
    label_at(p,"X",23,white,true,true)
    plate(Rect2(panel+Vector2(-151,-18),Vector2(32,36)),ui.INK,7)
    label_at(panel+Vector2(-135,0),"R",19,white,true,true)
