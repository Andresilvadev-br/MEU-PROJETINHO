class_name SoundRig
extends Node3D
## Projetinho Sound — liga o estado da simulação ao sintetizador C++.
## Escape, cofre do motor e rodagem são três fontes 3D independentes, em posições reais do carro.

## pedra, grão solto, água de cada tipo de piso
const PISO := {0: Vector3(0.12, 0.45, 0), 3: Vector3(1, 0, 0), 4: Vector3(0.15, 1, 0), 6: Vector3(0, 0.6, 0), 8: Vector3(0, 0.1, 1)}
const KINDS := ["exhaust", "bay", "road"]
var streams := {}
var players := {}
var cfg := {}
var parts := {}
var cabin := 0.0               ## 0 ouvindo por fora, 1 cabine fechada
var _marcha := 0
var _baque := 0.0
var _abs := 0.0
var _raspa := 0.0
var _canta := 0.0


static func available() -> bool:
	return ClassDB.class_exists("ProjetinhoEngineStream")


func setup(sound_cfg: Dictionary, positions: Dictionary) -> bool:
	if not available():
		push_error("Projetinho Sound: extensão nativa não carregada; o motor ficará mudo.")
		return false
	cfg = sound_cfg
	for i in KINDS.size():
		var k: String = KINDS[i]
		var st: AudioStream = ClassDB.instantiate("ProjetinhoEngineStream")
		st.set("kind", i)
		st.call("set_firing", firing(cfg))
		var p := AudioStreamPlayer3D.new()
		p.stream = st
		p.bus = &"Motor" if AudioServer.get_bus_index(&"Motor") >= 0 else &"Master"
		p.unit_size = 5.0
		p.max_db = 3.0
		p.position = positions.get(k, Vector3.ZERO)
		p.attenuation_filter_cutoff_hz = 20500.0
		add_child(p)
		streams[k] = st
		players[k] = p
	return true


func start() -> void:
	for p in players.values():
		p.play()


func stop() -> void:
	for p in players.values():
		p.stop()


static func firing(c: Dictionary) -> PackedFloat32Array:
	var out: PackedFloat32Array = []
	for d in c.get("firing_deg", [0, 240, 480]):
		out.append(float(d) / 720.0)
	return out


## Características que dependem das peças instaladas.
static func voice(c: Dictionary, s: Dictionary) -> Dictionary:
	var e: Dictionary = c.exhaust
	var open: float = 1.0 - clampf(float(s.muffle), 0.0, 1.0)      # 0 abafador original, 1 direto
	var gain: float = float(s.exhaust)
	var o := timbre(c)
	o.merge({
		"pipe_len": float(e.pipe_len) / lerpf(1.0, 1.12, open),
		"runner_len": float(e.runner_len),
		"muffler_cut": float(e.muffler_cut) * float(s.bright) * pow(9.0, open),
		"muffler_dry": clampf(float(e.muffler_dry) + 0.55 * open * open + 0.05 * (gain - 1.0), 0.0, 0.8),
		"bore": clampf(float(e.bore) + 0.28 * (float(s.pipe) - 1.0) / 0.12 * 0.5 + 0.45 * open, 0.0, 1.0),
		"pops": clampf(float(s.pops), 0.0, 1.5),
		"intake": clampf(float(c.intake) * float(s.intake), 0.0, 1.5),
		"whine": clampf(float(c.turbo_whine) * float(s.spool), 0.0, 1.5),
		"flutter": clampf((float(s.intake) - 1.0) * 0.6, 0.0, 0.8),
	})
	if float(s.spool) > 1.05:      # turbina maior: caixa quente mais larga, segura menos o escape
		o.turbine = float(o.turbine) * (1.0 - 0.30 * clampf((float(s.spool) - 1.0) / 0.4, 0.0, 1.0))
	return o


## O que é só deste motor: bloco "voz" do sound.json. Sem ele o motor ainda sai coerente com o número de cilindros e a turbina.
static func timbre(c: Dictionary) -> Dictionary:
	var n: int = c.get("firing_deg", [0, 240, 480]).size()
	var t: bool = float(c.get("turbo_whine", 0.0)) > 0.0
	var o := {"cyl_l": 0.33 if n < 4 else 0.42, "uneven": 0.22 if n < 4 else 0.10, "spread": 0.12, "turbine": 0.8 if t else 0.0, "rasp": 0.15 if t else 0.4, "ch1": 215.0 if n < 4 else 180.0, "ch2": 530.0 if n < 4 else 440.0, "hiss": 0.4,
		"honk": 320.0 if t else 240.0, "honk_q": 1.6 if t else 2.6, "shake1": 1.0 if n < 4 else 0.1, "shake2": 0.1 if n < 4 else 0.6, "inj": 0.6 if t else 0.1, "block": 1.0, "boom": 72.0}
	o.merge(c.get("voz", {}), true)
	return o


func set_parts(resolved_sound: Dictionary) -> void:
	parts = resolved_sound
	var v := voice(cfg, parts)
	for st in streams.values():
		st.call("set_params", v)


## Estado instantâneo enviado ao sintetizador.
static func frame(sim: VehicleSim, snd: Dictionary) -> Dictionary:
	var e := sim.engine
	var on := 1.0 if e.running else 0.0
	return {
		"rpm": e.rpm(), "firing": on, "load": clampf(e.t_ind / (e.disp * 200000.0), 0.0, 1.6) * on, "throttle": e.throttle, "map": clampf(e.map / 101325.0, 0.1, 3.5),
		"turbo_w": e.turbo_w * float(snd.get("spool_pitch", 1.0)), "blowoff": clampf(e.blowoff, 0.0, 1.0), "misfire": clampf(e.misfire + (0.33 if e.limiter else 0.0), 0.0, 1.0),
		"knock": clampf(e.knock * 3.0, 0.0, 1.0), "starter": 1.0 if e.starter and not e.running else 0.0,
		"cold": clampf(1.0 - (e.oil - 293.0) / 60.0, 0.0, 1.0), "speed": sim.roller_v if sim.on_dyno else sim.speed_ms(),
		"roller": 1.0 if sim.on_dyno else 0.0, "wind": 0.0 if sim.on_dyno else 1.0, "fan": 1.0 if e.fan else 0.0, "gear_whine": 0.6 if sim.gearbox.gear > 0 else 0.0, "reverse": 1.0 if sim.gearbox.gear < 0 else 0.0, "brake": sim.brake if not sim.on_dyno else 0.0,
	}


func update(sim: VehicleSim, bearing_wear := 0.0) -> void:
	if streams.is_empty():
		return
	var f := frame(sim, parts)
	# pneu: arrastando para a frente raspa, de lado canta. Só em piso duro; cada roda conta pelo peso que leva
	var raspa := 0.0
	var canta := 0.0
	var v := absf(sim.speed_ms())
	if v > 0.8:
		for i in 4:
			if sim.chao and not sim.on_dyno and not sim.piso[i] in [1, 2, 3, 5, 7, 9]:
				continue
			var peso := clampf(sim.fz[i] / sim.tires[i].fz_ref, 0.0, 1.5)
			var k := pow(clampf((absf(sim.kappa[i]) - 0.055) / 0.35, 0.0, 1.0), 0.7) * peso
			raspa = maxf(raspa, k)
			canta = maxf(canta, maxf(clampf((absf(sim.alpha[i]) - 0.085) / 0.17, 0.0, 1.0) * peso, k * 0.45 if sim.kappa[i] > 0.0 else k * 0.12))
	_raspa = lerpf(_raspa, raspa, 0.35); _canta = lerpf(_canta, canta, 0.30)      # a física vibra mais rápido que o ouvido acompanha
	_abs = 1.0 if sim.abs_active else maxf(_abs - 0.03, 0.0)      # a válvula só abre por instantes; o ouvido junta tudo num tremor
	f.slip = minf(_raspa, 1.0); f.slip_side = minf(_canta, 1.0); f.abs = _abs
	f.wear = clampf((bearing_wear - 0.45) * 2.0, 0.0, 1.0)
	f.cabin = cabin
	# piso: pedra, grão solto e água, na proporção das rodas que estão em cada um
	f.stones = 0.0; f.grit = 0.0; f.wet = 0.0
	if sim.chao and not sim.on_dyno:
		for i in 4:
			if sim.fz[i] < 100.0:
				continue
			var g: Vector3 = PISO.get(sim.piso[i], Vector3.ZERO)
			f.stones += g.x * 0.25; f.grit += g.y * 0.25
			f.wet += maxf(g.z, sim.chao.agua * (0.25 if g.y > 0.2 else 1.0)) * 0.25
	# câmbio: automático troca com um baque leve; quanto mais carga, mais se sente
	if sim.gearbox.gear != _marcha:
		_baque = clampf(0.45 + 0.6 * sim.pedal, 0.0, 1.0) if sim.gearbox.kind != "cvt" else 0.0
		_marcha = sim.gearbox.gear
	f.shift = _baque
	_baque = move_toward(_baque, 0.0, 0.08)
	var lv: Dictionary = cfg.get("levels", {})
	var gains := {"exhaust": pow(float(parts.get("exhaust", 1.0)), 0.3), "bay": float(parts.get("mech", 1.0)), "road": 1.0}
	for k in streams:
		f.level = float(lv.get(k, 1.0)) * float(gains[k])
		streams[k].call("set_params", f)
