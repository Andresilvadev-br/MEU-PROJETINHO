class_name MapaRua
extends Control
## Desenha as vias da região: pequeno e girando com o carro, ou grande e com o norte para cima.

signal tocou(p: Vector2)
const COR := {"br": Color("e8b14a"), "rotatoria": Color("f1f3f2"), "simples": Color("d6cfa8"), "avenida": Color("f1f3f2"), "avenida_simples": Color("dfe3e2"), "coletora": Color("b9c0c3"), "rua": Color("8d969b"), "pedra": Color("8b8378"), "terra": Color("a87b55"), "pista": Color("e2574c"), "trilha": Color("7d6247")}
const ICONE := {"oficina": ["O", Color("1fbf6b")], "posto": ["P", Color("ff7a3d")], "lava_jato": ["L", Color("3aa0e8")], "estetica": ["L", Color("3aa0e8")]}
var mundo: Mundo
var grande := false
var centro := Vector2.ZERO
var escala := 0.55             ## pontos de tela por metro
var lado := 0.0               ## largura coberta pela lista, para o centro ficar na parte livre
var _pega := false
var _andou := 0.0
var _r := 0.0
var _via_px := {}


func _ready() -> void:
	clip_contents = true
	mouse_filter = Control.MOUSE_FILTER_STOP if grande else Control.MOUSE_FILTER_IGNORE


func _process(dt: float) -> void:
	if not grande or not App.controle.em_uso:
		return
	var p := App.controle.olhar(); var z := Input.get_action_strength("acelerar") - Input.get_action_strength("frear")
	if p != Vector2.ZERO or absf(z) > 0.05:
		centro += Vector2(p.x, -p.y) * dt * 620.0 / escala
		escala = clampf(escala * (1.0 + z * dt * 1.4), 0.06, 3.0); queue_redraw()


func _meio() -> Vector2:
	return Vector2(size.x + lado, size.y) * 0.5


## Desliza até um lugar.
func vai(p: Vector2) -> void:
	create_tween().tween_method(func(c: Vector2): centro = c; queue_redraw(), centro, p, 0.35).set_ease(Tween.EASE_OUT).set_trans(Tween.TRANS_CUBIC)


func tela(p: Vector2) -> Vector2:
	var d := (p - centro) * escala
	return _meio() + Vector2(d.x, -d.y).rotated(_r)


func do_ponto(t: Vector2) -> Vector2:
	var d := (t - _meio()).rotated(-_r) / escala
	return centro + Vector2(d.x, -d.y)


func _draw() -> void:
	if mundo == null:
		return
	var sim := mundo.s.sim
	var eu := Vector2(sim.mx, sim.my)
	if grande:
		_r = 0.0
		draw_rect(Rect2(Vector2.ZERO, size), Color("0f1a20"))
		var a := tela(Vector2(0, mundo.fluxo.nset * Chao.LADO)); var b := tela(Vector2(mundo.fluxo.nset * Chao.LADO, 0))
		draw_texture_rect(mundo.hud.foto_regiao, Rect2(a, b - a), false, Color(.55, .58, .60))
	else:
		centro = eu
		_r = sim.yaw - PI / 2
	var m := mundo.mapa
	var raio := size.length() * 0.5 / escala
	var ids: Array = range(m.vias.size()) if grande else m.trechos(centro, raio).keys()
	for ordem in 2:
		for i in ids:
			var v: Dictionary = m.vias[i]
			var forte: bool = v.t in ["br", "avenida", "avenida_simples", "simples"]
			if forte != (ordem == 1):
				continue
			var pts := PackedVector2Array()
			for p in v.p:
				pts.append(tela(p))
			var w := maxf(float(MapaRegiao.LARGURA[v.t]) * escala * 0.8, 3.0 if forte else 1.2)
			if pts.size() > 1:
				draw_polyline(pts, COR[v.t] if grande else Color(COR[v.t], .85), w, true)
	if mundo.rota.size() > 1:
		var pts := PackedVector2Array([tela(eu)])
		for i in range(1, mundo.rota.size()):
			pts.append(tela(mundo.rota[i]))
		draw_polyline(pts, Color("1fbf6b"), 5.0, true)
	var f := Style.font(700)
	for l in m.lugares:
		var p := tela(Vector2(l.x, l.y))
		if not Rect2(Vector2.ZERO, size).grow(-8.0).has_point(p):
			continue
		var ic: Array = ICONE.get(l.tipo, ["", Color("7d878d")])
		draw_circle(p, 9.0 if ic[0] != "" else 5.0, ic[1], true, -1.0, true)
		if ic[0] != "":
			draw_string(f, p + Vector2(-4.5, 5), ic[0], HORIZONTAL_ALIGNMENT_LEFT, -1, 14, Color("0b0e10"))
	# nomes: oficina e posto primeiro, e nenhum por cima do outro
	var ocup := m.lugares.filter(func(x): return ICONE.has(x.tipo)).map(func(x): return Rect2(tela(Vector2(x.x, x.y)) - Vector2(9, 9), Vector2(18, 18))) if grande else []
	for l in (m.lugares.filter(func(x): return ICONE.has(x.tipo)) + m.lugares.filter(func(x): return not ICONE.has(x.tipo))) if grande else []:
		var p := tela(Vector2(l.x, l.y)); var ic: Array = ICONE.get(l.tipo, ["", Color("7d878d")])
		if not Rect2(Vector2.ZERO, size).has_point(p): continue
		var w := Style.font(500).get_string_size(l.nome, HORIZONTAL_ALIGNMENT_LEFT, -1, 15).x + 8.0
		for o in [Vector2(10, -10), Vector2(-w - 10, -10), Vector2(-w * 0.5, 9), Vector2(-w * 0.5, -31)]:      # direita, esquerda, embaixo, em cima
			var area := Rect2(p + o, Vector2(w, 20))
			if ocup.any(func(q): return q.intersects(area)): continue
			ocup.append(area); var b := area.position + Vector2(4, 15)
			draw_string_outline(Style.font(500), b, l.nome, HORIZONTAL_ALIGNMENT_LEFT, -1, 15, 5, Color("0b0e10")); draw_string(Style.font(500), b, l.nome, HORIZONTAL_ALIGNMENT_LEFT, -1, 15, Color.WHITE if l.aberto else Color("a9b3b8"))
			break
	if not mundo.destino.is_empty():
		var p := tela(Vector2(mundo.destino.x, mundo.destino.y)); draw_circle(p, 13.0, Color("ffc21a"), false, 3.0, true)
	var c := tela(eu); var g := (PI / 2 - sim.yaw) + _r
	draw_colored_polygon(PackedVector2Array([c + Vector2(0, -13).rotated(g), c + Vector2(8, 9).rotated(g), c + Vector2(0, 5).rotated(g), c + Vector2(-8, 9).rotated(g)]), Color("ffc21a"))


func _gui_input(e: InputEvent) -> void:
	if not grande:
		return
	if e is InputEventMouseButton:
		if e.button_index == MOUSE_BUTTON_LEFT:
			_pega = e.pressed
			if e.pressed:
				_andou = 0.0
			elif _andou < 6.0:
				tocou.emit(do_ponto(e.position))
		elif e.pressed and e.button_index in [MOUSE_BUTTON_WHEEL_UP, MOUSE_BUTTON_WHEEL_DOWN]:
			var antes := do_ponto(e.position)
			escala = clampf(escala * (1.2 if e.button_index == MOUSE_BUTTON_WHEEL_UP else 1.0 / 1.2), 0.07, 2.0)
			centro += antes - do_ponto(e.position)
		queue_redraw()
	elif e is InputEventMouseMotion and _pega:
		_andou += e.relative.length()
		centro += Vector2(-e.relative.x, e.relative.y) / escala
		queue_redraw()
