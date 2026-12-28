class_name Telemetria
extends Control
## O que a física está fazendo, ao vivo: carga, escorregamento, temperatura e pressão de cada pneu, círculo de aderência e gráficos dos últimos 8 segundos.
## Só lê a simulação. Grava CSV em user://telemetria para comparar carros com tools/telemetria.py.

const JANELA := 8.0
const COLUNAS := "t,km_h,ax_g,ay_g,volante_pedido,volante,roda_graus,giro_graus_s,rola_graus,bico_graus,acelera,freia,rpm,marcha,abs,tcs,esc,fps"
const POR_RODA := ["carga_n", "curso_mm", "fx_n", "fy_n", "kappa", "deriva_graus", "temp_c", "pressao_kpa", "piso"]
var r: Rua
var _h := []                  ## amostras [t, ay, ax, volante pedido, volante, rola]
var _t := 0.0
var _passo := 0.0
var _csv: FileAccess
var _linhas := 0
var nome_csv := ""


func setup(rua: Rua) -> void:
	r = rua; visible = false; mouse_filter = MOUSE_FILTER_IGNORE; set_anchors_preset(PRESET_TOP_RIGHT); offset_left = -548; offset_right = -28; offset_top = 56; offset_bottom = 700


func alterna() -> void:
	visible = not visible; _h.clear()


func gravando() -> bool: return _csv != null


## Começa ou termina a gravação. Devolve o que dizer na tela.
func grava() -> String:
	if _csv:
		_csv.close(); _csv = null
		return "Telemetria salva: %s (%d linhas)" % [ProjectSettings.globalize_path(nome_csv), _linhas]
	DirAccess.make_dir_recursive_absolute("user://telemetria")
	nome_csv = "user://telemetria/%s_%s.csv" % [App.vehicle_id, Time.get_datetime_string_from_system().replace(":", "-")]
	_csv = FileAccess.open(nome_csv, FileAccess.WRITE)
	if _csv == null: return "Não consegui criar o arquivo de telemetria."
	var c := COLUNAS
	for i in 4:
		for k in POR_RODA: c += ",%s_%s" % [k, ["de", "dd", "te", "td"][i]]
	_csv.store_line(c); _linhas = 0; _t = 0.0
	return "Gravando telemetria. Use o mesmo comando para parar."


func _process(dt: float) -> void:
	if r == null or r.parado or not (visible or _csv): return
	_t += dt; _passo += dt
	if _passo < 0.02: return
	_passo = 0.0
	var s := r.s.sim; var ap := s.apoio(); var rola := rad_to_deg(s.roll - ap[2])
	_h.append([_t, s.ay / 9.81, s.ax / 9.81, r.mao.pedido, s.steer, rola])
	while _h.size() > 2 and _h[0][0] < _t - JANELA: _h.pop_front()
	if _csv:
		var l := ["%.3f" % _t, "%.2f" % (s.vx * 3.6), "%.3f" % (s.ax / 9.81), "%.3f" % (s.ay / 9.81), "%.3f" % r.mao.pedido, "%.3f" % s.steer, "%.2f" % rad_to_deg((s.esterco[0] + s.esterco[1]) * .5), "%.2f" % rad_to_deg(s.yaw_rate), "%.2f" % rola,
			"%.2f" % rad_to_deg(s.pitch - ap[1]), "%.2f" % s.pedal, "%.2f" % s.brake, "%d" % s.engine.rpm(), s.gearbox.label(), int(s.abs_active), int(s.tcs_active), int(s.esc_active), Engine.get_frames_per_second()]
		for i in 4:
			l += ["%d" % s.fz[i], "%.1f" % (s.comp[i] * 1000.0), "%d" % s.fx[i], "%d" % s.fy[i], "%.3f" % s.kappa[i], "%.2f" % rad_to_deg(s.alpha[i]), "%.0f" % s.pneu_c[i], "%.0f" % s.pressao(i), s.piso[i]]
		_csv.store_line(",".join(l)); _linhas += 1
	if visible: queue_redraw()


func _exit_tree() -> void:
	if _csv: _csv.close()


func _draw() -> void:
	var s := r.s.sim; var f := Style.font(); var b := Style.font(600); var W := size.x
	draw_style_box(Style.box(Color("0a0d10dc"), 14), Rect2(Vector2.ZERO, size))
	var tx := func(p: Vector2, t: String, c := Style.TXT, px := 15, fo: Font = f) -> void: draw_string(fo, p, t, HORIZONTAL_ALIGNMENT_LEFT, -1, px, c)
	tx.call(Vector2(16, 28), "Telemetria", Color.WHITE, 20, b)
	tx.call(Vector2(W - 250, 28), "física %d Hz   %.1f ms" % [roundi(1.0 / VehicleSim.DT), 1000.0 / maxf(Engine.get_frames_per_second(), 1.0)], Style.DIM)
	if _csv: tx.call(Vector2(140, 28), "● gravando", Style.RED)
	# rodas, no lugar em que ficam no carro visto de cima
	for i in 4:
		var o := Vector2(16 + (i % 2) * 176, 44 + (i / 2) * 104); var usa := clampf(Vector2(s.fx[i], s.fy[i]).length() / maxf(s.fz[i] * float(s.cfg.tire.mu) * s.pega, 1.0), 0.0, 1.0)
		var cor := Style.GREEN.lerp(Style.YELLOW, clampf(usa * 2.0 - .6, 0.0, 1.0)).lerp(Style.RED, clampf(usa * 5.0 - 4.0, 0.0, 1.0))
		draw_rect(Rect2(o, Vector2(168, 96)), Color("ffffff0c")); draw_rect(Rect2(o, Vector2(5, 96)), cor)
		tx.call(o + Vector2(14, 18), ["Diant. esq.", "Diant. dir.", "Tras. esq.", "Tras. dir."][i], Style.DIM, 13)
		tx.call(o + Vector2(14, 40), "%d kg" % (s.fz[i] / 9.81), Color.WHITE, 19, b); tx.call(o + Vector2(92, 40), "%+.0f mm" % (s.comp[i] * 1000.0))
		tx.call(o + Vector2(14, 62), "desliza %.1f°" % absf(rad_to_deg(s.alpha[i])), Style.TXT, 14); tx.call(o + Vector2(110, 62), "%d%%" % clampf(s.kappa[i] * 100.0, -999, 999), Style.TXT, 14)
		tx.call(o + Vector2(14, 84), "%d °C   %.1f psi" % [s.pneu_c[i], s.pressao(i) * .145], Style.RED if s.pneu_c[i] > 115.0 else Style.TXT, 14)
	# círculo de aderência
	var c := Vector2(W - 82, 126); var raio := 62.0
	draw_arc(c, raio, 0, TAU, 48, Color("ffffff40"), 1.5, true); draw_arc(c, raio * .5, 0, TAU, 40, Color("ffffff20"), 1.0, true)
	for q in _h.slice(maxi(_h.size() - 60, 0)): draw_circle(c + Vector2(q[1], q[2]).limit_length(1.4) * raio / 1.2, 1.6, Color(Style.YELLOW, .35))
	draw_circle(c + Vector2(s.ay / 9.81, s.ax / 9.81).limit_length(1.4) * raio / 1.2, 5.0, Style.YELLOW)
	tx.call(c + Vector2(-62, 88), "lado %.2f g" % absf(s.ay / 9.81)); tx.call(c + Vector2(-62, 106), "frente %.2f g" % (s.ax / 9.81))
	var x := W - 146.0
	for q in [["ABS", s.abs_active], ["TC", s.tcs_active], ["ESC", s.esc_active]]:
		tx.call(Vector2(x, 252), q[0], Style.YELLOW if q[1] else Color("ffffff40"), 15, b); x += 48
	_grafico(Rect2(16, 268, W - 32, 108), "Aceleração de lado (g)", [[1, Style.YELLOW]], 1.3)
	_grafico(Rect2(16, 388, W - 32, 108), "Volante: pedido e aplicado", [[3, Style.DIM], [4, Style.GREEN]], 1.0)
	_grafico(Rect2(16, 508, W - 32, 108), "Inclinação da carroceria (graus)", [[5, Color("6fb7ff")]], 6.0)


func _grafico(q: Rect2, nome: String, linhas: Array, esc: float) -> void:
	draw_rect(q, Color("ffffff0a")); draw_line(q.position + Vector2(0, q.size.y * .5), q.position + Vector2(q.size.x, q.size.y * .5), Color("ffffff28"))
	draw_string(Style.font(), q.position + Vector2(8, 18), nome, HORIZONTAL_ALIGNMENT_LEFT, -1, 13, Style.DIM)
	if _h.size() < 3: return
	for l in linhas:
		var p := PackedVector2Array()
		for a in _h: p.append(q.position + Vector2(q.size.x * (1.0 - (_t - a[0]) / JANELA), q.size.y * (.5 - clampf(a[l[0]] / esc, -1.0, 1.0) * .48)))
		draw_polyline(p, l[1], 1.8, true)
