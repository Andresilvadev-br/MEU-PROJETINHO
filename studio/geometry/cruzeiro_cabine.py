"""Chevrolê Cruzeiro Premier — painel em duas cores com capa de couro costurada, coluna central inclinada em forma de escudo (tela, difusores de pé e
comandos de ar), quadro de ponteiros sob uma aba, volante de três raios, console preto brilhante com freio de mão de alavanca e bancos marrons."""
import comandos as _cm
from cabine_comum import *
from cabine_comum import teto as _teto
from cruzeiro_bancos import frente, traseiro, ponteado
_ar = _cm._arc                                             # desenhos dos comandos de ar, que os outros carros não têm
_cm.SIMB.update(dict(casa=[[(-.38, .02), (0, .36), (.38, .02)], [(-.26, .10), (-.26, -.32), (.26, -.32), (.26, .10)]], alerta=[[(-.40, -.32), (.40, -.32), (0, .38), (-.40, -.32)], [(-.17, -.18), (.17, -.18), (0, .13), (-.17, -.18)]],
    rosto=[_ar((-.10, .26), .10, 0, 360, 12), [(-.10, .14), (-.10, -.20), (.18, -.20), (.18, -.40)], [(.42, .08), (.12, .08)], [(.22, .18), (.12, .08), (.22, -.02)]], pes=[_ar((-.10, .26), .10, 0, 360, 12), [(-.10, .14), (-.10, -.20), (.18, -.20), (.18, -.40)], [(.36, .10), (.36, -.30)], [(.26, -.20), (.36, -.30), (.46, -.20)]],
    vento=[_ar((0, 0), .08, 0, 360, 10)] + [_ar((.21 * np.cos(t), .21 * np.sin(t)), .17, np.degrees(t) - 60, np.degrees(t) + 130, 8) for t in np.radians([30, 150, 270])], degelo=[[(-.42, -.30), (-.32, .26), (.32, .26), (.42, -.30), (-.42, -.30)]] + [[(u, -.20), (u - .05, -.06), (u + .05, .04), (u, .16)] for u in (-.18, 0, .18)],
    recircula=[[(-.42, -.24), (-.42, .02), (-.20, .26), (.24, .26), (.42, -.24), (-.42, -.24)], [(-.12, .08), (.12, .08), (.16, -.08), (-.10, -.08)], [(-.02, 0), (-.10, -.08), (-.02, -.16)]], tracao=[[(-.30, -.10), (-.22, .20), (.22, .20), (.30, -.10), (-.30, -.10)], [(-.24, -.36), (-.12, -.28), (-.24, -.20)], [(.24, -.36), (.12, -.28), (.24, -.20)]], tomada=[_ar((0, .05), .28, 0, 360, 16), [(-.10, .05), (-.10, -.36)], [(.10, .05), (.10, -.36)]]))
C0, INCL = np.array([1.584, 0, .944]), np.radians(17.5); EN, EV = np.array([np.cos(INCL), 0, np.sin(INCL)]), np.array([np.sin(INCL), 0, -np.cos(INCL)])      # plano da coluna central: normal para o motorista e sentido de descida
def pl(y, v, h=0.):
    y, v, h = np.broadcast_arrays(*[np.asarray(q, float) for q in (y, v, h)]); return C0 + v[..., None] * EV + h[..., None] * EN + y[..., None] * np.array([0, 1., 0])
def teclado(k, no, o, ex, ey, ez, pod, modulos, fundo="gloss_black", esc=1., r=.003):
    P = Painel(pod, r); P.esc = esc; P.fundo(fundo, .0005); P.monta(modulos)
    for mt, m in P.em(o, ex, ey, ez).items(): k.add(no, mt, m)

def volante(sport):
    """Três raios: almofada em escudo largo, raios laterais com moldura cromada que desce em "V" até o raio de baixo."""
    k = {}; R = .185; t = np.linspace(0, 2 * np.pi, 145)[:-1]; y, z = R * np.sin(t), R * np.cos(t); z = np.where((z < -.158) & bool(sport), -.158 - (-.158 - z) * .25, z); path = np.c_[np.zeros(144), y, z]; pega = np.exp(-((np.abs(t - np.pi) - np.radians(112)) / .30)**2) + np.exp(-((np.abs(t - np.pi) - np.radians(68)) / .20)**2) * .5
    sec = np.array([(np.cos(a) * 1.0, np.sin(a) * 1.10) for a in np.linspace(0, 2 * np.pi, 19)[:-1]]); k["dash_soft"] = sweep(path, .0158 + .0022 * pega, 18, section=sec, closed=True, caps=False, up=(1, 0, 0))
    k["black"] = merge(*[sweep(path[[i - 1, i]] + (path[[i]] - path[[i - 1]]) * [[.25], [-.25]], (.0158 + .0022 * pega[i]) + .0004, 18, section=sec, up=(1, 0, 0)) for i in (24, 120, 60, 84)])
    PD = redonda([(-.001, .054), (.040, .053), (.066, .047), (.078, .032), (.079, .010), (.070, -.018), (.056, -.050), (.040, -.084), (.026, -.101), (-.001, -.106)]); pad = lambda x, y, z: smax(polygon(y, z, PD, .006), np.abs(x + .014 + 1.6 * y * y + 1.0 * (z + .02)**2) - .034, .016) + .0011 * np.exp(-(polygon(y, z, PD * .80 + [0, -.004], .006) / .0028)**2) * (x > 0)
    braco = lambda x, y, z: smax(polygon(np.abs(y), z, [(.050, .034), (.100, .030), (.178, .016), (.180, -.020), (.150, -.030), (.100, -.046), (.050, -.060)], .004), np.abs(x + .024 - .10 * np.maximum(np.abs(y) - .10, 0)) - .011, .006)
    perna = lambda x, y, z: smax(polygon(np.abs(y), z, [(-.001, -.06), (.060, -.056), (.046, -.100), (.038, -.140), (.040, -.176), (-.001, -.176)], .003), np.abs(x + .024) - .009 + .003 * step01(.024, .0, np.abs(y)) * step01(-.11, -.13, z), .006)
    k["dash_hard"] = merge(mesh(pad, (-.075, -.10, -.125), (.035, .10, .075), .0026), mesh(braco, (-.05, -.20, -.075), (.012, .20, .05), .0028)); k["black"] = merge(k["black"], mesh(perna, (-.05, -.075, -.19), (.004, .075, -.03), .0026)); cr = []; X0 = -.0112
    sup = lambda yy, zz: bis(lambda x: np.minimum(np.minimum(pad(x, yy, zz), braco(x, yy, zz)), perna(x, yy, zz)), np.full(len(yy), -.030), np.full(len(yy), .035))
    for s in (1, -1):
        o = curve([(.0795, .0300), (.112, .0275), (.146, .0185), (.1615, .0080), (.1600, -.0100), (.1400, -.0235), (.1080, -.0385), (.0740, -.0480)], 6); cr.append(sweep(np.c_[X0 + .10 * np.maximum(o[:, 0] - .10, 0) - .0005, s * o[:, 0], o[:, 1]], .0032, 8))
        o = curve([(.0740, -.0480), (.0640, -.0640), (.0530, -.0880), (.0400, -.1080), (.0250, -.1150), (-.001, -.1165)], 6); cr.append(sweep(np.c_[np.full(len(o), X0 - .001), s * o[:, 0], o[:, 1]], 1, section=np.array([(-.004, -.0050), (.003, -.0050), (.0048, 0), (.003, .0050), (-.004, .0050)])))
    k["chrome"] = merge(*cr); comandos(k, [(.0835, .0245), (.111, .0225), (.143, .0140), (.1555, .0050), (.1545, -.0070), (.1370, -.0185), (.1060, -.0330), (.0800, -.0420)], x=-.0128)
    P = np.array([(.034, 0), (.021, .0125), (-.021, .0125), (-.034, 0), (-.021, -.0125), (.021, -.0125)]); q = np.concatenate([np.linspace(P[i], P[(i + 1) % 6], 7)[:-1] for i in range(6)]); q[:, 1] -= .016; xe = sup(q[:, 0], q[:, 1]) + .0006
    ch = np.c_[-q[::-1, 0], q[::-1, 1] + .016]; pn = lambda m, h: plano(m, (float(xe.max()) + h, 0, -.016), (0, -1, 0), (0, 0, 1), (1, 0, 0)); import emblema as EMB; e_ = EMB.pecas("chevrolet", (float(xe.max()) + .0012, 0, -.016), (1., 0, 0), .0340, .005); k["emblem_gold"] = e_["emblem_gold"]; k["gloss_black"] = merge(*([k["gloss_black"]] if "gloss_black" in k else []), e_["gloss_black"])
    u = np.radians(np.linspace(196, 236, 40)); st = [ponteado(np.c_[np.full(40, .0) - .0165, s * (R - .0045) * np.sin(u), (R - .0045) * np.cos(u)], .0009, .0065) for s in (1, -1)]; k["stitch_light"] = merge(*st)
    if sport: k["red_part"] = sweep(path[[142, 143, 0, 1, 2]], .0158 * 1.1 + .0006, 18, up=(1, 0, 0))
    return k

def tabela(P, r, a0, a1, b0, b1, h=.002):
    """Distância a um contorno, calculada uma vez numa grade e lida por spline: contorno de muitos pontos fica tão rápido quanto um retângulo."""
    from scipy.ndimage import map_coordinates, spline_filter
    A, B_ = np.meshgrid(np.arange(a0, a1 + h, h), np.arange(b0, b1 + h, h), indexing="ij"); G = spline_filter(polygon(A, B_, P, r).astype(np.float64), 3)
    def f(a, b): a, b = np.broadcast_arrays(np.asarray(a, float), np.asarray(b, float)); return map_coordinates(G, [((a - a0) / h).ravel(), ((b - b0) / h).ravel()], order=3, mode="nearest", prefilter=False).reshape(a.shape)
    return f
def quadro(k, pts, r=.004, mat="trim_silver", no="dash"): k.add(no, mat, sweep(np.asarray(pts, float), r, 8, closed=True, caps=False))

def painel(k):
    # ---------- bancos deste carro no lugar dos genéricos
    for s, yy in (("l", DY), ("r", -DY)):
        for c in [c for c in k.parts if c[0] == "seat_f" + s]: del k.parts[c]
        for mt, m in frente().items(): k.add("seat_f" + s, mt, xform(m if yy > 0 else flip_y(m), (X(2.10), yy, Z(.575) + .012)))
    for c in [c for c in k.parts if c[0] == "seat_rear"]: del k.parts[c]
    for mt, m in traseiro().items(): k.add("seat_rear", mt, xform(m, (X(3.0) - 3.0, 0, Z(.655) - .655)))
    # ---------- corpo do painel
    W = .752; wrap = lambda y: .085 * (np.abs(y) / .74)**2.3; d_ = lambda y: np.abs(y - DY)
    prof = [(1.02, .930), (1.12, .962), (1.26, .982), (1.42, .982), (1.52, .966), (1.572, .938), (1.594, .900), (1.597, .850), (1.586, .800), (1.566, .764), (1.548, .744), (1.548, .728), (1.572, .716), (1.590, .700), (1.594, .630), (1.578, .590), (1.52, .568), (1.02, .568)]
    def liso(p, n=3):      # arredonda as quinas do perfil para a capa não ficar facetada
        p = np.asarray(p, float)
        for _ in range(n): q = np.roll(p, -1, 0); p = np.stack([p * .75 + q * .25, p * .25 + q * .75], 1).reshape(-1, 2)
        return p
    PROF = tabela(liso(prof), .010, .98, 1.82, .53, 1.09)
    ABA = tabela(liso([(1.24, .90), (1.32, .985), (1.43, 1.022), (1.53, 1.036), (1.598, 1.032), (1.612, 1.020), (1.606, .980), (1.600, .88), (1.592, .81), (1.24, .80)]), .010, .98, 1.82, .53, 1.18)
    BOCA = [(-.2, .8180), (.120, .8180), (.158, .8290), (.176, .8580), (.176, .9000), (.160, .9420), (.128, .9730), (.080, .9930), (.040, 1.0000), (-.2, 1.0010)]; boca = lambda y, z: polygon(d_(y), z, BOCA, .012)
    TQ = 15.; xq = lambda z: 1.538 - (z - .905) * np.tan(np.radians(TQ))      # fundo do quadro, deitado para o motorista
    ESC = [(-.2, -.016), (.090, -.016), (.112, -.012), (.132, .000), (.158, .028), (.168, .060), (.164, .104), (.146, .150), (.126, .186), (.128, .214), (.122, .240), (.100, .262), (.070, .276), (-.2, .280)]
    VENT = [(.1140, .0060), (.1300, .0150), (.1500, .0380), (.1580, .0640), (.1545, .1020), (.1400, .1420), (.1200, .1760), (.1135, .1740)]; VE = [(.578, .8880), (.660, .8910), (.704, .8740), (.710, .8610), (.696, .8480), (.600, .8190), (.581, .8240)]
    face_ = lambda y: -.34 * np.maximum(np.abs(y) - .108, 0)**1.25
    EC = tabela(liso(ESC, 2), .012, 0, .80, -.15, .50); BC = tabela(liso(BOCA, 2), .012, 0, .80, .53, 1.09); boca = lambda y, z: BC(d_(y), z); VC_ = tabela(VE, .004, 0, .80, .53, 1.09)
    def escudo(x, y, z): v = (x - C0[0]) * EV[0] + (z - C0[2]) * EV[2]; h = (x - C0[0]) * EN[0] + (z - C0[2]) * EN[2]; return v, h
    zb = lambda y: np.interp(np.abs(y), [.13, .22, .40, .60, .75], [.752, .768, .784, .794, .800])                       # onde a capa marrom acaba embaixo
    def marrom(x, y, z):      # < 0 na capa de couro: aba do quadro, ponta esquerda e lado do passageiro
        X_ = x + wrap(y); return np.maximum(np.maximum(np.where(X_ > 1.50, .013 - boca(y, z), -1.), .165 - np.maximum(d_(y), (z - .820) * 9)), np.maximum(np.maximum(1.330 + .05 * step01(.34, .17, np.abs(y)) - X_, zb(y) - z), np.where(X_ > 1.42, .158, .158 + .10 * (1.42 - X_)) - np.abs(y)))
    def dash(x, y, z):
        X_ = x + wrap(y); F = PROF(X_, z); F = smax(F, np.abs(y) - W, .025); D = d_(y)
        F = smin(F, smax(D - .212, ABA(X_, np.minimum(z + .066 * (D / .205)**2.6, 1.17)), .030), .035)
        F = smin(F, smax(D - .150, polygon(X_, z, [(1.46, .60), (1.600, .650), (1.612, .760), (1.50, .80)]), .03), .03)
        F = smin(F, smax(np.abs(y) - .150, polygon(X_, z, [(1.05, .90), (1.05, .968), (1.30, .990), (1.46, .990), (1.566, .976), (1.583, .964), (1.57, .90)], .008), .030), .012)      # língua preta do meio, por cima da tela
        v, h = escudo(x, y, z); a_ = np.abs(y); F = smin(F, smax(smax(h + .016 + .36 * np.maximum(a_ - .158, 0), a_ - .275, .02), smax(np.maximum(.004 - v, -.14 - h), v - .175, .03), .02), .014)      # o couro sobe até a moldura da coluna
        s = np.minimum(np.abs(marrom(x, y, z)), 9.); F = F + .0040 * np.exp(-(s / .0045)**2)                                   # fresta em volta da capa
        F = smax(F, -smax(boca(y, z), xq(z) - x, .004), .006)
        F = smax(F, -smax(VC_(np.abs(y), z), 1.525 - X_, .005), .003)
        g = np.maximum(np.abs(y + .425) - .238 + .10 * (z - .66), np.abs(z - .656) - .062); return F + .0065 * np.exp(-(g / .0048)**2) * (X_ > 1.47)
    m = refine(mesh(dash, (1.00, -.785, .545), (1.70, .785, 1.060), .0042), dash, 13., .0012)
    # a coluna é uma peça à parte, encaixada num rasgo do painel com fresta de 1,5 mm
    def coluna_(x, y, z): v, h = escudo(x, y, z); E = smax(EC(np.abs(y), v), np.maximum(h - face_(y), -.062 - h), .0035); return smax(E, -smax(polygon(np.abs(y), v, VENT, .003), -.046 - h, .0025), .0025)
    _, m = cut(m, lambda x, y, z: (lambda v, h: np.maximum(EC(np.abs(y), v) - .0015, -.055 - h))(*escudo(x, y, z)), dash); glo = mesh(coluna_, (1.49, 0, .640), (1.72, .185, .985), .0034, half=True)
    vb, glo = cut(glo, lambda x, y, z: (lambda v, h: np.maximum(polygon(np.abs(y), v, VENT, .003) + .0008, h - face_(y) + .003))(*escudo(x, y, z)), coluna_); lat, glo = cut(glo, lambda x, y, z: (lambda v, h: h - face_(y) + .0060)(*escudo(x, y, z)), coluna_); glo, vb = mirror(glo), mirror(merge(vb, lat))
    fundo, m = cut(m, lambda x, y, z: np.minimum(np.maximum(boca(y, z) + .002, x + wrap(y) - 1.604), np.maximum(VC_(np.abs(y), z) + .001, PROF(x + wrap(y), z) + .0040)), dash); mar, m = cut(m, marrom, dash); cima, baixo = cut(m, lambda x, y, z: .800 - z, dash)
    for mt, q in (("gloss_black", glo), ("black", merge(fundo, vb)), ("leather", mar), ("dash_soft", cima), ("dash_hard", baixo)): k.add("dash", mt, q)
    face = lambda y, z, off=0.: bis(lambda x: dash(x, y, z), np.full(np.broadcast(y, z).shape, 1.20), np.full(np.broadcast(y, z).shape, 1.72)) + off
    alto = lambda x, y, off=0.: bis(lambda z: dash(x, y, z), np.full(np.broadcast(x, y).shape, .90), np.full(np.broadcast(x, y).shape, 1.07)) + off
    pele = lambda y, z, off=0.: bis(lambda x: PROF(x + wrap(y), z), np.full(np.broadcast(y, z).shape, 1.20), np.full(np.broadcast(y, z).shape, 1.72)) + off      # a face sem os nichos
    def assenta(m, y, z, h=0.):      # peça de eixo z local encostada na superfície, virada como ela
        p = np.array([float(face(np.array(y), np.array(z))), y, z]); n = normals(dash, p[None])[0]; e1 = np.array([0, -1., 0]); e1 -= n * (e1 @ n); e1 /= np.linalg.norm(e1); e2 = np.array([0, 0, 1.]); e2 -= n * (e2 @ n) + e1 * (e2 @ e1); e2 /= np.linalg.norm(e2); return plano(m, p + n * h, e1, e2, n)
    # costura dupla que atravessa a capa dos dois lados, e a da aba
    for lado, a, b in ((-1, .182, .728), (1, .600, .728)):
        y = np.linspace(a, b, 90); z0 = np.interp(y, [.18, .30, .45, .62, .73], [.842, .872, .896, .912, .918])
        for dz in (0, .0055): k.add("dash", "stitch_light", ponteado(np.c_[face(lado * y, z0 + dz, .0004), lado * y, z0 + dz], .0009))
        k.add("dash", "black", sweep(np.c_[face(lado * y, z0 + .00275, -.0006), lado * y, z0 + .00275], .0011, 5))
    y = np.linspace(DY - .165, DY + .165, 90)
    for dx in (0, .0055): x = 1.500 - wrap(y) + dx; k.add("dash", "stitch_light", ponteado(np.c_[x, y, alto(x, y, .0004)], .0009))
    # ---------- difusores das pontas: moldura cromada, aletas e tecla; saídas do vidro nos cantos e no alto
    for s in (1, -1):
        q = np.array(VE); c = q.mean(0); q = curve(np.r_[q, q[:1]], 4)[:-1]; q = c + (q - c) * 1.035; quadro(k, np.c_[pele(q[:, 0], q[:, 1], .0006), s * q[:, 0], q[:, 1]], .0036, "chrome")
        for zz in np.linspace(.832, .880, 5):
            g = np.linspace(.560, .720, 400); g = g[polygon(g, np.full(400, zz), VE, .004) < -.002]; q = np.linspace(g[0], g[-1], 12); k.add("dash", "dash_hard", sweep(np.c_[1.574 - wrap(q), s * q, np.full(12, zz)], 1, section=np.array([(-.0014, -.012), (.0014, -.012), (.0014, .012), (-.0014, .012)])[:, ::-1], up=(0, 0, 1)))
        k.add("dash", "key", rbox((1.588 - wrap(.635), s * .635, .858), (.005, .016, .0040), .002, 2)); k.add("dash", "black", rbox((1.588 - wrap(.694), s * .694, .8665), (.0035, .0085, .0032), .0012, 2))
        for i in range(7): xx = 1.462 - wrap(.660) + (i - 3) * .0085; w = .020 * np.sqrt(1 - ((i - 3) / 4.1)**2) + .004; yy = np.linspace(.655 - w, .655 + w, 6); k.add("dash", "black", sweep(np.c_[np.full(6, xx), s * yy, alto(np.full(6, xx), s * yy, .0002)], 1, section=np.array([(-.0022, -.0006), (.0022, -.0006), (.0022, .0008), (-.0022, .0008)]), up=(0, 0, 1)))
    yy = np.linspace(-.55, .55, 90); xx = 1.115 - .55 * wrap(yy); k.add("dash", "black", sweep(np.c_[xx, yy, alto(xx, yy, .0006)], 1, section=np.array([(-.013, -.002), (.013, -.002), (.012, .0014), (-.012, .0014)]), up=(0, 0, 1)))
    [k.add("dash", "dash_hard", rbox((float(xx[i]), float(yy[i]), float(alto(xx[i:i + 1], yy[i:i + 1])[0]) + .0018), (.011, .0012, .0012), .0006, 1)) for i in range(3, 88, 4)]
    a = np.linspace(0, 2 * np.pi, 41)[:-1]; xs, ys = 1.270 + .040 * np.cos(a), .098 * np.sin(a) * (1 - .10 * np.cos(a)); quadro(k, np.c_[xs, ys, alto(xs, ys, .0002)], .0014, "dash_hard"); xs = np.array([1.225]); k.add("dash", "black", xform(lathe([(1e-4, .0075), (.006, .0065), (.0085, .003), (.0095, -.002)], 24, "z"), (1.225, 0, float(alto(xs, xs * 0)[0]))))      # alto-falante central e sensor de sol
    # ---------- quadro de instrumentos: placa única, aros cromados em volta dos ponteiros e lente
    t = np.radians(TQ); nq, uq = np.array([np.cos(t), 0, np.sin(t)]), np.array([-np.sin(t), 0, np.cos(t)]); cq = np.array([xq(.905), DY, .905]) + nq * .0030; k.add("dash", "black", plano(tecla(contorno(lambda p, q: polygon(np.abs(p), .905 + q * np.cos(t), BOCA, .012) - .0035, (-.20, .20, -.10, .11), h=.001, n=160), .0, .0008), cq - nq * .001, (0, -1, 0), uq, nq)); k.node("screen_cluster", cq + nq * .0004, size=[.352, .176], tilt=TQ)
    na = lambda y_, u, h=0.: cq + np.asarray(y_)[..., None] * np.array([0, 1., 0]) + np.asarray(u)[..., None] * uq + h * nq
    for s in (1, -1):
        a = np.radians(np.linspace(-62, 205, 90)); p = na(s * (.108 + .0660 * np.cos(np.pi - a) * -1), -.0160 + .0660 * np.sin(a), .0045); k.add("dash", "chrome", sweep(p, np.interp(np.arange(90), [0, 10, 78, 89], [.0008, .0024, .0024, .0008]), 8)); k.add("dash", "black", sweep(na(s * (.108 + .0695 * np.cos(np.pi - a) * -1), -.0160 + .0695 * np.sin(a), .0030), .0036, 6))
    yb = np.linspace(-.150, .150, 60); zc = .8255 + .010 * step01(.110, .155, np.abs(yb)); k.add("dash", "chrome", sweep(np.c_[xq(zc) + .030, DY + yb, zc], .0020, 8))
    # ---------- coluna central
    fr = lambda P, r, mat, h=.0, fechado=True: k.add("dash", mat, sweep(pl(P[:, 0], P[:, 1], face_(P[:, 0]) + h), r, 8, closed=fechado, caps=not fechado))
    k.add("dash", "gloss_black", oriented_box(pl(0, .0650, .0010), EN, (0, 0, 1), (.0035, .1035, .0670), .0030)); cs = pl(0, .0635, .0048); k.node("screen_center", cs, size=[.184, .108], tilt=float(np.degrees(INCL)))
    q = np.array([(-.1035, .1310), (-.0900, .1345), (.0900, .1345), (.1035, .1310)]); q = np.c_[np.linspace(-.1035, .1035, 40), .1340 - .0030 * np.abs(np.linspace(-1, 1, 40))**6]; k.add("dash", "chrome", sweep(pl(q[:, 0], q[:, 1], .0040), .0020, 8)); q = np.array([(-.1035, .0000), (-.1035, .1310)])
    for s in (1, -1):
        V = curve(np.r_[VENT, VENT[:1]], 5)[:-1]; c = np.array(VENT).mean(0); V = c + (V - c) * [1.02, 1.01]; quadro(k, pl(s * V[:, 0], V[:, 1], face_(V[:, 0]) + .0006), .0022, "black")
        o = curve([(.1100, -.0100), (.1300, .0020), (.1550, .0290), (.1645, .0600), (.1605, .1030), (.1440, .1470), (.1240, .1810), (.1120, .1880)], 7); w = np.interp(np.arange(len(o)), [0, 6, len(o) - 7, len(o) - 1], [.0012, .0045, .0045, .0012]); k.add("dash", "chrome", sweep(pl(s * o[:, 0], o[:, 1], face_(o[:, 0]) + .0008), w, 10))
        for yy in (.1215, .1300, .1385, .1470): g = np.linspace(0, .18, 300); g = g[polygon(np.full(300, yy), g, VENT, .003) < -.0015]; q = np.linspace(g[0], g[-1], 14); k.add("dash", "dash_hard", sweep(pl(s * np.full(14, yy), q, face_(yy) - .012), 1, section=np.array([(-.0013, -.010), (.0013, -.010), (.0013, .010), (-.0013, .010)])[:, ::-1], up=(0, 1, 0)))
        k.add("dash", "key", oriented_box(pl(s * .1342, .0860, face_(.134) + .0005), EN, (0, 0, 1), (.0040, .0050, .0200), .002)); k.add("dash", "key", oriented_box(pl(s * .1235, .1815, face_(.1235) + .0014), EN, (0, 0, 1), (.0020, .0075, .0030), .0012))
    ex, ey = np.array([0, -1., 0]), -EV
    teclado(k, "dash", pl(0, .1585, .0016), ex, ey, EN, [(-.094, .0105), (.094, .0105), (.090, -.0060), (.070, -.0115), (-.070, -.0115), (-.090, -.0060)], [dict(tipo="grade", faixa=[0, .40], teclas=[["casa", "ant"]]), dict(tipo="grade", faixa=[.60, 1], teclas=[["prox", "SAIR"]])], esc=.95)
    q = np.c_[np.linspace(-.094, .094, 60), .1700 - .0045 * np.abs(np.linspace(-1, 1, 60))**3 + .0070 * np.exp(-(np.linspace(-.094, .094, 60) / .016)**2)]; k.add("dash", "chrome", sweep(pl(q[:, 0], q[:, 1] + .0010, .0030), .0017, 8))
    def giro(y, v, r, alt, aro="chrome", tampa="gloss_black"):
        g = lambda m: plano(m, pl(y, v, .0010), ex, ey, EN); k.add("dash", tampa, g(lathe([(1e-4, alt), (r * .74, alt), (r * .78, alt - .0010)], 40, "z"))); k.add("dash", aro, g(lathe([(r * .77, alt - .0004), (r * .82, alt + .0006), (r * .97, alt - .0010), (r, alt - .0050)], 40, "z"))); k.add("dash", "key", g(lathe([(r * .985, alt - .004), (r * .985, 0), (r * 1.12, 0), (r * 1.14, -.004)], 40, "z")))
    giro(0, .1585, .0135, .0130); k.add("dash", "icon", plano(simbolo("partida", .0100), pl(0, .1585, .01425), ex, ey, EN))
    teclado(k, "dash", pl(0, .1985, .0016), ex, ey, EN, [(-.039, .0085), (.039, .0085), (.032, -.0085), (-.032, -.0085)], [dict(tipo="grade", faixa=[0, 1], teclas=[["alerta:vermelho"]])], esc=1.35)
    for s, nome in ((1, "vento"), (-1, "")):
        giro(s * .0910, .2235, .0185, .0170); k.add("dash", "icon", plano(simbolo(nome, .0110), pl(s * .0910, .2235, .01825), ex, ey, EN)) if nome else k.add("dash", "icon", plano(simbolo("LO", .0070), pl(s * .0910, .2235, .01825), ex, ey, EN))
    teclado(k, "dash", pl(0, .2350, .0016), ex, ey, EN, [(-.066, .0165), (.066, .0165), (.056, -.0125), (.044, -.0175), (-.044, -.0175), (-.056, -.0125)], [dict(tipo="grade", faixa=[0, 1], teclas=[["AUTO", "rosto", "degelo", "recircula"], ["AC", "pes", "vidro", "trava"]])], esc=.95)
    q = curve([(-.0705, .2170), (-.0600, .2480), (-.0460, .2550), (.0460, .2550), (.0600, .2480), (.0705, .2170)], 8); k.add("dash", "chrome", sweep(pl(q[:, 0], q[:, 1], .0022), .0015, 8))
    # ---------- lado do motorista: partida, comando dos faróis e tampa dos fusíveis
    yb, zp = DY - .178, .795; pb = np.array([float(face(np.array(yb), np.array(zp))), yb, zp]); k.node("start_button", pb); L_ = lambda p: lathe(p, 40, "z")
    k.add("start_button", "key", assenta(L_([(1e-4, .0085), (.0125, .0085), (.0150, .006), (.0150, -.004)]), yb, zp)); k.add("start_button", "icon", assenta(simbolo("partida", .0100), yb, zp, .0088)); k.add("dash", "chrome", assenta(L_([(.0155, .001), (.0158, .0050), (.0190, .0045), (.0205, -.006)]), yb, zp))
    yl, zl = .618, .670; k.add("dash", "key", assenta(L_([(1e-4, .020), (.0150, .020), (.0175, .0175), (.0185, 0)]), yl, zl)); k.add("dash", "chrome", assenta(L_([(.0190, .001), (.0195, .0040), (.0235, .0035), (.0245, -.006)]), yl, zl)); k.add("dash", "icon", assenta(xform(rbox((0, 0, 0), (.0009, .0050, .0003), .0002, 1), (0, .009, 0)), yl, zl, .0203))
    pl_ = lambda a, b, h, r: tecla(contorno(lambda p, q: smax(np.abs(p) - a, np.abs(q) - b, r), (-a - .002, a + .002, -b - .002, b + .002), h=.0008, n=96), h, .0012); k.add("dash", "black", assenta(pl_(.066, .0125, .0008, .004), -.425, .694)); k.add("dash", "dash_accent", assenta(xform(pl_(.062, .0070, .0052, .003), (0, .0030, 0)), -.425, .694))      # puxador do porta-luvas
    # ---------- console: prateleira com tomadas, moldura preta do câmbio, porta-copos, alavanca do freio e apoio de braço
    ztop = lambda x: np.interp(x, [1.58, 1.645, 1.690, 1.740, 1.780, 1.96, 2.10, 2.20], [.675, .660, .600, .580, .580, .556, .546, .546]); meia = lambda x: np.interp(x, [1.55, 1.66, 1.78, 2.00, 2.20], [.132, .126, .112, .104, .100]); XA0, XA1 = 2.195, 2.520
    COPOS = ((2.030, -.038, .037), (2.112, -.030, .037))
    def cons(x, y, z):
        a = np.abs(y); F = smax(smax(a - meia(x) + .10 * np.maximum(ztop(x) - .10 - z, 0), z - ztop(x), .014), smax(1.52 - x, x - 2.500, .03), .02); F = smax(F, .16 - z, .02)
        w = smax(smax(np.abs(a - meia(x) + .0130) - .0130, z - ztop(x) - .030 * step01(1.80, 1.68, x), .008), np.maximum(1.56 - x, x - 1.82), .006); F = smin(F, w, .006)
        for xx, yy, r in COPOS: F = smax(F, -np.maximum(np.hypot(x - xx, y - yy) - r, .475 - z), .004)
        F = smax(F, -box(x, y, z, (1.905 + .20, .064, .60), (.090, .019, .068), .012), .006)                                    # calha da alavanca do freio
        return smin(F, smax(box(x, y, z, ((XA0 + XA1) / 2, 0, .606), ((XA1 - XA0) / 2, .092, .046), .024), -9., .01), .006)
    m = refine(mesh(cons, (1.50, -.16, .14), (2.55, .16, .72), .0042), cons, 13., .0012); arm, m = cut(m, lambda x, y, z: np.maximum(.567 - z, XA0 - .012 - x), cons); k.add("console", "leather", arm); k.add("console", "dash_hard", m); topo = lambda x, y, off=0.: ztop(np.asarray(x)) + off
    for s in (1, -1): xs = np.linspace(XA0 + .03, XA1 - .03, 50); k.add("console", "stitch_light", ponteado(np.c_[xs, np.full(50, s * .070), bis(lambda z: cons(xs, np.full(50, s * .070), z), np.full(50, .60), np.full(50, .70)) + .0004], .0009))
    teclado(k, "console", (1.6675, .034, .6310), (0, -1, 0), (-.60, 0, .80), (.80, 0, .60), [(-.026, .016), (.026, .016), (.026, -.016), (-.026, -.016)], [dict(tipo="grade", faixa=[0, 1], teclas=[["tomada", "som"]])], "black")
    g = lambda m: plano(m, (1.6675, -.034, .6310), (0, -1, 0), (-.60, 0, .80), (.80, 0, .60)); k.add("console", "key", g(tecla(contorno(lambda p, q: np.maximum(np.abs(p) - .022, np.abs(q) - .015), (-.03, .03, -.02, .02)), .0030)))
    # moldura do câmbio: gota preta brilhante, placa cromada, coifa e teclas à frente
    G = np.array([(1.728, .050), (1.742, .074), (1.780, .083), (1.880, .082), (1.940, .074), (1.972, .052), (1.980, .0), (1.972, -.052), (1.940, -.074), (1.880, -.082), (1.780, -.083), (1.742, -.074), (1.728, -.050), (1.724, .0)]); G = curve(np.r_[G, G[:1]], 6)[:-1]
    placa = lambda P, h: tecla(P if (P[:, 0] * np.roll(P[:, 1], -1) - np.roll(P[:, 0], -1) * P[:, 1]).sum() > 0 else P[::-1], h, .0016)
    gm = placa(G, .0035); gm.v[:, 2] += ztop(gm.v[:, 0]); k.add("console", "gloss_black", gm); quadro(k, np.c_[G, ztop(G[:, 0]) + .0012], .0019, "chrome", "console")
    sx, sy = 1.878, -.012; I_ = np.array([(1.800, .050), (1.822, .058), (1.930, .056), (1.956, .040), (1.960, -.040), (1.930, -.058), (1.822, -.062), (1.800, -.054)]); I_ = curve(np.r_[I_, I_[:1]], 5)[:-1]; gm = placa(I_, .0052); gm.v[:, 2] += ztop(gm.v[:, 0]); k.add("console", "trim_silver", gm); quadro(k, np.c_[I_, ztop(I_[:, 0]) + .0052], .0013, "chrome", "console")
    sz = float(ztop(sx)) + .004; k.node("shifter", (sx, sy, sz)); P_ = np.array([(1.812, .046), (1.866, .046), (1.866, .024), (1.812, .024)]); gm = placa(np.concatenate([np.linspace(P_[i], P_[(i + 1) % 4], 6)[:-1] for i in range(4)]), .0062); gm.v[:, 2] += ztop(gm.v[:, 0]); k.add("console", "black", gm)
    for i, l in enumerate("PRND"): xx = 1.819 + i * .0135; k.add("console", "icon" if l != "P" else "icon_green", plano(simbolo(l, .0065), (xx, .035, float(ztop(xx)) + .0066), (0, -1, 0), (-.9912, 0, .1322), (.1322, 0, .9912)))
    teclado(k, "console", (1.7560, 0, float(ztop(1.756)) + .0042), (0, -1, 0), (-1, 0, .0), (0, 0, 1), [(-.052, .0095), (.052, .0095), (.052, -.0095), (-.052, -.0095)], [dict(tipo="grade", faixa=[0, 1], teclas=[["trava", "tracao", "faixa"]])], "gloss_black")
    coifa = lambda x, y, z: smax(np.maximum(np.abs(x - sx) / 1.45, np.abs(y - sy)) * .6 + np.hypot((x - sx) / 1.45, y - sy) * .4 - (.0365 - .25 * (z - sz)) + .0022 * np.cos((z - sz) * 2 * np.pi / .019 + 6 * (y - sy) / .03), np.maximum(z - sz - .092, sz - .012 - z), .006); k.add("shifter", "dash_soft", mesh(coifa, (sx - .075, sy - .06, sz - .02), (sx + .075, sy + .06, sz + .11), .0034))
    def pomo(x, y, z): u = (z - sz - .092) / .092; r_ = .0155 + .0125 * step01(.25, .75, u); return smax(np.sqrt(((x - sx + .010 * u) / 1.35)**2 + (y - sy)**2) - r_, np.maximum(z - sz - .180 + 6 * (y - sy)**2 + 2 * (x - sx)**2, sz + .080 - z), .012)
    pm = mesh(pomo, (sx - .07, sy - .045, sz + .07), (sx + .06, sy + .045, sz + .20), .0026); tp, pm = cut(pm, lambda x, y, z: sz + .150 - .25 * (x - sx) - z, pomo); an, pm = cut(pm, lambda x, y, z: sz + .143 - .25 * (x - sx) - z, pomo); k.add("shifter", "gloss_black", tp); k.add("shifter", "chrome", offset(an, .0006), xform(lathe([(.0150, -.004), (.0190, 0), (.0190, .003), (.0150, .007)], 28, "z"), (sx, sy, sz + .084))); k.add("shifter", "dash_soft", pm)
    # freio de mão: alavanca apoiada atrás, coifa na calha e botão cromado na ponta
    hx, hy, hz = 2.182, .064, .560; k.node("handbrake", (hx, hy, hz)); pt = curve([(hx, hy, hz), (hx - .060, hy, hz + .010), (hx - .130, hy, hz + .026), (hx - .215, hy, hz + .034)], 8); k.add("handbrake", "dash_soft", sweep(pt[8:], np.interp(np.arange(len(pt) - 8), [0, 5, len(pt) - 9], [.0095, .0145, .0132]), 18, up=(0, 1, 0))); e = pt[-1]; k.add("handbrake", "chrome", xform(xform(lathe([(.0134, -.004), (.0140, .0), (.0112, .004)], 28, "x"), scale=1.), e), xform(rbox((-.010, 0, 0), (.010, .0058, .0058), .0045, 4), e))
    cf = lambda x, y, z: smax(np.hypot(y - hy, (z - (hz + .006 + (hx - x) * .13)) * .8) - (.0155 + .0012 * np.cos((x - hx) * 2 * np.pi / .012)), np.maximum(hx - .085 - x, x - hx - .012), .006); k.add("handbrake", "dash_soft", mesh(cf, (hx - .10, hy - .03, hz - .03), (hx + .03, hy + .03, hz + .06), .0030))
    for xx, yy, r in COPOS: k.add("console", "chrome", xform(lathe([(r, 0), (r + .0014, .0022), (r + .0046, .0003)], 48, "z"), (xx, yy, float(ztop(xx)) + .0002))); k.add("console", "rubber", xform(lathe([(1e-4, .0), (r - .002, .0)], 40, "z"), (xx, yy, .4765)))
    # atrás do apoio de braço: saída de ar para o banco traseiro
    k.add("console", "gloss_black", rbox((2.503, 0, .490), (.006, .070, .050), .005)); [k.add("console", "dash_hard", rbox((2.509, 0, .470 + i * .013), (.003, .058, .0012), .0008, 1)) for i in range(5)]; k.add("console", "chrome", sweep(np.array([(2.509, y_, z_) for y_, z_ in ((-.064, .458), (.064, .458), (.064, .536), (-.064, .536))]), .0012, 6, closed=True, caps=False))
    # ---------- volante, coluna e hastes
    tilt = 24; piv = np.array([1.812, DY, .846]); ax = np.array([np.cos(np.radians(tilt)), 0, np.sin(np.radians(tilt))]); poe_volante(k, volante, piv, tilt, ("emblem", "emblem_gold")); a = lambda p: xform(xform(p, rot=("y", -tilt)), piv)
    co = lambda x, y, z: smax(box(x, y, z, (0, 0, 0), (.115, .058, .046), .030), -9., .01); k.add("dash", "dash_hard", a(xform(mesh(co, (-.13, -.07, -.06), (.13, .07, .06), .0055), (-.180, 0, -.008))))
    for s, mt in ((1, "luz"), (-1, "limpa")):      # hastes chatas com anel e ponta em relevo
        q = curve([(-.086, s * .040, .006), (-.082, s * .085, .012), (-.076, s * .135, .020), (-.070, s * .172, .026)], 7); k.add("dash", "dash_hard", a(sweep(q, np.interp(np.arange(len(q)), [0, 4, 13, len(q) - 1], [.0065, .0070, .0100, .0092]), 14, up=(1, 0, 0)))); k.add("dash", "dash_accent", a(sweep(q[13:15], .0106, 14, up=(1, 0, 0))))
        for i, nm in enumerate(("cima", "baixo") if s < 0 else ("dist", "esq")): k.add("dash", "icon", a(plano(simbolo(nm, .0085), q[16 + i * 2] + [.0106, 0, 0], (0, -1, 0), (0, 0, 1), (1, 0, 0))))
    pedais(k)

def teto(k):
    """Teto comum com o forro escuro deste carro, alças em cima das portas e os porta-óculos do console de teto."""
    _teto(k)
    coluna_a(k)

def coluna_a(k):
    """Acabamento da coluna do para-brisa numa peça só: nasce no vidro, dá a volta na chapa e morre no batente da porta. Cobre a aba e a cola que ficavam listradas."""
    import corpo; B = corpo.B; N = 34; zz = np.linspace(*getattr(B, "COLUNA_Z", (.992, 1.384)), N); fr = lambda y: bis(lambda x: -raw(x, y, zz), np.full(N, .90), np.full(N, 2.25)); ys = bis(lambda y: B.pillar(fr(y), y, zz), np.full(N, .40), np.full(N, .78)) - .003
    p = np.c_[fr(ys), ys, zz]; n = normals(raw, p); xb = np.interp(zz, *B.COLUNA_A) + .004; q = np.c_[xb, bis(lambda y: raw(xb, y, zz), np.full(N, .3), np.full(N, 1.0)), zz]; m = normals(raw, q); a, b = p - n * .079, q - m * .079
    meio = (a + b) / 2 - (n + m) * .004; C = [p - n * .010, p - n * .045, a, a * .55 + meio * .45, meio, b * .55 + meio * .45, b, q - m * .040]; S = np.stack(C, 1); G = np.stack([curve(s, 4) for s in S], 0); w = G.shape[1]; f = np.array([t for i in range(N - 1) for j in range(w - 1) for t in ([i * w + j, i * w + j + 1, (i + 1) * w + j + 1], [i * w + j, (i + 1) * w + j + 1, (i + 1) * w + j])])
    c = autonormal(G.reshape(-1, 3), f, 60); d = c.v[c.f[:, 1]] - c.v[c.f[:, 0]]; d = np.cross(d, c.v[c.f[:, 2]] - c.v[c.f[:, 0]]); perto = np.abs(c.v[c.f].mean(1)[:, None] - meio[None, ::4]).sum(2).min(1) < .02; c = reverse(c) if (d[perto] @ (n + m).mean(0)).mean() > 0 else c; both(k, "structure", "fabric", c)
