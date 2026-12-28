"""Wolks Golfe GT 2019 — painel voltado para o motorista: miolo preto brilhante com difusores, tela de 8 pol. e clima; quadro digital com moldura em trapézio,
volante de base reta com almofada redonda, alavanca com coifa costurada e bancos com miolo xadrez, todos feitos por código."""
from cabine_comum import *
from cabine_comum import teto as _teto

def fechado(pts, n=6): p = np.asarray(pts, float); return curve(np.r_[p[-1:], p, p[:2]], n)[n:-n]
def escreve(k, no, mat, txt, c, n, h, w=None):
    """Palavra curta ou símbolo sobre um plano de normal n, lido por quem olha para a frente do carro."""
    n = np.asarray(n, float); n /= np.linalg.norm(n); ex = np.array([0, -1., 0]); ey = np.cross(n, ex); ey = ey if ey[2] > 0 or (abs(ey[2]) < 1e-3 and ey[0] < 0) else -ey; k.add(no, mat, plano(simbolo(txt, h, w), c, ex, ey, n))

def volante(sport):
    """Plano yz local, eixo x para o motorista: aro grosso de base reta, almofada redonda, braços com moldura prateada e raio de baixo em "U" com a plaqueta GT."""
    k = {}; R = .1825; t = np.linspace(0, 2 * np.pi, 121)[:-1]; y, z = R * np.sin(t), R * np.cos(t); zc = -.144; z = np.where(z < zc, zc - (zc - z) * .16, z)
    for _ in range(3): z = (np.roll(z, 1) + 2 * z + np.roll(z, -1)) / 4
    pega = np.exp(-((np.abs(np.sin(t)) - .97) / .10)**2) * (np.cos(t) > -.1); path = np.c_[np.zeros(120), y, z]; r = .0166 + (.0028 if sport else .0020) * pega; k["leather"] = sweep(path, r, 18, closed=True, caps=False, up=(1, 0, 0))
    HZ = -.008; dome = lambda y, z: 1.15 * (y * y + (z - HZ)**2); rr = lambda y, z: np.hypot(y, z - HZ)
    pad = lambda x, y, z: smax(smax(rr(y, z) - .0735 - .10 * np.maximum(HZ - z - .05, 0), np.abs(x + .016 + dome(y, z)) - .032, .014), -np.maximum(np.abs(rr(y, z) - .0545) - .0011, .0125 - x - dome(y, z)), .002)
    k["dash_soft"] = mesh(pad, (-.080, -.090, -.100), (.026, .090, .082), .0016)
    BR = [(.050, .026), (.092, .0290), (.128, .0225), (.172, .0220), (.172, -.0250), (.140, -.0300), (.092, -.0370), (.050, -.0400)]
    arm = lambda x, y, z: smax(polygon(np.abs(y), z, BR, .003), np.abs(x + .023) - .009, .006); k["dash_hard"] = mesh(arm, (-.05, -.19, -.055), (.01, .19, .050), .0026); tr, X0 = [], -.0125
    MOL = [(.070, .0290), (.098, .0268), (.126, .0205), (.142, .0110), (.1515, -.0060), (.1515, -.0215), (.146, -.0275), (.120, -.0310), (.094, -.0368), (.064, -.0445)]
    for s in (1, -1): o = curve(MOL, 7); tr.append(sweep(np.c_[np.full(len(o), X0), s * o[:, 0], o[:, 1]], np.interp(np.linspace(0, 1, len(o)), [0, .35, .5, .65, 1], [.75, 1, 1.35, 1, .75]), section=np.array([(-.004, -.0036), (.0022, -.0036), (.0044, 0), (.0022, .0036), (-.004, .0036)]), up=(1, 0, 0)))
    POD = [(.0790, .0238), (.0985, .0218), (.1235, .0158), (.1375, .0080), (.1440, -.0040), (.1450, -.0110), (.0755, -.0110)]; BAI = [(.0755, -.0125), (.1450, -.0125), (.1455, -.0200), (.1405, -.0248), (.118, -.0268), (.0925, -.0320), (.0770, -.0345)]
    comandos(k, POD); comandos(k, BAI, "_baixo")
    u = [(.0400, -.074), (.0385, -.092), (.0360, -.118), (.0330, -.136), (.0270, -.1425), (.0140, -.1435)]; u = np.array(u + [(-a, c) for a, c in u[::-1]]); u = curve(u, 6); tr.append(sweep(np.c_[np.full(len(u), X0 - .003), u], 1, section=np.array([(-.007, -.0050), (.003, -.0050), (.0052, -.002), (.0052, .002), (.003, .0050), (-.007, .0050)]), up=(1, 0, 0)))
    tr.append(mesh(lambda x, y, z: smax(polygon(np.abs(y), z, [(-.001, -.1185), (.0350, -.1185), (.0330, -.1430), (-.001, -.1430)], .002), np.abs(x + .0165) - .0045, .003), (-.026, -.040, -.150), (-.008, .040, -.112), .0018))
    k["trim_silver"] = merge(*tr); pl = lambda x, y, z: smax(polygon(np.abs(y), z, [(-.001, -.1230), (.0185, -.1230), (.0175, -.1330), (-.001, -.1330)], .0015), np.abs(x + .0125) - .0020, .001); k["gloss_black"] = merge(mesh(lambda x, y, z: smax(polygon(np.abs(y), z, [(-.001, -.072), (.0350, -.072), (.0325, -.1190), (-.001, -.1190)], .002), np.abs(x + .0215) - .0060, .003), (-.035, -.040, -.126), (-.012, .040, -.064), .0020), mesh(pl, (-.018, -.022, -.137), (-.008, .022, -.119), .0010))
    gt = [np.array(q) for q in ([(.0014, .0026), (.0039, .0040), (.0074, .0040), (.0095, .0022), (.0095, -.0022), (.0074, -.0040), (.0031, -.0040), (.0019, -.0024), (.0019, -.0002), (.0053, -.0002)], [(-.0095, .0040), (-.0012, .0040)], [(-.0053, .0040), (-.0053, -.0040)])]; k["stitch"] = merge(*[sweep(np.c_[np.full(len(q), -.0102), q[:, 0], q[:, 1] - .1280], .0009, 6) for q in gt])
    c = np.linspace(0, 2 * np.pi, 48, endpoint=False); k["chrome"] = sweep(np.c_[.0175 - dome(.0285 * np.cos(c), HZ + .0285 * np.sin(c)), .0285 * np.cos(c), HZ + .0285 * np.sin(c)], .0016, 8, closed=True, caps=False)
    from golfe19_rosto import badge, disco
    k["emblem"] = badge(np.array([.0185, 0, HZ]), np.array([1., 0, 0]), .0225); k["gloss_black"] = merge(k["gloss_black"], disco(np.array([.0172, 0, HZ]), np.array([1., 0, 0]), .0285, .006))
    # costura cruzada por dentro do aro
    i = np.arange(3, 118); m = (np.abs(np.cos(t[i])) < 1.1) & ~((np.abs(np.sin(t[i])) > .93) & (z[i] < .034) & (z[i] > -.046)) & ~((np.abs(y[i]) < .045) & (z[i] < 0)); i = i[m]; d = np.gradient(path, axis=0); d /= np.linalg.norm(d, axis=1)[:, None]; dentro_ = -path / np.linalg.norm(path, axis=1)[:, None]; o = []
    for j in i:
        for f in (0, .5):
            p = path[j] + (path[(j + 1) % 120] - path[j]) * f
            for s in (1, -1): a_, b_ = dentro_[j] * np.cos(-.10) + np.array([1., 0, 0]) * np.sin(-.10), dentro_[j] * np.cos(.28) + np.array([1., 0, 0]) * np.sin(.28); o.append(sweep([p + a_ * (r[j] + .0003) - d[j] * s * .0020, p + b_ * (r[j] + .0003) + d[j] * s * .0020], .00062, 4))
    k["stitch"] = merge(k["stitch"], *o)
    if sport: k["stitch_light"] = sweep(path[[118, 119, 0, 1, 2]], r[0] + .0006, 16, up=(1, 0, 0))
    return k

CD = [(-.180, .8890), (.180, .8890), (.1900, .8990), (.1830, .9620), (.1640, .9880), (.090, 1.0020), (-.090, 1.0020), (-.1640, .9880), (-.1830, .9620), (-.1900, .8990)]          # boca do quadro de instrumentos
def painel(k):
    wrap = lambda y: .085 * (np.abs(y) / .74)**2.4; W = .752
    prof = [(1.13, .955), (1.30, .974), (1.400, .977), (1.452, .968), (1.482, .945), (1.506, .905), (1.520, .872), (1.526, .846), (1.522, .828), (1.500, .814), (1.494, .785), (1.476, .715), (1.430, .660), (1.34, .640), (1.13, .640)]
    desce = lambda y: .030 * step01(.56, .78, np.abs(y)); VL = [(.548, .908), (.680, .912), (.698, .920), (.690, .950), (.668, .9600), (.572, .9560), (.552, .944)]; VC = [(-.001, .9010), (.1230, .9010), (.1310, .9090), (.1290, .9510), (.1190, .9595), (-.001, .9625)]
    BIN = lambda y, z: polygon(y - DY, z, CD, .003); FIN = lambda x, y, z: smax(np.abs(y) - np.interp(z, [.62, .70, .90, .97], [.128, .140, .158, .165]), polygon(x, z, [(1.36, .640), (1.505, .640), (1.5480, .690), (1.5400, .790), (1.5220, .890), (1.4960, .968), (1.36, .972)], .006), .020)
    def dash(x, y, z):
        X_ = x + wrap(y); F = smax(polygon(X_, z + desce(y), prof, .010), np.abs(y) - W, .02); F = smax(F, 1.168 - x, .010)
        alto = np.interp(np.abs(y - DY), [0, .10, .17, .205, .24], [1.040, 1.034, 1.012, .985, .940])
        F = smin(F, smax(smax(np.abs(y - DY) - .218, z - alto, .012), polygon(x, z, [(1.28, .87), (1.500, .872), (1.5250, .900), (1.5480, 1.000), (1.5420, 1.042), (1.500, 1.055), (1.28, .975)], .010), .016), .016)
        F = smin(F, FIN(x, y, z), .010)
        F = smin(F, smax(np.abs(y - DY) - .20, polygon(x, z, [(1.40, .67), (1.500, .705), (1.520, .840), (1.42, .86)]), .03), .03)
        F = smax(F, -smax(BIN(y, z), 1.462 - x + .16 * (z - .945), .005), .004)
        F = smax(F, -smax(polygon(np.abs(y), z, VC, .002), 1.468 - X_, .005), .003); F = smax(F, -smax(polygon(np.abs(y), z + desce(y), VL, .003), 1.470 - X_, .005), .003)
        pl = np.maximum(np.abs(y + .425) - np.interp(z, [.68, .81], [.215, .255]), np.abs(z - .746) - .064); F = F + .005 * np.exp(-(np.abs(pl) / .0028)**2) * (X_ > 1.40)          # porta-luvas
        return smax(F, -smax(box(x, y, z, (1.500, -.300, .776), (.026, .042, .013), .006), -9., .003), .003)                                                                        # puxador do porta-luvas
    m = refine(mesh(dash, (1.05, -.785, .600), (1.60, .785, 1.075), .0050), dash, passes=1)
    glo, m = cut(m, lambda x, y, z: np.maximum(np.abs(y) - np.interp(z, [.62, .70, .90, .97], [.118, .128, .146, .150]), np.maximum(np.maximum(.636 - z, z - .9685), 1.476 - x)), dash)
    fundo, glo = cut(glo, lambda x, y, z: polygon(np.abs(y), z, VC, .002) + .001, dash); vl = lambda y, z: polygon(np.abs(y), z + desce(y), VL, .003); fl, m = cut(m, lambda x, y, z: np.maximum(vl(y, z) + .001, 1.40 - x - wrap(y)), dash); aro, m = cut(m, lambda x, y, z: np.maximum(vl(y, z) - .0095, 1.42 - x - wrap(y)), dash)
    qd, m = cut(m, lambda x, y, z: np.maximum(BIN(y, z) + .003, 1.42 - x), dash)
    fx = lambda y, z: np.maximum(np.maximum(-.705 - y, y + .176), np.abs(z + desce(y) - .8570) - .0185); fita_, m = cut(m, lambda x, y, z: np.maximum(fx(y, z), 1.40 - x - wrap(y)), dash); up, low = cut(m, lambda x, y, z: .823 - z, dash)
    for mt, q in (("gloss_black", merge(glo, aro)), ("black", merge(fundo, fl)), ("dash_accent", qd), ("trim_silver", fita_), ("dash_soft", up), ("dash_hard", low)): k.add("dash", mt, q)
    face = lambda y, z, off=0.: bis(lambda x: dash(x, y, z), np.full(np.broadcast(y, z).shape, 1.20), np.full(np.broadcast(y, z).shape, 1.70)) + off
    def linha(mat, y, z, r, off=.0): y, z = np.broadcast_arrays(np.asarray(y, float), np.asarray(z, float)); k.add("dash", mat, sweep(np.stack([face(y, z, off), y, z], -1), r, 8))
    y = np.linspace(-.700, -.182, 90); linha("chrome", y, .8480 - desce(y), .0024, .0008)
    # ---------- difusores: moldura clara, aletas finas, puxadores e roda serrilhada
    for s in (1, -1): q = fechado([(a, b) for a, b in np.array([(.0215, .9025), (.1220, .9025), (.1298, .9095), (.1278, .9500), (.1185, .9580), (.0215, .9605)])], 5); k.add("dash", "chrome", sweep(np.c_[face(s * (q[:, 0] + .0032 * np.sign(q[:, 0] - .07)), q[:, 1] + .0030 * np.sign(q[:, 1] - .93), .0004), s * q[:, 0], q[:, 1]], .0014, 6, closed=True, caps=False))
    zs = (.9115, .9205, .9295, .9385, .9475); xq = lambda z, d=0.: np.interp(z, [.90, .965], [1.5190, 1.4970]) + d
    k.add("dash", "dash_accent", rbox((xq(.931, -.010), 0, .9315), (.0125, .0190, .0300), .002)); n0 = np.array([1., 0, .32]); n0 /= np.linalg.norm(n0); pz = np.array([xq(.922) + .0035, 0, .9200]); k.add("dash", "gloss_black", oriented_box(pz, n0, (0, 0, 1), (.0025, .0120, .0095), .0015)); o_ = pz + n0 * .0030; k.add("dash", "red_part", *[sweep([o_ + np.array([0, 1, 0]) * a * h_ + np.array([-.30, 0, .95]) * b * h_ for a, b in ((-1, -.62), (1, -.62), (0, 1.0))], .0007, 5, closed=True, caps=False) for h_ in (.0066, .0036)])
    for s in (1, -1):
        for zz in zs: q = np.linspace(.0215, .1265, 12); k.add("dash", "black", sweep(np.c_[np.full(12, xq(zz, -.013)), s * q, np.full(12, zz)], 1, section=np.array([(-.0011, -.012), (.0011, -.012), (.0011, .012), (-.0011, .012)])[:, ::-1], up=(0, 0, 1))); k.add("dash", "chrome_dark", sweep(np.c_[np.full(12, xq(zz, -.0008)), s * q, np.full(12, zz)], .0010, 6))
        k.add("dash", "gloss_black", rbox((xq(.9385, .0040), s * .0740, .9385), (.0045, .0150, .0030), .0018, 2)); k.add("dash", "chrome", rbox((xq(.9385, .0086), s * .0740, .9385), (.0010, .0120, .0010), .0008, 2))
        for i in range(9): k.add("dash", "chrome_dark", rbox((float(face(np.float64(s * .076), np.float64(.8925))) + .0010, s * (.0600 + .0036 * i), .8925), (.0024, .0011, .0032), .0008, 1))
        dz = lambda yy: float(desce(yy)); q = fechado([(a + (.0012 if a > .62 else -.0012), b) for a, b in VL], 5); k.add("dash", "chrome", sweep(np.c_[face(s * q[:, 0], q[:, 1] - desce(q[:, 0]) + .0045 * np.sign(q[:, 1] - .934), .0004), s * q[:, 0], q[:, 1] - desce(q[:, 0])], .0014, 6, closed=True, caps=False)); xv = lambda yy, zz: np.interp(zz, [.90, .965], [1.5100, 1.4840]) - wrap(yy)
        for zz, a0, a1 in ((.9180, .552, .690), (.9265, .552, .690), (.9350, .554, .690), (.9435, .556, .686), (.9520, .566, .678)): q = np.linspace(a0, a1, 14); k.add("dash", "black", sweep(np.c_[xv(q, zz) - .012, s * q, zz - desce(q)], 1, section=np.array([(-.0011, -.012), (.0011, -.012), (.0011, .012), (-.0011, .012)])[:, ::-1], up=(0, 0, 1))); k.add("dash", "chrome_dark", sweep(np.c_[xv(q, zz) + .0002, s * q, zz - desce(q)], .0010, 6))
        k.add("dash", "gloss_black", rbox((xv(.622, .935) + .004, s * .622, .9350 - dz(.622)), (.0045, .0150, .0030), .0018, 2)); [k.add("dash", "chrome_dark", rbox((float(face(np.float64(s * .60), np.float64(.9035 - dz(.60)))) + .0006, s * (.585 + .0036 * i), .9032 - dz(.60)), (.0024, .0011, .0028), .0008, 1)) for i in range(9)]
        q = np.linspace(.585, .715, 14); k.add("dash", "black", sweep(np.c_[1.330 - wrap(q), s * q, bis(lambda z: dash(1.330 - wrap(q), s * q, z), np.full(14, .88), np.full(14, 1.06)) - .0002], 1, section=np.array([(-.007, -.001), (.007, -.001), (.007, .0008), (-.007, .0008)])[:, ::-1], up=(0, 0, 1)))
    y = np.linspace(-.56, .56, 110); k.add("dash", "black", sweep(np.c_[1.215 - wrap(y), y, bis(lambda z: dash(1.215 - wrap(y), y, z), np.full(110, .88), np.full(110, 1.09)) - .0002], 1, section=np.array([(-.006, -.001), (.006, -.001), (.006, .0008), (-.006, .0008)])[:, ::-1], up=(0, 0, 1)))      # desembaçador
    # ---------- quadro digital na boca em trapézio, com fio claro em volta
    n = np.array([1., 0, .16]); n /= np.linalg.norm(n); c = np.array([1.4640, DY, .9420]); k.add("dash", "gloss_black", oriented_box(c, n, (0, 0, 1), (.0060, .1520, .0490), .006)); k.node("screen_cluster", c + n * .0074, size=[.2960, .0930], tilt=float(np.degrees(np.arctan2(n[2], n[0]))))
    b = fechado([(a * 1.018, .945 + (q - .945) * 1.055) for a, q in CD], 6); k.add("dash", "chrome", sweep(np.c_[face(DY + b[:, 0], b[:, 1], .0004), DY + b[:, 0], b[:, 1]], .0021, 8, closed=True, caps=False))
    b = [(-.112, .9985), (.112, .9985), (.088, .9925), (-.088, .9925)]; k.add("dash", "trim_silver", merge(*[sweep([(1.4700 + .010 * i, DY - .112 + .004 * i, .9975 - .0010 * i), (1.4700 + .010 * i, DY + .112 - .004 * i, .9975 - .0010 * i)], .0016, 6) for i in range(5)]))
    # ---------- tela central de 8 pol.: vidro único com teclas e dois botões
    n1 = np.array([1., 0, .155]); n1 /= np.linalg.norm(n1); w1 = np.array([-n1[2], 0, n1[0]]); zc, xc_ = .8250, float(face(np.float64(0.), np.float64(.8250))); c = np.array([xc_ + .0020, 0, zc]); k.add("dash", "gloss_black", oriented_box(c, n1, (0, 0, 1), (.0040, .1215, .0605), .0035)); k.node("screen_center", c + n1 * .0052, size=[.1770, .0980], tilt=float(np.degrees(np.arctan2(n1[2], n1[0]))))
    q = fechado([(-.1235, -.0545), (-.1165, -.0625), (.1165, -.0625), (.1235, -.0545), (.1235, .0545), (.1165, .0625), (-.1165, .0625), (-.1235, .0545)], 4); k.add("dash", "chrome_dark", sweep(np.array([c + n1 * .0022 + w1 * b_ + np.array([0, a_, 0]) for a_, b_ in q]), .0011, 6, closed=True, caps=False)); no_ = lambda y_, h_: c + n1 * .0046 + w1 * h_ + np.array([0, y_, 0])
    for s, T_ in ((1, ("RADIO", "MIDIA", "TEL", "SOM")), (-1, ("NAV", "APP", "CAR", "MENU"))):
        for tx, h_ in zip(T_, (.0440, .0265, -.0270, -.0445)): escreve(k, "dash", "icon", tx, no_(s * .1053, h_), n1, .0040)
        for h_ in (.0352, -.0358): k.add("dash", "chrome_dark", sweep([no_(s * .1053 - .0100, h_), no_(s * .1053 + .0100, h_)], .0004, 5))
        Rb = np.stack([n1, np.array([0, 1., 0]), w1], 1); bt = lathe([(0, .0125), (.0062, .0125), (.0078, .0115), (.0080, 0)], 36, "x"); k.add("dash", "trim_silver", Mesh(bt.v @ Rb.T + no_(s * .1053, 0), bt.f, bt.n @ Rb.T)); bt = lathe([(.0081, .0098), (.0088, .0090), (.0088, .0010), (.0081, 0)], 36, "x"); k.add("dash", "chrome_dark", Mesh(bt.v @ Rb.T + no_(s * .1053, 0), bt.f, bt.n @ Rb.T))
    # ---------- clima: barra de teclas com moldura clara, três botões giratórios e teclas do ventilador
    fz = lambda y_, z_: float(face(np.float64(y_), np.float64(z_))); nf = np.array([1., 0, .115]); nf /= np.linalg.norm(nf); zb = .7435; q = fechado([(-.1120, -.0070), (-.1080, -.0110), (.1080, -.0110), (.1120, -.0070), (.1120, .0070), (.1080, .0110), (-.1080, .0110), (-.1120, .0070)], 4); k.add("dash", "chrome", sweep(np.array([(fz(a_, zb + b_) + .0006, a_, zb + b_) for a_, b_ in q]), .0014, 6, closed=True, caps=False))
    for i, sb in enumerate(("cima", "vidro", "dir", "baixo", "partida", "lista")): yy = .0625 - .0250 * i; p_ = np.array([fz(yy, zb) + .0012, yy, zb]); k.add("dash", "key", rbox(p_, (.0028, .0119, .0088), .0014, 2)); escreve(k, "dash", "icon", sb, p_ + nf * .0032, nf, .0072)
    for s in (1, -1): escreve(k, "dash", "icon_green", "LO", np.array([fz(s * .0935, zb) + .0006, s * .0935, zb]), nf, .0062)
    zk = .7000; Rk = np.stack([nf, np.array([0, 1., 0]), np.array([-nf[2], 0, nf[0]])], 1)
    for yy, rr_, a_, b_ in ((.0880, .0190, "AUTO", "vidro"), (0., .0205, "AUTO", "MENU"), (-.0880, .0190, "MAX", "AC")):
        c = np.array([fz(yy, zk), yy, zk]); leva = lambda m_: Mesh(m_.v @ Rk.T + c, m_.f, m_.n @ Rk.T); k.add("dash", "key", leva(lathe([(0, .0145), (rr_ * .80, .0145), (rr_ * .86, .0138), (rr_ * .86, .008)], 44, "x"))); k.add("dash", "chrome", leva(lathe([(rr_ * .86, .0130), (rr_ * .90, .0158), (rr_ * .97, .0152), (rr_ * .98, .0120)], 44, "x")))
        w = np.linspace(0, 2 * np.pi, 145)[:-1]; sr = rr_ * (1 + .018 * np.cos(36 * w)); V = np.concatenate([np.c_[np.full(144, h_), sr * np.cos(w), sr * np.sin(w)] for h_ in (.0125, .0010)]); j = np.arange(144); f_ = np.r_[np.c_[j, (j + 1) % 144, (j + 1) % 144 + 144], np.c_[j, (j + 1) % 144 + 144, j + 144]]; m_ = autonormal(V, f_, 30); m_ = m_ if (m_.n[:, 1:] * m_.v[:, 1:]).sum() > 0 else reverse(m_); k.add("dash", "dash_accent", leva(m_))
        u1 = np.array([0, 1., 0]); u2 = Rk[:, 2]; k.add("dash", "chrome_dark", sweep([c + nf * .0147 - u1 * rr_ * .62, c + nf * .0147 + u1 * rr_ * .62], .0005, 5)); a_ = "A" if a_ == "MAX" else a_; escreve(k, "dash", "icon", a_ if a_ != "A" else "MAX", c + nf * .0149 + u2 * .0068, nf, .0040) if a_ != "A" else escreve(k, "dash", "icon", "AC", c + nf * .0149 + u2 * .0068, nf, .0048); escreve(k, "dash", "icon", b_, c + nf * .0149 - u2 * .0070, nf, .0040 if len(b_) < 5 else .0070)
    for s, tx in ((1, "piloto"), (-1, "SIC")): p_ = np.array([fz(s * .0440, zk) + .0010, s * .0440, zk + .001]); k.add("dash", "key", rbox(p_, (.0026, .0145, .0105), .0016, 2)); tx = "piloto" if tx == "SIC" else "desliga"; escreve(k, "dash", "icon", tx, p_ + nf * .0030, nf, .0075)
    linha("chrome_dark", np.linspace(-.116, .116, 40), .6760, .0008, .0002); linha("black", np.linspace(-.120, .120, 40), .7630, .0008, .0002)
    # ---------- interruptor de luz do lado esquerdo e puxador do porta-luvas
    pl = np.array([float(face(np.float64(.640), np.float64(.8180))), .640, .8180]); k.add("dash", "gloss_black", xform(lathe([(0, .005), (.030, .005), (.0335, .002), (.0335, -.006)], 48, "x"), pl)); k.add("dash", "trim_silver", xform(lathe([(.0338, .0015), (.0350, .0025), (.0364, .0010), (.0364, -.006)], 48, "x"), pl)); k.add("dash", "dash_accent", xform(lathe([(0, .013), (.0175, .013), (.0195, .010), (.0195, .003)], 40, "x"), pl)); k.add("dash", "trim_silver", xform(rbox((0, 0, 0), (.0045, .0042, .0175), .0025, 2), rot=("x", -25), move=(pl[0] + .0160, pl[1], pl[2]))); [escreve(k, "dash", "icon", sb, pl + [.0055, dy_, dz_], (1, 0, 0), .0060) for sb, dy_, dz_ in (("O", .012, .0235), ("desliga", -.0245, .010), ("cima", -.0255, -.007))]
    k.add("dash", "gloss_black", rbox((float(face(np.float64(-.375), np.float64(.776))) + .0010, -.3795, .776), (.0040, .0350, .0125), .003, 2)); k.add("dash", "dash_accent", rbox((1.500, -.302, .7665), (.010, .036, .0020), .001, 1))
    # ---------- console: abas estofadas que descem do painel, placa da alavanca, bandeja, porta-copos e apoio de braço
    ztop = lambda x: np.interp(x, [1.46, 1.560, 1.620, 1.780, 1.960, 2.12], [.668, .640, .622, .606, .600, .596]); hw = lambda x: np.interp(x, [1.48, 1.62, 1.80, 2.10, 2.40], [.140, .126, .116, .108, .104])
    def cons(x, y, z):
        F = smax(smax(np.abs(y) - hw(x), z - ztop(x), .012), smax(1.42 - x, x - 2.42, .03), .02); F = smax(F, .25 - z, .02)
        F = smax(F, -box(x, y, z, (1.885, -.040, .600), (.080, .048, .034), .010), .004); F = smax(F, -box(x, y, z, (1.930, .052, .600), (.036, .032, .040), .010), .004)
        return smin(F, smax(box(x, y, z, (2.250, 0, .668), (.150, .086, .042), .024), -9., .01), .006)
    m = mesh(cons, (1.38, -.160, .23), (2.46, .160, .74), .0070); arm, m = cut(m, lambda x, y, z: np.maximum(.640 - z, 2.090 - x), cons); top, m = cut(m, lambda x, y, z: np.maximum(np.maximum(ztop(x) - .010 - z, np.abs(y) - hw(x) + .016), np.maximum(1.440 - x, x - 1.795)), cons); k.add("console", "leather", arm); k.add("console", "gloss_black", top); k.add("console", "dash_hard", m)
    for s in (1, -1):
        q = curve([(1.500, .800), (1.538, .752), (1.556, .690), (1.590, .652), (1.660, .630), (1.780, .6150), (1.900, .6080), (2.020, .6040)], 8); yb = np.interp(q[:, 0], [1.50, 1.556, 1.66, 1.80, 2.02], [.148, .133, .1215, .1140, .1080]); ee = np.interp(np.linspace(0, 1, len(q)), [0, .12, .9, 1], [.45, 1, .9, .5]); k.add("console", "dash_soft", sweep(np.c_[q[:, 0], s * yb, q[:, 1]], ee, section=np.array([(-.012, -.012), (.010, -.014), (.0135, .000), (.010, .0095), (0, .0120), (-.010, .0095), (-.0135, .000)]), up=(0, 1, 0)))
        k.add("console", "chrome_dark", sweep(np.c_[q[4:-8, 0], s * (yb[4:-8] - .0125), q[4:-8, 1] + .0030], .0011, 6))
        xs = np.linspace(2.120, 2.380, 30); k.add("console", "stitch", sweep(np.c_[xs, np.full(30, s * .070), bis(lambda z: cons(xs, np.full(30, s * .070), z), np.full(30, .66), np.full(30, .76)) + .0002], .0008, 5))
    sx, sz = 1.672, .6170; SL = -.100; zp = lambda x: ztop(x) + .0025
    def placa_(xa, xb, ya, yb_, h_, mat, r_=.010, n_="console"): f_ = lambda x, y, z: smax(polygon(x, y, [(xa, ya), (xb, ya), (xb, yb_), (xa, yb_)], r_), np.abs(z - ztop(x)) - h_, .0010); k.add(n_, mat, mesh(f_, (xa - .015, ya - .015, .59), (xb + .015, yb_ + .015, .66), .0022))
    placa_(1.596, 1.768, -.0660, .0560, .0030, "key"); aro_ = fechado([(1.592, -.058), (1.600, -.0695), (1.764, -.0695), (1.772, -.058), (1.772, .050), (1.764, .0595), (1.600, .0595), (1.592, .050)], 5); k.add("console", "trim_silver", sweep(np.c_[aro_, zp(aro_[:, 0]) + .0012], .0021, 8, closed=True, caps=False))
    for s, ys_, T_ in ((1, .0790, ("SPORT", "desliga", "piloto", "")), (-1, -.0860, ("", "P", "P", ""))):
        for i, tx in enumerate(T_):
            xx = 1.640 + .0330 * i; pp = np.array([xx, ys_, float(zp(xx)) + .0012]); k.add("console", "key", rbox(pp, (.0152, .0118, .0030), .0016, 2)); 
            if tx: escreve(k, "console", "icon", tx, pp + [0, 0, .0036], (.12, 0, 1), .0044 if len(tx) > 1 and tx not in SIMB_ else .0085)
            k.add("console", "chrome_dark", rbox((xx + .0165, ys_, float(zp(xx)) + .0020), (.0007, .0080, .0008), .0004, 1))
    pb = np.array([1.606, -.0870, float(zp(1.606)) + .001]); k.node("start_button", pb); k.add("start_button", "trim_silver", xform(lathe([(0, .0060), (.0110, .0060), (.0128, .0045), (.0128, -.006)], 36, "z"), pb)); k.add("console", "chrome", xform(lathe([(.0135, .0020), (.0140, .0045), (.0165, .0045), (.0175, -.002)], 36, "z"), pb)); escreve(k, "start_button", "key_red", "partida", pb + [0, 0, .0063], (.02, 0, 1), .0100)
    for tx, xx, yy in (("P", 1.655, -.0530), ("R", 1.682, -.0530), ("N", 1.704, -.0530), ("D", 1.727, -.0530), ("mais", 1.716, -.0400), ("menos", 1.736, -.0400)): escreve(k, "console", "icon", tx, (xx, yy, float(ztop(xx)) + .0034), (.10, 0, 1), .0064)
    k.node("shifter", (sx, 0, sz)); hz = sz + .118
    # alavanca: bola alongada com frente metálica e miolo de couro; coifa com quatro costuras vermelhas
    kf = lambda x, y, z: smax(smax(np.abs(y) - np.interp(z - hz, [-.030, .0, .045, .075], [.0170, .0200, .0245, .0220]), np.abs(x - sx + .16 * (z - hz)) - np.interp(z - hz, [-.030, 0, .045, .075], [.0170, .0205, .0275, .0240]), .017), np.abs(z - hz - .022) - .052, .020)
    m = mesh(kf, (sx - .06, -.04, hz - .045), (sx + .05, .04, hz + .09), .0022); lat, m = cut(m, lambda x, y, z: np.maximum(np.hypot((x - sx + .16 * (z - hz)) / .8, (z - hz - .034) * .62) - .0205, .016 - np.abs(y)), kf); fr, m = cut(m, lambda x, y, z: np.maximum(np.abs(y) - .0125, hz - .010 - z), kf); k.add("shifter", "leather", lat); k.add("shifter", "leather", fr); k.add("shifter", "trim_silver", m); k.add("shifter", "chrome", xform(lathe([(.0150, -.005), (.0192, -.002), (.0192, .003), (.0150, .006)], 32, "z"), (sx + .003, 0, hz - .031)))
    lx, ly = lambda t_: np.interp(t_, [0, .25, .6, 1], [.0660, .0430, .0240, .0180]), lambda t_: np.interp(t_, [0, .25, .6, 1], [.0440, .0330, .0215, .0170]); alt_ = hz - .034 - sz; tt = lambda z: np.clip((z - sz) / alt_, 0, 1)
    coifa = lambda x, y, z: smax(((np.abs((x - sx + .006) / lx(tt(z)))**2.8 + np.abs((y - .001) / ly(tt(z)))**2.8)**(1 / 2.8) - 1) * ly(tt(z)) + .0024 * np.sin((z - sz) * 2 * np.pi / .034 + 22 * (x - sx)) * step01(0, .2, tt(z)) * step01(1, .7, tt(z)), np.maximum(z - hz + .032, sz - .010 - z), .004); m = mesh(coifa, (sx - .085, -.055, sz - .015), (sx + .075, .055, hz - .02), .0030); k.add("shifter", "leather", m)
    zz = np.linspace(sz + .004, hz - .036, 40)
    for u in (.012, .006, -.006, -.012): xb = bis(lambda x: coifa(x, np.full(40, u) * (1 - .35 * tt(zz)), zz), np.full(40, sx), np.full(40, sx + .09)); k.add("shifter", "stitch", sweep(np.c_[xb + .0002, u * (1 - .35 * tt(zz)), zz], .0007, 5))
    # freio de estacionamento elétrico, retenção, porta-copos com tampa de rolo e tomada
    hb = 1.842; zh = float(ztop(hb)); k.node("handbrake", (hb, .052, zh + .001)); k.add("handbrake", "key", rbox((hb, .052, zh + .0040), (.0190, .0165, .0055), .003, 2)); k.add("handbrake", "trim_silver", rbox((hb - .012, .052, zh + .0080), (.0070, .0165, .0035), .0018, 2)); escreve(k, "handbrake", "icon_red", "P", np.array([hb + .006, .052, zh + .0097]), (0, 0, 1), .0080)
    k.add("console", "gloss_black", rbox((hb + .040, .052, zh + .0010), (.0150, .0165, .0030), .002, 2)); escreve(k, "console", "icon", "AUTO", np.array([hb + .040, .052, zh + .0042]), (0, 0, 1), .0046)
    k.add("console", "black", *[rbox((1.810 + .0068 * i, -.040, float(ztop(1.81)) - .0090), (.0024, .0465, .0020), .001, 1) for i in range(23)]); k.add("console", "gloss_black", rbox((1.812, -.040, float(ztop(1.81)) - .0040), (.0050, .0260, .0040), .002, 2))
    k.add("console", "chrome", xform(lathe([(.0110, .0010), (.0125, .0030), (.0145, .0010)], 32, "z"), (1.930, .052, float(ztop(1.93)) - .012))); k.add("console", "black", xform(lathe([(0, 0), (.0115, 0)], 32, "z"), (1.930, .052, float(ztop(1.93)) - .012)))
    # ---------- volante, coluna e hastes
    tilt = 24; piv = np.array([1.708, DY, .888]); ax = np.array([np.cos(np.radians(tilt)), 0, np.sin(np.radians(tilt))]); poe_volante(k, volante, piv, tilt, ("emblem", "chrome"))
    for nm, sp in (("steering", False), ("steering_sport", True)):
        for s in (1, -1): k.add(nm, "alu" if sp else "key", xform(xform(mesh(lambda x, y, z: smax(box(x, y, z, (-.046, s * .118, .036), (.0030, .015, .034), .003), -(np.hypot(y - s * .098, z + .02) - .035), .004), (-.056, min(s * .08, s * .160), -.02), (-.036, max(s * .08, s * .160), .08), .004), rot=("y", -tilt)), piv))
    coluna(k, piv, ax); pedais(k); bancos(k)
from comandos import SIMB as SIMB_

# ---------- bancos: abas altas de couro com vivo vermelho e miolo xadrez
def xadrez(m, F, u, v, passo=.0700):
    """Divide a malha do miolo nas listras do tecido: fundo preto, faixas cinza que clareiam onde se cruzam e fio vermelho no meio do fundo.
    Cada divisa é um corte só, de um lado a outro da peça: listra mais fina que a malha não se perde."""
    def fatias(m, f):
        q = f(*m.v.T); c = []; o = {"cinza": [], "preto": [], "fio": []}
        for n in range(int(np.floor(q.min() / passo)), int(np.ceil(q.max() / passo)) + 1): c += [(n * passo, "preto"), (n * passo + .025, "cinza"), (n * passo + .0465, "preto"), (n * passo + .0487, "fio")]
        for a, nome in c:
            if a <= q.min(): continue
            d, m = cut(m, lambda x, y, z: f(x, y, z) - a, F)
            if len(d.f): o[nome].append(d)
            if not len(m.f): break
        if len(m.f): o["preto"].append(m)
        return o
    o = {"stitch": [], "headliner": [], "fabric": [], "fabric_dark": []}
    for a, l in fatias(m, u).items():
        for q in l:
            for b, r in fatias(q, v).items(): o["stitch" if "fio" in (a, b) else "headliner" if a == b == "cinza" else "fabric" if "cinza" in (a, b) else "fabric_dark"] += r
    return {a: merge(*b) for a, b in o.items() if b}
def banco():
    """Origem no centro do assento, x para trás; encosto deitado 20 graus."""
    from interior import rot2, bis1
    T = 20; W_ = .262; ins = .162; H_ = .625; R2 = lambda x, z: rot2(x, z, .215, .02, -T)
    def assento(x, y, z):
        a = np.abs(y); aba = step01(ins - .012, .236, a); top = .058 + .050 * aba * step01(-.262, -.150, x) - .020 * step01(-.16, -.27, x) - .010 * np.cos(np.clip(a / ins, 0, 1) * np.pi / 2) + .014 * step01(-.02, -.20, x)
        g = .010 * np.exp(-((a - ins - .003) / .0045)**2) + .0060 * np.exp(-((x + .170) / .005)**2) * (a < ins); F = smax(z - top + g, -.085 - z, .045); F = smax(F, a - W_ - .006 * step01(.02, .08, z), .045); return smax(F, np.abs(x + .012) - .276 - .022 * (1 - (y / W_)**2), .060)
    def encosto(x, y, z):
        X_, Z_ = R2(x, z); X_, Z_ = X_ - .235, Z_ - .02; a = np.abs(y); lar = np.interp(Z_, [0, .12, .34, .50, .60, .66], [.232, .250, .262, .236, .196, .170]); ii = np.interp(Z_, [0, .40, .56], [ins, ins - .010, ins - .042]); aba = step01(ii - .010, lar - .028, a) * step01(H_, .46, Z_) * step01(-.02, .10, Z_)
        fr = -.052 - .066 * aba + .012 * np.exp(-((Z_ - .19) / .13)**2) * -1 - .018 * step01(.44, .56, Z_) * step01(.18, .08, a); g = .010 * np.exp(-((a - ii - .003) / .0045)**2) * (Z_ < .505) + .008 * np.exp(-((Z_ - .505) / .005)**2) * (a < ii + .01)
        F = smax(fr - X_ + g, X_ - .056, .045); F = smax(F, a - lar, .045); return smax(F, np.abs(Z_ - H_ / 2) - H_ / 2, .060)
    def cabeca(x, y, z): X_, Z_ = R2(x, z); return smax(box(X_, y, Z_, (.207, 0, .748), (.046, .128, .088), .042), np.abs(y) - .130 + .16 * np.maximum(Z_ - .748, 0), .02)
    corpo_ = lambda x, y, z: smin(assento(x, y, z), encosto(x, y, z), .014); F = lambda x, y, z: np.minimum(corpo_(x, y, z), cabeca(x, y, z)); m = refine(mesh(F, (-.34, 0, -.11), (.62, .31, .90), .0070, half=True), F, passes=1)
    def miolo(x, y, z): X_, Z_ = R2(x, z); Z_ = Z_ - .02; ii = np.interp(Z_, [0, .40, .56], [ins, ins - .010, ins - .042]); return np.where(x < .17, np.maximum(np.maximum(np.abs(y) - ins, .025 - z), -.170 - x), np.maximum(np.maximum(np.abs(y) - ii, X_ - .250), np.maximum(Z_ - .505, .025 - z)))
    i, o = cut(m, miolo, F); i, o = mirror(i), mirror(o); X2 = lambda x, z: R2(x, z)[1]; v = lambda x, y, z: np.where(z < .10, x, X2(x, z) + .16); D = xadrez(i, F, lambda x, y, z: y + .035, v)
    vi = []; xs = np.linspace(-.262, .130, 40); ya = np.full(40, .2300); z_ = bis1(lambda z: corpo_(xs, ya, z), np.full(40, 0.), np.full(40, .2)); vi.append(np.c_[xs, ya, z_ + .0004])
    s = np.linspace(.090, .600, 60); ye = np.interp(s, [.09, .34, .46, .55, .60], [.226, .236, .206, .160, .100]); ye = np.convolve(np.pad(ye, 4, mode="edge"), np.ones(9) / 9, "valid"); th = np.radians(T)
    P_ = lambda q: (.215 + (q - 0) * np.cos(th) + (s + .02 - .02) * np.sin(th), .02 + (s + .02 - .02) * np.cos(th) - q * np.sin(th)); lo, hi = np.full(60, -.17), np.full(60, .02)
    for _ in range(34): md = (lo + hi) / 2; px, pz_ = P_(md); f = corpo_(px, ye, pz_) < 0; hi, lo = np.where(f, md, hi), np.where(f, lo, md)
    px, pz_ = P_(hi); vi.append(np.c_[px - .0004, ye, pz_]); viv = merge(*[sweep(q * [1, s_, 1], .0019, 6) for q in vi for s_ in (1, -1)])
    base = lambda x, y, z: smax(smax(np.abs(np.abs(y) - .258) - .016, polygon(x, z, [(-.215, -.075), (-.190, -.020), (.02, .000), (.20, .035), (.285, .055), (.285, -.020), (.225, -.095), (-.17, -.105)], .012), .010), -9., .01); bs = mesh(base, (-.24, .23, -.13), (.32, .29, .09), .0055); D["dash_hard"] = merge(bs, flip_y(bs), rbox((.02, .20, -.142), (.25, .018, .014), .006), rbox((.02, -.20, -.142), (.25, .018, .014), .006), rbox((.05, 0, -.095), (.20, .19, .02), .01))
    D["metal_dark"] = merge(*[rbox((.02, s_ * .20, -.160), (.27, .024, .008), .003) for s_ in (1, -1)]); D["key"] = merge(xform(rbox((0, 0, 0), (.040, .005, .011), .005, 2), rot=("y", 8), move=(-.100, .277, -.040)), xform(lathe([(0, .012), (.022, .012), (.026, .008), (.026, -.002)], 32, "y"), (.200, .274, .012))); D["metal"] = merge(*[sweep([(.418, s_ * .055, .560), (.462, s_ * .055, .700)], .0062, 10) for s_ in (1, -1)])
    return {"leather": o, "stitch": merge(D.pop("stitch"), viv), **D}
def bancos(k):
    S = banco()
    for s, yy in (("l", DY), ("r", -DY)):
        for q in [q for q in k.parts if q[0] == "seat_f" + s]: del k.parts[q]
        for mt, m in S.items(): k.add("seat_f" + s, mt, xform(m if yy > 0 else flip_y(m), (X(2.10), yy, Z(.575))))
    from interior import rot2
    dx, dz = X(3.0) - 3.0, Z(.655) - .655; i = merge(*k.parts.pop(("seat_rear", "leather_accent"))); ZR = lambda x, z: rot2(x - dx, z - dz, 3.17, .62, -24)[1]
    for mt, m in xadrez(i, None, lambda x, y, z: y + .035, lambda x, y, z: np.where(z - dz < .685, x, ZR(x, z))).items(): k.add("seat_rear", mt, m)
def teto(k):
    """Teto e para-sóis escuros, como no esportivo de verdade."""
    _teto(k); k.parts.setdefault(("structure", "fabric_dark"), []).extend(k.parts.pop(("structure", "headliner"), []))
