extends SceneTree
## Câmbio de embreagem, sem tela: os três modos do manual e o arranque do automatizado de dupla embreagem.
## godot --headless --path . -s tests/manual.gd [-- carro=<id>]     sem carro manual na lista, empresta o câmbio a um carro existente

const DT := VehicleSim.DT
var falhas := 0
var id := ""


func ok(n: String, v: bool, x := "") -> void:
	if not v: falhas += 1
	print("%s %s  %s" % ["[ok]   " if v else "[FALHA]", n, x])


func _init() -> void:
	for a in OS.get_cmdline_user_args():
		if a.begins_with("carro="): id = a.get_slice("=", 1)
	if id == "": id = "ronda_civico_20"
	_sozinho(); _semi(); _inteiro(); _dupla()
	print("RESULTADO: %d falha(s)" % falhas)
	quit(1 if falhas else 0)


func carro(tipo := "manual") -> VehicleSim:
	var pkg := VehiclePackage.open(id)
	PartsCatalog.select(pkg)
	var b := PartsCatalog.stage_build(pkg, "stock")
	var r := BuildResolver.resolve(pkg, b)
	if r.gearbox.type != tipo:
		r.gearbox.merge({"type": tipo, "ratios": [3.73, 2.05, 1.36, 1.03, 0.82], "final_drive": 4.2, "reverse_ratio": 3.4, "shift_time_s": 0.30 if tipo == "manual" else 0.12, "efficiency": 0.95}, true)
		r.converter.lockup_capacity_nm = maxf(300.0, r.converter.lockup_capacity_nm)      # embreagem que o motor deste carro pede
	var s := VehicleSim.new(); s.configure(r)
	s.damage = DamageModel.new(); s.damage.configure(r, b)
	s.engine.ethanol = 1.0; s.engine.reset_temperatures(true); s.engine.ignition = true; s.engine.starter = true
	anda(s, 1.2); s.engine.starter = false; anda(s, 1.0)
	return s


func anda(s: VehicleSim, t: float) -> void:
	for i in int(t / DT): s.step(DT)


func ate(s: VehicleSim, kmh: float, lim: float) -> float:
	var t := 0.0
	while s.vx * 3.6 < kmh and t < lim: s.step(DT); t += DT
	return t


func _sozinho() -> void:
	var s := carro()
	ok("parado em ponto morto, mostrador", s.gearbox.label() == "N", s.gearbox.label())
	s.gearbox.select(Gearbox.Sel.D, 0.0); anda(s, 2.0)
	ok("primeira engatada, parado, motor vivo", s.engine.running and absf(s.vx) < 0.15, "%d rpm, %.2f m/s" % [s.engine.rpm(), s.vx])
	s.pedal = 0.12; anda(s, 4.0)
	ok("arranca macio com pouco pedal", s.engine.running and s.vx > 1.0, "%.1f km/h" % (s.vx * 3.6))
	s.pedal = 1.0; var t := ate(s, 100.0, 30.0)
	ok("o jogo troca sozinho até 100 km/h", s.gearbox.gear >= 2 and t < 16.0, "%.1f s, %sª, embreagem %.2f" % [t, s.gearbox.label(), s.coupling.engagement])
	s.pedal = 0.0; s.brake = 0.5; anda(s, 9.0)
	ok("para sem morrer e volta à primeira", s.engine.running and s.gearbox.gear == 1, "%d rpm, marcha %s" % [s.engine.rpm(), s.gearbox.label()])


func _semi() -> void:
	var s := carro(); s.gearbox.manda = true
	ok("subir do ponto morto engata a primeira", s.gearbox.alavanca(1, 0.0, 0.0) and s.gearbox.gear == 1)
	anda(s, 0.5); s.pedal = 1.0; anda(s, 9.0)
	ok("não troca pelo jogador", s.gearbox.gear == 1 and s.engine.rpm() > s.gearbox.rpm_red * 0.9, "%d rpm" % s.engine.rpm())
	ok("sobe para a segunda", s.gearbox.alavanca(1, s.vx, s.giro_roda()))
	anda(s, 0.7); var r1 := s.engine.rpm()
	ok("giro casa com a segunda depois da troca", absf(r1 - s.turbine_rpm) < 120.0 and s.gearbox.gear == 2, "motor %d, roda %d" % [r1, s.turbine_rpm])
	s.pedal = 0.6; anda(s, 1.0); s.gearbox.alavanca(1, s.vx, s.giro_roda()); anda(s, 2.0); s.gearbox.alavanca(1, s.vx, s.giro_roda()); anda(s, 2.0)
	ok("ré andando é recusada", s.gearbox.gear == 4 and not s.gearbox.select(Gearbox.Sel.R, s.vx))
	var g := 4
	while s.gearbox.alavanca(-1, s.vx, s.giro_roda()):
		g -= 1; s.step(DT)
		while s.gearbox.shifting(): s.step(DT)
		if g < 1: break
	ok("redução que estouraria o motor é recusada", g >= 1 and s.turbine_rpm < s.gearbox.rpm_cut, "parou em %d com %d rpm" % [g, s.turbine_rpm])
	s.gearbox.select(Gearbox.Sel.N, s.vx); s.gearbox.alavanca(1, s.vx, s.giro_roda()); anda(s, 0.6)
	ok("do ponto morto andando entra a marcha da velocidade", s.gearbox.gear > 1 and s.turbine_rpm < s.gearbox.rpm_red, "marcha %s a %.0f km/h" % [s.gearbox.label(), s.vx * 3.6])
	s.pedal = 0.0; s.brake = 0.6; anda(s, 10.0)
	ok("parou: motor vivo e primeira", s.engine.running and s.gearbox.gear == 1, "%d rpm" % s.engine.rpm())
	s.gearbox.alavanca(-1, s.vx, 0.0); s.gearbox.alavanca(-1, s.vx, 0.0); s.brake = 0.0; s.pedal = 0.3; anda(s, 3.0)
	ok("ré", s.gearbox.label() == "R" and s.vx < -0.8, "%.1f km/h" % (s.vx * 3.6))


func _inteiro() -> void:
	var s := carro(); s.gearbox.manda = true; s.pe_proprio = true
	s.clutch_pedal = 1.0; s.gearbox.alavanca(1, 0.0, 0.0); anda(s, 1.0)
	ok("pedal no fundo segura o motor vivo", s.engine.running)
	s.clutch_pedal = 0.0; anda(s, 1.5)
	ok("soltar de uma vez sem acelerar mata o motor", not s.engine.running, "%d rpm" % s.engine.rpm())
	s.clutch_pedal = 1.0; s.engine.starter = true; anda(s, 1.2); s.engine.starter = false
	ok("pega de novo com a embreagem pisada, engatado", s.engine.running, "%d rpm" % s.engine.rpm())
	s.pedal = 0.35
	for i in int(1.6 / DT): s.clutch_pedal = maxf(1.0 - i * DT / 1.4, 0.0); s.step(DT)
	ok("soltar aos poucos acelerando arranca", s.engine.running and s.vx > 1.0, "%.1f km/h" % (s.vx * 3.6))
	var q := carro(); q.gearbox.manda = true; q.pe_proprio = true; q.clutch_pedal = 1.0; q.gearbox.alavanca(1, 0.0, 0.0); q.pedal = 0.8; anda(q, 0.8)
	for i in int(1.2 / DT): q.clutch_pedal = move_toward(q.clutch_pedal, 0.0, DT * 2.6); q.step(DT)
	ok("botão solto com o pé no acelerador arranca", q.engine.running and q.vx > 2.0, "%.1f km/h, %d rpm" % [q.vx * 3.6, q.engine.rpm()])


func _dupla() -> void:
	var s := carro("dct"); s.gearbox.select(Gearbox.Sel.D, 0.0); s.brake = 1.0; anda(s, 1.5)
	ok("dupla embreagem: parado no freio, motor vivo", s.engine.running, "%d rpm" % s.engine.rpm())
	s.brake = 0.0; anda(s, 4.0)
	ok("dupla embreagem: anda devagar ao soltar o freio", s.engine.running and s.vx > 0.4 and s.vx < 3.5, "%.1f km/h, %d rpm" % [s.vx * 3.6, s.engine.rpm()])
	s.pedal = 1.0; var t := ate(s, 100.0, 30.0)
	ok("dupla embreagem: 0 a 100 trocando", s.gearbox.gear >= 2 and t < 15.0, "%.1f s, %s" % [t, s.gearbox.label()])
	s.pedal = 0.0; s.brake = 0.5; anda(s, 8.0)
	ok("dupla embreagem: para sem morrer", s.engine.running and s.gearbox.gear == 1, "%d rpm" % s.engine.rpm())
