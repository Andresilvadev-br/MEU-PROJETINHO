class_name VehicleSim
extends RefCounted
## Projetinho Physics — veículo completo: motor, transmissão, quatro rodas e chassi de 6 GDL.
## Não depende de nós nem do motor de física da Godot, então roda em tela, em thread ou em teste.
## Convenções: x à frente, y à esquerda, z para cima. Rodas: 0 DE, 1 DD, 2 TE, 3 TD.

const G := 9.81
const RHO := 1.184
const DT := 0.002

var engine := EngineModel.new()
var gearbox := Gearbox.new()
var coupling: Coupling
var tires: Array[TireModel] = []
var damage: DamageModel
var cfg := {}

# comandos
var pedal := 0.0
var brake := 0.0
var clutch_pedal := 0.0
var handbrake := false
var steer := 0.0              ## -1..1, positivo para a esquerda
var mode := "normal"
var abs_on := true
var tcs_on := true
var esc_on := true

# dinamômetro
var on_dyno := false
var roller_v := 0.0           ## m/s na superfície do rolo
var roller_mass := 1150.0     ## massa equivalente
var roller_load := 0.0        ## N de freio pedidos ao rolo
var dyno_fan := 18.0          ## m/s de ar soprado no radiador
var roller_force := 0.0

# chassi
var pos := Vector3.ZERO
var yaw := 0.0
var vx := 0.0
var vy := 0.0
var yaw_rate := 0.0
var heave := 0.0
var heave_v := 0.0
var pitch := 0.0
var pitch_v := 0.0
var roll := 0.0
var roll_v := 0.0
var ax := 0.0
var ay := 0.0

# rodas
var w: PackedFloat64Array = [0, 0, 0, 0]
var ang: PackedFloat64Array = [0, 0, 0, 0]
var kappa: PackedFloat64Array = [0, 0, 0, 0]
var alpha: PackedFloat64Array = [0, 0, 0, 0]
var fz: PackedFloat64Array = [0, 0, 0, 0]
var fx: PackedFloat64Array = [0, 0, 0, 0]
var fy: PackedFloat64Array = [0, 0, 0, 0]
var comp: PackedFloat64Array = [0, 0, 0, 0]
var abs_f: PackedFloat64Array = [1, 1, 1, 1]
var brake_c: PackedFloat64Array = [298, 298, 298, 298]
var px: PackedFloat64Array = [0, 0, 0, 0]
var py: PackedFloat64Array = [0, 0, 0, 0]

# saídas
var time := 0.0
var t_axle := 0.0
var t_couple := 0.0
var p_wheels := 0.0
var turbine_rpm := 0.0
var fuel_l := 30.0
var pads := 1.0               ## 1 = pastilhas novas
var distance := 0.0
var abs_active := false
var tcs_active := false
var esc_active := false
var _tcs_cut := 0.0
var _acc := 0.0
var _front_share := 1.0


func configure(resolved: Dictionary) -> void:
	cfg = resolved
	engine.configure(resolved.engine)
	var g: Dictionary = resolved.gearbox
	gearbox.kind = g.type
	gearbox.ratios = g.ratios
	gearbox.reverse_ratio = g.reverse_ratio
	gearbox.final_drive = g.final_drive
	gearbox.shift_time = g.shift_time_s
	gearbox.efficiency = g.efficiency
	gearbox.drag_nm = g.drag_nm
	gearbox.rpm_cut = resolved.engine.cut_rpm
	gearbox.rpm_red = resolved.engine.redline_rpm
	gearbox.idle = resolved.engine.idle_rpm
	if g.type == "cvt":
		gearbox.cvt = g.cvt
		gearbox.cvt_r = g.cvt.low
	if g.type in ["automatic", "cvt"]:
		var tc := Coupling.TorqueConverter.new()
		tc.k = resolved.converter.stall_k
		tc.ratio = resolved.converter.torque_ratio
		tc.coupling_sr = resolved.converter.coupling_sr
		tc.capacity = resolved.converter.lockup_capacity_nm
		coupling = tc
	else:
		var fc := Coupling.FrictionClutch.new()
		fc.capacity = resolved.converter.lockup_capacity_nm
		coupling = fc
	_front_share = {"fwd": 1.0, "rwd": 0.0, "awd": 0.55}.get(g.drive, 1.0)
	var c: Dictionary = resolved.chassis
	var a: float = c.wheelbase * (1.0 - c.front_fraction)
	var b: float = c.wheelbase * c.front_fraction
	px = [a, a, -b, -b]
	py = [c.track_f * 0.5, -c.track_f * 0.5, c.track_r * 0.5, -c.track_r * 0.5]
	tires.clear()
	for i in 4:
		var t := TireModel.new()
		t.configure(resolved.tire, c.mass * G * (c.front_fraction if i < 2 else 1.0 - c.front_fraction) * 0.5)
		tires.append(t)
		fz[i] = t.fz_ref
	set_mode(mode)


func set_mode(m: String) -> void:
	mode = m
	var d: Dictionary = cfg.drive_modes[m]
	engine.pedal_gamma = d.pedal_gamma
	engine.boost_scale = d.boost_scale
	engine.torque_rate = d.torque_rate
	gearbox.bias = d.shift_bias


func speed_ms() -> float:
	return roller_v if on_dyno else vx


## Consome tempo real em passos fixos. Devolve quantos passos executou.
func advance(delta: float, max_steps := 40) -> int:
	_acc = minf(_acc + delta, DT * max_steps)
	var n := 0
	while _acc >= DT:
		step(DT)
		_acc -= DT
		n += 1
	return n


func step(dt: float) -> void:
	time += dt
	var v := speed_ms()
	var rt := gearbox.ratio()
	var w_f := (w[0] + w[1]) * 0.5
	var w_r := (w[2] + w[3]) * 0.5
	var w_out := w_f * _front_share + w_r * (1.0 - _front_share)

	# ---------- transmissão ----------
	var wt := absf(rt) * w_out * signf(rt) if rt != 0.0 else engine.omega
	wt = maxf(wt, 0.0)
	turbine_rpm = wt * EngineModel.RPM
	var lean := engine.running and pedal > 0.3 and engine.lambda > 1.15 and engine.lambda < 5.0
	gearbox.starved = clampf(gearbox.starved + (dt * 0.8 if lean else -dt * 0.04), 0.0, 1.0)
	gearbox.step(dt, pedal, turbine_rpm)
	if coupling is Coupling.TorqueConverter:
		coupling.want_lock = gearbox.gear >= int(cfg.converter.lockup_min_gear) and turbine_rpm > cfg.converter.lockup_rpm and not gearbox.shifting()
	else:
		coupling.engagement = 1.0 - clutch_pedal
	var tq := Vector2.ZERO
	if rt != 0.0:
		tq = coupling.solve(engine.omega, wt, dt)
	elif coupling is Coupling.TorqueConverter:
		tq = Vector2(engine.omega * 0.03, 0.0)
		coupling.lock = 0.0
	t_couple = tq.x
	var cut := _tcs_cut
	if gearbox.shifting():
		cut = maxf(cut, 0.45 if gearbox.shift_event >= 0 else 0.1)
	var lim: float = cfg.engine.speed_limit
	if lim > 0.0:          # limitador eletrônico de velocidade, para os carros que têm
		cut = maxf(cut, clampf((v - lim) * 0.8 + 0.5, 0.0, 1.0))
	engine.torque_cut = cut
	engine.pedal = pedal
	engine.airflow_ms = maxf(absf(vx), dyno_fan if on_dyno else 0.0)
	engine.fuel_available = fuel_l > 0.01
	var used := engine.fuel_used_g
	engine.step(dt, tq.x)
	fuel_l = maxf(fuel_l - (engine.fuel_used_g - used) * 0.001 / lerpf(0.745, 0.809, engine.ethanol), 0.0)

	var t_shaft := tq.y
	if rt != 0.0:
		t_shaft -= gearbox.drag_nm * clampf(wt * 0.05, 0.0, 1.0) * (1.0 + wt * 0.0012)
	var eff := gearbox.efficiency if t_shaft > 0.0 else 1.0 / gearbox.efficiency
	t_axle = t_shaft * rt * eff
	if rt == 0.0 and absf(w_out) > 0.5:      # em neutro o óleo e as engrenagens de saída ainda arrastam
		var gf := gearbox.final_drive
		t_axle = -signf(w_out) * gearbox.drag_nm * (1.0 + absf(w_out) * gf * 0.0012) * gf

	# ---------- suspensão e transferência de carga ----------
	var c: Dictionary = cfg.chassis
	var sum_z := 0.0
	var m_pitch := 0.0
	var m_roll := 0.0
	for i in 4:
		var ax_s: Dictionary = cfg.susp_front if i < 2 else cfg.susp_rear
		var h := heave + pitch * px[i] + roll * py[i]
		var hv := heave_v + pitch_v * px[i] + roll_v * py[i]
		comp[i] = -h
		var o := i ^ 1
		var other := -(heave + pitch * px[o] + roll * py[o])
		var f: float = ax_s.spring_n_m * comp[i] + ax_s.arb_n_m * (comp[i] - other)
		f -= (ax_s.damper_bump if hv < 0.0 else ax_s.damper_rebound) * hv
		if absf(comp[i]) > ax_s.travel_m * 0.5:
			f += 160000.0 * (comp[i] - signf(comp[i]) * ax_s.travel_m * 0.5)
		fz[i] = maxf(tires[i].fz_ref + f, 0.0)
		var up := fz[i] - tires[i].fz_ref
		sum_z += up
		m_pitch += up * px[i]
		m_roll += up * py[i]

	# ---------- rodas ----------
	var delta: float = steer * deg_to_rad(cfg.steering.max_wheel_deg) if not on_dyno else 0.0
	var tot_x := 0.0
	var tot_y := 0.0
	var m_yaw := 0.0
	var surf := 0.0
	abs_active = false
	tcs_active = false
	esc_active = false
	var esc := _esc(delta)
	var parked := gearbox.selector == Gearbox.Sel.P
	p_wheels = 0.0
	for i in 4:
		var t := tires[i]
		var front := i < 2
		var share := _front_share if front else 1.0 - _front_share
		var drive := t_axle * share * 0.5
		if share > 0.0:
			drive += _diff_lock(i) * share
		var vlx := roller_v
		var vly := 0.0
		var d := delta if front else 0.0
		if not on_dyno:
			var cx := vx - yaw_rate * py[i]
			var cy := vy + yaw_rate * px[i]
			vlx = cx * cos(d) + cy * sin(d)
			vly = -cx * sin(d) + cy * cos(d)
		var den := maxf(absf(vlx), 2.5)
		kappa[i] = (w[i] * t.radius - vlx) / den
		alpha[i] = atan2(vly, den)
		var grip := cfg.tire_grip as float
		var f := t.force(kappa[i], alpha[i], fz[i], grip)
		fx[i] = f.x
		fy[i] = f.y
		# freios
		var bmax: float = cfg.brakes.front_torque_max if front else cfg.brakes.rear_torque_max
		var fade := clampf(1.0 - (brake_c[i] - 273.0 - cfg.brakes.fade_c * lerpf(0.6, 1.0, pads)) / 500.0, 0.35, 1.0) * pads
		var want := brake
		if abs_on and brake > 0.05 and vlx > 2.0:
			if kappa[i] < -0.115:
				abs_f[i] = maxf(abs_f[i] - dt * 14.0, 0.15)
				abs_active = true
			elif kappa[i] > -0.085:
				abs_f[i] = minf(abs_f[i] + dt * 5.0, 1.0)
			want *= abs_f[i]
		else:
			abs_f[i] = 1.0
		var tb := want * bmax * fade + esc[i] * bmax
		if handbrake and not front:
			tb += cfg.brakes.handbrake_torque
		if parked and share > 0.0:
			tb += 3000.0
		if tcs_on and share > 0.0 and pedal > 0.05 and not on_dyno and kappa[i] > 0.13:
			tcs_active = true
			tb += clampf((kappa[i] - 0.13) * 2600.0, 0.0, 500.0)
		var rr := t.rolling * fz[i] * t.radius * (1.0 + pow(vlx / 62.0, 2.0))
		var resist := tb + (rr if absf(w[i]) > 0.05 else 0.0)
		# integração semi-implícita: estável mesmo com o pneu quase colado
		var secant := absf(f.x / kappa[i]) if absf(kappa[i]) > 1e-5 else 0.0
		var j := t.inertia + dt * secant * t.radius * t.radius / den
		var nw := w[i] + dt * (drive - f.x * t.radius) / j
		var dw := dt * resist / j
		w[i] = 0.0 if absf(nw) <= dw else nw - signf(nw) * dw
		ang[i] = fposmod(ang[i] + w[i] * dt, TAU)
		brake_c[i] += dt * (tb * absf(w[i]) - (6.0 + 1.6 * absf(vlx)) * (brake_c[i] - 298.0)) / ((cfg.brakes.heat_kj_k_front if front else cfg.brakes.heat_kj_k_rear) * 1000.0)
		p_wheels += f.x * vlx
		var bx := f.x * cos(d) - f.y * sin(d)
		var by := f.x * sin(d) + f.y * cos(d)
		tot_x += bx
		tot_y += by
		m_yaw += px[i] * by - py[i] * bx
		surf += f.x
	if tcs_on and tcs_active:
		_tcs_cut = minf(_tcs_cut + dt * 6.0, 0.95)
	else:
		_tcs_cut = maxf(_tcs_cut - dt * 3.0, 0.0)

	# ---------- chassi ----------
	var m: float = c.mass
	if on_dyno:
		roller_force = surf
		var brake_n := roller_load + 38.0 * signf(roller_v)
		var nv := roller_v + dt * (surf - brake_n * clampf(absf(roller_v) * 2.0, 0.0, 1.0)) / roller_mass
		roller_v = nv
		vx = 0.0
		ax = 0.0
		ay = 0.0
		tot_y = 0.0
	else:
		var drag: float = 0.5 * RHO * c.cd * c.area * vx * absf(vx)
		ax = (tot_x - drag) / m
		ay = tot_y / m
		vx += dt * (ax + vy * yaw_rate)
		vy += dt * (ay - vx * yaw_rate)
		yaw_rate += dt * m_yaw / c.i_yaw
		if absf(vx) < 0.4 and pedal < 0.02:
			vy *= 0.98
			yaw_rate *= 0.98
		yaw += yaw_rate * dt
		pos += Vector3(vx * cos(yaw) - vy * sin(yaw), vx * sin(yaw) + vy * cos(yaw), 0.0) * dt
		distance += absf(vx) * dt
	var react := -tq.x * 0.10        # reação do conjunto nos coxins, sentida na carroceria
	heave_v += dt * sum_z / m
	pitch_v += dt * (m_pitch + tot_x * c.cg_h) / c.i_pitch
	roll_v += dt * (m_roll + tot_y * c.cg_h + react) / c.i_roll
	heave += heave_v * dt
	pitch += pitch_v * dt
	roll += roll_v * dt
	if damage:
		damage.accumulate(self, dt)


func _diff_lock(i: int) -> float:
	var d: Dictionary = cfg.differential
	if d.type == "open":
		return 0.0
	var o := i ^ 1
	var cap: float = d.preload_nm + d.lock_accel * absf(t_axle) * 0.5
	return clampf((w[o] - w[i]) * 90.0, -cap, cap)


func _esc(delta: float) -> PackedFloat64Array:
	var out: PackedFloat64Array = [0, 0, 0, 0]
	if not esc_on or on_dyno or vx < 6.0:
		return out
	var l: float = cfg.chassis.wheelbase
	var ref := vx * delta / (l + 0.0028 * vx * vx)
	var lim: float = 0.92 * cfg.tire.mu * G / vx
	ref = clampf(ref, -lim, lim)
	var err := yaw_rate - ref
	if absf(err) < 0.09:
		return out
	esc_active = true
	var k := clampf((absf(err) - 0.09) * 2.2, 0.0, 0.7)
	if absf(yaw_rate) > absf(ref):      # sobre-esterço: freia a dianteira externa
		out[1 if err > 0.0 else 0] = k
	else:                               # subesterço: freia a traseira interna
		out[2 if ref > 0.0 else 3] = k
	return out


## Leva o conjunto a uma velocidade já em equilíbrio, para iniciar testes sem transiente.
func set_speed(v: float) -> void:
	if on_dyno:
		roller_v = v
	else:
		vx = v
	for i in 4:
		w[i] = v / tires[i].radius


func consumption_lph() -> float:
	return engine.mdot_fuel * 3600.0 / lerpf(0.745, 0.809, engine.ethanol)


func consumption_kml() -> float:
	var l := consumption_lph()
	return absf(speed_ms()) * 3.6 / l if l > 0.02 else 0.0
