extends SceneTree
# Run with a graphics device, --script <absolute path> -- --dive-test [--web-test --mobile-test].
var world
var hero
var game
var failures=0

func expect(value,context):
    if not value:
        failures+=1
        push_error("Playtest failed: "+context)

func _initialize():
    if "--dive-test" in OS.get_cmdline_user_args():run.call_deferred()
    else:quit(2)

func tap(pos):
    for pressed in [true,false]:
        var event=InputEventScreenTouch.new()
        event.position=pos
        event.index=0
        event.pressed=pressed
        root.push_input(event,true)
    await RenderingServer.frame_post_draw

func key(code,letter=0):
    for pressed in [true,false]:
        var event=InputEventKey.new()
        event.keycode=code
        event.physical_keycode=code
        event.unicode=letter
        event.pressed=pressed
        root.push_input(event,true)
    await RenderingServer.frame_post_draw

func click(tag):
    var d=world.dive
    if not d or not d.buttons.has(tag):
        expect(false,"missing button "+tag)
        return
    await tap(d.buttons[tag].get_center()*d.scale)

func approach():
    for i in 26:
        hero.virtual=Vector2.UP
        hero.step(1./60.)
        game.step(1./60.)
    hero.virtual=Vector2.ZERO
    expect(game.can_dive(),"reach console by walking")

func run():
    world=load("res://bay.tscn").instantiate()
    root.add_child(world)
    current_scene=world
    game=world.matchplay
    hero=world.pilot
    world.set_process(false)
    for i in 5:await RenderingServer.frame_post_draw
    var c=world.cam.unproject_position(hero.actor.position+Vector3.UP*1.285).x/root.get_visible_rect().size.x
    expect(absf(c-.5)<.065,"camera framing")
    await tap(game.hud.dive_rect().get_center())
    expect(hero.level_id==2,"quick travel")
    approach()
    await tap(game.hud.terminal_rect().get_center())
    var d=world.dive
    if not d:
        expect(false,"start")
        quit(1)
        return
    expect(not game.hud.visible and not hero.visible and d.ocean.cam.current,"isolation")
    await click("keys")
    for letter in "дельфин":await click(letter)
    expect(d.field.text=="дельфин","letters")
    await click("send")
    expect(d.book.found.size()==1 and d.book.points>0,"submit")
    await click("keys")
    for letter in "дельфины":await click(letter)
    await click("send")
    expect(d.book.found.size()==1,"duplicate")
    await click("keys")
    await click("skip")
    expect(d.book.station==1,"deeper")
    await click("skip")
    await click("next")
    expect(d.book.station==2 and d.book.solved==1,"pass")
    await click("exit")
    expect(world.dive==null and game.hud.visible and hero.visible and world.cam.current,"disembark")
    await key(KEY_E,101)
    d=world.dive
    expect(d and d.field.text.is_empty(),"launch without leaking E")
    if not d:
        quit(1)
        return
    for ch in "rbn":await key(ch.to_upper().unicode_at(0),ch.unicode_at(0))
    expect(d.field.text=="rbn","hardware input")
    await key(KEY_ENTER)
    expect(d.book.found.size()==1,"hardware submit")
    await key(KEY_ESCAPE)
    expect(not world.dive and (world.quality_menu==null or not world.quality_menu.opened),"close")
    await key(KEY_P)
    expect(hero.level_id==0 and hero.at.distance_to(Vector2(-1.32,-2.47))<.1,"return")
    game.start_circle(false)
    await key(KEY_P)
    expect(hero.level_id==0,"no teleport in match")
    print("DEPTH_PLAY_CHECK camera ",c," / travel, keyboard, touch, exit, match / ",failures," failures")
    quit(1 if failures>0 else 0)
