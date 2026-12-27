class_name PistaTeste
extends Rua
## Pista reta de medição do laboratório: não carrega cidade nenhuma. Usa só as texturas e as árvores do mundo.

const COMP := 3200.0
const MEIA := 8.0
var crono := Cronometro.new()


class Plano extends Chao:
	func amostra(x: float, y: float, _z: float) -> Vector2:
		var pista := absf(y) < MEIA and x > -120.0 and x < COMP + 60.0
		return Vector2(0.0, 1.0 if pista else 0.0)

	func obstaculos(x: float, y: float, raio: float) -> Array:
		var o := []
		for l in [-13.0, 13.0]:
			if absf(y - l) < raio + 1.0:
				o.append([x, l, 40.0, 0.15, 1.0, 0.0, 0.8])
		for f in [-118.0, COMP + 58.0]:
			if absf(x - f) < raio + 1.0:
				o.append([f, y, 0.4, 20.0, 1.0, 0.0, 1.0])
		return o


func _titulo() -> String:
	return "Preparando a pista de testes…"


func _monta_chao() -> void:
	chao = Plano.new()
	SetorDados.prepara()
	ceu.corre = false
	ceu.salta(9.5, "limpo")
	_desenha()
	crono.marca.connect(_marcou)


func _largada() -> Array:
	return [0.0, -2.4, 0.0]


func _marcou(nome: String, v: float) -> void:
	var t: Dictionary = s.state.get_or_add("tempos", {})
	if nome == "v400":
		return
	var rec: bool = not t.has(nome) or v < float(t[nome])
	if rec:
		t[nome] = v; App.mark_dirty()
	hud.toast("%s: %s%s" % [nome, HudRua.medida(nome, v), ", seu melhor" if rec else ""], "ok" if rec else "info")


func _passo(dt: float) -> void:
	var sim := s.sim
	crono.passo(dt, maxf(sim.vx, 0.0), sim.distance, sim.pedal, sim.brake)
	if sim.mx > COMP - 40.0 and sim.vx > 8.0:
		hud.dica("Fim da pista: freie. %s volta à largada" % App.key_text("recolocar"))
	else:
		hud.dica("")
	hud.via = "Pista de testes"
	hud.cidade = "%s m" % App.num(maxf(sim.mx, 0.0))


func recoloca() -> void:
	super()
	crono.zera()


## Vias, grama, defensas e árvores com os mesmos desenhos da região.
func _desenha() -> void:
	var tira := func(x0: float, x1: float, y0: float, y1: float, z: float, tipo: float, meia: float, uso: float) -> MeshInstance3D:
		var st := SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES)
		var n := int(ceilf((x1 - x0) / 100.0))
		for i in n + 1:
			var x := lerpf(x0, x1, float(i) / n)
			for y in [y1, y0]:
				st.set_color(Color(meia / 32.0, tipo / 16.0, uso)); st.set_normal(Vector3.UP); st.set_uv(Vector2(-y, x)); st.set_uv2(Vector2(500, 500)); st.add_vertex(Vector3(x, z, -y))
		for i in n:
			var k := i * 2
			for q in [k, k + 2, k + 1, k + 1, k + 2, k + 3]:
				st.add_index(q)
		var m := MeshInstance3D.new(); m.mesh = st.commit(); m.material_override = SetorDados.mats.via; m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; add_child(m)
		return m
	tira.call(-120.0, COMP + 60.0, -MEIA, MEIA, 0.0, 3.0, MEIA, 0.2)
	# grama: o mesmo chão dos setores, plano
	var liso := PackedFloat32Array(); liso.resize(Chao.N * Chao.N); liso.fill(-0.06)
	var cob := PackedByteArray(); cob.resize(Chao.N * Chao.N * 4)
	var tm := ShaderMaterial.new(); tm.shader = SetorDados.ter_shader
	tm.set_shader_parameter("altura", ImageTexture.create_from_image(Image.create_from_data(Chao.N, Chao.N, false, Image.FORMAT_RF, liso.to_byte_array())))
	tm.set_shader_parameter("cobertura", ImageTexture.create_from_image(Image.create_from_data(Chao.N, Chao.N, false, Image.FORMAT_RGBA8, cob)))
	tm.set_shader_parameter("cor", SetorDados.mats.cidade.get_shader_parameter("cor")); tm.set_shader_parameter("relevo", SetorDados.mats.cidade.get_shader_parameter("relevo"))
	for ty in range(-6, 6):
		for tx in range(-5, 19):
			var g := MeshInstance3D.new(); g.mesh = SetorDados.grades[4]; g.material_override = tm; g.position = Vector3(tx * 256.0, 0, -ty * 256.0 + 128.0); g.custom_aabb = AABB(Vector3(0, -4, -256), Vector3(256, 5, 256)); g.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; add_child(g)
	# muretas de concreto dos dois lados
	for l in [-13.0, 13.0]:
		var b := BoxMesh.new(); b.size = Vector3(COMP + 180.0, 0.8, 0.3); var m := StandardMaterial3D.new(); m.albedo_color = Color(.62, .61, .58); m.roughness = .9; b.material = m
		var i := MeshInstance3D.new(); i.mesh = b; i.position = Vector3(COMP * .5 - 30.0, 0.4, l); add_child(i)
	var r := RandomNumberGenerator.new(); r.seed = 932
	for bloco in range(-1, 14):
		for q in [["mata", 26], ["mata2", 22], ["mangueira", 5], ["coqueiro", 4], ["ipe", 2], ["capim", 60]]:
			var bf := PackedFloat32Array()
			for i in q[1]:
				var perto: bool = q[0] in ["capim", "ipe"]
				var y := (r.randf_range(15.0, 34.0) if perto else 34.0 + 110.0 * pow(r.randf(), 1.5)) * (1.0 if r.randf() < .5 else -1.0)
				var a := r.randf() * TAU; var e := r.randf_range(.8, 1.25); var x := bloco * 256.0 + r.randf() * 256.0
				bf.append_array([cos(a) * e, 0, sin(a) * e, x, 0, e, 0, -0.06, -sin(a) * e, 0, cos(a) * e, -y])
			for lod in SetorDados.pecas[q[0]].lod:
				var mm := SetorDados._multi(q[0], lod, bf, q[1])
				if lod == 0: mm.visibility_range_end = float(SetorDados.pecas[q[0]].v[0]) + 180.0
				else: mm.visibility_range_begin = float(SetorDados.pecas[q[0]].v[0]) + 180.0
				add_child(mm)
	# placas de distância a cada 100 m
	for d in range(0, int(COMP) + 1, 100):
		for l in [-10.4, 10.4]:
			var p := MeshInstance3D.new(); var bx := BoxMesh.new(); bx.size = Vector3(.06, .7, 1.1); var m := StandardMaterial3D.new(); m.albedo_color = Color("0d5c33"); m.roughness = .5; bx.material = m; p.mesh = bx; p.position = Vector3(d, 1.5, l); add_child(p)
			var h := MeshInstance3D.new(); var cy := CylinderMesh.new(); cy.top_radius = .035; cy.bottom_radius = .035; cy.height = 1.2; cy.radial_segments = 8; h.mesh = cy; h.position = Vector3(d, .6, l); add_child(h)
			var t := Label3D.new(); t.text = str(d) if d > 0 else "LARGADA"; t.font = Style.font(700); t.font_size = 96; t.pixel_size = .0042 if d > 0 else .0022; t.outline_size = 0; t.rotation.y = -PI / 2; t.position = Vector3(d - .035, 1.5, l); t.visibility_range_end = 260.0; add_child(t)
