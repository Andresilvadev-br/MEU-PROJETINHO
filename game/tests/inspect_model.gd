extends SceneTree
## Lista nós, materiais e triângulos do modelo importado.
func _init() -> void:
	var s: PackedScene = load("res://vehicles/wolks_tairus_200tsi/model.glb")
	var r := s.instantiate(); var tot := 0
	for n in r.find_children("*", "", true, false):
		var t := 0; var mats := []
		if n is MeshInstance3D:
			for i in n.mesh.get_surface_count():
				t += (n.mesh.surface_get_array_index_len(i)) / 3; mats.append(n.mesh.surface_get_material(i).resource_name)
		tot += t
		print("%-20s pai=%-10s pos=%s tri=%d %s %s" % [n.name, n.get_parent().name, n.transform.origin.snapped(Vector3.ONE * .001), t, mats, n.get_meta("extras", {}) if n.has_meta("extras") and n.name.begins_with("s") else ""])
	print("TOTAL ", tot); r.free(); quit()
