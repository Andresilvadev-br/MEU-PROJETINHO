class_name Ajustes
extends VBoxContainer
## Tela de configurações. A mesma no menu, na oficina e na rua.

signal unidade
const EIXOS := {"giro": ["Volante", "Gire o volante todo para a esquerda e segure"], "acel": ["Acelerador", "Pise fundo no acelerador"], "freio": ["Freio", "Pise fundo no freio"], "embreagem": ["Embreagem", "Pise fundo na embreagem"]}
const PRESETS := {
	"acessível": {"volta": 2, "abs": true, "tcs": true, "esc": 2}, "equilibrada": {"volta": 1, "abs": true, "tcs": true, "esc": 2}, "exigente": {"volta": 0, "abs": true, "tcs": false, "esc": 0},
}
var _espera := ""              ## ação aguardando nova tecla
var _espera_pad := ""          ## ação aguardando botão do controle
var _calibra := ""             ## eixo do volante sendo descoberto
var _base := []
var _pico := []
var _t := 0.0


func _ready() -> void:
	add_theme_constant_override("separation", 12)
	size_flags_horizontal = Control.SIZE_EXPAND_FILL
	App.controle.mudou.connect(monta)
	monta()


func _h(t: String) -> void:
	if get_child_count() > 0:
		var g := Control.new(); g.custom_minimum_size.y = 8; add_child(g)
	add_child(Style.label(t, 24, Style.TXT, 600))


func _escolha(ops: Array, valor: Variant, cb: Callable) -> void:
	var f := HFlowContainer.new(); f.add_theme_constant_override("h_separation", 6); f.add_theme_constant_override("v_separation", 6)
	for o in ops:
		var b := Style.button(o[1], func(): cb.call(o[0]); monta(), true); b.set_pressed_no_signal(o[0] == valor); f.add_child(b)
	add_child(f)


func _regua(nome: String, lo: float, hi: float, passo: float, v: float, fmt: Callable, cb: Callable, vivo := true) -> void:
	var h := HBoxContainer.new(); var a := Style.label(nome, 18); a.custom_minimum_size.x = 220
	var sl := HSlider.new(); sl.min_value = lo; sl.max_value = hi; sl.step = passo; sl.value = v; sl.size_flags_horizontal = Control.SIZE_EXPAND_FILL; sl.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	var b := Style.label(fmt.call(v), 18, Style.TXT, 600); b.custom_minimum_size.x = 104; b.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	sl.value_changed.connect(func(x: float):
		b.text = fmt.call(x)
		if vivo:
			cb.call(x))
	if not vivo:
		sl.drag_ended.connect(func(_c): cb.call(sl.value))
	h.add_child(a); h.add_child(sl); h.add_child(b); add_child(h)


func _chave(nome: String, v: bool, cb: Callable) -> void:
	var b := CheckButton.new(); b.text = nome; b.button_pressed = v; b.toggled.connect(func(x: bool): App.sfx("ui_move"); cb.call(x))
	for k in ["normal", "hover", "pressed", "hover_pressed"]:
		b.add_theme_stylebox_override(k, StyleBoxEmpty.new())
	b.add_theme_color_override("font_pressed_color", Style.TXT); b.add_theme_color_override("font_hover_pressed_color", Color.WHITE); add_child(b)


func monta() -> void:
	for c in get_children():
		remove_child(c); c.queue_free()
	var S := App.settings
	var pct := func(x: float) -> String: return "%d%%" % roundi(x * 100)
	_h("Imagem")
	_escolha([["baixo", "Baixo"], ["medio", "Médio"], ["alto", "Alto"], ["ultra", "Ultra"]], S.quality, func(v): App.set_setting("quality", v))
	_regua("Resolução 3D", 0.5, 1.0, 0.05, S.scale, pct, func(x: float): App.set_setting("scale", x), false)
	_regua("Campo de visão", 45, 85, 1, S.fov, func(x: float) -> String: return "%d°" % x, func(x: float): App.set_setting("fov", x))
	_chave("Tela cheia", S.fullscreen, func(x): App.set_setting("fullscreen", x)); _chave("Sincronização vertical", S.vsync, func(x): App.set_setting("vsync", x)); _chave("Mostrar FPS e memória", S.show_fps, func(x): App.set_setting("show_fps", x))
	add_child(Style.label("Limite de quadros", 18, Style.DIM)); _escolha([[0, "Livre"], [30, "30"], [60, "60"], [120, "120"], [165, "165"]], int(S.fps_limit), func(v): App.set_setting("fps_limit", v))
	_h("Som")
	for q in [["Master", "Geral"], ["Motor", "Motor e escape"], ["Efeitos", "Efeitos do carro"], ["Multimidia", "Multimídia"], ["Interface", "Interface"]]:
		_regua(q[1], 0, 1, 0.01, S.volume[q[0]], pct, func(x: float): S.volume[q[0]] = x; App.apply_settings(); App.mark_dirty())
	_h("Atualizações")
	add_child(Style.label("Versão %s" % Atualizador.versao(), 18, Style.DIM))
	_chave("Procurar ao abrir o jogo", S.updates, func(x): App.set_setting("updates", x))
	add_child(Style.button("Procurar agora", _procura))
	_h("Unidade de torque")
	_escolha([["kgfm", "kgfm"], ["nm", "N·m"]], S.torque_unit, func(v): App.set_setting("torque_unit", v); unidade.emit())
	_h("Ajudas ao dirigir")
	var D: Dictionary = S.direcao
	var muda := func(k: String, v: Variant): D[k] = v; D.nome = "própria"; App.settings_changed.emit(); App.mark_dirty(); monta.call_deferred()
	_escolha(PRESETS.keys().map(func(k): return [k, k.capitalize()]), D.nome, func(v): D.merge(PRESETS[v], true); D.nome = v; App.settings_changed.emit(); App.mark_dirty())
	add_child(Style.para({"acessível": "O carro corrige quase tudo sozinho.", "equilibrada": "Ajudas do carro ligadas e uma mão leve no volante.", "exigente": "Só o ABS. O resto é com você."}.get(D.nome, "Combinação escolhida por você.")))
	_chave("ABS: não deixa a roda travar", D.abs, func(x): muda.call("abs", x)); _chave("Controle de tração", D.tcs, func(x): muda.call("tcs", x))
	add_child(Style.label("Controle de estabilidade", 18, Style.DIM)); _escolha([[0, "Desligado"], [1, "Esportivo"], [2, "Completo"]], int(D.esc), func(v): muda.call("esc", v))
	add_child(Style.label("Ajuda no contraesterço", 18, Style.DIM)); _escolha([[0, "Nenhuma"], [1, "Leve"], [2, "Completa"]], int(D.volta), func(v): muda.call("volta", v))
	var rapido := func(x: float) -> String: return App.num(x, 2) + "x"
	_regua("Rapidez no teclado", 0.5, 1.6, 0.05, D.teclado, rapido, func(x: float): D.teclado = x; App.settings_changed.emit(); App.mark_dirty())
	_regua("Rapidez no controle", 0.5, 1.6, 0.05, D.controle, rapido, func(x: float): D.controle = x; App.settings_changed.emit(); App.mark_dirty())
	_regua("Precisão no centro do controle", 1.0, 2.6, 0.1, D.curva, func(x: float) -> String: return App.num(x, 1), func(x: float): D.curva = x; App.mark_dirty())
	_h("Câmera na rua")
	var C: Dictionary = S.camera
	for q in [["macia", "Suavidade"], ["campo", "Abertura com a velocidade"], ["olha_curva", "Olhar para dentro da curva"], ["tremor", "Vibração"]]:
		_regua(q[1], 0, 1, 0.05, C[q[0]], pct, func(x: float): C[q[0]] = x; App.mark_dirty())
	_h("Direção na rua")
	_chave("Farol automático: acende à noite e na chuva", S.farol_auto, func(x): App.set_setting("farol_auto", x))
	_chave("Engatar a ré sozinho: parado, segure o freio", S.re_auto, func(x): App.set_setting("re_auto", x))
	add_child(Style.label("Carros de câmbio manual", 18, Style.DIM)); _escolha([[0, "O jogo troca"], [1, "Eu troco"], [2, "Eu troco e piso"]], int(S.manual), func(v): App.set_setting("manual", v))
	add_child(Style.para(["O jogo troca as marchas sozinho, com o som e o tranco de um manual.", "Você troca: %s sobe, %s reduz. A embreagem é automática.", "Você troca (%s sobe, %s reduz) e segura a embreagem em %s. Soltar de uma vez faz o motor morrer."][int(S.manual)] % ([] if int(S.manual) == 0 else _bt(["marcha_sobe", "marcha_desce"] if int(S.manual) == 1 else ["marcha_sobe", "marcha_desce", "embreagem"]))))
	_h("Volante e pedais")
	var nomes := Input.get_connected_joypads()
	if nomes.is_empty():
		add_child(Style.para("Nenhum volante ou controle conectado."))
	else:
		_escolha(nomes.map(func(i): return [i, Input.get_joy_name(i)]), int(S.volante.id), func(v): S.volante.id = v; App.mark_dirty())
		_chave("Usar como volante", S.volante.ligado, func(x): S.volante.ligado = x; App.mark_dirty())
		for k in EIXOS:
			var l := Style.label(EIXOS[k][1] + "…" if _calibra == k else EIXOS[k][0], 18, Style.YELLOW if _calibra == k else Style.TXT); l.size_flags_horizontal = Control.SIZE_EXPAND_FILL
			var b := Style.button("Ajustar", func(): _comeca(k)); b.disabled = _calibra != ""
			var h := HBoxContainer.new(); h.add_child(l); h.add_child(b); add_child(h)
		_regua("Sensibilidade do volante", 0.5, 4.0, 0.1, S.volante.forca, func(x: float) -> String: return App.num(x, 1), func(x: float): S.volante.forca = x; App.mark_dirty())
	_h("Controle de videogame")
	var ct := App.controle; var K: Dictionary = S.controle
	add_child(Style.para("%s conectado. Está pronto para usar." % (ct.nome() if ct.nome() != "" else "Controle") if ct.id >= 0 else "Nenhum controle conectado. Ligue um a qualquer momento: o jogo reconhece sozinho."))
	_regua("Rapidez da câmera", 0.4, 2.0, 0.1, K.olhar, rapido, func(x: float): K.olhar = x; App.mark_dirty())
	_regua("Folga do analógico", 0.0, 0.3, 0.01, K.folga, pct, func(x: float): K.folga = x; ct.aplica(); App.mark_dirty())
	_regua("Vibração do controle", 0.0, 1.0, 0.05, K.vibra, pct, func(x: float): K.vibra = x; App.mark_dirty())
	_h("Teclas e botões")
	_regua("Sensibilidade do mouse", 0.3, 2.5, 0.1, S.mouse, func(x: float) -> String: return App.num(x, 1), func(x: float): App.set_setting("mouse", x)); _chave("Inverter eixo vertical", S.invert_y, func(x): App.set_setting("invert_y", x))
	add_child(Style.para("Clique numa tecla ou num botão e aperte o novo. Se ele já fizer outra coisa no controle, os dois trocam de lugar. O botão Menu é sempre a pausa. L3 e R3 são apertar os analógicos."))
	add_child(Style.button("Voltar o controle ao padrão", ct.padrao))
	for k in App.bindings:
		var b := Style.button("Aperte uma tecla…" if _espera == k else App.key_text(k), func(): _espera = k; _espera_pad = ""; monta()); b.custom_minimum_size.x = 150; b.clip_text = true
		var j := Style.button("Aperte o botão…" if _espera_pad == k else ct.texto(k), func(): _espera_pad = k; _espera = ""; monta()); j.custom_minimum_size.x = 210; j.clip_text = true
		var l := Style.label(App.bindings[k].label, 18); l.size_flags_horizontal = Control.SIZE_EXPAND_FILL; l.clip_text = true
		var h := HBoxContainer.new(); h.add_child(l); h.add_child(b); h.add_child(j); add_child(h)


func _bt(a: Array) -> Array:
	return a.map(func(k): return App.controle.texto(k) if App.controle.em_uso else App.key_text(k))


func _procura() -> void:
	var at := App.atualizador
	if not OS.has_feature("template"):
		App.toast.emit("As atualizações funcionam no jogo instalado, não no editor.", "aviso"); return
	await at.procurar()
	App.toast.emit(at.erro if at.estado == Atualizador.ERRO else ("Versão %s disponível. O aviso está no menu principal." % at.info.versao if at.estado == Atualizador.DISPONIVEL else "Você já está na versão mais nova."), "erro" if at.estado == Atualizador.ERRO else "ok")


func _input(e: InputEvent) -> void:
	if _espera_pad != "":
		_ouve_pad(e); return
	if _espera != "" and e is InputEventKey and e.pressed:
		get_viewport().set_input_as_handled()
		if e.physical_keycode != KEY_ESCAPE:
			var err := App.rebind(_espera, e.physical_keycode)
			if err != "":
				App.toast.emit(err, "aviso")
		_espera = ""
		monta()


func _ouve_pad(e: InputEvent) -> void:
	var m := []
	if e is InputEventKey and e.pressed and e.physical_keycode == KEY_ESCAPE:
		pass
	elif e is InputEventJoypadButton and e.pressed:
		if e.button_index == JOY_BUTTON_START:
			App.toast.emit("O botão Menu é sempre a pausa.", "aviso")
		else:
			m = ["b", e.button_index]
	elif e is InputEventJoypadMotion and absf(e.axis_value) > 0.6:
		if not _espera_pad in Controle.ANALOGICAS:
			return                            # gatilho e analógico só servem para acelerar, frear e virar
		m = ["e", e.axis, int(signf(e.axis_value))]
	else:
		return
	get_viewport().set_input_as_handled()
	var a := _espera_pad; _espera_pad = ""
	if not m.is_empty():
		var o := App.controle.troca(a, m)
		if o != "": App.toast.emit("Trocou de lugar com: %s" % o, "info")
	else:
		monta()


## Descobre o eixo sozinho: é o que mais se afasta do repouso em quatro segundos, para o lado que for.
func _comeca(k: String) -> void:
	_calibra = k; _t = 4.0; _base = []; _pico = []
	for i in JOY_AXIS_MAX:
		var v := Input.get_joy_axis(int(App.settings.volante.id), i as JoyAxis)
		_base.append(v); _pico.append(v)
	monta()


func _process(dt: float) -> void:
	if _calibra == "":
		return
	_t -= dt
	var melhor := 0
	for i in _base.size():
		var v := Input.get_joy_axis(int(App.settings.volante.id), i as JoyAxis)
		if absf(v - _base[i]) > absf(_pico[i] - _base[i]):
			_pico[i] = v
		if absf(_pico[i] - _base[i]) > absf(_pico[melhor] - _base[melhor]):
			melhor = i
	if _t > 0.0:
		return
	if absf(_pico[melhor] - _base[melhor]) > 0.2:
		App.settings.volante[_calibra] = [melhor, _base[melhor], _pico[melhor]]
		App.mark_dirty(); App.toast.emit("%s ajustado." % EIXOS[_calibra][0], "ok")
	else:
		App.toast.emit("Não percebi movimento. Tente de novo.", "aviso")
	_calibra = ""
	monta()
