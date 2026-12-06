extends AudioStreamPlayer

# autoload de la música: como no se borra al cambiar de escena, la canción no se corta.
# también toca los efectos cortos del juego con Musica.efecto("acierto")

# efectos hechos por nosotros con herramientas/sonidos/generar_sonidos.py
const EFECTOS := {
	"acierto": preload("res://assets/sonidos/acierto.wav"),
	"error": preload("res://assets/sonidos/error.wav"),
	"recoger": preload("res://assets/sonidos/recoger.wav"),
	"comodin": preload("res://assets/sonidos/comodin.wav"),
}

var reproductores := {}  # un reproductor por efecto, para que puedan sonar a la vez


# --- Inicio ---
func _ready() -> void:
	if stream is AudioStreamMP3:
		stream.loop = true  # que la canción se repita sin parar
	if not playing:
		play()
	for nombre in EFECTOS:
		var r := AudioStreamPlayer.new()
		r.stream = EFECTOS[nombre]
		r.volume_db = -6.0
		add_child(r)
		reproductores[nombre] = r


# --- Efectos ---
func efecto(nombre: String) -> void:
	reproductores[nombre].play()
