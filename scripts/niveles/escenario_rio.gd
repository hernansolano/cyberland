extends Node2D

# fondo del nivel 1: un río turquesa al atardecer, dibujado por código
# el y = 0 es el suelo de inicio y hacia arriba los valores son negativos.
# "alto" lo pone nivel.gd según cuántos retos tiene el nivel.
# se usa un RandomNumberGenerator con semilla fija para que los adornos al azar salgan siempre en el mismo lugar

# --- Variables ---
@export var alto := 1100.0


# --- Dibujo ---
func _draw() -> void:
	var rng := RandomNumberGenerator.new()
	rng.seed = 21
	# tierra de los lados, el río (más claro en el centro) y sus orillas
	draw_rect(Rect2(-300, -alto, 1880, alto), Color("#6b3a2e"))
	draw_rect(Rect2(70, -alto, 1240, alto), Color("#139a94"))
	draw_rect(Rect2(260, -alto, 860, alto), Color("#22b8ad"))
	draw_rect(Rect2(70, -alto, 12, alto), Color("#f4a261"))
	draw_rect(Rect2(1298, -alto, 12, alto), Color("#f4a261"))
	# reflejos naranjas y rosados del atardecer en el agua
	for i in int(alto / 8.0):
		var p := Vector2(rng.randf_range(100, 1280), rng.randf_range(-alto + 10, -10))
		var c := Color("#ffb38a") if i % 2 == 0 else Color("#ff8fab")
		c.a = rng.randf_range(0.35, 0.65)
		draw_line(p, p + Vector2(rng.randf_range(24, 70), 0), c, 3)
	# piedras y flores a los lados
	for i in int(alto / 40.0):
		var x := rng.randf_range(-260, 50) if i % 2 == 0 else rng.randf_range(1330, 1560)
		var p := Vector2(x, rng.randf_range(-alto + 20, -20))
		if i % 3 == 0:
			draw_circle(p, rng.randf_range(18, 30), Color("#3d2a3a"))
			draw_circle(p + Vector2(-5, -5), rng.randf_range(6, 10), Color("#6d4c5e"))
		else:
			draw_circle(p, rng.randf_range(14, 22), Color("#a0522d"))
			draw_circle(p, 5, Color("#ffd166"))
	# troncos flotando
	for y in range(-360, int(-alto), -280):
		draw_rect(Rect2(110, y, 100, 20), Color("#4a2c20"))
		draw_rect(Rect2(1170, y + 70, 100, 20), Color("#4a2c20"))
	# suelo de inicio
	draw_rect(Rect2(-300, 0, 1880, 600), Color("#8c5a3c"))
	draw_rect(Rect2(-300, -10, 1880, 20), Color("#f4a261"))
	# cielo de atardecer por franjas, el sol y el suelo de la salida
	var cielo := -alto - 700
	var franjas := [Color("#ff7b54"), Color("#ff8f6b"), Color("#ffa585"), Color("#ffb7a0"), Color("#ffc6c0"), Color("#f7a8c4")]
	for i in franjas.size():
		draw_rect(Rect2(-300, cielo + i * 100, 1880, 100), franjas[i])
	draw_circle(Vector2(640, -alto - 120), 90, Color("#ffd166"))
	draw_circle(Vector2(640, -alto - 120), 120, Color(1, 0.82, 0.4, 0.25))
	draw_rect(Rect2(-300, -alto - 100, 1880, 100), Color("#8c5a3c"))
	draw_rect(Rect2(-300, -alto - 12, 1880, 20), Color("#f4a261"))
	# arbustos del inicio
	for x in [70, 210, 1070, 1210]:
		draw_circle(Vector2(x, 85), 38, Color("#5c3b2e"))
		draw_circle(Vector2(x - 10, 75), 18, Color("#e76f51"))
	# cartel de INICIO
	var f := ThemeDB.fallback_font
	draw_rect(Rect2(440, 40, 120, 38), Color("#5a1f2b"))
	draw_string(f, Vector2(440, 67), "INICIO", HORIZONTAL_ALIGNMENT_CENTER, 120, 20, Color.WHITE)
