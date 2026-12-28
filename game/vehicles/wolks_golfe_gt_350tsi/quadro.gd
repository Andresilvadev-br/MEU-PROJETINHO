extends Cluster
## Quadro digital do Wolks Golfe GT: dois mostradores de fio claro com escala fina, faixa vermelha no conta-giros e o computador de bordo no meio.

const T := Vector2(1320, 415)
const VERM := Color("ff2b20")
const CLARO := Color("eef2f5")
const MEIO := Color("9aa6af")
const FRACO := Color("55616a")
const A0 := 135.0             ## começo da escala, embaixo à esquerda
const VAO := 270.0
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


func _mostrador(c: Vector2, r: float, v: float, topo: float, passo: float, finos: int, div: float, verm: float, cada: int) -> void:
	for i in 6:                                      # fundo azulado que clareia para a borda
		draw_circle(c, r - i * 26.0, Color(0.020 - 0.002 * i, 0.034 - 0.004 * i, 0.058 - 0.008 * i), true, -1.0, true)
	draw_arc(c, r, 0, TAU, 160, Color("2c3b49"), 2.0, true)
	draw_arc(c, r - 1.0, deg_to_rad(A0), deg_to_rad(A0 + VAO), 160, CLARO, 2.6, true)
	if verm > 0.0:
		draw_arc(c, r - 9.0, deg_to_rad(A0 + VAO * verm / topo), deg_to_rad(A0 + VAO), 48, VERM, 13.0, true)
	var n := roundi(topo / passo)
	for i in n * finos + 1:
		var a := A0 + VAO * i / (n * finos)
		var forte := i % finos == 0
		var cor := VERM if verm > 0.0 and i * passo / finos >= verm - 1.0 else CLARO
		draw_line(_pol(c, r - 3.0, a), _pol(c, r - (23.0 if forte else 13.0), a), cor if forte else Color(cor, 0.62), 3.4 if forte else 1.6, true)
		if forte and (i / finos) % cada == 0:
			_center(str(roundi(i / finos * passo / div)), _pol(c, r - (44.0 if div > 1.0 else 47.0), a), 27 if div > 1.0 else 22, cor, 500)
	var g := A0 + VAO * clampf(_abre(v, topo) / topo, 0.0, 1.0)
	var d := Vector2.from_angle(deg_to_rad(g)); var l := Vector2(-d.y, d.x)
	draw_arc(c, r - 9.0, deg_to_rad(maxf(A0, g - 34.0)), deg_to_rad(g), 24, Color(VERM, 0.16), 15.0, true)
	draw_colored_polygon(PackedVector2Array([c + d * (r - 6.0) + l * 1.4, c + d * (r - 6.0) - l * 1.4, c + d * 92.0 - l * 4.2, c + d * 92.0 + l * 4.2]), VERM)
	draw_circle(c, 86.0, Color("05080c"), true, -1.0, true); draw_arc(c, 86.0, 0, TAU, 96, Color("33424f"), 2.0, true)


func _barra(p: Vector2, larg: float, f: float, cor: Color, pontas: Array) -> void:
	draw_rect(Rect2(p, Vector2(larg, 4)), Color("22303b")); draw_rect(Rect2(p, Vector2(larg * clampf(f, 0.0, 1.0), 4)), cor)
	for i in 5: draw_rect(Rect2(p + Vector2(larg * i / 4.0 - 1.0, -5), Vector2(2, 5)), MEIO)
	_center(pontas[0], p + Vector2(-16, 0), 16, MEIO); _center(pontas[1], p + Vector2(larg + 18, 0), 16, MEIO)


func _seta(p: Vector2, lado: float) -> void:
	draw_colored_polygon(PackedVector2Array([p + Vector2(22 * lado, 0), p + Vector2(-2 * lado, -18), p + Vector2(-2 * lado, -8), p + Vector2(-19 * lado, -8), p + Vector2(-19 * lado, 8), p + Vector2(-2 * lado, 8), p + Vector2(-2 * lado, 18)]), Color("28e05a"))


func _draw() -> void:
	draw_rect(Rect2(Vector2.ZERO, size), Color("020406"))
	if s == null or _pow <= 0.01:
		return
	draw_set_transform(Vector2.ZERO, 0.0, size / T)
	var t := s.telemetry; var d := s.damage; var lt := s.lights
	var gb := s.sim.gearbox; var m := Vector2(T.x * 0.5, 0)
	var ce := Vector2(236, 212); var cd := Vector2(T.x - 236, 212)
	_mostrador(ce, 194.0, _rpm, 8000.0, 1000.0, 5, 1000.0, float(s.resolved.engine.redline_rpm), 1)
	_mostrador(cd, 194.0, _v, 280.0, 20.0, 2, 1.0, 0.0, 1)
	_center(str(t.get("gear", "P")), ce + Vector2(0, -8), 74, VERM if gb.selector == Gearbox.Sel.M else CLARO, 600); _center("x1000 rpm", ce + Vector2(0, 46), 17, MEIO)
	_center(str(roundi(float(t.get("speed", 0.0)))), cd + Vector2(0, -8), 68, CLARO, 600); _center("km/h", cd + Vector2(0, 44), 18, MEIO)
	# computador de bordo, entre dois fios vermelhos
	for y in [66.0, 338.0]:
		draw_rect(Rect2(m.x - 176, y, 352, 1.5), Color("2f3d48")); draw_rect(Rect2(m.x - 56, y - 0.5, 112, 2.5), VERM)
	_center("GT", m + Vector2(0, 104), 40, CLARO, 700)
	_center({"eco": "Eco", "normal": "Normal", "sport": "Sport"}[s.sim.mode], m + Vector2(0, 142), 21, VERM if s.sim.mode == "sport" else MEIO, 500)
	var f := Style.font(); var k := 0
	for q in [["Turbo", "%s bar" % App.num(float(t.get("boost", 0.0)), 1)], ["Óleo", "%d °C" % roundi(float(t.get("oil", t.get("coolant", 20.0))))], ["Potência", "%d cv" % roundi(maxf(float(t.get("power_engine", 0.0)) / 735.5, 0.0))]]:
		var y := 190.0 + k * 34.0
		draw_string(f, Vector2(m.x - 146, y), q[0], HORIZONTAL_ALIGNMENT_LEFT, -1, 22, MEIO); draw_string(f, Vector2(m.x - 146, y), q[1], HORIZONTAL_ALIGNMENT_RIGHT, 292, 22, CLARO); k += 1
	_center("%s km" % App.num(s.state.km, 0), m + Vector2(0, 312), 20, MEIO)
	var comb := float(t.get("fuel", 0.0)); var agua := float(t.get("coolant", 20.0))
	_barra(Vector2(m.x - 150, 376), 110.0, (agua - 50.0) / 80.0, VERM if d.lights.get("temp", false) else CLARO, ["C", "H"])
	_barra(Vector2(m.x + 40, 376), 110.0, comb / float(s.pkg.value("fuel.tank_l", 50.0)), Color("ffb02e") if comb < 7.0 else CLARO, ["0", "1"])
	# luzes-espia no alto; ao ligar acendem todas
	var x := m.x - 126.0; var teste := sweep < 1.0
	for q in [["check", "MOTOR", "ffb02e"], ["oil", "ÓLEO", "ff2b20"], ["battery", "BAT", "ff2b20"], ["trans", "CÂMB", "ffb02e"], ["brakes", "FREIO", "ff2b20"]]:
		if teste or d.lights.get(q[0], false):
			draw_style_box(Style.box(Color(Color(q[2]), 0.16), 4, 2, Color(q[2])), Rect2(x - 28, 24, 56, 24)); _center(q[1], Vector2(x, 36), 14, Color(q[2]), 600)
		x += 63.0
	if s.sim.handbrake or teste:
		draw_circle(Vector2(462, 384), 15, VERM, false, 2.6, true); _center("P", Vector2(462, 384), 19, VERM, 700)
	if lt.low or teste:
		_center("LUZ", Vector2(462, 30), 16, Color("28e05a"), 600)
	if teste or s.sim.abs_active or s.sim.tcs_active or s.sim.esc_active:
		_center("ESC", Vector2(T.x - 462, 384), 18, Color("ffb02e"), 700)
	if (lt.left or lt.hazard) and s.blink_on: _seta(Vector2(462, 74), -1.0)
	if (lt.right or lt.hazard) and s.blink_on: _seta(Vector2(T.x - 462, 74), 1.0)
	draw_set_transform(Vector2.ZERO, 0.0, Vector2.ONE)
	if _pow < 1.0:
		draw_rect(Rect2(Vector2.ZERO, size), Color(0.01, 0.014, 0.02, 1.0 - _pow))
