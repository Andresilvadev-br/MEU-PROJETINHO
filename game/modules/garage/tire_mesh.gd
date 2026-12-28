class_name TireMesh
extends RefCounted
## Projetinho Wheel Studio no jogo: monta o pneu a partir da medida, bloco a bloco. Eixo em z, lado de fora para z positivo.
## O desenho da banda vem de res://parts/tires/desenhos.json, o mesmo arquivo do gerador em Python (studio/geometry/pneu.py).

const SEG := 160
## índice de carga e velocidade usual de cada medida; sem registro, a inscrição sai só com a medida
const INDICE := {"195/60 R16": "89H", "205/55 R16": "91V", "205/60 R16": "92H", "215/55 R16": "93V", "215/60 R16": "95H", "205/50 R17": "93W", "205/55 R17": "95V", "215/50 R17": "91V", "225/45 R17": "94W", "225/50 R17": "98V", "225/60 R17": "99V",
	"215/45 R18": "93W", "225/40 R18": "92W", "225/45 R18": "95W", "225/55 R18": "98V", "235/45 R18": "98W", "235/50 R18": "97V", "245/45 R18": "100W", "225/35 R19": "88W", "225/40 R19": "93W", "235/40 R19": "96W", "235/45 R19": "95W", "235/50 R19": "99V", "245/45 R19": "102W", "255/40 R20": "101W"}
static var _cache := {}
static var _des := {}
static var _abc := {}
const RELEVO := .0012                   ## altura das inscrições

var _v := PackedVector3Array()
var _n := PackedVector3Array()
var _u := PackedVector2Array()
var _i := PackedInt32Array()
var _cs := PackedFloat32Array()
var _sn := PackedFloat32Array()
var rr := 0.0
var R := 0.0
var T := 0.0


static func desenho(nome: String) -> Dictionary:
	if _des.is_empty():
		_des = JSON.parse_string(FileAccess.get_file_as_string("res://parts/tires/desenhos.json"))
	return _des.get(nome, _des.touring)


## Pneu completo: perto com blocos e inscrições, longe só com os canais, e uma casca simples para a sombra.
static func node(largura: float, perfil: float, aro: float, tala: float, linha: Dictionary, mat: Material) -> Node3D:
	var tread: String = linha.get("tread", "touring")
	var out := Node3D.new()
	var key := "%d/%d/%d/%.1f/%s" % [largura, perfil, aro, tala, tread]
	if not _cache.has(key):
		var c := PackedStringArray(["%d/%d R%d" % [largura, perfil, aro]])
		var nomes := [String(linha.get("brand", "ASFALTO")).to_upper(), String(linha.get("name", "")).to_upper(), c[0] + " " + INDICE.get(c[0], "")]
		_cache[key] = [build(largura, perfil, aro, tread, tala), build(largura, perfil, aro, tread, tala, 1), build(largura, perfil, aro, tread, tala, 2), _letras(largura, perfil, aro, tala, nomes)]
	var ms: Array = _cache[key]
	for i in 4:
		var m := MeshInstance3D.new()
		m.mesh = ms[i]
		m.material_override = mat
		m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY if i == 2 else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		if i == 0:
			m.visibility_range_end = 9.0
		elif i == 1:
			m.visibility_range_begin = 9.0
		elif i == 3:
			m.visibility_range_end = 7.0
		out.add_child(m)
	out.set_meta("pneu", true)
	out.rotation.y = PI                       # no jogo o lado de fora da roda é -z
	return out


## Massa do pneu pela borracha de cada parte: [banda, laterais, talões] em kg.
static func massas(largura: float, perfil: float, aro: float) -> Array:
	var r0 := aro * 0.0127
	var r1 := r0 + largura * perfil * 1e-5
	return [TAU * r1 * largura * 0.001 * 0.0105 * 1150.0, PI * (r1 * r1 - r0 * r0) * 2.0 * 0.0075 * 1150.0, 0.9 * aro / 17.0]


static func massa(largura: float, perfil: float, aro: float) -> float:
	var m := massas(largura, perfil, aro)
	return m[0] + m[1] + m[2]


## nivel 0: tudo; 1: sem blocos; 2: casca lisa (sombra).
static func build(largura: float, perfil: float, aro: float, tread := "touring", tala := 0.0, nivel := 0) -> ArrayMesh:
	var b := TireMesh.new()
	if tala <= 0.0:
		tala = snappedf(largura * 0.82 / 25.4, 0.5)
	var seg: int = [SEG, 72, 48][nivel]
	b._perfil_base(largura, perfil, aro)
	var lado := b._perfil(largura, tala)
	for sg in [1.0, -1.0]:
		b._torno(lado, sg, seg)
	var d := desenho(tread)
	if nivel == 2:
		b._torno([[b._coroa(b.T), b.T], [b._coroa(b.T * .8), b.T * .8], [b._coroa(0), 0.0], [b._coroa(b.T * .8), -b.T * .8], [b._coroa(b.T), -b.T]], 1.0, seg, 1.0)
	else:
		b._banda(d, nivel)
	var a := []
	a.resize(Mesh.ARRAY_MAX)
	a[Mesh.ARRAY_VERTEX] = b._v
	a[Mesh.ARRAY_NORMAL] = b._n
	a[Mesh.ARRAY_TEX_UV] = b._u
	a[Mesh.ARRAY_INDEX] = b._i
	var m := ArrayMesh.new()
	m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a)
	m.surface_set_name(0, "rubber")
	return m


func _perfil_base(largura: float, perfil: float, aro: float) -> void:
	rr = aro * 0.0127
	R = rr + largura * perfil * 1e-5
	T = largura * 0.00047


## Meia largura da lateral em t (0 no assento do talão, 1 na banda).
static func _flanco(t: float, S: float, yb: float, Tt: float) -> float:
	return S - (S - yb - .006) * pow(clampf((.46 - t) / .30, 0, 1), 2.0) - (S - Tt * .985) * pow(clampf((t - .56) / .40, 0, 1), 2.2)


func _perfil(largura: float, tala: float) -> Array:
	var H := R - rr
	var b := tala * 0.0127
	var S := maxf(largura * .000515, b + .006)
	var yb := b + .0004
	var q := [[rr + .0125, yb], [rr + .0185, yb + .0040], [rr + .0205, yb + .0062], [rr + .0225, yb + .0060]]
	var r1 := _coroa(T)
	for t: float in [.24, .27, .285, .30, .315, .33, .40, .47, .54, .61, .68, .75, .81, .86]:
		if rr + H * t > rr + .0230 and rr + H * t < r1 - .0080:      # pneu de perfil baixo: a lateral para antes do ombro
			q.append([rr + H * t, _flanco(t, S, yb, T) + (.0011 if t == .285 or t == .30 else 0.0)])
	q.append_array([[r1 - .0065, T * 1.002 + .0012], [r1 - .0022, T * 1.002 + .0004], [r1, T]])
	return q


func _coroa(y: float) -> float:
	var u := absf(y) / T
	return R - .0016 * u * u - .0090 * pow(clampf((u - .80) / .20, 0, 1), 2.4)


## Superfície de revolução com normais do próprio perfil.
func _torno(p: Array, sg: float, seg: int, zona := 0.0) -> void:
	var o := _v.size()
	var np := p.size()
	for i in np:
		var a: Array = p[maxi(i - 1, 0)]
		var b: Array = p[mini(i + 1, np - 1)]
		var nn := Vector2(b[1] - a[1], -(b[0] - a[0])).normalized() * -1.0       # (raio, y): para fora do pneu
		if zona > 0.5:
			nn = Vector2(absf(nn.x), nn.y * signf(nn.x) if nn.x != 0.0 else 0.0)
		elif nn.y < 0.0:
			nn = -nn
		for k in seg + 1:
			var an := TAU * k / seg
			var c := cos(an)
			var s := sin(an)
			_v.append(Vector3(p[i][0] * c, p[i][0] * s, p[i][1] * sg))
			_n.append(Vector3(nn.x * c, nn.x * s, nn.y * sg).normalized())
			_u.append(Vector2(float(k) / seg, zona + (p[i][0] - rr) / (R - rr) * .999))
	var w := seg + 1
	for i in np - 1:
		for k in seg:
			var a := o + i * w + k
			if sg < 0.0:
				_i.append_array([a, a + w, a + 1, a + 1, a + w, a + w + 1])
			else:
				_i.append_array([a, a + 1, a + w, a + 1, a + w + 1, a + w])


func _pt(y: float, dp: float, a: float) -> Vector3:
	var r := _coroa(y) - dp
	return Vector3(r * cos(a), r * sin(a), y)


## Quadrilátero repetido em todos os passos da banda. n vazio = normal do próprio plano.
func _quad(q: Array, n: int, P: float, topo: bool, fundo := 0.0) -> void:
	var nn := []
	if topo:
		for x: Vector3 in q:
			var e := .0008
			var sl := (_coroa(x.z + e) - _coroa(x.z - e)) / (2.0 * e)
			nn.append(Vector3(x.x, x.y, 0).normalized() + Vector3(0, 0, -sl))
	else:
		var f: Vector3 = (q[2] - q[0]).cross(q[1] - q[0]).normalized()
		nn = [f, f, f, f]
	for j in 4:
		nn[j] = nn[j].normalized()
	for k in n:
		var c := _cs[k]
		var s := _sn[k]
		var o := _v.size()
		for j in 4:
			var a: Vector3 = q[j]
			var b: Vector3 = nn[j]
			_v.append(Vector3(a.x * c - a.y * s, a.x * s + a.y * c, a.z))
			_n.append(Vector3(b.x * c - b.y * s, b.x * s + b.y * c, b.z))
			_u.append(Vector2(fundo, 1.5))
		_i.append_array([o, o + 1, o + 2, o, o + 2, o + 3])


func _giro(n: int, P: float) -> void:
	_cs.resize(n)
	_sn.resize(n)
	for k in n:
		_cs[k] = cos(k * P)
		_sn[k] = sin(k * P)


func _banda(d: Dictionary, nivel: int) -> void:
	var n := int(d.passos)
	var P := TAU / n
	var prof: float = d.prof
	_giro(n, P)
	var cortes := [[-1.0, -1.0]]
	for s: Array in d.sulcos:
		cortes.append([s[0] - s[1] * .5, s[0] + s[1] * .5])
	cortes.append([1.0, 1.0])
	var m := 3 if nivel == 0 else 1
	for j in range(1, cortes.size() - 1):            # canais em volta do pneu: paredes e fundo
		var y0: float = cortes[j][0] * T
		var y1: float = cortes[j][1] * T
		var q := .0012
		for z: Array in [[y0, 0.0, y0 + q, prof], [y0 + q, prof, y1 - q, prof], [y1 - q, prof, y1, 0.0]]:
			for i in m:
				var a := P * i / m
				var b := P * (i + 1) / m
				_quad([_pt(z[0], z[1], a), _pt(z[2], z[3], a), _pt(z[2], z[3], b), _pt(z[0], z[1], b)], n, P, z[1] == z[3], 1.0)
	var ult: int = d.costelas.size() - 1
	for j in d.costelas.size():
		var c: Dictionary = d.costelas[j]
		var y0: float = cortes[j][1] * T
		var y1: float = cortes[j + 1][0] * T
		var ny := int(c.get("ny", 4))
		var ys := []
		var ds := []
		for k in ny + 1:
			var t := float(k) / ny
			ys.append(lerpf(y0, y1, t))
			ds.append((float(c.get("fase", 0.0)) + float(c.get("incl", 0.0)) * t + float(c.get("arco", 0.0)) * sin(PI * t)) * P)
		var xs := [0.0]
		var dep := []
		if nivel == 0:
			for s: Array in c.cortes:
				xs.append_array([s[0] - s[1] * .5, s[0] + s[1] * .5])
				dep.append_array([null, s])
		xs.append(1.0)
		dep.append(null)
		var D := []                                   # profundidade [linha][coluna]
		for k in ny:
			var lin := []
			for s: Variant in dep:
				var t := (k + .5) / ny
				lin.append(float(s[2]) if s != null and t >= s[3][0] - 1e-6 and t <= s[3][1] + 1e-6 else 0.0)
			D.append(lin)
		for i in dep.size():
			var sub := maxi(1, roundi((xs[i + 1] - xs[i]) * P * R / .016))
			for k in ny:
				var dp: float = D[k][i]
				var fu := 1.0 if dp > 0.0 else 0.0
				for u in sub:
					var xa := lerpf(xs[i], xs[i + 1], float(u) / sub) * P
					var xb := lerpf(xs[i], xs[i + 1], float(u + 1) / sub) * P
					_quad([_pt(ys[k], dp, xa + ds[k]), _pt(ys[k + 1], dp, xa + ds[k + 1]), _pt(ys[k + 1], dp, xb + ds[k + 1]), _pt(ys[k], dp, xb + ds[k])], n, P, true, fu)
					if dp > 0.0:
						var va: float = D[k - 1][i] if k > 0 else (0.0 if j == 0 else dp)
						var vb: float = D[k + 1][i] if k < ny - 1 else (0.0 if j == ult else dp)
						if va < dp:
							_quad([_pt(ys[k], va, xa + ds[k]), _pt(ys[k], dp, xa + ds[k]), _pt(ys[k], dp, xb + ds[k]), _pt(ys[k], va, xb + ds[k])], n, P, false, 1.0)
						if vb < dp:
							_quad([_pt(ys[k + 1], vb, xa + ds[k + 1]), _pt(ys[k + 1], vb, xb + ds[k + 1]), _pt(ys[k + 1], dp, xb + ds[k + 1]), _pt(ys[k + 1], dp, xa + ds[k + 1])], n, P, false, 1.0)
				var ant: float = D[k][i - 1] if i > 0 else D[k][-1]
				if absf(ant - dp) > 1e-6:
					var x: float = xs[i] * P
					_quad([_pt(ys[k], ant, x + ds[k]), _pt(ys[k + 1], ant, x + ds[k + 1]), _pt(ys[k + 1], dp, x + ds[k + 1]), _pt(ys[k], dp, x + ds[k])], n, P, false, 1.0)


static func g_de(ch: String) -> Dictionary:
	if _abc.is_empty():
		_abc = JSON.parse_string(FileAccess.get_file_as_string("res://parts/tires/letras.json"))
	return _abc.get(ch, _abc[" "])


## Inscrições em relevo, acompanhando a curva da lateral.
static func _letras(largura: float, perfil: float, aro: float, tala: float, nomes: Array) -> ArrayMesh:
	var b := TireMesh.new()
	b._perfil_base(largura, perfil, aro)
	var H := b.R - b.rr
	var ytala := tala * 0.0127
	var S := maxf(largura * .000515, ytala + .006)
	var fl := func(r: float) -> float: return _flanco((r - b.rr) / H, S, ytala + .0004, b.T)
	var g := H * .21                                  # altura da marca
	var rm := b.rr + H * .57
	var itens := [[nomes[0], PI * .5, g, rm], [nomes[0], -PI * .5, g, rm], [nomes[2], 0.0, g * .60, rm + g * .20], [nomes[2], PI, g * .60, rm + g * .20], [nomes[1], PI * .5 - 1.02, g * .52, rm], [nomes[1], -PI * .5 - 1.02, g * .52, rm],
		["RADIAL  TUBELESS", 0.0, g * .24, rm - g * .42], ["MAX PRESS 350 kPa (51 PSI)", PI, g * .24, rm - g * .42], ["DOT  PRJT  ASF  5126", -PI * .5 + 1.02, g * .28, rm + g * .16], ["FABRICADO NO BRASIL", -PI * .5 + 1.02, g * .22, rm - g * .30], ["TREADWEAR 400  TRACTION A  TEMPERATURE A", PI * .5 + 1.02, g * .22, rm]]
	for it: Array in itens:
		if String(it[0]).strip_edges() == "":
			continue
		var h: float = it[2]                          # altura da letra
		var larg := 0.0
		for ch: String in it[0]:
			larg += g_de(ch).a * h
		var x0 := -larg * 0.5
		for ch: String in it[0]:
			var q: Dictionary = g_de(ch)
			for k in q.v.size() / 3:
				var px: float = x0 + q.v[k * 3] * h
				var r: float = it[3] + (q.v[k * 3 + 1] - 0.5) * h
				var an: float = it[1] - px / it[3]
				var c := cos(an)
				var s := sin(an)
				b._i.append(b._v.size())
				b._v.append(Vector3(r * c, r * s, fl.call(r) + q.v[k * 3 + 2] * RELEVO - .0002))
				var nx: float = q.n[k * 3]
				var ny: float = q.n[k * 3 + 1]
				b._n.append(Vector3(nx * s + ny * c, -nx * c + ny * s, q.n[k * 3 + 2]).normalized())
				b._u.append(Vector2(0, 3.0))
			x0 += q.a * h
	if b._i.size() > 2:                                   # face da frente virada para fora, seja qual for a ordem de origem
		var f := (b._v[b._i[2]] - b._v[b._i[0]]).cross(b._v[b._i[1]] - b._v[b._i[0]])
		if f.dot(b._n[b._i[0]]) < 0.0:
			for k in range(0, b._i.size(), 3):
				var t := b._i[k + 1]
				b._i[k + 1] = b._i[k + 2]
				b._i[k + 2] = t
	var ar := []
	ar.resize(Mesh.ARRAY_MAX)
	ar[Mesh.ARRAY_VERTEX] = b._v
	ar[Mesh.ARRAY_NORMAL] = b._n
	ar[Mesh.ARRAY_TEX_UV] = b._u
	ar[Mesh.ARRAY_INDEX] = b._i
	var m := ArrayMesh.new()
	if not b._v.is_empty():
		m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, ar)
	return m
