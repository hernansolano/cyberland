extends Node2D

# fondo del nivel tutorial: una pradera verde con un río celeste, dibujado por código
# el y = 0 es el suelo de inicio y hacia arriba los valores son negativos.
# "alto" lo pone nivel.gd según cuántos retos tiene el nivel.
# se usa un RandomNumberGenerator con semilla fija para que los adornos al azar salgan siempre en el mismo lugar

# --- Variables ---
@export var alto := 1100.0


# --- Dibujo ---
func _draw() -> void:
	var rng := RandomNumberGenerator.new()
	rng.seed = 7
	# pasto de los lados, el río y sus orillas
	draw_rect(Rect2(-300, -alto, 1880, alto), Color("#7ccf5a"))
	draw_rect(Rect2(70, -alto, 1240, alto), Color("#8fdcf5"))
	draw_rect(Rect2(70, -alto, 14, alto), Color("#d9f3c8"))
	draw_rect(Rect2(1296, -alto, 14, alto), Color("#d9f3c8"))
	# rayitas blancas del agua
	for i in int(alto / 9.0):
		var p := Vector2(rng.randf_range(100, 1280), rng.randf_range(-alto + 10, -10))
		draw_line(p, p + Vector2(rng.randf_range(20, 55), 0), Color(1, 1, 1, rng.randf_range(0.25, 0.5)), 3)
	# arbustos y flores a los lados del río
	for i in int(alto / 40.0):
		var x := rng.randf_range(-260, 50) if i % 2 == 0 else rng.randf_range(1330, 1560)
		var p := Vector2(x, rng.randf_range(-alto + 20, -20))
		if i % 3 == 0:
			draw_circle(p, rng.randf_range(16, 24), Color("#4caf50"))
		else:
			for k in 5:
				draw_circle(p + Vector2(cos(k * TAU / 5), sin(k * TAU / 5)) * 6, 5, Color("#fff176") if i % 2 == 0 else Color("#f8bbd0"))
			draw_circle(p, 4, Color("#ffb300"))
	# suelo de abajo (inicio) y de arriba (salida)
	draw_rect(Rect2(-300, 0, 1880, 600), Color("#7ccf5a"))
	draw_rect(Rect2(-300, -8, 1880, 16), Color("#f3e3a5"))
	draw_rect(Rect2(-300, -alto - 700, 1880, 700), Color("#7ccf5a"))
	draw_rect(Rect2(-300, -alto - 12, 1880, 16), Color("#f3e3a5"))
	# árboles
	for x in [80, 220, 1080, 1220]:
		draw_circle(Vector2(x, 90), 38, Color("#388e3c"))
		draw_circle(Vector2(x - 10, 78), 18, Color("#66bb6a"))
		draw_circle(Vector2(x, -alto - 160), 38, Color("#388e3c"))
	# cartel de INICIO
	var f := ThemeDB.fallback_font
	draw_rect(Rect2(440, 40, 120, 38), Color("#8d5524"))
	draw_string(f, Vector2(440, 67), "INICIO", HORIZONTAL_ALIGNMENT_CENTER, 120, 20, Color.WHITE)
