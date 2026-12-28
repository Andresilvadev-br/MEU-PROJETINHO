extends "res://tests/dinamica.gd"
## Lista roda e pneu que cada carro aceita, com raio, largura e recuo, para conferir folga fora do jogo (studio/ferramentas/bancada/batente.py).
## godot --headless --path . -s tests/medidas.gd -- carro=<id>
func _mede(id: String) -> void:
	var pkg := VehiclePackage.open(id); PartsCatalog.select(pkg); var des: String = PartsCatalog.part(pkg.manifest.stock_build.wheels).provides.design
	for w in PartsCatalog.in_slot("wheels"):
		if w.provides.design != des and w.id != pkg.manifest.stock_build.wheels: continue
		for t in PartLibrary.tires_for(pkg, w.id):
			var b: Dictionary = pkg.manifest.stock_build.duplicate(); b.wheels = w.id; b.tires = t.id
			var r: Dictionary = BuildResolver.resolve(pkg, b)
			print("M;%s;%s;%s;%d;%.4f;%.1f;%.4f;%d" % [id, w.id, t.id, int(w.provides.rim), r.tire.rim_in * .0127 + r.tire.width_mm * r.tire.aspect * 1e-5, r.tire.width_mm, r.chassis.get("wheel_shift", 0.0), int(w.id == pkg.manifest.stock_build.wheels and t.id == pkg.manifest.stock_build.tires)])
