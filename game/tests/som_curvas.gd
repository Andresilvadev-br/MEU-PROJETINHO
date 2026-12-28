extends SceneTree
## Grava as respostas acústicas (escape, admissão, bloco, cabine) de cada carro em três estágios, para conferir as curvas.
func _init() -> void:
	DirAccess.make_dir_recursive_absolute("res://tests/out/som")
	for id in DirAccess.get_directories_at("res://vehicles"):
		if not FileAccess.file_exists("res://vehicles/%s/acustica.json" % id): continue
		var pkg := VehiclePackage.open(id); PartsCatalog.select(pkg)
		for st in ["stock", "stage2", "stage3"]:
			var r := BuildResolver.resolve(pkg, PartsCatalog.stage_build(pkg, st)); var rig := SoundRig.new(); rig.setup(pkg.sound, {}); rig.set_parts(r.sound); rig.espera()
			for k in [["escape", 0, "esc"], ["cofre", 1, "adm"], ["cofre", 2, "blo"], ["cofre", 3, "cab"]]:
				var a: PackedFloat32Array = rig.streams[k[0]].call("resposta", k[1]); var f := FileAccess.open("res://tests/out/som/ir_%s_%s_%s.f32" % [id, st, k[2]], FileAccess.WRITE); f.store_buffer(a.to_byte_array()); f.close()
			rig.free()
	quit()
