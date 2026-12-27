extends "res://tests/dinamica.gd"
## Cada preparação tem de aparecer na rua do jeito certo: mais potência acelera, freio maior aguenta calor, carro leve ganha em tudo.
## godot --headless --path . -s tests/preparo.gd -- [carro=<id>]


func _mede(id: String) -> void:
	print("== ", id)
	var pkg := VehiclePackage.open(id); PartsCatalog.select(pkg)
	var o := _prova(pkg, {}, 1.0)
	print("   original ", _curto(o))
	var e1 := _prova(pkg, PartsCatalog.stage_build(pkg, "stage1"), 1.0); var e2 := _prova(pkg, PartsCatalog.stage_build(pkg, "stage2"), 1.0); var e3 := _prova(pkg, PartsCatalog.stage_build(pkg, "stage3"), 1.0)
	print("   stage 1 ", _curto(e1)); print("   stage 2 ", _curto(e2)); print("   stage 3 ", _curto(e3))
	ok("cada estágio acelera mais", e1.cv > o.cv and e2.cv > e1.cv and e3.cv > e2.cv and e1.q400 < o.q400 and e2.q400 < e1.q400 and e3.q400 < e2.q400)
	ok("retomada melhora com o remap", e1.r120 < o.r120 - 0.05 and e2.r120 < e1.r120, "%.2f, %.2f, %.2f s" % [o.r120, e1.r120, e2.r120])
	var gas := _prova(pkg, {}, 0.27)
	ok("combustível muda pouco a potência, para o lado certo", gas.cv <= o.cv + 0.5 and gas.cv > o.cv * 0.88, "gasolina %.0f, etanol %.0f cv" % [gas.cv, o.cv])
	var leve := _prova(pkg, {"weight": "weight_race"}, 1.0)
	ok("alívio de peso acelera melhor e não piora a freada", leve.kg < o.kg - 70.0 and leve.a100 < o.a100 and leve.f100 < o.f100 + 0.4, "0-100 %.2f para %.2f s" % [o.a100, leve.a100])
	ok("potência de roda bate com o desempenho", absf(_ideal(e2) / _ideal(o) - e2.q400 / o.q400) < 0.07, "previsto %.3f, medido %.3f" % [_ideal(e2) / _ideal(o), e2.q400 / o.q400])
	# aderência, rolagem, freio, final
	var semi := ""
	var bom := 0.0
	for p in PartsCatalog.in_slot("tires"):
		if "semislick" in str(p) and p.provides.rim == PartsCatalog.part(pkg.manifest.stock_build.wheels).provides.rim and p.provides.width > bom and PartsCatalog.part(p.id).size() > 0:
			var b0 := {"tires": p.id}; var bb: Dictionary = pkg.manifest.stock_build.duplicate(); bb.merge(b0, true)
			if BuildResolver.can_install(pkg, bb): semi = p.id; bom = p.provides.width
	var g0 := _curva(id, {}, 80.0)
	if semi != "":
		var gs := _curva(id, {"tires": semi}, 80.0); var fs := _freia(id, {"tires": semi}, 1)
		ok("semi-slick gruda mais", gs[0] > g0[0] * 1.12 and fs < _freia(id, {}, 1) - 3.0, "%.2f para %.2f g, freada %.1f para %.1f m" % [g0[0], gs[0], _freia(id, {}, 1), fs])
	var gc := _curva(id, {"suspension": "susp_coil"}, 80.0)
	ok("coilover inclina menos", gc[1] < g0[1] * 0.75, "%.2f para %.2f graus" % [g0[1], gc[1]])
	var f6 := _freia(id, {}, 10); var k6 := _freia(id, {"brakes": "brakes_race"}, 10)
	ok("freio maior aguenta a décima freada seguida", k6 < f6 - 0.3, "original %.1f m, kit %.1f m" % [f6, k6])
	var a0 := _final(id, {}); var a1 := _final(id, {"aero": "aero_flat"}); var a3 := _final(id, {"aero": "aero_track"})
	var limite: float = pkg.value("engine.speed_limit_kmh", 0.0)
	ok("assoalho liso corre mais, difusor corre menos", (a1 > a0 + 0.5 and a3 < a0) or (limite > 0.0 and a0 > limite - 3.0), "%.0f, %.0f e %.0f km/h" % [a0, a1, a3])
	var h0 := _curva(id, {}, 170.0); var h3 := _curva(id, {"aero": "aero_track"}, 170.0)
	ok("difusor segura mais em alta", h3[0] > h0[0] * 1.02, "%.2f para %.2f g a 170" % [h0[0], h3[0]])
	var d0 := _sai(id, "diff_stock"); var d1 := _sai(id, "diff_lsd")
	ok("autoblocante sai melhor da curva", d1 > d0 + 0.3, "%.1f para %.1f km/h" % [d0, d1])
	linhas.append({"id": id})


func _compara() -> void:
	pass


func _curto(r: Dictionary) -> String:
	return "%.0f cv, %.0f nm, %.0f kg, 0-100 %.1f, 402 m %.1f s a %.0f, 80-120 %.1f, 100-0 %.1f m" % [r.cv, r.nm, r.kg, r.a100, r.q400, r.v400, r.r120, r.f100]


## Regra de bolso das arrancadas: tempo cresce com a raiz cúbica de peso por potência.
func _ideal(r: Dictionary) -> float:
	return pow(r.kg / r.cv, 1.0 / 3.0)


func _prova(pkg: VehiclePackage, extra: Dictionary, et: float) -> Dictionary:
	var b: Dictionary = pkg.manifest.stock_build.duplicate(); b.merge(extra, true)
	return Provas.roda(pkg, b, {}, et)


func _curva(id: String, b: Dictionary, v: float) -> Array:
	var s := carro(id, 1, b); s.esc_on = false; a(s, v, 2.5); s.set_speed(v / 3.6)
	var g := 0.0; var rola := 0.0
	for i in int(9.0 / DT):
		s.steer += DT * (0.045 if v < 120.0 else 0.012); s.pedal = clampf(0.15 + (v / 3.6 - s.vx) * 0.6, 0.0, 1.0); s.step(DT)
		if v > 120.0: s.vx = v / 3.6          # falta motor para segurar 170 na curva: aqui só interessa o pneu
		g = maxf(g, s.ay / 9.81)
		if rola == 0.0 and s.ay > 0.4 * 9.81: rola = absf(rad_to_deg(s.roll))
		if s.vx < v / 3.6 * 0.86 or absf(beta(s)) > 5.0: break
	return [g, rola]


func _freia(id: String, b: Dictionary, vezes: int) -> float:
	var s := carro(id, 1, b); var d := 0.0
	for n in vezes:
		s.brake = 0.0; s.pedal = 0.0; s.set_speed(140.0 / 3.6); s.brake = 1.0; var x := s.distance; var t := 0.0
		while s.vx > 0.4 and t < 15.0: s.step(DT); t += DT
		d = s.distance - x
	if vezes > 1: print("      discos a %d °C na frente, %d atrás" % [s.brake_c[0] - 273, s.brake_c[2] - 273])
	return d


func _final(id: String, b: Dictionary) -> float:
	var s := carro(id, 1, b); s.set_speed(170.0 / 3.6); s.pedal = 1.0
	for i in int(70.0 / DT):
		s.my = 0.0; s.mx = 0.0; s.step(DT)
		if "olha" in OS.get_cmdline_user_args() and i % 2500 == 0: print("      %.0f s %.0f km/h marcha %d %.0f rpm turbina %.0f t_out %.0f corte %.2f freio %.0f tcs %s esc %s vy %.2f yaw %.2f kappa %s óleo %.0f água %.0f danos %s" % [i * DT, s.vx * 3.6, s.gearbox.gear, s.engine.rpm(), s.turbine_rpm, s.engine.t_out, s.engine.torque_cut, s.brake, s.tcs_active, s.esc_active, s.vy, s.yaw_rate, Array(s.kappa).map(func(q): return snappedf(q, .001)), s.engine.oil - 273, s.engine.coolant - 273, s.damage.wear])
	return s.vx * 3.6


## Velocidade depois de 4 s de pé embaixo, saindo de curva fechada.
func _sai(id: String, dif: String) -> float:
	var s := carro(id, 1, {"differential": dif}); s.tcs_on = false; s.esc_on = false; a(s, 38.0, 0.6); s.steer = 0.5
	for i in int(1.0 / DT): _mantem(s, 38.0); s.step(DT)
	s.pedal = 1.0
	for i in int(4.0 / DT): s.step(DT)
	return s.vx * 3.6
