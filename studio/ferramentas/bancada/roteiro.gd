extends SceneTree
## abre a oficina com um carro em obra e deixa o --roteiro= do jogo trabalhar
func _initialize() -> void: _vai()
func _vai() -> void:
	await process_frame
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--carro="): root.get_node("App").vehicle_id = a.get_slice("=", 1)
	change_scene_to_file("res://scenes/main.tscn")
