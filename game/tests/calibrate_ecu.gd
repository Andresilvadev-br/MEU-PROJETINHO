extends SceneTree
## Ferramenta: ajusta o mapa de pressão da ECU original até o motor simulado reproduzir
## o torque publicado. A curva continua emergindo da física; o que se calibra é a ECU,
## como faz a engenharia de um fabricante. Uso: godot --headless -s tests/calibrate_ecu.gd

func _init() -> void:
	var t0 := Time.get_ticks_msec()
	var only := OS.get_cmdline_user_args()          # -- <id> calibra um carro só
	for id in VehiclePackage.list_ids():
		if only.is_empty() or id in only:
			_run(id)
	print("%.1f s" % ((Time.get_ticks_msec() - t0) * 0.001))
	quit()


func _run(id: String) -> void:
	var pkg := VehiclePackage.open(id)
	if pkg.physics.engine.get("aspirated", false):
		_breath(pkg)
		return
	var t: float = pkg.value("engine.torque_nm")
	var r1: float = pkg.value("engine.torque_rpm_min")
	var r2: float = pkg.value("engine.torque_rpm_max")
	var goals := []
	for key in ["engine.power_gasoline_kw", "engine.power_ethanol_kw"]:
		var rp: float = pkg.value("engine.power_rpm")
		if key.contains("ethanol"):
			rp = pkg.value("engine.power_rpm_ethanol", rp)
		var tp: float = pkg.value(key) * 1000.0 / (rp / EngineModel.RPM)
		goals.append(func(r: float) -> float:
			if r < r1: return t
			if r <= r2: return t
			if r <= rp: return lerpf(t, tp, pow((r - r2) / (rp - r2), 1.15))
			return tp * lerpf(1.0, 0.80, (r - rp) / 1000.0))
	var rows := []
	var jobs := []
	for r in [1000, 1250, 1500, 1750, 2000, 2500, 3000, 3500, 4000, 4500, 5000, 5500, 6000, 6400]:
		var out := [r]
		if r > pkg.value("engine.cut_rpm") - 60.0:          # acima do corte não há o que medir: repete o último ponto
			rows.append([r, rows[-1][1], rows[-1][2]])
			continue
		for f in 2:
			# menor pressão que atinge a meta; se nenhuma atinge, a que rende mais
			# (além de certo ponto a detonação atrasa o ponto e o torque cai)
			var want: float = goals[f].call(float(r))
			var lo := 0.0
			var hi := -1.0
			var got := 0.0
			var best := -1.0
			var best_b := 0.0
			for i in 9:
				var b := 0.2 * i
				got = steady(pkg, r, float(f), b)
				if got > best + 0.5:
					best = got
					best_b = b
				if got >= want:
					hi = b
					break
				lo = b
			if hi < 0.0:
				lo = best_b
				got = best
			else:
				for i in 5:
					var mid := (lo + hi) * 0.5
					got = steady(pkg, r, float(f), mid)
					if got < want: lo = mid
					else: hi = mid
				lo = hi
			out.append(snappedf(lo, 0.005))
			print("%d rpm %s: pressão %.2f bar -> %.0f Nm (meta %.0f)" % [r, "etanol" if f else "gasolina", lo, got, goals[f].call(float(r))])
		rows.append(out)
	for i in range(rows.size()):       # abaixo do giro de turbina cheia o limite é físico
		for f in [1, 2]:
			if rows[i][0] < r1: rows[i][f] = minf(rows[i][f], rows[4][f])
	var f := FileAccess.open(pkg.dir + "/ecu.json", FileAccess.WRITE)
	f.store_string(JSON.stringify({"schema": "projetinho.ecu/1", "note": "Gerado por tests/calibrate_ecu.gd a partir da ficha. Colunas: rpm, pressão relativa com gasolina, com etanol (bar).", "boost_map": rows}, " "))


## Motor aspirado: o que se ajusta é a eficiência volumétrica (comandos e dutos), giro a giro, contra o torque publicado.
## Os pontos entre lenta e pico de torque vêm de `torque_shape`, que é estimativa.
func _breath(pkg: VehiclePackage) -> void:
	var t: float = pkg.value("engine.torque_nm")
	var rp: float = pkg.value("engine.power_rpm")
	var tp: float = pkg.value("engine.power_ethanol_kw") * 1000.0 / (rp / EngineModel.RPM)
	var shape: Array = pkg.physics.engine.torque_shape
	var rows := []
	for r in [700, 1000, 1500, 2000, 2500, 3000, 3500, 4000, 4750, 5250, 5750, 6300, 6800, 7300]:
		var want := tp * lerpf(1.0, 0.72, (r - rp) / 1000.0)
		if r <= shape[-1][0]:
			want = t * EngineModel.lookup(EngineModel._col(shape, 0), EngineModel._col(shape, 1), r)
		elif r <= rp:
			want = lerpf(t, tp, pow((r - shape[-1][0]) / (rp - shape[-1][0]), 1.4))
		var lo := 0.3
		var hi := 1.35
		for i in 11:
			var mid := (lo + hi) * 0.5
			pkg.ecu = {"ve_curve": [[0, mid], [9000, mid]]}
			if steady_now(pkg, minf(r, pkg.value("engine.cut_rpm") - 60.0), 1.0) < want: lo = mid
			else: hi = mid
		rows.append([r, snappedf(hi, 0.001)])
		print("%d rpm: respiração %.3f para %.0f N·m" % [r, hi, want])
	var f := FileAccess.open(pkg.dir + "/ecu.json", FileAccess.WRITE)
	f.store_string(JSON.stringify({"schema": "projetinho.ecu/1", "note": "Gerado por tests/calibrate_ecu.gd a partir da ficha. Motor aspirado: rpm e eficiência volumétrica com os comandos do mapa original.", "boost_map": [[1000, 0.0, 0.0], [2500, 0.0, 0.0], [4000, 0.0, 0.0], [5500, 0.0, 0.0], [7000, 0.0, 0.0]], "ve_curve": rows}, " "))


static func steady(pkg: VehiclePackage, r: float, eth: float, boost: float) -> float:
	pkg.ecu = {"boost_map": [[0, boost, boost], [9000, boost, boost]]}
	return steady_now(pkg, r, eth)


static func steady_now(pkg: VehiclePackage, r: float, eth: float) -> float:
	var e := EngineModel.new()
	e.configure(BuildResolver.resolve(pkg, pkg.manifest.stock_build).engine)
	e.ethanol = eth
	e.ignition = true
	e.airflow_ms = 18.0
	e.reset_temperatures(true)
	e.pedal = 1.0
	e.turbo_w = 9000.0
	var acc := 0.0
	var n := 0
	for i in 2500:
		e.omega = r / EngineModel.RPM
		e.step(0.002, 0.0)
		e.coolant = 363.0
		e.oil = 368.0
		if i > 2200:
			acc += e.t_out
			n += 1
	return acc / n
