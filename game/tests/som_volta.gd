extends SceneTree
## Grava, sem alto-falante, o que se ouve numa volta curta de cada carro: partida, lenta, arrancada, pé solto, freada forte e curva cantando.
## godot --headless --path . -s tests/som_volta.gd -- [carro=<id>] [dentro]     sai em tests/out/som/volta_<carro>_<fora|dentro>.wav, com os tempos em .json
const DT := VehicleSim.DT
const SR := 48000.0
const Q := 1.0 / 60.0


func _init() -> void:
	DirAccess.make_dir_recursive_absolute("res://tests/out/som")
	var ids := Array(VehiclePackage.list_ids()); var dentro := false
	for a in OS.get_cmdline_user_args():
		if a.begins_with("carro="): ids = [a.get_slice("=", 1)]
		if a == "dentro": dentro = true
	for id in ids: _volta(id, dentro)
	quit()


func plano() -> Chao:
	var c := Chao.new(); var h := PackedFloat32Array(); h.resize(Chao.N * Chao.N); h.fill(0.0); var p := PackedByteArray(); p.resize(Chao.NS * Chao.NS); p.fill(1)
	var d := {"h": h, "p": p, "d": PackedFloat32Array(), "o": PackedFloat32Array(), "lomb": PackedFloat32Array(), "grade": {}}
	for y in range(-6, 7):
		for x in range(-6, 14): c.setores[Vector2i(x, y)] = d
	return c


func _volta(id: String, dentro: bool) -> void:
	var pkg := VehiclePackage.open(id); PartsCatalog.select(pkg); var b := PartsCatalog.stage_build(pkg, "stock"); var r := BuildResolver.resolve(pkg, b)
	var s := VehicleSim.new(); s.configure(r); s.damage = DamageModel.new(); s.damage.configure(r, b); s.engine.ethanol = 0.0; s.engine.reset_temperatures(true); s.chao = plano(); s.poe(0, 0, 0)
	var rig := SoundRig.new(); rig.setup(pkg.sound, {}); rig.set_parts(r.sound); rig.espera(); rig.cabin = 1.0 if dentro else 0.0
	var mix := PackedByteArray(); var n := int(SR * Q); var t := 0.0; var fase := "partida"; var marcos := {}; var tf := 0.0; var pico := 0.0
	s.engine.ignition = true; s.engine.starter = true
	while fase != "fim" and t < 60.0:
		if not marcos.has(fase): marcos[fase] = [t, t]; tf = 0.0
		match fase:
			"partida":
				if tf > 1.2: s.engine.starter = false; fase = "lenta"
			"lenta":
				if tf > 3.0: s.gearbox.select(Gearbox.Sel.D, 0.0); fase = "arrancada"
			"arrancada":
				s.pedal = 1.0
				if s.vx > 100.0 / 3.6: fase = "pe_solto"
			"pe_solto":
				s.pedal = 0.0
				if tf > 2.5: fase = "freada"
			"freada":
				s.brake = 1.0
				if s.vx < 0.3: s.brake = 0.0; s.set_speed(60.0 / 3.6); fase = "curva"
			"curva":
				s.pedal = 0.45; s.steer = move_toward(s.steer, 0.42, Q * 1.2); s.esc_on = false
				if tf > 4.0: fase = "fim"
		s.advance(Q); t += Q; tf += Q
		if marcos.has(fase): marcos[fase][1] = t
		rig.update(s)
		var soma := PackedFloat32Array(); soma.resize(n)
		for k in rig.streams:
			var a: PackedFloat32Array = rig.streams[k].call("grava", n)
			for i in n: soma[i] += a[i]
		var o := mix.size(); mix.resize(o + n * 2)
		for i in n:
			var x := soma[i] * 0.42; pico = maxf(pico, absf(x)); mix.encode_s16(o + i * 2, int(clampf(x, -1, 1) * 32000))
	var w := AudioStreamWAV.new(); w.format = AudioStreamWAV.FORMAT_16_BITS; w.mix_rate = int(SR); w.data = mix
	var nome := "res://tests/out/som/volta_%s_%s" % [id, "dentro" if dentro else "fora"]; w.save_to_wav(nome + ".wav")
	var f := FileAccess.open(nome + ".json", FileAccess.WRITE); f.store_string(JSON.stringify(marcos))
	print("%s %s: %.1f s, pico %.2f %s" % [id, "dentro" if dentro else "fora", t, pico, marcos]); rig.free()
