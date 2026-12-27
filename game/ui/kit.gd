class_name Kit
extends RefCounted
## Peças animadas de que todos os menus são feitos: vidro, painel com cabeçalho, seleção que desliza, chave, régua e rolagem macia.

const T_ABRE := 0.26
static var _vidros := {}


# ---------- vidro: o cenário aparece desfocado por trás do painel
static func vidro(tinta := 0.84) -> ShaderMaterial:
	if not _vidros.has(tinta):
		var s := Shader.new()
		s.code = """shader_type canvas_item;
uniform sampler2D tela : hint_screen_texture, repeat_disable, filter_linear_mipmap;
uniform float tinta = 0.84;
void fragment() {
	vec4 c = COLOR; vec3 s = vec3(0.0); vec2 p = SCREEN_PIXEL_SIZE * 13.0;
	for (int i = 0; i < 8; i++) { float a = float(i) * 0.7854; s += textureLod(tela, SCREEN_UV + vec2(cos(a), sin(a)) * p * (i % 2 == 0 ? 1.0 : 0.5), 3.6).rgb; }
	COLOR = vec4(mix(s / 8.0, c.rgb, tinta), c.a);
}"""
		var m := ShaderMaterial.new(); m.shader = s; m.set_shader_parameter("tinta", tinta); _vidros[tinta] = m
	return _vidros[tinta]


## Painel de vidro com cantos redondos.
static func placa(raio := 14, pad := 0, tinta := 0.84) -> PanelContainer:
	var p := PanelContainer.new(); p.add_theme_stylebox_override("panel", Style.box(Style.PANEL, raio, 1, Style.LINE, pad)); p.material = vidro(tinta)
	return p


# ---------- movimento
## Aparece deslizando sem mexer no lugar que o container deu.
static func entra(c: Control, de := Vector2(0, 18), espera := 0.0, tempo := T_ABRE) -> void:
	c.offset_transform_enabled = true; c.offset_transform_visual_only = true; c.offset_transform_position = de; c.modulate.a = 0.0
	var t := c.create_tween().set_parallel().set_ease(Tween.EASE_OUT).set_trans(Tween.TRANS_CUBIC)
	t.tween_property(c, "offset_transform_position", Vector2.ZERO, tempo).set_delay(espera); t.tween_property(c, "modulate:a", 1.0, tempo * 0.8).set_delay(espera)


static func sai(c: Control, para := Vector2(24, 0), tempo := 0.15) -> void:
	c.offset_transform_enabled = true; c.offset_transform_visual_only = true; c.mouse_filter = Control.MOUSE_FILTER_IGNORE; c.remove_from_group("foco"); c.focus_behavior_recursive = Control.FOCUS_BEHAVIOR_DISABLED; c.mouse_behavior_recursive = Control.MOUSE_BEHAVIOR_DISABLED
	var t := c.create_tween().set_parallel().set_ease(Tween.EASE_IN).set_trans(Tween.TRANS_QUAD)
	t.tween_property(c, "offset_transform_position", para, tempo); t.tween_property(c, "modulate:a", 0.0, tempo)
	t.chain().tween_callback(c.queue_free)


## Rolagem com inércia curta, que acompanha o foco do controle e desbota nas pontas em vez de cortar o texto.
class Rolagem extends ScrollContainer:
	var _alvo := -1.0
	var _tw: Tween
	var _sombra := Control.new()

	func _init() -> void:
		horizontal_scroll_mode = SCROLL_MODE_DISABLED; size_flags_vertical = SIZE_EXPAND_FILL; size_flags_horizontal = SIZE_EXPAND_FILL
		_sombra.mouse_filter = MOUSE_FILTER_IGNORE; _sombra.draw.connect(_desenha); _sombra.top_level = false
		add_child(_sombra, false, INTERNAL_MODE_BACK)

	func _ready() -> void:
		get_viewport().gui_focus_changed.connect(_foco); sort_children.connect(_poe); get_v_scroll_bar().value_changed.connect(func(_v): _sombra.queue_redraw()); get_v_scroll_bar().changed.connect(_sombra.queue_redraw)

	func _poe() -> void:
		_sombra.position = Vector2.ZERO; _sombra.size = size

	func _desenha() -> void:
		var b := get_v_scroll_bar(); var w := size.x - 12.0; var h := 34.0; var c := Style.PANEL
		for q in [[minf(b.value / 40.0, 1.0), 0.0, h], [minf((b.max_value - b.page - b.value) / 40.0, 1.0), size.y, size.y - h]]:
			if q[0] > 0.01:
				var a := Color(c, 0.96 * q[0]); var z := Color(c, 0.0)
				_sombra.draw_polygon(PackedVector2Array([Vector2(0, q[1]), Vector2(w, q[1]), Vector2(w, q[2]), Vector2(0, q[2])]), PackedColorArray([a, a, z, z]))

	func _gui_input(e: InputEvent) -> void:
		if e is InputEventMouseButton and e.pressed and e.button_index in [MOUSE_BUTTON_WHEEL_UP, MOUSE_BUTTON_WHEEL_DOWN]:
			vai((_alvo if _alvo >= 0.0 else float(scroll_vertical)) + (110.0 if e.button_index == MOUSE_BUTTON_WHEEL_DOWN else -110.0) * maxf(e.factor, 1.0)); accept_event()

	func vai(y: float) -> void:
		var b := get_v_scroll_bar(); _alvo = clampf(y, 0.0, maxf(b.max_value - b.page, 0.0))
		if _tw: _tw.kill()
		_tw = create_tween(); _tw.tween_property(self, "scroll_vertical", int(_alvo), 0.20).set_ease(Tween.EASE_OUT).set_trans(Tween.TRANS_CUBIC); _tw.tween_callback(func(): _alvo = -1.0)

	func _foco(c: Control) -> void:
		if not is_ancestor_of(c) or not App.controle.em_uso and not Input.is_action_pressed("ui_focus_next") and not Input.is_anything_pressed(): return
		var r := c.get_global_rect(); var g := get_global_rect(); var f := 70.0
		if r.size.y + f * 2.0 > g.size.y: return
		if r.position.y < g.position.y + f: vai(scroll_vertical + r.position.y - g.position.y - f)
		elif r.end.y > g.end.y - f: vai(scroll_vertical + r.end.y - g.end.y + f)


## Painel com título fixo e conteúdo que rola.
class Painel extends PanelContainer:
	var titulo := Style.label("", 28, Style.TXT, 700)
	var sub := Style.label("", 17, Style.DIM)
	var direita := HBoxContainer.new()      ## botões ao lado do título
	var rolagem: Rolagem
	var corpo: Corpo
	var piso := 0.0                         ## distância mínima até embaixo; o painel encolhe quando o conteúdo é curto
	var _cab: MarginContainer
	var _alt := 0.0
	var _atw: Tween
	var _v := VBoxContainer.new()

	func _init() -> void:
		add_theme_stylebox_override("panel", Style.box(Style.PANEL, 16, 1, Style.LINE, 0)); material = Kit.vidro()
		_v.add_theme_constant_override("separation", 0); add_child(_v)
		var m := MarginContainer.new()
		for q in [["left", 28], ["right", 24], ["top", 22], ["bottom", 14]]: m.add_theme_constant_override("margin_" + q[0], q[1])
		var h := HBoxContainer.new(); var t := VBoxContainer.new(); t.add_theme_constant_override("separation", 0); t.size_flags_horizontal = SIZE_EXPAND_FILL
		titulo.clip_text = true; titulo.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS; sub.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		t.add_child(titulo); t.add_child(sub); h.add_child(t); h.add_child(direita); m.add_child(h); _v.add_child(m); _cab = m
		ready.connect(func(): piso = offset_bottom; get_parent_control().resized.connect(_mede))

	## Esvazia o painel. Com "mesmo", guarda a altura da rolagem e não anima.
	func novo(t: String, s := "", mesmo := false) -> Corpo:
		titulo.text = t; sub.text = s; sub.visible = s != ""
		for c in direita.get_children(): direita.remove_child(c); c.queue_free()
		var y := rolagem.scroll_vertical if rolagem and mesmo else 0
		if rolagem == null:
			var m := MarginContainer.new(); m.size_flags_vertical = SIZE_EXPAND_FILL
			for q in [["left", 20], ["right", 8], ["top", 0], ["bottom", 14]]: m.add_theme_constant_override("margin_" + q[0], q[1])
			rolagem = Rolagem.new(); m.add_child(rolagem); _v.add_child(m)
		for c in rolagem.get_children(): rolagem.remove_child(c); c.queue_free()
		var mg := MarginContainer.new(); mg.add_theme_constant_override("margin_right", 14); mg.add_theme_constant_override("margin_bottom", 8); mg.size_flags_horizontal = SIZE_EXPAND_FILL; rolagem.add_child(mg)
		corpo = Corpo.new(); corpo.anima = not mesmo; mg.add_child(corpo); corpo.minimum_size_changed.connect(_mede, CONNECT_DEFERRED); _mede.call_deferred()
		if mesmo: _volta(y)
		else: rolagem.scroll_vertical = 0
		return corpo

	func _mede() -> void:
		if not is_inside_tree() or corpo == null or anchor_bottom < 1.0: return
		var livre := get_parent_control().size.y - offset_top + piso
		var h := minf(_cab.get_combined_minimum_size().y + corpo.get_combined_minimum_size().y + 26.0, livre); var alvo := piso - (livre - h)
		if absf(alvo - _alt) < 1.0 and _atw: return
		_alt = alvo
		if _atw: _atw.kill()
		if not is_visible_in_tree() or modulate.a < 0.5 and offset_transform_position.x > 40.0: offset_bottom = alvo; _atw = null; return      # ainda entrando: já nasce do tamanho certo
		_atw = create_tween(); _atw.tween_property(self, "offset_bottom", alvo, 0.2).set_ease(Tween.EASE_OUT).set_trans(Tween.TRANS_CUBIC)

	func _volta(y: int) -> void:
		rolagem.scroll_vertical = y
		await get_tree().process_frame
		if is_instance_valid(rolagem): rolagem.scroll_vertical = y


## Coluna de cartões. titulo() abre um cartão; o que vem depois entra nele.
class Corpo extends VBoxContainer:
	var anima := true
	var alvo: VBoxContainer
	var _n := 0

	func _init() -> void:
		add_theme_constant_override("separation", 12); size_flags_horizontal = SIZE_EXPAND_FILL

	func cartao() -> VBoxContainer:
		var p := PanelContainer.new(); p.add_theme_stylebox_override("panel", Style.margem(Style.box(Style.CARTAO, 12), 18, 16)); p.mouse_filter = MOUSE_FILTER_PASS
		alvo = VBoxContainer.new(); alvo.add_theme_constant_override("separation", 10); p.add_child(alvo); add_child(p)
		if anima: Kit.entra(p, Vector2(0, 22), minf(_n * 0.035, 0.25)); _n += 1
		return alvo

	func poe(c: Control) -> void:
		if alvo == null: cartao()
		alvo.add_child(c)

	func titulo(t: String) -> void:
		cartao(); alvo.add_child(Style.label(t, 21, Style.TXT, 600))

	func rotulo(t: String) -> void:
		poe(Style.label(t, 17, Style.DIM))

	func para(t: String, tam := 16, cor := Style.DIM) -> void:
		poe(Style.para(t, tam, cor))

	func escolha(ops: Array, v: Variant, cb: Callable, folga := 15.0) -> void:
		poe(Escolha.new(ops, v, cb, folga))

	func chave(nome: String, v: bool, cb: Callable) -> void:
		poe(Chave.new(nome, v, cb))

	func regua(nome: String, lo: float, hi: float, passo: float, v: float, fmt: Callable, cb: Callable, vivo := true) -> HSlider:
		var r := Regua.new(nome, lo, hi, passo, v, fmt, cb, vivo); poe(r)
		return r.sl

	func kv(k: String, v: String, cor := Style.TXT) -> Label:
		var h := HBoxContainer.new(); h.add_theme_constant_override("separation", 14); var a := Style.label(k, 18, Style.DIM); a.size_flags_horizontal = SIZE_EXPAND_FILL; a.clip_text = true; a.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS; var b := Style.label(v, 18, cor, 600); h.add_child(a); h.add_child(b); poe(h)
		return b

	func linha(itens: Array) -> HFlowContainer:
		var h := HFlowContainer.new(); h.add_theme_constant_override("h_separation", 8); h.add_theme_constant_override("v_separation", 8)
		for i in itens: h.add_child(i)
		poe(h)
		return h


## Opções lado a lado com um fundo verde que desliza até a escolhida.
class Escolha extends HFlowContainer:
	static var _antes := {}
	var _r := Rect2()
	var _b: Button
	var _k: int
	var _tw: Tween
	var _sb := Style.box(Style.GREEN, 8)
	var _chip := Style.box(Color("ffffff10"), 8)

	func _init(ops: Array, valor: Variant, cb: Callable, folga := 15.0) -> void:
		add_theme_constant_override("h_separation", 6); add_theme_constant_override("v_separation", 6); mouse_filter = MOUSE_FILTER_PASS
		_k = str(ops).hash()
		for o in ops:
			var b := Button.new(); b.text = o[1]; b.toggle_mode = true
			if o.size() > 2: b.icon = Style.icone(o[2], 20)
			var e := Style.margem(StyleBoxEmpty.new(), folga, 9)
			for s in ["normal", "hover", "pressed", "hover_pressed", "disabled"]: b.add_theme_stylebox_override(s, e)
			b.set_pressed_no_signal(o[0] == valor); add_child(b)
			if o[0] == valor: _b = b
			b.pressed.connect(func():
				App.sfx("ui_move")
				for q in get_children(): q.set_pressed_no_signal(q == b)
				_vai(b); cb.call(o[0]))
			for s in [b.mouse_entered, b.mouse_exited, b.focus_entered]: s.connect(queue_redraw)
		sort_children.connect(_chega, CONNECT_DEFERRED)

	func _chega() -> void:
		if _b == null or not is_inside_tree(): return
		if _r.size == Vector2.ZERO:
			var de: Variant = _antes.get(_k)
			if de is Rect2 and de.end.x <= size.x + 2.0: _r = de; _vai(_b)
			else: _guarda(_b.get_rect())
		elif _tw == null or not _tw.is_running(): _guarda(_b.get_rect())

	func _vai(b: Button) -> void:
		_b = b
		if _r.size == Vector2.ZERO: _r = b.get_rect()
		if _tw: _tw.kill()
		_tw = create_tween(); _tw.tween_method(_guarda, _r, b.get_rect(), 0.20).set_ease(Tween.EASE_OUT).set_trans(Tween.TRANS_CUBIC)

	func _guarda(r: Rect2) -> void:
		_r = r; _antes[_k] = r; queue_redraw()

	func _draw() -> void:
		for b: Button in get_children():
			_chip.bg_color = Color("ffffff26") if b.is_hovered() and not b.disabled else Color("ffffff10")
			draw_style_box(_chip, b.get_rect())
		if _b and _r.size != Vector2.ZERO: draw_style_box(_sb, _r)


## Liga e desliga: a linha inteira é clicável e a bolinha corre.
class Chave extends Button:
	var _x := 0.0
	var _tr := Style.box(Style.GREEN, 12)
	var _bl := Style.box(Color.WHITE, 9)

	func _init(nome: String, v: bool, cb: Callable) -> void:
		text = nome; toggle_mode = true; alignment = HORIZONTAL_ALIGNMENT_LEFT; size_flags_horizontal = SIZE_EXPAND_FILL; set_pressed_no_signal(v); _x = 1.0 if v else 0.0
		add_theme_font_size_override("font_size", 18); clip_text = true; text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
		Style.vivo(self, {"n": Color("ffffff00"), "h": Color("ffffff12"), "p": Color("ffffff00")}, 0, 10)
		var fu: StyleBoxFlat = get_theme_stylebox("normal"); fu.content_margin_right = 64; fu.expand_margin_left = 10; fu.expand_margin_right = 10
		var fo := Style.foco(); fo.expand_margin_left = 12; fo.expand_margin_right = 12; add_theme_stylebox_override("focus", fo)
		for k in ["font_pressed_color", "font_hover_pressed_color"]: add_theme_color_override(k, Style.TXT)
		toggled.connect(func(x: bool):
			App.sfx("ui_move"); var t := create_tween(); t.tween_method(func(k: float): _x = k; queue_redraw(), _x, 1.0 if x else 0.0, 0.16).set_ease(Tween.EASE_OUT).set_trans(Tween.TRANS_CUBIC); cb.call(x))

	func _draw() -> void:
		var o := Vector2(size.x - 46, size.y * 0.5 - 12)
		_tr.bg_color = Color("4a545c").lerp(Style.GREEN, _x); draw_style_box(_tr, Rect2(o, Vector2(46, 24))); draw_style_box(_bl, Rect2(o + Vector2(3 + 22 * _x, 3), Vector2(18, 18)))


## Nome, régua e valor na mesma linha, que acende quando está em uso.
class Regua extends PanelContainer:
	var sl := HSlider.new()
	var _f := Style.margem(Style.box(Color("ffffff00"), 9), 0, 8)

	func _init(nome: String, lo: float, hi: float, passo: float, v: float, fmt: Callable, cb: Callable, vivo: bool) -> void:
		_f.expand_margin_left = 10; _f.expand_margin_right = 10; add_theme_stylebox_override("panel", _f); mouse_filter = MOUSE_FILTER_PASS
		var h := HBoxContainer.new(); h.add_theme_constant_override("separation", 14); add_child(h)
		var a := Style.label(nome, 18); a.custom_minimum_size.x = 252; a.clip_text = true; a.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS; a.tooltip_text = nome; a.mouse_filter = MOUSE_FILTER_PASS
		sl.min_value = lo; sl.max_value = hi; sl.step = passo; sl.value = v; sl.scrollable = false; sl.size_flags_horizontal = SIZE_EXPAND_FILL; sl.size_flags_vertical = SIZE_SHRINK_CENTER; sl.custom_minimum_size.y = 26
		var b := Style.label(fmt.call(v), 18, Style.TXT, 600); b.custom_minimum_size.x = 78; b.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
		sl.value_changed.connect(func(x: float):
			b.text = fmt.call(x)
			if vivo: cb.call(x))
		if not vivo:
			sl.drag_ended.connect(func(_c): cb.call(sl.value))
			sl.value_changed.connect(func(x: float): if App.controle.em_uso: cb.call(x))
		for q in [[sl.focus_entered, 1], [sl.mouse_entered, 1], [mouse_entered, 1], [sl.focus_exited, 0], [mouse_exited, 0]]: q[0].connect(_acende.bind(q[1] == 1))
		h.add_child(a); h.add_child(sl); h.add_child(b)

	func _acende(v: bool) -> void:
		v = v or sl.has_focus() and App.controle.em_uso
		create_tween().tween_property(_f, "bg_color", Color("ffffff14") if v else Color("ffffff00"), 0.12)


## Barra fina com nome e valor, que cresce ao aparecer.
class Medidor extends VBoxContainer:
	func _init(nome: String, valor: String, k: float, cor := Style.GREEN, espera := 0.0) -> void:
		add_theme_constant_override("separation", 4); size_flags_horizontal = SIZE_EXPAND_FILL; mouse_filter = MOUSE_FILTER_IGNORE
		var h := HBoxContainer.new(); h.mouse_filter = MOUSE_FILTER_IGNORE; var a := Style.label(nome, 15, Style.DIM); a.size_flags_horizontal = SIZE_EXPAND_FILL; h.add_child(a); h.add_child(Style.label(valor, 17, Style.TXT, 600)); add_child(h)
		var p := ProgressBar.new(); p.show_percentage = false; p.custom_minimum_size.y = 5; p.max_value = 1.0; p.step = 0.001; p.mouse_filter = MOUSE_FILTER_IGNORE; p.add_theme_stylebox_override("fill", Style.box(cor, 3)); add_child(p)
		ready.connect(func(): p.create_tween().tween_property(p, "value", clampf(k, 0.0, 1.0), 0.6).set_delay(espera).set_ease(Tween.EASE_OUT).set_trans(Tween.TRANS_CUBIC))


## Botões que valem na tela atual, no nome certo para teclado ou controle.
class Legenda extends HBoxContainer:
	var _l: Array
	var _pad := false

	func _init(l: Array) -> void:           # [[nome no controle, nome no teclado, o que faz]]
		_l = l; add_theme_constant_override("separation", 8); mouse_filter = MOUSE_FILTER_IGNORE

	func _ready() -> void:
		_monta()

	func _process(_d: float) -> void:
		if App.controle.em_uso != _pad: _monta()

	func _monta() -> void:
		_pad = App.controle.em_uso
		for c in get_children(): remove_child(c); c.queue_free()
		for q in _l:
			var t: String = q[0] if _pad else q[1]
			if t == "": continue
			var g := Style.label(t, 15, Style.TXT, 600); g.add_theme_stylebox_override("normal", Style.margem(Style.box(Color("ffffff1c"), 6), 9, 3)); g.size_flags_vertical = SIZE_SHRINK_CENTER; add_child(g)
			var d := Style.label(q[2], 16, Style.DIM); d.size_flags_vertical = SIZE_SHRINK_CENTER; add_child(d)
			var e := Control.new(); e.custom_minimum_size.x = 10; e.mouse_filter = MOUSE_FILTER_IGNORE; add_child(e)


## Aviso curto que entra deslizando. Devolve sem fazer nada se o mesmo já está na tela.
static func aviso(pilha: VBoxContainer, t: String, tipo := "info", maximo := 3) -> void:
	if t == "":
		return
	for c in pilha.get_children():
		if c.get_meta("t", "") == t:
			return
	while pilha.get_child_count() >= maximo:
		var o := pilha.get_child(0); pilha.remove_child(o); o.queue_free()
	var cor: Color = {"erro": Style.RED, "aviso": Style.YELLOW, "ok": Style.GREEN}.get(tipo, Style.BLUE)
	var p := placa(12); p.material = null; (p.get_theme_stylebox("panel") as StyleBoxFlat).set_content_margin_all(14); p.set_meta("t", t); p.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var h := HBoxContainer.new(); h.add_theme_constant_override("separation", 12); h.mouse_filter = Control.MOUSE_FILTER_IGNORE; p.add_child(h)
	var i := TextureRect.new(); i.texture = Style.icone({"ok": "certo", "aviso": "aviso", "erro": "erro"}.get(tipo, "info"), 24); i.modulate = cor; i.stretch_mode = TextureRect.STRETCH_KEEP_CENTERED; i.size_flags_vertical = Control.SIZE_SHRINK_CENTER; h.add_child(i)
	var l := Style.para(t, 18, Style.TXT); l.custom_minimum_size.x = 380; h.add_child(l); pilha.add_child(p)
	entra(p, Vector2(0, -16), 0.0, 0.22)
	var tw := p.create_tween(); tw.tween_interval(6.0 if tipo == "erro" else 3.8); tw.tween_property(p, "modulate:a", 0.0, 0.3); tw.tween_callback(p.queue_free)


## Tela de espera única do jogo: escurece ao sair de uma cena e clareia quando a outra está pronta.
class Cortina extends CanvasLayer:
	const DICAS := ["O óleo frio protege menos: espere passar de 60 °C antes de acelerar fundo.", "Peça nova só mostra o que vale no dinamômetro. Meça antes e depois.", "Pneu mais largo segura mais, e também pesa mais.", "Etanol aguenta mais pressão de turbo do que gasolina, mas gasta mais.", "Pressão demais com mistura pobre quebra pistão de verdade.", "Parado na oficina do mapa você entra com o carro que estiver dirigindo."]
	var f := ColorRect.new()
	var _t := Style.label("", 20, Style.DIM)
	var _d := Style.label("", 18, Style.DIM)
	var _b := Control.new()
	var _k := 0.0
	var _tw: Tween

	func _init() -> void:
		layer = 100; process_mode = Node.PROCESS_MODE_ALWAYS; visible = false
		f.color = Style.BG; f.set_anchors_preset(Control.PRESET_FULL_RECT); f.theme = Style.theme(); add_child(f)
		var v := VBoxContainer.new(); v.set_anchors_preset(Control.PRESET_CENTER); v.grow_horizontal = Control.GROW_DIRECTION_BOTH; v.grow_vertical = Control.GROW_DIRECTION_BOTH; v.add_theme_constant_override("separation", 14); f.add_child(v)
		var n := Style.label("MEU PROJETINHO", 54, Style.TXT, 700); n.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; v.add_child(n)
		_b.custom_minimum_size = Vector2(420, 4); _b.draw.connect(func():
			_b.draw_style_box(Style.box(Color("ffffff14"), 2), Rect2(Vector2.ZERO, _b.size)); var w := _b.size.x * 0.28; var x := (_b.size.x + w) * fposmod(_k, 1.0) - w; _b.draw_style_box(Style.box(Style.GREEN, 2), Rect2(maxf(x, 0.0), 0, minf(x + w, _b.size.x) - maxf(x, 0.0), _b.size.y))); v.add_child(_b)
		_t.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; v.add_child(_t)
		_d.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; _d.set_anchors_preset(Control.PRESET_BOTTOM_WIDE); _d.offset_top = -90; _d.offset_bottom = -50; f.add_child(_d)

	func _process(dt: float) -> void:
		if visible: _k += minf(dt, 0.05) * 0.8; _b.queue_redraw()

	func mostra(t: String, tempo := 0.0) -> void:
		if _tw: _tw.kill()
		if not visible: _d.text = DICAS.pick_random(); f.modulate.a = 0.0
		_t.text = t; visible = true; f.mouse_filter = Control.MOUSE_FILTER_STOP
		if tempo <= 0.0: f.modulate.a = 1.0; return
		_tw = create_tween(); _tw.tween_property(f, "modulate:a", 1.0, tempo); await _tw.finished

	func falha(t: String) -> void:
		mostra(t); _b.visible = false; _d.text = ""

	func some() -> void:
		if not visible: return
		f.mouse_filter = Control.MOUSE_FILTER_IGNORE
		if _tw: _tw.kill()
		_tw = create_tween(); _tw.tween_property(f, "modulate:a", 0.0, 0.35).set_ease(Tween.EASE_IN_OUT); _tw.tween_callback(func(): visible = false)


## Realce que corre atrás do item escolhido: faixa atrás dele ou traço embaixo.
class Guia extends Panel:
	var segue: Control
	var embaixo := false
	var _novo := true

	func _init(sb: StyleBox, baixo := false) -> void:
		embaixo = baixo; mouse_filter = MOUSE_FILTER_IGNORE
		if sb: add_theme_stylebox_override("panel", sb)

	func _process(dt: float) -> void:
		var v := segue != null and is_instance_valid(segue) and segue.is_visible_in_tree()
		self_modulate.a = move_toward(self_modulate.a, 1.0 if v else 0.0, dt * 8.0)
		if not v:
			_novo = self_modulate.a <= 0.0; return
		var r := segue.get_global_rect()
		if embaixo: r = Rect2(r.position.x + 12, r.end.y - 3, r.size.x - 24, 3)
		var k := 1.0 if _novo else 1.0 - exp(-dt * 20.0)
		global_position = global_position.lerp(r.position, k); size = size.lerp(r.size, k); _novo = false


## Foto de cantos redondos, com a parte de baixo escurecendo para o texto.
class Foto extends TextureRect:
	static var _sh: Shader

	func _init(t: Texture2D, altura: float) -> void:
		texture = t; expand_mode = EXPAND_IGNORE_SIZE; stretch_mode = STRETCH_KEEP_ASPECT_COVERED; custom_minimum_size.y = altura; size_flags_horizontal = SIZE_EXPAND_FILL; mouse_filter = MOUSE_FILTER_IGNORE
		if _sh == null:
			_sh = Shader.new(); _sh.code = """shader_type canvas_item;
uniform vec2 tam = vec2(100.0); varying vec2 px;
void vertex() { px = VERTEX; }
void fragment() { vec2 q = abs(px - tam * 0.5) - tam * 0.5 + 10.0; float d = length(max(q, 0.0)) - 10.0; COLOR.rgb *= 1.0 - 0.55 * smoothstep(0.55, 1.0, px.y / tam.y); COLOR.a *= clamp(0.5 - d, 0.0, 1.0); }"""
		var m := ShaderMaterial.new(); m.shader = _sh; material = m
		resized.connect(func(): m.set_shader_parameter("tam", size))
