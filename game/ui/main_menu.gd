class_name MainMenu
extends CanvasLayer
## Tela inicial cinematográfica: a própria oficina ao fundo, com a câmera passeando.

signal enter(tab: String)
signal mundo
signal pista
var root := Control.new()
var hud: Hud
var _side: PanelContainer
var _car: Label
var _list: VBoxContainer
var _which := ""


func setup(h: Hud, session: Session) -> void:
	hud = h
	layer = 8
	root.theme = Style.theme(); root.set_anchors_preset(Control.PRESET_FULL_RECT); add_child(root); root.add_to_group("foco")
	var g := TextureRect.new(); var gt := GradientTexture2D.new(); var gr := Gradient.new(); gr.set_color(0, Color(.03, .035, .04, .95)); gr.set_color(1, Color(.03, .035, .04, 0)); gt.gradient = gr; gt.fill_to = Vector2(1, 0); g.texture = gt; g.set_anchors_preset(Control.PRESET_LEFT_WIDE); g.offset_right = 980; g.stretch_mode = TextureRect.STRETCH_SCALE; g.mouse_filter = Control.MOUSE_FILTER_IGNORE; root.add_child(g)
	_list = VBoxContainer.new(); _list.set_anchors_preset(Control.PRESET_LEFT_WIDE); _list.offset_left = 110; _list.offset_right = 760; _list.alignment = BoxContainer.ALIGNMENT_CENTER; _list.add_theme_constant_override("separation", 4); root.add_child(_list)
	var t := Style.label("MEU\nPROJETINHO", 104, Color.WHITE, 700); t.add_theme_constant_override("line_spacing", -26); _list.add_child(t)
	_list.add_child(Style.label("Seu carro. Suas regras. Seu projetinho.", 26, Style.YELLOW)); var sp := Control.new(); sp.custom_minimum_size.y = 44; _list.add_child(sp)
	for q in [["Mundo Aberto", func(): mundo.emit()], ["Laboratório Automotivo", func(): enter.emit("dyno")], ["Pista de testes", func(): pista.emit()], ["Trocar de carro", func(): _open("carros")], ["Configurações", func(): _open("config")], ["Créditos", func(): _open("creditos")], ["Sair", func(): session.close(); get_tree().quit()]]:
		var b := Style.button(q[0], q[1]); b.alignment = HORIZONTAL_ALIGNMENT_LEFT; b.add_theme_font_size_override("font_size", 32); b.custom_minimum_size = Vector2(430, 58); b.size_flags_horizontal = Control.SIZE_SHRINK_BEGIN
		var n := StyleBoxEmpty.new(); n.content_margin_left = 0; b.add_theme_stylebox_override("normal", n); var hv := Style.box(Color("ffffff12"), 2); hv.border_width_left = 5; hv.border_color = Style.GREEN; hv.content_margin_left = 18; b.add_theme_stylebox_override("hover", hv); b.add_theme_stylebox_override("focus", hv); b.add_theme_stylebox_override("pressed", hv); b.add_theme_color_override("font_pressed_color", Color.WHITE)
		_list.add_child(b)
		if q[0].begins_with("Mundo"):
			b.grab_focus.call_deferred()
	_car = Style.label("", 20, Style.TXT); _car.set_anchors_preset(Control.PRESET_BOTTOM_RIGHT); _car.grow_horizontal = Control.GROW_DIRECTION_BEGIN; _car.grow_vertical = Control.GROW_DIRECTION_BEGIN; _car.offset_right = -48; _car.offset_bottom = -40; _car.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT; root.add_child(_car)
	var up := PainelAtualizacao.new(); root.add_child(up); up.setup(App.atualizador)
	refresh(session)


func refresh(se: Session) -> void:
	var h: Array = se.state.history
	var st := PartsCatalog.stage_of(se.pkg, se.build)
	_car.text = "%s\n%s%s\nversão %s" % [se.pkg.manifest.display_name, "Personalizada" if st == "custom" else PartsCatalog.data().stages[st].name, "" if h.is_empty() else ", %s cv medidos" % App.num(h[0].peak.power_cv), ProjectSettings.get_setting("application/config/version")]


func _open(w: String) -> void:
	for p in root.get_children():
		if p is PainelAtualizacao and p.a.estado != Atualizador.BAIXANDO:
			p._fecha()
	if _side:
		_side.queue_free(); _side = null
	if w == _which:
		_which = ""; return
	_which = w
	_side = PanelContainer.new(); _side.add_to_group("foco"); _side.set_anchors_preset(Control.PRESET_RIGHT_WIDE); _side.offset_left = -720; _side.offset_top = 60; _side.offset_bottom = -60; _side.offset_right = -60; _side.add_theme_stylebox_override("panel", Style.box(Color("14181bf7"), 6, 0, Style.LINE, 28)); root.add_child(_side)
	var sc := ScrollContainer.new(); sc.follow_focus = true; sc.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED; _side.add_child(sc); var mg := MarginContainer.new(); mg.add_theme_constant_override("margin_right", 14); mg.size_flags_horizontal = Control.SIZE_EXPAND_FILL; sc.add_child(mg); var v := VBoxContainer.new(); v.add_theme_constant_override("separation", 12); mg.add_child(v)
	if w == "carros":
		lista_carros(v, hud.s)
	elif w == "config":
		hud.build_settings(v, func(): _which = ""; _open("config"))
	else:
		v.add_child(Style.label("Créditos", 28, Style.TXT, 700))
		v.add_child(Style.para("O carro, a oficina, os sons e as músicas foram criados para este projeto. Os carros são veículos fictícios.", 18, Style.TXT))
		v.add_child(Style.label("Tecnologia", 22, Style.TXT, 600))
		v.add_child(Style.para("Este jogo usa a Godot Engine e a godot-cpp, sob a licença MIT.", 18)); v.add_child(Style.para(Engine.get_license_text(), 14))


static func lista_carros(v: VBoxContainer, s: Session) -> void:
	v.add_child(Style.label("Escolha o carro", 28, Style.TXT, 700))
	v.add_child(Style.para("Cada carro guarda as próprias peças, pintura, desgaste e testes.", 18))
	for id in VehiclePackage.list_ids():
		var c := VehiclePackage.summary(id)
		var here := id == App.vehicle_id
		var box := PanelContainer.new(); box.add_theme_stylebox_override("panel", Style.box(Color("ffffff14") if here else Color("ffffff08"), 4, 0, Style.LINE, 18)); v.add_child(box)
		var h := HBoxContainer.new(); h.add_theme_constant_override("separation", 16); box.add_child(h)
		var t := VBoxContainer.new(); t.size_flags_horizontal = Control.SIZE_EXPAND_FILL; h.add_child(t)
		t.add_child(Style.label(c.name, 24, Style.TXT, 600))
		var cx: String = {"automatic": "automático de %d marchas" % c.gears, "cvt": "CVT", "manual": "manual de %d marchas" % c.gears}.get(c.type, c.type)
		t.add_child(Style.para("%s cv e %s, motor %s%s, %s, %s kg" % [App.num(c.power_cv), App.torque_text(c.torque_nm), App.num(c.litres, 1), " turbo" if c.turbo else "", cx, App.num(c.mass)], 17))
		var b := Style.button("Na oficina" if here else "Escolher", func(): s.close(); App.direto = "visual" if App.modo == "mundo" else ""; App.change_vehicle(id)); b.disabled = here; b.custom_minimum_size = Vector2(130, 44); b.size_flags_vertical = Control.SIZE_SHRINK_CENTER; h.add_child(b)


func voltar() -> void:
	if _which != "":
		_open(_which)


func show_menu(v: bool) -> void:
	visible = v
	if not v and _side:
		_side.queue_free(); _side = null; _which = ""
