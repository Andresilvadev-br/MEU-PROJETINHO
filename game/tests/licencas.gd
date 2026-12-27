## Escreve os avisos de licença do Godot e das bibliotecas embutidas nele: -s tests/licencas.gd -- <arquivo de saída>
extends SceneTree

func _init() -> void:
	var out := FileAccess.open(OS.get_cmdline_user_args()[0], FileAccess.WRITE)
	out.store_string("GODOT ENGINE\n\n" + Engine.get_license_text() + "\n\nCOMPONENTES INCLUÍDOS NO GODOT\n")
	for c: Dictionary in Engine.get_copyright_info():
		out.store_string("\n" + c.name + "\n")
		for p: Dictionary in c.parts:
			for w: String in p.copyright:
				out.store_string("  (c) " + w + "\n")
			out.store_string("  Licença: " + p.license + "\n")
	out.store_string("\nC++/WinRT (na leitura da música do Windows)\n  (c) Microsoft Corporation\n  Licença: Expat\n")
	out.store_string("\n\nTEXTO DAS LICENÇAS\n")
	var l := Engine.get_license_info()
	for k: String in l:
		out.store_string("\n---- " + k + " ----\n" + l[k] + "\n")
	quit()
