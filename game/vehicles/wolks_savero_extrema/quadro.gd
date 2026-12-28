extends Cluster
## Quadro da Saveiro: conta-giros à esquerda e velocímetro à direita, com anel âmbar; temperatura e combustível em arcos pequenos dentro deles e o visor do computador de bordo no meio.

const T := Vector2(1304, 652)
const VERM := Color("ff3320")
const BRANCO := Color("eef1f3")
const AMBAR := Color("e8a33a")
const TELA := Rect2(549, 196, 206, 300)
var _v := 0.0
var _comb := 0.0
var _agua := 0.0


func tamanho() -> Vector2i:
	return Vector2i(T)


func _process(dt: float) -> void:
	if s != null and s.pkg != null:
		var on := s.ignition != Session.IGN_OFF
		_v = lerpf(_v, float(s.telemetry.get("speed", 0.0)) if on else 0.0, minf(dt * 14.0, 1.0))
		_comb = lerpf(_comb, clampf(float(s.telemetry.get("fuel", 0.0)) / float(s.pkg.value("fuel.tank_l", 52.0)), 0.0, 1.0) if on else 0.0, minf(dt * 3.0, 1.0))
		_agua = lerpf(_agua, clampf((float(s.telemetry.get("coolant", 20.0)) - 50.0) / 80.0, 0.0, 1.0) if on else 0.0, minf(dt * 3.0, 1.0))
	super(dt)


func _pol(c: Vector2, r: float, graus: float) -> Vector2:
	return c + Vector2.from_angle(deg_to_rad(graus)) * r


func _traco(c: Vector2, graus: float, r0: float, r1: float, w: float, cor: Color) -> void:
	draw_line(_pol(c, r0, graus), _pol(c, r1, graus), cor, w, true)


## Ponteiro fino de base larga, com brilho em volta e o miolo escuro por cima.
func _ponteiro(c: Vector2, graus: float, comp: float, base: float, miolo: float) -> void:
	var d := Vector2.from_angle(deg_to_rad(graus)); var n := Vector2(-d.y, d.x)
	draw_colored_polygon(PackedVector2Array([c + n * base * 2.2, c + d * comp, c - n * base * 2.2]), Color(VERM, 0.16))
	draw_colored_polygon(PackedVector2Array([c + n * base - d * miolo * 0.4, c + d * comp + n * 1.5, c + d * comp - n * 1.5, c - n * base - d * miolo * 0.4]), VERM)
	draw_circle(c, miolo, Color("0b0c0e"), true, -1.0, true)
	draw_arc(c, miolo, 0, TAU, 40, Color("2a2e33"), 2.5, true)
	draw_arc(c, miolo * 0.62, deg_to_rad(200), deg_to_rad(300), 16, Color(1, 1, 1, 0.10), 3.0, true)


## Varredura dos ponteiros ao ligar, igual nos quatro.
func _abre(v: float, topo: float) -> float:
	return v if sweep >= 1.0 else maxf(v, topo * (1.0 - absf(sweep * 2.0 - 1.0)))


func _fundo_mostrador(c: Vector2, r: float) -> void:
	for i in 5:
		draw_circle(c, r - i * 22.0, Color(0.035 + 0.006 * i, 0.038 + 0.006 * i, 0.044 + 0.007 * i), true, -1.0, true)
	draw_arc(c, r * 0.985, 0, TAU, 128, Color("15181c"), 5.0, true)


func _seta(p: Vector2, lado: float) -> void:
	draw_colored_polygon(PackedVector2Array([p + Vector2(24 * lado, 0), p + Vector2(-2 * lado, -20), p + Vector2(-2 * lado, -9), p + Vector2(-20 * lado, -9), p + Vector2(-20 * lado, 9), p + Vector2(-2 * lado, 9), p + Vector2(-2 * lado, 20)]), Color("28e05a"))


## Luzes-espia em traço, dentro de um quadrado de 34 pontos centrado em p.
func _espia(nome: String, p: Vector2, cor: Color) -> void:
	var L := func(q: Array) -> void: draw_polyline(PackedVector2Array(q.map(func(a): return p + a)), cor, 2.6, true)
	match nome:
		"check":
			L.call([Vector2(-10, -7), Vector2(-3, -7), Vector2(-3, -12), Vector2(-7, -12), Vector2(5, -12), Vector2(1, -12), Vector2(1, -7), Vector2(7, -7), Vector2(11, -2), Vector2(16, -2), Vector2(16, 8), Vector2(11, 8), Vector2(7, 12), Vector2(-6, 12), Vector2(-10, 7), Vector2(-10, -7)])
			L.call([Vector2(-16, -5), Vector2(-16, 7)]); L.call([Vector2(-16, 1), Vector2(-10, 1)])
		"oil":
			L.call([Vector2(-16, -4), Vector2(-9, -1), Vector2(-9, 9), Vector2(8, 9), Vector2(17, -5), Vector2(6, 0), Vector2(1, -4), Vector2(-9, -4)]); draw_circle(p + Vector2(18, 4), 2.6, cor)
		"temp":
			L.call([Vector2(0, -14), Vector2(0, 4)]); L.call([Vector2(0, -12), Vector2(7, -12)]); L.call([Vector2(0, -6), Vector2(7, -6)]); draw_circle(p + Vector2(0, 6), 5.0, cor); L.call([Vector2(-16, 13), Vector2(-9, 10), Vector2(0, 14), Vector2(9, 10), Vector2(16, 13)])
		"battery":
			L.call([Vector2(-15, -7), Vector2(15, -7), Vector2(15, 11), Vector2(-15, 11), Vector2(-15, -7)]); L.call([Vector2(-10, -11), Vector2(-5, -11)]); L.call([Vector2(5, -11), Vector2(10, -11)]); L.call([Vector2(-10, 2), Vector2(-4, 2)]); L.call([Vector2(4, 2), Vector2(10, 2)]); L.call([Vector2(7, -1), Vector2(7, 5)])
		"trans":
			draw_arc(p, 9.0, 0, TAU, 24, cor, 2.6, true); L.call([Vector2(0, -5), Vector2(0, 2)]); draw_circle(p + Vector2(0, 5.5), 1.6, cor)
			for i in 8: draw_line(p + Vector2.from_angle(i * TAU / 8) * 10, p + Vector2.from_angle(i * TAU / 8) * 15, cor, 4.0, true)
		"brakes":
			draw_arc(p, 10.0, 0, TAU, 28, cor, 2.6, true); draw_arc(p, 16.0, -0.8, 0.8, 12, cor, 2.6, true); draw_arc(p, 16.0, PI - 0.8, PI + 0.8, 12, cor, 2.6, true); L.call([Vector2(0, -5), Vector2(0, 1.5)]); draw_circle(p + Vector2(0, 5), 1.6, cor)
		"mao":
			draw_arc(p, 10.0, 0, TAU, 28, cor, 2.6, true); draw_arc(p, 16.0, -0.8, 0.8, 12, cor, 2.6, true); draw_arc(p, 16.0, PI - 0.8, PI + 0.8, 12, cor, 2.6, true); _center("P", p, 15, cor, 700)
		"farol", "alto":
			draw_arc(p + Vector2(2, 0), 11.0, -PI * 0.5, PI * 0.5, 16, cor, 2.6, true); L.call([Vector2(2, -11), Vector2(-2, 0), Vector2(2, 11)])
			for i in 3: L.call([Vector2(-6, -7 + i * 7), Vector2(-17, -7 + i * 7 + (4 if nome == "farol" else 0))])
		"esc":
			L.call([Vector2(-11, 2), Vector2(-8, -8), Vector2(8, -8), Vector2(11, 2), Vector2(-11, 2)]); L.call([Vector2(-9, 14), Vector2(-3, 11), Vector2(-9, 7)]); L.call([Vector2(9, 14), Vector2(3, 11), Vector2(9, 7)])


## Arco pequeno embaixo de cada mostrador: v de 0 a 1.
func _pequeno(c: Vector2, v: float, a: String, b: String, alerta_no_fim: bool) -> void:
	for i in 9:
		var fim := i >= 7 if alerta_no_fim else i <= 1
		_traco(c, 200.0 + 140.0 * i / 8.0, 52 if i % 4 == 0 else 58, 66, 4.0 if i % 4 == 0 else 2.4, VERM if fim else BRANCO)
	_center(a, _pol(c, 76, 187), 19, BRANCO, 500); _center(b, _pol(c, 76, 353), 19, BRANCO, 500)
	_ponteiro(c, 200.0 + 140.0 * _abre(v, 1.0), 60, 3.6, 10.0)


func _escala(c: Vector2, topo: float, passo: float, menor: int, verm: float, fs: int) -> void:
	var n := int(topo / passo) * menor
	draw_arc(c, 219, deg_to_rad(140), deg_to_rad(400), 96, Color(AMBAR, .85), 3.0, true)
	if verm > 0.0: draw_arc(c, 213, deg_to_rad(140 + 260 * verm / topo), deg_to_rad(400), 32, VERM, 9.0, true)
	for i in n + 1:
		var v := topo * i / n; var cheio := i % menor == 0
		_traco(c, 140.0 + 260.0 * v / topo, 190.0 if cheio else 203.0, 216, 5.5 if cheio else 2.4, VERM if verm > 0.0 and v >= verm - .001 else AMBAR if cheio else BRANCO)
	for i in int(topo / passo) + 1: _center(str(roundi(i * passo)), _pol(c, 160, 140.0 + 260.0 * i * passo / topo), fs, VERM if verm > 0.0 and i * passo >= verm else BRANCO, 500)


func _draw() -> void:
	draw_rect(Rect2(Vector2.ZERO, size), Color("060708"))
	if s == null:
		return
	draw_set_transform(Vector2.ZERO, 0.0, size / T)
	var t := s.telemetry; var d := s.damage; var lt := s.lights; var teste := sweep < 1.0 and _pow > 0.01
	var ce := Vector2(280, 370); var cd := Vector2(1024, 370)
	_fundo_mostrador(ce, 232); _fundo_mostrador(cd, 232)
	_escala(ce, 8.0, 1.0, 5, s.resolved.engine.redline_rpm / 1000.0, 36); _escala(cd, 220.0, 20.0, 4, 0.0, 27)
	_center("1/min x 1000", ce + Vector2(0, -74), 18, Color("aab1b7")); _center("km/h", cd + Vector2(0, -74), 19, Color("aab1b7"))
	_pequeno(ce + Vector2(0, 146), _agua, "C", "H", true); _pequeno(cd + Vector2(0, 146), _comb, "0", "1", false)
	# visor do computador de bordo
	draw_rect(TELA.grow(4), Color("000000")); draw_rect(TELA, Color("0a0c0f"))
	if _pow > 0.01:
		var x := TELA.get_center().x; var y := TELA.position.y; var g := s.sim.gearbox
		_center("%s km" % App.num(s.state.km, 0), Vector2(x, y + 24), 22, BRANCO, 500); draw_line(Vector2(TELA.position.x + 10, y + 46), Vector2(TELA.end.x - 10, y + 46), AMBAR, 2.0)
		_center(str(roundi(t.get("speed", 0.0))), Vector2(x, y + 98), 72, BRANCO, 600); _center("km/h", Vector2(x, y + 142), 18, Style.DIM)
		draw_line(Vector2(TELA.position.x + 10, y + 166), Vector2(TELA.end.x - 10, y + 166), Color("2a3036"), 2.0)
		_center("Marcha", Vector2(x - 52, y + 184), 16, Style.DIM); _center(g.label(), Vector2(x - 52, y + 220), 44, BRANCO, 700)
		_center("Tanque", Vector2(x + 50, y + 184), 16, Style.DIM); _center("%d L" % roundi(t.get("fuel", 0.0)), Vector2(x + 50, y + 218), 27, Style.YELLOW if t.get("fuel", 0.0) < 7.0 else BRANCO, 500)
		draw_line(Vector2(TELA.position.x + 10, y + 252), Vector2(TELA.end.x - 10, y + 252), Color("2a3036"), 2.0)
		_center("Água %d °C" % roundi(t.get("coolant", 20.0)), Vector2(x, y + 276), 20, BRANCO, 500)
		# luzes-espia: fileira em cima do visor e dentro dos mostradores
		var e := [["oil", VERM], ["battery", VERM], ["check", Style.YELLOW], ["temp", VERM], ["trans", Style.YELLOW], ["brakes", Style.YELLOW]]
		for i in e.size():
			if teste or d.lights.get(e[i][0], false): _espia(e[i][0], cd + Vector2(-46 + 46 * (i % 3), 40 + 40 * (i / 3)), e[i][1])
		if s.sim.handbrake or teste: _espia("mao", ce + Vector2(-34, 52), VERM)
		if s.sim.abs_active or s.sim.tcs_active or s.sim.esc_active or teste: _espia("esc", ce + Vector2(34, 52), Style.YELLOW)
		if lt.low: _espia("farol", Vector2(600, 540), Color("28e05a"))
		if lt.get("high"): _espia("alto", Vector2(704, 540), Color("3a8cff"))
		if (lt.left or lt.hazard) and s.blink_on: _seta(Vector2(580, 160), -1.0)
		if (lt.right or lt.hazard) and s.blink_on: _seta(Vector2(724, 160), 1.0)
	_ponteiro(ce, 140.0 + 260.0 * clampf(_abre(_rpm / 1000.0, 8.0) / 8.0, 0.0, 1.0), 196, 7.5, 32.0); _ponteiro(cd, 140.0 + 260.0 * clampf(_abre(_v, 220.0) / 220.0, 0.0, 1.0), 196, 7.5, 32.0)
	draw_set_transform(Vector2.ZERO, 0.0, Vector2.ONE)
	if _pow < 1.0:
		draw_rect(Rect2(Vector2.ZERO, size), Color(0.02, 0.022, 0.025, 0.80 * (1.0 - _pow)))
