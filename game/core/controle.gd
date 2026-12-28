class_name Controle
extends CanvasLayer
## Controle de videogame: percebe sozinho quando conecta, guarda o que cada botão faz, move o foco dos menus e vibra.

signal mudou                   ## conectou, desconectou ou trocou um botão
signal caiu                    ## o controle em uso foi desconectado
const EIXO := {0: ["Analógico esquerdo ←", "Analógico esquerdo →"], 1: ["Analógico esquerdo ↑", "Analógico esquerdo ↓"], 2: ["Analógico direito ←", "Analógico direito →"], 3: ["Analógico direito ↑", "Analógico direito ↓"], 4: ["LT", "LT"], 5: ["RT", "RT"]}
const BOTAO := {0: "A", 1: "B", 2: "X", 3: "Y", 4: "View", 5: "Xbox", 6: "Menu", 7: "L3", 8: "R3", 9: "LB", 10: "RB", 11: "Direcional ↑", 12: "Direcional ↓", 13: "Direcional ←", 14: "Direcional →", 15: "Compartilhar", 16: "P1", 17: "P2", 18: "P3", 19: "P4"}
## ["e", eixo, lado] ou ["b", botão]. Padrão dos jogos de corrida.
const PADRAO := {
	"acelerar": ["e", 5, 1], "frear": ["e", 4, 1], "esquerda": ["e", 0, -1], "direita": ["e", 0, 1], "freio_mao": ["b", 0], "marcha_desce": ["b", 1], "marcha_sobe": ["b", 2], "interagir": ["b", 3], "porta": ["b", 3], "embreagem": ["b", 9],
	"camera": ["b", 10], "olhar_tras": ["b", 9], "puxada": ["b", 9], "buzina": ["b", 7], "centrar": ["b", 8], "farol": ["b", 11], "motor": ["b", 12], "seta_e": ["b", 13], "seta_d": ["b", 14], "mapa": ["b", 4],
}
const ANALOGICAS := ["acelerar", "frear", "esquerda", "direita"]
const SO_RUA := ["embreagem", "interagir", "recolocar", "olhar_tras", "buzina", "mapa", "farol_alto", "clima", "hora", "centrar", "comandos", "telemetria", "grava_tele"]
const SO_OFICINA := ["puxada", "ventilador", "elevador", "porta"]
var id := -1                   ## controle em uso; -1 é nenhum
var em_uso := false            ## o último comando veio dele
var botoes := {}
var _eixos := {}
var _aviso: Label
var _some := 0.0
var _raiz: Control
var _dono: Control
var _ix := 0
var _forca := Vector2.ZERO
var _tv := 0.0


func _ready() -> void:
	layer = 120
	process_mode = Node.PROCESS_MODE_ALWAYS
	_aviso = Style.label("", 20, Color.WHITE, 600); _aviso.set_anchors_preset(Control.PRESET_CENTER_TOP); _aviso.grow_horizontal = Control.GROW_DIRECTION_BOTH; _aviso.offset_top = 92; _aviso.offset_bottom = 138; _aviso.vertical_alignment = VERTICAL_ALIGNMENT_CENTER; _aviso.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_aviso.add_theme_stylebox_override("normal", Style.margem(Style.box(Color("11151af0"), 12, 1, Style.LINE), 20, 12)); _aviso.visible = false; add_child(_aviso)
	Input.joy_connection_changed.connect(_conexao)
	for i in Input.get_connected_joypads():
		_conexao(i, true)


func monta() -> void:
	InputMap.add_action("pausa")
	var s := InputEventJoypadButton.new(); s.button_index = JOY_BUTTON_START; s.device = -1; InputMap.action_add_event("pausa", s)
	for q in [["ui_accept", JOY_BUTTON_A], ["ui_cancel", JOY_BUTTON_B]]:         # a Godot só traz o teclado nestas duas
		var e := InputEventJoypadButton.new(); e.button_index = q[1]; e.device = -1; InputMap.action_add_event(q[0], e)
	for a in App.bindings:
		_liga(a, PADRAO.get(a, []))


func volante(i: int) -> bool:
	return App.settings.volante.ligado and int(App.settings.volante.id) == i


func nome() -> String:
	return Input.get_joy_name(id).trim_prefix("(").trim_suffix(")") if id >= 0 else ""


func _conexao(i: int, ligou: bool) -> void:
	if ligou:
		if volante(i):
			return
		id = i; em_uso = true
		_diz("Controle conectado")
	elif i == id:
		var usava := em_uso
		var outros := Input.get_connected_joypads().filter(func(k): return k != i and not volante(k))
		id = outros[0] if not outros.is_empty() else -1
		_eixos.clear(); em_uso = false
		for a in App.bindings:           # gatilho preso no fundo não pode continuar acelerando
			Input.action_release(a)
		_diz("Controle desconectado")
		if usava:
			caiu.emit()
	mudou.emit()


func _diz(t: String) -> void:
	_aviso.text = t; _aviso.visible = true; _some = 4.0; Kit.entra(_aviso, Vector2(0, -20))


# ---------- botões
func _liga(a: String, m: Array) -> void:
	for e in InputMap.action_get_events(a):
		if not e is InputEventKey:
			InputMap.action_erase_event(a, e)
	botoes[a] = m
	if m.is_empty():
		return
	var n: InputEvent
	if m[0] == "e":
		n = InputEventJoypadMotion.new(); n.axis = int(m[1]) as JoyAxis; n.axis_value = float(m[2])
	else:
		n = InputEventJoypadButton.new(); n.button_index = int(m[1]) as JoyButton
	n.device = -1                        # qualquer controle, em qualquer entrada
	InputMap.action_add_event(a, n)


## Troca o botão de uma ação. Se outra já usava, as duas trocam de lugar. Devolve o nome da outra.
func troca(a: String, m: Array) -> String:
	var era: Array = botoes.get(a, []); var outra := ""
	for k in botoes:
		if k != a and _igual(botoes[k], m) and _juntas(a, k):
			_liga(k, era if era.is_empty() or era[0] == "b" or k in ANALOGICAS else []); outra = App.bindings[k].label
	_liga(a, m); App.mark_dirty(); mudou.emit()
	return outra


func padrao() -> void:
	for a in App.bindings:
		_liga(a, PADRAO.get(a, []))
	App.mark_dirty(); mudou.emit()


func _igual(a: Array, b: Array) -> bool:
	return a.size() == b.size() and range(a.size()).all(func(i): return str(a[i]) == str(b[i]) if i == 0 else int(a[i]) == int(b[i]))


func _juntas(a: String, b: String) -> bool:
	if "embreagem" in [a, b] and "olhar_tras" in [a, b]:      # dividem o LB: só com a embreagem no botão ele deixa de olhar para trás
		return false
	return not (a in SO_RUA and b in SO_OFICINA or a in SO_OFICINA and b in SO_RUA)


func texto(a: String) -> String:
	var m: Array = botoes.get(a, [])
	if m.is_empty():
		return "—"
	return EIXO.get(int(m[1]), ["Eixo %d −" % int(m[1]), "Eixo %d +" % int(m[1])])[1 if int(m[2]) > 0 else 0] if m[0] == "e" else BOTAO.get(int(m[1]), "Botão %d" % int(m[1]))


func exporta() -> Dictionary:
	var o := {}
	for a in botoes:
		if not _igual(botoes[a], PADRAO.get(a, [])):
			o[a] = botoes[a]
	return o


func importa(d: Dictionary) -> void:
	for a in d:
		if App.bindings.has(a) and d[a] is Array:
			_liga(a, d[a])


## Folga do centro escolhida nas configurações: analógico gasto não puxa o carro sozinho.
func aplica() -> void:
	for a in ["esquerda", "direita"]:
		InputMap.action_set_deadzone(a, float(App.settings.controle.folga))


# ---------- leitura
func _input(e: InputEvent) -> void:
	if e is InputEventJoypadMotion or e is InputEventJoypadButton:
		if volante(e.device):
			return
		if e is InputEventJoypadMotion:
			_eixos[e.axis] = e.axis_value
		if e is InputEventJoypadButton or absf(e.axis_value) > 0.4:
			id = e.device; em_uso = true
	elif e is InputEventKey or e is InputEventMouseButton or (e is InputEventMouseMotion and e.relative.length() > 6.0):
		em_uso = false


## Analógico direito, de -1 a 1, já com folga no centro e resposta suave.
func olhar() -> Vector2:
	var v := Vector2(_eixos.get(2, 0.0), _eixos.get(3, 0.0))
	var k := clampf((v.length() - 0.16) / 0.80, 0.0, 1.0)
	return v.normalized() * pow(k, 1.4) if k > 0.0 else Vector2.ZERO


## Vibração contínua: x é o motor leve (pneu no limite), y o pesado (piso ruim).
func treme(dt: float, v: Vector2) -> void:
	_tv -= dt
	if _tv > 0.0 or id < 0 or not em_uso:
		return
	_tv = 0.08
	v *= float(App.settings.controle.vibra)
	if v.length() > 0.03 or _forca.length() > 0.03:
		Input.start_joy_vibration(id, clampf(v.x, 0.0, 1.0), clampf(v.y, 0.0, 1.0), 0.16)
	_forca = v


func pancada(f: float) -> void:
	if id >= 0 and em_uso and float(App.settings.controle.vibra) > 0.0:
		Input.start_joy_vibration(id, 0.4 * float(App.settings.controle.vibra), clampf(f / 12.0, 0.2, 1.0) * float(App.settings.controle.vibra), 0.25); _tv = 0.25


# ---------- menus
## Sem mouse sempre há um botão escolhido na tela de cima. As telas que aceitam controle ficam no grupo "foco".
func _process(dt: float) -> void:
	if _some > 0.0:
		_some -= dt; _aviso.visible = _some > 0.0
	if not em_uso or App.cortina.visible and App.cortina.f.mouse_filter == Control.MOUSE_FILTER_STOP:
		return
	var topo: Control = null
	for n in get_tree().get_nodes_in_group("foco"):
		if n.is_visible_in_tree() and not n.is_queued_for_deletion():
			topo = n
	var dono := get_viewport().gui_get_focus_owner()
	if topo == null:
		_raiz = null; return
	if dono != null and topo.is_ancestor_of(dono):
		_raiz = topo
		if dono != _dono:
			var i := _lista(topo).find(dono)
			if i >= 0:                       # -1: o botão é de uma tela que está fechando
				_dono = dono; _ix = i; topo.set_meta("ix", i)
		return
	var l := _lista(topo)
	if l.is_empty():
		return
	_raiz = topo; _ix = int(topo.get_meta("ix", 0))          # voltar de uma tela devolve o botão que a abriu
	_ix = mini(_ix, l.size() - 1); _dono = l[_ix]; _dono.grab_focus()


func _lista(r: Control) -> Array:
	return r.find_children("*", "Control", true, false).filter(func(c: Control): return c.get_focus_mode_with_override() == Control.FOCUS_ALL and c.is_visible_in_tree() and not (c is BaseButton and c.disabled) and not c is ScrollContainer and not c.is_queued_for_deletion())
