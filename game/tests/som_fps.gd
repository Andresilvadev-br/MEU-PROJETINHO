extends SceneTree
## Quanto o som custa de quadro: anda na cidade alternando som ligado e desligado na mesma corrida, para o resto do computador atrapalhar os dois igualmente.
## godot --path . -s tests/som_fps.gd -- [res://scenes/rua/mundo.tscn] --roteiro=nada      precisa de janela para valer como FPS

func _initialize() -> void:
	change_scene_to_file("res://scenes/rua/mundo.tscn"); _roda()


func _roda() -> void:
	await create_timer(1.0).timeout
	while current_scene == null or current_scene.get("pronto") != true: await process_frame
	var r: Node = current_scene; var app: Node = root.get_node("App")
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED); Engine.max_fps = 0; root.size = Vector2i(1920, 1080)
	app.settings.quality = "alto"; app.settings.som_qualidade = 2; r.qualidade(); r.ceu.muda = false; r.ceu.salta(12.0, "limpo"); await r.viaja(7130.0, 5090.0, 0.0)
	await create_timer(3.0).timeout
	r.piloto = [0.35, 0.0, 0.0]; await create_timer(2.0).timeout; r.piloto = [0.0, 0.0, 0.0]
	var som: SoundRig = r.sound; var fontes := som.streams; var ecos := som.ecos; var q := {true: [], false: []}; var custo := []
	for volta in 10:
		var liga := volta % 2 == 0
		som.streams = fontes if liga else {}; som.ecos = ecos if liga else []; som.qualidade = 2 if liga else 0
		for e in ecos: e[0].stream_paused = not liga
		for p in som.players.values(): p.stream_paused = not liga
		await create_timer(0.4).timeout
		var t0 := Time.get_ticks_msec(); var u := Time.get_ticks_usec()
		while Time.get_ticks_msec() - t0 < 2500:
			await process_frame
			var n := Time.get_ticks_usec(); q[liga].append((n - u) / 1000.0); u = n
			if liga and custo.size() < 600:
				som.cadencia = 0; var c := Time.get_ticks_usec(); som.update(r.s.sim, r.s.damage.wear); r.ambiente.rua(r.s.sim, 0.01); custo.append(Time.get_ticks_usec() - c); som.cadencia = 8000; u = Time.get_ticks_usec()
	som.streams = fontes; som.ecos = ecos
	for k in [true, false]:
		q[k].sort(); print("som %s: %.0f FPS (mediana), 1%% pior %.0f, %d quadros" % ["ligado   " if k else "desligado", 1000.0 / q[k][q[k].size() / 2], 1000.0 / q[k][int(q[k].size() * .99)], q[k].size()])
	custo.sort(); print("som na linha principal: %.0f us por quadro (mediana), pior de cem %.0f us; motor ligado: %s; vozes %d" % [custo[custo.size() / 2], custo[int(custo.size() * .99)], r.s.sim.engine.running, fontes.size() + ecos.size()])
	r.pronto = false; quit()
