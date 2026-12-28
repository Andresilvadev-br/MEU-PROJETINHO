extends "res://tests/dinamica.gd"
## Curva como o jogador faz: analógico no fundo, de repente, a 20..120 km/h, com o pé segurando a velocidade, solto e no fundo.
## Compara o raio que o carro faz com o menor raio que a aderência dele permite. Grava .tools/logs/curvas_<id>.csv
## godot --headless --path . -s tests/curvas.gd -- carro=<id> [quanto=1.0] [tecla] [chuva] [piso=1]


func _mede(id: String) -> void:
	print("== ", id); linhas.append(id)
	var arg := OS.get_cmdline_user_args(); var quanto := 1.0; var piso := 1
	for a in arg:
		if a.begins_with("quanto="): quanto = float(a.get_slice("=", 1))
		if a.begins_with("piso="): piso = int(a.get_slice("=", 1))
	var f := FileAccess.open("res://../.tools/logs/curvas_%s.csv" % id, FileAccess.WRITE)
	f.store_line("km_h,pe,t,vx,ay_g,volante,roda_graus,deriva_f,deriva_r,rola,esc,tcs,fz0,fz1,fz2,fz3")
	for pe in ["segura", "solto", "fundo"]:
		for kmh in [20, 40, 60, 80, 100, 120]:
			var s := carro(id, piso); s.pega = float(App_pega(arg)); s.esc_on = not arg.has("semesc"); s.esc_nivel = 2; s.chao.agua = 1.0 if arg.has("chuva") else 0.0
			a(s, kmh, 2.0); var m := Condutor.new(); m.ajuda = 1
			var mu: float = s.cfg.tire.mu * float(s.cfg.tire.get("lateral", 1.0)) * s.pega * float(s.cfg.tire_grip) * s.chao.aderencia(piso); var g_max := 0.0; var t63 := 0.0; var esc := 0; var n := 0; var gs := []; var rola := 0.0; var vfim := 0.0; var rmin := 1.0e9; var af := 0.0; var ar := 0.0; var gira := 0.0; var g_med := 0.0
			for i in int(3.0 / DT):
				if i % 8 == 0: m.vira(DT * 8, s, quanto, arg.has("tecla"))
				if pe == "segura": _mantem(s, kmh)
				else: s.pedal = 1.0 if pe == "fundo" else 0.0
				s.step(DT); var ay: float = s.ay / 9.81; gs.append(ay)
				if i % 25 == 0: f.store_line(",".join([kmh, pe, "%.3f" % (i * DT), "%.2f" % s.vx, "%.3f" % ay, "%.3f" % s.steer, "%.2f" % rad_to_deg(s.esterco[0]), "%.2f" % rad_to_deg(s.alpha[0]), "%.2f" % rad_to_deg(s.alpha[2]), "%.2f" % rad_to_deg(s.roll), int(s.esc_active), int(s.tcs_active), int(s.fz[0]), int(s.fz[1]), int(s.fz[2]), int(s.fz[3])]))
				if i * DT > 1.0:
					n += 1; g_med += ay; esc += int(s.esc_active); rmin = minf(rmin, absf(s.vx / maxf(absf(s.yaw_rate), .001))); af += absf(s.alpha[0]); ar += absf(s.alpha[2]); gira += absf(s.esterco[0])
				g_max = maxf(g_max, ay)
			for i in gs.size():
				if gs[i] > g_max * .9: t63 = i * DT; break
			var v0: float = kmh / 3.6; var rl: float = maxf(v0 * v0 / (mu * 9.81), s.cfg.chassis.wheelbase / tan(deg_to_rad(s.cfg.steering.max_wheel_deg)))
			print("  %-6s %3d km/h  raio %5.1f m (limite %5.1f)  pico %.2f médio %.2f g  90%% em %.2f s  roda %4.1f°  deriva f %4.1f° t %4.1f°  ESC %2d%%  sai a %3.0f km/h" % [pe, kmh, rmin, rl, g_max, g_med / n, t63, rad_to_deg(gira / n), rad_to_deg(af / n), rad_to_deg(ar / n), 100 * esc / n, s.vx * 3.6])


func App_pega(arg: PackedStringArray) -> float:
	for a in arg:
		if a.begins_with("pega="): return float(a.get_slice("=", 1))
	return 1.2


func _compara() -> void: pass
