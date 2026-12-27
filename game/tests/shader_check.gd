extends SceneTree
## Compila os desenhos do mundo e mostra o que o leitor de shaders reclamar. Roda sem janela.
func _init() -> void:
	for d in ["res://modules/world/desenho/", "res://modules/render/"]:
		for f in DirAccess.get_files_at(d):
			if not f.ends_with(".gdshader"): continue
			var s: Shader = load(d + f)
			var m := ShaderMaterial.new(); m.shader = s
			print("%s: %d ajustes" % [f, s.get_shader_uniform_list().size()])
	var r := Shader.new(); r.code = "shader_type spatial; void fragment(){ ALBEDO = naoexiste; }"
	print("ERRADO DE PROPÓSITO: ", r.get_shader_uniform_list().size())
	quit()
