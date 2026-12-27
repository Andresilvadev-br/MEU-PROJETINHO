class_name Coupling
extends RefCounted
## Ligação entre virabrequim e caixa. Cada tipo de câmbio escolhe a sua.

var slip_power := 0.0     ## W dissipados
var lock := 0.0           ## 0 aberto .. 1 travado


## Retorna [torque pedido do motor, torque entregue à caixa].
func solve(_we: float, _wt: float, _dt: float) -> Vector2:
	return Vector2.ZERO


class TorqueConverter extends Coupling:
	var k := 0.00245
	var ratio := 1.95
	var coupling_sr := 0.88
	var capacity := 270.0
	var want_lock := false
	var grip := 1.0       ## 1 = novo; cai com o desgaste

	func solve(we: float, wt: float, dt: float) -> Vector2:
		lock = move_toward(lock, 1.0 if want_lock else 0.0, dt * (3.5 if want_lock else 9.0))
		var tp := 0.0
		var tt := 0.0
		if we >= wt:
			var sr := clampf(wt / maxf(we, 1.0), 0.0, 1.0)
			tp = k * we * we * (1.0 - pow(sr, 7.0))
			tt = tp * lerpf(ratio, 1.0, clampf(sr / coupling_sr, 0.0, 1.0))
		else:
			var sr := clampf(we / maxf(wt, 1.0), 0.0, 1.0)
			tp = -k * 0.6 * wt * wt * (1.0 - pow(sr, 7.0))
			tt = tp
		var tl := clampf((we - wt) * 38.0, -capacity * grip, capacity * grip) * lock
		slip_power = absf(tp * we - tt * wt) + absf(tl * (we - wt))
		return Vector2(tp * (1.0 - lock) + tl, tt * (1.0 - lock) + tl)


class FrictionClutch extends Coupling:
	var capacity := 290.0
	var engagement := 1.0 ## 0 pedal no fundo .. 1 solto
	var grip := 1.0

	func solve(we: float, wt: float, _dt: float) -> Vector2:
		var cap := capacity * grip * pow(engagement, 1.6)
		var t := clampf((we - wt) * 38.0, -cap, cap)
		lock = engagement
		slip_power = absf(t * (we - wt))
		return Vector2(t, t)
