class_name Cronometro
extends RefCounted
## Marca sozinho arrancada, retomada e frenagem a partir da velocidade. Só vale a passada feita sem aliviar.

signal marca(nome: String, valor: float)
var tempos := {}               ## última medida de cada prova
var _t := 0.0
var _d0 := 0.0
var _saida := false            ## parado e pronto para largar
var _larga := false
var _r := -1.0
var _f := -1.0
var _va := 0.0


func zera() -> void:
	_saida = false; _larga = false; _r = -1.0; _f = -1.0; _va = 0.0


func _anota(nome: String, v: float) -> void:
	tempos[nome] = v
	marca.emit(nome, v)


func passo(dt: float, v: float, dist: float, pedal: float, freio: float) -> void:
	var a := _va
	_va = v
	# em que fração do passo a velocidade cruzou o alvo
	var cruza := func(alvo: float) -> float: return clampf((alvo - a) / (v - a), 0.0, 1.0) if absf(v - a) > 1e-6 else 1.0
	if v < 0.05:
		_saida = true; _larga = false
	elif _saida and v > 0.1:
		_saida = false; _larga = pedal > 0.3
		_t = 0.0; _d0 = dist
	if _larga:
		var antes := _t
		_t += dt
		for k in [60.0, 100.0, 160.0, 200.0]:
			if a < k / 3.6 and v >= k / 3.6:
				_anota("0-%d km/h" % k, antes + dt * cruza.call(k / 3.6))
		var d := dist - _d0
		for m in [201.0, 402.0]:
			if d >= m and d - v * dt < m:
				_anota("0-%d m" % m, _t - (d - m) / maxf(v, 1.0))
				if m > 300.0:
					_anota("v400", v * 3.6)
		if freio > 0.1 or pedal < 0.2:
			_larga = false
	# retomada 80-120
	if a < 80.0 / 3.6 and v >= 80.0 / 3.6 and pedal > 0.6:
		_r = -dt * cruza.call(80.0 / 3.6)
		_r += dt
	elif _r >= 0.0:
		if pedal < 0.6 or v < 79.0 / 3.6:
			_r = -1.0
		elif v >= 120.0 / 3.6:
			_anota("80-120 km/h", _r + dt * cruza.call(120.0 / 3.6)); _r = -1.0
		else:
			_r += dt
	# frenagem 100-0
	if a >= 100.0 / 3.6 and v < 100.0 / 3.6 and freio > 0.5:
		_f = dist
	elif _f >= 0.0:
		if v < 0.3:
			_anota("100-0 km/h", dist - _f); _f = -1.0
		elif freio < 0.4 or pedal > 0.1:
			_f = -1.0
