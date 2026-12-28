extends "res://tests/dinamica.gd"
## Chão mole: quanto afunda, quanto segura, quando atola e se dá para sair. godot --headless --path . -s tests/atola.gd [-- carro=<id>]


func anda(s: VehicleSim, seg: float, pe: float, freio := 0.0) -> float:
	var maior := 0.0
	for i in int(seg / DT):
		s.pedal = pe; s.brake = freio; s.step(DT); maior = maxf(maior, s.afunda[0])
	return maior


func pronto(id: String, tipo: int, agua: float, sorte: float) -> VehicleSim:
	Solo.sorte = sorte
	var s := carro(id, tipo); s.chao.agua = agua
	return s


## Só para o teste, nenhuma é carro do jogo: picape compacta de tração dianteira e picape grande 4x4, com as medidas que mais pesam no barro.
const PICAPES := {
	"picape_pequena": {"m": 1250.0, "ff": .60, "vao": .19, "l": 205, "a": 60, "r": 16, "drive": "fwd", "terra": 1.15, "tr": 0},
	"picape_grande_4x2": {"m": 2160.0, "ff": .55, "vao": .286, "l": 265, "a": 60, "r": 18, "drive": "4x4", "terra": 1.15, "tr": 0},
	"picape_grande_4x4": {"m": 2160.0, "ff": .55, "vao": .286, "l": 265, "a": 60, "r": 18, "drive": "4x4", "terra": 1.15, "tr": 1},
	"picape_grande_reduzida": {"m": 2160.0, "ff": .55, "vao": .286, "l": 265, "a": 60, "r": 18, "drive": "4x4", "terra": 1.15, "tr": 2},
}


func picape(k: String, tipo: int, agua: float, sorte: float) -> VehicleSim:
	if not PICAPES.has(k): return pronto(k, tipo, agua, sorte)
	var s := pronto("jipe_compasso_t270", tipo, agua, sorte); var q: Dictionary = PICAPES[k]; var r: Dictionary = s.cfg.duplicate(true)
	r.chassis.mass = q.m; r.chassis.front_fraction = q.ff; r.chassis.vao = q.vao; r.tire.width_mm = q.l; r.tire.aspect = q.a; r.tire.rim_in = q.r; r.tire.terra = q.terra; r.gearbox.drive = q.drive
	for e in [r.susp_front, r.susp_rear]: e.spring_n_m *= q.m / 1600.0
	s.configure(r); s.poe(0, 0, 0); s.poe_tracao(q.tr)
	return s


## Mesmo atoleiro, mesmo pé, todos os carros: quanto cada um anda em 8 s saindo parado, no melhor pé que o motorista achar.
func _disputa() -> void:
	print("%-26s %s" % ["", "  ".join(["terra molhada", "areia seca   ", "lama         ", "lama na chuva"])])
	var quais: Array = Array(VehiclePackage.list_ids()) + PICAPES.keys()
	for a in OS.get_cmdline_user_args():
		if a.begins_with("so="): quais = [a.get_slice("=", 1)]
	for id in quais:
		var t := []
		for q in [[4, 1.0], [6, 0.0], [10, 0.0], [10, 1.0]]:
			var melhor := 0.0; var preso := 0
			for so in [0.0, 2.0, 5.0]:
				var b := 0.0
				for pe in [.15, .35, .8]:
					var s := picape(id, q[0], q[1], so); anda(s, .6, 0.0, 1.0); var o := s.pos.x; anda(s, 8.0, pe); b = maxf(b, s.pos.x - o)
				melhor += b / 3.0; if b < 3.0: preso += 1
			t.append("%5.1f m %s" % [melhor, "preso %d/3" % preso if preso else "       "])
		print("%-26s %s" % [id, "  ".join(t)])


func _mede(id: String) -> void:
	if OS.get_cmdline_user_args().has("disputa"):
		if linhas.is_empty():
			linhas.append(1); _disputa()
		return
	print("== ", id)
	for q in [[1, 0.0, "asfalto"], [4, 0.0, "terra seca"], [4, 1.0, "terra encharcada"], [0, 0.0, "mato seco"], [0, 1.0, "mato encharcado"], [11, 0.0, "cascalho"], [6, 0.0, "areia seca"], [6, 1.0, "areia molhada"], [10, 0.0, "lama"], [10, 1.0, "lama na chuva"]]:
		var vs := []; var fs := []; var presos := 0
		for k in 5:
			var s := pronto(id, q[0], q[1], k * 1.3)
			s.set_speed(8.0); var f := anda(s, 5.0, .45); vs.append(s.speed_ms() * 3.6); fs.append(f * 100.0)
			if s.speed_ms() < .5: presos += 1
		print("   %-18s entra a 29 km/h, 5 s depois: %s km/h   afunda %s cm   parou em %d de 5" % [q[2], " ".join(vs.map(func(v): return "%.0f" % v)), " ".join(fs.map(func(v): return "%.1f" % v)), presos])
		linhas.append(q[2])
		if q[0] == 1: ok("asfalto não afunda", fs.max() == 0.0)
		if q[0] == 4 and q[1] == 0.0: ok("terra seca quase não afunda", fs.max() < 2.0)
	var s := pronto(id, 10, 1.0, 2.0); anda(s, 1.0, 0.0, 1.0); var antes := s.afunda[0]; anda(s, 8.0, 1.0); var x := s.distance
	print("   parado na lama e pé no fundo 8 s: andou %.1f m, frente em %.0f cm, barriga %.2f" % [x, s.afunda[0] * 100.0, s.barriga])
	ok("patinar cava", s.afunda[0] > antes + .02 or (s.drive == "permanente" and x > 10.0))
	ok("a física não estoura", is_finite(s.heave) and absf(s.speed_ms()) < 40.0)


	# com jeito: ré e frente, pé leve
	var x0 := s.pos.x; var longe := 0.0
	for k in 14:
		s.gearbox.select(Gearbox.Sel.R if k % 2 == 0 else Gearbox.Sel.D, 0.0); anda(s, 1.6, .30); longe = maxf(longe, absf(s.pos.x - x0))
	print("   balançando com pé leve: saiu %.1f m do buraco, fundo agora %.0f cm" % [longe, s.afunda[0] * 100.0])
	for q in [[10, 0.0, "lama"], [10, 1.0, "lama na chuva"], [4, 1.0, "terra encharcada"], [6, 0.0, "areia seca"]]:
		var d := []
		for pe in [.15, .3, .6, 1.0]:
			var t := pronto(id, q[0], q[1], 2.0); anda(t, 1.0, 0.0, 1.0); var o := t.pos.x; anda(t, 6.0, pe); d.append("%.0f%%: %.1f m" % [pe * 100, t.pos.x - o])
		print("   arrancando parado em %s, 6 s: %s" % [q[2], "  ".join(d)])


func _compara() -> void: pass
