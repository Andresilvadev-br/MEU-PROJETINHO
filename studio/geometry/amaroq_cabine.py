"""Wolks Amaroq Extreme V6 — painel de picape: bandeja aberta no alto, moldura de cantos vivos com a tela de 9 polegadas entre duas saídas de ar em pé,
quadro de ponteiros, ar de duas zonas, volante de três raios com "V" prateado, console com alavanca automática e freio de mão."""
import comandos as _cm
from cabine_comum import *
from cabine_comum import teto as _teto
from cruzeiro_bancos import frente, traseiro, ponteado
from golfe19_rosto import badge, disco
_ar = _cm._arc
_cm.SIMB.update(dict(alerta=[[(-.40, -.32), (.40, -.32), (0, .38), (-.40, -.32)], [(-.17, -.18), (.17, -.18), (0, .13), (-.17, -.18)]], pes=[_ar((-.10, .26), .10, 0, 360, 12), [(-.10, .14), (-.10, -.20), (.18, -.20), (.18, -.40)], [(.36, .10), (.36, -.30)], [(.26, -.20), (.36, -.30), (.46, -.20)]],
    rosto=[_ar((-.10, .26), .10, 0, 360, 12), [(-.10, .14), (-.10, -.20), (.18, -.20), (.18, -.40)], [(.42, .08), (.12, .08)], [(.22, .18), (.12, .08), (.22, -.02)]], vento=[_ar((0, 0), .08, 0, 360, 10)] + [_ar((.21 * np.cos(t), .21 * np.sin(t)), .17, np.degrees(t) - 60, np.degrees(t) + 130, 8) for t in np.radians([30, 150, 270])],
    degelo=[[(-.42, -.30), (-.32, .26), (.32, .26), (.42, -.30), (-.42, -.30)]] + [[(u, -.20), (u - .05, -.06), (u + .05, .04), (u, .16)] for u in (-.18, 0, .18)], recircula=[[(-.42, -.24), (-.42, .02), (-.20, .26), (.24, .26), (.42, -.24), (-.42, -.24)], [(-.12, .08), (.12, .08), (.16, -.08), (-.10, -.08)]],
    descida=[[(-.42, .22), (.40, -.30)], [(-.20, .28), (.02, .14), (.10, .26), (-.10, .38), (-.20, .28)]], banco=[[(-.10, .40), (-.18, -.10), (.30, -.10), (.30, -.24), (-.30, -.24)], [(.10, .06), (.14, .16), (.10, .26), (.14, .36)]], tomada=[_ar((0, .05), .28, 0, 360, 16), [(-.10, .05), (-.10, -.36)], [(.10, .05), (.10, -.36)]]))

def volante(sport):
    """Aro redondo, almofada em escudo com o "V" prateado que desce até o raio de baixo, aberto no meio."""
    k = {}; R = .1880; t = np.linspace(0, 2 * np.pi, 145)[:-1]; pega = np.exp(-((np.abs(np.sin(t)) - .95) / .12)**2) * (np.cos(t) > -.2); path = np.c_[np.zeros(144), R * np.sin(t), R * np.cos(t)]; k["leather"] = sweep(path, .0162 + (.0030 if sport else .0020) * pega, 18, closed=True, caps=False, up=(1, 0, 0))
    PD = redonda([(-.001, .066), (.036, .066), (.066, .060), (.085, .043), (.088, .022), (.080, -.012), (.062, -.044), (.044, -.066), (.026, -.077), (-.001, -.080)]); PV = redonda([(-.001, .063), (.040, .064), (.074, .057), (.094, .042), (.0975, .020), (.089, -.016), (.070, -.050), (.050, -.075), (.030, -.0885), (-.001, -.092)])
    dome = lambda y, z: 1.5 * y * y + 1.2 * z * z; pad = lambda x, y, z: smax(polygon(y, z, PD, .004), np.abs(x + .012 + dome(y, z)) - .034, .012); vv = lambda x, y, z: smax(polygon(y, z, PV, .003), np.abs(x + .022) - .0100, .005)
    braco = lambda x, y, z: smax(polygon(np.abs(y), z, [(.060, .048), (.112, .040), (.176, .030), (.178, -.018), (.140, -.022), (.105, -.030), (.060, -.040)], .004), np.abs(x + .025 - .08 * np.maximum(np.abs(y) - .10, 0)) - .011, .006)
    perna = lambda x, y, z: smax(smax(polygon(np.abs(y), z, [(-.001, -.055), (.056, -.055), (.044, -.110), (.036, -.180), (-.001, -.180)], .003), -polygon(np.abs(y), z, [(-.05, -.100), (.0200, -.100), (.0155, -.158), (-.05, -.158)], .004), .003), np.abs(x + .024) - .010, .006)
    k["dash_soft"] = mesh(pad, (-.075, -.10, -.095), (.030, .10, .080), .0024); k["black"] = mesh(braco, (-.05, -.20, -.060), (.012, .20, .065), .0028); pe = mesh(perna, (-.05, -.075, -.19), (.004, .075, -.03), .0026); v_ = mesh(vv, (-.045, -.11, -.105), (.0, .11, .080), .0024)
    baixo, cima = cut(v_, lambda x, y, z: z - .038 + .25 * (np.abs(y) - .08), vv); k["trim_silver"] = baixo; k["black"] = merge(k["black"], cima); k["gloss_black"] = pe
    comandos(k, [(.1040, .0360), (.1300, .0325), (.1600, .0270), (.1660, .0180), (.1650, -.0060), (.1500, -.0135), (.1240, -.0180), (.1010, -.0205)], x=-.0128)
    c = np.linspace(0, 2 * np.pi, 48, endpoint=False); X0 = .0215; k["chrome"] = sweep(np.c_[X0 - dome(.0335 * np.cos(c), .0335 * np.sin(c)) + .0012, .0335 * np.cos(c), .0335 * np.sin(c)], .0017, 8, closed=True, caps=False); n = np.array([1., 0, 0]); k["emblem"] = badge(np.array([X0 + .0030, 0, 0]), n, .0260); k["gloss_black"] = merge(k["gloss_black"], disco(np.array([X0 + .0016, 0, 0]), n, .0332, .008))
    u = np.linspace(.35, 2 * np.pi - .35, 200); k["stitch_light"] = ponteado(np.c_[np.full(len(u), .0050), (R - .0168) * np.sin(u), (R - .0168) * np.cos(u)], .0009, .0068)
    if sport: k["red_part"] = sweep(path[[142, 143, 0, 1, 2]], .0168, 18, up=(1, 0, 0))
    return k

def painel(k):
    mv = lambda m, y: m if y > 0 else flip_y(m)
    for s, yy in (("l", DY), ("r", -DY)):
        for c in [c for c in k.parts if c[0] == "seat_f" + s]: del k.parts[c]
        for mt, m in frente().items(): k.add("seat_f" + s, mt, xform(mv(m, yy), (2.36, yy, .815)))
        k.add("seat_f" + s, "metal_dark", rbox((2.38, yy, .600), (.200, .170, .090), .02))
    for c in [c for c in k.parts if c[0] == "seat_rear"]: del k.parts[c]
    for mt, m in traseiro().items(): k.add("seat_rear", mt, xform(xform(m, scale=(1., 1.10, 1.)), (.020, 0, .215)))
    k.add("seat_rear", "dash_hard", rbox((3.02, 0, .660), (.24, .690, .060), .02))
    # ---------- corpo do painel
    W = .800; wrap = lambda y: .070 * (np.abs(y) / .80)**2.4; d_ = lambda y: np.abs(y - DY)
    PRO = [(1.42, 1.215), (1.47, 1.283), (1.62, 1.302), (1.79, 1.296), (1.850, 1.276), (1.872, 1.240), (1.872, 1.115), (1.850, 1.062), (1.822, 1.040), (1.815, 1.018), (1.842, .998), (1.846, .930), (1.822, .860), (1.765, .815), (1.42, .800)]
    CAP = [(1.55, 1.15), (1.60, 1.300), (1.70, 1.336), (1.80, 1.350), (1.862, 1.348), (1.878, 1.336), (1.876, 1.290), (1.868, 1.09), (1.55, 1.05)]
    BOCA = [(-.2, 1.112), (.118, 1.112), (.148, 1.126), (.163, 1.160), (.166, 1.205), (.155, 1.248), (.130, 1.282), (.090, 1.302), (.045, 1.309), (-.2, 1.310)]; boca = lambda y, z: polygon(d_(y), z, BOCA, .014); TQ = 16.; xq = lambda z: 1.794 - (z - 1.220) * np.tan(np.radians(TQ))
    TRI_ = [(-.3, 1.292), (.188, 1.292), (.222, 1.262), (.228, 1.150), (.203, 1.092), (.140, 1.050), (-.3, 1.050)]; mold = lambda y, z: polygon(np.abs(y), z, TRI_, .006); VENT = [(.126, 1.268), (.180, 1.268), (.202, 1.248), (.206, 1.160), (.186, 1.118), (.126, 1.092)]; vent = lambda y, z: polygon(np.abs(y), z, VENT, .006)
    PON = [(.600, 1.232), (.738, 1.226), (.748, 1.214), (.742, 1.110), (.732, 1.100), (.604, 1.100), (.594, 1.112), (.592, 1.222)]; ponta = lambda y, z: polygon(np.abs(y), z, PON, .006)
    def dash(x, y, z):
        q = x + wrap(y); a = np.abs(y); F = smax(polygon(q, z, PRO, .012), a - W, .02); F = smin(F, smax(smax(d_(y) - .188, z - 1.3505 + 1.7 * d_(y)**2, .05), polygon(q, z, CAP, .010), .012), .030)
        F = smin(F, smax(mold(y, z), np.maximum(q - 1.888, 1.60 - q), .008), .006)                                        # moldura do meio, saltada
        F = smin(F, smax(polygon(a, z, [(-.3, 1.050), (.168, 1.050), (.150, .820), (-.3, .820)], .010), np.maximum(q - 1.862 - .10 * (z - .95), 1.55 - q), .012), .010)                # coluna de baixo
        F = smax(F, -smax(smax(a - .225, np.abs(x - 1.690) - .078, .018), 1.262 - z, .010), .006)                             # bandeja aberta no alto
        F = smax(F, -smax(boca(y, z), xq(z) - x, .004), .006); F = smax(F, -smax(vent(y, z), 1.835 - q, .004), .003); F = smax(F, -smax(ponta(y, z), 1.822 - q, .004), .003)
        F = smax(F, -smax(a - .118, np.maximum(np.abs(z - .858) - .026, 1.79 - q), .006), .004)                      # nicho para o telefone
        g = np.maximum(np.abs(y + .490) - .235, np.abs(z - .925) - .070); F = F + .0060 * np.exp(-(g / .0042)**2) * (q > 1.70); return F + .0035 * np.exp(-((z - 1.030) / .0030)**2) * (a > .19) * (d_(y) > .20)
    m = refine(mesh(dash, (1.40, -.83, .780), (1.93, .83, 1.400), .0044), dash, 13., .0014)
    esc, m = cut(m, lambda x, y, z: np.minimum(np.maximum(boca(y, z) + .002, x - 1.886), np.maximum(np.minimum(vent(y, z), ponta(y, z)) + .001, x + wrap(y) - 1.866)), dash); mo, m = cut(m, lambda x, y, z: np.maximum(mold(y, z) - .003, 1.875 - x - wrap(y)), dash); cima, baixo = cut(m, lambda x, y, z: 1.052 - z, dash)
    for mt, q in (("black", esc), ("dash_accent", mo), ("dash_soft", cima), ("dash_hard", baixo)): k.add("dash", mt, q)
    face = lambda y, z, off=0.: bis(lambda x: dash(x, y, z), np.full(np.broadcast(y, z).shape, 1.62), np.full(np.broadcast(y, z).shape, 1.95)) + off; alto = lambda x, y, off=0.: bis(lambda z: dash(x, y, z), np.full(np.broadcast(x, y).shape, 1.16), np.full(np.broadcast(x, y).shape, 1.42)) + off
    def assenta(m, y, z, h=0.): p = np.array([float(face(np.array(y), np.array(z))), y, z]); n = normals(dash, p[None])[0]; e1 = np.array([0, -1., 0]); e1 -= n * (e1 @ n); e1 /= np.linalg.norm(e1); e2 = np.array([0, 0, 1.]); e2 -= n * (e2 @ n) + e1 * (e2 @ e1); e2 /= np.linalg.norm(e2); return plano(m, p + n * h, e1, e2, n)
    q = curve(np.array([(-.188, 1.292), (.188, 1.292), (.222, 1.262), (.228, 1.150), (.203, 1.092), (.140, 1.050), (-.140, 1.050), (-.203, 1.092), (-.228, 1.150), (-.222, 1.262), (-.188, 1.292)]), 5)[:-1]; k.add("dash", "chrome_dark", sweep(np.c_[1.8885 - wrap(q[:, 0]), q[:, 0] * .985, 1.171 + (q[:, 1] - 1.171) * .975], .0022, 8, closed=True, caps=False))
    ale = np.array([(-.0016, -.012), (.0016, -.012), (.0016, .012), (-.0016, .012)])[:, ::-1]
    for s in (1, -1):
        for zz in np.arange(1.112, 1.262, .0165):
            g = np.linspace(.11, .24, 300); g = g[vent(g, np.full(300, zz)) < -.0015]; w = np.linspace(g[0], g[-1], 10); k.add("dash", "dash_hard", sweep(np.c_[1.872 - wrap(w), s * w, np.full(10, zz)], 1, section=ale, up=(0, 0, 1)))
        for zz in np.arange(1.118, 1.224, .0165): w = np.linspace(.598, .740, 12); k.add("dash", "dash_hard", sweep(np.c_[1.856 - wrap(w), s * w, np.full(12, zz)], 1, section=ale, up=(0, 0, 1)))
        k.add("dash", "key", rbox((1.880 - wrap(.17), s * .164, 1.1780), (.005, .012, .0050), .002, 2), rbox((1.862 - wrap(.67), s * .670, 1.1675), (.005, .012, .0050), .002, 2)); q = np.array(PON); q = curve(np.r_[q, q[:1]], 4)[:-1]; c = q.mean(0); q = c + (q - c) * 1.03; k.add("dash", "chrome_dark", sweep(np.c_[1.8740 - wrap(q[:, 0]), s * q[:, 0], q[:, 1]], .0022, 8, closed=True, caps=False))
    yy = np.linspace(-.62, .62, 90); xx = 1.490 - wrap(yy) * .5; k.add("dash", "black", sweep(np.c_[xx, yy, alto(xx, yy, .0006)], 1, section=np.array([(-.012, -.002), (.012, -.002), (.011, .0014), (-.011, .0014)]), up=(0, 0, 1))); k.add("dash", "rubber", rbox((1.690, 0, 1.2645), (.070, .215, .0020), .0015, 1))
    # ---------- quadro de instrumentos
    t = np.radians(TQ); nq, uq = np.array([np.cos(t), 0, np.sin(t)]), np.array([-np.sin(t), 0, np.cos(t)]); cq = np.array([xq(1.222), DY, 1.222]) + nq * .0030; k.add("dash", "black", plano(tecla(contorno(lambda p, q: polygon(np.abs(p), 1.222 + q * np.cos(t), BOCA, .014) - .0035, (-.21, .21, -.14, .14), h=.001, n=160), .0, .0008), cq - nq * .001, (0, -1, 0), uq, nq)); k.node("screen_cluster", cq + nq * .0004, size=[.326, .180], tilt=TQ)
    for s in (1, -1): a = np.linspace(0, 2 * np.pi, 72, endpoint=False); k.add("dash", "chrome_dark", sweep(cq + np.outer(s * .0955 + .0585 * np.sin(a), (0, 1., 0)) + np.outer(-.024 + .0585 * np.cos(a), uq) + nq * .004, .0022, 8, closed=True, caps=False))
    # ---------- tela, fileira de teclas e ar-condicionado
    XC = 1.888; k.add("dash", "gloss_black", rbox((XC - .001, 0, 1.1790), (.0040, .1200, .0790), .003)); k.node("screen_center", (XC + .0034, 0, 1.1790), size=[.224, .140], tilt=0.)
    def teclado(o, inc, pod, mods, fundo="gloss_black", esc=1.):
        c, s_ = np.cos(np.radians(inc)), np.sin(np.radians(inc)); P = Painel(pod, .003); P.esc = esc; P.fundo(fundo, .0005); P.monta(mods)
        for mt, m in P.em(o, (0, -1, 0), (-s_, 0, c), (c, 0, s_)).items(): k.add("dash", mt, m)
    fc = lambda z: np.array([float(face(np.array(0.), np.array(z))) + .0008, 0, z]); inc = -5.7; teclado(fc(1.0240), inc, [(-.128, .0130), (.128, .0130), (.126, -.0130), (-.126, -.0130)], [dict(tipo="grade", faixa=[0, 1], teclas=[["faixa", "dist", "descida", "alerta:vermelho", "ESC", "trava", "banco"]])], "dash_accent", 1.1)
    c, s_ = np.cos(np.radians(inc)), np.sin(np.radians(inc)); ez = np.array([c, 0, s_]); ey = np.array([-s_, 0, c]); cz = fc(.9500)
    teclado(cz, inc, [(-.136, .0440), (.136, .0440), (.130, -.0440), (-.130, -.0440)], [], "dash_accent"); visor = tecla(contorno(lambda p, q: np.maximum(np.abs(p) - .046, np.abs(q) - .0125), (-.05, .05, -.02, .02)), .0012); k.add("dash", "gloss_black", plano(visor, cz + ey * .0230, (0, -1, 0), ey, ez)); [k.add("dash", "icon", plano(simbolo(w, .0100), cz + ey * .0230 + ez * .0013 + np.array([0, u, 0]), (0, -1, 0), ey, ez)) for w, u in (("AUTO", .0), ("LO", .032), ("LO", -.032))]
    for u in (1, -1):
        g = lambda m: plano(m, cz + ez * .0006 + np.array([0, u * .0920, 0]) + ey * .002, (0, -1, 0), ey, ez); k.add("dash", "key", g(lathe([(1e-4, .0200), (.0195, .0200), (.0215, .0180), (.0225, 0)], 40, "z"))); k.add("dash", "chrome", g(lathe([(.0226, .001), (.0232, .0050), (.0262, .0045), (.0270, -.002)], 48, "z"))); k.add("dash", "icon", g(xform(rbox((0, 0, 0), (.0010, .0060, .0003), .0002, 1), (0, .0125, .0202))))
    teclado(cz - ey * .0180 + ez * .0010, inc, [(-.058, .0150), (.058, .0150), (.058, -.0150), (-.058, -.0150)], [dict(tipo="grade", faixa=[0, 1], teclas=[["AC", "rosto", "degelo", "vidro"], ["AUTO", "pes", "vento", "recircula"]])], "dash_accent", 1.05)
    # ---------- partida, luzes, porta-luvas
    L_ = lambda p: lathe(p, 40, "z"); yb, zp = DY - .170, 1.010; pb = np.array([float(face(np.array(yb), np.array(zp))), yb, zp]); k.node("start_button", pb); k.add("start_button", "key", assenta(L_([(1e-4, .0085), (.0125, .0085), (.0150, .006), (.0150, -.004)]), yb, zp)); k.add("start_button", "icon", assenta(simbolo("partida", .0100), yb, zp, .0088)); k.add("dash", "chrome", assenta(L_([(.0155, .001), (.0158, .0050), (.0190, .0045), (.0205, -.006)]), yb, zp))
    yl, zl = .672, 1.005; k.add("dash", "key", assenta(L_([(1e-4, .020), (.0170, .020), (.0195, .0175), (.0205, 0)]), yl, zl)); k.add("dash", "chrome", assenta(L_([(.0210, .001), (.0215, .0040), (.0250, .0035), (.0265, -.006)]), yl, zl)); k.add("dash", "icon", assenta(xform(rbox((0, 0, 0), (.0009, .0060, .0003), .0002, 1), (0, .010, 0)), yl, zl, .0203))
    pl_ = lambda a, b, h, r: tecla(contorno(lambda p, q: smax(np.abs(p) - a, np.abs(q) - b, r), (-a - .002, a + .002, -b - .002, b + .002), h=.0008, n=96), h, .0012); k.add("dash", "black", assenta(pl_(.055, .0135, .0008, .004), -.490, .970)); k.add("dash", "dash_accent", assenta(xform(pl_(.050, .0080, .0055, .003), (0, .0028, 0)), -.490, .970))
    both(k, "dash", "black", *[rbox((1.7920, u, .8580), (.002, .0170, .0022), .001, 1) for u in (.02, .06)])
    # ---------- console
    _zt = spline([(1.76, .852), (1.82, .838), (1.88, .803), (1.94, .772), (2.02, .757), (2.20, .742), (2.36, .736), (2.80, .735)]); ztop = lambda x: _zt(np.clip(x, 1.76, 2.80)); meia = lambda x: np.interp(x, [1.78, 1.95, 2.30, 2.72], [.148, .128, .112, .110]); COPOS = ((2.262, .034, .040), (2.350, .034, .040)); AP = (2.420, 2.730)
    def cons(x, y, z):
        a = np.abs(y); F = smax(smax(a - meia(x) + .08 * np.maximum(ztop(x) - .08 - z, 0), z - ztop(x), .014), np.maximum(1.76 - x, x - 2.700), .015); F = smax(F, .44 - z, .02)
        for xx, yy, r in COPOS: F = smax(F, -np.maximum(np.hypot(x - xx, y - yy) - r, .665 - z), .004)
        F = smax(F, -box(x, y, z, (1.872, 0, float(_zt(1.872)) + .012), (.046, .082, .030), .012), .006)      # bandeja de borracha à frente da alavanca
        F = F - .0085 * step01(.006, -.004, np.abs(a - meia(x) + .021) - .015) * step01(.02, .0, ztop(x) - z) * step01(1.80, 1.86, x) * step01(2.40, 2.34, x)      # almofadas de couro dos dois lados
        F = F + .0030 * np.exp(-((z - ztop(x) + .062) / .0026)**2) * (a > meia(x) - .03)      # emenda da lateral
        F = smax(F, -box(x, y, z, (2.290, -.056, .760), (.110, .018, .060), .012), .006); return smin(F, box(x, y, z, ((AP[0] + AP[1]) / 2, 0, .850), ((AP[1] - AP[0]) / 2, .098, .040), .022), .010)
    m = refine(mesh(cons, (1.74, -.17, .43), (2.76, .17, .90), .0046), cons, 13., .0014); m = cut(m, lambda x, y, z: np.maximum(.81 - z, 2.38 - x), cons); k.add("console", "leather", m[0]); alm, resto = cut(m[1], lambda x, y, z: np.maximum(np.maximum(np.abs(np.abs(y) - meia(x) + .021) - .0195, ztop(x) - .016 - z), np.maximum(1.835 - x, x - 2.375)), cons); k.add("console", "leather", alm); k.add("console", "dash_hard", resto); k.add("console", "rubber", rbox((1.872, 0, float(_zt(1.872)) - .0165), (.042, .078, .0016), .0012, 2)); k.add("console", "metal_dark", xform(lathe([(1e-4, .003), (.010, .003), (.0125, .0045), (.0135, 0)], 28, "x"), (1.8295, .040, float(_zt(1.872)) + .002))); k.add("console", "key", rbox((1.8285, -.035, float(_zt(1.872)) + .002), (.002, .022, .0055), .0015, 2))
    for s in (1, -1): xs = np.linspace(1.86, 2.35, 100); ys_ = meia(xs) - .034; k.add("console", "stitch_light", ponteado(np.c_[xs, s * ys_, bis(lambda z: cons(xs, ys_, z), ztop(xs) - .02, ztop(xs) + .03) + .0004], .0008, .0060)); k.add("console", "dash_hard", rbox((2.56, 0, .775), (.120, .090, .045), .015))
    for s in (1, -1): xs = np.linspace(AP[0] + .03, AP[1] - .03, 50); k.add("console", "stitch_light", ponteado(np.c_[xs, np.full(50, s * .076), bis(lambda z: cons(xs, np.full(50, s * .076), z), np.full(50, .85), np.full(50, .95)) + .0004], .0009))
    placa = lambda P, h: tecla(P if (P[:, 0] * np.roll(P[:, 1], -1) - np.roll(P[:, 0], -1) * P[:, 1]).sum() > 0 else P[::-1], h, .0016); G = curve(np.array([(1.945, .060), (1.965, .084), (2.12, .084), (2.185, .074), (2.200, .0), (2.185, -.074), (2.12, -.084), (1.965, -.084), (1.945, -.060), (1.940, .0), (1.945, .060)]), 6)[:-1]
    gm = placa(G, .0035); gm.v[:, 2] += ztop(gm.v[:, 0]); k.add("console", "gloss_black", gm); k.add("console", "chrome", sweep(np.c_[G, ztop(G[:, 0]) + .0012], .0020, 8, closed=True, caps=False)); sx, sy = 2.085, -.004; sz = float(ztop(sx)) + .004; k.node("shifter", (sx, sy, sz))
    g_ = np.radians(18); e1, e2 = (-np.sin(g_), -np.cos(g_), 0), (-np.cos(g_), np.sin(g_), .07)      # letras em pé para quem dirige, viradas um pouco para ele
    for i, l in enumerate("PRNDS"):      # brancas; a da marcha engatada acende por cima (nós sel_*)
        xx = 1.985 + i * .0245; poe = lambda m, h: plano(m, (xx, .0640, float(ztop(xx)) + .0042 + h), e1, e2, (.07, 0, 1)); k.add("console", "icon", poe(simbolo(l, .0105), 0)); k.node("sel_" + l.lower(), (xx, .0640, float(ztop(xx)))); k.add("sel_" + l.lower(), "icon_red", poe(xform(simbolo(l, .0105), scale=(1.12, 1.12, 1.)), .0005), poe(xform(rbox((0, 0, 0), (.0009, .0060, .0004), .0003, 1), (.0098, 0, 0)), .0002))
    manopla(k, sx, sy, sz)
    hx, hy, hz = 2.385, -.056, .748; k.node("handbrake", (hx, hy, hz)); pt = curve([(hx, hy, hz), (hx - .060, hy, hz + .012), (hx - .130, hy, hz + .026), (hx - .205, hy, hz + .034)], 8); k.add("handbrake", "leather", sweep(pt[8:], np.interp(np.arange(len(pt) - 8), [0, 5, len(pt) - 9], [.0095, .0145, .0132]), 18, up=(0, 1, 0))); k.add("handbrake", "chrome", xform(lathe([(.0134, -.004), (.0140, .0), (.0112, .004)], 28, "x"), pt[-1]), xform(rbox((-.010, 0, 0), (.010, .0058, .0058), .0045, 4), pt[-1])); k.add("handbrake", "metal_dark", sweep(pt[:10], .008, 10))
    for xx, yy, r in COPOS: k.add("console", "chrome", xform(lathe([(r, 0), (r + .0014, .0022), (r + .0046, .0003)], 48, "z"), (xx, yy, float(ztop(xx)) + .0002))); k.add("console", "rubber", xform(lathe([(1e-4, .0), (r - .002, .0)], 40, "z"), (xx, yy, .6665)))
    k.add("console", "gloss_black", rbox((2.703, 0, .640), (.006, .070, .050), .005)); [k.add("console", "dash_hard", rbox((2.709, 0, .620 + i * .013), (.003, .058, .0012), .0008, 1)) for i in range(5)]
    # ---------- volante (altura e recuo para o olho do motorista ver os dois mostradores inteiros entre o aro e o miolo), coluna, hastes, borboletas e pedais
    tilt = 25; piv = np.array([2.090, DY, 1.200]); poe_volante(k, volante, piv, tilt); a = lambda p: xform(xform(p, rot=("y", -tilt)), piv); co = lambda x, y, z: box(x, y, z, (0, 0, 0), (.115, .058, .048), .030); k.add("dash", "dash_hard", a(xform(mesh(co, (-.13, -.07, -.06), (.13, .07, .06), .0055), (-.180, 0, -.008))))
    for s in (1, -1):
        q = curve([(-.086, s * .040, .006), (-.082, s * .085, .012), (-.076, s * .135, .020), (-.070, s * .175, .028)], 7); k.add("dash", "dash_hard", a(sweep(q, np.interp(np.arange(len(q)), [0, 4, 13, len(q) - 1], [.0065, .0070, .0098, .0090]), 14, up=(1, 0, 0)))); k.add("dash", "dash_accent", a(sweep(q[13:15], .0104, 14, up=(1, 0, 0))))
        bo = lambda x, y, z, s=s: smax(polygon(s * y, z, [(.080, .012), (.118, .020), (.142, .044), (.150, .078), (.140, .082), (.116, .058), (.082, .046)], .005), np.abs(x + .042) - .0032, .002); k.add("steering", "gloss_black", a(mesh(bo, (-.055, -.16, .0), (-.03, .16, .095), .0026))); k.add("steering", "icon", a(plano(simbolo("+" if s < 0 else "-", .012), (-.0385, s * .131, .058), (0, -1, 0), (0, 0, 1), (1, 0, 0))))
    pedais(k)

def manopla(k, sx, sy, sz):
    """Alavanca automática: coifa de couro com pregas, colar cromado, punho alto de couro costurado com a frente achatada, tampa preta com filete e botão de trava."""
    H = .074; raio_ = lambda t: (.0500 - .0315 * t**.72, .0420 - .0235 * t**.72)
    def coifa(x, y, z):      # doze pregas iguais, espelhadas, que somem no aro e no colar
        t = np.clip((z - sz) / H, 0, 1); a, b = raio_(t); X_, Y_ = (x - sx + .008 * t) / a, (y - sy) / b; e = 2 + 4 * (1 - t); R = (np.abs(X_)**e + np.abs(Y_)**e)**(1 / e); th = np.arctan2(Y_, X_)
        return smax((R - 1) * np.minimum(a, b) - .0026 * np.sin(np.pi * t)**.7 * (np.abs(np.cos(6 * th))**.8 - .55), np.maximum(z - sz - H - .002, sz - .010 - z), .002)
    k.add("shifter", "leather", mesh(coifa, (sx - .070, sy - .055, sz - .014), (sx + .060, sy + .055, sz + H + .010), .0020))
    c_ = np.linspace(0, 2 * np.pi, 97)[:-1]; q_ = lambda e: (np.abs(np.cos(c_))**e + np.abs(np.sin(c_))**e)**(-1 / e); aro_ = lambda d: np.c_[sx + (.0500 + d) * q_(6) * np.cos(c_), sy + (.0420 + d) * q_(6) * np.sin(c_), np.full(96, sz + .0005)]; k.add("console", "gloss_black", sweep(aro_(.0035), 1, section=np.array([(-.0045, -.003), (.0045, -.003), (.0030, .0035), (-.0040, .0035)]), closed=True, caps=False, up=(0, 0, 1))); k.add("console", "chrome", sweep(aro_(.0082) + [0, 0, .0006], .0012, 8, closed=True, caps=False))
    for s in (1, -1):
        for sx_ in (1, -1):      # costura nas quatro quinas
            t = np.linspace(.10, .90, 30); a, b = raio_(t); th = np.arctan2(s * .8, sx_); rr = bis(lambda q: coifa(sx - .008 * t + sx_ * q * a, sy + s * q * b, sz + t * H), np.full(30, .2), np.full(30, 1.3)); k.add("shifter", "stitch_light", ponteado(np.c_[sx - .008 * t + sx_ * rr * a, sy + s * rr * b, sz + t * H], .0005, .0040))
    z0, z1 = sz + H + .004, sz + .196; ex = lambda u: sx - .008 - .006 * u + .016 * u * u; pa = lambda u: np.interp(u, [0, .18, .45, .75, 1], [.0178, .0186, .0196, .0216, .0226]); pb = lambda u: np.interp(u, [0, .18, .45, .75, 1], [.0178, .0190, .0208, .0246, .0264])
    def punho(x, y, z):
        u = np.clip((z - z0) / (z1 - z0), 0, 1); a, b = pa(u), pb(u); X_, Y_ = x - ex(u), y - sy; R = ((np.abs(X_) / a)**2.7 + (np.abs(Y_) / b)**2.7)**(1 / 2.7); F = (R - 1) * np.minimum(a, b)
        F = smax(F, X_ - a * .86, .004)                                                   # face achatada, virada para o motorista
        teto_ = z - z1 + 5.5 * (y - sy)**2 + 9 * (x - ex(1.) - .004)**2 - .25 * (x - ex(1.)); F = smax(F, np.maximum(teto_, z0 - z), .010); return F + .0010 * np.exp(-(Y_ / .0011)**2) * (X_ < 0)      # emenda do couro na frente
    P = refine(mesh(punho, (sx - .055, sy - .040, z0 - .006), (sx + .050, sy + .040, z1 + .012), .0021), punho, 10., .0006)
    uz = lambda z: (z - z0) / (z1 - z0); TA = [(-.1, .52), (.0085, .53), (.0145, .60), (.0185, .74), (.0200, .90), (.0200, 1.3), (-.1, 1.3)]; tampa = lambda x, y, z: np.maximum(polygon(np.abs(y - sy), uz(z) * .118, [(p, q * .118) for p, q in TA], .003), ex(1.) - .012 - x)
    t, P = cut(P, tampa, punho); k.add("shifter", "gloss_black", t); k.add("shifter", "leather", P)
    e = boundary(t); v = t.v[np.unique(e)]; c = v.mean(0); n = normals(punho, v); o = []; E = {}
    for i, j in e: E.setdefault(i, []).append(j); E.setdefault(j, []).append(i)
    i0 = e[0][0]; an, at = None, i0
    while True:
        o.append(at); nx = [q for q in E[at] if q != an]; an, at = at, nx[0] if nx else i0
        if at == i0 or len(o) > 5000: break
    L = t.v[o]; L = L[::max(1, len(L) // 110)]; L = (np.roll(L, 1, 0) + L * 2 + np.roll(L, -1, 0)) / 4; k.add("shifter", "chrome", sweep(L + normals(punho, L) * .0002, .0011, 8, closed=True, caps=False))
    k.add("shifter", "chrome", xform(lathe([(.0170, -.007), (.0205, -.0045), (.0210, 0), (.0205, .0045), (.0178, .007)], 40, "z"), (float(ex(0.)), sy, z0)))
    for s in (1, -1):      # pespunte dos dois lados do punho
        u = np.linspace(.10, .92, 60); zz = z0 + u * (z1 - z0); xx = ex(u) + .0035; yy = bis(lambda y: punho(xx, sy + s * y, zz), np.full(60, .002), np.full(60, .040)); k.add("shifter", "stitch_light", ponteado(np.c_[xx, sy + s * (yy + .0003), zz], .0006, .0046))
    u = .80; zz = z0 + u * (z1 - z0); xb = float(ex(u)) - .0085; yb = float(bis(lambda y: punho(np.array(xb), sy + y, np.array(zz)), np.array(.002), np.array(.040))); bt = lambda a, b, h, r: xform(rbox((0, 0, 0), (a, h, b), r, 4), (xb, sy + yb, zz)); k.add("shifter", "chrome", bt(.0068, .0125, .0016, .0015)); k.add("shifter", "gloss_black", bt(.0054, .0110, .0034, .0026))      # trava, no lado do motorista

def teto(k):
    _teto(k); k.parts[("structure", "rubber")] = k.parts[("structure", "rubber")][:-2]      # o cinto comum não assenta na coluna larga da picape
    dentro = lambda x, z, d: bis(lambda y: raw(x, y, z) + d, np.full(np.shape(z), .30), np.full(np.shape(z), 1.10)); zc = np.linspace(1.500, .640, 26); xc = np.interp(zc, [.64, 1.50], [2.700, 2.655]); yc = dentro(xc, zc, .096); both(k, "structure", "rubber", sweep(np.c_[xc, yc, zc], 1, section=np.array([(-.0008, -.0235), (.0008, -.0235), (.0008, .0235), (-.0008, .0235)]), up=(0, 1, 0)))
    yt = float(yc[0]); both(k, "structure", "dash_hard", rbox((2.655, yt + .004, 1.512), (.034, .009, .026), .008), rbox((2.700, float(yc[-1]) + .004, .625), (.036, .012, .028), .008)); both(k, "structure", "chrome", sweep([(2.630, yt - .003, 1.500), (2.680, yt - .003, 1.500)], .0030, 8))
    N = 34; zz = np.linspace(1.312, 1.725, N); fr = lambda y: bis(lambda x: -raw(x, y, zz), np.full(N, 1.05), np.full(N, 2.6)); xb = np.interp(zz, *B.COLUNA_A) + .004; lado = bis(lambda y: raw(xb, y, zz), np.full(N, .3), np.full(N, 1.1)); ys = bis(lambda y: B.pillar(fr(y), y, zz), np.full(N, .40), lado - .004) - .003      # coluna do para-brisa, peça única do vidro ao batente
    p = np.c_[fr(ys), ys, zz]; n = normals(raw, p); q = np.c_[xb, lado, zz]; m = normals(raw, q); a, b = p - n * .079, q - m * .079
    meio = (a + b) / 2 - (n + m) * .004; C = [p - n * .010, p - n * .045, a, a * .55 + meio * .45, meio, b * .55 + meio * .45, b, q - m * .040]; S = np.stack(C, 1); G = np.stack([curve(s, 4) for s in S], 0); w = G.shape[1]; f = np.array([t for i in range(N - 1) for j in range(w - 1) for t in ([i * w + j, i * w + j + 1, (i + 1) * w + j + 1], [i * w + j, (i + 1) * w + j + 1, (i + 1) * w + j])])
    c = autonormal(G.reshape(-1, 3), f, 60); d = np.cross(c.v[c.f[:, 1]] - c.v[c.f[:, 0]], c.v[c.f[:, 2]] - c.v[c.f[:, 0]]); perto = np.abs(c.v[c.f].mean(1)[:, None] - meio[None, ::4]).sum(2).min(1) < .02; c = reverse(c) if (d[perto] @ (n + m).mean(0)).mean() > 0 else c; both(k, "structure", "headliner", c)
