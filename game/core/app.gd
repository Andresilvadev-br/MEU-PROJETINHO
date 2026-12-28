extends Node
## Estado global: configurações, garagem salva em disco, unidades e efeitos sonoros.

signal settings_changed
signal toast(text: String, kind: String)

const VERSION := 1
const BUSES := ["Motor", "Cabine", "Efeitos", "Multimidia", "Interface"]
const DEFAULTS := {
	"torque_unit": "kgfm", "quality": "alto", "vsync": true, "fps_limit": 0, "scale": 1.0, "fullscreen": false, "show_fps": false,
	"volume": {"Master": 0.9, "Motor": 0.9, "Cabine": 0.8, "Efeitos": 0.8, "Multimidia": 0.6, "Interface": 0.6},
	"eq": [0.0, 0.0, 0.0, 0.0, 0.0, 0.0], "fonte_som": "jogo", "som_carro": true, "som_qualidade": 2, "fov": 62.0, "mouse": 1.0, "invert_y": false, "start_help": true, "updates": true,
	"direcao": {"nome": "equilibrada", "volta": 1, "abs": true, "tcs": true, "esc": 2, "teclado": 1.0, "controle": 1.0, "curva": 1.25, "pega": 1.2},
	"farol_auto": true, "rastros": 1, "posto": {}, "controle": {"olhar": 1.0, "folga": 0.10, "vibra": 0.8},
	"camera": {"macia": 0.5, "tremor": 0.5, "campo": 0.6, "olha_curva": 0.5, "mostrador": false},
	"re_auto": true, "manual": 1, "volante": {"ligado": false, "id": 0, "giro": [0, 0.0, -1.0], "acel": [2, 1.0, -1.0], "freio": [3, 1.0, -1.0], "embreagem": [1, 1.0, -1.0], "forca": 1.0},
}
var settings := DEFAULTS.duplicate(true)
var garage := {}               ## id do veículo -> estado salvo
var vehicle_id := "wolks_tairus_200tsi"
var bindings := {}
var SAVE := "user://garagem.json"          ## laboratório e configurações
var SAVE_MUNDO := "user://mundo.json"     ## progresso do mundo aberto, sem misturar com o laboratório
var modo := "lab"              ## "lab" ou "mundo": diz qual garagem está em uso
var mundo := {"pos": [], "hora": 8.5, "clima": "limpo", "muda": true, "visitados": []}
var direto := ""               ## tela que a oficina abre sem passar pelo menu
var _outro := {"lab": {}, "mundo": {}}
var _dirty := false
var _sfx := {}
var atualizador := Atualizador.new()
var controle := Controle.new()
var cortina := Kit.Cortina.new()


func _ready() -> void:
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--roteiro="):           # testes automáticos nunca tocam na garagem do jogador
			SAVE = "user://garagem_teste.json"
			SAVE_MUNDO = "user://mundo_teste.json"
			if not " --trocar=" in " " + " ".join(OS.get_cmdline_user_args()):
				for f in [SAVE, SAVE + ".anterior", SAVE_MUNDO, SAVE_MUNDO + ".anterior"]:
					DirAccess.remove_absolute(ProjectSettings.globalize_path(f))
	_setup_buses()
	_setup_input()
	load_state()
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--carro="):
			vehicle_id = a.get_slice("=", 1)
	if not vehicle_id in VehiclePackage.list_ids():
		vehicle_id = VehiclePackage.list_ids()[0]
	apply_settings()
	add_child(atualizador)
	add_child(controle)
	add_child(cortina)
	var t := Timer.new()
	t.wait_time = 5.0
	t.timeout.connect(func(): if _dirty: save_state())
	add_child(t)
	t.start()


## Solta ícones, tema e sombreadores guardados antes de o Godot desligar o vídeo.
func _exit_tree() -> void:
	Style._ic.clear(); Style._tema = null; Kit._vidros.clear(); Kit.Foto._sh = null


func _notification(what: int) -> void:
	if what == NOTIFICATION_WM_CLOSE_REQUEST or what == NOTIFICATION_PREDELETE:
		if _dirty:
			save_state()


var _saindo := false
var _indo := false


## Troca de cena no fim do quadro. Trocar no meio de um comando apaga a tela que ainda está atendendo ao botão: no editor é só um aviso, no executável derruba o jogo.
func vai(cena: String) -> void:
	if _indo or _saindo:
		return
	_indo = true
	get_viewport().gui_release_focus()
	if get_tree().current_scene: get_tree().current_scene.process_mode = Node.PROCESS_MODE_DISABLED      # a cena que sai para no lugar enquanto a tela escurece
	await cortina.mostra("Preparando a oficina" if cena.ends_with("main.tscn") else "Preparando a pista" if cena.ends_with("pista.tscn") else "Preparando a região", 0.18)
	await get_tree().process_frame
	get_tree().change_scene_to_file(cena)
	_indo = false


## Nome do botão ou da tecla, conforme o que a pessoa está usando.
func comando(a: String) -> String:
	return controle.texto(a) if controle.em_uso else key_text(a)


## Fecha o jogo aos poucos: cala o som, solta a cena e só então sai. De vez em quando o Godot 4.8 cai (0xc0000005) desmontando tudo de uma vez; causa exata não provada, ver docs/PROXIMOS_PASSOS.md.
func encerra(codigo := 0) -> void:
	if _saindo:
		return
	_saindo = true
	for t in ["AudioStreamPlayer", "AudioStreamPlayer3D"]:
		for p in get_tree().root.find_children("*", t, true, false):
			p.stop(); p.stream = null
	if get_tree().current_scene:
		get_tree().current_scene.queue_free()
	await get_tree().create_timer(0.25, true, false, true).timeout
	get_tree().quit(codigo)


# ---------- unidades
func torque(nm: float) -> float:
	return nm / 9.80665 if settings.torque_unit == "kgfm" else nm


func torque_text(nm: float) -> String:
	return ("%.1f kgfm" % torque(nm) if settings.torque_unit == "kgfm" else "%.0f N·m" % nm).replace(".", ",")


static func num(v: float, dec := 0) -> String:
	return String.num(v, dec).pad_decimals(dec).replace(".", ",") if dec > 0 else str(roundi(v))


static func money(v: float) -> String:
	var s := str(int(v))
	var out := ""
	for i in s.length():
		if i > 0 and (s.length() - i) % 3 == 0:
			out += "."
		out += s[i]
	return "R$ " + out


# ---------- persistência
func vehicle_state(pkg: VehiclePackage) -> Dictionary:
	if not garage.has(pkg.id):
		garage[pkg.id] = {"build": pkg.manifest.stock_build.duplicate(), "custom": {}, "damage": {}, "history": [], "ethanol": 1.0, "fuel": 30.0, "ecu_custom": {}, "km": 0.0, "log": []}
	var st: Dictionary = garage[pkg.id]
	for slot in pkg.manifest.stock_build:
		if not st.build.has(slot) or PartsCatalog.part(st.build[slot]).is_empty():
			st.build[slot] = pkg.manifest.stock_build[slot]
	return st


## Troca o carro da oficina. A cena é montada de novo, porque cada carro tem malha, som e medidas próprias.
func change_vehicle(id: String) -> void:
	if id == vehicle_id:
		return
	vehicle_id = id
	save_state()
	vai(get_tree().current_scene.scene_file_path)


## Passa da garagem do laboratório para a do mundo aberto e vice-versa. Quem chama troca de cena em seguida.
func troca_modo(m: String) -> void:
	if m == modo:
		return
	_outro[modo] = {"garage": garage, "vehicle": vehicle_id}
	modo = m
	garage = _outro[m].get("garage", {})
	vehicle_id = _outro[m].get("vehicle", vehicle_id)
	if not vehicle_id in VehiclePackage.list_ids():
		vehicle_id = VehiclePackage.list_ids()[0]
	_dirty = true


func mark_dirty() -> void:
	_dirty = true


func save_state() -> void:
	_dirty = false
	_outro[modo] = {"garage": garage, "vehicle": vehicle_id}
	var lab: Dictionary = _outro.lab
	_grava(SAVE, {"version": VERSION, "settings": settings, "vehicle": lab.get("vehicle", vehicle_id), "garage": lab.get("garage", {}), "bindings": _export_bindings(), "controle": controle.exporta()})
	if not _outro.mundo.is_empty():
		_grava(SAVE_MUNDO, {"version": VERSION, "vehicle": _outro.mundo.vehicle, "garage": _outro.mundo.garage, "mundo": mundo})


func _grava(caminho: String, d: Dictionary) -> void:
	var tmp := caminho + ".novo"
	var f := FileAccess.open(tmp, FileAccess.WRITE)
	if f == null:
		push_error("Não foi possível salvar: %s" % error_string(FileAccess.get_open_error()))
		toast.emit("Não consegui salvar o progresso no disco.", "erro")
		return
	f.store_string(JSON.stringify(d, " "))
	f.close()
	# troca atômica: um desligamento no meio não corrompe o salvamento anterior
	if FileAccess.file_exists(caminho):
		DirAccess.copy_absolute(ProjectSettings.globalize_path(caminho), ProjectSettings.globalize_path(caminho + ".anterior"))
	DirAccess.rename_absolute(ProjectSettings.globalize_path(tmp), ProjectSettings.globalize_path(caminho))


func load_state() -> void:
	var d := _le(SAVE)
	if not d.is_empty():
		_merge(settings, d.get("settings", {}))
		var dir: Dictionary = d.get("settings", {}).get("direcao", {})
		if not dir.is_empty() and not dir.has("pega"):      # direção refeita na 0.2.5: quem nunca mexeu recebe o ajuste novo
			if is_equal_approx(float(dir.get("curva", 1.6)), 1.6): settings.direcao.curva = DEFAULTS.direcao.curva
			if dir.get("nome", "") == "exigente": settings.direcao.pega = 1.0
		settings.posto = d.get("settings", {}).get("posto", {})          # um ajuste por carro: chaves que o padrão não conhece
		garage = d.get("garage", {})
		vehicle_id = d.get("vehicle", vehicle_id)
		_import_bindings(d.get("bindings", {}))
		controle.importa(d.get("controle", {}))
	d = _le(SAVE_MUNDO)
	if not d.is_empty():
		_outro.mundo = {"garage": d.get("garage", {}), "vehicle": d.get("vehicle", vehicle_id)}
		_merge(mundo, d.get("mundo", {}))


func _le(caminho: String) -> Dictionary:
	for path in [caminho, caminho + ".anterior"]:
		if not FileAccess.file_exists(path):
			continue
		var d: Variant = JSON.parse_string(FileAccess.get_file_as_string(path))
		if d is Dictionary and int(d.get("version", 0)) == VERSION:
			return d
		push_warning("Salvamento ilegível em %s; tentando a cópia anterior." % path)
	return {}


func _merge(into: Dictionary, from: Dictionary) -> void:
	for k in from:
		if into.has(k):
			if into[k] is Dictionary and from[k] is Dictionary:
				_merge(into[k], from[k])
			else:
				into[k] = from[k]


# ---------- áudio
func _setup_buses() -> void:
	for b in BUSES:
		if AudioServer.get_bus_index(b) < 0:
			AudioServer.add_bus()
			AudioServer.set_bus_name(AudioServer.bus_count - 1, b)
			AudioServer.set_bus_send(AudioServer.bus_count - 1, &"Master")
	AudioServer.add_bus_effect(AudioServer.get_bus_index("Multimidia"), AudioEffectEQ6.new())
	AudioServer.add_bus_effect(AudioServer.get_bus_index("Multimidia"), AudioEffectLowPassFilter.new())
	var rv := AudioEffectReverb.new()          # sala grande de alvenaria
	rv.room_size = 0.55
	rv.damping = 0.6
	rv.wet = 0.10
	rv.dry = 1.0
	rv.hipass = 0.25
	AudioServer.add_bus_effect(AudioServer.get_bus_index("Motor"), rv)
	var lim := AudioEffectHardLimiter.new()
	lim.ceiling_db = -0.6
	AudioServer.add_bus_effect(0, lim)


const LATAS := ["porta_fecha", "porta_abre", "capo_fecha", "capo_abre", "mala_fecha", "batida"]
var peso_lata := 1.0           ## porta de carro pesado soa mais grave; quem monta o carro ajusta


func sfx(sound: String, pos: Variant = null, parent: Node = null, db := 0.0) -> void:
	if not _sfx.has(sound):
		var p := "res://audio/%s.wav" % sound; var tom := []
		if not ResourceLoader.exists(p):
			push_error("Efeito sonoro inexistente: " + sound)
			return
		while ResourceLoader.exists(p):          # nome.wav, nome_2.wav... são tomadas do mesmo som
			tom.append(load(p)); p = "res://audio/%s_%d.wav" % [sound, tom.size() + 1]
		_sfx[sound] = tom
	var ui := sound.begins_with("ui_") or pos == null
	var pl: Node = AudioStreamPlayer.new() if ui else AudioStreamPlayer3D.new()
	var tomadas: Array = _sfx[sound]
	if tomadas.size() > 1:                      # a que acabou de tocar vai para o fim da fila
		var i := randi() % (tomadas.size() - 1); var t: AudioStream = tomadas.pop_at(i); tomadas.append(t); pl.stream = t; pl.pitch_scale = randf_range(0.98, 1.02) * (peso_lata if sound in LATAS else 1.0)
	else:
		pl.stream = tomadas[0]
	pl.volume_db = db
	pl.bus = &"Interface" if ui else &"Efeitos"
	(parent if parent else self).add_child(pl)
	if not ui:
		pl.unit_size = 4.0
		pl.global_position = pos
	pl.finished.connect(pl.queue_free)
	pl.play()


# ---------- configurações
func apply_settings() -> void:
	for b in settings.volume:
		var i := AudioServer.get_bus_index(b)
		if i >= 0:
			AudioServer.set_bus_volume_db(i, linear_to_db(maxf(settings.volume[b], 0.0001)))
			AudioServer.set_bus_mute(i, settings.volume[b] <= 0.001)
	var eq: AudioEffectEQ6 = AudioServer.get_bus_effect(AudioServer.get_bus_index("Multimidia"), 0)
	for i in 6:
		eq.set_band_gain_db(i, settings.eq[i])
	if DisplayServer.get_name() != "headless":
		DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_ENABLED if settings.vsync else DisplayServer.VSYNC_DISABLED)
		var fs := DisplayServer.window_get_mode() == DisplayServer.WINDOW_MODE_FULLSCREEN
		if fs != settings.fullscreen:
			DisplayServer.window_set_mode(DisplayServer.WINDOW_MODE_FULLSCREEN if settings.fullscreen else DisplayServer.WINDOW_MODE_WINDOWED)
	Engine.max_fps = int(settings.fps_limit)
	controle.aplica()
	settings_changed.emit()


func set_setting(key: String, v: Variant) -> void:
	settings[key] = v
	apply_settings()
	mark_dirty()


# ---------- controles
func _setup_input() -> void:
	var a := {
		"acelerar": [KEY_W, "Acelerar"], "frear": [KEY_S, "Frear"], "esquerda": [KEY_A, "Volante à esquerda"], "direita": [KEY_D, "Volante à direita"], "freio_mao": [KEY_SPACE, "Freio de mão"],
		"motor": [KEY_E, "Ligar / desligar motor"], "marcha_sobe": [KEY_X, "Subir marcha"], "marcha_desce": [KEY_Z, "Reduzir marcha"], "embreagem": [KEY_SHIFT, "Embreagem"], "cambio_p": [KEY_1, "Câmbio P"], "cambio_r": [KEY_2, "Câmbio R"], "cambio_n": [KEY_3, "Câmbio N"], "cambio_d": [KEY_4, "Câmbio D"], "cambio_m": [KEY_5, "Câmbio M (manual)"],
		"farol": [KEY_L, "Faróis"], "seta_e": [KEY_COMMA, "Seta esquerda"], "seta_d": [KEY_PERIOD, "Seta direita"], "alerta": [KEY_K, "Pisca-alerta"], "limpador": [KEY_P, "Limpadores"], "luz_teto": [KEY_G, "Luz interna"],
		"porta": [KEY_F, "Entrar / sair do carro"], "capo": [KEY_C, "Capô"], "mala": [KEY_B, "Porta-malas"], "capota": [KEY_6, "Capota marítima"], "vidros": [KEY_V, "Vidros"], "camera": [KEY_TAB, "Trocar câmera"], "puxada": [KEY_T, "Teste de potência"], "ventilador": [KEY_H, "Ventilador do dinamômetro"],
		"som": [KEY_M, "Tocar / pausar música"], "faixa_prox": [KEY_PAGEDOWN, "Próxima música"], "faixa_ant": [KEY_PAGEUP, "Música anterior"], "elevador": [KEY_U, "Elevador"], "modo": [KEY_Y, "Modo de condução"], "interface": [KEY_F1, "Ocultar interface"], "desempenho": [KEY_F3, "Monitor de desempenho"], "foto": [KEY_F12, "Salvar foto"],
		"interagir": [KEY_ENTER, "Usar o lugar"], "mapa": [KEY_N, "Mapa da região"], "recolocar": [KEY_R, "Recolocar o carro na pista"], "olhar_tras": [KEY_Q, "Olhar para trás"], "farol_alto": [KEY_J, "Farol alto"], "buzina": [KEY_BACKSPACE, "Buzina"], "centrar": [KEY_HOME, "Centralizar a câmera"], "clima": [KEY_O, "Mudar o clima"], "hora": [KEY_I, "Avançar uma hora"], "comandos": [KEY_F2, "Comandos do carro"], "telemetria": [KEY_F4, "Telemetria"], "grava_tele": [KEY_F5, "Gravar telemetria"], "regulagem": [KEY_DOWN, "Regular volante e banco"],
	}
	for k in a:
		InputMap.add_action(k, 0.05)
		var e := InputEventKey.new()
		e.physical_keycode = a[k][0]
		InputMap.action_add_event(k, e)
		bindings[k] = {"key": a[k][0], "label": a[k][1], "default": a[k][0]}
	controle.monta()


func rebind(action: String, key: int) -> String:
	for k in bindings:
		if k != action and bindings[k].key == key:
			return "Essa tecla já é usada em: %s" % bindings[k].label
	for e in InputMap.action_get_events(action):
		if e is InputEventKey:
			InputMap.action_erase_event(action, e)
	var n := InputEventKey.new()
	n.physical_keycode = key as Key
	InputMap.action_add_event(action, n)
	bindings[action].key = key
	mark_dirty()
	return ""


func key_text(action: String) -> String:
	var k: int = bindings[action].key
	if DisplayServer.get_name() != "headless":
		var l := DisplayServer.keyboard_get_label_from_physical(k as Key)
		if l != KEY_NONE:
			k = l
	return OS.get_keycode_string(k as Key)


func _export_bindings() -> Dictionary:
	var o := {}
	for k in bindings:
		if bindings[k].key != bindings[k].default:
			o[k] = bindings[k].key
	return o


func _import_bindings(d: Dictionary) -> void:
	for k in d:
		if bindings.has(k):
			rebind(k, int(d[k]))
	_dirty = false


# ---------- volante com pedais
## Cada eixo guarda [número, valor em repouso, valor no fim do curso]; o resultado vai de 0 a 1 (ou -1 a 1 no giro).
func eixo_volante(nome: String) -> float:
	var v: Dictionary = settings.volante
	var e: Array = v[nome]
	var curso: float = float(e[2]) - float(e[1])
	if absf(curso) < 0.05:
		return 0.0
	var x := (Input.get_joy_axis(int(v.id), int(e[0]) as JoyAxis) - float(e[1])) / curso
	if nome == "giro":
		return clampf(x * float(v.forca), -1.0, 1.0) if absf(x) > 0.004 else 0.0
	return clampf((x - 0.02) / 0.96, 0.0, 1.0)
