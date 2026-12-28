class_name Gearbox
extends RefCounted
## Caixa de marchas. `kind` define o acoplamento e a estratégia:
## automatic (conversor), cvt (conversor + relação contínua), dct e amt (embreagem comandada), manual (pedal).

enum Sel { P, R, N, D, M }

var kind := "automatic"
var ratios: Array = []
var reverse_ratio := 3.0
var final_drive := 3.5
var shift_time := 0.26
var efficiency := 0.945
var drag_nm := 3.0
var rpm_cut := 6500.0
var rpm_red := 6200.0
var idle := 820.0
var bias := 1.0
var mapa := {}                ## giros de troca do diesel: sobe, desce e pós-troca, cada um [pé leve, pé no fundo]; vazio = os de sempre
var manda := false             ## câmbio manual: quem troca é o jogador; falso = o jogo troca sozinho
var hold_gear := false        ## teste de potência: não troca

var selector := Sel.P
var gear := 0                 ## -1 ré, 0 neutro, 1..n
var from_ratio := 0.0
var shift_t := 1.0            ## progresso da troca, 1 = concluída
var cooldown := 0.0
var shift_event := 0          ## +1 subiu, -1 reduziu; quem consome zera
var slow := 1.0               ## fator de lentidão por desgaste
var starved := 0.0            ## 0..1, motor sem combustível para girar alto: a central troca mais cedo em vez de prender a marcha

# CVT: `ratios` guarda as marchas virtuais; a relação de verdade é contínua entre `low` e `high`
var cvt := {}                 ## low, high, rate, launch_rpm, peak_rpm, full_rpm, cruise_rpm
var cvt_r := 2.5
var hold_to := 0              ## teste de potência: marcha virtual em que a relação fica presa
var motor_rpm := 0.0          ## giro do motor: com o conversor patinando ele chega ao corte antes da turbina
var paddle_t := 0.0           ## segundos que faltam do modo temporário das borboletas em D


func ratio_of(g: int) -> float:
	if g > 0:
		return ratios[g - 1] * final_drive
	return -reverse_ratio * final_drive if g < 0 else 0.0


func ratio() -> float:
	if kind == "cvt" and gear > 0:
		return cvt_r * final_drive
	if shift_t >= 1.0:
		return ratio_of(gear)
	return lerpf(from_ratio, ratio_of(gear), smoothstep(0.0, 1.0, shift_t))


func shifting() -> bool:
	return shift_t < 1.0


## Alavanca do manual, uma posição por toque: ré, ponto morto, primeira... Do ponto morto andando, entra a marcha que serve para a velocidade.
func alavanca(delta: int, speed: float, giro_roda: float) -> bool:
	if shifting():
		return false
	if selector == Sel.R:
		return delta > 0 and select(Sel.N, speed)
	if selector == Sel.P or selector == Sel.N:
		if delta < 0:
			return select(Sel.R, speed)
		if not select(Sel.D, speed):
			return false
		var g := 1
		while g < ratios.size() and giro_roda * ratio_of(g) > rpm_red * 0.7:
			g += 1
		_go(g, false)
		return true
	if gear == 1 and delta < 0:
		return select(Sel.N, speed)
	return request(delta, giro_roda * ratio_of(gear))


func select(sel: int, speed: float) -> bool:
	if sel == selector:
		return true
	if (sel == Sel.P and absf(speed) > 1.0) or (sel == Sel.R and speed > 1.5) or (sel == Sel.D and speed < -1.5):
		return false
	var was := selector
	selector = sel
	match sel:
		Sel.P, Sel.N: _go(0, true)
		Sel.R: _go(-1, true)
		Sel.D, Sel.M:
			if was != Sel.D and was != Sel.M:
				_go(1, true)
	return true


func request(delta: int, turbine_rpm: float) -> bool:
	if gear < 1 or shifting():
		return false
	if kind == "cvt" and selector == Sel.D:
		paddle_t = 8.0
	var g := gear + delta
	if g < 1 or g > ratios.size():
		return false
	if delta < 0 and turbine_rpm * ratio_of(g) / ratio_of(gear) > rpm_cut - 150.0:
		return false          # proteção contra sobregiro na redução
	_go(g, false)
	return true


func step(dt: float, pedal: float, turbine_rpm: float) -> void:
	cooldown = maxf(cooldown - dt, 0.0)
	if kind == "cvt":
		_step_cvt(dt, pedal, turbine_rpm)
		return
	if shift_t < 1.0:
		shift_t = minf(shift_t + dt / (shift_time * slow), 1.0)
		return
	if gear < 1 or hold_gear or cooldown > 0.0:
		return
	if kind == "manual" and manda:
		return
	if selector == Sel.M and kind != "manual":
		if gear > 1 and turbine_rpm < idle + 180.0:
			_go(gear - 1, false)
		return
	var p := clampf(pedal, 0.0, 1.0)
	var up := minf(lerpf(1750.0, 5900.0 if kind != "manual" else rpm_red, pow(p, 1.25)) * lerpf(bias, 1.0, p * p), rpm_red - 150.0)
	var down := lerpf(1050.0, 3300.0, pow(p, 1.8)) * lerpf(bias, 1.0, p)
	var pos := lerpf(1050.0, 2100.0, p)
	if not mapa.is_empty():
		up = minf(lerpf(mapa.sobe[0], mapa.sobe[1], pow(p, 1.25)) * lerpf(bias, 1.0, p * p), rpm_red - 60.0)
		down = lerpf(mapa.desce[0], mapa.desce[1], pow(p, 1.8)) * lerpf(minf(bias, 1.15), 1.0, p)
		pos = lerpf(mapa.pos[0], mapa.pos[1], p)
	if starved > 0.3:
		down *= 0.62
		if turbine_rpm > 2600.0:
			up = minf(up, turbine_rpm - 1.0)
	if gear < ratios.size() and (turbine_rpm > up or motor_rpm > rpm_cut - 90.0):
		var after := turbine_rpm * ratio_of(gear + 1) / ratio_of(gear)
		if after > pos:
			_go(gear + 1, false)
	elif gear > 1 and turbine_rpm < down:
		if turbine_rpm * ratio_of(gear - 1) / ratio_of(gear) < (up if starved < 0.3 else 3600.0) * 0.94:
			_go(gear - 1, false)


## A relação persegue o giro que a carga pede; não há degraus em D. No modo sequencial,
## e por alguns segundos depois de tocar a borboleta, ela para numa das marchas virtuais.
func _step_cvt(dt: float, pedal: float, turbine_rpm: float) -> void:
	if gear < 1:
		return
	var out := turbine_rpm / (cvt_r * final_drive)          # giro da roda
	var p := clampf(pedal, 0.0, 1.0)
	var want := cvt_r
	paddle_t = maxf(paddle_t - dt, 0.0)
	if out * final_drive * cvt.low < idle + 300.0:
		paddle_t = 0.0
	if hold_to > 0:
		want = ratios[hold_to - 1]
		if absf(log(want / cvt_r)) < 0.01:
			gear = hold_to
	elif selector == Sel.M or paddle_t > 0.0:
		if cooldown <= 0.0 and gear > 1 and turbine_rpm < idle + 250.0:
			gear -= 1
			cooldown = 0.3
		elif cooldown <= 0.0 and gear < ratios.size() and turbine_rpm > rpm_cut - 120.0:      # protege do sobregiro
			gear += 1
			cooldown = 0.3
		want = ratios[gear - 1]
	else:
		var full := lerpf(cvt.launch_rpm, cvt.peak_rpm, clampf(out / cvt.full_rpm, 0.0, 1.0)) * lerpf(1.0, 0.62, starved)
		var goal := lerpf(cvt.cruise_rpm * lerpf(1.0, bias, 0.5), full, clampf(pow(p, 1.25) * lerpf(bias, 1.0, p), 0.0, 1.0))
		want = clampf(goal / maxf(out * final_drive, 1.0), cvt.high, cvt.low)
		gear = _nearest(cvt_r)
	var lim: float = cvt.rate * dt / slow * (1.8 if want > cvt_r or selector == Sel.M or paddle_t > 0.0 else 1.0)
	cvt_r = clampf(cvt_r * exp(clampf(log(want / cvt_r), -lim, lim)), cvt.high, cvt.low)


func _nearest(r: float) -> int:
	var best := 1
	for i in ratios.size():
		if absf(log(ratios[i] / r)) < absf(log(ratios[best - 1] / r)):
			best = i + 1
	return best


func label() -> String:
	if kind == "cvt" and selector == Sel.D:
		return "D%d" % gear if paddle_t > 0.0 else "D"
	if kind == "manual":      # manual não tem P: parado é ponto morto com o freio de mão
		return "R" if gear < 0 else ("N" if gear == 0 else str(gear))
	match selector:
		Sel.P: return "P"
		Sel.R: return "R"
		Sel.N: return "N"
		Sel.M: return "M%d" % gear
	return "D%d" % gear


func _go(g: int, instant: bool) -> void:
	from_ratio = ratio()
	shift_event = signi(g - gear)
	gear = g
	shift_t = 1.0 if instant or kind == "cvt" else 0.0
	cooldown = 0.75 if kind != "cvt" else 0.3
