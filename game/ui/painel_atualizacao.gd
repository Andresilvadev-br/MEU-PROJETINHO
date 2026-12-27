class_name PainelAtualizacao
extends PanelContainer
## Aviso de versão nova no menu: novidades, tamanho do download, progresso e reabertura automática.

var a: Atualizador
var v := VBoxContainer.new()
var pb: ProgressBar
var txt: Label
var fechado := false


func setup(at: Atualizador) -> void:
	a = at
	set_anchors_preset(Control.PRESET_TOP_RIGHT)
	grow_horizontal = Control.GROW_DIRECTION_BEGIN
	offset_left = -608; offset_right = -48; offset_top = 48
	custom_minimum_size.x = 560
	add_theme_stylebox_override("panel", Style.box(Style.PANEL, 16, 1, Style.GREEN, 28)); material = Kit.vidro(0.88)
	Kit.entra(self, Vector2(60, 0), 0.4, 0.35)
	v.add_theme_constant_override("separation", 12)
	add_child(v)
	a.mudou.connect(monta)
	monta()


static func novidades() -> Array:
	var j: Variant = JSON.parse_string(FileAccess.get_file_as_string("res://novidades.json"))
	return j if j is Array else []


func monta() -> void:
	for c in v.get_children():
		v.remove_child(c); c.queue_free()
	pb = null
	visible = not fechado
	match a.estado:
		Atualizador.DISPONIVEL:
			_tit("Versão %s disponível" % a.info.versao)
			_itens(a.info.get("novidades", []))
			v.add_child(Style.para("Você está na %s. Vai baixar %s MB. Seus carros, peças e ajustes continuam iguais." % [Atualizador.versao(), App.num(maxf(a.baixar_mb, 0.1), 1)], 17))
			_bot([["Atualizar agora", a.atualizar], ["Depois", _fecha]])
		Atualizador.BAIXANDO:
			_tit("Atualizando para a %s" % a.info.versao)
			pb = ProgressBar.new(); pb.custom_minimum_size.y = 16; pb.show_percentage = false; pb.max_value = 1.0; pb.step = 0.001
			v.add_child(pb)
			txt = Style.para("", 17); v.add_child(txt)
			v.add_child(Style.para("O jogo reabre sozinho quando terminar.", 17))
		Atualizador.REABRINDO:
			_tit("Reabrindo o jogo atualizado")
		Atualizador.ERRO:
			if a.info.is_empty():                       # sem internet: não incomoda ninguém
				visible = false
				return
			_tit("Não deu para atualizar")
			v.add_child(Style.para(a.erro, 18, Style.TXT))
			_bot([["Tentar de novo", func() -> void: a.procurar()], ["Fechar", _fecha]])
		_:
			var n := novidades()
			if a.acabou_de_atualizar and not n.is_empty():
				_tit("Atualizado para a versão %s" % Atualizador.versao())
				_itens(n[0].itens)
				_bot([["Vamos lá", _fecha]])
			else:
				visible = false


func _process(_d: float) -> void:
	if pb:
		pb.value = a.pct
		txt.text = "%s de %s MB" % [App.num(a.pct * a.baixar_mb, 1), App.num(a.baixar_mb, 1)]


func _fecha() -> void:
	fechado = true
	visible = false


func _tit(t: String) -> void:
	v.add_child(Style.label(t, 28, Style.TXT, 700))


func _itens(l: Array) -> void:
	for t in l.slice(0, 8):
		v.add_child(Style.para("•  " + str(t), 18, Style.TXT))


func _bot(l: Array) -> void:
	var h := HBoxContainer.new()
	h.add_theme_constant_override("separation", 12)
	for q in l:
		var b := Style.principal(q[0], q[1]) if q == l[0] else Style.button(q[0], q[1]); b.custom_minimum_size = Vector2(200, 46)
		h.add_child(b)
	v.add_child(h)
