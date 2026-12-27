extends Node
## Teste de ponta a ponta da interface: usa os mesmos botões e funções que a pessoa usa, com trabalhos de verdade.
## Godot --path studio/app -- --teste          as fotos vão para studio/workspace/teste

var s: Control
var pasta := ""
var falhas := 0


func _ready() -> void:
	s = get_parent()
	pasta = s.raiz + "/studio/workspace/teste"
	DirAccess.make_dir_recursive_absolute(pasta)
	_roda.call_deferred()


func ok(c: bool, t: String) -> void:
	print(("OK     " if c else "FALHOU ") + t)
	if not c:
		falhas += 1


func foto(n: String) -> void:
	for i in 6:
		await get_tree().process_frame
	get_viewport().get_texture().get_image().save_png("%s/%s.png" % [pasta, n])


func espera(t: Dictionary, lim := 240.0) -> bool:
	var t0 := Time.get_ticks_msec()
	while t.estado in [Fila.ESPERA, Fila.RODA, Fila.PAUSA] and Time.get_ticks_msec() - t0 < lim * 1000:
		await get_tree().process_frame
	if t.estado != Fila.PRONTO:
		print(s.fila.texto_log(t).right(900))
	return t.estado == Fila.PRONTO


func _roda() -> void:
	await foto("0_inicio")
	s.nova_peca("Teste automático")
	var id: String = s.peca.id
	s.ir("pecas")
	# arquivo recusado e publicação sem licença precisam ser barrados
	s._soltou(PackedStringArray(["C:/nada.txt"]))
	ok("não aceito" in s.info.text, "recusa formato desconhecido")
	s.publica()
	ok("autor" in s.info.text, "não publica sem autor e licença")
	# pausa, continua e cancela de verdade
	var t: Dictionary = s.fila.por("Validar pacotes", "ferramentas/validar.py", PackedStringArray())
	await espera(t)
	ok(t.estado == Fila.PRONTO, "valida os pacotes pela fila")
	var fonte: String = "" if "--sem-ia" in OS.get_cmdline_user_args() else s.raiz + "/studio/workspace/ia/lote_1.png"
	if FileAccess.file_exists(fonte):
		s.usa_imagem(fonte, "frente", false)
		s.peca.detalhe = 256
		await foto("1_malha")
		s.gera_malha()
		t = s.fila.itens[-1]
		while t.pct < 0.1 and t.estado in [Fila.ESPERA, Fila.RODA]:
			await get_tree().process_frame
		s.fila.pausar(t)
		await get_tree().create_timer(1.0).timeout
		var a: float = t.pct
		await get_tree().create_timer(3.0).timeout
		var log1: int = s.fila.texto_log(t).length()
		await get_tree().create_timer(2.0).timeout
		ok(t.estado == Fila.PAUSA and t.pct == a and s.fila.texto_log(t).length() == log1, "pausa congela o trabalho")
		s.fila.pausar(t)
		s.ir("fila")
		await get_tree().create_timer(2.0).timeout
		await foto("2_fila")
		var c: Dictionary = s.fila.por("Outra para cancelar", "ia/gerar3d.py", PackedStringArray(s.fila.itens[-1].args), true)
		ok(await espera(t), "gera a malha pela IA (%.0f s)" % t.seg)
		while c.pct < 0.05 and c.estado in [Fila.ESPERA, Fila.RODA]:
			await get_tree().process_frame
		s.fila.cancelar(c)
		await get_tree().create_timer(1.0).timeout
		ok(c.estado == Fila.CANCELADO and not OS.is_process_running(int(c.pid)), "cancela e encerra o processo")
		s.ir("pecas")
		s.etapa = 2
		s._mostra_etapa()
		await foto("3_tratar")
		s.peca.trat.medida = 1.55
		s.trata()
		ok(await espera(s.fila.itens[-1]), "trata a malha")
		s._desenha_em("frente")
		s.visor.contorno = PackedVector2Array([Vector2(-1, -1), Vector2(1, -1), Vector2(1, -0.29), Vector2(-1, -0.29)])
		var alt: float = s.visor.caixa.size.y
		s.guarda_corte({"on": false})
		ok(await espera(s.fila.itens[-1]), "corta o pé fora")
		await get_tree().create_timer(0.5).timeout
		ok(s.visor.caixa.size.y < alt - 0.2, "a peça ficou menor (%.2f para %.2f m)" % [alt, s.visor.caixa.size.y])
		s._desenha_em("frente")
		s.visor.contorno = PackedVector2Array([Vector2(-0.2, 0.05), Vector2(0.2, 0.05), Vector2(0.2, 0.45), Vector2(-0.2, 0.45)])
		s.visor.capa.queue_redraw()
		await foto("4_contorno")
		s.guarda_recorte({"on": false})
		s.parte()
		ok(await espera(s.fila.itens[-1]), "separa partes e aplica materiais")
		await get_tree().create_timer(0.5).timeout
		s.visor.ver("livre")
		await foto("5_final")
	s.carro = "wolks_tairus_200tsi"
	s.ir("carros")
	s.abrir(s.raiz + "/game/vehicles/wolks_tairus_200tsi/model.glb")
	await foto("6_carros")
	# Wheel Studio: nova roda a partir de outra, mudança com prévia automática e ficha preservada
	s.ir("rodas")
	s.rodas.abre("original")
	var antes := FileAccess.get_file_as_string(s.raiz + "/studio/rodas/original.json")
	s.rodas.nova()
	var rid: String = s.rodas.id
	s.rodas.muda("n", 7)
	s.rodas.muda("curva", 18.0)
	s.rodas.muda("face", "rim_silver")
	await get_tree().create_timer(1.2).timeout
	t = s.fila.itens[-1]
	ok("Prévia" in t.nome and await espera(t), "mudar a ficha gera a prévia da roda (%.0f s)" % t.seg)
	await get_tree().create_timer(0.5).timeout
	ok(absf(s.visor.caixa.size.x - 0.657) < 0.02, "prévia com pneu na medida certa (%.3f m)" % s.visor.caixa.size.x)
	await foto("8_rodas")
	ok(FileAccess.get_file_as_string(s.raiz + "/studio/rodas/original.json") == antes, "a roda de origem não foi alterada")
	DirAccess.remove_absolute("%s/studio/rodas/%s.json" % [s.raiz, rid])
	DirAccess.remove_absolute("%s/studio/workspace/roda_%s.glb" % [s.raiz, rid])
	s.rodas.id = ""
	s.ir("sistema")
	await foto("7_instalacao")
	# o teste não deixa rastro no acervo da pessoa
	s.peca = {}
	for f in DirAccess.get_files_at(s.dir_pecas() + "/" + id):
		DirAccess.remove_absolute("%s/%s/%s" % [s.dir_pecas(), id, f])
	DirAccess.remove_absolute(s.dir_pecas() + "/" + id)
	print("RESULTADO: %d falhas" % falhas)
	get_tree().quit(1 if falhas else 0)
