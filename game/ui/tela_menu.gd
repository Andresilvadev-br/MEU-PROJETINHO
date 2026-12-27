class_name TelaMenu
extends Control
## Lista à esquerda, painel à direita. É a mesma tela no menu inicial e na pausa da rua.

signal abriu(id: String)        ## "" quando o painel fecha
const LARG := 720.0
var topo := VBoxContainer.new()
var paineis := {}               ## id -> [título, descrição, função que recebe o corpo]
var _which := ""
var _side: Kit.Painel
var _desc := Style.label("", 18, Style.DIM)
var _guia := Kit.Guia.new(null)
var _col := VBoxContainer.new()
var _dtw: Tween


func _init() -> void:
	theme = Style.theme(); set_anchors_preset(Control.PRESET_FULL_RECT); add_to_group("foco")
	var sb := Style.box(Color("ffffff14"), 10); sb.border_width_left = 4; sb.border_color = Style.GREEN; _guia.add_theme_stylebox_override("panel", sb); add_child(_guia)
	_col.set_anchors_preset(Control.PRESET_LEFT_WIDE); _col.offset_left = 92; _col.offset_right = 580; _col.offset_bottom = -60; _col.alignment = BoxContainer.ALIGNMENT_CENTER; _col.add_theme_constant_override("separation", 2); add_child(_col)
	topo.add_theme_constant_override("separation", 0); _col.add_child(topo)


## itens: [texto, ícone, descrição, função ou id de painel]; null abre um espaço.
func lista(itens: Array) -> void:
	var n := 0
	for q in itens:
		if q == null:
			var g := Control.new(); g.custom_minimum_size.y = 18; g.mouse_filter = Control.MOUSE_FILTER_IGNORE; _col.add_child(g); continue
		var b := Button.new(); b.text = q[0]; b.icon = Style.icone(q[1], 28); b.alignment = HORIZONTAL_ALIGNMENT_LEFT; b.custom_minimum_size.y = 58
		b.add_theme_font_size_override("font_size", 27); b.add_theme_constant_override("h_separation", 18); b.add_theme_color_override("font_color", Color("c9d1d3")); b.add_theme_color_override("font_pressed_color", Color.WHITE); b.add_theme_color_override("icon_pressed_color", Color.WHITE)
		var e := Style.margem(StyleBoxEmpty.new(), 20, 8)
		for s in ["normal", "hover", "pressed", "hover_pressed", "disabled", "focus"]: b.add_theme_stylebox_override(s, e)
		b.pressed.connect(func():
			App.sfx("ui_move")
			if q[3] is String: abre(q[3])
			else: q[3].call())
		b.mouse_entered.connect(_marca.bind(b, q[2])); b.focus_entered.connect(_marca.bind(b, q[2]))
		_col.add_child(b); Kit.entra(b, Vector2(-26, 0), 0.03 * n); n += 1
		if n == 1:
			_marca.call_deferred(b, q[2]); _foca.call_deferred(b)
	var g := Control.new(); g.custom_minimum_size.y = 14; g.mouse_filter = Control.MOUSE_FILTER_IGNORE; _col.add_child(g)
	var m := MarginContainer.new(); m.add_theme_constant_override("margin_left", 22); _desc.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART; _desc.custom_minimum_size.y = 50; m.add_child(_desc); _col.add_child(m)


func _foca(b: Button) -> void:
	if b.is_visible_in_tree() and b.get_focus_mode_with_override() == Control.FOCUS_ALL: b.grab_focus()


func _marca(b: Button, d: String) -> void:
	if _guia.segue == b:
		return
	if _guia.segue and is_instance_valid(_guia.segue): _empurra(_guia.segue, 0.0)
	_guia.segue = b; _empurra(b, 8.0)
	if _dtw: _dtw.kill()
	_dtw = create_tween(); _dtw.tween_property(_desc, "modulate:a", 0.0, 0.06); _dtw.tween_callback(func(): _desc.text = d); _dtw.tween_property(_desc, "modulate:a", 1.0, 0.16)


func _empurra(b: Control, x: float) -> void:
	b.offset_transform_enabled = true; b.offset_transform_visual_only = true
	b.create_tween().tween_property(b, "offset_transform_position", Vector2(x, 0), 0.16).set_ease(Tween.EASE_OUT).set_trans(Tween.TRANS_CUBIC)


func abre(id: String) -> void:
	if _side:
		Kit.sai(_side); _side = null
	if id == _which or id == "":
		_which = ""; abriu.emit(""); return
	_which = id
	var q: Array = paineis[id]
	_side = Kit.Painel.new(); _side.add_to_group("foco"); _side.set_anchors_preset(Control.PRESET_RIGHT_WIDE); _side.offset_left = -LARG - 48; _side.offset_top = 48; _side.offset_bottom = -72; _side.offset_right = -48; add_child(_side)
	q[2].call(_side.novo(q[0], q[1])); Kit.entra(_side, Vector2(70, 0)); abriu.emit(id)


## Fecha o painel aberto. Devolve se havia um.
func volta() -> bool:
	if _which == "":
		return false
	App.sfx("ui_move"); abre(""); return true
