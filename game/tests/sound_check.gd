extends SceneTree
## Gera áudio fora da placa de som em várias condições e grava WAVs em tests/out para análise.
func _init() -> void:
	if not SoundRig.available():
		print("SOM_FALHA extensão não carregou"); quit(1); return
	var pkg := VehiclePackage.open("wolks_tairus_200tsi"); var dir := "res://tests/out"; DirAccess.make_dir_recursive_absolute(dir)
	for stage in ["stock", "stage3"]:
		var build := PartsCatalog.stage_build(pkg, stage); var res := BuildResolver.resolve(pkg, build)
		for kind in 2:
			var st = ClassDB.instantiate("ProjetinhoEngineStream"); st.kind = kind; st.set_firing(SoundRig.firing(pkg.sound)); st.set_params(SoundRig.voice(pkg.sound, res.sound))
			var cond := {"lenta": {"rpm": 830, "load": .10, "throttle": .06, "map": .38, "turbo_w": 1500}, "meio": {"rpm": 3000, "load": .5, "throttle": .4, "map": 1.1, "turbo_w": 9000}, "pleno": {"rpm": 5500, "load": 1.0, "throttle": 1.0, "map": 2.1, "turbo_w": 19000}, "solta": {"rpm": 5200, "load": 0.0, "throttle": 0.0, "map": .35, "turbo_w": 15000, "blowoff": .8}, "cabine": {"rpm": 3000, "load": .5, "throttle": .4, "map": 1.1, "turbo_w": 9000, "blowoff": 0, "cabin": 1.0}, "falha": {"cabin": 0.0, "rpm": 830, "load": .10, "throttle": .06, "map": .38, "turbo_w": 1500, "misfire": .4}}
			var t0 := Time.get_ticks_usec()
			for c in cond:
				cond[c].firing = 1.0; st.set_params(cond[c]); st.render_offline(24000, 48000.0); _wav("%s/%s_%s_%s.wav" % [dir, stage, ["escape", "cofre"][kind], c], st.render_offline(96000, 48000.0))
			print("SOM %s fonte %d: %.1f%% de um núcleo em tempo real" % [stage, kind, (Time.get_ticks_usec() - t0) / 1e6 / (cond.size() * 2.5) * 100.0])
	quit()

func _wav(path: String, a: PackedFloat32Array) -> void:
	var w := AudioStreamWAV.new(); w.format = AudioStreamWAV.FORMAT_16_BITS; w.mix_rate = 48000; var b := PackedByteArray(); b.resize(a.size() * 2)
	for i in a.size(): b.encode_s16(i * 2, int(clampf(a[i], -1, 1) * 32000))
	w.data = b; w.save_to_wav(path)
