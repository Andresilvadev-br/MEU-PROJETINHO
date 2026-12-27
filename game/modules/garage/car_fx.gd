class_name CarFx
extends Node3D
## Luzes comandadas pela Session, fumaça, fogo e labareda do escape. Serve para a oficina e para a rua.

var s: Session
var car: VehicleView
var vento := Vector3.ZERO        ## com o carro andando a fumaça fica para trás
var _smoke := {}
var _flash: OmniLight3D


func setup(session: Session, c: VehicleView) -> void:
	s = session
	car = c
	_monta()


func atualiza(dt: float) -> void:
	var sim := s.sim
	var on := s.ignition != Session.IGN_OFF
	var L := car.lights
	L.low = s.lights.low and on
	L.high = s.lights.high and L.low
	L.drl = on
	L.tail = s.lights.low
	L.brake = sim.brake > 0.05 and on
	L.reverse = sim.gearbox.selector == Gearbox.Sel.R and on
	L.left = (s.lights.left or s.lights.hazard) and s.blink_on
	L.right = (s.lights.right or s.lights.hazard) and s.blink_on
	L.dome = s.lights.dome or maxf(car.open.door_fl, car.open.door_fr) > 0.05
	L.ambient = move_toward(L.ambient, 1.0 if on else 0.0, dt * 1.5)
	car.wiper_on = s.lights.wiper and on
	car.apply_lights()
	_smoke_update(dt)


func _monta() -> void:
	var tex := GradientTexture2D.new()
	tex.fill = GradientTexture2D.FILL_RADIAL
	tex.fill_from = Vector2(.5, .5)
	tex.fill_to = Vector2(.5, 0)
	var gr := Gradient.new()
	gr.set_color(0, Color(1, 1, 1, .55)); gr.set_color(1, Color(1, 1, 1, 0))
	tex.gradient = gr
	var ex: Vector3 = car.to_model(car.anim.exhaust); var en: Vector3 = car.to_model(car.anim.engine)
	for d in [["exhaust", ex, Vector3(0, .15, 1), 1.4, 60], ["engine", en + Vector3(0, .15, 0), Vector3(0, 1, 0), 0.5, 60], ["fire", en, Vector3(0, 1, 0), 0.9, 70]]:
		var g := GPUParticles3D.new()
		g.amount = d[4]
		g.lifetime = 2.2 if d[0] != "fire" else 0.6
		g.position = d[1]
		var pm := ParticleProcessMaterial.new()
		pm.direction = d[2]
		pm.spread = 12.0
		pm.initial_velocity_min = d[3] * 0.7
		pm.initial_velocity_max = d[3] * 1.2
		pm.gravity = Vector3(0, .35, 0)
		pm.damping_min = 0.6; pm.damping_max = 1.1
		pm.scale_min = .25; pm.scale_max = .5
		var sc := CurveTexture.new(); var cv := Curve.new(); cv.max_value = 3.0; cv.add_point(Vector2(0, .4)); cv.add_point(Vector2(1, 2.8)); sc.curve = cv
		pm.scale_curve = sc
		var fade := GradientTexture1D.new(); var fg := Gradient.new(); fg.set_color(0, Color(1, 1, 1, 1)); fg.set_color(1, Color(1, 1, 1, 0)); fade.gradient = fg
		pm.color_ramp = fade
		if d[0] == "engine" or d[0] == "fire":
			pm.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_BOX
			pm.emission_box_extents = Vector3(.35, .05, .25)
		g.process_material = pm
		var q := QuadMesh.new(); q.size = Vector2(.5, .5)
		var m := StandardMaterial3D.new()
		m.billboard_mode = BaseMaterial3D.BILLBOARD_PARTICLES
		m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		m.vertex_color_use_as_albedo = true
		m.albedo_texture = tex
		m.proximity_fade_enabled = true
		m.proximity_fade_distance = 0.3
		if d[0] == "fire":
			m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
			m.blend_mode = BaseMaterial3D.BLEND_MODE_ADD
			m.albedo_color = Color(4, 1.4, .3)
		q.material = m
		g.draw_pass_1 = q
		g.emitting = false
		car.add_child(g)
		_smoke[d[0]] = [g, m]
	_flash = OmniLight3D.new()
	_flash.position = ex + Vector3(0, 0, .1)
	_flash.light_color = Color("ff9a3a")
	_flash.omni_range = 2.0
	_flash.light_energy = 0.0
	car.add_child(_flash)


func _smoke_update(dt: float) -> void:
	var sm := s.damage.smoke
	var e := s.sim.engine
	var cold := clampf(1.0 - (e.coolant - 293.0) / 45.0, 0.0, 1.0) * (0.35 if e.running else 0.0)
	var k := maxf(maxf(sm.white, sm.blue), maxf(sm.black, cold))
	var col := Color(.8, .8, .82)
	if sm.blue > 0.05 and sm.blue >= sm.black:
		col = Color(.45, .52, .72)
	elif sm.black > maxf(sm.white, cold):
		col = Color(.05, .05, .05)
	_emit("exhaust", k, col)
	_emit("engine", sm.engine, Color(.7, .7, .7))
	_emit("fire", clampf((s.damage.fire - .3) * 1.5, 0, 1), Color(4, 1.4, .3))
	# labareda na desaceleração quando o mapa deixa passar combustível
	var pops: float = clampf(s.resolved.sound.pops, 0.0, 1.5)
	_flash.light_energy = move_toward(_flash.light_energy, 0.0, dt * 40.0)
	if pops > 0.4 and e.running and e.rpm() > 3600.0 and e.throttle < 0.1 and randf() < dt * 7.0 * pops:
		_flash.light_energy = 5.0


func _emit(k: String, v: float, col: Color) -> void:
	var g: GPUParticles3D = _smoke[k][0]
	g.emitting = v > 0.03
	g.amount_ratio = clampf(v, 0.05, 1.0)
	_smoke[k][1].albedo_color = Color(col.r, col.g, col.b, clampf(v * 0.8, 0.0, 0.8))
