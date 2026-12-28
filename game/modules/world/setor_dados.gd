class_name SetorDados
extends RefCounted
## Lê um setor do disco e monta os nós dele. Roda inteiro fora da thread principal; quem recebe só pendura na cena.

const PASTA := "res://world/"
static var mats := {}               ## material compartilhado por grupo
static var pecas := {}              ## tipo -> {v: [perto, longe, sombra], lod: {0: Mesh, 1: Mesh}}
static var grades := []             ## malhas de terreno por nível, com saia nas bordas
static var ter_shader: Shader
static var solo := []               ## superfícies do chão em 1024: cor e relevo


static func le(caminho: String) -> Dictionary:
	var f := FileAccess.open(caminho, FileAccess.READ)
	if f == null or f.get_buffer(4).get_string_from_ascii() != "SET1":
		return {}
	var n := f.get_32()
	var cab: Dictionary = JSON.parse_string(f.get_buffer(n).get_string_from_utf8())
	var corpo := f.get_buffer(f.get_length() - f.get_position())
	var b := {}
	for k in cab.b:
		var t: Array = cab.b[k]
		b[k] = corpo.slice(int(t[0]), int(t[0]) + int(t[1])).decompress(int(t[2]), FileAccess.COMPRESSION_DEFLATE)
	cab.b = b
	return cab


static func malha(b: Dictionary, pre: String) -> ArrayMesh:
	var a := []
	a.resize(Mesh.ARRAY_MAX)
	a[Mesh.ARRAY_VERTEX] = b[pre + ".p"].to_vector3_array()
	a[Mesh.ARRAY_NORMAL] = b[pre + ".n"].to_vector3_array()
	a[Mesh.ARRAY_TEX_UV] = b[pre + ".u"].to_vector2_array()
	a[Mesh.ARRAY_TEX_UV2] = b[pre + ".v"].to_vector2_array()
	a[Mesh.ARRAY_COLOR] = b[pre + ".c"].to_color_array()
	a[Mesh.ARRAY_INDEX] = b[pre + ".i"].to_int32_array()
	var m := ArrayMesh.new()
	# camada de textura e distâncias passam de 1: sem compressão de atributos
	m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a)
	return m


static func prepara() -> void:
	if not mats.is_empty():
		return
	var cor: Texture = load(PASTA + "texturas/cor.png")
	var rel: Texture = load(PASTA + "texturas/relevo.png")
	solo = [load(PASTA + "texturas/solo_cor.png"), load(PASTA + "texturas/solo_relevo.png")]
	for g in ["cidade", "via", "tunel", "fios", "agua", "folhas"]:
		var m := ShaderMaterial.new()
		m.shader = load("res://modules/world/desenho/%s.gdshader" % g)
		m.set_shader_parameter("cor", cor)
		m.set_shader_parameter("relevo", rel)
		mats[g] = m
	mats.via.set_shader_parameter("solo_cor", solo[0]); mats.via.set_shader_parameter("solo_relevo", solo[1])
	mats.longe = mats.cidade
	mats.folhas.set_shader_parameter("atlas", load(PASTA + "texturas/folhas.png"))
	ter_shader = load("res://modules/world/desenho/terreno.gdshader")
	var c := le(PASTA + "pecas.set")
	for nome in c.pecas:
		var d: Dictionary = c.pecas[nome]
		var lod := {}
		for q in d.m:
			var k := int(q[0])
			var am := malha(c.b, "%s.%d.%s" % [nome, k, q[1]])
			if not lod.has(k):
				lod[k] = am
			else:
				(lod[k] as ArrayMesh).add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, am.surface_get_arrays(0))
			lod[k].surface_set_material(lod[k].get_surface_count() - 1, mats[q[1]])
		pecas[nome] = {"v": d.v, "lod": lod}
	for passo in [1, 2, 4, 8, 16]:
		grades.append(_grade(passo))


## Grade de 128 x 128 casas com um ponto a cada 'passo'. A borda desce uma saia que tapa a emenda entre níveis.
static func _grade(passo: int) -> ArrayMesh:
	var n := 128 / passo + 1
	var v := PackedVector3Array()
	var ix := PackedInt32Array()
	for j in n:
		for i in n:
			v.append(Vector3(i * passo, 0, j * passo))
	for j in n - 1:
		for i in n - 1:
			var k := j * n + i
			ix.append_array([k, k + n, k + n + 1, k, k + n + 1, k + 1])       # j cresce para o norte, que no jogo é -z
	for lado in 4:
		var base := v.size()
		for i in n:
			var p: Vector3 = [Vector3(i, 0, 0), Vector3(n - 1, 0, i), Vector3(n - 1 - i, 0, n - 1), Vector3(0, 0, n - 1 - i)][lado] * passo
			v.append(p); v.append(p + Vector3(0, -1, 0))
		for i in n - 1:
			var k := base + i * 2
			ix.append_array([k, k + 1, k + 3, k, k + 3, k + 2, k, k + 3, k + 1, k, k + 2, k + 3])
	var a := []
	a.resize(Mesh.ARRAY_MAX)
	a[Mesh.ARRAY_VERTEX] = v
	a[Mesh.ARRAY_INDEX] = ix
	var m := ArrayMesh.new()
	m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a)
	return m


static func _no(m: Mesh, mat: Material, sombra: bool) -> MeshInstance3D:
	var i := MeshInstance3D.new()
	i.mesh = m
	i.material_override = mat
	i.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON if sombra else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	return i


static func _multi(tipo: String, lod: int, buf: PackedFloat32Array, n: int) -> MultiMeshInstance3D:
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.mesh = pecas[tipo].lod[lod]
	mm.instance_count = n
	mm.buffer = buf
	var i := MultiMeshInstance3D.new()
	i.multimesh = mm
	i.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON if lod == 0 and not tipo in ["capim", "defensa_poste", "cana"] else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	return i


## Setor completo: física e desenho de perto.
static func perto(s: Vector2i) -> Dictionary:
	var c := le(PASTA + "setores/p_%d_%d.set" % [s.x, s.y])
	if c.is_empty():
		return {}
	var b: Dictionary = c.b
	var nq := Chao.N * Chao.N
	var bruto: PackedByteArray = b.h
	var af: PackedByteArray = b.af
	var h := PackedFloat32Array(); h.resize(nq)
	var hv := PackedFloat32Array(); hv.resize(nq)
	var h0: float = c.h0
	var he: float = c.he
	var lo := 1.0e9
	var hi := -1.0e9
	for i in nq:
		var z := h0 + bruto.decode_u16(i * 2) * he
		h[i] = z
		hv[i] = z - af[i] * 0.01 if af[i] < 255 else z - 1000.0       # boca de túnel: o desenho abre um furo
		lo = minf(lo, z); hi = maxf(hi, z)
	var ob: PackedFloat32Array = b.ob.to_float32_array() if b.has("ob") else PackedFloat32Array()
	var out := {"h": h, "p": b.piso, "d": b.d.to_float32_array() if b.has("d") else PackedFloat32Array(), "o": ob, "grade": Chao.grade_de(ob),
		"lomb": b.lomb.to_float32_array() if b.has("lomb") else PackedFloat32Array(), "luz": b.luz.to_float32_array() if b.has("luz") else PackedFloat32Array()}
	var raiz := Node3D.new()
	var tm := ShaderMaterial.new()
	tm.shader = ter_shader
	tm.set_shader_parameter("altura", ImageTexture.create_from_image(Image.create_from_data(Chao.N, Chao.N, false, Image.FORMAT_RF, hv.to_byte_array())))
	if b.piso.has(10): tm.set_shader_parameter("mole", ImageTexture.create_from_image(_brejo(b.piso)))
	tm.set_shader_parameter("cobertura", ImageTexture.create_from_image(Image.create_from_data(Chao.N, Chao.N, false, Image.FORMAT_RGBA8, b.cob)))
	tm.set_shader_parameter("solo_cor", solo[0])
	tm.set_shader_parameter("solo_relevo", solo[1])
	var t := _no(grades[0], tm, false)
	t.custom_aabb = AABB(Vector3(0, lo - 4.0, -256), Vector3(256, hi - lo + 5.0, 256))
	raiz.add_child(t)
	out.terreno = t
	out.piso_tx = ImageTexture.create_from_image(Image.create_from_data(256, 256, false, Image.FORMAT_R8, b.piso))
	for g in ["cidade", "via", "tunel", "fios", "agua"]:
		if c.m.has(g):
			var i := _no(malha(b, g), mats[g], g == "cidade" or g == "tunel")
			if g == "fios":
				i.visibility_range_end = 330.0
			raiz.add_child(i)
	for k in c.i:
		var tipo: String = k.get_slice("@", 0)
		var q := int(k.get_slice("@", 1))
		var buf: PackedFloat32Array = b["i." + k].to_float32_array()
		var v: Array = pecas[tipo].v
		var folga := 90.0 if q < 4 else 180.0                         # o alcance é medido do centro do grupo
		var a := _multi(tipo, 0, buf, int(c.i[k]))
		a.visibility_range_end = float(v[0]) + folga
		a.visibility_range_end_margin = 0.0
		raiz.add_child(a)
		if pecas[tipo].lod.has(1):
			var l := _multi(tipo, 1, buf, int(c.i[k]))
			l.visibility_range_begin = float(v[0]) + folga
			raiz.add_child(l)
	out.oc = _oclusor(ob, h)
	out.no = raiz
	return out


## Volumes simples dos prédios, para a placa não desenhar o que está atrás deles. Só a conta: o registro de oclusores da Godot
## não aceita duas tarefas ao mesmo tempo, então quem cria o nó é a thread principal, em oclusor().
static func _oclusor(o: PackedFloat32Array, h: PackedFloat32Array) -> Array:
	var v := PackedVector3Array()
	var ix := PackedInt32Array()
	for i in o.size() / 7:
		var j := i * 7
		if o[j + 3] < 2.0 or o[j + 2] < 2.0:
			continue
		var base := h[clampi(int(o[j + 1] / 2.0), 0, 128) * Chao.N + clampi(int(o[j] / 2.0), 0, 128)]
		var topo := minf(o[j + 6], base + 24.0) - 0.4
		if topo - base < 2.6:
			continue
		var u := Vector2(o[j + 4], o[j + 5]) * (o[j + 2] - 0.15)
		var w := Vector2(-o[j + 5], o[j + 4]) * (o[j + 3] - 0.15)
		var c := Vector2(o[j], o[j + 1])
		var k := v.size()
		for z in [base - 1.0, topo]:
			for p: Vector2 in [c - u - w, c + u - w, c + u + w, c - u + w]:
				v.append(Vector3(p.x, z, -p.y))
		for f in [[0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7], [4, 5, 6, 7]]:
			ix.append_array([k + f[0], k + f[1], k + f[2], k + f[0], k + f[2], k + f[3]])
	return [v, ix]


static func oclusor(d: Array) -> OccluderInstance3D:
	var a := ArrayOccluder3D.new()
	a.set_arrays(d[0], d[1])
	var n := OccluderInstance3D.new()
	n.occluder = a
	return n


## Setor visto de longe: volumes das construções e árvores simples.
static func longe(s: Vector2i) -> Dictionary:
	var c := le(PASTA + "setores/l_%d_%d.set" % [s.x, s.y])
	if c.is_empty():
		return {"no": null}
	var raiz := Node3D.new()
	if c.m.has("longe"):
		raiz.add_child(_no(malha(c.b, "longe"), mats.longe, false))
	for k in c.i:
		raiz.add_child(_multi(k.get_slice("@", 0), 1, c.b["i." + k].to_float32_array(), int(c.i[k])))
	return {"no": raiz}


## Onde o piso é lama, na mesma grade da cobertura.
static func _brejo(p: PackedByteArray) -> Image:
	var o := PackedByteArray(); o.resize(Chao.N * Chao.N); var k := float(Chao.NS) / (Chao.N - 1)
	for y in Chao.N:
		for x in Chao.N:
			if p[mini(int(y * k), Chao.NS - 1) * Chao.NS + mini(int(x * k), Chao.NS - 1)] == 10: o[y * Chao.N + x] = 255
	return Image.create_from_data(Chao.N, Chao.N, false, Image.FORMAT_R8, o)
