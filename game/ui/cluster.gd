class_name Cluster
extends Control
## Painel de instrumentos digital do carro, desenhado a partir da telemetria.

var s: Session
var sweep := 0.0               ## varredura dos ponteiros ao ligar
var _pow := 0.0
var _rpm := 0.0
var por_s := 30.0             ## vezes por segundo que a tela se redesenha; de fora do carro basta pouco
var _t := 1.0


## Quadro próprio do carro, em vehicles/<id>/quadro.gd (`extends Cluster`, troca `_draw` e, se a tela tiver outra forma, `tamanho`), ou o digital comum.
static func do_carro(pkg) -> Cluster:
	var p := "res://vehicles/%s/quadro.gd" % pkg.id
	return load(p).new() if ResourceLoader.exists(p) else Cluster.new()


func tamanho() -> Vector2i:
	return Vector2i(1168, 416)


func _process(dt: float) -> void:
	if s == null or s.pkg == null:
		return
	var on := s.ignition != Session.IGN_OFF
	_pow = move_toward(_pow, 1.0 if on else 0.0, dt * (1.6 if on else 3.0))
	sweep = minf(sweep + dt * 0.9, 1.0) if on else 0.0
	_rpm = lerpf(_rpm, s.telemetry.get("rpm", 0.0), minf(dt * 24.0, 1.0))
	_t += dt
	if _t >= 1.0 / por_s:
		_t = 0.0; redesenha(self)


## Redesenha a tela uma vez só; entre uma e outra ela fica como está e não custa nada à placa de vídeo.
static func redesenha(c: Control) -> void:
	c.queue_redraw()
	if c.get_parent() is SubViewport: c.get_parent().render_target_update_mode = SubViewport.UPDATE_ONCE


func _arc_text(c: Vector2, r: float, a: float, t: String, fs: int, col: Color) -> void:
	var f := Style.font(500)
	var sz := f.get_string_size(t, HORIZONTAL_ALIGNMENT_LEFT, -1, fs)
	draw_string(f, c + Vector2(cos(a), sin(a)) * r + Vector2(-sz.x * 0.5, fs * 0.36), t, HORIZONTAL_ALIGNMENT_LEFT, -1, fs, col)


func _center(t: String, p: Vector2, fs: int, col := Color.WHITE, weight := 500) -> void:
	var f := Style.font(weight)
	draw_string(f, p - Vector2(f.get_string_size(t, HORIZONTAL_ALIGNMENT_LEFT, -1, fs).x * 0.5, -fs * 0.36), t, HORIZONTAL_ALIGNMENT_LEFT, -1, fs, col)


func _gauge(c: Vector2, r: float, v: float, vmax: float, step: float, red: float, div: float) -> void:
	var a0 := deg_to_rad(140.0); var span := deg_to_rad(260.0)
	draw_arc(c, r, a0, a0 + span, 96, Color("2b3238"), 5.0, true)
	if red > 0.0:
		draw_arc(c, r, a0 + span * red / vmax, a0 + span, 32, Style.RED, 5.0, true)
	var k := 0.0
	while k <= vmax + 0.01:
		var a := a0 + span * k / vmax
		var d := Vector2(cos(a), sin(a))
		draw_line(c + d * (r - 4), c + d * (r - 24), Style.RED if red > 0.0 and k >= red else Color("cfd6da"), 3.5, true)
		_arc_text(c, r - 46, a, str(roundi(k / div)), 26, Style.RED if red > 0.0 and k >= red else Color("cfd6da"))
		if k + step * 0.5 < vmax:
			var b := a0 + span * (k + step * 0.5) / vmax; var e := Vector2(cos(b), sin(b))
			draw_line(c + e * (r - 4), c + e * (r - 14), Color("6d777e"), 2.0, true)
		k += step
	var show := v if sweep >= 1.0 else maxf(v, vmax * (1.0 - absf(sweep * 2.0 - 1.0)))
	var a2 := a0 + span * clampf(show / vmax, 0.0, 1.0)
	draw_arc(c, r, a0, a2, 96, Style.GREEN if red <= 0.0 or show < red else Style.RED, 9.0, true)
	var n := Vector2(cos(a2), sin(a2)); var t := Vector2(-n.y, n.x)
	draw_colored_polygon(PackedVector2Array([c + n * (r - 12), c + n * r * 0.42 + t * 5, c + n * r * 0.42 - t * 5]), Style.YELLOW)


func _draw() -> void:
	draw_rect(Rect2(Vector2.ZERO, size), Color("050607"))
	if s == null or _pow <= 0.01:
		return
	draw_set_transform(Vector2.ZERO, 0.0, size / Vector2(1168, 416))
	var t := s.telemetry; var e := s.sim.engine; var d := s.damage
	var red: float = s.resolved.engine.redline_rpm
	_gauge(Vector2(232, 218), 180, _rpm, 8000.0, 1000.0, red, 1000.0)
	_center(str(roundi(_rpm / 10.0) * 10), Vector2(232, 206), 46, Color.WHITE, 600); _center("x1000 rpm", Vector2(232, 246), 20, Style.DIM)
	_gauge(Vector2(936, 218), 180, t.get("speed", 0.0), 240.0, 40.0, 0.0, 1.0)
	_center(str(roundi(t.get("speed", 0.0))), Vector2(936, 204), 66, Color.WHITE, 600); _center("km/h", Vector2(936, 250), 20, Style.DIM)
	_center(t.get("gear", "P"), Vector2(584, 128), 104, Style.YELLOW if s.sim.gearbox.selector == Gearbox.Sel.M else Color.WHITE, 700)
	_center({"eco": "ECO", "normal": "NORMAL", "sport": "SPORT"}[s.sim.mode], Vector2(584, 196), 22, {"eco": Style.GREEN, "normal": Style.DIM, "sport": Style.RED}[s.sim.mode], 600)
	# barras centrais
	var rows := [["Coletor" if s.sim.engine.cfg.aspirated else "Turbo", t.get("boost", 0.0), -0.8, 0.0 if s.sim.engine.cfg.aspirated else 2.0, App.num(t.get("boost", 0.0), 2) + " bar", Style.BLUE], ["Água", t.get("coolant", 20.0), 40.0, 130.0, "%d °C" % roundi(t.get("coolant", 20.0)), Style.RED if d.lights.get("temp", false) else Style.GREEN], ["Combustível", t.get("fuel", 0.0), 0.0, float(s.pkg.value("fuel.tank_l", 50.0)), "%d L" % roundi(t.get("fuel", 0.0)), Style.YELLOW if t.get("fuel", 0.0) < 7.0 else Style.GREEN]]
	var f := Style.font()
	for i in 3:
		var y := 232.0 + i * 46.0; var r: Array = rows[i]
		draw_string(f, Vector2(456, y), r[0], HORIZONTAL_ALIGNMENT_LEFT, -1, 21, Style.DIM); draw_string(f, Vector2(456, y), r[4], HORIZONTAL_ALIGNMENT_RIGHT, 256, 21, Color.WHITE)
		draw_rect(Rect2(456, y + 8, 256, 7), Color("262c31")); draw_rect(Rect2(456, y + 8, 256 * clampf((r[1] - r[2]) / (r[3] - r[2]), 0, 1), 7), r[5])
	_center("%s km" % App.num(s.state.km, 1), Vector2(584, 384), 21, Style.DIM)
	# luzes-espia
	var lt := s.lights
	var tell := [["check", "MOTOR", Style.YELLOW], ["oil", "ÓLEO", Style.RED], ["temp", "TEMP", Style.RED], ["battery", "BAT", Style.RED], ["trans", "CÂMBIO", Style.YELLOW], ["brakes", "FREIO", Style.YELLOW]]
	var test := sweep < 1.0
	var x := 400.0
	for k in tell:
		if test or d.lights.get(k[0], false):
			draw_style_box(Style.box(Color(k[2], 0.18), 4, 2, k[2]), Rect2(x, 34, 66, 26)); _center(k[1], Vector2(x + 33, 47), 15, k[2], 600)
			x += 74.0
	if s.sim.handbrake:
		draw_circle(Vector2(1132, 380), 17, Style.RED, false, 3.0, true); _center("P", Vector2(1132, 380), 22, Style.RED, 700)
	if lt.low:
		_center("FARÓIS", Vector2(60, 388), 18, Style.GREEN, 600)
	if s.sim.abs_active or s.sim.tcs_active or s.sim.esc_active:
		_center("ESC", Vector2(1080, 380), 20, Style.YELLOW, 700)
	for q in [[lt.left or lt.hazard, 474.0, -1.0], [lt.right or lt.hazard, 694.0, 1.0]]:
		if q[0] and s.blink_on:
			draw_colored_polygon(PackedVector2Array([Vector2(q[1] + 22 * q[2], 128), Vector2(q[1] - 4 * q[2], 106), Vector2(q[1] - 4 * q[2], 118), Vector2(q[1] - 20 * q[2], 118), Vector2(q[1] - 20 * q[2], 138), Vector2(q[1] - 4 * q[2], 138), Vector2(q[1] - 4 * q[2], 150)]), Style.GREEN)
	draw_set_transform(Vector2.ZERO, 0.0, Vector2.ONE)
	if _pow < 1.0:
		draw_rect(Rect2(Vector2.ZERO, size), Color(0.02, 0.024, 0.027, 1.0 - _pow))
