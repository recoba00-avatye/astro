class_name PixelSkill
extends Node
## 스킬 노드 그래프 실행기 (고도). 웹 랩의 스킬 JSON 과 같은 형식.
##
##   var runner := PixelSkill.new(); add_child(runner)
##   runner.damaged.connect(func(t, amount, kind): ...)      # 숫자 띄우기·HP 깎기는 게임이
##   runner.shake_requested.connect(func(power, time): ...)
##   runner.run(PixelSkill.load_skill("res://lab/skills/fireball.json"), hero, [slime1, slime2])
##
## 노드 종류·기본값: addons/pixel_fx/skill_nodes.json (웹과 공용)

signal damaged(target: Node2D, amount: float, kind: String)
signal shake_requested(power: float, time: float)
signal node_run(id: String)
signal finished

const NODES_PATH := "res://addons/pixel_fx/skill_nodes.json"
static var NODE_TYPES: Dictionary = {}

var nodes: Dictionary = {}
var links: Array = []
var _gen := 0
var _active: Array = []
var effect_parent: Node = null   ## 이펙트를 붙일 노드 (기본 = 시전자의 부모)


func _px() -> Node:
	return get_tree().root.get_node("PixelFx")


static func node_types() -> Dictionary:
	if NODE_TYPES.is_empty():
		var d = JSON.parse_string(FileAccess.get_file_as_string(NODES_PATH))
		NODE_TYPES = d if typeof(d) == TYPE_DICTIONARY else {}
	return NODE_TYPES


static func load_skill(path: String) -> Dictionary:
	var d = JSON.parse_string(FileAccess.get_file_as_string(path))
	return d if typeof(d) == TYPE_DICTIONARY else {}


func run(skill: Dictionary, caster: PixelChar, targets: Array, from_node: String = "") -> void:
	stop()
	node_types()
	nodes = {}
	for n in skill.get("nodes", []):
		nodes[str(n.id)] = n
	links = skill.get("links", [])
	var ctx := {"caster": caster, "targets": targets.filter(func(t): return t != null), "target": targets[0] if targets.size() > 0 else null}
	if from_node != "":
		_exec(from_node, ctx)
		return
	for id in nodes:
		if nodes[id].type == "start":
			_exec(id, ctx)


func stop() -> void:
	_gen += 1
	for a in _active:
		if is_instance_valid(a) and a.has_method("stop_fx"):
			a.stop_fx()
	_active.clear()


func _after(t: float, fn: Callable) -> void:
	var g := _gen
	if t <= 0.0:
		fn.call()
		return
	var cb := func():
		if g == _gen:
			fn.call()
	get_tree().create_timer(t).timeout.connect(cb)


func _emit(id: String, port: String, ctx: Dictionary) -> void:
	for l in links:
		if str(l.from) == id and str(l.out) == port:
			_exec(str(l.to), ctx)


func p(n: Dictionary, key: String):
	var t: Dictionary = NODE_TYPES.get(n.type, {})
	var def = null
	for q in t.get("params", []):
		if q[0] == key:
			def = q[3]
	var v = n.get(key, null)
	return def if (v == null or (typeof(v) == TYPE_STRING and v == "")) else v


func _who(n: Dictionary, ctx: Dictionary, key := "who") -> Array:
	match str(p(n, key)):
		"caster":
			return [ctx.caster]
		"all_targets":
			return ctx.targets
		_:
			return [ctx.target]


func _fx_scale(ch: PixelChar, n: Dictionary) -> float:
	var base := ch.fx_scale if ch else 3.0
	var m = p(n, "scale")
	var mult := float(m) if (m != null and float(m) > 0) else 1.0
	return maxf(1.0, roundf(base * mult))


func _pos(ch: PixelChar, fx_name: String, anchor: String) -> Vector2:
	var a := anchor
	if a == "auto" or a == "":
		a = str(_px().effects.get(fx_name, {}).get("anchor", "center"))
	if a == "area":
		a = "feet"
	elif a == "screen" or a == "projectile":
		a = "center"
	return ch.anchor(a)


func _area(ctx: Dictionary) -> Vector2:
	var s := Vector2.ZERO
	var list: Array = ctx.targets if ctx.targets.size() > 0 else [ctx.target]
	for c in list:
		s += c.anchor("feet")
	return s / float(list.size())


func _parent(ctx: Dictionary) -> Node:
	if effect_parent:
		return effect_parent
	return ctx.caster.get_parent() if ctx.caster else get_tree().current_scene


func _exec(id: String, ctx: Dictionary) -> void:
	if not nodes.has(id):
		return
	var n: Dictionary = nodes[id]
	node_run.emit(id)
	match str(n.type):
		"start":
			_emit(id, "next", ctx)

		"anim":
			var all := str(p(n, "who")) == "all_targets"
			for ch in _who(n, ctx):
				var c2 := ctx.duplicate()
				if all:
					c2.target = ch
				var on_hit := func(): _emit(id, "hit", c2)
				var on_end := func():
					_emit(id, "end", c2)
					if not ch.dead:
						ch.play_anim("idle")
				ch.play_anim(str(p(n, "anim")), on_hit, on_end)
			_emit(id, "start", ctx)

		"effect":
			var fx_name := str(p(n, "fx"))
			var info: Dictionary = _px().effects.get(fx_name, {})
			if info.is_empty():
				_emit(id, "start", ctx)
				_emit(id, "hit", ctx)
				_emit(id, "end", ctx)
				return
			var at := str(p(n, "at"))
			var spots: Array = []
			if at == "area":
				spots.append([_area(ctx), ctx])
			elif at == "screen":
				var vp := get_viewport().get_visible_rect().size
				spots.append([vp * 0.5, ctx])
			else:
				for ch in _who(n, ctx, "at"):
					var c2 := ctx.duplicate()
					if at == "all_targets":
						c2.target = ch
					spots.append([_pos(ch, fx_name, str(p(n, "anchor"))), c2])
			for s in spots:
				var c2: Dictionary = s[1]
				var sc := _fx_scale(ctx.caster, n)
				var flip := false
				var fm := str(p(n, "flip"))
				if fm == "flip":
					flip = true
				elif fm == "auto" and ctx.caster and ctx.target:
					flip = ctx.caster.global_position.x > ctx.target.global_position.x
				var pos: Vector2 = s[0] + Vector2(float(p(n, "ox")) * sc * (-1.0 if flip else 1.0), float(p(n, "oy")) * sc)
				var spr = _px().play(fx_name, pos, {"variant": str(n.get("variant", "")) if str(n.get("variant", "")) != "" else info.default,
						"scale": sc, "flip": flip, "parent": _parent(ctx), "z": 60})
				if spr == null:
					continue
				_active.append(spr)
				spr.hit.connect(func(): _emit(id, "hit", c2))
				spr.finished.connect(func(): _emit(id, "end", c2))
				if info.loop:
					var wr := weakref(spr)
					var stop_fx_cb := func():
						var o = wr.get_ref()
						if o:
							o.stop_fx()
					get_tree().create_timer(float(p(n, "duration"))).timeout.connect(stop_fx_cb)
			_emit(id, "start", ctx)

		"projectile":
			var to := str(p(n, "to"))
			var aims: Array = []
			if to == "all_targets":
				for t in ctx.targets:
					aims.append({"t": t})
			elif to == "area":
				aims.append({"t": ctx.target, "area": true})
			elif to == "pierce":
				aims.append({"t": ctx.target, "pierce": true})
			else:
				aims.append({"t": ctx.target})
			var count := maxi(1, int(round(float(p(n, "count")))))
			var st := {"arrived": 0, "fs": _fx_scale(ctx.caster, n), "count": count,
				"total": aims.size() * count * (ctx.targets.size() if to == "pierce" else 1),
				"spread": deg_to_rad(float(p(n, "spread"))), "jit": float(p(n, "jitter")), "shadow": str(p(n, "shadow")) == "yes"}
			var iv := float(p(n, "interval"))
			for i in count:
				var fire_i := func():
					for aim in aims:
						_proj_launch(id, n, ctx, aim, i, st)
				if iv > 0.0 and i > 0:
					_after(i * iv, fire_i)
				else:
					fire_i.call()
			_emit(id, "start", ctx)

		"wait":
			_after(float(p(n, "time")), func(): _emit(id, "next", ctx))

		"damage":
			var kind := str(p(n, "kind"))
			for ch in _who(n, ctx):
				damaged.emit(ch, float(p(n, "amount")), kind)
				if kind != "heal" and kind != "miss":
					ch.hurt()
			_emit(id, "next", ctx)

		"dot":
			var ticks := maxi(1, int(p(n, "ticks")))
			var iv := float(p(n, "interval"))
			var heal := str(p(n, "kind")) == "heal"
			for ch in _who(n, ctx):
				var c2 := ctx.duplicate()
				c2.target = ch
				var st := str(p(n, "status_fx"))
				if st != "" and _px().has(st):
					var spr = _px().play(st, _pos(ch, st, "auto"), {"variant": str(n.get("variant", "")) if str(n.get("variant", "")) != "" else _px().effects[st].default,
							"scale": _fx_scale(ch, n), "loop": true, "parent": _parent(ctx), "z": 55})
					if spr:
						_active.append(spr)
						var wst := weakref(spr)
						var stop_st := func():
							var o = wst.get_ref()
							if o:
								o.stop_fx()
						_after(ticks * iv + 0.1, stop_st)
				for i in range(1, ticks + 1):
					var tick := func():
						var tf := str(p(n, "tick_fx"))
						if tf != "" and _px().has(tf):
							var vv := str(n.get("variant", ""))
							_px().play(tf, _pos(ch, tf, "center"), {"variant": vv if vv != "" else str(_px().effects[tf].default),
									"scale": _fx_scale(ch, n), "parent": _parent(ctx), "z": 61})
						damaged.emit(ch, float(p(n, "amount")), "heal" if heal else "dot")
						if not heal:
							ch.flash()
						_emit(id, "tick", c2)
						if i == ticks:
							_emit(id, "end", c2)
					_after(i * iv, tick)

		"repeat":
			var cnt := maxi(1, int(p(n, "count")))
			var iv := float(p(n, "interval"))
			for i in cnt:
				var each := func():
					_emit(id, "each", ctx)
					if i == cnt - 1:
						_emit(id, "end", ctx)
				_after(i * iv, each)

		"dash":
			var c: PixelChar = ctx.caster
			var t: PixelChar = ctx.target
			var dir := signf(t.global_position.x - c.global_position.x)
			if dir == 0:
				dir = 1
			var goal: float = (t.global_position.x - dir * float(p(n, "distance")) - c.global_position.x) / maxf(0.001, c.scale.x)
			var T: float = maxf(0.01, float(p(n, "time")))
			var f0 := str(p(n, "fx"))
			if f0 != "" and _px().has(f0):
				_px().play(f0, c.anchor("feet"), {"scale": c.fx_scale, "flip": dir < 0, "parent": _parent(ctx), "z": 50})
			var g := _gen
			var tw := c.create_tween()
			tw.tween_property(c, "offset_x", goal, T).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
			var arrive_cb := func():
				if g == _gen:
					_emit(id, "arrive", ctx)
			var back_cb := func():
				if g == _gen:
					_emit(id, "back", ctx)
			tw.tween_callback(arrive_cb)
			tw.tween_interval(float(p(n, "hold")))
			tw.tween_property(c, "offset_x", 0.0, T * 1.4)
			tw.tween_callback(back_cb)

		"shake":
			shake_requested.emit(float(p(n, "power")), float(p(n, "time")))
			_emit(id, "next", ctx)


# ------------------------------------------------------------------ projectile helpers
func _proj_arrive(id: String, ctx: Dictionary, c2: Dictionary, st: Dictionary) -> void:
	_emit(id, "arrive", c2)
	st.arrived += 1
	if st.arrived >= st.total:
		_emit(id, "done", ctx)


func _proj_launch(id: String, n: Dictionary, ctx: Dictionary, aim: Dictionary, i: int, st: Dictionary) -> void:
	var px := _px()
	var c: PixelChar = ctx.caster
	var t: PixelChar = aim.t
	var fs: float = st.fs
	var fx_name := str(p(n, "fx"))
	var sky := str(p(n, "from")) == "sky"
	var is_area: bool = aim.get("area", false)
	var pierce: bool = aim.get("pierce", false)
	var goal: Vector2 = _area(ctx) if is_area else t.anchor("feet" if sky else "center")
	if is_area and not sky:
		goal.y -= 4.0 * fs
	var facing := signf(goal.x - c.anchor("feet").x)
	if facing == 0.0:
		facing = 1.0
	var start: Vector2 = c.anchor("center") + Vector2(facing * float(p(n, "mx")) * fs, float(p(n, "my")) * fs)
	var g_feet: float = goal.y if is_area else t.anchor("feet").y
	var jit: float = st.jit
	var g := goal + Vector2(randf_range(-jit, jit), randf_range(-jit, jit) * (0.35 if sky else 1.0))
	if sky:
		start = Vector2(g.x - 70.0 - randf() * 30.0, g.y - 320.0)
	var count: int = st.count
	if count > 1 and st.spread > 0.0 and not sky:
		g = start + (g - start).rotated(st.spread * (float(i) / float(count - 1) - 0.5))
	var end := g
	if pierce:
		var far := 0.0
		for q in ctx.targets:
			far = maxf(far, absf(q.anchor("center").x - start.x))
		var dirv := (g - start).normalized()
		end = start + dirv * (far + 80.0) / maxf(0.2, absf(dirv.x))
	var ang := (end - start).angle()
	var parent := _parent(ctx)
	var vv := str(n.get("variant", ""))
	if not sky:
		var mz := str(p(n, "muzzle"))
		if mz != "" and px.has(mz):
			var mo := {"scale": fs, "rotation": ang, "flip_v": cos(ang) < 0.0, "parent": parent, "z": 64}
			if vv != "" and px.variants(mz).has(vv):
				mo["variant"] = vv
			px.play(mz, start, mo)
		var cs := str(p(n, "casing"))
		if cs != "" and px.has(cs):
			px.casing(cs, start - Vector2(facing * 3.0 * fs, 0), {"scale": fs, "dir": -facing, "ground_y": c.anchor("feet").y + randf() * 4.0 * fs, "parent": parent})
		var rc := float(p(n, "recoil"))
		if rc != 0.0:
			c.offset_x = -facing * rc * fs / 2.0
			var half := func(): c.offset_x = -facing * rc * fs / 4.0
			var back := func(): c.offset_x = 0.0
			_after(0.05, half)
			_after(0.11, back)
	var cf := ctx.duplicate()
	cf.target = t
	_emit(id, "fire", cf)
	var info: Dictionary = px.effects.get(fx_name, {})
	var o := {"speed": float(p(n, "speed")), "accel": float(p(n, "accel")),
		"arc": 0.0 if pierce else float(p(n, "arc")) + randf_range(-1.0, 1.0) * float(p(n, "arc_rand")),
		"scale": fs, "parent": parent, "z": 62, "shadow": st.shadow, "shadow_w": minf(10.0, float(info.get("h", 10)) * 0.6),
		"ground_from": g_feet if sky else c.anchor("feet").y, "ground_to": g_feet if (sky or not pierce) else c.anchor("feet").y}
	if vv != "":
		o["variant"] = vv
	var imp := str(p(n, "impact"))
	if imp != "" and not pierce:
		o["impact"] = imp
	var spr = px.shoot(fx_name, start, end, o)
	if spr == null:
		_proj_arrive(id, ctx, cf, st)
		return
	_active.append(spr)
	if pierce:
		var passed := {}
		spr.moved.connect(_pierce_check.bind(id, n, ctx, st, passed, signf(end.x - start.x), fs))
		spr.arrived.connect(_pierce_finish.bind(id, ctx, st, passed))
	else:
		spr.arrived.connect(func(_pos): _proj_arrive(id, ctx, cf, st))


func _pierce_check(pos: Vector2, _k: float, id: String, n: Dictionary, ctx: Dictionary, st: Dictionary, passed: Dictionary, dirx: float, fs: float) -> void:
	for q in ctx.targets:
		if passed.has(q):
			continue
		if (pos.x - q.anchor("center").x) * dirx >= 0.0:
			passed[q] = true
			var imp := str(p(n, "impact"))
			if imp != "" and _px().has(imp):
				var o := {"scale": fs, "parent": _parent(ctx), "z": 63}
				if str(n.get("variant", "")) != "" and _px().variants(imp).has(str(n.variant)):
					o["variant"] = str(n.variant)
				_px().play(imp, q.anchor("center"), o)
			var c2 := ctx.duplicate()
			c2.target = q
			_proj_arrive(id, ctx, c2, st)


func _pierce_finish(_pos: Vector2, id: String, ctx: Dictionary, st: Dictionary, passed: Dictionary) -> void:
	for q in ctx.targets:
		if not passed.has(q):
			passed[q] = true
			var c2 := ctx.duplicate()
			c2.target = q
			_proj_arrive(id, ctx, c2, st)
