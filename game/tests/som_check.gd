extends SceneTree
## Confere o som sem alto-falante: bancos presentes, volume, estouro, estalo nas transições, camadas, cabine, peças e custo.
## godot --headless --path . -s tests/som_check.gd [-- carro=<id>]
const SR := 48000
var falhas := 0


func ok(n: String, v: bool, x := "") -> void:
	if not v: falhas += 1
	print("%s %s  %s" % ["[ok]   " if v else "[FALHA]", n, x])


## Volume, pico, agudo (cruzamentos por segundo) e o maior salto entre amostras vizinhas.
func mede(a: PackedFloat32Array) -> Dictionary:
	var e := 0.0; var pico := 0.0; var zc := 0; var salto := 0.0; var ant := a[0]; var y := 0.0
	for x in a:
		y += (x - y) * 0.6; e += x * x; pico = maxf(pico, absf(x)); salto = maxf(salto, absf(x - ant))
		if x * ant < 0.0: zc += 1
		ant = x
	return {"rms": sqrt(e / a.size()), "pico": pico, "agudo": zc * 0.5 * SR / a.size(), "salto": salto}


func grava(st: AudioStream, p: Dictionary, seg := 0.5) -> Dictionary:
	st.call("parametros", p); st.call("grava", int(SR * 0.35))
	# o custo é o melhor de vários pedaços: com o computador ocupado, o relógio conta também o tempo dos outros programas
	var a := PackedFloat32Array(); var us := 1 << 40; var n := int(SR * seg / 12)
	for i in 12:
		var t0 := Time.get_ticks_usec(); var x: PackedFloat32Array = st.call("grava", n); us = mini(us, Time.get_ticks_usec() - t0); a.append_array(x)
	var m := mede(a); m.cpu = us / (seg / 12 * 1.0e4); return m


func _init() -> void:
	var cpu := {}; var tudo := []; var ids := Array(VehiclePackage.list_ids())
	for a in OS.get_cmdline_user_args():
		if a.begins_with("carro="): ids = [a.get_slice("=", 1)]
	for id in ids:
		print("== ", id); var pkg := VehiclePackage.open(id); PartsCatalog.select(pkg)
		ok("tem ficha acústica e banco do motor", pkg.sound.has("acustica") and FileAccess.file_exists(Acustica.arquivo(pkg.sound, {})))
		if not pkg.sound.has("acustica"): continue
		var S := {}
		for st in ["stock", "stage3"]:
			var r := BuildResolver.resolve(pkg, PartsCatalog.stage_build(pkg, st)); var rig := SoundRig.new(); ok("monta " + st, rig.setup(pkg.sound, {})); rig.set_parts(r.sound); rig.espera(); S[st] = rig
		var rig: SoundRig = S.stock; var tb: bool = not pkg.physics.engine.get("aspirated", false)
		var b := {"fogo": 1.0, "map": .34, "carga": .1, "pedal": .04, "rpm": pkg.value("engine.idle_rpm"), "nivel": 1.0, "cabine": 0.0}
		var casos := {"lenta": b, "leve": _m(b, {"rpm": 2200.0, "carga": .35, "pedal": .3, "map": .7}), "plena": _m(b, {"rpm": 4500.0, "carga": 1.0, "pedal": 1.0, "map": 2.0 if tb else .97, "turbo_w": 16000.0 if tb else 0.0}), "solta": _m(b, {"rpm": 4500.0, "carga": 0.0, "pedal": 0.0, "map": .3, "fogo": 0.0})}
		var x := {}
		for c in casos:
			x[c] = grava(rig.streams.escape, casos[c]); var y := grava(rig.streams.cofre, casos[c])
			cpu.escape = maxf(cpu.get("escape", 0.0), x[c].cpu); cpu.cofre = maxf(cpu.get("cofre", 0.0), y.cpu)
			ok("%s sem estourar e sem sumir" % c, x[c].pico < .98 and y.pico < .98 and x[c].rms > .004 and y.rms > .004, "escape %.3f (pico %.2f), cofre %.3f (pico %.2f)" % [x[c].rms, x[c].pico, y.rms, y.pico])
		ok("plena carga mais forte que lenta e que pé solto", x.plena.rms > x.lenta.rms * 1.3 and x.plena.rms > x.solta.rms * 1.1, "%.3f contra %.3f e %.3f" % [x.plena.rms, x.lenta.rms, x.solta.rms])
		var d := grava(rig.streams.escape, _m(casos.plena, {"cabine": 1.0})); ok("cabine abafa o escape", d.agudo <= x.plena.agudo and d.rms < x.plena.rms * .8, "%.0f para %.0f Hz, %.3f para %.3f" % [x.plena.agudo, d.agudo, x.plena.rms, d.rms])
		var jn := grava(rig.streams.escape, _m(casos.plena, {"cabine": 1.0, "janela": 1.0})); ok("vidro aberto deixa entrar mais", jn.rms > d.rms * 1.05 and jn.agudo >= d.agudo, "%.3f para %.3f" % [d.rms, jn.rms])
		var pr := grava(S.stage3.streams.escape, casos.plena); ok("Stage 3 mais aberto que o original", pr.agudo > x.plena.agudo or pr.rms > x.plena.rms * 1.15, "agudo %.0f para %.0f Hz, volume %.3f para %.3f" % [x.plena.agudo, pr.agudo, x.plena.rms, pr.rms])
		# transição: do pé solto ao fundo e de volta, sem estalo maior que o próprio som
		grava(rig.streams.escape, casos.leve); var tr := PackedFloat32Array()
		for i in 60:
			var k := absf(sin(i * 0.21)); rig.streams.escape.call("parametros", _m(casos.leve, {"rpm": lerpf(1500.0, 5500.0, k), "map": lerpf(.3, casos.plena.map, k), "fogo": 1.0 if k > .15 else 0.0, "carga": k, "pedal": k, "cabine": 0.0, "janela": 0.0})); tr.append_array(rig.streams.escape.call("grava", 800))
		var mt := mede(tr); ok("acelera e solta sem estalo", mt.salto < .12 and mt.pico < .98, "maior salto %.3f" % mt.salto)
		# trocar de peça com o motor ligado também não estala
		rig.streams.escape.call("parametros", casos.plena); rig.streams.escape.call("grava", 9600); var tp: PackedFloat32Array = rig.streams.escape.call("grava", 2000); rig.set_parts(BuildResolver.resolve(pkg, PartsCatalog.stage_build(pkg, "stage2")).sound); rig.espera(); tp.append_array(rig.streams.escape.call("grava", 9600)); var mp := mede(tp); var dep := mede(rig.streams.escape.call("grava", 24000)); ok("troca de peça sem estalo", mp.salto < maxf(dep.salto * 1.8, .08) and mp.pico < .98, "maior salto %.3f; o som novo sozinho tem %.3f" % [mp.salto, dep.salto])
		rig.set_parts(BuildResolver.resolve(pkg, PartsCatalog.stage_build(pkg, "stock")).sound); rig.espera()
		tudo.append([id, pkg.sound.acustica.motor, _espectro(rig.streams.escape, casos.plena), _espectro(rig.streams.cofre, casos.plena)])
		for k in S: S[k].free()
	for i in tudo.size():
		for j in i:
			var de := _dist(tudo[i][2], tudo[j][2]); var dc := _dist(tudo[i][3], tudo[j][3]); var mesmo: bool = tudo[i][1] == tudo[j][1]
			ok("%s e %s soam diferente%s" % [tudo[j][0], tudo[i][0], " (mesmo motor, escape e cabine próprios)" if mesmo else ""], de > 2.5 and (dc > 2.0 or mesmo), "escape %.1f dB, cofre %.1f dB por faixa" % [de, dc])
	_rodagem(cpu)
	print("custo de cada fonte, em %% de um núcleo: %s" % str(cpu)); ok("som leve", cpu.escape + cpu.cofre + cpu.roda * 4.0 + cpu.vento < 45.0)
	print("RESULTADO: %d falha(s)" % falhas); quit(1 if falhas else 0)


func _rodagem(cpu: Dictionary) -> void:
	print("== pneus, freio, suspensão, vento e chuva"); var r: AudioStream = ClassDB.instantiate("ProjetinhoRodagem"); var liso := grava(r, {"vel": 14.0})
	for c in [["paralelepípedo", {"liso": .35, "bloco": 1.0}], ["terra", {"liso": .1, "terra": .6, "cascalho": .7}], ["molhado", {"agua": 1.0}], ["pneu cantando", {"lado": .8}], ["roda travada", {"desliza": .9}], ["pancada na suspensão", {"bate": 1.2}]]:
		var q: AudioStream = ClassDB.instantiate("ProjetinhoRodagem"); grava(q, {"vel": 14.0}, .1); q.call("parametros", c[1]); var y := mede(q.call("grava", SR / 2)); var z := grava(q, {}); cpu.roda = maxf(cpu.get("roda", 0.0), z.cpu)
		ok(c[0] + " diferente do asfalto", (y.rms > liso.rms * 1.12 or absf(y.agudo / liso.agudo - 1.0) > .2) and y.pico < .98, "volume %.3f para %.3f, agudo %.0f para %.0f Hz, pico %.2f" % [liso.rms, y.rms, liso.agudo, y.agudo, y.pico])
	var veloz := grava(r, {"vel": 35.0}); ok("rolagem cresce com a velocidade", veloz.rms > liso.rms * 1.8 and veloz.pico < .98, "%.3f para %.3f" % [liso.rms, veloz.rms])
	var parado := grava(r, {"vel": 0.0}); ok("carro parado, pneu mudo", parado.rms < .0005, "%.5f" % parado.rms)
	var v: AudioStream = ClassDB.instantiate("ProjetinhoRodagem"); v.set("tipo", 1); var v1 := grava(v, {"vel": 15.0}); var v2 := grava(v, {"vel": 35.0}); var v3 := grava(v, {"dentro": 1.0}); var v4 := grava(v, {"janela": 1.0}); cpu.vento = v4.cpu
	ok("vento cresce com a velocidade", v2.rms > v1.rms * 2.5 and v2.pico < .98, "%.3f para %.3f" % [v1.rms, v2.rms]); ok("vidro aberto traz o vento", v4.agudo > v3.agudo, "%.0f para %.0f Hz" % [v3.agudo, v4.agudo])


func _m(a: Dictionary, b: Dictionary) -> Dictionary:
	var c := a.duplicate(); c.merge(b, true); return c


## Energia em faixas de terço de oitava, por filtros simples.
func _espectro(st: AudioStream, p: Dictionary) -> PackedFloat32Array:
	st.call("parametros", p); st.call("grava", 24000); var a: PackedFloat32Array = st.call("grava", 16384); var o := PackedFloat32Array()
	for k in 18:
		var f := 100.0 * pow(2.0, k / 3.0); var e := 0.0
		for q in 3:                                          # três sondas por faixa
			var w := TAU * f * (0.92 + 0.08 * q) / SR; var c := 2.0 * cos(w); var s1 := 0.0; var s2 := 0.0
			for i in range(0, a.size()):
				var s0 := a[i] * (0.5 - 0.5 * cos(TAU * i / a.size())) + c * s1 - s2; s2 = s1; s1 = s0
			e += s1 * s1 + s2 * s2 - c * s1 * s2
		o.append(10.0 * log(e + 1e-6) / log(10.0))
	var md := 0.0
	for x in o: md += x / o.size()
	for i in o.size(): o[i] -= md
	return o


func _dist(a: PackedFloat32Array, b: PackedFloat32Array) -> float:
	var s := 0.0
	for i in a.size(): s += (a[i] - b[i]) * (a[i] - b[i])
	return sqrt(s / a.size())
