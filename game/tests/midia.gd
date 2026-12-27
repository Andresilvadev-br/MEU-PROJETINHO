extends SceneTree
## Lê os controles de mídia do Windows. Com `comanda`, testa pausar, passar e voltar no tocador de teste (tests/tocador.ps1).
var falhas := 0
func _initialize() -> void: _roda()
func ok(n: String, v: bool, x := "") -> void:
	print("[%s] %s  %s" % ["ok" if v else "FALHOU", n, x]); falhas += 0 if v else 1
func _roda() -> void:
	var m: Object = ClassDB.instantiate(&"ProjetinhoMidia"); m.liga(); await create_timer(2.5).timeout
	var e: Dictionary = m.estado(); ok("Windows responde", e.disponivel)
	if "comanda" in OS.get_cmdline_user_args():
		ok("é o tocador de teste", e.titulo in ["Faixa de teste", "Segunda faixa"], e.titulo + " / " + e.app)
		if falhas == 0:
			ok("toca, com artista e duração", e.tocando and e.artista == "Projetinho Som" and e.dur > 1.0, "%.1f de %.1f s" % [e.pos, e.dur])
			var c: PackedByteArray = m.capa(); var im := Image.new(); ok("capa", e.capa > 0 and (im.load_jpg_from_buffer(c) if c[0] == 0xff else im.load_png_from_buffer(c)) == OK, "%s, %d bytes" % [im.get_size(), c.size()])
			m.manda(2); await create_timer(1.2).timeout; ok("pausa", not m.estado().tocando)
			m.manda(1); await create_timer(1.2).timeout; ok("volta a tocar", m.estado().tocando)
			var a: String = m.estado().titulo; m.manda(3); await create_timer(1.8).timeout; ok("próxima", m.estado().titulo != a, m.estado().titulo)
			var p: float = m.estado().pos; await create_timer(1.0).timeout; ok("tempo anda", m.estado().pos != p)
	var t := Time.get_ticks_msec(); m.desliga(); ok("desliga rápido", Time.get_ticks_msec() - t < 2500, "%d ms" % (Time.get_ticks_msec() - t))
	m.liga(); m = null; print("RESULTADO: %d falha(s)" % falhas); quit()      # sai com a leitura ligada, de propósito
