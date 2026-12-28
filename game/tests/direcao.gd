extends "res://tests/dinamica.gd"
## Mede a direção como quem joga sente, com a alavanca do controle e as ajudas de série: quanto o carro vira, em quanto tempo
## e se continua virando acelerando ou freando. godot --headless --path . -s tests/direcao.gd [-- carro=<id>] [tecla] [chuva]

func _mede(id: String) -> void:
	var tecla := "tecla" in OS.get_cmdline_user_args(); var esc := 2; var curso := 1.0; var expo := 1.25; var pega := 1.2
	for x in OS.get_cmdline_user_args():
		if x.begins_with("esc="): esc = int(x.get_slice("=", 1))
		if x.begins_with("pega="): pega = float(x.get_slice("=", 1))
		if x.begins_with("curso="): curso = float(x.get_slice("=", 1))
		if x.begins_with("expo="): expo = float(x.get_slice("=", 1))
	print("== ", id, "  (g de curva; tempo até 80%; ângulo da roda)")
	for modo in ["neutro", "fundo", "freio"]:
		var l := ""; var vf := []
		for v in [30.0, 50.0, 80.0, 120.0, 160.0]:
			var s := carro(id); var c := Condutor.new(); Condutor.aplica(s, {"esc": esc, "pega": pega})
			a(s, v); var g := []; var rumo := s.yaw; var y := []; var t_esc := 0; var t_tcs := 0; var est := 0.0; var der := 0.0; var fim := 0.0
			for i in int(2.5 / DT):
				if i % 8 == 0:
					c.vira(DT * 8.0, s, Condutor.alavanca(curso, 0.0, expo), tecla)
					if modo == "neutro": _mantem(s, v)
					else: c.pedais(DT * 8.0, s, 1.0 if modo == "fundo" else 0.0, 0.6 if modo == "freio" else 0.0, tecla)
				s.step(DT); g.append(absf(s.ay) / 9.81); der = maxf(der, absf(beta(s))); y.append(absf(s.yaw_rate)); t_esc += int(s.esc_active); t_tcs += int(s.tcs_active); est = maxf(est, absf(rad_to_deg(s.esterco[0])))
				if i == int(1.5 / DT): fim = rad_to_deg(absf(s.yaw + atan2(s.vy, s.vx) - rumo))
			vf.append(roundi(s.vx * 3.6)); var alvo: float = y.slice(int(0.8 / DT), int(1.4 / DT)).max(); var t80 := 0.0
			for i in y.size():
				if y[i] > alvo * 0.8: t80 = i * DT; break
			l += "| %3d: %.2fg %.2fs %3.0f° em 1,5s roda %2.0f° deriva %2.0f° esc %2d%% tcs %2d%% " % [v, _media(g.slice(int(0.5 / DT), int(1.5 / DT))), t80, fim, est, der, t_esc * 100 / y.size(), t_tcs * 100 / y.size()]
		print("%-7s" % modo, l); print("   velocidade no fim: ", vf)
	linhas.append({"id": id})


func _media(v: Array) -> float:
	return v.reduce(func(q, x): return q + x, 0.0) / v.size()


func _compara() -> void:
	pass
