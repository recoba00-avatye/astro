extends Control
## PixelFX 인게임 테스트 랩 (고도)
## - lab/characters/*.json : 캐릭터 (웹 랩 "고도용 JSON" + 같은 이름 PNG)
## - lab/skills/*.json     : 스킬 노드 그래프 (웹 랩과 같은 형식)
## 위: 무대(시전자 ↔ 대상) / 가운데: 이펙트 재생 / 아래: 스킬 그래프 편집(GraphEdit) + 노드 속성

const CHAR_DIR := "res://lab/characters/"
const SKILL_DIR := "res://lab/skills/"
const USER_SKILL_DIR := "user://pixelfx_skills/"
const StageScript := preload("res://lab/lab_stage.gd")
const CAT_CASTER := ["cast", "buff", "heal", "move"]
const ANIM_KO := {"start": "즉시", "hit": "타격 프레임", "end": "끝"}

var stage: Node2D
var stage_box: Control
var caster: PixelChar
var targets: Array = []
var runner: PixelSkill
var char_files: Array = []
var skills: Array = []      # [{data, path}]
var cur_skill := 0
var sel_node := ""
var shake_t := 0.0
var shake_p := 0.0
var loop_t := -1.0
var last_action := Callable()

var opt_caster: OptionButton
var opt_target: OptionButton
var opt_count: OptionButton
var opt_skill: OptionButton
var opt_cat: OptionButton
var opt_fx: OptionButton
var opt_var: OptionButton
var chk_loop: CheckBox
var chk_all: CheckBox
var graph: GraphEdit
var props: VBoxContainer
var status: Label
var fx_names: Array = []


func _ready() -> void:
	set_anchors_preset(Control.PRESET_FULL_RECT)
	runner = PixelSkill.new()
	add_child(runner)
	runner.damaged.connect(_on_damage)
	runner.shake_requested.connect(func(p, t): shake_p = p; shake_t = t)
	runner.node_run.connect(_flash_node)
	_build_ui()
	_load_chars()
	_load_skills()
	_rebuild_stage()
	_show_skill()


# ------------------------------------------------------------------ UI
func _build_ui() -> void:
	var bgp := ColorRect.new()
	bgp.color = Color("#16142a")
	bgp.set_anchors_preset(Control.PRESET_FULL_RECT)
	add_child(bgp)
	var root := VBoxContainer.new()
	root.set_anchors_preset(Control.PRESET_FULL_RECT)
	root.add_theme_constant_override("separation", 4)
	add_child(root)

	var bar1 := HBoxContainer.new()
	root.add_child(bar1)
	bar1.add_child(_lbl(" PixelFX 랩  "))
	opt_caster = _opt(bar1, "시전자")
	opt_target = _opt(bar1, "대상")
	opt_count = _opt(bar1, "대상 수")
	for i in [1, 2, 3]:
		opt_count.add_item(str(i))
	opt_count.select(1)
	for o in [opt_caster, opt_target, opt_count]:
		o.item_selected.connect(func(_i): _rebuild_stage())
	bar1.add_child(VSeparator.new())
	opt_skill = _opt(bar1, "스킬")
	opt_skill.item_selected.connect(func(i): cur_skill = opt_skill.get_item_id(i); sel_node = ""; _show_skill())
	_btn(bar1, "▶ 스킬 실행", func(): last_action = _run_skill; _run_skill())
	chk_loop = CheckBox.new(); chk_loop.text = "반복"; bar1.add_child(chk_loop)
	_btn(bar1, "■ 끄기", _stop_all)
	_btn(bar1, "새 스킬", _new_skill)
	_btn(bar1, "저장", _save_skill)
	status = _lbl("")
	status.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	status.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	bar1.add_child(status)

	stage_box = Control.new()
	stage_box.custom_minimum_size = Vector2(0, 340)
	stage_box.clip_contents = true
	stage_box.mouse_filter = Control.MOUSE_FILTER_STOP
	stage_box.gui_input.connect(_stage_input)
	root.add_child(stage_box)
	stage = StageScript.new()
	stage_box.add_child(stage)

	var bar2 := HBoxContainer.new()
	root.add_child(bar2)
	opt_cat = _opt(bar2, "이펙트")
	opt_cat.add_item("전체")
	opt_cat.set_item_metadata(0, "")
	var cats: Dictionary = _manifest().get("categories", {})
	for k in cats:
		opt_cat.add_item(cats[k])
		opt_cat.set_item_metadata(opt_cat.item_count - 1, k)
	opt_cat.item_selected.connect(func(_i): _fill_fx())
	opt_fx = OptionButton.new(); opt_fx.custom_minimum_size.x = 260; bar2.add_child(opt_fx)
	opt_fx.item_selected.connect(func(_i): _fill_var(); _play_fx())
	opt_var = OptionButton.new(); bar2.add_child(opt_var)
	opt_var.item_selected.connect(func(_i): _play_fx())
	chk_all = CheckBox.new(); chk_all.text = "대상 전체"; bar2.add_child(chk_all)
	_btn(bar2, "▶ 이펙트 재생", func(): last_action = _play_fx; _play_fx())
	_btn(bar2, "+ 스킬에 노드로", func(): _add_node("effect", {"fx": _cur_fx(), "variant": _cur_var()}))
	_fill_fx()

	var add_bar := HBoxContainer.new()
	root.add_child(add_bar)
	add_bar.add_child(_lbl(" 노드 추가: "))
	var nt := PixelSkill.node_types()
	for t in nt:
		var tt: String = t
		_btn(add_bar, nt[t].ko, func(): _add_node(tt))
	_btn(add_bar, "선택 삭제", _delete_selected)

	var split := HSplitContainer.new()
	split.size_flags_vertical = Control.SIZE_EXPAND_FILL
	root.add_child(split)
	graph = GraphEdit.new()
	graph.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	graph.right_disconnects = true
	graph.connection_request.connect(_on_connect)
	graph.disconnection_request.connect(_on_disconnect)
	graph.node_selected.connect(func(n): sel_node = String(n.name); _show_props())
	graph.delete_nodes_request.connect(func(names): for nm in names: sel_node = String(nm); _delete_selected())
	split.add_child(graph)
	var sc := ScrollContainer.new()
	sc.custom_minimum_size.x = 300
	split.add_child(sc)
	props = VBoxContainer.new()
	props.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	sc.add_child(props)


func _lbl(t: String) -> Label:
	var l := Label.new(); l.text = t
	return l


func _opt(parent: Control, label: String) -> OptionButton:
	parent.add_child(_lbl(label))
	var o := OptionButton.new()
	parent.add_child(o)
	return o


func _btn(parent: Control, t: String, cb: Callable) -> Button:
	var b := Button.new(); b.text = t
	b.pressed.connect(cb)
	parent.add_child(b)
	return b


func _manifest() -> Dictionary:
	return {"categories": _read_json("res://addons/pixel_fx/manifest.json").get("categories", {})}


func _read_json(path: String) -> Dictionary:
	var d = JSON.parse_string(FileAccess.get_file_as_string(path))
	return d if typeof(d) == TYPE_DICTIONARY else {}


# ------------------------------------------------------------------ characters / stage
func _load_chars() -> void:
	char_files.clear()
	for f in DirAccess.get_files_at(CHAR_DIR):
		if f.ends_with(".json"):
			char_files.append(CHAR_DIR + f)
	char_files.sort()
	for o in [opt_caster, opt_target]:
		o.clear()
		for p in char_files:
			o.add_item(str(_read_json(p).get("name", p.get_file())))
	var ki := char_files.find(CHAR_DIR + "knight.json")
	var si := char_files.find(CHAR_DIR + "slime.json")
	opt_caster.select(ki if ki >= 0 else 0)
	opt_target.select(si if si >= 0 else (1 if char_files.size() > 1 else 0))


func _rebuild_stage() -> void:
	runner.stop()
	for c in [caster] + targets:
		if is_instance_valid(c):
			c.queue_free()
	targets.clear()
	var W := maxf(800.0, stage_box.size.x if stage_box.size.x > 10 else get_viewport_rect().size.x)
	stage.size = Vector2(W, 340)
	stage.ground = 300
	caster = _make_char(char_files[opt_caster.selected], Vector2(W * 0.26, 300), 1)
	var n := opt_count.selected + 1
	var layouts := {1: [[0.72, 0]], 2: [[0.67, -16], [0.8, 14]], 3: [[0.64, -18], [0.75, 16], [0.86, -24]]}
	for s in layouts[n]:
		targets.append(_make_char(char_files[opt_target.selected], Vector2(W * s[0], 300 + s[1]), -1))
	targets.sort_custom(func(a, b): return a.position.y < b.position.y)
	stage.chars = [caster] + targets


func _make_char(path: String, pos: Vector2, face: int) -> PixelChar:
	var c := PixelChar.new()
	stage.add_child(c)
	c.load_def_file(path)
	c.position = pos
	c.facing = face
	c.z_index = int(pos.y / 10)
	return c


func _stop_all() -> void:
	runner.stop()
	for c in [caster] + targets:
		c.offset_x = 0
		c.revive()


# ------------------------------------------------------------------ effects
func _fill_fx() -> void:
	var cat: String = opt_cat.get_item_metadata(opt_cat.selected)
	opt_fx.clear()
	fx_names.clear()
	for n in PixelFx.effects:
		var e: Dictionary = PixelFx.effects[n]
		if cat == "" or e.category == cat:
			fx_names.append(n)
			opt_fx.add_item("%s · %s" % [e.ko, n])
	if opt_fx.item_count:
		opt_fx.select(0)
	_fill_var()


func _fill_var() -> void:
	opt_var.clear()
	var n := _cur_fx()
	if n == "":
		return
	var vk: Dictionary = PixelFx.variants_ko
	for v in PixelFx.variants(n):
		opt_var.add_item(str(vk.get(v, v)))
		opt_var.set_item_metadata(opt_var.item_count - 1, v)
	opt_var.select(0)


func _cur_fx() -> String:
	return fx_names[opt_fx.selected] if opt_fx.selected >= 0 and opt_fx.selected < fx_names.size() else ""


func _cur_var() -> String:
	return str(opt_var.get_item_metadata(opt_var.selected)) if opt_var.selected >= 0 else ""


func _play_fx() -> void:
	var n := _cur_fx()
	if n == "":
		return
	var e: Dictionary = PixelFx.effects[n]
	var o := {"variant": _cur_var(), "parent": stage, "z": 60}
	if e.loop:
		o["loop"] = true
	var spawned: Array = []
	if e.anchor == "projectile":
		for t in (targets if chk_all.button_pressed else [targets[0]]):
			var tt: PixelChar = t
			o["scale"] = caster.fx_scale
			o["impact"] = "hit"
			var b = PixelFx.shoot(n, caster.anchor("center"), tt.anchor("center"), o)
			if b:
				b.arrived.connect(func(_p): tt.hurt(); _on_damage(tt, 7, "normal"))
		caster.play_anim("attack")
	elif e.anchor == "area":
		var s := Vector2.ZERO
		for t in targets:
			s += t.anchor("feet")
		o["scale"] = targets[0].fx_scale
		spawned.append(PixelFx.play(n, s / targets.size(), o))
	elif e.anchor == "screen":
		o["scale"] = 3.0
		spawned.append(PixelFx.play(n, stage.size * 0.5 + stage.global_position, o))
	else:
		var who: Array = [caster] if e.category in CAT_CASTER else (targets if chk_all.button_pressed else [targets[0]])
		for ch in who:
			var o2 := o.duplicate()
			o2["flip"] = ch != caster and caster.position.x > ch.position.x
			spawned.append(PixelFx.play_on(n, ch, o2))
		caster.play_anim("cast" if e.category in CAT_CASTER else "attack")
	for s in spawned:
		if s and e.loop:
			var ss = s
			get_tree().create_timer(2.0).timeout.connect(func(): if is_instance_valid(ss): ss.stop_fx())
	status.text = "%s · %s" % [e.ko, PixelFx.variants_ko.get(_cur_var(), _cur_var())]
	loop_t = 2.5


func _stage_input(ev: InputEvent) -> void:
	if ev is InputEventMouseButton and ev.pressed and ev.button_index == MOUSE_BUTTON_LEFT:
		var n := _cur_fx()
		if n != "":
			PixelFx.play(n, stage.get_global_mouse_position(), {"variant": _cur_var(), "parent": stage, "scale": caster.fx_scale, "z": 60})


# ------------------------------------------------------------------ damage numbers / shake
func _on_damage(t: Node2D, amount: float, kind: String) -> void:
	var l := Label.new()
	l.text = "MISS" if kind == "miss" else (("+" if kind == "heal" else "") + str(int(amount)))
	var col := {"normal": Color.WHITE, "crit": Color("#ffd84a"), "heal": Color("#7dff8a"), "dot": Color("#d9a0ff"), "miss": Color("#a8a2c8")}
	l.add_theme_color_override("font_color", col.get(kind, Color.WHITE))
	l.add_theme_color_override("font_outline_color", Color.BLACK)
	l.add_theme_constant_override("outline_size", 6)
	l.add_theme_font_size_override("font_size", 30 if kind == "crit" else 20)
	stage.add_child(l)
	l.z_index = 100
	l.position = t.anchor("head") - stage.global_position + Vector2(randf_range(-14, 4), -30)
	var tw := l.create_tween()
	tw.tween_property(l, "position:y", l.position.y - 34, 0.6).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
	tw.parallel().tween_property(l, "modulate:a", 0.0, 0.4).set_delay(0.5)
	tw.tween_callback(l.queue_free)
	if kind == "heal":
		t.hp = minf(t.max_hp, t.hp + amount)
	elif kind != "miss":
		t.hp -= amount
		if t.hp <= 0 and not t.dead:
			t.die()
			get_tree().create_timer(1.6).timeout.connect(func(): if is_instance_valid(t): t.revive())


func _process(delta: float) -> void:
	shake_t -= delta
	stage.position = Vector2(randf_range(-shake_p, shake_p), randf_range(-shake_p, shake_p)) if shake_t > 0 else Vector2.ZERO
	if chk_loop and chk_loop.button_pressed and last_action.is_valid() and loop_t > 0:
		loop_t -= delta
		if loop_t <= 0:
			last_action.call()


# ------------------------------------------------------------------ skills
func _load_skills() -> void:
	skills.clear()
	for dir in [SKILL_DIR, USER_SKILL_DIR]:
		if not DirAccess.dir_exists_absolute(dir):
			continue
		for f in DirAccess.get_files_at(dir):
			if f.ends_with(".json"):
				var d := _read_json(dir + f)
				if d.has("nodes"):
					skills.append({"data": d, "path": dir + f})
	# 그룹 순서: 기본 → 무기별 단일·광역 → 내 스킬
	var rank := func(sd: Dictionary) -> int:
		var key := str(sd.get("group", "")) + str(sd.get("kind", ""))
		var order := ["기본"]
		for wg in ["활", "총", "창", "도끼·둔기", "단검", "격투", "지팡이", "낫·채찍", "투척"]:
			order.append(wg + "단일")
			order.append(wg + "광역")
		var r := order.find(key)
		return r if r >= 0 else 9
	var keyed := []
	for i in skills.size():
		keyed.append([rank.call(skills[i].data), i, skills[i]])
	keyed.sort_custom(func(a, b): return a[0] < b[0] or (a[0] == b[0] and a[1] < b[1]))
	skills = keyed.map(func(k): return k[2])
	_fill_skill_opt()


func _fill_skill_opt() -> void:
	opt_skill.clear()
	var last_g := "\n"
	for i in skills.size():
		var sd: Dictionary = skills[i].data
		var g := str(sd.get("group", "내 스킬")) + ((" · " + str(sd.kind)) if str(sd.get("kind", "")) != "" else "")
		if g != last_g:
			opt_skill.add_separator(g)
			last_g = g
		opt_skill.add_item(str(sd.get("name", skills[i].path.get_file())), i)
	cur_skill = clampi(cur_skill, 0, maxi(0, skills.size() - 1))
	if skills.size():
		opt_skill.select(opt_skill.get_item_index(cur_skill))


func _sk() -> Dictionary:
	return skills[cur_skill].data if skills.size() else {}


func _run_skill() -> void:
	if skills.is_empty():
		return
	for c in [caster] + targets:
		c.offset_x = 0
		if c.dead:
			c.revive()
	runner.effect_parent = stage
	runner.run(_sk(), caster, targets)
	status.text = "스킬: " + str(_sk().get("name", ""))
	loop_t = 3.4


func _new_skill() -> void:
	skills.append({"data": {"name": "새 스킬", "nodes": [{"id": "n1", "type": "start", "x": 30, "y": 30}], "links": []}, "path": ""})
	cur_skill = skills.size() - 1
	_fill_skill_opt()
	_show_skill()


func _save_skill() -> void:
	var s: Dictionary = skills[cur_skill]
	var path: String = s.path
	if path == "" or (path.begins_with("res://") and not OS.has_feature("editor")):
		var dir := SKILL_DIR if OS.has_feature("editor") else USER_SKILL_DIR
		DirAccess.make_dir_recursive_absolute(dir)
		path = dir + "skill_%d.json" % Time.get_unix_time_from_system()
	var f := FileAccess.open(path, FileAccess.WRITE)
	if f == null:
		status.text = "저장 실패: " + path
		return
	f.store_string(JSON.stringify(s.data, "\t"))
	f.close()
	s.path = path
	status.text = "저장: " + path


# ------------------------------------------------------------------ graph
func _summary(n: Dictionary) -> String:
	var g := func(k): return runner.p(n, k)
	var fxk := func(k):
		var v := str(runner.p(n, k))
		return str(PixelFx.effects[v].ko) if PixelFx.effects.has(v) else ("-" if v == "" else v)
	match str(n.type):
		"start": return "스킬 시작"
		"anim": return "%s → %s" % [g.call("who"), g.call("anim")]
		"effect": return "%s\n%s" % [fxk.call("fx"), g.call("at")]
		"projectile": return "%s\n→ %s" % [fxk.call("fx"), g.call("to")]
		"wait": return "%s초" % g.call("time")
		"damage": return "%s · %s %s" % [g.call("who"), g.call("amount"), g.call("kind")]
		"dot": return "%s\n%s회 × %s초" % [fxk.call("status_fx"), g.call("ticks"), g.call("interval")]
		"repeat": return "%s번 · %s초" % [g.call("count"), g.call("interval")]
		"dash": return "앞 %spx · %s초" % [g.call("distance"), g.call("hold")]
		"shake": return "%spx · %s초" % [g.call("power"), g.call("time")]
	return ""


func _show_skill() -> void:
	graph.clear_connections()
	for c in graph.get_children():
		if c is GraphNode:
			graph.remove_child(c)
			c.queue_free()
	var nt := PixelSkill.node_types()
	runner.node_types()
	var sk := _sk()
	for n in sk.get("nodes", []):
		var t: Dictionary = nt.get(n.type, {})
		if t.is_empty():
			continue
		var gn := GraphNode.new()
		gn.name = str(n.id)
		gn.title = "%s  %s" % [t.ko, n.id]
		gn.position_offset = Vector2(float(n.x), float(n.y))
		var sb := StyleBoxFlat.new()
		sb.bg_color = Color(t.color)
		sb.corner_radius_top_left = 6; sb.corner_radius_top_right = 6
		gn.add_theme_stylebox_override("titlebar", sb)
		gn.add_theme_color_override("title_color", Color("#14122a"))
		var sum := Label.new()
		sum.text = _summary(n)
		gn.add_child(sum)
		var outs: Array = t.outs
		for o in outs:
			var ol := Label.new()
			ol.text = str(o[1])
			ol.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
			gn.add_child(ol)
		gn.set_slot(0, n.type != "start", 0, Color.WHITE, false, 0, Color.WHITE)
		for i in outs.size():
			gn.set_slot(i + 1, false, 0, Color.WHITE, true, 0, Color(t.color))
		var nref: Dictionary = n
		gn.position_offset_changed.connect(func(): nref.x = int(gn.position_offset.x); nref.y = int(gn.position_offset.y))
		graph.add_child(gn)
	for l in sk.get("links", []):
		var from_t: Dictionary = nt.get(_node(str(l.from)).get("type", ""), {})
		var idx := _out_index(from_t, str(l.out))
		if idx >= 0 and graph.has_node(NodePath(str(l.to))) and graph.has_node(NodePath(str(l.from))):
			graph.connect_node(StringName(str(l.from)), idx, StringName(str(l.to)), 0)
	_show_props()


func _node(id: String) -> Dictionary:
	for n in _sk().get("nodes", []):
		if str(n.id) == id:
			return n
	return {}


func _out_index(t: Dictionary, out: String) -> int:
	var outs: Array = t.get("outs", [])
	for i in outs.size():
		if outs[i][0] == out:
			return i
	return -1


func _on_connect(from: StringName, from_port: int, to: StringName, _to_port: int) -> void:
	var fn := _node(String(from))
	var t: Dictionary = PixelSkill.node_types().get(fn.get("type", ""), {})
	if _node(String(to)).get("type", "") == "start" or from == to:
		return
	var out: String = t.outs[from_port][0]
	_sk().links.append({"from": String(from), "out": out, "to": String(to)})
	graph.connect_node(from, from_port, to, 0)


func _on_disconnect(from: StringName, from_port: int, to: StringName, _to_port: int) -> void:
	var fn := _node(String(from))
	var t: Dictionary = PixelSkill.node_types().get(fn.get("type", ""), {})
	var out: String = t.outs[from_port][0]
	var links: Array = _sk().links
	for i in range(links.size() - 1, -1, -1):
		if links[i].from == String(from) and links[i].out == out and links[i].to == String(to):
			links.remove_at(i)
	graph.disconnect_node(from, from_port, to, 0)


func _add_node(type: String, params: Dictionary = {}) -> void:
	var sk := _sk()
	if sk.is_empty():
		return
	var mx := 0
	for n in sk.nodes:
		mx = maxi(mx, int(str(n.id).trim_prefix("n")))
	var nid := "n%d" % (mx + 1)
	var n := {"id": nid, "type": type, "x": int(graph.scroll_offset.x + 80), "y": int(graph.scroll_offset.y + 60)}
	for q in PixelSkill.node_types()[type].params:
		n[q[0]] = q[3]
	n.merge(params, true)
	if sel_node != "":
		var f := _node(sel_node)
		if not f.is_empty():
			n.x = int(f.x) + 230
			n.y = int(f.y)
			var ft: Dictionary = PixelSkill.node_types()[f.type]
			var outs: Array = ft.outs
			sk.links.append({"from": sel_node, "out": outs[1 if outs.size() > 1 else 0][0], "to": nid})
	sk.nodes.append(n)
	sel_node = nid
	_show_skill()


func _delete_selected() -> void:
	if sel_node == "":
		return
	var sk := _sk()
	sk.nodes = sk.nodes.filter(func(n): return str(n.id) != sel_node)
	sk.links = sk.links.filter(func(l): return str(l.from) != sel_node and str(l.to) != sel_node)
	sel_node = ""
	_show_skill()


func _flash_node(id: String) -> void:
	if graph.has_node(NodePath(id)):
		var gn: GraphNode = graph.get_node(NodePath(id))
		gn.modulate = Color(1.8, 1.8, 1.8)
		var tw := gn.create_tween()
		tw.tween_property(gn, "modulate", Color.WHITE, 0.3)


func _show_props() -> void:
	for c in props.get_children():
		c.queue_free()
	var n := _node(sel_node)
	if n.is_empty():
		props.add_child(_lbl("노드를 고르면 여기서\n이펙트·위치·수치를 바꿉니다.\n\n노드 추가 버튼은 선택한 노드\n뒤에 자동으로 이어 붙여요."))
		return
	var t: Dictionary = PixelSkill.node_types()[n.type]
	var title := _lbl("%s  %s" % [t.ko, n.id])
	title.add_theme_color_override("font_color", Color(t.color))
	props.add_child(title)
	for q in t.params:
		var key: String = q[0]
		var kind: String = q[2]
		props.add_child(_lbl(str(q[1])))
		var cur = n.get(key, q[3])
		match kind:
			"select":
				var o := OptionButton.new()
				for opt in q[4]:
					o.add_item(str(opt[1]))
					o.set_item_metadata(o.item_count - 1, opt[0])
					if opt[0] == cur:
						o.select(o.item_count - 1)
				o.item_selected.connect(func(i): _set_param(n, key, o.get_item_metadata(i)))
				props.add_child(o)
			"number":
				var sp := SpinBox.new()
				sp.min_value = -9999; sp.max_value = 9999; sp.step = 0.01
				sp.value = float(cur)
				sp.value_changed.connect(func(v): _set_param(n, key, v))
				props.add_child(sp)
			"fx":
				var o := OptionButton.new()
				o.add_item("(없음)"); o.set_item_metadata(0, "")
				var cats: Dictionary = _manifest().categories
				for ck in cats:
					o.add_separator(str(cats[ck]))
					for nm in PixelFx.effects:
						if PixelFx.effects[nm].category == ck:
							o.add_item("%s · %s" % [PixelFx.effects[nm].ko, nm])
							o.set_item_metadata(o.item_count - 1, nm)
							if nm == cur:
								o.select(o.item_count - 1)
				o.item_selected.connect(func(i): _set_param(n, key, o.get_item_metadata(i)); _show_props())
				props.add_child(o)
			"variant":
				var o := OptionButton.new()
				o.add_item("기본"); o.set_item_metadata(0, "")
				var f := str(n.get("fx", n.get("status_fx", n.get("tick_fx", ""))))
				for v in PixelFx.variants(f):
					o.add_item(str(PixelFx.variants_ko.get(v, v)))
					o.set_item_metadata(o.item_count - 1, v)
					if v == cur:
						o.select(o.item_count - 1)
				o.item_selected.connect(func(i): _set_param(n, key, o.get_item_metadata(i)))
				props.add_child(o)
	_btn(props, "이 노드부터 실행", func():
		runner.effect_parent = stage
		runner.run(_sk(), caster, targets, str(n.id)))


func _set_param(n: Dictionary, key: String, v) -> void:
	n[key] = v
	if graph.has_node(NodePath(str(n.id))):
		var gn: GraphNode = graph.get_node(NodePath(str(n.id)))
		(gn.get_child(0) as Label).text = _summary(n)
