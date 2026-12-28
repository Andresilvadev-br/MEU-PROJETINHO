class_name Ajustes
extends Kit.Corpo
## Tela de configurações. A mesma no menu, na oficina e na rua.

signal unidade
const EIXOS := {"giro": ["Volante", "Gire o volante todo para a esquerda e segure"], "acel": ["Acelerador", "Pise fundo no acelerador"], "freio": ["Freio", "Pise fundo no freio"], "embreagem": ["Embreagem", "Pise fundo na embreagem"]}
const PRESETS := {
	"acessível": {"volta": 2, "abs": true, "tcs": true, "esc": 2, "pega": 1.35}, "equilibrada": {"volta": 1, "abs": true, "tcs": true, "esc": 2, "pega": 1.2}, "exigente": {"volta": 0, "abs": true, "tcs": false, "esc": 0, "pega": 1.0},
}
var _espera := ""              ## ação aguardando nova tecla
var _espera_pad := ""          ## ação aguardando botão do controle
var _calibra := ""             ## eixo do volante sendo descoberto
var _base := []
var _pico := []
var _t := 0.0


static var secao := "imagem"
const SECOES := [["imagem", "Imagem"], ["som", "Som"], ["dirigir", "Dirigir"], ["camera", "Câmera"], ["controle", "Controle"], ["teclas", "Teclas"], ["jogo", "Jogo"]]


func _ready() -> void:
	App.controle.mudou.connect(monta)
	monta()


func _escolha(ops: Array, valor: Variant, cb: Callable) -> void:
	escolha(ops, valor, func(v): cb.call(v); monta.call_deferred())


func monta() -> void:
	for c in get_children():
		remove_child(c); c.queue_free()
	var an := anima; anima = false; alvo = null; _n = 0
	escolha(SECOES, secao, func(v): secao = v; anima = true; monta.call_deferred(), 9.5)
	anima = an; call("_s_" + secao)
	anima = false


func _s_imagem() -> void:
	var S := App.settings
	var pct := func(x: float) -> String: return "%d%%" % roundi(x * 100)
	titulo("Imagem")
	_escolha([["baixo", "Baixo"], ["medio", "Médio"], ["alto", "Alto"], ["ultra", "Ultra"]], S.quality, func(v): App.set_setting("quality", v))
	regua("Resolução 3D", 0.5, 1.0, 0.05, S.scale, pct, func(x: float): App.set_setting("scale", x), false)
	regua("Campo de visão", 45, 85, 1, S.fov, func(x: float) -> String: return "%d°" % x, func(x: float): App.set_setting("fov", x))
	chave("Tela cheia", S.fullscreen, func(x): App.set_setting("fullscreen", x)); chave("Sincronização vertical", S.vsync, func(x): App.set_setting("vsync", x)); chave("Mostrar FPS e memória", S.show_fps, func(x): App.set_setting("show_fps", x))
	rotulo("Marcas de pneu no chão"); _escolha([[0, "Somem cedo"], [1, "Normal"], [2, "Ficam muito tempo"]], int(S.rastros), func(v): App.set_setting("rastros", v))
	rotulo("Limite de quadros"); _escolha([[0, "Livre"], [30, "30"], [60, "60"], [120, "120"], [165, "165"]], int(S.fps_limit), func(v): App.set_setting("fps_limit", v))


func _s_som() -> void:
	var S := App.settings
	var pct := func(x: float) -> String: return "%d%%" % roundi(x * 100)
	titulo("Som")
	rotulo("Qualidade do som"); _escolha([[0, "Leve"], [1, "Média"], [2, "Alta"]], int(S.som_qualidade), func(v): App.set_setting("som_qualidade", v))
	para("Alta liga uma fonte por roda e o eco das paredes. A troca vale quando você entrar de novo na oficina ou na rua.")
	for q in [["Master", "Geral"], ["Motor", "Motor e escape"], ["Efeitos", "Efeitos do carro"], ["Multimidia", "Multimídia"], ["Interface", "Interface"]]:
		regua(q[1], 0, 1, 0.01, S.volume[q[0]], pct, func(x: float): S.volume[q[0]] = x; App.apply_settings(); App.mark_dirty())


func _s_dirigir() -> void:
	var S := App.settings
	var rapido := func(x: float) -> String: return App.num(x, 2) + "x"
	titulo("Ajudas ao dirigir")
	var D: Dictionary = S.direcao
	var muda := func(k: String, v: Variant): D[k] = v; D.nome = "própria"; App.settings_changed.emit(); App.mark_dirty(); monta.call_deferred()
	_escolha(PRESETS.keys().map(func(k): return [k, k.capitalize()]), D.nome, func(v): D.merge(PRESETS[v], true); D.nome = v; App.settings_changed.emit(); App.mark_dirty())
	poe(Style.para({"acessível": "O carro corrige quase tudo sozinho.", "equilibrada": "Ajudas do carro ligadas e uma mão leve no volante.", "exigente": "Só o ABS. O resto é com você."}.get(D.nome, "Combinação escolhida por você.")))
	chave("ABS: não deixa a roda travar", D.abs, func(x): muda.call("abs", x)); chave("Controle de tração", D.tcs, func(x): muda.call("tcs", x))
	rotulo("Controle de estabilidade"); _escolha([[0, "Desligado"], [1, "Esportivo"], [2, "Completo"]], int(D.esc), func(v): muda.call("esc", v))
	rotulo("Aderência nas curvas"); _escolha([[1.0, "Real"], [1.2, "Esportiva"], [1.35, "Máxima"]], float(D.pega), func(v): muda.call("pega", v))
	rotulo("Ajuda no contraesterço"); _escolha([[0, "Nenhuma"], [1, "Leve"], [2, "Completa"]], int(D.volta), func(v): muda.call("volta", v))
	regua("Rapidez no teclado", 0.5, 1.6, 0.05, D.teclado, rapido, func(x: float): D.teclado = x; App.settings_changed.emit(); App.mark_dirty())
	regua("Rapidez no controle", 0.5, 1.6, 0.05, D.controle, rapido, func(x: float): D.controle = x; App.settings_changed.emit(); App.mark_dirty())
	regua("Precisão no centro do controle", 1.0, 2.6, 0.1, D.curva, func(x: float) -> String: return App.num(x, 1), func(x: float): D.curva = x; App.mark_dirty())
	titulo("Direção na rua")
	chave("Farol automático: acende à noite e na chuva", S.farol_auto, func(x): App.set_setting("farol_auto", x))
	chave("Engatar a ré sozinho: parado, segure o freio", S.re_auto, func(x): App.set_setting("re_auto", x))
	rotulo("Carros de câmbio manual"); _escolha([[0, "O jogo troca"], [1, "Eu troco"], [2, "Eu troco e piso"]], int(S.manual), func(v): App.set_setting("manual", v))
	poe(Style.para(["O jogo troca as marchas sozinho, com o som e o tranco de um manual.", "Você troca: %s sobe, %s reduz. A embreagem é automática.", "Você troca (%s sobe, %s reduz) e segura a embreagem em %s. Soltar de uma vez faz o motor morrer."][int(S.manual)] % ([] if int(S.manual) == 0 else _bt(["marcha_sobe", "marcha_desce"] if int(S.manual) == 1 else ["marcha_sobe", "marcha_desce", "embreagem"]))))


func _s_camera() -> void:
	var S := App.settings
	var pct := func(x: float) -> String: return "%d%%" % roundi(x * 100)
	titulo("Câmera na rua")
	var C: Dictionary = S.camera
	for q in [["macia", "Suavidade"], ["campo", "Abertura com a velocidade"], ["olha_curva", "Olhar para dentro da curva"], ["tremor", "Vibração"]]:
		regua(q[1], 0, 1, 0.05, C[q[0]], pct, func(x: float): C[q[0]] = x; App.mark_dirty())
	chave("Mostrador redondo também na visão de dentro", C.mostrador, func(x): C.mostrador = x; App.mark_dirty())


func _s_controle() -> void:
	var S := App.settings
	var pct := func(x: float) -> String: return "%d%%" % roundi(x * 100)
	var rapido := func(x: float) -> String: return App.num(x, 2) + "x"
	titulo("Volante e pedais")
	var nomes := Input.get_connected_joypads()
	if nomes.is_empty():
		poe(Style.para("Nenhum volante ou controle conectado."))
	else:
		_escolha(nomes.map(func(i): return [i, Input.get_joy_name(i).trim_prefix("(").trim_suffix(")")]), int(S.volante.id), func(v): S.volante.id = v; App.mark_dirty())
		chave("Usar como volante", S.volante.ligado, func(x): S.volante.ligado = x; App.mark_dirty())
		for k in EIXOS:
			var l := Style.label(EIXOS[k][1] + "…" if _calibra == k else EIXOS[k][0], 18, Style.YELLOW if _calibra == k else Style.TXT); l.size_flags_horizontal = Control.SIZE_EXPAND_FILL
			var b := Style.button("Ajustar", func(): _comeca(k)); b.disabled = _calibra != ""
			var h := HBoxContainer.new(); h.add_child(l); h.add_child(b); poe(h)
		regua("Sensibilidade do volante", 0.5, 4.0, 0.1, S.volante.forca, func(x: float) -> String: return App.num(x, 1), func(x: float): S.volante.forca = x; App.mark_dirty())
	titulo("Controle de videogame")
	var ct := App.controle; var K: Dictionary = S.controle
	poe(Style.para("%s conectado. Está pronto para usar." % (ct.nome() if ct.nome() != "" else "Controle") if ct.id >= 0 else "Nenhum controle conectado. Ligue um a qualquer momento: o jogo reconhece sozinho."))
	regua("Rapidez da câmera", 0.4, 2.0, 0.1, K.olhar, rapido, func(x: float): K.olhar = x; App.mark_dirty())
	regua("Folga do analógico", 0.0, 0.3, 0.01, K.folga, pct, func(x: float): K.folga = x; ct.aplica(); App.mark_dirty())
	regua("Vibração do controle", 0.0, 1.0, 0.05, K.vibra, pct, func(x: float): K.vibra = x; App.mark_dirty())


func _s_teclas() -> void:
	var S := App.settings
	var ct := App.controle
	titulo("Teclas e botões")
	regua("Sensibilidade do mouse", 0.3, 2.5, 0.1, S.mouse, func(x: float) -> String: return App.num(x, 1), func(x: float): App.set_setting("mouse", x)); chave("Inverter eixo vertical", S.invert_y, func(x): App.set_setting("invert_y", x))
	poe(Style.para("Clique numa tecla ou num botão e aperte o novo. Se ele já fizer outra coisa no controle, os dois trocam de lugar. O botão Menu é sempre a pausa. L3 e R3 são apertar os analógicos."))
	poe(Style.button("Voltar o controle ao padrão", ct.padrao))
	for k in App.bindings:
		var b := Style.button("Aperte uma tecla…" if _espera == k else App.key_text(k), func(): _espera = k; _espera_pad = ""; monta()); b.custom_minimum_size.x = 150; b.clip_text = true
		var j := Style.button("Aperte o botão…" if _espera_pad == k else ct.texto(k), func(): _espera_pad = k; _espera = ""; monta()); j.custom_minimum_size.x = 210; j.clip_text = true
		var l := Style.label(App.bindings[k].label, 18); l.size_flags_horizontal = Control.SIZE_EXPAND_FILL; l.clip_text = true
		var h := HBoxContainer.new(); h.add_child(l); h.add_child(b); h.add_child(j); poe(h)


func _s_jogo() -> void:
	var S := App.settings
	titulo("Atualizações")
	poe(Style.label("Versão %s" % Atualizador.versao(), 18, Style.DIM))
	chave("Procurar ao abrir o jogo", S.updates, func(x): App.set_setting("updates", x))
	poe(Style.button("Procurar agora", _procura))
	titulo("Unidade de torque")
	_escolha([["kgfm", "kgfm"], ["nm", "N·m"]], S.torque_unit, func(v): App.set_setting("torque_unit", v); unidade.emit())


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
