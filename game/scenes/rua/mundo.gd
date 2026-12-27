class_name Mundo
extends Rua
## Mundo aberto: a região carregada em volta do carro, os lugares e a rota.

const LUZES := [2, 3, 4, 6]            ## só clareiam o carro: rua e casas usam o mapa de luz da região
var fluxo := FluxoMundo.new()
var mapa := MapaRegiao.new()
var rota := PackedVector2Array()
var destino := {}
var lugar := {}
var _luzes: Array[OmniLight3D] = []
var _tl := 0.0
var _ts := 0.0
var _tr := 0.0
var _molhou := 0.0
var _boa := []                 ## último ponto em pista, para recolocar


func _titulo() -> String:
	return "Abrindo a região…"


func _monta_chao() -> void:
	add_child(fluxo)
	fluxo.prepara(App.settings.quality)
	mapa.abre(fluxo.regiao)
	chao = fluxo.chao
	ceu.salta(App.mundo.hora, App.mundo.clima)
	ceu.muda = App.mundo.muda
	for i in LUZES[-1]:
		var l := OmniLight3D.new(); l.light_color = Color("ffd9a0"); l.omni_range = 17.0; l.omni_attenuation = 1.1; l.light_energy = 0.0; l.shadow_enabled = false; l.light_specular = 0.6; l.visible = false; l.light_cull_mask = VehicleView.CAMADA_LUZ
		add_child(l); _luzes.append(l)


func _frente(id: String) -> Array:
	for l in mapa.lugares:
		if l.id == id:
			return mapa.na_faixa(Vector2(l.x, l.y), float(l.ang) + PI / 2)
	return mapa.na_faixa(Vector2(7060, 5080), 0.0)


func _largada() -> Array:
	return App.mundo.pos if App.mundo.pos.size() == 3 else _frente("oficina")


func para_jogo(x: float, y: float, z: float) -> Vector3:
	return fluxo.para_jogo(x, y, z)


func do_jogo(p: Vector3) -> Vector2:
	return Vector2(p.x + fluxo.desloc.x, -p.z - fluxo.desloc.z)


func _espera_chao(x: float, y: float) -> void:
	fluxo.recentra(x, y)
	var t := Time.get_ticks_msec()
	while not fluxo.pronto_em(Vector2(x, y)) and Time.get_ticks_msec() - t < 30000:
		fluxo.atualiza(0.2, Vector2(x, y), Vector2.ZERO)
		await get_tree().process_frame


func _passo(dt: float) -> void:
	var sim := s.sim
	var p := Vector2(sim.mx, sim.my)
	var vel := Vector2(sim.vx * cos(sim.yaw) - sim.vy * sin(sim.yaw), sim.vx * sin(sim.yaw) + sim.vy * cos(sim.yaw))
	fluxo.recentra(p.x, p.y)
	fluxo.atualiza(dt, p, vel)
	_tl -= dt; _ts += dt; _tr -= dt
	if _tl <= 0.0:
		_tl = 0.2
		_acende()
		_onde(p)
	if _tr <= 0.0:
		_tr = 0.25
		_segue_rota(p)
	if _ts > 10.0:
		_ts = 0.0
		_guarda()
		App.mark_dirty()
	# fim da região ou água funda: volta para a última pista boa
	var lim := fluxo.nset * Chao.LADO
	var fora := p.x < 30.0 or p.y < 30.0 or p.x > lim - 30.0 or p.y > lim - 30.0
	_molhou = _molhou + dt if sim.heave < -0.7 else 0.0
	if fora or _molhou > 1.2:
		hud.toast("Fim da região. As outras cidades vêm depois." if fora else "O carro entrou na água.", "aviso")
		_molhou = 0.0
		recoloca()


func _onde(p: Vector2) -> void:
	var q := mapa.perto(p, 40.0)
	if not q.is_empty() and q.dist < MapaRegiao.LARGURA[q.via.t] * 0.5 and s.sim.heave > -0.3 and s.sim.no_ar < 0.1:
		_boa = [p.x, p.y, s.sim.yaw]
	hud.via = q.via.n if not q.is_empty() and q.dist < MapaRegiao.LARGURA[q.via.t] * 0.5 + 6.0 else ""
	hud.cidade = mapa.cidade_em(p)
	lugar = mapa.lugar_em(p)
	var t := ""
	if not lugar.is_empty():
		if not lugar.id in App.mundo.visitados:
			App.mundo.visitados.append(lugar.id)
		var k := App.key_text("interagir")
		if not lugar.aberto:
			t = "%s: ainda fechado" % lugar.nome
		elif lugar.tipo == "posto":
			t = "%s: %s para encher o tanque" % [lugar.nome, k]
		elif lugar.tipo == "oficina":
			t = "%s: %s para entrar" % [lugar.nome, k]
	hud.dica(t)


func usa() -> void:
	if lugar.is_empty() or not lugar.aberto:
		return
	if s.speed() > 1.5:
		hud.toast("Pare o carro primeiro.", "aviso"); return
	if lugar.tipo == "posto":
		var cabe := float(s.pkg.value("fuel.tank_l", 50.0)) - s.sim.fuel_l
		if cabe < 0.5:
			hud.toast("O tanque já está cheio.", "info"); return
		s.sim.fuel_l += cabe
		App.sfx("ui_ok"); hud.toast("Tanque cheio: %s litros." % App.num(cabe, 1), "ok"); App.mark_dirty()
	elif lugar.tipo == "oficina":
		App.direto = "saude"
		sai("res://scenes/main.tscn")


func _acende() -> void:
	fluxo.brilho_mat.set_shader_parameter("neblina", ceu.env.fog_density)
	var n: int = LUZES[["baixo", "medio", "alto", "ultra"].find(App.settings.quality)] if ceu.noite > 0.05 else 0
	var l := fluxo.lampadas(car.global_position, 40.0, n) if n > 0 else []
	for i in _luzes.size():
		var tem := i < l.size()
		_luzes[i].visible = tem
		if tem:
			_luzes[i].position = l[i][1]
			_luzes[i].light_energy = 3.2 * ceu.noite * (1.0 - smoothstep(22.0, 38.0, sqrt(l[i][0])))


# ---------- rota
func marca(d: Dictionary) -> void:
	destino = d
	rota = mapa.rota(Vector2(s.sim.mx, s.sim.my), Vector2(d.x, d.y)) if not d.is_empty() else PackedVector2Array()
	if not d.is_empty() and rota.is_empty():
		hud.toast("Não achei caminho até lá.", "aviso")


func _segue_rota(p: Vector2) -> void:
	if destino.is_empty():
		return
	if p.distance_to(Vector2(destino.x, destino.y)) < 35.0:
		hud.toast("Você chegou: %s." % destino.nome, "ok")
		destino = {}; rota = PackedVector2Array(); return
	var melhor := 0
	var dm := 1.0e9
	for i in mini(rota.size() - 1, 60):
		var d := Geometry2D.get_closest_point_to_segment(p, rota[i], rota[i + 1]).distance_to(p)
		if d < dm:
			dm = d; melhor = i
	if dm > 90.0:
		marca(destino)
	elif melhor > 0:
		rota = rota.slice(melhor)


func falta_rota() -> float:
	if rota.size() < 2:
		return 0.0
	var d := Vector2(s.sim.mx, s.sim.my).distance_to(rota[1])
	for i in range(1, rota.size() - 1):
		d += rota[i].distance_to(rota[i + 1])
	return d


## Leva o carro a outro ponto. A imagem para um instante enquanto o chão chega.
func viaja(x: float, y: float, rumo: float) -> void:
	pronto = false
	s.paused = true
	hud.cortina(true)
	await get_tree().process_frame
	await _espera_chao(x, y)
	s.sim.poe(x, y, rumo)
	fluxo.recentra(x, y)
	cam.poe(cam.mode)
	s.paused = false
	pronto = true
	hud.cortina(false)


func vai_para(l: Dictionary) -> void:
	var p := mapa.na_faixa(Vector2(l.x, l.y), float(l.get("ang", 0.0)) + PI / 2)
	await viaja(p[0], p[1], p[2])


func recoloca() -> void:
	var p := mapa.na_faixa(Vector2(_boa[0], _boa[1]), _boa[2]) if not _boa.is_empty() else _frente("oficina")
	if fluxo.pronto_em(Vector2(p[0], p[1]), 60.0):
		s.sim.poe(p[0], p[1], p[2])
	else:
		viaja(p[0], p[1], p[2])


func qualidade() -> void:
	super()
	fluxo.qualidade(App.settings.quality)


func _guarda() -> void:
	App.mundo.pos = [s.sim.mx, s.sim.my, s.sim.yaw]
	App.mundo.hora = ceu.hora
	App.mundo.clima = ceu.clima
	App.mundo.muda = ceu.muda
