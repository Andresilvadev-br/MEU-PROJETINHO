class_name PainelSom
extends Kit.Corpo
## Painel da multimídia. O mesmo na oficina e na pausa da rua.

const LINKS := [["Spotify", "https://open.spotify.com"], ["YouTube", "https://www.youtube.com"], ["YouTube Music", "https://music.youtube.com"]]
const PRONTOS := {"Plano": [0, 0, 0, 0, 0, 0], "Grave": [8, 6, 2, 0, 0, 1], "Voz": [-4, -1, 3, 5, 3, 0], "Festa": [7, 4, -1, 0, 4, 6]}
var deck: MediaDeck
var _capa: Kit.Foto
var _tit: Label
var _art: Label
var _est: Label
var _tocar: Button
var _barra: ProgressBar
var _tempo: Label


func _init(d: MediaDeck) -> void:
	super(); deck = d; process_mode = Node.PROCESS_MODE_ALWAYS


func _ready() -> void:
	deck.changed.connect(monta); monta()


func monta() -> void:
	for c in get_children():
		remove_child(c); c.queue_free()
	alvo = null; _n = 0; var fora := deck.notebook()
	titulo("Tocar"); escolha([["jogo", "Músicas do jogo"], ["notebook", "Do meu notebook"]], App.settings.fonte_som, func(v): deck.muda_fonte.call_deferred(v))
	cartao()
	_capa = Kit.Foto.new(null, 230); poe(_capa)
	_tit = _corta(Style.label("", 24, Color.WHITE, 600)); _art = _corta(Style.label("", 18, Style.DIM)); poe(_tit); poe(_art)
	_barra = ProgressBar.new(); _barra.show_percentage = false; _barra.custom_minimum_size.y = 6; _barra.max_value = 1.0; _barra.step = 0.0; poe(_barra)
	var h := HBoxContainer.new(); _est = Style.label("", 16, Style.DIM); _est.size_flags_horizontal = SIZE_EXPAND_FILL; _tempo = Style.label("", 16, Style.DIM); h.add_child(_est); h.add_child(_tempo); poe(h)
	_tocar = Style.button("Tocar", deck.toggle); _tocar.custom_minimum_size.x = 120
	linha([Style.button("Anterior", deck.next.bind(-1)), _tocar, Style.button("Próxima", deck.next.bind(1))])
	if fora: _do_notebook()
	else: _do_jogo()
	anima = false; _mostra()


func _corta(l: Label) -> Label:
	l.clip_text = true; l.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS; return l


func _do_notebook() -> void:
	titulo("Abrir no notebook")
	linha(LINKS.map(func(q): return Style.button(q[0], func(): OS.shell_open(q[1]))))
	para("Dê play no Spotify, no YouTube ou em outro programa e volte ao jogo. A central mostra a música e comanda daqui. O volume é o do próprio programa.")
	chave("Pausar quando eu desligar o carro", App.settings.som_carro, func(x): App.set_setting("som_carro", x))


func _do_jogo() -> void:
	titulo("Volume e equalizador")
	regua("Volume", 0, 1, 0.01, App.settings.volume.Multimidia, func(x: float) -> String: return "%d%%" % roundi(x * 100), func(x: float): App.settings.volume.Multimidia = x; App.apply_settings(); App.mark_dirty())
	var h := HBoxContainer.new(); h.custom_minimum_size.y = 210; h.add_theme_constant_override("separation", 10)
	for i in 6:
		var v := VBoxContainer.new(); v.size_flags_horizontal = SIZE_EXPAND_FILL; var a := Style.label("%+d" % roundi(App.settings.eq[i]), 15, Style.TXT); a.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		var sl := VSlider.new(); sl.min_value = -12; sl.max_value = 12; sl.step = 1; sl.value = App.settings.eq[i]; sl.size_flags_vertical = SIZE_EXPAND_FILL; sl.size_flags_horizontal = SIZE_SHRINK_CENTER
		sl.value_changed.connect(func(x: float): App.settings.eq[i] = x; a.text = "%+d" % roundi(x); App.apply_settings(); App.mark_dirty())
		var b := Style.label(MediaDeck.EQ_LABELS[i], 15, Style.DIM); b.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; v.add_child(a); v.add_child(sl); v.add_child(b); h.add_child(v)
	poe(h)
	linha(PRONTOS.keys().map(func(k): return Style.button(k, func(): App.settings.eq = PRONTOS[k].duplicate(); App.apply_settings(); App.mark_dirty(); monta.call_deferred())))
	titulo("Faixas")
	for i in deck.tracks.size():
		var b := Style.button("%s   %s" % [deck.tracks[i].title, deck.tracks[i].artist], func(): deck.play.call_deferred(i), true); b.alignment = HORIZONTAL_ALIGNMENT_LEFT; b.clip_text = true; b.set_pressed_no_signal(i == deck.index); poe(b)
	para("Para ouvir suas músicas, coloque arquivos MP3, OGG ou WAV na pasta e atualize a lista.")
	linha([Style.button("Abrir a pasta", func(): OS.shell_open(ProjectSettings.globalize_path(MediaDeck.FOLDER))), Style.button("Atualizar lista", func(): deck.scan.call_deferred())])


func _process(_dt: float) -> void:
	_mostra()


func _mostra() -> void:
	var a := deck.agora(); var quer: bool = a.tocando if deck.notebook() else deck.wanted
	_capa.texture = a.capa; _capa.visible = a.capa != null
	_tit.text = a.titulo; _art.text = a.artista; _art.visible = a.artista != ""; _tocar.text = "Pausar" if quer else "Tocar"
	_barra.visible = a.dur > 0.0; _barra.value = a.pos / maxf(a.dur, 0.1); _tempo.text = "%s de %s" % [tempo(a.pos), tempo(a.dur)] if a.dur > 0.0 else ""
	var sem: bool = not deck.powered and not deck.notebook()
	_est.text = "A central está sem energia. Ligue o carro para ouvir." if sem else ("" if not a.tem else ("Tocando" if a.tocando else "Em pausa") + (" no %s" % a.origem if a.origem != "" else ""))
	_est.add_theme_color_override("font_color", Style.YELLOW if sem else Style.GREEN if a.tocando else Style.DIM)


static func tempo(s: float) -> String:
	var i := int(s); return "%d:%02d:%02d" % [i / 3600, i / 60 % 60, i % 60] if i >= 3600 else "%d:%02d" % [i / 60, i % 60]
