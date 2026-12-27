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
    return P
