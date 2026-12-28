extends SceneTree
## Lona da capota marítima sem tela: enrola sem esticar, sem furar a caçamba e volta igual ao que era.
## godot --headless --path . -s tests/capota.gd

var falhas := 0


func ok(n: String, v: bool, x := "") -> void:
	if not v: falhas += 1
	print("%s %s  %s" % ["[ok]   " if v else "[FALHA]", n, x])


func _init() -> void:
	var d := {"node": "tonneau", "pivot": [3.3, 1.0], "x0": 3.3, "x1": 4.4, "z": [[3.3, 1.02], [3.8, 1.03], [4.4, 1.0]], "r0": .024, "th": .0085, "time": 3.0}
	var st := SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var alt := func(x: float) -> float: return lerpf(1.02, 1.03, (x - 3.3) / .5) if x < 3.8 else lerpf(1.03, 1.0, (x - 3.8) / .6)
	for i in 221:
		var x := minf(3.3 + i * .005, 4.4)
		for s in [-.6, .6]: st.set_normal(Vector3.UP); st.add_vertex(Vector3(x - 3.3, alt.call(x) - 1.0, s))
	for i in 220:
		var a := i * 2
		for k in [a, a + 1, a + 2, a + 1, a + 3, a + 2]: st.add_index(k)
	var n := MeshInstance3D.new(); n.mesh = st.commit()
	var antes := n.mesh.get_aabb(); var p := PecasMoles.cria(n, d)
	var pior := 0.0; var baixo := 9.0
	for t in [.1, .35, .6, .9, 1.0]:
		p.enrola(t); var v: PackedVector3Array = n.mesh.surface_get_arrays(0)[Mesh.ARRAY_VERTEX]
		for i in 220: pior = maxf(pior, absf(v[i * 2].distance_to(v[i * 2 + 2]) - .005))
		for q in v: baixo = minf(baixo, q.y + 1.0 - alt.call(clampf(q.x + 3.3, 3.3, 4.4)))
	var c := n.mesh.get_aabb()
	ok("a lona não estica nem encolhe", pior < .0012, "pior %.2f mm em 5 mm" % (pior * 1000.0))
	ok("o rolo não afunda na caçamba", baixo > -.004, "%.1f mm" % (baixo * 1000.0))
	ok("aberta, sobra só o rolo junto da cabine", c.size.x < p.raio() * 2.0 + .05, "%.0f mm de rolo, sobra %.0f mm" % [p.raio() * 2000.0, c.size.x * 1000.0])
	p.enrola(0.0); ok("fecha igual ao que era", n.mesh.get_aabb().is_equal_approx(antes))
	n.free(); print("RESULTADO: %d falha(s)" % falhas); quit(1 if falhas else 0)
