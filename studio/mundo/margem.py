"""Margem das rodovias e paisagem: placas, pórticos, postos, canaviais, mata, coqueirais e o mar de cana ao lado da pista."""
from .cidade import *


def cam_painel(k):
    """Os destinos montados pela região começam no 100."""
    return PAINEL1 + (k - 100) // 2 if k >= 100 else PAINEL0 + k // 2


def painel(S, q, z, d, k, alt=2.2, larg=4.6):
    """Painel verde em dois postes, virado para quem vem no sentido d."""
    m = Malha(); v = (k % 2) * .5; h = larg / 2; x = larg / 2; m.quad((x, 0, alt), (-x, 0, alt), (-x, 0, alt + h), (x, 0, alt + h), cam_painel(k), (1, 1, 1), ((0, v + .5), (1, v + .5), (1, v), (0, v))); m.quad((-x, -.03, alt), (x, -.03, alt), (x, -.03, alt + h), (-x, -.03, alt + h), C["galvanizado"], (.5, .52, .54))
    for s in (-x * .6, x * .6): m.caixa(s - .07, s + .07, -.18, -.04, -1, alt + h, C["galvanizado"], (.66, .68, .7), "fted")
    a = np.arctan2(-d[1], -d[0]) - np.pi / 2; S.malha("cidade", junta(m, (*q, z, np.cos(a), np.sin(a))), q); n = np.array([-d[1], d[0]])
    for s in (-x * .6, x * .6): S.obstaculo(*(q + n * s), .09, 0, 0, z + alt)


def outdoor(S, T, q, d, k):
    z = T.z1(*q); m = Malha(); v = (k % 2) * .5
    for s, f in ((1, .05), (-1, -.05)): m.quad((4.5 * s, f, 2.6), (-4.5 * s, f, 2.6), (-4.5 * s, f, 7.1), (4.5 * s, f, 7.1), OUTDOOR0 + k // 2, (1, 1, 1), ((0, v + .5), (1, v + .5), (1, v), (0, v)))
    m.caixa(-4.6, 4.6, -.045, .045, 2.5, 7.2, C["madeira"], (.5, .4, .3), "edcb"); [m.caixa(x - .12, x + .12, -.3, -.06, -1, 6.4, C["madeira"], (.6, .5, .4), "fted") for x in (-3, 0, 3)]
    a = np.arctan2(-d[1], -d[0]) - np.pi / 2; S.malha("cidade", junta(m, (*q, z, np.cos(a), np.sin(a))), q); S.obstaculo(*q, 4.6, .2, a, z + 7)


def portico(S, c, z, d, n, w, ks):
    """Pórtico metálico sobre a pista, com um painel por sentido."""
    m = Malha(); g = C["galvanizado"]; cc = (.74, .77, .79)
    for y in (-w, w): m.caixa(-.16, .16, y - .16, y + .16, -.6, 7.4, g, cc, "fted"); S.obstaculo(*(c + n * y), .24, 0, 0, z + 7)
    for zz in (6.0, 7.2): m.caixa(-.08, .08, -w, w, zz - .08, zz + .08, g, cc, "edcb")
    for y in np.arange(-w, w - 1, 2.4): m.quad((0, y, 6.0), (0, y + 2.4, 7.2), (0, y + 2.4, 7.3), (0, y, 6.1), g, cc); m.quad((0, y, 6.1), (0, y + 2.4, 7.3), (0, y + 2.4, 7.2), (0, y, 6.0), g, cc)
    S.malha("cidade", junta(m, (*c, z, d[0], d[1])), c)
    for lado, k in zip((-1, 1), ks):
        if k is None: continue
        dd = d if lado < 0 else -d; p = Malha(); v = (k % 2) * .5; p.quad((3, .2, 5.4), (-3, .2, 5.4), (-3, .2, 8.4), (3, .2, 8.4), cam_painel(k), (1, 1, 1), ((0, v + .5), (1, v + .5), (1, v), (0, v))); p.quad((-3, .17, 5.4), (3, .17, 5.4), (3, .17, 8.4), (-3, .17, 8.4), g, (.5, .52, .54)); a = np.arctan2(-dd[1], -dd[0]) - np.pi / 2; q = c + n * lado * w * .52; S.malha("cidade", junta(p, (*q, z, np.cos(a), np.sin(a))), q)


def plataformas(T, vias):
    """Terreno plano ao lado da rodovia para postos e pátios: antes de desenhar qualquer coisa."""
    out = []
    for p in REGIAO.get("margens", []):
        v = next(x for x in vias if x["r"]["id"] == p["via"]); i = int(np.argmin(np.abs(v["L"] - p["_s"]))); l = p["lado"]; d, n = v["d"][i], v["n"][i]; w, prof = p["w"], p["d"]; o = v["p"][i] + n * l * (v["w"] - .2); t = -d if l < 0 else d
        # origem do lote à esquerda de quem olha da pista; x ao longo, y para longe da pista
        ex = d * -l * -1 if l > 0 else -d; ey = n * l
        if ex[0] * ey[1] - ex[1] * ey[0] < 0: ex = -ex
        a = o - ex * w / 2; z = v["z"][i]; c = o + ey * prof / 2; rampa = p.get("rampa", 26 if p["tipo"] != "mirante" else 44); r = int((w + prof) / PASSO) + 30; ci, cj = int(c[0] / PASSO), int(c[1] / PASSO); J, I = np.mgrid[cj - r:cj + r, ci - r:ci + r]; dx, dy = I * PASSO - o[0], J * PASSO - o[1]; u = np.abs(dx * ex[0] + dy * ex[1]) - w / 2 - 2; q = np.maximum(-(dx * ey[0] + dy * ey[1]), 0) * 0 + (dx * ey[0] + dy * ey[1]) - prof - 2; atras = (dx * ey[0] + dy * ey[1]) < 0
        f = np.hypot(np.maximum(u, 0), np.maximum(q, 0)); k = 1 - suave(0, 1, f / rampa); k = np.where(atras, 0, k); frente = dx * ey[0] + dy * ey[1]; zr = z + (np.interp(dx * d[0] + dy * d[1], v["L"] - v["L"][i], v["z"]) - z) * (1 - suave(1, 11, frente)); T.H[cj - r:cj + r, ci - r:ci + r] = T.H[cj - r:cj + r, ci - r:ci + r] * (1 - k) + zr * k; out.append((p, a, ex, w, prof))
    return out


def margens(T, S, dados, vias, lotes):
    from .campo import rua_do_povoado
    ONDE = destinos()[1]
    r = rng(44)
    pts = np.vstack([q for _, q in dados.get("trilhas", [])] or [np.full((1, 2), -1e9)])
    def na_trilha(p, a, ex, w, prof):                                    # casa de povoado e sítio não podem fechar a boca de uma trilha
        u = pts - a; x = u @ ex; y = u @ np.array([-ex[1], ex[0]]); return (p.get("povoado") or p.get("sitio")) and bool(((x > -4) & (x < w + 4) & (y > -1) & (y < prof + 4)).any())
    fora_ = [q for q in lotes if na_trilha(*q)]; lotes[:] = [q for q in lotes if not na_trilha(*q)]; print("lotes tirados da frente de trilha:", len(fora_), "de", len(lotes) + len(fora_), flush=True)
    for p, a, ex, w, prof in lotes: K.CID = {}; K.ergue(T, S, dados, dict(f=p["f"], w=w, d=prof, k=indice(p["k"]), id=p["id"], tipo=p["tipo"], esp=bool(p["tipo"]), kw=p.get("kw", {})), a, ex, w, prof, r, "avenida")
    for v in vias:
        q, p, z, d, n, L, w = v["r"], v["p"], v["z"], v["d"], v["n"], v["L"], v["w"]; tot = L[-1]; at = lambda s: int(np.argmin(np.abs(L - (s if s >= 0 else tot + s)))); livre = lambda c: not any(abs((c - (a + ex * ww / 2)) @ ex) < ww / 2 + 6 and np.linalg.norm(c - a - ex * ww / 2) < ww + pf for _, a, ex, ww, pf in lotes)
        def fora(i, sent, a, folga):                                       # empurra a placa para fora de qualquer pista que passe ali
            for e in range(9):
                c = p[i] - n[i] * sent * (a + e); X, Y = int(c[0]), int(c[1]); f = folga
                if not np.isin(T.piso[max(Y - f, 0):Y + f + 1, max(X - f, 0):X + f + 1], (1, 2, 3, 4)).any(): return c
        def pl(s, sent, k, esc=1.35):
            i = at(s); c = fora(i, sent, w + 1.9, 1)
            if c is None: return
            (placa(S, c, T.z1(*c), d[i] * sent, k, esc) if livre(c) else None)
        def pn(s, sent, k):
            i = at(s); c = fora(i, sent, w + 5.0, 2)
            if c is None: return
            (painel(S, c, T.z1(*c), d[i] * sent, k) if livre(c) else None)
        curv = gaussian_filter(np.gradient(np.unwrap(np.arctan2(d[:, 1], d[:, 0]))), 6) / 4
        for a, b in corridas(v["tunel"], 2): pn(L[a] - 200, 1, 100 + ONDE["tunel"]) if L[a] > 260 else None; pn(L[b - 1] + 200, -1, 100 + ONDE["tunel"]) if L[b - 1] < tot - 260 else None
        for g in REGIAO["margens"]:
            if g["via"] == q["id"] and g["tipo"] == "mirante": pn(g["_s"] - 300, 1, 100 + ONDE["mirante"]); pn(g["_s"] + 300, -1, 100 + ONDE["mirante"])
        for g in REGIAO.get("pedagios", []):
            if g["via"] == q["id"]: c = tot + g["s"] if g["s"] < 0 else g["s"]; pn(c - 300, 1, 100 + ONDE["pedagio"]); pn(c + 300, -1, 100 + ONDE["pedagio"])
        for lado, s in ((1, 150), (-1, -150)):
            if (q["id"], lado) in ONDE: pn(s, lado, 100 + ONDE[(q["id"], lado)])
        for i, s, lado in ((0, 75, -1), (-1, -75, 1)):                    # boas-vindas na chegada de cada cidade
            c = next((c for c in REGIAO["cidades"] if any(np.hypot(p[i][0] - x, p[i][1] - y) < 45 for x, y, _ in c["rotatorias"])), None)
            if c and q["tipo"] != "terra": pn(s, lado, 100 + ONDE[("cidade", c["id"])] if ("cidade", c["id"]) in ONDE else 5)
        for k, f in enumerate(v["fins"]):                                  # pare onde uma estrada encosta na outra
            if f.startswith("via:"): pl(9 if k == 0 else -9, -1 if k == 0 else 1, 0, 1.3)
        if q["tipo"] == "terra": pl(40, 1, 23, 1.0); pl(-60, -1, 23, 1.0)
        else:
            lim = {110: 4, 80: 3, 60: 2, 40: 1}[q["limite"]]
            for s in np.arange(260, tot - 200, 1150): pl(s, 1, lim); pl(s + 420, -1, lim)
            for s in np.arange(1000, tot - 100, 1000): pl(s, 1, 14, 1.2); pl(s + 4, -1, 14, 1.2)
            for a, b in corridas(np.abs(curv) > 1 / 520, 8):                 # aviso e marcadores nas curvas
                e = np.sign(curv[(a + b) // 2]); pl(max(L[a] - 90, 5), 1, 7 if e > 0 else 6); pl(min(L[b - 1] + 90, tot - 5), -1, 6 if e > 0 else 7)
                if np.abs(curv[a:b]).max() > 1 / 330:
                    for i in range(a + 2, b - 2, 5):
                        for sent in (1, -1): c = fora(i, e, w + 1.6, 1); (placa(S, c, T.z1(*c) - .9, d[i] * sent, 16 if (e < 0) == (sent > 0) else 17, 1.2) if c is not None and v["ponte"][i] == 0 else None)
            i = np.where(v["ponte"] & (T.rio_d[np.clip((p[:, 1] / PASSO).astype(int), 0, NH - 1), np.clip((p[:, 0] / PASSO).astype(int), 0, NH - 1)] < 60))[0]
            if len(i): pn(L[i[0]] - 60, 1, 7); pn(L[i[-1]] + 60, -1, 7)
        if q["id"] == "BR-932":
            pn(900, 1, 0) if tot > 5000 else None; pn(-1250, -1, 9); i = at(-430); portico(S, p[i], z[i], d[i], n[i], w + 1.6, (2, None)); i = at(-210); portico(S, p[i], z[i], d[i], n[i], w + 1.6, (5, 4))
            for s in np.arange(20, 760, 34.0): i = at(-s); u = min((s) / 170, 1); S.instancia("poste_duplo", *p[i], z[i] + .1, np.arctan2(d[i][1], d[i][0])); S.obstaculo(*p[i], .12, 0, 0, z[i] + 9); [S.lampada(*(p[i] + n[i] * 2.2 * k), z[i] + 8.8, 1) for k in (1, -1)]
            for j, s in enumerate((700, 1500, 2350, 3350)):
                l = 1 if j % 2 else -1; i = at(s); c = p[i] + n[i] * l * (w + 15); (outdoor(S, T, c, d[i] * -l, j) if livre(c) else None)
        if q["id"] in ("PN-015", "PN-022", "PN-030"): i = at(900); outdoor(S, T, p[i] - n[i] * 17, d[i], {"PN-015": 6, "PN-022": 1, "PN-030": 3}[q["id"]])
    rua_do_povoado(T, S, dados, vias)


def paisagem(T, S, vias):
    """Cobertura do chão e plantas. Uma célula de 8 m por vez, com sorteio pelo lugar."""
    g = np.arange(NH, dtype=np.float32) * PASSO
    dist = np.full((NH, NH), 1e9, np.float32); z = np.zeros((NH, NH), np.float32)
    for v in vias: s = segs(v["p"], v["z"])[~(v["tunel"][:-1] | v["tunel"][1:])]; fita(dist, z, s, 260.0, float(PASSO))
    T.longe = dist; dist = np.where(T.reserva, 1.0, dist)
    gy, gx = np.gradient(T.H, PASSO); inc = np.hypot(gx, gy)
    for j in range(0, NH, 512):
        q = slice(j, min(j + 512, NH)); y, x = np.meshgrid(g[q], g, indexing="ij"); H, i, c = T.H[q], inc[q], T.cob[q]; dc = T.dc[q]; fora = 1 - T.cid[q]; f = fbm(x, y, 420, 2, SEM + 21); f2 = fbm(x, y, 60, 2, SEM + 22)
        cana = suave(.02, .10, f) * suave(6, 9, H) * (1 - suave(110, 150, H)) * (1 - suave(.35, .5, i)) * fora * suave(26, 34, T.rio_d[q]) * suave(2300, 3300, dc + 420 * f + 260 * f2) * suave(1700, 2900, x + 500 * f) * (T.trilha[q] > 3.4); c[..., 3] = np.maximum(c[..., 3], (255 * cana)).astype(np.uint8)
        xd = x + 330 * fbm(x, y, 420, 3, SEM + 54); du = suave(*[REGIAO["dunas"]["x"][0] + v for v in (0, 250)], xd) * suave(*[REGIAO["dunas"]["x"][1] - v for v in (0, 250)], xd) * (y < 3400) * (1 - suave(440, 600, dc + 60 * f2)) * fora; c[..., 1] = np.maximum(c[..., 1], 255 * np.maximum((1 - suave(88, 122, dc + 14 * f2)) * (i < .5), du)).astype(np.uint8);
        for X, Y, r_, al in REGIAO.get("lajedos", []): c[..., 2] = np.maximum(c[..., 2], 235 * (1 - suave(.62, .95, np.hypot(x - X, y - Y) / r_ + .3 * f2)) * (fbm(x, y, 34, 2, SEM + 53) > -.22)).astype(np.uint8)
        c[..., 2] = np.maximum(c[..., 2], 255 * suave(.62, 1.0, i + .1 * f2)).astype(np.uint8)
        seco = suave(3300, 1500, x + 500 * f) * suave(6900, 6200, y) * suave(2500, 3300, y); t = seco * (.42 + .4 * suave(-.1, .4, f2)) + suave(.38, .7, i + .15 * f2) + suave(.25, .6, f2) * .5 + (1 - suave(0, 1, (T.rio_d[q] - 20) / 14)) * .8 + T.cid[q] * (.25 + .35 * suave(-.2, .3, f2)); c[..., 0] = np.maximum(c[..., 0], 255 * np.clip(t, 0, 1) * (1 - c[..., 3] / 255.0)).astype(np.uint8)
    r = rng(91); n = TAM // 8; y, x = np.mgrid[0:n, 0:n] * 8.0; x = (x + r.random((n, n)) * 8).astype(np.float32); y = (y + r.random((n, n)) * 8).astype(np.float32); s = r.random((n, n)); k = r.random((n, n)); ii, jj = np.clip((x / PASSO).astype(int), 0, NH - 1), np.clip((y / PASSO).astype(int), 0, NH - 1)
    H = T.H[jj, ii]; D = dist[jj, ii]; cid = T.cid[jj, ii]; cana = T.cob[jj, ii, 3] / 255.0; rio = T.rio_d[jj, ii]; dc = T.dc[jj, ii]; seco = suave(3300, 1700, x) * suave(6900, 6200, y) * suave(2500, 3300, y); mata = fbm(x, y, 520, 3, SEM + 31); I = inc[jj, ii]; pi = T.piso[np.clip(y.astype(int), 0, TAM - 1), np.clip(x.astype(int), 0, TAM - 1)]; xd = x + 330 * fbm(x, y, 420, 3, SEM + 54); duna = suave(*[REGIAO["dunas"]["x"][0] + v for v in (0, 250)], xd) * suave(*[REGIAO["dunas"]["x"][1] - v for v in (0, 250)], xd) * (dc < 560) * (y < 3400); pedra = T.cob[jj, ii, 2] / 255.0; ok = (T.trilha[jj, ii] > 4.2) & (pi == 0) & (H > 1.2) & (rio > 40) & (cid < .5) & (D > 21)
    dens = np.clip(.05 + 1.3 * suave(.08, .40, mata) * (1 - cana), 0, .85) + .25 * suave(.4, .8, I) + .35 * (1 - suave(45, 75, rio)); dens = np.where(cana > .4, .012, dens) * (.45 + .55 * suave(500, 1300, dc)) * (1 - .45 * seco); m = ok & (s < dens * np.where(D < 260, 1.0, .55))
    praia = ok & (dc > 14) & (dc < 420) & (s < np.where(dc < 100, .05, .14)); m &= ~praia & ~((duna > .3) & (s > .012)) & ~((pedra > .5) & (s > .02)); praia &= ~((duna > .3) & (s > .03))
    for a, b in zip(*np.where(m)):
        if seco[a, b] > .35 + .5 * s[a, b]: S.instancia("mandacaru" if k[a, b] < .26 else "algaroba" if k[a, b] < .56 else "juazeiro" if k[a, b] < .70 else "macambira" if k[a, b] < .82 else "arbusto", x[a, b], y[a, b], H[a, b] - .1, k[a, b] * 40, .75 + .6 * k[a, b]); continue
        if H[a, b] > 125 + 60 * s[a, b] and k[a, b] < .62: S.instancia("pinheiro", x[a, b], y[a, b], H[a, b] - .1, k[a, b] * 40, .85 + .7 * s[a, b]); (S.obstaculo(x[a, b], y[a, b], .24, 0, 0, H[a, b] + 6) if D[a, b] < 70 else None); continue
        t = ("bananeira" if k[a, b] < .5 else "embauba") if rio[a, b] < 85 and H[a, b] < 90 and s[a, b] < .5 * dens[a, b] else "embauba" if .46 < k[a, b] < .52 and H[a, b] < 120 else "mata" if k[a, b] < .52 else "mata2" if k[a, b] < .84 else "coqueiro" if H[a, b] < 60 and k[a, b] < .9 else "ipe" if k[a, b] < .93 else "mangueira"; S.instancia(t, x[a, b], y[a, b], H[a, b] - .1, k[a, b] * 40, .8 + .55 * s[a, b] / max(dens[a, b], .02) if dens[a, b] > 0 else 1)
        if D[a, b] < 70: S.obstaculo(x[a, b], y[a, b], .24, 0, 0, H[a, b] + 6)
    for a, b in zip(*np.where(praia)): S.instancia("coqueiro", x[a, b], y[a, b], H[a, b] - .1, k[a, b] * 40, .85 + .5 * k[a, b]); S.obstaculo(x[a, b], y[a, b], .2, 0, 0, H[a, b] + 6)
    # canavial de verdade só onde se enxerga da estrada; mais longe a cor do chão resolve
    n = TAM // 3; q = 0
    yy, xx = np.where((T.cob[::2, ::2, 3] > 130) & (dist[::2, ::2] < 150) & (dist[::2, ::2] > 20)); r = rng(17)
    for a, b in zip(yy, xx):
        X, Y = b * 4.0 + r.random() * 1.6 - .8, a * 4.0 + r.random() * 1.6 - .8; S.instancia("cana", X, Y, T.z1(X, Y) - .15, r.random() * 6.28, .85 + .3 * r.random()); q += 1
    yy, xx = np.where((dist[::1, ::1] < 34) & (dist > 6) & (T.cob[..., 3] < 90)); pick = rng(18).random(len(yy)) < .085
    for a, b in zip(yy[pick], xx[pick]):
        X, Y = b * 2.0 + r.random(), a * 2.0 + r.random()
        if T.piso[min(int(Y), TAM - 1), min(int(X), TAM - 1)] == 0 and T.H[a, b] > 1.5 and T.cid[a, b] < .8 and T.rio_d[a, b] > 34: S.instancia("capim" if r.random() < .86 else "arbusto", X, Y, T.z1(X, Y) - .05, r.random() * 6.28, .7 + .6 * r.random())
    return q


def rio(T, S):
    p, nv = T.rp, T.nv; d, n = normais(p); w = REGIAO["rio"]["largura"] / 2 + 15; L = np.arange(len(p)) * 12.0
    for i in range(0, len(p) - 1, 4):
        q = slice(i, min(i + 5, len(p))); a, b = p[q] + n[q] * w, p[q] - n[q] * w; k = len(a)
        if not (0 <= p[i][0] < TAM - 1): continue
        P = np.zeros((2 * k, 3)); P[0::2, :2], P[1::2, :2] = a, b; P[:, 2] = np.repeat(nv[q], 2); j = np.arange(k - 1) * 2; T3 = np.stack([j, j + 1, j + 3, j, j + 3, j + 2], 1).ravel(); UV = np.zeros((2 * k, 2)); UV[0::2, 0], UV[1::2, 0] = -w, w; UV[:, 1] = np.repeat(L[q], 2); S.malha("agua", [P, np.tile([0, 0, 1.0], (2 * k, 1)), UV, UV * 0 + 1, np.ones((2 * k, 3)), T3], p[i + min(2, k - 1)])
