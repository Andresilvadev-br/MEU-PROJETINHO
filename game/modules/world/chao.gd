class_name Chao
extends RefCounted
## O chão visto pela física: altura e tipo de piso lidos direto dos mapas dos setores, sem colisor de motor físico.
## Por isso não existe "colisão que ainda não carregou": sem o setor, vale o mapa grosso da região inteira, que está sempre na memória.
## Coordenadas da simulação: x leste, y norte, z para cima, em metros.

const LADO := 256.0             ## tamanho do setor
const PASSO := 2.0              ## malha de altura
const N := 129                  ## pontos por lado
const NS := 256                 ## piso: 1 m por ponto
const GUIA := 0.15              ## altura da calçada
## piso: [aderência, aderência molhado, resistência à rolagem, irregularidade em m, comprimento da onda em m]
const PISOS := [
	[0.55, 0.42, 4.5, 0.016, 1.3],     # 0 grama e mato
	[1.00, 0.74, 1.0, 0.0008, 0.9],    # 1 asfalto novo
	[0.95, 0.68, 1.1, 0.003, 0.7],     # 2 asfalto gasto
	[0.82, 0.54, 1.7, 0.007, 0.32],    # 3 paralelepípedo
	[0.66, 0.44, 2.6, 0.012, 0.8],     # 4 terra batida
	[0.92, 0.66, 1.2, 0.002, 0.5],     # 5 calçada
	[0.45, 0.50, 9.0, 0.014, 1.1],     # 6 areia
	[0.90, 0.60, 1.0, 0.0005, 0.9],    # 7 concreto
	[0.50, 0.40, 14.0, 0.0, 1.0],      # 8 água rasa
	[0.95, 0.68, 1.1, 0.003, 0.7],     # 9 lombada
	[0.42, 0.30, 11.0, 0.018, 1.6],    # 10 lama
	[0.62, 0.52, 2.9, 0.010, 0.35],    # 11 cascalho
]
const NOMES := ["mato", "asfalto", "asfalto gasto", "paralelepípedo", "terra", "calçada", "areia", "concreto", "água", "lombada", "lama", "cascalho"]
var setores := {}               ## Vector2i -> dados do setor (ver SetorDados)
var macro_h := PackedFloat32Array()
var macro_n := 0
var macro_passo := 16.0
var origem := Vector2.ZERO      ## canto sudoeste da região
var agua := 0.0                 ## 0 seco, 1 encharcado


func setor_de(x: float, y: float) -> Vector2i:
	return Vector2i(floori((x - origem.x) / LADO), floori((y - origem.y) / LADO))


## Altura da pista onde há dois andares, tabuleiro de ponte ou piso de túnel. Fora deles, um número alto: vale o que estiver por cima.
func nivel(x: float, y: float) -> float:
	var s: Variant = setores.get(Vector2i(floori((x - origem.x) / LADO), floori((y - origem.y) / LADO)))
	if s == null or (s.d as PackedFloat32Array).is_empty():
		return 1.0e6
	var fx := fposmod(x - origem.x, LADO) / LADO * (N - 1); var fy := fposmod(y - origem.y, LADO) / LADO * (N - 1)
	var z: float = s.d[mini(roundi(fy), N - 1) * N + mini(roundi(fx), N - 1)]
	return z if z > -500.0 else 1.0e6


## Verdadeiro dentro de um túnel: existe piso de baixo e o morro está por cima do carro.
func em_tunel(x: float, y: float, z: float) -> bool:
	var n := nivel(x, y)
	return n < 1.0e5 and absf(n - z) < 3.0 and amostra(x, y, 1.0e6).x > z + 4.0


## Devolve altura, piso. perto_z escolhe entre o tabuleiro da ponte e o que passa embaixo.
func amostra(x: float, y: float, perto_z: float) -> Vector2:
	var rx := (x - origem.x) / LADO
	var ry := (y - origem.y) / LADO
	var sx := floori(rx)
	var sy := floori(ry)
	var s: Variant = setores.get(Vector2i(sx, sy))
	if s == null:
		return Vector2(_macro(x, y), 0.0)
	var fx := (rx - sx) * (N - 1)
	var fy := (ry - sy) * (N - 1)
	var ix := mini(int(fx), N - 2)
	var iy := mini(int(fy), N - 2)
	var tx := fx - ix
	var ty := fy - iy
	var k := iy * N + ix
	var h: PackedFloat32Array = s.h
	var z := (h[k] * (1.0 - tx) + h[k + 1] * tx) * (1.0 - ty) + (h[k + N] * (1.0 - tx) + h[k + N + 1] * tx) * ty
	var piso: int = (s.p as PackedByteArray)[mini(int((ry - sy) * NS), NS - 1) * NS + mini(int((rx - sx) * NS), NS - 1)]
	if piso == 5:
		z += GUIA
	elif piso == 9:
		z += _lombada((rx - sx) * LADO, (ry - sy) * LADO, s.lomb)
	var d: PackedFloat32Array = s.d
	if not d.is_empty():
		var a := d[k]; var b := d[k + 1]; var c := d[k + N]; var e := d[k + N + 1]
		if a > -500.0 and b > -500.0 and c > -500.0 and e > -500.0:
			var zd := (a * (1.0 - tx) + b * tx) * (1.0 - ty) + (c * (1.0 - tx) + e * tx) * ty
			# dos dois andares vale o mais perto de onde a roda está: serve para ponte, viaduto, túnel e para quem passa por cima do morro
			if absf(zd - perto_z) < absf(z - perto_z) + 0.3:
				return Vector2(zd, 1.0)
	return Vector2(z, piso)


static func _lombada(x: float, y: float, l: PackedFloat32Array) -> float:
	for i in l.size() / 5:
		var dx := x - l[i * 5]
		var dy := y - l[i * 5 + 1]
		var a := dx * l[i * 5 + 2] + dy * l[i * 5 + 3]
		if absf(a) < 1.85 and dx * dx + dy * dy < 60.0:
			var c := cos(PI * a / 3.7)
			return 0.08 * c * c
	return 0.0


func _macro(x: float, y: float) -> float:
	if macro_n == 0:
		return 0.0
	var fx := clampf((x - origem.x) / macro_passo, 0.0, macro_n - 1.001)
	var fy := clampf((y - origem.y) / macro_passo, 0.0, macro_n - 1.001)
	var ix := int(fx)
	var iy := int(fy)
	var tx := fx - ix
	var ty := fy - iy
	var k := iy * macro_n + ix
	return lerpf(lerpf(macro_h[k], macro_h[k + 1], tx), lerpf(macro_h[k + macro_n], macro_h[k + macro_n + 1], tx), ty)


## Relevo miúdo do piso, sempre igual no mesmo lugar.
static func ruido(x: float, y: float, onda: float) -> float:
	var u := x / onda
	var v := y / onda
	return (sin(u * 6.283 + 1.7 * sin(v * 2.9)) + sin(v * 5.71 + 1.3 * sin(u * 3.3)) + 0.6 * sin((u + v) * 11.9)) * 0.38


func aderencia(piso: int) -> float:
	var p: Array = PISOS[piso]
	return lerpf(p[0], p[1], agua)


## Obstáculos perto do ponto: [cx, cy, meia medida ao longo, meia medida através, cos, sen, altura do topo]. Segunda medida 0 = poste ou tronco (círculo).
## No setor os centros são locais; aqui voltam para o mundo em dupla precisão.
func obstaculos(x: float, y: float, raio: float) -> Array:
	var out := []
	var c := setor_de(x, y)
	var lx := x - origem.x - c.x * LADO
	var ly := y - origem.y - c.y * LADO
	for dy in range(-1, 2):
		if (dy < 0 and ly > 40.0) or (dy > 0 and ly < LADO - 40.0):
			continue
		for dx in range(-1, 2):
			if (dx < 0 and lx > 40.0) or (dx > 0 and lx < LADO - 40.0):
				continue
			var s: Variant = setores.get(c + Vector2i(dx, dy))
			if s == null or s.o.is_empty():
				continue
			var o: PackedFloat32Array = s.o
			var qx := lx - dx * LADO
			var qy := ly - dy * LADO
			var g: Dictionary = s.grade
			var visto := {}
			for gy in range(floori((qy - raio) / 32.0), floori((qy + raio) / 32.0) + 1):
				for gx in range(floori((qx - raio) / 32.0), floori((qx + raio) / 32.0) + 1):
					for i in g.get(Vector2i(gx, gy), []):
						if visto.has(i):
							continue
						visto[i] = true
						var j: int = i * 7
						var r: float = raio + o[j + 2] + o[j + 3]
						if absf(o[j] - qx) < r and absf(o[j + 1] - qy) < r:
							out.append([x + (o[j] - qx), y + (o[j + 1] - qy), o[j + 2], o[j + 3], o[j + 4], o[j + 5], o[j + 6]])
	return out


## Guarda os obstáculos em células de 32 m. O obstáculo grande entra em todas as células que toca.
static func grade_de(o: PackedFloat32Array) -> Dictionary:
	var g := {}
	for i in o.size() / 7:
		var j := i * 7
		var c := absf(o[j + 4]); var s := absf(o[j + 5])
		var ex := o[j + 2] * c + o[j + 3] * s if o[j + 3] > 0.0 else o[j + 2]
		var ey := o[j + 2] * s + o[j + 3] * c if o[j + 3] > 0.0 else o[j + 2]
		for cy in range(floori((o[j + 1] - ey) / 32.0), floori((o[j + 1] + ey) / 32.0) + 1):
			for cx in range(floori((o[j] - ex) / 32.0), floori((o[j] + ex) / 32.0) + 1):
				var k := Vector2i(cx, cy)
				if g.has(k):
					g[k].append(i)
				else:
					g[k] = [i]
	return g
