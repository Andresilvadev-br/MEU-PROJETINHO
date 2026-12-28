class_name VehiclePackage
extends RefCounted
## Projetinho Spec — carrega e valida um pacote de veículo.
## O núcleo do jogo só conhece este formato: um carro novo é uma pasta nova em res://vehicles.

const ROOT := "res://vehicles"
const SUPPORTED := {
	"projetinho.vehicle": 1, "projetinho.spec": 1, "projetinho.physics": 1,
	"projetinho.ecu": 1, "projetinho.sound": 1, "projetinho.acustica": 1, "projetinho.customization": 1,
	"projetinho.animations": 1, "projetinho.license": 1,
}
const REQUIRED_SPEC := [
	"engine.displacement_cc", "engine.cylinders", "engine.compression_ratio", "engine.idle_rpm",
	"engine.redline_rpm", "engine.cut_rpm", "transmission.ratios", "transmission.final_drive",
	"transmission.drive", "mass.kerb_kg", "dim.wheelbase_mm", "fuel.tank_l", "aero.cd",
]

var id := ""
var dir := ""
var manifest := {}
var spec := {}
var physics := {}
var ecu := {}
var sound := {}
var customization := {}
var animations := {}
var license := {}
var extras := {}                 ## bancos, volantes e kits achados nas pastas: "posição/id" -> ficha
var errors: PackedStringArray = []


static func list_ids() -> PackedStringArray:
	var out: PackedStringArray = []
	for d in DirAccess.get_directories_at(ROOT):
		var pedido := OS.has_feature("editor") and ("--carro=" + d) in OS.get_cmdline_user_args()      # teste pedindo pelo nome um carro ainda em obra
		if FileAccess.file_exists("%s/%s/vehicle.json" % [ROOT, d]) and (pedido or not FileAccess.file_exists("%s/%s/EM_OBRA" % [ROOT, d])):      # carro inacabado não aparece na garagem
			out.append(d)
	return out


## Só o necessário para listar o carro, sem carregar o pacote inteiro.
static func summary(vehicle_id: String) -> Dictionary:
	var d := "%s/%s/" % [ROOT, vehicle_id]
	var m: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(d + "vehicle.json"))
	var v: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(d + m.files.spec)).get("values", {})
	var g := func(k: String) -> Variant: return v[k]["v"] if v.has(k) else null
	return {"id": vehicle_id, "name": m.display_name, "power_cv": float(v.get("engine.power_diesel_kw", v.get("engine.power_ethanol_kw", {"v": 0.0}))["v"]) * 1.35962, "torque_nm": g.call("engine.torque_nm"), "mass": g.call("mass.kerb_kg"),
		"litres": g.call("engine.displacement_cc") * 0.001, "turbo": g.call("engine.aspiration") == "turbo", "type": g.call("transmission.type"), "gears": g.call("transmission.ratios").size()}


static func open(vehicle_id: String) -> VehiclePackage:
	var p := VehiclePackage.new()
	p.id = vehicle_id
	p.dir = "%s/%s" % [ROOT, vehicle_id]
	p.manifest = p._read("vehicle.json", "projetinho.vehicle")
	var files: Dictionary = p.manifest.get("files", {})
	for key in ["spec", "physics", "ecu", "sound", "customization", "animations", "license"]:
		if files.has(key):
			p.set(key, p._read(files[key], "projetinho." + key))
	if FileAccess.file_exists(p.dir + "/acustica.json"):
		p.sound["acustica"] = p._read("acustica.json", "projetinho.acustica")
	if not p.physics.get("engine", {}).get("aspirated", false) and not p.physics.get("engine", {}).get("diesel", false) and p.manifest.has("stock_build") and not p.manifest.stock_build.has("relief"):
		p.manifest.stock_build["relief"] = "bov_stock"          # todo carro turbo sai de fábrica com a válvula que devolve o ar
	p._validate()
	PartLibrary.extend(p)
	return p


func model_path() -> String:
	return "%s/%s" % [dir, manifest.get("files", {}).get("model", "model.glb")]


func value(path: String, fallback: Variant = null) -> Variant:
	var entry: Variant = spec.get("values", {}).get(path)
	return entry["v"] if entry is Dictionary else fallback


func entry(path: String) -> Dictionary:
	return spec.get("values", {}).get(path, {})


func diesel() -> bool:
	return physics.get("engine", {}).get("diesel", false)


## Potência de fábrica em kW; nos flex, com etanol.
func potencia_kw() -> float:
	return value("engine.power_diesel_kw", value("engine.power_ethanol_kw", 0.0))


func full_name() -> String:
	return manifest.get("display_name", id)


func is_valid() -> bool:
	return errors.is_empty()


func _read(file: String, schema: String) -> Dictionary:
	var path := "%s/%s" % [dir, file]
	if not FileAccess.file_exists(path):
		errors.append("Arquivo ausente: " + file)
		return {}
	var data: Variant = JSON.parse_string(FileAccess.get_file_as_string(path))
	if not data is Dictionary:
		errors.append("JSON inválido: " + file)
		return {}
	var parts := String(data.get("schema", "")).split("/")
	if parts.size() != 2 or parts[0] != schema:
		errors.append("Esquema inesperado em %s: %s" % [file, data.get("schema", "-")])
	elif int(parts[1]) > SUPPORTED[schema]:
		errors.append("%s usa a versão %s, mais nova que a suportada" % [file, parts[1]])
	return data


func _validate() -> void:
	for key in REQUIRED_SPEC:
		if value(key) == null:
			errors.append("Ficha técnica sem o campo obrigatório: " + key)
	var sources: Dictionary = spec.get("sources", {})
	for key in spec.get("values", {}):
		var e: Dictionary = spec["values"][key]
		if not sources.has(e.get("ref", "")):
			errors.append("Parâmetro sem fonte registrada: " + key)
		if not e.get("conf", "") in ["confirmado", "derivado", "estimado"]:
			errors.append("Parâmetro sem grau de confiança: " + key)
