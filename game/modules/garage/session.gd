class_name Session
extends Node
## Uma sessão com um veículo: simulação, dinamômetro, desgaste, elétrica e comandos.
## A interface e a cena só leem este objeto; ele não depende delas.

signal build_changed
signal custom_changed
signal pull_finished(result: Dictionary)
signal message(text: String, kind: String)
signal event(kind: String)

const IGN_OFF := 0
const IGN_ON := 1
var pkg: VehiclePackage
var state := {}
var build := {}
var resolved := {}
var sim := VehicleSim.new()
var damage := DamageModel.new()
var dyno: DynoController
var ignition := IGN_OFF
var lights := {"low": false, "left": false, "right": false, "hazard": false, "dome": false, "wiper": false, "high": false}
var blink_on := false
var fan := true                ## ventilador do dinamômetro
var telemetry := {}
var last_result := {}
var paused := false
var in_car := true
var seconds := 0.0
var trace := []                ## últimos segundos para o gráfico ao vivo
var fisica_us := 0               ## quanto a física custou no último quadro
var _acc := 0.0
var _blink := 0.0
var _crank := 0.0
var _trace_t := 0.0
var _kml := 0.0
var _warned := {}
var _prev_gear := 0
var _boost_peak := 0.0


func open(vehicle: String) -> bool:
	pkg = VehiclePackage.open(vehicle)
	if not pkg.is_valid():
		for e in pkg.errors:
			push_error(e)
		return false
	PartsCatalog.select(pkg)
	state = App.vehicle_state(pkg)
	build = state.build
	sim.damage = damage
	_configure()
	damage.from_dict(state.damage)
	dyno = DynoController.new(sim)
	dyno.finished.connect(_on_pull)
	sim.engine.reset_temperatures(false)
	sim.engine.ethanol = state.ethanol
	sim.fuel_l = state.fuel
	sim.handbrake = true
	return true


func _configure() -> void:
	resolved = BuildResolver.resolve(pkg, build, state.get("ecu_custom", {}) if build.ecu == "ecu_custom" else {})
	var temps := [sim.engine.coolant, sim.engine.oil, sim.engine.iat, sim.engine.egt, sim.engine.housing]
	var was := sim.cfg.is_empty()
	sim.configure(resolved)
	damage.configure(resolved, build)
	if not was:
		sim.engine.coolant = temps[0]; sim.engine.oil = temps[1]; sim.engine.iat = temps[2]; sim.engine.egt = temps[3]; sim.engine.housing = temps[4]
	sim.engine.ethanol = state.get("ethanol", 1.0)


# ---------- comandos
func toggle_engine() -> void:
	if sim.engine.running or sim.engine.starter:
		stop_engine()
	else:
		start_engine()


func start_engine() -> void:
	if damage.seized:
		message.emit("O motor está travado. Faça o diagnóstico na oficina.", "erro")
		event.emit("erro")
		return
	var pisada := sim.gearbox.kind == "manual" and (sim.clutch_pedal > 0.6 or not sim.pe_proprio)
	if sim.gearbox.selector != Gearbox.Sel.P and sim.gearbox.selector != Gearbox.Sel.N and not pisada:
		message.emit("Pise na embreagem ou ponha em ponto morto para dar a partida." if sim.gearbox.kind == "manual" else "Coloque o câmbio em P ou N para dar a partida.", "aviso")
		return
	ignition = IGN_ON
	sim.engine.ignition = true
	sim.engine.starter = true
	_crank = 0.0
	event.emit("rele")


func stop_engine() -> void:
	if dyno.busy():
		dyno.abort("Motor desligado pelo operador.")
	ignition = IGN_OFF
	sim.engine.ignition = false
	sim.engine.starter = false


func select(sel: int) -> void:
	if dyno.busy():
		return
	if sel != Gearbox.Sel.P and sel != Gearbox.Sel.N and sim.brake < 0.1 and sim.gearbox.selector == Gearbox.Sel.P:
		sim.brake = 1.0           # o jogo pisa no freio por você ao sair do P
	if sim.gearbox.select(sel, speed()):
		event.emit("cambio")
	else:
		message.emit("Pare o carro antes de mudar para essa posição.", "aviso")
		event.emit("erro")


func shift(d: int) -> void:
	if dyno.busy():
		return
	var gb := sim.gearbox
	if gb.kind == "manual":
		if sim.pe_proprio and sim.clutch_pedal < 0.6:
			event.emit("erro"); message.emit("Pise na embreagem para trocar de marcha.", "aviso")
		elif gb.alavanca(d, speed(), sim.giro_roda()):
			event.emit("cambio")
		else:
			event.emit("erro")
		return
	if gb.selector == Gearbox.Sel.D and gb.kind != "cvt":      # no CVT, em D, a borboleta segura uma marcha virtual por alguns segundos
		gb.select(Gearbox.Sel.M, speed())
	if gb.selector in [Gearbox.Sel.D, Gearbox.Sel.M] and not sim.gearbox.request(d, sim.turbine_rpm):
		event.emit("erro")


func toggle_handbrake() -> void:
	sim.handbrake = not sim.handbrake
	event.emit("freio_mao")


func set_mode(m: String) -> void:
	sim.set_mode(m)
	message.emit("Modo %s" % {"eco": "Eco", "normal": "Normal", "sport": "Sport"}[m], "info")


func next_mode() -> void:
	set_mode({"eco": "normal", "normal": "sport", "sport": "eco"}[sim.mode])


func start_pull() -> bool:
	if not sim.on_dyno:
		message.emit("Leve o carro para o dinamômetro primeiro.", "aviso")
		return false
	if sim.handbrake and sim.engine.running:
		sim.handbrake = false
	sim.brake = 0.0
	var err := dyno.start_pull()
	if err != "":
		message.emit(err, "aviso")
	return err == ""


## Peso na caçamba: vazia, um terço, dois terços e cheia, uma etapa por toque. Devolve o texto para a tela.
func proxima_carga() -> String:
	var util: float = resolved.chassis.cacamba.util_kg
	var i := (roundi(sim.carga_kg / util * 3.0) + 1) % 4
	sim.poe_carga(util * i / 3.0)
	return texto_carga()


func texto_carga() -> String:
	return "vazia" if sim.carga_kg < 1.0 else "%d kg" % roundi(sim.carga_kg)


func set_fuel(ethanol: float) -> void:
	state.ethanol = ethanol
	sim.engine.ethanol = ethanol
	App.mark_dirty()


func speed() -> float:
	return sim.roller_v if sim.on_dyno else sim.speed_ms()


# ---------- oficina
## Troca uma peça. Devolve a lista de avisos; vazia ou só alertas = instalada.
func install(slot: String, part_id: String) -> Array:
	if sim.engine.running:
		return [{"level": "bloqueia", "slot": slot, "msg": "Desligue o motor antes de trocar peças."}]
	var trial := build.duplicate()
	trial[slot] = part_id
	var issues := BuildResolver.check(pkg, trial)
	if issues.any(func(i): return i.level == "bloqueia"):
		return issues
	var name_: String = PartsCatalog.part(part_id).name
	build[slot] = part_id
	damage.replaced(slot)
	_after_work("Instalado: " + name_)
	return issues


func install_set(parts: Dictionary, label: String) -> Array:
	if sim.engine.running:
		return [{"level": "bloqueia", "slot": "", "msg": "Desligue o motor antes de trocar peças."}]
	var issues := BuildResolver.check(pkg, parts)
	if issues.any(func(i): return i.level == "bloqueia"):
		return issues
	for s in parts:
		if build.get(s) != parts[s]:
			build[s] = parts[s]
			damage.replaced(s)
	_after_work("Conjunto instalado: " + label)
	return issues


## Amassado novo: junta com o vizinho em vez de encher a lista. A lataria não muda a mecânica.
func amassa(x: float, y: float, z: float, d: Vector3, fundo: float) -> void:
	var l: Array = state.get_or_add("lataria", [])
	for q in l:
		if Vector3(q[0] - x, q[1] - y, q[2] - z).length() < 0.28:
			q[6] = minf(q[6] + fundo * 0.6, 0.055); return
	l.append([x, y, z, d.x, d.y, d.z, minf(fundo, 0.055)])
	if l.size() > 6:
		l.pop_front()


func lava_e_desamassa() -> void:
	state.lataria = []; lava()


func lava() -> void:
	state.sujeira = 0.0; state.barro = [0.0, 0.0, 0.0, 0.0]; state.umido = 0.0; state.barro_sorte = randf() * 50.0
	App.mark_dirty()


func repair(component: String) -> void:
	var slot: String = DamageModel.SLOT_OF.get(component, component)
	if component == "oil":
		damage.service_fluids()
		_after_work("Óleo, filtro e fluidos trocados")
		return
	damage.replaced(slot)
	_after_work("Peça nova: " + DamageModel.LABELS[component])


func set_ecu_custom(d: Dictionary) -> void:
	state.ecu_custom = d
	_after_work("Mapa personalizado gravado")


func set_custom(key: String, v: Variant) -> void:
	state.custom[key] = v
	App.mark_dirty()
	custom_changed.emit()


func _after_work(text: String) -> void:
	state.log.push_front({"t": Time.get_datetime_string_from_system(false, true), "text": text, "hours": damage.history.seconds / 3600.0})
	if state.log.size() > 60:
		state.log.resize(60)
	_configure()
	_store()
	build_changed.emit()


func _store() -> void:
	state.build = build
	state.damage = damage.to_dict()
	state.fuel = sim.fuel_l
	App.mark_dirty()


func _on_pull(r: Dictionary) -> void:
	sim.dyno_fan = 18.0 if fan else 0.0
	if r.ok:
		r.id = Time.get_unix_time_from_system()
		r.when = Time.get_datetime_string_from_system(false, true)
		r.stage = PartsCatalog.stage_of(pkg, build)
		r.build = build.duplicate()
		last_result = r
		state.history.push_front(r)
		if state.history.size() > 24:
			state.history.resize(24)
		_store()
		App.save_state()
	pull_finished.emit(r)


# ---------- laço
## Passos fixos de 2 ms, seja qual for o FPS. O tempo que sobra vai para a simulação, que desenha o carro no instante exato do quadro.
func passo_fisica(dt: float) -> void:
	_acc = minf(_acc + dt, 0.08)
	while _acc >= VehicleSim.DT:
		if sim.on_dyno:
			dyno.step(VehicleSim.DT)
		sim.step(VehicleSim.DT)
		_acc -= VehicleSim.DT
	sim._acc = _acc



func _process(dt: float) -> void:
	if pkg == null or paused:
		return
	dt = minf(dt, 0.1)
	seconds += dt
	sim.dyno_fan = 18.0 if fan else 0.0
	var t0 := Time.get_ticks_usec()
	passo_fisica(dt)
	if sim.chao:
		sim.colide()
	fisica_us = Time.get_ticks_usec() - t0
	var e := sim.engine
	if e.starter:
		_crank += dt
		if e.running and e.rpm() > 600.0:
			e.starter = false
		elif _crank > 6.0:
			e.starter = false
			message.emit("O motor não pegou. Bateria com %d%% de carga." % roundi(damage.charge * 100.0) if damage.charge < 0.3 else "O motor não pegou. Veja o diagnóstico.", "erro")
	_blinkers(dt)
	_telemetry(dt)
	_warnings()


func _blinkers(dt: float) -> void:
	if lights.left or lights.right or lights.hazard:
		_blink += dt
		if _blink > 0.36:
			_blink = 0.0
			blink_on = not blink_on
			event.emit("seta_on" if blink_on else "seta_off")
	else:
		blink_on = false
		_blink = 0.3


func _telemetry(dt: float) -> void:
	var e := sim.engine
	var v := speed()
	var lph := sim.consumption_lph()
	var solto: bool = sim.gearbox.selector in [Gearbox.Sel.P, Gearbox.Sel.N]                     # em ponto morto mostra litros por hora
	var inst := minf(v * 3.6 / lph, 99.9) if lph > 0.05 and v > 1.5 and not solto else 0.0
	_kml = lerpf(_kml, inst, minf(dt * 2.0, 1.0))
	state.km += v * dt / 1000.0
	state.fuel = sim.fuel_l
	var pe := e.power_kw() / 0.7355
	var pw := sim.p_wheels / 735.5
	telemetry = {
		"rpm": e.rpm(), "speed": absf(v) * 3.6, "gear": sim.gearbox.label(), "power_engine": pe, "power_wheel": pw, "loss": maxf(pe - pw, 0.0), "torque": e.t_out, "boost": e.boost_bar(),
		"coolant": e.coolant - 273.15, "oil": e.oil - 273.15, "iat": e.iat - 273.15, "egt": e.egt - 273.15, "lph": lph, "kml": _kml, "rail": e.fuel_pressure, "oil_p": e.oil_pressure,
		"lambda": e.lambda, "retard": e.retard, "knock": e.knock, "throttle": e.throttle, "turbo_krpm": e.turbo_w * 9.5493 / 1000.0, "fuel": sim.fuel_l, "misfire": e.misfire,
	}
	_trace_t += dt
	if _trace_t >= 0.05:
		_trace_t = 0.0
		trace.append([seconds, telemetry.rpm, telemetry.boost, telemetry.power_engine, telemetry.torque, telemetry.speed])
		if trace.size() > 400:
			trace = trace.slice(trace.size() - 400)
	if sim.gearbox.gear != _prev_gear:
		_prev_gear = sim.gearbox.gear


func _warnings() -> void:
	var w := {
		"temp": ["Motor superaquecendo. Tire o pé e deixe o ventilador ligado.", damage.lights.get("temp", false)],
		"oil": ["Pressão de óleo baixa! Desligue o motor.", damage.lights.get("oil", false) and sim.engine.running and sim.engine.rpm() > 700.0],
		"knock": ["Detonação detectada. Alivie a carga ou use etanol.", sim.engine.knock > 0.05],
		"seized": ["Quebra interna: o motor travou.", damage.seized], "fire": ["Princípio de incêndio no cofre! Desligue o motor.", damage.fire > 0.3],
	}
	for k in w:
		if w[k][1] and not _warned.get(k, false):
			_warned[k] = true
			message.emit(w[k][0], "erro")
			event.emit("aviso")
		elif not w[k][1]:
			_warned[k] = false


func close() -> void:
	_store()
	App.save_state()
