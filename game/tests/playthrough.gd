extends Node
## Roteiro automático dentro do jogo aberto: percorre telas, comandos e grava imagens.
var main: Node3D
var what := "fotos"
var fails := 0
var DIR := "res://tests/out" if OS.has_feature("editor") else "user://roteiro"      ## no executável o pacote é só de leitura


func shot(n: String, wait := 45) -> void:
	for i in wait:
		await get_tree().process_frame
	if DisplayServer.get_name() == "headless": return          # sem janela não há foto, só as conferências
	get_viewport().get_texture().get_image().save_png("%s/%s_%s.png" % [DIR, what, n])


func check(n: String, ok: bool) -> void:
	print("%s  %s" % ["OK  " if ok else "FALHOU", n])
	fails += 0 if ok else 1


func _ready() -> void:
	DirAccess.make_dir_recursive_absolute(DIR)
	await get_tree().create_timer(1.0).timeout
	if has_method("_" + what): call("_" + what)          # nome sem roteiro ("nada") só abre a cena em saves de teste
	elif what.begins_with("rua"): main._mundo()          # no executável não dá para escolher a cena: vai para a rua pelo menu


func _end() -> void:
	print("RESULTADO: %d falhas" % fails)
	App.encerra(1 if fails else 0)


func _aperta(b: int) -> void:
	for v in [true, false]:
		var e := InputEventJoypadButton.new(); e.device = 0; e.button_index = b as JoyButton; e.pressed = v; Input.parse_input_event(e); Input.flush_buffered_events()
		for i in 4: await get_tree().process_frame


## Menu e oficina só com o controle.
func _controle() -> void:
	var f := func() -> String: var o := get_viewport().gui_get_focus_owner(); return o.text if o is Button else "nada"
	await _aperta(12); check("direcional anda no menu: %s" % f.call(), f.call() == "Laboratório Automotivo")
	await _aperta(12); await _aperta(12); await _aperta(0); check("A abre a lista de carros com um botão escolhido: %s" % f.call(), main.menu._which == "carros" and f.call() == "Escolher")
	await shot("ctl_carros", 10)
	await _aperta(1); check("B fecha a lista: %s" % f.call(), main.menu._which == "" and f.call() != "nada")
	for i in 6:
		if f.call() != "Laboratório Automotivo": await _aperta(11)
	await _aperta(0); await get_tree().create_timer(1.2).timeout; check("A entra na oficina, foco em %s" % f.call(), main.playing and f.call() != "nada")
	var y: float = main.lab.cam.yaw; var e := InputEventJoypadMotion.new(); e.device = 0; e.axis = JOY_AXIS_RIGHT_X; e.axis_value = 1.0; Input.parse_input_event(e); await get_tree().create_timer(0.5).timeout
	check("analógico direito gira a câmera da oficina", absf(main.lab.cam.yaw - y) + absf(main.lab.cam.look.x) > 15.0); e = e.duplicate(); e.axis_value = 0.0; Input.parse_input_event(e)
	await shot("ctl_oficina", 10)
	await _aperta(0); check("A fecha a ajuda e o foco vai para %s" % f.call(), f.call() != "Entendi")
	var aba: String = main.hud.current
	await _aperta(1); check("B fecha a aba", aba == "" or main.hud.current == "")
	_end()


func _fotos() -> void:
	var cam: CameraRig = main.lab.cam
	main.enter("dyno"); main.hud.open_tab("dyno"); main.hud.visible = false
	main.s.start_engine()
	main.s.lights.low = true
	for v in [["frente", "carro", -35.0, 9.0, 4.6], ["lado", "carro", -90.0, 5.0, 5.4], ["tras", "carro", 145.0, 10.0, 4.6], ["farol", "frente", -32.0, 6.0, 1.7], ["grade", "frente", -8.0, 4.0, 1.0], ["canto", "frente", -50.0, 12.0, 1.0], ["lanterna", "traseira", 150.0, 10.0, 1.9]]:
		cam.set_mode(v[1], true); cam.yaw = v[2]; cam.pitch = v[3]; cam.dist = v[4]
		await shot(v[0], 60)
	var car: Node3D = cam.car
	for v in [["vidro", -28.0, 24.0, 2.9], ["rack", -62.0, 16.0, 3.4]]:
		cam.set_mode("carro", true); cam.yaw = v[1]; cam.pitch = v[2]; cam.dist = v[3]
		await shot(v[0], 50)
	main.s.lights.wiper = true
	cam.set_mode("carro", true); cam.yaw = -20.0; cam.pitch = 24.0; cam.dist = 2.9
	while car._wiper_t < 0.32:
		await get_tree().process_frame
	await shot("limpador", 1)
	main.s.lights.wiper = false
	cam.set_mode("motorista", true)
	await shot("cabine", 60)
	_end()


## Picape: volta em torno do carro, santantônio, olho do motorista e as quatro combinações de tampa e capota.
func _volta_picape() -> void:
	var cam: CameraRig = main.lab.cam
	main.enter("dyno"); main.hud.visible = false; main.s.start_engine()
	var car: Node3D = cam.car; var c3 := Camera3D.new(); c3.near = 0.02; main.add_child(c3)
	var perto := func(n: String, p: Array, t: Array, fov: float) -> void:          # pontos na medida da ficha: x para trás, y para cima, z para a esquerda
		cam.set_process(false); c3.current = true; c3.fov = fov; c3.global_position = car.model.to_global(Vector3(p[0], p[1], p[2])); c3.look_at(car.model.to_global(Vector3(t[0], t[1], t[2])))
		await shot(n, 20)
		c3.current = false; cam.set_process(true)
	for v in [["frente34", "carro", -35.0, 9.0, 5.6], ["tras34", "carro", 145.0, 14.0, 5.6], ["lado", "carro", -90.0, 4.0, 6.4], ["santo", "carro", 118.0, 16.0, 3.4], ["motorista", "motorista", 0.0, 0.0, 1.0]]:
		cam.set_mode(v[1], true)
		if v[1] == "carro": cam.yaw = v[2]; cam.pitch = v[3]; cam.dist = v[4]
		await shot(v[0], 60)
	cam.set_mode("motorista", true); cam.look = Vector2(0.0, -14.0); await shot("quadro", 60)
	for c in [["fechado", 0.0, 0.0], ["so_tampa", 0.0, 1.0], ["tudo_aberto", 1.0, 1.0], ["so_capota", 1.0, 0.0]]:
		car.goal["tonneau"] = c[1]; car.goal["tailgate"] = c[2]
		await get_tree().create_timer(4.0).timeout
		cam.set_mode("carro", true); cam.cam.current = true; cam.yaw = 152.0; cam.pitch = 27.0; cam.dist = 5.0
		await shot(c[0], 30)
		await perto.call("canto_e_" + c[0], [5.9, 1.85, 1.35], [5.12, 1.28, .70], 34.0); await perto.call("canto_d_" + c[0], [5.9, 1.85, -1.35], [5.12, 1.28, -.70], 34.0)
	_end()


## Portas, capô e tampa abertos: confere batentes, forrações e caixas de roda.
func _acabamento() -> void:
	var cam: CameraRig = main.lab.cam
	main.enter("dyno"); main.hud.visible = false
	var car: Node3D = cam.car
	for v in [["capo", -20.0, 24.0, 2.9], ["topo", -8.0, 55.0, 3.6], ["roda_d", -100.0, 2.0, 2.6], ["roda_t", 100.0, 2.0, 2.6]]:
		cam.set_mode("carro", true); cam.yaw = v[1]; cam.pitch = v[2]; cam.dist = v[3]
		await shot(v[0], 25)
	for h in ["door_fl", "door_fr", "door_rl", "door_rr", "hood", "tailgate"]:
		car.goal[h] = 1.0
	await get_tree().create_timer(2.0).timeout
	for v in [["porta_lado", 90.0, 4.0, 4.6], ["porta_tras", 140.0, 12.0, 4.4], ["porta_frente", 40.0, 14.0, 4.6], ["mala", 172.0, 14.0, 4.6], ["coluna", 100.0, 8.0, 2.7], ["cofre", 14.0, 30.0, 3.4], ["soleira", 60.0, 10.0, 3.0], ["avesso", 165.0, -2.0, 3.6]]:
		cam.set_mode("carro", true); cam.yaw = v[1]; cam.pitch = v[2]; cam.dist = v[3]
		await shot(v[0], 25)
	_end()


## Troca cada roda, pneu, kit, banco, volante e cor livre e fotografa.
func _pecas() -> void:
	var cam: CameraRig = main.lab.cam
	var s: Session = main.s
	main.enter("dyno"); main.hud.visible = false
	var stock: String = s.pkg.manifest.stock_build.wheels
	for p in PartsCatalog.in_slot("wheels"):
		if not s.pkg.physics.fitment.bolt in p.fits.bolt or p.provides.rim < 16.0:
			continue
		var b := PartLibrary.with_wheel(s.pkg, s.build, p.id)
		var r := s.install_set(b, p.name)
		check("%s com %s" % [p.name, PartsCatalog.part(b.tires).name], s.build.wheels == p.id and not r.any(func(i): return i.level == "bloqueia"))
	for v in [["original", "", stock, "original", {}], ["lamina19", "", "wheels_lamina_19_8", "", {"rim_color": "bronze", "paint": "#1f6f5c", "front_kit": "labio_dianteiro", "skirts": "saias", "wing": "asa_gt", "diffuser": "difusor"}], ["ypsilon17", "", "wheels_ypsilon_17_75", "", {"rim_color": "#d0b040", "paint": "branco_cambraia", "wing": "asa_lip"}]]:
		s.state.custom = v[4].duplicate()
		s.install_set(PartLibrary.with_wheel(s.pkg, s.build, v[2]), v[0])
		check("instalou " + v[0], s.build.wheels == v[2])
		cam.set_mode("carro", true); cam.yaw = -62.0 if v[0] != "lamina19" else 128.0; cam.pitch = 7.0; cam.dist = 4.6
		await shot(v[0], 20)
	s.state.custom = {"seats": "concha", "steering": "borboletas", "leather": "caramelo"}; s.custom_changed.emit()
	cam.set_mode("motorista", true)
	await shot("interior", 30)
	main.hud.visible = true; main.hud._set_group("Rodas"); main.hud.open_tab("visual")
	await shot("menu", 90)
	s.state.custom = {}
	s.install_set(s.pkg.manifest.stock_build.duplicate(), "original")
	check("voltou ao original", s.build == s.pkg.manifest.stock_build)
	_end()


func _click_button(text: String) -> bool:
	for b in main.get_tree().root.find_children("*", "Button", true, false):
		if b.text == text and b.is_visible_in_tree() and not b.disabled:
			b.pressed.emit()
			return true
	return false


func _key(action: String) -> void:
	for down in [true, false]:
		var e := InputEventKey.new()
		var src: InputEventKey = InputMap.action_get_events(action).filter(func(x): return x is InputEventKey)[0]
		e.physical_keycode = src.physical_keycode; e.keycode = src.physical_keycode; e.pressed = down
		Input.parse_input_event(e)
		await get_tree().process_frame


func _until(cond: Callable, limit: float) -> bool:
	var t0 := Time.get_ticks_msec()
	while not cond.call():
		if Time.get_ticks_msec() - t0 > limit * 1000.0:
			return false
		await get_tree().process_frame
	return true


## Só as telas do menu e da oficina, para olhar encaixe e texto cortado. Aceita --resolution de qualquer tamanho.
func _menus() -> void:
	var hud: Hud = main.hud
	await shot("a_menu", 100)
	for p in ["carros", "config", "creditos"]:
		main.menu._open(p); await shot("b_" + p, 60); main.menu._open(p)
	main.enter("dyno"); await shot("c_ajuda", 50); _click_button("Entendi")
	for t in Hud.TABS:
		if hud.current != t[0]: hud.open_tab(t[0])
		await shot("d_" + t[0], 45)
	for q in Ajustes.SECOES:
		Ajustes.secao = q[0]; hud.rebuild(); await shot("e_" + q[0], 40)
	hud._slot = "turbo"; hud.open_tab("pecas"); await get_tree().process_frame; hud.panel.rolagem.vai(700.0); await shot("f_turbo", 50)
	hud._set_group("Rodas"); hud.open_tab("visual"); await shot("f_rodas", 70); hud._set_group("Externo"); hud.rebuild(); await shot("f_fora", 70)
	hud.open_tab("visual"); hud.toast("Instalado.", "ok"); hud.toast("Desligue o motor antes de trocar peças.", "aviso"); await shot("g_livre", 40)
	print("cortados: ", corta(main.get_tree().root)); _end()


## Foto do carro para a lista de escolha: --roteiro=capa --carro=<id>. Tirar na cópia pública, que não tem peças de IA.
func _capa() -> void:
	main.enter("dyno"); main.hud.open_tab("dyno"); main.hud.visible = false; main.s.lights.low = true; main.s.lights.wiper = false; main.s.start_engine()
	for n in main.lab.find_children("*", "Node3D", true, false):
		if "fan" in String(n.name).to_lower() and not main.lab.car.is_ancestor_of(n): n.visible = false
	for n in main.lab.find_children("*", "Label3D", true, false): n.visible = false
	var c: CameraRig = main.lab.cam; c.set_mode("carro", true); c.yaw = -38.0; c.pitch = 6.0; c.dist = 4.9; c.set_process(true)
	for i in 150: await get_tree().process_frame
	var im := get_viewport().get_texture().get_image(); var h := int(im.get_width() * 0.36)
	im = im.get_region(Rect2i(0, int((im.get_height() - h) * 0.52), im.get_width(), h)); im.resize(1320, int(1320 * 0.36), Image.INTERPOLATE_LANCZOS)
	check("capa", im.save_webp("res://vehicles/%s/capa.webp" % App.vehicle_id, true, 0.86) == OK); _end()


## Textos que passam do próprio espaço.
func corta(n: Node) -> Array:
	var r := []
	for l: Label in n.find_children("*", "Label", true, false):
		if l.is_visible_in_tree() and l.clip_text and l.get_theme_font("font").get_string_size(l.text, HORIZONTAL_ALIGNMENT_LEFT, -1, l.get_theme_font_size("font_size")).x > l.size.x + 1.0: r.append(l.text)
	return r


## Passeia pelo jogo como um jogador: menus, abas, comandos, teste de potência, elevador e música.
func _telas() -> void:
	var s: Session = main.s; var hud: Hud = main.hud; var lab: DynoLab = main.lab; var car: VehicleView = lab.car
	await shot("a_menu", 60)
	main.menu._open("config"); await shot("b_config", 20); main.menu._open("config")
	check("botão Laboratório Automotivo", _click_button("Laboratório Automotivo") and main.playing)
	_click_button("Entendi")
	for t in Hud.TABS:
		if hud.current != t[0]:
			hud.open_tab(t[0])
		await shot("c_" + t[0], 40)
		check("aba " + t[1], hud.current == t[0] and hud.body.get_child_count() > 0 and hud.panel.visible)
	hud.open_tab(hud.current)
	# comandos pelo teclado
	await _key("motor")
	check("tecla de partida liga o motor", await _until(func(): return s.sim.engine.running, 6.0))
	for a in [["farol", func(): return s.lights.low], ["alerta", func(): return s.lights.hazard], ["capo", func(): return car.goal.hood > .5], ["mala", func(): return car.goal.tailgate > .5], ["vidros", func(): return car.goal.window_fl > .5]]:
		await _key(a[0])
		check("tecla " + a[0], a[1].call())
	lab.cam.set_mode("carro", true); lab.cam.yaw = 40.0
	await shot("d_comandos", 90)
	for a in ["alerta", "capo", "mala", "vidros"]:
		await _key(a)
	var era: String = lab.cam.mode
	await _key("porta")
	check("entra e sai do carro", await _until(func(): return (lab.cam.mode == "motorista") != (era == "motorista"), 3.0))
	# teste de potência
	s.sim.engine.reset_temperatures(true); s.lights.low = false
	lab.cam.set_mode("motorista", true); hud.open_tab("dyno")
	check("botão do teste de potência", _click_button("Iniciar teste de potência") and s.dyno.busy())
	await _until(func(): return s.dyno.phase == "puxada", 20.0)
	await shot("e_puxada", 150)
	var n: int = s.state.history.size()
	check("teste termina e fica salvo", await _until(func(): return s.state.history.size() > n, 60.0))
	if s.state.history.size() > n:
		var p: Dictionary = s.state.history[0].peak
		check("potência medida coerente: %.1f cv, %.1f kgfm" % [p.power_cv, p.torque_nm / 9.80665], absf(p.power_cv - s.pkg.potencia_kw() * 1.35962) < 0.06 * p.power_cv)
	await shot("f_resultado", 40)
	hud.open_tab("hist"); await shot("g_historico", 30)
	# troca recusada com motor ligado, depois elevador
	check("recusa troca com motor ligado", s.install("intake", PartsCatalog.in_slot("intake")[1].id).any(func(i): return i.level == "bloqueia"))
	s.stop_engine()
	await _until(func(): return not s.sim.engine.running and s.sim.engine.rpm() < 5.0, 5.0)
	check("vai para o elevador", lab.go_lift(true) == "")
	lab.lift_goal = 0.6; lab.cam.set_mode("carro", true)
	await get_tree().create_timer(3.2).timeout
	hud.open_tab("saude"); await shot("h_elevador", 30)
	check("elevador sobe", lab.lift > 0.5)
	lab.lift_goal = 0.0
	# multimídia
	s.ignition = Session.IGN_ON
	hud.open_tab("som"); main.deck.play(0); lab.cam.set_mode("motorista", true)
	await shot("i_musica", 60)
	check("música toca", main.deck.playing() and main.deck.players[0].playing)
	await _until(func(): return lab.lift < 0.01, 6.0)
	check("volta ao dinamômetro", lab.go_lift(false) == "")
	main.to_menu(); await shot("j_menu", 60)
	_end()


## O que a fase 2 trouxe para a oficina: posições novas de peça, projetos, lataria e as partes que se mexem.
func _fase2() -> void:
	var s: Session = main.s; var hud: Hud = main.hud; var car: VehicleView = main.lab.car
	main.enter("pecas")
	for slot in ["weight", "aero"]:
		var orig: String = s.build[slot]; var ps := PartsCatalog.in_slot(slot).filter(func(p): return p.id != orig)
		check("posição %s tem opções" % slot, ps.size() > 0)
		var m0: float = s.sim.cfg.chassis.mass
		s.install(slot, ps[-1].id)
		check("instala %s (%s), massa %.0f para %.0f kg" % [ps[-1].name, slot, m0, s.sim.cfg.chassis.mass], s.build[slot] == ps[-1].id)
	var montado: Dictionary = s.build.duplicate()
	var pr := Projetos.salva(s, "Teste")
	Projetos.monta(s, Projetos.fabrica(s)); check("volta ao original de fábrica", s.build.weight == s.pkg.manifest.stock_build.weight)
	Projetos.monta(s, pr); check("projeto salvo volta igual", s.build == montado)
	Projetos.duplica(s, pr); check("duplicar cria outro nome", Projetos.lista(s).size() == 2 and Projetos.lista(s)[0].nome != Projetos.lista(s)[1].nome)
	Projetos.apaga(s, pr); check("apagar tira só um", Projetos.lista(s).size() == 1)
	# lataria
	s.amassa(-0.5, .62, -2.18, Vector3(0, 0, 1), .03); s.state.sujeira = .5; car.set_lataria(s.state.lataria, .5)
	hud.open_tab("saude"); await shot("lataria", 20)
	check("botão de lavar e desamassar", _click_button("Lavar e desamassar a lataria") and s.state.lataria.is_empty() and s.state.sujeira == 0.0)
	# partes que se mexem
	s.start_engine(); check("motor liga", await _until(func(): return s.sim.engine.running, 6.0))
	var v0: Basis = car.nodes.steering.transform.basis; s.sim.steer = .6
	await _until(func(): return not car.nodes.steering.transform.basis.is_equal_approx(v0), 2.0)
	check("volante gira", not car.nodes.steering.transform.basis.is_equal_approx(v0))
	s.sim.steer = 0.0
	s.lights.wiper = true; check("limpador anda", await _until(func(): return car._wiper_t > .2, 3.0)); s.lights.wiper = false
	s.lights.left = true; var k: ShaderMaterial = car.mats.light_turn; check("seta tem brilho próprio", k != null); s.lights.left = false
	for h in ["door_fl", "door_fr", "door_rl", "door_rr", "hood", "tailgate"]:
		var b0: Transform3D = car.nodes[h].transform; car.goal[h] = 1.0
		await get_tree().create_timer(1.6).timeout
		check("abre " + h, not car.nodes[h].transform.is_equal_approx(b0)); car.goal[h] = 0.0
	# garagens separadas
	var no_lab: String = s.build.weight; App.save_state(); App.troca_modo("mundo")
	check("mundo aberto usa outra garagem", App.garage != null and App.modo == "mundo"); App.troca_modo("lab")
	check("laboratório segue como estava", App.garage[App.vehicle_id].build.weight == no_lab)
	_end()


## Mede quadros por segundo em cada qualidade, com a sincronização vertical desligada, em 1920x1080.
func _fps() -> void:
	var cam: CameraRig = main.lab.cam
	main.enter("dyno")
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED); Engine.max_fps = 0
	get_window().size = Vector2i(1920, 1080)
	main.s.start_engine()
	await get_tree().create_timer(2.0).timeout
	print("janela ", get_window().size, "  3D ", get_viewport().get_visible_rect().size)
	for q in ["baixo", "medio", "alto", "ultra"]:
		App.settings.quality = q; main.lab.apply_quality()
		main.hud.visible = false; cam.set_mode("carro", true); await shot(q, 40); main.hud.visible = true
		for m in ["motorista", "carro", "motor"]:
			cam.set_mode(m, true)
			await get_tree().create_timer(0.7).timeout
			var ts := []
			var t0 := Time.get_ticks_usec(); var last := t0
			while last - t0 < 2000000:
				await get_tree().process_frame
				var now := Time.get_ticks_usec(); ts.append((now - last) / 1000.0); last = now
			ts.sort()
			print("%s %s: média %.0f FPS, 1%% pior %.0f FPS | desenho %d chamadas, %.2f M tri, VRAM %.0f MB, RAM %.0f MB" % [q, m, 1000.0 * ts.size() / ((last - t0) / 1000.0), 1000.0 / ts[int(ts.size() * .99)], Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME), Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME) / 1e6, Performance.get_monitor(Performance.RENDER_VIDEO_MEM_USED) / 1048576.0, OS.get_static_memory_usage() / 1048576.0])
	_end()


## Descobre o que pesa: liga e desliga cada recurso e mede o tempo da placa de vídeo.
func _custo() -> void:
	var cam: CameraRig = main.lab.cam; var lab: DynoLab = main.lab; var vp := get_viewport().get_viewport_rid()
	main.enter("dyno"); main.hud.visible = false
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED); Engine.max_fps = 0
	get_window().size = Vector2i(1920, 1080)
	App.settings.quality = "alto"; lab.apply_quality()
	cam.set_mode("motorista", true)
	RenderingServer.viewport_set_measure_render_time(vp, true)
	var subs := main.find_children("*", "SubViewport", true, false)
	for v in subs:
		RenderingServer.viewport_set_measure_render_time(v.get_viewport_rid(), true)
	var med := func(n: String) -> void:
		await get_tree().create_timer(0.5).timeout
		var g := 0.0; var c := 0.0; var t0 := Time.get_ticks_usec(); var k := 0
		while Time.get_ticks_usec() - t0 < 1200000:
			await get_tree().process_frame
			g += RenderingServer.viewport_get_measured_render_time_gpu(vp); c += RenderingServer.viewport_get_measured_render_time_cpu(vp); k += 1
		var sub := ""
		for v in subs:
			var x := RenderingServer.viewport_get_measured_render_time_gpu(v.get_viewport_rid())
			if x > 0.05:
				sub += " %s=%.1f" % [v.name, x]
		print("%-26s quadro %.1f ms | placa %.1f ms | cpu desenho %.1f | script %.1f | telas:%s" % [n, 1200.0 / k, g / k, c / k, Performance.get_monitor(Performance.TIME_PROCESS) * 1000.0, sub])
	await med.call("tudo ligado")
	var L: Array = lab.lights3d
	for l in L:
		l.light_size = 0.0
	await med.call("light_size 0")
	RenderingServer.positional_soft_shadow_filter_set_quality(RenderingServer.SHADOW_QUALITY_SOFT_LOW); await med.call("filtro baixo")
	RenderingServer.positional_soft_shadow_filter_set_quality(RenderingServer.SHADOW_QUALITY_HARD); await med.call("filtro duro")
	lab.car.set_process(false); lab.set_process(false); await med.call("oficina parada")
	lab.set_process(true)
	L[1].shadow_enabled = false; await med.call("uma sombra")
	L[0].shadow_enabled = false; await med.call("nenhuma sombra")
	for k in [2, 3, 4, 5]:
		L[k].set("area_range", 5.0)
	await med.call("pontas com alcance 5")
	for k in [2, 3, 4, 5]:
		L[k].visible = false
	await med.call("só as do centro")
	_end()


## O que pesa na qualidade Ultra: desliga um recurso por vez e religa.
func _custoultra() -> void:
	var cam: CameraRig = main.lab.cam; var lab: DynoLab = main.lab; var vp := get_viewport(); var rid := vp.get_viewport_rid(); var env: Environment = lab.env; var L: Array = lab.lights3d
	main.enter("dyno"); main.hud.visible = false
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED); Engine.max_fps = 0
	get_window().size = Vector2i(1920, 1080)
	App.settings.quality = "ultra"; lab.apply_quality(); cam.set_mode("motorista", true)
	RenderingServer.viewport_set_measure_render_time(rid, true)
	var med := func(n: String) -> void:
		await get_tree().create_timer(0.8).timeout
		var g := 0.0; var t0 := Time.get_ticks_usec(); var k := 0
		while Time.get_ticks_usec() - t0 < 1500000:
			await get_tree().process_frame
			g += RenderingServer.viewport_get_measured_render_time_gpu(rid); k += 1
		print("%-34s quadro %.1f ms | placa %.1f ms" % [n, 1500.0 / k, g / k])
	await med.call("ultra")
	for q: Array in [["sem MSAA", func(): vp.msaa_3d = Viewport.MSAA_DISABLED], ["sem SSIL", func(): env.ssil_enabled = false], ["sem SSR", func(): env.ssr_enabled = false], ["SSR 32 passos", func(): env.ssr_max_steps = 32],
			["penumbra só nas duas do centro", func(): for i in range(2, 6): L[i].light_size = 0.0], ["sem penumbra", func(): for l in L: l.light_size = 0.0], ["duas sombras", func(): L[2].shadow_enabled = false; L[3].shadow_enabled = false],
			["filtro médio", func(): RenderingServer.positional_soft_shadow_filter_set_quality(RenderingServer.SHADOW_QUALITY_SOFT_MEDIUM)], ["filtro baixo", func(): RenderingServer.positional_soft_shadow_filter_set_quality(RenderingServer.SHADOW_QUALITY_SOFT_LOW)],
			["pontas com alcance 6", func(): for i in range(2, 6): L[i].set("area_range", 6.0)], ["malha menos fina", func(): vp.mesh_lod_threshold = 1.0], ["atlas 4096", func(): RenderingServer.viewport_set_positional_shadow_atlas_size(rid, 4096, true)]]:
		(q[1] as Callable).call(); await med.call(q[0]); lab.apply_quality()
	await med.call("ultra de novo")
	_end()


## Fotos bem próximas dos pontos onde costuma sobrar defeito: volante, borda da tampa, forro da coluna, ponteira e arcos.
func _detalhe() -> void:
	var cam: CameraRig = main.lab.cam; var car: VehicleView = cam.car
	main.enter("dyno"); main.hud.visible = false
	main.s.ignition = Session.IGN_ON
	var c := Camera3D.new(); c.near = 0.02; main.add_child(c)
	var see := func(nome: String, p: Vector3, t: Vector3, fov := 45.0) -> void:
		cam.set_process(false); c.current = true; c.fov = fov; c.position = p; c.look_at(t)
		await shot(nome, 22)
	var st: Node3D = car.find_child("steering", true, false); var o := st.global_position
	await see.call("volante", o + Vector3(0, .16, .42), o, 45.0)
	main.s.state.custom = {"steering": "borboletas"}; main.s.custom_changed.emit()
	await see.call("volante_esp", o + Vector3(0, .16, .42), o, 45.0)
	main.s.state.custom = {}; main.s.custom_changed.emit()
	await see.call("ponteira", Vector3(-1.1, .30, 2.75), Vector3(-.45, .30, 2.0), 40.0)
	await see.call("ponteira_perto", Vector3(-.75, .22, 2.6), Vector3(-.5, .28, 2.0), 35.0)
	await see.call("arco_t", Vector3(-1.75, .75, 1.35), Vector3(-.85, .55, 1.3), 45.0)
	await see.call("tampa_f", Vector3(-1.35, 1.35, 2.75), Vector3(-.55, 1.0, 1.9), 45.0)
	car.goal["tailgate"] = 1.0
	await get_tree().create_timer(1.8).timeout
	await see.call("tampa_a", Vector3(-1.2, 1.5, 3.1), Vector3(-.3, 1.25, 1.9), 55.0)
	await see.call("forro_e", Vector3(.25, 1.15, 2.45), Vector3(-.6, 1.0, 1.35), 60.0)
	await see.call("forro_d", Vector3(-.25, 1.15, 2.45), Vector3(.6, 1.0, 1.35), 60.0)
	_end()


## Picape: capota e tampa nas quatro combinações, olho do motorista e alavanca do câmbio em ponto morto, primeira, quinta e ré. --roteiro=picape
func _picape() -> void:
	var cam: CameraRig = main.lab.cam; var car: VehicleView = cam.car; var an: Dictionary = main.s.pkg.animations
	main.enter("dyno"); main.hud.visible = false; main.s.ignition = Session.IGN_ON
	var c := Camera3D.new(); c.near = 0.02; main.add_child(c); var x0: float = (float(an.wheels.front_x) + float(an.wheels.rear_x)) * 0.5
	var mod: Node3D = car.model
	var see := func(n: String, p: Array, t: Array, fov: float) -> void:          # pontos na medida da ficha: x para trás, y para cima, z para a esquerda
		cam.set_process(false); c.current = true; c.fov = fov
		c.global_position = mod.to_global(Vector3(p[0], p[1], p[2])); c.look_at(mod.to_global(Vector3(t[0], t[1], t[2])))
		await shot(n, 22)
	for k in [["fechada", 0.0, 0.0], ["capota", 1.0, 0.0], ["tampa", 0.0, 1.0], ["tudo", 1.0, 1.0]]:
		if an.has("tonneau"): car.goal["tonneau"] = k[1]
		car.goal["tailgate"] = k[2]
		await get_tree().create_timer(4.0).timeout
		await see.call("cacamba_" + k[0], [6.6, 2.15, 1.7], [3.7, .85, 0], 40.0)
		await see.call("cantos_%s_e" % k[0], [5.05, 1.50, 1.35], [4.20, 1.02, .55], 32.0)
		await see.call("cantos_%s_d" % k[0], [5.05, 1.50, -1.35], [4.20, 1.02, -.55], 32.0)
		await see.call("cantos_%s_cima" % k[0], [4.75, 2.45, .02], [4.18, 1.05, 0], 46.0)
	await see.call("fundo", [4.9, 1.9, .35], [3.4, .7, 0], 60.0)
	await see.call("ganchos", [3.9, 1.35, -.1], [3.5, .75, .62], 60.0)
	if an.has("tonneau"): car.goal["tonneau"] = 0.0
	car.goal["tailgate"] = 0.0
	await get_tree().create_timer(4.0).timeout
	main.s.start_engine()
	await get_tree().create_timer(2.5).timeout
	var e: Array = an.eye; main.s.lights.dome = true
	await see.call("olho", e, [1.40, .90, e[2]], 62.0)
	await see.call("quadro", e, [1.50, .90, e[2]], 28.0)
	await see.call("bancos", [1.45, 1.22, -.05], [2.45, .72, 0], 75.0)
	if car.nodes.has("seat_rear"): await see.call("banco_tras", [2.05, 1.25, 0], [3.0, .75, 0], 72.0)
	await see.call("teto", [2.45, 1.10, 0], [1.55, 1.36, 0], 75.0)
	var g: Gearbox = main.s.sim.gearbox
	if g.kind == "manual":
		g.manda = true
		for m in [[0, "n"], [1, "1"], [5, "5"], [-1, "re"]]:
			g.selector = Gearbox.Sel.D if m[0] > 0 else (Gearbox.Sel.R if m[0] < 0 else Gearbox.Sel.N); g.gear = m[0]; g.shift_t = 1.0; main.s.sim.handbrake = true; main.s.sim.pe_proprio = true; main.s.sim.clutch_pedal = 1.0
			await get_tree().create_timer(0.8).timeout
			await see.call("alavanca_%s_olho" % m[1], [e[0], e[1], e[2] - .05], [1.86, .60, 0.0], 38.0)
			await see.call("alavanca_%s_lado" % m[1], [1.92, .80, .42], [1.87, .60, 0.0], 45.0)
	_end()


## Rodas e pneus de perto, parados e girando no rolo.
## Conjuntos de roda e pneu lado a lado: --roteiro=aros --carro=<id> "conjuntos=<roda>+<pneu>|<roda>+<pneu>". Sem lista: roda original no maior aro.
func _aros() -> void:
	var cam: CameraRig = main.lab.cam; var car: VehicleView = cam.car; var s: Session = main.s
	main.enter("dyno"); main.hud.visible = false; s.ignition = Session.IGN_ON
	var c := Camera3D.new(); c.near = 0.02; main.add_child(c); var lista := []
	for a in OS.get_cmdline_user_args():
		if a.begins_with("conjuntos="): lista = Array(a.trim_prefix("conjuntos=").split("|"))
	if lista.is_empty():
		var des: String = PartsCatalog.part(s.build.wheels).provides.design
		for p in PartsCatalog.in_slot("wheels"):
			if p.provides.design == des and p.provides.rim >= s.pkg.physics.fitment.rim_max - 2: lista.append(p.id + "+")
	for q: String in lista:
		var par := q.split("+"); var b := PartLibrary.with_wheel(s.pkg, s.build, par[0])
		if par.size() > 1 and par[1] != "": b.tires = par[1]
		var r: Array = s.install_set(b, "teste"); check("%s com %s" % [PartsCatalog.part(b.wheels).name, PartsCatalog.part(b.tires).name], not r.any(func(i): return i.level == "bloqueia"))
		var o: Vector3 = car.wheels[0][0].global_position; cam.set_process(false); c.current = true; var n := "aro_%s_%s_" % [b.wheels, b.tires]
		var od: Vector3 = car.wheels[1][0].global_position; c.fov = 40.0; c.position = od + Vector3(3.3, .55, -1.5); c.look_at(od + Vector3(-.3, .33, 1.15)); await shot(n + "carro", 22)
		c.fov = 32.0; c.position = o + Vector3(-1.25, .28, -.72); c.look_at(o + Vector3(0, .02, 0)); await shot(n + "tq", 8)
		c.position = o + Vector3(-.50, .30, -.80); c.look_at(o + Vector3(-.02, .12, -.16)); await shot(n + "banda", 8)
		if "virado" in OS.get_cmdline_user_args():      # volante no batente, para um lado e para o outro
			main.lab.set_process(false); var lim := deg_to_rad(s.sim.cfg.steering.max_wheel_deg)
			for l: Array in [["vira_e", 1.0], ["vira_d", -1.0]]:
				for w in 2: car.wheels[w][0].rotation.y = lim * l[1] * (1.13 if (w == 0) == (l[1] > 0.0) else .9)
				c.fov = 40.0; c.position = o + Vector3(-1.5, .45, -1.1); c.look_at(o + Vector3(0, .05, 0)); await shot(n + l[0], 12)
			main.lab.set_process(true)
	c.queue_free(); cam.set_process(true); main.hud.visible = true; main.hud._set_group("Rodas"); main.hud.open_tab("visual"); await shot("tela", 90)
	var rol: Array = main.hud.find_children("*", "ScrollContainer", true, false).filter(func(x): return x.is_visible_in_tree())
	for x: ScrollContainer in rol: x.scroll_vertical = 9999
	await shot("tela2", 30); print("cortados: ", corta(main.get_tree().root)); _end()


func _rodas() -> void:
	var cam: CameraRig = main.lab.cam; var car: VehicleView = cam.car
	main.enter("dyno"); main.hud.visible = false
	main.s.ignition = Session.IGN_ON
	var c := Camera3D.new(); c.near = 0.02; main.add_child(c)
	var see := func(nome: String, w: int, p: Vector3, t: Vector3, fov: float) -> void:
		var o: Vector3 = car.wheels[w][0].global_position
		cam.set_process(false); c.current = true; c.fov = fov; c.position = o + p; c.look_at(o + t)
		await shot(nome, 22)
	await see.call("lado", 0, Vector3(-1.45, .10, 0), Vector3.ZERO, 32.0)
	await see.call("tq", 0, Vector3(-1.25, .28, -.72), Vector3(0, .02, 0), 32.0)
	await see.call("perto", 0, Vector3(-.62, .12, .22), Vector3(-.05, .02, .02), 38.0)
	await see.call("pneu", 0, Vector3(-.50, .30, -.62), Vector3(-.10, .16, -.16), 32.0)
	await see.call("letras", 0, Vector3(-.60, .34, .06), Vector3(-.08, .25, .02), 26.0)
	await see.call("tras", 2, Vector3(-1.25, .22, .72), Vector3(0, .02, 0), 32.0)
	await see.call("carro", 0, Vector3(-3.4, .55, -1.6), Vector3(.3, .35, 1.1), 42.0)
	main.s.start_engine()
	await get_tree().create_timer(2.5).timeout
	main.s.select(Gearbox.Sel.D); main.hud.hold_throttle = 0.35
	await get_tree().create_timer(4.0).timeout
	check("roda girando a %.0f km/h" % (main.s.speed() * 3.6), main.s.speed() > 3.0)
	await see.call("girando_a", 0, Vector3(-1.25, .28, -.72), Vector3(0, .02, 0), 32.0)
	await see.call("girando_b", 0, Vector3(-1.45, .10, 0), Vector3.ZERO, 32.0)
	main.hud.hold_throttle = 0.0
	_end()


## Fotos de perto para achar defeito: frente, traseira, cabine, bancos e motor.
func _perto() -> void:
	var cam: CameraRig = main.lab.cam; var car: VehicleView = cam.car
	main.enter("dyno"); main.hud.visible = false
	main.s.ignition = Session.IGN_ON; main.s.lights.low = true
	var c := Camera3D.new(); c.near = 0.02; c.fov = 45.0; main.add_child(c)
	var see := func(n: String, p: Vector3, t: Vector3, fov := 45.0) -> void:
		cam.set_process(false); c.current = true; c.fov = fov; c.position = p; c.look_at(t)
		await shot(n, 22)
	await see.call("farol", Vector3(-1.55, .95, -2.75), Vector3(-.55, .72, -1.95))
	for q in main.lab.find_children("fan*", "Node3D", true, false):           # o ventilador fica bem na frente do carro
		q.visible = false
	await see.call("frente", Vector3(0, .75, -3.9), Vector3(0, .62, -2.0), 40.0)
	await see.call("traseira", Vector3(0, .95, 4.1), Vector3(0, .75, 2.0), 40.0)
	await see.call("lanterna", Vector3(-1.5, 1.1, 2.9), Vector3(-.6, .85, 2.0))
	await see.call("painel", Vector3(0.0, 1.22, .55), Vector3(-.05, .86, -.5), 70.0)
	await see.call("volante", Vector3(-.40, 1.18, .42), Vector3(-.36, .88, -.4), 60.0)
	await see.call("console", Vector3(.02, 1.25, .55), Vector3(0, .5, -.1), 60.0)
	for h in ["door_fl", "door_rl", "hood"]:
		car.goal[h] = 1.0
	await get_tree().create_timer(1.8).timeout
	await see.call("bancos", Vector3(-1.75, 1.15, .1), Vector3(-.2, .62, .35), 50.0)
	await see.call("porta", Vector3(-.35, 1.1, .1), Vector3(-1.25, .75, -.55), 60.0)
	await see.call("cinto", Vector3(.30, 1.15, -.25), Vector3(-.80, .90, .30), 70.0)
	await see.call("motor", Vector3(0, 1.75, -2.35), Vector3(0, .75, -1.35), 45.0)
	await see.call("motor2", Vector3(.55, 1.25, -2.15), Vector3(-.05, .72, -1.4), 45.0)
	await see.call("roda", Vector3(-1.75, .42, -1.45), Vector3(-.75, .33, -1.28), 40.0)
	_end()


## Troca de carro pelo menu, clicando de verdade, até passar por todos. A cena recomeça a cada troca; o que já foi visto fica no App.
func _troca() -> void:
	var seen: Array = App.get_meta("trocas", []); var s: Session = main.s
	seen.append(App.vehicle_id); App.set_meta("trocas", seen)
	check("%s é o carro da sessão" % App.vehicle_id, s.pkg.manifest.id == App.vehicle_id)
	await shot(App.vehicle_id, 60)
	_click_button("Laboratório Automotivo"); _click_button("Entendi")
	s.toggle_engine(); check("%s liga" % App.vehicle_id, await _until(func(): return s.sim.engine.running, 8.0))
	var left: Array = Array(VehiclePackage.list_ids()).filter(func(i): return not i in seen)
	if left.is_empty():
		check("passou por todos", seen.size() == VehiclePackage.list_ids().size()); _end(); return
	main.to_menu(); await get_tree().create_timer(.5).timeout
	check("abre a lista de carros", _click_button("Trocar de carro")); await get_tree().create_timer(.3).timeout
	var bs: Array = main.menu.find_children("*", "Button", true, false).filter(func(b): return b.text == "Escolher" and b.is_visible_in_tree())
	check("botões Escolher", bs.size() == VehiclePackage.list_ids().size() - 1)
	bs[Array(VehiclePackage.list_ids()).filter(func(i): return i != App.vehicle_id).find(left[0])].pressed.emit()


## Atualização no jogo instalado, contra o servidor de teste: avisa, baixa, reabre na versão nova e mantém a garagem.
func _atualiza() -> void:
	var a := App.atualizador
	if a.acabou_de_atualizar:
		await _until(func(): return a.trocou or a.estado == Atualizador.ERRO, 60.0)
		await get_tree().create_timer(3.0).timeout
		await shot("d_pronto", 20)
		check("reabriu na %s" % Atualizador.versao(), a.trocou)
		check("garagem e ajustes continuam", is_equal_approx(App.settings.fov, 71.0))
		_end(); return
	await _until(func(): return a.estado in [Atualizador.DISPONIVEL, Atualizador.ERRO, Atualizador.PARADO], 60.0)
	await shot("a_aviso", 20)
	print("versão %s, estado %d, %.1f MB a baixar, erro: %s" % [Atualizador.versao(), a.estado, a.baixar_mb, a.erro])
	if a.estado != Atualizador.DISPONIVEL:
		_end(); return
	App.settings.fov = 71.0; App.save_state()
	check("botão Atualizar agora", _click_button("Atualizar agora"))
	await _until(func(): return a.pct > .3 or a.estado != Atualizador.BAIXANDO, 60.0)
	await shot("b_baixando", 1)
	await _until(func(): return a.estado == Atualizador.ERRO, 180.0)          # dando certo, o jogo fecha antes disso
	await shot("c_erro", 20)
	print("erro: ", a.erro)
	_end()


## Portas por dentro, abertas e fechadas, e comandos do volante de perto.
func _porta() -> void:
	var cam: CameraRig = main.lab.cam; var car: VehicleView = cam.car
	main.enter("dyno"); main.hud.visible = false
	main.s.ignition = Session.IGN_ON; main.s.lights.low = true
	var c := Camera3D.new(); c.near = 0.02; main.add_child(c)
	var see := func(nome: String, p: Vector3, t: Vector3, fov := 45.0) -> void:
		cam.set_process(false); c.current = true; c.fov = fov; c.position = p; c.look_at(t)
		await shot(nome, 22)
	var o: Vector3 = (car.find_child("steering", true, false) as Node3D).global_position
	await see.call("vol", o + Vector3(0, .13, .36), o, 48.0)
	await see.call("vol_e", o + Vector3(-.10, .07, .17), o + Vector3(-.125, .01, .0), 45.0)
	await see.call("vol_d", o + Vector3(.10, .07, .17), o + Vector3(.125, .01, .0), 45.0)
	await see.call("dentro", o + Vector3(.05, .22, .62), o + Vector3(-.45, -.10, .10), 70.0)
	# a porta é fotografada aberta, com a câmera colocada como se ela estivesse fechada: D leva um ponto da porta fechada para a aberta
	var alvo := {}; var fechada := {}
	for d in ["door_fl", "door_rl"]:
		var n: Node3D = car.find_child(d, true, false); var b := AABB(); var ok := false
		for m: MeshInstance3D in n.find_children("*", "MeshInstance3D", true, false):
			var q := m.global_transform * m.get_aabb()
			b = b.merge(q) if ok else q; ok = true
		alvo[d] = Vector3(b.get_center().x, b.position.y + b.size.y * .36, b.get_center().z); fechada[d] = n.global_transform.affine_inverse(); car.goal[d] = 1.0
	await get_tree().create_timer(2.0).timeout
	for d: String in alvo:
		var D: Transform3D = (car.find_child(d, true, false) as Node3D).global_transform * fechada[d]; var a: Vector3 = alvo[d]; var k := "f" if d == "door_fl" else "t"
		await see.call(k + "_toda", D * (a + Vector3(1.30, .30, .15)), D * (a + Vector3(0, .05, 0)), 46.0)
		await see.call(k + "_puxador", D * (a + Vector3(.60, .42, .12)), D * (a + Vector3(0, .12, -.10)), 46.0)
		await see.call(k + "_baixo", D * (a + Vector3(.70, .05, -.05)), D * (a + Vector3(0, -.14, -.05)), 46.0)
	_end()


## pelo menu, como a pessoa faz; o resto do teste mora em roteiro_oficina.gd e sobrevive à troca de cena
func _rua_oficina() -> void:
	if not get_tree().root.has_node("RoteiroOficina"):
		main._mundo()


## O que o motorista vê do quadro, no padrão e nos quatro cantos da regulagem: --roteiro=posto --carro=<id>
func _posto() -> void:
	var car: VehicleView = main.lab.car
	main.enter("dyno"); main.hud.open_tab("dyno"); main.lab.cam.set_mode("carro"); main.s.start_engine(); await get_tree().create_timer(2.5).timeout
	var rg: Regulagem = main.regulagem; var y0: float = car.nodes.steering.position.y; var eu := func(b: int, v: bool) -> void:
		var e := InputEventJoypadButton.new(); e.device = 0; e.button_index = b as JoyButton; e.pressed = v; Input.parse_input_event(e); Input.flush_buffered_events()
	eu.call(12, true); await get_tree().create_timer(0.6).timeout; eu.call(12, false); await get_tree().process_frame
	check("na oficina, segurar para baixo abre a regulagem (aba '%s', motor ligado %s)" % [main.hud.current, main.s.sim.engine.running], rg.visible and main.s.sim.engine.running and main.lab.cam.mode == "motorista")
	eu.call(14, true); await get_tree().create_timer(2.0).timeout; eu.call(14, false); await shot("menu_%s" % main.s.pkg.id, 5)
	check("direcional regula o volante", car.nodes.steering.position.y > y0 + 0.02 and not main.s.lights.right)
	await _aperta(1); check("B fecha e volta à câmera", not rg.visible and main.lab.cam.mode == "carro" and main.playing)
	App.settings.posto.clear(); car.poe_posto({}); main.hud.visible = false; main.s.lights.low = true
	main.lab.cam.set_mode("motorista"); await shot("%s_0" % main.s.pkg.id, 90)
	for q in [["1", {"va": 1, "ba": 1}], ["2", {"va": -1, "ba": -1}], ["3", {"vp": 1, "bf": -1}], ["4", {"vp": -1, "bf": 1, "va": 1}]]:
		var d := {}
		for k in q[1]: d[k] = VehicleView.POSTO[k][2 if q[1][k] > 0 else 1]
		car.poe_posto(d); await shot("%s_%s" % [main.s.pkg.id, q[0]], 25)
	_end()


## Emblemas e letreiros de perto, na frente, atrás e no volante: --roteiro=marcas --carro=<id>
func _marcas() -> void:
	var car: VehicleView = main.lab.car; main.playing = true;
	for k in main.lab.n:
		if "fan" in String(k): main.lab.n[k].visible = false          # o ventilador fica na frente da câmera
	main.menu.show_menu(false); main.hud.visible = false
	var cx := AABB(); var primeiro := true
	for m: MeshInstance3D in car.body.find_children("*", "MeshInstance3D", true, false):
		if not m.is_visible_in_tree(): continue
		var a: AABB = car.global_transform.affine_inverse() * m.global_transform * m.get_aabb(); cx = a if primeiro else cx.merge(a); primeiro = false
	var c := Camera3D.new(); add_child(c); c.fov = 38.0
	for q in [["f", Vector3(0.0, 0.95, cx.position.z - 1.5), Vector3(0, 0.68, cx.position.z)], ["fl", Vector3(-1.1, 1.0, cx.position.z - 1.3), Vector3(0, 0.7, cx.position.z)], ["t", Vector3(0.0, 1.15, cx.end.z + 1.9), Vector3(0, 0.88, cx.end.z)], ["tl", Vector3(1.1, 1.2, cx.end.z + 1.4), Vector3(0, 0.9, cx.end.z)]]:
		c.look_at_from_position(car.global_transform * q[1], car.global_transform * q[2]); c.current = true; await shot("%s_%s" % [main.s.pkg.id, q[0]], 40)
	var st: Node3D = car.nodes.steering; c.look_at_from_position(car.to_global(car.to_local(st.global_position) + Vector3(0, 0.12, 0.42)), st.global_position); c.near = 0.02; await shot("%s_v" % main.s.pkg.id, 30)
	_end()
