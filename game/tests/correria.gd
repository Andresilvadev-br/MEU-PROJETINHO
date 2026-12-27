extends SceneTree
## Atravessa a região a 1.000 km/h para forçar o carregamento: nenhuma mensagem de erro pode aparecer no registro.
## godot --headless --path . -s tests/correria.gd [-- voltas=6]


func _initialize() -> void:
	_corre()


func _corre() -> void:
	var voltas := 6
	for a in OS.get_cmdline_user_args():
		if a.begins_with("voltas="): voltas = int(a.get_slice("=", 1))
	await process_frame
	var f := FluxoMundo.new(); root.add_child(f); f.prepara("ultra")
	var n := 0
	for v in voltas:
		var a := Vector2(5600.0, 4200.0 + v * 260.0); var b := Vector2(8600.0, 4200.0 + v * 260.0); var t := 0.0
		if v % 2: var x := a; a = b; b = x
		while t < 1.0:
			await process_frame
			t += 4.6 / a.distance_to(b)
			var p := a.lerp(b, t); f.recentra(p.x, p.y); f.atualiza(1.0 / 60.0, p, (b - a).normalized() * 280.0); n += 1
	print("setores carregados %d em %d quadros, %s" % [f.medidas.carregados, n, f.medidas])
	f.queue_free(); await process_frame; await process_frame
	print("RESULTADO: fim")
	quit()
