class_name DynoGraph
extends Control
## Gráfico do dinamômetro: potência em cima, torque embaixo, mesma escala de rotação.
## Eixos separados evitam comparar cv com kgfm na mesma régua.

var runs := []                 ## [{curve, color, label, dashed}]
var live := []                 ## amostras da puxada em andamento [rpm, cv, nm]
var title := ""
var show_wheel := true
var big := false
var _hover := -1.0


func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_PASS
	resized.connect(queue_redraw)


func set_runs(r: Array) -> void:
	runs = r
	queue_redraw()


func _gui_input(e: InputEvent) -> void:
	if e is InputEventMouseMotion:
		_hover = e.position.x
		queue_redraw()


func _notification(w: int) -> void:
	if w == NOTIFICATION_MOUSE_EXIT:
		_hover = -1.0
		queue_redraw()


func _nice(m: float) -> float:
	var p := pow(10.0, floorf(log(maxf(m, 1e-3)) / log(10.0)))
	for k in [1.0, 1.2, 1.6, 2.0, 2.4, 3.2, 4.0, 6.0, 8.0]:       # sempre dá divisões redondas
		if m <= k * p:
			return k * p
	return 10.0 * p


func _draw() -> void:
	var f := Style.font()
	var fs := 26 if big else 15
	var ml := 74.0 if big else 46.0
	var top := (58.0 if big else 30.0) if title != "" or not runs.is_empty() else 14.0
	var bottom := 44.0 if big else 26.0
	var gap := 40.0 if big else 24.0
	var h := (size.y - top - bottom - gap)
	var a := Rect2(ml, top, size.x - ml - 16.0, h * 0.58)
	var b := Rect2(ml, a.end.y + gap, a.size.x, h * 0.42)
	var pmax := 0.0; var tmax := 0.0; var rmin := 1500.0; var rmax := 6500.0
	for r in runs:
		for c in r.curve:
			pmax = maxf(pmax, c.engine_cv); tmax = maxf(tmax, App.torque(c.torque_nm)); rmax = maxf(rmax, c.rpm); rmin = minf(rmin, c.rpm)
	for s in live:
		pmax = maxf(pmax, s[1]); tmax = maxf(tmax, App.torque(s[2])); rmax = maxf(rmax, s[0])
	if pmax < 1.0:
		pmax = 140.0; tmax = App.torque(210.0)
	pmax = _nice(pmax * 1.06); tmax = _nice(tmax * 1.10); rmin = floorf(rmin / 500.0) * 500.0; rmax = ceilf(rmax / 500.0) * 500.0
	var X := func(r: float) -> float: return a.position.x + (r - rmin) / (rmax - rmin) * a.size.x
	for pane in [[a, pmax, "cv"], [b, tmax, "kgfm" if App.settings.torque_unit == "kgfm" else "N·m"]]:
		var q: Rect2 = pane[0]
		var n := 4
		for i in n + 1:
			var y := q.end.y - q.size.y * i / n
			draw_line(Vector2(q.position.x, y), Vector2(q.end.x, y), Color(1, 1, 1, 0.16 if i == 0 else 0.06), 1.0)
			draw_string(f, Vector2(0, y + fs * 0.36), App.num(pane[1] * i / n, 0 if pane[1] > 20 else 1), HORIZONTAL_ALIGNMENT_RIGHT, ml - 10, fs, Style.DIM)
		draw_string(f, Vector2(q.position.x + 6, q.position.y + fs * 0.9), "Potência (%s)" % pane[2] if pane[2] == "cv" else "Torque (%s)" % pane[2], HORIZONTAL_ALIGNMENT_LEFT, -1, fs, Style.DIM)
	var step := 1000.0
	var r0 := ceilf(rmin / step) * step
	while r0 <= rmax:
		var x: float = X.call(r0)
		draw_line(Vector2(x, a.position.y), Vector2(x, b.end.y), Color(1, 1, 1, 0.05), 1.0)
		draw_string(f, Vector2(x - 40, b.end.y + fs * 1.25) if r0 + step <= rmax else Vector2(minf(x + 40, size.x) - 120, b.end.y + fs * 1.25), App.num(r0 / 1000.0) + (" mil rpm" if r0 + step > rmax else ""), HORIZONTAL_ALIGNMENT_CENTER if r0 + step <= rmax else HORIZONTAL_ALIGNMENT_RIGHT, 80 if r0 + step <= rmax else 120, fs, Style.DIM)
		r0 += step
	var lx := ml
	if title != "":
		draw_string(Style.font(600), Vector2(ml, top - (24 if big else 12)), title, HORIZONTAL_ALIGNMENT_LEFT, -1, fs + 4, Style.TXT)
		lx += Style.font(600).get_string_size(title, HORIZONTAL_ALIGNMENT_LEFT, -1, fs + 4).x + 24
	var w := 4.0 if big else 2.4
	for r in runs:
		var p1 := PackedVector2Array(); var p2 := PackedVector2Array(); var p3 := PackedVector2Array()
		for c in r.curve:
			var x: float = X.call(c.rpm)
			p1.append(Vector2(x, a.end.y - c.engine_cv / pmax * a.size.y)); p2.append(Vector2(x, b.end.y - App.torque(c.torque_nm) / tmax * b.size.y)); p3.append(Vector2(x, a.end.y - c.wheel_cv / pmax * a.size.y))
		if p1.size() > 1:
			draw_polyline(p1, r.color, w, true); draw_polyline(p2, r.color, w, true)
			if show_wheel and runs.size() == 1:
				for i in range(0, p3.size() - 1, 2):
					draw_line(p3[i], p3[i + 1], Color(r.color, 0.6), w * 0.7, true)
				draw_string(f, p3[p3.size() / 2] + Vector2(6, fs * 1.4), "na roda", HORIZONTAL_ALIGNMENT_LEFT, -1, fs, Color(r.color, 0.8))
		if r.get("label", "") != "":
			draw_rect(Rect2(lx, top - (36 if big else 21), fs, 4 if big else 3), r.color)
			draw_string(f, Vector2(lx + fs + 6, top - (26 if big else 14)), r.label, HORIZONTAL_ALIGNMENT_LEFT, -1, fs, Style.TXT)
			lx += fs + 22 + f.get_string_size(r.label, HORIZONTAL_ALIGNMENT_LEFT, -1, fs).x
	if live.size() > 1:
		var l1 := PackedVector2Array(); var l2 := PackedVector2Array()
		for s in live:
			l1.append(Vector2(X.call(s[0]), a.end.y - maxf(s[1], 0) / pmax * a.size.y)); l2.append(Vector2(X.call(s[0]), b.end.y - maxf(App.torque(s[2]), 0) / tmax * b.size.y))
		draw_polyline(l1, Style.YELLOW, w, true); draw_polyline(l2, Style.YELLOW, w, true); draw_circle(l1[-1], w * 1.8, Style.YELLOW); draw_circle(l2[-1], w * 1.8, Style.YELLOW)
	elif runs.is_empty():
		draw_string(f, a.position + Vector2(0, a.size.y * 0.55), "Nenhum teste feito. Ligue o motor e inicie uma puxada.", HORIZONTAL_ALIGNMENT_CENTER, a.size.x, fs + 2, Style.DIM)
	# leitura sob o cursor
	if _hover > a.position.x and _hover < a.end.x and not runs.is_empty():
		var rpm := rmin + (_hover - a.position.x) / a.size.x * (rmax - rmin)
		draw_line(Vector2(_hover, a.position.y), Vector2(_hover, b.end.y), Color(1, 1, 1, 0.35), 1.0)
		var lines := ["%d rpm" % (roundi(rpm / 100.0) * 100)]; var cols := [Style.TXT]
		for r in runs:
			var best: Dictionary = {}
			for c in r.curve:
				if best.is_empty() or absf(c.rpm - rpm) < absf(best.rpm - rpm):
					best = c
			if not best.is_empty():
				lines.append("%s cv   %s" % [App.num(best.engine_cv), App.torque_text(best.torque_nm)]); cols.append(r.color)
		var tw := 0.0
		for l in lines:
			tw = maxf(tw, f.get_string_size(l, HORIZONTAL_ALIGNMENT_LEFT, -1, fs + 1).x)
		var bx := Rect2(minf(_hover + 12, a.end.x - tw - 20), a.position.y + 6, tw + 20, lines.size() * (fs + 7) + 10)
		draw_style_box(Style.box(Color("0b0d0fee"), 4), bx)
		for i in lines.size():
			draw_string(f, bx.position + Vector2(10, 8 + fs + i * (fs + 7) - 2), lines[i], HORIZONTAL_ALIGNMENT_LEFT, -1, fs + 1, cols[i])
