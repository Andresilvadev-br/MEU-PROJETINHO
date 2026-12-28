extends Node
## Quanto cada peça do carro pesa em triângulos e se ela tem versões simplificadas. res://tests/peso_carro.tscn -- carro=<id>
func _ready() -> void:
	var id := "wolks_tairus_200tsi"
	for a in OS.get_cmdline_user_args():
		if a.begins_with("carro="): id = a.get_slice("=", 1)
	var v := VehicleView.new(); get_tree().root.add_child.call_deferred(v); await get_tree().process_frame
	v.setup(VehiclePackage.open(id)); var l := []; var tot := 0; var soma := {}
	for m: MeshInstance3D in v.find_children("*", "MeshInstance3D", true, false):
		var n := 0; var lod := 0
		for i in m.mesh.get_surface_count():
			var ix: Variant = m.mesh.surface_get_arrays(i)[Mesh.ARRAY_INDEX]
			if ix != null: n += ix.size() / 3
			var s: Dictionary = RenderingServer.mesh_get_surface(m.mesh.get_rid(), i); lod = maxi(lod, s.get("lods", []).size())
		tot += n; l.append([n, String(v.get_path_to(m)).get_file(), lod, m.is_visible_in_tree()])
	l.sort_custom(func(a, b): return a[0] > b[0])
	print(id, " total ", tot)
	for x in l.slice(0, 45): print("%8d %s lods=%d vis=%s" % x)
	get_tree().quit()
