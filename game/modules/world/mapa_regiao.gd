class_name MapaRegiao
extends RefCounted
## O que a região sabe de si: ruas, nomes, lugares, rota até um destino e o ponto de pista mais próximo. Não desenha nada.

const LARGURA := {"avenida": 21.6, "avenida_simples": 13.2, "coletora": 10.8, "rua": 8.4, "pedra": 7.4, "simples": 10.0, "terra": 6.6, "br": 25.0, "rotatoria": 13.0, "pista": 12.0, "trilha": 3.8}
const FAIXA := {"avenida": 4.6, "avenida_simples": 2.7, "coletora": 2.4, "rua": 1.9, "pedra": 1.7, "simples": 1.8, "terra": 1.4, "br": 8.9, "rotatoria": 0.0, "pista": 0.0, "trilha": 0.0}      ## do eixo até o meio da faixa da direita
const VEL := {"avenida": 17.0, "avenida_simples": 15.0, "coletora": 13.0, "rua": 9.0, "pedra": 7.0, "simples": 22.0, "terra": 12.0, "br": 30.0, "rotatoria": 8.0, "pista": 10.0, "trilha": 5.0}
const CEL := 128.0
var dados := {}
var vias := []                  ## {n, t, p: PackedVector2Array}
var lugares := []
var _cel := {}                  ## célula -> [[via, trecho]]
var _astar := AStar2D.new()
var _nos := {}


func abre(d: Dictionary) -> void:
	dados = d
	lugares = d.lugares
	for v in d.vias:
		var p := PackedVector2Array()
		for q in v.p:
			p.append(Vector2(q[0], q[1]))
		var i := vias.size()
		vias.append({"n": v.n, "t": v.t, "p": p})
		for k in p.size() - 1:
			var a := p[k]; var b := p[k + 1]
			for cy in range(floori(minf(a.y, b.y) / CEL), floori(maxf(a.y, b.y) / CEL) + 1):
				for cx in range(floori(minf(a.x, b.x) / CEL), floori(maxf(a.x, b.x) / CEL) + 1):
					var c := Vector2i(cx, cy)
					if not _cel.has(c):
						_cel[c] = []
					_cel[c].append([i, k])
	_grafo()


func _no(p: Vector2) -> int:
	var c := Vector2i(p.round())
	if not _nos.has(c):
		_nos[c] = _nos.size()
		_astar.add_point(_nos[c], p)
	return _nos[c]


func _liga(a: int, b: int, peso: float, dupla := true) -> void:
	_astar.connect_points(a, b, dupla)
	_astar.set_point_weight_scale(b, minf(_astar.get_point_weight_scale(b) if _astar.get_point_weight_scale(b) != 1.0 else 9.0, peso))


func _grafo() -> void:
	var soltos := []
	for v in vias:
		var p: PackedVector2Array = v.p
		var peso: float = 30.0 / VEL[v.t]
		var antes := _no(p[0])
		for k in range(1, p.size()):
			var n := _no(p[k])
			if n != antes:
				_liga(antes, n, peso, not v.t in ["rotatoria", "pista"])
			antes = n
		if v.t in ["br", "simples", "terra", "trilha"]:
			soltos.append([v, _no(p[0]), _no(p[p.size() - 1])])
	# estrada encosta na rua pelo meio do cruzamento, sem dividir o mesmo ponto: costura com o nó vizinho de outra via
	for s in soltos:
		var meus := {}
		for q in s[0].p:
			meus[_no(q)] = true
		for ponta in [s[1], s[2]]:
			if _astar.get_point_connections(ponta).size() > 1:          # já divide o ponto com outra via
				continue
			var melhor := -1
			var dm := 110.0
			for k in _nos.values():
				if not meus.has(k):
					var d := _astar.get_point_position(k).distance_to(_astar.get_point_position(ponta))
					if d < dm:
						dm = d; melhor = k
			if melhor >= 0:
				_liga(ponta, melhor, 1.0)


## Ponto de via mais próximo: {via, ponto, dir, dist} ou vazio.
func perto(p: Vector2, raio := 400.0) -> Dictionary:
	var out := {}
	var melhor := raio
	var c := Vector2i((p / CEL).floor())
	for anel in int(raio / CEL) + 2:
		for dy in range(-anel, anel + 1):
			for dx in range(-anel, anel + 1):
				if maxi(absi(dx), absi(dy)) != anel:
					continue
				for q in _cel.get(c + Vector2i(dx, dy), []):
					var v: Dictionary = vias[q[0]]
					var a: Vector2 = v.p[q[1]]; var b: Vector2 = v.p[q[1] + 1]
					var x := Geometry2D.get_closest_point_to_segment(p, a, b)
					var d := x.distance_to(p)
					if d < melhor:
						melhor = d
						out = {"via": v, "ponto": x, "dir": (b - a).normalized(), "dist": d}
		if not out.is_empty() and melhor < anel * CEL:
			break
	return out


## Vaga na faixa da direita, no sentido mais parecido com o rumo pedido: [x, y, rumo].
func na_faixa(p: Vector2, rumo: float) -> Array:
	var q := perto(p, 6000.0)
	if q.is_empty():
		return [p.x, p.y, rumo]
	var d: Vector2 = q.dir
	if d.dot(Vector2.from_angle(rumo)) < 0.0 and not q.via.t in ["rotatoria", "pista"]:
		d = -d
	var o: Vector2 = q.ponto + Vector2(d.y, -d.x) * FAIXA[q.via.t]
	return [o.x, o.y, d.angle()]


func nome_em(p: Vector2) -> String:
	var q := perto(p, 60.0)
	if q.is_empty() or q.dist > LARGURA[q.via.t] * 0.5 + 6.0:
		return ""
	return q.via.n


func cidade_em(p: Vector2) -> String:
	for c in dados.cidades:
		if p.distance_to(Vector2(c.centro[0], c.centro[1])) < c.raio:
			return c.nome
	return dados.nome


func lugar_em(p: Vector2, raio := 16.0) -> Dictionary:
	var melhor := {}
	var dm := 1.0e9
	for l in lugares:
		var d := p.distance_to(Vector2(l.x, l.y))
		if d < raio + float(l.w) * 0.5 and d < dm:
			dm = d; melhor = l
	return melhor


func rota(de: Vector2, para: Vector2) -> PackedVector2Array:
	var a := _astar.get_closest_point(de)
	var b := _astar.get_closest_point(para)
	if a < 0 or b < 0:
		return PackedVector2Array()
	var r := _astar.get_point_path(a, b)
	if r.size() > 0:
		r.append(para)
	return r


## Trechos de via dentro de um quadrado, para o mapa pequeno.
func trechos(centro: Vector2, raio: float) -> Dictionary:
	var out := {}
	var a := Vector2i(((centro - Vector2(raio, raio)) / CEL).floor())
	var b := Vector2i(((centro + Vector2(raio, raio)) / CEL).floor())
	for y in range(a.y, b.y + 1):
		for x in range(a.x, b.x + 1):
			for q in _cel.get(Vector2i(x, y), []):
				out[q[0]] = true
	return out
