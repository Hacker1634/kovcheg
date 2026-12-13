extends Node3D
## Pier 07. The pilot boat answers the bridge beacon and returns to the
## starboard berth. The signal is optional and is never a round win condition.
const CONSOLE=Vector2(4.65,-114.)
const ENTRY=Vector2(0.,-76.)
const PORT=Vector2(-18.,-94.)
const STBD=Vector2(18.,-94.)
const ARRIVAL=14.
var game
var boat
var marker
var beacon
var indicator
var horn
var surf
var sent=false
var timer=0.
var arrived=false
var greeted=false
var boarded=false
var discovered=false
var broadcast=""
var channel=""
var remaining=0.
var reward=0
var where=""
var task=""
var dest=Vector2.INF
var active=false
var can_signal=false
var clock=0.

func flare(p:Vector3,w:float):
    var spot=MeshInstance3D.new()
    var plane=QuadMesh.new()
    plane.size=Vector2.ONE*w
    var m=ShaderMaterial.new()
    m.shader=preload("res://lantern.gdshader")
    plane.material=m
    spot.mesh=plane
    spot.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
    add_child(spot)
    spot.position=p
    return spot

func setup(g):
    game=g
    boat=preload("res://art/rescue_launch.glb").instantiate()
    add_child(boat)
    var headland=flare(Vector3(174.,16.48,-151.),11.)
    headland.mesh.material.set_shader_parameter("tint",Color("#ffcf85"))
    beacon=flare(Vector3(.8,19.87,-114.),8.3)
    indicator=flare(Vector3(4.58,2.95,-114.),.63)
    marker=flare(Vector3(.62,3.8,0.),1.8)
    marker.reparent(boat,false)
    horn=AudioStreamPlayer.new()
    horn.stream=preload("res://art/foghorn.wav")
    horn.volume_db=-8.
    add_child(horn)
    surf=AudioStreamPlayer.new()
    surf.stream=preload("res://art/waterline.wav")
    surf.stream.loop_mode=AudioStreamWAV.LOOP_FORWARD
    surf.volume_db=-48.
    add_child(surf)
    reset()

func reset():
    sent=false
    arrived=false
    greeted=false
    boarded=false
    discovered=false
    timer=0.
    reward=0
    remaining=0.
    active=false
    can_signal=false
    dest=Vector2.INF
    indicator.show()
    boat.hide()
    beacon.hide()
    horn.stop()
    surf.stop()
    game.street.materials.surf.set_shader_parameter("launch",Vector3(500.,500.,0.))

func radio(sender,line,seconds):
    channel=sender
    broadcast=line
    remaining=seconds

func activate():
    if sent or not can_signal:return
    var hero=game.hero
    hero.actor.collect(angle_difference(hero.heading,hero.goal_yaw(CONSOLE-hero.at)))
    hero.auto_run=false
    if hero.left_id<0:hero.stick=Vector2.ZERO
    sent=true
    can_signal=false
    indicator.hide()
    beacon.show()
    boat.show()
    horn.play()
    reward=mini(50,ceili(100.-game.shield))
    game.shield=minf(100.,game.shield+reward)
    radio("РУБКА   /   ПЕРЕДАЧА" + ("    ·    ЩИТ +%d"%reward if reward>0 else ""),"Маяк включён. «Ласточка», приём!",3.5)
    game.hint_time=0.
    update_boat()

func update_boat():
    # An offshore approach followed by a turn parallel to the quay.
    var u=clampf(timer/ARRIVAL,0.,1.)
    var t=1.-pow(1.-u,1.42)
    var a=Vector2(124.,-146.)
    var b=Vector2(74.,-103.)
    var c=Vector2(32.55,-104.)
    var d=Vector2(32.55,-94.)
    var p=a.bezier_interpolate(b,c,d,t)
    var v=a.bezier_derivative(b,c,d,t).normalized()
    var drive=1.-smoothstep(.73,1.,u)
    boat.rotation=Vector3(.034*sin(clock*1.33),atan2(-v.y,v.x),.021*cos(clock*2.65)+.048*drive)
    boat.position=Vector3(p.x,-10.65+.062*sin(clock*2.3),p.y)
    if not arrived:game.street.materials.surf.set_shader_parameter("launch",Vector3(p.x,-p.y,drive))

func step(dt):
    var p=game.hero.at
    clock+=dt
    remaining=maxf(0.,remaining-dt)
    if p.y< -53.:
        if not surf.playing:surf.play()
        surf.volume_db=lerpf(-51.,-13.,smoothstep(53.,82.,-p.y))-(5. if game.hero.interiors.harbor.ceiling(p)<INF else 0.)
    elif surf.playing:surf.stop()
    if not discovered and game.hero.level_id==2:
        discovered=true
        radio("АРХИВ   /   ПОСЛЕ ШТОРМА","Здесь хранятся семена затопленных островов.",5.5)
    if not sent:
        indicator.visible=p.y< -103. and game.hero.actor.position.y>1.
        if not greeted and p.y< -61. and absf(p.x)<7.1:
            greeted=true
            radio("КАТЕР «ЛАСТОЧКА»   /   SOS","Шторм сбил нас с курса. На борту 12 человек.",5.)
        if not boarded and p.y< -101.5:
            boarded=true
            radio("«КОВЧЕГ»   /   БОРТОВОЙ ЖУРНАЛ","Катер ищет убежище. Включите маяк в рубке.",5.)
        return
    var prev=timer
    timer+=dt
    if prev<3.6 and timer>=3.6:
        radio("КАТЕР «ЛАСТОЧКА»   /   ПРИЁМ","Видим ваш огонь! Идём к правому причалу.",4.5)
    if not arrived or p.y< -53.:update_boat()
    if not arrived and timer>=ARRIVAL:
        arrived=true
        radio("ПРИЧАЛ 07   /   СВЯЗЬ ВОССТАНОВЛЕНА","Катер у причала. Все 12 человек в безопасности.",5.5)
        game.sounds.success.play()

func guide(p:Vector2):
    active=p.y<=-55. and (p.y<=-76. or absf(p.x)<7.2)
    # The vault corridor is under the console and shares its XZ coordinates.
    can_signal=not sent and game.hero.level_id==0 and p.distance_squared_to(CONSOLE)<3.24 and game.hero.rise<.12
    dest=Vector2.INF
    if not active:return
    var s=-p.y
    var x=p.x
    var h=game.hero.interiors.harbor.height(p)
    var side=-1. if x<=0. else 1.
    where="ПРИЧАЛ 07"
    if s>=102.:
        where="ГЛАВНАЯ ПАЛУБА"
        if h>=-2.26:where="ПРОГУЛОЧНАЯ ПАЛУБА"
        if h>=1.34:where="РУБКА"
    if game.hero.level_id==2:
        where="БАНК СЕМЯН"
        dest=Vector2(0.,-104.)
        return
    if sent:
        task="Спасено 12 человек" if arrived else "Катер идёт к причалу"
        if not arrived:dest=Vector2(32.55,-94.)
        return
    if s>=102. and s<105.38 and absf(x)<3.8:
        task="Войдите в банк семян"
        dest=Vector2(0.,-107.)
    elif s<89.8:
        task="Пройдите к трапам"
        dest=Vector2(0.,-94.)
    elif s<102.:
        task="Поднимитесь на борт"
        dest=PORT if side<0. else STBD
        if absf(absf(x)-18.)<1.53:dest=Vector2(18.*side,-104.)
    elif h< -2.251:
        task="Поднимитесь по лестнице"
        dest=Vector2(20.3*side,-114.)
        if absf(x)<19.48 and absf(114.-s)>2.:dest.y=-104. if s<114. else -124.
        if absf(114.-s)<1.76 and absf(x)<20.9:dest=Vector2(12.55*side,-114.)
    elif h<1.349:
        task="Лестница со стороны кормы"
        dest=Vector2(-12.29,-114.)
        if x> -7.48:
            dest.y=-107.52 if s<114. else -120.1
            if x>7. and absf(s-114.)<5.96:dest.x=11.85
        elif absf(s-114.)<1.58:dest=Vector2(-5.65,-114.)
    else:
        task="Включите маяк"
        dest=Vector2(-4.,-114.) if x< -4.5 and absf(s-114.)>1.3 else CONSOLE
