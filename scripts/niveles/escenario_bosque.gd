extends Node2D

# fondo del nivel 4: un bosque de noche con antenas y luciérnagas, dibujado por código
# el y = 0 es el suelo de inicio y hacia arriba los valores son negativos.
# "alto" lo pone nivel.gd según cuántos retos tiene el nivel.
# se usa un RandomNumberGenerator con semilla fija para que los adornos al azar salgan siempre en el mismo lugar

# --- Variables ---
@export var alto := 1100.0


# --- Dibujo ---
func _draw() -> void:
	var rng := RandomNumberGenerator.new()
	rng.seed = 44
	# fondo, el sendero del centro y sus bordes
	draw_rect(Rect2(-300, -alto, 1880, alto), Color("#0f2e22"))
	draw_rect(Rect2(70, -alto, 1240, alto), Color("#1b4a38"))
	draw_rect(Rect2(250, -alto, 880, alto), Color("#215a44"))
	draw_rect(Rect2(70, -alto, 10, alto), Color("#6ef0b4", 0.6))
	draw_rect(Rect2(1300, -alto, 10, alto), Color("#6ef0b4", 0.6))
	# líneas inclinadas con puntos, como señales que cruzan el bosque
	for y in range(-120, int(-alto), -200):
		var a := Vector2(90, y)
		var b := Vector2(1290, y - 120)
		draw_line(a, b, Color(0.43, 0.94, 0.7, 0.12), 3)
		for k in 6:
			draw_circle(a.lerp(b, k / 5.0), 4, Color(0.43, 0.94, 0.7, 0.35))
	# hierba
	for i in int(alto / 12.0):
		var p := Vector2(rng.randf_range(100, 1280), rng.randf_range(-alto + 10, -10))
		draw_line(p, p + Vector2(rng.randf_range(4, 10), -rng.randf_range(8, 16)), Color("#2f7a5a"), 2)
	# pinos a los lados (tronco y dos triángulos)
	for i in int(alto / 22.0):
		var x := rng.randf_range(-270, 40) if i % 2 == 0 else rng.randf_range(1340, 1570)
		var p := Vector2(x, rng.randf_range(-alto + 30, -30))
		var r := rng.randf_range(26, 44)
		draw_rect(Rect2(p.x - 5, p.y, 10, r), Color("#4a3322"))
		draw_colored_polygon(PackedVector2Array([p + Vector2(-r, r * 0.4), p + Vector2(0, -r * 1.3), p + Vector2(r, r * 0.4)]), Color("#1f6b45") if i % 3 else Color("#185a3a"))
		draw_colored_polygon(PackedVector2Array([p + Vector2(-r * 0.7, -r * 0.2), p + Vector2(0, -r * 1.7), p + Vector2(r * 0.7, -r * 0.2)]), Color("#2a8a58"))
	# antenas pequeñas en las orillas
	for y in range(-260, int(-alto), -300):
		for x in [30, 1350]:
			draw_line(Vector2(x, y), Vector2(x, y - 70), Color("#9aa6b8"), 4)
			draw_line(Vector2(x - 14, y), Vector2(x, y - 50), Color("#9aa6b8"), 2)
			draw_line(Vector2(x + 14, y), Vector2(x, y - 50), Color("#9aa6b8"), 2)
			draw_circle(Vector2(x, y - 74), 7, Color("#d4ff5c"))
			draw_arc(Vector2(x, y - 74), 18, -PI * 0.85, -PI * 0.15, 12, Color(0.83, 1, 0.36, 0.6), 3)
	# luciérnagas
	for i in int(alto / 30.0):
		var p := Vector2(rng.randf_range(-260, 1560), rng.randf_range(-alto + 10, -10))
		draw_circle(p, 7, Color(0.83, 1, 0.36, 0.15))
		draw_circle(p, 2.5, Color("#eaffb0"))
	# suelo de inicio
	draw_rect(Rect2(-300, 0, 1880, 600), Color("#163d2d"))
	draw_rect(Rect2(-300, -8, 1880, 16), Color("#6ef0b4"))
	# cielo con estrellas y franjas de aurora
	var cielo := -alto - 700
	draw_rect(Rect2(-300, cielo, 1880, 700), Color("#0a1b2a"))
	for i in 60:
		draw_circle(Vector2(rng.randf_range(-280, 1560), rng.randf_range(cielo + 20, -alto - 200)), rng.randf_range(1, 2.2), Color(1, 1, 1, rng.randf_range(0.4, 0.9)))
	for banda in 3:
		var pts := PackedVector2Array()
		for k in 41:
			var x := -300.0 + k * 47.0
			pts.append(Vector2(x, cielo + 200 + banda * 60 + sin(k * 0.45 + banda) * 40))
		draw_polyline(pts, Color(0.43, 0.94, 0.7, 0.35 - banda * 0.08), 18 - banda * 4)
	# siluetas de pinos y la antena grande de la salida
	for i in 26:
		var x := -300.0 + i * 74.0 + rng.randf_range(-10, 10)
		var h := rng.randf_range(120, 220)
		draw_colored_polygon(PackedVector2Array([Vector2(x - 46, -alto - 90), Vector2(x, -alto - 90 - h), Vector2(x + 46, -alto - 90)]), Color("#0d2a1e"))
	draw_line(Vector2(640, -alto - 90), Vector2(640, -alto - 380), Color("#9aa6b8"), 8)
	draw_line(Vector2(600, -alto - 90), Vector2(640, -alto - 300), Color("#9aa6b8"), 4)
	draw_line(Vector2(680, -alto - 90), Vector2(640, -alto - 300), Color("#9aa6b8"), 4)
	draw_circle(Vector2(640, -alto - 388), 12, Color("#d4ff5c"))
	for r in [34, 60, 86]:
		draw_arc(Vector2(640, -alto - 388), r, -PI * 0.8, -PI * 0.2, 20, Color(0.83, 1, 0.36, 0.6), 5)
	draw_rect(Rect2(-300, -alto - 90, 1880, 90), Color("#163d2d"))
	draw_rect(Rect2(-300, -alto - 12, 1880, 16), Color("#6ef0b4"))
	# arbustos del inicio
	for x in [70, 210, 1070, 1210]:
		draw_circle(Vector2(x, 85), 36, Color("#1f6b45"))
		draw_circle(Vector2(x - 10, 75), 16, Color("#2a8a58"))
	# cartel de INICIO
	var f := ThemeDB.fallback_font
	draw_rect(Rect2(440, 40, 120, 38), Color("#134a3a"))
	draw_rect(Rect2(440, 40, 120, 4), Color("#d4ff5c"))
	draw_string(f, Vector2(440, 67), "INICIO", HORIZONTAL_ALIGNMENT_CENTER, 120, 20, Color.WHITE)
