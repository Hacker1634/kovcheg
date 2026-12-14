extends Control
## Keyboard, touch and mouse share the same actions and contact regions.
const INK=Color("#081728")
const GLASS=Color("#091829e8")
const LETTER=Color("#f8fcff")
const DIM=Color("#c1d3df")
const GOLD=Color("#ffc457")
const CYAN=Color("#61cbff")
const MINT=Color("#69f4c8")
const CORAL=Color("#ff9072")
var matchplay
var hero
var mobile=false
var font=FontVariation.new()
var heavy=FontVariation.new()
var plates={}
var radar=ColorRect.new()
var duel=preload("res://duel_hud.gd").new()
var bag=preload("res://bag.gd").new()
var pulse=preload("res://pulse_hud.gd").new()
var atlas=preload("res://atlas.gd").new()
var pad=Vector2(32.,28.)
var taps={}

func setup(game):
    matchplay=game
    hero=game.hero
    mobile=game.street.mobile
    mouse_filter=Control.MOUSE_FILTER_IGNORE
    set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
    font.base_font=ThemeDB.fallback_font
    heavy.base_font=font.base_font
    heavy.variation_embolden=.56
    font.variation_embolden=.19
    radar.mouse_filter=Control.MOUSE_FILTER_IGNORE
    radar.material=ShaderMaterial.new()
    radar.material.shader=preload("res://radar.gdshader")
    add_child(radar)
    radar.hide()
    get_viewport().size_changed.connect(layout)
    layout()
    radar.add_child(atlas)
    atlas.setup(game)
    add_child(pulse)
    pulse.setup(self)
    add_child(bag)
    bag.setup(self)
    add_child(duel)
    duel.setup(self)

func layout():
    pad=Vector2(46,36) if mobile else Vector2(32,28)
    if OS.has_feature("android"):
        var inset=Vector2(DisplayServer.get_display_safe_area().position)
        pad=pad.max(inset*size/Vector2(DisplayServer.window_get_size()).max(Vector2.ONE)+Vector2(12,12))
    radar.size=Vector2.ONE*(244 if mobile else 220)
    radar.position=Vector2(size.x-pad.x-radar.size.x-(130 if mobile else 0),pad.y)

func _process(_dt):
    if not visible:return
    var g=matchplay
    radar.visible=not g.done()
    if not radar.visible:return
    var mat=radar.material
    mat.set_shader_parameter("field",Vector3(g.center.x,g.center.y,g.radius))
    mat.set_shader_parameter("goal",Vector3(g.target.x,g.target.y,g.target_radius))
    mat.set_shader_parameter("player",hero.at)
    mat.set_shader_parameter("look",Vector2.UP.rotated(-hero.camera_yaw()))
    mat.set_shader_parameter("danger",g.outside)
    mat.set_shader_parameter("training",g.playing())
    atlas.refresh()

func start_rect():
    return Rect2(pad+Vector2(193 if mobile else 154,104 if mobile else 90),Vector2(213,64) if mobile else Vector2(198,46))

func dive_rect():
    var r=start_rect()
    r.position.y+=r.size.y+9.
    return r

func terminal_rect():
    var span=Vector2(389.,82.) if mobile else Vector2(355.,62.)
    return Rect2(Vector2(size.x*.5,size.y*.735)-span*.5,span)

func action_rect():
    var dims=Vector2.ONE*(146. if mobile else 122.)
    var c=Vector2(size.x-318.,size.y-320.) if mobile else Vector2(size.x*.72,size.y*.71)
    if mobile and matchplay.arena.active>=0:c=Vector2(size.x-362.,size.y-335.)
    if mobile:
        c=matchplay.street.touch_layout.point("loot",c)
        dims*=matchplay.street.touch_layout.factor("loot")
    return Rect2(c-dims*.5,dims)

func med_default():
    var dims=Vector2(115.,82.) if mobile else Vector2(118.,66.)
    return Rect2(Vector2(pad.x+303.,size.y-pad.y-dims.y-(0 if mobile else 8)),dims)

func med_rect():
    var rect=med_default()
    if not mobile:return rect
    var controls=matchplay.street.touch_layout
    var c=controls.point("med",rect.get_center())
    var d=rect.size*controls.factor("med")
    return Rect2(c-.5*d,d)

func again_rect():
    return Rect2(size*.5+Vector2(-137,52),Vector2(274,66))

func profile_rect():
    return Rect2(pad+Vector2(0,104 if mobile else 90),Vector2(183,64) if mobile else Vector2(146,46))

func hero_rect():
    var r=profile_rect()
    r.position.y+=r.size.y+9.
    return r

func swap_hero():
    if matchplay.playing() or matchplay.done():return
    hero.actor.set_look(not hero.actor.alternate)
    matchplay.note("Берег" if hero.actor.alternate else "Разведчик")
    queue_redraw()

func restart():
    hero.home()
    var panel=matchplay.street.selector
    panel.peek=0.
    panel.pinned=false
    panel._sync()
    matchplay.reset()

func press(pos):
    var g=matchplay
    if g.done():
        if again_rect().has_point(pos):restart()
        return true
    if g.can_dive() and terminal_rect().has_point(pos):
        g.interact()
        return true
    if not g.playing() and not g.street.selector.visible and dive_rect().has_point(pos):
        g.visit_pod()
        return true
    if (g.rescue.can_signal or g.nearby!=null or g.close_enough()) and action_rect().get_center().distance_to(pos)<action_rect().size.x*.56:
        g.interact()
        return true
    if g.playing() and med_rect().has_point(pos):
        g.heal()
        return true
    if not g.playing() and start_rect().has_point(pos):
        g.start_circle()
        return true
    if g.nearby!=null:
        for item in g.active_drops:
            if not item.can_take(hero) or hero.cam.is_position_behind(item.model.global_position):continue
            var screen=hero.cam.unproject_position(item.model.global_position)
            if screen.distance_to(pos)<(58. if mobile else 45.):
                g.take(item)
                return true
    if hero.actor.wardrobe_available and not g.playing() and hero_rect().has_point(pos):
        swap_hero()
        return true
    if not g.playing() and profile_rect().has_point(pos):
        g.street.selector.toggle_panel()
        return true
    return false

func handle(e):
    if e is InputEventKey and e.pressed and not e.echo:
        var key=e.physical_keycode if e.physical_keycode else e.keycode
        if key==KEY_BACKSPACE or (key==KEY_R and matchplay.done()):
            restart()
            return true
        if not visible:return false
        if key==KEY_J and hero.actor.wardrobe_available:
            swap_hero()
            return true
        if key==KEY_F:
            matchplay.start_circle(not e.shift_pressed)
            return true
        if key==KEY_P and not matchplay.playing():
            matchplay.visit_pod()
            return true
        if key==KEY_E:
            matchplay.interact()
            return true
        if key==KEY_H:
            matchplay.heal()
            return true
    if not visible:return false
    if e is InputEventScreenTouch:
        if e.canceled or not e.pressed:return taps.erase(e.index)
        if press(e.position):
            taps[e.index]=true
            return true
    if e is InputEventScreenDrag:return taps.has(e.index)
    if e is InputEventMouseButton and e.button_index==MOUSE_BUTTON_LEFT and e.pressed:
        if e.device!=InputEvent.DEVICE_ID_EMULATION and Input.mouse_mode!=Input.MOUSE_MODE_CAPTURED:return press(e.position)
    return false

func _notification(what):
    if what==NOTIFICATION_APPLICATION_FOCUS_OUT:taps.clear()

func plate(rect,color,r=10,canvas=self):
    var key=Vector2i(color.to_rgba32(),r)
    if not plates.has(key):
        var style=StyleBoxFlat.new()
        style.set_corner_radius_all(r)
        style.bg_color=color
        if color==GLASS:
            style.set_border_width_all(1)
            style.border_color=Color("#ffffff30")
            style.shadow_size=5
            style.shadow_color=Color("#04112838")
            style.shadow_offset=Vector2(0,3)
        plates[key]=style
    canvas.draw_style_box(plates[key],rect)

func label_at(p,word,points,col,bold=true,center=false,canvas=self):
    var f=heavy if bold else font
    var w=f.get_string_size(word,HORIZONTAL_ALIGNMENT_LEFT,-1,points).x if center else 0.
    var pos=Vector2(p.x-w*.5,p.y+(f.get_ascent(points)-f.get_descent(points))*.5).round()
    canvas.draw_string(f,pos,word,HORIZONTAL_ALIGNMENT_LEFT,-1.,points,col)

func cross_at(p,col,r=10):
    draw_rect(Rect2(p-Vector2(r,r*.33),Vector2(r*2,r*.66)),col)
    draw_rect(Rect2(p-Vector2(r*.33,r),Vector2(r*.66,r*2)),col)

func case_icon(p,col):
    draw_rect(Rect2(p-Vector2(14,9),Vector2(28,19)),col,false,2.4,true)
    draw_line(p+Vector2(-14,-2),p+Vector2(14,-2),col,2.5,true)
    for dx in [-7,7]:draw_line(p+Vector2(dx,-8),p+Vector2(dx,9),col,2.4,true)

func context_action():
    var item=matchplay.nearby
    var radio=matchplay.rescue.can_signal
    var collect=item!=null and not radio
    var rect=action_rect()
    var c=rect.get_center()
    var r=73. if mobile else rect.size.x*.5
    if mobile:matchplay.street.touch_layout.begin_draw(self,"loot",c)
    var white=Color("#fffcf2ef")
    draw_circle(c,r,Color("#081829ae"),true,-1.,true)
    draw_arc(c,r,0.,TAU,72,Color("#f6fbffad"),2.1,true)
    var p=c-Vector2(0,14)
    if radio:
        draw_circle(p,4.2,MINT)
        draw_line(p,p+Vector2(0,16),MINT,3.,true)
        for radius in [11.,20.]:
            for offset in [0.,PI]:draw_arc(p,radius,offset-.83,offset+.83,18,MINT,3.,true)
    elif collect:
        # Lift an object from a shallow tray.
        draw_polyline(PackedVector2Array([p+Vector2(-19,7),p+Vector2(-19,15),p+Vector2(19,15),p+Vector2(19,7)]),white,3.,true)
        draw_line(p+Vector2(0,6),p+Vector2(0,-17),white,3.8,true)
        draw_polyline(PackedVector2Array([p+Vector2(-12,-5),p+Vector2(0,-17),p+Vector2(12,-5)]),white,3.8,true)
        if mobile:matchplay.street.touch_layout.end_draw(self)
        var at=item.model.global_position+Vector3.UP*.43
        if not hero.cam.is_position_behind(at):
            var pos=hero.cam.unproject_position(at).round()
            var tint=matchplay.arena.TINT[item.core] if item.core>=0 else (CYAN if item.shield else MINT)
            if Rect2(95,150,size.x-190,size.y-238).has_point(pos) and pos.distance_to(c)>r+78.:
                plate(Rect2(pos-Vector2(85,19),Vector2(170,38)),GLASS,10)
                var caption=("Щит  +%d"%ceili(minf(35.,100.-matchplay.shield))) if item.shield else "Аптечка"
                if item.core>=0:
                    var a=matchplay.arena
                    caption=a.NAMES[item.core]
                    if item.ammo or a.unlocked[item.core]:caption+="   ·   +%d"%mini(a.CAP[item.core],6*a.CAP[item.core]-a.reserve[item.core])
                label_at(pos,caption,20,tint,true,true)
                draw_colored_polygon(PackedVector2Array([pos+Vector2(-7,21),pos+Vector2(7,21),pos+Vector2(0,29)]),tint)
    else:
        draw_rect(Rect2(p-Vector2(21,8),Vector2(42,24)),white,false,3.,true)
        draw_line(p+Vector2(-21,-1),p+Vector2(21,-1),white,3.,true)
        draw_rect(Rect2(p+Vector2(-4,-3),Vector2(8,8)),white)
        draw_polyline(PackedVector2Array([p+Vector2(-9,-9),p+Vector2(-9,-15),p+Vector2(9,-15),p+Vector2(9,-9)]),white,3.,true)
    if mobile and collect:matchplay.street.touch_layout.begin_draw(self,"loot",c)
    label_at(c+Vector2(0,23),"Маяк" if radio else ("Подобрать" if collect else "Открыть"),20 if mobile else 17,white,true,true)
    if mobile:matchplay.street.touch_layout.end_draw(self)
    if not mobile:
        var key=c-Vector2(0,r-1)
        plate(Rect2(key-Vector2(18,15),Vector2(36,30)),GLASS,7)
        label_at(key,"E",18,white,true,true)

func prompt(rect,key,word,color):
    plate(rect,color,13)
    var c=rect.get_center()
    if not mobile:
        plate(Rect2(c.x-rect.size.x*.5+13,c.y-18,36,36),INK,7)
        label_at(c+Vector2(31.-rect.size.x*.5,0),key,20,color,true,true)
        c.x+=22.
    label_at(c,word,25 if mobile else 21,INK,true,true)

func objective():
    var g=matchplay
    var playing=g.playing()
    var second=g.state==g.State.FINAL
    var accent=GOLD if not playing else (CORAL if g.outside else MINT)
    var title="БЭЙВЬЮ    /    РАЗМИНКА"
    var task="Откройте ящик" if not g.count else "Открыто ящиков   %d / %d"%[g.count,g.cases.size()]
    if g.supply_door!=Vector2.INF:task="Войдите в здание" if g.exit_point==Vector3.INF else "Выйдите из комнаты"
    var w=402 if mobile else 354
    var h=92 if mobile else 78
    var timer=0.
    if not playing and g.arena.active>=0:
        title="МИШЕНИ   /   "+str(g.arena.broken)+"   СБИТО"
        task="Попадания   %d  /  %d"%[g.arena.hits,g.arena.throws] if mobile or g.arena.throws>0 else "ЛКМ  Огонь    ПКМ  Прицел"
    if playing:
        timer=maxf(0.,g.FIRST+g.LAST-g.elapsed if second else g.FIRST-g.elapsed)
        title="ФИНАЛЬНАЯ ЗОНА" if second else "ЗОНА СУЖАЕТСЯ"
        task="Удержите круг 3 секунды" if second else "Бегите к перекрёстку"
        if not second and hero.at.distance_to(g.target)<8.:task="Собирайте припасы"
        if g.exit_point!=Vector3.INF:task="Выходите на улицу"
        if g.bots.enabled:
            title="В ИГРЕ  %d    /    ВЫБИТО  %d"%[g.bots.alive+1,g.bots.kills]
            task="Ящики в зданиях" if g.elapsed<g.GRACE else ("Финальный круг" if second else "Зона сужается")
            if g.elapsed<g.GRACE:timer=g.GRACE-g.elapsed
            if g.elapsed<g.GRACE and g.arena.active>=0:task="До сужения зоны"
        if g.outside:
            title="ЗА ГРАНИЦЕЙ ЗОНЫ"
            task="Вернитесь в круг"
        w+=65
    if not g.stairs_hint.is_empty() and not g.outside and not g.nearby:
        task=g.stairs_hint
        if not playing:title="БЭЙВЬЮ    /    "+("2 ЭТАЖ" if hero.level_id==1 else "ЛЕСТНИЦА")
    if g.rescue.active and not g.outside and (not playing or g.elapsed<g.GRACE):
        if not playing:title="КОВЧЕГ   /   "+g.rescue.where
        task=g.rescue.task
        if not g.rescue.can_signal and (g.close_enough() or g.nearby):task="Припасы рядом"
        if not playing:w+=45
    if not g.street.selector.visible:
        plate(Rect2(pad,Vector2(w,h)),GLASS,13)
        var center=pad+Vector2(38,h*.5)
        if not playing:
            case_icon(center,accent)
        else:
            draw_arc(center,16.,0.,TAU,40,accent,2.6,true)
            draw_arc(center,9.,0.,TAU,36,accent,1.9,true)
            draw_circle(center,3.8,accent)
            label_at(pad+Vector2(w-54,h*.5),"%02d:%02d"%[floori(ceili(timer)/60.),ceili(timer)%60],24,LETTER,true,true)
        label_at(pad+Vector2(73,h*.33),title,18 if mobile else 15,accent)
        label_at(pad+Vector2(73,h*.68),task,23 if mobile else 20,LETTER,false)
    if not playing:
        var start=start_rect()
        plate(start,GLASS,10)
        var icon=start.get_center()-Vector2(72,0)
        if mobile:
            draw_arc(icon,13.,0.,TAU,32,MINT,2.4,true)
            draw_colored_polygon(PackedVector2Array([icon+Vector2(-4,-6),icon+Vector2(6,0),icon+Vector2(-4,6)]),MINT)
        else:
            plate(Rect2(icon-Vector2(14,14),Vector2(28,28)),Color("#ffffff28"),6)
            label_at(icon,"F",17,LETTER,true,true)
        label_at(start.get_center()+Vector2(17,0),"Бой с ботами",21 if mobile else 18,MINT,true,true)
        var box=profile_rect()
        plate(box,Color("#081829bc"),10)
        var c=box.get_center()
        var name_label=g.street.selector.LABELS[hero.actor.profile]
        if mobile:
            for j in 3:
                var a=c+Vector2(-65,-10+j*10)
                draw_line(a,a+Vector2(26.,0.),DIM,2.4,true)
                draw_circle(a+Vector2(17 if j==1 else 8,0),3.7,LETTER)
        else:
            plate(Rect2(c+Vector2(-61,-14),Vector2(37,28)),Color("#ffffff2d"),6)
            label_at(c+Vector2(-42,0),"F2",16,LETTER,true,true)
        label_at(c+Vector2(20,0),"Закрыть" if g.street.selector.visible else name_label,20 if mobile else 17,LETTER,false,true)

        if not g.street.selector.visible:
            var pod=dive_rect()
            plate(pod,GLASS,10)
            var key=pod.get_center()-Vector2(72,0)
            if mobile:
                draw_circle(key,14.,CYAN,false,2.,true)
                for dy in [-4,3]:
                    draw_polyline(PackedVector2Array([key+Vector2(-6,dy-2),key+Vector2(0,dy+2),key+Vector2(6,dy-2)]),CYAN,2.,true)
            else:
                plate(Rect2(key-Vector2(14,14),Vector2(28,28)),Color("#ffffff28"),6)
                label_at(key,"P",17,LETTER,true,true)
            label_at(pod.get_center()+Vector2(17,0),"На улицу" if hero.level_id==2 else "Глубина",23 if mobile else 19,CYAN,true,true)
        if not hero.actor.wardrobe_available:return
        var avatar=hero_rect()
        plate(avatar,GLASS,10)
        var p=avatar.get_center()
        if mobile:
            draw_circle(p-Vector2(52,7),7,LETTER,true,-1.,true)
            draw_arc(p-Vector2(52,-15),12,PI,TAU,18,LETTER,3.,true)
        else:
            plate(Rect2(p+Vector2(-61,-14),Vector2(37,28)),Color("#ffffff2d"),6)
            label_at(p+Vector2(-42,0),"J",16,LETTER,true,true)
        label_at(p+Vector2(14,0),"Герой",20 if mobile else 17,LETTER,false,true)
        draw_polyline(PackedVector2Array([p+Vector2(54,-5),p+Vector2(59,0),p+Vector2(54,5)]),MINT,2.,true)

func waypoint():
    var g=matchplay
    if hero.level_id==2 and not g.playing():
        var hatch=Vector3(0.,-3.78,-117.43)
        if g.can_dive() or hero.cam.is_position_behind(hatch):return
        var forward=hero.cam.unproject_position(hatch)
        if forward.y<95 or forward.y>size.y*.68:return
        plate(Rect2(forward-Vector2(100,20),Vector2(200,40)),GLASS,10)
        label_at(forward,"ГЛУБИНА   ·   %d м"%ceili(hero.at.distance_to(Vector2(0.,-118.7))),19,MINT,true,true)
        return
    var guiding=g.guiding()
    var collect=not g.playing() or guiding
    if g.rescue.active and hero.level_id!=2 and not g.playing() and g.rescue.sent:return
    if g.rescue.can_signal:return
    if guiding and (g.nearby or g.close_enough()):return
    if not guiding and collect and (g.close_enough() or (g.nearest==-1 and g.supply_door==Vector2.INF) or g.nearby!=null or g.arena.active>=0):return
    if not collect and g.progress>0.:return
    var dest=g.waypoint()
    var d=hero.at.distance_to(dest)
    if not collect and d<4.2:return
    var color=MINT if guiding or not collect else GOLD
    var goal=Vector3(dest.x,hero.ground(dest,hero.level_id)+(1.34 if collect else 1.65),dest.y)
    var camera=hero.cam
    var pos=Vector2.ZERO
    var offset=(dest-hero.at).rotated(hero.camera_yaw())
    if not camera.is_position_behind(goal):
        pos=camera.unproject_position(goal)
    var off=pos.x<86. or pos.x>size.x-86. or pos.y<100. or pos.y>size.y-200.
    if off:
        pos=Vector2(96. if offset.x<0. else size.x-96.,size.y*.47)
    pos=pos.round()
    var label="%d м"%ceili(d)
    plate(Rect2(pos-Vector2(40,18),Vector2(80,36)),GLASS,10)
    label_at(pos,label,19,color,true,true)
    var dir=(Vector2.LEFT if offset.x<0. else Vector2.RIGHT) if off else Vector2.DOWN
    var head=pos+dir*(60 if off else 35)
    var side=dir.orthogonal()
    draw_colored_polygon(PackedVector2Array([head,head-dir*14.+side*11.,head-dir*11.,head-dir*14.-side*11.]),color)

func vitals():
    var g=matchplay
    var base=Vector2(pad.x,size.y-pad.y)
    plate(Rect2(base-Vector2(0,82),Vector2(290,82)),GLASS,12)
    for i in 2:
        var p=base+Vector2(24,-58+i*34)
        var color=CYAN if i==0 else (CORAL if g.health<30. else MINT)
        var value=g.shield if i==0 else g.health
        if i==1:cross_at(p,color,9.)
        else:
            draw_colored_polygon(PackedVector2Array([p+Vector2(-9,-7),p+Vector2(0,-10),p+Vector2(9,-7),p+Vector2(8,3),p+Vector2(0,11),p+Vector2(-8,3)]),color)
        var bar=Rect2(p+Vector2(21,-6),Vector2(174,12))
        plate(bar,Color("#ffffff28"),4)
        if value>.1:
            bar.size.x*=value*.01
            plate(bar,color,4)
        label_at(p+Vector2(230,0),str(ceili(value)),20,LETTER,true,true)
    var m=med_rect()
    var c=m.get_center()
    if mobile:
        matchplay.street.touch_layout.begin_draw(self,"med",c)
        m=Rect2(c-med_default().size*.5,med_default().size)
    plate(m,GLASS,11)
    var available=g.health<100. and g.kits>0
    var tint=MINT if available else DIM
    if not mobile:
        plate(Rect2(c+Vector2(-48,-16),Vector2(31,32)),Color("#ffffff28"),6)
        label_at(c-Vector2(32.,0),"H",17,tint,true,true)
        c.x+=17.
    cross_at(c-Vector2(14.,0.),tint,11.)
    label_at(c+Vector2(17,0),str(g.kits),24,tint,true,true)

func result():
    var g=matchplay
    var won=g.state==g.State.WON
    var c=size*.5
    var tint=MINT if won else CORAL
    draw_rect(Rect2(Vector2.ZERO,size),Color("#06102355"))
    plate(Rect2(c-Vector2(264,148),Vector2(528,296)),GLASS,20)
    var text="Зона удержана" if won else "Выбыли из зоны"
    var summary="Время  %.1f с     ·     Ящиков открыто  %d"%[g.elapsed,g.count]
    if g.bots.enabled:
        text="Победа" if won else "Место  #%d"%(g.bots.alive+1)
        summary="Выбито  %d   ·   Ящиков  %d   ·   %d c"%[g.bots.kills,g.count,ceili(g.elapsed)]
    if g.rescue.arrived:summary+="    ·    Спасено 12"
    var heading="БЭЙВЬЮ   /   ФИНАЛ" if g.bots.enabled else "ПЕРВЫЙ КРУГ"
    if not won and g.bots.enabled:heading=g.bots.out_cause if g.bots.out_cause else "ВНЕ ЗОНЫ"
    label_at(c+Vector2(0,-103),heading,20,tint,true,true)
    label_at(c+Vector2(0,-48),text,40,LETTER,true,true)
    label_at(c+Vector2(0,9),summary,21,DIM,false,true)
    prompt(again_rect(),"R","Ещё раз",tint)

func _draw():
    var g=matchplay
    if not g:return
    if g.done():
        result()
        return
    if g.outside:
        draw_rect(Rect2(Vector2.ZERO,size),Color(.14,.26,.9,.085+.15*g.flash))
        draw_rect(Rect2(Vector2.ZERO,size),Color(.9,.34,.18,.39),false,19.)
    objective()
    if g.playing() or g.count>0 or g.rescue.sent:
        vitals()
        if mobile:matchplay.street.touch_layout.end_draw(self)
    waypoint()
    if g.can_dive():prompt(terminal_rect(),"E","Запустить исследование",MINT)
    elif g.rescue.can_signal or g.nearby!=null or g.close_enough():context_action()
    if g.rescue.remaining>0. and not g.can_dive() and not g.outside and not g.street.selector.visible:
        var center=Vector2(size.x*.5,size.y*.808)
        var r=g.rescue
        var width=heavy.get_string_size(r.broadcast,HORIZONTAL_ALIGNMENT_LEFT,-1,22).x+58.
        plate(Rect2(center-Vector2(width*.5,40.),Vector2(width,80)),GLASS,13)
        label_at(center-Vector2(0,15),r.channel,16,MINT,true,true)
        label_at(center+Vector2(0,13),r.broadcast,22,LETTER,false,true)
    if g.progress>0.:
        var point=Vector2(size.x*.5,size.y*.21)
        draw_circle(point,43.,GLASS,true,-1.,true)
        draw_arc(point,39.,-PI*.5,-PI*.5+TAU*g.progress/g.HOLD,72,MINT,5.,true)
        label_at(point,"%.1f"%maxf(0.,g.HOLD-g.progress),24,LETTER,true,true)
    elif g.hint_time>0.:
        var point=Vector2(size.x*.5,84.)
        var width=font.get_string_size(g.hint,HORIZONTAL_ALIGNMENT_LEFT,-1,22).x+46.
        plate(Rect2(point-Vector2(width*.5,25),Vector2(width,50)),GLASS,11)
        label_at(point,g.hint,22,MINT,false,true)
