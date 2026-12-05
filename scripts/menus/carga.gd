extends Control

# pantalla de carga: carga el nivel en segundo plano mientras muestra un consejo al azar

# --- Variables ---
const TIEMPO_MINIMO := 1.8  # segundos mínimos en pantalla, para que se alcance a leer el consejo

const CONSEJOS := [
	"Consejo: si un mensaje te apura y te pide tu contraseña, es una señal de alerta.",
	"Consejo: una contraseña larga, con frases, es más difícil de adivinar.",
	"Consejo: el candado del navegador no garantiza que una página sea confiable.",
	"Consejo: nunca compartas los códigos que te llegan por SMS.",
	"Consejo: antes de publicar algo, piensa quién lo puede ver.",
	"Consejo: si alguien te acosa en línea, guarda pruebas, bloquea y cuéntaselo a un adulto.",
	"Consejo: en un wifi público, evita entrar a cuentas importantes; mejor usa tus datos móviles.",
	"Consejo: ante un hackeo, recupera primero tu correo; con él se recuperan las demás cuentas.",
]

@onready var barra: ProgressBar = $Barra
@onready var lbl_region: Label = $Region
@onready var lbl_consejo: Label = $Consejo
@onready var lbl_cargando: Label = $Cargando

var ruta := ""
var tiempo := 0.0
var progreso := []  # aquí Godot va dejando cuánto lleva cargado (de 0 a 1)


# --- Inicio ---
func _ready() -> void:
	ruta = Juego.escena_destino
	var datos: Dictionary = Juego.niveles[Juego.nivel_actual]
	lbl_region.text = "%s · %s" % [datos["nombre"], datos["region"]]
	lbl_consejo.text = CONSEJOS.pick_random()
	ResourceLoader.load_threaded_request(ruta)  # empieza a cargar en otro hilo


# --- Carga ---
func _process(delta: float) -> void:
	tiempo += delta
	var estado := ResourceLoader.load_threaded_get_status(ruta, progreso)
	var real: float = progreso[0] if progreso.size() > 0 else 0.0
	if estado == ResourceLoader.THREAD_LOAD_LOADED:
		real = 1.0
	# la barra no pasa del tiempo mínimo, así no se llena de golpe
	barra.value = min(real, tiempo / TIEMPO_MINIMO)
	lbl_cargando.text = "Cargando" + ".".repeat(int(tiempo * 3) % 4)  # de 0 a 3 puntitos
	if estado == ResourceLoader.THREAD_LOAD_LOADED and tiempo >= TIEMPO_MINIMO:
		set_process(false)
		get_tree().change_scene_to_packed(ResourceLoader.load_threaded_get(ruta))
	elif estado == ResourceLoader.THREAD_LOAD_FAILED or estado == ResourceLoader.THREAD_LOAD_INVALID_RESOURCE:
		# si algo falla, mejor volver al selector que quedarse trabado
		set_process(false)
		get_tree().change_scene_to_file(Juego.ESCENA_SELECCION)
