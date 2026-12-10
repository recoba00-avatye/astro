extends Node2D
## PixelFX 갤러리: 위에서 이펙트·색 고르기, 화면 탭 = 그 자리에 재생.
## 투사체는 왼쪽 아래에서 탭한 곳으로 날아감. ←/→ 이펙트 넘기기, ↑/↓ 색 바꾸기.

var names: Array = []
var idx := 0
var var_idx := 0
var fx_scale := 4.0
var auto_timer := 0.0
var current: Node2D

var title: Label
var info: Label
var picker: OptionButton
var color_box: HBoxContainer
var scale_label: Label


func _ready() -> void:
	RenderingServer.set_default_clear_color(Color("#16142a"))
	names = PixelFx.list()
	_build_ui()
	_select(0)


func _build_ui() -> void:
	var layer := CanvasLayer.new()
	add_child(layer)
	var box := VBoxContainer.new()
	box.position = Vector2(20, 16)
	box.custom_minimum_size = Vector2(680, 0)
	layer.add_child(box)

	var row := HBoxContainer.new()
	box.add_child(row)
	var prev := Button.new(); prev.text = " ◀ "; prev.pressed.connect(func(): _select(idx - 1))
	picker = OptionButton.new(); picker.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	for n in names:
		var e: Dictionary = PixelFx.effects[n]
		picker.add_item("%s  (%s)" % [e["ko"], n])
	picker.item_selected.connect(func(i): _select(i))
	var nxt := Button.new(); nxt.text = " ▶ "; nxt.pressed.connect(func(): _select(idx + 1))
	row.add_child(prev); row.add_child(picker); row.add_child(nxt)

	color_box = HBoxContainer.new()
	box.add_child(color_box)

	var srow := HBoxContainer.new()
	box.add_child(srow)
	var minus := Button.new(); minus.text = " − "; minus.pressed.connect(func(): _set_scale(fx_scale - 1))
	scale_label = Label.new()
	var plus := Button.new(); plus.text = " + "; plus.pressed.connect(func(): _set_scale(fx_scale + 1))
	srow.add_child(minus); srow.add_child(scale_label); srow.add_child(plus)

	info = Label.new()
	info.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	info.custom_minimum_size = Vector2(680, 0)
	info.modulate = Color(1, 1, 1, 0.75)
	box.add_child(info)
	_set_scale(fx_scale)


func _set_scale(s: float) -> void:
	fx_scale = clampf(s, 1, 8)
	scale_label.text = "  배율 x%d  " % int(fx_scale)


func _select(i: int) -> void:
	idx = wrapi(i, 0, names.size())
	var_idx = 0
	picker.select(idx)
	for c in color_box.get_children():
		c.queue_free()
	var vs: Array = PixelFx.variants(names[idx])
	for k in vs.size():
		var b := Button.new()
		b.text = PixelFx.variants_ko.get(vs[k], vs[k])
		b.toggle_mode = true
		b.button_pressed = k == 0
		var kk := k
		b.pressed.connect(func(): _set_variant(kk))
		color_box.add_child(b)
	_update_info()
	_replay(Vector2(360, 700))


func _set_variant(k: int) -> void:
	var_idx = k
	for i in color_box.get_child_count():
		(color_box.get_child(i) as Button).button_pressed = i == k
	_replay(Vector2(360, 700))


func _update_info() -> void:
	var e: Dictionary = PixelFx.effects[names[idx]]
	info.text = "%s — %s\n%dx%d · %d프레임 · %dfps%s · 기준점 %s · hit %d" % [
		e["ko"], e["desc"], e["w"], e["h"], e["frames"], e["fps"],
		" · 반복" if e["loop"] else "", str(e["pivot"]), e["hit"]]


func _variant() -> String:
	return PixelFx.variants(names[idx])[var_idx]


func _replay(pos: Vector2) -> void:
	var n: String = names[idx]
	if current and is_instance_valid(current) and current.looping:
		current.stop_fx()
	if PixelFx.effects[n]["loop"]:
		current = PixelFx.shoot(n, Vector2(80, 1150), pos, {"variant": _variant(), "scale": fx_scale, "speed": 520, "impact": "explosion_small" if n == "proj_fire" else "hit"})
	else:
		current = PixelFx.play(n, pos, {"variant": _variant(), "scale": fx_scale})
	auto_timer = 1.4


func _process(delta: float) -> void:
	auto_timer -= delta
	if auto_timer <= 0:
		_replay(Vector2(360, 700))


func _unhandled_input(e: InputEvent) -> void:
	if e is InputEventMouseButton and e.pressed and e.button_index == MOUSE_BUTTON_LEFT:
		_replay(e.position)
	elif e is InputEventScreenTouch and e.pressed:
		_replay(e.position)
	elif e is InputEventKey and e.pressed:
		match e.keycode:
			KEY_RIGHT: _select(idx + 1)
			KEY_LEFT: _select(idx - 1)
			KEY_UP: _set_variant(wrapi(var_idx - 1, 0, PixelFx.variants(names[idx]).size()))
			KEY_DOWN: _set_variant(wrapi(var_idx + 1, 0, PixelFx.variants(names[idx]).size()))
