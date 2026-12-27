"""manifesto.py <pasta do jogo exportado>: escreve atualizacao.json (vai na Release) e MeuProjetinho.mapa (vai junto do jogo).
O mapa lista cada trecho do arquivo de dados com seu MD5: o jogo reaproveita os trechos que já tem e baixa só os que mudaram."""
import hashlib, json, pathlib, struct, sys
D = pathlib.Path(sys.argv[1]); R = pathlib.Path(__file__).resolve().parents[1]
def trechos(p):
    b = memoryview(p.read_bytes()); mg, v, *_ = struct.unpack_from("<4sI3I", b, 0); assert mg == b"GDPC", "não é um arquivo de dados do Godot"
    fl, base = struct.unpack_from("<IQ", b, 20); o = 32
    if v >= 3: dp = struct.unpack_from("<Q", b, o)[0]; o = dp
    else: o += 64
    n = struct.unpack_from("<I", b, o)[0]; o += 4; ini = set()
    for _ in range(n):
        k = struct.unpack_from("<I", b, o)[0]; o += 4 + k; of, sz = struct.unpack_from("<QQ", b, o); o += 16 + 16 + 4; ini.add(of + (base if fl & 2 else 0))
    c = sorted({0, len(b)} | {i for i in ini if 0 < i < len(b)} | ({dp} if v >= 3 else set())); out = []; i = 0
    for a, z in zip(c, c[1:]):
        if out and z - a < 4096 and out[-1][0] < 65536: out[-1][0] += z - a; continue      # trechos minúsculos andam juntos
        out.append([z - a, a])
    r = []; o = 0
    for s, _ in out: r.append([s, hashlib.md5(b[o:o + s]).hexdigest()]); o += s
    assert o == len(b); return r
nov = json.load(open(R / "game/novidades.json", encoding="utf8")); arq = []
for n in ("MeuProjetinho.exe", "MeuProjetinho.pck", "projetinho_sound.dll", "LEIA-ME.txt", "LICENCAS_TERCEIROS.txt"):
    p = D / n; q = dict(nome=n, tamanho=p.stat().st_size, sha256=hashlib.sha256(p.read_bytes()).hexdigest())
    if n.endswith(".pck"): q["mapa"] = trechos(p); (D / "MeuProjetinho.mapa").write_text(json.dumps(q["mapa"]), encoding="utf8")
    arq.append(q)
ver = next(l.split('"')[1] for l in open(R / "game/project.godot", encoding="utf8") if l.startswith("config/version")); assert nov[0]["versao"] == ver, "novidades.json não fala da versão " + ver
(D.parent / "atualizacao.json").write_text(json.dumps(dict(versao=ver, data=nov[0]["data"], novidades=nov[0]["itens"], arquivos=arq), ensure_ascii=False), encoding="utf8"); print("versão", ver, "trechos", len(arq[1]["mapa"]))
