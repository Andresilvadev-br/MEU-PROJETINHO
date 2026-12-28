class_name Farois
extends RefCounted
## O facho de cada carro. Em vez de cone redondo, um desenho projetado: corte do baixo com a subida à direita, mancha central do alto,
## largura, cor e nitidez da lâmpada de cada versão. Carro novo sem ficha usa o PADRAO; a ficha dele entra aqui.
## tipo: led corta seco; halogena corta macio e tem riscos do refletor. k: temperatura de cor. forca: 1 = halógena comum.
## lente: brilho da lente acesa; projetor pequeno brilha mais que refletor grande.
## corte: graus abaixo do horizonte; sobe: graus da subida à direita; abre: meia largura em graus; desce: até quantos graus clareia o chão perto.
const PADRAO := {"tipo": "led", "k": 5700, "forca": 1.45, "corte": .57, "sobe": 1.6, "abre": 34.0, "desce": 13.0, "alto": 1.0, "lente": 9.0}
const FICHAS := {
	"wolks_tairus_200tsi": {"lente": 6.0, "k": 5800, "forca": 1.5, "abre": 35.0},
	"wolks_golfe_gt_350tsi": {"lente": 22.0, "k": 5900, "forca": 1.6, "abre": 37.0, "sobe": 2.0},
	"wolks_golfe_gt_370tsi": {"lente": 14.0, "k": 6000, "forca": 1.8, "abre": 40.0, "sobe": 2.0, "alto": 1.25},          # matriz de LED
	"fiati_fastbeque_t270": {"k": 5700, "forca": 1.45, "abre": 33.0},
	"jipe_compasso_t270": {"k": 5500, "forca": 1.5, "abre": 36.0, "desce": 15.0},                          # carro alto: joga mais luz no chão
	"wolks_amaroq_v6": {"lente": 14.0, "k": 5800, "forca": 1.6, "abre": 37.0, "desce": 15.0, "corte": .75},          # picape alta: facho mais baixo para não ofuscar
	"ronda_civico_20": {"lente": 16.0, "k": 5900, "forca": 1.5, "abre": 34.0, "sobe": 1.4},                               # EXL: Full LED, pela ficha
	"chevrole_onique_rs": {"lente": 16.0, "k": 5600, "forca": 1.35, "abre": 31.0},
	"wolks_savero_extrema": {"tipo": "halogena", "k": 3400, "forca": 1.0, "abre": 32.0, "desce": 13.0},          # bloco elíptico halógeno, picape alta
	"wolks_savero_trend": {"tipo": "halogena", "k": 3300, "forca": .95, "abre": 32.0, "desce": 13.0},
	"chevrole_cruzeiro_1_4t": {"lente": 22.0, "tipo": "halogena", "k": 3400, "forca": 1.05, "abre": 31.0},               # tipo de lâmpada não confirmado na ficha
}
const ABERTURA := 43.0             ## meio ângulo da luz: o desenho cobre o cone inteiro
const LADO := 384
static var _feitos := {}


static func ficha(id: String) -> Dictionary:
	var f := PADRAO.duplicate(); f.merge(FICHAS.get(id, {}), true); return f


## Cor da lâmpada pela temperatura, de 2800 a 6500 K.
static func cor(k: float) -> Color:
	var t := clampf((k - 2800.0) / 3700.0, 0.0, 1.0)
	return Color(1.0, lerpf(.72, .97, pow(t, .7)), lerpf(.38, 1.0, t))


static func desenho(f: Dictionary, alto: bool) -> ImageTexture:
	var chave := str(f) + str(alto)
	if _feitos.has(chave):
		return _feitos[chave]
	var im := PackedByteArray(); im.resize(LADO * LADO * 3)
	var hal: bool = f.tipo == "halogena"; var tg := tan(deg_to_rad(ABERTURA)); var nit := .85 if hal else .30
	for y in LADO:
		var v := rad_to_deg(atan((.5 - (y + .5) / LADO) * 2.0 * tg))           # graus acima do eixo da luz
		for x in LADO:
			var h := rad_to_deg(atan(((x + .5) / LADO - .5) * 2.0 * tg))
			var lado := exp(-pow(absf(h) / float(f.abre), 2.6) * 1.6)
			var e := 0.0
			# corte reto à esquerda, para não ofuscar quem vem; à direita sobe e mostra a beira da estrada
			var linha: float = -float(f.corte) + float(f.sobe) * smoothstep(0.0, 9.0, h) * (1.0 - .55 * smoothstep(12.0, 30.0, h))
			var fundo := linha - v
			var baixo := smoothstep(-nit, nit, fundo) * lado * (exp(-maxf(fundo, 0.0) / 2.6) * (.55 + .45 * exp(-pow((h - 2.0) / 13.0, 2.0))) + .24 * exp(-pow(maxf(fundo, 0.0) / float(f.desce) / 1.35, 2.0)))
			if alto:
				e = .62 * baixo + exp(-(h * h / 40.0 + v * v / 7.0)) + .42 * lado * exp(-pow(maxf(-v - 1.0, 0.0) / 6.0, 1.2)) * exp(-pow(maxf(v, 0.0) / 3.2, 2.0))
			else:
				e = baixo
				e += .012 * exp(-pow(maxf(v, 0.0) / 9.0, 2.0)) * lado                          # luz difusa que ainda deixa ler placa
			if hal:
				e *= 1.0 + .16 * sin(h * 1.9 + 1.3 * sin(h * .53)) * exp(-absf(h) / 30.0)       # riscos do refletor
			var frio := clampf(1.0 - absf(v + float(f.corte)) / .5, 0.0, 1.0) * (0.0 if alto or hal else .12)      # franja azulada na borda do corte
			var q := sqrt(clampf(e, 0.0, 1.0)); var i := (y * LADO + x) * 3
			im[i] = int(255.0 * q * (1.0 - frio)); im[i + 1] = int(255.0 * q); im[i + 2] = int(255.0 * minf(q * (1.0 + frio), 1.0))
	var t := ImageTexture.create_from_image(Image.create_from_data(LADO, LADO, false, Image.FORMAT_RGB8, im))
	_feitos[chave] = t
	return t
