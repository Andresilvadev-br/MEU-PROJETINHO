class_name PartLibrary
extends RefCounted
## Peças em pastas: uma peça nova é uma pasta nova, sem mexer em código.
##   res://parts/wheels/<modelo>    desenho da roda; um arquivo por medida, feitos no Wheel Studio
##   res://parts/tires/<linha>      composto do pneu; a malha é montada pela medida
##   res://parts/seats, steering    servem em qualquer carro que tenha o ponto de montagem
##   res://vehicles/<carro>/kits    aerodinâmica e para-choques daquele carro
## Formato em docs/PECAS.md.

const ROOT := "res://parts"
const SCHEMA := "projetinho.part/1"
static var _cache := {}


static func _scan(dir: String) -> Array:
	if _cache.has(dir):
		return _cache[dir]
	var out := []
	if not DirAccess.dir_exists_absolute(dir): _cache[dir] = out; return out          # carro sem kits próprios
	for d in DirAccess.get_directories_at(dir):
		var f := "%s/%s/part.json" % [dir, d]
		if not FileAccess.file_exists(f):
			continue
		var p: Variant = JSON.parse_string(FileAccess.get_file_as_string(f))
		if not p is Dictionary or p.get("schema", "") != SCHEMA or not p.has("id"):
			push_error("Peça ignorada, ficha inválida: " + f)
			continue
		p.dir = "%s/%s" % [dir, d]
		out.append(p)
	out.sort_custom(func(a, b): return [a.get("level", 0), a.name] < [b.get("level", 0), b.name])
	_cache[dir] = out
	return out


static func all(kind: String) -> Array:
	return _scan("%s/%s" % [ROOT, kind])


static func find(kind: String, id: String) -> Dictionary:
	for p in all(kind):
		if p.id == id:
			return p
	return {}


static func mesh_scene(p: Dictionary) -> PackedScene:
	return load("%s/%s" % [p.dir, p.get("model", "model.glb")])


## Roda na medida exata: cada aro e tala tem o próprio arquivo, nada é esticado.
static func rim_scene(design: Dictionary, size: Dictionary) -> PackedScene:
	for z in design.sizes:
		if is_equal_approx(z.rim, size.rim) and is_equal_approx(z.width, size.width):
			return mesh_scene({"dir": design.dir, "model": z.model})
	push_error("%s: sem roda na medida %dx%.1f" % [design.dir, size.rim, size.width])
	return mesh_scene({"dir": design.dir, "model": design.sizes[0].model})


## Acrescenta às opções do carro os bancos, volantes e kits encontrados nas pastas.
static func extend(pkg: VehiclePackage) -> void:
	pkg.extras = {}
	for p in all("seats") + all("steering") + _scan(pkg.dir + "/kits"):
		var o: Dictionary = pkg.customization.get("options", {}).get(p.slot, {})
		if not o.has("values"):
			push_error("%s: o carro não tem a posição %s" % [p.dir, p.slot])
			continue
		o.values[p.id] = [p.name]
		pkg.extras[p.slot + "/" + p.id] = p


# ---------- rodas e pneus viram peças do catálogo de preparação
static func catalog_parts() -> Array:
	var out := []
	for w in all("wheels"):
		for z in w.sizes:
			var t := _num(z.width)
			var q := _part(w, z, "wheels", z.get("id", "wheels_%s_%d_%s" % [w.id, z.rim, t.replace(",", "")]))
			q.name = "Rodas %s %d\"" % [w.name, z.rim]
			q.desc = "%s %dx%s." % [w.desc, z.rim, t]
			q.provides = {"rim": float(z.rim), "width": float(z.width), "design": w.id, "offset": float(z.get("offset", w.get("offset", 40)))}
			q.fits = {"bolt": w.bolt}
			q.visual = {"rim": w.id}
			q.set = {"tire.rim_mass_kg": float(z.rim_mass)}
			q.mass = float(z.rim_mass) * 4.0            # massa do jogo de rodas; o catálogo de cada carro desconta a de série
			out.append(q)
	for l in all("tires"):
		for z in l.sizes:
			var m := parse_size(z.size)
			if m.is_empty():
				push_error("%s: medida de pneu inválida: %s" % [l.dir, z.size])
				continue
			var q := _part(l, z, "tires", z.get("id", "tires_%s_%d_%d_%d" % [l.id, m.width, m.aspect, m.rim]))
			q.name = "Pneus %s %s" % [z.size, String(l.name).to_lower()]
			q.desc = l.desc
			q.price = z.get("price", l.price + (m.rim - 16) * 350 + (m.width - 205) * 20)
			q.mass = TireMesh.massa(m.width, m.aspect, m.rim) * 4.0
			q.provides = {"rim": float(m.rim), "width": float(m.width), "aspect": float(m.aspect), "line": l.id}
			q.set = {"tire.width_mm": m.width, "tire.aspect": m.aspect, "tire.rim_in": m.rim, "tire.mu": z.get("mu", l.mu), "tire.rolling_coef": z.get("rolling", l.rolling), "tire.agua": l.get("agua", 1.0), "tire.terra": l.get("terra", 1.0)}
			q.mul = z.get("mul", l.mul)
			var lim: Array = z.get("width_in", rim_range(m.width, m.aspect))
			q.requires = [
				_need("rim", "==", m.rim, "Pneu aro %d exige roda de %d\"." % [m.rim, m.rim]),
				_need("width", ">=", lim[0], "Roda estreita demais para este pneu."),
				_need("width", "<=", lim[1], "Roda larga demais para este pneu.")]
			out.append(q)
	return out


static func _part(p: Dictionary, z: Dictionary, slot: String, id: String) -> Dictionary:
	return {"id": id, "slot": slot, "name": "", "desc": "", "brand": z.get("brand", p.brand), "price": z.get("price", 0), "mass": z.get("mass", 0.0), "quality": z.get("quality", p.quality), "life": p.life, "level": p.level,
		"set": {}, "mul": {}, "add": {}, "provides": {}, "requires": [], "fits": {}, "sound": {}, "visual": {}, "boost_extra": []}


static func _need(key: String, op: String, v: float, msg: String) -> Dictionary:
	return {"slot": "wheels", "key": key, "op": op, "value": v, "level": "bloqueia", "msg": msg}


static func _num(x: float) -> String:
	return ("%d" % int(x)) if is_equal_approx(x, roundf(x)) else String.num(x, 1).replace(".", ",")


## "225/45 R17" -> largura, perfil e aro.
static func parse_size(s: String) -> Dictionary:
	var re := RegEx.create_from_string("^\\s*(\\d{3})/(\\d{2})\\s*Z?R\\s*(\\d{2})\\s*$")
	var m := re.search(s)
	return {} if m == null else {"width": int(m.get_string(1)), "aspect": int(m.get_string(2)), "rim": int(m.get_string(3))}


## Talas aceitas, em polegadas, pela regra usual de largura do aro sobre a seção do pneu.
static func rim_range(width: int, aspect: int) -> Array:
	var k := [0.70, 0.90] if aspect >= 50 else ([0.78, 0.97] if aspect >= 45 else [0.83, 1.02])
	return [snappedf(width * k[0] / 25.4, 0.5), snappedf(width * k[1] / 25.4, 0.5)]


static func radius_of(tire_id: String) -> float:
	var t: Dictionary = PartsCatalog.part(tire_id).provides
	return TireModel.radius_from_size(t.width, t.aspect, t.rim)


## Pneus que servem na roda e no carro, do diâmetro mais próximo do original para o mais distante.
static func tires_for(pkg: VehiclePackage, wheel_id: String, line := "") -> Array:
	var ref := radius_of(pkg.manifest.stock_build.tires)
	var out := []
	for t in PartsCatalog.in_slot("tires"):
		if line != "" and t.provides.line != line:
			continue
		if not BuildResolver.check(pkg, {"wheels": wheel_id, "tires": t.id}).any(func(i): return i.level == "bloqueia"):
			out.append(t)
	out.sort_custom(func(a, b): return absf(radius_of(a.id) - ref) < absf(radius_of(b.id) - ref))
	return out


## Troca só a roda: escolhe sozinho um pneu que serve, mantendo a linha atual se possível.
static func with_wheel(pkg: VehiclePackage, build: Dictionary, wheel_id: String) -> Dictionary:
	var b := build.duplicate()
	b.wheels = wheel_id
	var line: String = PartsCatalog.part(build.tires).provides.line
	var ok := tires_for(pkg, wheel_id, line)
	if ok.any(func(t): return t.id == build.tires):
		return b
	if ok.is_empty():
		ok = tires_for(pkg, wheel_id)
	if not ok.is_empty():
		b.tires = ok[0].id
	return b
