class_name CameraRig
extends Node3D
## Câmeras: órbita com alvos, motorista e cinematográfica do menu. Transições suaves.

const SPOTS := {   # alvo no carro, distância, giro, elevação, rótulo
	"carro": [Vector3(0, .62, 0), 5.2, -52.0, 10.0, "Carro"], "frente": [Vector3(0, .68, -1.9), 2.7, -16.0, 6.0, "Frente"], "roda": [Vector3(-.8, .36, -1.28), 1.9, 72.0, 6.0, "Roda"], "motor": [Vector3(0, .82, -1.45), 1.7, -18.0, 46.0, "Motor"],
	"traseira": [Vector3(0, .75, 1.9), 3.2, 156.0, 8.0, "Traseira"], "mesa": [Vector3(-3.2, 1.5, -2.0), 3.4, 68.0, 6.0, "Painel do dinamômetro"], "baixo": [Vector3(0, .25, 0), 3.4, -60.0, -18.0, "Por baixo"],
}
const ORDER := ["motorista", "carro", "frente", "roda", "motor", "traseira", "mesa"]
var car: VehicleView
var cam := Camera3D.new()
var mode := "menu"
var yaw := 0.0
var pitch := 0.0
var dist := 5.0
var look := Vector2.ZERO
var ui_open := false
var shake := 0.0
var _yaw := 0.0
var _pitch := 0.0
var _dist := 5.0
var _tgt := Vector3.ZERO
var _cur := Vector3.ZERO
var _t := 0.0
var _blend := 1.0
var _from := Transform3D.IDENTITY
var _from_fov := 60.0
var _segue := Vector2.ZERO


func _ready() -> void:
	cam.near = 0.03
	cam.far = 60.0
	cam.fov = App.settings.fov
	add_child(cam)
	cam.current = true
	var at := CameraAttributesPractical.new()
	cam.attributes = at


func set_mode(m: String, instant := false) -> void:
	_from = cam.global_transform
	_from_fov = cam.fov
	_blend = 1.0 if instant or (m == "motorista") != (mode == "motorista") else 0.0      # entrar e sair do carro é corte seco: a câmera não atravessa a lataria
	mode = m
	look = Vector2.ZERO
	if SPOTS.has(m):
		var s: Array = SPOTS[m]
		yaw = s[2]; pitch = s[3]; dist = s[1]
		_yaw = yaw; _pitch = pitch; _dist = dist; _cur = s[0]


func next() -> void:
	set_mode(ORDER[(ORDER.find(mode) + 1) % ORDER.size()])


func drag(d: Vector2) -> void:
	var k: float = 0.16 * App.settings.mouse
	var iy := -1.0 if App.settings.invert_y else 1.0
	if mode == "motorista":
		look.x = clampf(look.x - d.x * k, -115.0, 115.0)
		look.y = clampf(look.y - d.y * k * iy, -55.0, 45.0)
	else:
		yaw -= d.x * k * 1.6
		pitch = clampf(pitch + d.y * k * 1.2 * iy, -20.0, 86.0)


func zoom(f: float) -> void:
	if mode == "motorista":
		App.settings.fov = clampf(App.settings.fov + f * 3.0, 40.0, 85.0)
	else:
		dist = clampf(dist * (1.0 + f * 0.09), 0.7, 8.0)


func _process(dt: float) -> void:
	if car == null:
		return
	_t += dt
	var an := App.controle.olhar() if mode != "menu" else Vector2.ZERO
	if an != Vector2.ZERO:
		drag(an * dt * 700.0 * float(App.settings.controle.olhar) / maxf(App.settings.mouse, 0.1))
	var goal := Transform3D.IDENTITY
	var fov := 45.0
	if mode == "menu":
		var a := -0.62 + sin(_t * 0.09) * 0.34
		var c := car.position + Vector3(sin(a) * 5.0, 0.95 + 0.25 * sin(_t * 0.07), -cos(a) * 5.0)
		var vp := get_viewport().get_visible_rect().size; var ms := (get_viewport().get_mouse_position() / vp - Vector2(0.5, 0.5)).clampf(-0.5, 0.5) if not App.controle.em_uso else App.controle.olhar() * 0.5
		_segue = _segue.lerp(ms, minf(dt * 2.5, 1.0))          # o cenário acompanha de leve o mouse
		goal = Transform3D(Basis.IDENTITY, c).looking_at(car.position + Vector3(0.95, .72, -0.2), Vector3.UP)
		goal.origin += goal.basis * Vector3(_segue.x * 0.5, -_segue.y * 0.25, 0.0); goal = goal.looking_at(car.position + Vector3(0.95, .72, -0.2), Vector3.UP)
		fov = 40.0
	elif mode == "motorista":
		var e: Vector3 = car.olho()
		var bt := car.body.global_transform * car.model.transform
		var b := car.body.global_transform.basis.orthonormalized()
		goal = Transform3D(b * Basis(Vector3.UP, deg_to_rad(look.x)) * Basis(Vector3.RIGHT, deg_to_rad(look.y - 7.0)), bt * Vector3(e[0], e[1], e[2]))
		fov = App.settings.fov
	else:
		var s: Array = SPOTS[mode]
		var k := 1.0 - exp(-dt * 10.0)
		_yaw = lerpf(_yaw, yaw, k); _pitch = lerpf(_pitch, pitch, k); _dist = lerpf(_dist, dist, k); _cur = _cur.lerp(s[0], k)
		var t := _cur + (car.position if mode != "mesa" else Vector3.ZERO)
		var b := Basis(Vector3.UP, deg_to_rad(_yaw + 180.0)) * Basis(Vector3.RIGHT, deg_to_rad(-_pitch))
		var p := t + b.z * _dist
		p.x = clampf(p.x, 3.9 if car.position.x > 1.0 else -5.2, 8.7 if car.position.x > 1.0 else 3.5); p.z = clampf(p.z, -7.2, 7.2); p.y = clampf(p.y, 0.08 if not mode == "baixo" else -0.02, 3.6)
		goal = Transform3D(Basis.IDENTITY, p)
		if p.distance_to(t) > 0.05:
			goal = goal.looking_at(t, Vector3.UP)
	if _blend < 1.0:
		_blend = minf(_blend + dt / 0.9, 1.0)
		var k := ease(_blend, -2.2)
		cam.global_transform = Transform3D(Basis(_from.basis.get_rotation_quaternion().slerp(goal.basis.get_rotation_quaternion(), k)), _around(_from.origin, goal.origin, k))
		cam.fov = lerpf(_from_fov, fov, k)
	else:
		cam.global_transform = goal
		cam.fov = fov
	# com interface lateral aberta, o assunto fica no centro da área livre
	cam.h_offset = lerpf(cam.h_offset, 0.60 * tan(deg_to_rad(cam.fov * 0.5)) * _dist if ui_open and mode != "motorista" else 0.0, minf(dt * 5.0, 1.0))


## Vai de um ponto a outro contornando o carro, sem passar por dentro dele.
func _around(a: Vector3, b: Vector3, k: float) -> Vector3:
	var c := car.position
	var p := a - c
	var q := b - c
	var ang := lerp_angle(atan2(p.x, p.z), atan2(q.x, q.z), k)
	var rad := lerpf(Vector2(p.x, p.z).length(), Vector2(q.x, q.z).length(), k)
	return c + Vector3(sin(ang) * rad, lerpf(p.y, q.y, k), cos(ang) * rad)
