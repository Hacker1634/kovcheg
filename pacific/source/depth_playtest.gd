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
    await click("game_ocean")
    await click("start")
    await click("keys")
    for letter in "дельфни":await click(letter)
    expect(d.field.text=="дельфни","letters")
    await click("send")
    expect(d.phase=="confirm" and not d.field.visible,"typo")
    await click("approve")
    expect(d.phase=="plunge" and d.book.metres==12,"single answer")
    d.submit()
    expect(d.book.metres==12 and d.book.station==1,"no second submit")
    var prev=0.
    var start_y=d.ocean.cam.position.y
    for i in 390:
        if d.phase=="result":break
        await RenderingServer.frame_post_draw
        var distance=d.ocean.displayed_depth()
        expect(distance>=prev,"depth monotonic")
        prev=distance
    expect(d.phase=="result" and d.ocean.cam.position.y<start_y-8.,"real descent")
    d.elapsed=1.
    await click("next")
    d.book.deadline=1.
    await RenderingServer.frame_post_draw
    await RenderingServer.frame_post_draw
    expect(d.book.station==2 and d.book.solved==1 and d.book.metres==12,"timeout")
    await click("exit")
    expect(world.dive==null and game.hud.visible and hero.visible and world.cam.current,"disembark")
    await key(KEY_E,101)
    d=world.dive
    expect(d and d.field.text.is_empty(),"launch without leaking E")
    if not d:
        quit(1)
        return
    await click("game_ocean")
    await key(KEY_ENTER)
    for ch in "rbn":await key(ch.to_upper().unicode_at(0),ch.unicode_at(0))
    expect(d.field.text=="rbn","hardware input")
    await key(KEY_ENTER)
    expect(d.phase=="confirm","keyboard layout")
    await click("approve")
    expect(d.phase=="plunge" and d.book.solved==1,"hardware submit")
    d.ocean.move_to(d.book.metres,true)
    for i in 3:await RenderingServer.frame_post_draw
    for theme in d.CHOICES:
        d.action("menu")
        await RenderingServer.frame_post_draw
        await click("game_"+theme)
        await click("start")
        if d.phase=="result":d.begin_round()
        var misses=0
        while not d.book.done() and misses<11:
            misses+=1
            if d.phase=="result":d.begin_round()
            expect(d.phase=="input" and d.field.visible,"free input "+theme)
            if d.phase!="input":break
            var best=d.book.question().answers.back()
            d.field.text=best[0]
            d.submit()
            expect(d.phase=="plunge","answer "+theme)
            d.ocean.move_to(d.book.metres,true)
            for i in 3:await RenderingServer.frame_post_draw
        expect(d.book.done() and d.book.recap.size()==10,"match complete "+theme)
        await click("review")
        expect(d.phase=="review","open recap "+theme)
        await click("round_9")
        expect(d.review_index==9,"last round "+theme)
        await click("review_back")
        await click("rating")
        expect(d.phase=="rank","open rating")
        await click("return")
    await key(KEY_ESCAPE)
    expect(not world.dive and (world.quality_menu==null or not world.quality_menu.opened),"close")
    await key(KEY_P)
    expect(hero.level_id==0 and hero.at.distance_to(Vector2(-1.32,-2.47))<.1,"return")
    game.start_circle(false)
    await key(KEY_P)
    expect(hero.level_id==0,"no teleport in match")
    print("DEPTH_PLAY_CHECK camera ",c," / travel, keyboard, touch, exit, match / ",failures," failures")
    quit(1 if failures>0 else 0)
