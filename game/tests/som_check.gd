extends SceneTree
## Confere o som sem alto-falante: volume de cada situação, estouro e custo de processamento.
## godot --headless --path . -s tests/som_check.gd

const SR := 48000.0
var falhas := 0


func ok(n: String, v: bool, x := "") -> void:
	if not v: falhas += 1
	print("%s %s  %s" % ["[ok]   " if v else "[FALHA]", n, x])


func grava(st: AudioStream, p: Dictionary, seg := 0.6) -> Dictionary:
	st.call("set_params", p); st.call("render_offline", int(SR * 0.4), SR)
	var t0 := Time.get_ticks_usec(); var a: PackedFloat32Array = st.call("render_offline", int(SR * seg), SR); var us := Time.get_ticks_usec() - t0
	var e := 0.0; var pico := 0.0; var zc := 0
	for i in a.size():
		e += a[i] * a[i]; pico = maxf(pico, absf(a[i]))
		if i > 0 and a[i] * a[i - 1] < 0.0: zc += 1
	return {"rms": sqrt(e / a.size()), "pico": pico, "agudo": zc / (2.0 * seg), "cpu": us / (seg * 1.0e6) * 100.0}


func _init() -> void:
	var cpu := {}
	var assinatura := []
	for id in VehiclePackage.list_ids():
		var pkg := VehiclePackage.open(id); PartsCatalog.select(pkg)
		var r := BuildResolver.resolve(pkg, pkg.manifest.stock_build)
		print("== ", id); var S := {}
		for k in 3:
			var st: AudioStream = ClassDB.instantiate("ProjetinhoEngineStream"); st.set("kind", k); st.call("set_firing", SoundRig.firing(pkg.sound)); st.call("set_params", SoundRig.voice(pkg.sound, r.sound)); S[k] = st
		var b := {"firing": 1.0, "map": 0.4, "load": 0.12, "throttle": 0.05, "rpm": 850.0, "speed": 0.0, "wind": 1.0, "level": 1.0}
		var casos := {"lenta": b, "leve": _m(b, {"rpm": 2200.0, "load": 0.35, "throttle": 0.3, "map": 0.8}), "plena": _m(b, {"rpm": 4500.0, "load": 1.0, "throttle": 1.0, "map": 1.9 if pkg.sound.turbo_whine > 0 else 1.0, "turbo_w": 16000.0}), "solta": _m(b, {"rpm": 4500.0, "load": 0.03, "throttle": 0.0, "map": 0.3})}
		var x := {}
		for c in casos:
			x[c] = grava(S[0], casos[c]); var bay := grava(S[1], casos[c])
			print("   %-6s escape %.3f pico %.2f agudo %.0f Hz | cofre %.3f pico %.2f agudo %.0f Hz" % [c, x[c].rms, x[c].pico, x[c].agudo, bay.rms, bay.pico, bay.agudo])
			cpu[0] = maxf(cpu.get(0, 0.0), x[c].cpu); cpu[1] = maxf(cpu.get(1, 0.0), bay.cpu); ok("%s sem estourar" % c, x[c].pico < 0.98 and bay.pico < 0.98 and x[c].rms > 0.002)
		ok("plena carga mais forte que lenta e que pé solto", x.plena.rms > x.lenta.rms * 1.3 and x.plena.rms > x.solta.rms * 1.3)
		assinatura.append(Vector2(x.plena.rms, x.plena.agudo))
		if id != VehiclePackage.list_ids()[0]: continue
		var v := {"speed": 14.0, "wind": 1.0, "level": 1.0, "stones": 0.0, "grit": 0.0, "wet": 0.0, "brake": 0.0, "slip": 0.0}
		var liso := grava(S[2], v)
		for c in [["paralelepípedo", {"stones": 1.0}], ["terra", {"grit": 1.0}], ["molhado", {"wet": 1.0}], ["pneu cantando", {"slip": 0.8}]]:
			var y := grava(S[2], _m(v, c[1])); cpu[2] = maxf(cpu.get(2, 0.0), y.cpu)
			ok(c[0] + " diferente do asfalto", y.rms > liso.rms * 1.12 and y.pico < 0.98, "asfalto %.3f, aqui %.3f, pico %.2f, agudo %.0f para %.0f Hz" % [liso.rms, y.rms, y.pico, liso.agudo, y.agudo])
		var veloz := grava(S[2], _m(v, {"speed": 45.0})); ok("vento cresce com a velocidade", veloz.rms > liso.rms * 1.8 and veloz.pico < 0.98, "%.3f para %.3f" % [liso.rms, veloz.rms])
		var dentro := grava(S[0], _m(casos.plena, {"cabin": 1.0})); ok("cabine abafa o escape", dentro.agudo < x.plena.agudo and dentro.rms < x.plena.rms, "%.0f para %.0f Hz" % [x.plena.agudo, dentro.agudo])
		var calmo := grava(S[1], _m(b, {"speed": 10.0, "shift": 0.0})); var troca := grava(S[1], _m(b, {"speed": 10.0, "shift": 1.0}), 0.2); S[1].call("set_params", {"shift": 0.0}); ok("troca de marcha sem estouro", troca.pico < 0.95, "%.3f e %.3f" % [calmo.rms, troca.rms])
	for i in assinatura.size():
		for j in i: ok("motores %d e %d soam diferente" % [j, i], absf(assinatura[i].x / assinatura[j].x - 1.0) > 0.03 or absf(assinatura[i].y / assinatura[j].y - 1.0) > 0.05, "%s %s" % [assinatura[j], assinatura[i]])
	print("custo de cada fonte, em %% de um núcleo: escape %.1f, cofre %.1f, rodagem %.1f" % [cpu[0], cpu[1], cpu[2]]); ok("som leve", cpu[0] + cpu[1] + cpu[2] < 15.0)
	print("RESULTADO: %d falha(s)" % falhas); quit(1 if falhas else 0)


func _m(a: Dictionary, b: Dictionary) -> Dictionary:
	var c := a.duplicate(); c.merge(b, true); return c
