class_name Rua
extends Node3D
## O que toda direção fora da oficina tem em comum: carro, comandos, câmera, céu, sons e interface.
## O carro é a mesma Session da oficina; só muda o chão em que ele pisa.

var s := Session.new()
var car: VehicleView
var fx: CarFx
var sound: SoundRig
var ambiente: AmbienteSom
var _cinto := false            ## o cinto estala uma vez, na primeira vez que você senta
var cam := CameraRua.new()
var ceu := Ceu.new()
var entorno := Entorno.new()      ## luz e reflexo do lugar, para o carro
var deck := MediaDeck.new()
var hud: HudRua
var chao: Chao
var cluster: Cluster
var pronto := false
var parado := false            ## pausa ou mapa na tela
var tempo_ms := 0              ## quanto levou para entrar
var mao := Condutor.new()
var _tecla := true             ## último comando veio do teclado, não de alavanca
var piloto := []               ## testes: [acelera, freia, vira, direto] no lugar do teclado
var marcas := Marcas.new()
var detritos := Detritos.new()
var _escorrega := [0.0, 0.0, 0.0, 0.0]
var _suja := -1.0
var _escuro := false
var _farol_mao := false
var _puxou := false
var _canta := 0.0              ## quanto o pior pneu está escorregando
var _loops := {}
var _poeira := []
var _re_t := 0.0
var _arrasta := false
var _acorda := 0.0
var _aviso_chuva := false
var _avisou_atola := false


## As filhas dizem onde pisar, onde começar e como passar de metros do mundo para posição do jogo.
func _monta_chao() -> void:
	pass


func _largada() -> Array:
	return [0.0, 0.0, 0.0]


func para_jogo(x: float, y: float, z: float) -> Vector3:
	return Vector3(x, z, -y)


func do_jogo(p: Vector3) -> Vector2:
	return Vector2(p.x, -p.z)


func _espera_chao(_x: float, _y: float) -> void:
	pass


func _passo(_dt: float) -> void:
	pass


func _titulo() -> String:
	return "Preparando a pista…"


func _ready() -> void:
	get_tree().auto_accept_quit = false
	App.cortina.mostra(_titulo())
	await get_tree().process_frame
	await get_tree().process_frame
	var t0 := Time.get_ticks_msec()
	s.paused = true
	add_child(s)
	if not s.open(App.vehicle_id):
		App.cortina.falha("O pacote do veículo está incompleto:\n" + "\n".join(s.pkg.errors)); return
	add_child(ceu)
	add_child(entorno)
	_monta_chao()
	var p := _largada()
	await _espera_chao(p[0], p[1])
	s.sim.on_dyno = false
	s.sim.chao = chao
	s.sim.poe(p[0], p[1], p[2])
	if not _monta_carro():
		App.cortina.falha("Não consegui carregar o modelo 3D do veículo."); return
	cam.car = car; cam.sim = s.sim; cam.chao = chao; cam.para_mundo = do_jogo
	add_child(cam)
	cam.poe("perseguicao")
	hud = HudRua.new(); add_child(hud); hud.setup(self)
	s.message.connect(hud.toast)
	App.toast.connect(hud.toast)
	s.event.connect(_som)
	App.settings_changed.connect(qualidade)
	App.settings_changed.connect(_ajudas)
	_ajudas()
	qualidade()
	s.fan = false
	s.paused = false
	s.start_engine()
	s.sim.engine.reset_temperatures(true)         # chega à rua com o motor já quente
	tempo_ms = Time.get_ticks_msec() - t0
	pronto = true
	car.no_mundo(s.sim, para_jogo)
	cam.segue(0.016)
	await get_tree().process_frame
	App.cortina.some()
	for a in OS.get_cmdline_user_args():
		if a == "--roteiro=rua_oficina":
			if not get_tree().root.has_node("RoteiroOficina"):
				var o: Node = load("res://tests/roteiro_oficina.gd").new(); o.name = "RoteiroOficina"; get_tree().root.add_child.call_deferred(o)
		elif a.begins_with("--roteiro=rua"):
			var n: Node = load("res://tests/roteiro_rua.gd").new(); n.set("rua", self); n.set("o_que", a.get_slice("=", 1)); add_child(n)


func _monta_carro() -> bool:
	car = VehicleView.new()
	add_child(car)
	if not car.setup(s.pkg):
		return false
	car.set_build(s.build, s.resolved)
	car.set_custom(s.state.custom); car.poe_posto(App.settings.posto.get(s.pkg.id, {}))
	car.custom.ride_m = float(car.custom.ride) / 1000.0 if s.build.suspension == "susp_coil" else 0.0
	sound = SoundRig.new()
	sound.qualidade = int(App.settings.som_qualidade); sound.cadencia = 8000
	car.add_child(sound)
	ambiente = AmbienteSom.new(sound, chao, para_jogo)
	if sound.setup(s.pkg.sound, car.pontos_som()):
		sound.set_parts(s.resolved.sound)
		sound.start()
	car.na_rua = true
	_tecla = not App.controle.em_uso
	App.controle.caiu.connect(func(): if not parado: hud.pausa())
	for m: VisualInstance3D in car.find_children("*", "GeometryInstance3D", true, false):
		if m.layers != 0:
			m.layers = VehicleView.CAMADA_LUZ
	fx = CarFx.new(); car.add_child(fx); fx.setup(s, car)
	car.add_child(deck)
	cluster = Cluster.do_carro(s.pkg); cluster.s = s
	car.screen_quad("screen_cluster", _tela(cluster.tamanho(), cluster).get_texture())
	var ms := MediaScreen.new(); ms.deck = deck; ms.s = s; ms.relogio = ceu.relogio
	if car.nodes.has("screen_center"): car.screen_quad("screen_center", _tela(Vector2i(1048, 568), ms).get_texture())
	App.peso_lata = lerpf(1.09, 0.93, clampf((float(s.resolved.chassis.mass) - 1050.0) / 700.0, 0.0, 1.0))
	for n in ["chuva_loop", "buzina_loop", "vidro_loop"]:
		var a := AudioStreamPlayer3D.new(); var w: AudioStreamWAV = load("res://audio/%s.wav" % n).duplicate()
		w.loop_mode = AudioStreamWAV.LOOP_FORWARD; w.loop_end = int(w.get_length() * w.mix_rate)
		a.stream = w; a.bus = &"Efeitos"; a.unit_size = 6.0; a.volume_db = -80.0; a.position = Vector3(0, 1.4, 0) if n == "chuva_loop" else Vector3(0, 0.6, -1.9)
		if n == "buzina_loop": a.pitch_scale = float(s.pkg.sound.get("acustica", {}).get("buzina", 1.0))
		car.add_child(a); a.play(); _loops[n] = a
	var d: Dictionary = s.resolved.chassis
	ceu.trovao.connect(func(d: float): App.sfx("trovao", null, null, lerpf(-2.0, -17.0, clampf(d / 3200.0, 0.0, 1.0)) - (5.0 if cam.mode == "motorista" else 0.0)))
	ceu.cobre(car, Vector3(d.get("width", 1.8) * 0.96, 1.5, d.get("length", 4.3) * 0.98))
	_monta_poeira(); add_child(detritos); detritos.monta(car, s.sim, 48)
	add_child(marcas); marcas.monta(4000)
	_lataria()
	return true


func _tela(t: Vector2i, c: Control) -> SubViewport:
	var v := SubViewport.new(); v.size = t; v.disable_3d = true; v.render_target_update_mode = SubViewport.UPDATE_WHEN_VISIBLE
	c.theme = Style.theme(); c.size = t; v.add_child(c); add_child(v)
	return v


## Tufo de poeira: bola macia roída por ruído, para a nuvem não parecer feita de bolinhas.
static var _tufo: ImageTexture
static func _nuvem() -> ImageTexture:
	if _tufo: return _tufo
	var r := FastNoiseLite.new(); r.noise_type = FastNoiseLite.TYPE_SIMPLEX_SMOOTH; r.frequency = .028; r.fractal_octaves = 4; r.seed = 7
	var im := Image.create(96, 96, true, Image.FORMAT_RGBA8)
	for y in 96:
		for x in 96:
			var d := Vector2(x - 47.5, y - 47.5).length() / 47.5; var n := r.get_noise_2d(x, y) * .5 + .5
			var a := smoothstep(1.0, .15, d + (n - .5) * .9) * smoothstep(1.0, .8, d); var l := .80 + .35 * (n - .5) - .12 * (y / 96.0)
			im.set_pixel(x, y, Color(l, l, l, a * (.55 + .45 * n)))
	im.generate_mipmaps(); _tufo = ImageTexture.create_from_image(im); return _tufo


## Terra, areia e mato levantam poeira; no asfalto, só o pneu que escorrega solta fumaça.
func _monta_poeira() -> void:
	var tx := _nuvem()
	for i in 4:
		var p := GPUParticles3D.new(); p.amount = 40; p.lifetime = 2.4; p.local_coords = false; p.visibility_aabb = AABB(Vector3(-40, -6, -40), Vector3(80, 20, 80))
		var pm := ParticleProcessMaterial.new(); pm.angle_min = -180.0; pm.angle_max = 180.0; pm.angular_velocity_min = -25.0; pm.angular_velocity_max = 25.0; pm.direction = Vector3(0, .5, 1); pm.spread = 35.0; pm.initial_velocity_min = .4; pm.initial_velocity_max = 1.6; pm.gravity = Vector3(0, .15, 0); pm.damping_min = .5; pm.damping_max = 1.2; pm.scale_min = .5; pm.scale_max = 1.1
		var cv := Curve.new(); cv.max_value = 4.0; cv.add_point(Vector2(0, .7)); cv.add_point(Vector2(.3, 2.2)); cv.add_point(Vector2(1, 4.0)); var ct := CurveTexture.new(); ct.curve = cv; pm.scale_curve = ct
		var gr := Gradient.new(); gr.set_color(0, Color.WHITE); gr.set_color(1, Color(1, 1, 1, 0)); var gt := GradientTexture1D.new(); gt.gradient = gr; pm.color_ramp = gt
		p.process_material = pm
		var q := QuadMesh.new(); q.size = Vector2(.95, .95)
		var m := ShaderMaterial.new(); m.shader = preload("res://modules/world/desenho/poeira.gdshader"); m.set_shader_parameter("nuvem", tx)
		q.material = m; p.draw_pass_1 = q; p.emitting = false
		p.position = Vector3(-s.sim.py[i], .08, car._cg - s.sim.px[i])
		car.add_child(p); _poeira.append([p, m, pm])


const COR_PISO := {0: Color(.42, .38, .26), 4: Color(.74, .56, .41), 6: Color(.88, .81, .67), 8: Color(.75, .80, .84), 10: Color(.30, .21, .14), 11: Color(.76, .70, .62)}
func _solta_poeira() -> void:
	var v := absf(s.sim.vx); _canta = 0.0
	for i in 4:
		var piso: int = s.sim.piso[i]
		var fora := COR_PISO.has(piso)
		var esc := clampf((maxf(absf(s.sim.kappa[i]) * 1.6, absf(s.sim.alpha[i])) - .22) * 2.5, 0.0, 1.0) if v + absf(s.sim.w[i]) * .3 > 2.5 and s.sim.fz[i] > 200.0 else 0.0
		_canta = maxf(_canta, esc); _escorrega[i] = esc
		var k := (clampf((v - 4.0) / 16.0, 0.0, 1.0) + esc) * (1.0 - ceu.molhado) if fora else esc
		if ceu.molhado > .4 and v > 12.0 and not fora:          # spray da pista molhada
			k = maxf(k, clampf((v - 12.0) / 22.0, 0.0, .8) * ceu.molhado)
		var g: GPUParticles3D = _poeira[i][0]
		g.emitting = k > .05
		g.amount_ratio = clampf(k + (.45 if fora else 0.0), .05, 1.0)
		var c: Color = COR_PISO.get(piso, Color(.86, .87, .89))
		var agua: bool = not fora and ceu.molhado > .4
		_poeira[i][1].set_shader_parameter("cor", Color(c, clampf(.30 + k * .6 if fora else k * (.42 if agua else .62), 0.0, .8)))
		# quanto mais rápido, mais a nuvem é puxada para trás do carro e mais alto ela sobe; o vento leva
		var pm: ParticleProcessMaterial = _poeira[i][2]
		pm.initial_velocity_max = 1.2 + v * (.10 if fora else .16 if agua else .03); pm.spread = 35.0 if not agua else 22.0
		pm.gravity = Vector3(ceu._v[5] * .5, .25 if fora else -1.6 if agua else .5, ceu._v[5] * .2)


# ---------- laço
func _process(dt: float) -> void:
	if not pronto:
		return
	dt = minf(dt, 0.1)
	_comandos(dt)
	_passo(dt)                              # o mundo carrega e anda antes de o carro ser desenhado
	var sim := s.sim
	chao.agua = ceu.molhado
	car.sync(sim, dt, s.damage.vibration)
	car.no_mundo(sim, para_jogo); car.pisa(sim.no_ar); car.escuro = maxf(ceu.noite, maxf(ceu._cob, float(ceu._v[1]) * .35))
	cam.segue(dt)
	var vel := Basis(Vector3.UP, sim.yaw - PI / 2) * Vector3(-sim.vy, 0, -sim.vx)
	ceu.atualiza(dt if not parado else 0.0, cam.cam.global_position, vel)
	entorno.atualiza(dt, car.global_position, vel, absf(ceu._cob - .5) < .49)
	fx.vento = -vel
	fx.atualiza(dt)
	_solta_poeira()
	detritos.atualiza(s.sim, ceu.molhado, _escorrega)
	App.controle.treme(dt, Vector2(_canta * .5, clampf(cam._aspero * 9.0, 0.0, .7)) if not parado else Vector2.ZERO)
	if not parado: marcas.atualiza(sim, para_jogo, chao.agua, dt)
	_suja_carro(dt)
	_farol_auto()
	_sons(dt)
	if sim.batida > 0.8:
		var f := sim.batida
		_amassa(f)
		cam.tranco(f)
		App.sfx("batida", car.global_position + Vector3(0, .6, 0), car, clampf(-20.0 + f * 2.2, -20.0, 4.0))
		if f > 2.0: App.controle.pancada(f)
	sim.batida = 0.0
	_atolou()
	hud.atualiza(dt)


## Farol automático: acende ao escurecer, na chuva e na neblina. Quem mexe no botão manda até a luz do dia mudar de novo.
func _farol_auto() -> void:
	var escuro: bool = ceu.noite > (.25 if _escuro else .35) or ceu._v[2] > .15 or ceu._v[3] > .004 or ceu.coberto
	if escuro == _escuro:
		return
	_escuro = escuro
	if App.settings.farol_auto and (not _farol_mao or escuro):
		s.lights.low = escuro
		if not escuro: s.lights.high = false
	_farol_mao = false


func _lataria() -> void:
	_suja = s.state.get("sujeira", 0.0)
	car.set_lataria(s.state.get("lataria", []), _suja, s.state)


## Cada chão: [até onde suja a roda seco, molhado, metros para chegar lá, poeira, cor do barro]
const SUJA_PISO := {0: [.30, .75, 700.0, .5, Color(.105, .085, .045)], 4: [.42, 1.0, 420.0, 1.0, Color(.200, .092, .048)], 6: [.28, .45, 500.0, .6, Color(.42, .34, .235)], 10: [1.0, 1.0, 90.0, .5, Color(.105, .066, .040)], 11: [.25, .60, 900.0, .8, Color(.27, .235, .20)]}
var _suja_vista := [0.0, 0.0, 0.0, 0.0, 0.0]


## Cada roda se suja no chão em que pisa e joga o barro na própria caixa. Asfalto limpa devagar; chuva e água lavam.
func _suja_carro(dt: float) -> void:
	var st: Dictionary = s.state; var d := absf(s.sim.vx) * dt
	var b: Array = st.get_or_add("barro", [0.0, 0.0, 0.0, 0.0]); var c: Array = st.get_or_add("barro_cor", [.16, .08, .045])
	if not st.has("barro_sorte"): st.barro_sorte = randf() * 50.0
	var po := 0.0; var mole := false; var agua := false
	for i in 4:
		var piso: int = s.sim.piso[i]
		# roda patinando gasta chão mesmo com o carro parado
		var anda := maxf(d, absf(s.sim.w[i]) * .32 * dt * float(_escorrega[i])) if s.sim.fz[i] > 200.0 else 0.0
		if SUJA_PISO.has(piso):
			var q: Array = SUJA_PISO[piso]; mole = true; agua = agua or piso == 10
			var teto := lerpf(q[0], q[1], ceu.molhado)
			if b[i] < teto: b[i] = lerpf(b[i], teto, 1.0 - exp(-anda / float(q[2])))
			po += float(q[3]) * .25 * (1.0 - .6 * ceu.molhado)
			var k := (1.0 - exp(-anda / 160.0)) * .25; var cor: Color = q[4]
			for n in 3: c[n] = lerpf(c[n], cor[n], k)
		elif piso == 8:
			agua = true; b[i] = lerpf(b[i], minf(b[i], .25), 1.0 - exp(-anda / 25.0))
		else:
			b[i] = lerpf(b[i], minf(b[i], .06), 1.0 - exp(-anda / lerpf(6000.0, 1400.0, ceu.molhado)))
	var x: float = st.get("sujeira", 0.0) + d * (po * .00045 + .000006)
	if not mole: x -= dt * .006 * ceu.molhado
	st.sujeira = clampf(x, 0.0, 1.0)
	var u: float = st.get("umido", 0.0); var pede := maxf(ceu.molhado, 1.0 if agua else 0.0)
	st.umido = move_toward(u, pede, dt * (.35 if pede > u else .008))
	var v := [st.sujeira, b[0] + b[1], b[2] + b[3], st.umido, c[0]]
	for i in 5:
		if absf(v[i] - _suja_vista[i]) > (.012 if i < 3 else .05):
			_suja_vista = v; _lataria(); return


## Amassa a chapa no ponto da batida, na proporção da pancada. Encostar de leve não deixa marca.
func _amassa(f: float) -> void:
	if f < 2.2:
		return
	var e := s.sim.batida_em; var d := s.sim.batida_dir
	s.amassa(-e.y, .62, car._cg - e.x, Vector3(-d.y, 0, -d.x), clampf((f - 1.6) * .0055, .004, .055))
	_lataria()
	App.mark_dirty()


func _sons(dt: float) -> void:
	var dentro := cam.mode == "motorista"; cluster.por_s = 30.0 if dentro else 6.0
	sound.cabin = lerpf(sound.cabin, 1.0 if dentro else 0.0, minf(dt * 9.0, 1.0)); sound.janela = car.janela_som(); sound.capo = car.open.get("hood", 0.0)
	sound.chuva = ceu._v[2] * (1.0 - ceu._cob)
	sound.update(s.sim, s.damage.wear)
	ambiente.rua(s.sim, dt)
	deck.powered = s.ignition != Session.IGN_OFF
	deck.sub = int(car.custom.get("subwoofer", 0)) == 1
	deck.outside = 0.0 if dentro else 1.0 - car.any_open()
	var ch: float = ceu._v[2] * (1.0 - ceu._cob)
	_loops.chuva_loop.volume_db = linear_to_db(maxf(ch * (.35 if dentro else .5), .0001))      # a chuva ao redor; a que bate na lata é do som do carro
	_loops.vidro_loop.volume_db = -14.0 if car.is_moving_window() else -80.0
	if dentro and not _cinto:
		_cinto = true; App.sfx("cinto", car.global_position + Vector3(0, .9, 0), car, -4.0)
	_loops.buzina_loop.volume_db = 0.0 if not parado and s.ignition != Session.IGN_OFF and Input.is_action_pressed("buzina") else -80.0


func _som(k: String) -> void:
	if k == "erro":
		App.sfx("ui_erro")
	else:
		App.sfx(k, car.to_global(Vector3(0, .8, -.2)), car, -4.0 if k.begins_with("seta") else 0.0)


# ---------- comandos
## Pedais e direção. acelera, freia e vira já vêm de 0 a 1 (vira de -1 a 1, positivo à esquerda).
func _comandos(dt: float) -> void:
	var sim := s.sim
	if parado:
		sim.pedal = 0.0
		return
	if not piloto.is_empty():
		dirige(dt, piloto[0], piloto[1], piloto[2]); return
	var vol: bool = App.settings.volante.ligado and not Input.get_connected_joypads().is_empty()
	var g := 0.0; var b := 0.0; var st := 0.0
	if vol:
		var tec := func(a: String) -> float: return 1.0 if Input.is_physical_key_pressed(App.bindings[a].key) else 0.0
		g = maxf(App.eixo_volante("acel"), tec.call("acelerar")); b = maxf(App.eixo_volante("freio"), tec.call("frear")); st = App.eixo_volante("giro")
	else:
		g = Input.get_action_strength("acelerar"); b = Input.get_action_strength("frear"); st = Input.get_axis("direita", "esquerda")
		if not _tecla:
			st = Condutor.alavanca(st, 0.0, App.settings.direcao.curva)
	if sim.pe_proprio:
		var e := Input.get_action_strength("embreagem")
		if vol: e = maxf(e, App.eixo_volante("embreagem"))
		sim.clutch_pedal = e if vol else move_toward(sim.clutch_pedal, e, dt * (9.0 if e > sim.clutch_pedal else 2.6))      # num botão, soltar leva 0,4 s: o acelerador faz o resto
	dirige(dt, g, b, st, vol)


func dirige(dt: float, g: float, b: float, st: float, direto := false) -> void:
	var sim := s.sim
	var gb := sim.gearbox
	var v := sim.vx
	if g > 0.1 and not sim.engine.running and not sim.engine.starter and _acorda <= 0.0 and sim.fuel_l > 0.02 and absf(v) < 3.0:
		if not gb.selector in [Gearbox.Sel.P, Gearbox.Sel.N] and not (gb.kind == "manual" and (sim.clutch_pedal > 0.6 or not sim.pe_proprio)):
			s.select(Gearbox.Sel.N)
		s.start_engine(); _acorda = 3.0
	_acorda = maxf(_acorda - dt, 0.0)
	if App.settings.re_auto and sim.engine.running and not (gb.kind == "manual" and sim.pe_proprio):
		if g > 0.1 and (gb.selector == Gearbox.Sel.P or gb.selector == Gearbox.Sel.N and not (gb.kind == "manual" and gb.manda)):
			s.select(Gearbox.Sel.D)
		if g > 0.1 and sim.handbrake and not Input.is_action_pressed("freio_mao"):
			sim.handbrake = false
		if gb.selector == Gearbox.Sel.R:
			if g > 0.1 and v > -0.6:
				s.select(Gearbox.Sel.D)
			else:
				var x := g; g = b; b = x          # de ré, o pedal de frear anda para trás
		elif gb.selector in [Gearbox.Sel.D, Gearbox.Sel.M] and b > 0.3 and g < 0.05 and absf(v) < 0.4:
			_re_t += dt
			if _re_t > 0.35:
				s.select(Gearbox.Sel.R); _re_t = 0.0
		else:
			_re_t = 0.0
	if direto:
		sim.pedal = g; sim.brake = b
		sim.steer = st
		return
	mao.pedais(dt, sim, g, b, _tecla)
	mao.vira(dt, sim, st, _tecla)


## Ajudas e sensibilidade escolhidas nas configurações.
func _ajudas() -> void:
	var d: Dictionary = App.settings.direcao
	mao.ajuda = int(d.volta)
	mao.pressa = float(d.teclado if _tecla else d.controle)
	Condutor.aplica(s.sim, d)
	s.sim.gearbox.manda = int(App.settings.manual) > 0
	s.sim.pe_proprio = s.sim.gearbox.kind == "manual" and int(App.settings.manual) == 2
	if not s.sim.pe_proprio: s.sim.clutch_pedal = 0.0


func _input(e: InputEvent) -> void:
	var t := _tecla
	if e is InputEventKey:
		t = true
	elif e is InputEventJoypadButton or (e is InputEventJoypadMotion and absf(e.axis_value) > 0.3):
		t = false
	if t != _tecla:
		_tecla = t
		if pronto:
			_ajudas()


func _unhandled_input(e: InputEvent) -> void:
	if not pronto:
		return
	if not parado and (hud.regulagem.recebe(e) or hud.comandos.recebe(e)):
		get_viewport().set_input_as_handled(); return
	if e.is_action_pressed("foto"):
		_foto(); return
	if e.is_action_pressed("pausa") or (e.is_action_pressed("ui_cancel") and (parado or e is InputEventKey)):       # dirigindo, o B do controle reduz marcha
		hud.voltar(); get_viewport().set_input_as_handled(); return
	if e.is_action_pressed("mapa"):
		hud.abre_mapa(); return
	if parado:
		return
	if e is InputEventMouseButton:
		if e.button_index in [MOUSE_BUTTON_LEFT, MOUSE_BUTTON_RIGHT]:
			_arrasta = e.pressed
		elif e.pressed and e.button_index in [MOUSE_BUTTON_WHEEL_UP, MOUSE_BUTTON_WHEEL_DOWN]:
			cam.zoom(-1.0 if e.button_index == MOUSE_BUTTON_WHEEL_UP else 1.0)
	elif e is InputEventMouseMotion and _arrasta:
		cam.arrasta(e.relative)
	elif e is InputEventKey or e is InputEventJoypadButton:
		_teclas(e)


func _teclas(e: InputEvent) -> void:
	if e.is_action("olhar_tras") and not (s.sim.pe_proprio and e.is_action("embreagem")):
		cam.tras = e.is_pressed(); return
	if e.is_action("freio_mao") and not e.is_echo():          # andando, segura só enquanto aperta; parado, liga e desliga
		if e.is_pressed():
			_puxou = absf(s.sim.vx) > 1.5
			if _puxou: s.sim.handbrake = true
			else: s.toggle_handbrake()
		elif _puxou:
			s.sim.handbrake = false; _puxou = false
		return
	var acts := _acoes()
	for k in acts:
		if InputMap.has_action(k) and e.is_action_pressed(k):          # tração só existe no menu de comandos
			get_viewport().set_input_as_handled(); acts[k].call(); return      # a ação pode trocar de cena: avisa antes


func aciona(k: String) -> void:
	_acoes()[k].call()


func _acoes() -> Dictionary:
	var L := s.lights
	return {
		"comandos": hud.comandos.abre, "telemetria": hud.tele.alterna, "grava_tele": func(): hud.toast(hud.tele.grava(), "info"), "tracao": _tracao,
		"motor": func(): s.toggle_engine(), "marcha_sobe": func(): s.shift(1), "marcha_desce": func(): s.shift(-1),
		"cambio_p": func(): s.select(Gearbox.Sel.P), "cambio_r": func(): s.select(Gearbox.Sel.R), "cambio_n": func(): s.select(Gearbox.Sel.N), "cambio_d": func(): s.select(Gearbox.Sel.D), "cambio_m": func(): s.select(Gearbox.Sel.M),
		"farol": func(): L.low = not L.low; _farol_mao = true; _som("botao"), "farol_alto": func(): L.high = not L.high; L.low = true; _farol_mao = true; _som("botao"), "seta_e": func(): L.left = not L.left; L.right = false, "seta_d": func(): L.right = not L.right; L.left = false, "alerta": func(): L.hazard = not L.hazard, "limpador": func(): L.wiper = not L.wiper; _som("botao"), "luz_teto": func(): L.dome = not L.dome; _som("botao"),
		"camera": func(): hud.toast(cam.proxima(), "info"), "centrar": cam.centra, "som": func(): deck.toggle(), "faixa_prox": func(): deck.passa(1), "faixa_ant": func(): deck.passa(-1), "modo": func(): s.next_mode(), "interface": func(): hud.visible = not hud.visible, "desempenho": func(): App.set_setting("show_fps", not App.settings.show_fps),
		"clima": func(): hud.toast(ceu.proximo(), "info"), "hora": func(): ceu.salta(ceu.hora + 1.0, ceu.clima); hud.toast(ceu.relogio(), "info"), "recolocar": recoloca, "interagir": usa, "vidros": _vidros,
		"capo": func(): _abre("hood"), "mala": func(): _abre("tailgate"), "capota": _capota, "carga": _carga, "porta": func(): _abre("door_fl"),
	}


func _tracao() -> void:
	if not s.sim.tem_4x4(): hud.toast("Este carro não tem 4x4.", "aviso"); return
	var t := (s.sim.tracao + 1) % 3
	if not s.sim.poe_tracao(t): hud.toast("Para mexer na reduzida, pare o carro.", "aviso"); return
	hud.toast("Tração: " + ["4x2", "4x4", "4x4 reduzida"][t], "info")


## Conta o que aconteceu e como sair: uma vez por atoleiro.
func _atolou() -> void:
	if s.sim.atolado == _avisou_atola: return
	_avisou_atola = s.sim.atolado
	if _avisou_atola:
		hud.toast("Atolou. Alivie o pé e tente ré e frente, sem patinar.", "aviso")
		hud.toast("Se não sair, chame o guincho: " + ("segure %s" % App.controle.texto("farol") if App.controle.em_uso else "tecla %s" % App.key_text("recolocar")), "info")


func _abre(n: String) -> void:
	if absf(s.sim.vx) > 1.0:
		hud.toast("Pare o carro primeiro.", "aviso"); return
	car.toggle(n)


func _carga() -> void:
	if not s.resolved.chassis.has("cacamba"): hud.toast("Este carro não tem caçamba.", "aviso"); return
	if absf(s.sim.vx) > 1.0: hud.toast("Pare o carro primeiro.", "aviso"); return
	hud.toast("Carga na caçamba: " + s.proxima_carga(), "info"); car.recentra(s.sim)


## A capota pode abrir e fechar com o carro andando.
func _capota() -> void:
	if car.tem_capota(): car.toggle("tonneau")
	else: hud.toast("Este carro não tem capota marítima.", "aviso")


func _vidros() -> void:
	if s.ignition == Session.IGN_OFF:
		hud.toast("Os vidros são elétricos: ligue a ignição.", "aviso"); return
	var v := 0.0 if car.goal.window_fl > .5 else 1.0
	for w in car.anim.slides:
		car.set_open(w, v)


func recoloca() -> void:
	var p := _largada()
	s.sim.poe(p[0], p[1], p[2])


func usa() -> void:
	if s.speed() < 1.0: _abre("hood")


func _foto() -> void:
	DirAccess.make_dir_recursive_absolute("user://fotos")
	var p := "user://fotos/%s.png" % Time.get_datetime_string_from_system().replace(":", "-")
	var err := get_viewport().get_texture().get_image().save_png(p)
	hud.toast("Foto salva em %s" % ProjectSettings.globalize_path(p) if err == OK else "Não consegui salvar a foto.", "ok" if err == OK else "erro")


func qualidade() -> void:
	var i: int = ["baixo", "medio", "alto", "ultra"].find(App.settings.quality)
	var vp := get_viewport()
	vp.msaa_3d = [Viewport.MSAA_DISABLED, Viewport.MSAA_2X, Viewport.MSAA_DISABLED, Viewport.MSAA_DISABLED][i]
	vp.screen_space_aa = Viewport.SCREEN_SPACE_AA_FXAA if i == 0 else Viewport.SCREEN_SPACE_AA_DISABLED
	vp.use_taa = i >= 2 and App.settings.scale >= 0.99
	vp.scaling_3d_mode = Viewport.SCALING_3D_MODE_FSR2 if App.settings.scale < 0.99 else Viewport.SCALING_3D_MODE_BILINEAR
	vp.scaling_3d_scale = App.settings.scale
	vp.mesh_lod_threshold = [4.0, 2.0, 1.0, 1.0][i]
	vp.use_occlusion_culling = true
	RenderingServer.viewport_set_positional_shadow_atlas_size(vp.get_viewport_rid(), [1024, 2048, 2048, 4096][i], true)
	ceu.qualidade(i)
	entorno.qualidade(i)
	if car: car.sombra_farol = i >= 1; car.dois_fachos = i == 3
	detritos.quantidade([14, 28, 48, 80][i])
	for q in _poeira:
		if q[0].amount != [24, 50, 90, 140][i]: q[0].amount = [24, 50, 90, 140][i]
	var nm := int([1200, 2500, 5000, 9000][i] * [.4, 1.0, 2.5][clampi(int(App.settings.rastros), 0, 2)])
	if marcas.quantas() != nm: marcas.monta(nm)


func _guarda() -> void:
	pass


func sai(cena: String) -> void:
	if not pronto:
		return
	_guarda()
	s.close()
	pronto = false
	App.vai(cena)


func _notification(w: int) -> void:
	if w == NOTIFICATION_WM_CLOSE_REQUEST:
		if s.pkg and pronto:
			_guarda()
			s.close()
		App.encerra()
