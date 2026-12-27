"""Rodovias: traçado, corte e aterro, ponte, pista, defensas, sinalização e o que fica na margem."""
from .relevo import *
from .camadas import *
from scipy.ndimage import map_coordinates

VIA = "via"


class Terreno:
    """Grades globais do mundo e consulta de altura."""
    def __init__(s):
        s.M, s.rp, s.nv = macro(); s.H, s.rio_d, s.rio_z, s.cid = natural(s.M, s.rp, s.nv)
        s.piso = np.zeros((TAM, TAM), np.uint8); s.D = np.full((NH, NH), -1000, np.float32); s.afunda = np.zeros((NH, NH), np.uint8)
        s.pol0, s.pol, s.pol2 = [], [], []; s.cob = np.zeros((NH, NH, 4), np.uint8)              # terra, areia, rocha, cana (o resto é grama)

    def z(s, x, y):
        x = np.atleast_1d(np.asarray(x, float)); y = np.atleast_1d(np.asarray(y, float)); return map_coordinates(s.H, [y / PASSO, x / PASSO], order=1, mode="nearest")

    def z1(s, x, y):
        fx = min(max(x / PASSO, 0), NH - 1.001); fy = min(max(y / PASSO, 0), NH - 1.001); i, j = int(fx), int(fy); u, v = fx - i, fy - j; h = s.H
        return float((h[j, i] * (1 - u) + h[j, i + 1] * u) * (1 - v) + (h[j + 1, i] * (1 - u) + h[j + 1, i + 1] * u) * v)


def pista(S, esq, dir_, s0, tipo, meia, d0=None, d1=None, sujo=.5, z=None, larg=5):
    """Fita de pista entre as bordas esquerda e direita (n, 3). uv = (metros a partir do eixo, metros ao longo)."""
    n = len(esq); t = np.linspace(0, 1, larg); P = esq[:, None] * (1 - t[None, :, None]) + dir_[:, None] * t[None, :, None]
    lat = np.broadcast_to((2 * t - 1) * meia, (n, larg)); L = np.broadcast_to(np.asarray(s0)[:, None], (n, larg))
    a = np.broadcast_to((np.full(n, 999.) if d0 is None else d0)[:, None], (n, larg)); b = np.broadcast_to((np.full(n, 999.) if d1 is None else d1)[:, None], (n, larg))
    for i in range(0, n - 1, 6):
        q = slice(i, min(i + 7, n)); p = P[q]; m = len(p)
        dx = np.gradient(p, axis=0); dy = np.gradient(p, axis=1); N = np.cross(dx, -dy); N /= np.linalg.norm(N, axis=2)[..., None] + 1e-9; N *= np.sign(N[..., 2:] + 1e-9)
        k = (np.arange(m - 1)[:, None] * larg + np.arange(larg - 1)[None]).ravel(); T = np.stack([k, k + 1, k + larg + 1, k, k + larg + 1, k + larg], 1)      # direita é +lat, avanço é +s: visto de cima fica anti-horário
        cor = np.tile([meia / 32, tipo / 16, sujo, 1.0], (m * larg, 1))
        S.malha(VIA, [p.reshape(-1, 3), N.reshape(-1, 3), np.stack([lat[q].ravel(), L[q].ravel()], 1), np.stack([a[q].ravel(), b[q].ravel()], 1), cor, T.ravel()], p[m // 2, larg // 2, :2])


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


def rodovias(T, S, dados):
    saida = []
    aneis = [((x, y), T.z1(x, y), R) for c in REGIAO["cidades"] for x, y, R in c.get("rotatorias", [])]
    for a in aneis: plato(T, *a)
    prep = []
    for r in REGIAO["rodovias"]:
        p = curva(r["pontos"], 4.0, [tuple(x) for x in r.get("retas", [])]); tp = TIPOS[r["tipo"]]
        z0 = T.z1(*p[0]) if r.get("inicio") in ("nova_aurora",) else None; z1 = T.z1(*p[-1]) if r.get("fim_cidade") else None
        z, ponte = perfil(p, T.H, r["tipo"], T.rio_d, T.rio_z, z0, z1)
        for i in (0, -1):                                    # chega plana na rotatória da cidade
            if anel(p[i]): t = suave(0, 1, (np.linalg.norm(p - p[i], axis=1) - anel(p[i]) - 4) / 60); z[:] = T.z1(*p[i]) * (1 - t) + z * t
        prep.append((r, p, z, ponte, tp))
    for r, p, z, ponte, tp in prep:
        if r.get("fim") == "encosta":                        # estrada de terra que encosta na rodovia: a cota final é a dela
            br = prep[0]; k = np.argmin(np.linalg.norm(br[1] - p[-1], axis=1)); d, nn = normais(br[1]); lado = np.sign(np.dot(p[-1] - br[1][k], nn[k])); p[-1] = br[1][k] + nn[k] * lado * 14.6
            n = 50; t = suave(0, 1, np.arange(n) / (n - 1)); z[-n:] = z[-n:] * (1 - t) + br[2][k] * t; p[-6:-1] = p[-6] + (p[-1] - p[-6]) * np.arange(5)[:, None] / 5
    # corte e aterro: primeiro as largas, depois as que encostam nelas
    for r, p, z, ponte, tp in prep:
        w = tp["w"]; b = np.full((NH, NH), 1e9, np.float32); zz = np.zeros((NH, NH), np.float32); sg = segs(p, z); chao = sg[~(ponte[:-1] | ponte[1:])]
        for q, i in ((r.get("inicio"), 0), (r.get("fim"), -1)):        # a rotatória é um platô na cota da estrada
            if q == "rotatoria":
                m = np.linalg.norm(p - p[i], axis=1) < 60; t = suave(30, 60, np.linalg.norm(p - p[i], axis=1)); z[m] = (z[i] * (1 - t) + z * t)[m]
                an = np.linspace(0, 2 * np.pi, 25); a = np.stack([p[i][0] + 16 * np.cos(an), p[i][1] + 16 * np.sin(an)], 1); w0 = w; chao0 = segs(a, np.full(25, z[i])); b0 = np.full((NH, NH), 1e9, np.float32); z0_ = np.zeros((NH, NH), np.float32); fita(b0, z0_, chao0, 60.0, float(PASSO))
                t = suave(0, 1, (b0 - 15) / 38); T.H = np.where(b0 < 59, z[i] * (1 - t) + T.H * t, T.H).astype(np.float32); rotatoria(T, S, p[i], z[i], 28.0, 15.0)
        chao = segs(p, z)[~(ponte[:-1] | ponte[1:])]
        fita(b, zz, chao, w + 46.0, float(PASSO)); perto = b < w + 45
        dz = np.abs(T.H - zz); larg = np.clip(dz * 1.9, 5, 42); t = suave(0, 1, (b - w - 1.6) / larg); T.H = np.where(perto, zz * (1 - t) + T.H * t, T.H).astype(np.float32)
        q = perto & (b < w + 1.0 + larg) & (dz > 1.2); T.cob[q, 0] = np.maximum(T.cob[q, 0], (150 * (1 - t[q])).astype(np.uint8))
        if ponte.any():
            b2 = np.full((NH, NH), 1e9, np.float32); z2 = np.zeros((NH, NH), np.float32); i = np.where(ponte)[0]; k = slice(max(i[0] - 2, 0), i[-1] + 3); fita(b2, z2, segs(p[k], z[k]), w + 5.0, float(PASSO)); T.D = np.where(b2 < w + 4.5, z2, T.D).astype(np.float32)
    for a in aneis: plato(T, *a)
    for r, p, z, ponte, tp in prep:
        d, n = normais(p); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; zc = z + .02; w = tp["w"]
        corta = [int(np.argmin(np.abs(L - 26))) if r.get("inicio") == "rotatoria" else 0, int(np.argmin(np.abs(L - (L[-1] - 27.4)))) + 1 if r.get("fim") == "rotatoria" else len(p)]
        if r["tipo"] == "terra": corta[1] = len(p)
        for k, i in enumerate((0, -1)):                      # encosta na cidade no ponto exato: borda da rotatória ou da rua
            if (r.get("inicio") if k == 0 else r.get("fim_cidade")) != "nova_aurora": continue
            s = max(anel(p[i]) - 3.0, 5.2); s = s if k == 0 else L[-1] - s; j = int(np.searchsorted(L, s)) - (1 if k == 0 else 0); p[j] = [np.interp(s, L, p[:, 0]), np.interp(s, L, p[:, 1])]; z[j] = np.interp(s, L, z); zc[j] = z[j] - .01; corta[k] = j if k == 0 else j + 1
        q = slice(*corta); p, z, zc, ponte, d, n, L = (v[q] for v in (p, z, zc, ponte, d, n, L)); N = len(p)
        if r["tipo"] == "br":
            u = np.clip((L[-1] - L) / 170, 0, 1); u = suave(0, 1, u); u0 = suave(0, 1, np.clip(L / 120, 0, 1)); u = np.minimum(u, u0)
            c = 2 + 4.4 + (9.25 - 6.4) * u; h = 4.4 + (5.25 - 4.4) * u; pistas = [(c, h, -1), (-c, h, 1)]
        else: pistas = [(np.zeros(N), np.full(N, w), 1)]
        for c, h, sent in pistas:
            e = p + n * (c + h)[:, None]; di = p + n * (c - h)[:, None]; E3 = np.c_[e, zc]; D3 = np.c_[di, zc]; s = L
            if sent < 0: E3, D3, s = D3[::-1], E3[::-1], L[-1] - L[::-1]            # cada pista corre no seu sentido (mão direita)
            pista(S, E3, D3, s, tp["des"], float(h.mean()) if r["tipo"] != "br" else 5.25, sujo=.35 if r["tipo"] == "br" else .55)
            for i in range(N - 1): poligono(T.piso, *np.array([e[i], e[i + 1], di[i + 1], di[i]]).T, tp["piso"], 1.0, .5)
            b = np.full((NH, NH), 1e9, np.float32); q = np.zeros((NH, NH), np.float32); fita(b, q, segs(p + n * c[:, None], z), 9.0, float(PASSO)); T.afunda = np.maximum(T.afunda, (np.clip((float(h.mean()) - b) / 2.0, 0, 1) * 18 * (b < 9)).astype(np.uint8))
        # ponte: laje, barreiras e pilares
        if ponte.any():
            i = np.where(ponte)[0]; k = slice(max(i[0] - 3, 0), i[-1] + 4); P, Z, NN = p[k], z[k], n[k]; m = w + .5
            for lado in (1, -1):
                off = P + NN * m * lado; extruda(S, "cidade", off, Z, NN, JERSEY, C["concreto"], (.82, .81, .78), .5); extruda(S, "cidade", off + NN * .3 * lado, Z, NN, [(0, 0), (0, -1.5)][::lado], C["concreto"], (.7, .69, .66), .4)
                for a in range(len(P) - 1): dd = off[a + 1] - off[a]; S.obstaculo(*((off[a] + off[a + 1]) / 2), np.hypot(*dd) / 2 + .05, .3, np.arctan2(dd[1], dd[0]), Z[a] + .9)
            extruda(S, "cidade", P, Z - 1.5, NN, [(m + .3, 0), (-m - .3, 0)], C["concreto"], (.55, .54, .52), .3)
            if r["tipo"] == "br": extruda(S, "cidade", P, Z + .02, NN, [(-4, 0), (-4, .16), (4, .16), (4, 0)][::-1], C["concreto"], (.72, .71, .68), .4)
            for a in range(4, len(P) - 3, 7):
                for o in ((-9, 9) if r["tipo"] == "br" else (0,)):
                    c = P[a] + NN[a] * o; m2 = Malha(); m2.tubo([(0, 0, -14), (0, 0, -1.5)], .8, 10, C["concreto"], (.68, .67, .64), .4); m2.caixa(-1, 1, -3.6, 3.6, -2.5, -1.5, C["concreto"], (.7, .69, .66)); an = np.arctan2(NN[a][1], NN[a][0]) - np.pi / 2; S.malha("cidade", junta(m2, (*c, Z[a], np.cos(an), np.sin(an))), c)
        # defensas onde há aterro alto ou curva fechada, e na chegada da ponte
        if r["tipo"] != "terra":
            curv = np.abs(np.gradient(np.unwrap(np.arctan2(d[:, 1], d[:, 0])))) / 4; curv = gaussian_filter(curv, 6); perto_ponte = gaussian_filter(ponte.astype(float), 10) > .02
            for lado in (1, -1):
                o = p + n * (w + 14) * lado; queda = z - T.z(o[:, 0], o[:, 1]) > 2.6; quer = (queda | (curv > 1 / 420) | perto_ponte) & ~ponte; quer = gaussian_filter(quer.astype(float), 6) > .4; quer[:14] = False; quer[-14:] = False; quer &= ~ponte
                if r["id"] == "BR-932": quer &= ~((L > L[-1] - 760 - 90) & (L < L[-1] - 760 + 90) & (lado == 1)); enc = np.linalg.norm(p - prep[-1][1][-1], axis=1) < 26; quer &= ~enc
                for a, b in corridas(quer, 6): defensa(S, p[a:b] + n[a:b] * (w + .7) * lado, T.z(*(p[a:b] + n[a:b] * (w + .7) * lado).T), n[a:b], lado)
        saida.append(dict(r=r, p=p, z=z, n=n, d=d, L=L, w=w, ponte=ponte))
    dados["rodovias"] = saida; return saida


def corridas(m, minimo):
    m = np.r_[False, m, False]; d = np.diff(m.astype(int)); return [(a, b) for a, b in zip(np.where(d == 1)[0], np.where(d == -1)[0]) if b - a >= minimo]
