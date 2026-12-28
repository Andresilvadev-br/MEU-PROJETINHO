extends SceneTree
## Grava o som de cada carro sem placa de som, para medir e ouvir. Uma passagem inteira: partida, lenta, saída em três marchas, freio-motor.
## godot --headless --path . -s tests/som_grava.gd -- [carro=<id>] [stage=stock] [pontos] [dentro] [janela]
const SR := 48000


func _init() -> void:
	var a := OS.get_cmdline_user_args(); var ids: Array = Array(VehiclePackage.list_ids()) if "todos" in a else []; var stage := "stock"
	for x in a:
		if x.begins_with("carro="): ids = [x.trim_prefix("carro=")]
		if x.begins_with("stage="): stage = x.trim_prefix("stage=")
	if ids.is_empty(): ids = Array(DirAccess.get_directories_at("res://vehicles"))
	DirAccess.make_dir_recursive_absolute("res://tests/out/som")
	for id in ids:
		if not FileAccess.file_exists("res://vehicles/%s/acustica.json" % id): continue
		var pkg := VehiclePackage.open(id); PartsCatalog.select(pkg); var r := BuildResolver.resolve(pkg, PartsCatalog.stage_build(pkg, stage))
		var mt: String = pkg.sound.acustica.motor
		if not FileAccess.file_exists("res://audio/motores/%s.som" % mt): print("SEM BANCO ", mt); continue
		var rig := SoundRig.new(); rig.setup(pkg.sound, {}); rig.set_parts(r.sound); rig.espera()
		var dentro := 1.0 if "dentro" in a else 0.0; var jan := 1.0 if "janela" in a else 0.0; var cut: float = r.engine.cut_rpm; var tb: bool = not r.engine.aspirated; var us := 0; var seg := 0.0
		var base := {"fogo": 1.0, "map": 0.35, "pedal": 0.05, "carga": 0.1, "cabine": dentro, "janela": jan, "nivel": 1.0}
		if "pontos" in a:
			for c in [["lenta", {"rpm": pkg.value("engine.idle_rpm"), "map": .33}], ["leve", {"rpm": 2000, "map": .6, "carga": .3, "pedal": .2, "turbo_w": 5000}], ["p2000", {"rpm": 2000, "map": 1.9 if tb else .98, "carga": 1.0, "pedal": 1.0, "turbo_w": 11000 if tb else 0}], ["p3600", {"rpm": 3600, "map": 2.2 if tb else .97, "carga": 1.0, "pedal": 1.0, "turbo_w": 16000 if tb else 0, "wastegate": .5}], ["p5500", {"rpm": 5500, "map": 2.0 if tb else .96, "carga": .9, "pedal": 1.0, "turbo_w": 18000 if tb else 0, "wastegate": .8}], ["solta", {"rpm": 4000, "map": .3, "fogo": 0.0, "carga": 0.0, "pedal": 0.0, "turbo_w": 6000 if tb else 0}]]:
				var p := base.duplicate(); p.merge(c[1], true)
				if "camadas" in a:
					for n in ["admissao", "combustao", "mecanica", "turbo"]:
						for m in SoundRig.CAMADAS: rig.camada(m, 1.0 if m == n else 0.0)
						rig.streams.cofre.call("parametros", p); rig.streams.cofre.call("grava", SR); var y: PackedFloat32Array = rig.streams.cofre.call("grava", SR); wav("cam_%s_%s_%s" % [id, c[0], n], y)
					for m in SoundRig.CAMADAS: rig.camada(m, 1.0)
				for k in ["escape", "cofre"]:
					rig.streams[k].call("parametros", p); rig.streams[k].call("grava", SR); var t0 := Time.get_ticks_usec(); var x: PackedFloat32Array = rig.streams[k].call("grava", SR * 2); us += Time.get_ticks_usec() - t0; seg += 2.0; wav("%s_%s_%s_%s" % [id, stage, c[0], k], x)
		else:
			var tudo := PackedFloat32Array(); var idle: float = pkg.value("engine.idle_rpm"); var tw := 0.0
			var mp := 0.0; var n := SR / 100; var tot := 1700; var rpm := 0.0; var pedal := 0.0; var al := 0.0
			for q in tot:
				var t := q * 0.01; var fogo := 1.0; var part := 0.0; var mapa := .34; var alvo := idle
				if t < 0.7: rpm = lerpf(rpm, 230.0 + 30.0 * sin(t * 40.0), .1); fogo = 0.0; part = 1.0; mapa = .9; pedal = 0.0
				elif t < 3.2: rpm = lerpf(rpm, idle + 450.0 * exp(-(t - .7) * 2.2), .12); pedal = 0.03
				elif t < 13.0:
					var g := 0 if t < 5.8 else 1 if t < 8.8 else 2; var t1: float = [3.2, 5.8, 8.8][g]; var d: float = [2.6, 3.0, 4.2][g]; var r0: float = [idle + 400.0, cut * .60, cut * .64][g]; var u := t - t1; pedal = 1.0
					rpm = lerpf(rpm, lerpf(r0, cut * .965, clampf(u / d, 0.0, 1.0)), .25); mapa = 1.0 + (1.15 * clampf(tw / 14000.0, 0.0, 1.0) if tb else -.03)
					if u < .16 and g > 0: fogo = 0.0; pedal = 0.4; mapa = 1.1 if tb else .8
				else: pedal = 0.0; fogo = 0.0; mapa = .30; rpm = lerpf(rpm, maxf(cut * .95 - (t - 13.0) * 1150.0, idle), .15)
				if tb: tw = lerpf(tw, (19000.0 * clampf(rpm / 2600.0, 0.0, 1.0) if pedal > .5 else 2500.0), .02)
				al = 1.0 if tb and t >= 13.0 and t < 13.35 else 0.0
				var p := {"rpm": rpm, "fogo": fogo, "map": mapa, "pedal": pedal, "carga": 1.0 * pedal * fogo, "partida": part, "turbo_w": tw, "alivio": al, "wastegate": .6 * pedal * clampf(tw / 16000.0, 0.0, 1.0), "cabine": dentro, "janela": jan, "nivel": 1.0}
				var soma := PackedFloat32Array(); var t0 := Time.get_ticks_usec()
				rig.streams.escape.call("parametros", p); rig.streams.cofre.call("parametros", p); var e: PackedFloat32Array = rig.streams.escape.call("grava", n); var b: PackedFloat32Array = rig.streams.cofre.call("grava", n); us += Time.get_ticks_usec() - t0; seg += 0.02
				soma.resize(n)
				for i in n: soma[i] = 0.62 * e[i] + 0.42 * b[i]
				tudo.append_array(soma)
			wav("%s_%s%s%s_volta" % [id, stage, "_dentro" if dentro > 0 else "", "_janela" if jan > 0 else ""], tudo)
		print("%s: %.1f%% de um núcleo por fonte" % [id, us / (seg * 1.0e6) * 100.0]); rig.free()
	quit()


func wav(nome: String, a: PackedFloat32Array) -> void:
	var w := AudioStreamWAV.new(); w.format = AudioStreamWAV.FORMAT_16_BITS; w.mix_rate = SR; var b := PackedByteArray(); b.resize(a.size() * 2)
	for i in a.size(): b.encode_s16(i * 2, int(clampf(a[i], -1, 1) * 32700))
	w.data = b; w.save_to_wav("res://tests/out/som/%s.wav" % nome)
