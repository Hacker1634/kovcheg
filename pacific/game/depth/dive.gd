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
const KEY_ROWS=[["йцукенгшщзхъ","фывапролджэ","ячсмитьбюё"],["qwertyuiop","asdfghjkl","zxcvbnm"],["1234567890","-.,':"]]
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
var tint=PALE
var pending=""
var clock=0.
var dust=[]
var prev_auto_quit=false
var test_mode=false
var review=false
var flash=0.

func begin(world):
    street=world
    test_mode="--dive-test" in OS.get_cmdline_user_args()
    book=Logbook.new(test_mode)
    review=book.found.size()>=3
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
    ocean.move_to(book.depth(),true)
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
    field.text_changed.connect(func(_value):
        if not pending.is_empty():
            pending=""
            feedback="")
    add_child(field)
    var random=RandomNumberGenerator.new()
    random.seed=871
    for i in 168:dust.append(Vector4(random.randf(),random.randf(),random.randf_range(.33,1.9),random.randf()))
    get_viewport().size_changed.connect(arrange)
    arrange()
    if field.visible:field.grab_focus()

func arrange():
    var window=get_viewport().get_visible_rect().size
    var factor=minf(window.x/1090.,window.y/900.)
    scale=Vector2.ONE*factor
    size=window/factor
    var w=minf(size.x*(.875 if size.y>size.x else .82),1124.)
    var h=330. if size.y<1200. else 387.
    if keyboard:key_top=size.y-(355. if size.y<1200. else 475.)
    else:key_top=size.y-maxf(49.,.069*size.y)
    panel=Rect2(roundf((size.x-w)*.5),roundf(key_top-h),w,h)
    field.position=panel.position+Vector2(32.,h-109.)
    field.size=Vector2(w-384.,77.)
    field.visible=not book.done() and not review
    queue_redraw()

func _notification(what):
    if what==NOTIFICATION_WM_GO_BACK_REQUEST and is_node_ready() and street:
        back()

func back():
    if keyboard:
        keyboard=false
        arrange()
    else:
        book.save()
        get_tree().quit_on_go_back=prev_auto_quit
        street.surface()

func handle(e):
    if e is InputEventKey and e.pressed:
        var k=e.keycode
        if k==KEY_ESCAPE:
            if not e.echo:back()
            get_viewport().set_input_as_handled()
        elif k in [KEY_ENTER,KEY_KP_ENTER]:
            if not e.echo:
                if review:descend()
                elif not book.done() and field.text.strip_edges().is_empty() and not book.found.is_empty():descend()
                elif not book.done():submit()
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
    match key:
        "exit","surface":
            keyboard=false
            back()
            return
        "sound":
            book.sound=not book.sound
            ocean.sound(book.sound)
            book.save()
        "send":submit()
        "clue":
            pending=""
            say(book.hint(),AMBER)
        "next":descend()
        "skip":
            if book.found.is_empty():
                review=true
                keyboard=false
                pending=""
                arrange()
            else:descend()
        "cancel":
            review=false
            arrange()
        "record":
            book.log_word(pending)
            field.clear()
            pending=""
            say("Сохранено на этом устройстве. Можно ответить ещё раз.",FOAM)
        "retry":
            book.restart()
            new_station()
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
            pending=""
            feedback=""
        _:
            if key.length()==1:
                if field.has_selection():field.delete_text(field.get_selection_from_column(),field.get_selection_to_column())
                field.insert_text_at_caret(key)
    if field.visible:field.grab_focus()
    queue_redraw()

func say(message,color):
    feedback=message
    tint=color

func submit():
    if book.done() or review:return
    var word=field.text.strip_edges()
    if book.normalize(word).is_empty():
        if not book.found.is_empty():descend()
        else:say("Напишите слово или откройте подсказку.",PALE)
        return
    var row=book.find_answer(word)
    pending=""
    if not row:
        say("В словаре нет такого ответа. Записать?",ALERT)
        pending=word
        field.select_all()
        ocean.ping(false)
        return
    if not book.accept(row):
        say("«"+str(row[0])+"» уже есть. Попробуйте другой ответ.",AMBER)
        field.select_all()
        return
    field.clear()
    keyboard=false
    flash=1.
    ocean.ping(true)
    var pts=book.score(row)
    say(("Редкая находка!   " if pts>=75 else "")+str(row[0])+"   +"+str(pts)+"   ·   "+("Можно погрузиться или ответить ещё" if book.found.size()<3 else "Все три найдены"),FOAM)
    if book.found.size()==3:review=true
    arrange()

func descend():
    if book.done():return
    var samples=[]
    if book.found.is_empty():samples=book.question().answers.slice(0,3).map(func(entry):return entry[0])
    book.advance()
    new_station()
    if not samples.is_empty():say("Прошлый вопрос   ·   "+"   /   ".join(samples),PALE)

func new_station():
    keyboard=false
    review=false
    feedback=""
    pending=""
    field.clear()
    arrange()
    ocean.move_to(book.depth())
    if field.visible:field.grab_focus()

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
    clock+=minf(dt,.06)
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
        draw_arc(c,40.+(1.-flash)*225.,.0,TAU,85,Color(.38,1.,.86,.35*flash),2.6,true)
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
    var level=lerpf(ocean.target,ocean.previous,smoothstep(.0,1.,ocean.descent))
    var area="Солнечный риф"
    if level>=150.:area="Сумеречные воды"
    if level>=900.:area="Синий каньон"
    if level>=2500.:area="Ночная равнина"
    if level>=5000.:area="Сад медуз"
    if level>=8000.:area="Впадина «Ковчег»"
    label(Vector2(x,y+81),"%d м"%roundi(level),55,PAPER,true)
    if not keyboard or size.y>=1200.:label(Vector2(x,y+133),area,23,PALE)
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
    var score="%d"%book.points
    label(Vector2(right-40,y+91),"ОЧКИ",18,PALE,true,true)
    label(Vector2(right-40,y+134),score,36,AMBER,true,true)
    if keyboard and size.y<1200.:return
    var middle=maxf(y+283.,(panel.position.y+212.)*.5)
    for i in range(-9,10):
        var p=Vector2(x,middle+i*13.)
        draw_line(p,p+Vector2(24 if i%3==0 else 10,0),Color(.74,.96,1.,.7-.036*abs(i)),2.)
    var mark=Vector2(x+31,middle)
    draw_colored_polygon(PackedVector2Array([mark,mark+Vector2(13,7),mark+Vector2(13,-7)]),AMBER)

func draw_terminal():
    var top=panel.position
    var w=panel.size.x
    var h=panel.size.y
    var bottom=top.y+h
    var left=top.x+32.
    var right=top.x+w-32.
    box(panel.grow(4.),Color("#05112177"),30)
    box(panel,Color("#06192bf6"),26,Color("#6596ae9b"))
    var progress=float(book.station)/book.questions.size()
    var rail=Rect2(left,top.y+11,w-64.,3.)
    draw_rect(rail,Color("#224154"))
    draw_rect(Rect2(rail.position,Vector2(rail.size.x*progress,3)),FOAM)
    if book.done():
        label(top+Vector2(32,59),"ЖУРНАЛ   /   КОВЧЕГ",22,AMBER,true)
        label(top+Vector2(32,122),"Достигнуто дно впадины",42,PAPER,true)
        label(top+Vector2(32,187),"Станций с ответами   %d из %d      •      Очки   %d      •      Рекорд   %d"%[book.solved,book.station,book.points,book.best],25,PALE)
        button("surface",Rect2(left,bottom-104,310,73),"На нижнюю палубу")
        button("retry",Rect2(right-410,bottom-104,410,73),"Новая экспедиция",true,27)
        return
    label(Vector2(left,top.y+56),"СТАНЦИЯ  %02d   /   %02d"%[book.station+1,book.questions.size()],22,FOAM,true)
    for i in 3:
        var p=Vector2(left+262.+i*26.,top.y+55.)
        draw_circle(p,7.,AMBER if i<book.found.size() else Color("#385769"),true,-1.,true)
    if review:
        if book.found.is_empty():
            label(Vector2(left,top.y+122),"Пропустить станцию без очков?",36,PAPER,true)
            label(Vector2(left,top.y+184),"Можно вернуться к вопросу или перейти к следующему.",26,PALE,false,false,w-64.)
            button("cancel",Rect2(left,bottom-109,310,77),"Ещё подумать")
        else:
            label(Vector2(left,top.y+122),"Собрано три ответа",38,PAPER,true)
            label(Vector2(left,top.y+185),"     ".join(book.found.map(func(row):return "%s  +%d"%[row[0],row[1]])),27,AMBER,true,false,w-64.)
        button("next",Rect2(right-345,bottom-109,345,77),"Погрузиться",true,28)
        return
    button("clue",Rect2(right-406,top.y+26,187,59),"Подсказка",false,23)
    button("skip",Rect2(right-207,top.y+26,207,59),"Пропустить" if book.found.is_empty() else "Погрузиться",not book.found.is_empty(),23)
    var question=book.question().text
    var mid=top.y+(128. if h<350. else 141.)
    var points=36 if h<350. else 38
    var length=heavy.get_string_size(question,HORIZONTAL_ALIGNMENT_LEFT,-1,points).x
    if length>w-64.:
        var a=question.rfind(" ",question.length()/2+5)
        label(Vector2(left,mid-20),question.left(a),points-3,PAPER,true,false,w-64.)
        label(Vector2(left,mid+19),question.substr(a+1),points-3,PAPER,true,false,w-64.)
    else:label(Vector2(left,mid),question,points,PAPER,true)
    var info="До трёх ответов. Чем реже ответ, тем больше очков."
    if book.found.size()>0:info="Найдено   ·   "+"   /   ".join(book.found.map(func(row):return row[0]))
    if not feedback.is_empty():info=feedback
    label(Vector2(left,bottom-146.),info,25,PALE if feedback.is_empty() else tint,false,false,w-(295. if not pending.is_empty() else 70.))
    if not pending.is_empty():button("record",Rect2(right-202,bottom-171,202,52),"В журнал",false,22)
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
    draw_terminal()
    if keyboard:draw_keyboard()
