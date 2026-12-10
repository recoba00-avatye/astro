extends Node
## PixelFx — 도트 이펙트 재생기 (오토로드 이름: PixelFx)
##
## 기본:
##   PixelFx.play("slash", global_pos)
##   PixelFx.play("hit", pos, {"variant": "ice", "scale": 4})
##   var fx := PixelFx.play("slash", pos, {"rotation": angle, "flip": true})
##   fx.hit.connect(func(): enemy.take_damage(10))   # 맞는 프레임에 호출
##
## 투사체:
##   var b := PixelFx.shoot("proj_fire", from, to, {"speed": 420, "impact": "explosion_small"})
##   b.arrived.connect(func(p): enemy.take_damage(5))
##
## 옵션 (모두 생략 가능)
##   variant  색 이름 (manifest 의 variants, 기본 = 첫 번째)
##   scale    도트 배율 (기본 default_scale = 3). 정수 배율을 권장
##   rotation 라디안 / flip 좌우 반전 / flip_v 상하 반전
##   speed    재생 속도 배율 (1 = 원래 fps)
##   parent   붙일 노드 (기본 = 현재 씬). 위치는 항상 global 좌표
##   z        z_index (기본 50)
##   loop     반복 여부 덮어쓰기
##   modulate 색 곱하기 (Color)

const ROOT := "res://addons/pixel_fx/"
const SpriteScript := preload("res://addons/pixel_fx/pixel_fx_sprite.gd")
const CasingScript := preload("res://addons/pixel_fx/pixel_fx_casing.gd")

var default_scale := 3.0
var default_z := 50
var effects: Dictionary = {}          # name -> manifest entry
var variants_ko: Dictionary = {}
var _frames_cache: Dictionary = {}    # "name_variant" -> SpriteFrames


func _ready() -> void:
	_load_manifest()


func _load_manifest() -> void:
	var f := FileAccess.open(ROOT + "manifest.json", FileAccess.READ)
	if f == null:
		push_error("PixelFx: manifest.json 을 열 수 없음")
		return
	var data = JSON.parse_string(f.get_as_text())
	if typeof(data) != TYPE_DICTIONARY:
		push_error("PixelFx: manifest.json 형식 오류")
		return
	effects = data.get("effects", {})
	variants_ko = data.get("variants_ko", {})


func has(fx_name: String) -> bool:
	return effects.has(fx_name)


func list() -> Array:
	return effects.keys()


func variants(fx_name: String) -> Array:
	return effects.get(fx_name, {}).get("variants", [])


## 이펙트 하나 재생. 끝나면 스스로 사라짐 (loop 이면 stop_fx() 로 끔).
func play(fx_name: String, pos: Vector2, opts: Dictionary = {}) -> Node2D:
	if not effects.has(fx_name):
		push_warning("PixelFx: 없는 이펙트 '%s'" % fx_name)
		return null
	var info: Dictionary = effects[fx_name]
	var variant: String = opts.get("variant", info["default"])
	if not info["variants"].has(variant):
		push_warning("PixelFx: '%s' 에 '%s' 색이 없어 기본색 사용" % [fx_name, variant])
		variant = info["default"]
	var looping: bool = opts.get("loop", info["loop"])
	var frames := _get_frames(fx_name, variant, info, looping)
	if frames == null:
		return null

	var spr: AnimatedSprite2D = SpriteScript.new()
	spr.sprite_frames = frames
	spr.centered = false
	spr.offset = -Vector2(info["pivot"][0], info["pivot"][1])
	spr.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	var s: float = opts.get("scale", default_scale)
	spr.scale = Vector2(s * (-1.0 if opts.get("flip", false) else 1.0), s * (-1.0 if opts.get("flip_v", false) else 1.0))
	spr.rotation = opts.get("rotation", 0.0)
	spr.z_index = opts.get("z", default_z)
	spr.speed_scale = opts.get("speed", 1.0)
	if opts.has("modulate"):
		spr.modulate = opts["modulate"]
	spr.fx_name = fx_name
	spr.variant = variant
	spr.hit_frame = int(info.get("hit", -1))
	spr.looping = looping

	var parent: Node = opts.get("parent", null)
	if parent == null:
		parent = get_tree().current_scene if get_tree().current_scene else get_tree().root
	parent.add_child(spr)
	spr.global_position = pos
	spr.start()
	return spr


## 캐릭터(PixelChar)에 맞춰 재생: 이펙트의 anchor(발밑/몸/머리)에 붙이고 배율도 캐릭터에 맞춤.
## opts 에 "anchor": "feet"|"center"|"head" 로 덮어쓰기, "follow": true 면 캐릭터를 따라다님.
func play_on(fx_name: String, ch: Node2D, opts: Dictionary = {}) -> Node2D:
	if not effects.has(fx_name):
		push_warning("PixelFx: 없는 이펙트 '%s'" % fx_name)
		return null
	var a := str(opts.get("anchor", effects[fx_name].get("anchor", "center")))
	if a == "area":
		a = "feet"
	elif a == "screen" or a == "projectile":
		a = "center"
	var pos: Vector2 = ch.anchor(a) if ch.has_method("anchor") else ch.global_position
	var o := opts.duplicate()
	if not o.has("scale") and "fx_scale" in ch:
		o["scale"] = ch.fx_scale
	if not o.has("parent"):
		o["parent"] = ch if opts.get("follow", false) else ch.get_parent()
	var spr = play(fx_name, pos, o)
	if spr and opts.get("follow", false):
		spr.global_position = pos
	return spr


## 투사체: from 에서 to 로 날아가고(진행 방향으로 회전), 도착하면 impact 이펙트 재생.
## opts: speed(처음 속도 px/초, 기본 360), accel(가속도 px/초²) 또는 duration(초), arc(포물선 높이 px),
##       shadow(true = 바닥 그림자), ground_from/ground_to(그림자 바닥 y), shadow_w(그림자 폭 도트 px),
##       impact(이펙트 이름), impact_variant, impact_scale + play() 옵션 전부
## 신호: arrived(pos), moved(pos, k)
func shoot(fx_name: String, from: Vector2, to: Vector2, opts: Dictionary = {}) -> Node2D:
	var o := opts.duplicate()
	o["loop"] = true
	o["rotation"] = (to - from).angle()
	var spr = play(fx_name, from, o)
	if spr == null:
		return null
	var dist := from.distance_to(to)
	var v0 := maxf(1.0, float(opts.get("speed", 360.0)))
	var a := float(opts.get("accel", 0.0))
	var dur: float = opts.get("duration", ((-v0 + sqrt(v0 * v0 + 2.0 * a * dist)) / a) if a > 0.0 else dist / v0)
	spr.fly(from, to, dur, float(opts.get("arc", 0.0)), opts)
	return spr


## 탄피: 튀어나와 통통 튀다 멈추고 사라짐. opts: variant, scale, dir(-1 = 왼쪽으로), ground_y, parent
func casing(fx_name: String, pos: Vector2, opts: Dictionary = {}) -> Node2D:
	if not effects.has(fx_name):
		return null
	var info: Dictionary = effects[fx_name]
	var v: String = opts.get("variant", info["default"])
	var frames := _get_frames(fx_name, v, info, true)
	var c: AnimatedSprite2D = CasingScript.new()
	c.sprite_frames = frames
	c.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	c.offset = Vector2(0, -2)   # 누운 탄피의 아래쪽이 바닥선에 닿게
	var s: float = opts.get("scale", default_scale)
	c.scale = Vector2(s, s)
	c.s = s
	c.z_index = opts.get("z", default_z)
	var dir: float = opts.get("dir", -1.0)
	c.vel = Vector2(dir * randf_range(14, 36) * s, -randf_range(38, 60) * s)
	c.g = 300.0 * s
	c.ground_y = opts.get("ground_y", pos.y + 20 * s)
	var parent: Node = opts.get("parent", null)
	if parent == null:
		parent = get_tree().current_scene if get_tree().current_scene else get_tree().root
	parent.add_child(c)
	c.global_position = pos
	c.play("default")
	return c


var _shadow_tex: ImageTexture
## 투사체 그림자용 작은 픽셀 타원 (16x5)
func shadow_texture() -> ImageTexture:
	if _shadow_tex:
		return _shadow_tex
	var img := Image.create(16, 5, false, Image.FORMAT_RGBA8)
	for y in 5:
		for x in 16:
			var dx := (x + 0.5 - 8.0) / 8.0
			var dy := (y + 0.5 - 2.5) / 2.5
			if dx * dx + dy * dy <= 1.0:
				img.set_pixel(x, y, Color(0, 0, 0, 0.7))
	_shadow_tex = ImageTexture.create_from_image(img)
	return _shadow_tex


func _get_frames(fx_name: String, variant: String, info: Dictionary, looping: bool) -> SpriteFrames:
	var key := fx_name + "_" + variant + ("_L" if looping else "")
	if _frames_cache.has(key):
		return _frames_cache[key]
	var path := ROOT + "sheets/" + fx_name + "_" + variant + ".png"
	var tex: Texture2D = load(path)
	if tex == null:
		push_error("PixelFx: 시트 없음 " + path)
		return null
	var sf := SpriteFrames.new()
	sf.set_animation_speed("default", float(info["fps"]))
	sf.set_animation_loop("default", looping)
	var w := int(info["w"])
	var h := int(info["h"])
	for i in int(info["frames"]):
		var at := AtlasTexture.new()
		at.atlas = tex
		at.region = Rect2(i * w, 0, w, h)
		sf.add_frame("default", at)
	_frames_cache[key] = sf
	return sf


## 시트 없이 미리 불러두기 (첫 재생 끊김 방지)
func preload_fx(names: Array) -> void:
	for n in names:
		if effects.has(n):
			for v in effects[n]["variants"]:
				_get_frames(n, v, effects[n], bool(effects[n]["loop"]))
