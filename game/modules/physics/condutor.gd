class_name Condutor
extends RefCounted
## As mãos e os pés de quem dirige: transforma tecla, alavanca ou volante em esterço e pedais.
## Não muda a física. O carro obedece sempre às mesmas leis; aqui só se decide o quanto o volante gira e com que pressa.

var ajuda := 1                 ## 0 nenhuma, 1 equilibrada, 2 completa
var pressa := 1.0              ## sensibilidade: multiplica a rapidez do volante
var _v := 0.0                  ## velocidade do volante, para começar e parar macio


## tecla = comando de tudo ou nada; na alavanca o curso já diz quanto se quer virar.
func vira(dt: float, sim: VehicleSim, quer: float, tecla: bool) -> void:
	var c: Dictionary = sim.cfg.chassis
	var vmax := deg_to_rad(sim.cfg.steering.max_wheel_deg)
	var v := absf(sim.vx)
	var mu: float = float(sim.cfg.tire.mu) * float(sim.cfg.tire.get("lateral", 1.0)) * float(sim.cfg.tire_grip)
	if sim.chao:
		mu *= sim.chao.aderencia(sim.piso[0])
	# ângulo em que o pneu da frente rende mais; além dele só arrasta
	var bom: float = 1.15 / float(sim.cfg.tire.b_lat)
	var curva := atan(float(c.wheelbase) * mu * VehicleSim.G / maxf(v * v, 1.0))
	var lim := vmax
	if v > 3.0:
		lim = clampf(curva + bom * [1.25, 0.95, 0.75][ajuda], 0.03, vmax)
	var alvo := quer * lim
	var rapido := false
	if sim.vx > 6.0:
		var a: float = c.wheelbase * (1.0 - c.front_fraction)
		var b: float = c.wheelbase * c.front_fraction
		if ajuda > 0:
			# traseira escapando: o volante procura sozinho a direção em que o carro anda
			var tras := atan2(sim.vy - b * sim.yaw_rate, v)
			var sobra := absf(tras) - [0.0, 0.10, 0.06][ajuda] as float
			if sobra > 0.0:
				alvo += signf(tras) * sobra * [0.0, 0.75, 1.1][ajuda]
				rapido = true
		# nunca vira a roda muito além do que o pneu aproveita, contado da direção em que o eixo anda
		var eixo := atan2(sim.vy + a * sim.yaw_rate, v)
		var teto: float = bom * [2.6, 1.7, 1.35][ajuda]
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
	sim.esc_on = int(d.get("esc", 2)) > 0
	sim.esc_nivel = maxi(int(d.get("esc", 2)), 1)
