extends Node

# autoload "Juego": está siempre cargado y cualquier escena lo usa escribiendo Juego.algo.
# guarda la lista de niveles, los puntos, qué niveles están desbloqueados y el volumen.

# --- Variables ---
const ARCHIVO_PROGRESO := "user://progreso.cfg"
const ESCENA_CARGA := "res://escenas/menus/carga.tscn"
const ESCENA_TRANSICION := "res://escenas/menus/transicion.tscn"
const ESCENA_SELECCION := "res://escenas/menus/seleccion_niveles.tscn"

# datos de cada nivel: lo que sale en el selector, la carga, la misión, la transición
# y los comodines que regala al pasarlo por primera vez
var niveles := [
	{"nombre": "Nivel tutorial", "region": "Río de práctica", "escena": "res://escenas/niveles/nivel_tutorial.tscn", "comodines": ["lupa", "ayuda", "respaldo"],
	 "mision": "RÍO DE PRÁCTICA: lee las tres opciones de cada cuadro y elige la segura. Son 2 retos para aprender a jugar.",
	 "mensaje": "Ya sabes cómo se juega: lee, compara y elige la opción segura."},
	{"nombre": "Nivel 1", "region": "Río de los Engaños", "escena": "res://escenas/niveles/nivel_1.tscn", "comodines": ["lupa"],
	 "mision": "RÍO DE LOS ENGAÑOS: descubre 5 trampas de phishing y recoge 5 datos sin perder tus 3 corazones.",
	 "mensaje": "Antes de dar clic, fíjate quién te escribe y qué te está pidiendo."},
	{"nombre": "Nivel 2", "region": "Castillo de los Secretos", "escena": "res://escenas/niveles/nivel_2.tscn", "comodines": ["respaldo"],
	 "mision": "CASTILLO DE LOS SECRETOS: protege tus claves y tu privacidad en 5 retos y gana 5 llaves.",
	 "mensaje": "Tus datos y tus claves son llaves: no se las prestes a nadie."},
	{"nombre": "Nivel 3", "region": "Ciudad Conectada", "escena": "res://escenas/niveles/nivel_3.tscn", "comodines": ["ayuda"],
	 "mision": "CIUDAD CONECTADA: frena el ciberacoso en 5 retos y enciende 5 señales sin perder tus 3 corazones.",
	 "mensaje": "Frena el acoso: no lo reenvíes, guarda pruebas y pide ayuda."},
	{"nombre": "Nivel 4", "region": "Bosque de las Conexiones", "escena": "res://escenas/niveles/nivel_4.tscn", "comodines": ["lupa"],
	 "mision": "BOSQUE DE LAS CONEXIONES: elige redes y sesiones seguras en 5 retos y recupera 5 antenas.",
	 "mensaje": "Verifica a qué red te conectas y protege tu información."},
	{"nombre": "Nivel 5", "region": "Núcleo de CyberLand", "escena": "res://escenas/niveles/nivel_5.tscn", "comodines": [],
	 "mision": "NÚCLEO DE CYBERLAND: resuelve 5 incidentes, asegura 5 cerraduras y vence al Error Central.",
	 "mensaje": "Observa, piensa antes de actuar y pide ayuda cuando la necesites."},
]

var desbloqueado := 1  # el nivel más alto que se puede jugar
var puntos_nivel := {}  # mejor puntaje de cada nivel, por ejemplo {0: 400, 1: 625}
var nivel_actual := 0
var escena_destino := ""  # la escena que va a cargar la pantalla de carga

# comodines: ayudas que se ganan al pasar niveles y se usan en cualquier reto
const NOMBRES_COMODIN := {"lupa": "Lupa", "ayuda": "Pedir ayuda", "respaldo": "Respaldo"}
const MAX_COMODIN := 3  # tope de cada tipo, para que no se acumulen de más
var comodines := {"lupa": 0, "ayuda": 0, "respaldo": 0}


# --- Inicio ---
func _ready() -> void:
	cargar_progreso()


# --- Consultas ---
func puntos_totales() -> int:
	var t := 0
	for k in puntos_nivel:
		t += puntos_nivel[k]
	return t


# total que quedaría si el nivel i termina con estos puntos
# (solo cuenta si supera el récord que ya estaba guardado)
func total_con(i: int, puntos: int) -> int:
	var guardado: int = puntos_nivel.get(i, 0)
	return puntos_totales() - guardado + max(puntos, guardado)


func esta_desbloqueado(i: int) -> bool:
	return i <= desbloqueado


# --- Navegación ---
# no abre el nivel directo, primero pasa por la pantalla de carga
func jugar_nivel(i: int) -> void:
	nivel_actual = i
	escena_destino = niveles[i]["escena"]
	get_tree().change_scene_to_file(ESCENA_CARGA)


# guarda el récord, suma los comodines ganados, desbloquea el siguiente nivel y va a la transición
func completar_nivel(i: int, puntos: int, ganados: Array = []) -> void:
	for c in ganados:
		comodines[c] = min(comodines[c] + 1, MAX_COMODIN)
	puntos_nivel[i] = max(puntos, puntos_nivel.get(i, 0))
	desbloqueado = max(desbloqueado, i + 1)
	guardar_progreso()
	nivel_actual = i
	get_tree().change_scene_to_file(ESCENA_TRANSICION)


# --- Comodines ---
# los que regala el nivel i. solo la primera vez que se pasa, así no se ganan repitiendo el mismo nivel.
# si no perdiste corazones te llevas uno extra al azar (menos en el tutorial y el nivel 5)
func comodines_del_nivel(i: int, sin_fallos: bool) -> Array:
	if puntos_nivel.has(i):
		return []
	var lista: Array = niveles[i]["comodines"].duplicate()
	if sin_fallos and i > 0 and not lista.is_empty():
		lista.append(comodines.keys().pick_random())
	return lista


func usar_comodin(tipo: String) -> void:
	comodines[tipo] -= 1
	guardar_progreso()


# --- Progreso ---
# el progreso se guarda en un archivo para que no se pierda al cerrar el juego
func guardar_progreso() -> void:
	var cfg := ConfigFile.new()
	cfg.set_value("progreso", "desbloqueado", desbloqueado)
	cfg.set_value("progreso", "puntos", puntos_nivel)
	cfg.set_value("progreso", "comodines", comodines)
	cfg.save(ARCHIVO_PROGRESO)


func cargar_progreso() -> void:
	var cfg := ConfigFile.new()
	if cfg.load(ARCHIVO_PROGRESO) == OK:
		desbloqueado = cfg.get_value("progreso", "desbloqueado", 1)
		puntos_nivel = cfg.get_value("progreso", "puntos", {})
		comodines.merge(cfg.get_value("progreso", "comodines", {}), true)


func reiniciar_progreso() -> void:
	desbloqueado = 1
	puntos_nivel = {}
	comodines = {"lupa": 0, "ayuda": 0, "respaldo": 0}
	guardar_progreso()


# --- Volumen ---
# lo usan la pantalla de volumen y el menú de pausa. va de 0.0 a 1.0
func volumen() -> float:
	if AudioServer.is_bus_mute(0):
		return 0.0
	return db_to_linear(AudioServer.get_bus_volume_db(0))


# el audio trabaja en decibeles, por eso se convierte. casi en cero mejor se silencia
func poner_volumen(v: float) -> void:
	AudioServer.set_bus_mute(0, v <= 0.01)
	if v > 0.01:
		AudioServer.set_bus_volume_db(0, linear_to_db(v))
