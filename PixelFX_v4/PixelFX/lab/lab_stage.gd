extends Node2D
## 랩 무대: 배경·바닥·HP 바 그리기.

var size := Vector2(1280, 360)
var ground := 300.0
var bg := Color("#0d0c1a")
var floor_col := Color("#17152c")
var chars: Array = []
var show_hp := true


func _process(_d: float) -> void:
	queue_redraw()


func _draw() -> void:
	draw_rect(Rect2(Vector2(-20, -20), size + Vector2(40, 40)), bg)
	draw_rect(Rect2(Vector2(-20, ground), Vector2(size.x + 40, size.y - ground + 20)), floor_col)
	draw_rect(Rect2(Vector2(-20, ground), Vector2(size.x + 40, 3)), Color(0, 0, 0, 0.25))
	for c in chars:
		if not is_instance_valid(c):
			continue
		var feet: Vector2 = c.anchor("feet") - global_position
		draw_rect(Rect2(feet + Vector2(-3.5 * c.fx_scale, -1), Vector2(7 * c.fx_scale, 3)), Color(0, 0, 0, 0.3))
		if show_hp:
			var h: Vector2 = c.anchor("head") - global_position
			var w := 40.0
			draw_rect(Rect2(h + Vector2(-w / 2 - 1, -12), Vector2(w + 2, 6)), Color(0, 0, 0, 0.7))
			var k := clampf(c.hp / c.max_hp, 0, 1)
			draw_rect(Rect2(h + Vector2(-w / 2, -11), Vector2(w * k, 4)), Color("#5ad86a") if k > 0.3 else Color("#ff5a3c"))
