class_name FluxoMundo
extends Node3D
## Carrega e descarrega os setores em volta do carro, olhando para onde ele vai estar. A thread principal só pendura nós prontos, com tempo contado.

const RAIOS := {"baixo": [430.0, 1100.0], "medio": [540.0, 1600.0], "alto": [640.0, 2200.0], "ultra": [800.0, 3000.0]}
const TAREFAS := 4
const ORCAMENTO_US := 1800          ## por quadro, para pendurar e soltar
var chao := Chao.new()
var regiao := {}
var nset := 40
var brilho_mat := ShaderMaterial.new()
var _brilho: MultiMeshInstance3D
var _luz_tx: ImageTexture
var desloc := Vector3.ZERO          ## o mundo anda para trás em vez de o carro ir longe demais da origem
var raio_perto := 640.0
var raio_longe := 2200.0
var perto := {}                     ## Vector2i -> dados
var longe := {}                     ## Vector2i -> nó ou null
var falhas := 0                     ## vezes em que o carro pisou num setor sem mapa fino
var medidas := {"carregados": 0, "pior_us": 0, "espera_max_ms": 0}
var _pedidos := {}                  ## chave -> id da tarefa
var _prontos := []
var _trava := Mutex.new()
var _macro := []
var _mascara: Image
var _mascara_tx: ImageTexture
var _macro_mat: ShaderMaterial
var _mar := []
var _t := 0.0
var _saindo := false
var _luzes := []
var campo := Campo.new()


func prepara(q := "alto") -> void:
	SetorDados.prepara()
	regiao = JSON.parse_string(FileAccess.get_file_as_string(SetorDados.PASTA + "regiao.json"))
	nset = int(regiao.setores)
	var m := SetorDados.le(SetorDados.PASTA + "macro.set")
	chao.macro_h = m.b.h.to_float32_array()
	chao.macro_n = int(m.n)
	chao.macro_passo = m.passo
	qualidade(q)
	_terreno_longe(m)
	add_child(campo)
	campo.prepara(self, q)


func qualidade(q: String) -> void:
	raio_perto = RAIOS[q][0]
	raio_longe = RAIOS[q][1]
	if campo.fluxo:
		campo.qualidade(q)


func para_jogo(x: float, y: float, z: float) -> Vector3:
	return Vector3(x - desloc.x, z, -y - desloc.z)


func _terreno_longe(m: Dictionary) -> void:
	_mascara = Image.create_empty(nset, nset, false, Image.FORMAT_R8)
	_mascara_tx = ImageTexture.create_from_image(_mascara)
	_macro_mat = ShaderMaterial.new()
	_macro_mat.shader = load("res://modules/world/desenho/longe.gdshader")
	var n := int(m.n)
	_macro_mat.set_shader_parameter("altura", ImageTexture.create_from_image(Image.create_from_data(n, n, false, Image.FORMAT_RF, m.b.h)))
	_macro_mat.set_shader_parameter("cor_regiao", load(SetorDados.PASTA + "texturas/regiao.png"))
	_macro_mat.set_shader_parameter("carregado", _mascara_tx)
	_macro_mat.set_shader_parameter("tamanho", nset * Chao.LADO)
	# blocos de 2 km; passam da borda da região para o horizonte não acabar num degrau
	for ty in range(-2, 7):
		for tx in range(-2, 6):
			var i := MeshInstance3D.new()
			i.mesh = SetorDados.grades[0 if absi(tx * 2 - 5) < 7 else 2]
			i.material_override = _macro_mat
			i.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			i.set_instance_shader_parameter("bloco", Vector2(tx, ty) * 2048.0)
			i.custom_aabb = AABB(Vector3(0, -30, -2048), Vector3(2048, 420, 2048))
			i.set_meta("canto", Vector2(tx, ty) * 2048.0)
			add_child(i)
			_macro.append(i)
	for q: Rect2 in [Rect2(9000, -9000, 9000, 24000), Rect2(3400, -9000, 5600, 11200)]:      # mar a leste e a enseada do sul
		var i := MeshInstance3D.new()
		var p := PlaneMesh.new(); p.size = q.size
		i.mesh = p
		i.material_override = SetorDados.mats.agua
		i.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		i.set_meta("canto", q.get_center())
		add_child(i); _mar.append(i)
	_monta_luzes()
	_reposiciona()


## Postes da região inteira: um mapa de luz para os desenhos e um ponto brilhante por luminária, num desenho só.
func _monta_luzes() -> void:
	var c := SetorDados.le(SetorDados.PASTA + "luzes.set")
	if c.is_empty():
		push_error("Falta o mapa de luzes: em studio/, python -m mundo.gerar luzes"); return
	var im := Image.create_from_data(c.n, c.n, false, Image.FORMAT_RG8, c.b.mapa)
	_luz_tx = ImageTexture.create_from_image(im)
	RenderingServer.global_shader_parameter_set("mundo_luzes", _luz_tx)
	var p: PackedFloat32Array = c.b.p.to_float32_array()
	var n: int = c.postes
	var q := QuadMesh.new(); q.size = Vector2(1, 1)
	brilho_mat.shader = load("res://modules/world/desenho/brilho.gdshader"); q.material = brilho_mat
	var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.use_colors = true; mm.mesh = q; mm.instance_count = n
	for i in n:
		mm.set_instance_transform(i, Transform3D(Basis.IDENTITY, Vector3(p[i * 4], p[i * 4 + 2], p[i * 4 + 1])))
		mm.set_instance_color(i, Color(1.0, .74, .44) if p[i * 4 + 3] < 0.5 else Color(1.0, .90, .74))
	_brilho = MultiMeshInstance3D.new(); _brilho.multimesh = mm; _brilho.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_brilho.custom_aabb = AABB(Vector3(-2000, -100, -13000), Vector3(15000, 900, 15000))
	add_child(_brilho)


func _reposiciona() -> void:
	RenderingServer.global_shader_parameter_set("mundo_origem", desloc)
	if _brilho:
		_brilho.position = -desloc
	for i in _macro + _mar:
		var c: Vector2 = i.get_meta("canto")
		i.position = para_jogo(c.x, c.y, 0.0)
	for s in perto:
		perto[s].no.position = _lugar(s)
	for s in longe:
		if longe[s]:
			longe[s].position = _lugar(s)
	campo.reposiciona()


func _lugar(s: Vector2i) -> Vector3:
	return para_jogo(s.x * Chao.LADO, s.y * Chao.LADO, 0.0)


## Mantém o carro perto da origem do desenho. Devolve true quando tudo andou.
func recentra(x: float, y: float) -> bool:
	var alvo := Vector3(roundf(x / 1024.0) * 1024.0, 0.0, roundf(-y / 1024.0) * 1024.0)
	if absf(x - desloc.x) < 1100.0 and absf(-y - desloc.z) < 1100.0:
		return false
	desloc = alvo
	_reposiciona()
	return true


static func _dist(s: Vector2i, p: Vector2) -> float:
	var a := Vector2(s) * Chao.LADO
	return Vector2(maxf(maxf(a.x - p.x, p.x - a.x - Chao.LADO), 0.0), maxf(maxf(a.y - p.y, p.y - a.y - Chao.LADO), 0.0)).length()


func atualiza(dt: float, p: Vector2, vel: Vector2) -> void:
	var t0 := Time.get_ticks_usec()
	_recebe(t0)
	_t -= dt
	if _t <= 0.0:
		_t = 0.12
		_planeja(p, vel)
		campo.atualiza(p)
	medidas.pior_us = maxi(medidas.pior_us, Time.get_ticks_usec() - t0)


func _planeja(p: Vector2, vel: Vector2) -> void:
	var futuro := p + vel * 3.5
	var quer := []
	var raio := int(ceilf(raio_longe / Chao.LADO)) + 1
	var c := chao.setor_de(p.x, p.y)
	for dy in range(-raio, raio + 1):
		for dx in range(-raio, raio + 1):
			var s := c + Vector2i(dx, dy)
			if s.x < 0 or s.y < 0 or s.x >= nset or s.y >= nset:
				continue
			var d := minf(_dist(s, p), _dist(s, futuro))
			if d < raio_perto and not perto.has(s) and not _pedidos.has(["p", s]):
				quer.append([d, "p", s])
			elif d < raio_longe and not longe.has(s) and not _pedidos.has(["l", s]):
				quer.append([d + raio_perto * 0.8, "l", s])
	quer.sort_custom(func(a, b): return a[0] < b[0])
	for q in quer:
		if _pedidos.size() >= TAREFAS:
			break
		_pede(q[1], q[2])
	for s in perto.keys():
		var d := minf(_dist(s, p), _dist(s, futuro))
		if d > raio_perto + 220.0:
			_solta(s)
		else:
			var g := _dist(s, p)
			var nivel := 0 if g < 90.0 else 1 if g < 260.0 else 2 if g < 520.0 else 3
			if perto[s].nivel != nivel:
				perto[s].nivel = nivel
				perto[s].terreno.mesh = SetorDados.grades[nivel]
	for s in longe.keys():
		if _dist(s, p) > raio_longe + 400.0:
			if longe[s]:
				longe[s].queue_free()
			longe.erase(s)


func _pede(tipo: String, s: Vector2i) -> void:
	var t0 := Time.get_ticks_msec()
	_pedidos[[tipo, s]] = WorkerThreadPool.add_task(func():
		var d := SetorDados.perto(s) if tipo == "p" else SetorDados.longe(s)
		_trava.lock()
		_prontos.append([tipo, s, d, t0])
		_trava.unlock(), false, "setor")


func _recebe(t0: int) -> void:
	while Time.get_ticks_usec() - t0 < ORCAMENTO_US:
		_trava.lock()
		var r: Variant = _prontos.pop_front()
		_trava.unlock()
		if r == null:
			return
		_pendura(r)


func _pendura(r: Array) -> void:
	var s: Vector2i = r[1]
	WorkerThreadPool.wait_for_task_completion(_pedidos[[r[0], s]])       # já terminou: só devolve o registro
	_pedidos.erase([r[0], s])
	var d: Dictionary = r[2]
	medidas.espera_max_ms = maxi(medidas.espera_max_ms, Time.get_ticks_msec() - int(r[3]))
	medidas.carregados += 1
	if r[0] == "l":
		longe[s] = d.no
		if d.no:
			d.no.position = _lugar(s)
			d.no.visible = not perto.has(s)
			add_child(d.no)
		return
	if d.is_empty():
		push_error("Setor ilegível: %s" % s)
		return
	if not d.oc[0].is_empty():
		d.no.add_child(SetorDados.oclusor(d.oc))
	d.erase("oc")
	d.nivel = 0
	perto[s] = d
	chao.setores[s] = d
	d.no.position = _lugar(s)
	add_child(d.no)
	if longe.get(s):
		longe[s].visible = false
	_marca(s, true)


func _solta(s: Vector2i) -> void:
	if perto[s].no:
		perto[s].no.queue_free()
	perto.erase(s)
	chao.setores.erase(s)
	if longe.get(s):
		longe[s].visible = true
	_marca(s, false)


func _marca(s: Vector2i, v: bool) -> void:
	_mascara.set_pixel(s.x, s.y, Color(1, 1, 1) if v else Color(0, 0, 0))
	_mascara_tx.update(_mascara)


## Usado na entrada do mundo e ao teleportar: espera só o que fica debaixo e em volta do carro.
func pronto_em(p: Vector2, raio := 120.0) -> bool:
	var c := chao.setor_de(p.x, p.y)
	for dy in range(-1, 2):
		for dx in range(-1, 2):
			var s := c + Vector2i(dx, dy)
			if s.x >= 0 and s.y >= 0 and s.x < nset and s.y < nset and _dist(s, p) < raio and not perto.has(s):
				return false
	return true


func pendentes() -> int:
	return _pedidos.size()


## Lâmpadas acesas mais próximas do ponto, em coordenadas do jogo: [distância, posição, tipo].
func lampadas(p: Vector3, raio: float, maximo: int) -> Array:
	var out := []
	for s in perto:
		var o := _lugar(s)
		if absf(o.x + 128.0 - p.x) > 128.0 + raio or absf(o.z - 128.0 - p.z) > 128.0 + raio:
			continue
		var l: PackedFloat32Array = perto[s].luz
		for i in l.size() / 4:
			var q := o + Vector3(l[i * 4], l[i * 4 + 1], l[i * 4 + 2])
			var d := q.distance_squared_to(p)
			if d < raio * raio:
				out.append([d, q, int(l[i * 4 + 3])])
	out.sort_custom(func(a, b): return a[0] < b[0])
	return out.slice(0, maximo)


func _exit_tree() -> void:
	RenderingServer.global_shader_parameter_set("mundo_luzes", null)
	for k in _pedidos:
		WorkerThreadPool.wait_for_task_completion(_pedidos[k])
	for r in _prontos:
		if r[2].get("no"):
			r[2].no.free()
	_pedidos.clear(); _prontos.clear()
