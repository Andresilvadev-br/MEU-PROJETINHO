class_name Acustica
extends RefCounted
## Projetinho Som — transforma a ficha acústica do carro e as peças da oficina na geometria que o som usa.
## Peça trocada muda medida (tubo, câmara, catalisador, turbina), nunca só o volume.

const MOTORES := "res://audio/motores/"
const TIPO := {"tubo": 84, "camara": 67, "la": 76, "catalisador": 75, "ressonador": 72}
static var _bancos := {}               ## caminho -> ProjetinhoSom que guarda o banco já aberto
static var _tranca := Mutex.new()


static func motor(c: Dictionary) -> Dictionary:
	var p: String = MOTORES + str(c.get("acustica", {}).get("motor", "")) + ".json"
	return JSON.parse_string(FileAccess.get_file_as_string(p)) if FileAccess.file_exists(p) else {}


## Turbina maior tem a própria gravação de bancada: o gás passa com menos aperto e os pulsos chegam mais inteiros.
static func arquivo(c: Dictionary, s: Dictionary) -> String:
	var n: String = MOTORES + str(c.get("acustica", {}).get("motor", ""))
	if float(s.get("spool", 1.0)) > 1.05 and FileAccess.file_exists(n + "_g.som"):
		return n + "_g.som"
	return n + ".som"


## Abre uma vez só; os outros sons dividem as mesmas amostras. Pode ser chamado fora da thread do jogo.
static func banco(caminho: String) -> AudioStream:
	_tranca.lock()
	var b: AudioStream = _bancos.get(caminho)
	if b == null and FileAccess.file_exists(caminho):
		b = ClassDB.instantiate("ProjetinhoSom")
		if b.call("banco", FileAccess.get_file_as_bytes(caminho)):
			while _bancos.size() >= 3:                       # trocar de carro várias vezes não pode encher a memória
				_bancos.erase(_bancos.keys()[0])
			_bancos[caminho] = b
		else:
			b = null
	_tranca.unlock()
	return b


static func _peca(p: Dictionary, d := 1.0) -> Array:
	match p.peca:
		"tubo": return [84, p.compr * 0.001, p.diam * 0.001 * d, 0, 0, 0]
		"camara": return [67, p.compr * 0.001, p.diam * 0.001, p.entra * 0.001, p.sai * 0.001, p.tubo * 0.001 * d]
		"la": return [76, p.compr * 0.001, p.diam * 0.001 * d, p.eficiencia, 0, 0]
		"catalisador": return [75, p.compr * 0.001, p.diam * 0.001, p.celulas, 0, 0]
	return [72, p.hz, p.litros, p.amortece, 0, 0]


## Lista de peças do escape já com o que está montado. Devolve também as medidas das pontas.
static func escape(c: Dictionary, s: Dictionary) -> Dictionary:
	var e: Dictionary = c.acustica.escape
	var cat := float(s.get("cat", 1.0)); var dp := float(s.get("dp", 1.0)); var pipe := float(s.get("pipe", 1.0)); var res := float(s.get("reson", 1.0)); var muf := float(s.get("muffle", 1.0))
	var out := PackedFloat32Array()
	var fim := 0.0                                          # espaço que o abafador ocupava
	for p: Dictionary in e.pecas:
		match p.onde:
			"downpipe":
				if p.peca == "catalisador":
					if cat < 0.3:
						out.append_array([84, p.compr * 0.001, e.entrada * 0.001 * dp, 0, 0, 0]); continue
					var q := p.duplicate(); q.celulas = p.celulas * cat; out.append_array(_peca(q)); continue
				out.append_array(_peca(p, dp))
			"escapamento":
				if p.peca != "tubo" and res < 0.95:          # ressonador esportivo é reto por dentro, só com lã; no de corrida não existe
					out.append_array([76, p.compr * 0.001, e.entrada * 0.001 * pipe, 0.8 * res, 0, 0]); continue
				out.append_array(_peca(p, pipe))
			"abafador":
				if muf < 0.95:
					fim += p.get("compr", 0.0) * 0.001; continue
				out.append_array(_peca(p, pipe))
			_:
				if fim > 0.0:                               # abafador reto: tubo furado no meio da lã; ponteira direta: só tubo
					out.append_array([76, fim, e.entrada * 0.001 * pipe, clampf((muf - 0.18) / 0.40, 0.0, 1.0) * 0.85, 0, 0]); fim = 0.0
				out.append_array(_peca(p, pipe))
	var t: float = e.t_entra * (1.0 + 0.05 * (1.0 - cat))
	return {"pecas": out, "entrada": e.entrada * 0.001 * dp, "ponteira": e.ponteira * 0.001 * lerpf(1.0, pipe, 0.8), "t_entra": t, "t_sai": e.t_sai * (1.0 + 0.10 * (1.0 - muf)), "reflexo": e.reflexo}


## Admissão fria troca a caixa por um cone aberto; filtro esportivo deixa a caixa e abre a passagem.
static func admissao(c: Dictionary, s: Dictionary) -> Dictionary:
	var a: Dictionary = c.acustica.admissao
	var frio := float(s.get("caixa", 1.0)) < 0.5
	var solto := float(s.get("filtro", 1.0))
	var out := PackedFloat32Array()
	for p: Dictionary in a.pecas:
		if frio and p.peca != "tubo":
			if p.onde == "filtro":
				out.append_array([76, 0.14, a.boca * 0.0012, 0.35, 0, 0])
			continue
		if p.onde == "filtro" and solto > 1.05:
			var q := p.duplicate(); q.tubo = p.tubo * 1.18; q.entra = p.entra * 0.5; q.sai = p.sai * 0.5; out.append_array(_peca(q)); continue
		out.append_array(_peca(p, 1.12 if frio else 1.0))
	return {"pecas": out, "boca": a.boca * 0.001 * (1.25 if frio else 1.0), "isola": float(a.isola_db) * (0.0 if frio else 1.0) - (3.5 if solto > 1.05 else 0.0)}


## A ficha traz a perda medida pelo ar. Boa parte do som chega pela estrutura (coxins, assoalho), e por isso o agudo cai menos do que a chapa sozinha faria.
static func curva(c: Dictionary, s: Dictionary = {}) -> PackedFloat32Array:
	var o := PackedFloat32Array(); var forro := float(s.get("forro", 1.0))      # sem banco, carpete e manta, a lata segura menos
	for p in c.acustica.cabine:
		o.append(p[0]); o.append((p[1] if p[1] > -12.0 else -12.0 + (p[1] + 12.0) * 0.55) * (forro if p[1] < 0.0 else 1.0))
	return o
