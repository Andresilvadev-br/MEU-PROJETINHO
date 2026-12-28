extends Node
## Piloto automático para testar a rua sem janela: segue uma rota pela faixa da direita e confere chão, carga, batidas e comandos.
## godot --headless --fixed-fps 60 --path . res://scenes/rua/mundo.tscn -- --roteiro=rua carro... destino=<id>

var rua: Rua
var o_que := "rua"
var _falhas := 0


func ok(nome: String, v: bool, extra := "") -> void:
	if not v:
		_falhas += 1
	print("%s %s  %s" % ["[ok]   " if v else "[FALHA]", nome, extra])


func _ready() -> void:
	App.settings.re_auto = true
	await get_tree().process_frame
	print("entrada em %d ms, %s" % [rua.tempo_ms, App.vehicle_id])
	if o_que == "rua_fps":
		await _fps()
	elif o_que == "rua_curva":
		await _curva()
	elif o_que == "rua_controle":
		await _controle()
	elif o_que == "rua_musica":
		await _musica()
	elif o_que == "rua_mapa":
		await _mapa_todo()
	elif o_que == "rua_menus":
		await _menus()
	elif o_que == "rua_fotos":
		await _fotos()
	elif rua is Mundo:
		await _mundo(rua)
	else:
		await _pista()
	print("RESULTADO: %d falha(s)" % _falhas)
	rua.pronto = false
	get_tree().quit(1 if _falhas else 0)


func _pista() -> void:
	var p: PistaTeste = rua
	var t := 0.0
	rua.set_process(false)
	while rua.s.sim.vx < 190.0 / 3.6 and t < 60.0 and rua.s.sim.mx < 2300.0:
		await get_tree().process_frame
		_quadro(1.0, 0.0, clampf(-(rua.s.sim.my + 2.4) * 0.05 - rua.s.sim.yaw * 1.5, -.3, .3)); t += 1.0 / 60.0
	while rua.s.sim.vx > 0.2 and t < 90.0:
		await get_tree().process_frame
		_quadro(0.0, 1.0, clampf(-(rua.s.sim.my + 2.4) * 0.05 - rua.s.sim.yaw * 1.5, -.3, .3)); t += 1.0 / 60.0
	print("   ", p.crono.tempos)
	ok("cronômetro mediu a arrancada", p.crono.tempos.has("0-100 km/h") and p.crono.tempos.has("0-402 m"))
	ok("cronômetro mediu a retomada e a frenagem", p.crono.tempos.has("80-120 km/h"), "")
	ok("carro na faixa", absf(rua.s.sim.my + 2.4) < 2.0, "%.1f m" % rua.s.sim.my)
	await _cameras(p)
	await _estragos(p)
	_tempo_vira(p)
	# ré automática
	for i in 200:
		await get_tree().process_frame
		_quadro(0.0, 1.0, 0.0)
	ok("freio segurado engata a ré", rua.s.sim.vx < -0.5 and rua.s.sim.gearbox.selector == Gearbox.Sel.R, "%.1f km/h" % (rua.s.sim.vx * 3.6))
	for i in 240:
		await get_tree().process_frame
		_quadro(1.0, 0.0, 0.0)
	ok("acelerar volta para D", rua.s.sim.vx > 0.5 and rua.s.sim.gearbox.selector == Gearbox.Sel.D, "%.1f km/h" % (rua.s.sim.vx * 3.6))


func _eixo(i: int, v: float) -> void:
	var e := InputEventJoypadMotion.new(); e.device = 0; e.axis = i as JoyAxis; e.axis_value = v; Input.parse_input_event(e); Input.flush_buffered_events()


func _bot(i: int, v: bool) -> void:
	var e := InputEventJoypadButton.new(); e.device = 0; e.button_index = i as JoyButton; e.pressed = v; Input.parse_input_event(e); Input.flush_buffered_events()


func _toca(i: int) -> void:
	_bot(i, true); await _qd(3); _bot(i, false); await _qd(3)


func _qd(n: int) -> void:
	for i in n: await get_tree().process_frame


func _tempo(t: float) -> void:
	await get_tree().create_timer(t).timeout


func _tela(n: String) -> void:
	if DisplayServer.get_name() != "headless":
		get_viewport().get_texture().get_image().save_png("res://tests/out/ctl_%s.png" % n)


## Dirige com um controle simulado: os mesmos avisos que um controle ligado no USB manda ao jogo.
func _controle() -> void:
	var m: Mundo = rua; var c := App.controle; var sim := m.s.sim
	var v := m.mapa.na_faixa(Vector2(5600, 4965), 0.0); m.ceu.muda = false; m.ceu.salta(10.0, "limpo"); await m.viaja(v[0], v[1], v[2])
	_eixo(5, 0.6); await _tempo(0.8)
	_vale(c.em_uso and not m._tecla and absf(sim.pedal - 0.6) < 0.04, "RT pela metade acelera pela metade (%.2f)" % sim.pedal)
	_eixo(5, 1.0); await _tempo(6.0)
	_vale(sim.vx * 3.6 > 45.0 and not sim.handbrake, "acelera e solta o freio de mão sozinho (%.0f km/h)" % (sim.vx * 3.6))
	_eixo(0, 0.05); await _qd(10); _vale(absf(sim.steer) < 0.002, "analógico gasto não puxa a direção")
	_eixo(0, 0.6); await _tempo(0.3); _vale(sim.steer < -0.03, "analógico para a direita vira à direita (%.2f)" % sim.steer); _eixo(0, -0.6); await _tempo(0.5); _vale(sim.steer > 0.03, "e para a esquerda vira à esquerda (%.2f)" % sim.steer); _eixo(0, 0.0)
	_bot(0, true); await _qd(3); var hb := sim.handbrake; _eixo(5, 0.0); _bot(0, false); await _qd(3); _vale(hb and not sim.handbrake, "A segura o freio de mão só enquanto aperta")
	await _toca(1); _vale(not m.parado, "B reduz marcha e não abre a pausa"); m.s.select(Gearbox.Sel.D)
	var cam := m.cam.mode; await _toca(10); _vale(m.cam.mode != cam, "RB troca a câmera")
	m.cam.poe("motorista"); _eixo(5, 0.5); _eixo(2, 1.0); await _tempo(0.7); _vale(m.cam.olhar.x < -90.0, "andando, analógico direito olha para a direita (%.0f°)" % m.cam.olhar.x); _tela("dir")
	_eixo(2, 0.0); _eixo(3, -1.0); await _tempo(0.5); _vale(m.cam.olhar.y > 15.0, "para cima olha para cima (%.0f°)" % m.cam.olhar.y); _eixo(3, 0.0); await _tempo(1.4); _vale(m.cam.olhar.length() < 3.0, "solto, volta para a frente")
	_eixo(5, 0.0); _eixo(4, 1.0); await _tempo(0.4); var vf := sim.vx; var tf := 0.0
	while sim.vx > 3.0 and tf < 8.0: await _qd(1); tf += get_process_delta_time()
	_vale(sim.vx <= 3.0 and (vf - sim.vx) / maxf(tf, 0.1) / 9.81 > 0.45, "LT freia (de %.0f km/h em %.1f s, %.2f g)" % [vf * 3.6, tf, (vf - sim.vx) / maxf(tf, 0.1) / 9.81]); await _tempo(0.5); _eixo(4, 0.0); await _tempo(0.5); m.s.select(Gearbox.Sel.P); await _tempo(0.5)
	_eixo(2, -0.8); _eixo(3, 0.6); await _tempo(0.6); _eixo(2, 0.0); _eixo(3, 0.0); await _tempo(2.0); _vale(m.cam.olhar.x > 30.0 and m.cam.olhar.y < -8.0, "parado, a câmera fica onde foi deixada (%.0f°, %.0f°)" % [m.cam.olhar.x, m.cam.olhar.y]); _tela("dentro")
	await _toca(8); _vale(m.cam.olhar == Vector2.ZERO, "apertar o analógico direito centraliza")
	var l: bool = m.s.lights.low; await _toca(11); _vale(m.s.lights.low != l, "direcional para cima liga o farol")
	var cm := m.hud.comandos; l = m.s.lights.low; _bot(11, true); await _tempo(0.6); _bot(11, false); await _qd(3); _vale(cm.visible and m.s.lights.low == l, "segurar o direcional para cima abre os comandos e não mexe no farol"); _tela("comandos")
	await _toca(12); hb = sim.handbrake; var alto: bool = m.s.lights.high; await _toca(0); _vale(m.s.lights.high != alto and sim.handbrake == hb, "A aciona o escolhido e não puxa o freio de mão")
	var ma := sim.gearbox.selector; await _toca(1); _vale(not cm.visible and not m.parado and sim.gearbox.selector == ma, "B fecha os comandos e não troca marcha"); m.s.lights.high = false
	await _toca(11); _vale(m.s.lights.low != l or alto != m.s.lights.high, "fechado, o toque rápido volta a ser farol")
	# regulagem de volante e banco: segurar o direcional para baixo
	var rg := m.hud.regulagem; var lig: bool = m.s.sim.engine.running; m.cam.poe("perseguicao"); m.car.poe_posto({}); await _qd(4)
	var vol: Node3D = m.car.nodes.steering; var bco: Node3D = m.car.nodes.seat_fl; var v0 := vol.position; var b0 := bco.position; var o0 := m.car.olho()
	_bot(12, true); await _tempo(0.6); _bot(12, false); await _qd(3); _vale(rg.visible and m.s.sim.engine.running == lig and m.cam.mode == "motorista", "segurar o direcional para baixo abre a regulagem, por dentro, e não mexe no motor")
	_bot(14, true); await _tempo(2.0); _bot(14, false); await _qd(3); _vale(absf(m.car.posto.va - 0.035) < 0.0005 and vol.position.y > v0.y + 0.028 and not m.s.lights.right, "segurar para a direita sobe o volante até o fim do curso (%.0f mm) sem ligar a seta" % ((vol.position.y - v0.y) * 1000.0)); _tela("regulagem")
	await _toca(0); _vale(m.car.posto.va == 0.0 and vol.position.is_equal_approx(v0), "A volta o volante ao original")
	await _toca(12); await _toca(14); _vale(m.car.posto.vp > 0.0 and vol.position.x > v0.x, "profundidade traz o volante para perto")
	await _toca(12); await _toca(14); _vale(m.car.olho().y > o0.y and bco.position.y > b0.y, "altura do banco sobe o banco e a visão")
	await _toca(12); await _toca(13); _vale(m.car.olho().x < o0.x and bco.position.x < b0.x and not m.s.lights.left, "banco vai para a frente com a visão, sem ligar a seta")
	await _toca(1); _vale(not rg.visible and not m.parado and m.cam.mode == "perseguicao", "B fecha a regulagem e volta à câmera de antes"); var gd: Dictionary = App.settings.posto.get(m.s.pkg.id, {}); _vale(absf(float(gd.get("ba", 0.0)) - m.car.posto.ba) < 1e-6 and m.car.posto.ba > 0.0, "o ajuste fica guardado para este carro")
	App.settings.posto.erase(m.s.pkg.id); m.car.poe_posto({}); lig = m.s.sim.engine.running; await _toca(12); await _qd(3); _vale(m.s.sim.engine.running != lig or m.s.sim.engine.get("cranking") == true, "toque rápido para baixo continua no motor"); if m.s.sim.engine.running != lig: m.s.toggle_engine()
	for k in ["alerta", "limpador", "luz_teto"]:
		var campo: String = {"alerta": "hazard", "limpador": "wiper", "luz_teto": "dome"}[k]; var era: bool = m.s.lights[campo]; m.aciona(k); _vale(m.s.lights[campo] != era, "comando %s liga" % k); m.aciona(k)
	await _toca(6); await _qd(4); var f := get_viewport().gui_get_focus_owner(); _vale(m.parado and f is Button and f.text == "Continuar", "Menu abre a pausa com Continuar escolhido"); _tela("pausa")
	await _toca(0); await _qd(3); _vale(not m.parado and not sim.handbrake or not m.parado, "A continua o jogo")
	await _toca(4); await _qd(4); _vale(m.parado, "View abre o mapa"); _eixo(2, 1.0); await _tempo(0.4); _eixo(2, 0.0); _tela("mapa"); await _toca(1); await _qd(3); _vale(not m.parado, "B fecha o mapa")
	m.hud.pausa(); await _qd(3); m.hud._config(); await _qd(4)
	var aj: Ajustes = m.hud.root.find_children("*", "Ajustes", true, false)[-1]
	aj._espera_pad = "camera"; aj.monta(); await _qd(3); _bot(2, true); _bot(2, false); await _qd(4)
	_vale(c.texto("camera") == "X" and c.texto("marcha_sobe") == "RB", "trocar o botão da câmera por X passa RB para a marcha"); f = get_viewport().gui_get_focus_owner(); _vale(f != null, "o foco continua na tela depois de trocar")
	for n in m.hud.root.find_children("*", "ScrollContainer", true, false): n.scroll_vertical = 100000
	await _qd(4); _tela("botoes")
	var g := c.exporta(); c.padrao(); _vale(c.exporta().is_empty() and c.texto("camera") == "RB", "volta ao padrão"); c.importa(JSON.parse_string(JSON.stringify(g))); _vale(c.texto("camera") == "X", "a escolha é guardada no salvamento"); c.padrao()
	m.hud._fecha(); _eixo(5, 1.0); await _qd(5); c.id = 0; c._conexao(0, false); await _qd(4); _vale(m.parado and not Input.is_action_pressed("acelerar"), "controle desligado no meio: solta o acelerador e pausa"); _tela("caiu"); m.hud._fecha()


## Curva de verdade no jogo, com o controle simulado: chega na velocidade, vira o analógico até o fim e mede o que a física e a tela fazem.
func _curva() -> void:
	var m: Mundo = rua; var sim := m.s.sim; m.ceu.muda = false; m.ceu.salta(10.0, "limpo"); m.cam.poe("perseguicao")
	# movimento liso: o avanço desenhado em cada quadro tem de ser velocidade x tempo, mesmo com a física em passos fixos de 2 ms
	var r := m.mapa.na_faixa(Vector2(5146, 5130), 0.0); await m.viaja(r[0], r[1], r[2]); m.s.select(Gearbox.Sel.D); sim.handbrake = false; sim.set_speed(100 / 3.6); await _qd(20)
	var q0 := sim.onde(); var p0 := Vector2(sim.mx, sim.my); var com := 0.0; var sem_ele := 0.0; var dt := 0.0
	for i in 120:
		await get_tree().process_frame
		var q1 := sim.onde(); var p1 := Vector2(sim.mx, sim.my); var d := Vector2(sim.vx, sim.vy).length() * dt
		if i < 3: q0 = q1; p0 = p1; dt = minf(get_process_delta_time(), 0.1); continue
		com = maxf(com, absf(q1.distance_to(q0) - d)); sem_ele = maxf(sem_ele, absf(p1.distance_to(p0) - d)); q0 = q1; p0 = p1; dt = minf(get_process_delta_time(), 0.1)        # o sinal sai antes do quadro: este tempo só anda no próximo
	_vale(com < 0.012, "tremor do carro a 100 km/h: %.1f mm por quadro (sem alisar seria %.1f mm)" % [com * 1000, sem_ele * 1000])
	m.hud.tele.visible = true; print(m.hud.tele.grava())
	for q in [[60, 1.0], [80, .25], [80, .5], [80, .75], [80, 1.0], [100, 1.0]]:
		var v := m.mapa.na_faixa(Vector2(5146, 5130), 0.0); await m.viaja(v[0], v[1], v[2]); m.s.select(Gearbox.Sel.D); sim.handbrake = false
		sim.set_speed(float(q[0]) / 3.6); _eixo(5, .4); await _qd(5); var y0 := sim.yaw; var t := 0.0; var pico := 0.0; var mostra := 0.0; var rola := 0.0; var esc := 0; var n := 0; var t50 := -1.0
		_eixo(0, float(q[1]))
		while t < 1.6:
			await _qd(1); t += get_process_delta_time(); n += 1; esc += int(sim.esc_active); pico = maxf(pico, absf(sim.ay) / 9.81); rola = maxf(rola, absf(rad_to_deg(sim.roll - sim.apoio()[2])))
			mostra = maxf(mostra, absf(rad_to_deg(wrapf(sim.yaw - m.cam._rumo, -PI, PI))))
			if t50 < 0.0 and absf(sim.ay) > 5.0: t50 = t
		await RenderingServer.frame_post_draw; get_viewport().get_texture().get_image().save_png("res://tests/out/curva_%d_%d.png" % [q[0], q[1] * 100])
		_eixo(0, 0.0); _eixo(5, 0.0)
		_vale(absf(wrapf(sim.yaw - y0, -PI, PI)) > .12, "%d km/h, analógico %.0f%%: virou %.0f° em 1,6 s, %.2f g, 0,5 g em %.2f s, carroceria %.1f°, carro aparece girado %.1f° na câmera, ESC %d%%, piso %d, pega %.2f, %d quadros" % [q[0], q[1] * 100, rad_to_deg(absf(wrapf(sim.yaw - y0, -PI, PI))), pico, t50, rola, mostra, 100 * esc / n, sim.piso[0], sim.pega, n])
	print(m.hud.tele.grava()); var f := FileAccess.open(m.hud.tele.nome_csv, FileAccess.READ); var cab := f.get_csv_line(); var l1 := f.get_csv_line()
	_vale(cab.size() == l1.size() and m.hud.tele._linhas > 200, "CSV da telemetria: %d colunas, %d linhas" % [cab.size(), m.hud.tele._linhas])


## A central com o que toca no notebook. Precisa do tocador de teste aberto (native/src/tocador.cpp); com outro programa tocando, não mexe em nada.
func _musica() -> void:
	var m: Mundo = rua; var d := m.deck; m.ceu.muda = false; m.ceu.salta(10.0, "limpo"); m.cam.poe("motorista"); m.s.ignition = Session.IGN_ON
	d.play(0); await _tempo(1.0); ok("música do jogo toca", d.playing()); d.muda_fonte("notebook"); await _tempo(2.5)
	var a := d.agora(); ok("a do jogo cala", not d.playing() and d.players[0].stream_paused)
	if a.origem != "tocador":
		ok("tocador de teste aberto", false, a.origem); d.muda_fonte("jogo"); return
	ok("mostra nome, artista e capa", a.titulo != "" and a.artista == "Projetinho Som" and a.capa != null and a.tocando, a.titulo); _tela("som_carro")
	_acao("faixa_prox"); await _tempo(1.5); ok("passa a música pelo teclado", d.agora().titulo != a.titulo, d.agora().titulo); _tela("som_aviso")
	_acao("som"); await _tempo(1.2); ok("pausa pelo teclado", not d.agora().tocando); _acao("som"); await _tempo(1.2); ok("e volta", d.agora().tocando)
	m.s.ignition = Session.IGN_OFF; await _tempo(1.2); ok("desligar o carro pausa", not d.agora().tocando)
	m.s.ignition = Session.IGN_ON; await _tempo(1.2); ok("ligar o carro volta", d.agora().tocando)
	m.hud.pausa(); await _tempo(0.4); m.hud._tela.abre("som"); await _tempo(0.9); _tela("som_painel")
	d.muda_fonte("jogo"); await _tempo(0.6); _tela("som_jogo"); ok("a do jogo volta", d.playing()); m.hud.voltar(); m.hud.voltar()


func _acao(n: String) -> void:
	for v in [true, false]:
		var e := InputEventKey.new(); e.physical_keycode = App.bindings[n].key; e.pressed = v; Input.parse_input_event(e); Input.flush_buffered_events()


## A região inteira numa imagem.
func _mapa_todo() -> void:
	var m: Mundo = rua; await _tempo(1.0); m.hud.abre_mapa(); await _tempo(0.5)
	var g: MapaRua = m.hud.root.find_children("*", "MapaRua", true, false).filter(func(x): return x.grande)[0]; var l := float(m.fluxo.nset * Chao.LADO)
	for c in m.hud._painel.get_children():
		if c != g: c.visible = false
	App.controle._some = 0.0; App.controle._aviso.visible = false
	g.lado = 0.0; g.centro = Vector2(l, l) * 0.5; g.escala = minf(g.size.x, g.size.y) / l; g.queue_redraw(); print("região de %.1f km" % (l / 1000.0)); await _tempo(0.5); _tela("mapa_todo")
	g.centro = Vector2(5600, 4965); g.escala = 0.5; g.queue_redraw(); await _tempo(0.4); _tela("mapa_centro")


## Fotos do painel de direção, da pausa e do mapa.
func _menus() -> void:
	var m: Mundo = rua; m.ceu.muda = false; m.ceu.salta(10.0, "limpo"); m.cam.poe("perseguicao"); await _tempo(1.5); _tela("m_parado")
	_eixo(5, 1.0); await _tempo(5.0); m.hud.toast("Tanque cheio: 12 litros.", "ok"); await _tempo(0.4); _tela("m_andando"); _eixo(5, 0.0); _eixo(4, 1.0); await _tempo(3.0); _eixo(4, 0.0)
	m.hud.pausa(); await _tempo(0.9); _tela("m_pausa"); m.hud._tela.abre("comandos"); await _tempo(0.5); _tela("m_comandos"); m.hud._config(); await _tempo(0.5); _tela("m_config")
	m.hud._da_pausa = true; m.hud.abre_mapa(); await _tempo(0.7); _tela("m_mapa"); m.marca(m.mapa.lugares[3]); await _tempo(0.3); _tela("m_rota")
	m.hud.voltar(); await _tempo(0.4); ok("voltar do mapa cai na pausa", m.hud._tela != null and m.parado); m.hud.voltar(); await _tempo(0.4); ok("e da pausa volta a dirigir", not m.parado and m.hud._painel == null); _tela("m_destino")


func _vale(v: bool, nome: String) -> void:
	ok(nome, v)


## Fotos do mundo com o carro andando: "nome;x;y;hora;clima;câmera;velocidade" depois de fotos=, separadas por |
func _fotos() -> void:
	var m: Mundo = rua; var lista := ""
	for a in OS.get_cmdline_user_args():
		if a.begins_with("fotos="): lista = a.trim_prefix("fotos=")
	m.ceu.corre = false; m.ceu.muda = false
	for f in lista.split("|"):
		var q := f.split(";"); m.ceu.salta(float(q[3]), q[4])
		var v := m.mapa.na_faixa(Vector2(float(q[1]), float(q[2])), float(q[7]) if q.size() > 7 else 0.0)
		await m.viaja(v[0], v[1], v[2]); m.cam.poe(q[5]); m.s.sim.set_speed(float(q[6]) / 3.6)
		if q.size() > 8 and q[8] == "alto": m.s.lights.high = true
		if q.size() > 8 and q[8].begins_with("sujo"):          # sujo1 poeira, sujo2 barro seco, sujo3 barro molhado
			var st: Dictionary = m.s.state; st.sujeira = .75; st.barro = [.35, .35, .35, .35] if q[8] == "sujo1" else [.9, .9, 1.0, 1.0]; st.barro_cor = [.200, .092, .048]; st.umido = 1.0 if q[8] == "sujo3" else 0.0; m._lataria()
		if q.size() > 8 and q[8] == "capo": m.usa()          # o mesmo caminho do botão Y
		var mano := q.size() > 8 and q[8] in ["freia", "derrapa", "patina", "reto", "atola", "enterra"]; var n := (900 if q[8] == "enterra" else 330) if mano else 110
		for i in n:
			var sim := m.s.sim
			var a := m.mapa.na_faixa(Vector2(sim.mx, sim.my) + Vector2.from_angle(sim.yaw) * (8.0 + absf(sim.vx) * 0.5), sim.yaw)
			m.piloto = [clampf((float(q[6]) / 3.6 - sim.vx) * .3, 0.0, 1.0), 1.0 if float(q[6]) == 0.0 else 0.0, clampf(wrapf((Vector2(a[0], a[1]) - Vector2(sim.mx, sim.my)).angle() - sim.yaw, -PI, PI) * 0.9, -0.5, 0.5) if absf(sim.vx) > 1.0 else 0.0]
			if mano and i > 200:                       # manobras, para ver rastro e partícula
				if q[8] == "freia": m.piloto = [0.0, 1.0, 0.0]; sim.handbrake = true
				elif q[8] == "derrapa": m.piloto = [.7, 0.0, .8]; sim.handbrake = i < 250
				elif q[8] == "atola":
					if i < 215: sim.set_speed(0.0)
					m.piloto = [1.0, 0.0, 0.0]
				elif q[8] == "enterra":
					m.piloto = [1.0, 0.0, 0.0]; sim.tcs_on = false
				elif q[8] == "patina": m.piloto = [1.0, .35, 0.0]
			if q.size() > 10: m.cam.olhar = Vector2(float(q[9]), float(q[10]))
			await get_tree().process_frame
		m.s.lights.high = false
		get_viewport().get_texture().get_image().save_png("res://tests/out/rua_%s.png" % q[0]); print("foto ", q[0])
		if OS.get_cmdline_user_args().has("mede"):
			var z := m.s.sim
			for i in 4:
				var w: Node3D = m.car.wheels[i][0]; var am := z.chao.amostra(m.do_jogo(w.global_position).x, m.do_jogo(w.global_position).y, z.heave)
				print("roda %d piso %d chao %.3f gz %.3f afunda %.3f heave %.3f fundo_do_pneu %.3f raio %.3f" % [i, z.piso[i], am.x, z.gz[i], z.afunda[i], z.heave, w.global_position.y - m.car._raio, m.car._raio])
		if q.size() > 8 and q[8] == "capo": m.car.toggle("hood")


## Mede de verdade, com janela: o carro anda sozinho pelo mesmo trecho em cada qualidade e situação. Sem placa de vídeo os números não valem, e o teste avisa.
func _fps() -> void:
	var m: Mundo = rua as Mundo
	var sem := DisplayServer.get_name() == "headless"
	if sem: print("   SEM JANELA: só confere se o medidor funciona. Estes números NÃO são desempenho do jogo.")
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED); Engine.max_fps = 0
	get_window().size = Vector2i(1920, 1080)
	var vp := get_viewport().get_viewport_rid(); RenderingServer.viewport_set_measure_render_time(vp, true)
	var trechos := [["cidade", "caldo", 12.0, "limpo"], ["rodovia", "", 12.0, "limpo"], ["cidade noite chuva", "caldo", 21.5, "temporal"]] if m else [["pista", "", 12.0, "limpo"], ["pista noite chuva", "", 21.5, "temporal"]]
	var linhas := ["qualidade;trecho;fps_medio;fps_1pct_pior;quadro_ms;pior_ms;cpu_render_ms;gpu_ms;logica_ms;fisica_ms;ram_mb;vram_mb;chamadas;mtri"]
	var seg := 2.0 if sem else 12.0
	rua.set_process(false); rua.ceu.corre = false; rua.ceu.muda = false
	var so := Array(OS.get_cmdline_user_args()).filter(func(x): return x.begins_with("so=")).map(func(x): return x.trim_prefix("so="))
	for x in OS.get_cmdline_user_args():      # conjunto=<roda>+<pneu>: mede com outra roda
		if x.begins_with("conjunto="):
			var cj: Dictionary = rua.s.build.duplicate(); cj.wheels = x.get_slice("=", 1).get_slice("+", 0); cj.tires = x.get_slice("+", 1); rua.s.install_set(cj, "teste")
			ok("conjunto montado", rua.s.build.wheels == cj.wheels and rua.s.build.tires == cj.tires, "%s %s" % [rua.s.build.wheels, rua.s.build.tires])
	for q in so if so else ["baixo", "medio", "alto", "ultra"]:
		App.settings.quality = q; rua.qualidade()
		for tr in trechos:
			rua.ceu.salta(tr[2], tr[3])
			if m: await m.viaja(7130.0, 5090.0, 0.0) if tr[1] != "" else await m.viaja(3700.0, 5205.0, 0.0)
			else: rua.s.sim.poe(100.0, -2.4, 0.0)
			rua.set_process(false)
			if m:
				var v := m.mapa.na_faixa(Vector2(rua.s.sim.mx, rua.s.sim.my), 0.0); rua.s.sim.poe(v[0], v[1], v[2])
			var ts := []; var gpu := 0.0; var cpu := 0.0; var log := 0.0; var fis := 0.0
			var ini := Time.get_ticks_usec(); var last := ini; var aquece := 1500000
			while last - ini < seg * 1e6 + aquece:
				await get_tree().process_frame
				var agora := Time.get_ticks_usec(); var dt := (agora - last) / 1.0e6; last = agora
				var sim: VehicleSim = rua.s.sim
				var vire := 0.0; var alvo := 25.0
				if m:
					var f := m.mapa.na_faixa(Vector2(sim.mx, sim.my) + Vector2.from_angle(sim.yaw) * (8.0 + absf(sim.vx) * 0.5), sim.yaw)
					vire = clampf(wrapf((Vector2(f[0], f[1]) - Vector2(sim.mx, sim.my)).angle() - sim.yaw, -PI, PI) * 0.9, -0.5, 0.5); alvo = 27.0 if tr[1] == "" else 13.0
				else: vire = clampf(-(sim.my + 2.4) * 0.05 - sim.yaw * 1.5, -.3, .3)
				rua.piloto = [clampf((alvo - sim.vx) * .3, 0.0, 1.0), clampf((sim.vx - alvo - 1.0) * .2, 0.0, 1.0) if m else 0.0, vire]
				var t0 := Time.get_ticks_usec(); rua._process(minf(dt, 0.1)); var t1 := Time.get_ticks_usec()
				if last - ini > aquece:
					ts.append(dt * 1000.0); log += (t1 - t0) / 1000.0; fis += rua.s.fisica_us / 1000.0
					gpu += RenderingServer.viewport_get_measured_render_time_gpu(vp); cpu += RenderingServer.viewport_get_measured_render_time_cpu(vp) + RenderingServer.get_frame_setup_time_cpu()
			var n := ts.size(); var tot := 0.0
			for x in ts: tot += x
			ts.sort(); var pt: int = maxi(n / 100, 1); var mal := 0.0
			for x in ts.slice(n - pt): mal += x
			linhas.append("%s;%s;%.1f;%.1f;%.2f;%.2f;%.2f;%.2f;%.2f;%.2f;%.0f;%.0f;%d;%.2f" % [q, tr[0], 1000.0 * n / tot, 1000.0 * pt / mal, tot / n, ts[-1], cpu / n, gpu / n, log / n, fis / n, OS.get_static_memory_usage() / 1048576.0, Performance.get_monitor(Performance.RENDER_VIDEO_MEM_USED) / 1048576.0, Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME), Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME) / 1e6])
			print("   ", linhas[-1])
	ok("medidor completou", linhas.size() == 1 + (so.size() if so else 4) * trechos.size())
	if not sem:
		var f := FileAccess.open("user://desempenho_%s.csv" % ("mundo" if m else "pista"), FileAccess.WRITE); f.store_string("\n".join(linhas)); print("   gravado em ", ProjectSettings.globalize_path(f.get_path()))


## Troca por todas as câmeras andando e em curva: nada pode saltar, sumir ou abrir demais.
func _cameras(p: PistaTeste) -> void:
	p.s.sim.poe(100.0, -2.4, 0.0)
	for i in 420:
		await get_tree().process_frame
		_quadro(1.0, 0.0, 0.0)
	var pior := 0.0; var pf := 0.0; var fmin := 180.0; var fmax := 0.0; var giro := 0.0; var bom := true
	var ant: Variant = null; var fa := 0.0; var qa := Quaternion.IDENTITY
	for m in CameraRua.ORDEM:
		p.cam.proxima()
		for i in 70:
			await get_tree().process_frame
			_quadro(0.35, 0.0, 0.10 * sin(i * 0.09))
			var r := p.car.global_transform.affine_inverse() * p.cam.cam.global_transform
			bom = bom and r.is_finite() and r.origin.length() < 16.0
			if ant != null:
				pior = maxf(pior, r.origin.distance_to(ant)); pf = maxf(pf, absf(p.cam.cam.fov - fa)); giro = maxf(giro, rad_to_deg(qa.angle_to(r.basis.get_rotation_quaternion())))
			ant = r.origin; fa = p.cam.cam.fov; qa = r.basis.get_rotation_quaternion(); fmin = minf(fmin, fa); fmax = maxf(fmax, fa)
	ok("câmeras trocam sem salto", bom and pior < 0.75 and pf < 3.0 and giro < 14.0, "maior passo %.2f m, campo %.1f, giro %.1f graus por quadro; campo de %.0f a %.0f" % [pior, pf, giro, fmin, fmax])
	p.cam.poe("perseguicao")


## Todos os climas: chuva por intensidade, pista que molha e seca, raio, noite acesa e volta ao tempo automático.
func _tempo_vira(p: PistaTeste) -> void:
	var c := p.ceu; var h0 := c.hora; var m := {}; var trov := [0]
	c.trovao.connect(func(_d): trov[0] += 1)
	for k in Ceu.CLIMAS:
		c.salta(12.0, k); m[k] = c.molhado
		for i in 600: c.atualiza(0.1, Vector3.ZERO, Vector3.ZERO)
	ok("chuva tem intensidades", m.limpo == 0.0 and m.garoa < m.chuva and m.chuva < m.temporal, str(m))
	c.salta(12.0, "temporal")
	for i in 1200: c.atualiza(0.1, Vector3.ZERO, Vector3.ZERO)
	ok("temporal troveja", trov[0] >= 3, "%d trovões em 2 min" % trov[0])
	c.clima = "limpo"; var t := 0.0
	while c.molhado > 0.0 and t < 900.0:
		c.atualiza(0.1, Vector3.ZERO, Vector3.ZERO); t += 0.1
	ok("pista seca depois da chuva", t > 60.0 and t < 400.0, "%.0f s" % t)
	c.muda = true; var vistos := {}
	for i in 72000:
		if i % 10 == 0: vistos[c.clima] = true
		c._vira -= 0.1
		if c._vira <= 0.0: c.atualiza(0.1, Vector3.ZERO, Vector3.ZERO)
	ok("o tempo muda sozinho", vistos.size() >= 3, str(vistos.keys()))
	c.muda = false; c.salta(0.0, "limpo"); var esc := c.noite
	c.salta(12.0, "limpo")
	ok("noite e dia", esc > 0.95 and c.noite < 0.05)
	c.salta(h0, "limpo")


## Freio de mão risca o chão, batida amassa, barro suja, oficina limpa.
func _estragos(p: PistaTeste) -> void:
	var sim := p.s.sim
	sim.poe(200.0, -2.4, 0.0)
	sim.set_speed(22.0); var n0: int = p.marcas._fila[0][0].multimesh.visible_instance_count
	for i in 200:
		await get_tree().process_frame
		sim.handbrake = i < 90
		_quadro(0.0, 0.0, 0.5 if i < 90 else 0.0)
	ok("freio de mão deixa marca", p.marcas._fila[0][0].multimesh.visible_instance_count > n0 + 8, "%d riscos" % (p.marcas._fila[0][0].multimesh.visible_instance_count - n0))
	sim.batida = 7.0; sim.batida_em = Vector2(1.9, 0.5); sim.batida_dir = Vector2(-1, 0); p.s.state.sujeira = 0.6
	_quadro(0.0, 0.0, 0.0)
	var m: ShaderMaterial = p.car.mats.paint
	ok("batida amassa a frente e a sujeira aparece", p.s.state.lataria.size() == 1 and m.get_shader_parameter("amassos") == 1 and m.get_shader_parameter("dirt") > 0.5, str(p.s.state.lataria))
	p.s.lava_e_desamassa(); p._lataria()
	ok("lavar e desamassar volta ao liso", m.get_shader_parameter("amassos") == 0 and m.get_shader_parameter("dirt") == 0.0)
	sim.handbrake = false; sim.poe(300.0, -2.4, 0.0)


## Um quadro da rua com os comandos do piloto no lugar do teclado.
func _quadro(g: float, b: float, st: float) -> void:
	rua.piloto = [g, b, st]
	rua._process(1.0 / 60.0)


func _mundo(m: Mundo) -> void:
	var destinos := ["posto_mata", "caldo"]
	for a in OS.get_cmdline_user_args():
		if a.begins_with("destino="):
			destinos = Array(a.get_slice("=", 1).split(","))
	ok("setor carregado na largada", m.fluxo.pronto_em(Vector2(m.s.sim.mx, m.s.sim.my), 60.0))
	rua.set_process(false)
	for id in destinos:
		var alvo := {}
		for l in m.mapa.lugares:
			if l.id == id:
				alvo = l
		await _vai(m, alvo)
	if m.lugar.get("tipo", "") == "posto":
		m.s.sim.fuel_l = 5.0; m.usa(); ok("posto enche o tanque", m.s.sim.fuel_l > 30.0, "%.0f L" % m.s.sim.fuel_l)
	for l in m.mapa.lugares:
		if l.tipo == "lava_jato":
			await m.vai_para(l); rua.set_process(false); m.s.sim.set_speed(0.0); m.lugar = l
			m.s.state.sujeira = .8; m.s.state.barro = [.9, .9, .9, .9]; m._lataria()
			var mt: ShaderMaterial = m.car.mats.paint; var sujo: Vector4 = mt.get_shader_parameter("barro"); m.usa(); m._lava(3.0); var meio: float = m.s.state.barro[0]; m._lava(3.1)
			ok("lava-jato limpa o carro aos poucos", sujo.x > .8 and meio < .3 and meio > .01 and m.s.state.barro.max() == 0.0 and m.s.state.sujeira == 0.0 and mt.get_shader_parameter("barro") == Vector4.ZERO, "%.2f no meio" % meio); break
	var antes := [m.s.sim.mx, m.s.sim.my]
	await m.vai_para(m.mapa.lugares[2]); rua.set_process(false)
	ok("ida direta pelo mapa", m.fluxo.pronto_em(Vector2(m.s.sim.mx, m.s.sim.my), 60.0) and Vector2(m.s.sim.mx - antes[0], m.s.sim.my - antes[1]).length() > 100.0, "%.0f, %.0f" % [m.s.sim.mx, m.s.sim.my])


func _vai(m: Mundo, alvo: Dictionary) -> void:
	var sim := m.s.sim
	m.marca(alvo)
	var total := m.falta_rota()
	ok("rota até %s" % alvo.id, m.rota.size() > 1, "%.1f km" % (total / 1000.0))
	# larga já no sentido da rota: a volta no canteiro é manobra de gente, não do piloto
	var i0 := 1
	while i0 < m.rota.size() - 2 and m.rota[i0].distance_to(m.rota[i0 + 1]) < 12.0: i0 += 1
	var o := m.mapa.na_faixa((m.rota[i0] + m.rota[i0 + 1]) * 0.5, (m.rota[i0 + 1] - m.rota[i0]).angle())
	await m.viaja(o[0], o[1], o[2]); m.set_process(false); m.marca(alvo)
	var t := 0.0; var sem := 0; var bat := 0; var ar := 0.0; var top := 0.0; var pior := 0; var preso := 0.0; var buraco := 0.0; var fora := 0; var nq := 0; var custo := 0
	var rastro := []; var rodou := false
	var andou := 0.0; var salto := 0.0; var z0 := sim.heave; var ant := car_pos(m); var locais := {}
	while not m.destino.is_empty() and t < total / 5.0 + 120.0:
		await get_tree().process_frame
		t += 1.0 / 60.0; nq += 1
		var p := Vector2(sim.mx, sim.my)
		# mira na rota, deslocada para a faixa da direita
		var r := m.rota
		var olha := 7.0 + absf(sim.vx) * 0.55
		var mira := _adiante(m, p, r, olha)
		var longe := _adiante(m, p, r, olha + absf(sim.vx) * 2.2 + 12.0)
		var d := mira - p
		var e := wrapf(d.angle() - sim.yaw, -PI, PI)
		var l: float = sim.cfg.chassis.wheelbase
		var st := clampf(atan(2.0 * l * (sin(e) if absf(e) < 1.5 else signf(e)) / maxf(d.length(), 3.0)) / deg_to_rad(sim.cfg.steering.max_wheel_deg), -1.0, 1.0)
		var curva := absf(wrapf((longe - mira).angle() - sim.yaw, -PI, PI)) + absf(e) * 0.5
		var q := m.mapa.perto(p, 60.0)
		var vq: float = MapaRegiao.VEL[q.via.t] if not q.is_empty() else 7.0
		vq = minf(vq, lerpf(30.0, 4.5, clampf(curva / 0.55, 0.0, 1.0)))
		var g := clampf((vq - sim.vx) * 0.35, 0.0, 0.9); var b := clampf((sim.vx - vq - 0.8) * 0.16, 0.0, 0.9)
		m.piloto = [g, b, 0.0, st]
		rastro.append("%.1f,%.1f %3.0f km/h yaw %.3f vira %.3f gás %.2f freio %.2f vy %.2f mira %.3f d %.1f pisos %s fz %s esc %s" % [p.x, p.y, sim.vx * 3.6, sim.yaw, st, sim.pedal, sim.brake, sim.vy, e, d.length(), sim.piso, Array(sim.fz).map(func(q): return int(q)), sim.esc_active])
		if rastro.size() > 90: rastro.pop_front()
		if absf(sim.vy) > 3.0 and not rodou:
			rodou = true; print("   PERDEU O CONTROLE:"); for ir in range(0, rastro.size(), 5): print("     ", rastro[ir])
		var ub := Time.get_ticks_usec()
		var bb := sim.batida
		m._process(1.0 / 60.0)
		custo += Time.get_ticks_usec() - ub; pior = maxi(pior, Time.get_ticks_usec() - ub)
		sim.steer = st
		if bb > 0.8:
			bat += 1
			var kk := "%d,%d" % [int(p.x / 20) * 20, int(p.y / 20) * 20]; locais[kk] = locais.get(kk, 0) + 1
			if locais[kk] == 1:
				print("   bateu em %.1f,%.1f rumo %.2f a %.0f km/h: %s" % [p.x, p.y, sim.yaw, sim.vx * 3.6, m.chao.obstaculos(p.x, p.y, 2.6).slice(0, 3)])
		if not m.chao.setores.has(m.chao.setor_de(p.x, p.y)): sem += 1
		ar = maxf(ar, sim.no_ar); top = maxf(top, sim.vx * 3.6); andou += absf(sim.vx) / 60.0
		if q.is_empty() or q.dist > MapaRegiao.LARGURA[q.via.t] * 0.5 + 2.0:
			fora += 1
			if fora % 60 == 1: print("   fora em %.0f,%.0f a %.0f km/h, deriva %.2f, mira %.2f, piso %s: %s" % [p.x, p.y, sim.vx * 3.6, atan2(sim.vy, maxf(sim.vx, 1.0)), e, Chao.NOMES[sim.piso[0]], "sem via" if q.is_empty() else "%s a %.1f m" % [q.via.t, q.dist]])
		var z := car_pos(m)
		salto = maxf(salto, absf(sim.heave - z0) - absf(sim.vx) / 60.0 * 0.4); z0 = sim.heave
		preso = preso + 1.0 / 60.0 if absf(sim.vx) < 0.7 else 0.0
		if preso > 6.0:
			var ob := m.chao.obstaculos(p.x, p.y, 4.0)
			print("   preso em %.0f,%.0f rumo %.2f, obstáculos %s" % [p.x, p.y, sim.yaw, ob.slice(0, 3)]); break
		if nq % 1800 == 0:
			print("   %4.0f s  %.1f km  %3.0f km/h  %s  falta %.1f km  nós %d  setores %d+%d" % [t, andou / 1000.0, sim.vx * 3.6, m.hud.via, m.falta_rota() / 1000.0, Performance.get_monitor(Performance.OBJECT_NODE_COUNT), m.fluxo.perto.size(), m.fluxo.longe.size()])
	ok("chegou a %s" % alvo.id, m.destino.is_empty(), "%.1f km em %.0f s, máx %.0f km/h" % [andou / 1000.0, t, top])
	ok("chão sempre carregado", sem == 0, "%d quadros sem mapa fino" % sem)
	ok("sem bater na pista", bat == 0, "%d batidas %s" % [bat, locais])
	ok("pista sem degrau", salto < 0.12 and ar < 0.5, "maior salto %.3f m, no ar %.2f s" % [salto, ar])
	ok("dentro da pista", fora < nq * 0.02, "%.1f%% dos quadros fora" % (100.0 * fora / maxi(nq, 1)))
	print("   quadro sem desenho: média %.2f ms, pior %.1f ms; fluxo %s" % [custo / 1000.0 / nq, pior / 1000.0, m.fluxo.medidas])


func car_pos(m: Mundo) -> Vector3:
	return m.car.global_position


## Ponto a seguir. Onde a largura da via muda de repente (saída da rotatória para a rodovia) a faixa salta de lado e o ponto cairia junto do carro: aí olha mais longe.
func _adiante(m: Mundo, p: Vector2, r: PackedVector2Array, dist: float) -> Vector2:
	var x := _na_rota(m, p, r, dist)
	var mais := dist
	while x.distance_to(p) < dist * 0.75 and mais < dist + 24.0:
		mais += 3.0; x = _na_rota(m, p, r, mais)
	return x


func _na_rota(m: Mundo, p: Vector2, r: PackedVector2Array, dist: float) -> Vector2:
	if r.size() < 2:
		return Vector2(m.destino.x, m.destino.y) if not m.destino.is_empty() else p
	var a := r[0]; var ini := 1; var dm := 1.0e9
	for i in range(1, mini(r.size(), 40)):              # começa no trecho em que o carro está, não no primeiro da lista
		var c := Geometry2D.get_closest_point_to_segment(p, r[i - 1], r[i])
		if c.distance_to(p) < dm - 0.01: dm = c.distance_to(p); a = c; ini = i
	var falta := dist
	for i in range(ini, r.size()):
		var k := a.distance_to(r[i])
		if k >= falta and k > 0.01:
			var u := (r[i] - a) / k
			var x := a + u * falta
			var q := m.mapa.perto(x, 12.0)
			var f: float = MapaRegiao.FAIXA[q.via.t] if not q.is_empty() else 6.5        # no encontro da rodovia com a avenida não há via cadastrada
			return x + Vector2(u.y, -u.x) * f
		falta -= k; a = r[i]
	return r[r.size() - 1]
