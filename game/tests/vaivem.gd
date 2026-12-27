extends SceneTree
## Entra e sai dos três modos várias vezes, sem janela, e vê se memória, nós e objetos voltam ao lugar.
## godot --headless --path . -s tests/vaivem.gd -- --roteiro=nada [voltas=4]

const CENAS := {"oficina": "res://scenes/main.tscn", "mundo": "res://scenes/rua/mundo.tscn", "pista": "res://scenes/rua/pista.tscn"}


func _initialize() -> void:
	_roda()


func _roda() -> void:
	var voltas := 4; var falhas := 0; var hist := {}
	for a in OS.get_cmdline_user_args():
		if a.begins_with("voltas="): voltas = int(a.get_slice("=", 1))
	await process_frame
	for v in voltas:
		for k in CENAS:
			var t0 := Time.get_ticks_msec()
			change_scene_to_file(CENAS[k])
			await process_frame; await process_frame
			var cena := current_scene
			while Time.get_ticks_msec() - t0 < 60000 and not (cena.get("pronto") if "pronto" in cena else cena.get("lab") != null): await process_frame
			for i in 150: await process_frame
			var m := {"ms": Time.get_ticks_msec() - t0, "ram": OS.get_static_memory_usage() / 1048576.0, "nos": Performance.get_monitor(Performance.OBJECT_NODE_COUNT), "obj": Performance.get_monitor(Performance.OBJECT_COUNT), "orfaos": Performance.get_monitor(Performance.OBJECT_ORPHAN_NODE_COUNT), "rec": Performance.get_monitor(Performance.OBJECT_RESOURCE_COUNT)}
			hist.get_or_add(k, []).append(m)
			print("volta %d %-8s RAM %4.0f MB  nós %5d  órfãos %3d  objetos %6d  recursos %5d" % [v + 1, k, m.ram, m.nos, m.orfaos, m.obj, m.rec])
	Node.print_orphan_nodes()
	for k in hist:
		var a: Dictionary = hist[k][1]; var b: Dictionary = hist[k][-1]; var n := maxi(voltas - 2, 1)
		var bom: bool = b.ram - a.ram < 12.0 * n and b.obj - a.obj < 400 * n and b.orfaos <= a.orfaos + 4
		falhas += 0 if bom else 1
		print("%s %s não acumula  RAM %+.0f MB, objetos %+d em %d voltas" % ["[ok]   " if bom else "[FALHA]", k, b.ram - a.ram, b.obj - a.obj, n])
	print("RESULTADO: %d falha(s)" % falhas)
	quit(1 if falhas else 0)
