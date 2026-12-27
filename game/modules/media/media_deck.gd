class_name MediaDeck
extends Node3D
## Central multimídia: trilhas originais do projeto, músicas da pasta do jogador ou o que já toca no notebook (Spotify, YouTube…).
## Do notebook, a central só mostra e comanda, pelos controles de mídia do Windows: o som sai do próprio programa.

signal changed

const FOLDER := "user://musicas"
const BUILTIN := [["Noite na Marginal", "Projetinho Som", "res://audio/musica_noite_na_marginal.ogg"], ["Garagem de Domingo", "Projetinho Som", "res://audio/musica_garagem_de_domingo.ogg"], ["Rolo e Turbina", "Projetinho Som", "res://audio/musica_rolo_e_turbina.ogg"]]
const EQ_LABELS := ["32", "100", "320", "1k", "3,2k", "10k"]
const APPS := [["spotify", "Spotify"], ["msedge", "Edge"], ["chrome", "Chrome"], ["firefox", "Firefox"], ["308046b0af4a39cb", "Firefox"], ["brave", "Brave"], ["opera", "Opera"], ["zunemusic", "Reprodutor Multimídia"], ["vlc", "VLC"], ["deezer", "Deezer"], ["tidal", "Tidal"], ["applemusic", "Apple Music"], ["itunes", "iTunes"]]
enum {ALTERNA, TOCA, PAUSA, PROXIMA, ANTERIOR}
var tracks := []
var index := 0
var players := []
var wanted := false            ## o jogador quer música tocando
var powered := false:          ## a central está ligada
	set(v):
		if v != powered:
			powered = v; _energia()
var sub := false
var outside := 0.0             ## 0 dentro do carro, 1 fora com tudo fechado
var ext := {}                  ## o que toca no notebook, como o Windows informou
var capa: Texture2D
var _fora: Object              ## ProjetinhoMidia, só com a fonte no notebook
var _n_capa := 0
var _chave := ""
var _lido := 0.0
var _espera := 0.0             ## há quanto tempo o Windows não responde
var _pausei := false           ## quem pausou foi o carro desligando
var _anuncia := 0.0            ## o jogador acabou de passar a faixa: diz o nome da próxima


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
	scan(); _abre_fonte()


# ---------- de onde vem a música
func notebook() -> bool:
	return App.settings.fonte_som == "notebook"


func muda_fonte(f: String) -> void:
	App.set_setting("fonte_som", f); _abre_fonte(); changed.emit()


func _abre_fonte() -> void:
	ext = {}; capa = null; _n_capa = 0; _chave = ""; _pausei = false; _lido = 0.0
	if notebook() and ClassDB.class_exists(&"ProjetinhoMidia"):
		if _fora == null: _fora = ClassDB.instantiate(&"ProjetinhoMidia")
		_fora.liga()
	elif _fora:
		_fora.desliga(); _fora = null


func _ouve() -> void:
	ext = _fora.estado(); _espera = 0.0 if ext.disponivel else _espera + 0.2
	if ext.capa != _n_capa:
		_n_capa = ext.capa; capa = _imagem(_fora.capa()) if _n_capa > 0 else null
	var k := "%s|%s|%s|%s" % [ext.tem, ext.titulo, ext.artista, ext.app]
	if k != _chave:
		_chave = k
		if _anuncia > 0.0 and ext.titulo != "": _diz()


func _imagem(b: PackedByteArray) -> Texture2D:
	var im := Image.new(); var e := ERR_INVALID_DATA
	if b.size() > 12:
		if b[0] == 0xff and b[1] == 0xd8: e = im.load_jpg_from_buffer(b)
		elif b[0] == 0x89 and b[1] == 0x50: e = im.load_png_from_buffer(b)
		elif b.slice(8, 12).get_string_from_ascii() == "WEBP": e = im.load_webp_from_buffer(b)
	if e != OK or im.is_empty(): return null
	if maxi(im.get_width(), im.get_height()) > 640:
		var q := 640.0 / maxi(im.get_width(), im.get_height()); im.resize(maxi(int(im.get_width() * q), 1), maxi(int(im.get_height() * q), 1), Image.INTERPOLATE_BILINEAR)
	im.generate_mipmaps(); return ImageTexture.create_from_image(im)


static func nome_app(id: String) -> String:
	var b := id.to_lower()
	for q in APPS:
		if b.contains(q[0]): return q[1]
	return id.get_file().trim_suffix(".exe").left(24)


## O que a central mostra agora, venha de onde vier.
func agora() -> Dictionary:
	if notebook():
		if ext.get("tem", false):
			return {"titulo": ext.titulo if ext.titulo != "" else nome_app(ext.app), "artista": ext.artista, "origem": nome_app(ext.app), "tocando": ext.tocando, "pos": ext.pos, "dur": ext.dur, "capa": capa, "tem": true}
		if not ext.get("disponivel", true) and _espera > 5.0:
			return {"titulo": "O Windows não informou a música", "artista": "Precisa do Windows 10 de 2018 ou mais novo", "origem": "", "tocando": false, "pos": 0.0, "dur": 0.0, "capa": null, "tem": false}
		return {"titulo": "Nada tocando no notebook", "artista": "Abra o Spotify ou o YouTube e dê play", "origem": "", "tocando": false, "pos": 0.0, "dur": 0.0, "capa": null, "tem": false}
	var t: Dictionary = tracks[index]; var p := position_s()
	return {"titulo": t.title, "artista": t.artist, "origem": "", "tocando": playing(), "pos": p.x, "dur": p.y, "capa": null, "tem": true}


## Ligar e desligar o carro vale para a música do notebook também, se o jogador deixar.
func _energia() -> void:
	if not notebook() or _fora == null or not App.settings.som_carro: return
	if not powered and ext.get("tocando", false):
		_fora.manda(PAUSA); _pausei = true
	elif powered and _pausei:
		_fora.manda(TOCA); _pausei = false


func _manda(o: int) -> void:
	if ext.get("tem", false): _fora.manda(o); _pausei = false
	else: App.toast.emit("Nada tocando no notebook. Abra o Spotify ou o YouTube.", "aviso")


func _diz() -> void:
	var a := agora(); _anuncia = 0.0; App.toast.emit(a.titulo + (", " + a.artista if a.artista != "" else ""), "info")


# ---------- músicas do jogo e da pasta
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


# ---------- comandos
func toggle() -> void:
	if notebook():
		_manda(PAUSA if ext.get("tocando", false) else TOCA); return         # nunca "alternar": logo depois de trocar de faixa, o Windows se confunde
	wanted = not wanted
	if wanted and players[0].stream == null:
		play(index)
	changed.emit()


func next(d := 1) -> void:
	if notebook():
		_manda(PROXIMA if d > 0 else ANTERIOR)
	else:
		play(index + d)


## Pelo teclado ou pelo controle, dirigindo: passa e diz o nome da música.
func passa(d: int) -> void:
	_anuncia = 4.0; next(d)
	if not notebook(): _diz()


func playing() -> bool:
	return wanted and powered and not notebook()


func position_s() -> Vector2:
	var st: AudioStream = players[0].stream
	return Vector2(players[0].get_playback_position(), st.get_length()) if st else Vector2.ZERO


func _process(dt: float) -> void:
	_anuncia = maxf(_anuncia - dt, 0.0); _lido -= dt
	if _fora and _lido <= 0.0:
		_lido = 0.2; _ouve()
	for p in players:
		p.stream_paused = not playing()
	var bus := AudioServer.get_bus_index(&"Multimidia")
	var lp: AudioEffectLowPassFilter = AudioServer.get_bus_effect(bus, 1)
	lp.cutoff_hz = lerpf(lp.cutoff_hz, lerpf(20000.0, 420.0, outside), minf(dt * 6.0, 1.0))
	var eq: AudioEffectEQ6 = AudioServer.get_bus_effect(bus, 0)
	eq.set_band_gain_db(0, App.settings.eq[0] + (7.0 if sub else 0.0))
	eq.set_band_gain_db(1, App.settings.eq[1] + (3.5 if sub else 0.0))
