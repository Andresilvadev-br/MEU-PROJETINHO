class_name Visor
extends SubViewportContainer
## Visualizador 360: abre GLB direto do disco, gira, mede, mostra a malha e deixa desenhar contornos sobre a peça.

signal contorno_mudou

const VISTAS := {"livre": Vector2(-35, -18), "lado": Vector2(-90, 0), "frente": Vector2(0, 0), "tras": Vector2(180, 0), "cima": Vector2(0, -90)}

var vp := SubViewport.new()
var cam := Camera3D.new()
var alvo := Vector3.ZERO
var raio := 1.0
var dist := 3.0
var ang := VISTAS.livre
var girando := false
var desenhando := false
var vista := "livre"
var modelo: Node3D
var contorno: PackedVector2Array = []
var caixa := AABB()
var capa := Control.new()
var _arrasta := 0
var _aramado := false


func _ready() -> void:
	stretch = true
	mouse_filter = Control.MOUSE_FILTER_STOP
	RenderingServer.set_debug_generate_wireframes(true)
	vp.own_world_3d = true
	vp.msaa_3d = Viewport.MSAA_4X
	add_child(vp)
	var env := WorldEnvironment.new()
	var e := Environment.new()
	var sky := Sky.new()
	var sm := ShaderMaterial.new()          # estúdio de fotografia: painéis de luz grandes, para o metal ter o que refletir
	sm.shader = Shader.new()
	sm.shader.code = "shader_type sky;\nfloat p(vec3 d, vec3 n, vec2 t) { vec3 x = normalize(cross(vec3(0,1,0.001), n)), y = cross(n, x); float k = dot(d, n); vec2 q = vec2(dot(d, x), dot(d, y)) / max(k, .001); vec2 s = smoothstep(t + .12, t - .12, abs(q)); return k > 0. ? s.x * s.y : 0.; }\nvoid sky() { vec3 d = EYEDIR; vec3 c = mix(vec3(.10), vec3(.42, .45, .48), smoothstep(-.5, .9, d.y)); c += vec3(2.6) * p(d, normalize(vec3(.2, 1., .3)), vec2(.9, .45)); c += vec3(1.9, 1.95, 2.) * p(d, normalize(vec3(-1., .25, .9)), vec2(.35, .7)); c += vec3(1.5) * p(d, normalize(vec3(1., .2, .5)), vec2(.25, .8)); c += vec3(1.2) * p(d, normalize(vec3(.1, .1, 1.)), vec2(.9, .22)); c += vec3(1.3) * p(d, normalize(vec3(0., .3, -1.)), vec2(.9, .5)); COLOR = c; }"
	sky.sky_material = sm
	e.background_mode = Environment.BG_COLOR
	e.background_color = Color("1a1d20")
	e.sky = sky
	e.ambient_light_source = Environment.AMBIENT_SOURCE_SKY
	e.ambient_light_energy = 0.55
	e.reflected_light_source = Environment.REFLECTION_SOURCE_SKY
	e.tonemap_mode = Environment.TONE_MAPPER_AGX
	e.ssao_enabled = true
	env.environment = e
	vp.add_child(env)
	for q: Array in [[Vector3(-48, -35, 0), 1.3, true], [Vector3(-25, 130, 0), 0.5, false]]:
		var l := DirectionalLight3D.new()
		l.rotation_degrees = q[0]; l.light_energy = q[1]; l.shadow_enabled = q[2]
		vp.add_child(l)
	cam.fov = 32
	vp.add_child(cam)
	capa.mouse_filter = Control.MOUSE_FILTER_IGNORE
	capa.set_anchors_preset(Control.PRESET_FULL_RECT)
	capa.draw.connect(_desenha)
	add_child(capa)
	_poe_camera()


func abrir(p: String) -> String:
	if modelo:
		modelo.queue_free()
		modelo = null
	if p == "" or not FileAccess.file_exists(p):
		capa.queue_redraw()
		return "arquivo não encontrado"
	var doc := GLTFDocument.new()
	var st := GLTFState.new()
	if doc.append_from_file(p, st) != OK:
		return "não consegui ler o arquivo"
	modelo = doc.generate_scene(st)
	if modelo == null:
		return "o arquivo não tem modelo"
	vp.add_child(modelo)
	caixa = AABB()
	var tem := false
	var barro := StandardMaterial3D.new()          # malha ainda sem material: cinza fosco, para enxergar a forma
	barro.albedo_color = Color("6a6f75")
	barro.roughness = 0.62
	for m: MeshInstance3D in malhas():
		for i in m.mesh.get_surface_count():
			var mt := m.mesh.surface_get_material(i)
			if mt == null or mt.resource_name in ["", "material_0"]:
				m.set_surface_override_material(i, barro)
		if "_lod" in m.name or "convcol" in m.name or m.name.begins_with("tire_"):
			m.visible = false
			continue
		var b := m.global_transform * m.get_aabb()
		caixa = caixa.merge(b) if tem else b
		tem = true
	enquadrar()
	return ""


func malhas() -> Array:
	return modelo.find_children("*", "MeshInstance3D", true, false) if modelo else []


func triangulos() -> int:
	var n := 0
	for m: MeshInstance3D in malhas():
		if m.visible:
			for s in m.mesh.get_surface_count():
				n += (m.mesh.surface_get_arrays(s)[Mesh.ARRAY_INDEX] as PackedInt32Array).size() / 3
	return n


func enquadrar() -> void:
	alvo = caixa.get_center()
	raio = maxf(caixa.size.length() * 0.5, 0.01)
	dist = raio / sin(deg_to_rad(cam.fov * 0.5)) * 1.02
	_poe_camera()


func ver(v: String) -> void:
	vista = v
	ang = VISTAS[v]
	girando = false
	cam.projection = Camera3D.PROJECTION_PERSPECTIVE if v == "livre" else Camera3D.PROJECTION_ORTHOGONAL
	_poe_camera()


func aramado(on: bool) -> void:
	_aramado = on
	vp.debug_draw = Viewport.DEBUG_DRAW_WIREFRAME if on else Viewport.DEBUG_DRAW_DISABLED


func _poe_camera() -> void:
	var b := Basis.from_euler(Vector3(deg_to_rad(ang.y), deg_to_rad(ang.x), 0))
	cam.near = maxf(raio * 0.01, 0.001)
	cam.far = dist + raio * 6.0
	cam.size = raio * 2.1 * dist / (raio / sin(deg_to_rad(cam.fov * 0.5)) * 1.02) if raio > 0 else 2.0
	cam.transform = Transform3D(b, alvo + b.z * dist)
	capa.queue_redraw()


func _process(d: float) -> void:
	if girando:
		ang.x = wrapf(ang.x + d * 28.0, -180, 180)
		_poe_camera()


func _gui_input(ev: InputEvent) -> void:
	if ev is InputEventMouseButton:
		var m := ev as InputEventMouseButton
		if m.pressed and m.button_index == MOUSE_BUTTON_WHEEL_UP:
			dist *= 0.9
			_poe_camera()
		elif m.pressed and m.button_index == MOUSE_BUTTON_WHEEL_DOWN:
			dist *= 1.1
			_poe_camera()
		elif desenhando and m.pressed and m.button_index == MOUSE_BUTTON_LEFT:
			contorno.append(_plano(m.position))
			capa.queue_redraw()
			contorno_mudou.emit()
		elif desenhando and m.pressed and m.button_index == MOUSE_BUTTON_RIGHT and contorno.size():
			contorno.remove_at(contorno.size() - 1)
			capa.queue_redraw()
			contorno_mudou.emit()
		else:
			_arrasta = m.button_index if m.pressed else 0
		accept_event()
	elif ev is InputEventMouseMotion and _arrasta:
		var r: Vector2 = ev.relative
		if _arrasta == MOUSE_BUTTON_LEFT and not desenhando:
			if vista != "livre":
				vista = "livre"
				cam.projection = Camera3D.PROJECTION_PERSPECTIVE
			ang.x = wrapf(ang.x - r.x * 0.35, -180, 180)
			ang.y = clampf(ang.y - r.y * 0.35, -89, 89)
			girando = false
		else:
			alvo -= (cam.basis.x * r.x - cam.basis.y * r.y) * dist * 0.0009
		_poe_camera()


## Pixel -> par de coordenadas do Studio na vista atual, em metros. GLB (x, y, z) = Studio (y, z, -x).
func _plano(p: Vector2) -> Vector2:
	var w := cam.project_position(p, dist)
	match vista:
		"lado": return Vector2(-w.z, w.y)
		"cima": return Vector2(-w.z, w.x)
	return Vector2(w.x, w.y)


func _tela(q: Vector2) -> Vector2:
	var w := Vector3(q.x, q.y, alvo.z)
	if vista == "lado":
		w = Vector3(alvo.x, q.y, -q.x)
	elif vista == "cima":
		w = Vector3(q.y, alvo.y, -q.x)
	return cam.unproject_position(w)


func _desenha() -> void:
	if not modelo:
		capa.draw_string(Style.font(400), Vector2(size.x * 0.5 - 170, size.y * 0.5), "Nada aberto. Escolha ou arraste um arquivo.", HORIZONTAL_ALIGNMENT_LEFT, -1, 17, Style.DIM)
		return
	if desenhando and contorno.size():
		var t := PackedVector2Array()
		for q in contorno:
			t.append(_tela(q))
		if t.size() > 2:
			if Geometry2D.triangulate_polygon(t).size():
				capa.draw_colored_polygon(t, Color(Style.GREEN, 0.22))
			t.append(t[0])
		if t.size() > 1:
			capa.draw_polyline(t, Style.YELLOW, 2.0, true)
		for q in t:
			capa.draw_circle(q, 5.0, Style.YELLOW)


func foto() -> Image:
	return vp.get_texture().get_image()
