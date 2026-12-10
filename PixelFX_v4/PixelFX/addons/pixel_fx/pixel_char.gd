class_name PixelChar
extends Node2D
## 행열 스프라이트 시트 캐릭터. 웹 랩에서 내보낸 캐릭터 JSON 을 그대로 읽음.
##
##   var hero := PixelChar.new()
##   hero.load_def_file("res://lab/characters/knight.json")   # 같은 폴더의 PNG 를 찾음
##   add_child(hero); hero.position = Vector2(200, 300); hero.facing = 1
##   hero.play_anim("attack", func(): print("타격 프레임"), func(): print("끝"))
##   PixelFx.play_on("slash", enemy)        # 캐릭터의 발밑/몸/머리에 자동으로 붙음
##
## JSON: { name, image, cols, rows, scale, pivot:[발x, 발y], body:[몸폭, 키], face: 1|-1,
##         anims: { idle:{row,start,count,fps,loop,hit?, image?, cols?, rows?}, attack, cast, hit, death, walk } }
## image 는 JSON 기준 상대 경로, res:// 경로, 또는 data:image/png;base64,... (웹 "이미지 포함" 내보내기) 모두 됨.

signal anim_hit(anim_name: String)
signal anim_finished(anim_name: String)

@export_file("*.json") var def_path := ""
@export var facing := 1:
	set(v):
		facing = 1 if v >= 0 else -1
		_apply_scale()

var def: Dictionary = {}
var pixel_scale := 3.0
## 이펙트 배율 (JSON fx_scale, 없으면 키로 자동). 이펙트는 32px 캐릭터 기준이라 고해상도 캐릭터는 이 값을 씀
var fx_scale := 3.0
var sprite: AnimatedSprite2D
var hp := 200.0
var max_hp := 200.0
var dead := false
var offset_x := 0.0:
	set(v):
		offset_x = v
		if sprite:
			sprite.position.x = v

var _on_hit := Callable()
var _on_end := Callable()
var _hit_frame := -1
var _hit_sent := false
var _shake_tw: Tween


func _ready() -> void:
	if def.is_empty() and def_path != "":
		load_def_file(def_path)


func load_def_file(path: String) -> bool:
	var txt := FileAccess.get_file_as_string(path)
	var d = JSON.parse_string(txt)
	if typeof(d) != TYPE_DICTIONARY:
		push_error("PixelChar: JSON 을 읽을 수 없음 " + path)
		return false
	load_def(d, path.get_base_dir())
	return true


func load_def(d: Dictionary, base_dir: String = "res://") -> void:
	def = d
	pixel_scale = float(d.get("scale", 3))
	var body: Array = d.get("body", [16, 24])
	fx_scale = float(d.get("fx_scale", maxf(1.0, roundf(float(body[1]) * pixel_scale / 26.0))))
	if sprite == null:
		sprite = AnimatedSprite2D.new()
		sprite.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
		sprite.centered = false
		add_child(sprite)
		sprite.frame_changed.connect(_on_frame)
		sprite.animation_finished.connect(_on_anim_done)
	var main_tex := _tex(base_dir, str(d.get("image", "")))
	var sf := SpriteFrames.new()
	if sf.has_animation("default"):
		sf.remove_animation("default")
	var anims: Dictionary = d.get("anims", {})
	for n in anims:
		var a: Dictionary = anims[n]
		var tex: Texture2D = _tex(base_dir, str(a.image)) if a.has("image") else main_tex
		if tex == null:
			continue
		var cols := int(a.get("cols", d.get("cols", 1)))
		var rows := int(a.get("rows", d.get("rows", 1)))
		var fw := tex.get_width() / float(cols)
		var fh := tex.get_height() / float(rows)
		sf.add_animation(n)
		sf.set_animation_speed(n, float(a.get("fps", 8)))
		sf.set_animation_loop(n, bool(a.get("loop", false)))
		for i in int(a.get("count", 1)):
			var idx := int(a.get("start", 0)) + i
			var at := AtlasTexture.new()
			at.atlas = tex
			at.region = Rect2(floor((idx % cols) * fw), floor((int(a.get("row", 0)) + idx / cols) * fh), floor(fw), floor(fh))
			sf.add_frame(n, at)
	sprite.sprite_frames = sf
	var piv: Array = d.get("pivot", [16, 31])
	sprite.offset = Vector2(-float(piv[0]), -float(piv[1]) - 1.0)
	_apply_scale()
	play_anim("idle")


func _tex(base_dir: String, src: String) -> Texture2D:
	if src == "":
		return null
	if src.begins_with("data:"):
		var raw := Marshalls.base64_to_raw(src.substr(src.find(",") + 1))
		var img := Image.new()
		if img.load_png_from_buffer(raw) != OK:
			return null
		return ImageTexture.create_from_image(img)
	var path := src if (src.begins_with("res://") or src.begins_with("user://")) else base_dir.path_join(src)
	if ResourceLoader.exists(path):
		return load(path)
	var img2 := Image.load_from_file(ProjectSettings.globalize_path(path))
	if img2:
		return ImageTexture.create_from_image(img2)
	push_warning("PixelChar: 이미지 없음 " + path)
	return null


func _apply_scale() -> void:
	if sprite == null:
		return
	var flip := facing * int(def.get("face", 1)) < 0
	sprite.scale = Vector2(-pixel_scale if flip else pixel_scale, pixel_scale)


func has_anim(n: String) -> bool:
	return sprite != null and sprite.sprite_frames != null and sprite.sprite_frames.has_animation(n)


## 애니 재생. on_hit = anims.<이름>.hit 프레임, on_end = 끝(반복 애니는 안 옴)
func play_anim(n: String, on_hit: Callable = Callable(), on_end: Callable = Callable()) -> bool:
	if not has_anim(n):
		# 애니가 없어도 스킬이 멈추지 않게 짧게 기다렸다가 콜백
		if on_hit.is_valid():
			get_tree().create_timer(0.12).timeout.connect(on_hit)
		if on_end.is_valid():
			get_tree().create_timer(0.26).timeout.connect(on_end)
		return false
	_on_hit = on_hit
	_on_end = on_end
	_hit_sent = false
	var a: Dictionary = def.get("anims", {}).get(n, {})
	_hit_frame = int(a.get("hit", -1))
	sprite.play(n)
	sprite.frame = 0
	if _hit_frame == 0:
		_send_hit()
	return true


func _on_frame() -> void:
	if not _hit_sent and _hit_frame > 0 and sprite.frame >= _hit_frame:
		_send_hit()


func _send_hit() -> void:
	_hit_sent = true
	anim_hit.emit(sprite.animation)
	if _on_hit.is_valid():
		_on_hit.call()


func _on_anim_done() -> void:
	var n := String(sprite.animation)
	if not _hit_sent and _on_hit.is_valid():
		_send_hit()
	anim_finished.emit(n)
	var cb := _on_end
	_on_end = Callable()
	if cb.is_valid():
		cb.call()
	elif n != "death" and not dead:
		play_anim("idle")


## 캐릭터 위의 점(전역 좌표). kind: feet | center | head
func anchor(kind: String = "center") -> Vector2:
	var body: Array = def.get("body", [16, 24])
	var bh := float(body[1]) * pixel_scale
	var p := global_position + Vector2(offset_x * scale.x, 0)
	match kind:
		"feet":
			return p
		"head":
			return p + Vector2(0, -bh - 2 * pixel_scale)
		_:
			return p + Vector2(0, -bh * 0.5)


func hurt() -> void:
	flash()
	if _shake_tw:
		_shake_tw.kill()
	_shake_tw = create_tween()
	for i in 4:
		_shake_tw.tween_property(sprite, "position:x", offset_x + (pixel_scale if i % 2 == 0 else -pixel_scale), 0.04)
	_shake_tw.tween_property(sprite, "position:x", offset_x, 0.04)
	if not dead:
		var back := func():
			if not dead:
				play_anim("idle")
		play_anim("hit", Callable(), back)


func flash(t: float = 0.09) -> void:
	sprite.modulate = Color(6, 6, 6)
	var tw := create_tween()
	tw.tween_interval(t)
	tw.tween_callback(func(): sprite.modulate = Color.WHITE)


func die() -> void:
	dead = true
	play_anim("death")


func revive() -> void:
	dead = false
	hp = max_hp
	modulate = Color.WHITE
	play_anim("idle")
