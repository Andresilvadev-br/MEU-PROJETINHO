class_name DynoLab
extends Node3D
## Oficina com dinamômetro. Só apresenta o estado da Session; não calcula nada do carro.

const ROLLER_R := 0.17
const BAY := Vector3(5.6, -0.10, 0.0)
var s: Session
var car: VehicleView
var sound: SoundRig
var ambiente: AmbienteSom
var cam: CameraRig
var fx: CarFx
var lab: Node3D
var n := {}
var mats := {}
var env: Environment
var probe: ReflectionProbe
var lights3d := []
var cluster: Cluster
var cluster_vp: SubViewport
var media_vp: SubViewport
var graph_wall: DynoGraph
var graph_desk: DynoGraph
var tele_desk: Label
var on_lift := false
var lift := 0.0                ## altura atual do elevador, m
var lift_goal := 0.0
var _roll := 0.0
var _loops := {}
var _vps := []
var _t := 0.0
var _stand: Node3D


func setup(session: Session) -> bool:
	s = session
	lab = (load("res://scenes/dyno_lab/lab.glb") as PackedScene).instantiate()
	add_child(lab)
	MaterialLib.apply(lab, mats)
	for k in lab.get_node("root").find_children("*", "Node3D", true, false):
		n[String(k.name)] = k
	_props()
	_environment()
	car = VehicleView.new()
	add_child(car)
	if not car.setup(s.pkg):
		return false
	for m: VisualInstance3D in car.find_children("*", "VisualInstance3D", true, false):
		if m is MeshInstance3D:
			m.layers = 2                    # o carro não entra na captura de reflexo da sala
	var reach := (float(s.pkg.value("dim.wheelbase_mm")) * 0.001 - 2.566) * 0.5      # os rolos correm no trilho até o entre-eixos do carro
	for k in ["roller_f1", "roller_f2", "roller_r1", "roller_r2"]:
		n[k].position.x += clampf(reach, -0.09, 0.09) * (-1.0 if k.begins_with("roller_f") else 1.0)
	car.set_build(s.build, s.resolved); car.poe_posto(App.settings.posto.get(s.pkg.id, {}))
	refresh_custom()
	sound = SoundRig.new()
	sound.qualidade = int(App.settings.som_qualidade); sound.cadencia = 8000
	car.add_child(sound)
	ambiente = AmbienteSom.new(sound)
	App.peso_lata = lerpf(1.09, 0.93, clampf((float(s.resolved.chassis.mass) - 1050.0) / 700.0, 0.0, 1.0))
	if sound.setup(s.pkg.sound, car.pontos_som()):
		sound.set_parts(s.resolved.sound)
		sound.start()
	_screens()
	fx = CarFx.new(); car.add_child(fx); fx.setup(s, car)
	_text()
	_engine_on_stand()
	for l in [["ventilador_loop", Vector3(0, .6, -3.95)], ["oficina_loop", Vector3(0, 3.5, 0)], ["elevador_loop", BAY + Vector3(1.7, 1, 0)], ["vidro_loop", Vector3(0, 1, 0)]]:
		var a := AudioStreamPlayer3D.new()
		var w: AudioStreamWAV = load("res://audio/%s.wav" % l[0]).duplicate()
		w.loop_mode = AudioStreamWAV.LOOP_FORWARD
		w.loop_end = int(w.get_length() * w.mix_rate)
		a.stream = w
		a.position = l[1]
		a.unit_size = 5.0
		a.bus = &"Efeitos"
		a.volume_db = -80.0
		add_child(a)
		a.play()
		_loops[l[0]] = a
	cam = CameraRig.new()
	cam.car = car
	add_child(cam)
	s.build_changed.connect(func(): car.set_build(s.build, s.resolved); _layers(); sound.set_parts(s.resolved.sound); refresh_custom())
	s.custom_changed.connect(refresh_custom)
	s.pull_finished.connect(func(_r): refresh_graphs())
	App.settings_changed.connect(apply_quality)
	apply_quality()
	refresh_graphs()
	return true


## Objetos da oficina feitos no Studio: cada pasta em parts/props traz modelo, posição e licença.
func _props() -> void:
	for id in DirAccess.get_directories_at("res://parts/props") if DirAccess.dir_exists_absolute("res://parts/props") else PackedStringArray():
		var d := "res://parts/props/%s/" % id
		var f: Variant = JSON.parse_string(FileAccess.get_file_as_string(d + "part.json"))
		if not f is Dictionary or not ResourceLoader.exists(d + f.model):
			push_error("Objeto da oficina inválido: " + d)
			continue
		var o: Node3D = (load(d + f.model) as PackedScene).instantiate()
		MaterialLib.apply(o, mats)
		add_child(o)
		o.position = Vector3(f.pos[0], f.pos[1], f.pos[2])
		o.rotation_degrees.y = f.rot
		if n.has(f.get("troca", "")):
			n[f.troca].visible = false
		n["prop_" + id] = o


func _layers() -> void:
	for m: MeshInstance3D in car.find_children("*", "MeshInstance3D", true, false):
		m.layers = 2


func refresh_custom() -> void:
	car.set_custom(s.state.custom)
	car.set_lataria(s.state.get("lataria", []), s.state.get("sujeira", 0.0), s.state)
	var adj: bool = s.build.suspension == "susp_coil"
	car.custom.ride_m = float(car.custom.ride) / 1000.0 if adj else 0.0


func _environment() -> void:
	env = Environment.new()
	env.background_mode = Environment.BG_COLOR
	env.background_color = Color("0b0d10")
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = Color("c4d2de")
	env.ambient_light_energy = 0.30
	env.tonemap_mode = Environment.TONE_MAPPER_AGX
	env.tonemap_exposure = 1.30
	env.glow_enabled = true
	env.glow_intensity = 0.5
	env.glow_bloom = 0.02
	env.glow_hdr_threshold = 1.4
	env.adjustment_enabled = true
	env.adjustment_contrast = 1.06
	env.adjustment_saturation = 1.10
	var we := WorldEnvironment.new()
	we.environment = env
	add_child(we)
	var root: Node3D = lab.get_node("root")
	for i in 6:
		var q: Node3D = n["lamp_%d" % i]
		var sz: Array = q.get_meta("extras").size
		var l := AreaLight3D.new()
		l.set("area_size", Vector2(sz[0], sz[1]))
		l.set("area_range", 9.0)
		l.light_energy = 2.6
		l.light_color = Color("f3f7ff")
		l.light_size = 0.2
		l.light_specular = 1.0
		add_child(l)
		l.global_transform = Transform3D(root.global_transform.basis * Basis(Vector3.RIGHT, -PI / 2), q.global_position)
		lights3d.append(l)
	probe = ReflectionProbe.new()
	probe.size = Vector3(14.5, 4.8, 15.0)
	probe.position = Vector3(1.75, 2.2, 0)
	probe.origin_offset = Vector3(-1.75, -0.9, 0)
	probe.box_projection = true
	probe.interior = true
	probe.ambient_mode = ReflectionProbe.AMBIENT_COLOR
	probe.ambient_color = Color("c4d2de")
	probe.ambient_color_energy = 0.30
	probe.cull_mask = 1
	probe.enable_shadows = true
	probe.update_mode = ReflectionProbe.UPDATE_ONCE
	add_child(probe)


func apply_quality() -> void:
	var q: String = App.settings.quality
	var i: int = ["baixo", "medio", "alto", "ultra"].find(q)
	var vp := get_viewport()
	vp.msaa_3d = [Viewport.MSAA_DISABLED, Viewport.MSAA_2X, Viewport.MSAA_DISABLED, Viewport.MSAA_DISABLED][i]    # alto e ultra já suavizam com TAA
	vp.screen_space_aa = Viewport.SCREEN_SPACE_AA_FXAA if i == 0 else Viewport.SCREEN_SPACE_AA_DISABLED
	vp.use_taa = i >= 2 and App.settings.scale >= 0.99    # segura o cintilar das bordas polidas
	vp.scaling_3d_mode = Viewport.SCALING_3D_MODE_FSR2 if App.settings.scale < 0.99 else Viewport.SCALING_3D_MODE_BILINEAR
	vp.scaling_3d_scale = App.settings.scale
	vp.mesh_lod_threshold = [4.0, 2.0, 1.0, 0.5][i]
	RenderingServer.viewport_set_positional_shadow_atlas_size(vp.get_viewport_rid(), [2048, 4096, 4096, 8192][i], true)
	env.ssao_enabled = i >= 1
	env.ssao_radius = 0.6
	env.ssao_intensity = 2.2
	env.ssil_enabled = i >= 3
	env.ssr_enabled = i >= 3
	env.ssr_max_steps = 48
	env.glow_enabled = i >= 1
	for k in lights3d.size():
		var l: Light3D = lights3d[k]
		l.shadow_enabled = k < [1, 2, 2, 3][i]
		l.light_size = 0.2 if i == 3 and k < 2 else 0.0                  # penumbra calculada custa 2,5 ms: só no Ultra
		l.visible = k < [2, 4, 6, 6][i]                        # as duas do centro iluminam o carro; as outras, a volta da sala
		l.set("area_range", 9.0 if k < 2 or i == 3 else 6.0)
	env.ambient_light_energy = [0.48, 0.38, 0.32, 0.30][i]
	RenderingServer.positional_soft_shadow_filter_set_quality([RenderingServer.SHADOW_QUALITY_HARD, RenderingServer.SHADOW_QUALITY_SOFT_LOW, RenderingServer.SHADOW_QUALITY_SOFT_LOW, RenderingServer.SHADOW_QUALITY_SOFT_MEDIUM][i])
	if cam:
		cam.cam.fov = App.settings.fov


func _viewport(size: Vector2i, c: Control) -> SubViewport:
	var v := SubViewport.new()
	v.size = size
	v.disable_3d = true
	v.render_target_update_mode = SubViewport.UPDATE_WHEN_VISIBLE
	c.theme = Style.theme()
	c.size = size
	v.add_child(c)
	add_child(v)
	_vps.append(v)
	return v


func _lab_screen(node: String, v: SubViewport, energy := 1.3) -> void:
	var q := MeshInstance3D.new()
	var ex: Dictionary = n[node].get_meta("extras")
	var m := QuadMesh.new()
	m.size = Vector2(ex.size[0], ex.size[1])
	q.mesh = m
	q.basis = _facing(ex)
	q.material_override = VehicleView.screen_material(v.get_texture(), energy)
	n[node].add_child(q)


static func _facing(ex: Dictionary) -> Basis:
	var z := Vector3(ex.normal[0], ex.normal[2], -ex.normal[1]).normalized()
	var x := Vector3.UP.cross(z).normalized()
	return Basis(x, z.cross(x), z)


func _screens() -> void:
	cluster = Cluster.do_carro(s.pkg)
	cluster.s = s
	cluster_vp = _viewport(cluster.tamanho(), cluster)
	car.screen_quad("screen_cluster", cluster_vp.get_texture()).layers = 2
	var g := func(sz: Vector2i, big: bool) -> DynoGraph:
		var d := DynoGraph.new()
		d.big = big
		return d
	graph_wall = g.call(Vector2i.ZERO, true)
	var bg := ColorRect.new(); bg.color = Color("0b0e10")
	bg.size = Vector2(1430, 810)
	bg.add_child(graph_wall)
	graph_wall.position = Vector2(40, 30); graph_wall.size = Vector2(1350, 750)
	var v1 := _viewport(Vector2i(1430, 810), bg)
	graph_wall.size = Vector2(1350, 750)
	_lab_screen("screen_wall", v1)
	graph_desk = g.call(Vector2i.ZERO, false)
	var b2 := ColorRect.new(); b2.color = Color("0b0e10"); b2.add_child(graph_desk)
	var v2 := _viewport(Vector2i(680, 400), b2)
	graph_desk.position = Vector2(14, 10); graph_desk.size = Vector2(652, 380)
	_lab_screen("screen_monitor1", v2)
	var b3 := ColorRect.new(); b3.color = Color("0b0e10")
	tele_desk = Style.label("", 30)
	b3.add_child(tele_desk); tele_desk.position = Vector2(26, 18)
	_lab_screen("screen_monitor2", _viewport(Vector2i(680, 400), b3))


## A tela da multimídia é criada pela interface e entregue aqui.
func attach_media(c: Control) -> void:
	media_vp = _viewport(Vector2i(1048, 568), c)
	if car.nodes.has("screen_center"): car.screen_quad("screen_center", media_vp.get_texture()).layers = 2


func refresh_graphs() -> void:
	var runs := []
	var h: Array = s.state.history
	var cols := [Style.GREEN, Color("8a949a")]
	for i in mini(2, h.size()):
		runs.append({"curve": h[i].curve, "color": cols[i], "label": "%s cv  %s" % [App.num(h[i].peak.power_cv), App.torque_text(h[i].peak.torque_nm)] if i == 0 else "teste anterior"})
	for g in [graph_wall, graph_desk]:
		g.live = []
		g.title = "Último teste" if g == graph_wall else ""
		g.set_runs(runs)


func _text() -> void:
	var mk := func(node: String, t: String, col: Color, off: Vector3, energy: float, weight: int, height: float) -> void:
		var q := Label3D.new()
		q.text = t
		q.font = Style.font(weight)
		q.font_size = 160
		q.outline_size = 0
		q.pixel_size = height / 160.0
		q.modulate = Color(col.r * energy, col.g * energy, col.b * energy)
		q.shaded = energy <= 1.0
		q.alpha_cut = Label3D.ALPHA_CUT_OPAQUE_PREPASS
		var b := _facing(n[node].get_meta("extras"))
		q.basis = b
		q.position = b * off
		n[node].add_child(q)
	mk.call("sign", "MEU PROJETINHO", Style.GREEN, Vector3(0, 0.10, 0.02), 1.15, 700, 0.627)
	mk.call("sign", "Seu carro. Suas regras. Seu projetinho.", Style.YELLOW, Vector3(0, -0.40, 0.02), 1.05, 400, 0.205)
	mk.call("poster_1", "DYNO LAB", Color("20262b"), Vector3(0, 0.1, 0), 1.0, 700, 0.333)
	mk.call("poster_1", "Potência se mede no rolo", Color("0a8f46"), Vector3(0, -0.22, 0), 1.0, 500, 0.128)
	mk.call("poster_2", "USE ÓCULOS", Color("20262b"), Vector3(0, 0.1, 0), 1.0, 700, 0.282)
	mk.call("poster_2", "e protetor auricular", Color("b3140f"), Vector3(0, -0.20, 0), 1.0, 500, 0.141)


## O motor do cavalete usa as próprias peças do veículo, como estoque de oficina.
func _engine_on_stand() -> void:
	_stand = Node3D.new()
	n["engine_display"].add_child(_stand)
	_stand.scale = Vector3.ONE * 0.98
	for k in ["engine_block", "valve_cover", "intake_manifold", "manifold", "turbo_big", "spark_plugs", "oil", "belt_drive"]:
		if k == "turbo_big" and s.pkg.physics.engine.get("aspirated", false):
			continue
		if not car.nodes.has(k): continue          # diesel não tem velas
		var m := MeshInstance3D.new()
		var src: MeshInstance3D = car.nodes[k]
		m.mesh = src.mesh
		for i in m.mesh.get_surface_count():
			m.set_surface_override_material(i, src.get_surface_override_material(i))
		m.position = Vector3(-0.60, -0.50, -0.19 + 0.38)
		_stand.add_child(m)


# ---------- elevador
func go_lift(v: bool) -> String:
	if v == on_lift:
		return ""
	if s.sim.engine.running:
		return "Desligue o motor antes de mover o carro."
	if lift > 0.02:
		return "Abaixe o elevador primeiro."
	on_lift = v
	s.sim.handbrake = true
	s.sim.gearbox.select(Gearbox.Sel.P, 0.0)
	s.sim.on_dyno = not v
	s.sim.roller_v = 0.0
	s.sim.set_speed(0.0)
	return ""


func _process(dt: float) -> void:
	if car == null or s == null:
		return
	_t += dt
	var sim := s.sim
	car.sync(sim, dt, s.damage.vibration)
	# rolos
	_roll = fmod(_roll + sim.roller_v / ROLLER_R * dt, TAU) if sim.on_dyno else _roll
	for k in ["roller_f1", "roller_f2", "roller_r1", "roller_r2"]:
		VehicleView._rot(n[k], 2, -_roll)
	if s.fan:
		n["fan_blades"].rotate_x(dt * 34.0)
	# elevador
	var moving := absf(lift_goal - lift) > 0.001
	lift = move_toward(lift, lift_goal, dt * 0.22)
	var at := (BAY + Vector3(0, lift, 0)) if on_lift else Vector3.ZERO
	if not car.position.is_equal_approx(at):
		car.position = at
	n["lift_arms"].position.y = 0.0 + lift
	n["straps"].visible = not on_lift
	n["exhaust_hose"].visible = not on_lift
	_loops["elevador_loop"].volume_db = -4.0 if moving else -80.0
	_loops["ventilador_loop"].volume_db = lerpf(_loops["ventilador_loop"].volume_db, -8.0 if s.fan else -60.0, minf(dt * 3.0, 1.0))
	_loops["oficina_loop"].volume_db = -20.0
	_loops["vidro_loop"].position = car.position + Vector3(0, 1, 0)
	_loops["vidro_loop"].volume_db = -12.0 if car.is_moving_window() else -80.0
	fx.atualiza(dt)
	# som: dentro da cabine fica abafado; porta ou vidro aberto deixa entrar
	var inside := cam.mode == "motorista"
	sound.cabin = lerpf(sound.cabin, 1.0 if inside else 0.0, minf(dt * 9.0, 1.0)); sound.janela = car.janela_som(); sound.capo = car.open.get("hood", 0.0)
	sound.update(sim, s.damage.wear)
	ambiente.sala("oficina", AABB(Vector3(-5.5, 0, -7.5), Vector3(14.5, 4.6, 15.0)), car.global_position, dt)
	if _t > 0.1:
		_t = 0.0
		var t := s.telemetry
		if s.dyno.phase == "puxada":
			for g in [graph_wall, graph_desk]:
				g.live.append([t.rpm, t.power_engine, t.torque]); g.queue_redraw()
		tele_desk.text = "%s rpm   %s km/h   marcha %s\n\nPotência    %s cv   (roda %s)\nTorque      %s\n%s %s bar\n\nÁgua %s °C    Óleo %s °C\nAdmissão %s °C    Escape %s °C" % [App.num(t.rpm), App.num(t.speed), t.gear, App.num(t.power_engine), App.num(t.power_wheel), App.torque_text(t.torque), "Coletor     " if s.sim.engine.cfg.aspirated else "Turbo       ", App.num(t.boost, 2), App.num(t.coolant), App.num(t.oil), App.num(t.iat), App.num(t.egt)]
