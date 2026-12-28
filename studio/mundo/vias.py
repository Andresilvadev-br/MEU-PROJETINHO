"""Rodovias: traçado, corte e aterro, ponte, pista, defensas, sinalização e o que fica na margem."""
from scipy.ndimage import maximum_filter
from .relevo import *
from .camadas import *
from scipy.ndimage import map_coordinates, distance_transform_edt

VIA = "via"


class Terreno:
    """Grades globais do mundo e consulta de altura."""
    def __init__(s):
        s.M, s.rp, s.nv = macro(); g = np.arange(NH) / 8.0; s.dc = np.stack([map_coordinates(macro.dc, [np.full(NH, j), g], order=1, mode="nearest") for j in g]).astype(np.float32); s.H, s.rio_d, s.rio_z, s.cid = natural(s.M, s.rp, s.nv)
        s.piso = np.zeros((TAM, TAM), np.uint8); s.D = np.full((NH, NH), -1000, np.float32); s.afunda = np.zeros((NH, NH), np.uint8)
        s.pol0, s.pol, s.pol2 = [], [], []; s.reserva = np.zeros((NH, NH), bool); s.furo = np.zeros((NH, NH), bool); s.cob = np.zeros((NH, NH, 4), np.uint8)              # terra, areia, rocha, cana (o resto é grama)

    def dc_em(s, x, y): return float(map_coordinates(macro.dc, [[y / 16], [x / 16]], order=1, mode="nearest")[0])

    def z(s, x, y):
        x = np.atleast_1d(np.asarray(x, float)); y = np.atleast_1d(np.asarray(y, float)); return map_coordinates(s.H, [y / PASSO, x / PASSO], order=1, mode="nearest")

    def z1(s, x, y):
        fx = min(max(x / PASSO, 0), NH - 1.001); fy = min(max(y / PASSO, 0), NH - 1.001); i, j = int(fx), int(fy); u, v = fx - i, fy - j; h = s.H
        return float((h[j, i] * (1 - u) + h[j, i + 1] * u) * (1 - v) + (h[j + 1, i] * (1 - u) + h[j + 1, i + 1] * u) * v)


def pista(S, esq, dir_, s0, tipo, meia, d0=None, d1=None, sujo=.5, z=None, larg=5, grupo=VIA):
    """Fita de pista entre as bordas esquerda e direita (n, 3). uv = (metros a partir do eixo, metros ao longo)."""
    n = len(esq); t = np.linspace(0, 1, larg); P = esq[:, None] * (1 - t[None, :, None]) + dir_[:, None] * t[None, :, None]
    lat = np.broadcast_to((2 * t - 1) * meia, (n, larg)); L = np.broadcast_to(np.asarray(s0)[:, None], (n, larg))
    a = np.broadcast_to((np.full(n, 999.) if d0 is None else d0)[:, None], (n, larg)); b = np.broadcast_to((np.full(n, 999.) if d1 is None else d1)[:, None], (n, larg))
    for i in range(0, n - 1, 6):
        q = slice(i, min(i + 7, n)); p = P[q]; m = len(p)
        dx = np.gradient(p, axis=0); dy = np.gradient(p, axis=1); N = np.cross(dx, -dy); N /= np.linalg.norm(N, axis=2)[..., None] + 1e-9; N *= np.sign(N[..., 2:] + 1e-9)
        k = (np.arange(m - 1)[:, None] * larg + np.arange(larg - 1)[None]).ravel(); T = np.stack([k, k + 1, k + larg + 1, k, k + larg + 1, k + larg], 1)      # direita é +lat, avanço é +s: visto de cima fica anti-horário
        cor = np.tile([meia / 32, tipo / 16, sujo, 1.0], (m * larg, 1))
        S.malha(grupo, [p.reshape(-1, 3), N.reshape(-1, 3), np.stack([lat[q].ravel(), L[q].ravel()], 1), np.stack([a[q].ravel(), b[q].ravel()], 1), cor, T.ravel()], p[m // 2, larg // 2, :2])


def extruda(S, grupo, p, z, n, perf, cam, cor=(1, 1, 1), esc=1.0, passo=8, tampas=False):
    """Leva o perfil [(lateral, altura)...] ao longo do caminho."""
    perf = np.asarray(perf, float); k = len(perf); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; w = np.r_[0, np.cumsum(np.linalg.norm(np.diff(perf, axis=0), axis=1))]
    P = np.concatenate([p[:, None] + n[:, None] * perf[None, :, :1], np.broadcast_to(z[:, None, None] + perf[None, :, 1:], (len(p), k, 1))], 2)
    for i in range(0, len(p) - 1, passo):
        m = Malha(); q = P[i:i + passo + 1]
        for a in range(len(q) - 1):
            for b in range(k - 1):
                m.quad(tuple(q[a, b]), tuple(q[a, b + 1]), tuple(q[a + 1, b + 1]), tuple(q[a + 1, b]), cam, cor, ((L[i + a] * esc, w[b] * esc), (L[i + a] * esc, w[b + 1] * esc), (L[i + a + 1] * esc, w[b + 1] * esc), (L[i + a + 1] * esc, w[b] * esc)))
        S.malha(grupo, m.arrays(), q[len(q) // 2, 0, :2])


DEFENSA = [(0, .42), (-.045, .47), (-.045, .52), (0, .57), (0, .61), (-.045, .66), (-.045, .72), (0, .77)]
JERSEY = [(.30, 0), (.28, .08), (.12, .32), (.09, .86), (-.09, .86), (-.12, .32), (-.28, .08), (-.30, 0)]


def rotatoria(T, S, c, z, R, ri):
    """Disco de asfalto com ilha central gramada, meio-fio e placas."""
    T.__dict__.setdefault("aneis", []).append((float(c[0]), float(c[1]), float(R), float(ri)))
    a = np.linspace(0, 2 * np.pi, 49); o = np.stack([np.cos(a), np.sin(a)], 1); r = [ri, (ri + R) / 2, R]
    P = np.concatenate([np.c_[c + o * k, np.full(49, z + .025)] for k in r]); T3 = [(k * 49 + i, (k + 1) * 49 + i, (k + 1) * 49 + i + 1, k * 49 + i, (k + 1) * 49 + i + 1, k * 49 + i + 1) for k in range(2) for i in range(48)]
    meia = (R - ri) / 2; lat = np.repeat([-meia, 0, meia], 49); s = np.tile(a * (ri + R) / 2, 3)
    S.malha(VIA, [P, np.tile([0, 0, 1.0], (len(P), 1)), np.stack([lat, s], 1), np.full((len(P), 2), 999.), np.tile([meia / 32, 7 / 16, .5, 1.0], (len(P), 1)), np.array(T3).ravel()], c)
    ilha(S, np.c_[c + o[:-1] * ri, np.full(48, z)], C["grama"], .16); poligono(T.piso, *(c + o * R).T, 1, 1.0, .5); poligono(T.piso, *(c + o * ri).T, 0, 1.0, .5)
    g = np.full((NH, NH), 1e9, np.float32); q = np.zeros((NH, NH), np.float32); fita(g, q, segs(c + o * (R + ri) / 2, a * 0 + z), 12.0, float(PASSO)); T.afunda = np.maximum(T.afunda, (np.clip((meia - g) / 2.0, 0, 1) * 18 * (g < 12)).astype(np.uint8))
    for k in range(6): u = 2 * np.pi * k / 6 + .3; S.instancia("arbusto", *(c + np.array([np.cos(u), np.sin(u)]) * ri * .55), z + .15, u, 1.1)
    for k in range(3): u = 2 * np.pi * k / 3; S.instancia("coqueiro", *(c + np.array([np.cos(u), np.sin(u)]) * 2.5), z + .1, u, 1.0); S.obstaculo(*(c + np.array([np.cos(u), np.sin(u)]) * 2.5), .22, 0, 0, z + 8)


def ilha(S, borda, topo, alt, calc=C["meio_fio"]):
    """Canteiro: meio-fio em volta do contorno (anti-horário) e o miolo por cima."""
    m = Malha(); n = len(borda); c = borda.mean(0)
    for i in range(n):
        a, b = borda[i], borda[(i + 1) % n]; u = lambda q, h: (q[0], q[1], q[2] + h); L = np.linalg.norm(b - a)
        m.quad(u(a, -.05), u(b, -.05), u(b, alt), u(a, alt), calc, (.92, .92, .88), ((0, .2), (L, .2), (L, 0), (0, 0)))
    P = np.vstack([c, borda]) + [0, 0, alt]; m.tris(P, [(0, i + 1, (i + 1) % n + 1) for i in range(n)], P[:, :2] * .5, np.tile([0, 0, 1.0], (n + 1, 1)), topo, (.8, .9, .7)); S.malha("cidade", m.arrays(), c[:2])


def defensa(S, p, z, n, lado, topo=.8):
    """Defensa metálica com postes; lado = +1 quando a pista fica à direita do sentido do caminho."""
    perf = [(a * lado, b) for a, b in DEFENSA]; perf = perf if lado > 0 else perf[::-1]
    extruda(S, "cidade", p, z, n, perf, C["galvanizado"], (.78, .8, .82)); extruda(S, "cidade", p, z, n, [(x + .012 * lado, y) for x, y in perf[::-1]], C["galvanizado"], (.5, .52, .54))
    for i in range(0, len(p) - 1):
        d = p[i + 1] - p[i]; a = np.arctan2(d[1], d[0]); c = (p[i] + p[i + 1]) / 2; S.instancia("defensa_poste", *(p[i] + n[i] * .1 * lado), z[i], a); S.obstaculo(*c, np.hypot(*d) / 2 + .05, .09, a, z[i] + topo)


def anel(q):
    """Raio da rotatória de cidade nesse ponto, ou zero."""
    return next((R for c in REGIAO["cidades"] for x, y, R in c.get("rotatorias", []) if np.hypot(q[0] - x, q[1] - y) < 8), 0)


def plato(T, c, z, R):
    """Chão plano em volta de uma rotatória, com rampa de 45 m até o terreno."""
    r = int((R + 50) / PASSO) + 1; i, j = int(c[0] / PASSO), int(c[1] / PASSO); J, I = np.mgrid[j - r:j + r, i - r:i + r]; t = suave(0, 1, (np.hypot(I * PASSO - c[0], J * PASSO - c[1]) - R - 4) / 45); q = (slice(j - r, j + r), slice(i - r, i + r)); T.H[q] = z * (1 - t) + T.H[q] * t


def alvo_via(prontas, nome, q, perto_de):
    """Ponto na beira de outra estrada onde esta encosta: posição, cota e o trecho dela."""
    o = next(x for x in prontas if x["r"]["id"] == nome); k = int(np.argmin(np.linalg.norm(o["p"] - q, axis=1))); d, n = normais(o["p"]); lado = np.sign(np.dot(perto_de - o["p"][k], n[k])) or 1.0
    return o["p"][k] + n[k] * lado * (o["w"] + .1), n[k] * lado, float(o["z"][k]), o, k


class Janela:
    """Só o pedaço das grades por onde a estrada passa: conta 26 milhões de pontos uma vez, e não quinze."""
    def __init__(s, T, p, folga):
        a = np.clip((p.min(0) - folga) // PASSO, 0, NH - 1).astype(int); b = np.clip((p.max(0) + folga) // PASSO + 2, 1, NH).astype(int); s.o = a * PASSO; q = (slice(a[1], b[1]), slice(a[0], b[0])); s.H, s.D, s.cob, s.furo = T.H[q], T.D[q], T.cob[q], T.furo[q]


def carve(T, p, z, tira, w, borda):
    """Distância até a estrada e cota dela, sem os trechos em 'tira'."""
    b = np.full(T.H.shape, 1e9, np.float32); zz = np.zeros(T.H.shape, np.float32); sg = segs(p - getattr(T, "o", 0), z)[~(tira[:-1] | tira[1:])]; fita(b, zz, sg, w + borda, float(PASSO)); return b, zz


@njit(cache=True)
def _risca(Z, p, t, x0, y0):
    """Altura da pista em cada ponto da grade que cai dentro de um triângulo dela."""
    for k in range(len(t)):
        a, b, c = p[t[k, 0]], p[t[k, 1]], p[t[k, 2]]; d = (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
        if abs(d) < 1e-6: continue
        for j in range(max(int(np.ceil(min(a[1], b[1], c[1]) / PASSO)) - y0, 0), min(int(max(a[1], b[1], c[1]) / PASSO) - y0, Z.shape[0] - 1) + 1):
            for i in range(max(int(np.ceil(min(a[0], b[0], c[0]) / PASSO)) - x0, 0), min(int(max(a[0], b[0], c[0]) / PASSO) - x0, Z.shape[1] - 1) + 1):
                x = (i + x0) * PASSO; y = (j + y0) * PASSO; v = ((x - a[0]) * (c[1] - a[1]) - (y - a[1]) * (c[0] - a[0])) / d; w = ((b[0] - a[0]) * (y - a[1]) - (b[1] - a[1]) * (x - a[0])) / d
                if v < -1e-6 or w < -1e-6 or v + w > 1 + 1e-6: continue
                Z[j, i] = min(Z[j, i], a[2] + v * (b[2] - a[2]) + w * (c[2] - a[2]))


def assenta(T, S, janela=(0, 0, NH, NH), desce=False):
    """O chão passa a ter exatamente a altura da pista desenhada, com uma rampa curta até o terreno em volta.
    Assim o barranco nunca cobre o asfalto e a roda anda na mesma altura que se vê. Pontes e túneis ficam de fora."""
    x0, y0, x1, y1 = janela; q = (slice(y0, y1), slice(x0, x1)); Z = np.full((y1 - y0, x1 - x0), 1e9, np.float32)
    for (_, g), l in S.m.items():
        if g != VIA: continue
        for a in l:
            t = np.asarray(a[5]).reshape(-1, 3); k = a[1][t[:, 0], 2] > .6
            if k.any(): _risca(Z, np.asarray(a[0], np.float64), t[k].astype(np.int64), x0, y0)
    m = Z < 1e8; dois = T.D[q] > -500
    if not m.any(): return
    dz = np.where(m, Z - .02 - T.H[q], 0); dz = np.where(m & dois, np.minimum(dz - .25, 0), dz)          # sob o tabuleiro da ponte o chão só desce
    if desce:                                                                # última passada, com tudo no lugar: só abaixa o que ainda cobre a pista
        T.H[q] = np.where(m & ~dois & (dz < 0), T.H[q] + dz, T.H[q]).astype(np.float32); dz = np.minimum(dz, 0)
    d, (J, I) = distance_transform_edt(~m, sampling=float(PASSO), return_indices=True); dz = dz[J, I]; larg = np.clip(np.abs(dz) * 2.5, 5, 30); k = (1 - suave(0, 1, (d - 2.9) / larg)) * (d < 33)
    if desce:
        k[:] = 0; baixo = -maximum_filter(-Z, 3); f = m & ~dois & (T.H[q] - baixo > .24) & (T.afunda[q] < 255); T.afunda[q] = np.where(f, np.maximum(T.afunda[q], np.clip((T.H[q] - baixo + .08) * 100, 0, 250)), T.afunda[q]).astype(np.uint8)      # duas pistas em alturas diferentes na mesma junção
    k[dois & ~m & ((d > 3) | (dz > 0))] = 0; rod = getattr(T, "rod", None)                                                        # em cima de túnel e na estrada que já chegou pronta não mexe
    if rod is not None: k[rod[::PASSO, ::PASSO][y0:y1, x0:x1][:k.shape[0], :k.shape[1]] & ~m] = 0
    T.H[q] = (T.H[q] + dz * k).astype(np.float32)
    beira = ~m & (d < 2.9); T.afunda[q] = np.where(beira & (T.afunda[q] < 255), np.maximum(T.afunda[q], np.clip((T.H[q] - Z[J, I] + .06) * 100, 0, 250) * beira), T.afunda[q]).astype(np.uint8)      # o que sobrar mais alto na beira desce só no desenho


def rodovias(T, S, dados):
    aneis = [((x, y), T.z1(x, y), R) for c in REGIAO["cidades"] for x, y, R in c.get("rotatorias", [])]
    for a in aneis: plato(T, *a)
    natural_ = T.H.copy(); prep = []; T.juncoes = []
    for r in REGIAO["rodovias"]:
        p = curva(r["pontos"], 4.0, [tuple(x) for x in r.get("retas", [])]); tp = TIPOS[r["tipo"]]; fins = [r.get("de") or ("anel" if anel(p[0]) else "fim"), r.get("ate") or ("anel" if anel(p[-1]) else "fim")]; fix = [None, None]
        for k, f in enumerate(fins):
            i = 0 if k == 0 else -1
            if f == "anel": fix[k] = T.z1(*p[i])
            elif f.startswith("via:"):                                       # encosta de frente na outra estrada: os últimos 40 m chegam na perpendicular
                q, nn, fix[k], o, j = alvo_via(prep, f[4:], p[i], p[12 if k == 0 else -13]); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; pts = p if k == 0 else p[::-1]; m = 22; t = np.linspace(0, 1, m + 1)[:, None]; b = pts[m].copy(); d = pts[m] - pts[m + 1]; d /= np.linalg.norm(d); c1, c2 = q + nn * 34, b + d * 30
                pts[:m + 1] = q * (1 - t) ** 3 + 3 * c1 * t * (1 - t) ** 2 + 3 * c2 * t * t * (1 - t) + b * t ** 3; T.juncoes.append((q.copy(), o["r"]["id"], j, r["id"], k))
        z, ponte, tunel = perfil(p, natural_, r["tipo"], T.rio_d, T.rio_z, *fix, r.get("suave"), [next((a[2] for a in aneis if np.hypot(*(p[i] - a[0])) < 6), 24) + 9 if f == "anel" else 9 for f, i in zip(fins, (0, -1))]); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
        prep.append(dict(r=r, p=p, z=z, ponte=ponte, tunel=tunel, tp=tp, w=tp["w"], fins=fins, L=L))
    margens_onde(T, prep)
    from .campo import povoados
    povoados(T, prep)
    # corte e aterro: a estrada mais larga vem primeiro e tem a última palavra sobre a cota
    for v in prep:
        p, z, w, ponte, tunel = v["p"], v["z"], v["w"], v["ponte"], v["tunel"]; J = Janela(T, p, 130); antes = J.H.copy() if tunel.any() else None
        b, zz = carve(J, p, z, ponte | tunel, w, 46.0); perto = b < w + 45
        dz = np.abs(J.H - zz); larg = np.clip(dz * 1.9, 5, 42); t = suave(0, 1, (b - w - 1.6) / larg); J.H[:] = np.where(perto, zz * (1 - t) + J.H * t, J.H).astype(np.float32)
        q = perto & (b < w + 1.0 + larg) & (dz > 1.2); J.cob[q, 0] = np.maximum(J.cob[q, 0], (150 * (1 - t[q])).astype(np.uint8)); alto = perto & (dz > 5) & (t > .02) & (t < .97); J.cob[alto, 2] = np.maximum(J.cob[alto, 2], 170)
        for a, e in corridas(tunel, 2):                                      # dentro do túnel o morro fica inteiro
            k = slice(max(a - 3, 0), e + 3); b, ss = carve(J, p[k], v["L"][k], np.zeros(len(p[k]), bool), 60.0, 0.0); m = (b < 60) & (ss > v["L"][a]) & (ss < v["L"][e - 1]); J.H[m] = antes[m]
        for a, e in corridas(ponte, 1):
            k = slice(max(a - 2, 0), e + 2); b, z2 = carve(J, p[k], z[k], np.zeros(len(p[k]), bool), w, 5.0); J.D[:] = np.where(b < w + 4.5, z2, J.D).astype(np.float32)
    for a in aneis: plato(T, *a)
    for v in prep[::-1]:
        J = Janela(T, v["p"], 130)
        b, zz = carve(J, v["p"], v["z"], v["ponte"] | v["tunel"], v["w"], 4.0); J.H[:] = np.where(b < v["w"] + 1.6, zz, J.H).astype(np.float32)
        for a, e in corridas(v["tunel"], 2):                                 # o andar de baixo e a boca aberta no terreno
            k = slice(max(a - 5, 0), e + 5); b, zz = carve(J, v["p"][k], v["z"][k], np.zeros(len(v["p"][k]), bool), v["w"], 5.0); b2, ss = carve(J, v["p"][k], v["L"][k], np.zeros(len(v["p"][k]), bool), v["w"], 5.0); J.D[:] = np.where(b < v["w"] + 4.5, zz, J.D).astype(np.float32)
            for c, sent in ((v["L"][a], 1), (v["L"][e - 1], -1)): J.furo |= (b2 < v["w"] + .4) & ((ss - c) * sent > -3.0) & ((ss - c) * sent < 3.4)
    T.afunda[T.furo] = 255; saida = []
    for v in prep: saida.append(desenha(T, S, dados, v))
    assenta(T, S)
    dados["rodovias"] = saida; return saida


def margens_onde(T, prep):
    """Onde cada lote de beira de estrada cabe de verdade: perto do lugar pedido, longe de ponte, túnel e junção. Lado 0: o que tem o vale."""
    for g in REGIAO.get("margens", []):
        v = next(x for x in prep if x["r"]["id"] == g["via"]); L, p = v["L"], v["p"]; s = L[-1] + g["s"] if g["s"] < 0 else g["s"]; d, n = normais(p); ruim = v["ponte"] | v["tunel"]; m = int((g["w"] / 2 + 22) / 4); ruim = gaussian_filter(ruim.astype(float), 1, truncate=1) > 0; ruim = np.convolve(ruim, np.ones(2 * m + 1), "same") > 0; ruim[:m + 12] = ruim[-m - 12:] = True
        for q, via, j, outra, k in T.juncoes:
            if g["via"] in (via, outra): ruim |= np.linalg.norm(p - q, axis=1) < g["w"] / 2 + 45
        lado = lambda i, l: abs(float(T.z1(*(p[i] + n[i] * l * (v["w"] + g["d"] / 2)))) - v["z"][i])
        custo = np.abs(L - s) + 1e6 * ruim + 70 * np.abs(np.roll(v["z"], -m) - np.roll(v["z"], m))      # de preferência onde a pista é plana
        if g["lado"]:
            for i in np.where((custo < 400))[0]: custo[i] += 25 * max(lado(i, g["lado"]) - 1.5, 0)
        i = int(np.argmin(custo)); g["_s"] = float(L[i])
        if not g["lado"]: longe = [float(T.z1(*np.clip(p[i] + n[i] * l * 160, 0, TAM - 2))) for l in (1, -1)]; g["lado"] = 1 if longe[0] < longe[1] else -1


def leque(v, N, L):
    """Alarga a pista nos últimos metros onde ela encosta em outra estrada."""
    h = np.zeros(N)
    if v["fins"][0].startswith("via:"): h = np.maximum(h, 7.5 * np.clip(1 - L / 15, 0, 1) ** 2)
    if v["fins"][1].startswith("via:"): h = np.maximum(h, 7.5 * np.clip(1 - (L[-1] - L) / 15, 0, 1) ** 2)
    return h


def desenha(T, S, dados, v):
    r, p, z, ponte, tunel, tp, w = (v[k] for k in ("r", "p", "z", "ponte", "tunel", "tp", "w")); d, n = normais(p); L = v["L"]; zc = z + .02; corta = [0, len(p)]
    for k, i in enumerate((0, -1)):                                          # encosta na cidade no ponto exato: a borda da rotatória
        if v["fins"][k] != "anel": continue
        s = anel(p[i]) - 3.0; s = s if k == 0 else L[-1] - s; j = int(np.searchsorted(L, s)) - (1 if k == 0 else 0); p[j] = [np.interp(s, L, p[:, 0]), np.interp(s, L, p[:, 1])]; z[j] = np.interp(s, L, z); zc[j] = z[j] - .01; corta[k] = j if k == 0 else j + 1
    q = slice(*corta); p, z, zc, ponte, tunel, d, n, L = (x[q] for x in (p, z, zc, ponte, tunel, d, n, L)); N = len(p)
    if r["tipo"] == "br":
        u = suave(0, 1, np.minimum(np.clip((L[-1] - L) / 170, 0, 1), np.clip((L - L[0]) / 170, 0, 1))); c = 2 + 4.4 + (9.25 - 6.4) * u; h = 4.4 + (5.25 - 4.4) * u; pistas = [(c, h, -1), (-c, h, 1)]
    else: pistas = [(np.zeros(N), w + leque(v, N, L - L[0]), 1)]
    fora = tunel.copy()
    for a, e in corridas(tunel, 2): fora[max(a - 1, 0):e + 1] = True          # a pista de dentro começa 4 m antes da boca
    for c, h, sent in pistas:
        e = p + n * (c + h)[:, None]; di = p + n * (c - h)[:, None]; E3 = np.c_[e, zc]; D3 = np.c_[di, zc]; s = L
        for g, m in ((VIA, ~fora), ("tunel", fora)):
            for a, b in corridas(m, 1):
                k = slice(max(a - 1, 0), b + 1) if g == VIA and tunel.any() else slice(a, b)
                E_, D_, s_ = E3[k], D3[k], s[k]
                if len(E_) < 2: continue
                if sent < 0: E_, D_, s_ = D_[::-1], E_[::-1], L[-1] - s_[::-1]      # cada pista corre no seu sentido (mão direita)
                pista(S, E_, D_, s_, tp["des"], w if r["tipo"] != "br" else 5.25, sujo=.35 if r["tipo"] == "br" else .55, grupo=g)
        for i in range(N - 1):
            if not tunel[i] and not (ponte[i] and ponte[i + 1]): poligono(T.piso, *np.array([e[i], e[i + 1], di[i + 1], di[i]]).T, tp["piso"], 1.0, .5)
        b, _ = carve(T, p + n * c[:, None], z, tunel, 9.0, 0.0); T.afunda = np.maximum(T.afunda, (np.clip((float(h.min()) - b) / 2.0, 0, 1) * 18 * (b < 9)).astype(np.uint8))
    for a, e in corridas(ponte, 1): desenha_ponte(T, S, r, p, z, n, w, max(a - 3, 0), min(e + 3, N))
    for a, e in corridas(tunel, 2): desenha_tunel(T, S, dados, r, p, z, d, n, L, w, a, e)
    if r["tipo"] != "terra":                                                 # defensas: aterro alto, curva fechada e chegada da ponte
        curv = np.abs(np.gradient(np.unwrap(np.arctan2(d[:, 1], d[:, 0])))) / 4; curv = gaussian_filter(curv, 6); perto_ponte = gaussian_filter(ponte.astype(float), 10) > .02; livre = np.zeros(N, bool)
        for q, via, j, outra, k in T.juncoes:
            livre |= np.linalg.norm(p - q, axis=1) < 34
        for q in p[::4]:
            if anel(q): livre |= np.linalg.norm(p - q, axis=1) < 60
        for lado in (1, -1):
            aberto = livre.copy(); o = p + n * (w + 14) * lado
            for g in REGIAO.get("margens", []):
                if g["via"] == r["id"] and g["lado"] == lado: aberto |= np.abs(L - g["_s"]) < g["w"] / 2 + 14
            queda = z - T.z(o[:, 0], o[:, 1]) > 2.6; quer = (queda | (curv > 1 / 420) | perto_ponte) & ~ponte & ~tunel; quer = gaussian_filter(quer.astype(float), 6) > .4; quer[:14] = False; quer[-14:] = False; quer &= ~ponte & ~fora & ~aberto
            for a, b in corridas(quer, 6): defensa(S, p[a:b] + n[a:b] * (w + .7) * lado, T.z(*(p[a:b] + n[a:b] * (w + .7) * lado).T), n[a:b], lado)
    return dict(r=r, p=p, z=z, n=n, d=d, L=L, w=w, ponte=ponte, tunel=tunel, fins=v["fins"])


def desenha_ponte(T, S, r, p, z, n, w, a0, a1):
    """Laje, barreiras de concreto e pilares até o chão que houver embaixo."""
    k = slice(a0, a1); P, Z, NN = p[k], z[k], n[k]; m = w + .5; br = r["tipo"] == "br"
    for lado in (1, -1):
        off = P + NN * m * lado; extruda(S, "cidade", off, Z, NN, JERSEY, C["concreto"], (.82, .81, .78), .5); extruda(S, "cidade", off + NN * .3 * lado, Z, NN, [(0, 0), (0, -1.5)][::lado], C["concreto"], (.7, .69, .66), .4)
        for a in range(len(P) - 1): dd = off[a + 1] - off[a]; S.obstaculo(*((off[a] + off[a + 1]) / 2), np.hypot(*dd) / 2 + .05, .3, np.arctan2(dd[1], dd[0]), Z[a] + .9)
    extruda(S, "cidade", P, Z - 1.5, NN, [(m + .3, 0), (-m - .3, 0)], C["concreto"], (.55, .54, .52), .3)
    if br: extruda(S, "cidade", P, Z + .02, NN, [(-4, 0), (-4, .16), (4, .16), (4, 0)][::-1], C["concreto"], (.72, .71, .68), .4)
    for a in range(4, len(P) - 3, 7):
        for o in ((-9, 9) if br else (0,)):
            c = P[a] + NN[a] * o; fundo = min(T.z1(*c) - Z[a] - 2.0, -4.0); an = np.arctan2(NN[a][1], NN[a][0]) - np.pi / 2
            for g in ("cidade", "longe"): m2 = Malha(); m2.tubo([(0, 0, fundo), (0, 0, -2.0)], .8 if fundo > -14 else 1.15, 10 if g == "cidade" else 5, C["concreto"], (.68, .67, .64), .4); m2.caixa(-1, 1, -3.6, 3.6, -2.5, -1.5, C["concreto"], (.7, .69, .66)); S.malha(g, junta(m2, (*c, Z[a], np.cos(an), np.sin(an))), c)
            S.obstaculo(*c, 1.0, 0, 0, Z[a] - 2)
    for i in range(0, len(P) - 1, 6): q = slice(i, i + 7); extruda(S, "longe", P[q], Z[q], NN[q], [(m, -1.5), (m, .8), (-m, .8), (-m, -1.5)], C["concreto"], (.6, .59, .57), .3)


def desenha_tunel(T, S, dados, r, p, z, d, n, L, w, a0, a1):
    """Tubo com calçada, luminárias, faixa refletiva e as duas bocas de concreto."""
    a0, a1 = a0 - 1, a1 + 1; k = slice(a0, a1); P, Z, NN, DD = p[k], z[k], n[k], d[k]; g = w + 1.1; t = np.linspace(0, np.pi, 11); arco = np.c_[g * np.cos(t), 3.3 + 3.4 * np.sin(t)]; perf = np.vstack([[w - .05, .02], [w, .2], [g, .2], arco, [-g, .2], [-w, .2], [-w + .05, .02]])
    m = len(perf); larg = np.r_[0, np.cumsum(np.linalg.norm(np.diff(perf, axis=0), axis=1))]; X = np.concatenate([P[:, None] + NN[:, None] * perf[None, :, :1], np.broadcast_to(Z[:, None, None] + perf[None, :, 1:], (len(P), m, 1))], 2); nl = np.gradient(perf, axis=0); nl = np.c_[-nl[:, 1], nl[:, 0]]; nl /= np.linalg.norm(nl, axis=1)[:, None]
    s0 = L[k]
    for i in range(0, len(P) - 1, 8):
        q = slice(i, min(i + 9, len(P))); x = X[q]; c = len(x); NO = np.concatenate([NN[q][:, None] * nl[None, :, :1], np.broadcast_to(nl[None, :, 1:], (c, m, 1))], 2); j = (np.arange(c - 1)[:, None] * m + np.arange(m - 1)[None]).ravel(); T3 = np.stack([j, j + 1, j + m + 1, j, j + m + 1, j + m], 1).ravel()
        uv = np.stack([np.broadcast_to(larg, (c, m)), np.broadcast_to(s0[q][:, None] - s0[0], (c, m))], 2).reshape(-1, 2); alt = np.broadcast_to(perf[None, :, 1], (c, m)).ravel(); fim = np.minimum(s0[q] - s0[0], s0[-1] - s0[q]); cor = np.stack([alt / 8, np.repeat(np.clip(fim / 60, 0, 1), m), alt * 0 + 1, alt * 0 + 1], 1)
        S.malha("tunel", [x.reshape(-1, 3), NO.reshape(-1, 3), uv, uv * 0, cor, T3], x[c // 2, 0, :2])
    for lado in (1, -1):
        off = P + NN * (g - .1) * lado
        for a in range(len(P) - 1): dd = off[a + 1] - off[a]; S.obstaculo(*((off[a] + off[a + 1]) / 2), np.hypot(*dd) / 2 + .05, .3, np.arctan2(dd[1], dd[0]), Z[a] + 5)
    for s in np.arange(6, s0[-1] - s0[0] - 4, 12.0): i = int(np.argmin(np.abs(s0 - s0[0] - s))); S.lampada(*P[i], Z[i] + 6.0, 3)
    H = 9.4; W_ = w + 9.5; cz = (.78, .77, .73)
    for i, f in ((0, -1), (len(P) - 1, 1)):                                  # boca: parede com o arco recortado, moldura e laje até o morro
        for grupo in ("cidade", "longe"):
            q = Malha(); esq = np.vstack([[g, -1.0], arco, [-g, -1.0]]); av = -1.0
            for (ya, za), (yb, zb) in zip(esq[1:-1], esq[2:-1]): q.quad((av, ya, za), (av, yb, zb), (av, yb, H), (av, ya, H), C["concreto"], cz, None, 0, .3)
            for s_ in (1, -1): q.quad((av, W_ * s_, -2), (av, g * s_, -2), (av, g * s_, H), (av, W_ * s_, H), C["concreto"], cz, None, 0, .3); q.quad((av, W_ * s_, -2), (6, W_ * s_, -2), (6, W_ * s_, H), (av, W_ * s_, H), C["concreto"], cz, None, 0, .3)
            q.quad((av, -W_, H), (av, W_, H), (7, W_, H), (7, -W_, H), C["concreto"], (.7, .69, .66), None, 0, .3); q.caixa(av - .35, av, -W_, W_, H - .7, H + .25, C["concreto"], (.9, .88, .82), "ftedcb", .3)
            for (ya, za), (yb, zb) in zip(arco, arco[1:]): e = 1.10; q.quad((av - .2, ya, za), (av - .2, yb, zb), (av - .2, yb * e, 3.3 + (zb - 3.3) * 1.16), (av - .2, ya * e, 3.3 + (za - 3.3) * 1.16), C["pintado"], (.93, .78, .25)); q.quad((av - .2, ya, za), (av - .2, yb, zb), (0, yb, zb), (0, ya, za), C["concreto"], cz)
            dd = DD[i] * -f; S.malha(grupo, junta(q, (*P[i], Z[i], dd[0], dd[1])), P[i])
        for s_ in (1, -1): c = P[i] + NN[i] * s_ * (g + W_) / 2; an = np.arctan2(NN[i][1], NN[i][0]); S.obstaculo(*c, (W_ - g) / 2, .5, an, Z[i] + H)
    dados.setdefault("tuneis", []).append(dict(via=r["id"], p=[[round(float(x), 1), round(float(y), 1), round(float(h), 1)] for (x, y), h in zip(P[::3], Z[::3])] + [[round(float(P[-1][0]), 1), round(float(P[-1][1]), 1), round(float(Z[-1]), 1)]], w=round(float(g), 1)))
