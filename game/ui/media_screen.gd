class_name MediaScreen
extends Control
## Tela da central multimídia vista dentro do carro.

var deck: MediaDeck
var s: Session
var relogio := Callable()          ## hora do mundo; vazio na oficina, que usa a do computador
var _t := 0.0


func _process(dt: float) -> void:
	_t += dt
	if _t > 0.1:
		_t = 0.0
		Cluster.redesenha(self)


func _draw() -> void:
	draw_rect(Rect2(Vector2.ZERO, size), Color("050607"))
	if s == null or deck == null or s.ignition == Session.IGN_OFF and not s.lights.dome:
		return
	draw_set_transform(Vector2.ZERO, 0, size / Vector2(1048, 568))
	var f := Style.font(); var b := Style.font(600)
	var tm := Time.get_time_dict_from_system()
	draw_string(b, Vector2(44, 66), relogio.call() if relogio.is_valid() else "%02d:%02d" % [tm.hour, tm.minute], HORIZONTAL_ALIGNMENT_LEFT, -1, 44, Style.TXT)
	draw_string(f, Vector2(0, 62), "%s   %s" % ["Nivus" if s.pkg == null else String(s.pkg.spec.identity.model), "Diesel" if s.pkg != null and s.pkg.diesel() else "E%d" % roundi(s.state.ethanol * 100.0)], HORIZONTAL_ALIGNMENT_RIGHT, 1004, 28, Style.DIM)
	draw_line(Vector2(44, 92), Vector2(1004, 92), Style.LINE, 2)
	var a := deck.agora()
	if a.capa:                       # capa quadrada ou de vídeo: corta o que sobra para caber no quadro
		var z: Vector2 = a.capa.get_size(); var q := minf(z.x, z.y); draw_texture_rect_region(a.capa, Rect2(44, 126, 250, 250), Rect2((z - Vector2(q, q)) * 0.5, Vector2(q, q)))
	else:
		draw_style_box(Style.box(Color("12331f"), 10), Rect2(44, 126, 250, 250))
		for i in 18:
			var h := (0.25 + 0.75 * absf(sin(a.pos * 5.0 * (1.3 + i * 0.37) + i * 1.9))) * 150.0 if a.tocando else 8.0
			draw_rect(Rect2(66 + i * 11.6, 330 - h, 7, h), Style.GREEN if i % 6 < 4 else Style.YELLOW)
	draw_string(b, Vector2(330, 190), _cabe(b, a.titulo, 46, 674), HORIZONTAL_ALIGNMENT_LEFT, -1, 46, Color.WHITE)
	draw_string(f, Vector2(330, 236), _cabe(f, a.artista, 30, 674), HORIZONTAL_ALIGNMENT_LEFT, -1, 30, Style.DIM)
	if a.dur > 0.0:
		draw_rect(Rect2(330, 292, 674, 8), Color("2b3238")); draw_rect(Rect2(330, 292, 674 * clampf(a.pos / a.dur, 0, 1), 8), Style.GREEN)
		draw_string(f, Vector2(330, 336), PainelSom.tempo(a.pos), HORIZONTAL_ALIGNMENT_LEFT, -1, 24, Style.DIM); draw_string(f, Vector2(330, 336), PainelSom.tempo(a.dur), HORIZONTAL_ALIGNMENT_RIGHT, 674, 24, Style.DIM)
	if a.tem:
		draw_string(f, Vector2(330, 372), ("Tocando" if a.tocando else "Em pausa") + (" no %s" % a.origem if a.origem != "" else ""), HORIZONTAL_ALIGNMENT_LEFT, -1, 24, Style.GREEN if a.tocando else Style.DIM)
	var t := s.telemetry
	var cells := [["Coletor" if s.sim.engine.cfg.aspirated else "Turbo", App.num(t.get("boost", 0.0), 2) + " bar"], ["Água", App.num(t.get("coolant", 0.0)) + " °C"], ["Consumo", App.num(t.get("kml", 0.0), 1) + " km/L" if t.get("kml", 0.0) > 0.1 else App.num(t.get("lph", 0.0), 1) + " L/h"], ["Som", "Notebook"] if deck.notebook() else ["Volume", "%d%%" % roundi(App.settings.volume.Multimidia * 100.0)]]
	for i in 4:
		var x := 44.0 + i * 243.0
		draw_style_box(Style.box(Color("14181b"), 8), Rect2(x, 420, 231, 108)); draw_string(f, Vector2(x + 18, 458), cells[i][0], HORIZONTAL_ALIGNMENT_LEFT, -1, 24, Style.DIM); draw_string(b, Vector2(x + 18, 504), cells[i][1], HORIZONTAL_ALIGNMENT_LEFT, -1, 36, Color.WHITE)
	draw_set_transform(Vector2.ZERO, 0, Vector2.ONE)


## Corta o texto com reticências na largura da tela.
func _cabe(f: Font, t: String, fs: int, w: float) -> String:
	if f.get_string_size(t, HORIZONTAL_ALIGNMENT_LEFT, -1, fs).x <= w: return t
	while t.length() > 1 and f.get_string_size(t + "…", HORIZONTAL_ALIGNMENT_LEFT, -1, fs).x > w: t = t.left(-1)
	return t.strip_edges() + "…"
