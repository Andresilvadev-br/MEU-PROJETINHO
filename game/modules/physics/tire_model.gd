class_name TireModel
extends RefCounted
## Fórmula mágica com escorregamento combinado e sensibilidade à carga.
## Conceito estudado em Godot-Advanced-Vehicle (Dechode, MIT); implementação própria.

var mu := 0.98
var b_long := 11.5
var c_long := 1.6
var b_lat := 9.0
var c_lat := 1.35
var e := -0.2
var load_sens := 0.09
var lateral := 1.0            ## aderência de lado em relação à de frente
var fz_ref := 3000.0
var radius := 0.32            ## raio dinâmico
var free_radius := 0.329
var rolling := 0.0105
var inertia := 1.1


func configure(c: Dictionary, corner_load: float) -> void:
	mu = c.mu; b_long = c.b_long; c_long = c.c_long; b_lat = c.b_lat; c_lat = c.c_lat
	e = c.e; load_sens = c.load_sensitivity; lateral = c.get("lateral", 1.0); rolling = c.rolling_coef
	fz_ref = corner_load
	free_radius = radius_from_size(c.width_mm, c.aspect, c.rim_in)
	radius = free_radius * 0.975
	# inércia por partes: banda, laterais e talões do pneu, aro e disco de freio, cada um no seu raio
	var m := TireMesh.massas(c.width_mm, c.aspect, c.rim_in)
	var r0: float = c.rim_in * 0.0127
	var aro: float = c.get("rim_mass_kg", c.wheel_mass_kg - m[0] - m[1] - m[2])
	inertia = m[0] * pow(free_radius - 0.005, 2.0) + m[1] * (free_radius * free_radius + r0 * r0) * 0.5 + m[2] * r0 * r0 + aro * 0.62 * r0 * r0 + 0.06


static func radius_from_size(width_mm: float, aspect: float, rim_in: float) -> float:
	return (rim_in * 25.4 * 0.5 + width_mm * aspect * 0.01) * 0.001


static func magic(x: float, b: float, c: float, ee: float) -> float:
	var bx := b * x
	return sin(c * atan(bx - ee * (bx - atan(bx))))


## Força (longitudinal, lateral) para escorregamento kappa e ângulo alpha.
func force(kappa: float, alpha: float, fz: float, grip: float) -> Vector2:
	if fz <= 0.0:
		return Vector2.ZERO
	var peak := mu * grip * fz * clampf(1.0 - load_sens * (fz / fz_ref - 1.0), 0.6, 1.15)
	var sx := kappa * b_long
	var sy := tan(alpha) * b_lat
	var s := sqrt(sx * sx + sy * sy)
	if s < 1e-6:
		return Vector2.ZERO
	var fx := peak * magic(s / b_long, b_long, c_long, e)
	var fy := peak * lateral * magic(s / b_lat, b_lat, c_lat, e)
	return Vector2(fx * sx / s, -fy * sy / s)
