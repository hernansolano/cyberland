extends Node
# Herramienta de documentación (no forma parte del juego).
# Se inyecta como autoload en una COPIA del proyecto, juega los niveles
# automáticamente y guarda capturas reales en la carpeta indicada.

var salida := ""


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	var args := OS.get_cmdline_user_args()
	salida = args[0] if args.size() > 0 else OS.get_user_data_dir().path_join("capturas")
	DirAccess.make_dir_recursive_absolute(salida)
	await _esperar(0.5)
	await _ejecutar()
	get_tree().quit()


# --- Utilidades ---
func _esperar(s: float) -> void:
	await get_tree().create_timer(s, true, false, true).timeout


func _foto(nombre: String) -> void:
	await RenderingServer.frame_post_draw
	var img := get_viewport().get_texture().get_image()
	img.save_png(salida.path_join(nombre + ".png"))
	print("captura: ", nombre, " ", img.get_size())


func _ir(ruta: String, espera := 1.2) -> void:
	get_tree().change_scene_to_file(ruta)
	await _esperar(espera)


func _nivel() -> Node:
	return get_tree().get_first_node_in_group("nivel")


func _esperar_hasta(cond: Callable, limite := 15.0) -> void:
	var t := 0.0
	while not cond.call() and t < limite:
		await get_tree().process_frame
		t += get_process_delta_time()


func _opcion(nivel: Node, correcta: bool) -> Node:
	for o in nivel.filas[nivel.actual].get_children():
		if o.es_correcta == correcta and o.estado == "activa":
			return o
	return null


# --- Guion de capturas ---
func _ejecutar() -> void:
	Juego.reiniciar_progreso()

	await _ir("res://escenas/menus/menu_principal.tscn", 1.5)
	await _foto("menu_principal")
	# opciones con la pregunta de reiniciar progreso (no se confirma)
	await _ir("res://escenas/menus/opciones.tscn")
	await _foto("opciones")
	get_tree().current_scene._on_reiniciar_pressed()
	await _esperar(0.4)
	await _foto("opciones_reiniciar")
	await _ir(Juego.ESCENA_SELECCION)
	await _foto("selector_inicio")

	# Nivel tutorial: carga, inicio, error, acierto, resumen y transición.
	Juego.jugar_nivel(0)
	await _esperar(0.9)
	await _foto("t_carga")
	await _esperar_hasta(func() -> bool: return _nivel() != null)
	await _esperar(1.0)
	var tut := _nivel()
	await _foto("t_inicio")
	tut._on_elegida(_opcion(tut, false))
	await _esperar(0.2)
	await _foto("t_error")
	await _esperar(1.0)
	tut._on_elegida(_opcion(tut, true))
	await _esperar(0.4)
	await _foto("t_acierto")
	while tut.actual < tut.desafios.size():
		var previo_t: int = tut.actual
		await _esperar_hasta(func() -> bool: return not tut.bloqueado or tut.actual >= tut.desafios.size())
		if tut.actual >= tut.desafios.size():
			break
		tut._on_elegida(_opcion(tut, true))
		await _esperar_hasta(func() -> bool: return tut.actual > previo_t or tut.panel_final.visible)
	await _esperar_hasta(func() -> bool: return tut.panel_final.visible)
	await _esperar(0.8)
	await _foto("t_resumen")
	tut._on_continuar()
	await _esperar(1.4)
	await _foto("t_transicion")

	# Niveles 1 a 5 jugados de principio a fin.
	for i in [1, 2, 3, 4, 5]:
		Juego.desbloqueado = max(Juego.desbloqueado, i)
		Juego.jugar_nivel(i)
		await _esperar(0.9)
		await _foto("n%d_carga" % i)
		await _esperar_hasta(func() -> bool: return _nivel() != null)
		await _esperar(1.0)
		var nivel := _nivel()
		await _foto("n%d_inicio" % i)

		# Error en el primer reto.
		nivel._on_elegida(_opcion(nivel, false))
		await _esperar(0.2)
		await _foto("n%d_error" % i)
		await _esperar(1.0)

		# Acierto: el objeto aparece / cae.
		nivel._on_elegida(_opcion(nivel, true))
		await _esperar(0.75 if i == 5 else 0.4)
		await _foto("n%d_acierto" % i)

		# Resto de retos correctos; captura a mitad del nivel.
		while nivel.actual < nivel.desafios.size():
			var previo: int = nivel.actual
			await _esperar_hasta(func() -> bool: return not nivel.bloqueado or nivel.actual >= nivel.desafios.size())
			if nivel.actual >= nivel.desafios.size():
				break
			if nivel.actual == 1 and i == 2:
				await _esperar(0.5)
				await _foto("n2_reto2")  # HUD del Nivel 2 con la primera llave
			# comodines (el tutorial regaló uno de cada uno)
			if i == 1 and nivel.actual == 1:
				nivel._usar_comodin("lupa")
				await _esperar(0.7)
				await _foto("n1_lupa")
			if i == 1 and nivel.actual == 2:
				nivel._usar_comodin("ayuda")
				await _esperar(0.3)
				await _foto("n1_ayuda")
			if i == 2 and nivel.actual == 2:
				nivel._usar_comodin("respaldo")
				await _esperar(0.3)
				nivel._on_elegida(_opcion(nivel, false))
				await _esperar(0.3)
				await _foto("n2_respaldo")
				await _esperar(1.0)
			print("prueba: nivel %d reto %d vidas %d puntos %d comodines %s" % [i, nivel.actual + 1, nivel.vidas, nivel.puntos, Juego.comodines])
			if nivel.actual == 3:
				await _esperar(0.5)
				await _foto("n%d_reto4" % i)
			nivel._on_elegida(_opcion(nivel, true))
			await _esperar_hasta(func() -> bool: return nivel.actual > previo or nivel.panel_final.visible)
		await _esperar_hasta(func() -> bool: return nivel.panel_final.visible)
		await _esperar(0.8)
		await _foto("n%d_resumen" % i)
		print("prueba: fin nivel %d vidas %d puntos %d/%d ganados %s" % [i, nivel.vidas, nivel.puntos, nivel.puntos_maximos(), nivel.ganados])
		nivel._on_continuar()
		await _esperar(1.4)
		await _foto("n%d_transicion" % i)

	# Sin vidas en los niveles 1 y 3 (evidencia del reinicio).
	for i in [1, 3]:
		Juego.nivel_actual = i
		await _ir(Juego.niveles[i]["escena"], 1.0)
		var nv := _nivel()
		while nv.vidas > 0:
			var mala := _opcion(nv, false)
			if mala == null:
				var previo: int = nv.actual
				nv._on_elegida(_opcion(nv, true))
				await _esperar_hasta(func() -> bool: return nv.actual > previo and not nv.bloqueado)
				continue
			nv._on_elegida(mala)
			await _esperar(0.6)
		await _esperar(0.4)
		await _foto("n%d_sin_vidas" % i)
		await _esperar(3.5)
		get_tree().paused = false

	# Transición después del Nivel 2 con los puntajes máximos de los niveles previos.
	Juego.puntos_nivel = {0: 200, 1: 625, 2: 750}
	Juego.desbloqueado = 3
	Juego.nivel_actual = 2
	await _ir(Juego.ESCENA_TRANSICION, 1.4)
	await _foto("transicion_n2")

	# Selector con todos los niveles completados (puntajes máximos).
	Juego.puntos_nivel = {0: 200, 1: 625, 2: 750, 3: 800, 4: 875, 5: 1000}
	Juego.desbloqueado = 6
	await _ir(Juego.ESCENA_SELECCION)
	await _foto("selector_final")

	await _ir("res://escenas/menus/creditos.tscn", 2.5)
	await _foto("creditos")
	Juego.reiniciar_progreso()

	# Mapa completo de cada nivel (el nodo Mundo con sus sprites), a un cuarto de su tamaño.
	var mapas := {"practica": "nivel_tutorial", "rio": "nivel_1", "castillo": "nivel_2",
		"ciudad": "nivel_3", "bosque": "nivel_4", "nucleo": "nivel_5"}
	for f in mapas:
		var nivel: Node = load("res://escenas/niveles/%s.tscn" % mapas[f]).instantiate()
		var mundo: Node = nivel.get_node("Mundo")
		nivel.remove_child(mundo)
		nivel.free()
		var arriba := -730 - 700 if f == "practica" else -1540 - 700
		var vista := SubViewport.new()
		vista.size = Vector2i(1880, 600 - arriba)
		vista.render_target_update_mode = SubViewport.UPDATE_ALWAYS
		vista.canvas_transform = Transform2D(0, Vector2(300, -arriba))
		vista.add_child(mundo)
		add_child(vista)
		for i in 3:
			await RenderingServer.frame_post_draw
		var img := vista.get_texture().get_image()
		img.resize(img.get_width() / 4, img.get_height() / 4, Image.INTERPOLATE_LANCZOS)
		img.save_png(salida.path_join("fondo_" + f + ".png"))
		print("captura: fondo_", f, " ", img.get_size())
		vista.queue_free()
