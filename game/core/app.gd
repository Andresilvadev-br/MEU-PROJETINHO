extends Node
## Estado global: configurações, garagem salva em disco, unidades e efeitos sonoros.

signal settings_changed
signal toast(text: String, kind: String)

const VERSION := 1
const BUSES := ["Motor", "Cabine", "Efeitos", "Multimidia", "Interface"]
const DEFAULTS := {
	"torque_unit": "kgfm", "quality": "alto", "vsync": true, "fps_limit": 0, "scale": 1.0, "fullscreen": false, "show_fps": false,
	"volume": {"Master": 0.9, "Motor": 0.9, "Cabine": 0.8, "Efeitos": 0.8, "Multimidia": 0.6, "Interface": 0.6},
	"eq": [0.0, 0.0, 0.0, 0.0, 0.0, 0.0], "fov": 62.0, "mouse": 1.0, "invert_y": false, "start_help": true, "updates": true,
}
var settings := DEFAULTS.duplicate(true)
var garage := {}               ## id do veículo -> estado salvo
var vehicle_id := "wolks_tairus_200tsi"
var bindings := {}
var SAVE := "user://garagem.json"
var _dirty := false
var _sfx := {}
var atualizador := Atualizador.new()


func _ready() -> void:
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--roteiro="):           # testes automáticos nunca tocam na garagem do jogador
			SAVE = "user://garagem_teste.json"
			if not " --trocar=" in " " + " ".join(OS.get_cmdline_user_args()):
				for f in [SAVE, SAVE + ".anterior"]:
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
	var t := Timer.new()
	t.wait_time = 5.0
	t.timeout.connect(func(): if _dirty: save_state())
	add_child(t)
	t.start()


func _notification(what: int) -> void:
	if what == NOTIFICATION_WM_CLOSE_REQUEST or what == NOTIFICATION_PREDELETE:
		if _dirty:
			save_state()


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
	get_tree().reload_current_scene()


func mark_dirty() -> void:
	_dirty = true


func save_state() -> void:
	_dirty = false
	var tmp := SAVE + ".novo"
	var f := FileAccess.open(tmp, FileAccess.WRITE)
	if f == null:
		push_error("Não foi possível salvar: %s" % error_string(FileAccess.get_open_error()))
		toast.emit("Não consegui salvar o progresso no disco.", "erro")
		return
	f.store_string(JSON.stringify({"version": VERSION, "settings": settings, "vehicle": vehicle_id, "garage": garage, "bindings": _export_bindings()}, " "))
	f.close()
	# troca atômica: um desligamento no meio não corrompe o salvamento anterior
	if FileAccess.file_exists(SAVE):
		DirAccess.copy_absolute(ProjectSettings.globalize_path(SAVE), ProjectSettings.globalize_path(SAVE + ".anterior"))
	DirAccess.rename_absolute(ProjectSettings.globalize_path(tmp), ProjectSettings.globalize_path(SAVE))


func load_state() -> void:
	for path in [SAVE, SAVE + ".anterior"]:
		if not FileAccess.file_exists(path):
			continue
		var d: Variant = JSON.parse_string(FileAccess.get_file_as_string(path))
		if d is Dictionary and int(d.get("version", 0)) == VERSION:
			_merge(settings, d.get("settings", {}))
			garage = d.get("garage", {})
			vehicle_id = d.get("vehicle", vehicle_id)
			_import_bindings(d.get("bindings", {}))
			return
		push_warning("Salvamento ilegível em %s; tentando a cópia anterior." % path)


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


func sfx(sound: String, pos: Variant = null, parent: Node = null, db := 0.0) -> void:
	if not _sfx.has(sound):
		var p := "res://audio/%s.wav" % sound
		if not ResourceLoader.exists(p):
			push_error("Efeito sonoro inexistente: " + sound)
			return
		_sfx[sound] = load(p)
	var ui := sound.begins_with("ui_") or pos == null
	var pl: Node = AudioStreamPlayer.new() if ui else AudioStreamPlayer3D.new()
	pl.stream = _sfx[sound]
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
	settings_changed.emit()


func set_setting(key: String, v: Variant) -> void:
	settings[key] = v
	apply_settings()
	mark_dirty()


# ---------- controles
func _setup_input() -> void:
	var a := {
		"acelerar": [KEY_W, "Acelerar"], "frear": [KEY_S, "Frear"], "esquerda": [KEY_A, "Volante à esquerda"], "direita": [KEY_D, "Volante à direita"], "freio_mao": [KEY_SPACE, "Freio de mão"],
		"motor": [KEY_E, "Ligar / desligar motor"], "marcha_sobe": [KEY_X, "Subir marcha"], "marcha_desce": [KEY_Z, "Reduzir marcha"], "cambio_p": [KEY_1, "Câmbio P"], "cambio_r": [KEY_2, "Câmbio R"], "cambio_n": [KEY_3, "Câmbio N"], "cambio_d": [KEY_4, "Câmbio D"], "cambio_m": [KEY_5, "Câmbio M (manual)"],
		"farol": [KEY_L, "Faróis"], "seta_e": [KEY_COMMA, "Seta esquerda"], "seta_d": [KEY_PERIOD, "Seta direita"], "alerta": [KEY_K, "Pisca-alerta"], "limpador": [KEY_P, "Limpadores"], "luz_teto": [KEY_G, "Luz interna"],
		"porta": [KEY_F, "Entrar / sair do carro"], "capo": [KEY_C, "Capô"], "mala": [KEY_B, "Porta-malas"], "vidros": [KEY_V, "Vidros"], "camera": [KEY_TAB, "Trocar câmera"], "puxada": [KEY_T, "Teste de potência"], "ventilador": [KEY_H, "Ventilador do dinamômetro"],
		"som": [KEY_M, "Tocar / pausar música"], "elevador": [KEY_U, "Elevador"], "modo": [KEY_Y, "Modo de condução"], "interface": [KEY_F1, "Ocultar interface"], "desempenho": [KEY_F3, "Monitor de desempenho"], "foto": [KEY_F12, "Salvar foto"],
	}
	var pad := {"acelerar": [JOY_AXIS_TRIGGER_RIGHT, 1.0], "frear": [JOY_AXIS_TRIGGER_LEFT, 1.0], "esquerda": [JOY_AXIS_LEFT_X, -1.0], "direita": [JOY_AXIS_LEFT_X, 1.0]}
	var btn := {"marcha_sobe": JOY_BUTTON_RIGHT_SHOULDER, "marcha_desce": JOY_BUTTON_LEFT_SHOULDER, "motor": JOY_BUTTON_Y, "camera": JOY_BUTTON_BACK, "freio_mao": JOY_BUTTON_A, "puxada": JOY_BUTTON_X, "farol": JOY_BUTTON_DPAD_UP}
	for k in a:
		InputMap.add_action(k, 0.05)
		var e := InputEventKey.new()
		e.physical_keycode = a[k][0]
		InputMap.action_add_event(k, e)
		bindings[k] = {"key": a[k][0], "label": a[k][1], "default": a[k][0]}
		if pad.has(k):
			var m := InputEventJoypadMotion.new()
			m.axis = pad[k][0]
			m.axis_value = pad[k][1]
			InputMap.action_add_event(k, m)
		if btn.has(k):
			var j := InputEventJoypadButton.new()
			j.button_index = btn[k]
			InputMap.action_add_event(k, j)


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
