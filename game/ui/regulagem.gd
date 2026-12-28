class_name Regulagem
extends PanelContainer
## Regulagem de volante e banco com o carro andando ou parado: segurar o direcional para baixo (ou a seta para baixo do teclado) abre.
## Para cima e para baixo escolhe, para os lados regula, A volta ao original, B fecha. Fica guardada para cada carro.

const SEGURA := 0.35           ## toque rápido continua ligando o motor
const SOME := 10.0
const PONTAS := {"va": ["baixo", "alto"], "vp": ["longe", "perto"], "ba": ["baixo", "alto"], "bf": ["frente", "trás"]}
var r: Node                    ## a rua ou a oficina (Main)
var _linhas := []
var _i := 0
var _parado := 0.0
var _espera := -1.0
var _tranca := 0
var _lado := 0                 ## lado que está sendo segurado
var _vel := 0.0
var _antes := ""               ## câmera de antes: volta ao fechar


func setup(dono: Node) -> void:
	r = dono; visible = false; mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_theme_stylebox_override("panel", Style.margem(Style.box(Color("0a0d10e6"), 14), 16, 14))
	set_anchors_preset(Control.PRESET_TOP_LEFT); position = Vector2(28, 140); custom_minimum_size.x = 430


func _car() -> VehicleView:
	return r.car if r is Rua else r.lab.car


func _camera() -> String:
	return r.cam.mode if r is Rua else r.lab.cam.mode


func _poe_camera(m: String) -> void:
	if m == _camera(): return
	if r is Rua: r.cam.poe(m)
	else: r.lab.cam.set_mode(m)


func _comandos() -> bool:
	return (r.hud.comandos if r is Rua else r.comandos).visible


func _ocupado() -> bool:
	return r.parado if r is Rua else not r.playing or r.hud.current != "" or r.s.dyno.busy()


func abre() -> void:
	if visible: fecha(); return
	for c in get_children(): remove_child(c); c.queue_free()
	_linhas.clear(); _i = 0; _parado = 0.0; _lado = 0
	var v := VBoxContainer.new(); v.add_theme_constant_override("separation", 6); add_child(v)
	v.add_child(Style.label("Volante e banco", 22, Color.WHITE, 700))
	for k in VehicleView.POSTO:
		var p := PanelContainer.new(); var c := VBoxContainer.new(); var h := HBoxContainer.new(); p.add_child(c); c.add_child(h)
		var a := Style.label(VehicleView.POSTO[k][0], 19, Style.TXT, 600); a.size_flags_horizontal = Control.SIZE_EXPAND_FILL; var n := Style.label("", 17, Style.DIM); h.add_child(a); h.add_child(n)
		var b := ProgressBar.new(); b.show_percentage = false; b.custom_minimum_size.y = 8; b.min_value = VehicleView.POSTO[k][1]; b.max_value = VehicleView.POSTO[k][2]; b.step = 0.0
		b.add_theme_stylebox_override("background", Style.box(Color("ffffff20"), 4)); b.add_theme_stylebox_override("fill", Style.box(Style.YELLOW, 4)); c.add_child(b)
		v.add_child(p); _linhas.append([p, n, b, k])
	v.add_child(Style.label("Direcional: escolhe e regula   A original   B fecha" if App.controle.em_uso else "Setas: escolhem e regulam   Enter original   Esc fecha", 15, Style.DIM))
	_antes = _camera(); _poe_camera("motorista")
	visible = true; _pinta(); reset_size(); Kit.entra(self, Vector2(-24, 0), 0.0, 0.16)


func fecha() -> void:
	if not visible: return
	visible = false; _lado = 0
	if _camera() == "motorista" and _antes != "" and (r is Rua or r.playing): _poe_camera(_antes)
	_antes = ""; App.settings.posto[r.s.pkg.id] = _car().posto.duplicate(); App.mark_dirty()


func _pinta() -> void:
	for k in _linhas.size():
		var q: Array = _linhas[k]; var x: float = _car().posto[q[3]]; var mm := roundi(x * 1000.0)
		(q[0] as PanelContainer).add_theme_stylebox_override("panel", Style.margem(Style.box(Color(Style.YELLOW, .20) if k == _i else Color.TRANSPARENT, 8, 1 if k == _i else 0, Style.YELLOW), 12, 6))
		(q[1] as Label).text = "original" if mm == 0 else "%s mm mais %s" % [App.num(absf(mm), 0), PONTAS[q[3]][0 if mm < 0 else 1]]
		(q[2] as ProgressBar).value = x


## Devolve true quando o botão foi do menu e não deve chegar ao carro.
func recebe(e: InputEvent) -> bool:
	var bt: int = e.button_index if e is InputEventJoypadButton else -1; var tecla: int = e.physical_keycode if e is InputEventKey else -1
	if bt >= 0:
		if not e.pressed and bt == _tranca - 1: _tranca = 0; return true
		if not visible and e.is_action("motor") and not _comandos():
			if e.pressed: _espera = 0.0
			elif _espera >= 0.0: _espera = -1.0; r.s.toggle_engine()
			return true
	if not visible:
		if tecla >= 0 and e.is_action_pressed("regulagem") and not _comandos(): abre(); return true
		return false
	var lado := 1 if bt == JOY_BUTTON_DPAD_RIGHT or tecla == KEY_RIGHT else -1 if bt == JOY_BUTTON_DPAD_LEFT or tecla == KEY_LEFT else 0
	if lado != 0:
		if e.is_pressed():
			if not e.is_echo(): _lado = lado; _vel = 0.0; _anda(lado * 0.004)
		elif _lado == lado: _lado = 0
		return true
	if not e.is_pressed(): return bt in [JOY_BUTTON_DPAD_UP, JOY_BUTTON_DPAD_DOWN]
	var anda := 1 if bt == JOY_BUTTON_DPAD_DOWN or tecla == KEY_DOWN else -1 if bt == JOY_BUTTON_DPAD_UP or tecla == KEY_UP else 0
	if anda != 0: _i = posmod(_i + anda, _linhas.size()); _lado = 0; _parado = 0.0; _pinta(); return true
	if bt == JOY_BUTTON_A or tecla in [KEY_ENTER, KEY_KP_ENTER]:
		_tranca = bt + 1; _car().posto[_linhas[_i][3]] = 0.0; _parado = 0.0; _pinta(); return true
	if bt == JOY_BUTTON_B or tecla == KEY_ESCAPE: _tranca = bt + 1; fecha(); return true
	return false


## Aberto, pega os botões antes da interface: na oficina sempre há um botão da tela com o foco e ele ficaria com o direcional.
func _input(e: InputEvent) -> void:
	if visible and (e is InputEventKey or e is InputEventJoypadButton) and recebe(e): get_viewport().set_input_as_handled()


func _anda(d: float) -> void:
	var k: String = _linhas[_i][3]; _car().posto[k] = clampf(_car().posto[k] + d, VehicleView.POSTO[k][1], VehicleView.POSTO[k][2]); _parado = 0.0; _pinta()


func _process(dt: float) -> void:
	if _espera >= 0.0:
		_espera += dt
		if _espera > SEGURA: _espera = -1.0; abre()
	if not visible: return
	if _lado != 0:
		_vel += dt
		if _vel > 0.3: _anda(_lado * dt * 0.035)
	_parado += dt
	if _parado > SOME or _ocupado() or _comandos(): fecha()
