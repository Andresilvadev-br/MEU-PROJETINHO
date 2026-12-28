extends Node3D
## Ponto de entrada: carrega a oficina, liga interface e comandos.

var s := Session.new()
var lab := DynoLab.new()
var hud := Hud.new()
var menu := MainMenu.new()
var deck := MediaDeck.new()
var regulagem := Regulagem.new()          ## volante e banco: segurar o direcional para baixo
var comandos := ComandosRua.new()          ## segurar o direcional para cima, como na rua
var parado := false
var playing := false
var _drag := false
var _moved := 0.0
var _hover: Node3D
var _load_ms := 0


func _ready() -> void:
	get_tree().auto_accept_quit = false
	App.cortina.mostra("Preparando a oficina")
	await get_tree().process_frame
	await get_tree().process_frame
	var t0 := Time.get_ticks_msec()
	if App.direto == "":                     # no menu o fundo é sempre o laboratório
		App.troca_modo("lab")
	add_child(s)
	if not s.open(App.vehicle_id):
		_fail("O pacote do veículo está incompleto:\n" + "\n".join(s.pkg.errors)); return
	add_child(lab)
	if not lab.setup(s):
		_fail("Não consegui carregar o modelo 3D do veículo."); return
	lab.car.add_child(deck)
	var ms := MediaScreen.new(); ms.deck = deck; ms.s = s
	lab.attach_media(ms)
	add_child(hud); hud.setup(s, lab, deck); hud.exit_requested.connect(_sair); hud.add_child(regulagem); regulagem.setup(self)
	hud.add_child(comandos); comandos.setup(self)
	add_child(menu); menu.setup(hud, s); menu.enter.connect(enter); menu.mundo.connect(_mundo); menu.pista.connect(_pista)
	s.event.connect(_on_event)
	_load_ms = Time.get_ticks_msec() - t0
	to_menu()
	lab.cam.set_mode("menu", true)
	if App.direto != "":
		enter(App.direto); App.direto = ""
	await get_tree().process_frame
	App.cortina.some()
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--roteiro=rua") and a != "--roteiro=rua_oficina":          # no executável final não dá para abrir a cena direto
			_mundo()
		elif a.begins_with("--roteiro="):
			var r: Node = load("res://tests/playthrough.gd").new(); r.set("main", self); r.set("what", a.get_slice("=", 1)); add_child(r)


func _fail(t: String) -> void:
	push_error(t)
	App.cortina.falha(t)


func enter(tab: String) -> void:
	playing = true
	menu.show_menu(false); hud.visible = true
	App.sfx("ui_ok")
	lab.cam.set_mode("carro" if tab != "dyno" else "motorista")
	if tab != hud.current:
		hud.open_tab(tab)


## Mundo aberto: outra garagem, outro arquivo de progresso.
func _mundo() -> void:
	s.close()
	App.direto = ""
	App.troca_modo("mundo")
	set_process_unhandled_input(false)
	App.vai("res://scenes/rua/mundo.tscn")


func _pista() -> void:
	s.close()
	set_process_unhandled_input(false)
	App.vai("res://scenes/rua/pista.tscn")


## Da oficina se sai para a rua ou para o menu, conforme de onde se veio.
func _sair() -> void:
	if App.modo == "mundo":
		_mundo()
	else:
		to_menu()


func to_menu() -> void:
	playing = false
	hud.visible = false; menu.show_menu(true); menu.refresh(s)
	if s.dyno.busy():
		s.dyno.abort("Teste interrompido.")
	lab.cam.ui_open = false
	lab.cam.set_mode("menu")


func _on_event(k: String) -> void:
	var p := lab.car.to_global(Vector3(0, .8, -.2))
	if k == "erro":
		App.sfx("ui_erro")
	else:
		App.sfx(k, p, lab.car, -4.0 if k.begins_with("seta") else 0.0)


func _notification(w: int) -> void:
	if w == NOTIFICATION_WM_CLOSE_REQUEST:
		if s.pkg:
			s.close()
		App.encerra()


func _process(dt: float) -> void:
	if s.pkg == null or lab.cam == null:
		return
	deck.powered = s.ignition != Session.IGN_OFF
	deck.sub = int(lab.car.custom.get("subwoofer", 0)) == 1
	deck.outside = 0.0 if lab.cam.mode == "motorista" else 1.0 - lab.car.any_open()
	if s.dyno.busy():
		return
	s.sim.gearbox.manda = int(App.settings.manual) > 0          # na oficina a embreagem é sempre do jogo
	var typing := get_viewport().gui_get_focus_owner() is LineEdit
	var g := Input.get_action_strength("acelerar") if playing and not typing else 0.0
	var b := Input.get_action_strength("frear") if playing and not typing else 0.0
	s.sim.pedal = move_toward(s.sim.pedal, maxf(g, hud.hold_throttle if playing else 0.0), dt * 4.0)
	s.sim.brake = move_toward(s.sim.brake, b, dt * 5.0)
	var st := Input.get_axis("direita", "esquerda") if playing else 0.0
	s.sim.steer = move_toward(s.sim.steer, st, dt * (1.6 if absf(st) > 0.01 else 2.4))
	if playing and not _drag:
		_look_at_mouse()


func _look_at_mouse() -> void:
	var h: Node3D = null
	var t := ""
	if get_viewport().gui_get_hovered_control() == null:
		var hit := _pick()
		if not hit.is_empty():
			h = hit.collider
			t = _describe(h.get_meta("action"), h.get_meta("node"))
	_hover = h if t != "" else null
	hud.hint(t)
	Input.set_default_cursor_shape(Input.CURSOR_POINTING_HAND if _hover else Input.CURSOR_ARROW)


func _pick() -> Dictionary:
	var m := get_viewport().get_mouse_position(); var c := lab.cam.cam
	var a := c.project_ray_origin(m)
	var q := PhysicsRayQueryParameters3D.create(a, a + c.project_ray_normal(m) * 9.0, 2)
	q.hit_from_inside = false
	return get_world_3d().direct_space_state.intersect_ray(q)


func _describe(a: String, node: String) -> String:
	var g: Dictionary = lab.car.goal
	match a:
		"porta", "abrir": return "%s %s" % ["Fechar" if g[node] > .5 else "Abrir", String(lab.car.anim.hinges[node].label).to_lower()]
		"motor": return "Desligar o motor" if s.sim.engine.running else "Dar partida"
		"cambio": return "Trocar de marcha" if s.sim.gearbox.kind == "manual" else "Trocar posição do câmbio"
		"capota": return "%s a capota marítima" % ("Fechar" if g.tonneau > .5 else "Abrir")
		"freio_mao": return "Soltar freio de mão" if s.sim.handbrake else "Puxar freio de mão"
		"sentar": return "Sentar no banco do motorista" if lab.cam.mode != "motorista" else ""
		"limpador": return "Ligar limpadores" if not s.lights.wiper else "Desligar limpadores"
		"multimidia": return "Abrir a multimídia"
		"peca":
			if g.hood < .5:
				return ""
			var slot: String = {"turbo_stock": "turbo", "engine_block": "pistons", "battery": "battery", "intake_stock": "intake", "intake_manifold": "intake", "radiator_stock": "radiator"}[node]
			return "%s: %s" % [PartsCatalog.slots()[slot], PartsCatalog.part(s.build[slot]).name]
	return ""


func _click() -> void:
	if _hover == null:
		return
	var a: String = _hover.get_meta("action"); var node: String = _hover.get_meta("node")
	match a:
		"porta", "abrir": lab.car.toggle(node)
		"motor": s.toggle_engine()
		"cambio":
			var gb := s.sim.gearbox
			if gb.kind != "manual": s.select((gb.selector + 1) % 5)
			elif gb.gear >= gb.ratios.size(): s.select(Gearbox.Sel.N)
			else: s.shift(1)
		"capota": _capota()
		"freio_mao": s.toggle_handbrake()
		"sentar": lab.cam.set_mode("motorista"); App.sfx("cinto", lab.car.global_position + Vector3(0, .9, 0), lab.car, -4.0)
		"limpador": s.lights.wiper = not s.lights.wiper
		"multimidia":
			if hud.current != "som":
				hud.open_tab("som")
		"peca":
			hud._slot = {"turbo_stock": "turbo", "engine_block": "pistons", "battery": "battery", "intake_stock": "intake", "intake_manifold": "intake", "radiator_stock": "radiator"}[node]
			if hud.current != "pecas":
				hud.open_tab("pecas")
			else:
				hud.rebuild()


func _input(e: InputEvent) -> void:
	if playing and lab.cam and hud.current == "" and (comandos.visible or not s.dyno.busy()) and comandos.recebe(e):
		get_viewport().set_input_as_handled()


func aciona(k: String) -> void:
	_acoes()[k].call()


func itens_comandos() -> Array:
	var L := s.lights; var g: Dictionary = lab.car.goal; var ab := func(n: String) -> String: return "aberta" if g.get(n, 0.0) > .5 else ""
	var o := [["farol", "Farol", "ligado" if L.low else "desligado"], ["alerta", "Pisca-alerta", "ligado" if L.hazard else "desligado"], ["limpador", "Limpador", "ligado" if L.wiper else "desligado"], ["luz_teto", "Luz interna", "ligado" if L.dome else "desligado"], ["vidros", "Vidros", "abertos" if g.window_fl > .5 else "fechados"], ["capo", "Capô", "aberto" if g.hood > .5 else ""], ["mala", String(lab.car.anim.hinges.tailgate.label), ab.call("tailgate")]]
	if lab.car.tem_capota(): o.append(ComandosRua.item_capota(lab.car))
	return o + [["porta_lado", "Porta do motorista", ab.call("door_fl")], ["porta_outra", "Porta do passageiro", ab.call("door_fr")]]


func _unhandled_input(e: InputEvent) -> void:
	if lab.cam == null:
		return
	if playing and hud.current == "" and not s.dyno.busy() and regulagem.recebe(e):
		get_viewport().set_input_as_handled(); return
	if e.is_action_pressed("foto"):
		_photo(); return
	if e.is_action_pressed("ui_cancel") or e.is_action_pressed("pausa"):
		if not playing:
			menu.voltar(); return
		if hud.current != "":
			hud.open_tab(hud.current)
		else:
			_sair()
		return
	if not playing:
		return
	if e is InputEventJoypadButton and e.pressed and hud.current != "" and e.button_index in [JOY_BUTTON_LEFT_SHOULDER, JOY_BUTTON_RIGHT_SHOULDER]:      # com painel aberto, LB e RB passam as abas
		get_viewport().set_input_as_handled(); hud.passa(-1 if e.button_index == JOY_BUTTON_LEFT_SHOULDER else 1); return
	if e is InputEventMouseButton:
		if e.button_index in [MOUSE_BUTTON_LEFT, MOUSE_BUTTON_RIGHT]:
			if e.pressed:
				_drag = true; _moved = 0.0
			else:
				_drag = false
				if e.button_index == MOUSE_BUTTON_LEFT and _moved < 6.0:
					_look_at_mouse(); _click()
		elif e.pressed and e.button_index == MOUSE_BUTTON_WHEEL_UP:
			lab.cam.zoom(-1.0)
		elif e.pressed and e.button_index == MOUSE_BUTTON_WHEEL_DOWN:
			lab.cam.zoom(1.0)
	elif e is InputEventMouseMotion and _drag:
		_moved += e.relative.length()
		lab.cam.drag(e.relative)
	elif e is InputEventKey or e is InputEventJoypadButton:
		_keys(e)


func _acoes() -> Dictionary:
	var L := s.lights
	return {
		"porta_lado": func(): lab.car.toggle("door_fl"), "porta_outra": func(): lab.car.toggle("door_fr"),
		"motor": func(): s.toggle_engine(), "marcha_sobe": func(): s.shift(1), "marcha_desce": func(): s.shift(-1), "freio_mao": func(): s.toggle_handbrake(),
		"cambio_p": func(): s.select(Gearbox.Sel.P), "cambio_r": func(): s.select(Gearbox.Sel.R), "cambio_n": func(): s.select(Gearbox.Sel.N), "cambio_d": func(): s.select(Gearbox.Sel.D), "cambio_m": func(): s.select(Gearbox.Sel.M),
		"farol": func(): L.low = not L.low; _on_event("botao"), "seta_e": func(): L.left = not L.left; L.right = false, "seta_d": func(): L.right = not L.right; L.left = false, "alerta": func(): L.hazard = not L.hazard, "limpador": func(): L.wiper = not L.wiper; _on_event("botao"), "luz_teto": func(): L.dome = not L.dome; _on_event("botao"),
		"porta": _seat, "capo": func(): lab.car.toggle("hood"), "mala": func(): lab.car.toggle("tailgate"), "capota": func(): _capota(), "comandos": func(): comandos.abre(), "vidros": _windows, "camera": func(): lab.cam.next(), "puxada": func(): hud._toggle_pull(), "ventilador": func(): s.fan = not s.fan, "som": func(): deck.toggle(), "faixa_prox": func(): deck.passa(1), "faixa_ant": func(): deck.passa(-1),
		"elevador": func(): lab.lift_goal = (0.0 if lab.lift_goal > .5 else 1.75) if lab.on_lift else 0.0, "modo": func(): s.next_mode(), "interface": func(): hud.visible = not hud.visible, "desempenho": func(): App.set_setting("show_fps", not App.settings.show_fps),
	}


func _keys(e: InputEvent) -> void:
	var acts := _acoes()
	for k in acts:
		if InputMap.has_action(k) and e.is_action_pressed(k):
			get_viewport().set_input_as_handled(); acts[k].call(); return


## Entra ou sai pela porta do motorista, com a porta abrindo e fechando.
func _seat() -> void:
	var c := lab.car; var inside := lab.cam.mode == "motorista"
	c.set_open("door_fl", 1.0)
	await get_tree().create_timer(0.55).timeout
	lab.cam.set_mode("carro" if inside else "motorista")
	await get_tree().create_timer(0.9).timeout
	c.set_open("door_fl", 0.0)


func _capota() -> void:
	if lab.car.tem_capota(): lab.car.toggle("tonneau")
	else: hud.toast("Este carro não tem capota marítima.", "aviso")


func _windows() -> void:
	if s.ignition == Session.IGN_OFF:
		hud.toast("Os vidros são elétricos: ligue a ignição.", "aviso"); return
	var v := 0.0 if lab.car.goal.window_fl > .5 else 1.0
	for w in lab.car.anim.slides:
		lab.car.set_open(w, v)


func _photo() -> void:
	DirAccess.make_dir_recursive_absolute("user://fotos")
	var p := "user://fotos/%s.png" % Time.get_datetime_string_from_system().replace(":", "-")
	var err := get_viewport().get_texture().get_image().save_png(p)
	hud.toast("Foto salva em %s" % ProjectSettings.globalize_path(p) if err == OK else "Não consegui salvar a foto.", "ok" if err == OK else "erro")
