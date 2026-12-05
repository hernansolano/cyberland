extends Node

# --- Variables ---
const ARCHIVO_PROGRESO := "user://progreso.cfg"
const ESCENA_CARGA := "res://escenas/menus/carga.tscn"
const ESCENA_TRANSICION := "res://escenas/menus/transicion.tscn"
const ESCENA_SELECCION := "res://escenas/menus/seleccion_niveles.tscn"

var niveles := [
	{"nombre": "Nivel de ejemplo", "region": "Río de práctica", "escena": "res://escenas/niveles/nivel_ejemplo.tscn",
	 "mision": "RÍO DE PRÁCTICA: lee las tres opciones de cada cuadro y elige la segura. Son 2 retos para aprender a jugar.",
	 "mensaje": "Ya sabes cómo se juega: lee, compara y elige la opción segura."},
	{"nombre": "Nivel 1", "region": "Río de los Engaños", "escena": "res://escenas/niveles/nivel_1.tscn",
	 "mision": "RÍO DE LOS ENGAÑOS: descubre 5 trampas de phishing y recoge 5 datos sin perder tus 3 corazones.",
	 "mensaje": "Antes de dar clic, fíjate quién te escribe y qué te está pidiendo."},
	{"nombre": "Nivel 2", "region": "Castillo de los Secretos", "escena": "res://escenas/niveles/nivel_2.tscn",
	 "mision": "CASTILLO DE LOS SECRETOS: protege tus claves y tu privacidad en 5 retos y gana 5 llaves.",
	 "mensaje": "Tus datos y tus claves son llaves: no se las prestes a nadie."},
	{"nombre": "Nivel 3", "region": "Ciudad Conectada", "escena": "res://escenas/niveles/nivel_3.tscn",
	 "mision": "CIUDAD CONECTADA: frena el ciberacoso en 5 retos y enciende 5 señales sin perder tus 3 corazones.",
	 "mensaje": "Frena el acoso: no lo reenvíes, guarda pruebas y pide ayuda."},
	{"nombre": "Nivel 4", "region": "Bosque de las Conexiones", "escena": "res://escenas/niveles/nivel_4.tscn",
	 "mision": "BOSQUE DE LAS CONEXIONES: elige redes y sesiones seguras en 5 retos y recupera 5 antenas.",
	 "mensaje": "Verifica a qué red te conectas y protege tu información."},
	{"nombre": "Nivel 5", "region": "Núcleo de CyberLand", "escena": "res://escenas/niveles/nivel_5.tscn",
	 "mision": "NÚCLEO DE CYBERLAND: resuelve 5 incidentes, asegura 5 cerraduras y vence al Error Central.",
	 "mensaje": "Observa, piensa antes de actuar y pide ayuda cuando la necesites."},
]

var desbloqueado := 1
var puntos_nivel := {}
var nivel_actual := 0
var escena_destino := ""


# --- Inicio ---
func _ready() -> void:
	cargar_progreso()


# --- Consultas ---
func puntos_totales() -> int:
	var t := 0
	for k in puntos_nivel:
		t += puntos_nivel[k]
	return t


func total_con(i: int, puntos: int) -> int:
	var guardado: int = puntos_nivel.get(i, 0)
	return puntos_totales() - guardado + max(puntos, guardado)


func esta_desbloqueado(i: int) -> bool:
	return i <= desbloqueado


# --- Navegación ---
func jugar_nivel(i: int) -> void:
	nivel_actual = i
	escena_destino = niveles[i]["escena"]
	get_tree().change_scene_to_file(ESCENA_CARGA)


func completar_nivel(i: int, puntos: int) -> void:
	puntos_nivel[i] = max(puntos, puntos_nivel.get(i, 0))
	desbloqueado = max(desbloqueado, i + 1)
	guardar_progreso()
	nivel_actual = i
	get_tree().change_scene_to_file(ESCENA_TRANSICION)


# --- Progreso ---
func guardar_progreso() -> void:
	var cfg := ConfigFile.new()
	cfg.set_value("progreso", "desbloqueado", desbloqueado)
	cfg.set_value("progreso", "puntos", puntos_nivel)
	cfg.save(ARCHIVO_PROGRESO)


func cargar_progreso() -> void:
	var cfg := ConfigFile.new()
	if cfg.load(ARCHIVO_PROGRESO) == OK:
		desbloqueado = cfg.get_value("progreso", "desbloqueado", 1)
		puntos_nivel = cfg.get_value("progreso", "puntos", {})


func reiniciar_progreso() -> void:
	desbloqueado = 1
	puntos_nivel = {}
	guardar_progreso()
