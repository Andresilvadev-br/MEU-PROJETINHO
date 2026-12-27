class_name TireMesh
extends RefCounted
## Monta a malha do pneu a partir da medida. Eixo em z, face externa para z negativo e positivo iguais.

const SEG := 288
static var _cache := {}


static func build(width_mm: float, aspect: float, rim_in: float, tread := "touring") -> ArrayMesh:
	var key := "%d/%d/%d/%s" % [width_mm, aspect, rim_in, tread]
	if _cache.has(key):
		return _cache[key]
	var sport := tread == "sport"
	var w := width_mm * 0.001
	var rr := rim_in * 0.0127
	var R := rr + w * aspect * 0.01
	var h := w * 0.5
	var sw := h * 1.06
	var d := R - rr
	var side := [[rr - .004, .80 * h], [rr + .006, .90 * h], [rr + .016, .93 * h], [rr + .022, .915 * h], [rr + .30 * d, .99 * sw], [rr + .33 * d, 1.012 * sw], [rr + .36 * d, sw], [rr + .58 * d, .995 * sw], [rr + .60 * d, 1.006 * sw], [rr + .62 * d, .99 * sw], [R - .020, .93 * h], [R - .010, .885 * h], [R - .004, .81 * h]]
	var n_side := side.size()
	var gr := [.42, .14] if sport else [.50, .17]
	var y := .78 * h
	var half: Array = side.duplicate()
	for g in gr:
		var c: float = g * h
		half.append_array([[R - .0022 * pow(y / h, 2), y], [R - .001, c + .0055], [R - .0082, c + .0042], [R - .0082, c - .0042], [R - .001, c - .0055]])
		y = c - .012
	half.append([R, .006])
	var p: Array = half.duplicate()
	for i in range(half.size() - 1, -1, -1):
		p.append([half[i][0], -half[i][1]])
	var n := p.size()
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var mod := 8 if sport else 4            # 36 ou 72 blocos por volta
	var pts := []
	for i in n:
		var row := PackedVector3Array()
		var r0: float = p[i][0]
		var yy: float = p[i][1]
		var outer: bool = absf(yy) > gr[0] * h + .007
		for k in SEG:
			var r := r0
			if r0 > R - .003 and outer and (k + roundi(absf(yy) / h * 5.0)) % mod == 0:
				r -= .0045                       # sulcos transversais da banda
			var a := TAU * k / SEG
			row.append(Vector3(r * cos(a), r * sin(a), yy))
		pts.append(row)
	for i in n - 1:
		# laterais lisas; banda de rodagem com arestas vivas
		var smooth := i < n_side - 1 or i >= n - n_side
		st.set_smooth_group(0 if smooth else -1)
		for k in SEG:
			var q := (k + 1) % SEG
			var a: Vector3 = pts[i][k]; var b: Vector3 = pts[i + 1][k]; var c: Vector3 = pts[i + 1][q]; var e: Vector3 = pts[i][q]
			for v in [a, c, b, a, e, c]:
				st.add_vertex(v)
	st.generate_normals()
	st.index()
	var m := st.commit()
	m.surface_set_name(0, "rubber")
	_cache[key] = m
	return m
