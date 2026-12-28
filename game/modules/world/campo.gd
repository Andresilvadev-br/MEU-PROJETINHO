class_name Campo
extends Node3D
## O que o campo tem de vivo: capim em volta do carro e aerogeradores girando na serra. Não guarda estado nem pesa na carga dos setores.

const LADO := 32.0
const NIVEIS := {"baixo": [0.0, 0], "medio": [38.0, 900], "alto": [58.0, 1500], "ultra": [85.0, 2100]}      ## alcance em m, moitas por bloco
var fluxo: FluxoMundo
var alcance := 58.0
var _moitas: ArrayMesh
var _blocos := {}               ## Vector2i do bloco no mundo -> nó
var _livres := []
var _mats := {}                 ## setor -> material
var _torres := []


func prepara(f: FluxoMundo, q: String) -> void:
	fluxo = f
	qualidade(q)
	_eolicas()


func qualidade(q: String) -> void:
	var n: Array = NIVEIS[q]
	alcance = n[0]
	RenderingServer.global_shader_parameter_set("grama_alcance", maxf(alcance, 0.1))
	for k in _blocos:
		_blocos[k].queue_free()
	for b in _livres:
		b.queue_free()
	_blocos.clear(); _livres.clear()
	_moitas = _malha(int(n[1])) if n[1] > 0 else null


## Um bloco de 32 m inteiro numa malha só: cada moita guarda onde nasce (UV2) e as folhas são triângulos soltos, sem transparência.
func _malha(n: int) -> ArrayMesh:
	var r := RandomNumberGenerator.new(); r.seed = 932
	var v := PackedVector3Array(); var u := PackedVector2Array(); var w := PackedVector2Array()
	for i in n:
		var p := Vector2(r.randf(), r.randf()) * LADO
		for f in 6:
			var a := r.randf() * TAU; var c := Vector3(cos(a), 0, sin(a)); var l := Vector3(-c.z, 0, c.x) * r.randf_range(.016, .030)
			var o := c * r.randf_range(.02, .20); var alt := r.randf_range(.55, 1.0); var pt := o + c * r.randf_range(.08, .30) + Vector3(0, alt, 0)
			for q in [[o - l, 0.0], [o + l, 0.0], [pt, 1.0]]:
				v.append(q[0]); u.append(Vector2(0, q[1])); w.append(p)
	var a := []; a.resize(Mesh.ARRAY_MAX)
	a[Mesh.ARRAY_VERTEX] = v; a[Mesh.ARRAY_TEX_UV] = u; a[Mesh.ARRAY_TEX_UV2] = w
	var m := ArrayMesh.new()
	m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a)
	return m


func _material(s: Vector2i) -> ShaderMaterial:
	var d: Dictionary = fluxo.perto[s]
	if not d.has("grama"):
		var t: ShaderMaterial = d.terreno.material_override
		var m := ShaderMaterial.new()
		m.shader = load("res://modules/world/desenho/grama.gdshader")
		for k in ["altura", "cobertura", "solo_cor"]:
			m.set_shader_parameter(k, t.get_shader_parameter(k))
		m.set_shader_parameter("piso", d.piso_tx)
		d.grama = m
	return d.grama


func atualiza(p: Vector2) -> void:
	if _moitas == null:
		return
	var c := Vector2i((p / LADO).floor()); var n := int(ceilf(alcance / LADO)) + 1; var usa := {}
	for dy in range(-n, n + 1):
		for dx in range(-n, n + 1):
			var b := c + Vector2i(dx, dy); var o := Vector2(b) * LADO
			var q := Vector2(clampf(p.x, o.x, o.x + LADO), clampf(p.y, o.y, o.y + LADO))
			if q.distance_to(p) < alcance:
				usa[b] = true
	for b in _blocos.keys():
		if not usa.has(b) or not fluxo.perto.has(_setor(b)):
			_blocos[b].visible = false; _livres.append(_blocos[b]); _blocos.erase(b)
	for b in usa:
		var s := _setor(b)
		if not fluxo.perto.has(s):
			continue
		if not _blocos.has(b):
			var i: MeshInstance3D
			if _livres.is_empty():
				i = MeshInstance3D.new(); i.mesh = _moitas; i.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; add_child(i)
			else:
				i = _livres.pop_back()
			var h: PackedFloat32Array = fluxo.perto[s].h; var lo := 1e9; var hi := -1e9; var x0 := posmod(b.x, 8) * 16; var y0 := posmod(b.y, 8) * 16
			for y in range(y0, y0 + 17, 4):
				for x in range(x0, x0 + 17, 4):
					var z := h[y * Chao.N + x]; lo = minf(lo, z); hi = maxf(hi, z)
			i.custom_aabb = AABB(Vector3(-1, lo - 4.0, -LADO - 1), Vector3(LADO + 2, hi - lo + 9.0, LADO + 2))
			i.material_override = _material(s)
			i.set_instance_shader_parameter("bloco", Vector2(posmod(b.x, 8), posmod(b.y, 8)) * LADO)
			i.visible = true
			_blocos[b] = i
	reposiciona()


func _setor(b: Vector2i) -> Vector2i:
	return Vector2i(floori(b.x / 8.0), floori(b.y / 8.0))


func reposiciona() -> void:
	for b in _blocos:
		_blocos[b].position = fluxo.para_jogo(b.x * LADO, b.y * LADO, 0.0)
	for t in _torres:
		var c: Array = t.get_meta("onde")
		t.position = fluxo.para_jogo(c[0], c[1], c[2])


func _eolicas() -> void:
	var lista: Array = fluxo.regiao.get("eolicas", [])
	if lista.is_empty():
		return
	var st := SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var pinta := func(v: Vector3, n: Vector3, gira: float, luz: float) -> void:
		st.set_normal(n); st.set_uv2(Vector2(gira, luz)); st.add_vertex(v)
	var tubo := func(a: Vector3, b: Vector3, ra: float, rb: float, lados: int, gira: float, luz: float) -> void:
		var e := (b - a).normalized(); var x := e.cross(Vector3.UP if absf(e.y) < .9 else Vector3.RIGHT).normalized(); var y := e.cross(x)
		for i in lados:
			var q0 := TAU * i / lados; var q1 := TAU * (i + 1) / lados; var n0 := x * cos(q0) + y * sin(q0); var n1 := x * cos(q1) + y * sin(q1)
			for k in [[a + n0 * ra, n0], [b + n1 * rb, n1], [a + n1 * ra, n1], [a + n0 * ra, n0], [b + n0 * rb, n0], [b + n1 * rb, n1]]:
				pinta.call(k[0], k[1], gira, luz)
	# a origem é o eixo do rotor: a torre desce 62 m e as pás giram em volta de zero
	tubo.call(Vector3(0, -64, -4.2), Vector3(0, -1.2, -4.2), 2.0, 1.15, 14, 0.0, 0.0)
	tubo.call(Vector3(0, 0, -8.0), Vector3(0, 0, -1.4), 1.5, 1.7, 10, 0.0, 0.0)
	tubo.call(Vector3(0, 0, -1.4), Vector3(0, 0, 1.2), 1.45, .25, 10, 1.0, 0.0)
	tubo.call(Vector3(0, 1.5, -6.0), Vector3(0, 2.1, -6.0), .35, .30, 6, 0.0, 1.0)
	for i in 3:
		var a := TAU * i / 3.0; var d := Vector3(cos(a), sin(a), 0); var l := Vector3(-d.y, d.x, 0)
		var ant := []
		for k in 7:
			var t := k / 6.0; var c := (1.0 if k == 0 else 2.6 * (1.0 - t * .82)) * .5; var g := lerpf(.9, .05, t); var w := l * cos(g) + Vector3(0, 0, 1) * sin(g)
			var at := [d * (1.2 + 27.0 * t) - w * c * .4, d * (1.2 + 27.0 * t) + w * c * 1.4]
			if k > 0:
				var n := w.cross(d).normalized()
				for q in [ant[0], at[0], at[1], ant[0], at[1], ant[1]]:
					pinta.call(q, n, 1.0, 0.0)
			ant = at
	var m := st.commit(); var mat := ShaderMaterial.new(); mat.shader = load("res://modules/world/desenho/helice.gdshader")
	for e in lista:
		var i := MeshInstance3D.new(); i.mesh = m; i.material_override = mat; i.custom_aabb = AABB(Vector3(-30, -66, -10), Vector3(60, 96, 14))
		i.rotation.y = .9 + .15 * sin(e[0]); i.set_meta("onde", [e[0], e[1], e[2] + 62.0]); add_child(i); _torres.append(i)
	reposiciona()
