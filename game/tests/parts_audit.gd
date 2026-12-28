extends SceneTree
## Auditoria de preparação e desgaste. Troca uma peça por vez e mede o carro; depois gasta um componente por vez e procura o sintoma.
## Peça ou desgaste que não muda nada que se possa medir é falha. Uso: godot --headless -s tests/parts_audit.gd -- carro=<id> [pecas] [desgaste] [abuso] [parte=0/4] [so=<posição>]
## Demora minutos por carro: tools/audita_pecas.sh divide em partes e roda todas ao mesmo tempo.

var pkg: VehiclePackage
var bad := 0
var _parte := 0
var _partes := 1
var _conta := -1
var _so := ""                 ## só esta posição de peça
const DT := VehicleSim.DT
## Diferença mínima, em fração, para dizer que o motorista ou a oficina percebe.
const MIN := {"perde_no_ar_kmh": 0.015, "sai_curva_kmh": 0.005, "cv": 0.004, "nm": 0.004, "resposta_s": 0.03, "ar_C": 0.02, "agua_C": 0.004, "oleo_C": 0.004, "s0_100": 0.006, "freio_m": 0.01, "freio_quente_m": 0.01, "curva_g": 0.004, "rolagem": 0.02, "partida_s": 0.02, "falhas": 0.02, "troca_s": 0.02, "desgaste": 0.05, "som": 0.01, "patina": 0.1}


func _init() -> void:
	var id := "wolks_tairus_200tsi"
	var what := []
	for a in OS.get_cmdline_user_args():
		if a.begins_with("carro="): id = a.get_slice("=", 1)
		elif a.begins_with("parte="): _parte = int(a.get_slice("=", 1).get_slice("/", 0)); _partes = int(a.get_slice("/", 1))
		elif a.begins_with("so="): _so = a.get_slice("=", 1)
		else: what.append(a)
	pkg = VehiclePackage.open(id)
	if what.is_empty(): what = ["pecas", "desgaste", "abuso"]
	for w in what: call(w)
	print("RESULTADO %s: %d falha(s)" % [id, bad])
	quit(1 if bad else 0)


## Esta prova é desta parte?
func minha() -> bool:
	_conta += 1
	return _conta % _partes == _parte


func car(build: Dictionary, wear := {}, dyno := true) -> VehicleSim:
	var s := VehicleSim.new()
	var r := BuildResolver.resolve(pkg, build)
	s.on_dyno = dyno
	s.configure(r)
	s.damage = DamageModel.new()
	s.damage.configure(r, build)
	for k in wear: s.damage.set_wear(k, wear[k])
	s.engine.ethanol = 0.0
	s.engine.reset_temperatures(true)
	s.engine.ignition = true
	return s


func crank(s: VehicleSim) -> float:
	s.engine.starter = true
	var t := 0.0
	while s.engine.rpm() < 600.0 and t < 12.0:
		s.step(DT); t += DT
	s.engine.starter = false
	for i in 1500: s.step(DT)
	return t


func measure(build: Dictionary, wear := {}) -> Dictionary:
	var m := {}
	var s := car(build, wear)
	m.partida_s = crank(s)
	m.lenta = s.engine.rpm()
	# puxada
	var d := DynoController.new(s)
	var out := []
	d.finished.connect(func(x): out.append(x))
	m.falhas = 0.0
	m.fumaca = 0.0
	if d.start_pull() == "":
		for i in 45000:
			d.step(DT); s.step(DT)
			m.falhas = maxf(m.falhas, s.engine.misfire)
			m.fumaca = maxf(m.fumaca, maxf(s.damage.smoke.white, s.damage.smoke.blue))
			if not out.is_empty(): break
	m.cv = out[0].peak.power_cv if not out.is_empty() else 0.0
	m.nm = out[0].peak.torque_nm if not out.is_empty() else 0.0
	m.ar_C = 0.0
	m.detona = 0.0
	if not out.is_empty():
		for row in out[0].curve:
			m.ar_C = maxf(m.ar_C, row.iat); m.detona = maxf(m.detona, row.knock)
	# carga contínua de 90 s: temperaturas e desgaste
	s = car(build, wear); crank(s)
	d = DynoController.new(s)
	d.load_mode = DynoController.Load.VELOCIDADE
	d.hold_speed = 38.0
	s.gearbox.select(Gearbox.Sel.D, 0.0)
	var w0: Dictionary = s.damage.wear.duplicate()
	m.agua_C = 0.0
	m.oleo_C = 0.0
	for i in 45000:
		s.pedal = minf(i * DT * 0.3, 1.0)
		d.step(DT); s.step(DT)
		if i > 25000:                  # o ventilador liga e desliga: vale o pico, não o instante
			m.agua_C = maxf(m.agua_C, s.engine.coolant - 273.15); m.oleo_C = maxf(m.oleo_C, s.engine.oil - 273.15)
	m.patina = maxf(s.engine.omega - s.turbine_rpm / EngineModel.RPM, 0.0) * EngineModel.RPM
	m.wear = {}
	for k in w0: m.wear[k] = s.damage.wear[k] - w0[k]
	m.luzes = s.damage.lights.keys().filter(func(k): return s.damage.lights[k])
	m.diag = s.damage.diagnose(s.engine).size()
	# pista: resposta, 0-100, freadas repetidas e curva
	s = car(build, wear, false); crank(s)
	s.gearbox.select(Gearbox.Sel.D, 0.0)
	s.pedal = 1.0
	var t := 0.0
	m.resposta_s = 0.0
	var gear := s.gearbox.gear
	m.troca_s = 0.0
	while s.vx < 27.78 and t < 60.0:
		s.step(DT); t += DT
		if s.engine.throttle < 0.9: m.resposta_s += DT
		if s.gearbox.shifting(): m.troca_s += DT
	m.s0_100 = t
	for n in 24:
		s.set_speed(33.0); s.pedal = 0.0; s.brake = 1.0; s.distance = 0.0
		while s.vx > 5.0 and s.distance < 400.0: s.step(DT)
		if n == 0: m.freio_m = s.distance
	m.freio_quente_m = s.distance
	s = car(build, wear, false); crank(s)
	s.gearbox.select(Gearbox.Sel.D, 0.0); s.set_speed(24.0)
	m.curva_g = 0.0; m.rolagem = 0.0
	for i in 2500:
		s.steer = minf(i * DT * 0.12, 0.35); s.pedal = 0.35
		s.step(DT)
		m.curva_g = maxf(m.curva_g, absf(s.ay) / 9.81); m.rolagem = maxf(m.rolagem, absf(rad_to_deg(s.roll)))
	# estrada: solta o pé a 200 km/h (só o ar e o rolamento seguram) e sai de curva fechada com o pé no fundo
	s = car(build, wear, false); crank(s); s.gearbox.select(Gearbox.Sel.N, 0.0); s.set_speed(55.6); s.pedal = 0.0
	for i in 2500: s.step(DT)
	m.perde_no_ar_kmh = (55.6 - s.vx) * 3.6
	s = car(build, wear, false); crank(s); s.gearbox.select(Gearbox.Sel.D, 0.0); s.set_speed(9.0); s.esc_on = false; s.steer = 0.3
	for i in 1500: s.pedal = minf(i * DT * 2.0, 1.0); s.step(DT)
	m.sai_curva_kmh = Vector2(s.vx, s.vy).length() * 3.6
	m.voz = SoundRig.voice(pkg.sound, BuildResolver.resolve(pkg, build).sound)
	m.voz.mec = BuildResolver.resolve(pkg, build).sound.mech
	return m


func diff(a: Dictionary, b: Dictionary) -> PackedStringArray:
	var out: PackedStringArray = []
	for k in a:
		if k in ["wear", "voz", "luzes", "diag", "lenta", "detona", "fumaca"]: continue
		if absf(b[k] - a[k]) > maxf(MIN.get(k, 0.01) * maxf(absf(a[k]), 0.02 if k in ["falhas"] else 1e-6), 0.02 if k == "falhas" else (8.0 if k == "patina" else 1e-4)):
			out.append("%s %s→%s" % [k, n(a[k]), n(b[k])])
	for k in a.wear:
		if maxf(a.wear[k], b.wear[k]) > 1e-6 and absf(b.wear[k] - a.wear[k]) > 0.05 * maxf(a.wear[k], b.wear[k]):
			out.append("desg.%s %s→%s" % [k, n(a.wear[k]), n(b.wear[k])])
	for k in a.voz:
		if absf(b.voz[k] - a.voz[k]) > 0.01 * maxf(absf(a.voz[k]), 0.01): out.append("som.%s %s→%s" % [k, n(a.voz[k]), n(b.voz[k])])
	for l in b.luzes:
		if not l in a.luzes: out.append("luz " + l)
	if absf(b.fumaca - a.fumaca) > 0.05: out.append("fumaça %.2f" % b.fumaca)
	if b.detona > a.detona + 0.02: out.append("detonação %.2f" % b.detona)
	return out


func pecas() -> void:
	print("== peças")
	var cache := {}
	for slot in PartsCatalog.slots():
		if _so != "" and slot != _so: continue
		var list := PartsCatalog.in_slot(slot)
		var stock: String = PartsCatalog.stage_build(pkg, "stock").get(slot, "")
		if stock == "": continue                             # este carro não tem a peça de fábrica (válvula de alívio no aspirado)
		for p in list:
			if p.id == stock or slot in ["wheels", "tires"] or not minha(): continue
			var done := false
			for ctx in ["stock", "stage1", "stage2", "stage3"]:
				var b := PartsCatalog.stage_build(pkg, ctx)
				b[slot] = p.id
				if not BuildResolver.can_install(pkg, b): continue
				var a := b.duplicate()
				a[slot] = stock
				if not BuildResolver.can_install(pkg, a): a = PartsCatalog.stage_build(pkg, "stage2" if ctx == "stage3" else "stock")
				var ka := JSON.stringify(a)
				if not cache.has(ka): cache[ka] = measure(a)
				var ds := diff(cache[ka], measure(b))
				if ds.is_empty(): bad += 1
				print("%s %-14s %-18s [%s] %s" % ["[ok]   " if not ds.is_empty() else "[FALHA]", slot, p.id, ctx, "; ".join(ds)])
				done = true
				break
			if not done:
				print("[--]    %-14s %-18s não serve neste carro" % [slot, p.id])


func desgaste() -> void:
	print("== desgaste a 90%")
	var b := PartsCatalog.stage_build(pkg, "stock")
	var a := measure(b)
	for k in DamageModel.LABELS:
		var s := car(b)
		if k in s.damage.hidden or not minha(): continue
		var m := measure(b, {k: 0.9})
		var ds := Array(diff(a, m)).filter(func(x): return not x.begins_with("desg."))
		if ds.is_empty(): bad += 1
		print("%s %-14s %s" % ["[ok]   " if not ds.is_empty() else "[FALHA]", k, "; ".join(PackedStringArray(ds))])


## Abusos com consequência esperada: o que quebra e em quanto tempo.
func abuso() -> void:
	print("== abuso (carga plena contínua; tempo até a primeira peça passar de 65%, desgaste acelerado 20x)")
	for q in [["original, uso pleno", "stock", {}, 18.0], ["stage 3 completo", "stage3", {}, 18.0], ["stage 2 com radiador ruim e sem vento", "stage2", {"radiator": 0.9}, 0.0], ["original sem óleo", "stock", {"_oleo": 0.15}, 18.0], ["original com mapa de estágio 2", "stock", {"_mapa": 1}, 18.0]]:
		if not minha(): continue
		var b := PartsCatalog.stage_build(pkg, q[1])
		if q[2].has("_mapa"): b.ecu = "ecu_s2"
		var w: Dictionary = q[2].duplicate()
		w.erase("_oleo"); w.erase("_mapa")
		var s := car(b, w); crank(s)
		s.dyno_fan = q[3]
		if q[2].has("_oleo"): s.damage.oil_l = q[2]._oleo
		var d := DynoController.new(s)
		d.load_mode = DynoController.Load.VELOCIDADE
		d.hold_speed = 38.0
		s.gearbox.select(Gearbox.Sel.D, 0.0)
		var dm := s.damage
		s.damage = null
		var t := 0.0
		var tmax := 0.0
		var first := ""
		while t < 240.0 and first == "":
			s.pedal = minf(t * 0.3, 1.0)
			d.step(DT); s.step(DT); dm.accumulate(s, DT, 20.0)
			t += DT
			tmax = maxf(tmax, s.engine.coolant - 273.15)
			for k in dm.wear:
				if dm.wear[k] > 0.65 and not w.has(k): first = k
			if dm.seized: first = "motor travado"
		var top := dm.wear.keys()
		top.sort_custom(func(x, y): return dm.wear[x] > dm.wear[y])
		print("      %-40s %s em %.0f min; água %.0f °C; mais gastos: %s" % [q[0], first if first != "" else "nada quebrou", t * 20.0 / 60.0, tmax, ", ".join(top.slice(0, 4).map(func(k): return "%s %.0f%%" % [DamageModel.LABELS[k], dm.wear[k] * 100.0]))])


## Número curto, com algarismos suficientes para comparar.
static func n(v: float) -> String:
	return String.num(v, 0 if absf(v) >= 100.0 else (2 if absf(v) >= 1.0 else (4 if absf(v) >= 0.01 else 8)))
