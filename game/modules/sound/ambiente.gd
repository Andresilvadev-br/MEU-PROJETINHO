class_name AmbienteSom
extends RefCounted
## Projetinho Som — onde o carro está, para o ouvido. Procura paredes, pontes e tetos em volta e devolve ecos no lugar certo; quanto mais fechado, mais a sala soa.
## Implementação própria: um raio por quadro nos obstáculos que a física já usa, sem colisor extra.

const RAIOS := 8
const LONGE := 42.0
## sala: tamanho 0..1, abafamento, mistura, corte de grave
const SALAS := {"aberto": [0.25, 0.85, 0.0, 0.4], "rua": [0.42, 0.55, 0.10, 0.30], "tunel": [0.88, 0.22, 0.34, 0.12], "oficina": [0.55, 0.60, 0.13, 0.25], "garagem": [0.70, 0.35, 0.24, 0.18]}
var rig: SoundRig
var chao: Chao
var para_jogo: Callable
var _d := PackedFloat32Array()          ## distância da parede em cada direção, LONGE = nada
var _alt := PackedFloat32Array()
var _i := 0
var _teto := 0.0                        ## 0 céu aberto, 1 laje em cima
var fechado := 0.0
var _obs := []
var _sala := [0.25, 0.85, 0.0, 0.4]


func _init(r: SoundRig, c: Chao = null, pj := Callable()) -> void:
	rig = r; chao = c; para_jogo = pj
	_d.resize(RAIOS); _d.fill(LONGE); _alt.resize(RAIOS)


## Rua: chamada a cada quadro.
func rua(sim: VehicleSim, dt: float) -> void:
	if rig.ecos.is_empty() and rig.qualidade < 1:
		return
	if _i == 0:
		_obs = chao.obstaculos(sim.mx, sim.my, LONGE).filter(func(o): return o[3] > 0.0 and maxf(o[2], o[3]) > 1.5 and o[6] > sim.heave + 1.2)
		if _obs.size() > 60: _obs = _obs.slice(0, 60)
		var acima := chao.amostra(sim.mx, sim.my, 1.0e6).x - sim.heave
		_teto = 1.0 if acima > 3.0 and (acima < 14.0 or chao.em_tunel(sim.mx, sim.my, sim.heave)) else 0.0
	var a := sim.yaw + TAU * _i / RAIOS + 0.2
	var r := _raio(sim.mx, sim.my, Vector2(cos(a), sin(a)))
	_d[_i] = r.x; _alt[_i] = r.y
	_i = (_i + 1) % RAIOS
	var f := 0.0
	for x in _d: f += clampf(1.0 - x / LONGE, 0.0, 1.0) / RAIOS
	fechado = lerpf(fechado, f, 1.0 - exp(-dt * 2.5))
	# as paredes mais perto falam mais alto; uma por fonte de eco, em setores diferentes
	var ordem := range(RAIOS); ordem.sort_custom(func(p, q): return _d[p] < _d[q])
	var l := []; var usados := []
	for k: int in ordem:
		if _d[k] >= LONGE or l.size() >= rig.ecos.size(): break
		if usados.any(func(u): return absi(wrapi(k - u, -4, 4)) < 2): continue
		usados.append(k)
		var an := sim.yaw + TAU * k / RAIOS + 0.2; var w: Vector3 = para_jogo.call(sim.mx + cos(an) * _d[k], sim.my + sin(an) * _d[k], sim.heave + 1.4)
		l.append([w, 2.0 * _d[k], clampf(3.2 / (_d[k] + 2.5), 0.0, 0.75) * clampf(_alt[k] / 3.0, 0.4, 1.0), lerpf(5200.0, 2200.0, _d[k] / LONGE)])
	if _teto > 0.5 and l.size() < rig.ecos.size():
		l.append([para_jogo.call(sim.mx, sim.my, sim.heave + 5.0), 10.0, 0.6, 4200.0])
	rig.paredes(l)
	var alvo: Array = SALAS.aberto.duplicate()
	for i in 4: alvo[i] = lerpf(lerpf(alvo[i], SALAS.rua[i], clampf(fechado * 2.4, 0.0, 1.0)), SALAS.tunel[i], _teto)
	_aplica(alvo, dt)


## Lugar fixo com paredes conhecidas: caixa em metros no mundo do jogo.
func sala(nome: String, caixa: AABB, carro: Vector3, dt: float) -> void:
	var l := []
	var c := caixa.position; var f := caixa.end; var p := carro + Vector3(0, 0.6, 0)
	for w: Vector3 in [Vector3(c.x, p.y, p.z), Vector3(f.x, p.y, p.z), Vector3(p.x, p.y, c.z), Vector3(p.x, p.y, f.z)]:
		var d := p.distance_to(w); l.append([w, 2.0 * d, clampf(2.4 / (d + 2.5), 0.0, 0.6), 3800.0])
	rig.paredes(l); _aplica(SALAS[nome], dt)


## Raio contra as caixas: distância e altura do topo sobre o carro.
func _raio(x: float, y: float, dir: Vector2) -> Vector2:
	var bom := LONGE; var alt := 0.0
	for o in _obs:
		var r := Vector2(x - o[0], y - o[1]); var u := Vector2(o[4], o[5]); var v := Vector2(-o[5], o[4])
		var t0 := 0.0; var t1 := bom; var ok := true
		for e in 2:
			var q := r.dot(u if e == 0 else v); var s := dir.dot(u if e == 0 else v); var h: float = o[2] if e == 0 else o[3]
			if absf(s) < 1e-5:
				if absf(q) > h: ok = false; break
				continue
			var a := (-h - q) / s; var b := (h - q) / s
			t0 = maxf(t0, minf(a, b)); t1 = minf(t1, maxf(a, b))
			if t0 > t1: ok = false; break
		if ok and t0 > 0.5 and t0 < bom:
			bom = t0; alt = 4.0
	return Vector2(bom, alt)


func _aplica(alvo: Array, dt: float) -> void:
	var b := AudioServer.get_bus_index(&"Motor")
	if b < 0 or AudioServer.get_bus_effect_count(b) == 0: return
	var rv := AudioServer.get_bus_effect(b, 0) as AudioEffectReverb
	if rv == null: return
	var k := 1.0 - exp(-dt * 2.0); var fora := lerpf(1.0, 0.35 + 0.5 * rig.janela, rig.cabin)
	for i in 4: _sala[i] = lerpf(_sala[i], alvo[i] * (fora if i == 2 else 1.0), k)
	rv.room_size = _sala[0]; rv.damping = _sala[1]; rv.wet = _sala[2]; rv.hipass = _sala[3]
