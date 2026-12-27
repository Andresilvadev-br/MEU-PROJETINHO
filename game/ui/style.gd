class_name Style
extends RefCounted
## Identidade visual: grafite de oficina, verde e amarelo como sinalização, números em DIN condensada.

const BG := Color("0e1012")
const PANEL := Color("15181bf2")
const PANEL2 := Color("1e2226")
const LINE := Color("33393f")
const TXT := Color("eef0ee")
const DIM := Color("9aa3a8")
const GREEN := Color("1fbf6b")
const YELLOW := Color("ffc21a")
const RED := Color("ff4a3d")
const BLUE := Color("53a7ff")
static var _f := {}


static func font(weight := 400, stretch := 100) -> Font:
	var k := weight * 1000 + stretch
	if not _f.has(k):
		var s := SystemFont.new()
		s.font_names = PackedStringArray(["Bahnschrift", "DIN Alternate", "Segoe UI", "Noto Sans", "Arial"])
		s.font_weight = weight
		s.font_stretch = stretch
		s.multichannel_signed_distance_field = false
		s.subpixel_positioning = TextServer.SUBPIXEL_POSITIONING_AUTO
		_f[k] = s
	return _f[k]


static func box(col: Color, radius := 4, border := 0, bcol := LINE, pad := 0) -> StyleBoxFlat:
	var b := StyleBoxFlat.new()
	b.bg_color = col
	b.set_corner_radius_all(radius)
	b.set_border_width_all(border)
	b.border_color = bcol
	b.set_content_margin_all(pad)
	b.anti_aliasing = true
	return b


## Chave liga/desliga desenhada em código: apagada também precisa aparecer no fundo escuro.
static func _switch(on: bool) -> ImageTexture:
	var im := Image.create(52, 28, false, Image.FORMAT_RGBA8)
	var c := GREEN if on else Color("4a5259")
	for y in 28:
		for x in 52:
			var p := Vector2(x + 0.5, y + 0.5)
			var track := clampf(12.5 - p.distance_to(Vector2(clampf(p.x, 14.0, 38.0), 14.0)), 0.0, 1.0)
			var knob := clampf(9.5 - p.distance_to(Vector2(38.0 if on else 14.0, 14.0)), 0.0, 1.0)
			im.set_pixel(x, y, Color(c.lerp(Color.WHITE, knob), track))
	return ImageTexture.create_from_image(im)


static func theme() -> Theme:
	var t := Theme.new()
	t.default_font = font()
	t.default_font_size = 19
	t.set_color("font_color", "Label", TXT)
	for c in ["Button", "OptionButton"]:
		var n := box(PANEL2, 4, 0, LINE, 0)
		n.content_margin_left = 16; n.content_margin_right = 16; n.content_margin_top = 9; n.content_margin_bottom = 9
		var h := n.duplicate(); h.bg_color = Color("2a3036")
		var p := n.duplicate(); p.bg_color = GREEN
		var d := n.duplicate(); d.bg_color = Color("1a1d2080")
		var f := n.duplicate(); f.draw_center = false; f.set_border_width_all(2); f.border_color = YELLOW
		t.set_stylebox("normal", c, n); t.set_stylebox("hover", c, h); t.set_stylebox("pressed", c, p); t.set_stylebox("disabled", c, d); t.set_stylebox("focus", c, f); t.set_stylebox("hover_pressed", c, p)
		t.set_color("font_color", c, TXT); t.set_color("font_hover_color", c, Color.WHITE); t.set_color("font_pressed_color", c, Color("06140c")); t.set_color("font_hover_pressed_color", c, Color("06140c")); t.set_color("font_disabled_color", c, Color("6a7278")); t.set_color("font_focus_color", c, Color.WHITE)
	t.set_stylebox("panel", "PanelContainer", box(PANEL, 6, 0, LINE, 18))
	t.set_stylebox("panel", "PopupMenu", box(PANEL2, 4, 1, LINE, 6))
	var g := box(GREEN, 3); g.content_margin_top = 3; g.content_margin_bottom = 3
	var tr := box(Color("343b41"), 3); tr.content_margin_top = 3; tr.content_margin_bottom = 3
	t.set_stylebox("slider", "HSlider", tr); t.set_stylebox("grabber_area", "HSlider", g); t.set_stylebox("grabber_area_highlight", "HSlider", g)
	t.set_stylebox("slider", "VSlider", box(Color("343b41"), 3, 0, LINE, 3)); t.set_stylebox("grabber_area", "VSlider", box(GREEN, 3, 0, LINE, 3)); t.set_stylebox("grabber_area_highlight", "VSlider", box(GREEN, 3, 0, LINE, 3))
	t.set_stylebox("background", "ProgressBar", box(Color("2a3036"), 2)); t.set_stylebox("fill", "ProgressBar", box(GREEN, 2))
	var sb := box(Color("4a5259"), 4); sb.content_margin_left = 6; sb.content_margin_right = 0
	t.set_stylebox("grabber", "VScrollBar", sb); t.set_stylebox("grabber_highlight", "VScrollBar", sb); t.set_stylebox("grabber_pressed", "VScrollBar", sb); t.set_stylebox("scroll", "VScrollBar", box(Color("ffffff08"), 4))
	t.set_stylebox("focus", "ScrollContainer", StyleBoxEmpty.new())
	t.set_icon("unchecked", "CheckButton", _switch(false)); t.set_icon("checked", "CheckButton", _switch(true))
	return t


static func label(text: String, size := 19, col := TXT, weight := 400) -> Label:
	var l := Label.new()
	l.text = text
	l.add_theme_font_size_override("font_size", size)
	l.add_theme_color_override("font_color", col)
	if weight != 400:
		l.add_theme_font_override("font", font(weight))
	return l


static func para(text: String, size := 17, col := DIM) -> Label:
	var l := label(text, size, col)
	l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	l.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	return l


static func button(text: String, cb: Callable, toggle := false) -> Button:
	var b := Button.new()
	b.text = text
	b.toggle_mode = toggle
	b.pressed.connect(func(): App.sfx("ui_move"); cb.call())
	return b
