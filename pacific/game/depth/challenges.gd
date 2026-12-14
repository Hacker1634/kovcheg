extends RefCounted
## Touch-only stations. The logbook owns attempts, the deadline and score.

const TONES=[Color("#72f5da"),Color("#ffc96e"),Color("#87c9ff"),Color("#d5a5ff")]
const FADED=Color("#789caf")
const BED=Color("#0c2437")
const BANKS={
    "lab":["units","solids"],
    "solids":["units","hardness"],
    "units":["solids","hardness"],
    "hardness":["lab"],
    "fossils":["ice"],
    "ice":["fossils"],
}
static var banks={}
var rng=RandomNumberGenerator.new()
var kind=""
var prompt=""
var answer=""
var choices=[]
var route=[]
var pieces=[]
var used=[]
var cursor=0
var blocked=-1
var wrong=-1
var finished=false
var watching=false
var replay_at=0.
var elapsed=0.
var pressed=-1
var pressed_at=-1.


func prepare(mode:String,question:Dictionary,seed_value:int):
    kind=mode
    prompt=question.text
    rng.seed=seed_value
    choices=[]
    route=[]
    pieces=[]
    used=[]
    cursor=0
    wrong=-1
    blocked=-1
    pressed=-1
    pressed_at=-1.
    finished=false
    watching=kind=="orbit"
    elapsed=0.
    replay_at=0.
    var rows=question.answers.duplicate()
    _shuffle(rows)
    answer=rows[0][0]
    match kind:
        "orbit":
            # The first three flashes visit different beacons. Later a beacon
            # can recur, but it never lights twice in succession.
            for i in 4:choices.append(rows[i][0])
            var order=[0,1,2,3]
            _shuffle(order)
            route=order.slice(0,3)
            for i in 2:
                var next=rng.randi_range(0,2)
                if next>=route.back():next+=1
                route.append(next)
            answer=choices[route.back()]
        "lab":
            _samples(question)
        "archive":
            _split_title()


func _shuffle(items:Array):
    for i in range(items.size()-1,0,-1):
        var k=rng.randi_range(0,i)
        var swap=items[i]
        items[i]=items[k]
        items[k]=swap


func _names(row:Array)->Array:
    var result=[]
    for i in row.size():
        if i==1:continue # rarity
        var text=str(row[i]).to_lower().replace("ё","е")
        for separator in [" ","-","’","'","·","."]:text=text.replace(separator,"")
        if not text.is_empty():result.append(text)
    return result


func _samples(question:Dictionary):
    if banks.is_empty():
        var data=JSON.parse_string(FileAccess.get_file_as_string("res://depth/catalog.json"))
        for q in data.questions:
            if q.id in ["lab","units","solids","hardness","ice","fossils"]:
                banks[q.id]=q.answers
    var exclude={}
    for row in question.answers:
        for name in _names(row):exclude[name]=true
    var pool=[]
    for source in BANKS.get(question.id,["lab"]):
        for row in banks[source]:
            # Stay with common, well-described elements for distractors.
            if source=="lab" and row[1]>55:continue
            pool.append(row)
    _shuffle(pool)
    choices=[answer]
    for row in pool:
        var names=_names(row)
        if names.any(func(s):return exclude.has(s)):continue
        choices.append(row[0])
        for name in names:exclude[name]=true
        if choices.size()==4:break
    _shuffle(choices)


func _split_title():
    # Keep whole words where possible. Long titles get at most five tiles
    # and identical fragments are interchangeable, even after a retry.
    pieces=Array(answer.to_upper().replace("-"," ").split(" ",false))
    while pieces.size()>5:
        var shortest=0
        for i in range(1,pieces.size()-1):
            if pieces[i].length()+pieces[i+1].length()<pieces[shortest].length()+pieces[shortest+1].length():
                shortest=i
        pieces[shortest]+=" "+pieces[shortest+1]
        pieces.remove_at(shortest+1)
    var count=clampi(ceili(answer.length()/4.),mini(3,answer.length()),5)
    while pieces.size()<count:
        var longest=0
        for i in pieces.size():
            if pieces[i].length()>pieces[longest].length():longest=i
        var term=pieces[longest]
        if term.length()<2:break
        var cut=ceili(term.length()*.5)
        pieces[longest]=term.left(cut)
        pieces.insert(longest+1,term.substr(cut))
    choices=pieces.duplicate()
    _shuffle(choices)
    if choices==pieces:choices.append(choices.pop_front())


func retry():
    # A rejected archive tile may still belong in a later position.
    if kind=="orbit":
        cursor=0
        replay_at=0.
        elapsed=0.
        watching=true
    else:
        blocked=wrong
    wrong=-1
    pressed=-1


func pick(key:String)->String:
    if finished or wrong>=0 or watching or key.length()!=5 or not key.begins_with("pick"):
        return ""
    if not key.right(1).is_valid_int():return ""
    var i=int(key.right(1))
    if kind=="orbit" and i==4:
        replay_at=elapsed
        cursor=0
        watching=true
        return ""
    if i>=choices.size() or i in used or i==blocked:return ""
    var correct=false
    match kind:
        "lab":correct=choices[i]==answer
        "orbit":correct=route[cursor]==i
        "archive":correct=choices[i]==pieces[cursor]
    if not correct:
        wrong=i
        return "!"
    pressed=i
    pressed_at=elapsed
    blocked=-1
    cursor+=1
    if kind=="archive":
        used.append(i)
        if cursor<pieces.size():return ""
    if kind=="orbit" and cursor<route.size():return ""
    finished=true
    return answer


func paint(ui):
    var r=Rect2(ui.panel.position+Vector2(32,95),ui.panel.size-Vector2(64,117))
    elapsed=ui.elapsed
    ui.label(r.position+Vector2(0,18),prompt,30,ui.PAPER,true,false,r.size.x)
    match kind:
        "lab":_lab(ui,r)
        "archive":_archive(ui,r)
        "orbit":_orbit(ui,r)


func _instruction(ui,r:Rect2,text:String,reserved=0.):
    var retrying=ui.book.attempt>1
    if retrying:text="Второй шанс   ·   "+text
    ui.label(r.position+Vector2(0,59),text,23,ui.AMBER if retrying else ui.PALE,false,false,r.size.x-reserved)


func _slot(r:Rect2,top:float,i:int)->Rect2:
    var w=(r.size.x+14.)/choices.size()
    return Rect2(r.position+Vector2(w*i,top),Vector2(w-14.,r.size.y-top))


func _card(ui,i:int,slot:Rect2,lamp=false):
    var key="pick%d"%i
    if i in used or i==blocked or watching:
        ui.box(slot,BED,14,Color(ui.ALERT,.53) if i==blocked else Color(ui.PALE,.12))
    else:
        ui.button(key,slot,"")
    if lamp:
        ui.box(slot,Color("#145259"),14,ui.FOAM)
    if pressed==i and elapsed-pressed_at<.3:
        # Palette steps keep the terminal's StyleBox cache bounded.
        var k=snappedf(1.-clampf((elapsed-pressed_at)/.3,0.,1.),.1)
        ui.box(slot,Color(ui.FOAM,.16*k),14,Color(ui.FOAM,.85*k))


func _title(ui,i:int,slot:Rect2,accent:Color):
    var letters=choices[i].split(" ",false)
    var p=Vector2(slot.get_center().x,slot.end.y-32.)
    if letters.size()>=2 and choices[i].length()>12:
        ui.label(p-Vector2(0,11),letters[0],22,accent,true,true,slot.size.x-24.)
        ui.label(p+Vector2(0,12)," ".join(letters.slice(1)),22,accent,true,true,slot.size.x-24.)
    else:
        ui.label(p,choices[i],25,accent,true,true,slot.size.x-26.)


func _orbit(ui,r:Rect2):
    var station=clampi(ui.book.station,0,4)
    var length=3+floori(station*.5)
    if route.size()>length:
        route.resize(length)
        answer=choices[route.back()]
    var beat=.81-.045*station
    var t=(elapsed-replay_at-.25)/beat
    watching=t<route.size()
    var step=floori(t)
    var lit=-1
    if step>=0 and watching and fposmod(t,1.)<.81:lit=route[step]
    _instruction(ui,r,"Запомни порядок вспышек" if watching else "Повтори в том же порядке",375.)
    var edges=r.end.x-356.
    for j in route.size():
        var c=Vector2(edges+j*32.,r.position.y+59.)
        var filled=(j<=step if watching else j<cursor)
        ui.draw_circle(c,7.,ui.FOAM if filled else Color("#305269"),true,-1.,true)
        if j==cursor and not watching:
            ui.draw_arc(c,11.,0,TAU,24,ui.FOAM,1.8,true)
    if not watching:
        ui.button("pick4",Rect2(r.end.x-173.,r.position.y+36.,173.,46.),"Показать ещё",false,21)
    for i in 4:
        var slot=_slot(r,89.,i)
        var glow=lit==i
        _card(ui,i,slot,glow)
        var c=slot.position+Vector2(slot.size.x*.5,(slot.size.y-53.)*.5)
        var tone=ui.FOAM if glow else TONES[i]
        var pulse=sin(PI*fposmod(t,1.)/.81) if glow else 0.
        var a=.6*i-.87
        var rad=minf(42.,(slot.size.y-57.)*.44)
        var path=PackedVector2Array()
        for j in 41:
            var u=TAU*j/40.
            path.append(c+Vector2(rad*1.17*cos(u),rad*.53*sin(u)).rotated(a))
        ui.draw_polyline(path,Color(tone,.9 if glow else .51),2.,true)
        var angle=ui.clock*(1.16+i*.18)+2*i
        var satellite=c+Vector2(rad*1.17*cos(angle),rad*.53*sin(angle)).rotated(a)
        ui.draw_circle(satellite,5.,tone,true,-1.,true)
        var radius=rad*(.32+.25*pulse)
        for j in 3:
            ui.draw_circle(c,radius*(1.4+j*.47),Color(tone,.085+.067*pulse),true,-1.,true)
        ui.draw_circle(c,radius,tone,true,-1.,true)
        ui.draw_circle(c-Vector2.ONE*radius*.28,radius*.32,Color(ui.PAPER,.56),true,-1.,true)
        _title(ui,i,slot,ui.FOAM if glow else ui.PAPER)


func _lab(ui,r:Rect2):
    _instruction(ui,r,"Выбери подходящий образец" if blocked<0 else "Выбери другой образец")
    for i in 4:
        var slot=_slot(r,84.,i)
        _card(ui,i,slot)
        var c=slot.position+Vector2(slot.size.x*.5,(slot.size.y-55.)*.5)
        var tone=TONES[i] if i!=blocked else FADED
        var path=PackedVector2Array()
        for v in [Vector2(-10,-31),Vector2(-10,-12),Vector2(-33,23),Vector2(-32,30),
                Vector2(-27,33),Vector2(27,33),Vector2(32,30),Vector2(33,23),Vector2(10,-12),Vector2(10,-31)]:
            path.append(c+v)
        var fluid=PackedVector2Array()
        for j in 13:
            var x=j*3.-18.
            fluid.append(c+Vector2(x,6.+2.6*sin(ui.clock*3.+x*.14+i*1.6)))
        for v in [Vector2(29,24),Vector2(27,29),Vector2(-27,29),Vector2(-29,24)]:
            fluid.append(c+v)
        ui.draw_colored_polygon(fluid,Color(tone,.82))
        ui.draw_polyline(path,Color(tone,.9),2.6,true)
        ui.draw_line(c+Vector2(-14,-31),c+Vector2(14,-31),tone,4.,true)
        ui.draw_line(c+Vector2(-6,-26),c+Vector2(-6,-14),Color(ui.PAPER,.5),1.8,true)
        for j in 4:
            var f=fposmod(ui.clock*(.41+j*.13)+i*.61+j*.28,1.)
            var p=c+Vector2(sin(j*2.7+f*6.)*7.,24.-47.*f)
            ui.draw_circle(p,2.+j*.55,Color(ui.PAPER,1.-f),true,-1.,true)
        if i==blocked:
            ui.draw_line(c+Vector2(-36,31),c+Vector2(36,-31),ui.ALERT,3.8,true)
        _title(ui,i,slot,ui.PAPER if i!=blocked else FADED)


func _archive(ui,r:Rect2):
    _instruction(ui,r,"Нажимай на фрагменты в правильном порядке")
    var title=answer.to_upper()
    var letters=0
    for i in cursor:letters+=pieces[i].replace(" ","").length()
    var fresh=pieces[cursor-1].replace(" ","").length() if cursor>0 else 0
    var settle=smoothstep(.0,.24,elapsed-pressed_at)
    var step=minf(33.,r.size.x/(title.length()+1))
    var width=step*(title.length()-1)
    var x=r.get_center().x-width*.5
    var y=r.position.y+114.
    var pos=0
    for ch in title:
        if ch=="-":
            ui.label(Vector2(x,y),"–",25,ui.PALE,true,true)
        elif ch!=" ":
            if pos<letters:
                var drop=1.-settle if pos>=letters-fresh else 0.
                ui.label(Vector2(x,y+drop*12.),ch,32,ui.FOAM.lerp(ui.AMBER,drop),true,true,step)
            else:
                var col=Color(ui.AMBER,.78+.22*sin(ui.clock*6.)) if pos==letters else FADED
                ui.draw_line(Vector2(x-step*.36,y+11),Vector2(x+step*.36,y+11),col,3.,true)
            pos+=1
        x+=step
    for i in choices.size():
        var slot=_slot(r,150.,i)
        _card(ui,i,slot)
        var c=slot.get_center()
        if i in used:
            ui.draw_polyline(PackedVector2Array([c+Vector2(-14,0),c+Vector2(-3,10),c+Vector2(14,-11)]),ui.FOAM,3.4,true)
        else:
            ui.label(c,choices[i],31,FADED if i==blocked else ui.PAPER,true,true,slot.size.x-24.)
            if i==blocked:
                ui.draw_line(c-Vector2(slot.size.x*.36,0),c+Vector2(slot.size.x*.36,0),ui.ALERT,2.4,true)
