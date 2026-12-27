class_name Projetos
extends RefCounted
## Montagens guardadas com nome, por carro. Ficam junto do carro na garagem do modo em uso.


static func lista(s: Session) -> Array:
	if not s.state.has("projetos"):
		s.state.projetos = []
	return s.state.projetos


static func _foto(s: Session, nome: String) -> Dictionary:
	return {"nome": nome, "quando": Time.get_datetime_string_from_system(false, true), "build": s.build.duplicate(true), "custom": s.state.custom.duplicate(true), "ecu_custom": s.state.get("ecu_custom", {}).duplicate(true), "ethanol": s.state.ethanol}


static func _livre(s: Session, nome: String) -> String:
	var usados := lista(s).map(func(p): return p.nome)
	var n := nome
	var i := 2
	while n in usados:
		n = "%s %d" % [nome, i]; i += 1
	return n


static func salva(s: Session, nome: String) -> Dictionary:
	var p := _foto(s, _livre(s, nome.strip_edges() if nome.strip_edges() != "" else "Projeto"))
	lista(s).push_front(p)
	App.mark_dirty()
	return p


static func duplica(s: Session, p: Dictionary) -> void:
	var c := p.duplicate(true)
	c.nome = _livre(s, p.nome)
	lista(s).insert(lista(s).find(p) + 1, c)
	App.mark_dirty()


static func apaga(s: Session, p: Dictionary) -> void:
	lista(s).erase(p)
	App.mark_dirty()


static func fabrica(s: Session) -> Dictionary:
	return {"nome": "Original de fábrica", "build": s.pkg.manifest.stock_build.duplicate(), "custom": {}, "ecu_custom": {}, "ethanol": s.state.ethanol}


static func igual(s: Session, p: Dictionary) -> bool:
	return p.build == s.build and p.custom == s.state.custom and p.ecu_custom == s.state.get("ecu_custom", {})


static func monta(s: Session, p: Dictionary) -> Array:
	var antes: Dictionary = s.state.get("ecu_custom", {})
	s.state.ecu_custom = p.ecu_custom.duplicate(true)
	var b: Dictionary = p.build.duplicate()
	b.merge(s.pkg.manifest.stock_build)          # projeto antigo não conhece as posições de peça mais novas
	var r := s.install_set(b, p.nome)
	if r.any(func(i): return i.level == "bloqueia"):
		s.state.ecu_custom = antes
		return r
	s.state.custom = p.custom.duplicate(true)
	s.set_fuel(float(p.ethanol))
	s.custom_changed.emit()
	return r
