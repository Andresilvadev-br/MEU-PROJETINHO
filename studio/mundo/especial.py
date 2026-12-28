"""O que só existe uma vez ou tem regra própria: autódromo, pedágio, orla, farol, fazendas, mirantes, pátio de encontro e cercas."""
from .margem import *

PISTA = [(5140, 2604), (5290, 2600), (5520, 2600), (5710, 2606), (5826, 2668), (5846, 2800), (5752, 2902), (5640, 2976), (5668, 3090), (5742, 3182), (5640, 3262), (5470, 3236), (5376, 3122), (5426, 2990), (5470, 2872), (5386, 2776), (5262, 2806), (5206, 2930), (5196, 3080), (5096, 3130), (5016, 3040), (5010, 2860), (5030, 2690)]
CAIXA = (4950, 5910, 2470, 3330)          # área do autódromo
LARG = 6.0


def fechada(pts, passo=4.0):
    q = np.vstack([pts, pts[:1]]).astype(float); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]; c = CubicSpline(s, q, axis=0, bc_type="periodic"); f = c(np.linspace(0, s[-1], int(s[-1]) + 1)); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(f, axis=0), axis=1))]; n = int(round(L[-1] / passo)); t = np.linspace(0, L[-1], n + 1); return np.stack([np.interp(t, L, f[:, k]) for k in (0, 1)], 1)


def prepara(T):
    """Antes das estradas: aplaina o autódromo e reserva o chão dele."""
    x0, x1, y0, y1 = CAIXA; i0, i1, j0, j1 = (int(v / PASSO) for v in (x0 - 160, x1 + 160, y0 - 160, y1 + 160)); J, I = np.mgrid[j0:j1, i0:i1]; X, Y = I * PASSO, J * PASSO; f = np.hypot(np.maximum(np.maximum(x0 - X, X - x1), 0), np.maximum(np.maximum(y0 - Y, Y - y1), 0)); q = (slice(j0, j1), slice(i0, i1)); T.z_aut = float(np.median(T.H[q][f == 0])); k = 1 - suave(0, 150, f); T.H[q] = T.z_aut * k + T.H[q] * (1 - k); T.reserva[q] |= f < 4


def autodromo(T, S, dados):
    z = T.z_aut; p = fechada(PISTA)[:-1]; n_ = len(p); fe = np.vstack([p, p[:1]]); d = np.roll(p, -1, 0) - np.roll(p, 1, 0); d /= np.linalg.norm(d, axis=1)[:, None]; n = np.stack([-d[:, 1], d[:, 0]], 1); nf = np.vstack([n, n[:1]]); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(fe, axis=0), axis=1))]; r = rng(61)
    x0, x1, y0, y1 = CAIXA; m = (np.arange(NH) * PASSO >= x0) & (np.arange(NH) * PASSO <= x1); my = (np.arange(NH) * PASSO >= y0 + 40) & (np.arange(NH) * PASSO <= y1); T.H[np.ix_(my, m)] = z
    E3, D3 = np.c_[fe + nf * LARG, np.full(n_ + 1, z + .02)], np.c_[fe - nf * LARG, np.full(n_ + 1, z + .02)]; pista(S, E3, D3, L, 9, LARG, sujo=.25)
    for i in range(n_): T.pol2.append((np.array([fe[i] + nf[i] * LARG, fe[i + 1] + nf[i + 1] * LARG, fe[i + 1] - nf[i + 1] * LARG, fe[i] - nf[i] * LARG]), 1))
    curv = gaussian_filter(np.gradient(np.unwrap(np.arctan2(d[:, 1], d[:, 0]))), 2) / 4
    for lado in (1, -1):                                                      # zebras por dentro e por fora das curvas
        for a, b in corridas(np.abs(curv) > 1 / 170, 5):
            for i in range(a, b - 1):
                q = Malha(); e0, e1 = p[i] + n[i] * lado * LARG, p[i + 1] + n[i + 1] * lado * LARG; f0, f1 = p[i] + n[i] * lado * (LARG + 1.1), p[i + 1] + n[i + 1] * lado * (LARG + 1.1)
                for h in (0, 1): t0, t1 = h / 2, (h + 1) / 2; A, B, F, G = e0 + (e1 - e0) * t0, e0 + (e1 - e0) * t1, f0 + (f1 - f0) * t1, f0 + (f1 - f0) * t0; k = [(*A, z + .03), (*G, z + .06), (*F, z + .06), (*B, z + .03)]; q.quad(*(k if lado < 0 else k[::-1]), C["pintado"], (.80, .06, .05) if h else (.92, .92, .90))
                S.malha("cidade", q.arrays(), p[i]); T.pol2.append((np.array([e0, e1, f1, f0]), 1))
            if (curv[(a + b) // 2] > 0) == (lado < 0):                         # caixa de brita e pneus do lado de fora
                for i in range(a, b - 1): T.pol2.append((np.array([p[i] + n[i] * lado * 7.2, p[i + 1] + n[i + 1] * lado * 7.2, p[i + 1] + n[i + 1] * lado * 14, p[i] + n[i] * lado * 14]), 6)); T.cob[int(p[i][1] + n[i][1] * lado * 10.5) // 2 - 1:int(p[i][1] + n[i][1] * lado * 10.5) // 2 + 2, int(p[i][0] + n[i][0] * lado * 10.5) // 2 - 1:int(p[i][0] + n[i][0] * lado * 10.5) // 2 + 2, 1] = 255
                for i in range(a, b, 1):
                    c = p[i] + n[i] * lado * 16.5
                    if np.linalg.norm(p - c, axis=1).min() < 15 or c[1] < 2585: continue
                    q = Malha()
                    for h in range(3): q.caixa(-1.9, 1.9, -.35, .35, h * .34, h * .34 + .32, C["pintado"], (.05, .05, .055) if (i // 3 + h) % 2 else (.85, .85, .83), "ftedc")
                    an = np.arctan2(d[i][1], d[i][0]); S.malha("cidade", junta(q, (*c, z, np.cos(an), np.sin(an))), c); S.obstaculo(*c, 2.0, .4, an, z + 1.05)
    # boxes, paddock, torre, arquibancada e pórtico da largada
    m = Malha(); W = lambda x, y: (x, y)
    def laje(a, b, c, e, cor=(.62, .62, .61)):
        q = Malha(); nx, ny = max(int((b - a) / 16), 1), max(int((e - c) / 16), 1); gx, gy = np.linspace(a, b, nx + 1), np.linspace(c, e, ny + 1)
        for j in range(ny):
            for i in range(nx): q.quad((gx[i], gy[j], z + .02), (gx[i + 1], gy[j], z + .02), (gx[i + 1], gy[j + 1], z + .02), (gx[i], gy[j + 1], z + .02), C["concreto"], cor, tuple((u * .3, w * .3) for u, w in ((gx[i], gy[j]), (gx[i + 1], gy[j]), (gx[i + 1], gy[j + 1]), (gx[i], gy[j + 1]))))
        S.malha("cidade", q.arrays(), ((a + b) / 2, (c + e) / 2)); T.pol2.append((np.array([[a, c], [b, c], [b, e], [a, e]], float), 7)); i0, i1, j0, j1 = int(a / 2) - 2, int(b / 2) + 3, int(c / 2) - 2, int(e / 2) + 3; T.H[j0:j1, i0:i1] = z
    laje(5110, 5740, 2508, 2580); laje(5128, 5160, 2580, 2596); laje(5690, 5722, 2580, 2601)
    for a in range(12):                                                       # doze boxes
        q = Malha(); x = 5250 + a * 14; q.caixa(0, 14, 0, 13, -.4, 4.6, C["reboco"], (.90, .90, .88), "ted", .5); q.caixa(0, 14, 12.98, 13, 3.4, 4.6, C["pintado"], (.80, .10, .08), "t"); q.quad((14, 13.02, .02), (0, 13.02, .02), (0, 13.02, 3.4), (14, 13.02, 3.4), C["enrolar"], (.72, .75, .78), ((0, 1.2), (3, 1.2), (3, 0), (0, 0))); q.quad((0, -.02, 0), (14, -.02, 0), (14, -.02, 3.4), (0, -.02, 3.4), C["enrolar"], (.72, .75, .78), ((0, 1.2), (3, 1.2), (3, 0), (0, 0))); q.caixa(0, 14, -.02, 0, 3.4, 4.6, C["pintado"], (.15, .16, .18), "f"); q.caixa(-.2, 14.2, -.6, 13.8, 4.6, 5.0, C["metalica"], (.9, .9, .9), "ftedcb")
        o = Malha(); o.caixa(0, 14, 0, 13, -.4, 5, C["reboco"], (.86, .86, .85), "ftedc"); S.malha("cidade", junta(q, (x, 2528, z, 1, 0)), (x + 7, 2534)); S.malha("longe", junta(o, (x, 2528, z, 1, 0)), (x + 7, 2534)); S.obstaculo(x + 7, 2534.5, 7, 6.5, 0, z + 5)
    q = Malha(); q.caixa(0, 9, 0, 9, -.4, 15, C["reboco"], (.92, .92, .9), "fted", .5); q.caixa(-.8, 9.8, -.8, 9.8, 11, 14.2, C["predio_vidro"], (.55, .7, .75), "ftedb", .3); q.caixa(-1.2, 10.2, -1.2, 10.2, 14.2, 15.2, C["pintado"], (.12, .12, .13), "ftedcb"); cam, (u0, v0, u1, v1) = letreiro(indice("AUTÓDROMO")); q.quad((9.6, 10.25, 14.0), (-.6, 10.25, 14.0), (-.6, 10.25, 16.55), (9.6, 10.25, 16.55), cam, (1, 1, 1), ((u0, v1), (u1, v1), (u1, v0), (u0, v0))); q.quad((-.6, -1.25, 14.0), (9.6, -1.25, 14.0), (9.6, -1.25, 16.55), (-.6, -1.25, 16.55), cam, (1, 1, 1), ((u0, v1), (u1, v1), (u1, v0), (u0, v0)))
    for g in ("cidade", "longe"): S.malha(g, junta(q, (5430, 2530, z, 1, 0)), (5434, 2534))
    S.obstaculo(5434.5, 2534.5, 4.5, 4.5, 0, z + 15)
    for a in range(6):                                                        # arquibancada coberta, do lado de dentro da reta
        q = Malha(); x = 5330 + a * 24
        for k in range(8): q.caixa(0, 23.4, 1.0 * k, 1.0 * k + 1.0, -.4, .9 + .5 * k, C["concreto"], (.80, .80, .78), "fedc"); q.caixa(.6, 22.8, 1.0 * k + .45, 1.0 * k + .9, .9 + .5 * k, 1.25 + .5 * k, C["pintado"], [(.10, .30, .62), (.86, .72, .10), (.80, .12, .10)][a % 3], "ftedc")
        q.caixa(0, 23.4, 7.9, 8.2, -.4, 8.4, C["concreto"], (.78, .78, .76), "fted"); q.quad((0, -1.5, 7.6), (23.4, -1.5, 7.6), (23.4, 8.4, 8.6), (0, 8.4, 8.6), C["metalica"], (.9, .92, .95)); [q.caixa(w - .1, w + .1, 7.6, 7.8, 0, 8.4, C["galvanizado"], (.7, .7, .7), "fted") for w in (.4, 23)]
        o = Malha(); o.caixa(0, 23.4, 0, 8, -.4, 4, C["concreto"], (.7, .7, .72), "ftedc"); o.caixa(0, 23.4, -1, 8.4, 8, 8.5, C["metalica"], (.85, .87, .9), "ftedcb"); S.malha("cidade", junta(q, (x, 2616, z, 1, 0)), (x + 12, 2620)); S.malha("longe", junta(o, (x, 2616, z, 1, 0)), (x + 12, 2620))
    S.obstaculo(5402, 2620, 72, 4.2, 0, z + 5)
    for x in np.arange(5180, 5690, 20.0):                                      # muro da reta, dos dois lados
        for y in (2590.5, 2611.5):
            if y < 2600 and not (5164 < x < 5680): continue
            c = np.array([[x, y], [x + 20.0, y]]); extruda(S, "cidade", c, np.full(2, z), np.array([[0, 1.0], [0, 1.0]]), JERSEY, C["concreto"], (.86, .85, .82), .5); S.obstaculo(x + 10, y, 10, .3, 0, z + .9)
    portico(S, np.array([5450., 2600.]), z, np.array([1., 0.]), np.array([0., 1.]), LARG + 3.4, (None, None)); q = Malha()
    for i in range(24):
        for j in range(3): q.quad(*((5449 + j * .5 + a * .5, 2594 + i * .5 + b * .5, z + .035) for a, b in ((0, 0), (1, 0), (1, 1), (0, 1))), C["pintado"], (.92, .92, .92) if (i + j) % 2 else (.03, .03, .03))
    S.malha("cidade", q.arrays(), (5450, 2600))
    for i in range(0, n_, 14):                                                 # torres de luz da pista
        c = p[i] + n[i] * -15
        if np.linalg.norm(p - c, axis=1).min() < 13 or 2500 < c[1] < 2592 or np.hypot(c[0] - 5402, c[1] - 2620) < 80 and c[1] > 2610: continue
        S.instancia("poste_duplo", *c, z, np.arctan2(d[i][1], d[i][0])); S.obstaculo(*c, .14, 0, 0, z + 9); S.lampada(*(p[i] + n[i] * -10), z + 8.8, 1); S.lampada(*(p[i] + n[i] * -4), z + 8.8, 1)
    for x in np.arange(5140, 5720, 40.0): S.instancia("poste_duplo", x, 2512, z, 0); S.obstaculo(x, 2512, .14, 0, 0, z + 9); [S.lampada(x, 2512 + s, z + 8.8, 1) for s in (2.2, 14)]
    dados["lugares"].append(dict(id="autodromo", tipo="autodromo", nome="Autódromo do Aruá", x=5180.0, y=2545.0, z=round(z, 2), ang=round(np.pi / 2, 4), w=36.0, aberto=True, sai=[5150.0, 2560.0], larg=36.0, fundo=30.0, cidade=""))
    dados["autodromo"] = dict(p=[[round(float(a), 1), round(float(b), 1)] for a, b in p[::2]], largada=[5450.0, 2600.0, 0.0], w=LARG, z=round(z, 2), km=round(float(L[-1]) / 1000, 3)); dados["vias"].append(dict(n="Autódromo do Aruá", t="pista", p=[[round(float(a), 1), round(float(b), 1)] for a, b in np.vstack([p[::3], p[:1]])])); dados["vias"].append(dict(n="Boxes", t="simples", p=[[5130.0, 2520.0], [5144.0, 2560.0], [5144.0, 2590.0]]))


def pedagio(T, S, dados, vias):
    """Praça de pedágio na rodovia dupla: cobertura, ilhas, cabines e, no jogo, uma cancela por faixa."""
    for g in REGIAO.get("pedagios", []):
        v = next(x for x in vias if x["r"]["id"] == g["via"]); L = v["L"]; i = int(np.argmin(np.abs(L - (L[-1] + g["s"] if g["s"] < 0 else g["s"])))); c, d, n, z = v["p"][i], v["d"][i], v["n"][i], float(v["z"][i]); w = v["w"]; an = float(np.arctan2(d[1], d[0])); xf = (*c, z, d[0], d[1]); m = Malha(); lo = Malha()
        for M in (m, lo): M.caixa(-7, 7, -w - 1.5, w + 1.5, 5.6, 6.7, C["pintado"], (.05, .22, .52), "ftedcb"); M.caixa(-7.05, 7.05, -w - 1.55, w + 1.55, 6.25, 6.45, C["pintado"], (.96, .82, .15), "fted")
        cam, (u0, v0, u1, v1) = letreiro(indice("PEDÁGIO"))
        for s in (-1, 1):
            for lat in (-w * .5, w * .5): x = 7.12 * s; a, b = (lat + 4.4, lat - 4.4) if s < 0 else (lat - 4.4, lat + 4.4); m.quad((x, a, 6.6), (x, b, 6.6), (x, b, 8.8), (x, a, 8.8), cam, (1, 1, 1), ((u0, v1), (u1, v1), (u1, v0), (u0, v0)))
        for lat in (-w - .4, -3.75, 3.75, w + .4):                               # nada entre as duas faixas: quem vem rápido batia na ilha do meio
            m.caixa(-7, 7, lat - .55, lat + .55, 0, .22, C["meio_fio"], (.95, .85, .3), "ftedc"); S.obstaculo(*(c + n * lat), 7, .5, an, z + 1.2)
            for x in (-5.5, 5.5): m.caixa(x - .2, x + .2, lat - .2, lat + .2, 0, 5.6, C["pintado"], (.92, .92, .92), "fted")
            for x in (-7.3, 7.3): m.caixa(x - .3, x + .3, lat - .5, lat + .5, 0, 1.1, C["pintado"], (.95, .75, .08), "ftedc")
        for lat in (-3.75, 3.75): m.caixa(-1.6, 1.6, lat - .5, lat + .5, .22, 2.7, C["predio_vidro"], (.75, .85, .88), "fted", .3); m.caixa(-1.7, 1.7, lat - .55, lat + .55, 2.7, 2.85, C["pintado"], (.9, .9, .9), "ftedcb")
        S.malha("cidade", junta(m, xf), c); S.malha("longe", junta(lo, xf), c)
        for x in (-4, 4):
            for lat in (-11, -6.4, 6.4, 11): S.lampada(*(c + d * x + n * lat), z + 5.5, 2)
        for lado in (-1, 1):                                                  # lado -1: segue a estrada; +1: volta
            for h, si in ((4.4, 1), (w - .2, -1)):                            # uma nasce no canteiro, outra no acostamento
                o = c + n * lado * h + d * -lado * 2.5; dados.setdefault("cancelas", []).append(dict(x=round(float(o[0]), 2), y=round(float(o[1]), 2), z=round(z, 2), ang=round(float(np.arctan2(n[1] * lado * si, n[0] * lado * si)), 4), c=round((w - 4.8) / 2, 2), sent=round(float(np.arctan2(-d[1] * lado, -d[0] * lado)), 4), praca=g["nome"]))


def orla(T, S, dados):
    """Calçadão, coqueiros, quiosques e luz virada para a areia, ao longo da avenida da praia; e o farol na ponta."""
    r = rng(83)
    for cid in REGIAO["cidades"]:
        for av in cid["avenidas"].values():
            if not av.get("orla"): continue
            p = curva(av["pontos"], 6.0)[4:-4]; d, n = normais(p); s = 1 if T.dc_em(*(p[len(p) // 2] + n[len(p) // 2] * 40)) < T.dc_em(*p[len(p) // 2]) else -1; w = 6.6 + 3.0; m = 9.0; a, b = p + n * s * w, p + n * s * (w + m)
            for i in range(len(p) - 1):
                q = Malha(); A, B, E, F = a[i], a[i + 1], b[i + 1], b[i]; k = [(*x, T.z1(*x) + .16) for x in (A, B, E, F)]; k = k if s < 0 else k[::-1]; claro = (i // 2) % 2; q.quad(*k, C["calcada"], (1.0, .97, .90) if claro else (.55, .56, .58), None, 0, .25); k2 = [(*F, k[3 if s < 0 else 0][2] - 1.2), (*E, k[2 if s < 0 else 1][2] - 1.2), (*E, k[2 if s < 0 else 1][2] + .35), (*F, k[3 if s < 0 else 0][2] + .35)]; q.quad(*(k2 if s < 0 else k2[::-1]), C["concreto"], (.9, .87, .8), None, 0, .4); F2, E2 = F - n[i] * s * .3, E - n[i + 1] * s * .3; top = [(*x, k2[2][2]) for x in (F2, E2, E, F)]; q.quad(*(top if s < 0 else top[::-1]), C["concreto"], (.95, .93, .86), None, 0, .4); S.malha("cidade", q.arrays(), A); T.pol2.append((np.array([A, B, E, F]), 5))
                if i % 3 == 0: c = p[i] + n[i] * s * (w + 2.2); S.instancia("coqueiro", *c, T.z1(*c) + .1, r.random() * 6, .85 + .3 * r.random()); S.obstaculo(*c, .2, 0, 0, T.z1(*c) + 6)
                if i % 6 == 3: c = p[i] + n[i] * s * (w + m - 1.2); an = np.arctan2(d[i][1], d[i][0]); S.instancia("poste_duplo", *c, T.z1(*c) + .15, an); S.obstaculo(*c, .13, 0, 0, T.z1(*c) + 9); [S.lampada(*(c + n[i] * e), T.z1(*c) + 9, 1) for e in (2.2, -2.2)]
                if i % 6 == 0: c = p[i] + n[i] * s * (w + m - 2.0); S.instancia("banco", *c, T.z1(*c) + .16, np.arctan2(d[i][1], d[i][0]) + (np.pi if s > 0 else 0)); S.obstaculo(*c, .9, .3, np.arctan2(d[i][1], d[i][0]), T.z1(*c) + .6)
                if i % 22 == 11:                                              # quiosque de palha
                    c = p[i] + n[i] * s * (w + m + 5.5); z = T.z1(*c) + .1; q = Malha(); q.tubo([(0, 0, -1), (0, 0, .12)], 4.2, 12, C["madeira"], (.8, .64, .46), 1, True); q.tubo([(0, 0, .12), (0, 0, 1.15)], 1.7, 12, C["madeira"], (.66, .44, .28)); q.tubo([(0, 0, 1.15), (0, 0, 1.22)], np.array([1.95, 1.95]), 12, C["pintado"], (.95, .93, .88), 1, True); [q.tubo([(3.0 * np.cos(u), 3.0 * np.sin(u), 0), (3.0 * np.cos(u), 3.0 * np.sin(u), 2.6)], .07, 5, C["madeira"], (.6, .42, .28)) for u in np.arange(6) * np.pi / 3]; q.tubo([(0, 0, 2.45), (0, 0, 3.3), (0, 0, 4.5)], np.array([4.1, 2.4, .1]), 12, C["canavial"], (.95, .80, .52), .6); S.malha("cidade", junta(q, (*c, z, 1, 0)), c); S.malha("longe", junta(q, (*c, z, 1, 0)), c); S.obstaculo(*c, 2.0, 0, 0, z + 3); S.lampada(*c, z + 2.5, 2)
    q = REGIAO.get("farol")
    if q:
        c = np.array(q["ponto"], float); z = T.z1(*c); m = Malha(); t = np.linspace(0, 1, 8); raio = lambda h: 3.4 - 1.5 * h / 24
        for i in range(7): m.tubo([(0, 0, t[i] * 24 - (.8 if i == 0 else 0)), (0, 0, t[i + 1] * 24)], np.array([raio(t[i] * 24), raio(t[i + 1] * 24)]), 18, C["pintado"], (.93, .93, .91) if i % 2 == 0 else (.78, .10, .08), 1)
        m.tubo([(0, 0, 24), (0, 0, 24.3)], np.array([3.0, 3.0]), 18, C["concreto"], (.9, .9, .88), 1, True); m.tubo([(0, 0, 24.3), (0, 0, 26.8)], 1.35, 12, C["predio_vidro"], (.9, .95, .9)); m.tubo([(0, 0, 26.8), (0, 0, 28.6)], np.array([1.9, .1]), 12, C["pintado"], (.78, .10, .08)); m.tubo([(0, 0, -.8), (0, 0, .5)], 6.5, 18, C["concreto"], (.86, .84, .78), .5, True)
        for g in ("cidade", "longe"): S.malha(g, junta(m, (*c, z, 1, 0)), c)
        S.obstaculo(*c, 6.4, 0, 0, z + 25); S.lampada(*c, z + 25.4, 4); dados["lugares"].append(dict(id="farol", tipo="ponto", nome=q["nome"], x=float(c[0]), y=float(c[1]), z=round(z, 2), ang=0.0, w=40.0, aberto=True, sai=[float(c[0]), float(c[1])], larg=12.0, fundo=12.0, cidade="coqueiral")); dados["farol"] = [float(c[0]), float(c[1]), round(z + 25.4, 2)]


def cercas(T, S, vias):
    """Cerca de estacas e arame dos dois lados das estradas do campo, com falhas."""
    r = rng(57)
    for v in vias:
        if v["r"]["tipo"] == "br": continue
        for lado in (1, -1):
            livre = True
            for i in range(12, len(v["p"]) - 12, 1):
                if i % 25 == 0: livre = r.random() < (.62 if v["r"]["tipo"] == "terra" or v["r"]["id"] in ("PN-022", "PN-030", "PN-025") else .34)
                if not livre: continue
                c = v["p"][i] + v["n"][i] * lado * (v["w"] + 9.5); a = v["p"][i + 1] + v["n"][i + 1] * lado * (v["w"] + 9.5); z0, z1 = T.z1(*c), T.z1(*a); j = (int(c[1]), int(c[0])); e = np.linalg.norm(a - c)
                if abs(z0 - v["z"][i]) > 3 or abs(z1 - z0) > 1.0 or not 2.5 < e < 5.5 or T.piso[j] != 0 or T.reserva[j[0] // 2, j[1] // 2] or T.cid[j[0] // 2, j[1] // 2] > .3 or T.rio_d[j[0] // 2, j[1] // 2] < 45 or v["ponte"][i] or v["tunel"][i]: continue
                S.instancia("cerca", *c, z0, np.arctan2(a[1] - c[1], a[0] - c[0]), 1.0)
