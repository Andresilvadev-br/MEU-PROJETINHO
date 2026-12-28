class_name Marcas
extends Node3D
## O que cada pneu deixa no chão: borracha no asfalto, trilho afundado no solo mole, água e barro levados para a pista.
## Duas filas circulares de tamanho fixo, cada uma num desenho só: a marca mais velha dá lugar à mais nova, nada é criado durante a corrida
## e as marcas continuam no lugar quando o carro vai embora. A fila curta guarda o que seca sozinho.

enum { BORRACHA, TRILHO, AGUA, BARRO }
## solo mole: cor do chão apertado, quanto afunda, quanto a água amolece
const SOLO := {0: [Color(.120, .092, .045), .38, .8], 4: [Color(.21, .105, .058), .58, .5], 6: [Color(.50, .41, .29), .85, -.2], 10: [Color(.070, .046, .030), 1.0, .2], 11: [Color(.215, .165, .125), .40, .1]}
const DURO := [1, 2, 3, 5, 7, 9]
const CURTA := 480
const LARGO := 1.9          ## o trilho leva junto a beirada de terra que o pneu empurra para os lados
var barro := [0.0, 0.0, 0.0, 0.0]           ## barro grudado em cada pneu, 0 a 1
var agua_pneu := [0.0, 0.0, 0.0, 0.0]
var _fila := []                              ## [MultiMeshInstance3D, próxima posição] da longa e da curta
var _mat: ShaderMaterial
var _base := []                              ## ponto do mundo em que a fila começou, para não perder precisão longe da origem
var _ult := [null, null, null, null]
var _dist := [0.0, 0.0, 0.0, 0.0]
var _parado := [0.0, 0.0, 0.0, 0.0]
var _t := 0.0


func monta(quantas: int) -> void:
	for q in _fila: q[0].queue_free()
	_fila.clear()
	if _mat == null:
		_mat = ShaderMaterial.new(); _mat.shader = preload("res://modules/world/desenho/marcas.gdshader"); _mat.render_priority = -1
	_mat.set_shader_parameter("casca", preload("res://modules/render/sujeira/casca.png"))
	# longa, curta, trilhos com relevo e o monte em volta de cada roda
	for n in [quantas, CURTA, maxi(quantas / 3, 300), 4]:
		var p := PlaneMesh.new(); p.size = Vector2(1, 1); p.material = _mat
		if _fila.size() >= 2: p.subdivide_width = 13; p.subdivide_depth = 3
		var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.use_colors = true; mm.use_custom_data = true; mm.mesh = p; mm.instance_count = n; mm.visible_instance_count = 0
		var g := MultiMeshInstance3D.new(); g.multimesh = mm; g.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; g.custom_aabb = AABB(Vector3(-6000, -400, -6000), Vector3(12000, 800, 12000))
		add_child(g); _fila.append([g, 0])
	_ult = [null, null, null, null]


func quantas() -> int: return _fila[0][0].multimesh.instance_count if _fila else 0


## Quanto o pneu está riscando, de 0 a 1.
static func risco(sim: VehicleSim, i: int, agua: float) -> float:
	if sim.fz[i] < 300.0 or not sim.piso[i] in [1, 2, 5, 7, 9] or absf(sim.vx) + absf(sim.w[i]) * 0.3 < 2.0:
		return 0.0
	return clampf((maxf(absf(sim.kappa[i]) * 1.5, absf(sim.alpha[i])) - 0.17) * 3.2, 0.0, 1.0) * (1.0 - agua * 0.9)


## Trilho no solo mole: pressão do pneu (peso pela largura), água no chão e quanto a roda patina.
static func afunda(sim: VehicleSim, i: int, agua: float) -> float:
	var s: Array = SOLO.get(sim.piso[i], [])
	if s.is_empty() or sim.fz[i] < 300.0: return 0.0
	var pressao := clampf(sim.fz[i] / (float(sim.cfg.tire.width_mm) * 17.0), .4, 1.8)
	return clampf(float(s[1]) * pressao * (1.0 + float(s[2]) * agua) + clampf(absf(sim.kappa[i]) - .1, 0.0, .5), 0.0, 1.0)


func _poe(qual: int, a: Vector3, b: Vector3, larg: float, incl: float, tipo: int, cor: Color, forca: float, dist: float, fundo := 0.0) -> void:
	var d := b - a; var l := d.length(); var z := d / l; var e := Vector3.UP.cross(z).normalized(); e = (e + Vector3.UP * incl).normalized(); var u := z.cross(e)
	var f: Array = _fila[qual]; var mm: MultiMesh = f[0].multimesh; var n: int = f[1]
	mm.set_instance_transform(n, Transform3D(Basis(e * larg, u, z * (l + .04)), (a + b) * .5))
	mm.set_instance_color(n, Color(cor, forca)); mm.set_instance_custom_data(n, Color(float(tipo), _t if tipo != TRILHO else fundo, dist, l))
	f[1] = (n + 1) % mm.instance_count
	mm.visible_instance_count = maxi(mm.visible_instance_count, f[1] if f[1] > 0 else mm.instance_count)


func atualiza(sim: VehicleSim, onde: Callable, agua: float, dt: float) -> void:
	_t += dt; _mat.set_shader_parameter("agora", _t)
	if _base.is_empty() or Vector2(sim.mx - _base[0], sim.my - _base[1]).length() > 5000.0:
		_base = [sim.mx, sim.my]; _ult = [null, null, null, null]
		for f in _fila: f[0].multimesh.visible_instance_count = 0; f[1] = 0
		_fila[3][0].multimesh.visible_instance_count = 4
	position = onde.call(_base[0], _base[1], 0.0)
	var cy := cos(sim.yaw); var sy := sin(sim.yaw); var larg := float(sim.cfg.tire.width_mm) * .00094; var v := absf(sim.vx)
	for i in 4:
		var x := sim.mx + sim.px[i] * cy - sim.py[i] * sy - float(_base[0]); var y := sim.my + sim.px[i] * sy + sim.py[i] * cy - float(_base[1])
		var p := Vector3(x, sim.gz[i] + sim.afunda[i] + .014, -y); var piso: int = sim.piso[i]; var ar: bool = sim.fz[i] < 150.0
		var solo: Array = SOLO.get(piso, [])
		if piso == 10 or (piso == 4 and agua > .3): barro[i] = minf(barro[i] + v * dt * .06 * (1.0 if piso == 10 else agua), 1.0)
		if piso == 8: agua_pneu[i] = 1.0; barro[i] = maxf(barro[i] - dt * .8, 0.0)
		if ar or _ult[i] == null:
			_ult[i] = null if ar else p; continue
		var viva: MultiMesh = _fila[3][0].multimesh; var fre := Vector3(cy, 0, -sy)
		if solo and sim.afunda[i] > .025:          # monte de terra em volta da roda enterrada, sempre junto dela
			_fila[3][1] = i; var ic := clampf((sim.gz[i] + sim.afunda[i] - sim.gz[i ^ 1] - sim.afunda[i ^ 1]) / (sim.py[i] - sim.py[i ^ 1]), -.6, .6) * -1.0
			_poe(3, p - fre * .34, p + fre * .34, larg * LARGO * 1.12, ic, TRILHO, solo[0], maxf(afunda(sim, i, agua), .5), float(_dist[i]), sim.afunda[i])
		else: viva.set_instance_transform(i, Transform3D(Basis.from_scale(Vector3.ONE * .0001), p))
		var a: Vector3 = _ult[i]; var l := p.distance_to(a); var rk := risco(sim, i, agua)
		if l > 7.0: _ult[i] = p; continue
		var o := i ^ 1; var incl := clampf((sim.gz[i] + sim.afunda[i] - sim.gz[o] - sim.afunda[o]) / (sim.py[i] - sim.py[o]), -.6, .6) * -1.0          # inclinação de lado do chão, entre as duas rodas do eixo
		# pneu girando no lugar: a borracha se acumula em camadas
		if l < .22:
			_parado[i] = float(_parado[i]) + dt * rk
			if _parado[i] > .16:
				_parado[i] = 0.0; var fr := Vector3(cy, 0, -sy); _poe(0, p - fr * .17, p + fr * .17, larg * randf_range(.95, 1.12), incl, BORRACHA, Color(.012, .012, .013), .30, randf() * 9.0)
			continue
		if l < clampf(v * .035, .30, 1.1) * (.7 if absf(sim.steer) > .2 else 1.0): continue
		var ds := float(_dist[i])
		if solo:
			_poe(2, a, p, larg * LARGO * (1.0 + .25 * clampf(absf(sim.alpha[i]) * 2.0, 0.0, 1.0)), incl, TRILHO, solo[0], afunda(sim, i, agua), ds, sim.afunda[i])
		elif piso in DURO:
			if rk > .05: _poe(0, a, p, larg, incl, BORRACHA, Color(.016, .016, .017), rk * .78, ds)
			if barro[i] > .04: _poe(0, a, p, larg, incl, BARRO, Color(.13, .075, .045), barro[i] * .85, ds)
			if agua_pneu[i] > .05: _poe(1, a, p, larg, incl, AGUA, Color(.02, .02, .022), agua_pneu[i] * .8, ds)
			elif agua > .25 and v > 3.0 and rk < .05: _poe(1, a, p, larg * 1.05, incl, AGUA, Color(.03, .03, .032), .32 * agua, ds)
			barro[i] = maxf(barro[i] - l * (.018 + .03 * agua) * maxf(barro[i], .12), 0.0); agua_pneu[i] = maxf(agua_pneu[i] - l * .03, 0.0)
		_dist[i] = fmod(ds + l, 1024.0); _ult[i] = p
