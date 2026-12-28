extends SceneTree
## Mede como cada carro se comporta, sem tela: aderência, rolagem, resposta, estabilidade, pulo e custo da física.
## godot --headless --path . -s tests/dinamica.gd [-- carro=<id>] [fixo]     "fixo" = sem o Condutor (esterço direto)

const DT := VehicleSim.DT
var falhas := 0
var linhas := []


func ok(n: String, v: bool, x := "") -> void:
	if not v: falhas += 1
	print("%s %s  %s" % ["[ok]   " if v else "[FALHA]", n, x])


func _init() -> void:
	var ids := VehiclePackage.list_ids()
	for a in OS.get_cmdline_user_args():
		if a.begins_with("carro="): ids = [a.get_slice("=", 1)]
	for id in ids: _mede(id)
	if linhas.size() > 1: _compara()
	if linhas.is_empty(): falhas += 1
	print("RESULTADO: %d falha(s)" % falhas)
	quit(1 if falhas else 0)


func plano(tipo := 1) -> Chao:
	var c := Chao.new()
	var h := PackedFloat32Array(); h.resize(Chao.N * Chao.N); h.fill(0.0)
	var p := PackedByteArray(); p.resize(Chao.NS * Chao.NS); p.fill(tipo)
	var d := {"h": h, "p": p, "d": PackedFloat32Array(), "o": PackedFloat32Array(), "lomb": PackedFloat32Array(), "grade": {}}
	for y in range(-14, 15):
		for x in range(-14, 15): c.setores[Vector2i(x, y)] = d
	return c


func carro(id: String, tipo := 1, build := {}) -> VehicleSim:
	var pkg := VehiclePackage.open(id)
	PartsCatalog.select(pkg)
	var b := PartsCatalog.stage_build(pkg, "stock"); b.merge(build, true)
	var r := BuildResolver.resolve(pkg, b)
	var s := VehicleSim.new(); s.configure(r)
	s.damage = DamageModel.new(); s.damage.configure(r, b)
	s.engine.ethanol = 1.0; s.engine.reset_temperatures(true); s.chao = plano(tipo); s.poe(0, 0, 0)
	for q in OS.get_cmdline_user_args():
		if q.begins_with("pega="): s.pega = float(q.get_slice("=", 1))      # estilo de direção da rua
	s.engine.ignition = true; s.engine.starter = true
	for i in 600: s.step(DT)
	s.engine.starter = false; s.gearbox.select(Gearbox.Sel.D, 0.0)
	return s


func a(s: VehicleSim, kmh: float, seg := 1.5) -> void:
	s.set_speed(kmh / 3.6)
	for i in int(seg / DT): _mantem(s, kmh); s.step(DT)


func _mantem(s: VehicleSim, kmh: float) -> void:
	s.pedal = clampf(0.15 + (kmh / 3.6 - s.vx) * 0.25, 0.0, 1.0)


func beta(s: VehicleSim) -> float:
	return rad_to_deg(atan2(s.vy, maxf(s.vx, 3.0)))


func _mede(id: String) -> void:
	print("== ", id)
	var m := {"id": id}
	# curva de raio crescente a 80 km/h
	var s := carro(id); s.esc_on = false; a(s, 80.0)
	var L: float = s.cfg.chassis.wheelbase; var g := 0.0; var st := 0.0; var k := []; m.rola = 0.0
	for i in int(12.0 / DT):
		st += DT * 0.035; s.steer = st; _mantem(s, 80.0); s.step(DT)
		var ay := s.yaw_rate * s.vx / 9.81; g = maxf(g, ay)
		if ay > 0.4 and m.rola == 0.0: m.rola = absf(rad_to_deg(s.roll)); m.sub = rad_to_deg(st * deg_to_rad(s.cfg.steering.max_wheel_deg) - L * s.yaw_rate / s.vx) / ay
	m.g = g
	# degrau de volante a 100 km/h, até perto de 0,4 g
	s = carro(id); s.esc_on = false; a(s, 100.0)
	var alvo := (L * 0.4 * 9.81 / pow(100 / 3.6, 2) + deg_to_rad(m.get("sub", 2.0)) * 0.4) / deg_to_rad(s.cfg.steering.max_wheel_deg)
	var r := []
	for i in int(3.0 / DT): s.steer = move_toward(s.steer, alvo, DT * 2.0); _mantem(s, 100.0); s.step(DT); r.append(s.yaw_rate)
	var fim: float = r[-1]; var pico: float = r.max(); m.sobe = 0.0
	for i in r.size():
		if r[i] > fim * 0.8: m.sobe = i * DT; break
	m.passa = (pico / fim - 1.0) * 100.0
	# tirar o pé no meio da curva
	s = carro(id); s.esc_on = false; a(s, 90.0); var bm := 0.0
	for i in int(5.0 / DT):
		s.steer = move_toward(s.steer, alvo * 1.9, DT); 
		if i * DT < 2.5: _mantem(s, 90.0)
		else: s.pedal = 0.0
		s.step(DT); bm = maxf(bm, absf(beta(s)))
	m.solta = bm
	# teclado no batente, para um lado e depois para o outro
	for v in [60.0, 100.0, 160.0]:
		for modo in ([[2, 2], [0, 0]] if ClassDB.class_exists("Node") else []):
			s = carro(id); _assist(s, modo[1]); a(s, v); bm = 0.0; var gm := 0.0; var c: Variant = _condutor(modo[0])
			for i in int(6.0 / DT):
				var t := i * DT; var tecla := 1.0 if t < 1.6 else (-1.0 if t < 3.2 else 0.0)
				if c and i % 8 == 0: c.vira(DT * 8.0, s, tecla, true)
				elif c == null: s.steer = tecla * 0.2
				_mantem(s, v); s.step(DT); bm = maxf(bm, absf(beta(s))); gm = maxf(gm, absf(s.ay) / 9.81)
			m["desvio%d_%s" % [v, "completa" if modo[0] else "sem"]] = bm
			if modo[0]: m["g%d" % v] = gm; m["reto%d" % v] = absf(s.yaw_rate)
	# frear no meio da curva
	s = carro(id); a(s, 90.0); bm = 0.0
	for i in int(5.0 / DT):
		s.steer = move_toward(s.steer, alvo * 1.4, DT)
		if i * DT < 1.5: _mantem(s, 90.0)
		else: s.pedal = 0.0; s.brake = 1.0
		s.step(DT); bm = maxf(bm, absf(beta(s)) if s.vx > 6.0 else 0.0)
	m.freia_curva = bm; m.freou = s.vx < 0.6
	# mergulho na freada e recuo na arrancada
	s = carro(id); a(s, 90.0); var p0 := s.pitch; m.merg = 0.0; s.pedal = 0.0; s.brake = 1.0
	for i in int(1.2 / DT): s.step(DT); m.merg = maxf(m.merg, rad_to_deg(p0 - s.pitch))
	# pulo: solto de 0,8 m a 80 km/h
	s = carro(id); a(s, 80.0); s.heave += 0.8; var pm := 0.0; var rm := 0.0; var volta := 0.0; var ar := 0.0
	for i in int(4.0 / DT):
		s.step(DT); pm = maxf(pm, absf(s.pitch)); rm = maxf(rm, absf(s.roll)); ar = maxf(ar, s.no_ar)
		if absf(s.heave_v) > 0.12: volta = i * DT
	m.pulo = volta; m.pulo_p = rad_to_deg(pm); m.pulo_r = rad_to_deg(rm)
	# custo
	s = carro(id); a(s, 90.0, 0.5); s.steer = 0.05; var t0 := Time.get_ticks_usec()
	for i in 5000: s.step(DT)
	m.us = (Time.get_ticks_usec() - t0) / 5000.0
	print("   ", ", ".join(m.keys().filter(func(q): return q != "id").map(func(q): return "%s %s" % [q, ("%.2f" % m[q]) if m[q] is float else str(m[q])])))
	ok("aderência lateral de carro de rua", m.g > 0.78 * s.pega and m.g < 1.12 * s.pega, "%.2f g" % m.g)
	ok("tende a abrir a curva, sem exagero", m.sub > 0.5 and m.sub < 5.5, "%.1f graus por g" % m.sub)
	ok("carroceria inclina de verdade", m.rola > 0.9 and m.rola < 3.5, "%.1f graus a 0,4 g" % m.rola)
	ok("responde sem ser instantâneo", m.sobe > 0.08 and m.sobe < 0.45 and m.passa < 30.0, "%.2f s, passa %.0f%%" % [m.sobe, m.passa])
	ok("tirar o pé na curva não roda", m.solta < 9.0, "%.1f graus" % m.solta)
	for v in [60, 100, 160]:
		ok("desvio brusco a %d com ajuda" % v, m["desvio%d_completa" % v] < 11.0 and m["g%d" % v] > 0.6 and m["reto%d" % v] < 0.12, "deriva %.1f graus, %.2f g" % [m["desvio%d_completa" % v], m["g%d" % v]])
	ok("frear na curva não roda", m.freia_curva < 9.0 and m.freou, "%.1f graus" % m.freia_curva)
	ok("mergulha ao frear", m.merg > 0.6 and m.merg < 3.5, "%.1f graus" % m.merg)
	ok("assenta depois do pulo", m.pulo < 1.8 and m.pulo_p < 14.0 and m.pulo_r < 6.0, "%.1f s, bico %.0f graus" % [m.pulo, m.pulo_p])
	ok("física cabe no quadro", m.us * 8.4 < 1500.0, "%.0f us por passo, %.2f ms por quadro a 60" % [m.us, m.us * 8.34 / 1000.0])
	linhas.append(m)


func _assist(s: VehicleSim, n: int) -> void:
	s.esc_on = n > 0; s.tcs_on = n > 0


func _condutor(ajuda: int) -> Variant:
	if "fixo" in OS.get_cmdline_user_args() or not ResourceLoader.exists("res://modules/physics/condutor.gd"): return null
	var c: Variant = load("res://modules/physics/condutor.gd").new(); c.ajuda = ajuda; return c


func _compara() -> void:
	for q in [["g", 0.01], ["rola", 0.15], ["sub", 0.15], ["sobe", 0.004], ["merg", 0.1]]:
		var v := linhas.map(func(l): return l[q[0]]); ok("carros diferentes em %s" % q[0], v.max() - v.min() > q[1], str(v.map(func(x): return snappedf(x, 0.01))))
