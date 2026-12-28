class_name DynoController
extends RefCounted
## Projetinho Dyno — dinamômetro de rolos sincronizados.
## A potência é medida no rolo (força x velocidade) e a do motor é estimada pela
## desaceleração em neutro, como em um dinamômetro real. Nada é lido de tabela.

signal finished(result: Dictionary)
signal phase_changed(phase: String)

enum Load { INERCIA, ESTRADA, VELOCIDADE, CONSTANTE }

var sim: VehicleSim
var load_mode := Load.ESTRADA      ## com a resistência do ar: a velocidade no rolo é a mesma da rua
var hold_speed := 60.0 / 3.6
var constant_n := 400.0
var phase := "livre"          ## livre, prepara, puxada, desacelera
var progress := 0.0
var _i := 0.0
var _t := 0.0
var _gear := 4
var _samples := []
var _loss := []
var _abort := ""
var _start_rpm := 1500.0
var _v_prev := 0.0


func _init(s: VehicleSim) -> void:
	sim = s
	s.on_dyno = true


func busy() -> bool:
	return phase != "livre"


func start_pull(start_rpm := 1500.0) -> String:
	if sim.engine.diesel: start_rpm = minf(start_rpm, 1150.0)          # o torque do diesel já está todo ali em 1.400 rpm
	if busy():
		return "Teste em andamento."
	if not sim.engine.running:
		return "Ligue o motor antes do teste."
	if sim.engine.oil < 333.0:
		return "Óleo frio (%d °C). Aqueça até 60 °C." % roundi(sim.engine.oil - 273.15)
	if sim.handbrake:
		return "Solte o freio de mão."
	_gear = _direct_gear()
	_start_rpm = start_rpm
	_samples.clear()
	_loss.clear()
	_abort = ""
	sim.gearbox.select(Gearbox.Sel.D, 0.0)
	_enter("prepara")
	return ""


func abort(reason := "Interrompido pelo operador.") -> void:
	_abort = reason
	_end()


func step(dt: float) -> void:
	_t += dt
	var v := sim.roller_v
	match phase:
		"livre":
			sim.roller_load = _free_load(v, dt)
		"prepara":
			var gb := sim.gearbox
			gb.hold_gear = gb.gear == _gear
			if gb.kind == "cvt":
				gb.hold_to = _gear          # no CVT o teste prende a relação perto de 1:1
			elif gb.gear < _gear and gb.gear > 0:
				gb.request(1, sim.turbine_rpm)
			var goal := _start_rpm / EngineModel.RPM / gb.ratio_of(_gear) * sim.tires[0].radius
			sim.brake = 0.0
			sim.pedal = clampf(0.16 + (goal - v) * 0.06, 0.0, 0.5)
			sim.roller_load = maxf((v - goal) * 900.0, 0.0)
			progress = clampf(_t / 8.0, 0.0, 1.0) * 0.2
			if gb.gear == _gear and not gb.shifting() and absf(v - goal) < 0.5 and _t > 1.5:
				_i = 0.0
				_enter("puxada")
			elif _t > 40.0:
				abort("Não foi possível estabilizar a rotação inicial.")
		"puxada":
			sim.pedal = 1.0
			# rampa controlada: o freio mantém aceleração de giro próxima de 260 rpm/s
			var rate := 260.0 / EngineModel.RPM / absf(sim.gearbox.ratio()) * sim.tires[0].radius
			var acc := (sim.roller_force - sim.roller_load) / sim.roller_mass
			_i = clampf(_i + (acc - rate) * sim.roller_mass * dt * 6.0, 0.0, 30000.0)
			if _t < 1.2:
				_i = maxf(_i, sim.roller_force * 0.92)      # segura até a turbina encher
			sim.roller_load = _i
			var rpm := sim.engine.rpm()
			if _t > 1.2:
				_samples.append([rpm, sim.p_wheels, sim.roller_v, sim.engine.boost_bar(), sim.engine.lambda, sim.engine.egt - 273.15, sim.engine.iat - 273.15, sim.engine.retard, sim.engine.knock, sim.engine.mdot_fuel, sim.engine.fuel_pressure, sim.engine.coolant - 273.15, _slip(), _t])
			progress = 0.2 + 0.6 * clampf((rpm - _start_rpm) / (sim.engine.cut_rpm - _start_rpm), 0.0, 1.0)
			if rpm > sim.engine.cut_rpm - 60.0 or (_t > 3.0 and sim.engine.limiter):
				sim.gearbox.hold_gear = false
				sim.gearbox.hold_to = 0
				sim.gearbox.select(Gearbox.Sel.N, 0.0)
				_enter("desacelera")
			elif not sim.engine.running:
				abort("O motor apagou durante a puxada.")
			elif _t > 45.0:
				abort("A rotação parou de subir: o motor não tem força para completar o teste.")
		"desacelera":
			sim.pedal = 0.0
			sim.roller_load = 0.0
			if _t > 0.4:
				# a energia guardada nas rodas ajuda a girar o rolo: soma de volta para achar a perda real
				var a := (sim.roller_v - _v_prev) / dt
				_loss.append([v, -sim.p_wheels - _wheel_mass() * a * v])
			progress = 0.8 + 0.2 * clampf(_t / 9.0, 0.0, 1.0)
			if _t > 9.0 or v < 8.0:
				_end()
	_v_prev = v


## Escorregamento total entre motor e rolo (conversor e pneus): o aparelho lê o giro do motor e a velocidade do rolo.
func _slip() -> float:
	var ideal := sim.engine.omega / maxf(absf(sim.gearbox.ratio()), 0.01) * sim.tires[0].radius
	return clampf(1.0 - sim.roller_v / maxf(ideal, 0.1), 0.0, 0.5)


## Inércia das quatro rodas vista como massa na superfície do rolo.
func _wheel_mass() -> float:
	var m := 0.0
	for t in sim.tires:
		m += t.inertia / (t.radius * t.radius)
	return m


func _free_load(v: float, dt: float) -> float:
	match load_mode:
		Load.ESTRADA:
			var c: Dictionary = sim.cfg.chassis
			return 0.5 * VehicleSim.RHO * c.cd * c.area * v * absf(v)
		Load.VELOCIDADE:
			_i = clampf(_i + (v - hold_speed) * 1800.0 * dt, 0.0, 20000.0)
			return maxf(_i + (v - hold_speed) * 2600.0, 0.0)
		Load.CONSTANTE:
			return constant_n if v > 0.3 else 0.0
	return 0.0


## Marcha mais próxima de 1:1 na caixa, praxe em dinamômetro.
func _direct_gear() -> int:
	var best := 1
	for i in sim.gearbox.ratios.size():
		if absf(sim.gearbox.ratios[i] - 1.0) < absf(sim.gearbox.ratios[best - 1] - 1.0):
			best = i + 1
	return best


func _enter(p: String) -> void:
	phase = p
	_t = 0.0
	phase_changed.emit(p)


func _end() -> void:
	sim.pedal = 0.0
	sim.gearbox.hold_gear = false
	sim.gearbox.hold_to = 0
	sim.roller_load = 0.0
	var res := _build_result()
	_enter("livre")
	progress = 0.0
	finished.emit(res)


## Agrupa as amostras em faixas de 100 rpm. Potência do motor = roda + perdas medidas.
func _build_result() -> Dictionary:
	var fit := _fit_loss()
	var bins := {}
	for s in _samples:
		var k := roundi(s[0] / 100.0) * 100
		if not bins.has(k):
			bins[k] = []
		bins[k].append(s)
	var keys := bins.keys()
	keys.sort()
	var curve := []
	var mean := {}          # tempo, rotação e velocidade médios de cada faixa, para achar as acelerações naquele ponto
	for k in keys:
		var m := Vector3.ZERO
		for s in bins[k]:
			m += Vector3(s[13], s[0], s[2])
		mean[k] = m / bins[k].size()
	var best := {"power_cv": 0.0, "power_rpm": 0, "torque_nm": 0.0, "torque_rpm": 0, "wheel_cv": 0.0, "wheel_rpm": 0, "wheel_torque_nm": 0.0, "losses": {}, "boost_bar": 0.0}
	var slip := 0.0
	for n in keys.size():
		var k: int = keys[n]
		var m0: Vector3 = mean[keys[maxi(n - 1, 0)]]
		var m1: Vector3 = mean[keys[mini(n + 1, keys.size() - 1)]]
		var rate := (m1.y - m0.y) / (m1.x - m0.x) if m1.x - m0.x > 1e-4 else 0.0
		var acc: PackedFloat64Array = []
		acc.resize(14)
		for s in bins[k]:
			for i in 14:
				acc[i] += s[i]
		for i in 14:
			acc[i] /= bins[k].size()
		var pw := acc[1]
		var acc_v: float = (m1.z - m0.z) / (m1.x - m0.x) if m1.x - m0.x > 1e-4 else 0.0      # do rolo, não do motor: com embreagem patinando os dois sobem em ritmos diferentes
		# da roda para o motor, uma perda de cada vez
		var l_roll: float = fit.x * acc[2] + fit.y * acc[2] * acc[2] * acc[2]        # rolagem e arrasto, medidos na desaceleração livre
		var l_wheels: float = _wheel_mass() * acc_v * acc[2]                          # energia que ficou girando as rodas
		var axle: float = pw + l_roll + l_wheels
		var l_slip: float = axle / (1.0 - acc[12]) - axle                             # conversor e pneus patinando
		var l_gear: float = (axle + l_slip) * (1.0 / sim.gearbox.efficiency - 1.0)    # atrito das engrenagens sob carga
		var om: float = acc[0] / EngineModel.RPM
		var l_engine: float = sim.engine.inertia * (rate / EngineModel.RPM) * om      # correção de inércia, como nos softwares de dinamômetro
		var pe := axle + l_slip + l_gear + l_engine
		var row := {
			"rpm": k, "wheel_cv": pw / 735.5, "engine_cv": pe / 735.5, "torque_nm": pe / om, "wheel_torque_nm": pw / om,
			"loss_cv": (pe - pw) / 735.5, "slip": acc[12], "boost": acc[3], "lambda": acc[4], "egt": acc[5], "iat": acc[6], "retard": acc[7], "knock": acc[8], "fuel_gs": acc[9] * 1000.0,
			"losses": {"rolagem": l_roll / 735.5, "rodas": l_wheels / 735.5, "escorregamento": l_slip / 735.5, "cambio": l_gear / 735.5, "motor": l_engine / 735.5},
		}
		curve.append(row)
		if k >= (1800 if sim.engine.diesel else 2500):
			slip = maxf(slip, acc[12])
		if row.engine_cv > best.power_cv:
			best.power_cv = row.engine_cv
			best.power_rpm = k
			best.losses = row.losses
		if row.wheel_cv > best.wheel_cv:
			best.wheel_cv = row.wheel_cv
			best.wheel_rpm = k
		best.wheel_torque_nm = maxf(best.wheel_torque_nm, row.wheel_torque_nm)
		if row.torque_nm > best.torque_nm:
			best.torque_nm = row.torque_nm
			best.torque_rpm = k
		best.boost_bar = maxf(best.boost_bar, row.boost)
	return {"ok": _abort == "", "error": _abort, "gear": _gear, "ethanol": sim.engine.ethanol, "peak": best, "curve": curve, "slip": slip,
		"warning": "O conversor ou a embreagem patinou até %d%%: a potência no motor é só uma estimativa. Confie na medida da roda." % roundi(slip * 100.0) if slip > 0.12 else ""}


## Ajusta perda = a*v + b*v^3 às amostras da desaceleração livre.
func _fit_loss() -> Vector2:
	if _loss.size() < 50:
		return Vector2(300.0, 0.0)
	var s11 := 0.0; var s12 := 0.0; var s22 := 0.0; var y1 := 0.0; var y2 := 0.0
	for l in _loss:
		var a: float = l[0]
		var b: float = a * a * a
		s11 += a * a; s12 += a * b; s22 += b * b
		y1 += a * l[1]; y2 += b * l[1]
	var det := s11 * s22 - s12 * s12
	if absf(det) < 1e-9:
		return Vector2(y1 / s11, 0.0)
	return Vector2((y1 * s22 - y2 * s12) / det, (y2 * s11 - y1 * s12) / det)
