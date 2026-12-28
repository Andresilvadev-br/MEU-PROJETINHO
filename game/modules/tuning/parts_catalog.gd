class_name PartsCatalog
extends RefCounted
## Projetinho Tuning — catálogo de peças e estágios.
## O catálogo é um só; `res://parts/families/<motor>.json` diz o que muda nele para cada família de motor.

const PATH := "res://parts/catalog.json"
const FAMILIES := "res://parts/families"
static var _raw := {}
static var _data := {}
static var _by_id := {}
static var _car := ""


static func data() -> Dictionary:
	if _raw.is_empty():
		_raw = JSON.parse_string(FileAccess.get_file_as_string(PATH))
		_raw.parts.append_array(PartLibrary.catalog_parts())
	if _data.is_empty():
		_data = _raw.duplicate()
		_index()
	return _data


## Passa a mostrar as peças da família de motor deste carro.
static func select(pkg: VehiclePackage) -> void:
	var fam: String = pkg.physics.get("fitment", {}).get("engine_family", "")
	if pkg.id == _car and not _data.is_empty():
		return
	data()
	_car = pkg.id
	_data = _raw.duplicate()
	var path := "%s/%s.json" % [FAMILIES, fam]
	if FileAccess.file_exists(path):
		var f: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(path))
		var out := []
		for p in _raw.parts:
			if p.id in f.get("without", []):
				continue
			var fits: Dictionary = p.fits
			if f.base in fits.get("engine_family", []) or f.gearbox_base in fits.get("gearbox_family", []):
				p = _adapt(p, f)
			out.append(p)
		out.append_array(f.get("extra", []))
		_data.parts = out
		if f.has("stages"):
			_data.stages = f.stages
	var own: Dictionary = pkg.manifest.get("parts", {})          # textos e medidas que são só deste carro
	if not own.is_empty():
		_data.parts = _data.parts.map(func(p): return _overlay(p.duplicate(true), own[p.id]) if own.has(p.id) else p)
	_index()
	for slot in ["wheels", "tires"]:                            # peso mostrado = diferença para o conjunto de fábrica deste carro; a peça de fábrica dele aparece como original, sem preço
		var serie: String = pkg.manifest.get("stock_build", {}).get(slot, "")
		var de_serie: float = _by_id.get(serie, {}).get("mass", 0.0)
		_data.parts = _data.parts.map(func(p):
			if p.slot != slot:
				return p
			var q: Dictionary = p.duplicate()
			q.mass = snappedf(p.mass - de_serie, 0.1)
			if p.id == serie:
				q.price = 0; q.brand = "Original"
			return q)
	_index()


static func _adapt(p: Dictionary, f: Dictionary) -> Dictionary:
	var q := p.duplicate(true)
	if q.fits.has("engine_family"):
		q.fits.engine_family = [f.id]
	if q.fits.has("gearbox_family"):
		q.fits.gearbox_family = [f.gearbox]
	return _overlay(q, f.parts.get(p.id, {}))


static func _overlay(q: Dictionary, o: Dictionary) -> Dictionary:
	for k in o:
		match k:
			"set", "mul", "add", "provides", "sound":
				q[k].merge(o[k], true)
			"needs":
				for r in q.requires:
					r.value = o.needs.get("%s.%s" % [r.slot, r.key], r.value)
			"msg":
				for r in q.requires:
					r.msg = o.msg.get("%s.%s" % [r.slot, r.key], r.msg)
			_:
				q[k] = o[k]
	return q


static func _index() -> void:
	_by_id.clear()
	for p in _data.parts:
		_by_id[p.id] = p


static func part(id: String) -> Dictionary:
	data()
	return _by_id.get(id, {})


static func slots() -> Dictionary:
	return data().slots


static func in_slot(slot: String) -> Array:
	return data().parts.filter(func(p): return p.slot == slot)


static func stage_build(pkg: VehiclePackage, stage: String) -> Dictionary:
	select(pkg)
	var b: Dictionary = pkg.manifest.stock_build.duplicate()
	b.merge(data().stages[stage].parts, true)
	b.merge(pkg.manifest.get("stages", {}).get(stage, {}), true)
	return b


## Descobre a que estágio um conjunto corresponde; "custom" se for uma mistura.
static func stage_of(pkg: VehiclePackage, build: Dictionary) -> String:
	for s in data().stages:
		if stage_build(pkg, s) == build:
			return s
	return "custom"
