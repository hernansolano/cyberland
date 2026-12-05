extends AudioStreamPlayer

# autoload de la música: como no se borra al cambiar de escena, la canción no se corta

# --- Inicio ---
func _ready() -> void:
	if stream is AudioStreamMP3:
		stream.loop = true  # que la canción se repita sin parar
	if not playing:
		play()
