extends SceneTree
## Auditoria do dinamômetro: compara o que o aparelho calcula com a potência verdadeira no virabrequim da simulação
## e mostra para onde vai a diferença entre motor e roda. Uso: godot --headless -s tests/dyno_audit.gd -- [carro=<id>] [estagio=stock]
## O aparelho não enxerga a potência verdadeira; ela só é lida aqui, para conferir.

var bad := 0


func _init() -> void:
	var ids := Array(VehiclePackage.list_ids())
	var stage := "stock"
	for a in OS.get_cmdline_user_args():
		if a.begins_with("carro="): ids = [a.get_slice("=", 1)]
		if a.begins_with("estagio="): stage = a.get_slice("=", 1)
	for id in ids:
		for eth in [0.0, 1.0]: _one(id, stage, eth)
	print("RESULTADO: %d falha(s)" % bad)
	quit(1 if bad else 0)


func _one(id: String, stage: String, eth: float) -> void:
	var pkg := VehiclePackage.open(id)
	var s := VehicleSim.new()
	var b := PartsCatalog.stage_build(pkg, stage)
	var r := BuildResolver.resolve(pkg, b)
	s.on_dyno = true
	s.configure(r)
	s.engine.ethanol = eth
	s.engine.reset_temperatures(true)
	s.engine.ignition = true
	s.engine.starter = true
	for i in 600: s.step(VehicleSim.DT)
	s.engine.starter = false
	for i in 1000: s.step(VehicleSim.DT)
	var d := DynoController.new(s)
	var out := []
	d.finished.connect(func(x): out.append(x))
	d.start_pull()
	var bins := {}
	for i in 60000:
		d.step(VehicleSim.DT)
		s.step(VehicleSim.DT)
		if d.phase == "puxada" and d._t > 1.2:
			var e := s.engine
			var k := roundi(e.rpm() / 100.0) * 100
			if not bins.has(k): bins[k] = [0, 0.0, 0.0, 0.0, 0.0, 0.0]
			var wt := s.turbine_rpm / EngineModel.RPM
			var q: Array = bins[k]
			q[0] += 1
			q[1] += e.t_out * e.omega          # virabrequim
			q[2] += s.t_couple * e.omega        # entregue ao câmbio (o resto acelera o próprio motor)
			q[3] += s.coupling.slip_power       # conversor
			q[4] += s.t_axle * (s.w[0] + s.w[1]) * 0.5
			q[5] += s.p_wheels
		if not out.is_empty(): break
	var res: Dictionary = out[0]
	if not res.ok:
		bad += 1
		print("[FALHA] ", id, " ", res.error)
		return
	var worst := 0.0
	var line := ""
	var peak_true := 0.0
	for row in res.curve:
		var q: Array = bins.get(row.rpm, [0])
		if q[0] < 20: continue
		var real: float = q[1] / q[0] / 735.5
		peak_true = maxf(peak_true, real)
		var err: float = row.engine_cv / real - 1.0
		if row.rpm >= 2000: worst = maxf(worst, absf(err))
		if int(row.rpm) % 1000 == 0:
			line += "\n      %d rpm: virabrequim %.1f | medido %.1f (%+.1f%%) | conversor -%.1f | caixa -%.1f | pneus/rolagem/inércia -%.1f | roda %.1f" % [row.rpm, real, row.engine_cv, err * 100.0, q[3] / q[0] / 735.5, (q[2] - q[3] - q[4]) / q[0] / 735.5, (q[4] - q[5]) / q[0] / 735.5, row.wheel_cv]
	var ok := worst < 0.035
	if not ok: bad += 1
	print("%s %s %s: ficha %.1f cv, virabrequim %.1f, medido %.1f, roda %.1f (perda %.1f%%), pior erro %.1f%%%s" % ["[ok]   " if ok else "[FALHA]", id, "etanol" if eth > 0.5 else "gasolina", float(pkg.value("engine.power_ethanol_kw" if eth > 0.5 else "engine.power_gasoline_kw")) * 1.35962, peak_true, res.peak.power_cv, res.peak.wheel_cv, 100.0 * (1.0 - res.peak.wheel_cv / res.peak.power_cv), worst * 100.0, line])
