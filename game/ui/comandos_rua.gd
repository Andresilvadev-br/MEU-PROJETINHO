class_name ComandosRua
extends PanelContainer
## Comandos do carro sem tirar as mãos do controle: segurar o direcional para cima abre, o direcional escolhe, A aciona, B fecha. O jogo não para.

const SEGURA := 0.35           ## toque rápido continua ligando o farol
const SOME := 8.0
var r: Node                     ## a rua ou a oficina
var _linhas := []              ## [caixa, rótulo do estado, item]
var _i := 0
var _parado := 0.0
var _espera := -1.0
var _tranca := 0               ## botão que fechou o menu: ao ser solto não pode puxar freio de mão nem trocar marcha


func setup(cena: Node) -> void:
	r = cena; visible = false; mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_theme_stylebox_override("panel", Style.margem(Style.box(Color("0a0d10e6"), 14), 14, 14))
	set_anchors_preset(Control.PRESET_TOP_LEFT); position = Vector2(28, 140); custom_minimum_size.x = 380


func _itens() -> Array:
	if not r is Rua: return r.itens_comandos()
	var L: Dictionary = r.s.lights; var sim: VehicleSim = r.s.sim; var lig := func(v: bool) -> String: return "ligado" if v else "desligado"
	var o := [
		["farol", "Farol", lig.call(L.low)], ["farol_alto", "Farol alto", lig.call(L.high)], ["alerta", "Pisca-alerta", lig.call(L.hazard)], ["limpador", "Limpador", lig.call(L.wiper)],
		["luz_teto", "Luz interna", lig.call(L.dome)], ["vidros", "Vidros", "abertos" if r.car.goal.get("window_fl", 0.0) > .5 else "fechados"],
		["modo", "Modo de condução", {"eco": "econômico", "normal": "normal", "sport": "esportivo"}.get(sim.mode, sim.mode)]]
	if sim.tem_4x4(): o.append(["tracao", "Tração", ["4x2", "4x4", "4x4 reduzida"][sim.tracao]])
	o += [["telemetria", "Telemetria", "ligado" if r.hud.tele.visible else "desligado"], ["grava_tele", "Gravar telemetria", "gravando" if r.hud.tele.gravando() else ""]]
	o += [["capo", "Capô", ""], ["mala", String(r.car.anim.hinges.tailgate.label), "aberta" if r.car.goal.tailgate > .5 else ""], ["porta", "Porta do motorista", ""], ["recolocar", "Chamar o guincho" if sim.atolado else "Recolocar na pista", ""]]
	if r.s.resolved.chassis.has("cacamba"): o.insert(o.size() - 2, ["carga", "Carga na caçamba", r.s.texto_carga()])
	if r.car.tem_capota(): o.insert(o.size() - 2, item_capota(r.car))
	return o


static func item_capota(car: VehicleView) -> Array:
	return ["capota", "Capota marítima", "aberta" if car.goal.tonneau > .5 else "fechada"]


func abre() -> void:
	if visible: fecha(); return
	for c in get_children(): remove_child(c); c.queue_free()
	_linhas.clear(); _i = 0; _parado = 0.0
	var v := VBoxContainer.new(); v.add_theme_constant_override("separation", 3); add_child(v)
	v.add_child(Style.label("Comandos do carro", 22, Color.WHITE, 700))
	for q in _itens():
		var p := PanelContainer.new(); var h := HBoxContainer.new(); p.add_child(h)
		var a := Style.label(q[1], 19, Style.TXT, 600); a.size_flags_horizontal = Control.SIZE_EXPAND_FILL; var b := Style.label(q[2], 18, Style.DIM); var t := Style.label(App.key_text(q[0]) if App.bindings.has(q[0]) and not App.controle.em_uso else "", 15, Style.DIM)
		h.add_theme_constant_override("separation", 14); h.add_child(a); h.add_child(b); h.add_child(t); v.add_child(p); _linhas.append([p, b, q])
	v.add_child(Style.label("Direcional escolhe   A aciona   B fecha" if App.controle.em_uso else "Setas escolhem   Enter aciona   Esc fecha", 15, Style.DIM))
	visible = true; _pinta(); reset_size(); Kit.entra(self, Vector2(-24, 0), 0.0, 0.16)


func fecha() -> void:
	visible = false


func _pinta() -> void:
	var it := _itens()
	for k in _linhas.size():
		var q: Array = _linhas[k]
		(q[0] as PanelContainer).add_theme_stylebox_override("panel", Style.margem(Style.box(Color(Style.YELLOW, .20) if k == _i else Color.TRANSPARENT, 8, 1 if k == _i else 0, Style.YELLOW), 12, 5))
		if k < it.size(): (q[1] as Label).text = it[k][2]; (q[1] as Label).add_theme_color_override("font_color", Style.GREEN if it[k][2] in ["ligado", "abertos", "aberta"] else Style.DIM)


## Devolve true quando o botão foi do menu e não deve chegar ao carro.
func recebe(e: InputEvent) -> bool:
	if e is InputEventJoypadButton:
		if not e.pressed and e.button_index == _tranca - 1: _tranca = 0; return true
		if not visible and e.is_action("farol"):
			if e.pressed: _espera = 0.0
			elif _espera >= 0.0: _espera = -1.0; r.aciona("farol")
			return true
	if not visible or not e.is_pressed(): return false
	var tecla: int = e.physical_keycode if e is InputEventKey else -1; var bt: int = e.button_index if e is InputEventJoypadButton else -1
	var anda := 1 if bt == JOY_BUTTON_DPAD_DOWN or tecla == KEY_DOWN else -1 if bt == JOY_BUTTON_DPAD_UP or tecla == KEY_UP else 0
	if anda != 0:
		_i = posmod(_i + anda, _linhas.size()); _parado = 0.0; _pinta(); return true
	if e.is_echo(): return tecla in [KEY_ENTER, KEY_ESCAPE]
	if bt == JOY_BUTTON_A or tecla in [KEY_ENTER, KEY_KP_ENTER]:
		_tranca = bt + 1; _parado = 0.0; var k: String = _linhas[_i][2][0]
		if k == "recolocar": fecha()
		r.aciona(k); _pinta(); return true
	if bt in [JOY_BUTTON_B, JOY_BUTTON_DPAD_LEFT] or tecla == KEY_ESCAPE:
		_tranca = bt + 1; fecha(); return true
	return bt == JOY_BUTTON_DPAD_RIGHT


func _process(dt: float) -> void:
	if _espera >= 0.0:
		_espera += dt
		if _espera > SEGURA: _espera = -1.0; abre()
	if visible:
		_parado += dt
		if _parado > SOME or r.parado: fecha()
