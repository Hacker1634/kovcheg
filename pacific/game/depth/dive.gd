extends Control

const Logbook=preload("res://depth/logbook.gd")
const Ocean=preload("res://depth/ocean.gd")
const INK=Color("#041525")
const FOAM=Color("#77ffe3")
const PAPER=Color("#f4fcff")
const PALE=Color("#bbdfed")
const AMBER=Color("#ffc96e")
const ALERT=Color("#ffb694")
const TINT=Color("#18374bdc")
const KEY_ROWS=[["йцукенгшщзхъ","фывапролджэ","ячсмитьбюё"],["qwertyuiop","asdfghjkl","zxcvbnm"],["1234567890","-.,':+&!/"]]
var street
var book
var ocean
var field=LineEdit.new()
var heavy=FontVariation.new()
var normal=FontVariation.new()
var keyboard=false
var layout=0
var cursor=Vector2.INF
var buttons={}
var boxes={}
var panel=Rect2()
var key_top=0.
var last_key=""
var clicked=0.
var feedback=""
var clock=0.
var dust=[]
var prev_auto_quit=false
var test_mode=false
var phase="ready"
var elapsed=0.
var closing=false
var judge
var flash=0.
const CHOICES={
    "mix":["Микс","Десять тем за матч, от кино до науки и истории.","#60ffe1","ocean"],
    "cinema":["Кино","Фильмы по деталям сюжета, ролям и режиссёрским приёмам.","#ff9bba","archive"],
    "music":["Музыка","Исполнители, звучание и истории за пределами хит-парадов.","#c4a4ff","orbit"],
    "games":["Видеоигры","Вспомни игры по тому, что в них можно делать.","#84caff","orbit"],
    "cars":["Автомобили","Модели, марки и необычные инженерные решения.","#ffb65c","cipher"],
    "sport":["Спорт","Клубы, спортсмены и события, которыми запомнились турниры.","#c1f777","lab"],
    "animals":["Животные","Необычные повадки и способы выживания в дикой природе.","#81eaaf","atlas"],
    "atlas":["География","Страны, столицы, границы и сложные маршруты.","#72dbff","atlas"],
    "ocean":["Океан","Обитатели глубин, моря, течения и мореплавание.","#67e2e8","ocean"]
}
const RUBY=Color("#ff4857")
const ZONES=[[0,"Солнечный риф"],[150,"Сумеречные воды"],[390,"Синий каньон"],
    [710,"Ночная равнина"],[1100,"Сад медуз"],[1550,"Впадина «Ковчег»"],
    [2400,"Чёрный разлом"],[3500,"Бездонный колодец"],[5000,"Тихая бездна"],[7000,"Дно океана"]]
var review_index=0

func zone(depth):
    var i=0
    while i+1<ZONES.size() and depth>=ZONES[i+1][0]:i+=1
    return i

func topic_title(id):
    if id=="science":return "Наука"
    if id=="history":return "История"
    return CHOICES[id][0]

var board={}
var total_tab=false
var prior_phase="menu"
var online=false
var syncing=false
var unsynced=false
var rank_callback
var ticket=0

func refresh_board(send=false):
    ticket+=1
    board=book.local_rating(send)
    syncing=false
    unsynced=false
    if not online or test_mode:return
    var host=JavaScriptBridge.get_interface("window")
    if not host or host.pacificRank==null:return
    syncing=true
    rank_callback=JavaScriptBridge.create_callback(on_ranking)
    host.pacificRank(ticket,book.mode,JSON.stringify(book.rounds if send else []),rank_callback)

func on_ranking(args):
    if closing or args.size()!=2 or int(args[0])!=ticket:return
    syncing=false
    var data=JSON.parse_string(str(args[1]))
    unsynced=not (data is Dictionary and data.has("game") and data.has("match") and data.has("overall") and data.has("board"))
    if not unsynced:
        board=data
        if book.done() and board.match.score!=book.metres*10:unsynced=true

func select_game(id):
    book.save()
    book.select(id)
    book.save()
    ocean.set_theme_id(CHOICES[book.mode][3])
    ocean.move_to(0,true)
    refresh_board()
    change("menu")

func show_game():
    if not book.done():ocean.move_to(book.metres,true)
    if book.done():
        book.restart()
        ocean.move_to(0,true)
        refresh_board()
    if not book.record.is_empty():change("result")
    elif not book.correction.is_empty():change("confirm")
    elif not book.locked.is_empty():change("offline")
    elif book.deadline>0.:
        start_input()
        if book.remaining()<=0.:finish("timeout")
    else:begin_round()

func start_input(again=false):
    var keep_keys=keyboard
    field.clear()
    feedback=""
    change("input")
    if not again:layout=0
    keyboard=keep_keys if again else (OS.has_feature("android") or OS.has_feature("ios"))
    arrange()
    field.grab_focus()

func begin(world):
    street=world
    test_mode="--dive-test" in OS.get_cmdline_user_args()
    book=Logbook.new(test_mode)
    if OS.has_feature("web") and not test_mode:
        var host=JavaScriptBridge.get_interface("window")
        online=host!=null and host.pacificRank!=null
        if online:
            book.player=1
            book.select(book.mode)
    z_index=105
    mouse_filter=Control.MOUSE_FILTER_IGNORE
    prev_auto_quit=get_tree().quit_on_go_back
    get_tree().quit_on_go_back=false
    heavy.base_font=ThemeDB.fallback_font
    heavy.variation_embolden=.55
    normal.base_font=heavy.base_font
    normal.variation_embolden=.13
    ocean=Ocean.new()
    add_child(ocean)
    ocean.set_theme_id(CHOICES[book.mode][3])
    ocean.move_to(0,true)
    ocean.sound(book.sound)
    var glass=ColorRect.new()
    glass.name="Glass"
    glass.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
    glass.mouse_filter=Control.MOUSE_FILTER_IGNORE
    glass.material=ShaderMaterial.new()
    glass.material.shader=preload("res://depth/glass.gdshader")
    glass.show_behind_parent=true
    add_child(glass)
    field.virtual_keyboard_enabled=false
    field.max_length=64
    field.placeholder_text="Введите ответ"
    field.clear_button_enabled=true
    field.caret_blink=true
    field.add_theme_font_override("font",normal)
    field.add_theme_font_size_override("font_size",32)
    field.add_theme_color_override("font_color",PAPER)
    field.add_theme_color_override("font_placeholder_color",Color("#99c0d3"))
    field.add_theme_color_override("caret_color",FOAM)
    field.add_theme_color_override("selection_color",Color("#15607c"))
    var style=plate(Color("#071727"),15,Color("#417084"))
    style.content_margin_left=22.
    style.content_margin_right=20.
    field.add_theme_stylebox_override("normal",style)
    field.add_theme_stylebox_override("focus",plate(Color.TRANSPARENT,15,Color("#62dbc7")))
    field.text_submitted.connect(func(_value):submit())
    add_child(field)
    var random=RandomNumberGenerator.new()
    random.seed=871
    for i in 168:dust.append(Vector4(random.randf(),random.randf(),random.randf_range(.33,1.9),random.randf()))
    get_viewport().size_changed.connect(arrange)
    judge=preload("res://depth/judge.gd").new()
    add_child(judge)
    judge.verdict.connect(checked)
    refresh_board()
    change("menu")

func arrange():
    var window=get_viewport().get_visible_rect().size
    var factor=minf(window.x/1090.,window.y/900.)
    scale=Vector2.ONE*factor
    size=window/factor
    var w=minf(size.x*(.875 if size.y>size.x else .82),1124.)
    var h=350. if size.y<1200. else 387.
    if keyboard:key_top=size.y-(355. if size.y<1200. else 475.)
    else:key_top=size.y-maxf(49.,.069*size.y)
    panel=Rect2(roundf((size.x-w)*.5),roundf(key_top-h),w,h)
    field.position=panel.position+Vector2(32.,h-109.)
    field.size=Vector2(w-384.,77.)
    field.visible=phase=="input"
    queue_redraw()

func _notification(what):
    if what==NOTIFICATION_WM_GO_BACK_REQUEST and is_node_ready() and street:
        back()

func begin_round():
    if phase not in ["menu","ready","result"]:return
    if book.done():return
    book.start()
    start_input()

func change(mode):
    phase=mode
    elapsed=0.
    keyboard=false
    buttons.clear()
    arrange()

func back():
    if keyboard:
        keyboard=false
        arrange()
    elif phase=="review":change("result")
    elif phase=="rank":change(prior_phase)
    elif phase=="pilots":change("menu")
    elif not closing:
        closing=true
        book.save()
        get_tree().quit_on_go_back=prev_auto_quit
        street.surface()

func handle(e):
    if closing:return
    if e is InputEventKey and e.pressed:
        var k=e.keycode
        if k==KEY_ESCAPE:
            if not e.echo:back()
            get_viewport().set_input_as_handled()
        elif k in [KEY_ENTER,KEY_KP_ENTER]:
            if not e.echo:
                if phase=="input":submit()
                elif phase=="menu":show_game()
                elif phase=="ready" or (phase=="result" and elapsed>.48):begin_round()
                elif phase=="confirm" and elapsed>.32:approve()
            get_viewport().set_input_as_handled()
        elif not field.has_focus() and field.visible:field.grab_focus()
        return
    if e.device==InputEvent.DEVICE_ID_EMULATION:return
    if e is InputEventMouseMotion:cursor=e.position/scale
    if (e is InputEventScreenTouch and not e.canceled and e.pressed) or (e is InputEventMouseButton and e.pressed and e.button_index==MOUSE_BUTTON_LEFT):
        var pos=e.position/scale
        if field.visible and field.get_rect().has_point(pos):
            if (street.mobile or e is InputEventScreenTouch) and not keyboard:
                keyboard=true
                arrange()
                field.grab_focus()
                get_viewport().set_input_as_handled()
            return
        get_viewport().set_input_as_handled()
        for key in buttons:
            if buttons[key].has_point(pos):
                action(key)
                return
        if keyboard:
            keyboard=false
            arrange()

func action(key):
    clicked=.125
    last_key=key
    if key.begins_with("round_") and phase=="review":
        review_index=int(key.trim_prefix("round_"))
        return
    if key.begins_with("game_"):
        select_game(key.trim_prefix("game_"))
        return
    if key.begins_with("pilot_"):
        book.save()
        book.player=int(key.right(1))
        book.select(book.mode)
        select_game(book.mode)
        return
    match key:
        "review":
            review_index=0
            change("review")
        "review_back":change("result")
        "review_next":review_index=(review_index+1)%book.ROUNDS
        "review_prev":review_index=(review_index+book.ROUNDS-1)%book.ROUNDS
        "menu":select_game(book.mode)
        "pilots":change("pilots")
        "rating":
            prior_phase=phase
            total_tab=false
            change("rank")
        "update":refresh_board(prior_phase=="result" and book.done())
        "return":change(prior_phase)
        "overall":total_tab=true
        "theme":total_tab=false
        "exit","surface":
            keyboard=false
            back()
            return
        "sound":
            book.sound=not book.sound
            ocean.sound(book.sound)
            book.save()
        "send":submit()
        "clue":feedback=book.question().hint
        "start":show_game()
        "next":
            if elapsed>.4:begin_round()
        "approve":approve()
        "reject":
            if phase=="confirm":finish("declined")
        "check":
            if phase=="offline":check_remote()
        "continue":
            if phase=="offline":finish("unavailable")
        "retry":
            book.restart()
            ocean.move_to(0,true)
            refresh_board()
            begin_round()
        "keys":
            keyboard=not keyboard
            arrange()
        "letters":layout=0
        "numbers":layout=2
        "english":layout=1
        "space":field.insert_text_at_caret(" ")
        "erase":
            if field.has_selection():field.delete_text(field.get_selection_from_column(),field.get_selection_to_column())
            elif field.caret_column>0:
                var pos=field.caret_column
                field.delete_text(pos-1,pos)
                field.caret_column=pos-1
        _:
            if key.length()==1 and field.visible:
                if field.has_selection():field.delete_text(field.get_selection_from_column(),field.get_selection_to_column())
                field.insert_text_at_caret(key)
    if field.visible:field.grab_focus()
    queue_redraw()

func submit():
    if phase!="input" or closing:return
    var word=field.text.strip_edges()
    if not book.rejected.is_empty() and not book.normalize(word).is_empty() and book.normalize(word)==book.normalize(book.rejected):
        feedback="Этот вариант уже был. Попробуй другой."
        field.select_all()
        return
    if not book.commit(word):
        if not book.record.is_empty():present()
        else:feedback="Сначала впишите ответ."
        return
    var row=book.exact(word)
    if row:
        finish("ok",row[0],int(row[1]),"Словарь")
        return
    var proposal=book.candidate(word)
    if proposal:
        book.suggest(proposal[0],int(proposal[1]),"Словарь")
        change("confirm")
    elif not book.question().get("open",false) or (book.normalize(word).is_valid_int() and book.question().topic not in ["cinema","cars","music","games"]):
        finish("miss")
    else:check_remote()

func check_remote():
    if book.locked.is_empty() or book.done() or judge.active:return
    change("checking")
    judge.check(book.question().id,book.locked)

func checked(reply):
    if phase!="checking" or closing or book.locked.is_empty():return
    match reply.decision:
        "typo":
            book.suggest(reply.name,int(reply.rank),"Нейросеть")
            change("confirm")
        "yes":
            var row=book.exact(reply.name)
            if row:finish("ok",row[0],int(row[1]),"Нейросеть")
            else:finish("ok",reply.name,int(reply.rank),"Нейросеть")
        "no":finish("miss","",0,"Нейросеть")
        _:change("offline")

func approve():
    if phase!="confirm" or book.correction.is_empty():return
    var c=book.correction
    finish("ok",c.word,int(c.rank),c.source)

func finish(status,word="",rank=0,source=""):
    if not book.settle(status,word,rank,source):return
    if book.record.is_empty():
        ocean.ping(false)
        start_input(true)
        return
    present()

func present():
    if book.done():refresh_board(true)
    field.clear()
    if book.record.gain>0:
        ocean.ping(true)
        flash=1.
        ocean.move_to(book.metres)
        change("plunge")
    else:
        ocean.ping(false)
        change("result")

func plate(fill:Color,radius:int,outline=Color.TRANSPARENT):
    var id=[fill,radius,outline]
    if not boxes.has(id):
        var b=StyleBoxFlat.new()
        b.bg_color=fill
        b.set_corner_radius_all(radius)
        if outline.a>.0:
            b.set_border_width_all(2)
            b.border_color=outline
        boxes[id]=b
    return boxes[id]

func box(r,fill,radius=14,edge=Color.TRANSPARENT):
    draw_style_box(plate(fill,radius,edge),r)

func label(p,s,n,col,bold=false,center=false,available=0.):
    var font=heavy if bold else normal
    if available>0.:
        var span=font.get_string_size(s,HORIZONTAL_ALIGNMENT_LEFT,-1,n).x
        if span>available:n=maxi(15,floori(n*available/span))
    var offset=-font.get_string_size(s,HORIZONTAL_ALIGNMENT_LEFT,-1,n).x*.5 if center else 0.
    draw_string(font,(p+Vector2(offset,(font.get_ascent(n)-font.get_descent(n))*.5)).round(),s,HORIZONTAL_ALIGNMENT_LEFT,-1,n,col)

func button(key,r,title,accent=false,points=24):
    var hot=r.has_point(cursor) or (clicked>0. and last_key==key)
    buttons[key]=r
    var fill=FOAM if accent else TINT
    box(r,fill.lightened(.13) if hot else fill,14,Color("#7bd1ff29") if not accent else Color.TRANSPARENT)
    if not title.is_empty():label(r.get_center(),title,points,INK if accent else PAPER,true,true,r.size.x-22.)

func _process(dt):
    if closing:return
    elapsed+=dt
    clock+=minf(dt,.06)
    if phase=="input" and book.remaining()<=0.:finish("timeout")
    if phase=="plunge" and ocean.descent<=0.:change("result")
    clicked=maxf(clicked-dt,0.)
    flash=maxf(flash-dt*1.24,0.)
    queue_redraw()

func viewport_marks():
    var flow=ocean.travel
    for d in dust:
        var x=d.x*size.x+sin(clock*.31+d.w*13.)*d.z*13.
        var y=fposmod(d.y*size.y-d.z*(clock*13.+flow*215.),size.y)
        var a=Vector2(x,y)
        var ndc=(a/size-Vector2(.5,.5)).abs()*2.
        if ndc.x**4+ndc.y**4>.82:continue
        var color=Color(.73,.97,1.,.12+.4*d.w)
        if d.z>1.8:
            draw_arc(a,3.+d.w*4.,.0,TAU,13,Color(.65,.97,1.,.22),1.2,true)
            draw_arc(a,2.+d.w*4.,3.84,4.85,5,color,1.6,true)
        else:draw_circle(a,d.z,color)
    if ocean.descent>.0:
        var intensity=sin(ocean.descent*PI)
        for i in 42:
            var f=dust[i]
            var x=size.x*(.1+.8*f.x)
            var y=fposmod(size.y*f.y-ocean.travel*(700.+f.z*230.),size.y)
            var a=Vector2(x,y)
            draw_line(a,a+Vector2(0,8.+intensity*27.*f.z),Color(.7,1.,1.,.32*intensity),1.6,true)
    if flash>.0:
        var c=Vector2(size.x*.5,panel.position.y*.61)
        draw_arc(c,40.+(1.-flash)*225.,.0,TAU,85,Color(grade_color(book.record.get("rank",0)),.52*flash),2.6,true)
    var x=maxf(62.,size.x*.061)
    var y=maxf(74.,size.y*.073)
    if keyboard and size.y<1200.:
        y-=13.
    var center=Vector2(x+21,y+6)
    draw_arc(center,24.,.15,PI-.15,26,FOAM,3.8,true)
    draw_arc(center,24.,PI+.16,TAU-.16,26,FOAM,3.8,true)
    for i in 2:
        var start=center+Vector2(0,i*10.-9.)
        draw_polyline(PackedVector2Array([start+Vector2(-12,0),start+Vector2(0,7),start+Vector2(12,0)]),FOAM,3.5,true)
    label(center+Vector2(42,0),"Г Л У Б И Н А",28,PAPER,true)
    var level=ocean.displayed_depth()
    var lobby=phase in ["menu","rank","pilots","review"]
    var area=ZONES[zone(level)][1]
    if not lobby:label(Vector2(x,y+81),"%d м"%roundi(level),55,PAPER,true)
    if not lobby and (not keyboard or size.y>=1200.):label(Vector2(x,y+133),area,23,PALE)
    var c=Vector2(size.x-x-36,y+11)
    button("exit",Rect2(c-Vector2(36,36),Vector2(72,72)),"")
    for s in [-1,1]:
        var v=Vector2(11,s*11)
        draw_line(c-v,c+v,PAPER,3.,true)
    c.x-=84.
    button("sound",Rect2(c-Vector2(36,36),Vector2(72,72)),"")
    draw_colored_polygon(PackedVector2Array([c+Vector2(-16,-6),c+Vector2(-10,-6),c+Vector2(-2,-13),c+Vector2(-2,13),c+Vector2(-10,6),c+Vector2(-16,6)]),PAPER)
    if book.sound:
        for r in [9.,16.]:draw_arc(c,r,-.75,.75,12,FOAM,2.7,true)
    else:
        for s in [-1,1]:draw_line(c+Vector2(4,5*s),c+Vector2(15,-5*s),ALERT,2.5,true)
    var right=size.x-x
    if lobby:return
    if not keyboard and phase in ["input","plunge","result","confirm","checking","offline"]:
        var space=clampf((size.x-700.)/book.ROUNDS,22.,43.)
        var origin=Vector2(size.x*.5-space*5.,y+6)
        for i in book.ROUNDS:
            var hue=Color("#9abdc780")
            if i<book.recap.size():
                var turn=book.recap[i]
                hue=grade_color(turn.rank) if turn.gain>0 else Color("#667988")
            var active=i==book.station and phase not in ["plunge","result"]
            box(Rect2(origin.x+i*space+2.,origin.y-4.,space-5.,8.),PAPER if active else hue,4)
        var current_zone=zone(level)
        if current_zone+1<ZONES.size() and phase!="plunge":
            var next=ZONES[current_zone+1]
            var remaining=maxi(0,next[0]-roundi(level))
            var c2=Vector2(size.x*.5,y+50.)
            box(Rect2(c2-Vector2(187,21),Vector2(374,42)),Color("#051525a9"),20)
            label(c2,"%s   ·   ещё %d м"%[next[1],remaining],20,PAPER,true,true,350.)
    var score="%d"%(roundi(level)*10)
    label(Vector2(right-64,y+91),"ОЧКИ",18,PALE,true,true)
    label(Vector2(right-64,y+134),score,36,RUBY if book.record.get("rank",0)>=90 else AMBER,true,true)
    if keyboard and size.y<1200.:return
    var middle=maxf(y+283.,(panel.position.y+212.)*.5)
    var glide=fposmod(level*.4,13.)
    for i in range(-9,10):
        var p=Vector2(x,middle+i*13.-glide)
        draw_line(p,p+Vector2(24 if i%3==0 else 10,0),Color(.74,.96,1.,.7-.036*abs(i)),2.)
    var mark=Vector2(x+31,middle)
    draw_colored_polygon(PackedVector2Array([mark,mark+Vector2(13,7),mark+Vector2(13,-7)]),AMBER)

func paint_timer(left,top,w):
    var fraction=book.remaining()/book.LIMIT
    var tone=FOAM if fraction>.4 else (AMBER if fraction>.2 else ALERT)
    var rail=Rect2(left,top+14.,w-64.,5.)
    box(rail,Color("#28465a"),2)
    if fraction>0.:box(Rect2(rail.position,Vector2(rail.size.x*fraction,5)),tone,2)
    var c=Vector2(left+w-113.,top+60.)
    if fraction<.21:draw_circle(c,31.+4.*sin(clock*8.),Color(.98,.46,.38,.16))
    draw_arc(c,28.,0.,TAU,54,Color("#28465a"),3.5,true)
    draw_arc(c,28.,-PI*.5,TAU*fraction-PI*.5,54,tone,4.,true)
    label(c,str(ceili(book.remaining())),23,tone,true,true)

func quality(rank):
    if rank>=90:return "Легендарный"
    if rank>=75:return "Очень редкий"
    if rank>=55:return "Редкий"
    if rank>=35:return "Необычный"
    return "Обычный"

func grade_color(rank):
    if rank>=90:return RUBY
    if rank>=75:return Color("#d0abff")
    if rank>=55:return Color("#69d8ff")
    if rank>=35:return FOAM
    return PALE

func plunge_view():
    var r=book.record
    var shade=grade_color(r.rank)
    var t=1.-ocean.descent
    var center=Vector2(size.x*.5,size.y*.777)
    var w=clampf(heavy.get_string_size(r.word,HORIZONTAL_ALIGNMENT_LEFT,-1,35).x+160.,575.,size.x*.82)
    center.y+=65.*(1.-smoothstep(0.,.21,t))
    var visible_depth=roundi(ocean.displayed_depth())
    var gained=clampi(visible_depth-(book.metres-r.gain),0,r.gain)
    box(Rect2(center-Vector2(w*.5,100),Vector2(w,194)),Color("#051627e3"),26,Color(shade,.7))
    label(center-Vector2(0,66),quality(r.rank).to_upper()+" ОТВЕТ",20,shade,true,true)
    label(center-Vector2(0,25),r.word,34,PAPER,true,true,w-56.)
    label(center+Vector2(0,40),"+%d м"%gained,62,shade,true,true)
    var edge=center.x-w*.5+22.
    var step=(w-44.)/30.
    for i in 30:
        var span=18.+32.*sin(PI*t)*(.5+.5*sin(clock*7.+i*.77))
        draw_rect(Rect2(edge+i*step,center.y+111.,step-5.,span),shade if i<30.*t else Color("#52819391"))

func draw_terminal():
    var top=panel.position
    var w=panel.size.x
    var h=panel.size.y
    var bottom=top.y+h
    var left=top.x+32.
    var right=top.x+w-32.
    if phase=="result" and book.done():
        draw_finish(grade_color(book.record.get("rank",0)) if book.record.get("gain",0)>0 else ALERT)
        return
    box(panel.grow(4.),Color("#05112177"),30)
    box(panel,Color("#06192bf6"),26,Color("#6596ae9b"))
    var at=book.station-1 if phase=="result" else book.station
    var round_title=topic_title(book.questions[at].topic)
    var station=round_title.to_upper()+"    /    %02d ИЗ %d"%[at+1,book.ROUNDS]
    var center=panel.get_center()
    var slot=Rect2(right-358.,bottom-106.,358.,75.)
    var first=Rect2(left,bottom-106.,320.,75.)
    var line=Vector2(left,top.y+111)
    var line2=Vector2(left,top.y+174.)
    if phase=="result":
        var r=book.record
        var gain=int(r.get("gain",0))
        var ok=gain>0
        var col=grade_color(r.rank) if ok else ALERT
        label(Vector2(left,top.y+48.),station,23,col,true)
        label(Vector2(right-149.,top.y+48.),quality(r.rank).to_upper() if ok else "БЕЗ ОЧКОВ",22,col,true,true,281.)
        var verdict="Время вышло"
        var detail="Пример   ·   %s    +%d м"%[r.other,book.reward(r.other_rank)]
        if ok:
            verdict="%s    +%d м"%[r.word,gain]
            var other=book.reward(r.other_rank)
            detail=("Ещё глубже" if other>gain else "Для сравнения")+"    ·    %s    +%d м"%[r.other,other]
        elif r.get("status")=="miss":verdict="Ответ «"+str(r.word)+"» не засчитан"
        elif r.get("status")=="declined":verdict="Исправление отклонено"
        elif r.get("status")=="unavailable":verdict="Ответ не удалось проверить"
        label(line,verdict,39,col if ok else PAPER,true,false,w-64.)
        label(line2,detail,26,PALE,false,false,w-64.)
        var summary="%d / %d верно"%[book.solved,book.station]
        if ok:summary="+%d очков   ·   %s"%[gain*10,r.source]
        label(Vector2(left,bottom-68.),summary,24,col,true,false,w-475.)
        button("next",slot,"Дальше",true,28)
        return
    if phase=="checking":
        var c=center-Vector2(0,67)
        for i in 3:draw_arc(c,23.+20.*fposmod(elapsed+i*.33,1.),0.,TAU,48,Color(FOAM,1.-fposmod(elapsed+i*.33,1.)),2.6,true)
        label(center+Vector2(0,20),"Нейросеть проверяет «"+book.locked+"»",33,PAPER,true,true,w-64.)
        label(center+Vector2(0,81),"Таймер остановлен",25,PALE,false,true)
        return
    label(Vector2(left,top.y+58.),station,23,FOAM,true)
    if phase=="confirm":
        label(line,book.locked+"    →    "+book.correction.word,38,PAPER,true,false,w-64.)
        label(line2,book.correction.source+" предлагает исправить написание. Принять?",25,PALE,false,false,w-64.)
        button("reject",first,"Ввести заново" if book.attempt==1 else "Не засчитывать")
        button("approve",slot,"Исправить",true,28)
        return
    if phase=="offline":
        label(line,"Не удалось проверить «"+book.locked+"»",36,PAPER,true,false,w-64.)
        var offline="Повторите проверку или используйте вторую попытку." if book.attempt==1 else "Можно повторить проверку или пройти дальше без очков."
        label(line2,offline,25,PALE,false,false,w-64.)
        button("continue",first,"Ввести заново" if book.attempt==1 else "Без очков")
        button("check",slot,"Проверить ещё раз",true,26)
        return
    paint_timer(left,top.y,w)
    button("clue",Rect2(right-282.,top.y+30.,189.,58.),"Подсказка",false,23)
    var question=book.question().text
    var mid=top.y+(135. if h<=350. else 153.)
    var points=36 if h<=350. else 38
    var length=heavy.get_string_size(question,HORIZONTAL_ALIGNMENT_LEFT,-1,points).x
    if length>(w-64.)*1.1:
        var a=question.rfind(" ",question.length()/2+5)
        label(Vector2(left,mid-20),question.left(a),points-3,PAPER,true,false,w-64.)
        label(Vector2(left,mid+19),question.substr(a+1),points-3,PAPER,true,false,w-64.)
    else:label(Vector2(left,mid),question,points,PAPER,true,false,w-64.)
    var info="Две попытки    ·    Чем реже ответ, тем глубже спуск"
    if book.attempt==2:info="«"+book.rejected.left(27)+"» не засчитано. Осталась одна попытка."
    if not feedback.is_empty():info=feedback
    label(Vector2(left,bottom-147.),info,25,PALE if feedback.is_empty() and book.attempt==1 else AMBER,false,false,w-68.)
    var kc=Vector2(right-260,bottom-70)
    button("keys",Rect2(kc-Vector2(45,39),Vector2(90,78)),"")
    draw_rect(Rect2(kc-Vector2(23,15),Vector2(46,30)),PAPER,false,2.4,true)
    for i in 5:
        for j in 2:draw_circle(kc+Vector2(8*i-16,7*j-8),2.1,PAPER)
    draw_line(kc+Vector2(-11,8),kc+Vector2(11,8),PAPER,2.4)
    button("send",Rect2(right-201,bottom-109,201,77),"Ответить",true,27)

func draw_keyboard():
    var w=minf(size.x-120.,1220.)
    var gap=(size.y-key_top-52.)/4.
    var left=(size.x-w)*.5
    var step=w/12.
    box(Rect2(left-12.,key_top+2.,w+24.,gap*4.+24.),Color("#051626f9"),20)
    var rows=KEY_ROWS[layout]
    for i in rows.size():
        var row=rows[i]
        var start=(size.x-step*row.length())*.5
        for j in row.length():
            button(row[j],Rect2(start+j*step+3,key_top+13.+i*gap,step-6,gap-6),row[j].to_upper(),false,30)
    var y=key_top+13.+gap*3.
    for data in [["letters","РУС",0.,1.62],["english","EN",1.62,1.45],["numbers","123",3.07,1.45],["space","Пробел",4.52,4.],["erase","Стереть",8.52,2.],["keys","Готово",10.52,1.48]]:
        button(data[0],Rect2(left+data[2]*step+3,y,data[3]*step-6,gap-6),data[1],data[0]=="keys",22)

func _draw():
    if not book:return
    buttons.clear()
    viewport_marks()
    if phase=="review":draw_review()
    elif phase in ["menu","rank","pilots"]:draw_lobby()
    elif phase=="plunge":plunge_view()
    else:draw_terminal()
    if keyboard:draw_keyboard()

func emblem(id,c,hue):
    var dim=Color(hue,.45)
    match id:
        "ocean":
            for j in 3:
                var pts=PackedVector2Array()
                for i in 29:pts.append(c+Vector2((i-14)*1.55,j*10.-10.+4.*sin(i*.28+clock*2.+j*.53)))
                draw_polyline(pts,hue,3.,true)
        "atlas":
            draw_arc(c,20,0.,TAU,48,hue,2.4,true)
            draw_line(c-Vector2(20,0),c+Vector2(20,0),hue,2.,true)
            var pts=PackedVector2Array()
            for i in 41:pts.append(c+Vector2(9*cos(TAU*i/40.),20*sin(TAU*i/40.)))
            draw_polyline(pts,hue,2.,true)
        "mix":
            for j in 3:
                var height=10.+j*7.+4.*sin(clock*2.+j)
                var x=c.x+12.*(j-1)
                draw_line(Vector2(x,c.y-16.),Vector2(x,c.y+17.),dim,2.,true)
                draw_circle(Vector2(x,c.y-16.+height),4.3,hue)
        "cinema":
            draw_rect(Rect2(c+Vector2(-19,-8),Vector2(38,25)),hue,false,2.7,true)
            draw_line(c+Vector2(-20,-14),c+Vector2(18,-21),hue,6.,true)
            for i in 3:
                var v=c+Vector2(-13.+12.*i,-15.-2.*i)
                draw_line(v-Vector2(2,3),v+Vector2(2,3),INK,3.,true)
            draw_colored_polygon(PackedVector2Array([c+Vector2(-4,-3),c+Vector2(7,4),c+Vector2(-4,11)]),hue)
        "music":
            for i in 5:
                var x=c.x+9.*(i-2)
                var h=4.+(1.+sin(clock*3.2+i*1.76))*7.5
                draw_line(Vector2(x,c.y-h),Vector2(x,c.y+h),hue,4.,true)
        "games":
            var pts=PackedVector2Array()
            for v in [Vector2(-15,-12),Vector2(15,-12),Vector2(20,-5),Vector2(23,11),Vector2(18,16),Vector2(9,8),Vector2(-9,8),Vector2(-18,16),Vector2(-23,11),Vector2(-20,-5),Vector2(-15,-12)]:pts.append(c+v)
            draw_polyline(pts,hue,2.4,true)
            draw_line(c+Vector2(-15,-2),c+Vector2(-5,-2),hue,2.5,true)
            draw_line(c+Vector2(-10,-7),c+Vector2(-10,3),hue,2.5,true)
            draw_circle(c+Vector2(8,1),2.1,hue)
            draw_circle(c+Vector2(13,-5),2.1,hue)
        "cars":
            draw_arc(c,20.,0.,TAU,55,hue,3.,true)
            draw_circle(c,6.,hue)
            for i in 3:
                var v=Vector2.from_angle(PI*.5+TAU*i/3.+sin(clock)*.18)
                draw_line(c+v*5,c+v*19,hue,3.8,true)
        "sport":
            draw_arc(c,20.,0.,TAU,55,hue,2.7,true)
            for i in 3:
                var points=PackedVector2Array()
                for j in 19:points.append(c+Vector2.from_angle(-PI*.5+j*.068).rotated(TAU*i/3.)*17.-Vector2(0,-17.).rotated(TAU*i/3.))
                draw_polyline(points,hue,2.4,true)
        "animals":
            for i in 4:
                var a=(i-1.5)*.81
                draw_circle(c+Vector2(sin(a)*19.,-cos(a)*17.),4.7,hue)
            draw_circle(c+Vector2(0,7),8.8,hue)
            for side in [-1,1]:draw_circle(c+Vector2(7*side,11),6.6,hue)

func standing(row):
    if syncing:return "Считаем места…"
    if row.count<2:return "Ждём соперников"
    if row.rank<=0:return "Сыграйте матч"
    return "Топ %d%%   ·   %d из %d"%[row.top,row.rank,row.count]

func draw_lobby():
    var w=panel.size.x
    var x=panel.position.x
    var y=size.y*.5-218.
    var a=x+34.
    var b=x+w-34.
    var set=CHOICES[book.mode]
    var accent=Color(set[2])
    var r=Rect2(x,y,w,600.)
    box(r.grow(5.),Color("#02121c5a"),32)
    box(r,Color("#051729ef"),27,Color("#7fa8c365"))
    if phase=="rank":
        draw_rank(a,b,y)
        return
    if phase=="pilots":
        label(Vector2(a,y+55),"Кто играет?",38,PAPER,true)
        label(Vector2(a,y+111),"У каждого игрока свои матчи и рекорды на этом устройстве.",24,PALE)
        for i in book.PILOTS:
            var h=y+169.+i*80.
            var sum_pts=0
            for id in CHOICES:sum_pts+=int(book.cfg.get_value(book.id_for(i+1,id),"record_m",0))*10
            var on=i+1==book.player
            button("pilot_%d"%(i+1),Rect2(a,h,b-a,69),"",on)
            label(Vector2(a+26,h+34),"Игрок %d"%(i+1),28,INK if on else PAPER,true)
            label(Vector2(b-137,h+34),"%d очков"%sum_pts,25,INK if on else FOAM,true,true)
        button("menu",Rect2(b-260,y+501,260,70),"Назад")
        return
    label(Vector2(a,y+58),"Выберите тему",39,PAPER,true)
    if not online:button("pilots",Rect2(b-371,y+27,172,65),"Игрок %d"%book.player)
    button("rating",Rect2(b-184,y+27,184,65),"Рейтинг")
    var dx=(b-a+14.)/3.
    var i=0
    for id in CHOICES:
        var data=CHOICES[id]
        var active=book.mode==id
        var hue=Color(data[2])
        var tile=Rect2(a+dx*(i%3),y+111.+floorf(i/3.)*102.,dx-14.,91.)
        buttons["game_"+id]=tile
        var lit=active or tile.has_point(cursor)
        box(tile,Color("#10283b").lerp(hue,.145 if lit else .016),17,Color(hue,1. if active else (.46 if lit else .15)))
        var p=tile.position
        emblem(id,p+Vector2(44,47),hue)
        label(p+Vector2(83,46),data[0],30,hue if active else PAPER,true,false,tile.size.x-98.)
        if active:draw_circle(tile.end-Vector2(19,17),4.6,hue)
        i+=1
    label(Vector2(a,y+447),set[1],28,PAPER,true,false,w-66.)
    var ongoing=not book.done() and (book.station>0 or book.deadline>0. or not book.locked.is_empty())
    var spec="10 вопросов   ·   25 секунд   ·   2 попытки"
    label(Vector2(a,y+509),spec,23,PALE,false,false,w-439.)
    var personal="Рекорд  %d очков"%(book.best*10) if book.best else "Чем реже ответ, тем глубже спуск"
    label(Vector2(a,y+551),personal,24,accent,true,false,w-439.)
    button("start",Rect2(b-342,y+491,342,80),"Продолжить" if ongoing else "Начать",true,29)

func draw_rank(a,b,y):
    var scope="Ковчег" if online and not unsynced else "На устройстве"
    label(Vector2(a,y+56),"Рейтинг",38,PAPER,true)
    label(Vector2(a+208,y+59),scope,22,PALE)
    button("return",Rect2(b-178,y+24,178,64),"Назад")
    var dx=(b-a-14.)*.5
    button("theme",Rect2(a,y+106,dx,65),CHOICES[book.mode][0],not total_tab,25)
    button("overall",Rect2(b-dx,y+106,dx,65),"Все темы",total_tab,25)
    var rows=board.overall if total_tab else board.board
    var info=board.game if total_tab else board.match
    label(Vector2(a,y+207),"Сумма рекордов по всем темам" if total_tab else "Лучшие результаты в этой теме",23,PALE)
    if rows.is_empty():
        label(Vector2((a+b)*.5,y+328),"Здесь появятся первые результаты",32,PAPER,true,true)
        label(Vector2((a+b)*.5,y+387),"Завершите матч из десяти раундов, чтобы попасть в рейтинг.",24,PALE,false,true)
    for i in mini(5,rows.size()):
        var row=rows[i]
        var p=Vector2(a,y+255.+i*50.)
        if row.mine:box(Rect2(p-Vector2(0,22),Vector2(b-a,46)),Color("#19736e68"),9)
        var shade=FOAM if row.mine else PAPER
        label(p+Vector2(32,0),str(int(row.rank)),25,AMBER if row.rank==1 else PALE,true,true)
        label(p+Vector2(83,0),row.name+("   ·   вы" if row.mine else ""),25,shade,true,false,b-a-320.)
        label(Vector2(b-101,p.y),"%d очков"%row.score,24,shade,true,true)
    var caption="За все темы" if total_tab else ("За матч" if prior_phase=="result" and book.done() else "По рекорду")
    label(Vector2(a,y+541),caption+"    ·    "+standing(info),26,FOAM,true,false,b-a-230.)
    if online:
        button("update",Rect2(b-200,y+508,200,65),"Повторить" if unsynced else "Обновить")
    else:label(Vector2(b-106,y+541),"Игрок %d"%book.player,25,PALE,true,true)

func draw_finish(col):
    var y=panel.end.y-457.
    var a=panel.position.x+32.
    var b=panel.end.x-32.
    var run=book.record
    var width=panel.size.x
    var scope="Ковчег" if online and not unsynced else "На устройстве"
    box(Rect2(panel.position.x,y,width,457.),Color("#06192bf9"),26,Color("#6596ae9b"))
    label(Vector2(a,y+46),CHOICES[book.mode][0].to_upper()+"   /   ИТОГИ МАТЧА",23,FOAM,true)
    label(Vector2(b-115,y+46),scope,22,PALE,false,true)
    label(Vector2(a,y+107),"%d очков     ·     %d м     ·     %d из 10"%[book.metres*10,book.metres,book.solved],41,PAPER,true,false,width-66.)
    var tail=""
    if run.gain>0:tail=run.word+"   ·   +%d м"%run.gain
    else:tail="Подходит   ·   "+run.other
    label(Vector2(a,y+164),"Раунд 10   /   "+tail,24,col,true,false,width-66.)
    var dx=(b-a+14.)*.5
    for i in 2:
        var p=Vector2(a+i*dx,y+206.)
        box(Rect2(p,Vector2(dx-14.,112)),Color("#113249"),16)
        var info=board.match if i==0 else board.game
        var caption="Этот матч" if i==0 else "Все темы"
        label(p+Vector2(20,31),caption+"   ·   %d очков"%info.score,23,PALE,false,false,dx-54.)
        label(p+Vector2(20,76),standing(info),30,FOAM if i==0 else AMBER,true,false,dx-54.)
    var step=(b-a+14.)/4.
    for i in 4:button(["menu","rating","review","retry"][i],Rect2(a+i*step,y+349,step-14.,75),["Темы","Рейтинг","Разбор","Ещё матч"][i],i==3,25)

func draw_review():
    var w=panel.size.x
    var x=panel.position.x
    var y=size.y*.5-231.
    var a=x+34.
    var b=x+w-34.
    var r=book.recap[review_index]
    box(Rect2(x,y,w,625.),Color("#051729f7"),27,Color("#7fa8c365"))
    label(Vector2(a,y+53),"Разбор матча",36,PAPER,true)
    button("review_back",Rect2(b-185,y+24,185,63),"К итогам")
    var dx=(b-a+10.)/book.ROUNDS
    for i in book.ROUNDS:
        var q=book.recap[i]
        var col=grade_color(q.rank) if q.gain>0 else Color("#8297a4")
        var tile=Rect2(a+dx*i,y+111.,dx-10.,76.)
        buttons["round_%d"%i]=tile
        box(tile,Color(col,.21 if review_index==i else .055),12,col if review_index==i else Color(col,.22))
        label(tile.get_center()-Vector2(0,7),str(i+1),26,PAPER,true,true)
        var rail=tile.size.x-22.
        draw_line(tile.position+Vector2(11,60),tile.position+Vector2(11+rail,60),Color(col,.14),4.,true)
        if q.gain>0:draw_line(tile.position+Vector2(11,60),tile.position+Vector2(11+rail*sqrt(q.gain/700.),60),col,4.,true)
    var topic=topic_title(book.questions[review_index].topic)
    label(Vector2(a,y+228.),"РАУНД %02d   /   %s"%[review_index+1,topic.to_upper()],21,FOAM,true)
    var qtext=r.question
    if heavy.get_string_size(qtext,HORIZONTAL_ALIGNMENT_LEFT,-1,30).x>b-a:
        var split=qtext.rfind(" ",qtext.length()/2+5)
        label(Vector2(a,y+273.),qtext.left(split),30,PAPER,true,false,b-a)
        label(Vector2(a,y+311.),qtext.substr(split+1),30,PAPER,true,false,b-a)
    else:label(Vector2(a,y+289.),qtext,30,PAPER,true,false,b-a)
    var other=book.reward(r.other_rank)
    var own=r.word
    if own.is_empty():own="Время вышло" if r.status=="timeout" else "Без ответа"
    for j in 2:
        var v=Vector2(a,y+352.+83.*j)
        var hue=grade_color(r.other_rank) if j==1 else (grade_color(r.rank) if r.gain>0 else ALERT)
        box(Rect2(v,Vector2(b-a,72)),Color(hue,.085),12)
        var caption="Твой ответ" if j==0 else ("Глубже" if other>r.gain else "Сравнение")
        label(v+Vector2(18,36),caption,22,PALE)
        label(v+Vector2(190,36),own if j==0 else r.other,26,PAPER,true,false,b-a-394.)
        label(Vector2(b-93,v.y+36),"+%d м"%(r.gain if j==0 else other),28,hue,true,true)
    button("review_prev",Rect2(a,y+534,176,64),"Назад")
    button("review_next",Rect2(b-176,y+534,176,64),"Дальше",true)
    var note=quality(r.rank)+" ответ" if r.gain>0 else "За раунд 0 очков"
    if board.has("frequency") and board.frequency.size()==book.ROUNDS:
        var count=board.frequency[review_index]
        if count.total>=2 and r.gain>0:note="Так ответили %d из %d игроков"%[count.same,count.total]
    label(Vector2((a+b)*.5,y+565.),note,23,PALE,false,true,b-a-386.)
