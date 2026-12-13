extends Node
## Minimal lifecycle bridge for the embedded single-player game.
var pause_callback
var paused=false
var previous_mute=false

func _ready():
    if not OS.has_feature("web"):return
    process_mode=Node.PROCESS_MODE_ALWAYS
    pause_callback=JavaScriptBridge.create_callback(set_suspended)
    var host=JavaScriptBridge.get_interface("window")
    host.pacificPause=pause_callback
    await RenderingServer.frame_post_draw
    var street=get_tree().current_scene
    if street and street.pilot.available:
        await prime_scene(street)
    await RenderingServer.frame_post_draw
    JavaScriptBridge.eval("window.dispatchEvent(new Event('pacific-ready'))",true)

# Compile the first-use character, equipment, indoor and ring passes behind
# the loader. Do not start a match, run opponents or consume any pickups.
func prime_scene(street):
    var g=street.matchplay
    var bots=g.bots
    var camera=street.cam
    var start=camera.transform
    street.set_process(false)
    bots.prepare_units(true)
    bots.show()
    for i in bots.units.size():
        var unit=bots.units[i]
        unit.show()
        unit.actor.position=street.pilot.actor.position+Vector3(i-2.,.65,-4.)
        unit.holder.position=unit.actor.position+Vector3(0.,1.,.5)
        unit.holder.show()
    var sample=g.BONUS.instantiate()
    g.add_child(sample)
    sample.position=street.pilot.actor.position+Vector3(0.,1.,-2.)
    var mark=g.drops[0].mark
    var initial_mark=mark.transform
    mark.position=sample.position-Vector3.UP*.9
    mark.show()
    g.set_ribbon(g.wall,g.center,g.radius)
    g.set_ribbon(g.ring,g.target,g.target_radius)
    g.wall.show()
    g.ring.show()
    var lamp=g.lamp
    lamp.position=street.pilot.actor.position+Vector3(0.,1.,-3.)
    lamp.light_energy=1.
    lamp.show()
    await RenderingServer.frame_post_draw
    sample.queue_free()
    mark.hide()
    mark.transform=initial_mark
    bots.reset()
    g.wall.hide()
    g.ring.hide()
    lamp.hide()
    lamp.light_energy=0.
    var lot=street.pilot.interiors.homes[0]
    camera.position=lot.world(-11.82,2.38,6.17)
    camera.look_at(lot.world(-6.46,1.02,5.51),Vector3.UP)
    street.update_lights()
    await RenderingServer.frame_post_draw
    # Compile the bay, moving foliage, glass and interior passes before
    # play. The pilot and all simulation state stay at the spawn point.
    camera.position=Vector3(0.,-6.7,-88.)
    camera.look_at(Vector3(0.,-3.,-109.))
    street.update_lights()
    await RenderingServer.frame_post_draw
    camera.position=Vector3(-4.,-4.16,-112.2)
    camera.look_at(Vector3(2.,-4.,-114.))
    street.update_lights()
    await RenderingServer.frame_post_draw
    camera.transform=start
    street.update_lights()
    street.set_process(true)

func set_suspended(args):
    var value=bool(args[0])
    if value==paused:return
    paused=value
    var street=get_tree().current_scene
    if paused:
        previous_mute=AudioServer.is_bus_mute(0)
        if street and street.pilot.available:
            street.pilot.clear_input()
            street.matchplay.arena.stop_input()
            if street.gestures:street.gestures.taps.clear()
    AudioServer.set_bus_mute(0,true if paused else previous_mute)
    get_tree().paused=paused
    RenderingServer.render_loop_enabled=not paused
