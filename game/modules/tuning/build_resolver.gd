class_name BuildResolver
extends RefCounted
## Transforma ficha + peças instaladas em parâmetros físicos. É o único ponto em que
## preparação altera o carro: potência, consumo e som mudam porque estes números mudam.


static func base(pkg: VehiclePackage) -> Dictionary:
	PartsCatalog.select(pkg)
	var p := pkg.physics
	var e: Dictionary = p.engine
	var t: Dictionary = p.turbo
	var q: Dictionary = p.cooling
	var engine := {
		"displacement_cc": pkg.value("engine.displacement_cc"), "cylinders": int(pkg.value("engine.cylinders")),
		"compression_ratio": pkg.value("engine.compression_ratio"), "idle_rpm": pkg.value("engine.idle_rpm"),
		"cut_rpm": pkg.value("engine.cut_rpm"), "redline_rpm": pkg.value("engine.redline_rpm"),
		"inertia": e.inertia, "manifold_volume": e.manifold_volume_l * 0.001, "throttle_area": e.throttle_area_cm2 * 1e-4,
		"ve_curve": pkg.ecu.get("ve_curve", e.ve_curve), "ve_gain": 1.0, "aspirated": e.get("aspirated", false), "ethanol_ve": e.get("ethanol_ve", 1.0), "comb_eff": e.combustion_efficiency, "fmep": e.fmep, "friction_gain": 1.0,
		"intake_restriction": e.intake_restriction, "exhaust_restriction": e.exhaust_restriction, "max_retard": e.max_retard_deg,
		"throttle_response": 1.0, "knock_margin": 0.86, "lambda_wot": 0.93, "egt_protect": 1190.0, "starter_power": 1.0, "speed_limit": pkg.value("engine.speed_limit_kmh", 0.0) / 3.6, "starter_nm": e.get("starter_nm", 95.0),
		"boost_map": pkg.ecu.get("boost_map", [[1000, 0.5, 0.5], [6500, 0.5, 0.5]]), "boost_gain": 1.0, "boost_add": 0.0,
		"compressor_radius": t.compressor_radius_mm * 0.001, "psi": t.psi, "choke_flow": t.choke_flow, "opt_flow": t.opt_flow,
		"eta_c": t.eta_c, "eta_t": t.eta_t, "turbo_inertia": t.inertia, "turbine_k": t.turbine_k,
		"wastegate_flow": t.wastegate_flow, "bearing_loss": t.bearing_loss, "housing_heat": t.housing_heat_kj_k,
		"ic_eff": p.intercooler.effectiveness, "ic_restriction": p.intercooler.restriction, "ic_heat": p.intercooler.heat_kj_k,
		"block_heat": q.block_kj_k, "oil_heat": q.oil_kj_k, "oil_ua": q.oil_ua, "ua_static": q.ua_static, "ua_speed": q.ua_speed,
		"cooling_gain": 1.0, "thermostat_lo": q.thermostat_c[0], "thermostat_hi": q.thermostat_c[1], "fan_on_c": q.fan_on_c,
		"injector_g_s": p.fueling.injector_g_s, "pump_g_s": p.fueling.pump_g_s, "rail_bar": p.fueling.rail_bar,
	}
	if e.get("diesel", false):
		engine.merge({"diesel": true, "torque_map": pkg.ecu.torque_map, "torque_gain": 1.0, "lambda_smoke": e.get("lambda_smoke", 1.2), "vnt": t.get("vnt", 2.5), "overboost": pkg.ecu.get("overboost", {})})
	var gearbox: Dictionary = p.gearbox.duplicate()
	gearbox.merge({
		"type": pkg.value("transmission.type"), "ratios": pkg.value("transmission.ratios"),
		"reverse_ratio": pkg.value("transmission.reverse_ratio"), "final_drive": pkg.value("transmission.final_drive"),
		"drive": pkg.value("transmission.drive"), "low_ratio": pkg.value("transmission.low_ratio", 2.5),
	})
	var mass: float = pkg.value("mass.kerb_kg") + 75.0      # motorista
	return {
		"engine": engine, "gearbox": gearbox, "converter": p.converter.duplicate(), "differential": p.differential.duplicate(),
		"tire": p.tire.duplicate(), "susp_front": p.suspension.front.duplicate(), "susp_rear": p.suspension.rear.duplicate(),
		"brakes": p.brakes.duplicate(), "steering": p.steering.duplicate(), "handling": p.get("handling", {}).duplicate(), "ratings": p.ratings.duplicate(), "drive_modes": p.drive_modes,
		"chassis": {
			"mass": mass, "front_fraction": pkg.value("mass.front_fraction"), "cg_h": pkg.value("mass.cg_height_m"),
			"wheelbase": pkg.value("dim.wheelbase_mm") * 0.001, "track_f": pkg.value("dim.track_front_mm") * 0.001,
			"track_r": pkg.value("dim.track_rear_mm") * 0.001, "cd": pkg.value("aero.cd"), "area": pkg.value("aero.frontal_area_m2"),
			"i_yaw": p.inertia.yaw, "i_pitch": p.inertia.pitch, "i_roll": p.inertia.roll, "ride_drop": 0.0, "vao": float(pkg.value("dim.ground_clearance_mm", 150.0)) * .001,
		},
		"sound": {"intake": 1.0, "exhaust": 1.0, "bright": 1.0, "pops": 0.0, "spool": 1.0, "spool_pitch": 1.0, "pipe": 1.0, "muffle": 1.0, "mech": 1.0, "cat": 1.0, "dp": 1.0, "reson": 1.0, "caixa": 1.0, "filtro": 1.0, "alivio": 1.0, "folga": 1.0, "forro": 1.0},
		"visual": {}, "tire_grip": 1.0,
	}


static func resolve(pkg: VehiclePackage, build: Dictionary, custom_ecu := {}) -> Dictionary:
	var r := base(pkg)
	var stock_mass := 0.0
	var mass := 0.0
	var extra := []
	for slot in PartsCatalog.slots():
		if not build.has(slot):
			continue
		var part := PartsCatalog.part(build[slot])
		if part.is_empty():
			continue
		mass += part.mass
		for k in part.set:
			_put(r, k, part.set[k])
		for k in part.mul:
			_put(r, k, _read_key(r, k) * part.mul[k])
		for k in part.add:
			_put(r, k, _read_key(r, k) + part.add[k])
		for k in part.sound:
			if k in ["pops"]:
				r.sound[k] += part.sound[k]
			else:
				r.sound[k] *= part.sound[k]
		r.visual.merge(part.visual, true)
		if not part.boost_extra.is_empty():
			extra = part.boost_extra
	var antes: float = r.chassis.mass
	r.chassis.mass += mass - stock_mass
	for k in ["i_yaw", "i_pitch", "i_roll"]:          # carro mais leve também gira e balança com menos inércia
		r.chassis[k] *= r.chassis.mass / antes
	# roda com outro offset muda a bitola: menos offset, roda mais para fora
	var et0: float = PartsCatalog.part(pkg.manifest.stock_build.wheels).get("provides", {}).get("offset", 40.0)
	var et: float = PartsCatalog.part(build.get("wheels", "")).get("provides", {}).get("offset", et0)
	r.chassis.wheel_shift = (et0 - et) * 0.001
	r.chassis.track_f += 2.0 * r.chassis.wheel_shift
	r.chassis.track_r += 2.0 * r.chassis.wheel_shift
	r.ratings.clutch_torque *= r.converter.lockup_capacity_nm / pkg.physics.converter.lockup_capacity_nm      # embreagem mais forte também dura mais
	if PartsCatalog.part(build.get("ecu", "")).get("provides", {}).has("custom"):
		var b: float = custom_ecu.get("boost", 0.0)
		extra = [[1500, b * 0.15], [2500, b * 0.75], [3500, b], [5500, b * 1.1], [6500, b * 0.8]]
		r.engine.cut_rpm = clampf(custom_ecu.get("cut_rpm", 6500.0), 5500.0, 7500.0)
		r.engine.redline_rpm = r.engine.cut_rpm - 300.0
		if r.engine.get("diesel", false):          # no diesel o mapa próprio mexe em pressão e combustível juntos; o giro muda pouco
			r.engine.torque_gain = 1.0 + 0.55 * b
			r.engine.cut_rpm = clampf(custom_ecu.get("cut_rpm", 4600.0), 4300.0, 5000.0); r.engine.redline_rpm = r.engine.cut_rpm - 200.0
		r.engine.lambda_wot = clampf(custom_ecu.get("lambda", 0.92), 0.80, 1.05)
		r.engine.knock_margin = clampf(custom_ecu.get("knock_margin", 0.92), 0.70, 1.15)
	if not extra.is_empty():
		r.engine.boost_map = _merge_boost(r.engine.boost_map, extra)
	# medida diferente da de fábrica: pneu mais largo segura mais e rola pior; lateral mais baixa torce menos e responde mais rápido
	var p0: Dictionary = PartsCatalog.part(pkg.manifest.stock_build.tires).get("provides", {})
	if not p0.is_empty():
		var larg: float = float(r.tire.width_mm) / p0.width
		var lado: float = (p0.width * p0.aspect) / (float(r.tire.width_mm) * r.tire.aspect)
		r.tire.mu *= pow(larg, 0.20); r.tire.rolling_coef *= pow(larg, 0.30)
		r.tire.b_lat *= pow(clampf(lado, 0.6, 2.4), 0.18)
	if pkg.physics.has("cacamba"):          # caminhonete: x atrás do eixo dianteiro e z acima do chão do meio da carga, em metros; util_kg é o limite
		r.chassis.cacamba = pkg.physics.cacamba
	# massa não suspensa e refrigeração de freios acompanham o conjunto instalado
	return r


## Verifica encaixe físico e coerência mecânica. Retorna [{level, slot, msg}].
static func check(pkg: VehiclePackage, build: Dictionary) -> Array:
	PartsCatalog.select(pkg)
	var out := []
	var fit: Dictionary = pkg.physics.get("fitment", {})
	for slot in build:
		var part := PartsCatalog.part(build[slot])
		if part.is_empty():
			out.append({"level": "bloqueia", "slot": slot, "msg": "Peça desconhecida: %s" % build[slot]})
			continue
		if part.slot != slot:
			out.append({"level": "bloqueia", "slot": slot, "msg": "%s não é uma peça desta posição." % part.name})
		for k in part.fits:
			if not fit.get(k, "") in part.fits[k]:
				out.append({"level": "bloqueia", "slot": slot, "msg": "%s não serve neste veículo (%s)." % [part.name, fit.get(k, "?")]})
		for q in part.requires:
			var other := PartsCatalog.part(build.get(q.slot, ""))
			var have: float = other.get("provides", {}).get(q.key, 0.0)
			var ok := false
			match q.op:
				">=": ok = have >= q.value
				"<=": ok = have <= q.value
				"==": ok = is_equal_approx(have, q.value)
			if not ok:
				out.append({"level": q.level, "slot": slot, "msg": q.msg})
		if slot == "wheels" and part.provides.rim > fit.get("rim_max", 99):
			out.append({"level": "bloqueia", "slot": slot, "msg": "Roda grande demais para a caixa de roda."})
		if slot == "tires" and part.provides.width > fit.get("tire_width_max", 999):
			out.append({"level": "bloqueia", "slot": slot, "msg": "Pneu largo demais para a caixa de roda."})
		if slot == "tires":
			var dev := PartLibrary.radius_of(part.id) / PartLibrary.radius_of(pkg.manifest.stock_build.tires) - 1.0
			if dev > fit.get("tire_growth_max", 0.045):
				out.append({"level": "bloqueia", "slot": slot, "msg": "Pneu alto demais: rasparia na caixa de roda."})
			elif absf(dev) > 0.03:
				out.append({"level": "avisa", "slot": slot, "msg": "Diâmetro %+d%% em relação ao original: muda velocímetro e relação final." % roundi(dev * 100.0)})
	return out


static func can_install(pkg: VehiclePackage, build: Dictionary) -> bool:
	return not check(pkg, build).any(func(i): return i.level == "bloqueia")


static func _read_key(r: Dictionary, path: String) -> float:
	var k := path.split(".")
	return r[k[0]][k[1]]


static func _put(r: Dictionary, path: String, v: Variant) -> void:
	var k := path.split(".")
	r[k[0]][k[1]] = v


static func _merge_boost(map: Array, extra: Array) -> Array:
	var ex: PackedFloat64Array = []
	var ey: PackedFloat64Array = []
	for row in extra:
		ex.append(row[0])
		ey.append(row[1])
	var out := []
	for row in map:
		var add := EngineModel.lookup(ex, ey, row[0])
		out.append([row[0], row[1] + add, row[2] + add])
	return out
