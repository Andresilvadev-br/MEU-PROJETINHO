class_name Hud
extends CanvasLayer
## Interface do Dyno Lab: telemetria, comandos rápidos e painéis laterais.

signal exit_requested

const TABS := [["dyno", "Dinamômetro"], ["pecas", "Preparação"], ["visual", "Aparência"], ["saude", "Oficina"], ["projetos", "Projetos"], ["carros", "Carros"], ["ficha", "Ficha"], ["hist", "Histórico"], ["som", "Multimídia"], ["ajustes", "Ajustes"]]
var s: Session
var lab: DynoLab
var deck: MediaDeck
var root := Control.new()
var panel := PanelContainer.new()
var body: VBoxContainer
var current := ""
var hold_throttle := 0.0
var _tabs := {}
var _tele := {}
var _graph: DynoGraph
var _status: Label
var _bar: ProgressBar
var _pull: Button
var _toasts := VBoxContainer.new()
var _hint: Label
var _start: Button
var _sel := {}
var _tick := 0.0
var _live := {}                ## rótulos do painel atual atualizados em tempo real
var _slot := ""
var _group := "Externo"
var _compare := {}
var _prova := {}
var _perf: Label
var _rpm: RpmBar
var _msg_box: VBoxContainer


class RpmBar extends Control:
	var v := 0.0; var red := 6200.0; var top := 7500.0
	func _draw() -> void:
		var n := 60
		var w := size.x / n
		for i in n:
			var r := top * (i + 0.5) / n
			var c := Style.RED if r >= red else (Style.YELLOW if r >= red - 900.0 else Style.GREEN)
			draw_rect(Rect2(i * w, 0, w - 2.0, size.y), c if r <= v else Color(c, 0.13))


func setup(session: Session, l: DynoLab, d: MediaDeck) -> void:
	s = session; lab = l; deck = d
	layer = 5
	root.theme = Style.theme(); root.add_to_group("foco"); panel.add_to_group("foco")
	root.set_anchors_preset(Control.PRESET_FULL_RECT)
	root.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(root)
	_top()
	_telemetry_strip()
	_side()
	_toast_area()
	s.message.connect(toast)
	App.toast.connect(toast)
	s.build_changed.connect(func(): _prova = {})
	s.build_changed.connect(func(): if current in ["pecas", "saude", "visual"]: rebuild())
	s.pull_finished.connect(_on_pull)
	deck.changed.connect(func(): if current == "som": rebuild())
	if App.settings.start_help:
		_help()


# ---------- estrutura
func _top() -> void:
	var bar := PanelContainer.new()
	bar.add_theme_stylebox_override("panel", Style.box(Color("0e1012e6"), 0, 0, Style.LINE, 0))
	bar.set_anchors_preset(Control.PRESET_TOP_WIDE)
	bar.custom_minimum_size.y = 58
	root.add_child(bar)
	var h := HBoxContainer.new()
	h.add_theme_constant_override("separation", 2)
	bar.add_child(h)
	var m := MarginContainer.new(); m.add_theme_constant_override("margin_left", 22); m.add_theme_constant_override("margin_right", 26)
	var t := Style.label("MEU PROJETINHO", 24, Style.TXT, 700)
	t.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	m.add_child(t); h.add_child(m)
	for q in TABS:
		var b := Style.button(q[1], func(): open_tab(q[0]), true)
		var e := StyleBoxEmpty.new(); e.set_content_margin_all(14)
		var p := Style.box(Color("ffffff0c"), 0); p.border_width_bottom = 3; p.border_color = Style.GREEN; p.set_content_margin_all(14)
		b.add_theme_stylebox_override("normal", e); b.add_theme_stylebox_override("hover", Style.box(Color("ffffff10"), 0, 0, Style.LINE, 14)); b.add_theme_stylebox_override("pressed", p); b.add_theme_stylebox_override("hover_pressed", p)
		b.add_theme_color_override("font_pressed_color", Color.WHITE); b.add_theme_color_override("font_hover_pressed_color", Color.WHITE); b.add_theme_color_override("font_color", Style.DIM)
		b.focus_mode = Control.FOCUS_ALL
		h.add_child(b); _tabs[q[0]] = b
	var sp := Control.new(); sp.size_flags_horizontal = Control.SIZE_EXPAND_FILL; sp.mouse_filter = Control.MOUSE_FILTER_IGNORE
	h.add_child(sp)
	_perf = Style.label("", 15, Style.DIM); _perf.vertical_alignment = VERTICAL_ALIGNMENT_CENTER; h.add_child(_perf)
	var x := Style.button("Sair para a rua" if App.modo == "mundo" else "Menu", func(): exit_requested.emit()); x.flat = true
	h.add_child(x)


func _telemetry_strip() -> void:
	var box := PanelContainer.new()
	box.add_theme_stylebox_override("panel", Style.box(Color("0e1012e6"), 0, 0, Style.LINE, 14))
	box.set_anchors_preset(Control.PRESET_BOTTOM_WIDE)
	box.grow_vertical = Control.GROW_DIRECTION_BEGIN
	root.add_child(box)
	var v := VBoxContainer.new(); v.add_theme_constant_override("separation", 10); box.add_child(v)
	_rpm = RpmBar.new(); _rpm.custom_minimum_size.y = 12; v.add_child(_rpm)
	var h := HBoxContainer.new(); h.add_theme_constant_override("separation", 12); v.add_child(h)
	var c := HBoxContainer.new(); c.add_theme_constant_override("separation", 5); h.add_child(c)
	_start = Style.button("Ligar motor", func(): s.toggle_engine()); _start.custom_minimum_size.x = 170; c.add_child(_start)
	for q in [["P", Gearbox.Sel.P], ["R", Gearbox.Sel.R], ["N", Gearbox.Sel.N], ["D", Gearbox.Sel.D], ["M", Gearbox.Sel.M]]:
		var b := Style.button(q[0], func(): _gear(q[1]), true); b.custom_minimum_size.x = 46; c.add_child(b); _sel[q[1]] = b
	c.add_child(Style.button("−", func(): s.shift(-1))); c.add_child(Style.button("+", func(): s.shift(1)))
	var sp := Control.new(); sp.size_flags_horizontal = Control.SIZE_EXPAND_FILL; sp.mouse_filter = Control.MOUSE_FILTER_IGNORE; h.add_child(sp)
	for q in [["rpm", "rpm", 74], ["speed", "km/h", 56], ["gear", "marcha", 58], ["power_engine", "cv motor", 74], ["power_wheel", "cv roda", 68], ["torque", "", 70], ["boost", "bar coletor" if s.sim.engine.cfg.aspirated else "bar turbo", 78], ["coolant", "°C água", 68], ["oil", "°C óleo", 66], ["iat", "°C admissão", 96], ["egt", "°C escape", 82], ["use", "", 66], ["rail", "bar comb.", 78]]:
		var k := VBoxContainer.new(); k.add_theme_constant_override("separation", -4); k.custom_minimum_size.x = q[2]
		var a := Style.label("0", 25, Style.TXT, 600); a.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT; var u := Style.label(q[1], 14, Style.DIM); u.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
		k.add_child(a); k.add_child(u); h.add_child(k); _tele[q[0]] = [a, u]


func _gear(sel: int) -> void:
	s.select(sel)


func _side() -> void:
	panel.set_anchors_preset(Control.PRESET_RIGHT_WIDE)
	panel.offset_left = -640; panel.offset_top = 58; panel.offset_right = 0; panel.offset_bottom = -104
	panel.add_theme_stylebox_override("panel", Style.box(Style.PANEL, 0, 0, Style.LINE, 22))
	panel.visible = false
	root.add_child(panel)


func open_tab(id: String) -> void:
	current = "" if id == current else id
	for k in _tabs:
		_tabs[k].set_pressed_no_signal(k == current)
	lab.cam.ui_open = current != ""
	if current == "visual" and lab.cam.mode in ["motorista", "mesa"] and _group == "Externo":
		lab.cam.set_mode("carro")
	if current == "":
		var tw := create_tween(); tw.tween_property(panel, "offset_left", 0.0, 0.16).set_ease(Tween.EASE_IN).set_trans(Tween.TRANS_CUBIC); tw.parallel().tween_property(panel, "offset_right", 640.0, 0.16); tw.tween_callback(func(): panel.visible = false)
		return
	if not panel.visible:
		panel.visible = true; panel.offset_left = 0; panel.offset_right = 640
		var tw := create_tween(); tw.tween_property(panel, "offset_left", -640.0, 0.24).set_ease(Tween.EASE_OUT).set_trans(Tween.TRANS_CUBIC); tw.parallel().tween_property(panel, "offset_right", 0.0, 0.24).set_ease(Tween.EASE_OUT).set_trans(Tween.TRANS_CUBIC)
	rebuild()


func rebuild() -> void:
	if current == "":
		return
	var old := 0
	var sc := panel.get_node_or_null("scroll") as ScrollContainer
	var same: bool = sc != null and sc.get_meta("tab", "") == current
	if same:
		old = sc.scroll_vertical
	for c in panel.get_children():
		panel.remove_child(c); c.queue_free()
	_live = {}; _graph = null; _pull = null; _bar = null; _status = null
	sc = ScrollContainer.new(); sc.name = "scroll"; sc.set_meta("tab", current); sc.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED; sc.follow_focus = true
	panel.add_child(sc)
	var mg := MarginContainer.new(); mg.add_theme_constant_override("margin_right", 14); mg.size_flags_horizontal = Control.SIZE_EXPAND_FILL; sc.add_child(mg)
	body = VBoxContainer.new(); body.add_theme_constant_override("separation", 12); mg.add_child(body)
	call("_tab_" + current)
	if same:
		await get_tree().process_frame
		if is_instance_valid(sc):
			sc.scroll_vertical = old


func _h(t: String) -> void:
	if body.get_child_count() > 0:
		var g := Control.new(); g.custom_minimum_size.y = 8; body.add_child(g)
	body.add_child(Style.label(t, 24, Style.TXT, 600))


func _row(items: Array, parent: Control = null) -> HBoxContainer:
	var h := HBoxContainer.new(); h.add_theme_constant_override("separation", 6)
	for i in items:
		h.add_child(i)
	(parent if parent else body).add_child(h)
	return h


func _choice(options: Array, value: Variant, cb: Callable) -> void:
	var f := HFlowContainer.new(); f.add_theme_constant_override("h_separation", 6); f.add_theme_constant_override("v_separation", 6)
	for o in options:
		var b := Style.button(o[1], func(): cb.call(o[0]), true); b.set_pressed_no_signal(o[0] == value); f.add_child(b)
	body.add_child(f)


func _slider(label: String, lo: float, hi: float, step: float, v: float, fmt: Callable, cb: Callable, live := true) -> HSlider:
	var h := HBoxContainer.new(); var a := Style.label(label, 18); a.custom_minimum_size.x = 220; var sl := HSlider.new(); sl.min_value = lo; sl.max_value = hi; sl.step = step; sl.value = v; sl.size_flags_horizontal = Control.SIZE_EXPAND_FILL; sl.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	var b := Style.label(fmt.call(v), 18, Style.TXT, 600); b.custom_minimum_size.x = 104; b.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	sl.value_changed.connect(func(x: float):
		b.text = fmt.call(x)
		if live:
			cb.call(x))
	if not live:
		sl.drag_ended.connect(func(_c): cb.call(sl.value))
	h.add_child(a); h.add_child(sl); h.add_child(b); body.add_child(h)
	return sl


func _toggle(label: String, v: bool, cb: Callable) -> void:
	var b := CheckButton.new(); b.text = label; b.button_pressed = v; b.toggled.connect(func(x: bool): App.sfx("ui_move"); cb.call(x)); b.add_theme_stylebox_override("normal", StyleBoxEmpty.new()); b.add_theme_stylebox_override("hover", StyleBoxEmpty.new()); b.add_theme_stylebox_override("pressed", StyleBoxEmpty.new()); b.add_theme_stylebox_override("hover_pressed", StyleBoxEmpty.new()); b.add_theme_color_override("font_pressed_color", Style.TXT); b.add_theme_color_override("font_hover_pressed_color", Color.WHITE)
	body.add_child(b)


func _kv(k: String, v: String, col := Style.TXT, parent: Control = null) -> Label:
	var h := HBoxContainer.new(); var a := Style.label(k, 18, Style.DIM); a.size_flags_horizontal = Control.SIZE_EXPAND_FILL; var b := Style.label(v, 18, col, 600); h.add_child(a); h.add_child(b); (parent if parent else body).add_child(h)
	return b


# ---------- dinamômetro
func _tab_dyno() -> void:
	if lab.on_lift:
		_h("Carro no elevador")
		body.add_child(Style.para("O dinamômetro está livre. Traga o carro de volta para medir."))
		body.add_child(Style.button("Levar para o dinamômetro", func(): _lift(false)))
		return
	_graph = DynoGraph.new(); _graph.custom_minimum_size = Vector2(0, 430); body.add_child(_graph)
	_refresh_graph()
	_status = Style.para("", 18, Style.TXT); body.add_child(_status)
	_bar = ProgressBar.new(); _bar.show_percentage = false; _bar.custom_minimum_size.y = 8; _bar.max_value = 1.0; body.add_child(_bar)
	_pull = Style.button("Iniciar teste de potência", func(): _toggle_pull()); _pull.add_theme_font_size_override("font_size", 23); _pull.custom_minimum_size.y = 58
	var st := Style.box(Color("138a4c"), 4, 0, Style.LINE, 10); _pull.add_theme_stylebox_override("normal", st); var sh := st.duplicate(); sh.bg_color = Style.GREEN; _pull.add_theme_stylebox_override("hover", sh)
	body.add_child(_pull)
	if not s.last_result.is_empty() or not s.state.history.is_empty():
		var p: Dictionary = s.state.history[0].peak
		_kv("Potência no motor (calculada)", "%s cv a %s rpm" % [App.num(p.power_cv, 1), App.num(p.power_rpm)])
		if s_warning() != "":
			body.add_child(Style.para(s_warning(), 16, Style.YELLOW))
		_kv("Potência na roda (medida no rolo)", "%s cv a %s rpm" % [App.num(p.wheel_cv, 1), App.num(p.get("wheel_rpm", p.power_rpm))])
		_kv("Torque no motor", "%s a %s rpm" % [App.torque_text(p.torque_nm), App.num(p.torque_rpm)]); _kv("Pressão máxima", "%s bar" % App.num(p.boost_bar, 2))
		var ls: Dictionary = p.get("losses", {})
		if not ls.is_empty():
			_h("Do motor até a roda, a %s rpm" % App.num(p.power_rpm))
			for q in [["cambio", "Atrito do câmbio"], ["rolagem", "Pneus rodando e arrasto"], ["escorregamento", "Conversor e pneus patinando"], ["rodas", "Girar rodas e pneus"], ["motor", "Girar o próprio motor"]]:
				_kv(q[1], "−%s cv" % App.num(ls[q[0]], 1))
	_h("Combustível")
	_slider("Etanol na mistura", 0.0, 1.0, 0.05, s.state.ethanol, func(x: float) -> String: return "Gasolina" if x < 0.03 else ("Etanol" if x > 0.97 else "%d%%" % roundi(x * 100)), func(x: float): s.set_fuel(x))
	_row([Style.button("Encher o tanque", func(): s.sim.fuel_l = float(s.pkg.value("fuel.tank_l", 50.0)); App.sfx("ui_ok"))])
	_h("Condução")
	_choice([["eco", "Eco"], ["normal", "Normal"], ["sport", "Sport"]], s.sim.mode, func(m): s.set_mode(m); rebuild())
	_slider("Acelerador fixo", 0.0, 1.0, 0.01, hold_throttle, func(x: float) -> String: return "%d%%" % roundi(x * 100), func(x: float): hold_throttle = x)
	_h("Carga dos rolos")
	var lm := s.dyno.load_mode
	_choice([[DynoController.Load.ESTRADA, "Estrada"], [DynoController.Load.INERCIA, "Sem vento"], [DynoController.Load.VELOCIDADE, "Velocidade fixa"], [DynoController.Load.CONSTANTE, "Força fixa"]], lm, func(m): s.dyno.load_mode = m; rebuild())
	if lm == DynoController.Load.INERCIA:
		var av := Style.label("O rolo só gira solto, sem a resistência do ar. O carro sobe até o fim da última marcha e passa da velocidade que faz na rua.", 16, Style.DIM); av.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART; body.add_child(av)
	elif lm == DynoController.Load.VELOCIDADE:
		_slider("Manter em", 20, 180, 5, s.dyno.hold_speed * 3.6, func(x: float) -> String: return "%d km/h" % x, func(x: float): s.dyno.hold_speed = x / 3.6)
	elif lm == DynoController.Load.CONSTANTE:
		_slider("Freio do rolo", 0, 4000, 50, s.dyno.constant_n, func(x: float) -> String: return "%d N" % x, func(x: float): s.dyno.constant_n = x)
	_toggle("Ventilador na frente do carro", s.fan, func(x): s.fan = x)
	_toggle("Freio de mão", s.sim.handbrake, func(x): if x != s.sim.handbrake: s.toggle_handbrake())
	_h("Mover o carro")
	body.add_child(Style.button("Levar para o elevador", func(): _lift(true)))


func _toggle_pull() -> void:
	if s.dyno.busy():
		s.dyno.abort()
	elif s.start_pull():
		hold_throttle = 0.0
		lab.graph_wall.live = []; lab.graph_desk.live = []
		if _graph:
			_graph.live = []


func _lift(v: bool) -> void:
	var e := lab.go_lift(v)
	if e != "":
		toast(e, "aviso"); App.sfx("ui_erro"); return
	lab.cam.set_mode("carro")
	if current != "":
		rebuild()


func _refresh_graph() -> void:
	if _graph == null:
		return
	var runs := []
	var h: Array = s.state.history
	if not h.is_empty():
		runs.append({"curve": h[0].curve, "color": Style.GREEN, "label": "atual" if h.size() > 1 else ""})
	if h.size() > 1:
		runs.append({"curve": h[1].curve, "color": Color("8a949a"), "label": "anterior"})
	_graph.set_runs(runs)


func _on_pull(r: Dictionary) -> void:
	if r.ok:
		App.sfx("concluido")
		toast("Teste concluído: %s cv e %s." % [App.num(r.peak.power_cv, 1), App.torque_text(r.peak.torque_nm)], "ok")
	else:
		App.sfx("ui_erro"); toast(r.error, "aviso")
	if current in ["dyno", "hist"]:
		rebuild()


# ---------- preparação
func _tab_pecas() -> void:
	_h("Estágios prontos")
	var st := PartsCatalog.stage_of(s.pkg, s.build)
	var opts := []
	for k in PartsCatalog.data().stages:
		opts.append([k, PartsCatalog.data().stages[k].name])
	if st == "custom":
		opts.append(["custom", "Personalizada"])
	_choice(opts, st, func(k): if k != "custom": _issues(s.install_set(PartsCatalog.stage_build(s.pkg, k), PartsCatalog.data().stages[k].name)); rebuild())
	var cost := 0.0; var mass := 0.0
	for k in s.build:
		var p := PartsCatalog.part(s.build[k]); cost += p.price; mass += p.mass
	_kv("Peso do carro", "%s kg (%s%s kg)" % [App.num(s.resolved.chassis.mass), "+" if mass >= 0 else "−", App.num(absf(mass), 1)]); _kv("Valor das peças instaladas", App.money(cost))
	body.add_child(Style.para("O efeito de cada peça aparece no teste de potência, medido no rolo. Os preços são só referência: nesta fase não há dinheiro no jogo."))
	_msg_box = VBoxContainer.new(); body.add_child(_msg_box)
	for q in BuildResolver.check(s.pkg, s.build):
		_msg_box.add_child(Style.para("Atenção: " + q.msg, 17, Style.YELLOW))
	if PartsCatalog.part(s.build.ecu).provides.has("custom"):
		_ecu()
	_h("Peças")
	var names := PartsCatalog.slots()
	for slot in names:
		if slot in ["wheels", "tires"]:
			if slot == "wheels":
				body.add_child(Style.button("Rodas e pneus", func(): _set_group("Rodas"); open_tab("visual")))
			continue
		var inst := PartsCatalog.part(s.build[slot]); var w := _wear(slot)
		var b := Style.button("", func(): _slot = "" if _slot == slot else slot; rebuild(), true); b.set_pressed_no_signal(false); b.custom_minimum_size.y = 46
		var h := HBoxContainer.new(); h.set_anchors_preset(Control.PRESET_FULL_RECT); h.offset_left = 14; h.offset_right = -14; h.mouse_filter = Control.MOUSE_FILTER_IGNORE
		var a := Style.label(names[slot], 18, Style.DIM); a.custom_minimum_size.x = 190; a.size_flags_vertical = Control.SIZE_EXPAND_FILL; a.vertical_alignment = VERTICAL_ALIGNMENT_CENTER; var c := Style.label(inst.name, 18, Style.TXT if inst.level == 0 else Style.GREEN); c.size_flags_horizontal = Control.SIZE_EXPAND_FILL; c.size_flags_vertical = Control.SIZE_EXPAND_FILL; c.vertical_alignment = VERTICAL_ALIGNMENT_CENTER; c.clip_text = true
		h.add_child(a); h.add_child(c)
		if w > 0.02:
			var u := Style.label("%d%% gasta" % roundi(w * 100), 16, Style.RED if w > .65 else Style.YELLOW if w > .35 else Style.DIM); u.vertical_alignment = VERTICAL_ALIGNMENT_CENTER; u.size_flags_vertical = Control.SIZE_EXPAND_FILL; h.add_child(u)
		b.add_child(h); body.add_child(b)
		if _slot == slot:
			for p in PartsCatalog.in_slot(slot):
				body.add_child(_part_card(p, inst.id == p.id))


func _wear(slot: String) -> float:
	var m := 0.0
	for k in DamageModel.LABELS:
		if DamageModel.SLOT_OF.get(k, k) == slot:
			m = maxf(m, s.damage.wear[k])
	return m


const EFFECTS := {"engine.boost": "pressão", "engine.intake_restriction": "restrição da admissão", "engine.exhaust_restriction": "contrapressão", "engine.turbo_inertia": "inércia da turbina", "engine.cooling_gain": "arrefecimento", "engine.oil_ua": "resfriamento do óleo", "engine.throttle_response": "resposta do pedal", "brakes.front_torque_max": "força de freio", "engine.ic_restriction": "perda no intercooler", "gearbox.shift_time_s": "tempo de troca", "converter.lockup_capacity_nm": "capacidade do bloqueio", "tire.b_lat": "resposta em curva"}


func _part_card(p: Dictionary, on: bool) -> Control:
	var pc := PanelContainer.new(); pc.add_theme_stylebox_override("panel", Style.box(Color("23292e") if not on else Color("173325"), 4, 0, Style.LINE, 14)); var v := VBoxContainer.new(); v.add_theme_constant_override("separation", 4); pc.add_child(v)
	var h := HBoxContainer.new(); var n := Style.label(p.name, 20, Style.TXT, 600); n.size_flags_horizontal = Control.SIZE_EXPAND_FILL; h.add_child(n); h.add_child(Style.label("Original" if p.price == 0 else App.money(p.price), 18, Style.DIM)); v.add_child(h)
	if p.desc != "":
		v.add_child(Style.para(p.desc))
	var ef := []
	for k in p.mul:
		if EFFECTS.has(k):
			ef.append("%s %+d%%" % [EFFECTS[k], roundi((p.mul[k] - 1.0) * 100.0)])
	if p.mass != 0.0:
		ef.append("peso %s%s kg" % ["+" if p.mass > 0 else "−", App.num(absf(p.mass), 1)])
	ef.append("qualidade %d%%" % roundi(p.quality * 100.0))
	v.add_child(Style.para(", ".join(ef), 16))
	var trial := s.build.duplicate(); trial[p.slot] = p.id
	var bad := false
	for q in BuildResolver.check(s.pkg, trial):
		if q.slot == p.slot or q.level == "bloqueia":
			bad = bad or q.level == "bloqueia"; v.add_child(Style.para(q.msg, 16, Style.RED if q.level == "bloqueia" else Style.YELLOW))
	if on:
		var w := _wear(p.slot)
		if w > 0.02:
			v.add_child(Style.button("Trocar por uma nova igual", func(): _work(func(): return s.install(p.slot, p.id))))
		else:
			v.add_child(Style.label("Instalada", 17, Style.GREEN, 600))
	else:
		var b := Style.button("Instalar", func(): _work(func(): return s.install(p.slot, p.id))); b.disabled = bad; v.add_child(b)
	return pc


func _work(job: Callable) -> void:
	var r: Array = job.call()
	_issues(r)


func _issues(r: Array) -> void:
	var blocked := r.filter(func(i): return i.level == "bloqueia")
	if not blocked.is_empty():
		App.sfx("ui_erro")
		for q in blocked.slice(0, 3):
			toast(q.msg, "erro")
	else:
		App.sfx(["parafusadeira", "catraca", "ferro"][randi() % 3], lab.car.global_position + Vector3(0, .6, -1.4))
		toast("Instalado.", "ok")


func _ecu() -> void:
	_h("Mapa programável")
	var d: Dictionary = {"boost": 0.0, "cut_rpm": 6500.0, "lambda": 0.92, "knock_margin": 0.92}
	d.merge(s.state.ecu_custom, true)
	if not s.sim.engine.cfg.aspirated:
		_slider("Pressão extra", 0.0, 1.4, 0.05, d.boost, func(x: float) -> String: return "+%s bar" % App.num(x, 2), func(x: float): d.boost = x)
	_slider("Corte de giro", 5500, 7500, 50, d.cut_rpm, func(x: float) -> String: return "%d rpm" % x, func(x: float): d.cut_rpm = x)
	_slider("Mistura em carga (λ)", 0.80, 1.05, 0.01, d.lambda, func(x: float) -> String: return App.num(x, 2), func(x: float): d.lambda = x)
	_slider("Avanço perto da detonação", 0.70, 1.15, 0.01, d.knock_margin, func(x: float) -> String: return "%d%%" % roundi(x * 100), func(x: float): d.knock_margin = x)
	body.add_child(Style.button("Gravar mapa", func(): _write_map(d)))
	body.add_child(Style.para("Pressão demais, mistura pobre ou avanço acima de 100% provocam detonação e gastam pistões e bielas de verdade."))


# ---------- aparência
func _set_group(g: String) -> void:
	_group = g
	lab.cam.set_mode({"Interno": "motorista", "Rodas": "roda"}.get(g, "carro"))


## Rodas e pneus: modelo, aro, tala, tipo e medida. O pneu certo é escolhido sozinho ao trocar a roda.
func _wheels() -> void:
	var w := PartsCatalog.part(s.build.wheels); var t := PartsCatalog.part(s.build.tires)
	var fit: Dictionary = s.pkg.physics.fitment
	var put := func(b: Dictionary, label: String) -> void:
		_issues(s.install_set(b, label)); rebuild()
	body.add_child(Style.label("Modelo", 18, Style.DIM)); var a := []
	for d in PartLibrary.all("wheels"):
		if fit.get("bolt", "") in d.bolt:
			a.append([d.id, d.name])
	_choice(a, w.provides.design, func(id):
		var best := {}
		for p in PartsCatalog.in_slot("wheels"):          # mesmo aro, ou o mais próximo que existir
			if p.provides.design == id and (best.is_empty() or absf(p.provides.rim - w.provides.rim) < absf(best.provides.rim - w.provides.rim)):
				best = p
		put.call(PartLibrary.with_wheel(s.pkg, s.build, best.id), best.name))
	body.add_child(Style.label("Aro", 18, Style.DIM)); a = []
	for p in PartsCatalog.in_slot("wheels"):
		if p.provides.design == w.provides.design and p.provides.rim <= fit.get("rim_max", 99):
			a.append([p.id, "%d\" x %s" % [p.provides.rim, PartLibrary._num(p.provides.width)]])
	_choice(a, w.id, func(id): put.call(PartLibrary.with_wheel(s.pkg, s.build, id), PartsCatalog.part(id).name))
	body.add_child(Style.label("Tipo de pneu", 18, Style.DIM)); a = []
	for l in PartLibrary.all("tires"):
		if not PartLibrary.tires_for(s.pkg, w.id, l.id).is_empty():
			a.append([l.id, l.name])
	_choice(a, t.provides.line, func(l):
		var b: Dictionary = s.build.duplicate(); b.tires = PartLibrary.tires_for(s.pkg, w.id, l)[0].id; put.call(b, PartsCatalog.part(b.tires).name))
	body.add_child(Style.label("Medida", 18, Style.DIM)); a = []
	var ref := PartLibrary.radius_of(s.pkg.manifest.stock_build.tires)
	for p in PartLibrary.tires_for(s.pkg, w.id, t.provides.line):
		a.append([p.id, "%d/%d R%d" % [p.provides.width, p.provides.aspect, p.provides.rim]])
	_choice(a, t.id, func(id): var b: Dictionary = s.build.duplicate(); b.tires = id; put.call(b, PartsCatalog.part(id).name))
	var dev := (PartLibrary.radius_of(t.id) / ref - 1.0) * 100.0
	_kv("Diâmetro do conjunto", "%s mm (%s%%)" % [App.num(PartLibrary.radius_of(t.id) * 2000.0), ("+" if dev >= 0.05 else "−" if dev <= -0.05 else "") + App.num(absf(dev), 1)])
	_kv("Valor do conjunto", App.money(w.price + t.price))
	body.add_child(Style.para(t.desc + " Largura, perfil e aro entram na física: mudam aderência, peso, velocímetro e relação final.", 16))


func _tab_visual() -> void:
	_choice([["Externo", "Por fora"], ["Rodas", "Rodas e pneus"], ["Interno", "Por dentro"]], _group, func(g): _set_group(g); rebuild())
	if _group == "Rodas":
		_wheels()
	var o: Dictionary = s.pkg.customization.options; var c: Dictionary = lab.car.custom
	for k in o:
		var q: Dictionary = o[k]
		if q.tab != _group:
			continue
		match q.type:
			"toggle":
				_toggle(q.label, int(c[k]) == 1, func(x): s.set_custom(k, 1 if x else 0))
			"range":
				if s.build.suspension == "susp_coil":
					_slider(q.label, q.min, q.max, q.step, float(c[k]), func(x: float) -> String: return "%+d mm" % x, func(x: float): s.set_custom(k, x))
				else:
					body.add_child(Style.para(q.label + ": " + q.note))
				continue
			"list":
				body.add_child(Style.label(q.label, 18, Style.DIM)); var a := []
				for v in q.values:
					a.append([v, q.values[v][0]])
				_choice(a, c[k], func(v): s.set_custom(k, v); rebuild())
			"color":
				var free: bool = not q.values.has(c[k])
				body.add_child(Style.label("%s: %s" % [q.label, "Cor livre " + str(c[k]).to_upper() if free else q.values[c[k]][0]], 18, Style.DIM))
				var f := HFlowContainer.new(); f.add_theme_constant_override("h_separation", 8); f.add_theme_constant_override("v_separation", 8)
				for v in q.values:
					var b := Button.new(); b.custom_minimum_size = Vector2(48, 38); b.tooltip_text = q.values[v][0]; var col := Color(q.values[v][1]); var sb := Style.box(col, 4, 3 if v == c[k] else 1, Color.WHITE if v == c[k] else Style.LINE)
					for st in ["normal", "hover", "pressed"]:
						b.add_theme_stylebox_override(st, sb)
					b.pressed.connect(func(): App.sfx("ui_move"); s.set_custom(k, v); rebuild()); f.add_child(b)
				var pk := ColorPickerButton.new(); pk.custom_minimum_size = Vector2(112, 38); pk.edit_alpha = false; pk.color = Color(c[k]) if free else Color(q.values[c[k]][1]); pk.tooltip_text = "Escolher qualquer cor"
				pk.color_changed.connect(func(x: Color): s.set_custom(k, "#" + x.to_html(false))); pk.popup_closed.connect(rebuild); var pl := Style.label("Outra cor", 17, Style.DIM); pl.size_flags_vertical = Control.SIZE_EXPAND_FILL; pl.vertical_alignment = VERTICAL_ALIGNMENT_CENTER; f.add_child(pl); f.add_child(pk)
				body.add_child(f)
		if q.has("note"):
			body.add_child(Style.para(q.note, 15))
	if _group == "Externo":
		body.add_child(Style.para("Escape e freios mudam na aba Preparação, porque alteram o comportamento do carro."))
	body.add_child(Style.button("Voltar ao original", func(): s.state.custom = {}; s.custom_changed.emit(); App.mark_dirty(); rebuild()))


# ---------- oficina
func _tab_saude() -> void:
	_h("Diagnóstico")
	var d := s.damage.diagnose(s.sim.engine)
	if d.is_empty():
		body.add_child(Style.para("Nenhum defeito encontrado.", 19, Style.GREEN))
	for q in d:
		var h := HBoxContainer.new(); var l := Style.para(q.msg, 18, Style.RED if q.level >= DamageModel.Level.CRITICO else Style.YELLOW); h.add_child(l); h.add_child(Style.button("Resolver", func(): _repair(q.part))); body.add_child(h)
	_h("Estado dos componentes")
	for k in DamageModel.LABELS:
		if k in s.damage.hidden:
			continue
		var w: float = s.damage.wear[k]; var h := HBoxContainer.new(); var a := Style.label(DamageModel.LABELS[k], 18); a.custom_minimum_size.x = 230; var p := ProgressBar.new(); p.max_value = 1.0; p.value = 1.0 - w; p.show_percentage = false; p.custom_minimum_size.y = 8; p.size_flags_horizontal = Control.SIZE_EXPAND_FILL; p.size_flags_vertical = Control.SIZE_SHRINK_CENTER; p.add_theme_stylebox_override("fill", Style.box(Style.RED if w > .65 else Style.YELLOW if w > .35 else Style.GREEN, 2))
		var v := Style.label("%d%%" % roundi((1.0 - w) * 100), 18, Style.TXT, 600); v.custom_minimum_size.x = 60; v.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT; _live["wear:" + k] = [p, v]; var b := Style.button("Trocar", func(): _repair(k)); b.disabled = w < 0.02
		h.add_child(a); h.add_child(p); h.add_child(v); h.add_child(b); body.add_child(h)
	_h("Manutenção")
	_live.coolant = _kv("Líquido de arrefecimento", ""); _live.oil = _kv("Nível do óleo", ""); _live.charge = _kv("Carga da bateria", "")
	_row([Style.button("Trocar óleo e completar fluidos", func(): _repair("oil")), Style.button("Carregar bateria", func(): s.damage.charge = 1.0; App.sfx("ui_ok"))])
	if not s.state.get("lataria", []).is_empty() or s.state.get("sujeira", 0.0) > 0.05:
		body.add_child(Style.button("Lavar e desamassar a lataria", func(): s.lava_e_desamassa(); lab.car.set_lataria([], 0.0); toast("Lataria lisa e limpa.", "ok"); rebuild()))
	_h("Uso do motor")
	var hi := s.damage.history
	_kv("Tempo ligado", "%s h" % App.num(hi.seconds / 3600.0, 2)); _kv("Maior temperatura da água", "%d °C" % roundi(hi.max_coolant)); _kv("Maior pressão de turbo", "%s bar" % App.num(hi.max_boost, 2)); _kv("Tempo com detonação", "%s s" % App.num(hi.knock_s, 1)); _kv("Tempo superaquecido", "%s s" % App.num(hi.overheat_s, 1)); _kv("Giro alto com óleo frio", "%s s" % App.num(hi.cold_abuse_s, 1))
	_h("Elevador")
	_row([Style.button("Levar ao elevador" if not lab.on_lift else "Voltar ao dinamômetro", func(): _lift(not lab.on_lift)), Style.button("Subir", func(): _raise(1.75)), Style.button("Descer", func(): _raise(0.0)), Style.button("Ver por baixo", func(): lab.cam.set_mode("baixo"))])
	if not s.state.log.is_empty():
		_h("Serviços feitos")
		for q in s.state.log.slice(0, 12):
			body.add_child(Style.para("%s   %s" % [q.t.left(16), q.text], 16))


func _raise(h: float) -> void:
	if not lab.on_lift:
		toast("Leve o carro ao elevador primeiro.", "aviso"); return
	lab.lift_goal = h


func _repair(k: String) -> void:
	if s.sim.engine.running:
		toast("Desligue o motor antes de trocar peças.", "aviso"); App.sfx("ui_erro"); return
	s.repair(k); App.sfx("parafusadeira", lab.car.global_position + Vector3(0, .6, -1.4)); toast("Serviço concluído: %s." % DamageModel.LABELS.get(k, k), "ok"); rebuild()


# ---------- ficha
const SECTIONS := {"engine": "Motor", "transmission": "Câmbio", "mass": "Peso", "dim": "Dimensões", "aero": "Aerodinâmica", "fuel": "Combustível", "perf": "Desempenho de fábrica", "tire": "Pneus", "tires": "Pneus", "turbo": "Turbina", "reference": "Desempenho de fábrica", "wheel": "Rodas", "brake": "Freios", "brakes": "Freios", "suspension": "Suspensão", "steering": "Direção"}
func _tab_ficha() -> void:
	var id: Dictionary = s.pkg.spec.identity
	_h("%s %s %s" % [id.manufacturer, id.model, id.version])
	body.add_child(Style.para("Veículo fictício. Cada dado mostra de onde veio e o quanto é confiável."))
	var last := ""
	for k in s.pkg.spec["values"]:
		var e: Dictionary = s.pkg.spec["values"][k]; var sec: String = k.get_slice(".", 0)
		if sec != last:
			_h(SECTIONS.get(sec, sec.capitalize())); last = sec
		var v: Variant = e.v; var t := ""
		if v is Array:
			t = " · ".join(v.map(func(x): return String.num(x, 0 if x == roundf(x) else 3).replace(".", ",")))
		elif v is float:
			t = String.num(v, 0 if v == roundf(v) else 3).replace(".", ",")
		else:
			t = {"inline": "em linha", "automatic": "automático", "cvt": "CVT (relação contínua)", "aspirado": "aspirado", "fwd": "dianteira"}.get(str(v), str(v))
		if k.contains("torque") and e.unit == "N·m":
			t = App.torque_text(float(v))
		elif k.contains("power_") and e.unit == "kW":
			t = "%d cv" % roundi(float(v) * 1.35962)
		else:
			t += " " + e.unit
		var l := _kv(LABELS_PT.get(k.get_slice(".", 1), k.get_slice(".", 1).replace("_", " ")).capitalize() if not LABELS_PT.has(k.get_slice(".", 1)) else LABELS_PT[k.get_slice(".", 1)], t)
		l.tooltip_text = "%s\nFonte: %s" % [e.conf.capitalize(), s.pkg.spec.sources[e.ref].title]; l.mouse_filter = Control.MOUSE_FILTER_STOP
		if e.conf != "confirmado":
			l.text += "  (%s)" % e.conf; l.add_theme_color_override("font_color", Style.DIM)
	_h("Fontes")
	for k in s.pkg.spec.sources:
		body.add_child(Style.para(s.pkg.spec.sources[k].title, 16))
const LABELS_PT := {"displacement_cc": "Cilindrada", "cylinders": "Cilindros", "layout": "Disposição", "coolant_target_c": "Temperatura normal da água", "oil_target_c": "Temperatura normal do óleo", "cooling_capacity_kw": "Capacidade do radiador", "oil_capacity_l": "Óleo do motor", "boost_peak_bar": "Pressão máxima", "front": "Dianteira", "rear": "Traseira", "size": "Medida", "accel_0_100_ethanol_s": "0 a 100 km/h com etanol", "accel_0_100_gasoline_s": "0 a 100 km/h com gasolina", "brake_100_0_m": "Frenagem de 100 a 0", "economy_highway_ethanol_kml": "Consumo na estrada, etanol", "economy_highway_gasoline_kml": "Consumo na estrada, gasolina", "valves_per_cylinder": "Válvulas por cilindro", "bore_mm": "Diâmetro do cilindro", "stroke_mm": "Curso", "compression_ratio": "Taxa de compressão", "firing_order": "Ordem de ignição", "fuel": "Combustível", "injection": "Injeção", "aspiration": "Aspiração", "power_ethanol_kw": "Potência com etanol", "power_gasoline_kw": "Potência com gasolina", "power_rpm": "Rotação da potência", "torque_nm": "Torque", "torque_rpm_min": "Torque a partir de", "torque_rpm_max": "Torque até", "idle_rpm": "Marcha lenta", "redline_rpm": "Faixa vermelha", "cut_rpm": "Corte de giro", "ratios": "Relações", "reverse_ratio": "Ré", "final_drive": "Diferencial", "drive": "Tração", "type": "Tipo", "gears": "Marchas", "kerb_kg": "Peso em ordem de marcha", "wheelbase_mm": "Entre-eixos", "length_mm": "Comprimento", "width_mm": "Largura", "height_mm": "Altura", "track_front_mm": "Bitola dianteira", "track_rear_mm": "Bitola traseira", "tank_l": "Tanque", "cd": "Coeficiente de arrasto", "area_m2": "Área frontal", "frontal_area_m2": "Área frontal", "accel_0_100_s": "0 a 100 km/h", "top_speed_kmh": "Velocidade máxima", "front_fraction": "Peso na dianteira", "cg_height_m": "Altura do centro de gravidade", "payload_kg": "Carga útil", "trunk_l": "Porta-malas", "ground_clearance_mm": "Vão livre"}


# ---------- projetos: o carro montado, guardado com nome
func _tab_carros() -> void:
	MainMenu.lista_carros(body, s)


func _tab_projetos() -> void:
	_h("Projetos deste carro")
	body.add_child(Style.para("Um projeto guarda peças, mapa da ECU, combustível e aparência. O desgaste e os testes continuam sendo do carro."))
	var ps: Array = Projetos.lista(s)
	var nome := LineEdit.new(); nome.placeholder_text = "Nome do projeto"; nome.size_flags_horizontal = Control.SIZE_EXPAND_FILL; nome.max_length = 40
	_row([nome, Style.button("Salvar como está", func(): Projetos.salva(s, nome.text); App.sfx("ui_ok"); rebuild())])
	for p in ps:
		var igual := Projetos.igual(s, p)
		var v := VBoxContainer.new(); v.size_flags_horizontal = Control.SIZE_EXPAND_FILL; v.add_theme_constant_override("separation", 0)
		v.add_child(Style.label(p.nome, 20, Style.GREEN if igual else Style.TXT, 600)); v.add_child(Style.label("montado agora" if igual else String(p.quando).left(16), 15, Style.DIM))
		_row([v, Style.button("Montar", func(): _monta_projeto(p)), Style.button("Duplicar", func(): Projetos.duplica(s, p); rebuild()), Style.button("Apagar", func(): Projetos.apaga(s, p); rebuild())])
	_h("Voltar ao original")
	body.add_child(Style.button("Remontar tudo de fábrica", func(): _monta_projeto(Projetos.fabrica(s))))
	_h("Original contra modificado")
	body.add_child(Style.para("O mesmo carro simulado duas vezes, com a mesma física da rua: piso seco, motor quente, câmbio em D e o combustível que está no tanque."))
	var b := Style.button("Medindo…" if _prova.get("rodando", false) else "Medir os dois", _mede); b.disabled = _prova.get("rodando", false); body.add_child(b)
	if _prova.has("a"):
		var g := GridContainer.new(); g.columns = 4; g.add_theme_constant_override("h_separation", 26); g.add_theme_constant_override("v_separation", 8); body.add_child(g)
		for t in ["", "Original", "Este carro", "Diferença"]:
			g.add_child(Style.label(t, 17, Style.DIM))
		for q in Provas.LINHAS:
			var a: float = _prova.a[q[0]]; var m: float = _prova.b[q[0]]; var falta := a < 0.0 or m < 0.0
			var fm := func(x: float) -> String: return "não atinge" if x < 0.0 else App.torque_text(x) if q[2] == "nm" else "%s %s" % [App.num(x, q[3]), q[2]]
			var d := m - a; var bom: bool = (d > 0.0) == q[4]
			var dt := "" if falta else ("igual" if absf(d) < 0.05 else ("+" if d > 0.0 else "−") + (App.torque_text(absf(d)) if q[2] == "nm" else App.num(absf(d), q[3])))
			g.add_child(Style.label(q[1], 18)); g.add_child(Style.label(fm.call(a), 18)); g.add_child(Style.label(fm.call(m), 18, Style.TXT, 600)); g.add_child(Style.label(dt, 18, Style.DIM if dt in ["", "igual"] else (Style.GREEN if bom else Style.RED), 600))


func _monta_projeto(p: Dictionary) -> void:
	var r := Projetos.monta(s, p)
	_issues(r)
	if not r.any(func(i): return i.level == "bloqueia"):
		App.sfx("ui_ok"); toast("Projeto montado: %s" % p.nome, "ok")
	rebuild()


## Roda fora da thread principal: a oficina continua respondendo enquanto o carro virtual acelera.
func _mede() -> void:
	_prova = {"rodando": true}
	rebuild()
	var pk := s.pkg; var st: Dictionary = s.state.duplicate(true); var bd := s.build.duplicate()
	var ids := [0, 0]; var res := [{}, {}]
	ids[0] = WorkerThreadPool.add_task(func(): res[0] = Provas.roda(pk, pk.manifest.stock_build, {}, st.ethanol))
	ids[1] = WorkerThreadPool.add_task(func(): res[1] = Provas.roda(pk, bd, st.get("ecu_custom", {}), st.ethanol))
	for i in 2:
		while not WorkerThreadPool.is_task_completed(ids[i]):
			await get_tree().process_frame
		WorkerThreadPool.wait_for_task_completion(ids[i])
	_prova = {"a": res[0], "b": res[1]}
	if current == "projetos":
		rebuild()


# ---------- histórico
const RUN_COLORS := [Color("1fbf6b"), Color("ffc21a"), Color("53a7ff"), Color("ff7a59")]
func _tab_hist() -> void:
	var h: Array = s.state.history
	_h("Testes salvos")
	if h.is_empty():
		body.add_child(Style.para("Os testes de potência ficam guardados aqui para comparar antes e depois de cada mudança.")); return
	if _compare.is_empty():
		_compare[h[0].id] = true
	_graph = DynoGraph.new(); _graph.custom_minimum_size = Vector2(0, 430); body.add_child(_graph)
	var runs := []; var cols := {}
	for r in h:
		if _compare.has(r.id) and runs.size() < 4:
			cols[r.id] = RUN_COLORS[runs.size()]; runs.append({"curve": r.curve, "color": RUN_COLORS[runs.size()], "label": "%s cv" % App.num(r.peak.power_cv)})
	_graph.set_runs(runs)
	body.add_child(Style.para("Marque até quatro testes para comparar."))
	for r in h:
		var on := _compare.has(r.id)
		var b := Style.button("", func(): _pick_run(r.id), true); b.custom_minimum_size.y = 72; b.set_pressed_no_signal(false)
		var row := HBoxContainer.new(); row.set_anchors_preset(Control.PRESET_FULL_RECT); row.offset_left = 12; row.offset_right = -12; row.add_theme_constant_override("separation", 12); row.mouse_filter = Control.MOUSE_FILTER_IGNORE
		var sw := Panel.new(); sw.custom_minimum_size = Vector2(16, 16); sw.size_flags_vertical = Control.SIZE_SHRINK_CENTER; sw.mouse_filter = Control.MOUSE_FILTER_IGNORE; sw.add_theme_stylebox_override("panel", Style.box(cols.get(r.id, Color.TRANSPARENT), 3, 2, cols.get(r.id, Style.DIM))); row.add_child(sw)
		var v := VBoxContainer.new(); v.add_theme_constant_override("separation", 2); v.alignment = BoxContainer.ALIGNMENT_CENTER; v.size_flags_horizontal = Control.SIZE_EXPAND_FILL; v.mouse_filter = Control.MOUSE_FILTER_IGNORE
		var nm: String = PartsCatalog.data().stages[r.stage].name if PartsCatalog.data().stages.has(r.stage) else "Personalizada"
		v.add_child(Style.label("%s cv, %s" % [App.num(r.peak.power_cv, 1), App.torque_text(r.peak.torque_nm)], 19, Style.TXT, 600)); v.add_child(Style.label("%s, %s, %s" % [nm, "etanol" if r.ethanol > .97 else ("gasolina" if r.ethanol < .03 else "E%d" % roundi(r.ethanol * 100)), String(r.when).left(16)], 15, Style.DIM)); row.add_child(v)
		b.add_child(row)
		var ln := HBoxContainer.new(); b.size_flags_horizontal = Control.SIZE_EXPAND_FILL; ln.add_child(b); ln.add_child(Style.button("Apagar", func(): s.state.history.erase(r); _compare.erase(r.id); App.mark_dirty(); lab.refresh_graphs(); rebuild())); body.add_child(ln)
		if on and r.build != s.build:
			body.add_child(Style.button("Remontar o carro como neste teste", func(): _issues(s.install_set(r.build, "conjunto do teste"))))


func _pick_run(id: Variant) -> void:
	if _compare.has(id):
		_compare.erase(id)
	elif _compare.size() < 4:
		_compare[id] = true
	else:
		toast("Desmarque um teste antes: o limite é quatro.", "aviso")
	rebuild()


# ---------- multimídia
func _tab_som() -> void:
	var t: Dictionary = deck.tracks[deck.index]
	_h(t.title); body.add_child(Style.label(t.artist, 18, Style.DIM))
	_row([Style.button("Anterior", func(): deck.next(-1)), Style.button("Pausar" if deck.wanted else "Tocar", func(): deck.toggle()), Style.button("Próxima", func(): deck.next())])
	if not deck.powered:
		body.add_child(Style.para("A central está sem energia. Ligue o carro para ouvir.", 17, Style.YELLOW))
	_slider("Volume", 0, 1, 0.01, App.settings.volume.Multimidia, func(x: float) -> String: return "%d%%" % roundi(x * 100), func(x: float): App.settings.volume.Multimidia = x; App.apply_settings(); App.mark_dirty())
	_h("Equalizador")
	var h := HBoxContainer.new(); h.custom_minimum_size.y = 210; h.add_theme_constant_override("separation", 10)
	for i in 6:
		var v := VBoxContainer.new(); v.size_flags_horizontal = Control.SIZE_EXPAND_FILL; var a := Style.label("%+d" % roundi(App.settings.eq[i]), 15, Style.TXT); a.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; var sl := VSlider.new(); sl.min_value = -12; sl.max_value = 12; sl.step = 1; sl.value = App.settings.eq[i]; sl.size_flags_vertical = Control.SIZE_EXPAND_FILL; sl.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
		sl.value_changed.connect(func(x: float): App.settings.eq[i] = x; a.text = "%+d" % roundi(x); App.apply_settings(); App.mark_dirty()); var b := Style.label(MediaDeck.EQ_LABELS[i], 15, Style.DIM); b.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; v.add_child(a); v.add_child(sl); v.add_child(b); h.add_child(v)
	body.add_child(h)
	var pre := {"Plano": [0, 0, 0, 0, 0, 0], "Grave": [8, 6, 2, 0, 0, 1], "Voz": [-4, -1, 3, 5, 3, 0], "Festa": [7, 4, -1, 0, 4, 6]}
	var bs := []
	for k in pre:
		bs.append(Style.button(k, func(): _eq_preset(pre[k])))
	_row(bs)
	_h("Faixas")
	for i in deck.tracks.size():
		var b := Style.button("%s   %s" % [deck.tracks[i].title, deck.tracks[i].artist], func(): deck.play(i), true); b.alignment = HORIZONTAL_ALIGNMENT_LEFT; b.set_pressed_no_signal(i == deck.index); body.add_child(b)
	body.add_child(Style.para("Para ouvir suas músicas, coloque arquivos MP3, OGG ou WAV na pasta e atualize a lista."))
	_row([Style.button("Abrir a pasta", func(): OS.shell_open(ProjectSettings.globalize_path(MediaDeck.FOLDER))), Style.button("Atualizar lista", func(): deck.scan())])


# ---------- ajustes
func _tab_ajustes() -> void:
	build_settings(body, rebuild)


func build_settings(into: VBoxContainer, _again: Callable) -> void:
	var a := Ajustes.new(); a.unidade.connect(func(): lab.refresh_graphs()); into.add_child(a)


func _write_map(d: Dictionary) -> void:
	if s.sim.engine.running:
		toast("Desligue o motor para gravar a ECU.", "aviso")
		return
	s.set_ecu_custom(d)
	App.sfx("ui_ok")


func _eq_preset(v: Array) -> void:
	for i in 6:
		App.settings.eq[i] = float(v[i])
	App.apply_settings()
	App.mark_dirty()
	rebuild()


# ---------- avisos
func _toast_area() -> void:
	_toasts.set_anchors_preset(Control.PRESET_TOP_LEFT); _toasts.position = Vector2(24, 82); _toasts.custom_minimum_size.x = 460; _toasts.add_theme_constant_override("separation", 8); _toasts.mouse_filter = Control.MOUSE_FILTER_IGNORE; root.add_child(_toasts)
	_hint = Style.label("", 18, Style.TXT); _hint.set_anchors_preset(Control.PRESET_CENTER_BOTTOM); _hint.grow_horizontal = Control.GROW_DIRECTION_BOTH; _hint.offset_top = -172; _hint.offset_bottom = -132; _hint.add_theme_stylebox_override("normal", Style.box(Color("0e1012d8"), 4, 0, Style.LINE, 10)); _hint.visible = false; root.add_child(_hint)


func hint(t: String) -> void:
	_hint.visible = t != ""; _hint.text = t


func toast(t: String, kind := "info") -> void:
	if t == "":
		return
	for c in _toasts.get_children():
		if c.get_meta("t", "") == t:
			return
	while _toasts.get_child_count() > 3:
		var o := _toasts.get_child(0); _toasts.remove_child(o); o.queue_free()
	var p := PanelContainer.new(); var b := Style.box(Color("14181bf5"), 4, 0, Style.LINE, 14); b.border_width_left = 4; b.border_color = {"erro": Style.RED, "aviso": Style.YELLOW, "ok": Style.GREEN}.get(kind, Style.BLUE); p.add_theme_stylebox_override("panel", b); p.set_meta("t", t); p.mouse_filter = Control.MOUSE_FILTER_IGNORE; var l := Style.para(t, 18, Style.TXT); l.custom_minimum_size.x = 420; p.add_child(l); _toasts.add_child(p)
	p.modulate.a = 0.0; var tw := p.create_tween(); tw.tween_property(p, "modulate:a", 1.0, 0.15); tw.tween_interval(6.0 if kind == "erro" else 4.0); tw.tween_property(p, "modulate:a", 0.0, 0.4); tw.tween_callback(p.queue_free)


func _help() -> void:
	var p := PanelContainer.new(); p.add_to_group("foco"); p.set_anchors_preset(Control.PRESET_CENTER); p.grow_horizontal = Control.GROW_DIRECTION_BOTH; p.grow_vertical = Control.GROW_DIRECTION_BOTH; p.add_theme_stylebox_override("panel", Style.box(Color("14181bfa"), 6, 0, Style.LINE, 28)); var v := VBoxContainer.new(); v.add_theme_constant_override("separation", 12); p.add_child(v); v.custom_minimum_size.x = 620
	v.add_child(Style.label("Primeira vez no Dyno Lab", 28, Style.TXT, 700)); v.add_child(Style.para("Ligue o motor, espere o óleo passar de 60 °C e inicie o teste de potência. Troque peças com o motor desligado e meça de novo.", 19, Style.TXT))
	for q in [["motor", ""], ["acelerar", ""], ["frear", ""], ["camera", ""], ["porta", ""], ["capo", ""], ["puxada", ""]]:
		_kv(App.bindings[q[0]].label, App.key_text(q[0]) if not App.controle.em_uso else App.controle.texto(q[0]), Style.YELLOW, v)
	_kv("Girar a câmera", "analógico direito" if App.controle.em_uso else "arraste com o botão direito", Style.YELLOW, v); _kv("Abrir portas, capô e tampa", "clique na peça", Style.YELLOW, v)
	v.add_child(Style.button("Entendi", func(): p.queue_free(); App.set_setting("start_help", false))); root.add_child(p)


# ---------- atualização
func _process(dt: float) -> void:
	if s == null or s.pkg == null:
		return
	_tick += dt
	if _tick < 0.06:
		return
	_tick = 0.0
	var t := s.telemetry
	if t.is_empty():
		return
	_rpm.v = t.rpm; _rpm.red = s.resolved.engine.redline_rpm; _rpm.top = s.resolved.engine.cut_rpm + 400.0; _rpm.queue_redraw()
	var kg: bool = App.settings.torque_unit == "kgfm"
	var vals := {"rpm": App.num(roundi(t.rpm / 10.0) * 10), "speed": App.num(t.speed), "gear": t.gear, "power_engine": App.num(maxf(t.power_engine, 0)), "power_wheel": App.num(maxf(t.power_wheel, 0)), "torque": App.num(App.torque(t.torque), 1 if kg else 0), "boost": App.num(t.boost, 2), "coolant": App.num(t.coolant), "oil": App.num(t.oil), "iat": App.num(t.iat), "egt": App.num(t.egt), "use": App.num(t.kml, 1) if t.kml > 0.1 else App.num(t.lph, 1), "rail": App.num(t.rail)}
	for k in vals:
		_tele[k][0].text = vals[k]
	_tele.boost[1].text = "bar coletor" if s.sim.engine.cfg.aspirated else "bar turbo"
	_tele.torque[1].text = "kgfm" if kg else "N·m"; _tele.use[1].text = "km/L" if t.kml > 0.1 else "L/h"
	_tele.coolant[0].add_theme_color_override("font_color", Style.RED if t.coolant > 112 else Style.TXT); _tele.oil[0].add_theme_color_override("font_color", Style.RED if t.oil > 140 else (Style.BLUE if t.oil < 60 else Style.TXT))
	_start.text = "Desligar motor" if s.sim.engine.running else ("Dando partida" if s.sim.engine.starter else "Ligar motor")
	for k in _sel:
		_sel[k].set_pressed_no_signal(s.sim.gearbox.selector == k)
	_perf.text = "%d FPS   %s ms   RAM %d MB   VRAM %d MB   " % [Engine.get_frames_per_second(), App.num(1000.0 / maxf(Engine.get_frames_per_second(), 1), 1), OS.get_static_memory_usage() >> 20, RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_VIDEO_MEM_USED) >> 20] if App.settings.show_fps else ""
	if _status and is_instance_valid(_status):
		var ph: String = s.dyno.phase
		_status.text = {"livre": "Pronto para o teste." if s.sim.engine.running and t.oil >= 60 else ("Aquecendo: óleo a %d °C, o teste libera em 60 °C." % roundi(t.oil) if s.sim.engine.running else "Ligue o motor para medir."), "prepara": "Estabilizando em marcha direta…", "puxada": "Aceleração total: %s cv a %s rpm" % [App.num(t.power_engine), App.num(t.rpm)], "desacelera": "Medindo as perdas na desaceleração…"}[ph]
		_bar.value = s.dyno.progress; _bar.visible = s.dyno.busy(); _pull.text = "Interromper teste" if s.dyno.busy() else "Iniciar teste de potência"
		if ph == "puxada" and _graph:
			_graph.live.append([t.rpm, t.power_engine, t.torque]); _graph.queue_redraw()
	if current == "som" and panel.get_meta("energia", deck.powered) != deck.powered:
		rebuild()
	panel.set_meta("energia", deck.powered)
	if current == "saude" and _live.has("coolant"):
		_live.coolant.text = "%d%%" % roundi(s.damage.coolant_l * 100); _live.oil.text = "%d%%" % roundi(s.damage.oil_l * 100); _live.charge.text = "%d%%" % roundi(s.damage.charge * 100)
		for k in s.damage.wear:
			if k in s.damage.hidden:
				continue
			_live["wear:" + k][0].value = 1.0 - s.damage.wear[k]; _live["wear:" + k][1].text = "%d%%" % roundi((1.0 - s.damage.wear[k]) * 100)


## Ressalva do último teste (embreagem ou conversor patinando).
func s_warning() -> String:
	return s.last_result.get("warning", "")
