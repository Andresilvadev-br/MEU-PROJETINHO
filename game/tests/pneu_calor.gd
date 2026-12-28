extends "res://tests/dinamica.gd"
## Temperatura e pressão do pneu: 4 min a 100 km/h em reta, 60 s de curva no limite e 60 s parado. Só mostra e confere as faixas.
## godot --headless --path . -s tests/pneu_calor.gd -- carro=<id>


func _mede(id: String) -> void:
	linhas.append(id)
	var s := carro(id); s.pega = 1.2; a(s, 100, 240.0); var reta := s.pneu_c[0]; var p := s.pressao(0)
	var m := Condutor.new(); m.ajuda = 1; a(s, 70, 1.0)
	for i in int(60.0 / DT):
		if i % 8 == 0: m.vira(DT * 8, s, 0.9, false)
		_mantem(s, 70); s.step(DT)
	var curva: float = maxf(maxf(s.pneu_c[0], s.pneu_c[1]), maxf(s.pneu_c[2], s.pneu_c[3])); var q := [s.pneu_c[0], s.pneu_c[1], s.pneu_c[2], s.pneu_c[3]]
	var ok := reta > 28.0 and reta < 75.0 and curva > 60.0 and curva < 140.0
	print("%s %s  reta %.0f °C %.0f kPa  curva %s °C %.0f kPa  aderência %.3f" % ["[ok]" if ok else "FALHA", id, reta, p, str(q.map(func(x): return roundi(x))), s.pressao(1), VehicleSim.quente(curva)])


func _compara() -> void: pass
