class_name EngineModel
extends RefCounted
## Projetinho Physics — motor de valor médio, turbo ou aspirado.
## O torque não vem de uma curva: nasce da massa de ar (pressão, temperatura, eficiência
## volumétrica), da mistura, do avanço permitido pela detonação e do atrito.
## No diesel (`diesel` na ficha) não há borboleta nem vela: o pedal pede combustível e o ar é o que o turbo consegue mandar.

const R_AIR := 287.05
const CP_AIR := 1005.0
const CP_EXH := 1150.0
const P_ATM := 101325.0
const FOUR_PI := 4.0 * PI
const RPM := 60.0 / TAU

# --- parâmetros resolvidos (ficha + peças) ---
var cfg := {}
var disp := 0.001
var cr := 10.5
var inertia := 0.12
var idle_rpm := 820.0
var cut_rpm := 6500.0
var ve_x: PackedFloat64Array
var ve_y: PackedFloat64Array
var boost_x: PackedFloat64Array
var boost_gas: PackedFloat64Array
var boost_eth: PackedFloat64Array

# --- ambiente e comando ---
var t_amb := 298.15
var p_amb := P_ATM
var ethanol := 1.0            ## fração de etanol no tanque (0 = gasolina comum)
var pedal := 0.0
var pedal_gamma := 1.15
var boost_scale := 1.0
var torque_rate := 0.8
var torque_cut := 0.0         ## corte pedido por câmbio, TCS ou ESC (0..1)
var airflow_ms := 0.0         ## ar no radiador e no intercooler
var ignition := false
var starter := false
var fuel_available := true

# --- estado ---
var omega := 0.0
var map := P_ATM
var p_boost := P_ATM          ## pressão antes da borboleta
var turbo_w := 0.0
var wastegate := 0.0
var throttle := 0.0
var idle_air := 0.10
var iat := 298.15
var ic_temp := 298.15
var egt := 298.15
var coolant := 298.15
var oil := 298.15
var housing := 298.15
var lambda := 1.0
var retard := 0.0
var knock := 0.0              ## intensidade de detonação que escapou do controle
var knock_index := 0.0
var limiter := false
var running := false
var mdot_air := 0.0
var mdot_fuel := 0.0
var fuel_pressure := 0.0
var peak_pressure := 0.0
var t_ind := 0.0
var t_fric := 0.0
var t_out := 0.0
var oil_pressure := 0.0
var blowoff := 0.0
var fan := false
var fuel_used_g := 0.0
var misfire := 0.0            ## fração de combustões perdidas (vem do Projetinho Damage)
var crank_phase := 0.0
var _iat_adv := 0.0
var _prev_throttle := 0.0
var _wg_i := 0.4
var _dp := 0.0
var _head := 0.0
var _eta := 0.7
var _p_prev := P_ATM

# --- diesel ---
const AFR_DIESEL := 14.5
const LHV_DIESEL := 42.8e6
var diesel := false
var torque_x: PackedFloat64Array
var torque_y: PackedFloat64Array
var sobre := 0.0              ## força extra por tempo limitado em uso agora, 0..1
var sobre_ok := false         ## o veículo diz se a marcha e a velocidade permitem a força extra
var _folego := 1.0            ## quanto resta do tempo da força extra

# --- degradação, preenchida pelo Projetinho Damage ---
var hp := {
	"turbo_eff": 1.0, "boost_leak": 0.0, "compression": 1.0, "friction": 1.0, "cooling": 1.0,
	"oil": 1.0, "fuel": 1.0, "ignition": 1.0, "coolant_level": 1.0, "wastegate": 1.0, "filter": 1.0,
}


func configure(c: Dictionary) -> void:
	cfg = c
	disp = c.displacement_cc * 1e-6
	cr = c.compression_ratio
	inertia = c.inertia
	idle_rpm = c.idle_rpm
	cut_rpm = c.cut_rpm
	ve_x = _col(c.ve_curve, 0)
	ve_y = _col(c.ve_curve, 1)
	boost_x = _col(c.boost_map, 0)
	boost_gas = _col(c.boost_map, 1)
	boost_eth = _col(c.boost_map, 2)
	diesel = c.get("diesel", false)
	if diesel:
		torque_x = _col(c.torque_map, 0); torque_y = _col(c.torque_map, 1)


func reset_temperatures(warm: bool) -> void:
	coolant = 363.0 if warm else t_amb
	oil = 366.0 if warm else t_amb
	housing = 520.0 if warm else t_amb
	iat = t_amb + (8.0 if warm else 0.0)
	ic_temp = iat
	egt = t_amb


func rpm() -> float:
	return omega * RPM


func boost_bar() -> float:
	return (map - p_amb) * 1e-5


func turbo_pressure_bar() -> float:
	return (p_boost - p_amb) * 1e-5


func power_kw() -> float:
	return t_out * omega * 1e-3


static func lookup(xs: PackedFloat64Array, ys: PackedFloat64Array, x: float) -> float:
	var n := xs.size()
	if x <= xs[0]:
		return ys[0]
	for i in range(1, n):
		if x <= xs[i]:
			return lerpf(ys[i - 1], ys[i], (x - xs[i - 1]) / (xs[i] - xs[i - 1]))
	return ys[n - 1]


## Quilos por litro do combustível do tanque.
func densidade() -> float:
	return 0.838 if diesel else lerpf(0.745, 0.809, ethanol)


## Diesel: combustível em kg/s. O pedal pede torque; a central limita pelo mapa, pela fumaça e pelo que bomba e bicos entregam.
func _injeta(dt: float, r: float, n: float, req: float, idle_goal: float, eta: float) -> float:
	var c := cfg
	var o: Dictionary = c.get("overboost", {})
	var quer := not o.is_empty() and sobre_ok and req > 0.95 and _folego > 0.0
	if not o.is_empty():
		_folego = clampf(_folego + (-dt / float(o.tempo_s) if sobre > 0.05 else dt / float(o.descanso_s)), 0.0, 1.0)
		if _folego < 0.02: quer = false
	sobre = move_toward(sobre, 1.0 if quer else 0.0, dt * 1.5)
	var pede := lookup(torque_x, torque_y, r) * float(c.torque_gain) * sqrt(throttle) * (1.0 + (float(o.get("ganho", 1.0)) - 1.0) * sobre)
	pede *= 1.0 - torque_cut
	pede *= clampf((cut_rpm + 60.0 - r) / 260.0, 0.0, 1.0)          # regulador: tira combustível aos poucos no fim do giro
	# marcha lenta: a central injeta o bastante para vencer o atrito e segurar o giro
	if throttle < 0.02 and r < idle_goal + 400.0:
		idle_air = clampf(idle_air + (idle_goal - r) * dt * 1.2e-3, 0.0, 0.6)
	var lenta := maxf(idle_air + clampf((idle_goal - r) * 3.0e-3, -0.4, 0.8), 0.0) * 160.0 * (1.0 - clampf(throttle * 8.0, 0.0, 1.0))
	var t_ind_pede := lenta + (pede + t_fric * clampf(throttle * 8.0, 0.0, 1.0) if throttle > 0.002 else 0.0)
	var want := t_ind_pede * maxf(n, 20.0) / (LHV_DIESEL * eta)
	return minf(want, mdot_air / (float(c.lambda_smoke) * AFR_DIESEL))


## Pressão pedida pela ECU em plena carga, em bar relativos.
func boost_target(r: float) -> float:
	var b := lerpf(lookup(boost_x, boost_gas, r), lookup(boost_x, boost_eth, r), ethanol)
	return b * cfg.boost_gain + cfg.boost_add


## Avança o motor. `t_load` é o torque que a transmissão tira do virabrequim.
func step(dt: float, t_load: float) -> void:
	var n := maxf(omega, 0.0)
	var r := n * RPM
	var c := cfg

	# ---------- ECU: borboleta, marcha lenta e corte ----------
	var was_running := running
	running = ignition and fuel_available and r > 320.0
	if r > cut_rpm:
		limiter = true
	elif r < cut_rpm - 140.0:
		limiter = false
	var req := pow(clampf(pedal, 0.0, 1.0), pedal_gamma)
	var rate: float = c.throttle_response * torque_rate * 14.0
	throttle += clampf(req - throttle, -18.0 * dt, rate * dt)
	if running and not was_running:
		idle_air = 0.14
	var idle_goal := idle_rpm + clampf((333.0 - coolant) * 7.0, 0.0, 420.0)
	if running and throttle < 0.02 and r < idle_goal + 400.0:      # só aprende perto da marcha lenta; desacelerando em alta fecharia o ar e o motor morreria ao entrar em neutro
		idle_air = clampf(idle_air + (idle_goal - r) * dt * 5.0e-4, 0.01, 0.40)
	var idle_open := idle_air + clampf((idle_goal - r) * 1.1e-4, -0.05, 0.10) if running else 0.14
	if diesel: idle_open = 0.0
	var opening := clampf(maxf(throttle, 0.0) + maxf(idle_open, 0.004) * 0.16, 0.0, 1.0)
	opening *= 1.0 - 0.75 * torque_cut
	if diesel: opening = 1.0          # o ar entra sempre livre

	# ---------- lado frio: filtro, compressor, intercooler ----------
	var p1: float = p_amb - c.intake_restriction * hp.filter * mdot_air * mdot_air
	var head := 0.0
	var eta_c := 1.0
	var t3 := t_amb
	var na: bool = c.aspirated
	if na:
		p_boost += (p1 - p_boost) * minf(dt / 0.02, 1.0)       # só o filtro e os dutos antes da borboleta
		ic_temp = t_amb
		_prev_throttle = throttle
	else:
		t3 = _charge(dt, p1)
		head = _head
		eta_c = _eta

	# ---------- coletor: borboleta em série com o motor ----------
	iat += (t3 + 6.0 - iat) * minf(dt * 3.0, 1.0)
	var ve: float = lookup(ve_x, ve_y, r) * c.ve_gain * (0.35 + 0.65 * hp.compression) * lerpf(1.0, c.ethanol_ve, ethanol)
	var k: float = ve * disp * n / (FOUR_PI * R_AIR * iat)          # vazão por pascal no coletor
	var ca: float = c.throttle_area * pow(opening, 1.7) * 0.86
	var a2 := 2.0 * p_boost / (R_AIR * iat) * ca * ca
	var map_goal := p_boost
	if k > 1e-12:
		var kk := k * k
		map_goal = (-a2 + sqrt(a2 * a2 + 4.0 * kk * a2 * p_boost)) / (2.0 * kk)
		map_goal = minf(map_goal, 0.0404 * ca * p_boost / sqrt(iat) / k)
	var tau: float = clampf(c.manifold_volume / maxf(ve * disp * n / FOUR_PI, 1e-4), 0.008, 0.12)
	map += (clampf(map_goal, 9000.0, p_boost) - map) * minf(dt / tau, 1.0)
	mdot_air = k * map

	# ---------- combustível ----------
	var afr := lerpf(13.2, 8.4, ethanol)
	var lhv := lerpf(39.3e6, 24.8e6, ethanol)
	if diesel:
		afr = AFR_DIESEL; lhv = LHV_DIESEL
	var firing := running and (diesel or not limiter)
	var overrun := throttle < 0.01 and r > idle_goal + (250.0 if diesel else 550.0)
	if overrun:
		firing = false
	var protect := clampf((egt - c.egt_protect) / 160.0, 0.0, 1.0)
	var lam_goal: float = lerpf(c.lambda_wot if map > p_amb * (0.90 if na else 1.15) else 1.0, 0.80, protect)
	var want := mdot_air / (lam_goal * afr)
	var cap: float = minf(c.injector_g_s, c.pump_g_s * hp.fuel) * 1e-3 * lerpf(0.74, 1.0, ethanol)
	if diesel:
		cap = minf(c.injector_g_s, c.pump_g_s * hp.fuel) * 1e-3
		want = _injeta(dt, r, n, req, idle_goal, (1.0 - pow(cr, -0.30)) * c.comb_eff)
	mdot_fuel = minf(want, cap) if firing else 0.0
	lambda = mdot_air / maxf(mdot_fuel * afr, 1e-9) if firing else 9.9
	fuel_pressure = c.rail_bar * hp.fuel * clampf(1.15 - 0.45 * pow(want / maxf(cap, 1e-9), 3.0), 0.12, 1.0)
	if not ignition:
		fuel_pressure = 0.0
	fuel_used_g += mdot_fuel * 1000.0 * dt

	# ---------- detonação (integral de Douaud-Eyzat no gás final) ----------
	var t_charge := iat - lerpf(12.0, 34.0, ethanol) * clampf(map / 2.0e5, 0.2, 1.0) + (coolant - 363.0) * 0.35
	var press_gain := maxf(1.86 - 0.034 * retard, 1.15)
	var p_comp := map * pow(cr, 1.32)
	peak_pressure = p_comp * press_gain * 1.12 * 1e-5 if firing else p_comp * 1e-5
	knock_index = 0.0
	if diesel:          # a queima começa sozinha pela compressão: não há detonação a controlar
		press_gain = 1.05 + 0.42 * clampf(1.6 / maxf(lambda, 1.0), 0.0, 1.0)
		peak_pressure = p_comp * press_gain * 1e-5 if firing else p_comp * 1e-5
	elif firing and r > 500.0:
		var t_end := t_charge * pow(cr, 0.31) * pow(press_gain, 0.235)
		var on := lerpf(108.5, 116.0, ethanol)
		var tau_k := 0.01768 * pow(on * 0.01, 3.402) * pow(p_comp * press_gain / P_ATM, -1.7) * exp(3800.0 / t_end)
		knock_index = (30.0 / (6.0 * r)) / tau_k * (1.0 + 0.6 * clampf(lambda - 1.0, 0.0, 0.4) * 4.0)
	var margin: float = c.knock_margin
	var goal := retard + (knock_index - margin) * 14.0
	retard = clampf(lerpf(retard, goal, minf(dt * 9.0, 1.0)), 0.0, c.max_retard)
	knock = maxf(knock_index - margin - 0.12, 0.0) if retard > c.max_retard - 0.3 else 0.0

	# ---------- torque ----------
	var eta: float = (1.0 - pow(cr, -0.30)) * c.comb_eff * (1.0 - 0.00085 * retard * retard)
	if lambda < 1.0:
		eta *= 1.0 - 0.55 * (1.0 - lambda)
	elif lambda > 1.12 and not diesel:
		eta *= clampf(1.0 - 1.4 * (lambda - 1.12), 0.0, 1.0)
	var burn: float = hp.ignition * (1.0 - misfire) * (1.0 - 0.5 * minf(knock, 1.0) * 0.3)
	t_ind = mdot_fuel * lhv * eta * burn / maxf(n, 20.0)

	var hot_flow := mdot_air + mdot_fuel
	var wg_open: float = wastegate * c.wastegate_flow * hp.wastegate
	var abre_vnt := 1.0
	if diesel:          # turbina de geometria variável: em vez de desviar gás, as palhetas abrem
		abre_vnt = 1.0 + (float(c.vnt) - 1.0) * wastegate
		wg_open = 0.0
	var m_t := hot_flow * (1.0 - wg_open)
	var p4: float = p_amb + c.exhaust_restriction * hot_flow * hot_flow
	var prt := 1.0 if na else 1.0 + pow(m_t * sqrt(maxf(egt, 300.0)) / (c.turbine_k * abre_vnt * p4), 2.0)
	prt = minf(prt, 4.5)
	var p3 := p4 * prt
	var pmep := maxf(p3 - map, -60000.0) + 6000.0
	var visc := 1.0 + 1.35 * exp(-(oil - 268.0) / 32.0)
	var kr := r * 0.001
	var fm: Array = c.fmep
	var fmep: float = (fm[0] + fm[1] * kr + fm[2] * kr * kr) * 1e5 * visc * hp.friction * c.friction_gain
	t_fric = (fmep + maxf(pmep, 0.0)) * disp / FOUR_PI
	if n < 1.0:
		t_fric = 0.0
	t_out = t_ind - t_fric
	var t_start: float = 0.0
	if starter and r < 380.0:
		t_start = c.starter_nm * (1.0 - r / 420.0) * c.starter_power
	omega = maxf(omega + dt * (t_out + t_start - t_load) / inertia, 0.0)
	if not running and omega < 6.0 and not starter:
		omega = maxf(omega - 40.0 * dt, 0.0)
	crank_phase = fposmod(crank_phase + omega * dt, FOUR_PI)

	# ---------- turbina ----------
	var egt_goal: float = t_amb + 90.0 if omega > 5.0 else housing      # parado, o sensor só acompanha a carcaça esfriando
	if firing:
		var load := clampf(map / (1.35e5 if na else 2.3e5), 0.1, 1.3)
		egt_goal = 640.0 + 330.0 * load + 27.0 * kr + 7.5 * retard - 480.0 * maxf(1.0 - lambda, 0.0) - 55.0 * ethanol
		egt_goal += 260.0 * clampf(lambda - 1.0, 0.0, 0.25) + 200.0 * misfire
		if diesel: egt_goal = iat + 70.0 + 790.0 / clampf(lambda, 1.0, 9.0)          # quanto mais ar sobra, mais frio sai
	egt += (egt_goal - egt) * minf(dt * (0.6 + 40.0 * hot_flow), 1.0)
	if na:
		turbo_w = 0.0
		wastegate = 0.0
	else:
		var p_turb: float = m_t * CP_EXH * egt * c.eta_t * hp.turbo_eff * (1.0 - pow(prt, -0.248))
		var p_compw := mdot_air * head / eta_c
		var w := maxf(turbo_w, 150.0)
		var drag: float = c.bearing_loss * w * w * (1.0 + 2.0 * (1.0 - hp.turbo_eff))
		turbo_w = clampf(turbo_w + dt * (p_turb - p_compw - drag) / (c.turbo_inertia * w), 0.0, 30000.0)
		var demand := clampf((req - 0.22) / 0.60, 0.0, 1.0)
		var target := p_amb + 1e5 * boost_target(r) * demand * boost_scale
		if torque_cut > 0.3:
			target = p_amb + (target - p_amb) * 0.75
		var err := (p_boost - target) * 1e-5
		# PID: o integral só trabalha perto da meta, para a turbina encher com a válvula fechada
		if absf(err) < 0.22:
			_wg_i = clampf(_wg_i + err * 12.0 * dt, 0.0, 1.0)
		elif err < 0.0:
			_wg_i = maxf(_wg_i - 6.0 * dt, 0.0)
		_dp += ((p_boost - _p_prev) * 1e-5 / dt - _dp) * minf(dt / 0.015, 1.0)
		_p_prev = p_boost
		var wg_cmd := clampf(_wg_i + err * 2.2 + _dp * 0.10, 0.0, 1.0)
		wastegate += (wg_cmd - wastegate) * minf(dt / 0.03, 1.0)

	# ---------- temperaturas ----------
	var q_fuel := mdot_fuel * lhv
	var cold := clampf((coolant - (c.thermostat_lo + 273.15)) / (c.thermostat_hi - c.thermostat_lo), 0.03, 1.0)
	if coolant > c.fan_on_c + 273.15:
		fan = true
	elif coolant < c.fan_on_c + 268.0:
		fan = false
	var ua: float = (c.ua_static * (2.6 if fan and ignition else 0.35) + c.ua_speed * pow(airflow_ms, 0.8)) * c.cooling_gain
	ua *= hp.cooling * hp.coolant_level * cold
	var q_oil: float = 0.035 * q_fuel + t_fric * n * 0.45
	var q_xo: float = c.oil_ua * (oil - coolant)
	var q_cool := 0.215 * q_fuel + t_fric * n * 0.30
	coolant += dt * (q_cool + q_xo - ua * (coolant - t_amb)) / (c.block_heat * 1000.0)
	oil += dt * (q_oil - q_xo - 9.0 * (oil - t_amb)) / (c.oil_heat * 1000.0)
	housing += dt * (0.9 * (hot_flow * 260.0) * (egt - housing) - 1.6 * (housing - t_amb)) / (c.housing_heat * 1000.0)
	var op := clampf(r / 2400.0, 0.0, 1.35) * 3.4 * clampf(visc * 0.92, 0.6, 1.6)
	oil_pressure = op * hp.oil


## Lado frio do turbo: compressor, intercooler e válvula de alívio. Devolve a temperatura do ar na borboleta.
func _charge(dt: float, p1: float) -> float:
	var c := cfg
	var u: float = turbo_w * c.compressor_radius
	var flow_ratio: float = mdot_air / c.choke_flow
	var psi: float = c.psi * maxf(1.0 - pow(flow_ratio, 5.0), 0.05)
	_head = psi * u * u
	var pr := pow(1.0 + _head / (CP_AIR * t_amb), 3.5)
	var off: float = (mdot_air - c.opt_flow) / c.opt_flow
	_eta = clampf(c.eta_c * (1.0 - 0.16 * off * off), 0.42, 0.85) * hp.turbo_eff
	var t2 := t_amb * (1.0 + (pow(pr, 0.2857) - 1.0) / _eta)
	var t3: float = t2 - c.ic_eff * (t2 - ic_temp)
	var q_ic: float = mdot_air * CP_AIR * (t2 - t3)
	var ic_ua := 14.0 + 11.0 * airflow_ms
	ic_temp += dt * (q_ic - ic_ua * (ic_temp - t_amb) * 10.0) / (c.ic_heat * 1000.0)
	var p_t: float = p1 * pr - c.ic_restriction * mdot_air * mdot_air
	p_t = p_amb + (p_t - p_amb) * (1.0 - hp.boost_leak)
	# válvula de alívio quando a borboleta fecha com pressão
	if not diesel and throttle < _prev_throttle - 0.0005 and throttle < 0.35 and p_boost > p_amb + 12000.0:
		blowoff = 1.0
	_prev_throttle = throttle
	blowoff = maxf(blowoff - dt * 3.2, 0.0)
	p_boost += (p_t - blowoff * 0.6 * maxf(p_t - p_amb, 0.0) - p_boost) * minf(dt / 0.02, 1.0)
	return t3


static func _col(rows: Array, i: int) -> PackedFloat64Array:
	var out: PackedFloat64Array = []
	for row in rows:
		out.append(float(row[i]))
	return out
