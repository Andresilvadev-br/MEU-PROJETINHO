extends Cluster
## Quadro do Chevrolê Cruzeiro: conta-giros e velocímetro de ponteiro, combustível e temperatura em ponteiros pequenos no alto e uma tela colorida no meio.

const T := Vector2(1408, 704)
const VERM := Color("ff3a1c")
const BRANCO := Color("eef1f3")
const TELA := Rect2(520, 318, 368, 236)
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


## Ponteiro pequeno do alto: v de 0 a 1.
func _pequeno(c: Vector2, v: float, a: String, b: String, alerta_no_fim: bool) -> void:
	for i in 9:
		var g := 215.0 + 110.0 * i / 8.0; var fim := (i >= 7) if alerta_no_fim else (i <= 1)
		_traco(c, g, 78 if i % 4 == 0 else 86, 98, 4.5 if i % 4 == 0 else 2.5, VERM if fim else BRANCO)
	_center(a, _pol(c, 62, 210), 19, BRANCO, 500); _center(b, _pol(c, 62, 330), 19, BRANCO, 500)
	_ponteiro(c, 215.0 + 110.0 * _abre(v, 1.0), 88, 5.0, 15.0)


func _draw() -> void:
	draw_rect(Rect2(Vector2.ZERO, size), Color("060708"))
	if s == null:
		return
	draw_set_transform(Vector2.ZERO, 0.0, size / T)
	var t := s.telemetry; var d := s.damage; var lt := s.lights
	var ce := Vector2(272, 416); var cd := Vector2(1136, 416); var teste := sweep < 1.0 and _pow > 0.01
	_fundo_mostrador(ce, 262); _fundo_mostrador(cd, 262)
	# conta-giros: OFF e AUTO STOP embaixo, de 1 a 8 no arco de cima, vermelho no fim
	var corte: float = s.resolved.engine.redline_rpm / 1000.0; var g_ := func(v: float) -> float: return 160.0 + 20.0 * v
	for i in range(0, 41):
		var v := i / 5.0; var inteiro := i % 5 == 0
		_traco(ce, g_.call(v), 214.0 if inteiro else 228.0, 246, 6.0 if inteiro else 2.6, VERM if v >= corte - 0.01 else BRANCO)
	draw_arc(ce, 251, deg_to_rad(g_.call(corte)), deg_to_rad(320), 32, VERM, 5.0, true)
	for i in range(1, 9): _center(str(i), _pol(ce, 182, g_.call(float(i))), 40, VERM if i >= corte else BRANCO, 500)
	_traco(ce, 139, 214, 246, 6.0, BRANCO); _center("AUTO", _pol(ce, 176, 161), 18, BRANCO, 500); _center("STOP", _pol(ce, 176, 161) + Vector2(0, 19), 18, BRANCO, 500); _center("OFF", _pol(ce, 178, 138), 22, BRANCO, 500)
	_center("RPM x1000", ce + Vector2(-12, -92), 21, Color("aab1b7"), 500)
	# velocímetro
	for i in range(0, 49):
		var g := 129.0 + 276.0 * i / 48.0; var dez := i % 4 == 0
		_traco(cd, g, 214.0 if dez else (222.0 if i % 2 == 0 else 232.0), 246, 6.0 if dez else 2.6, BRANCO)
	for i in 13: _center(str(i * 20), _pol(cd, 178, 129.0 + 23.0 * i), 32, BRANCO, 500)
	_center("km/h", cd + Vector2(0, -92), 21, Color("aab1b7"), 500)
	_pequeno(Vector2(618, 262), _comb, "0", "1", false); _pequeno(Vector2(790, 262), _agua, "C", "H", true)
	_center("COMB.", Vector2(618, 292), 15, Color("aab1b7"), 500); _center("TEMP.", Vector2(790, 292), 15, Color("aab1b7"), 500)
	# tela do meio
	draw_rect(TELA.grow(5), Color("000000")); draw_rect(TELA, Color("0b0f15"))
	if _pow > 0.01:
		var modo: String = {"eco": "Econômico", "normal": "Velocidade", "sport": "Esportivo"}[s.sim.mode]; var x0 := TELA.position.x; var y0 := TELA.position.y
		draw_rect(Rect2(x0, y0, TELA.size.x, 36), Color("14202e")); draw_line(Vector2(x0, y0 + 37), Vector2(x0 + TELA.size.x, y0 + 37), VERM, 2.0)
		_center("‹", Vector2(x0 + 18, y0 + 18), 28, Style.DIM); _center("›", Vector2(x0 + TELA.size.x - 18, y0 + 18), 28, Style.DIM); _center(modo, Vector2(704, y0 + 18), 22, BRANCO, 500)
		_center(str(roundi(t.get("speed", 0.0))), Vector2(704, y0 + 92), 82, BRANCO, 600); _center("km/h", Vector2(704, y0 + 144), 19, Style.DIM)
		if not s.sim.engine.cfg.aspirated:
			var b := float(t.get("boost", 0.0)); _center("Turbo", Vector2(x0 + 52, y0 + 78), 16, Style.DIM); _center(App.num(b, 1), Vector2(x0 + 52, y0 + 102), 26, BRANCO, 500); _center("bar", Vector2(x0 + 52, y0 + 126), 15, Style.DIM)
		_center("Água", Vector2(x0 + TELA.size.x - 52, y0 + 78), 16, Style.DIM); _center("%d°" % roundi(t.get("coolant", 20.0)), Vector2(x0 + TELA.size.x - 52, y0 + 102), 26, BRANCO, 500)
		draw_line(Vector2(x0 + 8, y0 + 168), Vector2(x0 + TELA.size.x - 8, y0 + 168), Color("2a3440"), 2.0)
		_center(t.get("gear", "P"), Vector2(x0 + 34, y0 + 202), 42, Style.YELLOW if s.sim.gearbox.selector == Gearbox.Sel.M else BRANCO, 700)
		_center("%s km" % App.num(s.state.km, 0), Vector2(710, y0 + 202), 25, BRANCO, 500); _center("%d L" % roundi(t.get("fuel", 0.0)), Vector2(x0 + TELA.size.x - 42, y0 + 202), 21, Style.YELLOW if t.get("fuel", 0.0) < 7.0 else Style.DIM, 500)
	# luzes-espia: motor, óleo e bateria no velocímetro; faróis e setas no conta-giros
	if _pow > 0.01:
		var e := [["oil", VERM], ["battery", VERM], ["check", Style.YELLOW], ["temp", VERM], ["trans", Style.YELLOW], ["brakes", Style.YELLOW]]
		for i in e.size():
			if teste or d.lights.get(e[i][0], false): _espia(e[i][0], cd + Vector2(-52 + 52 * (i % 3), 92 + 46 * (i / 3)), e[i][1])
		if s.sim.handbrake or teste: _espia("mao", ce + Vector2(-30, 118), VERM)
		if s.sim.abs_active or s.sim.tcs_active or s.sim.esc_active or teste: _espia("esc", ce + Vector2(30, 118), Style.YELLOW)
		if lt.low: _espia("farol", ce + Vector2(86, 62), Color("28e05a"))
		if lt.get("high") : _espia("alto", ce + Vector2(86, 106), Color("3a8cff"))
		if (lt.left or lt.hazard) and s.blink_on: _seta(Vector2(470, 196), -1.0)
		if (lt.right or lt.hazard) and s.blink_on: _seta(Vector2(938, 196), 1.0)
	var ligado := s.ignition != Session.IGN_OFF; var giro := 139.0 if not ligado or (_rpm < 60.0 and sweep >= 1.0) else 160.0 + 20.0 * clampf(_abre(_rpm / 1000.0, 8.0), 0.0, 8.0)
	_ponteiro(ce, giro, 226, 8.5, 38.0); _ponteiro(cd, 129.0 + 276.0 * clampf(_abre(_v, 240.0) / 240.0, 0.0, 1.0), 226, 8.5, 38.0)
	draw_set_transform(Vector2.ZERO, 0.0, Vector2.ONE)
	if _pow < 1.0:
		draw_rect(Rect2(Vector2.ZERO, size), Color(0.02, 0.022, 0.025, 0.80 * (1.0 - _pow)))
