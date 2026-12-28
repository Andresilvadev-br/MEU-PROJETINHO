extends SceneTree
## Auditoria do som: roda cada carro a uma rotação fixa, com uma peça ou um defeito por vez, e grava o que o motorista ouviria (escape + cofre).
## O estado vem da simulação, não de números escolhidos. tools/audita_som.py mede as diferenças. Uso: -s tests/sound_audit.gd -- [carro=<id>]
const DT := VehicleSim.DT
const DIR := "res://tests/out/som"


func _init() -> void:
	if not SoundRig.available():
		print("FALHOU extensão de som não carregou"); quit(1); return
	DirAccess.make_dir_recursive_absolute(DIR)
	var ids := Array(VehiclePackage.list_ids())
	for a in OS.get_cmdline_user_args():
		if a.begins_with("carro="): ids = [a.get_slice("=", 1)]
	for id in ids: _car(VehiclePackage.open(id))
	quit()


func _car(pkg: VehiclePackage) -> void:
	var stock := PartsCatalog.stage_build(pkg, "stock")
	var info := {"id": pkg.manifest.id, "cilindros": int(pkg.value("engine.cylinders")), "aspirado": BuildResolver.resolve(pkg, stock).engine.aspirated, "itens": []}
	_one(pkg, info, "original", stock, {})
	for q in [["muffler", "muffler_sport"], ["muffler", "muffler_open"], ["exhaust", "exhaust_race"], ["downpipe", "dp_race"], ["intake", "intake_cold"], ["turbo", "turbo_hybrid"], ["turbo", "turbo_big"], ["relief", "bov_open"], ["air_filter", "filter_sport"]]:
		if not stock.has(q[0]): continue
		var b := stock.duplicate(); b[q[0]] = q[1]
		if BuildResolver.can_install(pkg, b): _one(pkg, info, "peca_" + q[1], b, {})
	_one(pkg, info, "peca_stage3", PartsCatalog.stage_build(pkg, "stage3"), {})
	for k in ["rods", "spark_plugs", "pistons", "turbo", "head_gasket"]:
		if k == "turbo" and info.aspirado: continue
		_one(pkg, info, "defeito_" + k, stock, {k: 0.85})
	_one(pkg, info, "defeito_frio", stock, {"_frio": 1})
	var fj := stock.duplicate(); fj.pistons = "pistons_forged"; _one(pkg, info, "frio_pistons_forged", fj, {"_frio": 1})      # a folga do forjado só aparece com o motor frio
	var f := FileAccess.open(DIR + "/%s.json" % info.id, FileAccess.WRITE)
	f.store_string(JSON.stringify(info))
	print("SOM ", info.id, " ", info.itens.size(), " itens")


func _one(pkg: VehiclePackage, info: Dictionary, name: String, build: Dictionary, wear: Dictionary) -> void:
	var s := VehicleSim.new()
	var r := BuildResolver.resolve(pkg, build)
	s.on_dyno = true
	s.configure(r)
	s.damage = DamageModel.new()
	s.damage.configure(r, build)
	for k in wear:
		if not k.begins_with("_"): s.damage.set_wear(k, wear[k])
	s.engine.ethanol = 0.0
	s.engine.reset_temperatures(not wear.has("_frio"))
	s.engine.ignition = true
	s.engine.starter = true
	for i in 1500: s.step(DT)
	s.engine.starter = false
	for i in 1500: s.step(DT)
	for cond in [["lenta", 0.0], ["carga", 1.0], ["solta", 1.0]]:
		if cond[0] == "solta" and (info.aspirado or not name in ["original", "peca_bov_open", "peca_stage3"]): continue
		if cond[1] > 0.0:
			if wear.has("_frio"): continue
			# motor preso a 3.600 rpm pelo próprio modelo: aceleração plena com carga igual ao torque
			s.gearbox.select(Gearbox.Sel.N, 0.0)
			for i in 2500:
				s.pedal = 1.0
				s.step(DT)
				s.engine.omega = lerpf(s.engine.omega, 3600.0 / EngineModel.RPM, 0.5)
		var rig := SoundRig.new(); rig.setup(pkg.sound, {}); rig.set_parts(r.sound); rig.espera()
		s.engine.fan = false; rig.update(s, s.damage.wear)
		if cond[0] == "solta":                                # tirou o pé com a turbina cheia
			for k in ["escape", "cofre"]: rig.streams[k].call("parametros", {"alivio": 1.0, "fogo": 0.0, "pedal": 0.0, "carga": 0.0, "map": 0.35, "turbo_w": 14000.0})
		var mix := PackedFloat32Array()
		for k in ["escape", "cofre"]:
			rig.streams[k].call("grava", 24000); var a: PackedFloat32Array = rig.streams[k].call("grava", 144000)
			if mix.is_empty(): mix = a
			else:
				for i in a.size(): mix[i] += a[i]
		rig.free()
		var w := AudioStreamWAV.new()
		w.format = AudioStreamWAV.FORMAT_16_BITS; w.mix_rate = 48000
		var by := PackedByteArray(); by.resize(mix.size() * 2)
		for i in mix.size(): by.encode_s16(i * 2, int(clampf(mix[i] * 0.5, -1, 1) * 32000))
		w.data = by
		var file := "%s_%s_%s.wav" % [info.id, name, cond[0]]
		w.save_to_wav(DIR + "/" + file)
		info.itens.append({"nome": name, "cond": cond[0], "arq": file, "rpm": s.engine.rpm(), "falhas": s.engine.misfire, "ligado": s.engine.running})
