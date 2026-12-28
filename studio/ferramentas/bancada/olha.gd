extends SceneTree
## godot --path game -s <este arquivo> -- --roteiro=nada --carro=<id> [mundo=<hora>] saida=<prefixo> [luz=1] foto=nome:px,py,pz:ax,ay,az:fov ...   (posições no espaço do carro)
func _initialize() -> void: _vai()
func _carro(app: Node) -> void:
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--carro="): app.vehicle_id = a.get_slice("=", 1)
func _vai() -> void:
	var fotos := []; var saida := ""; var hora := -1.0; var luz := false; var abre := []
	for a in OS.get_cmdline_user_args():
		if a.begins_with("foto="): fotos.append(a.trim_prefix("foto=").split(":"))
		elif a.begins_with("saida="): saida = a.get_slice("=", 1)
		elif a.begins_with("mundo="): hora = float(a.get_slice("=", 1))
		elif a == "luz=1": luz = true
		elif a.begins_with("abre="): abre = a.get_slice("=", 1).split(",")
	await process_frame
	var app: Node = root.get_node("App")
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--carro="): app.vehicle_id = a.get_slice("=", 1)          # carro em obra não está na lista
	if hora >= 0.0: app.mundo.hora = hora; app.mundo.muda = false; app.troca_modo("mundo"); app.mundo.hora = hora; _carro(app); change_scene_to_file("res://scenes/rua/mundo.tscn")
	else: change_scene_to_file("res://scenes/main.tscn")
	var car: Node3D = null; var t := Time.get_ticks_msec()
	while car == null and Time.get_ticks_msec() - t < 60000:
		await process_frame
		for n in root.find_children("*", "Node3D", true, false):
			if n.get_script() and String(n.get_script().resource_path).ends_with("vehicle_view.gd"): car = n; break
	if car == null: print("sem carro"); quit(1); return
	await create_timer(4.0).timeout
	var c0 := current_scene
	if hora < 0.0: c0.enter("dyno"); c0.hud.visible = false; for q in c0.lab.find_children("fan*", "Node3D", true, false): q.visible = false
	else:
		for q in root.find_children("*", "CanvasLayer", true, false): q.visible = false
	if luz and "s" in c0 and c0.s: c0.s.ignition = 1; c0.s.lights.low = true
	for h in abre: car.goal[h] = 1.0
	await create_timer(2.5).timeout
	var c := Camera3D.new(); c.near = .02; c0.add_child(c)
	for f in fotos:
		var p: PackedFloat64Array = f[1].split_floats(","); var q: PackedFloat64Array = f[2].split_floats(",")
		c.fov = float(f[3]); c.global_position = car.global_transform * Vector3(p[0], p[1], p[2]); c.look_at(car.global_transform * Vector3(q[0], q[1], q[2])); c.current = true
		for i in 25: await process_frame
		c.current = true; await process_frame; root.get_texture().get_image().save_png("%s_%s.png" % [saida, f[0]])
	print("FOTOS OK ", car.global_position); quit()
