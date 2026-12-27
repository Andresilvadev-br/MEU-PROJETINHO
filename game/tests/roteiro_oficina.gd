extends Node
## Entra na oficina pelo botão do controle e pela tecla, troca uma peça, volta para a rua e confere que tudo ficou. Roda também no executável:
## MeuProjetinho.exe -- --roteiro=rua_oficina [voltas=3]        mora na raiz porque precisa sobreviver à troca de cena
var _falhas := 0


func ok(n: String, v: bool, x := "") -> void:
	if not v: _falhas += 1
	print("%s %s  %s" % ["[ok]   " if v else "[FALHA]", n, x])


func ate(f: Callable, seg: float) -> bool:
	var t := Time.get_ticks_msec()
	while Time.get_ticks_msec() - t < seg * 1000.0:
		if f.call(): return true
		await get_tree().process_frame
	return false


func aperta(e: InputEvent) -> void:
	e.pressed = true; Input.parse_input_event(e); await get_tree().process_frame; await get_tree().process_frame
	var s := e.duplicate(); s.pressed = false; Input.parse_input_event(s)


func _cena(nome: String) -> bool:
	var c := get_tree().current_scene
	return c != null and c.scene_file_path.get_file() == nome and (c.get("pronto") == true or c.get("playing") == true)


func _ready() -> void:
	var voltas := 3
	for a in OS.get_cmdline_user_args():
		if a.begins_with("voltas="): voltas = int(a.get_slice("=", 1))
	await ate(func(): return _cena("mundo.tscn"), 40.0)
	var m = get_tree().current_scene
	var l: Dictionary = m.mapa.lugares.filter(func(q): return q.tipo == "oficina")[0]
	for v in voltas:
		var pad := v % 2 == 0
		m.s.sim.handbrake = true
		if m.lugar.is_empty(): m.viaja(l.x, l.y, 0.0)
		ok("volta %d: o jogo percebe a oficina" % (v + 1), await ate(func(): return m.lugar.get("tipo", "") == "oficina" and m.pronto, 20.0))
		if not m.s.sim.engine.running: m.s.toggle_engine()
		App.controle.em_uso = pad; await ate(func(): return m.hud._dica.text.begins_with("Y" if pad else App.key_text("interagir")), 3.0)
		ok("aviso mostra o botão certo", m.hud._dica.visible and m.hud._dica.text.begins_with("Y" if pad else App.key_text("interagir")), m.hud._dica.text)
		var e: InputEvent
		if pad: e = InputEventJoypadButton.new(); e.button_index = JOY_BUTTON_Y
		else: e = InputEventKey.new(); e.physical_keycode = App.bindings["interagir"].key; e.keycode = e.physical_keycode
		var carro: String = App.vehicle_id
		await aperta(e)
		ok("oficina abre", await ate(func(): return _cena("main.tscn"), 25.0))
		var o = get_tree().current_scene
		if o == null or not o.get("hud"): break
		await get_tree().create_timer(1.0).timeout
		ok("no mesmo carro, na aba de preparação", App.vehicle_id == carro and o.hud.visible and o.hud.current == "pecas", o.hud.current)
		var peca := "muffler_sport" if v % 2 == 0 else "muffler_stock"
		o.s.install("muffler", peca); ok("troca de peça funciona", o.s.build.muffler == peca, o.s.build.muffler)
		o.hud.exit_requested.emit()
		ok("volta para a rua", await ate(func(): return _cena("mundo.tscn"), 40.0))
		m = get_tree().current_scene
		ok("a peça nova foi junto, no mesmo lugar", m.s.build.muffler == peca and Vector2(m.s.sim.mx - l.x, m.s.sim.my - l.y).length() < 60.0, "%.0f m da oficina" % Vector2(m.s.sim.mx - l.x, m.s.sim.my - l.y).length())
	print("RESULTADO: %d falha(s)" % _falhas)
	App.encerra()
