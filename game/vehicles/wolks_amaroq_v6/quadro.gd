extends Cluster
## Quadro da Amarok Extreme V6: dois mostradores de ponteiro com aro claro e uma tela pequena no meio.

const T := Vector2(1304, 720)
const CLARO := Color("eef1f2")
const MEIO := Color("9aa3a8")
const VERM := Color("ff3b2a")
const A0 := 135.0             ## começo da escala, embaixo à esquerda
const VAO := 270.0
var _v := 0.0


func tamanho() -> Vector2i:
	return Vector2i(T)


func _process(dt: float) -> void:
	if s != null and s.pkg != null:
		_v = lerpf(_v, float(s.telemetry.get("speed", 0.0)), minf(dt * 14.0, 1.0))
	super(dt)


func _pol(c: Vector2, r: float, g: float) -> Vector2:
	return c + Vector2.from_angle(deg_to_rad(g)) * r


func _abre(v: float, topo: float) -> float:
	return v if sweep >= 1.0 else maxf(v, topo * (1.0 - absf(sweep * 2.0 - 1.0)))


func _mostrador(c: Vector2, r: float, v: float, topo: float, passo: float, finos: int, div: float, verm: float) -> void:
	draw_circle(c, r + 16.0, Color("16191b"), true, -1.0, true); draw_circle(c, r + 8.0, Color("060708"), true, -1.0, true)
	draw_arc(c, r + 13.0, 0, TAU, 128, Color("7d858a"), 5.0, true)
	if verm > 0.0: draw_arc(c, r - 8.0, deg_to_rad(A0 + VAO * verm / topo), deg_to_rad(A0 + VAO), 40, VERM, 14.0, true)
	var n := roundi(topo / passo)
	for i in n * finos + 1:
		var a := A0 + VAO * i / (n * finos); var forte := i % finos == 0
		draw_line(_pol(c, r, a), _pol(c, r - (30.0 if forte else 15.0), a), CLARO if forte else MEIO, 5.0 if forte else 2.4, true)
		if forte: _center(str(roundi(i / finos * passo / div)), _pol(c, r - 56.0, a), 42 if div > 1.0 else 30, CLARO, 500)


func _ponteiro(c: Vector2, r: float, v: float, topo: float) -> void:
	var d := Vector2.from_angle(deg_to_rad(A0 + VAO * clampf(_abre(v, topo) / topo, 0.0, 1.0))); var l := Vector2(-d.y, d.x)
	draw_colored_polygon(PackedVector2Array([c + d * (r - 10.0) + l * 2.0, c + d * (r - 10.0) - l * 2.0, c - d * 34.0 - l * 7.0, c - d * 34.0 + l * 7.0]), VERM)
	draw_circle(c, 40.0, Color("191c1e"), true, -1.0, true); draw_arc(c, 40.0, 0, TAU, 64, Color("50585c"), 3.0, true)


## Marcador pequeno dentro do mostrador grande: temperatura e tanque.
func _menor(c: Vector2, r: float, f: float, pontas: Array, alerta: bool) -> void:
	draw_arc(c, r, deg_to_rad(200.0), deg_to_rad(340.0), 40, MEIO, 3.0, true)
	for i in 5: draw_line(_pol(c, r, 200.0 + 35.0 * i), _pol(c, r - (12.0 if i % 2 == 0 else 7.0), 200.0 + 35.0 * i), CLARO, 3.0, true)
	draw_line(c, _pol(c, r - 8.0, 200.0 + 140.0 * clampf(f, 0.0, 1.0)), VERM if alerta else CLARO, 4.0, true); draw_circle(c, 7.0, MEIO, true, -1.0, true)
	_center(pontas[0], _pol(c, r + 20.0, 194.0), 20, MEIO); _center(pontas[1], _pol(c, r + 20.0, 346.0), 20, MEIO)


func _seta(p: Vector2, lado: float) -> void:
	draw_colored_polygon(PackedVector2Array([p + Vector2(26 * lado, 0), p + Vector2(-2 * lado, -22), p + Vector2(-2 * lado, -9), p + Vector2(-22 * lado, -9), p + Vector2(-22 * lado, 9), p + Vector2(-2 * lado, 9), p + Vector2(-2 * lado, 22)]), Style.GREEN)


func _draw() -> void:
	draw_rect(Rect2(Vector2.ZERO, size), Color("040505"))
	if s == null: return
	draw_set_transform(Vector2.ZERO, 0.0, size / T)
	var t := s.telemetry; var d := s.damage; var lt := s.lights; var gb := s.sim.gearbox
	var ce := Vector2(312, 436); var cd := Vector2(T.x - 312, 436); var m := Vector2(T.x * 0.5, 0); var r := 228.0
	_mostrador(ce, r, _rpm, 6000.0, 1000.0, 5, 1000.0, float(s.resolved.engine.redline_rpm)); _mostrador(cd, r, _v, 240.0, 20.0, 2, 1.0, 0.0)
	_center("1/min x1000", ce + Vector2(0, -74), 19, MEIO); _center("km/h", cd + Vector2(0, -74), 22, MEIO)
	var agua := float(t.get("coolant", 20.0)); var comb := float(t.get("fuel", 0.0))
	_menor(ce + Vector2(0, 158), 56.0, (agua - 50.0) / 80.0, ["50", "130"], d.lights.get("temp", false)); _menor(cd + Vector2(0, 158), 56.0, comb / float(s.pkg.value("fuel.tank_l", 80.0)), ["0", "1/1"], comb < 9.0)
	_ponteiro(ce, r, _rpm, 6000.0); _ponteiro(cd, r, _v, 240.0)
	# tela do meio
	draw_style_box(Style.box(Color("0a0d0f"), 8, 2, Color("30373b")), Rect2(m.x - 100, 206, 200, 440))
	_center(str(t.get("gear", "P")), m + Vector2(0, 282), 96, CLARO, 600)
	_center("Esporte" if s.sim.mode == "sport" else "Eco" if s.sim.mode == "eco" else "4MOTION", m + Vector2(0, 352), 26, VERM if s.sim.mode == "sport" else MEIO, 500)
	_center(str(roundi(float(t.get("speed", 0.0)))), m + Vector2(0, 420), 62, CLARO, 600); _center("km/h", m + Vector2(0, 464), 22, MEIO)
	_center("Óleo %d °C" % roundi(float(t.get("oil", agua))), m + Vector2(0, 518), 25, CLARO); _center("Turbo %s bar" % App.num(float(t.get("boost", 0.0)), 1), m + Vector2(0, 612), 25, CLARO)
	_center("%s km" % App.num(s.state.km, 0), m + Vector2(0, 612), 25, MEIO)
	# luzes-espia embaixo e no alto; ao ligar acendem todas
	var teste := sweep < 1.0; var x := m.x - 74.0; var y := 664.0; var k := 0
	for q in [["check", "MOTOR", Style.YELLOW], ["oil", "ÓLEO", Style.RED], ["temp", "TEMP", Style.RED], ["battery", "BAT", Style.RED], ["trans", "CÂMBIO", Style.YELLOW], ["brakes", "FREIO", Style.RED]]:
		if teste or d.lights.get(q[0], false):
			_center(q[1], Vector2(x + (k % 3) * 74.0, y + floorf(k / 3.0) * 30.0), 18, q[2], 700); k += 1
	if s.sim.handbrake: draw_circle(m + Vector2(-44, 178), 21, Style.RED, false, 4.0, true); _center("P", m + Vector2(-44, 178), 28, Style.RED, 700)
	if s.sim.abs_active or s.sim.tcs_active or s.sim.esc_active: _center("ESC", m + Vector2(44, 178), 26, Style.YELLOW, 700)
	if lt.low: _center("FARÓIS", m + Vector2(0, 142), 20, Style.GREEN, 600)
	for q in [[lt.left or lt.hazard, -1.0], [lt.right or lt.hazard, 1.0]]:
		if q[0] and s.blink_on: _seta(m + Vector2(70.0 * q[1], 106), q[1])
	draw_set_transform(Vector2.ZERO, 0.0, Vector2.ONE)
	if _pow < 1.0: draw_rect(Rect2(Vector2.ZERO, size), Color(0.016, 0.02, 0.02, 0.82 * (1.0 - _pow)))          # desligado ainda se lê a escala, como num quadro de ponteiros
