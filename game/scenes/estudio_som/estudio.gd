class_name EstudioSom
extends Control
## Automotive Audio Studio — ferramenta interna, fora do jogo publicado. Abre com tools/estudio_som.sh.
## Ouve qualquer carro em qualquer giro e carga, liga camada por camada, compara original e modificado, mexe na geometria do escape e nas ressonâncias, mede curvas, compara com gravação e guarda presets.

const CARGAS := [["Leve", .25], ["Média", .6], ["Plena", 1.0]]
const PISOS := [[1, "Asfalto"], [2, "Áspero"], [3, "Paralelepípedo"], [6, "Terra"], [4, "Cascalho"], [0, "Grama"], [8, "Poça"]]
const OUVIDOS := {"atras": ["Atrás", Vector3(0.6, 1.4, 6.5)], "escape": ["No escape", Vector3(0.6, 0.5, 3.0)], "frente": ["Na frente", Vector3(0, 1.4, -6.5)], "cofre": ["No cofre", Vector3(0, 1.5, -2.4)], "longe": ["Longe", Vector3(12, 2.0, 38)], "dentro": ["Na cabine", Vector3(-0.35, 1.15, 0.2)]}
const CARATER := {"jato": ["Chiado do escape", 3.0], "valv": ["Válvulas", 2.0], "corrente": ["Corrente ou correia", 2.0], "inj": ["Injetores", 2.0], "bomba": ["Bomba de alta", 2.0], "assobio": ["Assobio da turbina", 2.0], "sopro": ["Sopro da turbina", 2.0], "acess": ["Acessórios", 2.0]}
const NOMES := {"escape": "Escape", "admissao": "Admissão", "combustao": "Combustão", "mecanica": "Mecânica", "turbo": "Turbina", "alivio": "Válvula de alívio", "partida": "Partida", "ventoinha": "Ventoinha", "cambio": "Câmbio", "rolagem": "Rolagem", "deslize": "Pneu cantando", "piso_solto": "Piso solto", "freio": "Freio", "suspensao": "Suspensão", "vento": "Vento", "vibracao": "Vibração interna", "chuva": "Chuva"}
const NIVEIS := {"escape": "Escape", "cofre": "Cofre do motor", "cambio": "Câmbio", "rodas": "Rodas", "vento": "Vento"}
const MEDIDAS := {"compr": ["Comprimento", 20.0, 2500.0, 5.0, "mm"], "diam": ["Diâmetro", 30.0, 320.0, 1.0, "mm"], "entra": ["Tubo que entra", 0.0, 300.0, 2.0, "mm"], "sai": ["Tubo que sai", 0.0, 300.0, 2.0, "mm"], "tubo": ["Tubo interno", 25.0, 120.0, 1.0, "mm"], "eficiencia": ["Quanto a lã absorve", 0.0, 1.0, .01, ""], "celulas": ["Aperto do catalisador", 0.0, 1.5, .01, ""], "hz": ["Ressonância", 30.0, 400.0, 1.0, "Hz"], "litros": ["Volume", .5, 25.0, .5, "L"], "amortece": ["Amortecimento", .05, 1.0, .01, ""]}
const PRESETS := "res://audio/presets/"
const SR := 48000

var ids := []
var id := ""
var pkg: VehiclePackage
var rig := {}                       ## "a" original, "b" modificado
var lado := "a"
var stage_b := "stage2"
var troca := {}                     ## peça avulsa por cima do estágio: posição -> id
var vol := {}
var solo := ""
var modo := "manual"
var est := {"rpm": 900.0, "carga": 0.1, "vel": 0.0, "desliza": 0.0, "lado": 0.0, "chuva": 0.0, "janela": 0.0, "capo": 0.0, "piso": 1, "ventoinha": 0.0, "biela": 0.0, "falha": 0.0, "frio": 0.0}
var ouvido := "atras"
var sala := "aberto"
var ambiente: AmbienteSom
var peca := 0
var trecho := "escape"
var ref_a := PackedFloat32Array()   ## gravação de referência
var ref_nome := ""
var ref_player := AudioStreamPlayer.new()
var curvas := {}
var espectro := {}                  ## nome -> dB por faixa
var _cam := Camera3D.new()
var _col := []
var _graf: Grafico
var _mostra: Label
var _aviso: Label
var _t := 0.0
var _g := 0
var _tw := 0.0
var _pedal := 0.0
var _tarefa := -1
var _an: AudioEffectSpectrumAnalyzerInstance
var _idle := 850.0
var _corte := 6500.0
var _turbo := true


func _ready() -> void:
	theme = Style.theme(); set_anchors_preset(PRESET_FULL_RECT)
	var fundo := ColorRect.new(); fundo.color = Color("12171b"); fundo.set_anchors_preset(PRESET_FULL_RECT); add_child(fundo)
	add_child(_cam); _cam.make_current(); add_child(ref_player); ref_player.bus = &"Motor"
	for c in SoundRig.CAMADAS: vol[c] = 1.0
	for d in DirAccess.get_directories_at("res://vehicles"):
		if FileAccess.file_exists("res://vehicles/%s/acustica.json" % d): ids.append(d)
	var tudo := VBoxContainer.new(); tudo.set_anchors_preset(PRESET_FULL_RECT); tudo.offset_left = 22; tudo.offset_right = -22; tudo.offset_top = 16; tudo.offset_bottom = -16; tudo.add_theme_constant_override("separation", 12); add_child(tudo)
	var h := HBoxContainer.new(); h.add_theme_constant_override("separation", 24); h.add_child(Style.label("Automotive Audio Studio", 26, Style.TXT, 600)); _mostra = Style.label("", 20, Style.GREEN, 600); _mostra.size_flags_horizontal = SIZE_EXPAND_FILL; h.add_child(_mostra); _aviso = Style.label("", 17, Style.YELLOW); h.add_child(_aviso); tudo.add_child(h)
	_graf = Grafico.new(self); _graf.custom_minimum_size.y = 250; tudo.add_child(_graf)
	var cs := HBoxContainer.new(); cs.size_flags_vertical = SIZE_EXPAND_FILL; cs.add_theme_constant_override("separation", 14); tudo.add_child(cs)
	for i in 3:
		var s := ScrollContainer.new(); s.size_flags_horizontal = SIZE_EXPAND_FILL; s.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED; var c := Kit.Corpo.new(); c.anima = false; s.add_child(c); cs.add_child(s); _col.append(c)
	var b := AudioServer.get_bus_index(&"Motor"); var ef := AudioEffectSpectrumAnalyzer.new(); ef.fft_size = AudioEffectSpectrumAnalyzer.FFT_SIZE_4096; AudioServer.add_bus_effect(b, ef); _an = AudioServer.get_bus_effect_instance(b, AudioServer.get_bus_effect_count(b) - 1)
	abre(ids[0])
	if "--confere" in OS.get_cmdline_user_args(): _confere()


func abre(novo: String) -> void:
	_espera_curvas()
	for k in rig: rig[k].stop(); rig[k].queue_free()
	rig = {}; id = novo; pkg = VehiclePackage.open(id); PartsCatalog.select(pkg); troca = {}; peca = 0; espectro = {}; curvas = {}
	_idle = pkg.value("engine.idle_rpm"); _turbo = not pkg.physics.engine.get("aspirated", false)
	for k in ["a", "b"]:
		var r := SoundRig.new(); add_child(r); r.setup(pkg.sound, {}); rig[k] = r
	_monta_pecas(); _toca_lado(); mede_curvas(); monta()


func _build(k: String) -> Dictionary:
	var b := PartsCatalog.stage_build(pkg, "stock" if k == "a" else stage_b)
	if k == "b": b.merge(troca, true)
	return b


func _monta_pecas() -> void:
	for k in rig:
		var r := BuildResolver.resolve(pkg, _build(k)); rig[k]._pedido = ""; rig[k].set_parts(r.sound)
		if k == lado: _corte = r.engine.cut_rpm; _turbo = not r.engine.aspirated
	_camadas()


func _toca_lado() -> void:
	for k in rig:
		if k == lado and not rig[k].players.escape.playing: rig[k].start()
		elif k != lado: rig[k].stop()
	ambiente = AmbienteSom.new(rig[lado])
	var r := BuildResolver.resolve(pkg, _build(lado)); _corte = r.engine.cut_rpm; _turbo = not r.engine.aspirated


func _camadas() -> void:
	for k in rig:
		for c in SoundRig.CAMADAS: rig[k].camada(c, (vol[c] if solo == "" or solo == c else 0.0))


## Estado do motor num giro e numa carga, do mesmo jeito que a física entrega ao jogo.
func estado(rpm: float, carga: float, turbo: bool) -> Dictionary:
	var cheio := clampf((rpm - 1000.0) / 1400.0, 0.0, 1.0)
	return {"rpm": rpm, "fogo": 1.0, "map": lerpf(.32, (1.0 + 1.15 * cheio) if turbo else .97, carga), "pedal": carga, "carga": carga, "turbo_w": (3000.0 + 15000.0 * cheio * carga) if turbo else 0.0, "wastegate": .6 * carga * clampf((rpm - 3000.0) / 2000.0, 0.0, 1.0) if turbo else 0.0, "partida": 0.0, "alivio": 0.0, "corte": 0.0, "nivel": 1.0, "cabine": 0.0}


func _process(dt: float) -> void:
	if rig.is_empty(): return
	dt = minf(dt, .05); var r: SoundRig = rig[lado]
	var p := _volta(dt) if modo == "volta" else estado(est.rpm, est.carga, _turbo)
	if modo == "manual" and est.carga < .02 and est.rpm > _idle * 1.4: p.fogo = 0.0
	if modo == "partida":
		_t += dt; p = estado(230.0 if _t < .8 else _idle + 500.0 * exp(-(_t - .8) * 2.0), .06, _turbo)
		if _t < .8: p.fogo = 0.0; p.partida = 1.0
	var dentro := 1.0 if ouvido == "dentro" else 0.0; var nv: Dictionary = pkg.sound.acustica.niveis
	p.cabine = dentro; p.janela = est.janela; p.capo = est.capo; p.ventoinha = est.ventoinha; p.biela = est.biela; p.falha = est.falha; p.frio = est.frio
	var vel: float = est.vel / 3.6 if modo != "volta" else p.rpm / _corte * [14.0, 25.0, 38.0][_g]
	p.vel = vel; r.cabin = dentro; r.janela = est.janela
	for q in [["escape", "escape"], ["cofre", "cofre"]]:
		p.nivel = float(nv.get(q[1], 1.0)); r.streams[q[0]].call("parametros", p)
	var tr: Dictionary = pkg.sound.acustica.transmissao; var ent: float = p.rpm / 60.0 if vel > .5 else 0.0
	r.streams.cambio.call("parametros", {"vel": vel, "eng_hz": ent * float(tr.entrada), "dif_hz": vel / 2.0 * float(tr.final), "cvt_hz": ent * TAU * .045 / (float(tr.correia_mm) * .001) if float(tr.correia_mm) > 0.0 else 0.0, "eng_carga": p.carga, "cabine": dentro, "janela": est.janela, "nivel": float(nv.get("cambio", 1.0))})
	var s: Array = SoundRig.PISO[est.piso]
	for i in 4:
		if r.streams.has(SoundRig.RODAS[i]): r.streams[SoundRig.RODAS[i]].call("parametros", {"vel": vel, "carga": 1.0, "liso": s[0], "bloco": s[1], "terra": s[2], "lama": s[6], "areia": s[7], "mato": s[8], "cascalho": s[3], "agua": maxf(s[4], minf(est.chuva * 1.5, 1.0)), "aspero": s[5], "desliza": est.desliza, "lado": est.lado, "dentro": dentro, "janela": est.janela, "nivel": float(nv.get("rodas", 1.0))})
	r.streams.vento.call("parametros", {"vel": vel, "dentro": dentro, "janela": est.janela, "chuva": est.chuva, "liso": s[0], "bloco": s[1], "terra": s[2], "lama": s[6], "areia": s[7], "mato": s[8], "cascalho": s[3], "nivel": float(nv.get("vento", 1.0))})
	_cam.position = OUVIDOS[ouvido][1]; _cam.look_at(Vector3(0, .7, 0) if ouvido != "dentro" else Vector3(-.35, 1.1, -3))
	if sala == "aberto": r.paredes([]); ambiente._aplica(AmbienteSom.SALAS.aberto, dt)
	else:
		var m: Vector3 = {"rua": Vector3(9, 8, 40), "tunel": Vector3(5.5, 5.5, 40), "oficina": Vector3(7, 4.6, 7.5), "garagem": Vector3(11, 2.7, 16)}[sala]
		ambiente.sala(sala, AABB(Vector3(-m.x, 0, -m.z), Vector3(m.x * 2, m.y, m.z * 2)), Vector3.ZERO, dt)
	_mostra.text = "%s  ·  %s  ·  %d rpm  ·  carga %d%%  ·  %d km/h" % [pkg.manifest.display_name, "original" if lado == "a" else "modificado", roundi(p.rpm), roundi(p.carga * 100), roundi(vel * 3.6)]
	_graf.rpm = p.rpm; _graf.vivo = _ao_vivo(); _graf.queue_redraw()


## Três marchas com o pé no fundo, tirada de pé e volta à lenta, em laço.
func _volta(dt: float) -> Dictionary:
	_t += dt; var t := fmod(_t, 15.0); var rpm: float = _graf.rpm; var ini := [0.6, 3.2, 6.4]; var dur := [2.6, 3.2, 4.0]
	if t < .6 or t > 13.6:
		_g = 0; _pedal = .04; _tw = lerpf(_tw, 2500.0, dt * 3.0); var l := estado(lerpf(rpm, _idle, 1.0 - exp(-dt * 6.0)), .06, _turbo); l.turbo_w = _tw if _turbo else 0.0; return l
	if t < 10.4:
		_g = 2 if t > 6.4 else 1 if t > 3.2 else 0
		var u: float = (t - ini[_g]) / dur[_g]; rpm = lerpf(rpm, lerpf([_idle + 500.0, _corte * .60, _corte * .66][_g], _corte * .97, clampf(u, 0.0, 1.0)), 1.0 - exp(-dt * 22.0))
		_tw = lerpf(_tw, 18500.0 * clampf(rpm / 2600.0, 0.0, 1.0), 1.0 - exp(-dt * 3.0)); var c := estado(rpm, 1.0, _turbo)
		if _turbo: c.turbo_w = _tw; c.map = 1.0 + 1.15 * clampf(_tw / 14000.0, 0.0, 1.0)
		if _g > 0 and t - ini[_g] < .14: c.fogo = 0.0; c.pedal = .4
		return c
	_tw = lerpf(_tw, 2500.0, dt * 2.0); var s := estado(maxf(rpm - 1300.0 * dt, _idle), 0.0, _turbo); s.fogo = 0.0; s.alivio = 1.0 if _turbo and t < 10.75 else 0.0; s.turbo_w = _tw if _turbo else 0.0
	return s


# ---------- telas
func _regua(c: Kit.Corpo, n: String, lo: float, hi: float, st: float, v: float, un: String, cb: Callable, vivo := true) -> void:
	c.regua(n, lo, hi, st, v, func(x: float) -> String: return ("%d%%" % roundi(x * 100)) if un == "%" else ("%.2f" % x if st < .1 else "%d" % roundi(x)) + (" " + un if un != "" else ""), cb, vivo)


func _refaz() -> void:
	monta.call_deferred()


func monta() -> void:
	for c: Kit.Corpo in _col:
		for f in c.get_children(): c.remove_child(f); f.queue_free()
		c.alvo = null
	_tela_ouvir(_col[0]); _tela_camadas(_col[1]); _tela_acustica(_col[2])


func _tela_ouvir(c: Kit.Corpo) -> void:
	c.titulo("Carro"); c.escolha(ids.map(func(x): return [x, x.get_slice("_", 1).capitalize()]), id, func(v): abre.call_deferred(v), 11.0)
	c.titulo("Comparar"); c.escolha([["a", "Original"], ["b", "Modificado"]], lado, func(v): lado = v; _toca_lado(); _refaz())
	c.rotulo("O modificado é"); c.escolha([["stage1", "Stage 1"], ["stage2", "Stage 2"], ["stage3", "Stage 3"], ["stock", "Só as peças abaixo"]], stage_b, func(v): stage_b = v; _monta_pecas(); mede_curvas(), 11.0)
	for s in ["downpipe", "exhaust", "muffler", "intake", "air_filter", "turbo", "relief"]:
		var l := PartsCatalog.in_slot(s)
		if l.is_empty() or not pkg.manifest.stock_build.has(s): continue
		c.rotulo(PartsCatalog.slots()[s]); c.escolha([["", "Do estágio"]] + l.map(func(p): return [p.id, p.name]), troca.get(s, ""), func(v):
			if v == "": troca.erase(s)
			else: troca[s] = v
			_monta_pecas(); mede_curvas(), 9.0)
	c.titulo("Motor"); c.escolha([["manual", "Na mão"], ["volta", "Acelera e solta"], ["partida", "Partida"]], modo, func(v): modo = v; _t = 0.0)
	_regua(c, "Rotação", 700, 7000, 10, est.rpm, "rpm", func(v): est.rpm = v); _regua(c, "Carga", 0, 1, .01, est.carga, "%", func(v): est.carga = v)
	_regua(c, "Motor frio", 0, 1, .01, est.frio, "%", func(v): est.frio = v); _regua(c, "Falha de ignição", 0, 1, .01, est.falha, "%", func(v): est.falha = v); _regua(c, "Biela gasta", 0, 1, .01, est.biela, "%", func(v): est.biela = v)
	c.chave("Ventoinha", est.ventoinha > 0, func(v): est.ventoinha = 1.0 if v else 0.0)


func _tela_camadas(c: Kit.Corpo) -> void:
	c.titulo("Onde está o ouvido"); c.escolha(OUVIDOS.keys().map(func(k): return [k, OUVIDOS[k][0]]), ouvido, func(v): ouvido = v, 11.0)
	c.rotulo("Lugar"); c.escolha([["aberto", "Aberto"], ["rua", "Rua com prédios"], ["tunel", "Túnel"], ["oficina", "Oficina"], ["garagem", "Garagem"]], sala, func(v): sala = v, 11.0)
	_regua(c, "Vidros abertos", 0, 1, .01, est.janela, "%", func(v): est.janela = v); _regua(c, "Capô aberto", 0, 1, .01, est.capo, "%", func(v): est.capo = v)
	c.titulo("Camadas"); c.rotulo("Ouvir uma só"); c.escolha([["", "Todas"]] + SoundRig.CAMADAS.keys().map(func(k): return [k, NOMES[k]]), solo, func(v): solo = v; _camadas(), 9.0)
	for k in SoundRig.CAMADAS: _regua(c, NOMES[k], 0, 2, .01, vol[k], "%", func(v): vol[k] = v; _camadas())
	c.titulo("Rodagem"); _regua(c, "Velocidade", 0, 200, 1, est.vel, "km/h", func(v): est.vel = v); c.escolha(PISOS, est.piso, func(v): est.piso = v, 9.0)
	_regua(c, "Roda arrastando", 0, 1, .01, est.desliza, "%", func(v): est.desliza = v); _regua(c, "Pneu de lado", 0, 1, .01, est.lado, "%", func(v): est.lado = v); _regua(c, "Chuva", 0, 1, .01, est.chuva, "%", func(v): est.chuva = v)


func _tela_acustica(c: Kit.Corpo) -> void:
	var a: Dictionary = pkg.sound.acustica; var ps: Array = a[trecho].pecas
	c.titulo("Peças do escape e da admissão"); c.escolha([["escape", "Escape"], ["admissao", "Admissão"]], trecho, func(v): trecho = v; peca = 0; _refaz())
	peca = clampi(peca, 0, ps.size() - 1); c.escolha(range(ps.size()).map(func(i): return [i, "%d %s" % [i + 1, {"tubo": "Tubo", "camara": "Câmara", "la": "Lã", "catalisador": "Catalisador", "ressonador": "Ressonador"}[ps[i].peca]]]), peca, func(v): peca = v; _refaz(), 9.0)
	for k in ps[peca]:
		if MEDIDAS.has(k):
			var m: Array = MEDIDAS[k]; _regua(c, m[0], m[1], m[2], m[3], ps[peca][k], m[4], func(v): ps[peca][k] = v; _monta_pecas(); mede_curvas(), false)
	c.titulo("Caráter do motor " + str(a.motor))
	for k in CARATER: _regua(c, CARATER[k][0], 0, CARATER[k][1], .01, float(rig.a.mot.carater.get(k, 0.0 if k != "jato" else 1.0)), "", func(v):
		for q in rig: rig[q].mot.carater[k] = v
		_monta_pecas(), false)
	c.titulo("Volume de cada fonte")
	for k in NIVEIS: _regua(c, NIVEIS[k], 0, 3, .01, float(a.niveis.get(k, 1.0)), "", func(v): a.niveis[k] = v)
	c.titulo("Isolamento da cabine")
	for q: Array in a.cabine: _regua(c, "%d Hz" % q[0], -45, 6, .5, q[1], "dB", func(v): q[1] = v; _monta_pecas(), false)
	c.titulo("Gravação de referência"); c.para("Escolha um WAV gravado por você ou com licença que permita o uso. Aqui ele só serve para comparar; para virar som do jogo, use tools/som/importa.py.")
	c.linha([Style.button("Escolher WAV", _escolhe_wav), Style.button("Tocar ou parar", func(): ref_player.playing = not ref_player.playing)])
	if ref_nome != "": c.kv("Referência", ref_nome)
	c.titulo("Presets"); c.para("Guardam camadas, caráter, volumes e geometria. Um preset vale para qualquer carro com o mesmo motor.")
	var prs := presets()
	if not prs.is_empty(): c.escolha(prs.map(func(n): return [n, n]), "", func(v): aplica_preset(v), 11.0)
	var nome := LineEdit.new(); nome.placeholder_text = "Nome do preset"; c.poe(nome); c.linha([Style.button("Guardar preset", func(): guarda_preset(nome.text)), Style.button("Gravar na ficha do carro", salva)])


# ---------- medir
func _ao_vivo() -> PackedFloat32Array:
	var o := PackedFloat32Array()
	for i in 96:
		var f0 := 30.0 * pow(2.0, i / 10.0); var m := _an.get_magnitude_for_frequency_range(f0, f0 * 1.072, AudioEffectSpectrumAnalyzerInstance.MAGNITUDE_MAX); o.append(linear_to_db(maxf(m.x, m.y) + 1e-7))
	return o


## Volume do escape por rotação, nas três cargas, original e modificado. Conta fora da thread da tela.
func mede_curvas() -> void:
	_espera_curvas()
	var par := {"a": BuildResolver.resolve(pkg, _build("a")), "b": BuildResolver.resolve(pkg, _build("b"))}; var snd: Dictionary = pkg.sound.duplicate(true); var idle := _idle
	var rs := {}
	for k in par: rs[k] = SoundRig.new(); rs[k].qualidade = 0; rs[k].setup(snd, {}); rs[k].set_parts(par[k].sound)
	_tarefa = WorkerThreadPool.add_task(func():
		var o := {}
		for k in rs:
			var st: AudioStream = rs[k].streams.escape; var tb: bool = not par[k].engine.aspirated
			for i in 200:                                   # espera o banco e a geometria
				if st.call("tem_banco"): break
				OS.delay_msec(10)
			for c in CARGAS:
				var l := PackedVector2Array()
				for i in 13:
					var rpm := lerpf(idle, par[k].engine.cut_rpm, i / 12.0); st.call("parametros", estado(rpm, c[1], tb)); st.call("grava", 7200); var x: PackedFloat32Array = st.call("grava", 9600); var e := 0.0
					for q in x: e += q * q
					l.append(Vector2(rpm, 10.0 * log(e / x.size() + 1e-9) / log(10.0)))
				o[k + c[0]] = l
		_chegou.call_deferred(o, rs), false, "curvas do Studio")


func _chegou(o: Dictionary, rs: Dictionary) -> void:
	curvas = o; _graf.queue_redraw()
	for k in rs: rs[k].free()


func _espera_curvas() -> void:
	if _tarefa >= 0: WorkerThreadPool.wait_for_task_completion(_tarefa); _tarefa = -1


func _exit_tree() -> void:
	_espera_curvas()


func _escolhe_wav() -> void:
	var d := FileDialog.new(); d.file_mode = FileDialog.FILE_MODE_OPEN_FILE; d.access = FileDialog.ACCESS_FILESYSTEM; d.use_native_dialog = true; d.filters = ["*.wav ; Som WAV"]; add_child(d); d.file_selected.connect(func(p): referencia(p); d.queue_free()); d.popup_centered(Vector2i(900, 600))


func referencia(caminho: String) -> bool:
	var w := AudioStreamWAV.load_from_file(caminho)
	if w == null: _aviso.text = "Não consegui ler esse WAV."; return false
	ref_nome = caminho.get_file(); ref_player.stream = w; ref_a = _amostras(w); espectro.ref = _faixas(ref_a, w.mix_rate); _refaz(); return true


static func _amostras(w: AudioStreamWAV) -> PackedFloat32Array:
	var o := PackedFloat32Array(); var c := 2 if w.stereo else 1; var d := w.data
	if w.format != AudioStreamWAV.FORMAT_16_BITS: return o
	var n := mini(d.size() / (2 * c), 16384); o.resize(n)
	for i in n: o[i] = d.decode_s16(i * 2 * c) / 32768.0
	return o


static func _faixas(a: PackedFloat32Array, sr: int) -> PackedFloat32Array:
	var o := PackedFloat32Array()
	if a.is_empty(): return o
	for k in 48:
		var w := TAU * 30.0 * pow(2.0, k / 5.0) / sr; var s1 := 0.0; var s2 := 0.0; var c := 2.0 * cos(w)
		if w > PI: o.append(-90.0); continue
		for i in a.size(): var s0 := a[i] * (.5 - .5 * cos(TAU * i / a.size())) + c * s1 - s2; s2 = s1; s1 = s0
		o.append(10.0 * log((s1 * s1 + s2 * s2 - c * s1 * s2) / pow(a.size() * .25, 2.0) + 1e-9) / log(10.0))
	return o


# ---------- guardar
func presets() -> Array:
	var o := []; var m := str(pkg.sound.acustica.motor) + "__"
	if DirAccess.dir_exists_absolute(PRESETS):
		for f in DirAccess.get_files_at(PRESETS):
			if f.begins_with(m) and f.ends_with(".json"): o.append(f.trim_prefix(m).trim_suffix(".json"))
	return o


func guarda_preset(nome: String) -> bool:
	nome = nome.strip_edges().validate_filename()
	if nome == "": _aviso.text = "Dê um nome ao preset."; return false
	var a: Dictionary = pkg.sound.acustica
	var ok := _grava_json("%s%s__%s.json" % [PRESETS, a.motor, nome], {"schema": "projetinho.preset_som/1", "motor": a.motor, "camadas": vol, "carater": rig.a.mot.carater, "niveis": a.niveis, "escape": a.escape, "admissao": a.admissao}); _refaz(); return ok


func aplica_preset(nome: String) -> void:
	var d: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("%s%s__%s.json" % [PRESETS, pkg.sound.acustica.motor, nome])); var a: Dictionary = pkg.sound.acustica
	vol.merge(d.camadas, true)
	for k in ["niveis", "escape", "admissao"]: a[k] = d[k]
	for q in rig: rig[q].mot.carater = d.carater.duplicate()
	_monta_pecas(); mede_curvas(); _refaz(); _aviso.text = "Preset aplicado. Ainda não foi gravado na ficha."


func salva() -> void:
	var m := "res://audio/motores/%s.json" % pkg.sound.acustica.motor; var d: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(m)); d.carater = rig.a.mot.carater
	_grava_json("res://vehicles/%s/acustica.json" % id, pkg.sound.acustica); _grava_json(m, d)


func _grava_json(caminho: String, d: Dictionary) -> bool:
	if not OS.has_feature("editor"): _aviso.text = "Só grava dentro do projeto."; return false
	DirAccess.make_dir_recursive_absolute(caminho.get_base_dir()); var f := FileAccess.open(caminho, FileAccess.WRITE)
	if f == null: _aviso.text = "Não consegui gravar."; return false
	f.store_string(JSON.stringify(_limpa(d), " ", false) + "\n"); f.close(); _aviso.text = "Gravado: " + caminho.get_file(); return true


## 62.0 volta a ser 62, para a ficha não mudar inteira a cada gravação.
static func _limpa(v: Variant) -> Variant:
	if v is Dictionary:
		var o := {}
		for k in v: o[k] = _limpa(v[k])
		return o
	if v is Array: return v.map(func(x): return _limpa(x))
	if v is float and v == floorf(v) and absf(v) < 1e9: return int(v)
	return v


# ---------- conferência sem janela
func _confere() -> void:
	var bad := 0; var diz := func(n: String, ok: bool, x := ""): print("%s %s  %s" % ["[ok]   " if ok else "[FALHA]", n, x]); return 0 if ok else 1
	for c in ids:
		abre(c); await get_tree().create_timer(.4).timeout; _espera_curvas(); await get_tree().process_frame; await get_tree().process_frame
		bad += diz.call(c + ": curvas medidas", curvas.size() == 6 and curvas.aPlena[6].y > curvas.aLeve[6].y, "plena %.1f dB, leve %.1f dB no meio do giro" % [curvas.aPlena[6].y, curvas.aLeve[6].y] if curvas.size() == 6 else "")
		bad += diz.call(c + ": modificado soa mais aberto", curvas.size() == 6 and curvas.bPlena[6].y > curvas.aPlena[6].y)
	for m in ["volta", "partida", "manual"]:
		modo = m; _t = 0.0
		for o in OUVIDOS: ouvido = o; await get_tree().process_frame
		for s in AmbienteSom.SALAS: sala = s; await get_tree().process_frame
	lado = "b"; _toca_lado(); await get_tree().process_frame; bad += diz.call("troca de lado", rig.b.players.escape.playing and not rig.a.players.escape.playing)
	var antes: String = FileAccess.get_file_as_string("res://vehicles/%s/acustica.json" % id); bad += diz.call("gravar a ficha não perde nada", JSON.stringify(_limpa(pkg.sound.acustica)) == JSON.stringify(_limpa(JSON.parse_string(antes))))
	var n := "teste_%d" % Time.get_ticks_usec(); bad += diz.call("preset vai e volta", guarda_preset(n) and n in presets()); aplica_preset(n); await get_tree().process_frame; DirAccess.remove_absolute(ProjectSettings.globalize_path("%s%s__%s.json" % [PRESETS, pkg.sound.acustica.motor, n]))
	for f in DirAccess.get_files_at("res://tests/out/som") if DirAccess.dir_exists_absolute("res://tests/out/som") else []:
		if f.ends_with(".wav"): bad += diz.call("gravação de referência", referencia(ProjectSettings.globalize_path("res://tests/out/som/" + f)) and espectro.ref.size() == 48); break
	print("RESULTADO: %d falha(s)" % bad)
	if DisplayServer.get_name() != "headless":
		modo = "volta"; ouvido = "atras"; _t = 0.0; await get_tree().create_timer(4.0).timeout; _espera_curvas(); await get_tree().process_frame; DirAccess.make_dir_recursive_absolute("res://tests/out"); get_viewport().get_texture().get_image().save_png("res://tests/out/estudio_som.png")
	_espera_curvas(); get_tree().quit(1 if bad else 0)


## Esquerda: espectro ao vivo com a referência por cima. Direita: volume por rotação nas três cargas.
class Grafico extends Control:
	var e: EstudioSom
	var vivo := PackedFloat32Array()
	var rpm := 900.0

	func _init(x: EstudioSom) -> void:
		e = x; clip_contents = true

	func _eixo(r: Rect2, t: String) -> void:
		draw_style_box(Style.box(Color("1b2227"), 10), r); draw_string(get_theme_default_font(), r.position + Vector2(14, 24), t, HORIZONTAL_ALIGNMENT_LEFT, -1, 16, Style.DIM)

	func _draw() -> void:
		var m := size.x * .5; var a := Rect2(0, 0, m - 7, size.y); var b := Rect2(m + 7, 0, m - 7, size.y); var ft := get_theme_default_font()
		_eixo(a, "O que está tocando" + ("   (amarelo: %s)" % e.ref_nome if e.ref_nome != "" else "")); _eixo(b, "Volume do escape por rotação   (cinza: original, verde: modificado)")
		for f in [50, 100, 200, 500, 1000, 2000, 5000, 10000]:
			var x := a.position.x + a.size.x * log(f / 30.0) / log(2.0) / 9.6; draw_line(Vector2(x, 34), Vector2(x, a.end.y - 22), Color("ffffff12")); draw_string(ft, Vector2(x - 14, a.end.y - 6), str(f) if f < 1000 else "%dk" % (f / 1000), HORIZONTAL_ALIGNMENT_LEFT, -1, 13, Style.DIM)
		var y := func(db: float, lo: float, hi: float) -> float: return lerpf(size.y - 24, 34, clampf((db - lo) / (hi - lo), 0.0, 1.0))
		var l := PackedVector2Array()
		for i in vivo.size(): l.append(Vector2(a.position.x + a.size.x * i / 96.0, y.call(vivo[i], -85.0, -8.0)))
		if l.size() > 1: draw_polyline(l, Style.GREEN, 2.0, true)
		if e.espectro.has("ref"):
			var r := PackedVector2Array()
			for i in e.espectro.ref.size(): r.append(Vector2(a.position.x + a.size.x * i / 48.0, y.call(e.espectro.ref[i], -85.0, -8.0)))
			if r.size() > 1: draw_polyline(r, Style.YELLOW, 1.5, true)
		var px := func(v: float) -> float: return b.position.x + 20 + (b.size.x - 40) * clampf((v - 600.0) / 6600.0, 0.0, 1.0)
		for v in range(1000, 7001, 1000): draw_line(Vector2(px.call(v), 34), Vector2(px.call(v), b.end.y - 22), Color("ffffff12")); draw_string(ft, Vector2(px.call(v) - 14, b.end.y - 6), str(v), HORIZONTAL_ALIGNMENT_LEFT, -1, 13, Style.DIM)
		for k in ["a", "b"]:
			for i in 3:
				var q := PackedVector2Array()
				for p: Vector2 in e.curvas.get(k + e.CARGAS[i][0], []): q.append(Vector2(px.call(p.x), y.call(p.y, -45.0, 0.0)))
				if q.size() > 1: draw_polyline(q, Color(Color("aab4ba") if k == "a" else Style.GREEN, [.35, .6, 1.0][i]), 2.0, true)
		draw_line(Vector2(px.call(rpm), 34), Vector2(px.call(rpm), b.end.y - 22), Color("ffffff60"), 1.5)
