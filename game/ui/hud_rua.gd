class_name HudRua
extends CanvasLayer
## Interface de quem está dirigindo: velocidade, mapa, rua, avisos, pausa.

var r: Rua
var root := Control.new()
var via := ""
var cidade := ""
var foto_regiao: Texture2D
var mini_: MapaRua
var _rel := Relogio.new()
var _luzes := HBoxContainer.new()
var _acesas := ""
var _lugar: PanelContainer
var _via: Label
var _cid: Label
var _hora: Label
var _rota: Label
var _dica: Label
var _perf: Label
var _avisos := VBoxContainer.new()
var _painel: Control
var _tela: TelaMenu
var _da_pausa := false
var comandos := ComandosRua.new()
var regulagem := Regulagem.new()
var tele := Telemetria.new()
var _cortina: ColorRect
var _t := 0.0


static func medida(nome: String, v: float) -> String:
	return "%s m" % App.num(v, 1) if nome.begins_with("100-0") else "%s s" % App.num(v, 2)


func setup(rua: Rua) -> void:
	r = rua
	layer = 5
	root.theme = Style.theme(); root.set_anchors_preset(Control.PRESET_FULL_RECT); root.mouse_filter = Control.MOUSE_FILTER_IGNORE; add_child(root)
	_rel.set_anchors_preset(Control.PRESET_BOTTOM_RIGHT); _rel.grow_horizontal = Control.GROW_DIRECTION_BEGIN; _rel.grow_vertical = Control.GROW_DIRECTION_BEGIN; _rel.offset_left = -340; _rel.offset_top = -340; _rel.offset_right = -28; _rel.offset_bottom = -28; root.add_child(_rel)
	_luzes.set_anchors_preset(Control.PRESET_BOTTOM_RIGHT); _luzes.grow_horizontal = Control.GROW_DIRECTION_BEGIN; _luzes.grow_vertical = Control.GROW_DIRECTION_BEGIN; _luzes.offset_right = -28; _luzes.offset_bottom = -352; _luzes.add_theme_constant_override("separation", 6); _luzes.mouse_filter = Control.MOUSE_FILTER_IGNORE; root.add_child(_luzes)
	# onde está, hora e destino
	_lugar = PanelContainer.new(); _lugar.add_theme_stylebox_override("panel", Style.margem(Style.box(Color("0a0d10b8"), 12), 20, 12)); _lugar.position = Vector2(28, 24); _lugar.custom_minimum_size.x = 290; _lugar.mouse_filter = Control.MOUSE_FILTER_IGNORE; root.add_child(_lugar)
	var c := VBoxContainer.new(); c.add_theme_constant_override("separation", 0); c.mouse_filter = Control.MOUSE_FILTER_IGNORE; _lugar.add_child(c)
	_via = Style.label("", 24, Color.WHITE, 600); _cid = Style.label("", 17, Style.DIM); _hora = Style.label("", 17, Style.TXT); _rota = Style.label("", 17, Style.GREEN, 600)
	for l in [_via, _cid, _hora, _rota]: c.add_child(l)
	_perf = Style.label("", 15, Style.TXT); _perf.set_anchors_preset(Control.PRESET_TOP_RIGHT); _perf.grow_horizontal = Control.GROW_DIRECTION_BEGIN; _perf.offset_right = -28; _perf.offset_top = 20; _perf.add_theme_color_override("font_outline_color", Color(0, 0, 0, .55)); _perf.add_theme_constant_override("outline_size", 5); root.add_child(_perf)
	if r is Mundo:
		foto_regiao = load(SetorDados.PASTA + "texturas/regiao.png")
		var q := Panel.new(); q.add_theme_stylebox_override("panel", Style.box(Color("0a0d10c8"), 16)); q.clip_children = CanvasItem.CLIP_CHILDREN_AND_DRAW; q.mouse_filter = Control.MOUSE_FILTER_IGNORE; q.set_anchors_preset(Control.PRESET_BOTTOM_LEFT); q.offset_left = 28; q.offset_right = 338; q.offset_top = -268; q.offset_bottom = -28; root.add_child(q)
		mini_ = MapaRua.new(); mini_.mundo = r; mini_.set_anchors_preset(Control.PRESET_FULL_RECT); q.add_child(mini_)
		var bo := Panel.new(); var bs := Style.box(Color.TRANSPARENT, 16, 2, Color("ffffff30")); bs.draw_center = false; bo.add_theme_stylebox_override("panel", bs); bo.mouse_filter = Control.MOUSE_FILTER_IGNORE; bo.set_anchors_preset(Control.PRESET_BOTTOM_LEFT); bo.offset_left = 28; bo.offset_right = 338; bo.offset_top = -268; bo.offset_bottom = -28; root.add_child(bo)
	_dica = Style.label("", 21, Style.TXT, 600); _dica.set_anchors_preset(Control.PRESET_CENTER_BOTTOM); _dica.grow_horizontal = Control.GROW_DIRECTION_BOTH; _dica.offset_top = -104; _dica.offset_bottom = -52; _dica.vertical_alignment = VERTICAL_ALIGNMENT_CENTER; var ds := Style.margem(Style.box(Color("0a0d10d8"), 12, 0, Style.GREEN), 24, 10); ds.border_width_bottom = 3; _dica.add_theme_stylebox_override("normal", ds); _dica.visible = false; root.add_child(_dica)
	_avisos.set_anchors_preset(Control.PRESET_CENTER_TOP); _avisos.grow_horizontal = Control.GROW_DIRECTION_BOTH; _avisos.offset_top = 36; _avisos.custom_minimum_size.x = 460; _avisos.add_theme_constant_override("separation", 8); _avisos.mouse_filter = Control.MOUSE_FILTER_IGNORE; root.add_child(_avisos)
	root.add_child(tele); tele.setup(r)
	root.add_child(comandos); comandos.setup(r)
	root.add_child(regulagem); regulagem.setup(r)
	_cortina = ColorRect.new(); _cortina.color = Style.BG; _cortina.set_anchors_preset(Control.PRESET_FULL_RECT); _cortina.visible = false; root.add_child(_cortina)


func cortina(v: bool) -> void:
	if v:
		_cortina.visible = true; _cortina.modulate.a = 1.0
	elif _cortina.visible:
		var tw := _cortina.create_tween(); tw.tween_property(_cortina, "modulate:a", 0.0, 0.3); tw.tween_callback(func(): _cortina.visible = false)


func dica(t: String) -> void:
	if t != "" and not _dica.visible: Kit.entra(_dica, Vector2(0, 20), 0.0, 0.22)
	_dica.visible = t != ""; _dica.text = t


func toast(t: String, kind := "info") -> void:
	Kit.aviso(_avisos, t, kind)


func atualiza(dt: float) -> void:
	_t += dt
	if _t < 0.033:
		return
	_t = 0.0
	var t := r.s.telemetry
	if t.is_empty():
		return
	_rel.visible = r.cam.mode != "motorista" or App.settings.camera.mostrador      # por dentro, o painel do carro já mostra e a multimídia fica livre
	_rel.vel = App.num(t.speed); _rel.marcha = t.gear; _rel.rpm = t.rpm; _rel.faixa = r.s.resolved.engine.redline_rpm; _rel.corte = r.s.resolved.engine.cut_rpm
	_rel.tanque = clampf(t.fuel / float(r.s.pkg.value("fuel.tank_l", 50.0)), 0.0, 1.0); _rel.agua = t.coolant; _rel.modo = {"eco": "ECO", "normal": "", "sport": "SPORT"}[r.s.sim.mode]; _rel.queue_redraw()
	var l := []
	if r.s.sim.atolado: l.append(["ATOLADO", Style.RED])
	if r.s.sim.tracao > 0: l.append([["", "4x4", "4x4 REDUZIDA"][r.s.sim.tracao], Style.GREEN])
	if r.s.sim.handbrake: l.append(["FREIO DE MÃO", Style.RED])
	if not r.s.sim.engine.running: l.append(["MOTOR DESLIGADO", Style.YELLOW])
	if t.fuel < 5.0: l.append(["RESERVA", Style.YELLOW])
	if r.s.sim.abs_active: l.append(["ABS", Style.YELLOW])
	if r.s.sim.tcs_active: l.append(["TC", Style.YELLOW])
	if r.s.sim.esc_active: l.append(["ESC", Style.YELLOW])
	_acende(l)
	_via.text = via if via != "" else "Fora da rua"; _cid.text = cidade; _cid.visible = cidade != ""
	_hora.text = "%s  %s" % [r.ceu.relogio(), Ceu.NOMES[r.ceu.clima]]
	_rota.visible = r is Mundo and not r.destino.is_empty()
	if _rota.visible: _rota.text = "%s: %s km" % [r.destino.nome, App.num(r.falta_rota() / 1000.0, 1)]
	_perf.text = "%d FPS   %s ms   VRAM %d MB" % [Engine.get_frames_per_second(), App.num(1000.0 / maxf(Engine.get_frames_per_second(), 1), 1), RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_VIDEO_MEM_USED) >> 20] if App.settings.show_fps else ""
	if mini_:
		mini_.queue_redraw()


## Luzes de aviso: só refaz quando alguma muda.
func _acende(l: Array) -> void:
	var k := str(l)
	if k == _acesas:
		return
	_acesas = k
	for c in _luzes.get_children(): _luzes.remove_child(c); c.queue_free()
	for q in l:
		var a := Style.label(q[0], 15, q[1], 700); a.add_theme_stylebox_override("normal", Style.margem(Style.box(Color("0a0d10c8"), 7), 11, 5)); _luzes.add_child(a)


# ---------- pausa e mapa
func _abre(c: Control) -> void:
	_fecha()
	_painel = c; c.add_to_group("foco"); root.add_child(c); c.modulate.a = 0.0; c.create_tween().tween_property(c, "modulate:a", 1.0, 0.18)
	for n in [_rel, _luzes, _lugar, _dica]: n.modulate.a = 0.0
	r.parado = true; r.s.paused = true
	AudioServer.set_bus_mute(AudioServer.get_bus_index("Motor"), true)


func _fecha() -> void:
	if _painel:
		_painel.remove_from_group("foco"); Kit.sai(_painel, Vector2.ZERO, 0.14); _painel = null; _tela = null
	for n in [_rel, _luzes, _lugar, _dica]: n.modulate.a = 1.0
	r.parado = false; r.s.paused = false
	App.apply_settings()


func voltar() -> void:
	if _tela and _tela.volta():
		return
	if _painel == null:
		pausa()
	elif _da_pausa:
		pausa()
	else:
		_fecha()


## O jogo parado, desfocado atrás do menu.
func _fundo() -> ColorRect:
	var f := ColorRect.new(); f.color = Color("0a0d10"); f.material = Kit.vidro(0.62); f.set_anchors_preset(Control.PRESET_FULL_RECT)
	return f


func pausa() -> void:
	var f := _fundo(); _da_pausa = false
	var m := TelaMenu.new(); f.add_child(m)
	m.topo.add_child(Style.label("Pausa", 72, Color.WHITE, 700)); m.topo.add_child(Style.label(r.s.pkg.manifest.display_name, 21, Style.YELLOW)); var e := Control.new(); e.custom_minimum_size.y = 34; m.topo.add_child(e)
	m.paineis = {"som": ["Multimídia", "A central do carro.", func(c): c.add_child(PainelSom.new(r.deck))], "config": ["Configurações", "Valem para o jogo todo e são salvas na hora.", func(c): c.add_child(Ajustes.new())], "comandos": ["Comandos", "Para trocar, abra Configurações e depois Teclas.", _comandos], "tempos": ["Melhores tempos", r.s.pkg.manifest.display_name, _tempos]}
	var ops := [["Continuar", "tocar", "Volta a dirigir de onde parou.", _fecha]]
	if r is Mundo:
		ops.append(["Mapa", "mapa", "Escolha um destino e siga a rota.", func(): _da_pausa = true; abre_mapa()])
	else:
		ops.append(["Melhores tempos", "tempo", "Suas marcas com este carro.", "tempos"])
	ops.append(["Multimídia", "som", "Escolha a música: do jogo, do Spotify ou do YouTube do seu notebook.", "som"])
	ops.append_array([["Recolocar o carro na pista", "voltar", "Para quando o carro ficar preso.", func(): _fecha(); r.recoloca()], ["Comandos", "teclas", "O que cada tecla e cada botão fazem.", "comandos"], ["Configurações", "ajustes", "Imagem, som, ajudas, câmera, controle e teclas.", "config"], null, ["Voltar ao menu", "sair", "Seu progresso é salvo.", func(): _fecha(); App.direto = ""; r.sai("res://scenes/main.tscn")]])
	m.lista(ops)
	var est := Kit.placa(16, 24, 0.8); est.set_anchors_preset(Control.PRESET_BOTTOM_RIGHT); est.grow_horizontal = Control.GROW_DIRECTION_BEGIN; est.grow_vertical = Control.GROW_DIRECTION_BEGIN; est.offset_right = -48; est.offset_bottom = -72; est.custom_minimum_size.x = 430; m.add_child(est)
	var v := Kit.Corpo.new(); v.anima = false; v.alvo = v; est.add_child(v)
	v.kv("Onde", ", ".join([via, cidade].filter(func(x): return x != ""))); v.kv("Hora e tempo", "%s, %s" % [r.ceu.relogio(), String(Ceu.NOMES[r.ceu.clima]).to_lower()])
	v.kv("Combustível", "%s L" % App.num(r.s.sim.fuel_l)); v.kv("Rodados com este carro", "%s km" % App.num(float(r.s.state.get("km", 0.0)), 1))
	m.abriu.connect(func(id): est.create_tween().tween_property(est, "modulate:a", 1.0 if id == "" else 0.0, 0.15))
	var l := Kit.Legenda.new([["A", "Enter", "Escolher"], ["B", "Esc", "Voltar"]]); l.set_anchors_preset(Control.PRESET_BOTTOM_LEFT); l.grow_vertical = Control.GROW_DIRECTION_BEGIN; l.offset_left = 112; l.offset_bottom = -30; m.add_child(l)
	_abre(f); f.remove_from_group("foco"); _tela = m


func _config() -> void:
	if _tela == null: pausa()
	if _tela._which != "config": _tela.abre("config")


func _comandos(c: Kit.Corpo) -> void:
	c.cartao(); var g := GridContainer.new(); g.columns = 3; g.add_theme_constant_override("h_separation", 24); g.add_theme_constant_override("v_separation", 8); c.poe(g)
	for t in ["", "Teclado", "Controle"]: g.add_child(Style.label(t, 18, Style.TXT, 600))
	for k in App.bindings:
		if not k in ["puxada", "ventilador", "elevador"]:
			var a := Style.label(App.bindings[k].label, 18, Style.DIM); a.size_flags_horizontal = Control.SIZE_EXPAND_FILL; g.add_child(a); g.add_child(Style.label(App.key_text(k), 18, Style.YELLOW, 600)); g.add_child(Style.label("segurar " + App.controle.texto("motor") if k == "regulagem" else App.controle.texto(k), 18, Style.YELLOW, 600))


func _tempos(c: Kit.Corpo) -> void:
	var t: Dictionary = r.s.state.get("tempos", {})
	c.para("O cronômetro dispara sozinho: pare o carro e acelere sem aliviar. Para medir a freada, passe de 100 km/h e pise fundo.", 17)
	if not t.is_empty(): c.titulo("Suas marcas")
	for k in t: c.kv(k, medida(k, t[k]))


func abre_mapa() -> void:
	if not r is Mundo:
		return
	if _painel and _painel.get_meta("mapa", false):
		_fecha(); return
	var pausado := _da_pausa and _painel != null
	var w: Mundo = r
	var f := _fundo(); f.set_meta("mapa", true)
	var m := MapaRua.new(); m.mundo = w; m.grande = true; m.set_anchors_preset(Control.PRESET_FULL_RECT); m.centro = Vector2(w.s.sim.mx, w.s.sim.my); m.escala = 0.24; m.lado = 480.0; f.add_child(m)
	var p := Kit.Painel.new(); p.set_anchors_preset(Control.PRESET_LEFT_WIDE); p.offset_left = 24; p.offset_right = 484; p.offset_top = 24; p.offset_bottom = -24; f.add_child(p); Kit.entra(p, Vector2(-60, 0))
	var ir := func(d: Dictionary) -> void: w.marca(d); m.queue_redraw()
	var lista := func(eu: Callable, tipo: String) -> void:
		var c := p.novo("Mapa", "Escolha um lugar ou clique num ponto. Em cinza, os que ainda vão abrir.", p.corpo != null); c.cartao()
		c.escolha([["", "Todos"], ["oficina", "Oficina"], ["posto", "Postos"], ["lava_jato", "Lava-jato"]], tipo, func(v): eu.call_deferred(eu, v))
		for l in w.mapa.lugares:
			if tipo != "" and l.tipo != tipo: continue
			var b := Style.discreto(l.nome, func(): ir.call(l); m.vai(Vector2(l.x, l.y))); b.alignment = HORIZONTAL_ALIGNMENT_LEFT; b.clip_text = true; b.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS; b.icon = Style.icone({"oficina": "pecas", "posto": "tanque"}.get(l.tipo, "mundo"), 20); c.poe(b)
			if not l.aberto:
				for k in ["font_color", "icon_normal_color"]: b.add_theme_color_override(k, Color("7f8a91"))
	lista.call(lista, "")
	m.tocou.connect(func(q: Vector2):
		for l in w.mapa.lugares:
			if m.tela(Vector2(l.x, l.y)).distance_to(m.tela(q)) < 14.0:
				ir.call(l); return
		var z := w.mapa.perto(q, 500.0)
		if not z.is_empty():
			ir.call({"nome": z.via.n if z.via.n != "" else "Ponto marcado", "x": z.ponto.x, "y": z.ponto.y}))
	var h := HBoxContainer.new(); h.add_theme_constant_override("separation", 8); h.set_anchors_preset(Control.PRESET_BOTTOM_RIGHT); h.grow_horizontal = Control.GROW_DIRECTION_BEGIN; h.grow_vertical = Control.GROW_DIRECTION_BEGIN; h.offset_right = -28; h.offset_bottom = -28
	var ba := Kit.placa(14, 12, 0.86); ba.set_anchors_preset(Control.PRESET_BOTTOM_RIGHT); ba.grow_horizontal = Control.GROW_DIRECTION_BEGIN; ba.grow_vertical = Control.GROW_DIRECTION_BEGIN; ba.offset_right = -24; ba.offset_bottom = -24; f.add_child(ba); ba.add_child(h)
	h.add_child(Style.button("Marcar o centro", func(): m.tocou.emit(m.centro))); h.add_child(Style.button("Limpar rota", func(): ir.call({})))
	h.add_child(Style.button("Voltar", func(): voltar()))
	var vai := Style.principal("Ir direto para o destino", func():
		if w.destino.is_empty():
			toast("Escolha um destino primeiro.", "aviso"); return
		var d := w.destino; _da_pausa = false; _fecha(); w.marca({}); w.vai_para(d)); vai.custom_minimum_size.y = 0; vai.add_theme_font_size_override("font_size", 19); h.add_child(vai)
	var le := Kit.Legenda.new([["Analógico direito", "Arrastar", "Andar no mapa"], ["LT e RT", "Roda do mouse", "Aproximar"]]); var lp := Kit.placa(12, 12, 0.86); lp.set_anchors_preset(Control.PRESET_TOP_RIGHT); lp.grow_horizontal = Control.GROW_DIRECTION_BEGIN; lp.offset_right = -24; lp.offset_top = 24; lp.mouse_filter = Control.MOUSE_FILTER_IGNORE; f.add_child(lp); lp.add_child(le)
	_abre(f); _da_pausa = pausado
