class_name Style
extends RefCounted
## Identidade visual: grafite de oficina, verde e amarelo como sinalização, números em DIN condensada.

const BG := Color("0a0c0e")
const PANEL := Color("11151a")
const PANEL2 := Color("1d2329")
const CARTAO := Color("ffffff09")
const LINE := Color("2b333a")
const TXT := Color("f1f4f2")
const DIM := Color("9ba6ac")
const GREEN := Color("1fbf6b")
const YELLOW := Color("ffc21a")
const RED := Color("ff5347")
const BLUE := Color("5aaeff")
const ESCURO := Color("05140c")      ## texto sobre o verde
const RAIO := 9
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


## Bolinha da régua, desenhada em código: nítida em qualquer tela.
static func _bola(r: float, anel: float) -> ImageTexture:
	var n := int(r * 2.0) + 4; var im := Image.create(n, n, false, Image.FORMAT_RGBA8); var c := Vector2(n, n) * 0.5
	for y in n:
		for x in n:
			var d := Vector2(x + 0.5, y + 0.5).distance_to(c)
			im.set_pixel(x, y, Color(GREEN.lerp(Color.WHITE, clampf(r - anel - d + 0.5, 0.0, 1.0)), clampf(r - d + 0.5, 0.0, 1.0)))
	return ImageTexture.create_from_image(im)


static var _tema: Theme
static func theme() -> Theme:
	if _tema == null:
		_tema = _faz_tema()
	return _tema


static func _faz_tema() -> Theme:
	var t := Theme.new()
	t.default_font = font()
	t.default_font_size = 19
	t.set_color("font_color", "Label", TXT)
	for c in ["Button", "OptionButton"]:
		var n := margem(box(Color("ffffff12"), RAIO), 18, 10)
		var h := n.duplicate(); h.bg_color = Color("ffffff24")
		var p := n.duplicate(); p.bg_color = GREEN
		var d := n.duplicate(); d.bg_color = Color("ffffff08")
		t.set_stylebox("normal", c, n); t.set_stylebox("hover", c, h); t.set_stylebox("pressed", c, p); t.set_stylebox("disabled", c, d); t.set_stylebox("focus", c, foco()); t.set_stylebox("hover_pressed", c, p)
		t.set_color("font_color", c, TXT); t.set_color("font_hover_color", c, Color.WHITE); t.set_color("font_pressed_color", c, ESCURO); t.set_color("font_hover_pressed_color", c, ESCURO); t.set_color("font_disabled_color", c, Color("67727a")); t.set_color("font_focus_color", c, Color.WHITE)
		t.set_color("icon_normal_color", c, DIM); t.set_color("icon_hover_color", c, Color.WHITE); t.set_color("icon_focus_color", c, Color.WHITE); t.set_color("icon_pressed_color", c, ESCURO); t.set_color("icon_hover_pressed_color", c, ESCURO); t.set_color("icon_disabled_color", c, Color("67727a"))
		t.set_constant("h_separation", c, 10)
	t.set_stylebox("panel", "PanelContainer", box(PANEL, 14, 0, LINE, 22))
	t.set_stylebox("panel", "PopupMenu", box(PANEL2, RAIO, 1, LINE, 8)); t.set_stylebox("panel", "PopupPanel", box(PANEL2, RAIO, 1, LINE, 12))
	t.set_stylebox("panel", "TooltipPanel", box(Color("0b0e11f5"), 7, 1, LINE, 10)); t.set_color("font_color", "TooltipLabel", TXT); t.set_font_size("font_size", "TooltipLabel", 16)
	var g := box(GREEN, 3); g.content_margin_top = 3; g.content_margin_bottom = 3
	var tr := box(Color("ffffff1f"), 3); tr.content_margin_top = 3; tr.content_margin_bottom = 3
	for q in ["HSlider", "VSlider"]:
		t.set_icon("grabber", q, _bola(9.0, 3.0)); t.set_icon("grabber_highlight", q, _bola(11.0, 3.0))
	t.set_stylebox("slider", "HSlider", tr); t.set_stylebox("grabber_area", "HSlider", g); t.set_stylebox("grabber_area_highlight", "HSlider", g)
	t.set_stylebox("slider", "VSlider", box(Color("ffffff1f"), 3, 0, LINE, 3)); t.set_stylebox("grabber_area", "VSlider", box(GREEN, 3, 0, LINE, 3)); t.set_stylebox("grabber_area_highlight", "VSlider", box(GREEN, 3, 0, LINE, 3))
	t.set_stylebox("background", "ProgressBar", box(Color("ffffff14"), 3)); t.set_stylebox("fill", "ProgressBar", box(GREEN, 3))
	var sb := box(Color("ffffff30"), 3); sb.content_margin_left = 6; sb.content_margin_right = 0
	var sh := sb.duplicate(); sh.bg_color = Color("ffffff60")
	t.set_stylebox("grabber", "VScrollBar", sb); t.set_stylebox("grabber_highlight", "VScrollBar", sh); t.set_stylebox("grabber_pressed", "VScrollBar", sh); t.set_stylebox("scroll", "VScrollBar", StyleBoxEmpty.new())
	t.set_stylebox("focus", "ScrollContainer", StyleBoxEmpty.new())
	var le := margem(box(Color("00000040"), RAIO, 1, LINE), 14, 10); t.set_stylebox("normal", "LineEdit", le); t.set_stylebox("focus", "LineEdit", foco()); t.set_color("font_placeholder_color", "LineEdit", Color("6d787f"))
	return t


static func margem(b: StyleBox, x: float, y: float) -> StyleBox:
	b.content_margin_left = x; b.content_margin_right = x; b.content_margin_top = y; b.content_margin_bottom = y
	return b


## Contorno do item escolhido no teclado ou no controle.
static func foco(raio := RAIO + 2) -> StyleBoxFlat:
	var f := box(Color.TRANSPARENT, raio, 2, YELLOW); f.draw_center = false; f.set_expand_margin_all(3)
	return f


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
	return vivo(b)


## A ação principal da tela: uma só por painel.
static func principal(text: String, cb: Callable) -> Button:
	var b := vivo(button(text, cb), {"n": Color("17a35a"), "h": Color("27d47c"), "p": Color("138a4c"), "d": Color("ffffff0c")})
	for k in ["font_color", "font_hover_color", "font_focus_color", "font_pressed_color"]:
		b.add_theme_color_override(k, Color.WHITE if k != "font_hover_color" else ESCURO)
	b.add_theme_font_override("font", font(600)); b.add_theme_font_size_override("font_size", 21); b.custom_minimum_size.y = 56
	return b


## Botão sem fundo, para ações secundárias dentro de uma linha.
static func discreto(text: String, cb: Callable) -> Button:
	return vivo(button(text, cb), {"n": Color("ffffff00"), "h": Color("ffffff1c"), "d": Color("ffffff00")})


## Faz a cor do botão deslizar entre parado, em cima, apertado e ligado, em vez de saltar.
static func vivo(b: Button, cores := {}, mx := 18.0, my := 10.0, raio := RAIO) -> Button:
	var c := {"n": Color("ffffff12"), "h": Color("ffffff26"), "p": GREEN, "d": Color("ffffff08")}; c.merge(cores, true)
	var sb := margem(box(c.n, raio), mx, my)
	for st in ["normal", "hover", "pressed", "hover_pressed", "disabled"]:
		b.add_theme_stylebox_override(st, sb)
	b.add_theme_stylebox_override("focus", foco(raio + 2))
	for q in b.draw.get_connections():
		if q.callable.get_method() == &"_reage": b.draw.disconnect(q.callable)
	if b.has_meta("cor"): b.remove_meta("cor")
	b.draw.connect(_reage.bind(b, sb, c))
	return b


static func _reage(b: Button, sb: StyleBoxFlat, c: Dictionary) -> void:
	var m := b.get_draw_mode()
	var ligado := m == BaseButton.DRAW_PRESSED or b.toggle_mode and b.button_pressed
	var cor: Color = c.d if b.disabled else c.p if ligado else c.h if m in [BaseButton.DRAW_HOVER, BaseButton.DRAW_HOVER_PRESSED] or (b.has_focus() and App.controle.em_uso) else c.n
	var era: Variant = b.get_meta("cor") if b.has_meta("cor") else null
	if era is Color and era == cor:
		return
	b.set_meta("cor", cor)
	if era == null:
		sb.bg_color = cor; b.queue_redraw.call_deferred(); return          # mudar a cor durante o desenho não redesenha sozinho
	var tw: Variant = b.get_meta("tw") if b.has_meta("tw") else null
	if tw is Tween and tw.is_valid(): tw.kill()
	tw = b.create_tween(); tw.tween_property(sb, "bg_color", cor, 0.06 if ligado else 0.14).set_ease(Tween.EASE_OUT).set_trans(Tween.TRANS_QUAD); b.set_meta("tw", tw)


# ---------- ícones: traços próprios, 24 x 24
const TRACOS := {
	"mundo": "M12 21s7-6.2 7-11.5A7 7 0 0 0 5 9.5C5 14.800 12 21 12 21zM12 12a2.500 2.500 0 1 0 0-5 2.500 2.500 0 0 0 0 5z", "dyno": "M4.500 18a9 9 0 1 1 15 0M12 14l4-5.500M12 14.500h.01", "pista": "M5 21V4M5 4c5-2.500 9 2.500 14 0v9c-5 2.500-9-2.500-14 0",
	"carros": "M3 16v-3.500l2.200-1L7.500 7h8l3 4.500 2.500 1V16h-2M5 16H3M9 16h6M7 18a2 2 0 1 0 0-4 2 2 0 0 0 0 4zM17 18a2 2 0 1 0 0-4 2 2 0 0 0 0 4z", "ajustes": "M4 7h9M17 7h3M15 9a2 2 0 1 0 0-4 2 2 0 0 0 0 4zM4 17h3M11 17h9M9 19a2 2 0 1 0 0-4 2 2 0 0 0 0 4z", "creditos": "M12 21a9 9 0 1 0 0-18 9 9 0 0 0 0 18zM12 11v5M12 8h.01",
	"sair": "M10 4H5v16h5M9 12h11M16 8l4 4-4 4", "pecas": "M14.500 6.500a4 4 0 0 1 5-1l-2.500 2.500 1 2 2 .5 1-1a4 4 0 0 1-5.500 4L8 21l-3-3 7.500-7.500a4 4 0 0 1 2-4z", "visual": "M12 3s6.500 6.500 6.500 11.200a6.500 6.500 0 0 1-13 0C5.500 9.500 12 3 12 3zM9 14.500a3 3 0 0 0 3 3",
	"saude": "M3 12h4l2.500-6 4.500 12 2.500-6H21", "projetos": "M4 19V6a1 1 0 0 1 1-1h4l2 2.500h8a1 1 0 0 1 1 1V19z", "ficha": "M6 3h9l4 4v14H6zM9 11h7M9 15h7M9 7h2", "hist": "M12 21a9 9 0 1 0-8.500-6M3 9.500V15h5.500M12 7.500V12l3 2", "som": "M9 18V6l10-2v12M9 18a2.500 2.500 0 1 1-5 0 2.500 2.500 0 0 1 5 0zM19 16a2.500 2.500 0 1 1-5 0 2.500 2.500 0 0 1 5 0z",
	"tocar": "M7 5l12 7-12 7z", "mapa": "M4 6l5-2 6 2 5-2v14l-5 2-6-2-5 2zM9 4v14M15 6v14", "voltar": "M9 7l-5 5 5 5M4 12h11a5 5 0 0 1 0 10", "teclas": "M4 6h16v12H4zM8 10h.01M12 10h.01M16 10h.01M8 14h8", "tempo": "M12 21a8 8 0 1 0 0-16 8 8 0 0 0 0 16zM12 9v4l2 2M9.500 2h5", "liga": "M12 3v8M6.500 6.500a8 8 0 1 0 11 0",
	"certo": "M5 12.500l4.500 4.500L19 7.500", "aviso": "M12 4l9 16H3zM12 10v4M12 17h.01", "info": "M12 21a9 9 0 1 0 0-18 9 9 0 0 0 0 18zM12 11v5M12 8h.01", "erro": "M6 6l12 12M18 6L6 18", "abre": "M6 9l6 6 6-6", "tanque": "M5 21V5a1 1 0 0 1 1-1h7a1 1 0 0 1 1 1v16zM5 21h10M14 11h2a1.500 1.500 0 0 1 1.500 1.500V17a1.500 1.500 0 0 0 3 0V9l-3-3M8 8h3",
}
static var _ic := {}
static func icone(n: String, px := 24) -> Texture2D:
	var k := n + str(px)
	if not _ic.has(k):
		var im := Image.new()
		im.load_svg_from_string('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" width="24" height="24" fill="none" stroke="#fff" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><path d="%s"/></svg>' % TRACOS[n], px / 12.0)      # o dobro, para telas grandes
		im.generate_mipmaps(); _ic[k] = ImageTexture.create_from_image(im); _ic[k].set_size_override(Vector2i(px, px))
	return _ic[k]
