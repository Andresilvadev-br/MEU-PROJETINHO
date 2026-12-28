class_name Detritos
extends Node3D
## O que a roda arremessa: torrão, areia, barro, pedrinha, gota e farelo de borracha. Um emissor por roda, sempre os mesmos; só mudam cor, tamanho e força.
## Complementa a nuvem de poeira e fumaça (rua.gd), que flutua; aqui é o que tem peso e cai.

## piso: [cor, tamanho, espalha, quanto solta rodando, quanto solta patinando, brilho]
const TIPO := {0: [Color(.17, .15, .06), .022, 26.0, .12, .9, .1], 4: [Color(.30, .15, .08), .026, 24.0, .22, 1.0, .1], 6: [Color(.62, .52, .38), .010, 32.0, .35, 1.0, .1],
	8: [Color(.62, .70, .76, .55), .030, 38.0, 1.0, 1.0, .9], 10: [Color(.10, .065, .045), .040, 30.0, .60, 1.0, .5], 11: [Color(.42, .39, .35), .024, 22.0, .30, 1.0, .2]}
const CHUVA := [Color(.70, .76, .82, .38), .016, 30.0, 1.0, 1.0, .9]
const BORRACHA := [Color(.015, .015, .016), .010, 30.0, 0.0, .8, .1]
var _r := []
var _arco := []          ## o que sobe grudado na banda e bate no forro da caixa de roda


func monta(car: VehicleView, sim: VehicleSim, quantas: int) -> void:
	for i in 4:
		var p := GPUParticles3D.new(); p.amount = quantas; p.lifetime = .75; p.local_coords = false; p.emitting = false; p.fixed_fps = 0; p.interpolate = false
		p.visibility_aabb = AABB(Vector3(-9, -3, -9), Vector3(18, 7, 18)); p.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		var pm := ParticleProcessMaterial.new(); pm.gravity = Vector3(0, -9.8, 0); pm.scale_min = .35; pm.scale_max = 1.5; pm.angle_min = -180.0; pm.angle_max = 180.0; pm.damping_min = .3; pm.damping_max = 1.2
		pm.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_BOX; pm.emission_box_extents = Vector3(float(sim.cfg.tire.width_mm) * .00045, .02, .05); p.process_material = pm
		var q := QuadMesh.new(); q.size = Vector2.ONE
		var m := ShaderMaterial.new(); m.shader = preload("res://modules/world/desenho/torrao.gdshader")
		q.material = m; p.draw_pass_1 = q
		p.position = Vector3(-sim.py[i], .05, car._cg - sim.px[i]); p.layers = VehicleView.CAMADA_LUZ
		car.add_child(p); _r.append([p, pm, q, m, null])
		var raio: float = car.anim.wheels.height
		var a: GPUParticles3D = p.duplicate(); a.amount = maxi(quantas / 2, 6); a.lifetime = .24; a.local_coords = true; a.visibility_aabb = AABB(Vector3(-1, -1, -1.5), Vector3(2, 2.5, 3))
		var am: ParticleProcessMaterial = pm.duplicate(); am.spread = 13.0; am.damping_min = 0.0; am.damping_max = 0.0; a.process_material = am
		var pq := QuadMesh.new(); pq.material = m; a.draw_pass_1 = pq
		a.position = Vector3(-sim.py[i], raio * .85, car._cg - sim.px[i] + raio * 1.0); car.add_child(a); _arco.append([a, am, pq])


func quantidade(n: int) -> void:
	for r in _r:
		if r[0].amount != n: r[0].amount = n
	for a in _arco:
		if a[0].amount != maxi(n / 2, 6): a[0].amount = maxi(n / 2, 6)


func atualiza(sim: VehicleSim, molhado: float, escorrega: Array) -> void:
	for i in 4:
		var r: Array = _r[i]; var piso: int = sim.piso[i]; var v := absf(sim.vx); var roda := absf(sim.w[i]) * .32
		var mole := TIPO.has(piso); var t: Array = TIPO[piso] if mole else CHUVA if molhado > .35 else BORRACHA
		var esc: float = escorrega[i]
		var k := 0.0
		if sim.fz[i] > 200.0:
			k = float(t[3]) * smoothstep(4.0, 24.0, v) + float(t[4]) * esc * (1.0 if roda > 2.0 or v > 3.0 else 0.0)
			if t == CHUVA: k *= molhado
			elif mole and piso in [0, 4, 11, 6]: k *= 1.0 - .45 * molhado          # molhado, o solo gruda em vez de voar
		var p: GPUParticles3D = r[0]
		p.emitting = k > .04
		var a: Array = _arco[i]; a[0].emitting = p.emitting and roda > 2.5 and t != BORRACHA
		if a[0].emitting:
			a[0].amount_ratio = clampf(k * 1.3, .15, 1.0); a[2].size = Vector2.ONE * float(t[1]) * 1.5
			var sobe := clampf(1.6 + roda * .16, 2.0, 5.0) * (1.0 if sim.w[i] > 0.0 else -1.0)
			a[1].direction = Vector3(0, 1, -.42) if sobe > 0.0 else Vector3(0, -1, .4); a[1].initial_velocity_min = absf(sobe) * .6; a[1].initial_velocity_max = absf(sobe)
		if not p.emitting: continue
		p.amount_ratio = clampf(k, .08, 1.0)
		if r[4] != t:
			r[4] = t; r[1].spread = t[2]; r[2].size = Vector2.ONE * float(t[1]) * 2.0; r[3].set_shader_parameter("cor", Color(t[0], 1.0)); r[3].set_shader_parameter("aspero", 1.0 - float(t[5]))
		# sai para trás da roda na velocidade em que a banda passa pelo chão; roda travada empurra para a frente
		var sai := clampf(maxf(roda - v, 0.0) * .7 + v * .16 + 1.0, 1.0, 11.0); var tras := 1.0 if roda >= v * .6 else -.8
		if sim.vx < -.5: tras = -tras
		r[1].direction = Vector3(clampf(sim.vy * .1, -.6, .6), .62, tras); r[1].initial_velocity_min = sai * .45; r[1].initial_velocity_max = sai
