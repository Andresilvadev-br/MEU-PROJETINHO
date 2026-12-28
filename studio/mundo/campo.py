"""O campo: açudes, trilhas, povoados, sítios, linha de energia, eólicas, pedras. Tudo decidido pelo terreno, sempre igual para o mesmo mapa."""
from scipy.ndimage import distance_transform_edt, maximum_filter
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import dijkstra
from .margem import *

LAMA, CASCALHO = 10, 11


def longe_das_vias(T, vias, alcance=700.0):
    """Distância até a rodovia mais próxima na grade de 16 m."""
    b = np.full((NH // 8 + 1, NH // 8 + 1), 1e9, np.float32); z = np.zeros_like(b)
    for v in vias: fita(b, z, segs(v["p"], v["z"]), alcance, 16.0)
    return np.minimum(b, alcance)


def acudes(T, S, dados, vias):
    """Água parada em baixada: escolhe perto do ponto pedido o lugar mais plano e baixo, cava o fundo e ergue a barragem."""
    D = longe_das_vias(T, vias); h = T.H[::8, ::8]; gy, gx = np.gradient(h, 16.0); inc = np.hypot(gx, gy); g = np.arange(len(h)) * 16.0; X, Y = np.meshgrid(g, g); media = gaussian_filter(h, 12); usados = []; dados["acudes"] = []
    for q in REGIAO.get("acudes", []):
        (x, y), R = q["perto"], q["r"]; ok = (np.hypot(X - x, Y - y) < 620) & (D > R * 1.3 + 26) & (T.cid[::8, ::8] < .02) & (T.rio_d[::8, ::8] > R + 90) & (h > 3.5) & (T.dc[::8, ::8] > R + 260) & ~maximum_filter(T.reserva[::8, ::8], int(R / 8) | 1)
        for a, b, r in usados: ok &= np.hypot(X - a, Y - b) > r + R + 120
        if not ok.any(): print("   sem lugar para", q["nome"]); continue
        custo = np.where(ok, gaussian_filter(inc, R / 16) * 300 + (h - media) * 1.5 + np.hypot(X - x, Y - y) / 120, 1e9); j, i = np.unravel_index(custo.argmin(), custo.shape); cx, cy = i * 16.0, j * 16.0; usados.append((cx, cy, R))
        r = int((R * 1.4 + 90) / PASSO); J, I = np.mgrid[int(cy / PASSO) - r:int(cy / PASSO) + r, int(cx / PASSO) - r:int(cx / PASSO) + r]; w = (slice(J[0, 0], J[-1, 0] + 1), slice(I[0, 0], I[0, -1] + 1)); xx, yy = (I * PASSO).astype(np.float32), (J * PASSO).astype(np.float32)
        re = lambda x_, y_: R * (1 + .34 * fbm(np.float32(cx + (x_ - cx) / np.maximum(np.hypot(x_ - cx, y_ - cy), 1) * R), np.float32(cy + (y_ - cy) / np.maximum(np.hypot(x_ - cx, y_ - cy), 1) * R), R * 1.5, 2, SEM + 60)); d = np.hypot(xx - cx, yy - cy) - re(xx, yy); H = T.H[w]; nivel = float(np.percentile(H[(d > 2) & (d < 9)], 28)) - .25
        fundo = nivel + np.maximum(d * .11, -3.4); barra = np.maximum(H, nivel + .55 * (1 - suave(8, 22, d))) ; barra = np.where(H < nivel + .55, nivel + .55 * (1 - suave(9, 16, d)) + (H - nivel) * suave(9, 34, d), H); encosta = np.minimum(barra, nivel + .3 + np.maximum(d, 0) * .32)
        T.H[w] = np.where(d < 0, np.minimum(H, fundo), encosta * (1 - suave(0, 3, d)) * 0 + np.where(d < 3, nivel + d * .11, encosta)).astype(np.float32); T.rio_d[w] = np.minimum(T.rio_d[w], np.maximum(d + 21, 0)); T.cob[w][..., 0] = np.maximum(T.cob[w][..., 0], (255 * (1 - suave(4, 13, d)))).astype(np.uint8)
        f = T.piso[w[0].start * 2:w[0].stop * 2, w[1].start * 2:w[1].stop * 2]; f[np.repeat(np.repeat(T.H[w] < nivel - .7, 2, 0), 2, 1) & (np.repeat(np.repeat(d, 2, 0), 2, 1) < 0)] = 8; f[np.repeat(np.repeat((d > -7) & (d < 5), 2, 0), 2, 1) & (f == 0)] = LAMA
        a = np.linspace(0, 2 * np.pi, 49)[:-1]; ra = re(cx + np.cos(a) * R, cy + np.sin(a) * R) + 5; P = np.c_[np.r_[cx, cx + np.cos(a) * ra], np.r_[cy, cy + np.sin(a) * ra], np.full(49, nivel)]; UV = P[:, :2] - [cx, cy]; S.malha("agua", [P, np.tile([0, 0, 1.0], (49, 1)), UV, UV * 0 + 1, np.ones((49, 3)), np.array([(0, k + 1, (k + 1) % 48 + 1) for k in range(48)]).ravel()], (cx, cy))
        dados["acudes"].append(dict(nome=q["nome"], x=cx, y=cy, r=round(float(ra.max()), 1), z=round(nivel, 2)))


def trilhas(T, S, dados, vias):
    """Caminhos de terra que procuram a rota mais fácil: ligam estrada, açude, mirante escondido e povoado."""
    D = longe_das_vias(T, vias, 2600.0); n = len(D); h = T.H[::8, ::8].astype(float); cid = T.cid[::8, ::8]; rio = T.rio_d[::8, ::8]; res = maximum_filter(T.reserva[::8, ::8], 3); gy, gx = np.gradient(h, 16.0); inc = np.hypot(gx, gy); custo = 1 + (inc * 7) ** 2 + 40 * (cid > .15) + 60 * res + 500 * ((rio < 26) | (h < 2.2)) + 1.2 * np.clip(fbm(*[a.astype(np.float32) for a in np.meshgrid(np.arange(n) * 16., np.arange(n) * 16.)], 240, 2, SEM + 61) + .2, 0, 1) + 6 * (D < 14)
    ix = np.arange(n * n).reshape(n, n); L, C, W = [], [], []
    for dy, dx in ((0, 1), (1, 0), (1, 1), (1, -1)):
        a = ix[:n - dy, max(-dx, 0):n - max(dx, 0)]; b = ix[dy:, max(dx, 0):n + min(dx, 0)]; w = (custo.ravel()[a] + custo.ravel()[b]) / 2 * np.hypot(dx, dy) + np.abs(h.ravel()[a] - h.ravel()[b]) * .9; L += [a.ravel(), b.ravel()]; C += [b.ravel(), a.ravel()]; W += [w.ravel()] * 2
    M = coo_matrix((np.concatenate(W), (np.concatenate(L), np.concatenate(C))), shape=(n * n, n * n)).tocsr(); no = lambda p: ix[int(np.clip(round(p[1] / 16), 0, n - 1)), int(np.clip(round(p[0] / 16), 0, n - 1))]
    # mirantes escondidos: topos de morro com vista, longe do asfalto
    topo = (h == maximum_filter(h, 41)) & (h > 24) & (cid < .02) & (D > 130) & (D < 900) & (np.minimum(np.minimum(*np.mgrid[0:n, 0:n]), n - 1 - np.maximum(*np.mgrid[0:n, 0:n])) > 26); c = sorted([(-(h[j, i] - gaussian_filter(h, 18)[j, i]), i * 16.0, j * 16.0) for j, i in zip(*np.where(topo))])[:9]; dados["vistas"] = [dict(nome=nm, x=x, y=y, z=round(float(T.z1(x, y)), 1)) for nm, (_, x, y) in zip(("Pedra do Gavião", "Alto da Jurema", "Cruzeiro do Monte", "Pedra Rachada", "Serrote do Vento", "Alto do Umbuzeiro", "Morro da Onça", "Pedra do Navio", "Alto da Boa Vista"), c)]
    fim = [("Trilha " + ("da " if a["nome"].startswith("Lagoa") else "do ") + a["nome"], (a["x"], a["y"]), a["r"] + 7) for a in dados["acudes"]] + [("Trilha " + v["nome"], (v["x"], v["y"]), 0) for v in dados["vistas"]]; est = np.vstack([v["p"][14:-14:4] for v in vias if v["r"]["tipo"] != "br"]); ruim = np.concatenate([(v["ponte"] | v["tunel"])[14:-14:4] for v in vias if v["r"]["tipo"] != "br"]); est = est[~ruim]; pernas = []
    for nome, p, folga in fim:
        if folga: p = np.array(p); u = est[np.argmin(np.linalg.norm(est - p, axis=1))] - p; p = p + u / np.linalg.norm(u) * (folga + 9); folga = 0      # a trilha para na beira da água
        d = np.linalg.norm(est - p, axis=1); k = np.argsort(d)[:60:20]; pernas.append((nome, est[k[0]], np.array(p), folga)); longe_ = est[(d > d.min() + 500) & (d < 2600)]; pernas.append((nome, longe_[np.argmin(np.linalg.norm(longe_ - p, axis=1))], np.array(p), folga)) if len(longe_) else None
    usado = np.zeros(n * n, bool); w = 1.9; dados["trilhas"] = []; g = np.full((NH, NH), 1e9, np.float32); zz = np.zeros((NH, NH), np.float32)
    dist, pred = dijkstra(M, indices=[no(p) for _, _, p, _ in pernas], return_predecessors=True, limit=2600); gv = np.full((NH, NH), 1e9, np.float32); zv = np.zeros((NH, NH), np.float32); [fita(gv, zv, segs(v["p"], v["z"]), 26.0, float(PASSO)) for v in vias]
    for k, (nome, a, b, folga) in enumerate(pernas):
        q = no(a); c = [q]
        while pred[k, q] >= 0 and len(c) < 900: q = pred[k, q]; c.append(q)
        if q != no(b) or len(c) < 6: continue
        P = np.array([[v % n * 16.0, v // n * 16.0] for v in c]); P[0] = a; P = P[np.linalg.norm(P - b, axis=1) >= folga] if folga else P; ja = np.array([usado[v] for v in c[:len(P)]]); usado[c] = True
        if len(P) < 5 or ja.mean() > .8: continue
        P = gaussian_filter(P, (1.1, 0), mode="nearest"); P[0] = a; p = curva(P[::2] if len(P) > 8 else P, 4.0); z = gaussian_filter(T.z(*p.T), 3, mode="nearest"); z[:3] = T.z(*p[:3].T); fita(g, zz, segs(p, z), w + 5.0, float(PASSO)); dados["trilhas"].append((nome, p))
    livre = (np.repeat(np.repeat(T.piso[::2, ::2][:NH, :NH] == 0, 1, 0), 1, 1)); f = np.zeros((NH, NH), bool); f[:-1, :-1] = livre[:NH - 1, :NH - 1]; m = (g < w + 4.5) & f & (gv > 11) & ~T.reserva & (T.D < -500); t = 1 - suave(w, w + 4, g); T.H = np.where(m, zz * t + T.H * (1 - t), T.H).astype(np.float32)
    k = (255 * (1 - suave(w - .3, w + 2.2, g)) * f).astype(np.uint8); T.cob[..., 0] = np.maximum(T.cob[..., 0], k); T.cob[..., 3] = np.minimum(T.cob[..., 3], 255 - k); alto = suave(95, 125, T.H); T.cob[..., 2] = np.maximum(T.cob[..., 2], (k * .42 * alto).astype(np.uint8)); T.trilha = g
    x = np.where(g < w + .6, 4, 0).astype(np.uint8); molhado = (T.rio_d < 62) | ((fbm(*[a.astype(np.float32) for a in np.meshgrid(np.arange(NH) * 2., np.arange(NH) * 2.)], 90, 2, SEM + 62) > .30) & (T.H < 60)); x[(x > 0) & molhado] = LAMA; x[(x > 0) & (T.H > 110)] = CASCALHO; x[(x > 0) & (T.dc < 420)] = 6; x = np.repeat(np.repeat(x[:-1, :-1], 2, 0), 2, 1); T.piso = np.where((T.piso == 0) & (x > 0), x, T.piso).astype(np.uint8); dados["km_trilha"] = round(sum(len(p) for _, p in dados["trilhas"]) * 4 / 1000, 1)


def povoados(T, prep):
    """Fileiras de casas à beira da estrada e sítios espalhados: entram na lista de lotes de margem, já com lugar certo."""
    for v in prep: v["d"], v["n"] = normais(v["p"])
    r = rng(72); fixos = [(g["via"], g["_s"], g["w"]) for g in REGIAO["margens"]]; novos = []; T.povoados = []
    def cabe(v, s, w, l, prof):
        L = v["L"]; i = int(np.argmin(np.abs(L - s))); m = int((w / 2 + 14) / 4)
        if s < 70 or s > L[-1] - 70 or (v["ponte"] | v["tunel"])[max(i - m, 0):i + m].any() or any(a == v["r"]["id"] and abs(b - s) < (c + w) / 2 + 6 for a, b, c in fixos): return False
        for q, a, _, o, _ in T.juncoes:
            if v["r"]["id"] in (a, o) and np.linalg.norm(v["p"][i] - q) < w / 2 + 34: return False
        n = v["n"][i]; c = v["p"][i] + n * l * (v["w"] + prof * .6); j = (int(np.clip(c[1] / PASSO, 0, NH - 1)), int(np.clip(c[0] / PASSO, 0, NH - 1))); outra = min([np.linalg.norm(u["p"] - c, axis=1).min() for u in prep if u is not v] + [1e9])
        return T.cid[j] < .05 and T.rio_d[j] > 70 and T.dc[j] > 130 and not T.reserva[j] and abs(float(T.H[j]) - v["z"][i]) < 3.4 and outra > prof
    via = {v["r"]["id"]: v for v in prep}
    for q in REGIAO.get("povoados", []):
        v = via[q["via"]]; s0 = q["s"]; T.povoados.append((q, v)); obra = iter(["igreja", "loja", "loja"] + [("casa_platibanda", "casa_platibanda", "casa_muro", "casa_platibanda", "chale")[int(r.random() * (5 if q.get("serra") else 4))] for _ in range(60)]); feito = 0
        for k in range(q["n"]):
            for l in (1, -1):
                f = next(obra); w = {"igreja": 20, "loja": 9, "casa_muro": 13, "chale": 12}.get(f, 8 + 3 * r.random()); prof = 26 if f == "igreja" else 17; s = s0 + k * 15.5 + (6 if l < 0 else 0)
                if not cabe(v, s, w, l, prof): continue
                novos.append(dict(id=f'{q["nome"]}_{k}_{l}', via=q["via"], _s=float(s), s=s, lado=l, f=f, k=("BODEGA", "MERCEARIA", "BAR DO")[feito % 3], w=w, d=prof, tipo="", rampa=12, povoado=True)); feito += 1
        s1 = s0 + q["n"] * 15.5; fixos.append((q["via"], (s0 + s1) / 2, s1 - s0 + 30)); q["_fim"] = s1
    for v in prep:                                                           # sítios de quando em quando
        if v["r"]["tipo"] == "br": continue
        s = 260 + 200 * r.random()
        while s < v["L"][-1] - 200:
            l = 1 if r.random() < .5 else -1; w = 26 + 6 * r.random()
            for t in (l, -l):
                if cabe(v, s, w, t, 34): novos.append(dict(id="sitio", via=v["r"]["id"], _s=float(s), s=s, lado=t, f="sitio", k="BODEGA", w=w, d=34, tipo="", rampa=16, sitio=True)); fixos.append((v["r"]["id"], s, w)); break
            s += 420 + 480 * r.random()
    REGIAO["margens"] = [g for g in REGIAO["margens"] if not g.get("povoado") and not g.get("sitio")] + novos


def rua_do_povoado(T, S, dados, vias):
    """Postes de luz e nome na entrada de cada povoado."""
    via = {v["r"]["id"]: v for v in vias}; dados["povoados"] = []
    for q in REGIAO.get("povoados", []):
        v = via[q["via"]]; L = v["L"]; at = lambda s: int(np.argmin(np.abs(L - s))); m = at((q["s"] + q["_fim"]) / 2); dados["povoados"].append(dict(nome=q["nome"], x=round(float(v["p"][m][0]), 1), y=round(float(v["p"][m][1]), 1), r=round((q["_fim"] - q["s"]) / 2 + 60, 1))); ps = []
        for s in np.arange(q["s"] - 10, q["_fim"] + 12, 31.0):
            i = at(s); d, n = v["d"][i], v["n"][i]; c = v["p"][i] + n * (v["w"] + 1.1); z = T.z1(*c); an = np.arctan2(-d[1], -d[0]); S.instancia("poste", *c, z, an); S.obstaculo(*c, .16, 0, 0, z + 9); S.lampada(*(c - n * 1.9), z + 7.4, 0); ps.append(np.r_[c, z])
        for A, B in zip(ps, ps[1:]):
            for h in (8.6, 6.7): t = np.linspace(0, 1, 7)[:, None]; P = (A + [0, 0, h]) * (1 - t) + (B + [0, 0, h]) * t; P[:, 2] -= (4 * t * (1 - t))[:, 0] * .45; fio(S, P)


def energia(T, S, vias):
    """Linha de transmissão: torres a cada vão, seis cabos com barriga. Passa por cima de estrada e longe de casa."""
    D = longe_das_vias(T, vias, 60.0)
    for linha in REGIAO.get("linhas_energia", []):
        p = []; q = np.array(linha, float)
        for a, b in zip(q, q[1:]): k = max(int(round(np.linalg.norm(b - a) / 205)), 1); p += [a + (b - a) * i / k for i in range(k)]
        p.append(q[-1]); p = np.array(p); ok = []
        for i, c in enumerate(p):
            u = p[min(i + 1, len(p) - 1)] - p[max(i - 1, 0)]; u /= np.linalg.norm(u)
            for e in (0, 18, -18, 34, -34, 50, -50):
                t = c + u * e; j = (int(t[1] / PASSO), int(t[0] / PASSO))
                if D[int(t[1] / 16), int(t[0] / 16)] > 26 and T.rio_d[j] > 34 and T.cid[j] < .3 and not T.reserva[j] and T.piso[int(t[1]), int(t[0])] == 0: ok.append((t, u)); break
        for t, u in ok: z = T.z1(*t) - .3; S.instancia("torre_energia", *t, z, np.arctan2(u[1], u[0])); S.obstaculo(*t, 2.4, 2.4, np.arctan2(u[1], u[0]), z + 30)
        for (a, u), (b, w_) in zip(ok, ok[1:]):
            if np.linalg.norm(b - a) > 330: continue
            for h, y in ((21.6, 5.2), (21.6, -5.2), (25.6, 3.9), (25.6, -3.9), (17.6, 4.4), (17.6, -4.4)):
                P0 = np.r_[a + np.array([-u[1], u[0]]) * y, T.z1(*a) + h]; P1 = np.r_[b + np.array([-w_[1], w_[0]]) * y, T.z1(*b) + h]; t = np.linspace(0, 1, 13)[:, None]; P = P0 * (1 - t) + P1 * t; P[:, 2] -= (4 * t * (1 - t))[:, 0] * 5.5; [fio(S, P[k:k + 7]) for k in (0, 6)]


def eolicas(T, S, dados, vias):
    """Aerogeradores nas cristas da serra do sudoeste. As pás giram no jogo."""
    D = longe_das_vias(T, vias); h = T.H[::8, ::8]; g = np.arange(len(h)) * 16.0; X, Y = np.meshgrid(g, g); c = REGIAO["eolicas"]; ok = (np.hypot(X - c["centro"][0], Y - c["centro"][1]) < c["raio"]) & (D > 95) & (T.trilha[::8, ::8] > 45) & (T.cid[::8, ::8] < .01) & (h > c["acima"]); v = np.where(ok, h, -1.0); out = []
    while len(out) < c["n"] and v.max() > 0: j, i = np.unravel_index(v.argmax(), v.shape); x, y = i * 16.0, j * 16.0; out.append([x, y, round(float(T.z1(x, y)), 2)]); v[np.hypot(X - x, Y - y) < 270] = -1
    dados["eolicas"] = out
    for x, y, z in out: S.obstaculo(x, y, 2.3, 0, 0, z + 60)


def pedras(T, S):
    """Matacões e lajedos onde a rocha aflora, mais alguns soltos na serra e no agreste."""
    n = TAM // 12; r = rng(77); y, x = np.mgrid[0:n, 0:n] * 12.0; x += r.random((n, n)) * 12; y += r.random((n, n)) * 12; s, k = r.random((n, n)), r.random((n, n)); i, j = (x / PASSO).astype(int), (y / PASSO).astype(int); ro = T.cob[j, i, 2] / 255.0; H = T.H[j, i]; seco = suave(3300, 1700, x) * suave(6900, 6200, y) * suave(2500, 3300, y)
    m = (T.piso[y.astype(int), x.astype(int)] == 0) & (T.cid[j, i] < .05) & (T.rio_d[j, i] > 30) & (H > 2) & ~T.reserva[j, i] & (T.trilha[j, i] > 5) & (s < .015 + .20 * suave(.25, .8, ro) + .018 * seco + .02 * suave(110, 160, H)) & (T.longe[j, i] > 9)
    for a, b in zip(*np.where(m)):
        g = k[a, b] < .22; e = .55 + 1.1 * k[a, b] if not g else .8 + 4 * k[a, b]; S.instancia("pedra_g" if g else "pedra", x[a, b], y[a, b], H[a, b] - .12 * e, k[a, b] * 60, e)
        if g: S.obstaculo(x[a, b], y[a, b], 1.9 * e, 0, 0, H[a, b] + 2 * e)
        elif T.longe[a * 6, b * 6] < 120: S.obstaculo(x[a, b], y[a, b], .5 * e, 0, 0, H[a, b] + .6 * e)
