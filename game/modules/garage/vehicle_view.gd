class_name VehicleView
extends Node3D
## Projetinho Motion/Garage — corpo 3D do veículo: peças, materiais, aberturas, luzes e rodas.
## Tudo vem do pacote (model.glb + animations.json + customization.json); nada aqui é de um carro específico.

signal clicked(action: String, node: String)

var pkg: VehiclePackage
var model: Node3D              ## nó raiz do GLB, já no referencial do jogo
var body: Node3D               ## recebe altura, mergulho, rolagem e vibração
var wheels_root: Node3D
var nodes := {}
var mats := {}
var anim := {}
var custom := {}
var open := {}                 ## nó -> 0..1 atual
var goal := {}                 ## nó -> 0..1 pedido
var wheels := []               ## [direção, giro, pinça, lado]
const CAMADA_LUZ := 8           ## camada do carro na rua: separa as luzes que são só dele das que não podem entrar nele
var lamps := []
var dois_fachos := true        ## Ultra: uma luz por farol; abaixo dele os dois desenhos viram um, no meio
var sombra_farol := false      ## facho desenhado e sombra; o Baixo fica no cone simples
var escuro := 1.0              ## 0 sol a pino, 1 noite ou túnel: a luz das lanternas só aparece no chão quando está escuro
var _farol := {}
var caixa := AABB()             ## carroceria, no referencial do modelo
var _rebate: OmniLight3D
var _atras: OmniLight3D         ## clarão da lanterna, do freio e da ré no chão
var na_rua := false             ## na rua o farol alcança longe; na oficina não pode estourar a parede
var lights := {"low": false, "high": false, "drl": false, "tail": false, "brake": false, "reverse": false, "left": false, "right": false, "dome": false, "ambient": 0.0}
var wiper_on := false
var steer := 0.0
## Só estas peças fazem sombra; o resto fica escondido atrás delas.
const CASTERS := ["body", "bumper", "hood", "tailgate", "door", "mirror", "dash", "seat", "steering", "engine_block", "kit", "wing", "tonneau"]
var _attached := {}             ## peças de pasta já montadas: "posição/id" -> [nós]
var _hidden := []               ## peças de fábrica escondidas por uma substituta
var _wiper_t := 0.0
var _root_xf := Transform3D.IDENTITY
var _base := {}
var _dome: OmniLight3D
var _plate_tris := 0
var _rim_drop := 0.0
var _raio := 0.33
var _cg := 0.0                  ## centro de gravidade atrás da origem do modelo, m
var _rim_main := "rim_face"      ## material principal do desenho de roda montado
var _rgb := false
var _lona: PecasMoles          ## capota marítima de enrolar
var _coifa: PecasMoles         ## coifa do câmbio manual, que dobra com a alavanca
var _marcha := Vector2.ZERO    ## posição da alavanca no desenho das marchas: x para a frente, y para a esquerda, de -1 a 1


func setup(p: VehiclePackage) -> bool:
	pkg = p
	anim = p.animations
	var ps: PackedScene = load(p.model_path())
	if ps == null:
		push_error("Modelo 3D não encontrado: " + p.model_path())
		return false
	body = Node3D.new()
	add_child(body)
	var inst := ps.instantiate()
	body.add_child(inst)
	model = inst.get_node("root")
	_root_xf = model.transform
	MaterialLib.apply(inst, mats)
	for n in model.find_children("*", "Node3D", true, false):
		nodes[String(n.name)] = n
		_base[String(n.name)] = n.transform
	wheels_root = Node3D.new()
	wheels_root.transform = _root_xf
	add_child(wheels_root)
	_build_wheels()
	_mede()
	_build_lights()
	_build_pickers()
	for h in anim.hinges:
		open[h] = 0.0
		goal[h] = 0.0
	for s in anim.slides:
		open[s] = 0.0
		goal[s] = 0.0
	if anim.has("tonneau") and nodes.has(anim.tonneau.node):
		_lona = PecasMoles.cria(nodes[anim.tonneau.node], anim.tonneau)
		open["tonneau"] = 0.0; goal["tonneau"] = 0.0
		_picker(anim.tonneau.node, "capota")
	if anim.has("boot") and nodes.has(anim.boot.node): _coifa = PecasMoles.cria(nodes[anim.boot.node], anim.boot)
	for m: MeshInstance3D in model.find_children("*", "MeshInstance3D", true, false):
		if not CASTERS.any(func(c): return String(m.name).begins_with(c)):
			m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	return true


## Comprimento e largura da carroceria, tirados da malha: a sombra de contato e o clarão de trás valem para qualquer carro.
func _mede() -> void:
	var c := AABB(); var tem := false
	for m: MeshInstance3D in model.find_children("*", "MeshInstance3D", true, false):
		var xf := m.transform; var q := m.get_parent()
		while q != model and q is Node3D:
			xf = q.transform * xf; q = q.get_parent()
		if String(m.name).begins_with("mirror"): continue
		var a := xf * m.get_aabb(); c = c.merge(a) if tem else a; tem = true
	caixa = c


var _esm: PackedFloat64Array = [0, 0, 0, 0]
var _kz := 0.0
var _pneus := [[], [], [], []]


## Quanto o pneu cede com a carga. Rigidez vertical pela fórmula de Rhyne, com largura, perfil, diâmetro e 230 kPa de pressão.
func _esmaga(i: int, sim: VehicleSim, dt: float) -> float:
	var alvo := clampf(sim.fz[i] / _kz, 0.0, .05) if _kz > 0.0 else 0.0
	_esm[i] = lerpf(_esm[i], alvo, 1.0 - exp(-dt * 30.0))
	for m: MeshInstance3D in _pneus[i]: m.set_instance_shader_parameter("amassa", _esm[i])
	return _esm[i]


## Inclinação e altura que a carroceria ganha por causa dos pneus: [bico, lado, altura], em relação ao carro parado.
func _esm_corpo(sim: VehicleSim) -> Vector3:
	if sim.chao == null or sim.on_dyno or _kz <= 0.0: return Vector3.ZERO
	var d := [0.0, 0.0, 0.0, 0.0]
	for i in 4: d[i] = _esm[i] - sim.tires[i].fz_ref / _kz
	return Vector3(-(d[0] + d[1] - d[2] - d[3]) * .5 / (sim.px[0] - sim.px[2]), -(d[0] + d[2] - d[1] - d[3]) * .5 / (sim.py[0] - sim.py[1]), -(d[0] + d[1] + d[2] + d[3]) * .25)


## Diz ao chão onde o carro está, para a sombra de contato embaixo dele e nos pneus.
func pisa(no_ar: float) -> void:
	var w: Dictionary = anim.wheels; var meio := caixa.get_center()
	var o := global_transform * (_root_xf * Vector3(meio.x, 0.0, 0.0)); var f := -(global_transform.basis * (_root_xf.basis * Vector3.RIGHT)); var h := Vector2(f.x, f.z).normalized()
	RenderingServer.global_shader_parameter_set("carro_pos", Vector4(o.x, o.y, o.z, clampf(1.0 - no_ar * 6.0, 0.0, 1.0)))
	RenderingServer.global_shader_parameter_set("carro_cima", global_transform.basis.y.normalized())
	RenderingServer.global_shader_parameter_set("carro_eixo", Vector4(h.x, h.y, caixa.size.x * .5, minf(caixa.size.z * .5, float(w.half_track) + .16)))
	RenderingServer.global_shader_parameter_set("carro_rodas", Vector4(meio.x - float(w.front_x), meio.x - float(w.rear_x), w.half_track, .20))


func to_model(p: Array) -> Vector3:
	return _root_xf * Vector3(p[0], p[1], p[2])


func _build_wheels() -> void:
	var w: Dictionary = anim.wheels
	for i in 4:                                     # 0 DE, 1 DD, 2 TE, 3 TD
		var left := i % 2 == 0
		var st := Node3D.new()
		st.position = Vector3(w.front_x if i < 2 else w.rear_x, w.height, w.half_track * (1.0 if left else -1.0))
		var side := Node3D.new()
		side.rotation.y = PI if left else 0.0
		var spin := Node3D.new()
		var fixed := Node3D.new()
		wheels_root.add_child(st)
		st.add_child(side)
		side.add_child(spin)
		side.add_child(fixed)
		fixed.rotation.z = PI if left else 0.0      # pinça sempre atrás do eixo, nos dois lados
		wheels.append([st, spin, fixed, -1.0 if left else 1.0])


func _wheel_part(key: String) -> MeshInstance3D:
	var src: MeshInstance3D = nodes[key]
	var m := MeshInstance3D.new()
	m.mesh = src.mesh
	for i in m.mesh.get_surface_count():
		m.set_surface_override_material(i, src.get_surface_override_material(i))
	return m


func _tire(t: Dictionary, tala: float) -> Node3D:
	return TireMesh.node(t.width, t.aspect, t.rim, tala, PartLibrary.find("tires", t.line), _mat("rubber"))


func _rim(design: Dictionary, size: Dictionary) -> Node3D:
	var n: Node3D = PartLibrary.rim_scene(design, size).instantiate()
	MaterialLib.apply(n, mats)
	var out := Node3D.new()
	for m: MeshInstance3D in n.find_children("*", "MeshInstance3D", true, false):
		m.get_parent().remove_child(m)
		m.owner = null
		m.transform = Transform3D.IDENTITY
		out.add_child(m)
	n.free()
	return out


func _mat(key: String) -> Material:
	if not mats.has(key):
		mats[key] = MaterialLib.make(key)
	return mats[key]


## Monta no carro os bancos, volantes e kits escolhidos. Ponto de montagem = nome de um nó do carro.
func _apply_extras() -> void:
	for h: MeshInstance3D in _hidden:
		h.layers = 2
	_hidden.clear()
	for key in pkg.extras:
		var p: Dictionary = pkg.extras[key]
		var on: bool = str(custom.get(p.slot, "")) == p.id
		if on and not _attached.has(key):
			_attached[key] = _mount(p)
		for n in _attached.get(key, []):
			n.visible = on
		if on and p.get("replace", false):
			for m in p.mount.values():
				if nodes.has(m) and nodes[m] is MeshInstance3D:
					nodes[m].layers = 0
					_hidden.append(nodes[m])


func _mount(p: Dictionary) -> Array:
	var out := []
	var inst: Node3D = PartLibrary.mesh_scene(p).instantiate()
	MaterialLib.apply(inst, mats)
	var root: Node3D = inst.get_node("root")
	for name_ in p.mount:
		var m: MeshInstance3D = inst.find_child(name_, true, false)
		var to: Node3D = nodes.get(p.mount[name_])
		if m == null or to == null:
			push_error("%s: montagem impossível de %s em %s" % [p.dir, name_, p.mount[name_]])
			continue
		var xf := m.transform                          # posição em relação ao carro
		var q := m.get_parent()
		while q != root and q is Node3D:
			xf = q.transform * xf
			q = q.get_parent()
		m.get_parent().remove_child(m)
		m.owner = null
		m.layers = 2
		to.add_child(m)
		if p.kind == "kits":
			var base := Transform3D.IDENTITY
			var a: Node = to
			while a != model:
				base = _base[String(a.name)] * base
				a = a.get_parent()
			m.transform = base.affine_inverse() * xf
		else:
			m.transform = Transform3D.IDENTITY          # peças universais usam o ponto de montagem do carro
		nodes[name_] = m
		_base[name_] = m.transform
		out.append(m)
	inst.free()
	return out


## Mostra as peças do conjunto de preparação instalado.
func set_build(build: Dictionary, resolved: Dictionary) -> void:
	var v: Dictionary = resolved.visual
	var vis := func(prefix: String, names: Array, chosen: String) -> void:
		for n in names:
			if nodes.has(prefix + n):
				nodes[prefix + n].visible = n == chosen
	vis.call("exhaust_", ["stock", "dual", "quad"], v.get("exhaust", "stock"))
	vis.call("intake_", ["stock", "cold"], v.get("intake", "stock"))
	vis.call("turbo_", ["stock", "hybrid", "big"], build.turbo.trim_prefix("turbo_"))
	vis.call("downpipe_", ["stock", "sport"], "stock" if build.downpipe == "dp_stock" else "sport")
	vis.call("radiator_", ["stock", "sport"], "stock" if build.radiator == "rad_stock" else "sport")
	vis.call("opt_ic_", ["front", "front_big"], v.get("intercooler", ""))
	var t: Dictionary = PartsCatalog.part(build.tires).get("provides", {})
	var wp: Dictionary = PartsCatalog.part(build.wheels).get("provides", {})
	var design := PartLibrary.find("wheels", v.get("rim", "original"))
	var br: String = v.get("brakes", "stock")
	for n in nodes:
		if n.begins_with("disc_") or n.begins_with("caliper_"):
			nodes[n].visible = false
	for i in 4:
		for c in wheels[i][1].get_children() + wheels[i][2].get_children():
			c.queue_free()
		for n: Node3D in [_tire(t, wp.width), _rim(design, wp)]:
			n.position.z = -resolved.chassis.get("wheel_shift", 0.0)      # a roda encosta no cubo; o offset diz quanto ela sai
			wheels[i][1].add_child(n)
			if n.has_meta("pneu"):
				_pneus[i] = n.get_children()
				for m: MeshInstance3D in _pneus[i]: m.set_instance_shader_parameter("alto", float(resolved.tire.rim_in) * .0127 + float(resolved.tire.width_mm) * float(resolved.tire.aspect) * 1e-5)
		wheels[i][1].add_child(_wheel_part("disc_" + (br if i < 2 else "rear")))
		wheels[i][2].add_child(_wheel_part("caliper_" + (br if i < 2 else "rear")))
	_rim_main = design.get("main", "rim_face")
	_rim_color()
	_rim_drop = resolved.chassis.get("ride_drop", 0.0)
	var r: float = resolved.tire.rim_in * 0.0127 + resolved.tire.width_mm * resolved.tire.aspect * 1e-5
	_raio = r
	var tw: float = resolved.tire.width_mm; _kz = (.00028 * 230.0 * sqrt((1.03 - .004 * float(resolved.tire.aspect)) * tw * r * 2000.0) + 3.45) * 9810.0
	_cg = to_model([anim.wheels.front_x, 0, 0]).z + resolved.chassis.wheelbase * (1.0 - resolved.chassis.front_fraction)
	for i in 4:
		wheels[i][0].position.y = r
	if t.is_empty():
		push_error("Pneu sem medidas no catálogo: " + build.tires)


## "De fábrica" mantém o acabamento do desenho; qualquer outra cor pinta a parte principal da roda.
	_suja_rodas()


func _rim_color() -> void:
	if custom.is_empty():
		return
	for k: String in ["rim_face", "rim_satin", "rim_silver", "rim_matte", "rim_black", "rim_chrome"]:
		if not mats.has(k) and k != _rim_main:
			continue
		var m := _mat(k)
		if not m.has_meta("cor"):
			m.set_meta("cor", m.get("shader_parameter/albedo_color") if m is ShaderMaterial else m.albedo_color)
		var c: Color = m.get_meta("cor") if k != _rim_main or str(custom.rim_color) == "original" else opt_color("rim_color")
		if m is ShaderMaterial:
			m.set_shader_parameter("albedo_color", c)
		else:
			m.albedo_color = c


func opt_color(key: String, idx := 1) -> Color:
	var v: Variant = custom[key]
	if v is String and v.begins_with("#"):        # cor livre escolhida pelo jogador
		return Color(v).lightened(0.35) if idx > 1 else Color(v)
	return Color(pkg.customization.options[key].values[v][idx])


## Aplica pintura, acabamentos e acessórios.
func set_custom(c: Dictionary) -> void:
	custom = pkg.customization.defaults.duplicate()
	for k in c:
		if custom.has(k):
			custom[k] = c[k]
	for k in custom:
		var o: Dictionary = pkg.customization.options.get(k, {})
		if o.get("type", "") == "color" and custom[k] is String and Color.html_is_valid(custom[k]) and custom[k].begins_with("#"):
			continue
		if o.has("values") and not o.values.has(custom[k]):
			custom[k] = pkg.customization.defaults[k]
	_apply_extras()
	var p: ShaderMaterial = _mat("paint")
	_paint(p, opt_color("paint"), opt_color("paint", 2), custom.finish)
	p.set_shader_parameter("stripe", 0.0 if custom.stripe == "nenhuma" else 1.0)
	p.set_shader_parameter("stripe_col", opt_color("stripe"))
	for n: MeshInstance3D in model.find_children("*", "MeshInstance3D", true, false):
		for i in n.mesh.get_surface_count():
			if n.get_surface_override_material(i) == p:
				n.set_meta("own_paint", true)     # flocos e faixas seguem a posição no carro
	_paint_pieces(p)
	var roof: Material = _mat("roof_paint")
	if custom.roof == "carroceria":
		roof = p
	elif custom.roof == "carbono":
		if not mats.has("roof_carbon"):
			mats.roof_carbon = MaterialLib.make("paint")
		_paint(mats.roof_carbon, Color("0c0c0e"), Color("303034"), "env_carbono")
		roof = mats.roof_carbon
	_swap("body", "roof_paint", roof)
	_mat("jamb").albedo_color = opt_color("paint").darkened(0.25)
	_rim_color()
	_mat("caliper").albedo_color = opt_color("caliper")
	var a: float = pkg.customization.options.tint.values[custom.tint][1]
	_mat("glass_side").albedo_color.a = a
	var fabrica: bool = custom.headlight == pkg.customization.defaults.headlight          # de fábrica, a cor é a da lâmpada daquela versão
	var lampada := Farois.cor(_farol.k) if fabrica else opt_color("headlight")
	mats.light_low.emission = lampada; mats.light_high.emission = lampada
	mats.light_drl.emission = Farois.cor(5800.0) if fabrica else lampada
	for l in lamps:
		l.light_color = lampada
	_mat("lens_red").albedo_color = {"original": Color(.13, .006, .010, .78), "fume": Color(.03, .008, .01, .84), "clara": Color(.75, .55, .55, .22)}[custom.taillight]
	if nodes.has("opt_subwoofer"): nodes.opt_subwoofer.visible = int(custom.subwoofer) == 1
	_mat("rail").albedo_color.a = 1.0
	_hide_surface("body", "rail", int(custom.get("racks", 0)) == 0)
	_mat("leather").set_shader_parameter("col", opt_color("leather"))
	_mat("leather").set_shader_parameter("col2", opt_color("leather").darkened(0.25))
	_mat("leather_accent").set_shader_parameter("col", opt_color("accent"))
	_mat("leather_accent").set_shader_parameter("col2", opt_color("accent").darkened(0.2))
	_mat("dash_soft").set_shader_parameter("col", opt_color("dash"))
	_mat("dash_soft").set_shader_parameter("col2", opt_color("dash").darkened(0.25))
	_mat("stitch").albedo_color = opt_color("stitch")
	_rgb = custom.ambient == "rgb"
	_mat("ambient").emission = opt_color("ambient")


func _paint(m: ShaderMaterial, base: Color, pearl: Color, finish: String) -> void:
	#            metal, rugos., verniz, flocos, pérola, trama
	var f: Array = {"solido": [0.0, .40, 1.0, 0.0, 0.0, 0.0], "metalico": [.55, .32, 1.0, .65, .15, 0.0], "perolizado": [.35, .30, 1.0, .55, .85, 0.0], "fosco": [.15, .62, 0.0, 0.0, 0.0, 0.0], "acetinado": [.35, .42, .15, .2, .1, 0.0],
		"env_fosco": [0.0, .72, 0.0, 0.0, 0.0, 0.0], "env_carbono": [.2, .38, .9, 0.0, 0.0, 1.0], "env_cromo": [1.0, .06, 0.0, 0.0, .2, 0.0]}[finish]
	var keys := ["metal", "rough", "coat", "flake", "pearl_amt", "wrap_tex"]
	for i in 6:
		m.set_shader_parameter(keys[i], f[i])
	m.set_shader_parameter("base", base.lightened(0.35) if finish == "env_cromo" else (base.darkened(0.55) if finish == "env_carbono" and base.get_luminance() > .05 else base))
	m.set_shader_parameter("pearl", pearl)


## O que se suja além da pintura. A camada só é desenhada enquanto houver sujeira.
const SUJA := ["chrome", "trim_silver", "clad", "black", "gloss_black", "jamb", "skid", "roof_paint", "glass_side", "lens_clear", "lens_red", "lamp_dark", "plate", "rim_face", "rim_pocket", "rim_satin", "rim_barrel", "rim_cap", "rim_silver", "rim_chrome", "rim_matte", "rim_black"]
const JATO := preload("res://modules/render/sujeira/jato.png")
const CASCA := preload("res://modules/render/sujeira/casca.png")
const SELETOR := {"sel_p": Gearbox.Sel.P, "sel_r": Gearbox.Sel.R, "sel_n": Gearbox.Sel.N, "sel_d": Gearbox.Sel.D, "sel_s": Gearbox.Sel.M}      ## letras acesas no console, em quem tem
const FORA := ["body", "bumper", "hood", "tailgate", "door", "window", "mirror", "kit", "wing", "tonneau"]
var _camada: ShaderMaterial
var _camada_vidro: ShaderMaterial
var _barro := [0.0, 0.0, 0.0, 0.0]


func _suja(sujeira: float, e: Dictionary) -> void:
	var b: Array = e.get("barro", [0.0, 0.0, 0.0, 0.0]); var c: Array = e.get("barro_cor", [.16, .08, .045])
	_barro = b
	if _camada == null:
		_camada = ShaderMaterial.new(); _camada.shader = preload("res://modules/render/sujeira.gdshader"); _camada_vidro = _camada.duplicate(); _camada_vidro.set_shader_parameter("forca", .55); _camada_vidro.set_shader_parameter("vidro", true)
		for n: MeshInstance3D in model.find_children("*", "MeshInstance3D", true, false):
			var o := Vector3.ZERO; var q: Node = n
			while q != model and q is Node3D:
				o += _base.get(String(q.name), Transform3D.IDENTITY).origin; q = q.get_parent()
			n.set_instance_shader_parameter("origem", o)
			if FORA.any(func(c): return String(n.name).begins_with(c)): n.set_instance_shader_parameter("roda", 0.0)
			elif String(n.name) == "structure": n.set_instance_shader_parameter("roda", -.5)          # só a caixa de roda; o resto da estrutura é cabine
	var w: Dictionary = anim.wheels
	var alvo := [_camada, _camada_vidro, _mat("rubber")]
	for k in mats:
		if mats[k] is ShaderMaterial and (k == "paint" or k == "roof_carbon" or String(k).begins_with("paint@")): alvo.append(mats[k])
	for m: ShaderMaterial in alvo:
		m.set_shader_parameter("jato", JATO); m.set_shader_parameter("casca", CASCA); m.set_shader_parameter("dirt", sujeira); m.set_shader_parameter("barro", Vector4(b[0], b[1], b[2], b[3])); m.set_shader_parameter("barro_cor", Vector3(c[0], c[1], c[2]))
		m.set_shader_parameter("sorte", float(e.get("barro_sorte", 0.0))); m.set_shader_parameter("umido", float(e.get("umido", 0.0))); m.set_shader_parameter("eixos", Vector4(w.front_x, w.rear_x, w.height, w.half_track))
	_tem_sujeira = sujeira > .03 or float(b.max()) > .03
	_suja_rodas()


var _tem_sujeira := false
func _suja_rodas() -> void:
	for k in SUJA:
		if mats.has(k): mats[k].next_pass = (_camada_vidro if String(k).begins_with("glass") else _camada) if _tem_sujeira else null
	for i in wheels.size():
		for m: MeshInstance3D in wheels[i][1].find_children("*", "MeshInstance3D", true, false):
			m.set_instance_shader_parameter("eh_roda", 1.0); m.set_instance_shader_parameter("roda", float(_barro[i]))


## Lataria: amassados [[x, y, z, dx, dy, dz, fundo]...] em coordenadas do carro; sujeira de 0 a 1; e o barro de cada roda (estado do carro).
func set_lataria(lista: Array, sujeira: float, estado := {}) -> void:
	_suja(sujeira, estado)
	var inv := model.transform.affine_inverse()
	var a := []; var e := []
	for d in lista.slice(-6):
		var c := inv * Vector3(d[0], d[1], d[2]); a.append(Vector4(c.x, c.y, c.z, d[6])); e.append((inv.basis * Vector3(d[3], d[4], d[5])).normalized())
	for k in mats:
		var m: Variant = mats[k]
		if m is ShaderMaterial and (k == "paint" or k == "roof_carbon" or String(k).begins_with("paint@")):
			m.set_shader_parameter("amassos", a.size())
			if not a.is_empty():
				m.set_shader_parameter("amasso", a); m.set_shader_parameter("empurra", e)


## Portas têm pivô próprio; cada uma recebe uma cópia da pintura com a origem corrigida.
func _paint_pieces(p: ShaderMaterial) -> void:
	for n: MeshInstance3D in model.find_children("*", "MeshInstance3D", true, false):
		if not n.has_meta("own_paint"):
			continue
		var key := "paint@" + String(n.name)
		if not mats.has(key):
			mats[key] = p.duplicate()
		var q: ShaderMaterial = mats[key]
		for u in ["base", "pearl", "metal", "rough", "coat", "flake", "pearl_amt", "wrap_tex", "stripe", "stripe_col", "dirt", "barro", "barro_cor", "umido", "eixos", "sorte", "amassos", "amasso", "empurra"]:
			q.set_shader_parameter(u, p.get_shader_parameter(u))
		var o: Vector3 = _base[String(n.name)].origin
		var par := n.get_parent()
		if _base.has(String(par.name)) and par != model:
			o += _base[String(par.name)].origin
		q.set_shader_parameter("origin", o)
		_swap(String(n.name), "paint", q)


func _swap(node: String, mat_name: String, m: Material) -> void:
	var n: MeshInstance3D = nodes[node]
	for i in n.mesh.get_surface_count():
		if n.mesh.surface_get_material(i).resource_name == mat_name:
			n.set_surface_override_material(i, m)


func _hide_surface(node: String, mat_name: String, hide: bool) -> void:
	if not mats.has("hidden"):
		var h := ShaderMaterial.new()
		h.shader = Shader.new()
		h.shader.code = "shader_type spatial; render_mode unshaded, shadows_disabled; void vertex(){ POSITION = vec4(2.0, 2.0, 2.0, 1.0); }"
		mats.hidden = h
	_swap(node, mat_name, mats.hidden if hide else mats[mat_name])


func _build_lights() -> void:
	_farol = Farois.ficha(pkg.id)
	var at: Array = anim.lamps
	for s in [1.0, -1.0]:
		var l := SpotLight3D.new()
		l.position = Vector3(at[0], at[1], at[2] * s)
		l.rotation = Vector3(deg_to_rad(-4.0), PI / 2, 0)
		l.spot_range = 22.0
		l.spot_angle = 38.0
		l.spot_angle_attenuation = 1.6
		l.light_energy = 0.0
		l.visible = false
		l.shadow_enabled = false
		l.shadow_caster_mask = 1                        # a própria lataria não tapa o farol
		l.light_cull_mask = 1; l.light_size = 0.0; l.shadow_bias = .05; l.shadow_normal_bias = 1.0; l.shadow_blur = .6
		l.distance_fade_enabled = false
		l.light_color = Farois.cor(_farol.k)
		model.add_child(l)
		lamps.append(l)
	_atras = OmniLight3D.new()
	_atras.position = Vector3(caixa.end.x + 0.30, 0.62, 0.0)          # no modelo a frente é x = 0 e a traseira é o fim da caixa
	_atras.omni_range = 7.0; _atras.omni_attenuation = 1.4; _atras.visible = false; _atras.light_cull_mask = 1          # clareia o chão, não vaza para dentro da cabine
	model.add_child(_atras)
	_rebate = OmniLight3D.new()                       # luz do farol que bate no asfalto e volta na frente do carro
	_rebate.position = Vector3(-1.1, 0.12, 0.0)
	_rebate.omni_range = 3.4; _rebate.omni_attenuation = 1.0; _rebate.light_specular = 0.25; _rebate.visible = false; _rebate.light_cull_mask = CAMADA_LUZ
	model.add_child(_rebate)
	_dome = OmniLight3D.new()
	_dome.position = Vector3(anim.dome[0], anim.dome[1], anim.dome[2])
	_dome.omni_range = 1.9
	_dome.light_color = Color("ffdfb0")
	_dome.light_energy = 0.9
	_dome.visible = false
	model.add_child(_dome)
	for i in 2:
		var m := "mirror_l" if i == 0 else "mirror_r"
		var b: ShaderMaterial = mats.light_turn.duplicate()
		b.set_shader_parameter("side_only", 1.0 if i == 0 else -1.0)
		mats["turn_" + m] = b
		_swap(m, "light_turn", b)


func apply_lights() -> void:
	_mat("light_low").emission_energy_multiplier = float(_farol.lente) if lights.low else 0.0
	_mat("light_high").emission_energy_multiplier = float(_farol.lente) if lights.high else 0.0
	_mat("light_drl").emission_energy_multiplier = 6.0 if lights.drl or lights.low else 0.0
	_mat("light_tail").emission_energy_multiplier = 3.2 if lights.tail or lights.low else 0.0
	_mat("light_brake").emission_energy_multiplier = 9.0 if lights.brake else 0.0
	_mat("light_reverse").emission_energy_multiplier = 5.0 if lights.reverse else 0.0
	_mat("light_dome").emission_energy_multiplier = 4.0 if lights.dome else 0.0
	_mat("ambient").emission_energy_multiplier = 2.2 * lights.ambient
	for k in ["icon", "icon_green", "icon_red"]:                       # símbolos das teclas acendem junto com as lanternas
		_mat(k).emission_energy_multiplier = 1.6 if lights.low or lights.tail else 0.35
	for k in ["light_turn", "turn_mirror_l", "turn_mirror_r"]:
		mats[k].set_shader_parameter("left", 1.0 if lights.left else 0.0)
		mats[k].set_shader_parameter("right", 1.0 if lights.right else 0.0)
	for l in lamps:
		var unico := sombra_farol and not dois_fachos and na_rua
		l.visible = (lights.low or lights.high) and (not unico or l == lamps[0])
		l.position.z = 0.0 if unico else float(anim.lamps[2]) * (1.0 if l == lamps[0] else -1.0)
		if na_rua:
			if sombra_farol:                                   # o desenho do facho só sai com a sombra ligada: exigência da engine
				l.spot_range = 230.0 if lights.high else 95.0
				l.spot_angle = Farois.ABERTURA; l.spot_angle_attenuation = .35; l.spot_attenuation = .55
				l.rotation.x = 0.0
				l.light_projector = Farois.desenho(_farol, lights.high)
				l.light_energy = (62.0 if dois_fachos else 118.0) * float(_farol.forca) * (float(_farol.alto) * 1.5 if lights.high else 1.0)
			else:
				l.spot_range = 130.0 if lights.high else 62.0
				l.spot_angle = 26.0 if lights.high else 36.0; l.spot_angle_attenuation = 1.6; l.spot_attenuation = 0.7
				l.rotation.x = deg_to_rad(-1.2 if lights.high else -4.2)
				l.light_projector = null
				l.light_energy = (44.0 if lights.high else 32.0) * float(_farol.forca) * .75
			l.shadow_enabled = sombra_farol
		else:
			l.light_energy = 14.0 if lights.high else 7.0
	_rebate.visible = na_rua and (lights.low or lights.high) and escuro > .05
	_rebate.light_color = lamps[0].light_color; _rebate.light_energy = .55 * float(_farol.forca) * escuro
	_dome.visible = lights.dome
	var tras: bool = lights.tail or lights.low
	_atras.visible = na_rua and (tras or lights.brake or lights.reverse)
	_atras.light_color = Color(1.0, .82, .74) if lights.reverse else Color(1.0, .06, .03)
	_atras.light_energy = (1.6 if lights.reverse else 1.3 if lights.brake else 0.3) * lerpf(.10, 1.0, escuro)


# ---------- aberturas e interação
func toggle(node: String) -> void:
	set_open(node, 0.0 if goal[node] > 0.5 else 1.0)


func set_open(node: String, v: float) -> void:
	if is_equal_approx(goal[node], v):
		return
	goal[node] = v
	if node == "tonneau": App.sfx("cinto", _lona.no.global_position, self, -6.0)
	if anim.hinges.has(node) and v > 0.0:
		App.sfx(anim.hinges[node].open, nodes[node].global_position, self)


## Só as picapes têm capota marítima.
func tem_capota() -> bool:
	return _lona != null


## Recolhida, a área de clicar encolhe para o rolo e deixa ver e usar o que está na caçamba.
func _picker_lona() -> void:
	for c in _lona.no.get_children():
		if c is StaticBody3D:
			var q: CollisionShape3D = c.get_child(0); var b := _lona.no.mesh.get_aabb().grow(0.012)
			(q.shape as BoxShape3D).size = b.size; q.position = b.get_center()


func is_moving_window() -> bool:
	for s in anim.slides:
		if absf(open[s] - goal[s]) > 0.001:
			return true
	return false


## Posições das fontes de som, no espaço do modelo.
func pontos_som() -> Dictionary:
	var w: Dictionary = anim.wheels; var r := []
	for x in [w.front_x, w.rear_x]:
		for l in [1.0, -1.0]: r.append(to_model([x, w.height * 0.5, w.half_track * l]))
	return {"exhaust": to_model(anim.exhaust), "bay": to_model(anim.engine), "rodas": r}


## Quanto entra de ar e som por cima do vidro: um vidro no fim do curso já vale quase tudo.
## Carga na caçamba muda o centro de gravidade: o desenho continua no mesmo lugar.
func recentra(sim: VehicleSim) -> void:
	_cg = to_model([anim.wheels.front_x, 0, 0]).z + sim.px[0]


func janela_som() -> float:
	var s := 0.0
	for h in ["window_fl", "window_fr", "window_rl", "window_rr"]: s += float(open.get(h, 0.0)) * 0.75
	for h in ["door_fl", "door_fr", "door_rl", "door_rr", "tailgate"]:
		if h != "tailgate" or not pkg.physics.has("cacamba"): s += float(open.get(h, 0.0))          # a tampa da caçamba não abre a cabine
	return clampf(s, 0.0, 1.0)


func any_open() -> float:
	var m := 0.0
	for h in ["door_fl", "door_fr", "door_rl", "door_rr", "tailgate", "window_fl", "window_fr", "window_rl", "window_rr"]:
		if h == "tailgate" and pkg.physics.has("cacamba"): continue
		m = maxf(m, open.get(h, 0.0))
	return m


func _build_pickers() -> void:
	var acts := {"door_fl": "porta", "door_fr": "porta", "door_rl": "porta", "door_rr": "porta", "hood": "abrir", "tailgate": "abrir", "start_button": "motor", "shifter": "cambio", "handbrake": "freio_mao", "steering": "buzina", "seat_fl": "sentar", "wiper_l": "limpador", "turbo_stock": "peca", "engine_block": "peca", "battery": "peca", "intake_stock": "peca", "radiator_stock": "peca"}
	if pkg.physics.engine.get("aspirated", false):
		acts.erase("turbo_stock")
		acts["intake_manifold"] = "peca"
	if not anim.hinges.has("door_rl"):          # cabine de duas portas
		acts.erase("door_rl"); acts.erase("door_rr")
	for k in acts:
		_picker(k, acts[k])
	for s in ["screen_center"]:
		if not nodes.has(s): continue          # carro sem central
		var b := _picker_box(nodes[s], AABB(Vector3(-0.02, -0.08, -0.15), Vector3(0.05, 0.16, 0.30)))
		b.set_meta("action", "multimidia")
		b.set_meta("node", s)


func _picker(node: String, action: String) -> void:
	var n: MeshInstance3D = nodes.get(node)
	if n == null:
		push_error("Peça interativa ausente no modelo: " + node)
		return
	var b := _picker_box(n, n.mesh.get_aabb().grow(0.012))
	b.set_meta("action", action)
	b.set_meta("node", node)


func _picker_box(parent: Node3D, box: AABB) -> StaticBody3D:
	var b := StaticBody3D.new()
	b.collision_layer = 2
	b.collision_mask = 0
	var c := CollisionShape3D.new()
	var s := BoxShape3D.new()
	s.size = box.size
	c.shape = s
	c.position = box.get_center()
	b.add_child(c)
	parent.add_child(b)
	return b


func screen_quad(node: String, tex: Texture2D) -> MeshInstance3D:
	var n: Node3D = nodes[node]
	var ex: Dictionary = n.get_meta("extras")
	var q := MeshInstance3D.new()
	var m := QuadMesh.new()
	m.size = Vector2(ex.size[0], ex.size[1])
	q.mesh = m
	var t := deg_to_rad(ex.tilt)
	q.basis = Basis(Vector3(0, 0, -1), Vector3(-sin(t), cos(t), 0), Vector3(cos(t), sin(t), 0))
	q.material_override = screen_material(tex)
	q.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	n.add_child(q)
	return q


static func screen_material(tex: Texture2D, energy := 1.6) -> StandardMaterial3D:
	var s := StandardMaterial3D.new()
	s.albedo_color = Color(.01, .01, .012)
	s.roughness = 0.12
	s.emission_enabled = true
	s.emission = Color.BLACK
	s.emission_texture = tex
	s.emission_operator = BaseMaterial3D.EMISSION_OP_ADD
	s.emission_energy_multiplier = energy
	return s


func _process(dt: float) -> void:
	if model == null:
		return
	for h in anim.hinges:
		var d: Dictionary = anim.hinges[h]
		if open[h] != goal[h]:
			var was: float = open[h]
			open[h] = move_toward(open[h], goal[h], dt / float(d.time))
			if open[h] == 0.0 and was > 0.0:
				App.sfx(d.close, nodes[h].global_position, self)
			var e := ease(open[h], -1.8)
			var ax := Vector3(d.axis[0], d.axis[1], d.axis[2])
			nodes[h].transform = _base[h] * Transform3D(Basis(ax, deg_to_rad(d.angle) * e), Vector3.ZERO)
	for s in anim.slides:
		if open[s] != goal[s]:
			open[s] = move_toward(open[s], goal[s], dt / float(anim.slides[s].time))
			var o: Array = anim.slides[s].offset
			nodes[s].position = _base[s].origin + Vector3(o[0], o[1], o[2]) * open[s]
			if open[s] == goal[s]: App.sfx("vidro_fim", nodes[s].global_position, self, -8.0)
	if _lona and open.tonneau != goal.tonneau:
		open.tonneau = move_toward(open.tonneau, goal.tonneau, dt / float(anim.tonneau.time))
		_lona.enrola(smoothstep(0.0, 1.0, open.tonneau))
		if open.tonneau == goal.tonneau:
			App.sfx("vidro_fim", _lona.no.global_position, self, -8.0)
			_picker_lona()
	# limpadores: terminam o ciclo antes de parar
	if wiper_on or _wiper_t > 0.0:
		var before := _wiper_t
		_wiper_t += dt / float(anim.wipers.period)
		if before == 0.0 or _wiper_t >= 1.0:
			if _wiper_t >= 1.0:
				_wiper_t = fmod(_wiper_t, 1.0) if wiper_on else 0.0
			if wiper_on:
				App.sfx("limpador", to_global(Vector3(0, 1.1, -0.9)), self, -6.0)
		var u := 0.5 - 0.5 * cos(_wiper_t * TAU)
		for w in ["wiper_l", "wiper_r"]:                # posições calculadas pelo Studio: a palheta segue a curva do vidro
			var ks: Array = anim.wipers.keys[w]
			var f := u * (ks.size() - 1)
			var i := mini(int(f), ks.size() - 2)
			var q0 := Quaternion(ks[i][0], ks[i][1], ks[i][2], ks[i][3])
			var q1 := Quaternion(ks[i + 1][0], ks[i + 1][1], ks[i + 1][2], ks[i + 1][3])
			nodes[w].transform = _base[w] * Transform3D(Basis(q0.slerp(q1, f - i)), Vector3.ZERO)
	if _rgb:
		_mat("ambient").emission = Color.from_hsv(fmod(Time.get_ticks_msec() * 0.00006, 1.0), 0.85, 1.0)


## Copia o estado da simulação para o modelo.
## Só mexe na peça se ela andou: peça parada mantém a sombra já calculada e não custa nada à placa.
static func _put(n: Node3D, x: Transform3D) -> void:
	if not n.transform.is_equal_approx(x):
		n.transform = x


static func _rot(n: Node3D, axis: int, v: float) -> void:
	if absf(n.rotation[axis] - v) > 1e-5:
		var r := n.rotation; r[axis] = v; n.rotation = r


## Posição e inclinação do carro no mundo. 'onde' é o ponto do chão já em coordenadas do jogo.
func no_mundo(sim: VehicleSim, onde: Callable) -> void:
	var a := sim.apoio()
	var q := sim.onde()
	var b := Basis(Vector3.UP, sim.yaw + sim.yaw_rate * sim._acc - PI / 2) * Basis.from_euler(Vector3(atan(a[1]), 0, -atan(a[2])))
	transform = Transform3D(b, onde.call(q.x, q.y, a[0]) - b.z * _cg)


## Regulagem de volante e banco do motorista, em metros. Vale na oficina e na rua e fica guardada por carro (App.settings.posto).
const POSTO := {"va": ["Volante: altura", -0.035, 0.035], "vp": ["Volante: profundidade", -0.025, 0.045], "ba": ["Banco: altura", -0.030, 0.050], "bf": ["Banco: frente e trás", -0.060, 0.080]}
var posto := {"va": 0.0, "vp": 0.0, "ba": 0.0, "bf": 0.0}


func poe_posto(d: Dictionary) -> void:
	for k in POSTO: posto[k] = clampf(float(d.get(k, 0.0)), POSTO[k][1], POSTO[k][2])


## Olho do motorista já com o banco regulado, no espaço do modelo.
func olho() -> Vector3:
	return Vector3(anim.eye[0] + posto.bf, anim.eye[1] + posto.ba, anim.eye[2])


var _pe := 0.0
## Alavanca do câmbio manual no desenho R 1 3 5 / 2 4: sai da marcha para o meio, anda de lado e só então entra na outra.
func _alavanca(sim: VehicleSim, dt: float) -> void:
	var g := sim.gearbox.gear
	var alvo := Vector2.ZERO if g == 0 else Vector2(1, 1) if g < 0 else Vector2(1.0 if g % 2 == 1 else -1.0, [0.4, 0.4, -0.2, -0.2, -0.8, -0.8][mini(g - 1, 5)])
	var v := dt * 15.0
	if absf(_marcha.y - alvo.y) > 0.01 and (g != 0 or _marcha.x != 0.0):
		if _marcha.x != 0.0: _marcha.x = move_toward(_marcha.x, 0.0, v)
		else: _marcha.y = move_toward(_marcha.y, alvo.y, v)
	else:
		_marcha.x = move_toward(_marcha.x, alvo.x, v)
		if g == 0: _marcha.y = move_toward(_marcha.y, 0.0, v * 0.5)
	var c: Array = anim.get("shifter", [11.0, 9.0]); var giro := Vector2(deg_to_rad(c[0]) * _marcha.x, deg_to_rad(c[1]) * _marcha.y)
	var b := Basis(Vector3.RIGHT, giro.y) * Basis(Vector3.BACK, giro.x)
	_put(nodes.shifter, _base.shifter * Transform3D(b, Vector3.ZERO))
	if _coifa: _coifa.dobra(giro)


func sync(sim: VehicleSim, dt: float, vib: float) -> void:
	var ap := sim.apoio()
	steer = move_toward(steer, sim.steer, dt * 2.2) if sim.on_dyno else sim.steer
	var ratio := deg_to_rad(sim.cfg.steering.max_wheel_deg)
	for i in 4:
		var w: Array = wheels[i]
		_rot(w[0], 1, (steer * ratio * 0.35 if sim.on_dyno else sim.esterco[i]) if i < 2 else 0.0)
		_rot(w[1], 2, fmod(sim.ang[i], TAU) * w[3])
		if sim.chao:
			w[0].position.y = _raio + ap[3 + i] - _esmaga(i, sim, dt)
	var st: Node3D = nodes.steering
	var ex: Array = nodes.steering.get_meta("extras").axis
	var col := Vector3(ex[0], ex[2], -ex[1]).normalized()          # eixo da coluna, apontado para o motorista
	var alt: float = posto.va + float(anim.get("wheel_up", 0.0))          # wheel_up: altura de fábrica, para o aro não cortar os mostradores
	var reg := Transform3D(Basis(Vector3.BACK, alt * -1.4), Vector3(-col.y, col.x, 0.0) * alt + col * posto.vp)       # a coluna gira num ponto atrás do painel: subir também deita um pouco o volante
	_put(st, Transform3D(Basis.IDENTITY, reg.origin) * _base.steering * Transform3D(reg.basis * Basis(col, steer * ratio * sim.cfg.steering.ratio * 0.6), Vector3.ZERO))
	if nodes.has("seat_fl"): _put(nodes.seat_fl, Transform3D(Basis.IDENTITY, Vector3(posto.bf, posto.ba, 0.0)) * _base.seat_fl)
	_rot(nodes.pedal_gas, 2, -0.20 * sim.pedal)
	_rot(nodes.pedal_brake, 2, -0.16 * sim.brake)
	if nodes.has("pedal_clutch"):          # quem pisa é o jogador ou, na ajuda, o jogo durante a troca
		var g := sim.gearbox; var e: float = sim.clutch_pedal if sim.pe_proprio else (sin(PI * g.shift_t) if g.shifting() else 1.0 - sim.coupling.engagement if g.gear != 0 and sim.engine.running else 0.0)
		_pe = move_toward(_pe, clampf(e, 0.0, 1.0), dt * 7.0); _rot(nodes.pedal_clutch, 2, -0.24 * _pe)
	if sim.gearbox.kind == "manual": _alavanca(sim, dt)
	else: _rot(nodes.shifter, 2, lerpf(nodes.shifter.rotation.z, {Gearbox.Sel.P: 0.20, Gearbox.Sel.R: 0.10, Gearbox.Sel.N: 0.0, Gearbox.Sel.D: -0.10, Gearbox.Sel.M: -0.10}[sim.gearbox.selector], minf(dt * 12.0, 1.0)))
	if sim.gearbox.kind != "manual": _rot(nodes.shifter, 0, lerpf(nodes.shifter.rotation.x, 0.14 if sim.gearbox.selector == Gearbox.Sel.M else 0.0, minf(dt * 12.0, 1.0)))
	if nodes.has("sel_p"):          # letra da marcha engatada acesa no console
		for q in SELETOR: nodes[q].visible = SELETOR[q] == sim.gearbox.selector
	_rot(nodes.handbrake, 2, lerpf(nodes.handbrake.rotation.z, float(anim.get("handbrake", -0.42)) if sim.handbrake else 0.0, minf(dt * 10.0, 1.0)))
	if sim.engine.fan:
		nodes.fan_l.rotate_x(dt * 26.0)
		nodes.fan_r.rotate_x(-dt * 26.0)
	# carroceria: suspensão + vibração do motor na ordem de meia volta e de ignição
	var ph := sim.engine.crank_phase
	var amp := vib * 0.0016 + (0.00022 if sim.engine.running else 0.0) * clampf(1.6 - sim.engine.rpm() / 2500.0, 0.25, 1.0)
	var lift := sin(ph * 0.5) * amp
	var drop := _rim_drop - float(custom.get("ride_m", 0.0))
	var ex_ := _esm_corpo(sim)          # o pneu que carrega mais abaixa mais: a carroceria acompanha
	_put(body, Transform3D(Basis.from_euler(Vector3(sim.pitch - ap[1] + ex_.x, 0, -(sim.roll - ap[2] + ex_.y) + sin(ph * 0.5 + 0.7) * amp * 0.9)), Vector3(0, sim.heave - ap[0] - drop + lift + ex_.z, 0)))
	# as rodas do dinamômetro ficam apoiadas nos rolos; o motor inclina com o torque
	var tq := clampf(sim.engine.t_out / float(pkg.value("engine.torque_nm")), -1.0, 1.6)
	var piv := Vector3(anim.mount[0], anim.mount[1], anim.mount[2])
	for n in ["engine_block", "gearbox", "valve_cover", "intake_manifold", "manifold", "spark_plugs", "oil", "belt_drive", "alternator", "turbo_stock", "turbo_hybrid", "turbo_big"]:
		if not nodes.has(n):
			continue
		var rt := Basis(Vector3(0, 0, 1), 0.010 * tq + sin(ph) * amp * 1.5)
		_put(nodes[n], Transform3D(rt, piv - rt * piv))
