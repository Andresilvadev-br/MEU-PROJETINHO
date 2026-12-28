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
var pe_proprio := false       ## câmbio manual: o jogador pisa na embreagem; sem isso o jogo pisa por ele
var _saindo := true           ## embreagem patinando para arrancar
var handbrake := false
var pega := 1.0               ## estilo de direção: multiplica a aderência de lado na rua. 1 = pneu real; o dinamômetro não usa
var steer := 0.0              ## -1..1, positivo para a esquerda
var mode := "normal"
var abs_on := true
var tcs_on := true
var esc_on := true
var esc_nivel := 2            ## 1 deixa o carro soltar um pouco antes de agir, 2 age cedo

# dinamômetro
var on_dyno := false
var roller_v := 0.0           ## m/s na superfície do rolo
var roller_mass := 1150.0     ## massa equivalente
var roller_load := 0.0        ## N de freio pedidos ao rolo
var dyno_fan := 18.0          ## m/s de ar soprado no radiador
var roller_force := 0.0

# chassi
var pos := Vector3.ZERO
var mx := 0.0                  ## posição no mundo em dupla precisão; pos é a cópia de 32 bits
var my := 0.0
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
var tracao := 0               ## caminhonete 4x4: 0 só atrás, 1 nas quatro com os eixos travados juntos, 2 reduzida
var _permanente := false      ## tração nas quatro o tempo todo, com diferencial central que trava sozinho
var carga_kg := 0.0           ## peso na caçamba, em kg; muda com poe_carga()
var _vazio := {}              ## massa, centro e inércias sem carga
var _peso: PackedFloat64Array = [0, 0, 0, 0]       ## quanto a carga põe em cada roda, N
var _elo := 0.0               ## torque que a caixa de transferência passa de um eixo para o outro

# rua: sem chão definido vale a pista plana de sempre
var chao: Chao
var gz: PackedFloat64Array = [0, 0, 0, 0]          ## altura do chão em cada roda
var piso: PackedInt32Array = [1, 1, 1, 1]
var afunda: PackedFloat64Array = [0, 0, 0, 0]      ## quanto cada roda está dentro do chão mole, m
var pneu_c: PackedFloat64Array = [45, 45, 45, 45]      ## temperatura da banda, graus C
var pneu_gas: PackedFloat64Array = [35, 35, 35, 35]    ## temperatura do ar dentro do pneu
var _pneu_j := 5200.0         ## calor para esquentar a banda 1 grau
var barriga := 0.0            ## 0 livre, 1 assoalho deitado no chão: as rodas perdem o peso e o carro atola
var atolado := false          ## acelera, patina e não sai do lugar
var _preso := 0.0
var _solo := [Vector2.ZERO, Vector2.ZERO, Vector2.ZERO, Vector2.ZERO]
var _lento_solo := 0
var batida := 0.0             ## força da última batida em m/s; quem lê zera
var batida_em := Vector2.ZERO ## onde bateu, no carro: x para a frente, y para a esquerda
var batida_dir := Vector2.ZERO ## para onde a chapa foi empurrada, no carro
var no_ar := 0.0              ## segundos com as quatro rodas no ar
var volta_nm := 0.0           ## força que os pneus fazem no volante, em N·m no eixo de direção; positiva puxa para a esquerda
var esterco: PackedFloat64Array = [0, 0]           ## ângulo de cada roda dianteira, em radianos
var _des: PackedFloat64Array = [0, 0, 0, 0]        ## escorregamento lateral já com o atraso do pneu
var _geo_x := 0.0
var _dir := {}
var _rampa := Vector2.ZERO    ## inclinação do chão para a frente e para a esquerda


var _pneu_agua := 1.0         ## quanto o pneu segura a mais ou a menos no molhado e fora do asfalto, em relação ao de rua
var _pneu_terra := 1.0


func configure(resolved: Dictionary) -> void:
	cfg = resolved
	_pneu_agua = resolved.tire.get("agua", 1.0); _pneu_terra = resolved.tire.get("terra", 1.0)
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
	gearbox.mapa = g.get("mapa", {})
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
	tracao = 0
	_front_share = {"fwd": 1.0, "rwd": 0.0, "awd": 0.55, "4x4": 0.0, "permanente": 0.40}.get(g.drive, 1.0)
	_permanente = g.drive == "permanente"
	var c: Dictionary = resolved.chassis
	var a: float = c.wheelbase * (1.0 - c.front_fraction)
	var b: float = c.wheelbase * c.front_fraction
	px = [a, a, -b, -b]
	py = [c.track_f * 0.5, -c.track_f * 0.5, c.track_r * 0.5, -c.track_r * 0.5]
	_dir = resolved.get("handling", {})
	tires.clear()
	for i in 4:
		var t := TireModel.new()
		t.configure(resolved.tire, c.mass * G * (c.front_fraction if i < 2 else 1.0 - c.front_fraction) * 0.5)
		tires.append(t)
		fz[i] = t.fz_ref
		_pneu_j = 1900.0 * maxf(TireMesh.massas(resolved.tire.width_mm, resolved.tire.aspect, resolved.tire.rim_in)[0], 1.5)
	_vazio = {}; _peso = [0, 0, 0, 0]
	var levava := carga_kg
	carga_kg = 0.0
	if levava > 0.0: poe_carga(levava)
	set_mode(mode)


## Caminhonete: põe ou tira peso da caçamba. Massa, centro de gravidade e inércias mudam, e a mola abaixa o que tiver de abaixar.
## Devolve o peso que ficou.
func poe_carga(kg: float) -> float:
	var c: Dictionary = cfg.chassis
	if not c.has("cacamba"): return 0.0
	if _vazio.is_empty(): _vazio = {"mass": c.mass, "front_fraction": c.front_fraction, "cg_h": c.cg_h, "i_yaw": c.i_yaw, "i_pitch": c.i_pitch, "i_roll": c.i_roll, "a": c.wheelbase * (1.0 - c.front_fraction)}
	var q: Dictionary = c.cacamba; var v := _vazio; var antes: float = px[0]
	carga_kg = clampf(kg, 0.0, float(q.util_kg))
	var m: float = v.mass + carga_kg; var k := carga_kg / m
	var a := lerpf(v.a, float(q.x), k); var h := lerpf(v.cg_h, float(q.z), k)
	var red: float = v.mass * k; var dx: float = float(q.x) - v.a; var dz: float = float(q.z) - v.cg_h          # massa reduzida: teorema dos eixos paralelos
	c.mass = m; c.cg_h = h; c.front_fraction = 1.0 - a / c.wheelbase
	c.i_yaw = v.i_yaw + red * dx * dx + carga_kg * 0.26; c.i_pitch = v.i_pitch + red * (dx * dx + dz * dz) + carga_kg * 0.17; c.i_roll = v.i_roll + red * dz * dz + carga_kg * 0.19
	px = [a, a, a - c.wheelbase, a - c.wheelbase]
	for i in 4: _peso[i] = m * G * (c.front_fraction if i < 2 else 1.0 - c.front_fraction) * 0.5 - tires[i].fz_ref
	if carga_kg <= 0.0: _peso = [0, 0, 0, 0]
	var anda := antes - a          # o ponto que a conta segue é o centro de gravidade: ele muda de lugar, as rodas não
	mx += anda * cos(yaw); my += anda * sin(yaw); heave += pitch * anda
	return carga_kg


func tem_4x4() -> bool:
	return cfg.gearbox.drive == "4x4"


## Troca de tração da caminhonete. 4x4 entra andando; a reduzida, como na real, só quase parado. Devolve false quando não deu.
func poe_tracao(t: int) -> bool:
	if not tem_4x4() or t == tracao: return tem_4x4()
	if (t == 2 or tracao == 2) and speed_ms() > 1.4: return false
	tracao = clampi(t, 0, 2); _front_share = 0.5 if tracao > 0 else 0.0
	gearbox.final_drive = float(cfg.gearbox.final_drive) * (float(cfg.gearbox.get("low_ratio", 2.5)) if tracao == 2 else 1.0)
	return true


func set_mode(m: String) -> void:
	mode = m
	var d: Dictionary = cfg.drive_modes[m]
	engine.pedal_gamma = d.pedal_gamma
	engine.boost_scale = d.boost_scale
	engine.torque_rate = d.torque_rate
	gearbox.bias = d.shift_bias


## Giro das rodas que puxam, em rpm: multiplicado pela relação dá o giro que o motor teria na marcha.
func giro_roda() -> float:
	return maxf(((w[0] + w[1]) * _front_share + (w[2] + w[3]) * (1.0 - _front_share)) * 0.5, 0.0) * EngineModel.RPM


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
	var lean := engine.running and pedal > 0.3 and engine.lambda > 1.15 and engine.lambda < 5.0 and not engine.diesel
	gearbox.starved = clampf(gearbox.starved + (dt * 0.8 if lean else -dt * 0.04), 0.0, 1.0)
	gearbox.motor_rpm = engine.rpm()
	gearbox.step(dt, pedal, turbine_rpm)
	if gearbox.manda and not pe_proprio and gearbox.gear > 1 and gearbox.kind == "manual" and absf(v) < 0.6 and not gearbox.shifting():      # parou em quarta: volta à primeira
		gearbox._go(1, false)
	if coupling is Coupling.TorqueConverter:
		coupling.want_lock = gearbox.gear >= int(cfg.converter.lockup_min_gear) and turbine_rpm > cfg.converter.lockup_rpm and not gearbox.shifting()
	else:
		_embreia(dt)
	var tq := Vector2.ZERO
	if rt != 0.0:
		tq = coupling.solve(engine.omega, wt, dt)
	elif coupling is Coupling.TorqueConverter:
		tq = Vector2(engine.omega * 0.03, 0.0)
		coupling.lock = 0.0
	t_couple = tq.x
	var cut := _tcs_cut
	if gearbox.shifting():
		cut = maxf(cut, (0.45 if gearbox.kind != "manual" or pe_proprio else 0.95) if gearbox.shift_event >= 0 else 0.1)      # no manual alivia o pé enquanto troca
	var lim: float = cfg.engine.speed_limit
	if lim > 0.0:          # limitador eletrônico de velocidade, para os carros que têm
		cut = maxf(cut, clampf((v - lim) * 0.8 + 0.5, 0.0, 1.0))
	engine.torque_cut = cut
	if engine.diesel: engine.sobre_ok = not on_dyno and v > 13.9 and gearbox.gear in cfg.engine.overboost.get("marchas", [])
	engine.pedal = pedal
	engine.airflow_ms = maxf(absf(vx), dyno_fan if on_dyno else 0.0)
	engine.fuel_available = fuel_l > 0.01
	var used := engine.fuel_used_g
	engine.step(dt, tq.x)
	fuel_l = maxf(fuel_l - (engine.fuel_used_g - used) * 0.001 / engine.densidade(), 0.0)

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
	var gv: PackedFloat64Array = [0, 0, 0, 0]
	if chao and not on_dyno:
		_pisa(dt, gv)
	var sum_z := 0.0
	var m_pitch := 0.0
	var m_roll := 0.0
	for i in 4:
		var ax_s: Dictionary = cfg.susp_front if i < 2 else cfg.susp_rear
		var h := heave + pitch * px[i] + roll * py[i] - gz[i]
		var hv := heave_v + pitch_v * px[i] + roll_v * py[i] - gv[i]
		comp[i] = -h
		var o := i ^ 1
		var rig: float = ax_s.get("base_mola", 0.0)          # eixo rígido: distância entre as molas / bitola. As molas ficam mais juntas que as rodas e seguram menos a inclinação
		var other := -(heave + pitch * px[o] + roll * py[o] - gz[o])
		var f: float = ax_s.spring_n_m * comp[i] + ax_s.arb_n_m * (comp[i] - other) * 0.5          # a barra torce metade para cada lado; inteiro, contava duas vezes e o carro quase não inclinava
		if rig > 0.0:
			var meio := (comp[i] + other) * 0.5
			f += ax_s.spring_n_m * (meio - comp[i]) * (1.0 - rig * rig)
			hv = lerpf((heave_v + pitch_v * px[i]) - (gv[i] + gv[o]) * 0.5, hv, rig * rig)
			f += float(ax_s.get("mola2_n_m", 0.0)) * maxf(meio - float(ax_s.get("mola2_m", 0.05)), 0.0)          # lâmina de baixo do feixe: só encosta com peso
		f -= (ax_s.damper_bump if hv < 0.0 else ax_s.damper_rebound) * hv
		var bate: float = comp[i] - ax_s.travel_m * 0.35          # batente de borracha: encosta a 70% do curso e endurece aos poucos
		if bate > 0.0:
			f += 24000.0 * bate + 1.9e6 * bate * bate - 26000.0 * bate * minf(hv, 0.0)
		elif comp[i] < -ax_s.travel_m * 0.5:                      # fim do curso para baixo: o amortecedor segura a roda
			f += 160000.0 * (comp[i] + ax_s.travel_m * 0.5) - 5200.0 * minf(hv, 0.0)
		# parte da transferência de peso passa pelos braços da suspensão, sem comprimir a mola
		if fz[i] > 0.0:
			f += _geo_x * (-1.0 if i < 2 else 1.0)
		fz[i] = maxf(tires[i].fz_ref + f, 0.0)
		var up := fz[i] - tires[i].fz_ref - _peso[i]
		sum_z += up
		m_pitch += up * px[i]
		m_roll += up * py[i]

	if not on_dyno and (vx > 8.0 or vx < -8.0):          # o ar alivia ou carrega cada eixo
		var q: float = 0.5 * RHO * c.area * vx * vx
		var lf: float = q * (_dir.get("cl_f", 0.0) + c.get("cl_f", 0.0))
		var lr: float = q * (_dir.get("cl_r", 0.0) + c.get("cl_r", 0.0))
		sum_z += lf + lr
		m_pitch += lf * px[0] + lr * px[2]

	# ---------- rodas ----------
	var delta: float = steer * deg_to_rad(cfg.steering.max_wheel_deg) if not on_dyno else 0.0
	esterco[0] = delta; esterco[1] = delta
	var toe_t := 0.0
	if not on_dyno:
		if absf(delta) > 0.02:          # geometria de Ackermann: a roda de dentro vira mais
			var tg := tan(delta)
			esterco[0] = atan(c.wheelbase * tg / (c.wheelbase - c.track_f * 0.5 * tg))
			esterco[1] = atan(c.wheelbase * tg / (c.wheelbase + c.track_f * 0.5 * tg))
		# buchas, pneus e coluna cedem com a força lateral: é o que dá peso à direção
		var cede: float = _dir.get("compliance_f", 0.0) * (fy[0] + fy[1])
		toe_t = _dir.get("compliance_r", 0.0) * (fy[2] + fy[3]) + float(_dir.get("eixo_vira", 0.0)) * (roll - (gz[2] - gz[3]) / (py[2] - py[3]))          # eixo rígido: a carroceria inclinada puxa o eixo de lado
		esterco[0] -= cede; esterco[1] -= cede
	var relax: float = _dir.get("relax_m", 0.4)
	volta_nm = 0.0
	_elo = clampf(((w[2] + w[3]) - (w[0] + w[1])) * 60.0, -3000.0, 3000.0) if tracao > 0 else 0.0
	if _permanente:          # diferencial central autoblocante: segura a diferença entre os eixos até o limite dele
		var trava := 90.0 + 0.30 * absf(t_axle)
		_elo = clampf(((w[2] + w[3]) - (w[0] + w[1])) * 60.0, -trava, trava)
	var tot_x := 0.0
	var tot_y := 0.0
	var m_yaw := 0.0
	var surf := 0.0
	var patina := 0.0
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
		drive += _elo * (0.5 if front else -0.5)
		var vlx := roller_v
		var vly := 0.0
		var d: float = esterco[i] if front else toe_t
		if not on_dyno:
			var cx := vx - yaw_rate * py[i]
			var cy := vy + yaw_rate * px[i]
			vlx = cx * cos(d) + cy * sin(d)
			vly = -cx * sin(d) + cy * cos(d)
		var den := maxf(absf(vlx), 2.5)
		kappa[i] = (w[i] * t.radius - vlx) / den
		_des[i] += (atan2(vly, den) - _des[i]) * minf(dt * (absf(vlx) + 3.0) / relax, 1.0)      # a borracha precisa rolar para torcer
		alpha[i] = _des[i]
		var grip := cfg.tire_grip as float
		var arrasto := 1.0
		if chao and not on_dyno:
			grip *= chao.aderencia(piso[i]) * lerpf(1.0, _pneu_agua, chao.agua)
			if piso[i] in [0, 4, 6, 10, 11]: grip *= _pneu_terra
			arrasto = Chao.PISOS[piso[i]][2] if not piso[i] in [6, 10] else 2.0          # nestes, quem segura é o afundamento
			if chao.agua > 0.6 and absf(vx) > 18.0 and piso[i] in [1, 2, 7, 9]:       # lâmina d'água: pneu largo e rápido sobe nela
				var sobe := smoothstep(20.0, 46.0, absf(vx) * sqrt(float(cfg.tire.width_mm) / 205.0)) * smoothstep(0.6, 1.0, chao.agua)
				grip *= 1.0 - clampf(0.42 - (_pneu_agua - 1.0) * 1.1, 0.12, 0.72) * sobe
				arrasto *= 1.0 + 1.2 * sobe
		grip *= quente(pneu_c[i])
		if barriga > 0.0: grip *= 1.0 - .88 * barriga          # assoalho apoiado: sobra pouco peso no pneu
		var f := t.force(kappa[i], alpha[i], fz[i], grip)
		f.y *= pega
		if front:
			volta_nm -= f.y * (0.018 + 0.034 * maxf(1.0 - absf(alpha[i]) * 5.5, 0.0))
		fx[i] = f.x
		fy[i] = f.y
		# pneu que já trabalha de lado tem menos para dar de frente: tração e ABS deixam sobrar borracha para a curva
		var folga_x := 1.0 - 0.45 * minf(absf(alpha[i]) * t.b_lat / 1.15, 1.0)
		# freios
		var bmax: float = cfg.brakes.front_torque_max if front else cfg.brakes.rear_torque_max
		var fade := clampf(1.0 - (brake_c[i] - 273.0 - cfg.brakes.fade_c * lerpf(0.6, 1.0, pads)) / 330.0, 0.35, 1.0) * pads
		var want := brake
		if abs_on and brake > 0.05 and vlx > 2.0:
			if kappa[i] < -0.115 * folga_x:
				abs_f[i] = maxf(abs_f[i] - dt * 14.0, 0.15)
				abs_active = true
			elif kappa[i] > -0.085 * folga_x:
				abs_f[i] = minf(abs_f[i] + dt * 5.0, 1.0)
			want *= abs_f[i]
		else:
			abs_f[i] = 1.0
		var tb := want * bmax * fade + esc[i] * bmax
		if handbrake and not front:
			tb += cfg.brakes.handbrake_torque
		if parked and share > 0.0:
			tb += 3000.0
		if tcs_on and share > 0.0 and pedal > 0.05 and not on_dyno and kappa[i] > 0.115 * folga_x:
			tcs_active = true
			patina = maxf(patina, kappa[i] + 0.115 * (1.0 - folga_x))
			tb += clampf((kappa[i] - 0.12 * folga_x) * 2600.0, 0.0, 500.0)
		var rr := t.rolling * arrasto * fz[i] * t.radius * (1.0 + pow(vlx / 62.0, 2.0))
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
		if not on_dyno:
			# a borracha que escorrega vira calor: metade fica no pneu, metade no chão; a que só rola esquenta por dentro; o vento e o piso esfriam
			var desliza := absf(f.x * (w[i] * t.radius - vlx)) + absf(f.y * vly)
			pneu_c[i] += dt * (0.5 * desliza + 0.7 * rr * absf(w[i]) - (6.0 + 2.6 * absf(vlx)) * (pneu_c[i] - engine.t_amb + 273.15) * (1.0 + (2.0 * chao.agua if chao else 0.0))) / _pneu_j
			pneu_gas[i] += dt * (pneu_c[i] - pneu_gas[i]) / 140.0
		var bx := f.x * cos(d) - f.y * sin(d)
		var by := f.x * sin(d) + f.y * cos(d)
		tot_x += bx
		tot_y += by
		m_yaw += px[i] * by - py[i] * bx
		surf += f.x
	if tcs_on and tcs_active:
		_tcs_cut = move_toward(_tcs_cut, clampf((patina - 0.105) * 5.0, 0.0, 0.92), dt * 9.0)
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
		var segura := 0.0
		for i in 4: segura += _solo[i].y          # a roda empurra o monte de terra que se forma na frente dela
		if barriga > 0.0: segura += m * G * .45 * barriga
		if segura > 0.0:
			drag += segura * clampf(vx * 25.0, -1.0, 1.0); tot_y -= segura * .8 * clampf(vy * 25.0, -1.0, 1.0)
		ax = (tot_x - drag) / m
		ay = tot_y / m - 0.9 * RHO * c.area * vy * absf(vy) / m
		if chao:                    # o peso puxa ladeira abaixo; no ar não há apoio que o desvie
			var apoio := clampf(sum_z / (m * G) + 1.0, 0.0, 1.0)
			ax -= G * _rampa.x * apoio
			ay -= G * _rampa.y * apoio
		vx += dt * (ax + vy * yaw_rate)
		vy += dt * (ay - vx * yaw_rate)
		yaw_rate += dt * m_yaw / c.i_yaw
		if absf(vx) < 0.4 and pedal < 0.02:
			vy *= 0.98
			yaw_rate *= 0.98
			if chao and absf(vx) < 0.12 and (brake > 0.3 or handbrake or parked):      # parado na ladeira: atrito estático
				vx *= 0.9
		yaw += yaw_rate * dt
		mx += (vx * cos(yaw) - vy * sin(yaw)) * dt
		my += (vx * sin(yaw) + vy * cos(yaw)) * dt
		pos = Vector3(mx, my, heave)
		distance += absf(vx) * dt
	_geo_x = tot_x * c.cg_h / c.wheelbase * 0.5 * (float(_dir.get("anti_dive", 0.0)) if tot_x < 0.0 else float(_dir.get("anti_squat", 0.0)))
	var react := -tq.x * 0.10        # reação do conjunto nos coxins, sentida na carroceria
	heave_v += dt * sum_z / m
	pitch_v += dt * (m_pitch + tot_x * c.cg_h) / c.i_pitch
	roll_v += dt * (m_roll + tot_y * c.cg_h + react) / c.i_roll
	heave += heave_v * dt
	pitch += pitch_v * dt
	roll += roll_v * dt
	if damage:
		damage.accumulate(self, dt)


## Aderência pela temperatura: borracha de rua trabalha bem de 40 a 105 graus; fria endurece um pouco, quente demais amolece e escorrega.
static func quente(c: float) -> float:
	return 1.0 - 0.0022 * maxf(40.0 - c, 0.0) - minf(0.0030 * maxf(c - 105.0, 0.0), 0.25)


## Pressão do pneu agora, em kPa: 230 a 25 graus, e sobe com o ar quente (gás em volume fixo).
func pressao(i: int) -> float:
	return (230.0 + 101.3) * (pneu_gas[i] + 273.15) / 298.15 - 101.3


## Embreagem de disco, no manual e nos câmbios de dupla embreagem. Arranca patinando pelo giro do motor, abre antes de o motor morrer
## e, no manual, abre durante a troca. Com pe_proprio só o pedal manda, e soltar de uma vez faz o motor morrer.
func _embreia(dt: float) -> void:
	var c: Coupling.FrictionClutch = coupling
	if pe_proprio and gearbox.kind == "manual":
		c.engagement = 1.0 - clutch_pedal
		return
	var r := engine.rpm()
	var lento := gearbox.idle * 1.04
	if turbine_rpm < lento:
		_saindo = true
	elif turbine_rpm > r - 90.0:
		_saindo = false
	var alvo := 1.0
	if gearbox.shifting() and gearbox.kind != "dct":
		alvo = 0.0
	elif _saindo:
		var sai := lerpf(lento + 350.0, minf(2500.0, gearbox.rpm_red * 0.42) if gearbox.kind != "manual" else gearbox.rpm_red * 0.68, pedal)          # no manual, pé no fundo é saída com o giro alto e a embreagem patinando
		alvo = pow(clampf((r - lento) / (sai - lento), 0.0, 1.0), 0.625)
		if gearbox.kind != "manual" and brake < 0.05 and not handbrake:      # o automatizado anda devagar sozinho, como um automático
			alvo = maxf(alvo, 0.15 * clampf((r - lento * 0.80) / 120.0, 0.0, 1.0))
	c.engagement = move_toward(c.engagement, alvo, dt * (6.0 if alvo > c.engagement else 30.0))


## Lê o chão nas quatro rodas. gv recebe a velocidade vertical do chão sob cada roda.
func _pisa(dt: float, gv: PackedFloat64Array) -> void:
	var cy := cos(yaw)
	var sy := sin(yaw)
	var ar := true
	var andou := (absf(vx) + absf(vy)) * dt
	var v := absf(vx) + absf(vy)
	for i in 4:
		var x := mx + px[i] * cy - py[i] * sy
		var y := my + px[i] * sy + py[i] * cy
		var a := chao.amostra(x, y, heave)
		piso[i] = int(a.y)
		var p: Array = Chao.PISOS[piso[i]]
		# o pneu engole a textura fina: quanto mais depressa as ondas passam, menos chega à suspensão. Sem isto o carro pula como papelão
		var bate := v / (float(p[4]) * 6.0)
		var z := a.x + float(p[3]) * Chao.ruido(x, y, p[4]) / sqrt(1.0 + bate * bate)
		# o pneu é redondo: sobe degrau como rampa, não como parede
		var passo := andou * 0.9 + 0.0004
		z -= _cava(i, x, y, dt)
		var nz := clampf(z, gz[i] - 0.05 - passo * 3.0, gz[i] + passo) if absf(z - gz[i]) < 0.6 else z
		gv[i] = clampf((nz - gz[i]) / dt, -12.0, 12.0)
		gz[i] = nz
		if fz[i] > 1.0:
			ar = false
	no_ar = no_ar + dt if ar else 0.0
	var l: float = px[0] - px[2]
	_rampa = Vector2((gz[0] + gz[1] - gz[2] - gz[3]) * 0.5 / l, ((gz[0] - gz[1]) / (py[0] - py[1]) + (gz[2] - gz[3]) / (py[2] - py[3])) * 0.5)


## Afundamento da roda. Andando, ela procura a fundura que aquele chão aguenta; patinando, joga terra para trás e cava; o assoalho é o fim da linha.
func _cava(i: int, x: float, y: float, dt: float) -> float:
	if not Solo.TIPO.has(piso[i]):
		if afunda[i] > 0.0: afunda[i] = maxf(afunda[i] - (absf(vx) * .25 + .02) * dt, 0.0)
		_solo[i] = Vector2.ZERO
	else:
		var larg: float = cfg.tire.width_mm * .001; var raio: float = tires[i].radius
		if (_lento_solo + i * 5) % 20 == 0:
			var t: Array = Solo.TIPO[piso[i]]; var r := Solo.roda(piso[i], chao.agua, fz[i], larg, raio * 2.0, Solo.mancha(x, y, float(t[6]) * (chao.agua if piso[i] in [0, 4] else 1.0)))
			# a roda de trás passa no trilho já apertado; enterrada além do ponto, cada centímetro custa mais
			var trilho := .55 if (i >= 2) == (vx > 0.0) and absf(steer) < .5 else 1.0
			var fundo := maxf(afunda[i] / maxf(r.x, .004), .3)
			_solo[i] = Vector2(r.x * lerpf(1.0, .75, 1.0 - trilho), minf(r.y * trilho * pow(fundo, 1.5), fz[i] * .75))
		var alvo: float = _solo[i].x; var v := absf(vx) + absf(vy); var gira := absf(w[i]) * raio - v
		afunda[i] += (alvo - afunda[i]) * (1.0 - exp(-v * dt / .45))
		if v < .3: afunda[i] = maxf(afunda[i], minf(alvo, afunda[i] + .03 * dt))          # parado também assenta, devagar
		if gira > .6 and alvo > .012: afunda[i] += minf(gira, 14.0) * minf(alvo, .12) * .045 * dt
		afunda[i] = minf(afunda[i], raio * 1.05)
	if i == 3:
		_lento_solo += 1; var vao: float = float(cfg.chassis.get("vao", .15)) - float(cfg.chassis.get("ride_drop", 0.0)); var meio := maxf(afunda[0] + afunda[1], afunda[2] + afunda[3]) * .5 - .02
		barriga = smoothstep(vao - .02, vao + .05, meio)
		var fundo_ := maxf(maxf(afunda[0], afunda[1]), maxf(afunda[2], afunda[3])); var lento := absf(vx) + absf(vy)
		if fundo_ < .04 or lento > 1.4: _preso = 0.0; atolado = false
		elif pedal > .2 and lento < .35 and gearbox.gear != 0: _preso += dt; atolado = atolado or _preso > 2.5
	return afunda[i]


## Plano em que as rodas se apoiam, para quem desenha: [altura sob o centro, subida, inclinação lateral, sobra de cada roda].
## Roda no ar fica pendurada no fim do curso, não colada no chão.
func apoio() -> PackedFloat64Array:
	var o: PackedFloat64Array = [0, 0, 0, 0, 0, 0, 0]
	if chao == null or on_dyno:
		return o
	var z: PackedFloat64Array = [0, 0, 0, 0]
	for i in 4:
		z[i] = maxf(gz[i], heave + pitch * px[i] + roll * py[i] - 0.09)
	var l: float = px[0] - px[2]
	o[1] = (z[0] + z[1] - z[2] - z[3]) * 0.5 / l
	o[2] = ((z[0] - z[1]) / (py[0] - py[1]) + (z[2] - z[3]) / (py[2] - py[3])) * 0.5
	o[0] = (z[0] + z[1] + z[2] + z[3]) * 0.25 - o[1] * (px[0] + px[2]) * 0.5
	for i in 4:
		o[3 + i] = z[i] - (o[0] + o[1] * px[i] + o[2] * py[i])
	return o


## Coloca o carro parado num ponto do mundo, já assentado no chão.
func poe(x: float, y: float, rumo: float, perto_z := 1.0e6) -> void:
	mx = x; my = y; yaw = rumo
	vx = 0.0; vy = 0.0; yaw_rate = 0.0; heave_v = 0.0; pitch_v = 0.0; roll_v = 0.0; steer = 0.0; ax = 0.0; ay = 0.0
	_preso = 0.0; atolado = false; barriga = 0.0
	heave = chao.nivel(x, y) if perto_z >= 1.0e6 and chao else perto_z
	var gv: PackedFloat64Array = [0, 0, 0, 0]
	for i in 4:
		gz[i] = -1.0e6
		afunda[i] = 0.0; _solo[i] = Vector2.ZERO
		w[i] = 0.0
		_des[i] = 0.0
	_pisa(DT, gv)
	heave = (gz[0] + gz[1] + gz[2] + gz[3]) * 0.25
	pitch = _rampa.x
	roll = _rampa.y
	pos = Vector3(mx, my, heave)


## Bate em paredes, muros, postes e árvores. Uma vez por quadro: a caixa do carro contra cada obstáculo próximo.
func colide() -> void:
	if chao == null or on_dyno:
		return
	var c: Dictionary = cfg.chassis
	var hl: float = c.get("length", c.wheelbase + 1.55) * 0.5
	var hw: float = c.get("width", c.track_f + 0.24) * 0.5
	var mid := (px[0] + px[2]) * 0.5 + 0.04
	for passada in 2:
		var cy := cos(yaw)
		var sy := sin(yaw)
		var o0 := Vector2(mid * cy, mid * sy)
		var eu := Vector2(cy, sy)
		var ev := Vector2(-sy, cy)
		var achou := false
		for o in chao.obstaculos(mx + o0.x, my + o0.y, hl + hw):
			if heave > o[6]:
				continue
			var oc := Vector2(o[0] - mx, o[1] - my)
			var d := oc - o0
			var n := Vector2.ZERO
			var fundo := 1.0e9
			var ponto := oc
			if o[3] <= 0.0:                      # círculo
				var lx := d.dot(eu)
				var ly := d.dot(ev)
				var q := Vector2(clampf(lx, -hl, hl), clampf(ly, -hw, hw))
				var dif := Vector2(lx, ly) - q
				var dist := dif.length()
				if dist >= o[2] or dist < 1e-4:
					continue
				n = -(eu * dif.x + ev * dif.y) / dist
				fundo = o[2] - dist
				ponto = o0 + eu * q.x + ev * q.y
			else:                                # caixa contra caixa, eixos separadores
				var au := Vector2(o[4], o[5])
				var av := Vector2(-o[5], o[4])
				var livre := false
				for e in [eu, ev, au, av]:
					var ra := hl * absf(e.dot(eu)) + hw * absf(e.dot(ev))
					var rb: float = o[2] * absf(e.dot(au)) + o[3] * absf(e.dot(av))
					var s := d.dot(e)
					var pen := ra + rb - absf(s)
					if pen <= 0.0:
						livre = true
						break
					if pen < fundo:
						fundo = pen
						n = e * (-1.0 if s > 0.0 else 1.0)
				if livre:
					continue
				# ponto de contato: o canto do carro mais enfiado, ou o canto do obstáculo dentro do carro
				var melhor := 1.0e9
				for k in 4:
					var q := o0 + eu * (hl if k < 2 else -hl) + ev * (hw if k % 2 == 0 else -hw)
					if (q - oc).dot(n) < melhor - 0.02:
						melhor = (q - oc).dot(n); ponto = q
				for k in 4:
					var q: Vector2 = oc + au * (o[2] if k < 2 else -o[2]) + av * (o[3] if k % 2 == 0 else -o[3])
					var r := q - o0
					if absf(r.dot(eu)) < hl and absf(r.dot(ev)) < hw:
						ponto = q
			achou = true
			mx += n.x * fundo
			my += n.y * fundo
			pos = Vector3(mx, my, heave)
			var r := ponto - n * fundo
			var vm := Vector2(vx * cy - vy * sy, vx * sy + vy * cy) + Vector2(-r.y, r.x) * yaw_rate
			var vn := vm.dot(n)
			if vn < 0.0:
				var t := Vector2(-n.y, n.x)
				var rn := r.x * n.y - r.y * n.x
				var rt := r.x * t.y - r.y * t.x
				var jn: float = -vn * 1.12 / (1.0 / c.mass + rn * rn / c.i_yaw)
				var jt: float = clampf(-vm.dot(t) / (1.0 / c.mass + rt * rt / c.i_yaw), -0.35 * jn, 0.35 * jn)
				var dv: Vector2 = (n * jn + t * jt) / c.mass
				vx += dv.x * cy + dv.y * sy
				vy += -dv.x * sy + dv.y * cy
				yaw_rate += (rn * jn + rt * jt) / c.i_yaw
				if -vn > batida:
					batida = -vn
					batida_em = Vector2(r.dot(eu), r.dot(ev))
					batida_dir = Vector2(n.dot(eu), n.dot(ev))
		if not achou:
			break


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
	# o que o carro pode girar de verdade neste chão e com este pneu; pedir mais que isso fazia o sistema frear em toda curva forte
	var lim: float = 0.85 * float(cfg.tire.mu) * float(cfg.tire.get("lateral", 1.0)) * float(cfg.tire_grip) * pega * (chao.aderencia(piso[0]) if chao else 1.0) * G / vx
	ref = clampf(ref, -lim, lim)
	# O pneu traseiro rende o máximo perto de "bom". Até ali é curva forte, não rodada, e o sistema fica quieto:
	# se agir antes, freia a roda de fora e o carro parece não querer virar.
	var bom: float = 1.15 / float(cfg.tire.b_lat)
	var tras := atan2(vy + yaw_rate * px[2], vx)
	var solta := absf(tras) - bom * (1.75 if esc_nivel > 1 else 2.4)
	if handbrake:
		return out
	if solta > 0.0:                     # a traseira saiu: freia a dianteira externa e alivia o motor
		esc_active = true
		var k := clampf(solta * 5.0, 0.0, 0.7)
		out[1 if tras < 0.0 else 0] = k
		_tcs_cut = maxf(_tcs_cut, k * 0.6)
		return out
	var falta := absf(ref) - yaw_rate * signf(ref)
	var folga := (0.10 if esc_nivel > 1 else 0.20)
	if falta > folga and absf(tras) < bom:      # a frente não acompanha o volante: segura a traseira interna, que ajuda a virar
		esc_active = true
		out[2 if ref > 0.0 else 3] = clampf((falta - folga) * 1.2, 0.0, 0.22)
	return out


## Leva o conjunto a uma velocidade já em equilíbrio, para iniciar testes sem transiente.
func set_speed(v: float) -> void:
	if on_dyno:
		roller_v = v
	else:
		vx = v
	for i in 4:
		w[i] = v / tires[i].radius
	# entra já na marcha certa: em primeira a 100 km/h o tranco queimaria o conversor
	if gearbox.gear < 1 or v < 3.0:
		return
	var giro := v / tires[0].radius * EngineModel.RPM
	if gearbox.kind == "cvt":
		gearbox.cvt_r = clampf(2200.0 / (giro * gearbox.final_drive), gearbox.cvt.high, gearbox.cvt.low)
	else:
		var g := 1
		while g < gearbox.ratios.size() and giro * gearbox.ratio_of(g) > gearbox.rpm_red * 0.55:
			g += 1
		gearbox._go(g, true)
	if engine.running:
		engine.omega = maxf(giro * gearbox.ratio() / EngineModel.RPM, gearbox.idle / EngineModel.RPM)


func consumption_lph() -> float:
	return engine.mdot_fuel * 3600.0 / lerpf(0.745, 0.809, engine.ethanol)


func consumption_kml() -> float:
	var l := consumption_lph()
	return absf(speed_ms()) * 3.6 / l if l > 0.02 else 0.0


## Posição para desenhar: soma o tempo que sobrou do último passo fixo, senão o carro anda aos soquinhos em telas rápidas.
func onde() -> Vector2:
	return Vector2(mx + (vx * cos(yaw) - vy * sin(yaw)) * _acc, my + (vx * sin(yaw) + vy * cos(yaw)) * _acc)
