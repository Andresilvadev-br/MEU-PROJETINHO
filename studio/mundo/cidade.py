"""Cidade: malha de ruas, cruzamentos, quadras, calçadas, lotes, postes e árvores. Tudo sai da ficha da região."""
from collections import defaultdict
from .vias import *
from . import construcoes as K

RUAS = ["Rua da Aurora Nova", "Rua do Cajueiro", "Rua Dona Severina", "Rua do Frevo", "Rua Mestre Galdino", "Rua das Mangueiras", "Rua do Sol Nascente", "Rua Padre Inácio", "Rua do Maracatu", "Rua Joana Bezerril", "Rua do Engenho", "Rua da Jangada", "Rua Capitão Virgulino", "Rua das Rendeiras", "Rua do Baobá", "Rua Coronel Amâncio", "Rua do Mercado", "Rua da Ladeira", "Rua do Pitombeiro", "Rua São Severino", "Rua do Farol", "Rua das Acácias", "Rua Professora Zélia", "Rua do Alecrim", "Rua do Barro", "Rua Nova Esperança", "Rua do Coreto", "Rua Luiz do Fole", "Rua da Matriz", "Rua Vitalino Alves", "Rua do Umbuzeiro", "Rua Santa Rita", "Rua dos Pescadores", "Rua Quinze de Junho", "Rua do Triunfo", "Rua Azul", "Rua das Flores", "Rua do Comércio", "Rua Barão do Aruá", "Rua Dois Irmãos"]
rot = lambda a: np.array([[np.cos(a), -np.sin(a)], [np.sin(a), np.cos(a)]])


class Grafo:
    def __init__(s): s.n, s.e, s.rot = [], {}, {}

    def no(s, p, tol=1.0):
        p = np.asarray(p, float)
        if s.n:
            d = np.linalg.norm(np.array(s.n) - p, axis=1); i = int(d.argmin())
            if d[i] < tol: return i
        s.n.append(p); return len(s.n) - 1

    def liga(s, a, b, **k):
        if a != b: s.e[(min(a, b), max(a, b))] = dict(k)

    def grau(s):
        g = defaultdict(list)
        for a, b in s.e: g[a].append(b); g[b].append(a)
        return g

    def faces(s):
        """Contornos fechados à esquerda de cada sentido de cada rua."""
        g = s.grau(); ordem = {}
        for a, v in g.items(): ordem[a] = sorted(v, key=lambda b: np.arctan2(*(s.n[b] - s.n[a])[::-1]))
        feito, out = set(), []
        for a, b in list(s.e) + [(b, a) for a, b in s.e]:
            if (a, b) in feito: continue
            f, u, v = [], a, b
            while (u, v) not in feito:
                feito.add((u, v)); f.append(u); o = ordem[v]; u, v = v, o[(o.index(u) - 1) % len(o)]      # vira o máximo à esquerda
            out.append(f)
        return out


def area(p): p = np.asarray(p); return .5 * np.sum(p[:, 0] * np.roll(p[:, 1], -1) - np.roll(p[:, 0], -1) * p[:, 1])


def corta_reta(o, d, poly):
    """Trechos da reta o + t d dentro do polígono: lista de (t0, lado0, t1, lado1)."""
    t = []; n = len(poly)
    for i in range(n):
        a, b = poly[i], poly[(i + 1) % n]; e = b - a; det = d[0] * -e[1] + d[1] * e[0]
        if abs(det) < 1e-9: continue
        r = a - o; tt = (r[0] * -e[1] + r[1] * e[0]) / det; u = (d[0] * r[1] - d[1] * r[0]) / det
        if 0 <= u < 1: t.append((tt, i))
    t.sort(); return [(*t[i], *t[i + 1]) for i in range(0, len(t) - 1, 2)]


def ruas(cid):
    G = Grafo(); r = rng(*cid["centro"])
    for nome, av in cid["avenidas"].items():
        p = curva(av["pontos"], 62.0)
        for c in av["pontos"]: p[np.linalg.norm(p - c, axis=1).argmin()] = c
        ids = [G.no(q, 14.0) for q in p]
        for a, b in zip(ids, ids[1:]): G.liga(a, b, tipo=av["tipo"], nome=nome, **{k: av[k] for k in ("zona", "orla") if k in av})
    for x, y, R in cid["rotatorias"]: G.rot[G.no((x, y), 5)] = R
    for f in G.faces():
        P = np.array([G.n[i] for i in f])
        if area(P) < 1e4: continue
        for k, b in enumerate(cid["bairros"]):
            if not dentro(P, np.array([b["ponto"]], float))[0]: continue
            R0 = rot(np.radians(b["ang"])); c = np.array(b["ponto"], float); Q = (P - c) @ R0; linhas = []
            for eixo, esp in ((0, b["quadra"][0]), (1, b["quadra"][1])):
                x = Q[:, eixo].min() + esp * .55
                while x < Q[:, eixo].max() - esp * .35: linhas.append((eixo, x, r.random() * .03 - .015)); x += esp * (.86 + .28 * r.random())
            cruz = defaultdict(list); pontas = []
            for i, (eixo, x, g) in enumerate(linhas):
                o = np.array([x, 0.0]) if eixo == 0 else np.array([0.0, x]); d = np.array([-np.sin(g), np.cos(g)]) if eixo == 0 else np.array([np.cos(g), np.sin(g)])
                for t0, l0, t1, l1 in corta_reta(o, d, Q):
                    if t1 - t0 > 45: cruz[i].append([t0, t1, l0, l1, o, d, []])
            for i, (ei, *_) in enumerate(linhas):
                for j, (ej, *_) in enumerate(linhas):
                    if ei == 0 and ej == 1:
                        for a in cruz[i]:
                            for bb in cruz[j]:
                                M = np.array([a[5], -bb[5]]).T; t, u = np.linalg.solve(M, bb[4] - a[4])
                                if a[0] + 2 < t < a[1] - 2 and bb[0] + 2 < u < bb[1] - 2: q = tuple(a[4] + a[5] * t); a[6].append((t, q)); bb[6].append((u, q))
            for i in cruz:
                nome = RUAS[(i + k * 11) % len(RUAS)]
                for t0, t1, l0, l1, o, d, xs in cruz[i]:
                    xs.sort(); w = [R0 @ np.array(q) + c for _, q in xs]; ts = [q[0] for q in xs]
                    for a in range(len(w) - 1):
                        if r.random() > .07: G.liga(G.no(w[a], .5), G.no(w[a + 1], .5), tipo=b["via"], nome=nome, bairro=b["nome"], zona=b["zona"])
                    for t, l, viz, q in ((t0, l0, ts[0] - t0 if ts else 0, w[0] if w else None), (t1, l1, t1 - ts[-1] if ts else 0, w[-1] if w else None)):
                        if q is not None and viz > 34: pontas.append((R0 @ (o + d * t) + c, q, nome, f[l], f[(l + 1) % len(f)], b))
            for p, q, nome, na, nb, b in pontas:                          # encontro com a avenida: divide o trecho dela
                perto = [i for i in range(len(G.n)) if np.linalg.norm(G.n[i] - p) < 30 and i in {x for e, v in G.e.items() if v["tipo"] in ("avenida", "avenida_simples", "coletora") for x in e}]
                g = G.grau(); livre = [i for i in perto if len(g[i]) == 2 and i not in G.rot]
                ocup = [i for i in perto if len(g[i]) > 2 or i in G.rot]
                if ocup: continue
                if livre:
                    m = min(livre, key=lambda i: np.linalg.norm(G.n[i] - p))
                    if np.linalg.norm(G.n[m] - p) < 26:
                        G.n[m] = p.copy() if len(livre) == 1 else G.n[m]; G.liga(m, G.no(q, .5), tipo=b["via"], nome=nome, bairro=b["nome"], zona=b["zona"]); continue
                for (x, y), v in list(G.e.items()):
                    A, B = G.n[x], G.n[y]; L = np.linalg.norm(B - A); u = np.dot(p - A, B - A) / L ** 2
                    if v["tipo"] in ("avenida", "avenida_simples", "coletora") and 0 < u < 1 and np.linalg.norm(A + (B - A) * u - p) < 1.0:
                        m = len(G.n); G.n.append(p.copy()); del G.e[(x, y)]; G.liga(x, m, **v); G.liga(m, y, **v); G.liga(m, G.no(q, .5), tipo=b["via"], nome=nome, bairro=b["nome"], zona=b["zona"]); break
    # limpeza: becos, ângulos fechados demais e trechos curtos
    grandes = ("avenida", "avenida_simples", "coletora")
    av = np.array([[*G.n[a], *G.n[b]] for (a, b), v in G.e.items() if v["tipo"] in grandes])
    for (a, b), v in list(G.e.items()):                                    # rua colada na avenida, quase paralela: sai
        if v["tipo"] in grandes: continue
        for t in (.2, .4, .5, .6, .8):
            p = G.n[a] * (1 - t) + G.n[b] * t; d = av[:, 2:] - av[:, :2]; u = np.clip(((p - av[:, :2]) * d).sum(1) / (d * d).sum(1), 0, 1); dist = np.linalg.norm(av[:, :2] + d * u[:, None] - p, axis=1).min()
            if dist < 27 and min(np.linalg.norm(p - G.n[a]), np.linalg.norm(p - G.n[b])) > dist * 1.3 + 2: G.e.pop((a, b), None); break
    for _ in range(30):
        g = G.grau(); tira = set()
        for (a, b), v in G.e.items():
            if v["tipo"] in grandes: continue
            if len(g[a]) == 1 or len(g[b]) == 1 or np.linalg.norm(G.n[a] - G.n[b]) < 24: tira.add((a, b)); continue
            for u, w in ((a, b), (b, a)):
                d = G.n[w] - G.n[u]; d = d / np.linalg.norm(d)
                for x in g[u]:
                    if x != w:
                        e = G.n[x] - G.n[u]; e = e / np.linalg.norm(e)
                        if np.dot(d, e) > .78: tira.add((a, b))
        if not tira: break
        for e in tira: G.e.pop(e, None)
    return G


def geometria(G):
    """Recuo de cada rua em cada cruzamento e a curva de cada esquina."""
    g = G.grau(); rec, lado, esq = {}, {}, {}
    for v, viz in g.items():
        p = G.n[v]; viz = sorted(viz, key=lambda b: np.arctan2(*(G.n[b] - p)[::-1])); k = len(viz); W = [TIPOS[G.e[(min(v, b), max(v, b))]["tipo"]]["w"] for b in viz]
        D = [(G.n[b] - p) / np.linalg.norm(G.n[b] - p) for b in viz]; Nn = [np.array([-d[1], d[0]]) for d in D]
        if v in G.rot:
            R = G.rot[v]
            for b, d, n, w in zip(viz, D, Nn, W): s = np.sqrt(R * R - w * w); rec[(v, b)] = s; lado[(v, b)] = (p + d * s + n * w, p + d * s - n * w)
            for i in range(k):
                j = (i + 1) % k; a = lado[(v, viz[i])][0] - p; b = lado[(v, viz[j])][1] - p; a0 = np.arctan2(a[1], a[0]); a1 = np.arctan2(b[1], b[0]); a1 += 2 * np.pi * (a1 <= a0); t = np.linspace(a0, a1, max(int((a1 - a0) * R / 3), 2)); esq[(v, viz[i], viz[j])] = p + R * np.stack([np.cos(t), np.sin(t)], 1)
            continue
        if k == 1: rec[(v, viz[0])] = 0.0; lado[(v, viz[0])] = (p + Nn[0] * W[0], p - Nn[0] * W[0]); esq[(v, viz[0], viz[0])] = np.array([p + Nn[0] * W[0], p - Nn[0] * W[0]]); continue
        s = [0.0] * k; info = []
        for i in range(k):
            j = (i + 1) % k; th = (np.arctan2(D[j][1], D[j][0]) - np.arctan2(D[i][1], D[i][0])) % (2 * np.pi)
            if th > np.radians(155): info.append(None); continue
            M = np.array([D[i], -D[j]]).T; t, u = np.linalg.solve(M, (-Nn[j] * W[j]) - (Nn[i] * W[i])); R = 9.0 if max(W[i], W[j]) > 6 else 5.0; c = R / np.tan(th / 2); c = min(c, 14.0); s[i] = max(s[i], t + c); s[j] = max(s[j], u + c); info.append((t, u, c))
        if k == 2 and all(q is None for q in info) and abs(W[0] - W[1]) < .1:                 # só uma dobra suave: emenda em esquadria, sem cruzamento
            m = Nn[0] - Nn[1]; m /= np.linalg.norm(m); e = W[0] / max(np.dot(m, Nn[0]), .3); a, b = p + m * e, p - m * e
            rec[(v, viz[0])] = rec[(v, viz[1])] = 0.0; lado[(v, viz[0])] = (a, b); lado[(v, viz[1])] = (b, a); esq[(v, viz[0], viz[1])] = a[None]; esq[(v, viz[1], viz[0])] = b[None]; continue
        for i in range(k):
            s[i] = max(s[i], .5) + .3; rec[(v, viz[i])] = s[i]; lado[(v, viz[i])] = (p + D[i] * s[i] + Nn[i] * W[i], p + D[i] * s[i] - Nn[i] * W[i])
        for i in range(k):
            j = (i + 1) % k; A, B = lado[(v, viz[i])][0], lado[(v, viz[j])][1]
            if info[i] is None:
                esq[(v, viz[i], viz[j])] = np.array([A, B])
                if k == 2 and abs(D[i] @ D[j]) < .9:                     # curva fechada de duas ruas: o lado de fora também é redondo, e não cortado
                    t, _ = np.linalg.solve(np.array([D[i], -D[j]]).T, (-Nn[j] * W[j]) - (Nn[i] * W[i])); X = p + D[i] * t + Nn[i] * W[i]; q = np.linspace(0, 1, 8)[:, None]; esq[(v, viz[i], viz[j])] = A * (1 - q) ** 2 + 2 * X * q * (1 - q) + B * q ** 2
                continue
            t, u, c = info[i]; X = p + D[i] * t + Nn[i] * W[i]; a, b = X + D[i] * c, X + D[j] * c; q = np.linspace(0, 1, 8)[:, None]; bez = a * (1 - q) ** 2 + 2 * X * q * (1 - q) + b * q ** 2; esq[(v, viz[i], viz[j])] = np.vstack([A, bez, B])
    return g, rec, lado, esq


def limpa(p, tol=.05):
    p = np.asarray(p); k = np.linalg.norm(p - np.roll(p, 1, 0), axis=1) > tol; return p[k]


def desloca(p, d):
    """Leva o contorno fechado para a esquerda (para dentro da quadra), com esquadria nos cantos."""
    a = p - np.roll(p, 1, 0); b = np.roll(p, -1, 0) - p; a /= np.linalg.norm(a, axis=1)[:, None]; b /= np.linalg.norm(b, axis=1)[:, None]
    na, nb = np.stack([-a[:, 1], a[:, 0]], 1), np.stack([-b[:, 1], b[:, 0]], 1); m = na + nb; m /= np.linalg.norm(m, axis=1)[:, None] + 1e-9; return p + m * (d / np.clip((m * nb).sum(1), .45, 1))[:, None]


def cidade(T, S, dados, cid):
    T.rod = np.isin(T.piso, (1, 2, 4)).copy(); G = ruas(cid); g, rec, lado, esq = geometria(G); G.grau_ = g; r = rng(7, *cid["centro"]); centro = np.array(cid["centro"], float)
    acum = {}                                                       # metros ao longo, contínuo nas emendas sem cruzamento
    def corrente(a, b):
        ini = (a, b); u, v = a, b; vis = set()
        while len(g[u]) == 2 and rec[(u, v)] == 0 and (u, v) not in vis: vis.add((u, v)); w = [x for x in g[u] if x != v][0]; u, v = w, u
        s = 0.0; cad = []
        while True:
            cad.append((u, v)); L = np.linalg.norm(G.n[u] - G.n[v]); acum[(u, v)] = (s, ); s += L
            if len(g[v]) == 2 and rec[(v, u)] == 0 and len(cad) < 200: w = [x for x in g[v] if x != u][0]; u, v = v, w
            else: break
        for q in cad: acum[q] = (acum[q][0], s)
        return cad
    feitas = set(); vias_json = []
    for (a, b), v in sorted(G.e.items()):
        if (a, b) in feitas or (b, a) in feitas: continue
        cad = corrente(a, b); tp = TIPOS[v["tipo"]]; w = tp["w"]; vias_json.append(dict(n=v["nome"], t=v["tipo"], p=[[round(float(c), 1) for c in G.n[q]] for q in [cad[0][0]] + [x[1] for x in cad]]))
        tot = acum[cad[0]][1]; r0, r1 = rec[(cad[0][0], cad[0][1])], rec[(cad[-1][1], cad[-1][0])]
        for u, x in cad:
            feitas.add((u, x)); E0, D0 = lado[(u, x)]; D1, E1 = lado[(x, u)]; s0 = acum[(u, x)][0]; L = np.linalg.norm((E1 + D1 - E0 - D0) / 2); n = max(int(np.ceil(L / 8)), 1); t = np.linspace(0, 1, n + 1)[:, None]
            E = E0 * (1 - t) + E1 * t; D = D0 * (1 - t) + D1 * t; s = s0 + rec[(u, x)] + t[:, 0] * L; f0 = s - r0 if len(g[cad[0][0]]) > 2 else np.full(n + 1, 999.); f1 = tot - r1 - s if len(g[cad[-1][1]]) > 2 else np.full(n + 1, 999.)
            pista(S, np.c_[E, T.z(*E.T) + .02], np.c_[D, T.z(*D.T) + .02], s, tp["des"], w, f0, f1, .5 if w > 6 else .7); T.pol.append((np.array([E0, E1, D1, D0]), tp["piso"]))
            if tp["cant"]:                                                # canteiro central com árvores e poste de dois braços
                d = (E1 + D1 - E0 - D0) / 2 / L; nn = np.array([-d[1], d[0]]); c0 = (E0 + D0) / 2 + d * (4.5 if rec[(u, x)] > 0 else 0); c1 = (E1 + D1) / 2 - d * (4.5 if rec[(x, u)] > 0 else 0); LL = np.linalg.norm(c1 - c0)
                if LL > 6:
                    k = max(int(LL // 9), 1); tt = np.linspace(0, 1, k + 1)[:, None]; h = 1.5; A = c0 + (c1 - c0) * tt; B = np.vstack([A - nn * h, (A + nn * h)[::-1]]); ilha_tira(S, A - nn * h, A + nn * h, T); T.pol2.append((B, 0))
                    for q in range(int(LL // 13)):
                        pt = c0 + d * (6 + q * 13); z = T.z1(*pt) + .15
                        if q % 3 == 1: S.instancia("poste_duplo", *pt, z, np.arctan2(d[1], d[0])); S.obstaculo(*pt, .14, 0, 0, z + 9); [S.lampada(*(pt + nn * 2.2 * l), z + 8.8, 1) for l in (1, -1)]
                        else: S.instancia("coqueiro" if (acum[(u, x)][0] // 400) % 2 else "ipe", *pt, z - .1, r.random() * 6.28, .8 + .35 * r.random()); S.obstaculo(*pt, .2, 0, 0, z + 6)
    # miolo dos cruzamentos
    for v, viz in g.items():
        if v in G.rot: rotatoria(T, S, G.n[v], T.z1(*G.n[v]), G.rot[v], G.rot[v] * .52); continue
        viz = sorted(viz, key=lambda b: np.arctan2(*(G.n[b] - G.n[v])[::-1])); borda = limpa(np.vstack([np.vstack([lado[(v, viz[i])][1][None], esq[(v, viz[i], viz[(i + 1) % len(viz)])]]) for i in range(len(viz))]))
        if rec[(v, viz[0])] == 0 or len(borda) < 3 or area(borda) < 1: continue
        P = np.vstack([G.n[v], borda]); n = len(borda); pedra = all(G.e[(min(v, b), max(v, b))]["tipo"] == "pedra" for b in viz); P3 = np.c_[P, T.z(*P.T) + .022]
        S.malha(VIA, [P3, np.tile([0, 0, 1.0], (n + 1, 1)), P - G.n[v], np.full((n + 1, 2), 999.), np.tile([1, (4 if pedra else 6) / 16, .6, 1.0], (n + 1, 1)), np.array([(0, i + 1, (i + 1) % n + 1) for i in range(n)]).ravel()], G.n[v]); T.pol.append((borda, 3 if pedra else 2))
    dados["vias"] += vias_json; R = cid["raio"] * 1.5; assenta(T, S, tuple(int(np.clip((c + l * R) // PASSO, 0, NH)) for l in (-1, 1) for c in cid["centro"]))
    for P, v in T.pol:                                                       # as ruas já ficam marcadas: nenhum lote de fora do anel nasce por cima delas
        if v in (1, 2, 3, 4): poligono(T.piso, P[:, 0], P[:, 1], v, 1.0, .5)
    quadras(T, S, dados, cid, G, lado, esq, r)
    return G


def ilha_tira(S, a, b, T):
    n = len(a); A, B = np.c_[a, T.z(*a.T)], np.c_[b, T.z(*b.T)]; m = Malha(); up = np.array([0, 0, .16])
    for i in range(n - 1):
        L = np.linalg.norm(a[i + 1] - a[i]); uv = ((0, .2), (L, .2), (L, 0), (0, 0))
        m.quad(A[i] - up * .3, A[i + 1] - up * .3, A[i + 1] + up, A[i] + up, C["meio_fio"], (.92, .92, .88), uv); m.quad(B[i + 1] - up * .3, B[i] - up * .3, B[i] + up, B[i + 1] + up, C["meio_fio"], (.92, .92, .88), uv); m.quad(A[i] + up, A[i + 1] + up, B[i + 1] + up, B[i] + up, C["grama"], (.8, .9, .7), None, 0, .5)
    m.quad(B[0] - up * .3, A[0] - up * .3, A[0] + up, B[0] + up, C["meio_fio"], (.92, .92, .88)); m.quad(A[-1] - up * .3, B[-1] - up * .3, B[-1] + up, A[-1] + up, C["meio_fio"], (.92, .92, .88)); S.malha("cidade", m.arrays(), a[n // 2])


@njit(cache=True)
def _sat(a, b):
    for P in (a, b):
        for k in range(2):
            ex = P[k + 1, 0] - P[k, 0]; ey = P[k + 1, 1] - P[k, 1]; l = np.sqrt(ex * ex + ey * ey); ex /= l; ey /= l; a0 = b0 = 1e18; a1 = b1 = -1e18
            for i in range(4):
                u = a[i, 0] * ex + a[i, 1] * ey; v = b[i, 0] * ex + b[i, 1] * ey; a0 = min(a0, u); a1 = max(a1, u); b0 = min(b0, v); b1 = max(b1, v)
            if a1 <= b0 + .05 or b1 <= a0 + .05: return False
    return True


def sat(a, b):
    """Dois lotes se cruzam? O teste de distância descarta quase todos antes da conta."""
    return abs(a[0, 0] - b[0, 0]) < 90 and abs(a[0, 1] - b[0, 1]) < 90 and _sat(np.ascontiguousarray(a), np.ascontiguousarray(b))


def quadras(T, S, dados, cid, G, lado, esq, r):
    centro = np.array(cid["centro"], float); pracas = [np.array(p, float) for p in cid.get("pracas", [])]; esp = [dict(e, k=indice(e["k"]) if isinstance(e["k"], str) else e["k"]) for e in cid["lugares"]] if "lugares" in cid else K.especiais(); [e.update(id=f'{cid["id"]}_{e["id"]}') for e in esp if "lugares" in cid]; usados = []; K.CID = cid; nuc = cid.get("nucleo", 620); caixas = 0
    for f in sorted(G.faces(), key=lambda f: (min(f), len(f))):
        n = len(f); P = []; seg = []
        for i in range(n):
            u, v, w = f[i], f[(i + 1) % n], f[(i + 2) % n]; e = G.e[(min(u, v), max(u, v))]; E0 = lado[(u, v)][0]; E1 = lado[(v, u)][1]; P += [E0, E1]; q = esq.get((v, w, u))
            if q is not None: P += list(q[::-1])
        P = limpa(P, .06)
        cheio = []                                                      # onde a rodovia cruza a calçada, pontos a cada 2 m para abrir só a passagem
        for i in range(len(P)):
            a, b = P[i], P[(i + 1) % len(P)]; m = max(int(np.linalg.norm(b - a) / 2), 1); q = a + (b - a) * (np.arange(m) / m)[:, None]; d = (b - a) / (np.linalg.norm(b - a) + 1e-9); w = q + np.array([-d[1], d[0]]) * 1.5; cheio += list(q) if T.rod[w[:, 1].astype(int), w[:, 0].astype(int)].any() else [a]
        P = np.array(cheio)
        fora = area(P) < 0; calc = 3.0 if np.linalg.norm(P.mean(0) - centro) < nuc * 1.2 else 2.3
        z = T.z(*P.T); I = desloca(P, calc); Iz = T.z(*I.T); m = []; k = len(P); per = np.r_[0, np.cumsum(np.linalg.norm(np.roll(P, -1, 0) - P, axis=1))]
        nobre = any(G.e[(min(f[i], f[(i + 1) % n]), max(f[i], f[(i + 1) % n]))]["tipo"] in ("avenida", "avenida_simples") for i in range(n)) and np.linalg.norm(P.mean(0) - centro) < nuc * 1.45; piso_c = "calcada" if nobre else "calcada_lisa"; e_ = .86 + .16 * r.random(); cor_c = (e_, e_, e_ * (.94 + .06 * r.random()))
        for i in range(k):                                              # meio-fio e calçada
            j = (i + 1) % k; c = (P[i] + P[j] + I[i] + I[j]) / 4
            if T.rod[int(c[1]), int(c[0])]: continue
            ml = Malha(); a, b = np.r_[P[i], z[i]], np.r_[P[j], z[j]]; c, d = np.r_[I[j], Iz[j]], np.r_[I[i], Iz[i]]; h = np.array([0, 0, .15]); L = per[i + 1] - per[i]; t = .15 / calc; a2, b2 = a + (d - a) * t, b + (c - b) * t
            ml.quad(a - h * .4, b - h * .4, b + h, a + h, C["meio_fio"], (.95, .95, .92), ((per[i], .2), (per[i + 1], .2), (per[i + 1], 0), (per[i], 0))); ml.quad(a + h, b + h, b2 + h, a2 + h, C["meio_fio"], (.95, .95, .92), ((per[i], .15), (per[i + 1], .15), (per[i + 1], 0), (per[i], 0)))
            ml.quad(a2 + h, b2 + h, c + h, d + h, C[piso_c], cor_c, tuple((q[0] * .25, q[1] * .25) for q in (a2, b2, c, d))); ml.quad(c - h * 3, d - h * 3, d + h, c + h, C["concreto"], (.8, .79, .75)); S.malha("cidade", ml.arrays(), (a[:2] + b[:2]) / 2); T.pol.append((np.array([P[i], P[j], I[j], I[i]]), 5))
        if not fora:
            T.pol0.append((I, "quadra"))
            if any(dentro(I, p[None])[0] for p in pracas): K.praca(T, S, dados, I, any(dentro(I, p[None])[0] for p in pracas[:1]), r); continue
        # lotes ao longo de cada frente
        lotes = []; j = [i for i in range(k)]; frentes = []
        i = 0
        while i < k:                                                     # junta trechos na mesma reta
            a = I[i]; q = i
            while q + 1 <= i + k and q + 1 < k + 1:
                d0 = I[(i + 1) % k] - I[i]; d1 = I[(q + 1) % k] - I[q % k]
                if np.dot(d0, d1) < .9985 * np.linalg.norm(d0) * np.linalg.norm(d1): break
                q += 1
            q = max(q, i + 1); frentes.append((a, I[q % k])); i = q
        frentes = [(a, b) for a, b in frentes if np.linalg.norm(b - a) > 9]; frentes.sort(key=lambda s: -np.linalg.norm(s[1] - s[0]))
        for a, b in frentes:
            L = np.linalg.norm(b - a); d = (b - a) / L; nn = np.array([-d[1], d[0]]); x = 0.0; meio = (a + b) / 2; rua = perto_rua(G, meio)
            if fora and rua.get("orla"): continue
            zona = K.zona(cid, meio, centro, rua)
            while x < L - 6:
                esc = K.escolhe(zona, rua, L - x, r, esp, a + d * (x + 10), usados, centro); w, dp = esc["w"], esc["d"]
                if L - x - w < 5: w = min(L - x, w * 1.5)
                w = min(w, L - x); ok = None
                for prof in (dp, dp * .78, dp * .58):
                    if prof < 7: break
                    Q = np.array([a + d * x, a + d * (x + w), a + d * (x + w) + nn * prof, a + d * x + nn * prof]); dn = Q + (Q.mean(0) - Q) * .02
                    if not fora and not dentro(I, dn).all(): continue
                    if fora and dentro(P[::-1], dn).any(): continue
                    if any(sat(Q, o) for o in lotes): continue
                    if fora and any(bloqueado(T, q) for q in (dn[0] + (dn[1] - dn[0]) * u + (dn[3] - dn[0]) * v for u in np.linspace(0, 1, 5) for v in np.linspace(0, 1, 5))): continue
                    ok = prof; break
                if esc.get("esp") and (ok is None or w < esc["w"] * .98 or ok < esc["d"] * .98):      # não coube: volta para a fila e tenta em outra frente
                    esp.insert(0, {k: q for k, q in esc.items() if k != "esp"}); usados.pop(); x += 5; continue
                if ok is None: x += 5; continue
                lotes.append(Q); K.ergue(T, S, dados, esc, a + d * x, d, w, ok, r, zona); caixas += 1; x += w
        if not fora and area(I) > 900:                                    # quintais: árvores onde não há construção
            lo, hi = I.min(0), I.max(0); nq = int(area(I) / 120)
            for q in lo + (hi - lo) * r.random((nq, 2)):
                if dentro(I, q[None])[0] and not any(dentro(o + (o - o.mean(0)) * .12, q[None])[0] for o in lotes): S.instancia(("mangueira", "coqueiro", "oiti", "arbusto", "mata2", "arbusto", "capim", "capim")[int(r.random() * 8)], *q, T.z1(*q) - .05, r.random() * 6.28, .6 + .45 * r.random())
    # postes, fios, árvores e placas nas calçadas
    dados["sem_lugar"] += [e["id"] for e in esp]; mobiliario(T, S, dados, G, lado, r); dados["construcoes"] = dados.get("construcoes", 0) + caixas


def bloqueado(T, q):
    i, j = int(q[0]), int(q[1]); return T.H[j // 2, i // 2] < 2.6 or T.reserva[j // 2, i // 2] or T.piso[j, i] in (1, 2, 3, 4) or T.rio_d[j // 2, i // 2] < REGIAO["rio"]["largura"] / 2 + 14


def perto_rua(G, p):
    if not hasattr(G, "_k"): G._k = [(a, b, v) for (a, b), v in G.e.items()]; G._A = np.array([G.n[a] for a, b, _ in G._k]); G._B = np.array([G.n[b] for a, b, _ in G._k])
    d = G._B - G._A; t = np.clip(((p - G._A) * d).sum(1) / (d * d).sum(1), 0, 1); return G._k[int(np.linalg.norm(G._A + d * t[:, None] - p, axis=1).argmin())][2]


def mobiliario(T, S, dados, G, lado, r):
    fios = {}
    for (a, b), v in sorted(G.e.items()):
        E0, D0 = lado[(a, b)]; D1, E1 = lado[(b, a)]; L = np.linalg.norm(D1 - D0)
        if L < 14: continue
        d = (D1 - D0) / L; n = np.array([-d[1], d[0]]); an = np.arctan2(d[1], d[0]); av = v["tipo"] == "avenida"; k = max(int(round(L / 33)), 1); ps = []
        for i in range(k + 1):                                        # postes do lado direito, com luminária para a rua
            q = D0 + d * min(max(L * i / k, 1.5), L - 1.5) - n * .55; z = T.z1(*q) + .15
            if T.rod[int(q[1]), int(q[0])]: continue
            S.instancia("poste", *q, z, an); S.obstaculo(*q, .16, 0, 0, z + 9); S.lampada(*(q + n * 1.9), z + 7.4, 0); ps.append(np.r_[q, z])
        for A, B in zip(ps, ps[1:]):
            for h, o in ((8.6, -.7), (8.6, 0), (8.6, .7), (6.7, .12), (6.5, .12)):
                P0 = A + [*(n * o), h]; P1 = B + [*(n * o), h]; t = np.linspace(0, 1, 7)[:, None]; P = P0 * (1 - t) + P1 * t; P[:, 2] -= (4 * t * (1 - t))[:, 0] * (.35 if h > 8 else .55); fio(S, P)
        if not av:                                                      # árvores do outro lado, onde a calçada permite
            for i in range(int(L // 17)):
                if r.random() < .5:
                    q = E0 + d * (8 + i * 17) + n * .6; z = T.z1(*q) + .15; t = K.ARVORES[K.CID.get("perfil", "capital")][int(r.random() * 5)]; S.instancia(t, *q, z - .05, r.random() * 6.28, .62 + .3 * r.random()); S.obstaculo(*q, .18, 0, 0, z + 4)
        # carros do lado contrário não existem nesta fase; sobram lixeiras e placas
        if L > 40:
            q = D0 + d * 7 - n * .5; z = T.z1(*q) + .15; S.instancia("lixeira", *q, z, an); lim = {"avenida": 2, "avenida_simples": 2, "coletora": 1}.get(v["tipo"], 23); q = D0 + d * (L * .32) - n * .45; placa(S, q, T.z1(*q) + .15, d, lim)
            q = E1 - d * (L * .32) + n * .45; placa(S, q, T.z1(*q) + .15, -d, lim)
        if v["tipo"] in ("rua", "pedra") and L > 62 and r.random() < .3:
            c = (E0 + D1) / 2 + d * 4; w = TIPOS[v["tipo"]]["w"]; dados["lombadas"].append([*c, *d, w]); lombada(S, T, c, d, w); q = c - d * 16 - n * (w + .45); placa(S, q, T.z1(*q) + .15, d, 5)
        for q0, dd, ou in ((D1, d, a), (E0, -d, b)):                     # pare antes das avenidas
            fim = b if dd is d else a
            if v["tipo"] in ("rua", "pedra") and any(G.e[(min(fim, x), max(fim, x))]["tipo"] in ("avenida", "avenida_simples", "coletora") for x in G.grau_[fim]): nd = np.array([-dd[1], dd[0]]); q = q0 - dd * 1.2 - nd * .45; placa(S, q, T.z1(*q) + .15, dd, 0)


def fio(S, P):
    """Fio aéreo: fita que o desenho alarga na tela para não cintilar. A direção do fio vai na normal."""
    n = len(P); d = np.gradient(P, axis=0); d /= np.linalg.norm(d, axis=1)[:, None]; p = np.repeat(P, 2, 0); N = np.repeat(d, 2, 0); uv = np.stack([np.tile([-1., 1.], n), np.zeros(2 * n)], 1)
    T3 = [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i, 2 * i + 3, 2 * i + 2) for i in range(n - 1)]; S.malha("fios", [p, N, uv, uv * 0, np.tile([.05, .05, .055], (2 * n, 1)), np.array(T3).ravel()], P[n // 2, :2])


def placa(S, q, z, d, k, esc=1.0):
    """Placa de trânsito virada para quem vem no sentido d."""
    m = Malha(); cam = PLACA0 + k // 16; u, v = (k % 4) / 4, (k % 16 // 4) / 4; h = .3 * esc; g = C["galvanizado"]; e = 2.05 + h
    m.quad((h, 0, e - h), (-h, 0, e - h), (-h, 0, e + h), (h, 0, e + h), cam, (1, 1, 1), ((u, v + .25), (u + .25, v + .25), (u + .25, v), (u, v)))
    m.quad((-h, -.012, e - h), (h, -.012, e - h), (h, -.012, e + h), (-h, -.012, e + h), g, (.45, .46, .48)); m.caixa(-.03, .03, -.08, -.025, 0, e, g, (.7, .72, .74), "fted")
    f = -d; a = np.arctan2(f[1], f[0]) - np.pi / 2; S.malha("cidade", junta(m, (*q, z, np.cos(a), np.sin(a))), q); S.obstaculo(*q, .05, 0, 0, z + 2.6)


def lombada(S, T, c, d, w):
    """Lombada de 3,7 m por 8 cm com faixas amarelas."""
    n = np.array([-d[1], d[0]]); x = np.linspace(-1.85, 1.85, 9); P, UV = [], []
    for a in x:
        for l in (w - .15, -w + .15): q = c + d * a + n * l; P.append([*q, T.z1(*q) + .025 + .08 * np.cos(np.pi * a / 3.7) ** 2]); UV.append([-l, a])
    i = np.arange(8) * 2; T3 = np.stack([i, i + 1, i + 3, i, i + 3, i + 2], 1).ravel(); S.malha(VIA, [np.array(P), np.tile([0, 0, 1.0], (18, 1)), np.array(UV), np.full((18, 2), 999.), np.tile([w / 32, 8 / 16, .5, 1.0], (18, 1)), T3], c)
    T.pol2.append((np.array([c + d * -1.9 + n * w, c + d * -1.9 - n * w, c + d * 1.9 - n * w, c + d * 1.9 + n * w]), 9))
