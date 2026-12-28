class_name CameraRua
extends Node3D
## Câmeras de quem dirige na rua. Tudo é calculado em relação ao carro, por isso nada treme quando a origem do mundo muda.

const ORDEM := ["perseguicao", "longe", "motorista", "capo", "parachoque", "roda", "volta"]
const NOMES := {"perseguicao": "Perseguição", "longe": "Perseguição distante", "motorista": "Motorista", "capo": "Capô", "parachoque": "Para-choque", "roda": "Rodas", "volta": "Volta do carro"}
const TROCA := 0.45              ## segundos de passagem de uma câmera para outra
var car: VehicleView
var sim: VehicleSim
var chao: Chao
var para_mundo: Callable         ## posição do jogo -> x, y do mundo
var cam := Camera3D.new()
var mode := "perseguicao"
var olhar := Vector2.ZERO
var tras := false
var _rumo := 0.0
var _rumo_v := 0.0
var _incl := 0.0
var _parado := 0.0
var _pad := false              ## quem mexeu na câmera por último foi o analógico
var _dist := 5.4
var _fov := 58.0
var _tranco := 0.0
var _t := 0.0
var _g := Vector2.ZERO           ## aceleração sentida, já amortecida: x de lado, y para a frente
var _aspero := 0.0
var _folga := 99.0               ## distância livre atrás do carro
var _antecipa := 0.0
var _de := Transform3D.IDENTITY  ## onde a câmera estava ao trocar, em relação ao carro
var _de_fov := 58.0
var _troca := 1.0


func _ready() -> void:
	cam.far = 14000.0
	cam.attributes = CameraAttributesPractical.new()
	add_child(cam)
	cam.current = true


func poe(m: String) -> void:
	if cam.is_inside_tree() and car and m != mode:
		_de = car.global_transform.affine_inverse() * cam.global_transform
		_de_fov = cam.fov
		_troca = 0.0
	mode = m
	olhar = Vector2.ZERO if m != "volta" else Vector2(-38.0, 8.0)
	_rumo = sim.yaw
	_rumo_v = 0.0
	_incl = 0.0


func proxima() -> String:
	poe(ORDEM[(ORDEM.find(mode) + 1) % ORDEM.size()])
	return NOMES[mode]


func arrasta(d: Vector2) -> void:
	var k: float = 0.16 * App.settings.mouse
	olhar.x -= d.x * k
	olhar.y += d.y * k * (-1.0 if App.settings.invert_y else 1.0) * (-1.0 if mode == "motorista" else 1.0)
	_parado = 0.0; _pad = false


## Analógico direito. Andando, a cabeça vira o quanto o analógico está virado e volta quando ele é solto; parado, dá para olhar à vontade e a câmera fica onde foi deixada.
func _analogico(dt: float, v: float) -> void:
	var p := App.controle.olhar()
	if p == Vector2.ZERO:
		return
	_pad = true; _parado = 0.0
	var S: Dictionary = App.settings
	p.y *= (-1.0 if S.invert_y else 1.0) * (-1.0 if mode == "motorista" else 1.0)       # por dentro o ângulo sobe olhando para cima; por fora sobe a câmera
	if v > 2.0 and mode in ["motorista", "capo", "parachoque"]:
		olhar = olhar.lerp(Vector2(-p.x * 112.0, p.y * 38.0), 1.0 - exp(-dt * 9.0 * float(S.controle.olhar)))
	else:
		olhar += Vector2(-p.x, p.y * 0.6) * dt * 150.0 * float(S.controle.olhar)


func centra() -> void:
	olhar = Vector2.ZERO


func zoom(f: float) -> void:
	if mode == "motorista":
		App.settings.fov = clampf(App.settings.fov + f * 3.0, 40.0, 85.0)
	else:
		_dist = clampf(_dist * (1.0 + f * 0.08), 3.6, 12.0)


func tranco(v: float) -> void:
	_tranco = minf(_tranco + v * 0.012, 0.14)


func segue(dt: float) -> void:
	_t += dt
	_parado += dt
	var S: Dictionary = App.settings.camera
	var v := Vector2(sim.vx, sim.vy).length()
	var rapido := clampf(v / 45.0, 0.0, 1.0)
	_analogico(dt, v)
	if mode != "volta" and _parado > (0.35 if _pad else 1.4) and v > 2.0:
		olhar = olhar.lerp(Vector2.ZERO, 1.0 - exp(-dt * (6.0 if _pad else 3.0)))
	_tranco = move_toward(_tranco, 0.0, dt * 0.35)
	_g = _g.lerp(Vector2(clampf(sim.ay, -12.0, 12.0), clampf(sim.ax, -12.0, 8.0)), 1.0 - exp(-dt * 5.0))
	# o piso sacode mais quanto mais áspero e mais rápido; no asfalto bom quase nada
	var asp := 0.0
	if sim.chao:
		for i in 4:
			asp += Chao.PISOS[sim.piso[i]][3] * 0.25
	_aspero = lerpf(_aspero, asp * clampf(v / 14.0, 0.0, 1.0), 1.0 - exp(-dt * 6.0))
	var curva: float = clampf(sim.yaw_rate * 0.30, -0.16, 0.16) * float(S.olha_curva) * clampf(v / 8.0, 0.0, 1.0)
	_antecipa = lerpf(_antecipa, curva, 1.0 - exp(-dt * 2.6))
	var base := car.global_transform
	var alvo := Transform3D.IDENTITY
	var fov := 58.0
	var perto := 0.12
	var balanco := 1.0
	var abre: float = float(S.campo) * rapido * rapido
	if mode == "motorista":
		olhar = Vector2(clampf(olhar.x, -120.0, 120.0), clampf(olhar.y, -50.0, 45.0))
		var e: Array = car.anim.eye
		var b := _firme(base.basis, 0.35)
		var g := olhar.x + rad_to_deg(_antecipa) * 0.9 if not tras else 155.0
		var cabeca := Vector3(clampf(_g.x * 0.005, -0.045, 0.045), 0.0, clampf(_g.y * 0.005, -0.05, 0.035))       # a cabeça vai um pouco para fora da curva
		alvo = Transform3D(b * Basis(Vector3.UP, deg_to_rad(g)) * Basis(Vector3.RIGHT, deg_to_rad(olhar.y - 5.0)), car.body.global_transform * car.model.transform * Vector3(e[0], e[1], e[2]) + b * cabeca)
		fov = App.settings.fov + 7.0 * abre
		perto = 0.03
		balanco = 0.5
	elif mode == "capo" or mode == "parachoque":
		var b := _firme(base.basis, 0.45)
		var frente: float = -float(sim.cfg.chassis.get("length", sim.cfg.chassis.wheelbase + 1.6)) * 0.5 - 0.06
		var onde := Vector3(0, 1.22, -0.95 if not tras else 0.6) if mode == "capo" else Vector3(0, 0.52, frente if not tras else -frente)
		alvo = Transform3D(b * Basis(Vector3.UP, deg_to_rad(olhar.x + (180.0 if tras else 0.0)) + _antecipa * 0.6) * Basis(Vector3.RIGHT, deg_to_rad(-olhar.y - (2.0 if mode == "capo" else 0.0))), car.body.global_transform * onde)
		fov = 64.0 + 12.0 * abre
		balanco = 0.7
	elif mode == "roda":
		alvo = base * Transform3D(Basis.IDENTITY, Vector3(-1.75, 0.55, 1.9)).looking_at(Vector3(-0.75, 0.42, -2.2), Vector3.UP)
		fov = 60.0
	else:
		# segue a direção em que o carro anda, não a do bico: derrapagem aparece de lado
		var rumo := sim.yaw
		if v > 4.0 and sim.vx > 0.0:
			rumo += clampf(atan2(sim.vy, sim.vx), -0.7, 0.7) * 0.55
		# mola sem quique: suaviza sem ficar para trás em curva longa
		var w: float = lerpf(13.0, 6.5, float(S.macia)) * lerpf(0.75, 1.15, rapido)
		var erro := wrapf(rumo - _rumo, -PI, PI)
		_rumo_v += (erro * w * w - (_rumo_v - sim.yaw_rate * lerpf(0.55, 0.12, float(S.macia))) * 2.0 * w) * minf(dt, 0.03)
		_rumo = wrapf(_rumo + _rumo_v * minf(dt, 0.03), -PI, PI)
		if absf(erro) > 1.2 or v < 0.5:
			_rumo = lerp_angle(_rumo, rumo, 1.0 - exp(-dt * 5.0)); _rumo_v = 0.0
		_incl = lerpf(_incl, sim.pitch, 1.0 - exp(-dt * lerpf(3.0, 1.6, rapido)))
		var longe := mode == "longe"
		var solto := 0.0 if mode == "volta" else 1.0
		var d := _dist * (1.55 if longe else 1.0) + (0.5 * rapido - clampf(_g.y * -0.055, -0.30, 0.45)) * solto
		olhar.y = clampf(olhar.y, -12.0, 75.0)
		var giro := (_rumo + _antecipa * 0.55 if mode != "volta" else sim.yaw) - PI / 2 + deg_to_rad(olhar.x) + (PI if tras else 0.0)
		var el := deg_to_rad((13.0 if longe else 10.5) - 1.6 * rapido * solto + olhar.y) - (_incl * 0.6 if mode != "volta" else 0.0)
		var foco := base.origin + base.basis.y * 0.98
		var vem := Basis(Vector3.UP, giro) * Vector3(0, sin(el), cos(el))
		# encosta depressa quando aparece uma parede, volta devagar
		var livre := _livre(foco, vem, d)
		_folga = minf(livre, _folga + dt * 3.5) if livre >= _folga else lerpf(_folga, livre, 1.0 - exp(-dt * 22.0))
		d = minf(d, _folga)
		var mira := foco + Vector3(0, 0.12, 0) - Basis(Vector3.UP, giro) * Vector3(sin(_antecipa) * 1.5, 0, 0) * solto
		alvo = Transform3D(Basis.IDENTITY, foco + vem * d).looking_at(mira, Vector3.UP)
		_fov = lerpf(_fov, 56.0 + 20.0 * abre * solto + clampf(_g.y, -4.0, 4.0) * 0.35 * float(S.campo) * solto, 1.0 - exp(-dt * 3.0))
		fov = _fov
	var tr: float = _tranco + _aspero * balanco * 0.55 * float(S.tremor) * 2.0
	if tr > 0.0002:
		alvo.origin += alvo.basis * Vector3(sin(_t * 71.0) * 0.6, cos(_t * 57.0) + 0.5 * sin(_t * 33.0), 0) * tr
	if _troca < 1.0:
		_troca = minf(_troca + dt / TROCA, 1.0)
		var k := smoothstep(0.0, 1.0, _troca)
		alvo = (base * _de).interpolate_with(alvo, k)
		fov = lerpf(_de_fov, fov, k)
	cam.near = perto
	cam.fov = clampf(fov, 35.0, 95.0)
	cam.global_transform = alvo


## Apoio da câmera presa ao carro: acompanha a carroceria, mas segura parte do balanço, como faz o pescoço.
func _firme(b_chao: Basis, k: float) -> Basis:
	return car.body.global_transform.basis.orthonormalized().slerp(b_chao.orthonormalized(), k)


## Encurta a distância quando há parede ou chão entre o carro e a câmera.
func _livre(foco: Vector3, dir: Vector3, d: float) -> float:
	var bom := d
	var k := 1.6
	while k <= d:
		var p := foco + dir * k
		var m: Vector2 = para_mundo.call(p)
		if chao.amostra(m.x, m.y, p.y).x > p.y - 0.25 or _dentro(m, p.y):
			bom = maxf(k - 0.5, 1.4)
			break
		k += 0.6
	return bom


func _dentro(m: Vector2, z: float) -> bool:
	for o in chao.obstaculos(m.x, m.y, 0.3):
		if o[3] <= 0.0 or z > o[6]:
			continue
		var r := m - Vector2(o[0], o[1])
		if absf(r.x * o[4] + r.y * o[5]) < o[2] + 0.25 and absf(-r.x * o[5] + r.y * o[4]) < o[3] + 0.25:
			return true
	return false
