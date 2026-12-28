extends SceneTree
## Grava 4 s de rolagem em cada piso (por fora e na cabine) para comparar: godot --headless -s res://tests/som_pisos.gd -- <pasta>
func _initialize() -> void:
	var pasta: String = OS.get_cmdline_user_args()[0]
	for piso in SoundRig.PISO:
		for dentro in [0.0, 1.0]:
			var p: Array = SoundRig.PISO[piso]; var g: Variant = ClassDB.instantiate("ProjetinhoRodagem"); g.set_tipo(0)
			var d := {"vel": 40.0 / 3.6, "carga": 1.0, "liso": p[0], "bloco": p[1], "terra": p[2], "cascalho": p[3], "agua": p[4], "aspero": p[5], "dentro": dentro, "nivel": 1.0}
			d.lama = p[6]; d.areia = p[7]; d.mato = p[8]
			g.parametros(d); var x: PackedFloat32Array = g.grava(48000 * 4)
			var f := FileAccess.open("%s/%d_%d.f32" % [pasta, piso, int(dentro)], FileAccess.WRITE); f.store_buffer(x.to_byte_array()); f.close()
	quit()
