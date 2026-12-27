class_name TelaRodas
extends RefCounted
## Projetinho Wheel Studio: edita a ficha da roda (studio/rodas/<id>.json), mostra a prévia em 3D e publica no jogo.

const ACAB := {"rim_face": "Diamantado (torneado)", "rim_silver": "Metálico prata", "rim_satin": "Grafite acetinado", "rim_chrome": "Cromado", "rim_matte": "Preto fosco", "rim_black": "Preto brilhante", "rim_pocket": "Preto acetinado"}
const LETRAS := {"": "Lisa", "W": "Wolks", "R": "Ronda", "F": "Fiati", "J": "Jipe", "P": "Projetinho"}
const PADRAO := {"n": 5, "fase": 90.0, "aro": 17, "tala": 7.0, "et": 45, "furos": [5, 100], "cubo": 57.1, "concavidade": 0.02, "perfil": 1.6, "espessura": 0.03, "arredonda": 0.0045, "saida": 0.16, "curva": 0.0, "largura": 1.0, "chanfro": 0.0022, "face": "rim_face", "fundo": "rim_pocket", "pneu": [205, 55, "touring"], "freio": [0.28, 0.024, "liso", "flutuante"]}
var a: Control                                    ## janela do Studio
var id := ""
var f := {}
var auto := true
var _espera := 0.0
var _previa := {}


func _init(app: Control) -> void:
	a = app


func pasta() -> String:
	return a.raiz + "/studio/rodas"


func ids() -> Array:
	return Array(DirAccess.get_files_at(pasta())).filter(func(x: String) -> bool: return x.ends_with(".json")).map(func(x: String) -> String: return x.get_basename())


func tela() -> void:
	a._barra_visor()
	a.lista.add_child(a.bot("+ Nova roda", nova, true, "Começa como cópia da roda aberta"))
	for i: String in ids():
		var j: Variant = JSON.parse_string(FileAccess.get_file_as_string("%s/%s.json" % [pasta(), i]))
		var b: Button = a.bot(j.get("nome", i) if j is Dictionary else i, abre.bind(i))
		b.alignment = HORIZONTAL_ALIGNMENT_LEFT
		a.lista.add_child(b)
	if id == "" and ids().size():
		id = "original" if "original" in ids() else ids()[0]
	if id != "":
		abre(id)


func abre(i: String) -> void:
	guarda()
	var j: Variant = JSON.parse_string(FileAccess.get_file_as_string("%s/%s.json" % [pasta(), i]))
	if not j is Dictionary:
		a.aviso("A ficha %s.json está quebrada." % i, Style.RED)
		return
	id = i
	f = j
	_sujo = false
	painel()
	var g := "%s/studio/workspace/roda_%s.glb" % [a.raiz, id]
	if FileAccess.file_exists(g):
		a.abrir(g)
	else:
		previa()


func nova() -> void:
	guarda()
	var n := "roda_%d" % Time.get_unix_time_from_system()
	f = f.duplicate(true)
	f.id = n
	f.nome = "Roda nova"
	f.erase("carro")
	f.publica = {"brand": "Roda Viva", "bolt": f.get("publica", {}).get("bolt", ["5x100"]), "quality": 0.85, "life": 1.0, "level": 1, "sizes": [{"rim": f.aro, "width": f.tala, "price": 4500, "rim_mass": massa()}]}
	id = n
	_sujo = true
	guarda()
	a.ir("rodas")


var _sujo := false
func guarda() -> void:
	if not _sujo or id == "":
		return
	_sujo = false
	var arq := FileAccess.open("%s/%s.json" % [pasta(), id], FileAccess.WRITE)
	arq.store_string(JSON.stringify(f, " ", false) + "\n")


func v(k: String) -> Variant:
	return f.get(k, PADRAO[k])


func muda(k: String, x: Variant) -> void:
	f[k] = x
	_sujo = true
	_espera = 0.9


## Massa aproximada do aro em liga leve, usada quando não há medida.
func massa() -> float:
	return snappedf(0.0355 * float(v("aro")) * float(v("aro")) * (0.55 + 0.45 * float(v("tala")) / 7.0) * (float(v("espessura")) / 0.032 * 0.25 + 0.75), 0.1)


func processa(d: float) -> void:
	if _espera > 0:
		_espera -= d
		if _espera <= 0:
			guarda()
			if auto:
				previa()


func previa() -> void:
	guarda()
	if not _previa.is_empty() and _previa.estado in [Fila.ESPERA, Fila.RODA]:
		a.fila.cancelar(_previa)
	_previa = a.fila.por("Prévia da roda " + str(f.get("nome", id)), "ferramentas/roda_studio.py", PackedStringArray([id, "previa"]), false, {"tipo": "roda", "id": id})


func no_blender() -> void:
	guarda()
	var b := ""
	for p in DirAccess.get_directories_at(a.raiz + "/.tools/blender"):
		b = "%s/.tools/blender/%s/blender.exe" % [a.raiz, p]
	if not FileAccess.file_exists(b):
		a.aviso("O Blender não está em .tools/blender. Veja a tela Instalação.", Style.RED)
		return
	OS.create_process(b, ["--factory-startup", "-P", a.raiz + "/studio/blender/roda_nos.py", "--", id, "%s/studio/workspace/nos_%s.blend" % [a.raiz, id]])


func publica() -> void:
	guarda()
	a.fila.por("Publicar roda " + str(f.get("nome", id)), "ferramentas/roda_studio.py", PackedStringArray([id, "publicar"]), false, {"tipo": "roda_pronta", "id": id})


func terminou(d: Dictionary) -> void:
	if d.tipo == "roda" and a.tela == "rodas" and d.id == id:
		var g: Vector2 = a.visor.ang
		a.abrir("%s/studio/workspace/roda_%s.glb" % [a.raiz, id])
		a.visor.ang = g
		a.visor._poe_camera()
	elif d.tipo == "roda_pronta":
		a.aviso("Roda publicada em game/parts/wheels/%s." % d.id, Style.GREEN)


func _n(t: String, k: String, x0: float, x1: float, p: float, suf := "", mm := 1.0) -> void:
	a.painel.add_child(a.campo(t, a.num(float(v(k)) * mm, x0, x1, p, func(x: float) -> void: muda(k, snappedf(x / mm, 0.00001) if mm != 1.0 else x), suf)))


func _lista(t: String, k: String, i: int, itens: Dictionary) -> void:
	var l: Array = v(k)
	a.painel.add_child(a.campo(t, a.opc(itens, str(l[i]) if i < l.size() else itens.keys()[0], func(x: String) -> void: _poe(k, i, x))))


func _ln(t: String, k: String, i: int, x0: float, x1: float, p: float, suf := "", mm := 1.0) -> void:
	a.painel.add_child(a.campo(t, a.num(float(v(k)[i]) * mm, x0, x1, p, func(x: float) -> void: _poe(k, i, x / mm), suf)))


func _poe(k: String, i: int, x: Variant) -> void:
	var l: Array = (v(k) as Array).duplicate()
	while l.size() <= i:
		l.append(PADRAO[k][l.size()])
	l[i] = x
	muda(k, l)


func _sub(k: String, q: String, x: Variant) -> void:
	var d: Dictionary = f.get(k, {}).duplicate()
	d[q] = x
	muda(k, d)


func _tit(t: String) -> void:
	a.painel.add_child(a._vao(4))
	a.painel.add_child(a.rot(t, 18, Style.TXT, 600))


func painel() -> void:
	var p: VBoxContainer = a.painel
	a.limpa(p)
	p.add_child(a.rot(f.get("nome", id), 22, Style.TXT, 600))
	p.add_child(a.campo("Nome", a.texto(f.get("nome", ""), func(s: String) -> void: muda("nome", s))))
	p.add_child(a.campo("Descrição", a.texto(f.get("desc", ""), func(s: String) -> void: muda("desc", s))))
	var h := HFlowContainer.new()
	h.add_child(a.bot("Publicar no jogo", publica, true, "Gera cada medida da ficha, reduz, importa e valida"))
	h.add_child(a.bot("Ver prévia", previa))
	h.add_child(a.bot("Abrir no Blender", no_blender, false, "Mesma roda em Geometry Nodes, com controles ao vivo. O texto salvar_ficha.py devolve as mudanças para cá"))
	h.add_child(a.chave("Automática", auto, func(on: bool) -> void: auto = on))
	p.add_child(h)
	_tit("Medidas")
	_n("Aro", "aro", 13, 24, 1, "pol")
	_n("Tala", "tala", 4, 13, 0.5, "pol")
	_n("Offset (ET)", "et", -40, 65, 1, "mm")
	_ln("Parafusos", "furos", 0, 3, 6, 1)
	_ln("Furação", "furos", 1, 90, 150, 0.1, "mm")
	_n("Furo do cubo", "cubo", 50, 110, 0.1, "mm")
	_tit("Raios")
	_n("Repetições", "n", 3, 20, 1)
	_n("Curvatura", "curva", -60, 60, 1, "graus")
	_n("Largura", "largura", 0.4, 2.2, 0.05, "×")
	_n("Espessura", "espessura", 12, 60, 0.5, "mm", 1000)
	_n("Concavidade", "concavidade", -10, 75, 1, "mm", 1000)
	_n("Curva da face", "perfil", 0.5, 5, 0.1)
	_n("Canto", "arredonda", 1, 12, 0.5, "mm", 1000)
	var i := 0
	for t: Dictionary in f.get("tracos", []):
		i += 1
		p.add_child(a.rot("Traço %d%s" % [i, ", espelhado" if t.get("espelho") else ""], 14, Style.DIM))
		p.add_child(a.linha([a.rot("Vinco", 14, Style.DIM), a.num(float(t.get("vinco", 0)), 0, 0.6, 0.02, func(x: float) -> void: t.vinco = x; muda("tracos", f.tracos)), a.chave("Pintado", bool(t.get("pintado", 0)), func(on: bool) -> void: t.pintado = int(on); muda("tracos", f.tracos))]))
	_tit("Acabamento")
	for k: Array in [["Frente dos raios", "face"], ["Lateral e fundo", "fundo"]]:
		p.add_child(a.campo(k[0], a.opc(ACAB, str(v(k[1])), func(x: String) -> void: muda(k[1], x); f.main = f.get("face", "rim_face"))))
	_n("Chanfro", "chanfro", 0.5, 6, 0.1, "mm", 1000)
	p.add_child(a.campo("Calota central", a.opc(LETRAS, str(f.get("calota", {}).get("letra", "")), func(x: String) -> void: _sub("calota", "letra", x))))
	p.add_child(a.campo("Parafuso", a.opc({"chrome": "Cromado", "metal_dark": "Escuro"}, str(f.get("parafuso", {}).get("cor", "chrome")), func(x: String) -> void: _sub("parafuso", "cor", x))))
	p.add_child(a.chave("Parafuso oco (Allen)", bool(f.get("parafuso", {}).get("oco", 0)), func(on: bool) -> void: _sub("parafuso", "oco", int(on))))
	_tit("Pneu e freio da prévia")
	_ln("Largura", "pneu", 0, 145, 335, 5, "mm")
	_ln("Perfil", "pneu", 1, 25, 80, 5, "%")
	_lista("Sulcos", "pneu", 2, {"touring": "Rua, três canais", "sport": "Esportivo direcional", "semislick": "Semi-slick"})
	_ln("Disco", "freio", 0, 220, 410, 1, "mm", 1000)
	_ln("Espessura", "freio", 1, 8, 38, 1, "mm", 1000)
	_lista("Pista", "freio", 2, {"liso": "Lisa", "riscado": "Riscada", "furado": "Furada e riscada"})
	_lista("Pinça", "freio", 3, {"flutuante": "Flutuante de série", "fixa4": "Fixa, 4 pistões", "fixa6": "Fixa, 6 pistões"})
	_tit("Medidas à venda")
	p.add_child(a.par("Cada medida vira um modelo próprio, sem esticar. Massa do aro em kg: entra no peso e na inércia do carro."))
	var pb: Dictionary = f.get("publica", {})
	p.add_child(a.campo("Furações", a.texto(", ".join(PackedStringArray(pb.get("bolt", []))), func(s: String) -> void: pb.bolt = Array(s.split(",", false)).map(func(x: String) -> String: return x.strip_edges()); muda("publica", pb))))
	for z: Dictionary in pb.get("sizes", []):
		var pz := func(k: String, x: float) -> void: z[k] = x; muda("publica", pb)
		var r := HBoxContainer.new()
		for k: Array in [["rim", 13, 24, 1, ""], ["width", 4, 13, 0.5, "J"], ["rim_mass", 4, 25, 0.1, "kg"]]:
			var s: SpinBox = a.num(float(z.get(k[0], 0)), k[1], k[2], k[3], func(x: float) -> void: pz.call(k[0], x), k[4])
			s.size_flags_horizontal = Control.SIZE_EXPAND_FILL
			r.add_child(s)
		p.add_child(r)
	p.add_child(a.bot("+ Medida", func() -> void:
		pb.get_or_add("sizes", []).append({"rim": v("aro"), "width": v("tala"), "price": 4500, "rim_mass": massa()})
		muda("publica", pb)
		painel()))
