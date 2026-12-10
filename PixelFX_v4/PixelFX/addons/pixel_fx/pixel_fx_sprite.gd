extends AnimatedSprite2D
## PixelFx 가 만드는 이펙트 하나. 직접 만들 필요 없음.

signal hit                      ## manifest 의 hit 프레임에 도달 (데미지 타이밍)
signal finished                 ## 재생이 끝남 (곧 사라짐)
signal arrived(pos: Vector2)    ## shoot() 투사체가 목표에 도착
signal moved(pos: Vector2, k: float)  ## 비행 중 매 프레임 (k = 0..1 진행도)

var fx_name := ""
var variant := ""
var hit_frame := -1
var looping := false
var _hit_sent := false
var _ending := false
var _fly: Dictionary = {}
var _shadow: Sprite2D
var _shadow_w := 6.0
var _base_sy := 1.0


func start() -> void:
	frame_changed.connect(_on_frame)
	animation_finished.connect(_on_finished)
	play("default")
	if hit_frame == 0:
		_emit_hit.call_deferred()


func _on_frame() -> void:
	if not _hit_sent and hit_frame > 0 and frame >= hit_frame:
		_emit_hit()


func _emit_hit() -> void:
	if _hit_sent:
		return
	_hit_sent = true
	hit.emit()


func _on_finished() -> void:
	if looping:
		return
	_end()


## 반복 이펙트 끄기 (바로 사라짐)
func stop_fx() -> void:
	_end()


func _end() -> void:
	if _ending:
		return
	_ending = true
	if not _hit_sent and hit_frame >= 0:
		_emit_hit()
	finished.emit()
	queue_free()


func _px() -> Node:
	return get_tree().root.get_node("PixelFx")


## 투사체 비행: speed(처음 속도) + accel(가속도) 또는 duration, arc(포물선), shadow(바닥 그림자)
func fly(from: Vector2, to: Vector2, dur: float, arc: float, opts: Dictionary) -> void:
	_fly = {"from": from, "to": to, "dur": dur, "e": 0.0, "dist": maxf(1.0, from.distance_to(to)),
		"v0": maxf(1.0, float(opts.get("speed", 360.0))), "a": float(opts.get("accel", 0.0)), "arc": arc, "opts": opts,
		"last": from, "fixed": opts.has("duration"),
		"g_from": float(opts.get("ground_from", from.y)), "g_to": float(opts.get("ground_to", to.y))}
	_base_sy = absf(scale.y)
	if opts.get("shadow", false):
		_shadow = Sprite2D.new()
		_shadow.texture = _px().shadow_texture()
		_shadow.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
		_shadow.top_level = true
		_shadow.z_as_relative = false
		_shadow.z_index = 1
		_shadow_w = float(opts.get("shadow_w", 6.0))
		add_child(_shadow)
		_shadow.global_position = Vector2(from.x, _fly.g_from)


func _process(delta: float) -> void:
	if _fly.is_empty():
		return
	var F := _fly
	F.e += delta
	var k: float
	if F.a > 0.0 and not F.fixed:
		k = minf(1.0, (F.v0 * F.e + 0.5 * F.a * F.e * F.e) / F.dist)
	else:
		k = minf(1.0, F.e / maxf(0.01, F.dur))
	var p: Vector2 = F.from.lerp(F.to, k)
	p.y -= F.arc * 4.0 * k * (1.0 - k)
	if p.distance_squared_to(F.last) > 0.01:
		rotation = (p - F.last).angle()
		scale.y = -_base_sy if cos(rotation) < 0.0 else _base_sy
	F.last = p
	global_position = p
	if _shadow:
		var gy := lerpf(F.g_from, F.g_to, k)
		var sk := clampf(1.0 - maxf(0.0, gy - p.y) / 260.0, 0.35, 1.0)
		var fs := absf(scale.x)
		_shadow.global_position = Vector2(p.x - cos(rotation) * _shadow_w * fs * sk * 0.4, gy)   # 촉이 아니라 몸통 아래
		_shadow.scale = Vector2(_shadow_w * fs * sk / 16.0, fs * sk / 3.0)
		_shadow.modulate.a = 0.45 + 0.4 * sk
		_shadow.rotation = 0
	moved.emit(p, k)
	if k >= 1.0:
		var opts: Dictionary = F.opts
		var to: Vector2 = F.to
		_fly = {}
		arrived.emit(to)
		var imp: String = opts.get("impact", "")
		if imp != "":
			var o := {}
			if opts.has("impact_variant"):
				o["variant"] = opts["impact_variant"]
			elif _px().variants(imp).has(variant):
				o["variant"] = variant
			o["scale"] = opts.get("impact_scale", absf(scale.x))
			o["z"] = z_index
			o["parent"] = get_parent()
			_px().play(imp, to, o)
		_end()
