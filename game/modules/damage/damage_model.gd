class_name DamageModel
extends RefCounted
## Projetinho Damage — desgaste por histórico de uso (soma de Miner) e falhas por estado.
## Não há sorteio: a mesma condução com as mesmas peças sempre produz o mesmo resultado.

enum Level { OK, ATENCAO, CRITICO, FALHA }

const LABELS := {
	"turbo": "Turbina", "pistons": "Pistões", "rods": "Bielas e bronzinas", "head_gasket": "Junta do cabeçote",
	"spark_plugs": "Velas", "fuel_pump": "Bomba de combustível", "injectors": "Injetores", "clutch": "Bloqueio do conversor",
	"transmission": "Transmissão", "radiator": "Arrefecimento", "oil": "Óleo do motor", "battery": "Bateria",
	"brakes": "Freios", "tires": "Pneus", "air_filter": "Filtro de ar", "intercooler": "Mangueiras de pressão",
}
## Peças que carregam desgaste próprio; trocar a peça zera o desgaste dela.
const SLOT_OF := {"head_gasket": "pistons", "oil": ""}

var wear := {}                 ## 0 novo .. 1 destruído
var ratings := {}
var life := {}                 ## multiplicador de vida por peça instalada
var coolant_l := 1.0           ## fração do sistema
var oil_l := 1.0
var charge := 1.0              ## carga da bateria
var starter0 := 1.0            ## força do arranque com a bateria instalada, nova e carregada
var fire := 0.0                ## 0..1
var smoke := {"white": 0.0, "blue": 0.0, "black": 0.0, "engine": 0.0}
var vibration := 0.0
var seized := false
var hidden := []               ## o que este carro não tem (turbina e mangueiras de pressão no aspirado)
var history := {"seconds": 0.0, "knock_s": 0.0, "overheat_s": 0.0, "cold_abuse_s": 0.0, "starts": 0, "max_coolant": 0.0, "max_boost": 0.0}
var lights := {}
var _t := 0.0
var _mis := 0.0


func _init() -> void:
	for k in LABELS:
		wear[k] = 0.0
		life[k] = 1.0


func configure(resolved: Dictionary, build: Dictionary) -> void:
	ratings = resolved.ratings
	starter0 = resolved.engine.starter_power
	hidden = ["turbo", "intercooler"] if resolved.engine.aspirated else []
	if resolved.engine.get("diesel", false): hidden.append("spark_plugs")          # diesel não tem vela de ignição
	for k in LABELS:
		var slot: String = SLOT_OF.get(k, k)
		var part := PartsCatalog.part(build.get(slot, ""))
		life[k] = part.get("life", 1.0) * lerpf(0.75, 1.1, part.get("quality", 0.85)) if not part.is_empty() else 1.0


## Avança o desgaste. `gain` acelera o tempo nos testes de durabilidade.
func accumulate(s: VehicleSim, dt: float, gain := 1.0) -> void:
	_t += dt
	if _t < 0.02:
		return
	var h := _t * gain
	_t = 0.0
	var e := s.engine
	var r := e.rpm()
	var on := e.running
	history.seconds += h if on else 0.0
	history.max_boost = maxf(history.max_boost, e.boost_bar())
	history.max_coolant = maxf(history.max_coolant, e.coolant - 273.15)
	var tc := e.coolant - 273.15
	var to := e.oil - 273.15
	if on:
		# fadiga: taxa ~ (esforço / capacidade)^m; em uso normal a vida é de milhares de horas
		_add("pistons", h * (_fat(e.peak_pressure / ratings.peak_pressure, 14.0, 9.0e-6) + e.knock * 0.012))
		var rod := maxf(absf(e.t_ind) / ratings.rod_torque, pow(r / ratings.rod_rpm, 2.0))
		_add("rods", h * _fat(rod, 13.0, 1.1e-5) * (1.0 + 6.0 * maxf(0.6 - e.hp.oil, 0.0)))
		if e.oil_pressure < 0.9 and r > 1500.0:
			_add("rods", h * 0.02 * (r / 3000.0))
		_add("turbo", h * (_fat(e.turbo_w / ratings.turbo_speed, 16.0, 1.4e-5) + maxf(to - 135.0, 0.0) * 2.0e-5))
		if e.oil_pressure < 0.8 and e.turbo_w > 6000.0:
			_add("turbo", h * 0.01)
		if not e.diesel: _add("spark_plugs", h * (2.0e-7 + _fat(e.peak_pressure / ratings.ignition_pressure, 10.0, 2.2e-5)))
		_add("air_filter", h * e.mdot_air * 1.6e-5)
		_add("oil", h * (6.0e-7 + 2.4e-4 * exp((to - 150.0) / 14.0)))
		if to < 55.0 and r > 3800.0:
			history.cold_abuse_s += h
			_add("rods", h * 1.2e-4)
			_add("turbo", h * 1.0e-4)
		var need: float = e.mdot_fuel * 1000.0 / (1.0 if e.diesel else lerpf(0.74, 1.0, e.ethanol))      # cada peça se gasta conforme a própria folga
		_add("fuel_pump", h * _fat(need / maxf(e.cfg.pump_g_s, 0.1), 9.0, 4.0e-5))
		_add("injectors", h * _fat(need / maxf(e.cfg.injector_g_s, 0.1), 9.0, 2.0e-5))
		_add("intercooler", h * _fat(e.turbo_pressure_bar() / 1.9, 9.0, 3.0e-5))
		if e.knock > 0.0:
			history.knock_s += h
		if tc > 112.0:
			history.overheat_s += h
			_add("head_gasket", h * (tc - 112.0) * 6.0e-4)
			_add("pistons", h * maxf(tc - 122.0, 0.0) * 4.0e-4)
	_add("radiator", h * 8.0e-8)
	var tm := absf(s.t_couple)
	_add("clutch", h * (_fat(tm / ratings.clutch_torque, 12.0, 1.6e-5) + s.coupling.slip_power * s.coupling.lock * 5.0e-6 / ratings.clutch_torque))
	_add("transmission", h * _fat(tm / ratings.trans_torque, 11.0, 1.8e-5))
	for i in 4:
		_add("brakes", h * s.brake * absf(s.w[i]) * 2.0e-7 * (1.0 + maxf(s.brake_c[i] - 673.0, 0.0) * 0.01))
		_add("tires", h * (absf(s.kappa[i] * s.fx[i]) + absf(sin(s.alpha[i]) * s.fy[i])) * absf(s.speed_ms()) * 3.0e-9 * (1.0 + maxf(s.pneu_c[i] - 105.0, 0.0) * 0.02))

	# fluidos: vazam por junta e radiador gastos e fervem quando passam da pressão da tampa
	var leak: float = maxf(wear.radiator - 0.5, 0.0) * 0.004 + maxf(wear.head_gasket - 0.45, 0.0) * 0.006
	leak += maxf(tc - 118.0, 0.0) * 2.0e-4
	coolant_l = clampf(coolant_l - h * leak * (1.0 if tc > 70.0 else 0.0), 0.0, 1.0)
	oil_l = clampf(oil_l - h * (maxf(wear.rods - 0.65, 0.0) + maxf(wear.turbo - 0.55, 0.0)) * 0.003 * (1.0 if on else 0.0), 0.0, 1.0)
	var alt := 1.0 if on and r > 600.0 else 0.0
	charge = clampf(charge + h * (alt * 0.0006 * (1.0 - wear.battery) - (0.00002 if e.ignition else 0.0) - (0.004 if e.starter else 0.0)), 0.0, 1.0)

	# incêndio só em sequência extrema: óleo vazando sobre carcaça muito quente, por tempo
	var hot := clampf((e.housing - 900.0) / 250.0, 0.0, 1.0)
	var oily := clampf((wear.turbo - 0.8) * 4.0, 0.0, 1.0) * (1.0 if oil_l < 0.97 else 0.0)
	fire = clampf(fire + h * (hot * oily * 0.03 - (0.01 if fire < 0.5 else -0.02)), 0.0, 1.0)
	_apply(e, s, h, on)


func _apply(e: EngineModel, s: VehicleSim, h: float, on: bool) -> void:
	var p := e.hp
	p.turbo_eff = 1.0 - 0.75 * _late(wear.turbo, 0.30)
	p.boost_leak = 0.85 * _late(wear.intercooler, 0.55)
	p.compression = 1.0 - 0.8 * maxf(_late(wear.pistons, 0.35), 0.6 * _late(wear.head_gasket, 0.5))
	p.friction = 1.0 + 1.6 * _late(wear.rods, 0.45) + 0.6 * wear.oil
	p.cooling = 1.0 - 0.8 * _late(wear.radiator, 0.4)
	p.coolant_level = clampf(coolant_l * 1.15 - 0.10, 0.03, 1.0)
	p.oil = clampf(oil_l * 1.3 - 0.3, 0.0, 1.0) * (1.0 - 0.5 * _late(wear.rods, 0.5)) * (1.0 - 0.3 * wear.oil)
	p.fuel = 1.0 - 0.75 * _late(maxf(wear.fuel_pump, wear.injectors), 0.4)
	p.ignition = 1.0 - 0.15 * wear.spark_plugs
	p.filter = 1.0 + 4.0 * _late(wear.air_filter, 0.3)      # filtro entupido segura o ar
	# falha de ignição: vela gasta não vence a pressão do cilindro
	var need: float = e.peak_pressure / ratings.ignition_pressure
	var goal := clampf((need * (1.0 + 0.7 * wear.spark_plugs) - 1.12) * 1.1, 0.0, 0.45) if on and not e.diesel else 0.0
	if e.diesel and on: goal = 0.30 * _late(wear.injectors, 0.6)          # bico gasto falha
	goal = maxf(goal, 0.33 * _late(wear.pistons, 0.75))
	if on:                                   # vela no fim da vida e junta vazando entre cilindros falham mesmo sem muita pressão
		goal = maxf(goal, maxf(0.28 * _late(wear.spark_plugs, 0.7), 0.22 * _late(wear.head_gasket, 0.65)))
	if charge < 0.12:
		goal = maxf(goal, 0.3)
	_mis = lerpf(_mis, goal, minf(h * 4.0, 1.0))
	e.misfire = _mis
	e.cfg.starter_power = starter0 * clampf(charge * 1.6, 0.0, 1.0) * (1.0 - 0.6 * wear.battery)
	if s.coupling is Coupling.TorqueConverter or s.coupling is Coupling.FrictionClutch:
		s.coupling.grip = 1.0 - 0.8 * _late(wear.clutch, 0.4)
	s.gearbox.slow = 1.0 + 3.0 * _late(wear.transmission, 0.4)
	s.cfg.tire_grip = 1.0 - 0.35 * wear.tires
	s.pads = 1.0 - 0.55 * _late(wear.brakes, 0.6)      # pastilha no fim freia menos e esquenta mais cedo
	seized = wear.rods >= 1.0 or wear.pistons >= 1.0
	if seized:
		e.ignition = false
		e.omega = maxf(e.omega - 300.0 * h, 0.0)
	vibration = clampf(0.9 * _mis * 2.0 + _late(wear.rods, 0.5) + e.knock * 0.5, 0.0, 1.5)
	var tc := e.coolant - 273.15
	smoke.white = clampf(_late(wear.head_gasket, 0.4), 0.0, 1.0) if on else 0.0
	smoke.blue = clampf(maxf(_late(wear.turbo, 0.5), _late(wear.pistons, 0.5)), 0.0, 1.0) if on else 0.0
	smoke.black = clampf(((1.12 if e.diesel else 0.90) - e.lambda) * 5.0, 0.0, 0.8) if on else 0.0
	smoke.engine = clampf(maxf((tc - 116.0) / 14.0, fire * 1.5), 0.0, 1.0)
	lights = {
		"check": _mis > 0.04 or wear.turbo > 0.55 or wear.fuel_pump > 0.6 or wear.injectors > 0.6 or e.knock > 0.05 or wear.intercooler > 0.7,
		"oil": e.ignition and (not on or e.oil_pressure < 0.8),
		"temp": tc > 112.0,
		"battery": e.ignition and (not on or charge < 0.25),
		"trans": wear.transmission > 0.6 or wear.clutch > 0.65,
		"brakes": wear.brakes > 0.8,
	}


func set_wear(key: String, v: float) -> void:
	wear[key] = clampf(v, 0.0, 1.0)


## Troca de peça: zera o desgaste associado àquela posição.
func replaced(slot: String) -> void:
	for k in LABELS:
		if SLOT_OF.get(k, k) == slot:
			wear[k] = 0.0
	if slot == "radiator":
		coolant_l = 1.0
	if slot == "battery":
		charge = 1.0
	if slot in ["pistons", "rods"]:
		seized = wear.rods >= 1.0 or wear.pistons >= 1.0


func service_fluids() -> void:
	wear.oil = 0.0
	oil_l = 1.0
	coolant_l = 1.0


static func level(v: float) -> Level:
	if v >= 0.92: return Level.FALHA
	if v >= 0.65: return Level.CRITICO
	if v >= 0.35: return Level.ATENCAO
	return Level.OK


## Leitura do scanner da oficina: sintomas com causa provável.
func diagnose(e: EngineModel) -> Array:
	var out := []
	for k in LABELS:
		var l := level(wear[k])
		if l != Level.OK:
			out.append({"part": k, "level": l, "msg": "%s com %d%% de desgaste" % [LABELS[k], roundi(wear[k] * 100.0)]})
	if _mis > 0.04:
		out.append({"part": "injectors" if e.diesel else "spark_plugs", "level": Level.ATENCAO, "msg": "Falhas de ignição em %d%% dos ciclos" % roundi(_mis * 100.0)})
	if coolant_l < 0.85:
		out.append({"part": "radiator", "level": Level.CRITICO, "msg": "Líquido de arrefecimento em %d%%" % roundi(coolant_l * 100.0)})
	if oil_l < 0.85:
		out.append({"part": "oil", "level": Level.CRITICO, "msg": "Óleo em %d%% do nível" % roundi(oil_l * 100.0)})
	if charge < 0.3:
		out.append({"part": "battery", "level": Level.CRITICO, "msg": "Bateria com %d%% de carga" % roundi(charge * 100.0)})
	if e.knock > 0.05:
		out.append({"part": "pistons", "level": Level.CRITICO, "msg": "Detonação além do controle da ECU"})
	if seized:
		out.append({"part": "rods", "level": Level.FALHA, "msg": "Motor travado: quebra interna"})
	return out


func to_dict() -> Dictionary:
	return {"wear": wear.duplicate(), "coolant": coolant_l, "oil": oil_l, "charge": charge, "history": history.duplicate()}


func from_dict(d: Dictionary) -> void:
	for k in d.get("wear", {}):
		if wear.has(k):
			wear[k] = float(d.wear[k])
	coolant_l = d.get("coolant", 1.0)
	oil_l = d.get("oil", 1.0)
	charge = d.get("charge", 1.0)
	history.merge(d.get("history", {}), true)


func _add(k: String, v: float) -> void:
	if k in hidden:
		return
	wear[k] = clampf(wear[k] + v / maxf(life[k], 0.05), 0.0, 1.0)


static func _fat(stress: float, m: float, rate: float) -> float:
	return rate * pow(maxf(stress, 0.0), m)


static func _late(v: float, from: float) -> float:
	return clampf((v - from) / (1.0 - from), 0.0, 1.0)
