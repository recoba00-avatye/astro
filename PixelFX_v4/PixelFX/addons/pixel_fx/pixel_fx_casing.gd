extends AnimatedSprite2D
## PixelFx.casing() 이 만드는 탄피: 중력으로 떨어져 바닥에서 2~3번 튀고, 눕고(첫 프레임), 서서히 사라짐.

var vel := Vector2.ZERO
var g := 900.0
var ground_y := 0.0
var s := 3.0
var bounce := 0
var rest := 0.0


func _process(delta: float) -> void:
	if rest > 0.0:
		rest += delta
		if rest > 1.4:
			modulate.a = maxf(0.0, 1.0 - (rest - 1.4) / 0.5)
			if modulate.a <= 0.0:
				queue_free()
		return
	vel.y += g * delta
	global_position += vel * delta
	if global_position.y >= ground_y and vel.y > 0.0:
		global_position.y = ground_y
		bounce += 1
		if bounce >= 3 or absf(vel.y) < 30.0 * s:
			rest = 0.0001
			stop()
			frame = 0
		else:
			vel.y = -vel.y * 0.38
			vel.x *= 0.55
