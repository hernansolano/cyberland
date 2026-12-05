extends AudioStreamPlayer

# --- Inicio ---
func _ready() -> void:
	if stream is AudioStreamMP3:
		stream.loop = true
	finished.connect(play)
	if not playing:
		play()
