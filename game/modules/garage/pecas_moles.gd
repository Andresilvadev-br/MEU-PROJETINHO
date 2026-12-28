class_name PecasMoles
extends RefCounted
## Peças que dobram: a lona da capota marítima, que enrola até a cabine, e a coifa do câmbio, que acompanha a alavanca.
## A malha só é refeita enquanto a peça se mexe; parada, não custa nada.
##
## Capota, no animations.json do carro (medidas do Studio, em metros: x para trás, z para cima):
##   "tonneau": {"node": "tonneau", "pivot": [x, z] do nó, "x0": frente da lona, "x1": ponta de trás, "z": [[x, altura da lona], ...],
##               "queda": {"x": [...], "y": [...], "v": [[...]]} (opcional: o quanto a borda desce para os lados; no rolo a lona volta a ser reta),
##               "r0": raio do miolo do rolo, "th": grossura de cada volta, "time": segundos}
## Coifa: "boot": {"node": "shifter_boot", "pivot": [x, y, z] do nó, "z0": base, "z1": colarinho, "eixo": [x, y, z] em que a alavanca gira}

var no: MeshInstance3D
var d: Dictionary
var _sup := []          ## por superfície: [arrays originais, material]
var _ultimo := -1.0
var _giro := Vector2.INF


static func cria(n: Node, dados: Dictionary) -> PecasMoles:
	if not n is MeshInstance3D or dados.is_empty():
		return null
	var p := PecasMoles.new()
	p.no = n; p.d = dados
	var mats := []
	for i in p.no.mesh.get_surface_count():
		var a := p.no.mesh.surface_get_arrays(i)
		a[Mesh.ARRAY_TANGENT] = null; a[Mesh.ARRAY_CUSTOM0] = null
		p._sup.append(a); mats.append([p.no.get_surface_override_material(i), p.no.mesh.surface_get_material(i)])
	var m := ArrayMesh.new()          # cópia só deste carro: a malha do pacote fica intacta
	for a in p._sup: m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a)
	p.no.mesh = m
	for i in mats.size():
		m.surface_set_material(i, mats[i][1])
		if mats[i][0]: p.no.set_surface_override_material(i, mats[i][0])
	return p


func _refaz(novos: Array) -> void:
	var m := no.mesh as ArrayMesh; var mt := []
	for i in m.get_surface_count(): mt.append([m.surface_get_material(i), no.get_surface_override_material(i)])
	m.clear_surfaces()
	for a in novos: m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a)
	for i in mt.size():
		m.surface_set_material(i, mt[i][0])
		if mt[i][1]: no.set_surface_override_material(i, mt[i][1])


func _alt(x: float) -> float:
	var z: Array = d.z
	if x <= z[0][0]: return z[0][1]
	for i in range(1, z.size()):
		if x <= z[i][0]: return lerpf(z[i - 1][1], z[i][1], (x - z[i - 1][0]) / maxf(z[i][0] - z[i - 1][0], 1e-6))
	return z[-1][1]


## Quanto a lona desce na beirada, em x para trás e y para o lado.
func _queda(q: Dictionary, x: float, y: float) -> float:
	var gx: Array = q.x; var gy: Array = q.y
	var a := clampf((x - gx[0]) / (gx[-1] - gx[0]), 0.0, .9999) * (gx.size() - 1); var b := clampf(absf(y) / gy[-1], 0.0, .9999) * (gy.size() - 1); var i := int(a); var j := int(b)
	return lerpf(lerpf(q.v[i][j], q.v[i][j + 1], b - j), lerpf(q.v[i + 1][j], q.v[i + 1][j + 1], b - j), a - i)


## Raio do rolo inteiro, com a lona toda recolhida.
func raio() -> float:
	return sqrt(d.r0 * d.r0 + (float(d.x1) - float(d.x0)) * float(d.th) / PI)


## 0 = fechada; 1 = enrolada junto da cabine. O que já passou pelo rolo segue uma espiral; o resto continua esticado.
func enrola(t: float) -> void:
	if is_equal_approx(t, _ultimo): return
	_ultimo = t
	if t <= 0.0:
		_refaz(_sup); return
	var r0: float = d.r0; var th: float = d.th; var x1: float = d.x1; var px: float = d.pivot[0]; var pz: float = d.pivot[1]
	var xc := lerpf(x1, float(d.x0) + raio() + 0.012, t)
	var s := x1 - xc
	var rs := sqrt(r0 * r0 + s * th / PI); var zc := _alt(xc) + rs
	var qd: Dictionary = d.get("queda", {})
	const N := 640                      # tabela ao longo da lona: seno, cosseno, raio e altura da base
	var tb := PackedFloat32Array(); tb.resize((N + 1) * 4)
	for i in N + 1:
		var e := s * i / N; var r := sqrt(r0 * r0 + e * th / PI); var f := TAU / th * (rs - r)
		tb[i * 4] = sin(f); tb[i * 4 + 1] = cos(f); tb[i * 4 + 2] = r; tb[i * 4 + 3] = _alt(x1 - e)
	var novos := []; var k := N / maxf(s, 1e-6)
	for a in _sup:
		var b: Array = a.duplicate(); var v: PackedVector3Array = a[Mesh.ARRAY_VERTEX].duplicate(); var n: PackedVector3Array = a[Mesh.ARRAY_NORMAL].duplicate()
		for i in v.size():
			var p := v[i]; var x := p.x + px
			if x <= xc: continue
			var q := clampf((x1 - x) * k, 0.0, N - 0.001); var j := int(q); var u := q - j; j *= 4
			var sn := lerpf(tb[j], tb[j + 4], u); var cs := lerpf(tb[j + 1], tb[j + 5], u)
			var r := lerpf(tb[j + 2], tb[j + 6], u) - (p.y + pz - lerpf(tb[j + 3], tb[j + 7], u))
			if not qd.is_empty(): r -= _queda(qd, x, p.z) * minf((x - xc) * 14.0, 1.0)
			v[i] = Vector3(xc + r * sn - px, zc - r * cs - pz, p.z)
			var m := n[i]; n[i] = Vector3(m.x * cs - m.y * sn, m.x * sn + m.y * cs, m.z)
		b[Mesh.ARRAY_VERTEX] = v; b[Mesh.ARRAY_NORMAL] = n; novos.append(b)
	_refaz(novos)


## Coifa: a base fica presa na moldura e o colarinho vai com a alavanca. giro = [para a frente, para a esquerda], em radianos.
func dobra(giro: Vector2) -> void:
	if giro.distance_to(_giro) < 0.0015: return
	_giro = giro
	var b := Basis(Vector3.RIGHT, giro.y) * Basis(Vector3.BACK, giro.x)
	var o := Vector3(d.pivot[0], d.pivot[2], d.pivot[1]); var e := Vector3(d.eixo[0], d.eixo[2], d.eixo[1]) - o
	var y0: float = float(d.z0) - o.y; var y1: float = float(d.z1) - o.y; var novos := []
	for a in _sup:
		var c: Array = a.duplicate(); var v: PackedVector3Array = a[Mesh.ARRAY_VERTEX].duplicate(); var n: PackedVector3Array = a[Mesh.ARRAY_NORMAL].duplicate()
		for i in v.size():
			var p := v[i]; var w := clampf((p.y - y0) / (y1 - y0), 0.0, 1.0)
			if w <= 0.0: continue
			w = w * w * (3.0 - 2.0 * w)
			v[i] = p + (b * (p - e) + e - p) * w; n[i] = n[i].lerp(b * n[i], w).normalized()
		c[Mesh.ARRAY_VERTEX] = v; c[Mesh.ARRAY_NORMAL] = n; novos.append(c)
	_refaz(novos)
