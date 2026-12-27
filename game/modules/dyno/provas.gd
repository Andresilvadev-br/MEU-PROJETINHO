class_name Provas
extends RefCounted
## Mede um carro sem tela, com o mesmo núcleo da rua e do dinamômetro. Pode rodar em outra thread.

## chave, nome, unidade, casas, maior é melhor
const LINHAS := [["cv", "Potência no motor", "cv", 0, true], ["nm", "Torque", "nm", 0, true], ["kg", "Peso", "kg", 0, false], ["a100", "0 a 100 km/h", "s", 1, false], ["q400", "402 metros", "s", 1, false], ["v400", "Velocidade nos 402 m", "km/h", 0, true], ["r120", "80 a 120 km/h", "s", 1, false], ["f100", "100 a 0 km/h", "m", 1, false]]


static func _carro(pkg: VehiclePackage, build: Dictionary, ecu: Dictionary, etanol: float, rolo: bool) -> VehicleSim:
	var s := VehicleSim.new()
	var r := BuildResolver.resolve(pkg, build, ecu if build.ecu == "ecu_custom" else {})
	s.on_dyno = rolo
	s.configure(r)
	s.damage = DamageModel.new()
	s.damage.configure(r, build)
	s.engine.ethanol = etanol
	s.engine.reset_temperatures(true)
	s.engine.ignition = true
	s.engine.starter = true
	for i in 600:
		s.step(VehicleSim.DT)
	s.engine.starter = false
	return s


static func roda(pkg: VehiclePackage, build: Dictionary, ecu: Dictionary, etanol: float) -> Dictionary:
	var out := {"cv": -1.0, "nm": -1.0, "kg": -1.0, "a100": -1.0, "q400": -1.0, "v400": -1.0, "r120": -1.0, "f100": -1.0}
	var dt := VehicleSim.DT
	# rolo
	var s := _carro(pkg, build, ecu, etanol, true)
	var d := DynoController.new(s)
	var fim := [{}]
	d.finished.connect(func(r): fim[0] = r)
	if d.start_pull() == "":
		for i in 60000:
			d.step(dt); s.step(dt)
			if not fim[0].is_empty():
				break
	if fim[0].get("ok", false):
		out.cv = fim[0].peak.power_cv; out.nm = fim[0].peak.torque_nm
	# arrancada
	s = _carro(pkg, build, ecu, etanol, false)
	out.kg = s.cfg.chassis.mass
	s.brake = 1.0
	s.gearbox.select(Gearbox.Sel.D, 0.0)
	for i in 300:
		s.step(dt)
	s.brake = 0.0; s.pedal = 1.0; s.distance = 0.0
	var c := Cronometro.new()
	var t := 0.0
	while t < 60.0 and (out.q400 < 0.0 or s.vx < 120.0 / 3.6):
		s.step(dt); t += dt
		c.passo(dt, s.vx, s.distance, 1.0, 0.0)
		out.q400 = c.tempos.get("0-402 m", -1.0); out.v400 = c.tempos.get("v400", -1.0)
	out.a100 = c.tempos.get("0-100 km/h", -1.0)
	# retomada: rodando a 80 com o pé leve e depois tudo
	s = _carro(pkg, build, ecu, etanol, false)
	s.gearbox.select(Gearbox.Sel.D, 0.0)
	s.set_speed(80.0 / 3.6)
	for i in 2500:
		s.pedal = clampf(0.14 + (80.0 / 3.6 - s.vx) * 0.2, 0.0, 0.5)
		s.step(dt)
	s.pedal = 1.0
	t = 0.0
	while s.vx < 120.0 / 3.6 and t < 40.0:
		s.step(dt); t += dt
	out.r120 = t if t < 40.0 else -1.0
	s.set_speed(100.0 / 3.6)
	s.pedal = 0.0; s.brake = 1.0; s.distance = 0.0
	t = 0.0
	while s.vx > 0.3 and t < 20.0:
		s.step(dt); t += dt
	out.f100 = s.distance
	return out
