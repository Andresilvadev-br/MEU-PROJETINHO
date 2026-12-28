class_name Solo
extends RefCounted
## Quanto a roda afunda no chão mole e quanto custa sair de lá. Relação pressão e afundamento de Bekker, com solos medidos por J. Y. Wong
## (Theory of Ground Vehicles, tabela de propriedades de terreno). O que muda de um carro para outro é o que muda de verdade: peso na roda, largura e diâmetro do pneu e altura livre.

## n, kc (kN/m^(n+1)), kφ (kN/m^(n+2)) seco; os mesmos encharcado; quanto o solo varia de um ponto para outro
const TIPO := {
	0: [1.0, 5.0, 26000.0, .50, 13.2, 692.0, .6],          # mato: chão firme de raiz; encharcado, argila com 38% de água
	4: [1.0, 5.0, 70000.0, .70, 5.3, 1515.0, .9],         # terra batida, compactada pelo tráfego; encharcada, barro arenoso com 15% de água
	6: [1.1, 1.0, 1528.0, 1.1, 1.0, 3200.0, .35],         # areia seca; molhada fica mais dura
	10: [.50, 13.2, 692.0, .50, 6.0, 300.0, .75],         # lama: argila com 38% de água; na chuva, quase líquida
	11: [1.1, .5, 45000.0, 1.1, .5, 38000.0, .3],         # cascalho
}
## Lugar dos atoleiros: sorteado de novo a cada chuva, então o trecho ruim de ontem não é o de hoje.
static var sorte := 0.0


## Solo mais mole ou mais firme neste ponto: 0.5 a 2, manchas de alguns metros.
static func mancha(x: float, y: float, varia: float) -> float:
	var a := sin(x * .37 + sorte * 1.7 + 1.9 * sin(y * .21 + sorte)) + sin(y * .43 - sorte * 2.3 + 1.6 * sin(x * .17 - sorte)) + .6 * sin((x + y) * .93 + sorte * 5.1)
	return exp(a * .42 * varia)


## [afundamento em metros, força contra o avanço em newtons] de uma roda parada ou rolando sem patinar. peso em N, larg e diam em m.
static func roda(piso: int, agua: float, peso: float, larg: float, diam: float, mole: float) -> Vector2:
	var s: Array = TIPO.get(piso, [])
	if s.is_empty() or peso < 50.0: return Vector2.ZERO
	var n := lerpf(s[0], s[3], agua); var k := exp(lerpf(log(float(s[1]) / larg + float(s[2])), log(float(s[4]) / larg + float(s[5])), agua)) / mole
	var w := peso * .001
	var z := minf(pow(3.0 * w / ((3.0 - n) * k * larg * sqrt(diam)), 2.0 / (2.0 * n + 1.0)), diam * .42)
	return Vector2(z, resiste(k, n, larg, z))


static func resiste(k: float, n: float, larg: float, z: float) -> float:
	return larg * k * pow(z, n + 1.0) / (n + 1.0) * 1000.0
