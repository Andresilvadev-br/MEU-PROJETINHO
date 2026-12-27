extends SceneTree
## Suíte da física. Uso: godot --headless -s tests/run_tests.gd -- <grupo>
## Grupos independentes, para rodar em paralelo: spec dyno road tuning damage. carro=<id> escolhe o veículo.

var fails := 0
var total := 0
var pkg: VehiclePackage


func _init() -> void:
	var id := "wolks_tairus_200tsi"
	var args := PackedStringArray()
	for a in OS.get_cmdline_user_args():
		if a.begins_with("carro="):
			id = a.get_slice("=", 1)
		else:
			args.append(a)
	pkg = VehiclePackage.open(id)
	var groups := args if not args.is_empty() else PackedStringArray(["spec", "dyno", "road", "tuning", "damage"])
	for g in groups:
		print("== ", g)
		call("t_" + g)
	print("RESULTADO: %d falha(s), %d verificações" % [fails, total])
	quit(1 if fails else 0)


func ref(key: String) -> float:
	return float(pkg.value(key))


func check(name: String, ok: bool, detail := "") -> void:
	total += 1
	if not ok:
		fails += 1
	print("%s %s  %s" % ["[ok]   " if ok else "[FALHA]", name, detail])


func near(name: String, got: float, want: float, tol: float, unit := "") -> void:
	check(name, absf(got - want) <= tol, "obtido %.2f, referência %.2f ±%.2f %s" % [got, want, tol, unit])


func make(stage := "stock", eth := 1.0, dyno := false) -> VehicleSim:
	var s := VehicleSim.new()
	var b := PartsCatalog.stage_build(pkg, stage)
	var r := BuildResolver.resolve(pkg, b)
	s.on_dyno = dyno
	s.configure(r)
	s.damage = DamageModel.new()
	s.damage.configure(r, b)
	s.engine.ethanol = eth
	s.engine.reset_temperatures(true)
	start(s)
	return s


func start(s: VehicleSim) -> void:
	s.engine.ignition = true
	s.engine.starter = true
	for i in 600:
		s.step(VehicleSim.DT)
	s.engine.starter = false
	for i in 1000:
		s.step(VehicleSim.DT)


func pull(stage := "stock", eth := 1.0) -> Dictionary:
	var s := make(stage, eth, true)
	var d := DynoController.new(s)
	var out := []
	d.finished.connect(func(r): out.append(r))
	var err := d.start_pull()
	if err != "":
		return {"ok": false, "error": err}
	for i in 60000:
		d.step(VehicleSim.DT)
		s.step(VehicleSim.DT)
		if not out.is_empty():
			return out[0]
	return {"ok": false, "error": "tempo esgotado"}


func t_spec() -> void:
	check("pacote válido", pkg.is_valid(), "\n   ".join(pkg.errors))
	for st in PartsCatalog.data().stages:
		var b := PartsCatalog.stage_build(pkg, st)
		var blocks := BuildResolver.check(pkg, b).filter(func(i): return i.level == "bloqueia")
		check("estágio %s monta sem conflito" % st, blocks.is_empty(), str(blocks))
	var bad := PartsCatalog.stage_build(pkg, "stock")
	bad.ecu = "ecu_s3"
	check("mapa Stage 3 recusado em motor original", not BuildResolver.can_install(pkg, bad))
	bad = PartsCatalog.stage_build(pkg, "stock")
	bad.brakes = "brakes_race"
	bad.wheels = PartsCatalog.in_slot("wheels").filter(func(p): return p.provides.rim == 17.0)[0].id
	check("freio de competição recusado em roda 17", not BuildResolver.can_install(pkg, bad))


func t_dyno() -> void:
	var s := make("stock", 1.0, true)
	near("marcha lenta", s.engine.rpm(), ref("engine.idle_rpm"), 60.0, "rpm")
	s.engine.ignition = false
	for i in 2000:
		s.step(VehicleSim.DT)
	check("motor desliga", s.engine.rpm() < 1.0, "%.0f rpm" % s.engine.rpm())
	_after_pull()
	for f in [[1.0, "etanol", ref("engine.power_ethanol_kw") * 1.35962], [0.0, "gasolina", ref("engine.power_gasoline_kw") * 1.35962]]:
		var r := pull("stock", f[0])
		check("puxada %s concluída" % f[1], r.ok, r.error)
		if r.ok:
			near("potência %s" % f[1], r.peak.power_cv, f[2], f[2] * 0.05, "cv @%d" % r.peak.power_rpm)
			near("torque %s" % f[1], r.peak.torque_nm, ref("engine.torque_nm"), ref("engine.torque_nm") * 0.06, "N·m @%d" % r.peak.torque_rpm)
			var line := ""
			for row in r.curve:
				if int(row.rpm) % 500 == 0: line += "%d:%.0fN·m/%.2fbar/%.0f°C/ret%.0f " % [row.rpm, row.torque_nm, row.boost, row.iat, row.retard]
			print("   ", line)
			print("   roda %.1f cv, pressão %.2f bar" % [r.peak.wheel_cv, r.peak.boost_bar])


func t_tuning() -> void:
	var last := 0.0
	for st in ["stock", "stage1", "stage2", "stage3"]:
		var r := pull(st, 1.0)
		check("puxada %s" % st, r.ok, r.error)
		if r.ok:
			var kn := 0.0
			for row in r.curve: kn = maxf(kn, row.knock)
			check("%s supera o anterior" % st, r.peak.power_cv > last + 3.0, "%.0f cv @%d, %.0f N·m @%d, %.2f bar, detonação %.2f" % [r.peak.power_cv, r.peak.power_rpm, r.peak.torque_nm, r.peak.torque_rpm, r.peak.boost_bar, kn])
			last = r.peak.power_cv


static func accel(s: VehicleSim, target: float, limit := 40.0) -> float:
	s.gearbox.select(Gearbox.Sel.D, 0.0)
	s.brake = 1.0
	for i in 300: s.step(VehicleSim.DT)
	s.brake = 0.0
	s.pedal = 1.0
	var t := 0.0
	while s.vx < target / 3.6 and t < limit:
		s.step(VehicleSim.DT)
		t += VehicleSim.DT
	return t


## Depois da puxada o motor desacelera até a marcha lenta e continua ligado, quente ou frio.
func _after_pull() -> void:
	var s := make("stock", 1.0, true)
	var d := DynoController.new(s)
	d.start_pull()
	var t := 0.0
	var livre := 0.0
	while t < 120.0 and livre < 15.0:
		d.step(VehicleSim.DT); s.step(VehicleSim.DT); t += VehicleSim.DT
		if d.phase == "livre": livre += VehicleSim.DT
	check("motor segue ligado depois da puxada", s.engine.running, "%.0f rpm" % s.engine.rpm())


func t_road() -> void:
	var s := make()
	near("0-100 km/h etanol", accel(s, 100.0), ref("reference.accel_0_100_ethanol_s"), 0.8, "s")
	var t := 0.0
	while t < 90.0:
		s.step(VehicleSim.DT); t += VehicleSim.DT
	near("velocidade máxima", s.vx * 3.6, ref("reference.top_speed_kmh"), 10.0, "km/h")
	s.set_speed(100.0 / 3.6)
	s.pedal = 0.0
	s.brake = 1.0
	s.distance = 0.0
	while s.vx > 0.3:
		s.step(VehicleSim.DT)
	near("frenagem 100-0", s.distance, pkg.value("reference.brake_100_0_m", 40.0), 3.5, "m")
	for f in [[1.0, ref("reference.economy_highway_ethanol_kml"), "etanol"], [0.0, ref("reference.economy_highway_gasoline_kml"), "gasolina"]]:
		s = make("stock", f[0])
		s.gearbox.select(Gearbox.Sel.D, 0.0)
		s.set_speed(90.0 / 3.6)
		var i_t := 0.12
		var used := 0.0
		for i in 20000:
			i_t = clampf(i_t + (25.0 - s.vx) * VehicleSim.DT * 0.02, 0.0, 1.0)
			s.pedal = clampf(i_t + (25.0 - s.vx) * 0.15, 0.0, 1.0)
			if i == 10000:
				used = s.fuel_l; s.distance = 0.0
			s.step(VehicleSim.DT)
		near("consumo a 90 km/h %s" % f[2], s.distance / 1000.0 / (used - s.fuel_l), f[1] * 1.25, f[1] * 0.35, "km/L (marcha %d; estabilizado rende acima do ciclo)" % s.gearbox.gear)
	if s.gearbox.kind == "cvt":
		_cvt()
	s = make()
	s.gearbox.select(Gearbox.Sel.D, 0.0)
	s.set_speed(80.0 / 3.6)
	s.steer = 0.16
	s.pedal = 0.25
	var ay := 0.0
	for i in 2500:
		s.step(VehicleSim.DT); ay = maxf(ay, absf(s.ay))
	check("curva estável", absf(s.vy) < 4.0 and ay > 4.0 and ay < 11.0, "ay máx %.2f g, rolagem %.1f°" % [ay / 9.81, rad_to_deg(s.roll)])


## CVT: relação sem degraus em D, retomadas, marchas virtuais presas no sequencial e volta automática ao D.
func _cvt() -> void:
	var s := make()
	accel(s, 40.0)
	var t := 0.0
	var salto := 0.0
	var t80 := 0.0
	var r0 := s.gearbox.ratio()
	while s.vx < 120.0 / 3.6 and t < 30.0:
		s.step(VehicleSim.DT); t += VehicleSim.DT
		salto = maxf(salto, absf(log(s.gearbox.ratio() / r0))); r0 = s.gearbox.ratio()
		if s.vx < 80.0 / 3.6: t80 = t
		if s.vx < 100.0 / 3.6: r0 = s.gearbox.ratio()
	check("relação contínua em D", salto < 0.01, "maior salto por passo %.4f%%" % (salto * 100.0))
	near("80-120 km/h em D", t - t80, pkg.value("reference.accel_80_120_s", 6.5), 1.0, "s")
	s = make()
	s.gearbox.select(Gearbox.Sel.D, 0.0)
	s.set_speed(70.0 / 3.6)
	s.pedal = 0.15
	for i in 1500: s.step(VehicleSim.DT)
	var solto := s.engine.rpm()
	check("borboleta em D segura marcha virtual", s.gearbox.request(-1, s.turbine_rpm) and s.gearbox.paddle_t > 0.0, s.gearbox.label())
	for i in 600: s.step(VehicleSim.DT)
	check("redução sobe o giro", s.engine.rpm() > solto * 1.1, "%.0f -> %.0f rpm" % [solto, s.engine.rpm()])
	for i in 4500: s.step(VehicleSim.DT)
	check("volta sozinho ao D", s.gearbox.label() == "D", s.gearbox.label())
	s.gearbox.select(Gearbox.Sel.M, s.vx)
	var g := s.gearbox.gear
	for i in 2500: s.step(VehicleSim.DT)
	check("sequencial mantém a marcha virtual", s.gearbox.gear == g and absf(s.gearbox.cvt_r - s.gearbox.ratios[g - 1]) < 0.01, "M%d, relação %.3f" % [g, s.gearbox.cvt_r])


func t_damage() -> void:
	var a := make("stock", 1.0, true)
	var b := make("stock", 1.0, true)
	for s in [a, b]:
		s.gearbox.select(Gearbox.Sel.D, 0.0)
		s.pedal = 0.5
		s.roller_load = 1200.0
		for i in 5000: s.step(VehicleSim.DT)
	check("determinístico", a.damage.wear == b.damage.wear)
	var worst := 0.0
	for k in a.damage.wear: worst = maxf(worst, a.damage.wear[k])
	check("uso leve quase não desgasta", worst < 0.002, "%.6f" % worst)
	# superaquecimento: sem ventilação, radiador comprometido e carga alta
	var s := make("stage2", 0.0, true)
	s.dyno_fan = 0.0
	s.damage.set_wear("radiator", 0.9)
	s.gearbox.select(Gearbox.Sel.M, 0.0)
	var d := DynoController.new(s)
	d.load_mode = DynoController.Load.VELOCIDADE
	d.hold_speed = 24.0
	s.pedal = 0.8
	var t := 0.0
	while t < 400.0 and not s.damage.lights.get("temp", false):
		d.step(VehicleSim.DT); s.step(VehicleSim.DT); t += VehicleSim.DT
	check("superaquece sem ventilação", s.damage.lights.get("temp", false), "luz de temperatura em %.0f s, %.0f °C" % [t, s.engine.coolant - 273.15])
	var p0 := pull("stock").peak.power_cv as float
	var w := make("stock", 1.0, true)
	var na: bool = w.engine.cfg.aspirated
	var gasta := "pistons" if na else "turbo"
	w.damage.set_wear(gasta, 0.70 if na else 0.85)
	w.pedal = 0.0
	var dd := DynoController.new(w)
	var out := []
	dd.finished.connect(func(r): out.append(r))
	dd.start_pull()
	for i in 60000:
		dd.step(VehicleSim.DT); w.step(VehicleSim.DT)
		if not out.is_empty(): break
	check("%s perde potência" % ("motor com pistões gastos" if na else "turbina gasta"), not out.is_empty() and out[0].peak.power_cv < p0 * 0.9, "%.0f -> %.0f cv" % [p0, out[0].peak.power_cv if not out.is_empty() else -1.0])
	w.damage.replaced(gasta)
	check("troca da peça restaura", w.damage.wear[gasta] == 0.0)
	if na:
		check("aspirado não gasta turbina", a.damage.wear.turbo == 0.0 and a.engine.turbo_w == 0.0)
