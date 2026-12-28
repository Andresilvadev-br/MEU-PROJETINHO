extends Cluster
## Quadro digital do Wolks Golfe GT 370TSI: dois anéis que se enchem de luz sobre um fundo de colmeia, valor grande no miolo e viagem no centro.

const T := Vector2(1240, 420)
const VERM := Color("ff2f26")
const CLARO := Color("f2f5f7")
const MEIO := Color("96a2ab")
const TRILHO := Color("1b2530")
const A0 := 140.0             ## começo do anel, embaixo à esquerda
const VAO := 260.0
var _v := 0.0


func tamanho() -> Vector2i:
	return Vector2i(T)


func _process(dt: float) -> void:
	if s != null and s.pkg != null:
		_v = lerpf(_v, float(s.telemetry.get("speed", 0.0)), minf(dt * 14.0, 1.0))
	super(dt)


func _pol(c: Vector2, r: float, graus: float) -> Vector2:
	return c + Vector2.from_angle(deg_to_rad(graus)) * r


func _abre(v: float, topo: float) -> float:
	return v if sweep >= 1.0 else maxf(v, topo * (1.0 - absf(sweep * 2.0 - 1.0)))


func _colmeia() -> void:
	var r := 23.0
	for i in 15:
		for j in 11:
			var c := Vector2(T.x * 0.5 + (i - 7) * r * 1.62, 206.0 + (j - 5) * r * 1.87 + (r * 0.935 if i % 2 != 0 else 0.0))
			var f := 1.0 - clampf(absf(c.x - T.x * 0.5) / 210.0 + absf(c.y - 206.0) / 330.0, 0.0, 1.0)
			if f <= 0.02:
				continue
			var p := PackedVector2Array()
			for k in 7:
				p.append(_pol(c, r * 0.90, k * 60.0))
			draw_polyline(p, Color(VERM, 0.26 * f), 1.5, true)


func _anel(c: Vector2, r: float, v: float, topo: float, passo: float, div: float, verm: float) -> void:
	draw_circle(c, r + 14.0, Color("04070b"), true, -1.0, true)
	draw_arc(c, r, deg_to_rad(A0), deg_to_rad(A0 + VAO), 140, TRILHO, 15.0, true)
	if verm > 0.0:
		draw_arc(c, r + 11.0, deg_to_rad(A0 + VAO * verm / topo), deg_to_rad(A0 + VAO), 40, VERM, 4.0, true)
	var g := A0 + VAO * clampf(_abre(v, topo) / topo, 0.0, 1.0)
	var cor := VERM if verm > 0.0 and v >= verm - 300.0 else CLARO
	if g > A0 + 0.5:
		draw_arc(c, r, deg_to_rad(A0), deg_to_rad(g), 140, Color(cor, 0.88), 15.0, true)
	draw_line(_pol(c, r - 13.0, g), _pol(c, r + 13.0, g), VERM, 5.0, true)
	for i in roundi(topo / passo) + 1:
		var a := A0 + VAO * i * passo / topo
		draw_line(_pol(c, r - 9.0, a), _pol(c, r + 8.0, a), Color("04070b"), 2.0, true)
		_center(str(roundi(i * passo / div)), _pol(c, r - 28.0, a), 21 if div > 1.0 else 17, VERM if verm > 0.0 and i * passo >= verm else MEIO, 500)


func _seta(p: Vector2, lado: float) -> void:
	draw_colored_polygon(PackedVector2Array([p + Vector2(22 * lado, 0), p + Vector2(-2 * lado, -18), p + Vector2(-2 * lado, -8), p + Vector2(-19 * lado, -8), p + Vector2(-19 * lado, 8), p + Vector2(-2 * lado, 8), p + Vector2(-2 * lado, 18)]), Color("28e05a"))


func _coluna(x: float, f: float, cor: Color, nome: String) -> void:
	for i in 8:
		draw_rect(Rect2(x - 9, 322 - i * 29, 18, 24), cor if f * 8.0 > i else TRILHO)
	_center(nome, Vector2(x, 372), 17, MEIO, 500)


func _draw() -> void:
	draw_rect(Rect2(Vector2.ZERO, size), Color("020305"))
	if s == null or _pow <= 0.01:
		return
	draw_set_transform(Vector2.ZERO, 0.0, size / T)
	var t := s.telemetry; var d := s.damage; var lt := s.lights
	var m := T.x * 0.5; var ce := Vector2(248, 214); var cd := Vector2(T.x - 248, 214)
	_colmeia()
	_anel(ce, 164.0, _rpm, 8000.0, 1000.0, 1000.0, float(s.resolved.engine.redline_rpm))
	_anel(cd, 164.0, _v, 280.0, 40.0, 1.0, 0.0)
	_center(str(t.get("gear", "P")), ce + Vector2(0, -6), 92, VERM if s.sim.gearbox.selector == Gearbox.Sel.M else CLARO, 700); _center("%d rpm" % (roundi(_rpm / 50.0) * 50), ce + Vector2(0, 66), 20, MEIO)
	_center(str(roundi(float(t.get("speed", 0.0)))), cd + Vector2(0, -6), 84, CLARO, 700); _center("km/h", cd + Vector2(0, 58), 20, MEIO)
	# centro: letreiro, modo e números da viagem
	_center("GT", Vector2(m, 96), 46, CLARO, 700); draw_rect(Rect2(m - 28, 124, 56, 3), VERM)
	_center({"eco": "Eco", "normal": "Normal", "sport": "Sport"}[s.sim.mode], Vector2(m, 148), 21, VERM if s.sim.mode == "sport" else MEIO, 500)
	var f := Style.font(); var y := 206.0
	for q in [["Turbo", "%s bar" % App.num(float(t.get("boost", 0.0)), 1)], ["Óleo", "%d °C" % roundi(float(t.get("oil", t.get("coolant", 20.0))))], ["Potência", "%d cv" % roundi(maxf(float(t.get("power_engine", 0.0)) / 735.5, 0.0))], ["Total", "%s km" % App.num(s.state.km, 0)]]:
		draw_string(f, Vector2(m - 112, y), q[0], HORIZONTAL_ALIGNMENT_LEFT, -1, 21, MEIO); draw_string(f, Vector2(m - 112, y), q[1], HORIZONTAL_ALIGNMENT_RIGHT, 224, 21, CLARO); y += 36.0
	# água e combustível em blocos, nas pontas da tela
	var comb := float(t.get("fuel", 0.0)); var agua := float(t.get("coolant", 20.0))
	_coluna(32, clampf((agua - 45.0) / 75.0, 0.0, 1.0), VERM if d.lights.get("temp", false) else CLARO, "ÁGUA")
	_coluna(T.x - 32, comb / float(s.pkg.value("fuel.tank_l", 50.0)), Color("ffb02e") if comb < 7.0 else CLARO, "COMB")
	# luzes-espia embaixo; ao ligar acendem todas
	var x := m - 128.0; var teste := sweep < 1.0
	for q in [["check", "MOTOR", "ffb02e"], ["oil", "ÓLEO", "ff2b20"], ["battery", "BAT", "ff2b20"], ["trans", "CÂMB", "ffb02e"], ["brakes", "FREIO", "ff2b20"]]:
		if teste or d.lights.get(q[0], false):
			draw_style_box(Style.box(Color(Color(q[2]), 0.16), 4, 2, Color(q[2])), Rect2(x - 29, 372, 58, 25)); _center(q[1], Vector2(x, 385), 14, Color(q[2]), 600)
		x += 64.0
	if s.sim.handbrake or teste:
		draw_circle(Vector2(m - 128, 30), 15, VERM, false, 2.6, true); _center("P", Vector2(m - 128, 30), 19, VERM, 700)
	if lt.low or teste:
		_center("LUZ", Vector2(m - 44, 30), 17, Color("28e05a"), 600)
	if teste or s.sim.abs_active or s.sim.tcs_active or s.sim.esc_active:
		_center("ESC", Vector2(m + 44, 30), 18, Color("ffb02e"), 700)
	if (lt.left or lt.hazard) and s.blink_on: _seta(Vector2(m - 168, 72), -1.0)
	if (lt.right or lt.hazard) and s.blink_on: _seta(Vector2(m + 168, 72), 1.0)
	draw_set_transform(Vector2.ZERO, 0.0, Vector2.ONE)
	if _pow < 1.0:
		draw_rect(Rect2(Vector2.ZERO, size), Color(0.01, 0.014, 0.02, 1.0 - _pow))
