extends "res://tests/dinamica.gd"
## Compara frequências da física: o que muda no resultado e quanto custa. Serve para escolher o passo com número, não com palpite.
## godot --headless --path . -s tests/passo.gd [-- carro=<id>]

const TAXAS := [1000, 500, 333, 250, 200, 125]


func _mede(id: String) -> void:
	print("== ", id)
	var ref := {}
	for hz in TAXAS:
		var m := _roda(id, 1.0 / hz)
		if hz == 1000: ref = m
		var pior := 0.0; var qual := ""
		for k in ["s0_100", "freio", "giro", "asfalto_ruim", "queda"]:
			var e := absf(m[k] - ref[k]) / maxf(absf(ref[k]), 0.01)
			if e > pior or not is_finite(m[k]): pior = e if is_finite(m[k]) else INF; qual = k
		print("%4d Hz  0-100 %.2f s  100-0 %.1f m  curva %.1f grau/s  carga da roda no piso ruim %.0f N  queda %.3f m  %.0f us/passo  %.2f ms por quadro a 60  maior desvio %.1f%% (%s)" % [hz, m.s0_100, m.freio, m.giro, m.asfalto_ruim, m.queda, m.us, m.us * hz / 60000.0, pior * 100.0, qual])
		if hz == 500: ok("500 Hz fiel ao de 1000 Hz", pior < 0.05, "%.1f%% em %s" % [pior * 100.0, qual])
	linhas.append(id)


func _compara() -> void: pass


func _roda(id: String, dt: float) -> Dictionary:
	var m := {}
	var s := carro(id); s.w.fill(0.0); s.vx = 0.0
	var t := 0.0; s.pedal = 1.0
	while s.vx < 100.0 / 3.6 and t < 40.0: s.step(dt); t += dt
	m.s0_100 = t
	s.pedal = 0.0; s.brake = 1.0; s.distance = 0.0; t = 0.0
	while s.vx > 0.3 and t < 20.0: s.step(dt); t += dt
	m.freio = s.distance
	s = carro(id); a(s, 80.0); t = 0.0; var soma := 0.0; var n := 0
	while t < 5.0:
		s.steer = minf(t * 0.05, 0.05); _mantem(s, 80.0); s.step(dt); t += dt
		if t > 3.5: soma += rad_to_deg(s.yaw_rate); n += 1
	m.giro = soma / n
	s = carro(id, 3); a(s, 60.0); t = 0.0; var q := 0.0; n = 0; var media := 0.0
	while t < 5.0:
		_mantem(s, 60.0); s.step(dt); t += dt; media += s.fz[0]; q += s.fz[0] * s.fz[0]; n += 1
	media /= n; m.asfalto_ruim = sqrt(maxf(q / n - media * media, 0.0))
	s = carro(id); s.heave += 0.6; t = 0.0; var baixo := 9.0
	while t < 2.0: s.step(dt); t += dt; baixo = minf(baixo, s.heave)
	m.queda = baixo
	s = carro(id); a(s, 80.0); var t0 := Time.get_ticks_usec()
	for i in 1500: s.step(dt)
	m.us = (Time.get_ticks_usec() - t0) / 1500.0
	return m
