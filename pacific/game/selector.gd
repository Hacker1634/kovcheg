extends Control
## Street motion presets. Input is routed once, from Bayview._input.

const LABELS := ["Атлет", "Драйв", "Лёгкий", "Демо"]
const KEYS := ["1", "2", "3", "T"]
const WIDTH := 126.0
const HEIGHT := 60.0
const GROUP := WIDTH * 3.0 + 10.0
const DEMO := Rect2(GROUP + 12.0, 0, 144, HEIGHT)
const INK := Color("#101d2c")
const PAPER := Color("#fff9ec")
const SUN := Color("#ffb352")
const MINT := Color("#70f1ce")

var pilot
var _mobile := false
var pinned := false
var peek := 0.0
var training := false
var _profile := -1
var _trial := false
var _hover := -1
var _touches := {}
var _mouse_down := false
var _font := FontVariation.new()
var _panel := _plate(Color("#0c1a2de8"), 15, Color("#ffffff45"), true)
var _playing := _plate(Color("#0b302fed"), 15, MINT, true)
var _active := _plate(SUN, 10)
var _hot := _plate(Color("#ffffff23"), 10)
var _key := _plate(Color("#ffffff1a"), 6, Color("#ffffff4d"))
var _selected_key := _plate(INK, 6)

static func _plate(fill:Color, radius:int, edge:Color = Color.TRANSPARENT, shadow:bool = false) -> StyleBoxFlat:
    var box := StyleBoxFlat.new()
    box.bg_color = fill
    box.set_corner_radius_all(radius)
    if edge.a > 0.0:
        box.set_border_width_all(1)
        box.border_color = edge
    if shadow:
        box.shadow_color = Color("#03112442")
        box.shadow_size = 5
        box.shadow_offset = Vector2(0, 3)
    return box

func setup(controller, mobile:bool) -> void:
    pilot = controller
    _mobile = mobile
    mouse_filter = Control.MOUSE_FILTER_IGNORE
    _font.base_font = ThemeDB.fallback_font
    _font.variation_embolden = 0.38
    size = DEMO.end
    scale = Vector2.ONE * (1.32 if mobile else 1.0)
    get_viewport().size_changed.connect(_layout)
    _layout()
    _sync()

func _layout() -> void:
    position = Vector2(40, 40) if _mobile else Vector2(28, 28)
    if _mobile and OS.has_feature("android"):
        var inset := Vector2(DisplayServer.get_display_safe_area().position)
        var pixels := Vector2(DisplayServer.window_get_size()).max(Vector2.ONE)
        position = position.max(inset * get_viewport_rect().size / pixels + Vector2(12, 12))

func _process(delta:float) -> void:
    peek=maxf(0.,peek-delta)
    _sync()

func toggle_panel():
    pinned=not (pinned or peek>0.)
    peek=0.
    _sync()

func _sync() -> void:
    var show_panel:bool = is_instance_valid(pilot) and pilot.follow_on and (pinned or peek>0. or pilot.trial)
    if visible != show_panel:
        visible = show_panel
        _reset_input()
    if not show_panel:
        return
    if _hover >= 0 and Input.mouse_mode == Input.MOUSE_MODE_CAPTURED:
        _hover = -1
        queue_redraw()
    if _profile != pilot.actor.profile or _trial != pilot.trial:
        _profile = pilot.actor.profile
        _trial = pilot.trial
        queue_redraw()

func _notification(what:int) -> void:
    if what == NOTIFICATION_APPLICATION_FOCUS_OUT:
        _reset_input()

func _reset_input() -> void:
    _touches.clear()
    _mouse_down = false
    _hover = -1
    queue_redraw()

func _hit(screen:Vector2) -> int:
    var p := get_global_transform_with_canvas().affine_inverse() * screen
    if not training and DEMO.has_point(p):
        return 3
    if Rect2(0, 0, GROUP, HEIGHT).has_point(p):
        return clampi(floori((p.x - 5.0) / WIDTH), 0, 2)
    return -1

func _choose(index:int) -> bool:
    if index == 3:
        if not training:pilot.toggle_trial()
    else:
        peek = 2.
        pilot.actor.select_profile(index)
    _sync()
    return true

func handle(e:InputEvent) -> bool:
    if not is_instance_valid(pilot) or not pilot.follow_on:
        return false
    if e is InputEventKey and e.pressed and not e.echo and not e.alt_pressed and not e.meta_pressed:
        if e.keycode==KEY_F2:
            toggle_panel()
            return true
        if e.physical_keycode == KEY_T:
            return _choose(3)
        if e.keycode == KEY_TAB or e.physical_keycode == KEY_TAB:
            return _choose((int(pilot.actor.profile) + 1) % 3)
        var key:int = e.physical_keycode if e.physical_keycode else e.keycode
        if key >= KEY_1 and key <= KEY_3:
            return _choose(key - KEY_1)
    if not visible:return false
    # Own only contacts which began on the panel. Another finger can keep moving.
    if e is InputEventScreenTouch:
        if not e.pressed or e.canceled:
            return _touches.erase(e.index)
        var hit := _hit(e.position)
        if hit >= 0:
            _touches[e.index] = true
            return _choose(hit)
    if e is InputEventScreenDrag:
        return _touches.has(e.index)
    if e is InputEventMouseButton and e.button_index == MOUSE_BUTTON_LEFT:
        if not e.pressed:
            var used := _mouse_down
            _mouse_down = false
            return used
        if Input.mouse_mode != Input.MOUSE_MODE_CAPTURED:
            var hit := _hit(e.position)
            if hit >= 0:
                _mouse_down = true
                # A phone can send a synthetic click for the same touch.
                if e.device == InputEvent.DEVICE_ID_EMULATION:
                    return true
                return _choose(hit)
    if e is InputEventMouseMotion and Input.mouse_mode != Input.MOUSE_MODE_CAPTURED:
        if e.device != InputEvent.DEVICE_ID_EMULATION:
            var hit := _hit(e.position)
            if hit != _hover:
                _hover = hit
                queue_redraw()
        return _mouse_down
    return false

func _text(word:String, x:float, width:float, points:int, color:Color) -> void:
    var y := roundf((HEIGHT + _font.get_ascent(points) - _font.get_descent(points)) * 0.5)
    draw_string(_font, Vector2(x, y), word, HORIZONTAL_ALIGNMENT_CENTER, width, points, color)

func _draw() -> void:
    if _profile < 0:
        return
    draw_style_box(_panel, Rect2(0, 0, GROUP, HEIGHT))
    if not training:draw_style_box(_playing if _trial else _panel, DEMO)
    for i in (3 if training else 4):
        var selected := i == _profile
        var x := DEMO.position.x + 5.0 if i == 3 else 5.0 + i * WIDTH
        var cell := Rect2(x, 5, DEMO.size.x - 10.0 if i == 3 else WIDTH, HEIGHT - 10.0)
        if selected or _hover == i:
            draw_style_box(_active if selected else _hot, cell)
        draw_style_box(_selected_key if selected else _key, Rect2(x + 10, 16, 28, 28))
        _text(KEYS[i], x + 10, 28, 17, SUN if selected else PAPER)
        _text(LABELS[i], x + 40, 79, 20, INK if selected else PAPER)
    if training:return
    var center := Vector2(DEMO.end.x - 23, HEIGHT * 0.5)
    if _trial:
        draw_circle(center, 10, Color(MINT, 0.18), true, -1.0, true)
        draw_rect(Rect2(center - Vector2(5, 5), Vector2(10, 10)), MINT)
    else:
        draw_colored_polygon(PackedVector2Array([
            center + Vector2(-4, -7), center + Vector2(7, 0), center + Vector2(-4, 7)
        ]), SUN)
