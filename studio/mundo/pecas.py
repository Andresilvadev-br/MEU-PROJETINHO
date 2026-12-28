"""Peças repetidas do mundo: árvores, postes, bancos, bombas. Cada uma com versão de perto e de longe."""
from .base import *
from .camadas import *

Q = {"palma": (0, 0), "ramo": (.5, 0), "flor": (0, .5), "capim": (.5, .5)}


class Peca:
    def __init__(s, v0, v1, v2=0): s.v = (v0, v1, v2); s.mat = {}          # alcance de perto, de longe, sombra

    def m(s, lod, mat): return s.mat.setdefault((lod, mat), Malha())


def carta(m, c, u, v, q, cor, n=None, flex=.5):
    """Folhagem em cartão: centro, meio-eixos, quadro do atlas e normal macia."""
    c, u, v = (np.asarray(a, float) for a in (c, u, v)); x, y = Q[q]; e = .004; P = np.array([c - u - v, c + u - v, c + u + v, c - u + v]); UV = [(x + e, y + .5 - e), (x + .5 - e, y + .5 - e), (x + .5 - e, y + e), (x + e, y + e)]
    N = None if n is None else (np.tile(np.asarray(n, float), (4, 1)) if np.ndim(n) == 1 else n); m.tris(P, [(0, 1, 2), (0, 2, 3)], UV, N, flex, cor)


def coqueiro(r):
    p = Peca(170, 1500)
    for lod, (lados, anel, folhas, seg) in enumerate(((8, 8, 17, 5), (4, 4, 8, 2))):
        t = np.linspace(0, 1, anel); eixo = np.stack([.9 * t ** 2, .15 * t ** 2, 7.6 * t], 1); p.m(lod, "cidade").tubo(eixo, .19 - .08 * t + .10 * np.exp(-t * 14), lados, C["concreto"], (.56, .47, .38), 1.6); topo = eixo[-1]; m = p.m(lod, "folhas"); q = np.random.default_rng(5)
        for i in range(folhas):
            a = i * 2.39996; sob = .95 - 1.35 * (i / folhas); L = 3.3 * (.85 + .25 * q.random()); d = np.array([np.cos(a), np.sin(a), 0]); la = np.array([-d[1], d[0], 0]); s = np.linspace(0, 1, seg + 1); x = s * L * np.cos(np.arctan(sob) * .8) ; z = sob * s * L * .62 - 1.7 * s ** 2.2 * (1.15 - .3 * sob)
            for lado in (1, -1):                                             # palma dobrada em V
                P, UV, N = [], [], []
                for j in range(seg + 1): c = topo + d * x[j] + [0, 0, z[j]]; b = c + la * lado * .62 + [0, 0, -.28]; P += [c, b]; UV += [(.006 + s[j] * .485, .25), (.006 + s[j] * .485, .25 + lado * .235)]; N += [d * .3 + [0, 0, .9], la * lado * .5 + d * .2 + [0, 0, .75]]
                T3 = [k for j in range(seg) for k in ((2 * j, 2 * j + 2, 2 * j + 3, 2 * j, 2 * j + 3, 2 * j + 1) if lado < 0 else (2 * j, 2 * j + 3, 2 * j + 2, 2 * j, 2 * j + 1, 2 * j + 3))]; N = np.array(N); N /= np.linalg.norm(N, axis=1)[:, None]; e = .72 + .4 * q.random(); m.tris(P, T3, UV, N, .6, (1.05 * e, e, .85 * e))
        if lod == 0:
            for i in range(6): a = i * 1.05; m2 = p.m(0, "cidade"); c = topo + [.24 * np.cos(a), .24 * np.sin(a), -.22]; m2.tubo([c - [0, 0, .13], c, c + [0, 0, .13]], np.array([.05, .13, .05]), 5, C["madeira"], (.55, .62, .25))
    return p


def copada(alt, raio, alto, galhos, cor, flor=None, q_flor=0.0, n=(74, 12), tronco=.2, chata=1.0, semente=1):
    p = Peca(130, 1500)
    for lod in (0, 1):
        q = np.random.default_rng(semente); mt, mf = p.m(lod, "cidade"), p.m(lod, "folhas"); t = np.linspace(0, 1, 5 if lod == 0 else 2); mt.tubo(np.stack([.15 * np.sin(t * 2), .1 * t, alt * t], 1), tronco * (1.25 - .55 * t), 7 if lod == 0 else 4, C["madeira"], (.52, .46, .40), .8); ce = np.array([.1, .1, alt + alto * .55])
        if lod == 0:
            for g in range(galhos): a = g * 6.28 / galhos + q.random(); b = np.array([.1, .1, alt * .92]); f = ce + [raio * .62 * np.cos(a), raio * .62 * np.sin(a), alto * (.05 + .2 * q.random())]; mt.tubo([b, (b + f) / 2 + [0, 0, -.2], f], np.array([tronco * .6, tronco * .4, .03]), 5, C["madeira"], (.50, .44, .38), .8)
        for i in range(n[lod]):
            y = 1 - 1.62 * (i + .5) / n[lod]; a = i * 2.39996; rr = np.sqrt(max(1 - y * y, 0)); k = .80 + .22 * q.random(); d = np.array([np.cos(a) * rr, np.sin(a) * rr, y]); c = ce + d * [raio, raio, alto * .62 * chata] * k * .82; u = np.cross(d, [0, 0, 1.0]) + q.normal(size=3) * .3; u /= np.linalg.norm(u); v = np.cross(u, d + q.normal(size=3) * .45); v /= np.linalg.norm(v)
            s = (raio * .40 if lod == 0 else raio * .74) * (.85 + .3 * q.random()); e = (.70 + .30 * np.clip(.5 + y * .7, 0, 1)) * (.88 + .24 * q.random()); fl = flor is not None and q.random() < q_flor; s *= .82 if fl and lod == 0 else 1.0; carta(mf, c, u * s, v * s, "flor" if fl else "ramo", tuple(z * e for z in (flor if fl else cor)), d * .85 + [0, 0, .5], .35)
    return p


def touceira(q, larg, alt, planos, v, cor=(1, 1, 1), v1=0, semente=3):
    p = Peca(v, v1); r = np.random.default_rng(semente); m = p.m(0, "folhas")
    for i in range(planos):
        a = np.pi * i / planos + .3 * r.random(); u = np.array([np.cos(a), np.sin(a), 0]); c = np.array([(r.random() - .5) * larg * .35, (r.random() - .5) * larg * .35, alt / 2]); e = .8 + .3 * r.random(); carta(m, c, u * larg / 2, np.array([0, 0, alt / 2]), q, tuple(z * e for z in cor), np.array([[0, 0, 1.0]] * 4), 1.0)
    return p


def pecas():
    r = np.random.default_rng(3); P = {}
    P["coqueiro"] = coqueiro(r); P["mangueira"] = copada(2.4, 3.9, 5.6, 5, (.62, .78, .55), n=(96, 14), tronco=.32, semente=11); P["oiti"] = copada(2.3, 2.3, 3.4, 4, (.92, 1.02, .80), n=(64, 10), semente=12)
    P["ipe"] = copada(2.8, 2.5, 3.4, 5, (.85, .95, .6), (1.0, .80, .08), .97, (120, 14), .16, semente=13); P["flamboyant"] = copada(2.6, 4.2, 2.6, 6, (1.0, 1.15, .72), (.96, .20, .05), .62, (130, 15), .26, .8, semente=14)
    P["mata"] = copada(3.8, 3.1, 5.0, 3, (.66, .84, .52), n=(46, 9), tronco=.2, semente=15); P["mata2"] = copada(5.4, 2.6, 4.2, 3, (.9, 1.05, .62), n=(40, 8), tronco=.17, semente=16)
    b = Peca(90, 0); m = b.m(0, "folhas"); q = np.random.default_rng(8)
    for i in range(16): a = i * 2.4; d = np.array([np.cos(a) * .8, np.sin(a) * .8, .2 + .8 * q.random()]); u = np.cross(d, [0, 0, 1.0]); u /= np.linalg.norm(u); v = np.cross(u, d); v /= np.linalg.norm(v); e = .7 + .4 * q.random(); carta(m, d * [.5, .5, .75] + [0, 0, .05], u * .52, v * .52, "ramo", (.9 * e, 1.0 * e, .7 * e), d, .3)
    P["arbusto"] = b; P["capim"] = touceira("capim", 1.5, .75, 3, 70, (1.0, 1.0, .75)); P["cana"] = touceira("capim", 3.7, 3.0, 5, 230, (1.0, 1.05, .75), 0, 4)
    k = C["concreto"]; g = C["galvanizado"]; pt = C["pintado"]
    # poste de concreto com cruzeta, isoladores, transformador nenhum, braço e luminária de led
    p = Peca(260, 700); m = p.m(0, "cidade"); c = (.80, .79, .76)
    for z0, z1, a, b_ in ((-.3, 5, .15, .12), (5, 9.2, .12, .085)):
        for s0, s1 in (((-1, -1), (1, -1)), ((1, -1), (1, 1)), ((1, 1), (-1, 1)), ((-1, 1), (-1, -1))): m.quad((s0[0] * a, s0[1] * a, z0), (s1[0] * a, s1[1] * a, z0), (s1[0] * b_, s1[1] * b_, z1), (s0[0] * b_, s0[1] * b_, z1), k, c)
    m.caixa(-.05, .05, -1.0, 1.0, 8.42, 8.54, C["madeira"], (.7, .62, .55), "ftedcb"); [m.caixa(-.045, .045, y - .045, y + .045, 8.54, 8.68, pt, (.55, .32, .2), "ftedc") for y in (-.7, 0, .7)]
    m.tubo([(0, .08, 7.0), (0, .9, 7.45), (0, 1.75, 7.6)], .032, 6, g, (.8, .82, .84)); m.caixa(-.13, .13, 1.55, 2.25, 7.55, 7.66, pt, (.75, .77, .78), "ftedc"); m.quad((-.11, 2.2, 7.545), (.11, 2.2, 7.545), (.11, 1.6, 7.545), (-.11, 1.6, 7.545), pt, (1, .93, .8), None, -1.0)
    l = p.m(1, "cidade"); l.caixa(-.1, .1, -.1, .1, 0, 9.2, k, c, "fted"); l.quad((-.2, 2.3, 7.545), (.2, 2.3, 7.545), (.2, 1.5, 7.545), (-.2, 1.5, 7.545), pt, (1, .93, .8), None, -1.0); P["poste"] = p
    p = Peca(300, 800); m = p.m(0, "cidade"); m.tubo([(0, 0, -.2), (0, 0, 5), (0, 0, 9)], np.array([.10, .08, .055]), 8, g, (.72, .75, .77)); l = p.m(1, "cidade"); l.caixa(-.07, .07, -.07, .07, 0, 9, g, (.72, .75, .77), "fted")
    for s in (1, -1): m.tubo([(0, 0, 8.6), (0, 1.1 * s, 9.0), (0, 2.0 * s, 9.05)], .035, 6, g, (.72, .75, .77)); y0, y1 = sorted((1.8 * s, 2.6 * s)); m.caixa(-.15, .15, y0, y1, 8.98, 9.1, pt, (.7, .72, .73), "ftedc"); [M.quad((-w, y1, 8.975), (w, y1, 8.975), (w, y0, 8.975), (-w, y0, 8.975), pt, (1, .95, .86), None, -1.0) for M, w in ((m, .13), (l, .2))]
    P["poste_duplo"] = p
    p = Peca(110, 0); m = p.m(0, "cidade"); m.caixa(-.035, .035, -.06, .06, -.4, .82, g, (.7, .72, .73), "fted"); P["defensa_poste"] = p
    p = Peca(180, 0); m = p.m(0, "cidade"); q = np.linspace(0, 1, 4); m.tubo([(0, 0, 0), (0, 0, .78)], np.array([.58, .70]), 14, pt, (.10, .34, .66)); m.tubo([(0, 0, .78), (0, 0, .84), (0, 0, 1.0)], np.array([.74, .74, .05]), 14, pt, (.13, .40, .74)); P["caixa_dagua"] = p
    p = Peca(80, 0); m = p.m(0, "cidade"); m.caixa(-.9, .9, -.22, .22, .40, .46, C["madeira"], (.8, .6, .42), "ftedcb"); m.quad((-.9, .22, .52), (.9, .22, .52), (.9, .32, .92), (-.9, .32, .92), C["madeira"], (.8, .6, .42)); m.quad((.9, .26, .52), (-.9, .26, .52), (-.9, .36, .92), (.9, .36, .92), C["madeira"], (.7, .5, .36)); [m.caixa(x - .05, x + .05, -.2, .28, 0, .42, k, (.8, .79, .76), "fted") for x in (-.7, .7)]; P["banco"] = p
    p = Peca(80, 0); m = p.m(0, "cidade"); m.tubo([(0, 0, .45), (0, 0, .98)], np.array([.15, .19]), 10, pt, (.95, .45, .08), 1, True); m.caixa(-.03, .03, -.03, .03, 0, .5, g, (.5, .5, .5), "fted"); P["lixeira"] = p
    p = Peca(120, 0); m = p.m(0, "cidade"); m.caixa(-.26, .26, -.42, .42, 0, 1.55, pt, (.95, .95, .95)); m.caixa(-.27, .27, -.43, .43, 1.2, 1.62, pt, (.08, .10, .12), "ftedc"); m.caixa(-.28, .28, -.44, .44, .55, .72, pt, (.05, .45, .28), "fted"); [m.tubo([(s * .27, .3, 1.1), (s * .42, .32, .7), (s * .40, .36, .35), (s * .30, .38, .9)], .02, 5, pt, (.08, .08, .08)) for s in (1, -1)]; P["bomba"] = p
    p = Peca(170, 1500); q = np.random.default_rng(21)                          # pinheiro da serra: andares de ramos que afinam até a ponta
    for lod, (an, rm) in enumerate(((9, 7), (4, 4))):
        p.m(lod, "cidade").tubo([(0, 0, -.2), (0, 0, 9.4)], np.array([.24, .05]), 7 if lod == 0 else 4, C["madeira"], (.50, .40, .32), 1); m = p.m(lod, "folhas")
        for i in range(an):
            h = 1.7 + 7.6 * i / an; L_ = 2.75 * (1 - i / an) ** .8 + .45
            for j in range(rm): a = j * 2 * np.pi / rm + i * .7 + q.random() * .2; di = np.array([np.cos(a), np.sin(a), -.32]); la = np.array([-di[1], di[0], 0]); carta(m, np.array([0, 0, h]) + di * L_ * .52, di * L_ * .55, la * L_ * (.36 if lod == 0 else .62), "ramo", (.42 + .10 * i / an, .62 + .12 * i / an, .46), [di[0] * .4, di[1] * .4, .85])
    P["pinheiro"] = p; P["juazeiro"] = copada(1.8, 3.4, 3.1, 5, (.60, .84, .42), n=(84, 12), tronco=.24, chata=.95, semente=31); P["embauba"] = copada(8.2, 1.9, 1.7, 5, (.92, 1.06, .80), n=(34, 7), tronco=.13, chata=.7, semente=32)
    p = Peca(150, 0); m = p.m(0, "folhas"); q = np.random.default_rng(33); p.m(0, "cidade").tubo([(0, 0, -.2), (0, 0, 1.3), (.05, 0, 2.5)], np.array([.17, .14, .09]), 7, C["pintado"], (.52, .60, .34))      # bananeira
    for i in range(9):
        a = i * 2.4; ds = np.array([np.cos(a), np.sin(a), 0]); la = np.array([-ds[1], ds[0], 0]); L_ = 1.9 + .5 * q.random(); e = .85 + .3 * q.random(); s_ = np.linspace(0, 1, 5); z = 2.4 + 1.25 * np.sin(s_ * 2.5) * (1.1 - .1 * i) - .55 * s_ * (i / 9); PP, UV, N = [], [], []
        for k_, (t_, zz_) in enumerate(zip(s_, z)):
            lw = .36 * np.sin(np.pi * (.10 + .86 * t_)) ** .7
            for u_ in (-1, 0, 1): PP.append(np.array([0, 0, 0]) + ds * L_ * t_ * .9 + la * lw * u_ + [0, 0, zz_ - .06 * abs(u_)]); UV.append((.56 + .16 * (u_ + 1) * .5 + .05, .16 + .16 * t_)); N.append(ds * .2 + la * u_ * .3 + [0, 0, .93])
        m.tris(PP, [t3 for j_ in range(4) for u_ in (0, 1) for t3 in ((3 * j_ + u_, 3 * j_ + u_ + 3, 3 * j_ + u_ + 4), (3 * j_ + u_, 3 * j_ + u_ + 4, 3 * j_ + u_ + 1))], UV, np.array(N) / np.linalg.norm(N, axis=1)[:, None], .8, (.78 * e, 1.02 * e, .46 * e))
    P["bananeira"] = p; p = Peca(80, 0); m = p.m(0, "folhas")                 # macambira: roseta rasteira de folhas duras
    for i in range(12): a = i * 2.4; ds = np.array([np.cos(a), np.sin(a), 0]); u_ = np.array([-ds[1], ds[0], 0]) * .16; v_2 = ds * .42 + [0, 0, .30]; carta(m, ds * .42 + [0, 0, .28], u_, v_2, "ramo", (.80, .92, .66), [ds[0] * .3, ds[1] * .3, .9], .1)
    P["macambira"] = p
    for nome, sub_, rr, ach, v0, v1, sem in (("pedra", 6, .62, .72, 120, 0, 41), ("pedra_g", 9, 2.3, .82, 260, 1600, 42)):      # matacão: esfera amassada
        p = Peca(v0, v1)
        for lod in ((0, 1) if v1 else (0,)):
            a_ = np.linspace(0, 2 * np.pi, (sub_ if lod == 0 else 5) + 1); b_ = np.linspace(-1.1, np.pi / 2, sub_ // 2 + 2 if lod == 0 else 3); A_, B_ = np.meshgrid(a_, b_); V = np.stack([np.cos(A_) * np.cos(B_), np.sin(A_) * np.cos(B_), np.sin(B_) * ach], -1).reshape(-1, 3); f_ = 1 + .30 * np.sin(V @ [2.3, 1.1, 3.1] + sem) * np.sin(V @ [-1.7, 2.9, .7] + 1.3) + .12 * np.sin(V @ [5.1, -4.3, 3.7]); V = V * f_[:, None] * rr; nc = len(a_)
            T_ = [t3 for j_ in range(len(b_) - 1) for i in range(nc - 1) for t3 in ((j_ * nc + i, j_ * nc + i + 1, (j_ + 1) * nc + i + 1), (j_ * nc + i, (j_ + 1) * nc + i + 1, (j_ + 1) * nc + i))]; N_ = V / np.linalg.norm(V, axis=1)[:, None]; p.m(lod, "cidade").tris(V + [0, 0, rr * .3], T_, np.stack([A_.ravel() * rr * .5, B_.ravel() * rr * .5], 1), N_, C["rocha"], (.92, .88, .82))
        P[nome] = p
    p = Peca(700, 3200)                                                       # torre de transmissão em treliça
    for lod in (0, 1):
        m = p.m(lod, "cidade"); cc = (.72, .75, .78); e_ = .11 if lod == 0 else .22; hs = (0, 6, 11, 15, 18.5, 22.5, 27.5) if lod == 0 else (0, 15, 27.5); la = lambda h_: 2.6 - 1.95 * min(h_ / 15, 1) if h_ < 15 else .65 - .35 * (h_ - 15) / 12.5
        for h0, h1 in zip(hs, hs[1:]):
            for sx, sy in ((1, 1), (-1, 1), (-1, -1), (1, -1)): m.tubo([(sx * la(h0), sy * la(h0), h0), (sx * la(h1), sy * la(h1), h1)], e_, 3, g, cc)
            for (ax, ay), (bx, by) in (((1, 1), (-1, 1)), ((-1, 1), (-1, -1)), ((-1, -1), (1, -1)), ((1, -1), (1, 1))):
                if lod == 0: m.tubo([(ax * la(h0), ay * la(h0), h0), (bx * la(h1), by * la(h1), h1)], .05, 3, g, cc); m.tubo([(bx * la(h0), by * la(h0), h0), (ax * la(h1), ay * la(h1), h1)], .05, 3, g, cc)
        for h_, l_ in ((18.5, 4.4), (22.5, 5.2), (26.5, 3.9)):
            for s_ in (1, -1): m.tubo([(0, s_ * .3, h_ + .9), (0, s_ * l_, h_)], .07 if lod == 0 else .16, 3, g, cc); m.tubo([(0, s_ * .3, h_ - .3), (0, s_ * l_, h_)], .07 if lod == 0 else .12, 3, g, cc); (m.tubo([(0, s_ * l_, h_), (0, s_ * l_, h_ - .9)], .07, 4, pt, (.35, .22, .16)) if lod == 0 else None)
    P["torre_energia"] = p
    P["algaroba_"] = None; del P["algaroba_"]; p = None; P["algaroba"] = copada(1.9, 2.9, 2.1, 5, (.98, 1.0, .58), n=(58, 10), tronco=.17, chata=.75, semente=17)
    p = Peca(120, 900); v_ = (.42, .60, .34)                                  # mandacaru: tronco e braços em candelabro
    for lod, n in ((0, 7), (1, 3)):
        m = p.m(lod, "cidade"); m.tubo([(0, 0, -.2), (0, 0, 1.6), (0, 0, 3.6)], np.array([.17, .16, .10]), n, pt, v_, 1, True)
        for i, (a, h, l) in enumerate(((0, 1.0, 1.9), (2.2, 1.35, 1.7), (4.1, .8, 1.5), (5.3, 1.6, 1.3))[:4 if lod == 0 else 2]): c, s_ = np.cos(a), np.sin(a); m.tubo([(0, 0, h), (.42 * c, .42 * s_, h + .12), (.55 * c, .55 * s_, h + .55), (.56 * c, .56 * s_, h + l)], np.array([.10, .11, .11, .07]), n, pt, v_, 1, True)
    P["mandacaru"] = p; p = Peca(110, 0); m = p.m(0, "cidade")                 # um vão de cerca: estaca e quatro fios
    m.caixa(-.055, .055, -.055, .055, -.3, 1.3, C["madeira"], (.52, .42, .33), "ftedc"); [m.quad((0, -.012, z), (4.05, -.012, z), (4.05, .012, z + .022), (0, .012, z + .022), g, (.42, .40, .38)) for z in (.3, .6, .9, 1.17)]; P["cerca"] = p
    return P
