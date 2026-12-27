class_name MainMenu
extends CanvasLayer
## Tela inicial: a própria oficina ao fundo, com a câmera passeando.

signal enter(tab: String)
signal mundo
signal pista
var tela := TelaMenu.new()
var hud: Hud
var _carro := Kit.placa(16, 24, 0.80)
var _which: String:
	get: return tela._which


func setup(h: Hud, session: Session) -> void:
	hud = h
	layer = 8
	add_child(tela)
	var g := TextureRect.new(); var gt := GradientTexture2D.new(); var gr := Gradient.new(); gr.set_color(0, Color(.03, .038, .045, .94)); gr.add_point(0.55, Color(.03, .038, .045, .62)); gr.set_color(gr.get_point_count() - 1, Color(.03, .038, .045, 0)); gt.gradient = gr; gt.fill_to = Vector2(1, 0); g.texture = gt; g.set_anchors_preset(Control.PRESET_LEFT_WIDE); g.offset_right = 1040; g.stretch_mode = TextureRect.STRETCH_SCALE; g.mouse_filter = Control.MOUSE_FILTER_IGNORE; tela.add_child(g); tela.move_child(g, 0)
	var t := Style.label("MEU\nPROJETINHO", 92, Color.WHITE, 700); t.add_theme_constant_override("line_spacing", -22); tela.topo.add_child(t)
	tela.topo.add_child(Style.label("Seu carro. Suas regras. Seu projetinho.", 23, Style.YELLOW)); var sp := Control.new(); sp.custom_minimum_size.y = 38; tela.topo.add_child(sp)
	tela.paineis = {
		"carros": ["Trocar de carro", "Cada carro guarda as próprias peças, pintura, desgaste e testes.", func(c): lista_carros(c, hud.s)],
		"config": ["Configurações", "Valem para o jogo todo e são salvas na hora.", func(c): c.add_child(Ajustes.new())],
		"creditos": ["Créditos", "Feito no Brasil, com carros fictícios.", _creditos],
	}
	tela.lista([
		["Mundo Aberto", "mundo", "Dirija por Nova Aurora, com oficina, postos, chuva e noite.", func(): mundo.emit()],
		["Laboratório Automotivo", "dyno", "Troque peças, pinte e meça a potência no dinamômetro.", func(): enter.emit("dyno")],
		["Pista de testes", "pista", "Reta longa com cronômetro de arrancada e de freada.", func(): pista.emit()],
		["Trocar de carro", "carros", "Escolha qual carro fica na oficina.", "carros"],
		null,
		["Configurações", "ajustes", "Imagem, som, ajudas, câmera, controle e teclas.", "config"],
		["Créditos", "creditos", "Quem fez e que ferramentas usou.", "creditos"],
		["Sair", "sair", "Salva tudo e fecha o jogo.", func(): session.close(); App.encerra()],
	])
	_carro.set_anchors_preset(Control.PRESET_BOTTOM_RIGHT); _carro.grow_horizontal = Control.GROW_DIRECTION_BEGIN; _carro.grow_vertical = Control.GROW_DIRECTION_BEGIN; _carro.offset_right = -48; _carro.offset_bottom = -72; _carro.custom_minimum_size.x = 430; _carro.mouse_filter = Control.MOUSE_FILTER_IGNORE; tela.add_child(_carro)
	tela.abriu.connect(func(id): var tw := _carro.create_tween(); tw.tween_property(_carro, "modulate:a", 1.0 if id == "" else 0.0, 0.16))
	var l := Kit.Legenda.new([["A", "Enter", "Escolher"], ["B", "Esc", "Voltar"]]); l.set_anchors_preset(Control.PRESET_BOTTOM_LEFT); l.grow_vertical = Control.GROW_DIRECTION_BEGIN; l.offset_left = 112; l.offset_bottom = -30; tela.add_child(l)
	var ve := Style.label("versão %s" % ProjectSettings.get_setting("application/config/version"), 16, Style.DIM); ve.set_anchors_preset(Control.PRESET_BOTTOM_LEFT); ve.grow_vertical = Control.GROW_DIRECTION_BEGIN; ve.offset_left = 400; ve.offset_bottom = -32; tela.add_child(ve)
	var up := PainelAtualizacao.new(); tela.add_child(up); up.setup(App.atualizador)
	refresh(session)


func refresh(se: Session) -> void:
	for c in _carro.get_children():
		_carro.remove_child(c); c.queue_free()
	var h: Array = se.state.history
	var st := PartsCatalog.stage_of(se.pkg, se.build); var q := VehiclePackage.summary(se.pkg.id)
	var v := VBoxContainer.new(); v.add_theme_constant_override("separation", 14); v.mouse_filter = Control.MOUSE_FILTER_IGNORE; _carro.add_child(v)
	var t := VBoxContainer.new(); t.add_theme_constant_override("separation", 0); t.mouse_filter = Control.MOUSE_FILTER_IGNORE; v.add_child(t)
	t.add_child(Style.label(se.pkg.manifest.display_name, 26, Style.TXT, 700)); t.add_child(Style.label("Preparação personalizada" if st == "custom" else "Preparação: %s" % PartsCatalog.data().stages[st].name, 17, Style.GREEN if st != "stock" else Style.DIM))
	var cv: float = q.power_cv if h.is_empty() else h[0].peak.power_cv; var nm: float = q.torque_nm if h.is_empty() else h[0].peak.torque_nm
	v.add_child(Kit.Medidor.new("Potência de fábrica" if h.is_empty() else "Potência medida", "%s cv" % App.num(cv), cv / 350.0, Style.GREEN, 0.3)); v.add_child(Kit.Medidor.new("Torque", App.torque_text(nm), nm / 520.0, Style.GREEN, 0.38)); v.add_child(Kit.Medidor.new("Peso", "%s kg" % App.num(se.resolved.chassis.mass), se.resolved.chassis.mass / 2000.0, Style.YELLOW, 0.46))


func _open(w: String) -> void:
	for p in tela.get_children():
		if p is PainelAtualizacao and p.a.estado != Atualizador.BAIXANDO:
			p._fecha()
	tela.abre(w)


static func _creditos(c: Kit.Corpo) -> void:
	c.titulo("O jogo"); c.para("O carro, a oficina, os sons e as músicas foram criados para este projeto. Os carros são veículos fictícios.", 18, Style.TXT)
	c.titulo("Tecnologia"); c.para("Este jogo usa a Godot Engine, a godot-cpp e a C++/WinRT, da Microsoft, sob a licença MIT.", 18); c.para(Engine.get_license_text(), 14)


static func lista_carros(c: Kit.Corpo, s: Session) -> void:
	var n := 0
	for id in VehiclePackage.list_ids():
		var q := VehiclePackage.summary(id); var here := id == App.vehicle_id
		var v := c.cartao()
		if here: (v.get_parent().get_theme_stylebox("panel") as StyleBoxFlat).set_border_width_all(2); (v.get_parent().get_theme_stylebox("panel") as StyleBoxFlat).border_color = Style.GREEN
		var foto := "res://vehicles/%s/capa.webp" % id
		if ResourceLoader.exists(foto): v.add_child(Kit.Foto.new(load(foto), 210))
		var h := HBoxContainer.new(); h.add_theme_constant_override("separation", 16); v.add_child(h)
		var t := VBoxContainer.new(); t.add_theme_constant_override("separation", 0); t.size_flags_horizontal = Control.SIZE_EXPAND_FILL; h.add_child(t)
		t.add_child(Style.label(q.name, 23, Style.TXT, 600))
		var cx: String = {"automatic": "automático de %d marchas" % q.gears, "cvt": "CVT", "manual": "manual de %d marchas" % q.gears}.get(q.type, q.type)
		t.add_child(Style.para("%s%s, %s" % [App.num(q.litres, 1), " turbo" if q.turbo else "", cx], 17))
		var b := Style.button("Na oficina" if here else "Escolher", func(): s.close(); App.direto = "visual" if App.modo == "mundo" else ""; App.change_vehicle(id)); b.disabled = here; b.custom_minimum_size = Vector2(130, 44); b.size_flags_vertical = Control.SIZE_SHRINK_CENTER; h.add_child(b)
		var m := HBoxContainer.new(); m.add_theme_constant_override("separation", 22); v.add_child(m); var e := 0.15 + n * 0.06; n += 1
		m.add_child(Kit.Medidor.new("Potência", "%s cv" % App.num(q.power_cv), q.power_cv / 260.0, Style.GREEN, e)); m.add_child(Kit.Medidor.new("Torque", App.torque_text(q.torque_nm), q.torque_nm / 400.0, Style.GREEN, e + .05)); m.add_child(Kit.Medidor.new("Peso", "%s kg" % App.num(q.mass), q.mass / 2000.0, Style.YELLOW, e + .1))


func voltar() -> void:
	tela.volta()


func show_menu(v: bool) -> void:
	visible = v
	if not v and _which != "":
		tela.abre("")
