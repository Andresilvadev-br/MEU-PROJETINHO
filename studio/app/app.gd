extends Control
## Projetinho Studio: da ideia (texto, imagem ou arquivo) à peça publicada no jogo, e a produção dos carros.
## A interface só organiza; quem trabalha são os programas em studio/ia e studio/ferramentas, os mesmos da linha de comando.

const ETAPAS := ["1  Imagem", "2  Malha 3D", "3  Tratar", "4  Partes", "5  Publicar"]
const CATS := {"carro": "Peça de fábrica de um carro", "bancos": "Bancos", "volantes": "Volantes", "rodas": "Rodas", "oficina": "Objetos da oficina"}
const CORES := {ESP: Style.DIM, "rodando": Style.GREEN, "pausado": Style.YELLOW, "pronto": Style.GREEN, "erro": Style.RED, "cancelado": Style.DIM}
const ESP := "na fila"
const LIC_IA := "Gerado com Hunyuan3D 2.0 (Tencent): uso e distribuição não licenciados na União Europeia, no Reino Unido e na Coreia do Sul"

var raiz := ""
var fila := Fila.new()
var visor := Visor.new()
var rodas: TelaRodas
var tela := "pecas"
var etapa := 0
var peca := {}
var carro := ""
var painel: VBoxContainer
var lista: VBoxContainer
var titulo: Label
var barra: HBoxContainer
var info: Label
var rodape := {}
var nav := {}
var fila_box: VBoxContainer
var registro: TextEdit
var reg_t := {}
var materiais: PackedStringArray = []
var _msg_t := 0.0
var _sujo := 0.0


func _ready() -> void:
	raiz = ProjectSettings.globalize_path("res://").path_join("../..").simplify_path()
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--raiz="):
			raiz = a.trim_prefix("--raiz=")
	theme = Style.theme()
	theme.default_font_size = 16
	for e in ["normal", "hover", "pressed", "hover_pressed", "disabled", "focus"]:
		theme.set_stylebox(e, "CheckButton", StyleBoxEmpty.new())
	for c in ["font_color", "font_hover_color", "font_pressed_color", "font_hover_pressed_color"]:
		theme.set_color(c, "CheckButton", Style.TXT)
	get_window().min_size = Vector2i(1180, 700)
	get_window().files_dropped.connect(_soltou)
	add_child(fila)
	fila.iniciar(raiz)
	fila.mudou.connect(_rodape)
	fila.terminou.connect(_terminou)
	var re := RegEx.create_from_string("\"(\\w+)\": \\(\\(")
	for m in re.search_all(FileAccess.get_file_as_string(raiz + "/studio/blender/materiais.py")):
		materiais.append(m.get_string(1))
	materiais.sort()
	_monta()
	ir("pecas")
	_rodape()
	if OS.get_cmdline_user_args().has("--teste"):
		add_child(load("res://teste.gd").new())


# ---------- pequenas fábricas
func rot(t: String, tam := 16, cor := Style.TXT, peso := 400) -> Label:
	var l := Label.new()
	l.text = t
	l.add_theme_font_size_override("font_size", tam)
	l.add_theme_font_override("font", Style.font(peso))
	l.add_theme_color_override("font_color", cor)
	return l


func par(t: String, cor := Style.DIM) -> Label:
	var l := rot(t, 14, cor)
	l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	l.custom_minimum_size.x = 60
	return l


func bot(t: String, f: Callable, forte := false, dica := "") -> Button:
	var b := Button.new()
	b.text = t
	b.tooltip_text = dica
	b.pressed.connect(f)
	if forte:
		var s := Style.box(Style.GREEN, 4)
		s.content_margin_left = 16; s.content_margin_right = 16; s.content_margin_top = 10; s.content_margin_bottom = 10
		var h := s.duplicate(); h.bg_color = Style.GREEN.lightened(0.15)
		b.add_theme_stylebox_override("normal", s)
		b.add_theme_stylebox_override("hover", h)
		b.add_theme_color_override("font_color", Color("06140c"))
		b.add_theme_color_override("font_hover_color", Color("06140c"))
		b.add_theme_font_override("font", Style.font(600))
	return b


func linha(itens: Array, sep := 8) -> HBoxContainer:
	var h := HBoxContainer.new()
	h.add_theme_constant_override("separation", sep)
	for i: Control in itens:
		h.add_child(i)
	return h


func campo(t: String, c: Control) -> HBoxContainer:
	var l := rot(t, 15, Style.DIM)
	l.custom_minimum_size.x = 122
	c.size_flags_horizontal = SIZE_EXPAND_FILL
	return linha([l, c])


func texto(v: String, f: Callable, ph := "") -> LineEdit:
	var e := LineEdit.new()
	e.text = v
	e.placeholder_text = ph
	e.text_changed.connect(f)
	return e


func num(v: float, a: float, b: float, passo: float, f: Callable, suf := "") -> SpinBox:
	var s := SpinBox.new()
	s.min_value = a; s.max_value = b; s.step = passo
	s.value = v
	s.suffix = suf
	s.value_changed.connect(f)
	return s


func opc(itens: Dictionary, atual: String, f: Callable) -> OptionButton:
	var o := OptionButton.new()
	for k: String in itens:
		o.add_item(itens[k])
		o.set_item_metadata(o.item_count - 1, k)
		if k == atual:
			o.select(o.item_count - 1)
	o.item_selected.connect(func(i: int) -> void: f.call(o.get_item_metadata(i)))
	return o


func chave(t: String, v: bool, f: Callable) -> CheckButton:
	var c := CheckButton.new()
	c.text = t
	c.button_pressed = v
	c.toggled.connect(f)
	return c


func limpa(n: Node) -> void:
	for c in n.get_children():
		n.remove_child(c)
		c.queue_free()


func aviso(t: String, cor := Style.YELLOW) -> void:
	info.text = t
	info.add_theme_color_override("font_color", cor)
	_msg_t = 7.0


# ---------- moldura fixa
func _monta() -> void:
	rodas = TelaRodas.new(self)
	var fundo := ColorRect.new()
	fundo.color = Style.BG
	fundo.set_anchors_preset(PRESET_FULL_RECT)
	add_child(fundo)
	var v := VBoxContainer.new()
	v.set_anchors_preset(PRESET_FULL_RECT)
	v.add_theme_constant_override("separation", 0)
	add_child(v)
	var corpo := HBoxContainer.new()
	corpo.size_flags_vertical = SIZE_EXPAND_FILL
	corpo.add_theme_constant_override("separation", 0)
	v.add_child(corpo)
	# coluna da esquerda
	var esq := PanelContainer.new()
	esq.add_theme_stylebox_override("panel", Style.box(Style.PANEL, 0, 0, Style.LINE, 18))
	esq.custom_minimum_size.x = 268
	corpo.add_child(esq)
	var ev := VBoxContainer.new()
	ev.add_theme_constant_override("separation", 6)
	esq.add_child(ev)
	ev.add_child(rot("PROJETINHO", 27, Style.TXT, 700))
	ev.add_child(rot("Studio", 17, Style.GREEN, 600))
	ev.add_child(_vao(10))
	var g := ButtonGroup.new()
	for k: Array in [["pecas", "Peças"], ["carros", "Carros"], ["rodas", "Rodas"], ["fila", "Trabalhos"], ["sistema", "Instalação"]]:
		var b := bot(k[1], ir.bind(k[0]))
		b.toggle_mode = true
		b.button_group = g
		b.alignment = HORIZONTAL_ALIGNMENT_LEFT
		ev.add_child(b)
		nav[k[0]] = b
	ev.add_child(_vao(10))
	var sc := ScrollContainer.new()
	sc.size_flags_vertical = SIZE_EXPAND_FILL
	sc.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	ev.add_child(sc)
	lista = VBoxContainer.new()
	lista.size_flags_horizontal = SIZE_EXPAND_FILL
	sc.add_child(lista)
	# centro
	var cen := VBoxContainer.new()
	cen.size_flags_horizontal = SIZE_EXPAND_FILL
	cen.add_theme_constant_override("separation", 0)
	corpo.add_child(cen)
	barra = HBoxContainer.new()
	barra.add_theme_constant_override("separation", 6)
	var bm := MarginContainer.new()
	for m in ["left", "right", "top", "bottom"]:
		bm.add_theme_constant_override("margin_" + m, 10)
	bm.add_child(barra)
	cen.add_child(bm)
	var pilha := Control.new()
	pilha.size_flags_vertical = SIZE_EXPAND_FILL
	cen.add_child(pilha)
	visor.set_anchors_preset(PRESET_FULL_RECT)
	pilha.add_child(visor)
	visor.contorno_mudou.connect(func() -> void: aviso("%d pontos. Botão direito apaga o último." % visor.contorno.size(), Style.DIM))
	fila_box = VBoxContainer.new()
	fila_box.set_anchors_preset(PRESET_FULL_RECT)
	fila_box.offset_left = 18; fila_box.offset_right = -18; fila_box.offset_bottom = -12
	pilha.add_child(fila_box)
	info = rot("", 14, Style.DIM)
	info.position = Vector2(16, 8)
	pilha.add_child(info)
	# direita
	var dir := PanelContainer.new()
	dir.add_theme_stylebox_override("panel", Style.box(Style.PANEL, 0, 0, Style.LINE, 18))
	dir.custom_minimum_size.x = 396
	corpo.add_child(dir)
	var sd := ScrollContainer.new()
	sd.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	dir.add_child(sd)
	painel = VBoxContainer.new()
	painel.size_flags_horizontal = SIZE_EXPAND_FILL
	painel.add_theme_constant_override("separation", 9)
	sd.add_child(painel)
	# rodapé: o trabalho em andamento está sempre à vista
	var rp := PanelContainer.new()
	rp.add_theme_stylebox_override("panel", Style.box(Style.PANEL2, 0, 0, Style.LINE, 10))
	v.add_child(rp)
	rodape.nome = rot("", 15)
	rodape.nome.size_flags_horizontal = SIZE_EXPAND_FILL
	rodape.nome.clip_text = true
	rodape.pb = ProgressBar.new()
	rodape.pb.custom_minimum_size = Vector2(320, 12)
	rodape.pb.size_flags_vertical = SIZE_SHRINK_CENTER
	rodape.pb.show_percentage = false
	rodape.pausa = bot("Pausar", func() -> void: fila.pausar(fila.atual()))
	rodape.canc = bot("Cancelar", func() -> void: fila.cancelar(fila.atual()))
	rp.add_child(linha([rodape.nome, rodape.pb, rodape.pausa, rodape.canc, bot("Ver trabalhos", ir.bind("fila"))], 12))


func _vao(h: float) -> Control:
	var c := Control.new()
	c.custom_minimum_size.y = h
	return c


func _rodape() -> void:
	var t := fila.atual()
	rodape.pausa.disabled = t.is_empty()
	rodape.canc.disabled = t.is_empty()
	rodape.pb.visible = not t.is_empty()
	if t.is_empty():
		rodape.nome.text = "Nenhum trabalho em andamento"
	else:
		rodape.nome.text = "%s: %s, %s%s" % [t.nome, "pausado" if t.estado == Fila.PAUSA else (t.etapa if t.etapa != "" else "começando"), _dur(t.seg), "   (+%d na fila)" % fila.esperando() if fila.esperando() else ""]
		rodape.pb.value = t.pct * 100.0
		rodape.pausa.text = "Continuar" if t.estado == Fila.PAUSA else "Pausar"
	if tela == "fila":
		_tela_fila()


func _dur(s: float) -> String:
	return "%d s" % int(s) if s < 60 else "%d min %02d s" % [int(s) / 60, int(s) % 60]


func _process(d: float) -> void:
	rodas.processa(d)
	if _msg_t > 0:
		_msg_t -= d
		if _msg_t <= 0:
			info.text = ""
	if _sujo > 0:
		_sujo -= d
		if _sujo <= 0:
			_grava()


func ir(t: String) -> void:
	_grava()
	rodas.guarda()
	tela = t
	for k: String in nav:
		nav[k].set_pressed_no_signal(k == t)
	visor.visible = t in ["pecas", "carros", "rodas"]
	fila_box.visible = not visor.visible
	visor.desenhando = false
	limpa(barra)
	limpa(painel)
	limpa(lista)
	limpa(fila_box)
	info.text = ""
	match t:
		"pecas": _tela_pecas()
		"carros": _tela_carros()
		"rodas": rodas.tela()
		"fila":
			registro = null
			_tela_fila()
		"sistema": _tela_sistema()


func _barra_visor() -> void:
	limpa(barra)
	for k: Array in [["livre", "Livre"], ["frente", "Frente"], ["lado", "Lado"], ["tras", "Trás"], ["cima", "Cima"]]:
		barra.add_child(bot(k[1], func() -> void: visor.ver(k[0])))
	barra.add_child(chave("Girar", false, func(on: bool) -> void: visor.girando = on))
	barra.add_child(chave("Malha", false, visor.aramado))
	barra.add_child(bot("Foto", _foto, false, "Salva a vista atual em studio/workspace/fotos"))


func _foto() -> void:
	DirAccess.make_dir_recursive_absolute(raiz + "/studio/workspace/fotos")
	var p := raiz + "/studio/workspace/fotos/%s.png" % Time.get_datetime_string_from_system().replace(":", "-")
	visor.foto().save_png(p)
	aviso("Foto salva em " + p.trim_prefix(raiz + "/"), Style.GREEN)


func abrir(p: String) -> void:
	var e := visor.abrir(p)
	if e != "" and p != "":
		aviso("Modelo: " + e, Style.RED)
	elif p != "":
		var s := visor.caixa.size
		aviso("%s triângulos   %.2f × %.2f × %.2f m (largura, altura, comprimento)" % [_mil(visor.triangulos()), s.x, s.y, s.z], Style.DIM)
		_msg_t = 60.0


func _mil(n: int) -> String:
	var s := str(n)
	var o := ""
	while s.length() > 3:
		o = "." + s.right(3) + o
		s = s.left(-3)
	return s + o


# ---------- peças
func dir_pecas() -> String:
	return raiz + "/studio/workspace/pecas"


func arq(n: String) -> String:
	return "%s/%s/%s" % [dir_pecas(), peca.id, n]


func tem(n: String) -> bool:
	return FileAccess.file_exists(arq(n))


func _grava() -> void:
	_sujo = 0.0
	if peca.is_empty():
		return
	var f := FileAccess.open(arq("peca.json"), FileAccess.WRITE)
	if f:
		f.store_string(JSON.stringify(peca, " "))


func muda(k: String, v: Variant) -> void:
	peca[k] = v
	_sujo = 0.6


func _tela_pecas() -> void:
	_barra_visor()
	lista.add_child(bot("+ Nova peça", func() -> void: abre_peca(nova_peca("Peça nova")), true))
	DirAccess.make_dir_recursive_absolute(dir_pecas())
	for d in DirAccess.get_directories_at(dir_pecas()):
		var j: Variant = JSON.parse_string(FileAccess.get_file_as_string("%s/%s/peca.json" % [dir_pecas(), d]))
		if j is Dictionary:
			var b := bot(j.nome, func() -> void: abre_peca(j))
			b.alignment = HORIZONTAL_ALIGNMENT_LEFT
			b.clip_text = true
			lista.add_child(b)
	if peca.is_empty():
		visor.abrir("")
		painel.add_child(rot("Peças", 22, Style.TXT, 600))
		painel.add_child(par("Crie uma peça a partir de um texto, de uma imagem sua ou de um arquivo 3D. O Studio gera a malha, corrige tamanho e simetria, separa as partes, aplica os materiais e publica no jogo.\n\nPara importar, arraste um GLB, OBJ, STL ou PLY para esta janela. Imagens PNG e JPG também podem ser arrastadas."))
	else:
		abre_peca(peca)


func nova_peca(nome: String) -> Dictionary:
	_grava()
	var id := "peca_%d" % Time.get_unix_time_from_system()
	DirAccess.make_dir_recursive_absolute("%s/%s" % [dir_pecas(), id])
	peca = {"schema": "projetinho.peca/1", "id": id, "nome": nome, "categoria": "bancos", "texto": "", "semente": 1, "opcoes": 2, "vistas": {}, "detalhe": 320, "faces": 90000,
		"trat": {"giros": [0, 0, 0], "eixo": "altura", "medida": 1.0, "simetria": true, "refazer": 0.0, "liso": 0.0, "base": "centro", "soltos": true, "largura": 1.0, "comprimento": 1.0, "cortes": []},
		"receita": {"material": "leather", "partes": [], "soltas": false, "colisor": "casco"}, "origem": {"autor": "", "licenca": "", "fonte": "", "ferramenta": ""}, "ficha": {}}
	_grava()
	return peca


func abre_peca(p: Dictionary) -> void:
	_grava()
	peca = p
	if tela != "pecas":
		ir("pecas")
		return
	etapa = 4 if tem("final.glb") else (3 if tem("tratada.glb") else (2 if tem("malha.glb") else (1 if peca.vistas.size() else 0)))
	_mostra_etapa()


func _mostra_etapa() -> void:
	limpa(painel)
	visor.desenhando = false
	painel.add_child(texto(peca.nome, func(s: String) -> void: muda("nome", s)))
	var h := HFlowContainer.new()
	var g := ButtonGroup.new()
	for i in 5:
		var b := bot(ETAPAS[i], func() -> void:
			etapa = i
			_mostra_etapa())
		b.toggle_mode = true
		b.button_group = g
		b.button_pressed = i == etapa
		b.add_theme_font_size_override("font_size", 14)
		b.disabled = (i == 2 and not tem("malha.glb")) or (i >= 3 and not tem("tratada.glb"))
		h.add_child(b)
	painel.add_child(h)
	painel.add_child(_vao(4))
	match etapa:
		0: _e_imagem()
		1: _e_malha()
		2: _e_tratar()
		3: _e_partes()
		4: _e_publicar()
	var alvo: String = ["", "malha.glb", "malha.glb", "tratada.glb", "final.glb"][etapa]
	if alvo != "" and not tem(alvo):
		alvo = "tratada.glb" if tem("tratada.glb") else ("malha.glb" if tem("malha.glb") else "")
	if etapa == 2 and tem("tratada.glb"):
		alvo = "tratada.glb"
	abrir(arq(alvo) if alvo != "" else "")


func _img(p: String, lado := 168.0) -> TextureRect:
	var t := TextureRect.new()
	var im := Image.load_from_file(p)
	if im:
		im.resize(int(lado * 2), int(lado * 2 * im.get_height() / im.get_width()), Image.INTERPOLATE_LANCZOS)
		t.texture = ImageTexture.create_from_image(im)
	t.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	t.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	t.custom_minimum_size = Vector2(lado, lado)
	return t


func _e_imagem() -> void:
	painel.add_child(par("Descreva a peça em inglês (o modelo entende melhor) ou escolha uma imagem sua. Use só imagens que você tem o direito de usar."))
	var te := TextEdit.new()
	te.text = peca.texto
	te.placeholder_text = "sporty car seat, black leather, red stitching"
	te.custom_minimum_size.y = 92
	te.wrap_mode = TextEdit.LINE_WRAPPING_BOUNDARY
	te.text_changed.connect(func() -> void: muda("texto", te.text))
	painel.add_child(te)
	painel.add_child(campo("Opções", num(peca.opcoes, 1, 4, 1, func(v: float) -> void: muda("opcoes", int(v)))))
	painel.add_child(campo("Semente", num(peca.semente, 1, 9999, 1, func(v: float) -> void: muda("semente", int(v)))))
	painel.add_child(bot("Criar imagens com a IA", gera_imagens, true))
	painel.add_child(bot("Escolher imagem do computador", func() -> void: _escolhe("*.png,*.jpg,*.jpeg,*.webp;Imagens", func(p: String) -> void: usa_imagem(p, "frente", true))))
	var gr := GridContainer.new()
	gr.columns = 2
	for f in _opcoes():
		var b := bot("Usar esta", func() -> void: usa_imagem(arq(f), "frente", false))
		var c := VBoxContainer.new()
		c.add_child(_img(arq(f)))
		c.add_child(b)
		gr.add_child(c)
	painel.add_child(gr)


func _opcoes() -> Array:
	var o := []
	if not peca.is_empty() and DirAccess.dir_exists_absolute(arq("")):
		for f in DirAccess.get_files_at(arq("")):
			if f.begins_with("opcao") and f.ends_with(".png"):
				o.append(f)
	return o


func gera_imagens() -> void:
	if str(peca.texto).strip_edges() == "":
		aviso("Escreva o que você quer criar.")
		return
	_grava()
	peca.origem.ferramenta = "HunyuanDiT 1.1 e Hunyuan3D 2.0 (Tencent)"
	fila.por("Imagens: " + peca.nome, "ia/texto2img.py", PackedStringArray([arq("opcao.png"), peca.texto, "--semente", str(int(peca.semente)), "--quantas", str(int(peca.opcoes))]), true, {"tipo": "peca", "id": peca.id, "etapa": 0})
	aviso("Entrou na fila. Leva perto de um minuto por imagem, mais meio minuto para carregar.", Style.GREEN)


func usa_imagem(p: String, vista: String, de_fora: bool) -> void:
	var n := "entrada.png" if vista == "frente" else "entrada_%s.png" % vista
	var im := Image.load_from_file(p)
	if im == null:
		aviso("Não consegui abrir essa imagem.", Style.RED)
		return
	im.save_png(arq(n))
	if not de_fora and FileAccess.file_exists(p.get_basename() + ".json"):
		DirAccess.copy_absolute(p.get_basename() + ".json", arq("entrada.json"))
		if peca.origem.autor == "":
			peca.origem.autor = "Projetinho Studio"
			peca.origem.licenca = LIC_IA
	peca.vistas[vista] = n
	_grava()
	etapa = 1
	_mostra_etapa()


func _e_malha() -> void:
	painel.add_child(par("Uma imagem basta. Com mais vistas (mesma peça, mesma distância), a forma sai mais fiel."))
	var gr := GridContainer.new()
	gr.columns = 2
	for v: String in ["frente", "esquerda", "tras", "direita"]:
		var c := VBoxContainer.new()
		c.add_child(rot({"frente": "Frente", "esquerda": "Lado esquerdo", "tras": "Trás", "direita": "Lado direito"}[v], 14, Style.DIM))
		if peca.vistas.has(v):
			c.add_child(_img(arq(peca.vistas[v]), 150))
		var h := linha([bot("Trocar" if peca.vistas.has(v) else "Escolher", func() -> void: _escolhe("*.png,*.jpg,*.jpeg,*.webp;Imagens", func(p: String) -> void: usa_imagem(p, v, true)))])
		if peca.vistas.has(v):
			h.add_child(bot("Tirar", func() -> void:
				peca.vistas.erase(v)
				_grava()
				_mostra_etapa()))
		c.add_child(h)
		gr.add_child(c)
	painel.add_child(gr)
	painel.add_child(campo("Detalhe", opc({"256": "Rápido", "320": "Bom", "380": "Fino", "448": "Máximo"}, str(int(peca.detalhe)), func(k: String) -> void: muda("detalhe", int(k)))))
	painel.add_child(campo("Triângulos", num(peca.faces, 5000, 300000, 5000, func(v: float) -> void: muda("faces", int(v)))))
	painel.add_child(campo("Semente", num(peca.semente, 1, 9999, 1, func(v: float) -> void: muda("semente", int(v)))))
	painel.add_child(bot("Gerar malha 3D", gera_malha, true))
	painel.add_child(bot("Importar arquivo 3D", func() -> void: _escolhe("*.glb,*.gltf,*.obj,*.stl,*.ply;Modelos 3D", importa)))
	_ficha_malha("malha.json")


func _ficha_malha(f: String) -> void:
	if not tem(f):
		return
	var j: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(arq(f)))
	painel.add_child(par("Última geração: %s triângulos em %.0f s, pico de %.1f GB de memória de vídeo, %s." % [_mil(int(j.faces)), j.segundos_total, j.vram_pico_mb / 1024.0, "malha fechada" if j.fechada else "malha com aberturas"]))


func gera_malha() -> void:
	if not peca.vistas.has("frente"):
		aviso("Escolha ao menos a imagem da frente.")
		return
	_grava()
	var a := PackedStringArray([arq("malha.glb")])
	for v: String in peca.vistas:
		a.append("%s=%s" % [v, arq(peca.vistas[v])])
	a.append_array(PackedStringArray(["--modelo", "mv" if peca.vistas.size() > 1 else "mini", "--detalhe", str(int(peca.detalhe)), "--faces", str(int(peca.faces)), "--semente", str(int(peca.semente))]))
	if peca.origem.ferramenta == "":
		peca.origem.ferramenta = "Hunyuan3D 2.0 (Tencent)"
	fila.por("Malha 3D: " + peca.nome, "ia/gerar3d.py", a, true, {"tipo": "peca", "id": peca.id, "etapa": 2})
	aviso("Entrou na fila. Leva perto de um minuto.", Style.GREEN)


func importa(p: String) -> void:
	if peca.is_empty():
		nova_peca(p.get_file().get_basename())
	fila.por("Importar: " + p.get_file(), "ferramentas/tratar.py", PackedStringArray([p, arq("malha.glb")]), false, {"tipo": "peca", "id": peca.id, "etapa": 2})
	peca.origem.fonte = p.get_file()
	_grava()
	aviso("Importando. Depois preencha autor e licença do arquivo na etapa Publicar.", Style.GREEN)


func _e_tratar() -> void:
	var t: Dictionary = peca.trat
	var m := func(k: String) -> Callable: return func(v: Variant) -> void:
		t[k] = v
		_sujo = 0.6
	painel.add_child(par("Corrija a posição, dê o tamanho real e limpe a malha. A frente da peça deve olhar para a vista Frente."))
	for i in 3:
		painel.add_child(campo(["Girar (tombar)", "Girar (inclinar)", "Girar (virar)"][i], num(t.giros[i], -180, 180, 5, func(v: float) -> void:
			t.giros[i] = v
			_sujo = 0.6, "°")))
	painel.add_child(campo("Medida real", opc({"altura": "Altura", "largura": "Largura", "comprimento": "Comprimento"}, t.eixo, m.call("eixo"))))
	painel.add_child(campo("", num(t.medida, 0.01, 20, 0.005, m.call("medida"), "m")))
	for k: Array in [["largura", "Ajuste da largura"], ["comprimento", "Ajuste do compr."]]:
		painel.add_child(campo(k[1], num(float(t.get(k[0], 1.0)) * 100.0, 20, 300, 1, func(v: float) -> void:
			t[k[0]] = v / 100.0
			_sujo = 0.6, "%")))
	painel.add_child(campo("Origem", opc({"centro": "No centro", "chao": "No chão", "": "Como está"}, t.base, m.call("base"))))
	painel.add_child(chave("Espelhar os dois lados (simetria)", t.simetria, m.call("simetria")))
	painel.add_child(chave("Tirar sobras soltas", t.soltos, m.call("soltos")))
	painel.add_child(campo("Refazer a malha", num(t.refazer, 0, 40, 0.5, m.call("refazer"), "mm")))
	painel.add_child(campo("Alisar", num(t.liso, 0, 40, 0.5, m.call("liso"), "mm")))
	painel.add_child(par("Refazer em 0 usa um tamanho automático quando há simetria ou alisamento."))
	painel.add_child(campo("Triângulos", num(peca.faces, 2000, 300000, 1000, func(v: float) -> void: muda("faces", int(v)))))
	painel.add_child(bot("Tratar malha", trata, true))
	if not tem("tratada.glb"):
		painel.add_child(par("Depois de tratar, dá para cortar fora o que não serve: um pé, um braço, uma base."))
		return
	painel.add_child(_vao(4))
	painel.add_child(rot("Cortar fora", 17, Style.TXT, 600))
	painel.add_child(par("Escolha a vista e desenhe em volta do que deve sair. A malha é fechada no corte."))
	painel.add_child(linha([bot("Lado", _desenha_em.bind("lado")), bot("Frente", _desenha_em.bind("frente")), bot("Cima", _desenha_em.bind("cima"))]))
	var fat := _fatia()
	painel.add_child(bot("Guardar corte", func() -> void: guarda_corte(fat)))
	for i in t.get("cortes", []).size():
		var l := rot("Corte %d (%s, %d pontos)" % [i + 1, t.cortes[i].vista, t.cortes[i].contorno.size()], 14)
		l.size_flags_horizontal = SIZE_EXPAND_FILL
		painel.add_child(linha([l, bot("×", func() -> void:
			t.cortes.remove_at(i)
			_grava()
			_mostra_etapa(), false, "Remover corte")]))


func _fatia() -> Dictionary:
	var fat := {"on": false, "a": -1.0, "b": 1.0}
	painel.add_child(chave("Limitar a profundidade", false, func(on: bool) -> void: fat.on = on))
	painel.add_child(linha([num(-1, -5, 5, 0.01, func(v: float) -> void: fat.a = v, "m"), rot("até", 14, Style.DIM), num(1, -5, 5, 0.01, func(v: float) -> void: fat.b = v, "m")]))
	return fat


func _contorno(fat: Dictionary) -> Dictionary:
	if visor.contorno.size() < 3:
		aviso("Desenhe ao menos 3 pontos sobre a peça.")
		return {}
	var p := {"vista": visor.vista, "contorno": Array(visor.contorno).map(func(q: Vector2) -> Array: return [snappedf(q.x, 0.0001), snappedf(q.y, 0.0001)])}
	if fat.on:
		p.fatia = [minf(fat.a, fat.b), maxf(fat.a, fat.b)]
	return p


func guarda_corte(fat: Dictionary) -> void:
	var p := _contorno(fat)
	if p.is_empty():
		return
	p.raio = 0.01
	if not peca.trat.has("cortes"):
		peca.trat.cortes = []
	peca.trat.cortes.append(p)
	trata()
	_mostra_etapa()


func trata() -> void:
	_grava()
	var t: Dictionary = peca.trat
	var a := PackedStringArray([arq("malha.glb"), arq("tratada.glb"), "--medida", "%s:%.4f" % [t.eixo, t.medida], "--faces", str(int(peca.faces))])
	for i in 3:
		if absf(t.giros[i]) > 0.01:
			a.append_array(PackedStringArray(["--girar", "%s:%.2f" % ["xyz"[i], t.giros[i]]]))
	for k in ["simetria", "soltos"]:
		if t[k]:
			a.append("--" + k)
	for k in ["refazer", "liso"]:
		if t[k] > 0:
			a.append_array(PackedStringArray(["--" + k, str(t[k])]))
	for k in ["largura", "comprimento"]:
		if absf(float(t.get(k, 1.0)) - 1.0) > 0.001:
			a.append_array(PackedStringArray(["--proporcao", "%s:%.4f" % [k, t[k]]]))
	if t.get("cortes", []).size():
		var f := FileAccess.open(arq("cortes.json"), FileAccess.WRITE)
		f.store_string(JSON.stringify(t.cortes))
		f.close()
		a.append_array(PackedStringArray(["--cortes", arq("cortes.json")]))
	if t.base != "":
		a.append_array(PackedStringArray(["--base", t.base]))
	fila.por("Tratar: " + peca.nome, "ferramentas/tratar.py", a, false, {"tipo": "peca", "id": peca.id, "etapa": 3})


func _op_mat() -> Dictionary:
	var d := {"descartar": "(jogar fora)"}
	for m in materiais:
		d[m] = m
	return d


func _e_partes() -> void:
	var r: Dictionary = peca.receita
	painel.add_child(par("O material do corpo vale para tudo. Para separar uma parte, escolha a vista, desenhe o contorno sobre a peça e guarde. As partes são recortadas na ordem da lista."))
	painel.add_child(campo("Corpo", opc(_op_mat(), r.material, func(k: String) -> void:
		r.material = k
		_sujo = 0.6)))
	for i in r.partes.size():
		var p: Dictionary = r.partes[i]
		var q := opc(_op_mat(), p.material, func(k: String) -> void:
			p.material = k
			_sujo = 0.6)
		q.size_flags_horizontal = SIZE_EXPAND_FILL
		var n := texto(p.nome, func(s: String) -> void:
			p.nome = s.validate_node_name()
			_sujo = 0.6)
		n.custom_minimum_size.x = 110
		painel.add_child(linha([n, q, bot("×", func() -> void:
			r.partes.remove_at(i)
			_grava()
			_mostra_etapa(), false, "Remover parte")], 6))
	painel.add_child(_vao(4))
	painel.add_child(rot("Novo recorte", 17, Style.TXT, 600))
	painel.add_child(linha([bot("Lado", _desenha_em.bind("lado")), bot("Frente", _desenha_em.bind("frente")), bot("Cima", _desenha_em.bind("cima"))]))
	var fat := _fatia()
	painel.add_child(bot("Guardar recorte", func() -> void: guarda_recorte(fat)))
	painel.add_child(chave("Separar pedaços soltos", r.soltas, func(on: bool) -> void:
		r.soltas = on
		_sujo = 0.6))
	painel.add_child(campo("Colisor", opc({"casco": "Casco convexo", "caixa": "Caixa", "nenhum": "Nenhum"}, r.colisor, func(k: String) -> void:
		r.colisor = k
		_sujo = 0.6)))
	painel.add_child(bot("Separar e aplicar materiais", parte, true))


func _desenha_em(v: String) -> void:
	abrir(arq("tratada.glb"))
	visor.ver(v)
	visor.contorno.clear()
	visor.desenhando = true
	aviso("Clique em volta da área. Botão direito apaga o último ponto.")


func guarda_recorte(fat: Dictionary) -> void:
	var p := _contorno(fat)
	if p.is_empty():
		return
	p.merge({"nome": "parte_%d" % (peca.receita.partes.size() + 1), "material": "leather_accent"})
	peca.receita.partes.append(p)
	_grava()
	_mostra_etapa()


func parte() -> void:
	peca.receita.nome = peca.id
	_grava()
	var f := FileAccess.open(arq("receita.json"), FileAccess.WRITE)
	f.store_string(JSON.stringify(peca.receita, " "))
	f.close()
	fila.por("Partes: " + peca.nome, "ferramentas/partir.py", PackedStringArray([arq("tratada.glb"), arq("receita.json"), arq("final.glb")]), false, {"tipo": "peca", "id": peca.id, "etapa": 4})


func _e_publicar() -> void:
	var o: Dictionary = peca.origem
	painel.add_child(par("A peça entra no jogo como uma pasta com modelo, ficha e licença. Sem autor e licença, ela não é publicada."))
	painel.add_child(campo("Categoria", opc(CATS, peca.categoria, func(k: String) -> void: muda("categoria", k))))
	for k: Array in [["autor", "Autor"], ["licenca", "Licença"], ["fonte", "Fonte"], ["ferramenta", "Ferramenta"]]:
		painel.add_child(campo(k[1], texto(o[k[0]], func(s: String) -> void:
			o[k[0]] = s
			_sujo = 0.6)))
	if "Hunyuan" in str(o.ferramenta):
		painel.add_child(par("Feita com Hunyuan3D: a licença da Tencent não permite usar nem distribuir o resultado na União Europeia, no Reino Unido e na Coreia do Sul.", Style.YELLOW))
	painel.add_child(bot("Publicar no jogo", publica, true))


func publica() -> void:
	if peca.origem.autor == "" or peca.origem.licenca == "":
		aviso("Preencha autor e licença antes de publicar.", Style.RED)
		return
	_grava()
	fila.por("Publicar: " + peca.nome, "ferramentas/publicar.py", PackedStringArray([arq("").trim_suffix("/")]), false, {"tipo": "publicada", "id": peca.id})


func _escolhe(filtro: String, f: Callable) -> void:
	var d := FileDialog.new()
	d.file_mode = FileDialog.FILE_MODE_OPEN_FILE
	d.access = FileDialog.ACCESS_FILESYSTEM
	d.use_native_dialog = true
	d.filters = PackedStringArray([filtro])
	add_child(d)
	d.file_selected.connect(func(p: String) -> void:
		f.call(p)
		d.queue_free())
	d.canceled.connect(d.queue_free)
	d.popup_centered(Vector2i(900, 600))


func _soltou(fs: PackedStringArray) -> void:
	if tela != "pecas":
		ir("pecas")
	var x := fs[0].get_extension().to_lower()
	if x in ["glb", "gltf", "obj", "stl", "ply"]:
		nova_peca(fs[0].get_file().get_basename())
		ir("pecas")
		importa(fs[0])
	elif x in ["png", "jpg", "jpeg", "webp"]:
		if peca.is_empty():
			nova_peca(fs[0].get_file().get_basename())
			ir("pecas")
		usa_imagem(fs[0], "frente", true)
	else:
		aviso("Formato não aceito: ." + x, Style.RED)


func _terminou(t: Dictionary) -> void:
	aviso("%s: %s" % [t.nome, "pronto" if t.estado == Fila.PRONTO else t.erro], Style.GREEN if t.estado == Fila.PRONTO else Style.RED)
	if t.estado != Fila.PRONTO:
		return
	var d: Dictionary = t.depois
	match d.get("tipo", ""):
		"peca":
			if tela == "pecas" and peca.get("id", "") == d.id:
				etapa = int(d.etapa)
				_mostra_etapa()
		"publicada":
			aviso("Guardada em %s." % t.dados.get("pasta", ""), Style.GREEN)
		"carro":
			if tela == "carros" and carro == d.id:
				_abre_carro(d.id)
		"roda", "roda_pronta": rodas.terminou(d)


# ---------- carros
func _obra(id: String) -> Dictionary:
	var j: Variant = JSON.parse_string(FileAccess.get_file_as_string("%s/studio/veiculos/%s.json" % [raiz, id]))
	return j if j is Dictionary else {}


func _tela_carros() -> void:
	_barra_visor()
	lista.add_child(bot("+ Novo carro", _novo_carro, true))
	var ids := []
	for f in DirAccess.get_files_at(raiz + "/studio/veiculos"):
		if f.ends_with(".json"):
			ids.append(f.get_basename())
	for id: String in ids:
		var b := bot(_obra(id).get("nome", id), _abre_carro.bind(id))
		b.alignment = HORIZONTAL_ALIGNMENT_LEFT
		lista.add_child(b)
	if carro == "" and ids.size():
		carro = ids[0]
	if carro != "":
		_abre_carro(carro)


func _novo_carro() -> void:
	limpa(painel)
	var d := {"nome": "", "base": carro if carro != "" else "wolks_tairus_200tsi"}
	painel.add_child(rot("Novo carro", 22, Style.TXT, 600))
	painel.add_child(par("O carro nasce como cópia da ficha de outro: motor, câmbio, som e personalização vêm prontos para você ajustar. A carroceria é definida pelos contornos em studio/geometry ou por uma malha tratada."))
	painel.add_child(campo("Nome", texto("", func(s: String) -> void: d.nome = s, "Wolks ...")))
	var o := {}
	for f in DirAccess.get_files_at(raiz + "/studio/veiculos"):
		if f.ends_with(".json"):
			o[f.get_basename()] = _obra(f.get_basename()).get("nome", f)
	painel.add_child(campo("Partir de", opc(o, d.base, func(k: String) -> void: d.base = k)))
	painel.add_child(bot("Criar", func() -> void:
		if str(d.nome).strip_edges() == "":
			aviso("Dê um nome ao carro.")
			return
		fila.por("Criar carro: " + d.nome, "ferramentas/novo_carro.py", PackedStringArray([d.nome, d.base]), false, {"tipo": ""}), true))


func _abre_carro(id: String) -> void:
	carro = id
	limpa(painel)
	var ob := _obra(id)
	var pasta := "%s/game/vehicles/%s" % [raiz, id]
	painel.add_child(rot(ob.get("nome", id), 22, Style.TXT, 600))
	painel.add_child(par("Geometria: %s. Módulos: %s." % [ob.get("corpo", "?"), ", ".join(ob.get("modulos", {}).keys())]))
	painel.add_child(bot("Produzir tudo", _obra_faz.bind([]), true, "Gera, monta, importa no jogo e valida"))
	var h := HFlowContainer.new()
	for k: Array in [["gerar", "Gerar"], ["montar", "Montar"], ["importar", "Importar"], ["validar", "Validar"]]:
		h.add_child(bot(k[1], _obra_faz.bind([k[0]])))
	painel.add_child(h)
	painel.add_child(bot("Ver modelo em 360", func() -> void: abrir(pasta + "/model.glb")))
	painel.add_child(bot("Testar no jogo", func() -> void:
		var g := DirAccess.get_files_at(raiz + "/.tools/godot")
		for f in g:
			if f.ends_with("win64.exe"):
				OS.create_process(raiz + "/.tools/godot/" + f, ["--path", raiz + "/game", "--", "--carro=" + id])))
	painel.add_child(_vao(6))
	painel.add_child(rot("Ficha técnica", 18, Style.TXT, 600))
	var sp: Variant = JSON.parse_string(FileAccess.get_file_as_string(pasta + "/spec.json")) if FileAccess.file_exists(pasta + "/spec.json") else null
	if sp is Dictionary:
		var c := {"confirmado": 0, "derivado": 0, "estimado": 0}
		for k: String in sp.values:
			c[sp.values[k].conf] += 1
		painel.add_child(par("%d dados: %d confirmados em fonte, %d derivados por cálculo, %d estimados. Passe o mouse para ver a fonte." % [sp.values.size(), c.confirmado, c.derivado, c.estimado]))
		for k: String in sp.values:
			var e: Dictionary = sp.values[k]
			var v := LineEdit.new()
			v.text = JSON.stringify(e.v) if not e.v is String else e.v
			v.tooltip_text = "%s (%s)" % [sp.sources.get(e.ref, {}).get("title", e.ref), e.conf]
			v.text_submitted.connect(func(s: String) -> void: _muda_ficha(pasta + "/spec.json", k, s))
			var l := rot(k, 13, {"confirmado": Style.TXT, "derivado": Style.BLUE, "estimado": Style.YELLOW}[e.conf])
			l.custom_minimum_size.x = 196
			l.clip_text = true
			l.tooltip_text = k + "\n" + v.tooltip_text
			l.mouse_filter = MOUSE_FILTER_STOP
			v.size_flags_horizontal = SIZE_EXPAND_FILL
			v.add_theme_font_size_override("font_size", 14)
			painel.add_child(linha([l, v, rot(e.get("unit", ""), 12, Style.DIM)], 4))
	else:
		painel.add_child(par("Este carro ainda não tem ficha."))


func _muda_ficha(p: String, k: String, s: String) -> void:
	var sp: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(p))
	var v: Variant = JSON.parse_string(s)
	sp.values[k].v = v if v != null else s
	sp.values[k].conf = "estimado"
	sp.values[k].ref = "projetinho"
	if not sp.sources.has("projetinho"):
		sp.sources.projetinho = {"title": "Estimativa de engenharia do projeto", "url": ""}
	var f := FileAccess.open(p, FileAccess.WRITE)
	f.store_string(JSON.stringify(sp, "  ", false))
	f.close()
	aviso("%s alterado. Sem fonte, o dado passa a valer como estimado." % k, Style.GREEN)


func _obra_faz(et: Array) -> void:
	var a := PackedStringArray([carro])
	a.append_array(PackedStringArray(et))
	fila.por("%s: %s" % [_obra(carro).get("nome", carro), "produzir" if et.is_empty() else ", ".join(et)], "ferramentas/carro.py", a, false, {"tipo": "carro", "id": carro})


# ---------- trabalhos
func _tela_fila() -> void:
	if registro == null:
		limpa(fila_box)
		limpa(painel)
		limpa(barra)
		barra.add_child(bot("Limpar terminados", fila.limpar))
		barra.add_child(bot("Validar todos os pacotes", func() -> void: fila.por("Validar pacotes", "ferramentas/validar.py", PackedStringArray())))
		var sc := ScrollContainer.new()
		sc.size_flags_vertical = SIZE_EXPAND_FILL
		sc.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
		fila_box.add_child(sc)
		var v := VBoxContainer.new()
		v.name = "itens"
		v.size_flags_horizontal = SIZE_EXPAND_FILL
		sc.add_child(v)
		painel.add_child(rot("Registro", 20, Style.TXT, 600))
		registro = TextEdit.new()
		registro.editable = false
		registro.wrap_mode = TextEdit.LINE_WRAPPING_BOUNDARY
		registro.custom_minimum_size.y = 640
		registro.add_theme_font_size_override("font_size", 13)
		painel.add_child(registro)
	var it: VBoxContainer = fila_box.get_child(0).get_child(0)
	var ch := "|".join(fila.itens.map(func(t: Dictionary) -> String: return t.id + t.estado))
	if it.get_meta("ch", "") != ch:
		it.set_meta("ch", ch)
		limpa(it)
		if fila.itens.is_empty():
			it.add_child(par("Nada por aqui. Os trabalhos das telas Peças e Carros aparecem nesta lista."))
		for i in range(fila.itens.size() - 1, -1, -1):
			it.add_child(_cartao(fila.itens[i]))
		if reg_t.is_empty() and fila.itens.size():
			reg_t = fila.itens[-1]
	for c in it.get_children():
		if c.has_meta("t"):
			var t: Dictionary = c.get_meta("t")
			(c.get_meta("pb") as ProgressBar).value = t.pct * 100
			(c.get_meta("l") as Label).text = _estado(t)
	if not reg_t.is_empty():
		var s := fila.texto_log(reg_t)
		if s != registro.text:
			registro.text = s
			registro.scroll_vertical = 1e6


func _estado(t: Dictionary) -> String:
	if t.estado == Fila.ERRO:
		return "Erro: " + t.erro
	if t.estado == ESP or t.estado == Fila.CANCELADO:
		return t.estado.capitalize()
	return "%s   %s   %s" % [t.estado.capitalize(), t.etapa if t.estado != Fila.PRONTO else "", _dur(t.seg)]


func _cartao(t: Dictionary) -> PanelContainer:
	var p := PanelContainer.new()
	p.add_theme_stylebox_override("panel", Style.box(Style.PANEL2, 5, 0, Style.LINE, 12))
	var v := VBoxContainer.new()
	p.add_child(v)
	var n := rot(t.nome, 17, Style.TXT, 600)
	n.size_flags_horizontal = SIZE_EXPAND_FILL
	n.clip_text = true
	var h := linha([n])
	if t.estado in [Fila.RODA, Fila.PAUSA]:
		h.add_child(bot("Continuar" if t.estado == Fila.PAUSA else "Pausar", func() -> void: fila.pausar(t)))
	if t.estado in [Fila.RODA, Fila.PAUSA, ESP]:
		h.add_child(bot("Cancelar", func() -> void: fila.cancelar(t)))
	else:
		h.add_child(bot("Repetir", func() -> void: fila.repetir(t)))
	h.add_child(bot("Registro", func() -> void:
		reg_t = t
		_tela_fila()))
	v.add_child(h)
	var l := rot(_estado(t), 14, CORES[t.estado])
	l.clip_text = true
	v.add_child(l)
	var pb := ProgressBar.new()
	pb.show_percentage = false
	pb.custom_minimum_size.y = 5
	v.add_child(pb)
	p.set_meta("t", t); p.set_meta("pb", pb); p.set_meta("l", l)
	return p


# ---------- instalação
func _tela_sistema() -> void:
	painel.add_child(rot("Instalação", 22, Style.TXT, 600))
	painel.add_child(par("Tudo roda neste computador, sem conta e sem serviço pago. Os modelos de IA ficam em .tools e nunca vão para o repositório."))
	painel.add_child(bot("Baixar e conferir IA: imagem para 3D", func() -> void: _instala("mini"), true))
	painel.add_child(bot("Baixar e conferir IA: várias vistas", func() -> void: _instala("mv")))
	painel.add_child(bot("Baixar e conferir IA: texto para imagem", func() -> void: _instala("texto")))
	painel.add_child(par("Tamanhos: 4,2 GB, 5,3 GB e 14,5 GB. Se a conexão cair, o download continua de onde parou."))
	painel.add_child(par(LIC_IA + ".", Style.YELLOW))
	var ia := raiz + "/.tools/ia/modelos/"
	var v := VBoxContainer.new()
	v.add_theme_constant_override("separation", 12)
	fila_box.add_child(v)
	for q: Array in [["Python do Studio", fila.python(false)], ["Python da IA", fila.python(true)], ["Blender", _acha("/.tools/blender", "blender.exe")], ["Godot", _acha("/.tools/godot", "console.exe")],
			["Hunyuan3D-2GP (código)", raiz + "/.tools/ia/Hunyuan3D-2GP/hy3dgen"], ["Modelo: imagem para 3D", ia + "tencent/Hunyuan3D-2mini/hunyuan3d-dit-v2-mini-turbo/model.fp16.safetensors"], ["Modelo: várias vistas", ia + "tencent/Hunyuan3D-2mv/hunyuan3d-dit-v2-mv-turbo/model.fp16.safetensors"], ["Modelo: texto para imagem", ia + "Tencent-Hunyuan/HunyuanDiT-v1.1-Diffusers-Distilled/transformer/diffusion_pytorch_model.safetensors"]]:
		var ok: bool = q[1] != "" and (FileAccess.file_exists(q[1]) or DirAccess.dir_exists_absolute(q[1]))
		var l := rot(q[0], 17)
		l.custom_minimum_size.x = 270
		v.add_child(linha([l, rot("Instalado" if ok else "Falta instalar", 17, Style.GREEN if ok else Style.RED)]))
	var l := rot("Placa de vídeo", 17)
	l.custom_minimum_size.x = 270
	v.add_child(linha([l, rot(RenderingServer.get_video_adapter_name(), 17, Style.TXT)]))


func _acha(d: String, fim: String) -> String:
	for s in [raiz + d] + Array(DirAccess.get_directories_at(raiz + d)).map(func(x: String) -> String: return raiz + d + "/" + x):
		for f in DirAccess.get_files_at(s):
			if f.ends_with(fim):
				return s + "/" + f
	return ""


func _instala(g: String) -> void:
	fila.por("Instalar IA: " + g, "ia/instalar.py", PackedStringArray([g]), true)
	ir("fila")


func _exit_tree() -> void:
	_grava()
