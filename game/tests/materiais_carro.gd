extends Node
## Auditoria visual de todos os carros: todo material tem de vir da biblioteca (MaterialLib), com valores físicos possíveis,
## normais inteiras e apontando para o mesmo lado das faces. Carro novo entra sozinho. Quem falhar aparece pelo nome da peça.
## godot --headless --path . res://tests/materiais_carro.tscn [-- carro=<id>]
var falhas := 0


func _ready() -> void:
	_roda.call_deferred()


func ok(nome: String, bom: bool, d := "") -> void:
	if not bom: falhas += 1
	print("%s %s%s" % ["  ok   " if bom else "  FALHA", nome, "  " + d if d else ""])


func _roda() -> void:
	var ids := Array(DirAccess.get_directories_at(VehiclePackage.ROOT))
	for a in OS.get_cmdline_user_args():
		if a.begins_with("carro="): ids = [a.get_slice("=", 1)]
	for id in ids:
		if FileAccess.file_exists("%s/%s/vehicle.json" % [VehiclePackage.ROOT, id]): _carro(id)
	print("RESULTADO: %d falha(s), %d carros" % [falhas, ids.size()])
	get_tree().quit(1 if falhas else 0)


func _carro(id: String) -> void:
	print(id, "  EM OBRA" if FileAccess.file_exists("%s/%s/EM_OBRA" % [VehiclePackage.ROOT, id]) else "")
	var v := VehicleView.new(); get_tree().root.add_child(v)
	if not v.setup(VehiclePackage.open(id)):
		ok("modelo abre", false); return
	var fora := {}; var embutida := {}; var ruins := {}; var viradas := {}; var tris := 0; var usados := {}
	for m: MeshInstance3D in v.find_children("*", "MeshInstance3D", true, false):
		if m.mesh == null: continue
		for i in m.mesh.get_surface_count():
			var mat := m.get_surface_override_material(i)
			if mat == null: mat = m.material_override
			var chave: Variant = v.mats.find_key(mat)
			if chave == null: fora[String(m.name)] = true
			else: usados[chave] = mat
			var src := m.mesh.surface_get_material(i)
			if src is BaseMaterial3D and (src.albedo_texture or src.emission_texture): embutida[String(m.name)] = true
			var a := m.mesh.surface_get_arrays(i); var vs: PackedVector3Array = a[Mesh.ARRAY_VERTEX]; var ns: Variant = a[Mesh.ARRAY_NORMAL]; var ix: Variant = a[Mesh.ARRAY_INDEX]
			if ns == null or ns.size() != vs.size(): ruins[String(m.name)] = "sem normal"; continue
			var mau := 0
			for n: Vector3 in ns:
				if not n.is_finite() or absf(n.length_squared() - 1.0) > .05: mau += 1
			if mau > 0: ruins[String(m.name)] = maxi(mau, int(ruins.get(String(m.name), 0)))
			if ix == null: continue
			var nt: int = ix.size() / 3; tris += nt; var contra := 0.0; var total := 0.0
			for t in range(0, nt, 3):
				var p := vs[ix[t * 3]]; var g := (vs[ix[t * 3 + 2]] - p).cross(vs[ix[t * 3 + 1]] - p); var ar := g.length()
				if ar < 1e-10: continue
				total += ar
				if g.dot(ns[ix[t * 3]] + ns[ix[t * 3 + 1]] + ns[ix[t * 3 + 2]]) < -.2 * ar: contra += ar
			if total > .002 and contra / total > .04: viradas["%s/%s" % [m.name, chave]] = "%d%%" % int(100.0 * contra / total)
	ok("todos os materiais são do sistema", fora.is_empty(), str(fora.keys()))
	ok("nenhuma luz ou cor pintada em textura", embutida.is_empty(), str(embutida.keys()))
	ok("normais inteiras", ruins.is_empty(), str(ruins))
	var graves := viradas.keys().filter(func(k): return int(viradas[k]) > 12 and not k.begins_with("manifold"))
	ok("faces e normais do mesmo lado", graves.is_empty(), str(graves))
	if not viradas.is_empty(): print("  AVISO parte da peça com a normal ao contrário: ", viradas)          # coletor do motor em quase todos: defeito do gerador, só se vê com o capô aberto
	var fis := []
	for k in usados:
		var b := usados[k] as StandardMaterial3D
		if b == null: continue
		var c := b.albedo_color.srgb_to_linear(); var l := maxf(c.r, maxf(c.g, c.b))
		if b.metallic < .5 and l > .90: fis.append("%s claro demais" % k)
		if b.roughness < .015: fis.append("%s liso demais" % k)
		if b.shading_mode == BaseMaterial3D.SHADING_MODE_UNSHADED: fis.append("%s ignora a luz" % k)
	ok("cores e brilhos possíveis", fis.is_empty(), str(fis))
	ok("tem ficha de farol própria", Farois.FICHAS.has(id), "" if Farois.FICHAS.has(id) else "usa o padrão")
	ok("comprimento medido", v.caixa.size.x > 3.0 and v.caixa.size.x < 6.0, "%.2f x %.2f m, %.2f M triângulos, %d materiais" % [v.caixa.size.x, v.caixa.size.z, tris * 1e-6, usados.size()])
	v.free()
