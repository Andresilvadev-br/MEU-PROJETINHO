class_name MediaDeck
extends Node3D
## Central multimídia: trilhas originais do projeto e músicas que o jogador colocar na pasta dele.

signal changed

const FOLDER := "user://musicas"
const BUILTIN := [["Noite na Marginal", "Projetinho Som", "res://audio/musica_noite_na_marginal.ogg"], ["Garagem de Domingo", "Projetinho Som", "res://audio/musica_garagem_de_domingo.ogg"], ["Rolo e Turbina", "Projetinho Som", "res://audio/musica_rolo_e_turbina.ogg"]]
const EQ_LABELS := ["32", "100", "320", "1k", "3,2k", "10k"]
var tracks := []
var index := 0
var players := []
var wanted := false            ## o jogador quer música tocando
var powered := false           ## a central está ligada
var sub := false
var outside := 0.0             ## 0 dentro do carro, 1 fora com tudo fechado


func _ready() -> void:
	DirAccess.make_dir_recursive_absolute(FOLDER)
	for x in [-0.55, 0.55]:
		var p := AudioStreamPlayer3D.new()
		p.bus = &"Multimidia"
		p.position = Vector3(x, 0.6, -0.2)
		p.unit_size = 2.2
		p.volume_db = -5.0
		p.panning_strength = 0.6
		add_child(p)
		players.append(p)
	players[0].finished.connect(func(): next())
	scan()


func scan() -> void:
	tracks.clear()
	for b in BUILTIN:
		tracks.append({"title": b[0], "artist": b[1], "path": b[2]})
	var files := DirAccess.get_files_at(FOLDER)
	for f in files:
		if f.get_extension().to_lower() in ["mp3", "ogg", "wav"]:
			tracks.append({"title": f.get_basename().replace("_", " "), "artist": "Sua pasta", "path": FOLDER + "/" + f})
	index = mini(index, tracks.size() - 1)
	changed.emit()


func _load(path: String) -> AudioStream:
	if path.begins_with("res://"):
		return load(path)
	match path.get_extension().to_lower():
		"mp3": return AudioStreamMP3.load_from_file(path)
		"ogg": return AudioStreamOggVorbis.load_from_file(path)
		"wav": return AudioStreamWAV.load_from_file(path)
	return null


func play(i: int) -> void:
	index = posmod(i, tracks.size())
	var st := _load(tracks[index].path)
	if st == null:
		App.toast.emit("Não consegui abrir “%s”. Use MP3, OGG ou WAV." % tracks[index].title, "erro")
		return
	for p in players:
		p.stream = st
		p.stream_paused = false
	for p in players:
		p.play()
	wanted = true
	changed.emit()


func toggle() -> void:
	wanted = not wanted
	if wanted and players[0].stream == null:
		play(index)
	changed.emit()


func next(d := 1) -> void:
	play(index + d)


func playing() -> bool:
	return wanted and powered


func position_s() -> Vector2:
	var st: AudioStream = players[0].stream
	return Vector2(players[0].get_playback_position(), st.get_length()) if st else Vector2.ZERO


func _process(dt: float) -> void:
	for p in players:
		p.stream_paused = not playing()
	var bus := AudioServer.get_bus_index(&"Multimidia")
	var lp: AudioEffectLowPassFilter = AudioServer.get_bus_effect(bus, 1)
	lp.cutoff_hz = lerpf(lp.cutoff_hz, lerpf(20000.0, 420.0, outside), minf(dt * 6.0, 1.0))
	var eq: AudioEffectEQ6 = AudioServer.get_bus_effect(bus, 0)
	eq.set_band_gain_db(0, App.settings.eq[0] + (7.0 if sub else 0.0))
	eq.set_band_gain_db(1, App.settings.eq[1] + (3.5 if sub else 0.0))
