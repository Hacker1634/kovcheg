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
    await RenderingServer.frame_post_draw
    JavaScriptBridge.eval("window.dispatchEvent(new Event('pacific-ready'))",true)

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
