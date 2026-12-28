class_name Condutor
extends RefCounted
## As mãos e os pés de quem dirige: transforma tecla, alavanca ou volante em esterço e pedais.
## Não muda a física. O carro obedece sempre às mesmas leis; aqui só se decide o quanto o volante gira e com que pressa.

const AMORTECE := [0.0, 0.45, 0.60]      ## quanto o volante alivia por giro sobrando (segundos)

var ajuda := 1                 ## 0 nenhuma, 1 equilibrada, 2 completa
var pedido := 0.0             ## o que a mão pediu, -1 a 1, para a telemetria
var pressa := 1.0              ## sensibilidade: multiplica a rapidez do volante
var _v := 0.0                  ## velocidade do volante, para começar e parar macio


## tecla = comando de tudo ou nada; na alavanca o curso já diz quanto se quer virar.
func vira(dt: float, sim: VehicleSim, quer: float, tecla: bool) -> void:
	pedido = quer
	var c: Dictionary = sim.cfg.chassis
	var vmax := deg_to_rad(sim.cfg.steering.max_wheel_deg)
	var v := absf(sim.vx)
	var mu: float = float(sim.cfg.tire.mu) * float(sim.cfg.tire.get("lateral", 1.0)) * float(sim.cfg.tire_grip) * sim.pega
	if sim.chao:
		mu *= sim.chao.aderencia(sim.piso[0])
	# ângulo em que o pneu da frente rende mais; além dele só arrasta
	var bom: float = 1.15 / float(sim.cfg.tire.b_lat)
	var curva := atan(float(c.wheelbase) * mu * VehicleSim.G / maxf(v * v, 1.0))
	var lim := vmax
	if v > 3.0:
		lim = clampf(curva + bom * [1.25, 0.95, 0.75][ajuda], 0.03, vmax)
	# em baixa velocidade a mão gira mais o volante: meia alavanca já faz a esquina
	if not tecla:
		quer = signf(quer) * pow(absf(quer), lerpf(0.78, 1.0, clampf((v - 8.0) / 16.0, 0.0, 1.0)))
	var alvo := quer * lim
	if v > 7.0 and not tecla:
		# cada pedaço do curso vale um pedaço da curva: a força do pneu não cresce por igual com o ângulo, então a conta é feita ao contrário,
		# da aceleração de lado pedida para o ângulo que a produz. Só o fim do curso passa do ponto, para quem quer arrastar a frente.
		var q := absf(quer); var parte := pow(minf(q / 0.9, 1.0), 0.5) * 0.97
		var us: float = deg_to_rad(float(sim.cfg.steering.get("sub_g", 2.2))) * mu * parte * (0.7 + 0.5 * pow(parte, 4.0))
		var justo := atan(float(c.wheelbase) * parte * mu * VehicleSim.G / (v * v)) + us
		var mist := smoothstep(7.0, 13.0, v)
		alvo = signf(quer) * lerpf(absf(alvo), lerpf(minf(justo, lim), lim, smoothstep(0.9, 1.0, q)), mist)
	var rapido := false
	if sim.vx > 6.0:
		var a: float = c.wheelbase * (1.0 - c.front_fraction)
		var b: float = c.wheelbase * c.front_fraction
		if ajuda > 0:
			# traseira escapando: o volante procura sozinho a direção em que o carro anda
			var tras := atan2(sim.vy - b * sim.yaw_rate, v)
			var sobra := absf(tras) - bom * ([0.0, 1.2, 0.85][ajuda] as float)      # antes disso é curva forte, não escapada
			if sobra > 0.0:
				alvo += signf(tras) * sobra * [0.0, 0.75, 1.1][ajuda]
				rapido = true
			# o carro já gira o que a aderência aguenta: alivia o volante antes de a traseira sair, em vez de frear a roda
			var teto_giro := mu * VehicleSim.G / v
			var passou := absf(sim.yaw_rate) - teto_giro * ([0.0, 0.93, 0.88][ajuda] as float)
			if passou > 0.0:
				alvo -= signf(sim.yaw_rate) * passou * AMORTECE[ajuda]
				rapido = true
		# nunca vira a roda muito além do que o pneu aproveita, contado da direção em que o eixo anda
		var eixo := atan2(sim.vy + a * sim.yaw_rate, v)
		var teto: float = bom * [2.6, 1.55, 1.35][ajuda]
		if quer > 0.0:
			alvo = minf(alvo, maxf(eixo + teto, 0.0))
		elif quer < 0.0:
			alvo = maxf(alvo, minf(eixo - teto, 0.0))
	alvo = clampf(alvo / vmax, -1.0, 1.0)
	var ref := lim / vmax
	var falta := alvo - sim.steer
	# tempo de batente a batente: curto parado, mais calmo em alta; voltar é mais rápido que virar
	var t := lerpf(0.30, 0.46, clampf(v / 45.0, 0.0, 1.0)) if tecla else 0.13
	if absf(alvo) < absf(sim.steer) or alvo * sim.steer < 0.0:
		t *= 0.62
	if rapido:
		t *= 0.6
	var teto_v := maxf(ref, absf(falta)) / t * pressa
	_v = move_toward(_v, clampf(falta / 0.045, -teto_v, teto_v), dt * teto_v / 0.05)
	sim.steer = clampf(sim.steer + _v * dt, -1.0, 1.0)


func pedais(dt: float, sim: VehicleSim, gas: float, freio: float, tecla: bool) -> void:
	sim.pedal = _pe(sim.pedal, gas, dt, 0.32 if tecla else 0.08)
	sim.brake = _pe(sim.brake, freio, dt, 0.24 if tecla else 0.07)


## Pisar leva um tempo, tirar o pé é quase na hora.
static func _pe(x: float, alvo: float, dt: float, t: float) -> float:
	return move_toward(x, alvo, dt / (t if alvo > x else 0.10))


func solta() -> void:
	_v = 0.0


## Alavanca do controle: folga no centro e curva que dá precisão perto do meio.
static func alavanca(x: float, folga: float, curva: float) -> float:
	var k := clampf((absf(x) - folga) / maxf(0.98 - folga, 0.01), 0.0, 1.0)
	return signf(x) * pow(k, curva)


## Nível das ajudas do carro. Vale para a rua e a pista; na oficina os sistemas ficam como vieram.
static func aplica(sim: VehicleSim, d: Dictionary) -> void:
	sim.abs_on = d.get("abs", true) and sim.cfg.brakes.get("abs", true)
	sim.tcs_on = d.get("tcs", true)
	sim.pega = float(d.get("pega", 1.0))
	sim.esc_on = int(d.get("esc", 2)) > 0
	sim.esc_nivel = maxi(int(d.get("esc", 2)), 1)
