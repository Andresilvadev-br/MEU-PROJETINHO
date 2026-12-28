extends SceneTree
## Suíte da física. Uso: godot --headless -s tests/run_tests.gd -- <grupo>
## Grupos independentes, para rodar em paralelo: spec dyno road tuning damage rodas rua. carro=<id> escolhe o veículo.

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
	var groups := args if not args.is_empty() else PackedStringArray(["spec", "dyno", "road", "tuning", "damage", "rodas", "rua"])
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
	for f in ([[0.0, "diesel", ref("engine.power_diesel_kw") * 1.35962]] if pkg.diesel() else [[1.0, "etanol", ref("engine.power_ethanol_kw") * 1.35962], [0.0, "gasolina", ref("engine.power_gasoline_kw") * 1.35962]]):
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


static func accel(s: VehicleSim, target: float, limit := 40.0, largada := false) -> float:
	s.gearbox.select(Gearbox.Sel.D, 0.0)
	s.brake = 1.0
	for i in 300: s.step(VehicleSim.DT)
	if largada:                                  # controle de largada: freio e acelerador juntos até a turbina encher
		s.pedal = 1.0
		for i in int(2.0 / VehicleSim.DT): s.step(VehicleSim.DT)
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
	var larga: bool = pkg.value("transmission.launch_control", 0) == 1      # a marca mede com o controle de largada quando o carro tem
	if larga: print("   saindo da marcha lenta: %.2f s" % accel(make(), 100.0))
	near("0-100 km/h" + ("" if pkg.diesel() else " etanol") + (" com controle de largada" if larga else ""), accel(s, 100.0, 40.0, larga), ref("reference.accel_0_100_s" if pkg.diesel() else "reference.accel_0_100_ethanol_s"), 0.8, "s")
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
	for f in ([[0.0, ref("reference.economy_highway_kml"), "diesel"]] if pkg.diesel() else [[1.0, ref("reference.economy_highway_ethanol_kml"), "etanol"], [0.0, ref("reference.economy_highway_gasoline_kml"), "gasolina"]]):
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
	if pkg.physics.has("cacamba"):
		_carga()
	s = make()
	s.gearbox.select(Gearbox.Sel.D, 0.0)
	s.set_speed(80.0 / 3.6)
	s.steer = 0.16
	s.pedal = 0.25
	var ay := 0.0
	for i in 2500:
		s.step(VehicleSim.DT); ay = maxf(ay, absf(s.ay))
	check("curva estável", absf(s.vy) < 4.0 and ay > 4.0 and ay < 11.0, "ay máx %.2f g, rolagem %.1f°" % [ay / 9.81, rad_to_deg(s.roll)])


## Caçamba: com o peso máximo o carro abaixa atrás, anda menos e freia mais longe; vazio, volta ao que era.
func _carga() -> void:
	var s := make(); var util: float = s.cfg.chassis.cacamba.util_kg
	for i in 1500: s.step(VehicleSim.DT)
	var m0: float = s.cfg.chassis.mass; var ff0: float = s.cfg.chassis.front_fraction; var h0 := s.heave + s.pitch * s.px[2]; var f0 := s.heave + s.pitch * s.px[0]
	s.poe_carga(util)
	for i in 4000: s.step(VehicleSim.DT)
	var tras := (h0 - s.heave - s.pitch * s.px[2]) * 1000.0; var frente := (f0 - s.heave - s.pitch * s.px[0]) * 1000.0
	check("carga abaixa a traseira", tras > 45.0 and tras < 130.0 and absf(frente) < 40.0, "%.0f kg: traseira %.0f mm, frente %.0f mm, peso na frente %.0f%% -> %.0f%%" % [util, tras, frente, ff0 * 100.0, s.cfg.chassis.front_fraction * 100.0])
	check("rodas seguram o peso todo", absf(s.fz[0] + s.fz[1] + s.fz[2] + s.fz[3] - s.cfg.chassis.mass * 9.81) < 150.0, "%.0f N" % (s.fz[0] + s.fz[1] + s.fz[2] + s.fz[3]))
	var a := accel(make(), 100.0); var c := accel(s, 100.0, 60.0)
	check("carregado anda menos", c > a * 1.2, "0-100 em %.1f s vazio, %.1f s com carga" % [a, c])
	s.poe_carga(0.0)
	check("vazio volta ao que era", is_equal_approx(s.cfg.chassis.mass, m0) and is_equal_approx(s.cfg.chassis.front_fraction, ff0))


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


## Rodas e pneus: medida real, malha virada para fora, encaixe, massa, inércia, circunferência e bitola.
func _virados(m: Mesh, s: int) -> float:
	var a := m.surface_get_arrays(s)
	var v: PackedVector3Array = a[Mesh.ARRAY_VERTEX]
	var n: PackedVector3Array = a[Mesh.ARRAY_NORMAL]
	var ix: PackedInt32Array = a[Mesh.ARRAY_INDEX]
	var ruim := 0.0
	var tot := 0.0
	for k in range(0, ix.size(), 3):
		var c := (v[ix[k + 1]] - v[ix[k]]).cross(v[ix[k + 2]] - v[ix[k]])
		tot += c.length()
		if c.dot(n[ix[k]] + n[ix[k + 1]] + n[ix[k + 2]]) > 0.0:          # no Godot a frente é horária
			ruim += c.length()
	return ruim / maxf(tot, 1e-12)


func t_rodas() -> void:
	PartsCatalog.select(pkg)
	var st: Dictionary = pkg.manifest.stock_build
	var w := PartsCatalog.part(st.wheels)
	var t := PartsCatalog.part(st.tires)
	var tp: Dictionary = t.provides
	var re := RegEx.create_from_string("([\\d.]+)J x (\\d+)").search(str(pkg.value("wheels.rim")))
	check("roda de fábrica na medida da ficha", is_equal_approx(w.provides.width, float(re.get_string(1))) and int(w.provides.rim) == int(re.get_string(2)), str(pkg.value("wheels.rim")))
	near("offset de fábrica", w.provides.offset, ref("wheels.offset_mm"), 0.01, "mm")
	check("furação da roda, do cubo e da ficha iguais", pkg.value("wheels.bolt") in w.fits.bolt and pkg.physics.fitment.bolt == pkg.value("wheels.bolt"), str(pkg.value("wheels.bolt")))
	check("pneu de fábrica na medida da ficha", str(pkg.value("tires.size")).begins_with("%d/%d R%d" % [tp.width, tp.aspect, tp.rim]), t.name)
	var aro := []
	for z: Dictionary in PartLibrary.find("wheels", w.provides.design).sizes:
		var inst: Node = PartLibrary.rim_scene(PartLibrary.find("wheels", w.provides.design), z).instantiate()
		var cx := AABB()
		var pior := 0.0
		for m: MeshInstance3D in inst.find_children("*", "MeshInstance3D", true, false):
			cx = cx.merge(m.get_aabb())
			for s in m.mesh.get_surface_count():
				pior = maxf(pior, _virados(m.mesh, s))
		inst.free()
		near("aba da roda %d x %.1f" % [z.rim, z.width], cx.size.x * 500.0, z.rim * 12.7 + 17.1, 1.5, "mm")
		check("faces da roda viradas para fora", pior < 0.01, "%.2f%% ao contrário" % (pior * 100.0))
		aro.append(z.rim)
	for nivel in 3:
		var m := TireMesh.build(tp.width, tp.aspect, tp.rim, PartLibrary.find("tires", tp.line).get("tread", "touring"), w.provides.width, nivel)
		var tri: int = (m.surface_get_arrays(0)[Mesh.ARRAY_INDEX] as PackedInt32Array).size() / 3
		var f := _virados(m, 0)
		check("pneu nível %d virado para fora" % nivel, f < 0.01, "%.2f%% ao contrário, %d triângulos" % [f * 100.0, tri])
		if nivel == 0:
			near("raio do pneu", m.get_aabb().size.x * 500.0, tp.rim * 12.7 + tp.width * tp.aspect * 0.01, 1.0, "mm")
			near("largura do pneu", m.get_aabb().size.z * 1000.0, tp.width, tp.width * 0.05, "mm")
	var sem := []; var maior := 0.0; var menor := 99; var larguras := {}
	for q in PartsCatalog.in_slot("wheels"):                 # toda roda que entra no carro tem pneu que serve, em pelo menos três tipos
		if not pkg.physics.fitment.bolt in q.fits.bolt or q.provides.rim > pkg.physics.fitment.rim_max: continue
		var tipos := {}
		for o in PartLibrary.tires_for(pkg, q.id): tipos[o.provides.line] = true; larguras[o.provides.width] = true
		if tipos.size() < 3: sem.append("%s: %s" % [q.name, tipos.keys()])
		if q.provides.design == w.provides.design: maior = maxf(maior, q.provides.rim)
	check("toda roda tem pneu que serve", sem.is_empty(), str(sem))
	near("roda original vai até o maior aro do carro", maior, pkg.physics.fitment.rim_max, 0.01, "pol")
	check("pneu fino e pneu largo à venda", larguras.keys().min() <= 205.0 and larguras.keys().max() >= tp.width + 20.0, "de %d a %d mm" % [larguras.keys().min(), larguras.keys().max()])
	check("todo tipo de pneu serve no carro", PartLibrary.all("tires").all(func(l): return PartsCatalog.in_slot("wheels").any(func(q): return pkg.physics.fitment.bolt in q.fits.bolt and q.provides.rim <= pkg.physics.fitment.rim_max and not PartLibrary.tires_for(pkg, q.id, l.id).is_empty())))
	var ids := PartsCatalog.in_slot("tires").map(func(p): return p.id) + PartsCatalog.in_slot("wheels").map(func(p): return p.id); var unicos := {}
	for x in ids: unicos[x] = true
	check("nenhuma medida repetida", unicos.size() == ids.size(), "%d de %d" % [unicos.size(), ids.size()])
	for l: Dictionary in PartLibrary.all("tires"):           # cada desenho nas pontas da tabela: o menor e o maior aro
		for z: Dictionary in [l.sizes[0], l.sizes[-1]]:
			var mm := PartLibrary.parse_size(z.size); var ms := TireMesh.build(mm.width, mm.aspect, mm.rim, l.tread)
			var ff := _virados(ms, 0); var rr: float = ms.get_aabb().size.x * 500.0 - (mm.rim * 12.7 + mm.width * mm.aspect * 0.01)
			check("%s %s bem formado" % [l.name, z.size], ff < 0.01 and absf(rr) < 1.0, "%.2f%% ao contrário, raio %+.1f mm" % [ff * 100.0, rr])
	var r := BuildResolver.resolve(pkg, st)
	near("pneu de fábrica não ganha nem perde aderência pela medida", r.tire.mu, PartsCatalog.part(st.tires).set["tire.mu"], 0.0001, "")
	var tm := TireModel.new()
	tm.configure(r.tire, 3500.0)
	near("circunferência", TAU * tm.free_radius * 1000.0, PI * (tp.rim * 25.4 + 2.0 * tp.width * tp.aspect * 0.01), 0.5, "mm")
	near("roda e pneu pesam como na ficha", r.tire.rim_mass_kg + TireMesh.massa(tp.width, tp.aspect, tp.rim), r.tire.wheel_mass_kg, 2.0, "kg")
	check("inércia plausível", tm.inertia > 0.7 and tm.inertia < (2.2 if tp.rim * 25.4 + 2.0 * tp.width * tp.aspect * 0.01 < 720.0 else 2.8), "%.2f kg·m²" % tm.inertia)
	near("massa do carro não mudou com o original", r.chassis.mass, ref("mass.kerb_kg") + 75.0, 0.1, "kg")
	var leve := "wheels_18f" if str(pkg.physics.fitment.bolt) in PartsCatalog.part("wheels_18f").fits.bolt else "wheels_tesoura_16"          # a forjada é de cinco furos; carro de quatro compara com outra roda à venda
	var b := PartLibrary.with_wheel(pkg, st, leve)
	check("roda à venda serve no carro", not BuildResolver.check(pkg, b).any(func(i): return i.level == "bloqueia"), PartsCatalog.part(b.tires).name)
	var rf := BuildResolver.resolve(pkg, b)
	near("bitola acompanha o offset", (rf.chassis.track_f - r.chassis.track_f) * 1000.0, 2.0 * (w.provides.offset - PartsCatalog.part(leve).provides.offset), 0.01, "mm")
	if leve == "wheels_18f": check("roda forjada pesa menos", rf.tire.rim_mass_kg < r.tire.rim_mass_kg, "%.1f contra %.1f kg" % [rf.tire.rim_mass_kg, r.tire.rim_mass_kg])
	near("peso do carro acompanha", rf.chassis.mass - r.chassis.mass, 4.0 * (rf.tire.rim_mass_kg - r.tire.rim_mass_kg + TireMesh.massa(rf.tire.width_mm, rf.tire.aspect, rf.tire.rim_in) - TireMesh.massa(tp.width, tp.aspect, tp.rim)), 0.3, "kg")


## Chão de mentira para os testes: um setor plano, em rampa ou com o piso pedido.
func chao_teste(rampa := 0.0, tipo := 1, lados := 8) -> Chao:
	var c := Chao.new()
	c.origem = Vector2(-Chao.LADO * lados * 0.5, -Chao.LADO * lados * 0.5)
	for sy in lados:
		for sx in lados:
			var h := PackedFloat32Array(); h.resize(Chao.N * Chao.N)
			if rampa != 0.0:
				for iy in Chao.N:
					for ix in Chao.N:
						h[iy * Chao.N + ix] = (c.origem.x + sx * Chao.LADO + ix * Chao.PASSO) * rampa
			var p := PackedByteArray(); p.resize(Chao.NS * Chao.NS); p.fill(tipo)
			c.setores[Vector2i(sx, sy)] = {"h": h, "p": p, "d": PackedFloat32Array(), "o": PackedFloat32Array(), "grade": {}, "lomb": PackedFloat32Array()}
	return c


func na_rua(c: Chao, stage := "stock") -> VehicleSim:
	var s := make(stage)
	s.chao = c
	s.poe(0.0, 0.0, 0.0)
	s.gearbox.select(Gearbox.Sel.D, 0.0)
	return s


func para_em(s: VehicleSim, v0: float) -> float:
	s.set_speed(v0); s.pedal = 0.15; s.brake = 0.0
	for i in 1500:                 # deixa o câmbio achar a marcha antes de frear
		s.step(VehicleSim.DT)
	s.set_speed(v0); s.pedal = 0.0; s.brake = 1.0; s.distance = 0.0
	var t := 0.0
	while s.vx > 0.3 and t < 30.0:
		s.step(VehicleSim.DT); t += VehicleSim.DT
	return s.distance


## Mundo aberto: relevo, piso, chuva, rampa e batida sobre o mesmo núcleo do dinamômetro.
func t_rua() -> void:
	var plano := chao_teste()
	var a := make(); var b := na_rua(plano)
	var ta := accel(a, 100.0); var tb := accel(b, 100.0)
	near("0-100 no chão do mundo igual ao da pista plana", tb, ta, 0.25, "s")
	b = na_rua(plano)
	var seco := para_em(b, 100.0 / 3.6)
	near("frenagem 100-0 no asfalto do mundo", seco, pkg.value("reference.brake_100_0_m", 40.0), 4.0, "m")
	plano.agua = 1.0
	var molhado := para_em(na_rua(plano), 100.0 / 3.6)
	check("chuva alonga a frenagem", molhado > seco * 1.2 and molhado < seco * 1.7, "%.1f m seco, %.1f m molhado" % [seco, molhado])
	plano.agua = 0.45
	var garoa := para_em(na_rua(plano), 100.0 / 3.6)
	check("garoa fica entre o seco e o temporal", garoa > seco * 1.05 and garoa < molhado * 0.95, "%.1f m" % garoa)
	var piora := []
	for v in [60.0, 130.0]:
		plano.agua = 0.0; var q0 := para_em(na_rua(plano), v / 3.6)
		plano.agua = 1.0; piora.append(para_em(na_rua(plano), v / 3.6) / q0)
	check("temporal pesa mais em alta velocidade", piora[1] > piora[0] + 0.05, "%.2f vezes a 60, %.2f a 130 km/h" % piora)
	plano.agua = 0.0
	var ant := seco
	for q in [[3, "paralelepípedo"], [4, "terra"], [0, "grama"]]:
		var d := para_em(na_rua(chao_teste(0.0, q[0])), 100.0 / 3.6)
		check("frenagem em %s é pior que no piso anterior" % q[1], d > ant * 1.05, "%.1f m, antes %.1f m" % [d, ant])
		ant = d
	var sub := na_rua(chao_teste(0.10)); var ts := accel(sub, 60.0)
	var pl := na_rua(plano); var tp := accel(pl, 60.0)
	check("subir 10%% deixa mais lento" % [], ts > tp * 1.15, "0-60 em %.1f s na ladeira, %.1f s no plano" % [ts, tp])
	var p := na_rua(chao_teste(0.15)); p.handbrake = true; p.gearbox.select(Gearbox.Sel.N, 0.0)
	for i in 5000:
		p.step(VehicleSim.DT)
	check("freio de mão segura em rampa de 15%", absf(p.pos.x) < 0.25 and absf(p.vx) < 0.05, "andou %.2f m em 10 s" % p.pos.x)
	near("carroceria acompanha a rampa", p.pitch, 0.15, 0.03, "rad")
	p.handbrake = false
	for i in 1500:
		p.step(VehicleSim.DT)
	check("em ponto morto desce a ladeira", p.vx < -1.5, "%.1f m/s" % p.vx)
	# batida: muro atravessado a 60 m
	var o := PackedFloat32Array([60.0, 0.0, 0.2, 12.0, 1.0, 0.0, 3.0, 30.0, 1.0, 0.15, 0.0, 1.0, 0.0, 6.0])
	var m := chao_teste()
	for c in m.setores:
		var canto := m.origem + Vector2(c) * Chao.LADO
		if Rect2(canto, Vector2(Chao.LADO, Chao.LADO)).has_point(Vector2(60.0, 0.0)):
			o[0] -= canto.x; o[1] -= canto.y; o[7] -= canto.x; o[8] -= canto.y
			m.setores[c].o = o; m.setores[c].grade = Chao.grade_de(o)
	for v in [15.0, 55.0]:
		var k := na_rua(m); k.poe(0.0, -4.0, 0.0); k.set_speed(v); k.gearbox.select(Gearbox.Sel.N, v)
		var maxx := 0.0
		for q in 600:
			k.advance(1.0 / 60.0); k.colide(); maxx = maxf(maxx, k.pos.x)
		check("muro segura o carro a %d km/h" % roundi(v * 3.6), maxx < 60.0 and k.batida > v * 0.7, "parou em %.1f m, batida %.1f m/s" % [maxx, k.batida])
	var pst := na_rua(m); pst.poe(0.0, 0.75, 0.0); pst.set_speed(14.0); pst.gearbox.select(Gearbox.Sel.N, 14.0)
	for q in 300:
		pst.advance(1.0 / 60.0); pst.colide()
	check("poste segura e faz girar", pst.batida > 5.0 and absf(pst.yaw) > 0.05, "batida %.1f m/s, girou %.0f graus" % [pst.batida, rad_to_deg(pst.yaw)])
	# curva: aceleração lateral máxima
	var g := na_rua(plano); g.set_speed(22.0); g.esc_on = true; var pico := 0.0
	for q in 1500:
		g.steer = minf(q / 700.0, 1.0) * 0.32; g.pedal = clampf((22.0 - g.vx) * 0.3, 0.0, 1.0); g.step(VehicleSim.DT); pico = maxf(pico, absf(g.ay))
	check("aderência lateral coerente com um carro de rua", pico > 7.0 and pico < 11.5, "%.2f g" % (pico / 9.81))
	var t0 := Time.get_ticks_usec(); g.advance(1.0, 500); var us := (Time.get_ticks_usec() - t0) / 500.0
	check("passo da física cabe no quadro", us * 8.33 < 4000.0, "%.0f µs por passo, %.2f ms por quadro a 60 FPS" % [us, us * 8.33 / 1000.0])
