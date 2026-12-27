class_name HudRua
extends CanvasLayer
## Interface de quem está dirigindo: velocidade, mapa, rua, avisos, pausa.

var r: Rua
var root := Control.new()
var via := ""
var cidade := ""
var foto_regiao: Texture2D
var mini_: MapaRua
var _vel: Label
var _marcha: Label
var _extra: Label
var _rpm: Hud.RpmBar
var _via: Label
var _cid: Label
var _hora: Label
var _dica: Label
var _perf: Label
var _luz: Label
var _avisos := VBoxContainer.new()
var _painel: Control
var _cortina: ColorRect
var _t := 0.0


static func medida(nome: String, v: float) -> String:
	return "%s m" % App.num(v, 1) if nome.begins_with("100-0") else "%s s" % App.num(v, 2)


func setup(rua: Rua) -> void:
	r = rua
	layer = 5
	root.theme = Style.theme(); root.set_anchors_preset(Control.PRESET_FULL_RECT); root.mouse_filter = Control.MOUSE_FILTER_IGNORE; add_child(root)
	# velocidade
	var b := PanelContainer.new(); b.add_theme_stylebox_override("panel", Style.box(Color("0e1012cc"), 8, 0, Style.LINE, 18)); b.set_anchors_preset(Control.PRESET_BOTTOM_RIGHT); b.grow_horizontal = Control.GROW_DIRECTION_BEGIN; b.grow_vertical = Control.GROW_DIRECTION_BEGIN; b.offset_right = -28; b.offset_bottom = -28; b.mouse_filter = Control.MOUSE_FILTER_IGNORE; root.add_child(b)
	var v := VBoxContainer.new(); v.custom_minimum_size.x = 300; v.add_theme_constant_override("separation", 6); b.add_child(v)
	var h := HBoxContainer.new(); v.add_child(h)
	_marcha = Style.label("P", 54, Style.YELLOW, 700); _marcha.size_flags_horizontal = Control.SIZE_EXPAND_FILL; h.add_child(_marcha)
	_vel = Style.label("0", 76, Color.WHITE, 700); h.add_child(_vel); var u := Style.label("km/h", 18, Style.DIM); u.size_flags_vertical = Control.SIZE_SHRINK_END; h.add_child(u)
	_rpm = Hud.RpmBar.new(); _rpm.custom_minimum_size.y = 14; v.add_child(_rpm)
	_extra = Style.label("", 17, Style.DIM); v.add_child(_extra)
	_luz = Style.label("", 16, Style.YELLOW, 600); v.add_child(_luz)
	# rua e hora
	var c := VBoxContainer.new(); c.add_theme_constant_override("separation", 0); c.position = Vector2(28, 24); c.mouse_filter = Control.MOUSE_FILTER_IGNORE; root.add_child(c)
	_via = Style.label("", 28, Color.WHITE, 600); _cid = Style.label("", 18, Style.TXT); _hora = Style.label("", 18, Style.TXT)
	for l in [_via, _cid, _hora]:
		l.add_theme_color_override("font_outline_color", Color(0, 0, 0, .55)); l.add_theme_constant_override("outline_size", 5); c.add_child(l)
	_perf = Style.label("", 15, Style.TXT); _perf.set_anchors_preset(Control.PRESET_TOP_RIGHT); _perf.grow_horizontal = Control.GROW_DIRECTION_BEGIN; _perf.offset_right = -28; _perf.offset_top = 20; root.add_child(_perf)
	if r is Mundo:
		foto_regiao = load(SetorDados.PASTA + "texturas/regiao.png")
		mini_ = MapaRua.new(); mini_.mundo = r; mini_.set_anchors_preset(Control.PRESET_BOTTOM_LEFT); mini_.offset_left = 28; mini_.offset_right = 318; mini_.offset_top = -258; mini_.offset_bottom = -28; root.add_child(mini_)
	_dica = Style.label("", 20, Style.TXT); _dica.set_anchors_preset(Control.PRESET_CENTER_BOTTOM); _dica.grow_horizontal = Control.GROW_DIRECTION_BOTH; _dica.offset_top = -96; _dica.offset_bottom = -52; _dica.add_theme_stylebox_override("normal", Style.box(Color("0e1012d8"), 4, 0, Style.LINE, 10)); _dica.visible = false; root.add_child(_dica)
	_avisos.set_anchors_preset(Control.PRESET_CENTER_TOP); _avisos.grow_horizontal = Control.GROW_DIRECTION_BOTH; _avisos.offset_top = 40; _avisos.custom_minimum_size.x = 460; _avisos.add_theme_constant_override("separation", 8); _avisos.mouse_filter = Control.MOUSE_FILTER_IGNORE; root.add_child(_avisos)
	_cortina = ColorRect.new(); _cortina.color = Style.BG; _cortina.set_anchors_preset(Control.PRESET_FULL_RECT); _cortina.visible = false; root.add_child(_cortina)


func cortina(v: bool) -> void:
	_cortina.visible = v


func dica(t: String) -> void:
	_dica.visible = t != ""; _dica.text = t


func toast(t: String, kind := "info") -> void:
	if t == "":
		return
	for c in _avisos.get_children():
		if c.get_meta("t", "") == t:
			return
	while _avisos.get_child_count() > 2:
		var o := _avisos.get_child(0); _avisos.remove_child(o); o.queue_free()
	var p := PanelContainer.new(); var b := Style.box(Color("14181bf0"), 4, 0, Style.LINE, 12); b.border_width_left = 4; b.border_color = {"erro": Style.RED, "aviso": Style.YELLOW, "ok": Style.GREEN}.get(kind, Style.BLUE); p.add_theme_stylebox_override("panel", b); p.set_meta("t", t); p.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var l := Style.para(t, 18, Style.TXT); l.custom_minimum_size.x = 420; p.add_child(l); _avisos.add_child(p)
	var tw := p.create_tween(); tw.tween_interval(5.0 if kind == "erro" else 3.0); tw.tween_property(p, "modulate:a", 0.0, 0.3); tw.tween_callback(p.queue_free)


func atualiza(dt: float) -> void:
	_t += dt
	if _t < 0.033:
		return
	_t = 0.0
	var t := r.s.telemetry
	if t.is_empty():
		return
	_vel.text = App.num(t.speed); _marcha.text = t.gear
	_rpm.v = t.rpm; _rpm.red = r.s.resolved.engine.redline_rpm; _rpm.top = r.s.resolved.engine.cut_rpm + 400.0; _rpm.queue_redraw()
	_extra.text = "%s L   %s °C   %s" % [App.num(t.fuel), App.num(t.coolant), {"eco": "Eco", "normal": "Normal", "sport": "Sport"}[r.s.sim.mode]]
	var l := []
	if r.s.sim.handbrake: l.append("FREIO DE MÃO")
	if not r.s.sim.engine.running: l.append("MOTOR DESLIGADO")
	if r.s.sim.abs_active: l.append("ABS")
	if r.s.sim.tcs_active: l.append("TC")
	if r.s.sim.esc_active: l.append("ESC")
	if t.fuel < 5.0: l.append("RESERVA")
	_luz.text = "  ".join(l)
	_via.text = via; _cid.text = cidade
	_hora.text = "%s  %s" % [r.ceu.relogio(), Ceu.NOMES[r.ceu.clima]]
	if r is Mundo and not r.destino.is_empty():
		_hora.text += "\n%s: %s km" % [r.destino.nome, App.num(r.falta_rota() / 1000.0, 1)]
	_perf.text = "%d FPS   %s ms   VRAM %d MB" % [Engine.get_frames_per_second(), App.num(1000.0 / maxf(Engine.get_frames_per_second(), 1), 1), RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_VIDEO_MEM_USED) >> 20] if App.settings.show_fps else ""
	if mini_:
		mini_.queue_redraw()


# ---------- pausa e mapa
func _abre(c: Control) -> void:
	_fecha()
	_painel = c; c.add_to_group("foco"); root.add_child(c)
	r.parado = true; r.s.paused = true
	AudioServer.set_bus_mute(AudioServer.get_bus_index("Motor"), true)


func _fecha() -> void:
	if _painel:
		_painel.queue_free(); _painel = null
	r.parado = false; r.s.paused = false
	App.apply_settings()


func voltar() -> void:
	if _painel:
		_fecha()
	else:
		pausa()


func _fundo() -> ColorRect:
	var f := ColorRect.new(); f.color = Color(.03, .035, .04, .86); f.set_anchors_preset(Control.PRESET_FULL_RECT)
	return f


func _coluna(f: Control, titulo: String, larg := 420.0) -> VBoxContainer:
	var v := VBoxContainer.new(); v.set_anchors_preset(Control.PRESET_LEFT_WIDE); v.offset_left = 90; v.offset_right = 90 + larg; v.alignment = BoxContainer.ALIGNMENT_CENTER; v.add_theme_constant_override("separation", 8); f.add_child(v)
	v.add_child(Style.label(titulo, 44, Color.WHITE, 700))
	return v


func pausa() -> void:
	var f := _fundo(); var v := _coluna(f, "Pausa")
	var ops := [["Continuar", _fecha]]
	if r is Mundo:
		ops.append(["Mapa", abre_mapa])
	else:
		ops.append(["Melhores tempos", _tempos])
	ops.append_array([["Recolocar o carro na pista", func(): _fecha(); r.recoloca()], ["Comandos", _comandos], ["Configurações", _config], ["Voltar ao menu", func(): _fecha(); App.direto = ""; r.sai("res://scenes/main.tscn")]])
	for q in ops:
		var b := Style.button(q[0], q[1]); b.alignment = HORIZONTAL_ALIGNMENT_LEFT; b.add_theme_font_size_override("font_size", 24); v.add_child(b)
		if q[0] == "Continuar":
			b.grab_focus.call_deferred()
	_abre(f)


func _lateral(titulo: String) -> VBoxContainer:
	var f := _fundo(); var p := PanelContainer.new(); p.set_anchors_preset(Control.PRESET_FULL_RECT); p.offset_left = 360; p.offset_right = -360; p.offset_top = 50; p.offset_bottom = -50; f.add_child(p)
	var sc := ScrollContainer.new(); sc.follow_focus = true; sc.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED; p.add_child(sc)
	var m := MarginContainer.new(); m.add_theme_constant_override("margin_right", 14); m.size_flags_horizontal = Control.SIZE_EXPAND_FILL; sc.add_child(m)
	var v := VBoxContainer.new(); v.add_theme_constant_override("separation", 12); m.add_child(v)
	v.add_child(Style.label(titulo, 32, Style.TXT, 700)); v.add_child(Style.button("Voltar", pausa)); _abre(f)
	return v


func _config() -> void:
	_lateral("Configurações").add_child(Ajustes.new())


func _comandos() -> void:
	var v := _lateral("Comandos")
	var g := GridContainer.new(); g.columns = 3; g.add_theme_constant_override("h_separation", 24); g.add_theme_constant_override("v_separation", 6); v.add_child(g)
	for t in ["", "Teclado", "Controle"]: g.add_child(Style.label(t, 18, Style.TXT, 600))
	for k in App.bindings:
		if not k in ["puxada", "ventilador", "elevador"]:
			g.add_child(Style.label(App.bindings[k].label, 18, Style.DIM)); g.add_child(Style.label(App.key_text(k), 18, Style.YELLOW, 600)); g.add_child(Style.label(App.controle.texto(k), 18, Style.YELLOW, 600))


func _tempos() -> void:
	var v := _lateral("Melhores tempos"); var t: Dictionary = r.s.state.get("tempos", {})
	v.add_child(Style.para("Do %s. O cronômetro dispara sozinho: pare o carro e acelere sem aliviar; para medir a freada, passe de 100 km/h e pise fundo." % r.s.pkg.manifest.display_name))
	for k in t:
		var h := HBoxContainer.new(); var a := Style.label(k, 20, Style.DIM); a.size_flags_horizontal = Control.SIZE_EXPAND_FILL; h.add_child(a); h.add_child(Style.label(medida(k, t[k]), 20, Style.TXT, 600)); v.add_child(h)


func abre_mapa() -> void:
	if not r is Mundo:
		return
	if _painel and _painel.get_meta("mapa", false):
		_fecha(); return
	var w: Mundo = r
	var f := _fundo(); f.set_meta("mapa", true)
	var m := MapaRua.new(); m.mundo = w; m.grande = true; m.set_anchors_preset(Control.PRESET_FULL_RECT); m.offset_left = 430; m.centro = Vector2(w.s.sim.mx, w.s.sim.my); m.escala = 0.24; f.add_child(m)
	var v := VBoxContainer.new(); v.set_anchors_preset(Control.PRESET_LEFT_WIDE); v.offset_left = 28; v.offset_right = 410; v.offset_top = 28; v.offset_bottom = -28; v.add_theme_constant_override("separation", 8); f.add_child(v)
	v.add_child(Style.label("Mapa", 36, Color.WHITE, 700)); v.add_child(Style.para("Clique num ponto ou escolha um lugar para traçar a rota. Arraste para andar e use a roda do mouse para aproximar. No controle: analógico direito anda, RT e LT aproximam e afastam."))
	var sc := ScrollContainer.new(); sc.follow_focus = true; sc.size_flags_vertical = Control.SIZE_EXPAND_FILL; sc.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED; v.add_child(sc)
	var li := VBoxContainer.new(); li.size_flags_horizontal = Control.SIZE_EXPAND_FILL; sc.add_child(li)
	var ir := func(d: Dictionary) -> void: w.marca(d); m.queue_redraw()
	for l in w.mapa.lugares:
		var b := Style.button(l.nome + ("" if l.aberto else "  (fechado)"), func(): ir.call(l); m.centro = Vector2(l.x, l.y)); b.alignment = HORIZONTAL_ALIGNMENT_LEFT; b.clip_text = true; li.add_child(b)
	m.tocou.connect(func(p: Vector2):
		for l in w.mapa.lugares:
			if m.tela(Vector2(l.x, l.y)).distance_to(m.tela(p)) < 14.0:
				ir.call(l); return
		var q := w.mapa.perto(p, 500.0)
		if not q.is_empty():
			ir.call({"nome": q.via.n if q.via.n != "" else "Ponto marcado", "x": q.ponto.x, "y": q.ponto.y}))
	v.add_child(Style.button("Ir direto para o destino", func():
		if w.destino.is_empty():
			toast("Escolha um destino primeiro.", "aviso"); return
		var d := w.destino; _fecha(); w.marca({}); w.vai_para(d)))
	v.add_child(Style.button("Ir para o centro do mapa", func(): m.tocou.emit(m.centro)))
	v.add_child(Style.button("Limpar rota", func(): ir.call({}))); v.add_child(Style.button("Fechar", _fecha))
	_abre(f)
