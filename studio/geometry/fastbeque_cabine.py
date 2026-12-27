"""Fiati Fastbeque — painel em prateleira com faixa cinza costurada, tela flutuante, painel de clima com dois botões, lâminas prateadas no console e volante de base reta."""
from cabine_comum import *
from cabine_comum import teto

def fechado(pts, n=6): p = np.asarray(pts, float); return curve(np.r_[p[-1:], p, p[:2]], n)[n:-n]
def volante(sport):
    """Volante de base reta no plano yz local, eixo x para o motorista: almofada larga com aro prateado, braços vazados e raio inferior em "U"."""
    k = {}; R = .185; t = np.linspace(0, 2 * np.pi, 121)[:-1]; y, z = R * np.sin(t), R * np.cos(t); zc = -.146; z = np.where(z < zc, zc - (zc - z) * .22, z)
    for _ in range(3): z = (np.roll(z, 1) + 2 * z + np.roll(z, -1)) / 4
    path = np.c_[np.zeros(120), y, z]; r = .0163 + (.0024 if sport else .0014) * (np.abs(np.sin(t)) > .72); k["leather"] = sweep(path, r, 16, closed=True, caps=False, up=(1, 0, 0))
    padp = [(-.001, .062), (.060, .060), (.088, .050), (.096, .030), (.092, -.004), (.080, -.040), (.056, -.064), (.030, -.074), (-.001, -.076)]; dome = lambda y, z: 1.35 * (y * y + z * z)
    pad = lambda x, y, z: smax(smax(polygon(np.abs(y), z, padp, .008), np.abs(x + .017 + dome(y, z)) - .031, .016), -np.maximum(np.abs(polygon(np.abs(y), z, INN, .006)) - .0030, .0085 - x - dome(y, z)), .003)
    INN = [(-.001, .028), (.052, .028), (.070, .019), (.073, .002), (.064, -.022), (.042, -.036), (-.001, -.039)]
    arm = lambda x, y, z: smax(polygon(np.abs(y), z, [(.070, .040), (.125, .040), (.182, .022), (.182, -.012), (.150, -.030), (.075, -.038)], .003), np.abs(x + .024) - .009, .006)
    k["dash_soft"] = mesh(pad, (-.085, -.112, -.092), (.03, .112, .078), .0026); k["dash_hard"] = mesh(arm, (-.05, -.20, -.055), (.01, .20, .056), .0042); tr, b, X0 = [], [], -.0130
    q = np.array(INN[1:-1]); q = np.r_[q, (q * [-1, 1])[::-1]]; q = fechado(q); tr.append(sweep(np.c_[.0125 - dome(q[:, 0], q[:, 1]), q], .0026, 8, closed=True, caps=False))
    for s in (1, -1):
        o = curve([(.096, .036), (.126, .0345), (.158, .024), (.170, .006), (.164, -.008), (.146, -.012), (.120, -.0125), (.094, -.013)], 6); tr.append(sweep(np.c_[np.full(len(o), X0), s * o[:, 0], o[:, 1]], 1, section=np.array([(-.003, -.0040), (.0025, -.0040), (.0042, 0), (.0025, .0040), (-.003, .0040)]), up=(1, 0, 0)))
        for yy, zz, w_, h_ in ((.110, .018, .010, .009), (.110, .000, .010, .0065), (.133, .010, .010, .014), (.152, .008, .0065, .010)): b.append(rbox((-.0138, s * yy, zz), (.0022, w_, h_), .0018, 2))
    for yy in (.108, .128, .147): b.append(rbox((-.0142, yy, -.0240), (.0022, .0092, .0062), .0018, 2))
    b.append(rbox((-.0142, -.106, -.0240), (.0022, .0080, .0062), .0018, 2)); k["red_part"] = rbox((-.0128, -.134, -.0220), (.0040, .0165, .0082), .003, 2)
    u = [(.050, -.058), (.046, -.092), (.040, -.130), (.034, -.146), (.022, -.152)]; u = np.array(u + [(-a, c) for a, c in u[::-1]]); u = curve(u, 6); tr.append(sweep(np.c_[np.full(len(u), X0 - .006), u], 1, section=np.array([(-.006, -.0088), (.003, -.0088), (.0052, -.004), (.0052, .004), (.003, .0088), (-.006, .0088)]), up=(1, 0, 0)))
    k["trim_silver"] = merge(*tr); k["dash_accent"] = merge(*b); k["chrome"] = merge(*[xform(rbox((0, 0, 0), (.0012, .0020, .0095), .0009, 2), rot=("x", -14), move=(.0158 - dome(yy, -.004), yy, -.004)) for yy in (-.0135, -.0045, .0045, .0135)])      # quatro barras inclinadas, marca própria
    if sport: k["stitch_light"] = sweep(path[[118, 119, 0, 1, 2]], r[0] + .0006, 16, up=(1, 0, 0))
    return k

def painel(k):
    wrap = lambda y: .082 * (np.abs(y) / .74)**2.2; cowl = lambda y: step01(.262, .175, np.abs(y - DY)); W = .752; ZF = lambda y: .985 + .010 * (np.abs(y) / .74)**2
    prof = [(1.14, 1.012), (1.32, 1.046), (1.460, 1.049), (1.520, 1.041), (1.534, 1.028), (1.526, 1.004), (1.526, .9895), (1.542, .984), (1.568, .952), (1.584, .916), (1.584, .890), (1.572, .874), (1.545, .866), (1.522, .842), (1.500, .760), (1.44, .694), (1.34, .668), (1.14, .668)]
    VC = [(-.001, .9735), (.140, .9735), (.156, .966), (.148, .944), (.128, .917), (.112, .908), (-.001, .908)]; VL = [(.560, .978), (.690, .984), (.726, .982), (.726, .930), (.700, .922), (.615, .934), (.575, .952)]
    BIN = lambda y, z: polygon(np.abs(y - DY), z, [(-.001, .962), (.150, .962), (.182, .985), (.192, 1.020), (.170, 1.062), (.120, 1.088), (-.001, 1.094)], .010); lev = lambda x, y, z: z - .064 * cowl(y) * (1 - .12 * np.clip((y - DY) / .2, -1, 1)**2) * step01(.985, 1.045, z)
    POD = lambda x, z: polygon(x, z, [(1.45, .792), (1.592, .784), (1.604, .794), (1.590, .856), (1.578, .864), (1.45, .866)], .004)
    def dash(x, y, z):
        X_ = x + wrap(y); F = smax(polygon(X_, lev(x, y, z), prof, .008), np.abs(y) - W, .02)
        F = smin(F, smax(smax(np.abs(y - DY) - .222, polygon(X_, z, [(1.36, .93), (1.548, .955), (1.575, 1.020), (1.590, 1.092), (1.572, 1.112), (1.36, 1.112)], .012), .05), np.abs(y - DY) * .45 + z - 1.186, .03), .014)
        F = smin(F, smax(np.abs(y) - .140, POD(X_, z), .014), .010)
        F = smin(F, smax(np.abs(y - DY) - .19, polygon(X_, z, [(1.40, .69), (1.525, .735), (1.545, .858), (1.42, .86)]), .03), .03)
        F = smax(F, -smax(BIN(y, z), 1.478 - x + .25 * (z - 1.03), .006), .006)
        F = smax(F, -smax(polygon(np.abs(y), z, VC, .003), 1.500 - X_, .005), .003); F = smax(F, -smax(polygon(np.abs(y), z, VL, .004), 1.500 - X_, .005), .003)
        return F + .005 * np.exp(-(np.abs(np.maximum(np.abs(y + .43) - .230, np.abs(z - .780) - .072)) / .003)**2) * (X_ > 1.42)          # porta-luvas
    m = refine(mesh(dash, (1.05, -.785, .640), (1.63, .785, 1.150), .0050), dash, passes=1)
    glo, m = cut(m, lambda x, y, z: np.maximum(np.maximum(np.abs(y) - .126, np.maximum(.798 - z, z - .856)), 1.572 - x), dash)
    fundo, m = cut(m, lambda x, y, z: np.maximum(np.minimum(np.minimum(polygon(np.abs(y), z, VC, .003), polygon(np.abs(y), z, VL, .004)) + .001, BIN(y, z) + .003), np.maximum(1.44 - x - wrap(y), x + wrap(y) - 1.522 - .040 * cowl(y) * step01(.96, .97, z))), dash)
    vb = lambda y, z: np.minimum(polygon(np.abs(y), z, VC, .003), polygon(np.abs(y), z, VL, .004)); aro, m = cut(m, lambda x, y, z: np.maximum(vb(y, z) - .0085, 1.48 - x - wrap(y)), dash)
    band, m = cut(m, lambda x, y, z: np.maximum(np.maximum(z - .9850, .8745 - z), np.maximum(1.500 - x - wrap(y), .218 * (z > .96) - np.abs(y - DY))), dash); up, low = cut(m, lambda x, y, z: .930 - z, dash)
    for mt, q in (("gloss_black", merge(glo, aro)), ("black", fundo), ("leather_accent", band), ("dash_soft", up), ("dash_hard", low)): k.add("dash", mt, q)
    face = lambda y, z, off=0.: bis(lambda x: dash(x, y, z), np.full(np.broadcast(y, z).shape, 1.20), np.full(np.broadcast(y, z).shape, 1.72)) + off
    def linha(mat, y, z, r, off=.0): y, z = np.broadcast_arrays(np.asarray(y, float), np.asarray(z, float)); k.add("dash", mat, sweep(np.stack([face(y, z, off), y, z], -1), r, 8))
    linha("trim_silver", np.linspace(-.735, .150, 120), .9880, .0050, .001); linha("trim_silver", np.linspace(.590, .735, 24), .9880, .0050, .001)
    for zz in (.8855, .8795): linha("stitch_light", np.linspace(-.715, .715, 160), zz, .0009, .0004)
    # difusores: três aletas claras no meio, montantes finos e puxadores prateados
    xv = lambda y: 1.532 - wrap(y); hc = lambda z: np.interp(z, [.908, .917, .944, .966], [.112, .128, .148, .156]) - .006
    aletas(k, lambda u: np.full(len(u), 1.548), lambda z: -hc(z), lambda z: hc(z), (.9215, .9340, .9465, .9590), .012); k.add("dash", "chrome_dark", *[sweep(np.c_[np.full(12, 1.5605), np.linspace(-hc(z), hc(z), 12), np.full(12, z)], .0012, 6) for z in (.9340, .9590)]); k.add("dash", "black", rbox((1.548, 0, .9405), (.010, .0100, .032), .002), *[rbox((1.530, s * yy, .9405), (.010, .0012, .031), .0008, 1) for s in (1, -1) for yy in np.linspace(.03, .12, 5)]); [k.add("dash", "trim_silver", rbox((1.562, s * .056, .9465), (.003, .016, .0026), .0015, 2)) for s in (1, -1)]
    for s in (1, -1):
        for zz, y0 in ((.9420, .600), (.9550, .576), (.9680, .566)): q = np.linspace(y0, .722, 12); k.add("dash", "black", sweep(np.c_[xv(q) + .004, s * q, np.full(12, zz)], 1, section=np.array([(-.0013, -.010), (.0013, -.010), (.0013, .010), (-.0013, .010)])[:, ::-1], up=(0, 0, 1))); k.add("dash", "chrome_dark", sweep(np.c_[xv(q) + .0145, s * q, np.full(12, zz)], .0011, 6))
        k.add("dash", "trim_silver", rbox((xv(.66) + .016, s * .660, .9550), (.003, .014, .0026), .0015, 2))
        for i in range(5): k.add("dash", "black", rbox((1.392 - wrap(.655) + .014 * i, s * .655, float(bis(lambda z: dash(1.392 - wrap(.655) + .014 * i, s * .655, z), np.array(1.0), np.array(1.12))) - .0002), (.0036, .050, .0016), .001, 1))
    y = np.linspace(-.56, .50, 100); k.add("dash", "black", sweep(np.c_[1.235 - wrap(y), y, bis(lambda z: dash(1.235 - wrap(y), y, z), np.full(100, .98), np.full(100, 1.10)) - .0002], 1, section=np.array([(-.005, -.001), (.005, -.001), (.005, .0008), (-.005, .0008)])[:, ::-1], up=(0, 0, 1)))      # desembaçador
    # quadro: vidro preto largo com tela de 7 pol. e cantos cortados
    n = np.array([1., 0, .18]); n /= np.linalg.norm(n); t_ = np.cross((0, 0, 1), n); w_ = np.cross(n, t_); c = np.array([1.4920, DY, 1.0230]); k.add("dash", "gloss_black", oriented_box(c, n, (0, 0, 1), (.006, .176, .056), .006)); k.node("screen_cluster", c + n * .0074, size=[.184, .0940], tilt=float(np.degrees(np.arctan2(n[2], n[0]))))
    for s in (1, -1): o = [(-.036, .104), (.000, .122), (.030, .112), (.044, .098)]; k.add("dash", "chrome_dark", sweep(curve([c + n * .0070 + t_ * s * b + w_ * a for a, b in o], 6), .0016, 6))
    b = np.array([(-.148, .964), (-.180, .986), (-.190, 1.020), (-.168, 1.060), (-.118, 1.086), (0, 1.092), (.118, 1.086), (.168, 1.060), (.190, 1.020), (.180, .986), (.148, .964)]); b = curve(b, 5); k.add("dash", "chrome_dark", sweep(np.c_[face(DY + b[:, 0] * 1.03, 1.025 + (b[:, 1] - 1.025) * 1.04, .0003), DY + b[:, 0] * 1.03, 1.025 + (b[:, 1] - 1.025) * 1.04], .0026, 8))
    # tela central de 10,1 pol., deitada e solta do painel
    n1 = np.array([1., 0, .14]); n1 /= np.linalg.norm(n1); t1 = np.cross((0, 0, 1), n1); w1 = np.cross(n1, t1); c = np.array([1.5760, 0, 1.0720]); k.add("dash", "gloss_black", oriented_box(c, n1, (0, 0, 1), (.0075, .1285, .0785), .0065)); k.node("screen_center", c + n1 * .0087, size=[.2220, .1250], tilt=float(np.degrees(np.arctan2(n1[2], n1[0])))); k.add("dash", "black", rbox((1.535, 0, 1.040), (.032, .070, .040), .010))
    # clima: dois botões giratórios com aro claro e duas fileiras de teclas
    pt = np.array([1., 0, .20]); pt /= np.linalg.norm(pt); xc = lambda z: float(face(np.array(0.), np.array(z)))
    for s in (1, -1): q = (xc(.8270), s * .1040, .8270); botao_giratorio(k, q, .0195, .016); k.add("dash", "light_dome", xform(lathe([(.0152, .0166), (.0184, .0162)], 36, "x"), q))
    for i, yy in enumerate(np.linspace(-.070, .070, 7)):
        for zz in (.8380, .8160): k.add("dash", "dash_accent", rbox((xc(zz) + .0010, yy, zz), (.0018, .0100, .0092), .0014, 2))
    k.add("dash", "chrome_dark", sweep([(xc(.827) + .0012, -.082, .8270), (xc(.827) + .0012, .082, .8270)], .0007, 6)); x0 = xc(.838) + .0034; k.add("dash", "red_part", sweep([(x0, -.0052, .8340), (x0, .0052, .8340), (x0, 0, .8428)], .0009, 5, closed=True, caps=False)); x0 = xc(.816) + .0030; k.add("dash", "red_part", rbox((x0, .0466, .8210), (.0006, .0036, .0012), .0005, 1)); k.add("dash", "ambient", rbox((x0, -.0466, .8210), (.0006, .0036, .0012), .0005, 1))
    pb = np.array([float(face(np.array(DY - .196), np.array(.838))) + .001, DY - .196, .838]); k.node("start_button", pb); k.add("start_button", "dash_accent", xform(lathe([(0, .009), (.0135, .009), (.016, .006), (.016, -.004)], 32, "x"), pb)); k.add("dash", "chrome", xform(lathe([(.0165, .001), (.0165, .005), (.020, .005), (.021, -.002)], 32, "x"), pb))
    pf = np.array([float(face(np.array(.635), np.array(.838))), .635, .838]); k.add("dash", "gloss_black", rbox(pf, (.004, .050, .016), .003)); [k.add("dash", "dash_accent", rbox(pf + [.004, q, 0], (.0018, .013, .011), .0014, 2)) for q in (-.032, 0, .032)]                    # comandos à esquerda do volante
    k.add("dash", "dash_hard", rbox((float(face(np.array(-.43), np.array(.846))) + .002, -.43, .846), (.006, .040, .007), .003))
    # ---------- console baixo com lâminas prateadas, alavanca com coifa, freio eletrônico, porta-objetos e apoio de braço
    ztop = lambda x: np.interp(x, [1.40, 1.68, 1.94, 2.12], [.700, .7020, .6960, .6840]); hw = lambda x: np.interp(x, [1.48, 1.80, 2.10, 2.40], [.130, .120, .108, .104])
    def cons(x, y, z):
        F = smax(smax(np.abs(y) - hw(x), z - ztop(x), .016), smax(1.44 - x, x - 2.44, .03), .02); F = smax(F, .27 - z, .02); F = smin(F, smax(smax(np.abs(y) - hw(x) + .002, .104 - np.abs(y) * hw(x) / .120, .006), polygon(x, z, [(1.42, .60), (1.42, .82), (1.545, .800), (1.68, .752), (1.84, .716), (1.96, .702), (1.96, .60)], .004), .006), .010)
        F = smax(F, -box(x, y, z, (1.575, 0, .712), (.080, .086, .030), .016), .006)                                                     # bandeja do carregador
        F = smax(F, -box(x, y, z, (2.005, 0, .700), (.036, .040, .055), .012), .004)
        for s in (.036, -.036): F = smax(F, -(np.maximum(np.hypot(x - 2.092, y - s) - .034, .628 - z)), .004)
        return smin(F, box(x, y, z, (2.290, 0, .712), (.145, .094, .046), .026), .008)
    m = mesh(cons, (1.40, -.155, .25), (2.48, .155, .84), .0085); arm, m = cut(m, lambda x, y, z: np.maximum(.678 - z, 2.140 - x), cons); top, m = cut(m, lambda x, y, z: np.maximum(np.maximum(ztop(x) - .020 - z, np.abs(y) - .098), np.maximum(1.670 - x, x - 1.945)), cons); k.add("console", "leather", arm); k.add("console", "gloss_black", top); k.add("console", "dash_hard", m)
    for s in (1, -1):
        q = curve([(1.548, .806), (1.600, .783), (1.690, .7525), (1.800, .7270), (1.900, .7130), (2.000, .7030)], 8); k.add("console", "trim_silver", sweep(np.c_[q[:, 0], s * (hw(q[:, 0]) - .0060), q[:, 1] + .001], np.interp(np.linspace(0, 1, len(q)), [0, .12, .85, 1], [.35, 1, .9, .35]), section=np.array([(-.0085, -.003), (.0085, -.003), (.0095, .001), (.006, .0045), (-.006, .0045), (-.0095, .001)]), up=(0, 0, 1)))
        k.add("console", "gloss_black", sweep(np.c_[q[:, 0], s * (hw(q[:, 0]) + .0015), q[:, 1] - .010], .0055, 8))
    xs = np.linspace(2.160, 2.420, 30); [k.add("console", "stitch_light", sweep(np.c_[xs, np.full(30, s * .083), bis(lambda z: cons(xs, np.full(30, s * .083), z), np.full(30, .72), np.full(30, .80)) + .0002], .0009, 5)) for s in (1, -1)]
    sx, sz = 1.786, .7020; k.node("shifter", (sx, 0, sz)); kn = lambda x, y, z: smax(smin(np.sqrt(((x - sx + .012) / .0285)**2 + (y / .0245)**2 + ((z - sz - .176) / .040)**2) * .0245 - .0245, capsule(x, y, z, (sx, 0, sz + .09), (sx - .010, 0, sz + .158), .0165), .022), sz + .085 - z, .004)
    k.add("shifter", "leather", mesh(kn, (sx - .06, -.045, sz + .07), (sx + .05, .045, sz + .235), .0035)); k.add("shifter", "chrome", xform(lathe([(.0145, -.004), (.0195, 0), (.0145, .006)], 24, "z"), (sx - .001, 0, sz + .087)))
    coifa = lambda x, y, z: smax(np.maximum(np.abs(x - sx) / 1.35, np.abs(y)) * .6 + np.hypot((x - sx) / 1.35, y) * .4 - (.042 - .33 * (z - sz)) + .0022 * np.cos((z - sz) * 2 * np.pi / .019), np.maximum(z - sz - .088, sz - .012 - z), .006); k.add("shifter", "leather", mesh(coifa, (sx - .08, -.06, sz - .02), (sx + .08, .06, sz + .10), .0036))
    q = fechado([(-.074, .034), (-.062, .056), (0, .060), (.062, .056), (.074, .034), (.074, -.034), (.062, -.056), (0, -.060), (-.062, -.056), (-.074, -.034)], 4); k.add("console", "chrome", sweep(np.c_[q[:, 0] + sx, q[:, 1], ztop(q[:, 0] + sx) + .0015], .0034, 8, closed=True, caps=False))
    k.add("console", "red_part", rbox((sx - .028, .044, .7030), (.0040, .0030, .0008), .0004, 1)); k.add("console", "light_dome", *[rbox((sx - .014 + .013 * i, .044, .7030), (.0030, .0022, .0008), .0004, 1) for i in range(3)])
    hb = 1.905; zh = float(ztop(hb)); k.node("handbrake", (hb, 0, zh + .001)); k.add("handbrake", "dash_accent", rbox((hb, 0, zh + .0040), (.014, .020, .0055), .003, 2)); k.add("handbrake", "trim_silver", rbox((hb + .012, 0, zh + .0070), (.0040, .0200, .0032), .0015, 2)); k.add("handbrake", "red_part", rbox((hb - .003, 0, zh + .0098), (.0040, .0050, .0006), .0004, 1))
    k.add("console", "dash_accent", *[rbox((hb + dx, s * .050, zh + .0010), (.0135, .0155, .0030), .002, 2) for s in (1, -1) for dx in (-.016, .016)]); [k.add("console", "chrome_dark", sweep([(hb - .034, s * .0300, zh + .0005), (hb + .030, s * .0275, zh + .0005)], .0014, 6)) for s in (1, -1)]
    [k.add("console", "chrome_dark", xform(lathe([(.034, 0), (.0355, .0020), (.0385, 0)], 40, "z"), (2.092, yy, float(ztop(2.092))))) for yy in (.036, -.036)]
    # ---------- volante, coluna e hastes
    tilt = 24; piv = np.array([1.700, DY, .968]); ax = np.array([np.cos(np.radians(tilt)), 0, np.sin(np.radians(tilt))])
    for nm, sp in (("steering", False), ("steering_sport", True)):
        k.node(nm, piv, axis=[float(a) for a in ax])
        for mt, m in volante(sp).items(): k.add(nm, mt, xform(xform(m, rot=("y", -tilt)), piv))
        for s in (1, -1): k.add(nm, "alu" if sp else "dash_accent", xform(xform(mesh(lambda x, y, z: smax(box(x, y, z, (-.050, s * .122, .034), (.0030, .017, .044), .003), -(np.hypot(y - s * .098, z + .03) - .035), .004), (-.06, min(s * .08, s * .165), -.03), (-.04, max(s * .08, s * .165), .09), .004), rot=("y", -tilt)), piv))
    coluna(k, piv, ax); pedais(k)
