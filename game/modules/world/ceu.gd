class_name Ceu
extends Node3D
## Sol, lua, nuvens, neblina e chuva. A hora corre; o clima muda aos poucos.

const CLIMAS := {      # nuvens, cinza, chuva, neblina por metro, força do sol, vento
	"limpo": [0.28, 0.0, 0.0, 0.00010, 1.0, 1.0], "nublado": [0.80, 0.70, 0.0, 0.00022, 0.28, 1.4], "garoa": [0.92, 0.85, 0.28, 0.0016, 0.18, 1.2],
	"chuva": [1.0, 0.95, 0.65, 0.0010, 0.10, 2.0], "temporal": [1.0, 1.0, 1.0, 0.0022, 0.05, 3.2], "neblina": [0.85, 0.90, 0.0, 0.011, 0.14, 0.4],
}
const NOMES := {"limpo": "Tempo limpo", "nublado": "Nublado", "garoa": "Garoa", "chuva": "Chuva", "temporal": "Temporal", "neblina": "Neblina"}
const ENCHARCA := {"garoa": 0.45, "chuva": 0.85, "temporal": 1.0}      ## até onde a pista chega a molhar
## para onde o tempo costuma ir quando muda sozinho; nome repetido pesa mais no sorteio
const SEGUE := {"limpo": ["limpo", "limpo", "nublado", "neblina"], "nublado": ["limpo", "limpo", "garoa", "chuva", "nublado"], "garoa": ["nublado", "chuva", "limpo"], "chuva": ["garoa", "temporal", "nublado"], "temporal": ["chuva", "garoa"], "neblina": ["limpo", "nublado"]}
signal trovao(distancia: float)
const HORA_S := 120.0            ## segundos reais por hora do jogo
var hora := 9.0
var clima := "limpo"
var _sorteou := false
var corre := true
var muda := false                ## o tempo vira sozinho de tempos em tempos
var _vira := 420.0
var _raio_em := 12.0
var _raio := 0.0
var _soa := []                   ## trovões a caminho: [segundos que faltam, distância]
var molhado := 0.0
var noite := 0.0
var coberto := false               ## dentro de túnel: não chove e a luz do céu quase não entra
var _cob := 0.0
var env := Environment.new()
var sol := DirectionalLight3D.new()
var chuva := GPUParticles3D.new()
var _mat := ShaderMaterial.new()
var _v := [0.28, 0.0, 0.0, 0.0001, 1.0, 1.0]
var _t := 0.0
var _tempo := 0.0
var _teto: GPUParticlesCollisionBox3D


func _ready() -> void:
	_mat.shader = load("res://modules/world/desenho/ceu.gdshader")
	var sky := Sky.new()
	sky.sky_material = _mat
	sky.radiance_size = Sky.RADIANCE_SIZE_128
	sky.process_mode = Sky.PROCESS_MODE_INCREMENTAL
	env.background_mode = Environment.BG_SKY
	env.sky = sky
	env.ambient_light_source = Environment.AMBIENT_SOURCE_SKY
	env.reflected_light_source = Environment.REFLECTION_SOURCE_SKY
	env.tonemap_mode = Environment.TONE_MAPPER_AGX
	env.tonemap_exposure = 1.15
	env.glow_enabled = true
	env.glow_intensity = 0.4
	env.glow_bloom = 0.01
	env.glow_hdr_threshold = 1.5
	env.fog_enabled = true
	env.fog_aerial_perspective = 0.4
	env.adjustment_enabled = true
	env.adjustment_contrast = 1.05
	env.adjustment_saturation = 1.08
	var we := WorldEnvironment.new()
	we.environment = env
	add_child(we)
	sol.shadow_enabled = true
	sol.light_angular_distance = 0.0
	sol.shadow_blur = 0.8; sol.shadow_bias = 0.04; sol.shadow_normal_bias = 1.0          # com a folga de fábrica a sombra nascia afastada do pneu
	sol.directional_shadow_mode = DirectionalLight3D.SHADOW_PARALLEL_4_SPLITS
	sol.directional_shadow_blend_splits = true
	sol.directional_shadow_fade_start = 0.85
	add_child(sol)
	_monta_chuva()
	salta(hora, clima)


func _monta_chuva() -> void:
	chuva.amount = 5000
	chuva.lifetime = 0.75
	chuva.preprocess = 0.75
	chuva.visibility_aabb = AABB(Vector3(-16, -14, -16), Vector3(32, 24, 32))
	chuva.transform_align = GPUParticles3D.TRANSFORM_ALIGN_Z_BILLBOARD_Y_TO_VELOCITY
	var pm := ParticleProcessMaterial.new()
	pm.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_BOX
	pm.emission_box_extents = Vector3(11, 1.0, 11)
	pm.direction = Vector3(0.12, -1, 0.05)
	pm.spread = 2.0
	pm.initial_velocity_min = 13.0
	pm.initial_velocity_max = 16.0
	pm.gravity = Vector3.ZERO
	pm.collision_mode = ParticleProcessMaterial.COLLISION_HIDE_ON_CONTACT
	chuva.process_material = pm
	var q := QuadMesh.new()
	q.size = Vector2(0.011, 0.55)
	var m := ShaderMaterial.new()
	m.shader = load("res://modules/world/desenho/chuva.gdshader")
	q.material = m
	chuva.draw_pass_1 = q
	chuva.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	chuva.emitting = false
	add_child(chuva)


## A chuva não entra na cabine: uma caixa presa no carro apaga as gotas.
func cobre(carro: Node3D, medida: Vector3) -> void:
	_teto = GPUParticlesCollisionBox3D.new()
	_teto.size = medida
	_teto.position = Vector3(0, medida.y * 0.5, 0)
	carro.add_child(_teto)


func salta(h: float, c: String) -> void:
	hora = fposmod(h, 24.0)
	clima = c if CLIMAS.has(c) else "limpo"
	_v = CLIMAS[clima].duplicate()
	molhado = ENCHARCA.get(clima, 0.0)
	Solo.sorte = randf() * 40.0; RenderingServer.global_shader_parameter_set("mundo_sorte", Solo.sorte)
	_aplica()


func proximo() -> String:
	var k: Array = CLIMAS.keys()
	if muda:
		muda = false; clima = k[0]
	elif clima == k[-1]:
		muda = true; _vira = randf_range(240.0, 540.0)
	else:
		clima = k[k.find(clima) + 1]
	return "O tempo muda sozinho" if muda else String(NOMES[clima])


func relogio() -> String:
	return "%02d:%02d" % [int(hora), int(fposmod(hora, 1.0) * 60.0)]


func atualiza(dt: float, camera: Vector3, vel: Vector3) -> void:
	if corre:
		hora = fposmod(hora + dt / HORA_S, 24.0)
	_tempo += dt
	var alvo: Array = CLIMAS[clima]
	for i in 6:
		_v[i] = lerpf(_v[i], alvo[i], 1.0 - exp(-dt * 0.25))
	if muda and dt > 0.0:
		_vira -= dt
		if _vira <= 0.0:
			_vira = randf_range(240.0, 540.0); clima = SEGUE[clima].pick_random()
	# a rua molha rápido e seca devagar, mais depressa com sol
	var ate: float = ENCHARCA.get(clima, 0.0)
	if ate > 0.0 and molhado < .08 and not _sorteou:          # cada chuva amolece trechos diferentes
		Solo.sorte = randf() * 40.0; RenderingServer.global_shader_parameter_set("mundo_sorte", Solo.sorte); _sorteou = true
	elif ate == 0.0: _sorteou = false
	molhado = move_toward(molhado, ate, dt * (0.05 * float(_v[2]) if ate > molhado else 0.004 + 0.004 * float(_v[4])))
	_raios(dt)
	_cob = move_toward(_cob, 1.0 if coberto else 0.0, dt * 1.4)
	chuva.emitting = _v[2] > 0.12 and not coberto
	chuva.visible = _cob < 0.5
	chuva.amount_ratio = clampf(_v[2], 0.05, 1.0)
	chuva.global_position = camera + Vector3(0, 7.0, 0) + vel * 0.45
	_t -= dt
	if _t <= 0.0:                      # o céu alimenta os reflexos: cinco vezes por segundo basta
		_t = 0.2
		_aplica()


## Clarão curto e o trovão depois, com o atraso da distância. Nunca mais de um a cada oito segundos.
func _raios(dt: float) -> void:
	if clima == "temporal" and _v[2] > 0.85 and dt > 0.0:
		_raio_em -= dt
		if _raio_em <= 0.0:
			_raio_em = randf_range(8.0, 26.0); _raio = 1.0
			var d := randf_range(500.0, 3200.0); _soa.append([d / 340.0, d])
	for q in _soa.duplicate():
		q[0] -= dt
		if q[0] <= 0.0:
			_soa.erase(q); trovao.emit(q[1])
	if _raio > 0.0:
		_raio = maxf(_raio - dt * 3.2, 0.0)
		_mat.set_shader_parameter("raio", _raio * _raio)
		env.ambient_light_energy = lerpf(1.0, 3.2, noite) + 1.6 * _raio * _raio


static func direcao(h: float) -> Vector3:
	var a := (h - 6.0) / 12.0 * PI
	return Vector3(cos(a), sin(a) * 0.96, -0.28).normalized()


func _aplica() -> void:
	var d := direcao(hora)
	noite = smoothstep(0.10, -0.08, d.y)
	var cinza: float = _v[1]
	var dia := d.y > -0.03
	var luz := d if dia else -d
	if luz.y < 0.02:
		luz.y = 0.02
	sol.basis = Basis.looking_at(-luz.normalized(), Vector3.UP if absf(luz.y) < 0.99 else Vector3.RIGHT)
	var forca := smoothstep(-0.03, 0.18, d.y) * 1.75 if dia else smoothstep(0.03, 0.25, -d.y) * 0.34
	sol.light_energy = forca * maxf(float(_v[4]), 0.0 if dia else 0.30)          # lua mais clara que a de verdade: sem poste ainda dá para ver o carro e a beira da pista
	sol.light_specular = 1.0 if dia else 0.08          # a lua não vira uma lâmpada refletida na lataria
	sol.light_color = Color("ff9a4a").lerp(Color("fff3e0"), smoothstep(0.02, 0.45, d.y)) if dia else Color("9db8ff")
	sol.shadow_opacity = 1.0 - 0.45 * cinza
	_mat.set_shader_parameter("sol", d)
	_mat.set_shader_parameter("nuvens", _v[0])
	_mat.set_shader_parameter("cinza", cinza)
	_mat.set_shader_parameter("noite", noite)
	_mat.set_shader_parameter("tempo", _tempo)
	var claro := smoothstep(-0.12, 0.25, d.y)
	var tarde := smoothstep(0.42, 0.02, d.y) * smoothstep(-0.18, 0.0, d.y) * (1.0 - cinza)
	env.fog_light_color = Color(0.016, 0.020, 0.034).lerp(Color(0.56, 0.68, 0.82).lerp(Color(0.62, 0.65, 0.68), cinza), claro).lerp(Color(0.80, 0.50, 0.34), tarde * 0.6)
	env.fog_density = _v[3]
	env.fog_sky_affect = smoothstep(0.001, 0.008, float(_v[3]))
	if _raio <= 0.0:
		env.ambient_light_energy = lerpf(1.0, 3.2, noite) * (1.0 - 0.72 * _cob * (1.0 - noite))
	# o céu puro deixa a sombra azul; o chão e as paredes devolvem luz quente, e é essa parte que entra aqui
	env.ambient_light_sky_contribution = lerpf(1.0, 0.74, claro)
	env.ambient_light_color = Color(.50, .47, .42).lerp(Color(.58, .46, .36), tarde) * lerpf(.10, 1.0, claro) * lerpf(1.0, .7, cinza)
	RenderingServer.global_shader_parameter_set("mundo_molhado", molhado)
	RenderingServer.global_shader_parameter_set("mundo_noite", maxf(noite, 0.35 * cinza * float(_v[2])))
	RenderingServer.global_shader_parameter_set("mundo_vento", _v[5])


func qualidade(i: int) -> void:
	sol.directional_shadow_max_distance = [70.0, 120.0, 190.0, 300.0][i]
	sol.directional_shadow_mode = DirectionalLight3D.SHADOW_PARALLEL_2_SPLITS if i < 2 else DirectionalLight3D.SHADOW_PARALLEL_4_SPLITS
	sol.directional_shadow_blend_splits = i >= 2
	RenderingServer.directional_shadow_atlas_set_size([2048, 2048, 4096, 8192][i], i < 3)
	RenderingServer.directional_soft_shadow_filter_set_quality([RenderingServer.SHADOW_QUALITY_HARD, RenderingServer.SHADOW_QUALITY_SOFT_LOW, RenderingServer.SHADOW_QUALITY_SOFT_LOW, RenderingServer.SHADOW_QUALITY_SOFT_MEDIUM][i])
	chuva.amount = [1500, 3000, 5000, 8000][i]
	env.glow_enabled = i >= 1
	env.ssao_enabled = i >= 2
	env.ssao_radius = 1.0
	env.ssao_intensity = 1.8
	env.ssil_enabled = false
	env.ssr_enabled = i >= 3
	env.ssr_max_steps = 40
