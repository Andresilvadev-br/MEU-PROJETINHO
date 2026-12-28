class_name SoundRig
extends Node3D
## Projetinho Som — liga o estado da física às fontes de som do carro, cada uma na posição real dela.
## Motor: ciclos simulados na bancada (audio/motores/*.som) tocados em sincronia com o virabrequim. Escape, admissão e bloco passam pela acústica das peças montadas.
## Nada aqui trava o jogo: abrir o banco e calcular o escapamento acontece fora da thread principal.

const RODAS := ["roda_fl", "roda_fr", "roda_rl", "roda_rr"]
## liso, bloco, terra, cascalho, água, áspero, lama, areia, mato de cada tipo de piso (ver Chao.PISOS). Medido por tests/som_pisos.gd: nenhum pode soar como o outro.
const PISO := {0: [0.05, 0.0, 0.35, 0.02, 0.0, 0.0, 0.0, 0.0, 1.0], 1: [1.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0], 2: [1.0, 0.0, 0.0, 0.04, 0.0, 1.0, 0.0, 0.0, 0.0], 3: [0.35, 1.0, 0.0, 0.05, 0.0, 0.5, 0.0, 0.0, 0.0], 4: [0.1, 0.0, 1.0, 0.16, 0.0, 0.0, 0.0, 0.0, 0.0],
	5: [0.9, 0.15, 0.0, 0.0, 0.0, 0.6, 0.0, 0.0, 0.0], 6: [0.0, 0.0, 0.05, 0.0, 0.0, 0.0, 0.0, 1.0, 0.0], 7: [1.0, 0.05, 0.0, 0.0, 0.0, 0.5, 0.0, 0.0, 0.0], 8: [0.1, 0.0, 0.1, 0.0, 1.0, 0.0, 0.1, 0.0, 0.0], 9: [1.0, 0.0, 0.0, 0.0, 0.0, 1.0, 0.0, 0.0, 0.0],
	10: [0.0, 0.0, 0.12, 0.0, 0.10, 0.0, 1.0, 0.0, 0.0], 11: [0.05, 0.0, 0.2, 1.2, 0.0, 0.0, 0.0, 0.0, 0.0]}
const CAMADAS := {"escape": ["escape", 0], "admissao": ["cofre", 1], "combustao": ["cofre", 2], "mecanica": ["cofre", 3], "turbo": ["cofre", 4], "alivio": ["cofre", 5], "partida": ["cofre", 6], "ventoinha": ["cofre", 7], "cambio": ["cambio", 0],
	"rolagem": ["rodas", 0], "deslize": ["rodas", 1], "piso_solto": ["rodas", 2], "freio": ["rodas", 3], "suspensao": ["rodas", 4], "vento": ["vento", 5], "vibracao": ["vento", 6], "chuva": ["vento", 7]}

var streams := {}                  ## nome -> gerador (ProjetinhoSom ou ProjetinhoRodagem)
var players := {}
var ecos := []                     ## [player, stream]
var cfg := {}
var mot := {}
var parts := {}
var cabin := 0.0                   ## 0 ouvindo por fora, 1 dentro da cabine
var janela := 0.0                  ## 0 tudo fechado, 1 vidro ou porta aberta
var capo := 0.0                    ## 0 fechado, 1 aberto
var chuva := 0.0
var estribo := 1.0                 ## volume geral dos carros parados perto
var cadencia := 0                  ## microssegundos entre atualizações; as fontes já suavizam, então mais de 120 por segundo é desperdício
var qualidade := 2                 ## 0 baixa, 1 média, 2 alta
var _marcha := 0
var _baque := 0.0
var _abs := 0.0
var _des := PackedFloat32Array([0, 0, 0, 0])
var _lad := PackedFloat32Array([0, 0, 0, 0])
var _comp := PackedFloat32Array([0, 0, 0, 0])
var _tarefa := -1
var _pedido := ""
var _t_ant := 0


static func available() -> bool:
	return ClassDB.class_exists("ProjetinhoSom")


## positions: "exhaust" (ponteira), "bay" (motor). exhaust2 opcional; rodas opcionais, em ordem fl, fr, rl, rr.
func setup(sound_cfg: Dictionary, positions: Dictionary) -> bool:
	if not available():
		push_error("Projetinho Som: extensão nativa não carregada; o carro ficará mudo.")
		return false
	cfg = sound_cfg
	mot = Acustica.motor(cfg)
	if mot.is_empty():
		push_error("Projetinho Som: carro sem acustica.json ou motor sem banco. Rode tools/som/gera.py.")
		return false
	var esc: Vector3 = positions.get("exhaust", Vector3(0, 0.3, 2)); var bay: Vector3 = positions.get("bay", Vector3(0, 0.6, -1.4))
	for i in 3:
		var st: AudioStream = ClassDB.instantiate("ProjetinhoSom")
		st.set("tipo", i)
		st.call("fases", firing(cfg))
		_fonte(["escape", "cofre", "cambio"][i], st, [esc, bay, Vector3(bay.x * 0.3, 0.35, bay.z * 0.75)][i], [5.0, 4.0, 2.5][i])
	# ponteira aponta para trás: quem está na frente ouve menos agudo
	var p: AudioStreamPlayer3D = players.escape
	p.rotation.y = PI; p.emission_angle_enabled = true; p.emission_angle_degrees = 75.0; p.emission_angle_filter_attenuation_db = -7.0
	var n := 4 if qualidade >= 2 else 2 if qualidade == 1 else 1
	var pos: Array = positions.get("rodas", [Vector3(-0.75, 0.15, -1.3), Vector3(0.75, 0.15, -1.3), Vector3(-0.75, 0.15, 1.3), Vector3(0.75, 0.15, 1.3)])
	for i in n:
		var st: AudioStream = ClassDB.instantiate("ProjetinhoRodagem")
		_fonte(RODAS[i], st, pos[i] if n == 4 else ((pos[i * 2] + pos[i * 2 + 1]) * 0.5 if n == 2 else Vector3(0, 0.15, 0)), 4.0)
	var ar: AudioStream = ClassDB.instantiate("ProjetinhoRodagem"); ar.set("tipo", 1)
	_fonte("vento", ar, Vector3(0, 1.1, -0.3), 4.0)
	for i in [0, 2, 4][clampi(qualidade, 0, 2)]:
		var e: AudioStream = ClassDB.instantiate("ProjetinhoEco"); e.call("ouve", streams.escape, streams.cofre)
		var a := _toca(e, Vector3.ZERO, 9.0); a.top_level = true; ecos.append([a, e])
	return true


func _toca(st: AudioStream, em: Vector3, tamanho: float) -> AudioStreamPlayer3D:
	var p := AudioStreamPlayer3D.new()
	p.stream = st
	p.bus = &"Motor" if AudioServer.get_bus_index(&"Motor") >= 0 else &"Master"
	p.unit_size = tamanho; p.max_db = 2.0; p.position = em; p.attenuation_filter_cutoff_hz = 20500.0; p.panning_strength = 0.75
	add_child(p)
	return p


func _fonte(nome: String, st: AudioStream, em: Vector3, tamanho: float) -> void:
	streams[nome] = st; players[nome] = _toca(st, em, tamanho)


func start() -> void:
	for p in players.values():
		p.play()
	for e in ecos:
		e[0].play()


func stop() -> void:
	for p in players.values():
		p.stop()
	for e in ecos:
		e[0].stop()


func _exit_tree() -> void:
	espera()


## Fração do ciclo em que cada cilindro acende.
static func firing(c: Dictionary) -> PackedFloat32Array:
	var out: PackedFloat32Array = []
	for d in c.get("firing_deg", [0, 240, 480]):
		out.append(float(d) / 720.0)
	return out


## Resumo do que as peças mudam no som, para os testes compararem.
static func voice(c: Dictionary, s: Dictionary) -> Dictionary:
	var e := Acustica.escape(c, s); var a := Acustica.admissao(c, s); var k := carater(c, Acustica.motor(c), s); var o := {"banco": hash(Acustica.arquivo(c, s)) % 100000, "escape": hash(e.pecas) % 100000, "admissao": hash(a.pecas) % 100000, "isola": a.isola, "entrada": e.entrada, "folga": float(s.get("folga", 1.0)), "forro": float(s.get("forro", 1.0))}
	o.merge(k)
	return o


static func carater(c: Dictionary, m: Dictionary, s: Dictionary) -> Dictionary:
	var o: Dictionary = m.get("carater", {}).duplicate()
	var a: Dictionary = c.get("acustica", {}); var mec := float(s.get("mech", 1.0)); var sp := float(s.get("spool", 1.0))
	o.valv = o.get("valv", 0.5) * mec; o.corrente = o.get("corrente", 0.5) * mec
	if float(o.get("assobio", 0.0)) == 0.0 and sp > 1.05:      # aspirado convertido para turbo
		o.assobio = 0.5; o.sopro = 0.6
	o.assobio = o.get("assobio", 0.0) * sp; o.sopro = o.get("sopro", 0.0) * lerpf(1.0, sp, 0.7) * (1.35 if float(s.get("caixa", 1.0)) < 0.5 else 1.0)
	o.estalo = clampf(float(s.get("pops", 0.0)) + float(a.get("estalo", 0.0)), 0.0, 1.5)
	o.recirc = {"atmosfera": 0.0, "recirculada": 1.0, "nenhuma": 2.0}.get(a.get("alivio", "recirculada"), 1.0) if float(s.get("alivio", 1.0)) > 0.5 else 0.0
	return o


## Recalcula o escapamento, a admissão e o caráter do motor com as peças montadas. Volta na hora; o som troca sem estalo quando a conta acaba.
func set_parts(resolved_sound: Dictionary) -> void:
	parts = resolved_sound.duplicate()
	if streams.is_empty():
		return
	var k := carater(cfg, mot, parts)
	streams.cofre.call("parametros", k); streams.escape.call("parametros", {"estalo": k.estalo, "jato": float(k.get("jato", 1.0)) * lerpf(2.4, 1.0, clampf(float(parts.get("muffle", 1.0)), 0.0, 1.0))})
	var marca := str(hash([parts, cfg.acustica.motor]))
	if marca == _pedido:
		return
	_pedido = marca; espera()
	_tarefa = WorkerThreadPool.add_task(_prepara.bind(parts, streams.escape, streams.cofre, streams.cambio), false, "acústica do carro")


func _prepara(s: Dictionary, esc: AudioStream, cof: AudioStream, cam: AudioStream) -> void:
	var e := Acustica.escape(cfg, s); var a := Acustica.admissao(cfg, s); var b: Dictionary = mot.bloco; var cur := Acustica.curva(cfg, s)
	esc.call("escape", e.pecas, e.entrada, e.ponteira, e.t_entra, e.t_sai, e.reflexo)
	cof.call("admissao", a.pecas, a.boca, a.isola)
	cof.call("bloco", int(b.semente), b.comprimento, b.aluminio, float(b.ganho) * GANHO_BLOCO)
	for x in [esc, cof, cam]:
		x.call("cabine", cur)
	var d := Acustica.banco(Acustica.arquivo(cfg, s))
	if d:
		esc.call("divide_banco", d); cof.call("divide_banco", d)
	else:
		push_error("Projetinho Som: falta o banco " + Acustica.arquivo(cfg, s))


const GANHO_BLOCO := 1.0e-5


## Só para quem precisa do som pronto agora (testes e saída da cena).
func espera() -> void:
	if _tarefa >= 0:
		WorkerThreadPool.wait_for_task_completion(_tarefa); _tarefa = -1


## Liga e desliga uma camada (Automotive Audio Studio).
func camada(nome: String, volume: float) -> void:
	var c: Array = CAMADAS[nome]
	for k: String in (RODAS if c[0] == "rodas" else [c[0]]):
		if streams.has(k):
			streams[k].call("camada", c[1], volume)


## Estado instantâneo do motor.
static func frame(sim: VehicleSim, _snd: Dictionary) -> Dictionary:
	var e := sim.engine
	var carga := clampf(e.t_ind / (e.disp * 200000.0), 0.0, 1.6) if e.running else 0.0
	return {
		"rpm": e.rpm(), "fogo": 1.0 if e.running and (e.mdot_fuel > 1.0e-7 or e.limiter) else 0.0, "map": clampf(e.map / 101325.0 * (clampf(1.2 / e.lambda, 0.0, 1.0) if e.diesel else 1.0), 0.12, 3.5), "pedal": e.throttle, "carga": carga,
		"falha": clampf(e.misfire, 0.0, 1.0), "corte": 1.0 if e.limiter else 0.0, "pino": clampf(e.knock * 3.0, 0.0, 1.0), "turbo_w": e.turbo_w, "alivio": clampf(e.blowoff, 0.0, 1.0), "wastegate": clampf(e.wastegate, 0.0, 1.0) * carga,
		"partida": 1.0 if e.starter and not e.running else 0.0, "frio": clampf(1.0 - (e.oil - 293.0) / 60.0, 0.0, 1.0), "ventoinha": 1.0 if e.fan else 0.0, "vel": sim.roller_v if sim.on_dyno else sim.speed_ms(), "re": 1.0 if sim.gearbox.gear < 0 else 0.0,
	}


## desgaste: 0 novo, 1 no fim. Chaves usadas: rods, pistons.
func update(sim: VehicleSim, desgaste: Variant = 0.0) -> void:
	if streams.is_empty():
		return
	var agora := Time.get_ticks_usec()
	if agora - _t_ant < cadencia:
		return
	var dt := clampf((agora - _t_ant) * 1.0e-6, 0.002, 0.1); _t_ant = agora
	var niv: Dictionary = cfg.acustica.niveis; var gb := sim.gearbox
	var f := frame(sim, parts)
	var bie: float = desgaste.get("rods", 0.0) if desgaste is Dictionary else float(desgaste)
	f.biela = clampf((bie - 0.45) * 2.0, 0.0, 1.0); f.pistao = clampf((float(desgaste.get("pistons", 0.0)) - 0.4) * 1.8, 0.0, 1.0) * (0.4 + 0.6 * f.frio) if desgaste is Dictionary else 0.0
	f.pistao = maxf(f.pistao, clampf((float(parts.get("folga", 1.0)) - 1.0) * 2.5, 0.0, 1.0) * f.frio * f.frio)      # pistão forjado tem folga maior: bate com o motor frio e some quando esquenta
	f.cabine = cabin; f.janela = janela; f.capo = capo
	# câmbio: automático troca com um baque leve; quanto mais carga, mais se sente
	if gb.gear != _marcha:
		_baque = clampf(0.45 + 0.6 * sim.pedal, 0.0, 1.0) if gb.kind != "cvt" else 0.0
		_marcha = gb.gear
	f.cambio = _baque
	_baque = move_toward(_baque, 0.0, 5.0 * dt)
	f.nivel = float(niv.get("escape", 1.0)); streams.escape.call("parametros", f)
	f.nivel = float(niv.get("cofre", 1.0)); streams.cofre.call("parametros", f)
	# engrenagens: o tom vem dos dentes que passam por segundo
	var tr: Dictionary = cfg.acustica.transmissao; var eixo: float = (absf(sim.w[0]) + absf(sim.w[1])) * 0.5 / TAU
	var ent := absf(sim.turbine_rpm) / 60.0 if gb.gear != 0 else 0.0
	streams.cambio.call("parametros", {"vel": f.vel, "eng_hz": ent * float(tr.entrada), "dif_hz": eixo * float(tr.final), "cvt_hz": ent * TAU * 0.045 / (float(tr.correia_mm) * 0.001) if float(tr.correia_mm) > 0.0 else 0.0, "eng_carga": clampf(sim.t_couple / 220.0, -1.0, 1.0), "re": f.re, "cabine": cabin, "janela": janela, "nivel": float(niv.get("cambio", 1.0))})
	_rodas(sim, dt, float(niv.get("rodas", 1.0)))
	streams.vento.call("parametros", {"vel": f.vel, "rolo": 1.0 if sim.on_dyno else 0.0, "dentro": cabin, "janela": janela, "chuva": chuva, "liso": _soma[0], "bloco": _soma[1], "terra": _soma[2], "cascalho": _soma[3], "nivel": float(niv.get("vento", 1.0))})


var _soma := [1.0, 0.0, 0.0, 0.0]


func _rodas(sim: VehicleSim, dt: float, nivel: float) -> void:
	_abs = 1.0 if sim.abs_active else maxf(_abs - 2.0 * dt, 0.0)
	var v := absf(sim.roller_v if sim.on_dyno else sim.speed_ms())
	var q := []; _soma = [0.0, 0.0, 0.0, 0.0]; var ka := 1.0 - exp(-dt * 26.0)
	for i in 4:
		var r := {}; var t: TireModel = sim.tires[i]; var peso := clampf(sim.fz[i] / t.fz_ref, 0.0, 2.0); var p: Array = PISO[1] if sim.on_dyno or not sim.chao else PISO.get(sim.piso[i], PISO[1])
		if sim.on_dyno and i >= 2: v = 0.0
		r.vel = v; r.carga = peso; r.liso = p[0]; r.bloco = p[1]; r.terra = p[2]; r.cascalho = p[3]; r.aspero = p[5]; r.agua = maxf(p[4], (sim.chao.agua if sim.chao and not sim.on_dyno else 0.0) * (1.0 if p[0] > 0.3 else 0.25))
		# chuva em chão de terra vira barro também no ouvido
		var enc: float = sim.chao.agua if sim.chao and not sim.on_dyno else 0.0
		r.lama = maxf(p[6], p[2] * enc * 0.8); r.terra = p[2] * (1.0 - 0.6 * enc); r.areia = p[7]; r.mato = p[8]
		if peso < 0.05:
			r.vel = 0.0                                          # roda no ar não faz barulho no chão
		# pneu: arrastando raspa, de lado canta; cada roda conta pelo peso que leva
		var des := 0.0; var lad := 0.0
		if v > 0.8 or absf(sim.kappa[i]) > 0.3:
			des = pow(clampf((absf(sim.kappa[i]) - 0.055) / 0.35, 0.0, 1.0), 0.7) * minf(peso, 1.2); lad = clampf((absf(sim.alpha[i]) - 0.085) / 0.17, 0.0, 1.0) * minf(peso, 1.2)
		_des[i] = lerpf(_des[i], des, ka); _lad[i] = lerpf(_lad[i], lad, ka); r.desliza = _des[i]; r.lado = _lad[i]
		r.temp = clampf((t.temp - 330.0) / 60.0, 0.0, 1.0) if "temp" in t else 0.0
		if _des[i] > 0.35 and sim.kappa[i] > 0.3: r.vel = maxf(v, absf(sim.w[i]) * 0.31)      # patinando parado, quem anda é a borracha
		r.freio = clampf(sim.brake, 0.0, 1.0) * (1.0 if i < 2 else 0.5); r.abs = _abs * (1.0 if i < 2 else 0.4)
		var cv := (sim.comp[i] - _comp[i]) / dt; _comp[i] = sim.comp[i]
		r.susp = absf(cv); r.bate = clampf((absf(cv) - 0.45) * 0.8, 0.0, 1.5) if not sim.on_dyno else 0.0
		r.dentro = cabin; r.janela = janela; r.rolo = 1.0 if sim.on_dyno else 0.0; r.nivel = nivel
		q.append(r)
		for k in 4: _soma[k] += p[k] * 0.25
		_soma[2] += (p[6] + p[7] + p[8]) * 0.12
	var n := 4 if streams.has("roda_rr") else 2 if streams.has("roda_fr") else 1
	for i in n:
		var r: Dictionary = q[i]
		if n < 4:                                                # menos fontes: cada uma fica com a roda que mais fala
			for j in (range(i * 2, i * 2 + 2) if n == 2 else range(4)):
				for k in ["desliza", "lado", "bate", "terra", "cascalho", "agua", "lama", "areia", "mato", "freio", "vel"]: r[k] = maxf(r[k], q[j][k])
			r.nivel = nivel * (1.35 if n == 2 else 1.8)
		streams[RODAS[i]].call("parametros", r)


## Paredes que devolvem o som do carro. lista: [ponto no mundo, metros de ida e volta, força 0 a 1, brilho em Hz]
func paredes(lista: Array) -> void:
	for i in ecos.size():
		var a: AudioStreamPlayer3D = ecos[i][0]
		if i < lista.size():
			var w: Array = lista[i]; a.global_position = w[0]; ecos[i][1].call("parede", w[1] / 343.0, w[2] * lerpf(1.0, 0.12 + 0.6 * janela, cabin), w[3])
		else:
			ecos[i][1].call("parede", 0.05, 0.0, 4000.0)
