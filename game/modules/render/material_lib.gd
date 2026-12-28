class_name MaterialLib
extends RefCounted
## Biblioteca de materiais PBR por nome. O Studio só grava o nome; o visual é definido aqui.

## cor, metal, rugosidade, verniz
const PLAIN := {
	"roof_paint": ["0a0a0b", .3, .16, 1], "clad": ["1d1d1f", 0, .66, 0], "skid": ["8f9194", .85, .40, 0], "gloss_black": ["060607", 0, .10, 1], "black": ["101011", 0, .78, 0], "lamp_dark": ["0b0b0c", .3, .32, 0],
	"chrome": ["cfd2d6", 1, .08, 0], "chrome_dark": ["4d4e51", 1, .20, 0], "emblem": ["dadde0", 1, .16, 0], "emblem_gold": ["d9a53c", 1, .20, 0], "rail": ["17181a", 0, .42, .25], "metal": ["8d8f93", 1, .42, 0], "metal_dark": ["2b2c2e", .7, .5, 0], "spring": ["34363a", .4, .42, .3], "exhaust": ["7d7a76", 1, .38, 0], "plate": ["dcdee0", 0, .38, 0],
	"rim_pocket": ["151516", .2, .22, .9], "rim_satin": ["74767b", .70, .38, .35], "rim_barrel": ["303033", .4, .42, .2], "rim_cap": ["141415", .2, .25, .8], "rim_silver": ["b9babd", .95, .30, .7], "rim_chrome": ["e9eaec", 1, .05, 0], "rim_matte": ["1c1c1d", .2, .62, 0], "rim_black": ["0a0a0b", 0, .10, 1], "rubber_part": ["161616", 0, .6, 0], "disc_hat": ["807e7b", .9, .5, 0], "pad": ["38342f", .1, .85, 0], "caliper": ["8a0f0c", .2, .35, .6], "stitch": ["b3261c", 0, .7, 0], "stitch_light": ["9c9b97", 0, .7, 0], "key": ["1c1d1f", 0, .52, 0], "key_red": ["b01712", 0, .36, .35], "dash_accent": ["57585b", .8, .36, 0], "headliner": ["8f8e8a", 0, .95, 0], "pedal": ["a5a6a8", 1, .4, 0], "jamb": ["5a0806", .4, .38, .5],
	"block": ["9a9a98", .9, .50, 0], "engine_plastic": ["17171a", 0, .46, 0], "cast": ["55504b", .8, .66, 0], "hot": ["6b5644", .9, .55, 0], "hose": ["131314", 0, .6, 0], "hose_sport": ["0f3f9e", 0, .38, 0], "alu": ["b9babd", 1, .36, 0], "yellow": ["d8a108", 0, .4, 0], "red_part": ["a3140f", .2, .38, 0], "belt": ["0c0c0c", 0, .8, 0], "copper": ["b8794f", 1, .35, 0], "white": ["d2d2ce", 0, .5, 0],
	"steel": ["7d7f82", .9, .42, 0], "truss": ["26272a", .5, .5, 0], "duct": ["b0b2b5", .9, .36, 0], "trim_green": ["0a8f46", 0, .38, 0], "trim_yellow": ["f0b90b", 0, .5, 0], "roller": ["8e9092", .6, .36, 0], "roller_groove": ["1a1a1a", .5, .6, 0], "strap": ["d9730d", 0, .85, 0], "machine_green": ["0b6b3f", .1, .34, .3], "machine_red": ["a5130e", .1, .30, .4], "hose_orange": ["d2600c", 0, .6, 0], "hazard": ["f0b90b", 0, .5, 0], "hazard_mark": ["f0b90b", 0, .5, 0],
	"coffee": ["1f0f06", 0, .08, 0], "fabric_dark": ["151517", 0, .92, 0], "headliner_dark": ["2e2e31", 0, .95, 0], "pegboard": ["2f3338", 0, .7, 0], "vise_blue": ["124a99", .1, .35, .3], "handle_red": ["b3140f", 0, .4, 0], "handle_yellow": ["efb40a", 0, .4, 0], "handle_green": ["0f8f3c", 0, .4, 0], "cone_orange": ["ee5a0a", 0, .55, 0], "shutter": ["9a9da1", .2, .45, 0], "ceiling": ["1b1c1e", 0, .95, 0],
}
## torneados: cor, rugosidade, estiramento do brilho, verniz, marcas por metro, força da marca
const TORNO := {"rim_face": ["d6d8db", .33, .55, .5, 1300.0, .40], "disc": ["b4b4b6", .36, .65, 0.0, 1100.0, 1.0]}
## emissivos: cor e energia inicial
const GLOW := {"light_low": ["e8f0ff", 0.0], "light_high": ["e8f0ff", 0.0], "light_drl": ["eef4ff", 0.0], "light_tail": ["ff1408", 0.0], "light_brake": ["ff1408", 0.0], "light_reverse": ["f4f4f4", 0.0], "light_dome": ["ffdfb0", 0.0], "ambient": ["2f8cff", 0.0], "led": ["f5f9ff", 7.0], "led_green": ["20ff60", 3.0], "icon": ["e4e8ee", 0.35], "icon_green": ["22c84c", 0.5], "icon_red": ["ff2a1c", 0.5], "window_sky": ["7fa8d8", 1.1]}
## vidros e lentes: cor, opacidade, rugosidade
const GLASS := {"glass_front": ["0c1110", .16, .02], "glass_side": ["080a0a", .42, .02], "lens_clear": ["dfe6ee", .10, .03], "lens_red": ["2c0305", .74, .04], "coolant": ["d8607f", .72, .15]}
## superfícies com ruído: cor, cor 2, rugosidade, metal, escala, contraste, relevo, escala do relevo, extras
const SURF := {
	"leather": ["1b1b1d", "121214", .50, 0, 14.0, .3, .35, 700.0, {}], "leather_accent": ["55565a", "45464a", .52, 0, 14.0, .3, .35, 700.0, {}], "fabric": ["38383c", "2a2a2e", .95, 0, 40.0, .5, .5, 1400.0, {}], "dash_soft": ["1e1e20", "161618", .64, 0, 10.0, .2, .30, 900.0, {}], "dash_hard": ["232325", "1b1b1d", .58, 0, 10.0, .2, .22, 1100.0, {}], "carpet": ["131315", "0a0a0b", 1.0, 0, 60.0, .8, .8, 900.0, {}], "rubber": ["151516", "0e0e0f", .86, 0, 12.0, .4, .12, 500.0, {}],
	"floor": ["77797b", "5d5f61", .34, 0, 1.6, .5, 0.0, 1.0, {"stain": 1.0, "world": 1.0}], "wall": ["d9dbd9", "cfd1cf", .82, 0, 2.0, .3, .10, 160.0, {"brick": 1.0, "world": 1.0}], "deck": ["55585c", "404246", .46, .15, 4.0, .6, 0.0, 1.0, {"tread": 1.0, "world": 1.0}], "wood": ["8a5a32", "6b4222", .5, 0, 5.0, .8, .1, 200.0, {"world": 1.0}], "cardboard": ["a67b4d", "94693d", .9, 0, 6.0, .4, .1, 300.0, {"world": 1.0}],
}


static func make(name: String) -> Material:
	if name == "paint":
		var s := ShaderMaterial.new()
		s.shader = preload("res://modules/render/paint.gdshader")
		return s
	if name == "light_turn":
		var b := ShaderMaterial.new()
		b.shader = preload("res://modules/render/blinker.gdshader")
		return b
	if name == "rubber":
		var b := ShaderMaterial.new()
		b.shader = preload("res://modules/render/pneu.gdshader")
		return b
	if TORNO.has(name):
		var d: Array = TORNO[name]
		var m := ShaderMaterial.new()
		m.shader = preload("res://modules/render/torneado.gdshader")
		var keys := ["albedo_color", "rough", "anis", "verniz", "passo", "marca"]
		for i in 6:
			m.set_shader_parameter(keys[i], Color(d[i]) if i == 0 else float(d[i]))
		return m
	if SURF.has(name):
		var d: Array = SURF[name]
		var m := ShaderMaterial.new()
		m.shader = preload("res://modules/render/surface.gdshader")
		var keys := ["col", "col2", "rough", "metal", "scale", "contrast", "bump", "bump_scale"]
		for i in 8:
			m.set_shader_parameter(keys[i], Color(d[i]) if i < 2 else float(d[i]))
		m.set_shader_parameter("world", 0.0)
		for k in d[8]:
			m.set_shader_parameter(k, d[8][k])
		return m
	var m := StandardMaterial3D.new()
	m.resource_name = name
	if PLAIN.has(name):
		var d: Array = PLAIN[name]
		m.albedo_color = Color(d[0])
		m.metallic = d[1]
		m.roughness = d[2]
		if d[3] > 0:
			m.clearcoat_enabled = true
			m.clearcoat = d[3]
			m.clearcoat_roughness = 0.05
		if name in ["black", "gloss_black", "clad", "roof_paint"]:              # molduras e faixa do vidro também aparecem por dentro da cabine
			m.cull_mode = BaseMaterial3D.CULL_DISABLED
	elif GLASS.has(name):
		var d: Array = GLASS[name]
		var c := Color(d[0])
		c.a = d[1]
		m.albedo_color = c
		m.roughness = d[2]
		m.metallic_specular = 0.6
		m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		m.cull_mode = BaseMaterial3D.CULL_DISABLED if name.begins_with("glass") else BaseMaterial3D.CULL_BACK
	elif GLOW.has(name):
		var d: Array = GLOW[name]
		m.albedo_color = Color(d[0]).darkened(0.35)
		m.roughness = 0.35
		m.emission_enabled = true
		m.emission = Color(d[0])
		m.emission_energy_multiplier = d[1]
	elif name == "trim_silver":
		m.albedo_color = Color("c9cbcd")
		m.metallic = 0.75
		m.roughness = 0.24
	elif name == "mirror":
		m.albedo_color = Color("e6e9ec")
		m.metallic = 1.0
		m.roughness = 0.02
	else:
		push_error("Material sem definição: " + name)
		m.albedo_color = Color.MAGENTA
	return m


## Aplica os materiais em todas as malhas; um conjunto por veículo ou cena.
static func apply(root: Node, set_: Dictionary) -> void:
	for n: MeshInstance3D in root.find_children("*", "MeshInstance3D", true, false):
		for i in n.mesh.get_surface_count():
			var src := n.mesh.surface_get_material(i)
			var key := src.resource_name if src else ""
			if not set_.has(key):
				set_[key] = make(key)
			n.set_surface_override_material(i, set_[key])
