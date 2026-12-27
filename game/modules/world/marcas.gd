class_name Marcas
extends MultiMeshInstance3D
## Riscos de pneu no asfalto. Fila circular de tamanho fixo: a marca mais velha dá lugar à mais nova e nada é criado durante a corrida.

var _n := 0
var _base := []                 ## ponto do mundo em que a fila começou, para não perder precisão longe da origem
var _ult := [null, null, null, null]


func monta(quantas: int) -> void:
	var q := PlaneMesh.new(); q.size = Vector2(1, 1)
	var g := Gradient.new(); g.offsets = [0.0, .16, .84, 1.0]; g.colors = [Color(1, 1, 1, 0), Color.WHITE, Color.WHITE, Color(1, 1, 1, 0)]
	var t := GradientTexture2D.new(); t.gradient = g; t.width = 32; t.height = 4
	var m := StandardMaterial3D.new(); m.albedo_texture = t; m.vertex_color_use_as_albedo = true; m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA; m.roughness = .85; m.metallic_specular = .25
	m.distance_fade_mode = BaseMaterial3D.DISTANCE_FADE_PIXEL_ALPHA; m.distance_fade_min_distance = 110.0; m.distance_fade_max_distance = 60.0; m.render_priority = -1
	q.material = m
	var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.use_colors = true; mm.mesh = q; mm.instance_count = quantas; mm.visible_instance_count = 0
	multimesh = mm; cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; custom_aabb = AABB(Vector3(-6000, -400, -6000), Vector3(12000, 800, 12000)); _n = 0; _ult = [null, null, null, null]


## Quanto o pneu está riscando, de 0 a 1.
static func risco(sim: VehicleSim, i: int, agua: float) -> float:
	if sim.fz[i] < 300.0 or not sim.piso[i] in [1, 2, 5, 7, 9] or absf(sim.vx) + absf(sim.w[i]) * 0.3 < 2.0:
		return 0.0
	return clampf((maxf(absf(sim.kappa[i]) * 1.5, absf(sim.alpha[i])) - 0.17) * 3.2, 0.0, 1.0) * (1.0 - agua * 0.9)


func atualiza(sim: VehicleSim, onde: Callable, agua: float) -> void:
	if _base.is_empty() or Vector2(sim.mx - _base[0], sim.my - _base[1]).length() > 5000.0:
		_base = [sim.mx, sim.my]; multimesh.visible_instance_count = 0; _n = 0; _ult = [null, null, null, null]
	position = onde.call(_base[0], _base[1], 0.0)
	var cy := cos(sim.yaw); var sy := sin(sim.yaw)
	for i in 4:
		var k := risco(sim, i, agua)
		var x := sim.mx + sim.px[i] * cy - sim.py[i] * sy - float(_base[0]); var y := sim.my + sim.px[i] * sy + sim.py[i] * cy - float(_base[1])
		var p := Vector3(x, sim.gz[i] + 0.014, -y)
		if k < 0.05:
			_ult[i] = null; continue
		if _ult[i] == null:
			_ult[i] = p; continue
		var d: Vector3 = p - _ult[i]
		var l := d.length()
		if l < 0.45:
			continue
		if l < 6.0:
			var z := d / l; var e := Vector3.UP.cross(z).normalized(); var u := z.cross(e)
			var larg := float(sim.cfg.tire.width_mm) * 0.00088
			multimesh.set_instance_transform(_n, Transform3D(Basis(e * larg, u, z * (l + 0.03)), (p + _ult[i]) * 0.5))
			multimesh.set_instance_color(_n, Color(.02, .02, .022, k * 0.62))
			_n = (_n + 1) % multimesh.instance_count
			multimesh.visible_instance_count = maxi(multimesh.visible_instance_count, _n if _n > 0 else multimesh.instance_count)
		_ult[i] = p
