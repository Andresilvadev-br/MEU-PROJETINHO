"""Wolks Golfe GT 2026 — painel liso com faixa texturizada e saídas de ar de ponta a ponta, vidro preto do quadro até a porta, tela em pé de 12,9 pol.,
console preto brilhante com seletor pequeno, volante com almofada em trapézio e bancos inteiriços em dois tons, todos feitos por código."""
from cabine_comum import *
from cabine_comum import teto as _teto
from golfe19_cabine import fechado, escreve
from golfe26_rosto import badge, disco

def volante(sport):
    """Plano yz local, eixo x para o motorista: aro grosso de base reta, almofada em trapézio, braços prateados que afinam e raio de baixo em "U" vermelho com a plaqueta GT."""
    k = {}; R = .1825; t = np.linspace(0, 2 * np.pi, 121)[:-1]; y, z = R * np.sin(t), R * np.cos(t); zc = -.144; z = np.where(z < zc, zc - (zc - z) * .16, z)
    for _ in range(3): z = (np.roll(z, 1) + 2 * z + np.roll(z, -1)) / 4
    pega = np.exp(-((np.abs(np.sin(t)) - .97) / .10)**2) * (np.cos(t) > -.1); path = np.c_[np.zeros(120), y, z]; r = .0166 + (.0028 if sport else .0020) * pega; k["leather"] = sweep(path, r, 18, closed=True, caps=False, up=(1, 0, 0))
    HZ = .004; PADC = redonda([(0, .052), (.030, .0515), (.058, .0465), (.078, .0320), (.0850, .0080), (.0800, -.0160), (.0660, -.0420), (.0480, -.0640), (.030, -.0730), (0, -.0750)], 120); dome = lambda y, z: 1.05 * (y * y + .8 * (z - HZ)**2)
    pad = lambda x, y, z: smax(smax(polygon(y, z, PADC), np.abs(x + .016 + dome(y, z)) - .032, .013), -np.maximum(np.abs(polygon(y, z, PADC) + .0165) - .0009, .0127 - x - dome(y, z)), .002)
    k["dash_soft"] = mesh(pad, (-.080, -.098, -.088), (.026, .098, .066), .0016)
    BR = [(.060, .030), (.100, .0270), (.135, .0195), (.172, .0170), (.172, -.0200), (.150, -.0290), (.110, -.0440), (.060, -.0520)]
    arm = lambda x, y, z: smax(polygon(np.abs(y), z, BR, .003), np.abs(x + .0240) - .009, .006); k["dash_hard"] = mesh(arm, (-.05, -.19, -.060), (.01, .19, .050), .0026); tr, X0 = [], -.0125
    MOL = [(.074, .0300), (.104, .0268), (.138, .0200), (.1620, .0110), (.1640, -.0080), (.1500, -.0230), (.120, -.0360), (.086, -.0440), (.060, -.0505), (.056, .0300)]
    pr = lambda x, y, z: smax(polygon(np.abs(y), z, MOL, .003), np.abs(x + .0165) - .0050, .0035); tr.append(mesh(pr, (-.028, -.170, -.056), (-.006, .170, .036), .0020))
    POD = [(.0920, .0190), (.1130, .0180), (.1390, .0110), (.1530, .0010), (.1420, -.0115), (.1170, -.0200), (.0915, -.0222), (.0878, -.0010)]
    comandos(k, POD, x=-.0108)
    u = [(.0600, -.046), (.0520, -.074), (.0435, -.100), (.0370, -.122), (.0320, -.137), (.0260, -.1430), (.0140, -.1440)]; u = np.array(u + [(-a, c) for a, c in u[::-1]]); u = curve(u, 6); tr.append(sweep(np.c_[np.full(len(u), X0 - .003), u], 1, section=np.array([(-.007, -.0050), (.003, -.0050), (.0052, -.002), (.0052, .002), (.003, .0050), (-.007, .0050)]), up=(1, 0, 0)))
    k["trim_silver"] = merge(*tr); U1 = [(.0230, -.0760), (.0500, -.0760), (.0410, -.1040), (.0350, -.1235), (.0290, -.1395), (.0205, -.1395), (.0215, -.1180)]
    k["red_part"] = mesh(lambda x, y, z: smax(polygon(np.abs(y), z, U1, .002), np.abs(x + .0185) - .0055, .002), (-.028, -.056, -.145), (-.010, .056, -.070), .0018)
    pl = lambda x, y, z: smax(polygon(np.abs(y), z, [(-.001, -.1190), (.0195, -.1190), (.0185, -.1385), (-.001, -.1385)], .0015), np.abs(x + .0135) - .0030, .001); k["gloss_black"] = merge(mesh(pl, (-.020, -.024, -.143), (-.008, .024, -.115), .0010), mesh(lambda x, y, z: smax(polygon(np.abs(y), z, [(-.001, -.070), (.0225, -.070), (.0205, -.1200), (-.001, -.1200)], .002), np.abs(x + .0225) - .0060, .003), (-.035, -.028, -.126), (-.012, .028, -.064), .0020))
    gt = [np.array(q) for q in ([(.0014, .0026), (.0039, .0040), (.0074, .0040), (.0095, .0022), (.0095, -.0022), (.0074, -.0040), (.0031, -.0040), (.0019, -.0024), (.0019, -.0002), (.0053, -.0002)], [(-.0095, .0040), (-.0012, .0040)], [(-.0053, .0040), (-.0053, -.0040)])]; k["trim_silver"] = merge(k["trim_silver"], *[sweep(np.c_[np.full(len(q), -.0102), q[:, 0], q[:, 1] - .1285], .0009, 6) for q in gt])
    c = np.linspace(0, 2 * np.pi, 48, endpoint=False); k["chrome"] = sweep(np.c_[.0175 - dome(.0275 * np.cos(c), HZ + .0275 * np.sin(c)), .0285 * np.cos(c), HZ + .0285 * np.sin(c)], .0016, 8, closed=True, caps=False)
    k["emblem"] = badge(np.array([.0185, 0, HZ]), np.array([1., 0, 0]), .0225); k["gloss_black"] = merge(k["gloss_black"], disco(np.array([.0172, 0, HZ]), np.array([1., 0, 0]), .0285, .006))
    # costura cruzada por dentro do aro
    i = np.arange(3, 118); m = (np.abs(np.cos(t[i])) < 1.1) & ~((np.abs(np.sin(t[i])) > .93) & (z[i] < .034) & (z[i] > -.046)) & ~((np.abs(y[i]) < .045) & (z[i] < 0)); i = i[m]; d = np.gradient(path, axis=0); d /= np.linalg.norm(d, axis=1)[:, None]; dentro_ = -path / np.linalg.norm(path, axis=1)[:, None]; o = []
    for j in i:
        for f in (0, .5):
            p = path[j] + (path[(j + 1) % 120] - path[j]) * f
            for s in (1, -1): a_, b_ = dentro_[j] * np.cos(-.10) + np.array([1., 0, 0]) * np.sin(-.10), dentro_[j] * np.cos(.28) + np.array([1., 0, 0]) * np.sin(.28); o.append(sweep([p + a_ * (r[j] + .0003) - d[j] * s * .0020, p + b_ * (r[j] + .0003) + d[j] * s * .0020], .00062, 4))
    k["stitch"] = merge(*o)
    if sport: k["stitch_light"] = sweep(path[[118, 119, 0, 1, 2]], r[0] + .0006, 16, up=(1, 0, 0))
    return k


# contornos medidos nas fotos, já com o motorista na esquerda (y positivo)
QD = [(.166, .9190), (.520, .9165), (.690, .9080), (.7050, .9230), (.6750, .9560), (.6050, .9900), (.5200, 1.0160), (.4400, 1.0270), (.3000, 1.0270), (.2500, 1.0210), (.200, 1.0090), (.166, .9880)]       # vidro do quadro até a porta
VA = [(-.7010, .8710), (-.6850, .8760), (.1500, .8760), (.1560, .8700), (.1500, .8420), (-.5600, .8420), (-.6600, .8510)]          # saída de ar do carona até a coluna de direção
VB = [(.5500, .8760), (.6880, .8760), (.7020, .8700), (.6900, .8560), (.6500, .8440), (.5500, .8420), (.5440, .8480), (.5440, .8700)]      # saída do motorista, junto da porta
def painel(k):
    wrap = lambda y: .085 * (np.abs(y) / .74)**2.4; W = .752; desce = lambda y: .022 * step01(.52, .78, np.abs(y))
    prof = [(1.13, .955), (1.30, .981), (1.410, .984), (1.452, .974), (1.4760, .952), (1.4850, .9230), (1.5120, .8800), (1.5150, .8760), (1.5150, .8420), (1.5260, .8380), (1.5240, .8290), (1.5080, .8150), (1.4960, .785), (1.476, .715), (1.430, .660), (1.34, .640), (1.13, .640)]
    qd = lambda y, z: polygon(y, z + desce(y), QD, .003); va = lambda y, z: np.minimum(polygon(y, z + desce(y), VA, .003), polygon(y, z + desce(y), VB, .003))
    topo = [(.14, .990), (.18, 1.022), (.26, 1.043), (.37, 1.049), (.46, 1.044), (.54, 1.030), (.62, 1.004), (.70, .966), (.75, .935)]
    beira = lambda y: np.interp(y, [.16, .37, .50, .70], [1.540, 1.552, 1.548, 1.545])
    FIN = lambda x, y, z: smax(np.abs(y) - .1270, polygon(x, z, [(1.36, .600), (1.52, .600), (1.600, .688), (1.5920, .700), (1.5270, .8080), (1.5180, .8190), (1.36, .8200)], .005), .010)
    def dash(x, y, z):
        X_ = x + wrap(y); F = smax(polygon(X_, z + desce(y), prof, .008), np.abs(y) - W, .02); F = smax(F, 1.168 - x, .010); alto = np.interp(y, *zip(*topo))
        F = smin(F, smax(smax(smax(.150 - y, y - .728, .012), z - alto, .014), polygon(X_, z, [(1.24, .90), (1.47, .905), (1.4860, .9180), (1.5320, 1.010), (1.5420, 1.060), (1.36, 1.050), (1.24, .960)], .010), .014), .016)      # capuz do quadro, que desce até a porta
        F = smin(F, smax(np.abs(y - DY) - .20, polygon(x, z, [(1.40, .67), (1.500, .705), (1.512, .815), (1.42, .84)]), .03), .03); F = smin(F, FIN(x, y, z), .006)
        F = smax(F, -smax(qd(y, z), 1.4600 - X_ + .20 * (z - .92), .004), .003); F = smax(F, -smax(va(y, z), 1.4780 - X_, .004), .002)
        F = smax(F, -smax(np.abs(y) - .0980, polygon(x, z, [(1.440, .7020), (1.440, .7760), (1.4600, .7860), (1.80, .7860), (1.80, .7020)], .004), .006), .003)          # porta-objetos aberto do console
        pl = np.maximum(np.abs(y + .430) - np.interp(z, [.68, .81], [.215, .255]), np.abs(z - .744) - .062); F = F + .005 * np.exp(-(np.abs(pl) / .0028)**2) * (X_ > 1.40)          # porta-luvas
        return smax(F, -smax(box(x, y, z, (1.500, -.330, .772), (.026, .042, .011), .006), -9., .003), .003)
    m = refine(mesh(dash, (1.05, -.785, .600), (1.62, .785, 1.075), .0050), dash, passes=1); atras = lambda x, y: 1.41 - x - wrap(y)
    vid, m = cut(m, lambda x, y, z: np.maximum(qd(y, z) + .002, atras(x, y)), dash); fl, m = cut(m, lambda x, y, z: np.maximum(va(y, z) + .001, atras(x, y)), dash)
    glo, m = cut(m, lambda x, y, z: np.maximum(np.maximum(np.abs(y) - .1290, z - .8180), 1.435 - x), dash); band, glo = cut(glo, lambda x, y, z: np.maximum(np.maximum(np.abs(y) - .0965, z - .7065), np.maximum(.690 - z, x - 1.578)), dash); tras_, glo = cut(glo, lambda x, y, z: np.maximum(np.maximum(np.abs(y) - .0960, np.abs(z - .7440) - .0400), x - 1.4460), dash)
    tx, m = cut(m, lambda x, y, z: np.maximum(np.maximum(z + desce(y) - .9170, .8780 - z - desce(y)), atras(x, y) + .02), dash); fri, m = cut(m, lambda x, y, z: np.maximum(np.maximum(np.maximum(z + desce(y) - .8400, .8295 - z - desce(y)), atras(x, y) + .02), np.minimum(np.maximum(y - .156, -.700 - y), np.maximum(.543 - y, y - .702))), dash); up, low = cut(m, lambda x, y, z: .834 - z - desce(y), dash)
    for mt, q in (("gloss_black", merge(vid, glo)), ("black", fl), ("trim_silver", merge(fri, band, tras_)), ("chrome_dark", tx), ("dash_soft", up), ("dash_hard", low)): k.add("dash", mt, q)
    face = lambda y, z, off=0.: bis(lambda x: dash(x, y, z), np.full(np.shape(y), 1.20), np.full(np.shape(y), 1.70)) + off
    def linha(mat, y, z, r, off=.0): y, z = np.broadcast_arrays(np.asarray(y, float), np.asarray(z, float)); k.add("dash", mat, sweep(np.stack([face(y, z, off), y, z], -1), r, 8))
    y = np.linspace(-.735, .735, 150); linha("icon_red", y, .9195 - desce(y), .0010, .0003)          # fio de luz ambiente
    for i in range(9): linha("dash_accent", y, .8830 + .0040 * i - desce(y), .0006, .0001)          # relevo fino da faixa
    # ---------- saídas de ar: moldura, aletas, barra clara do meio e puxadores
    for P, a0, a1, px in ((VA, -.690, .146, (-.500, -.110, .100)), (VB, .552, .688, (.620,))):
        q = fechado(P, 5); k.add("dash", "chrome", sweep(np.c_[face(q[:, 0] * 1.0, q[:, 1] - desce(q[:, 0]) + .0030 * np.sign(q[:, 1] - .859), .0004), q[:, 0], q[:, 1] - desce(q[:, 0])], .0013, 6, closed=True, caps=False)); xv = lambda yy: 1.5110 - wrap(yy)
        for zz, mt, rr in ((.8500, "black", .0010), (.8590, "chrome", .0022), (.8680, "black", .0010)):
            q = np.linspace(a0 + (.045 if zz < .855 and a0 < 0 else 0), a1, 80 if a0 < 0 else 20); k.add("dash", "black", sweep(np.c_[xv(q) - .013, q, zz - desce(q)], 1, section=np.array([(-.0011, -.012), (.0011, -.012), (.0011, .012), (-.0011, .012)])[:, ::-1], up=(0, 0, 1))); k.add("dash", mt, sweep(np.c_[xv(q), q, zz - desce(q)], rr, 8))
        for p_ in px: k.add("dash", "gloss_black", rbox((xv(p_) + .003, p_, .8590 - float(desce(np.float64(p_)))), (.0055, .0220, .0042), .0022, 2)); k.add("dash", "chrome", rbox((xv(p_) + .0090, p_, .8590 - float(desce(np.float64(p_)))), (.0010, .0180, .0010), .0008, 2))
        for q in np.arange(a0 + .03, a1 - .01, .021): k.add("dash", "black", rbox((float(xv(np.float64(q))) - .030, q, .8590 - float(desce(np.float64(q)))), (.012, .0010, .0150), .0006, 1))
    n = np.array([1., 0, .10]); n /= np.linalg.norm(n); c = np.array([1.5200, 0, .8590]); k.add("dash", "gloss_black", oriented_box(c - [.018, 0, 0], n, (0, 0, 1), (.0220, .0520, .0225), .003)); f = lambda y_, z_: np.array([1.5245 - .10 * (z_ - .859), y_, z_])      # teclas de atalho com pisca-alerta
    for T_, y_, z_ in (("ASSIST", .030, .8690), ("CLIMA", -.030, .8690), ("MENU", .030, .8490), ("MODE", -.030, .8490)): escreve(k, "dash", "icon", T_, f(y_, z_), n, .0030)
    k.add("dash", "key", oriented_box(f(0, .8485) - [.0010, 0, 0], n, (0, 0, 1), (.0016, .0120, .0085), .0015)); k.add("dash", "red_part", *[sweep([f(a * h_, .8480 + b * h_) + [.0012, 0, 0] for a, b in ((-1, -.62), (1, -.62), (0, 1.0))], .0007, 5, closed=True, caps=False) for h_ in (.0066, .0036)])
    # ---------- quadro digital e luzes por toque, no vidro preto
    n = np.array([1., 0, .20]); n /= np.linalg.norm(n); c = np.array([1.4760, DY, .9710]); k.add("dash", "gloss_black", oriented_box(c, n, (0, 0, 1), (.0050, .1420, .0480), .006)); k.node("screen_cluster", c + n * .0062, size=[.2660, .0900], tilt=float(np.degrees(np.arctan2(n[2], n[0]))))
    vx = lambda y_, z_: np.array([float(face(np.float64(y_), np.float64(z_))) + .0008, y_, z_]); nl = np.array([1., 0, .20]); q = fechado([(.5550, .9200), (.6420, .9180), (.6580, .9290), (.6420, .9560), (.6050, .9700), (.5560, .9720), (.5470, .9620), (.5470, .9290)], 5); q = np.c_[q[:, 0], q[:, 1] - desce(q[:, 0])]; k.add("dash", "chrome_dark", sweep(np.c_[face(q[:, 0], q[:, 1], .0004), q], .0009, 6, closed=True, caps=False))
    for sb, y_, z_ in (("cima", .6250, .9470), ("AUTO", .5980, .9560), ("MODE", .6000, .9380), ("cima", .5680, .9450), ("vidro", .6330, .9270), ("vidro", .5680, .9260)): escreve(k, "dash", "icon", sb, vx(y_, z_ - float(desce(np.float64(y_)))), nl, .0036 if len(sb) == 4 and sb.isupper() else .0085)
    # ---------- tela central em pé, moldura clara e barra de toque para o ar
    n1 = np.array([1., 0, .13]); n1 /= np.linalg.norm(n1); w1 = np.array([-n1[2], 0, n1[0]]); c = np.array([1.5160, 0, .9930]); MX = [(-.1575, -.0800), (-.1480, -.0960), (.1480, -.0960), (.1575, -.0800), (.1575, .0900), (.1510, .0965), (-.1510, .0965), (-.1575, .0900)]
    loc = lambda a_, b_, o_=0.: c + n1 * o_ + w1 * b_ + np.array([0, a_, 0]); L_ = lambda x, y, z: ((x - c[0]) * n1[0] + (z - c[2]) * n1[2], y, (x - c[0]) * w1[0] + (z - c[2]) * w1[2])
    def tela(x, y, z): a_, b_, d_ = L_(x, y, z); return smax(polygon(b_, d_, MX, .002), np.abs(a_) - .0080, .003)
    k.add("dash", "gloss_black", mesh(tela, (1.485, -.166, .885), (1.545, .166, 1.100), .0036)); q = fechado(MX, 5); k.add("dash", "trim_silver", sweep(np.array([loc(a_, b_, .0040) for a_, b_ in q]), 1, section=np.array([(-.0045, -.0010), (.0040, -.0010), (.0048, .0008), (.0030, .0024), (-.0045, .0024)]), closed=True, caps=False, up=tuple(n1)))
    k.add("dash", "dash_hard", mesh(lambda x, y, z: smax(smax(np.abs(y) - .070, np.abs(z - .950) - .050, .01), np.abs(x - 1.470) - .042, .01), (1.41, -.09, .88), (1.53, .09, 1.02), .006)); k.node("screen_center", loc(0, .0115, .0088), size=[.2900, .1560], tilt=float(np.degrees(np.arctan2(n1[2], n1[0]))))
    for a_, b_, mt in ((.1260, .1010, "icon"), (.0990, .0740, "icon_red"), (.0560, -.0560, "icon"), (-.0740, -.0990, "icon"), (-.1010, -.1260, "icon_red")): k.add("dash", mt, sweep([loc(a_, -.0815, .0082), loc(b_, -.0815, .0082)], .0006, 5))
    # ---------- luzes, grelha do para-brisa e puxador do porta-luvas
    y = np.linspace(-.56, .56, 110); k.add("dash", "black", sweep(np.c_[1.215 - wrap(y), y, bis(lambda z: dash(1.215 - wrap(y), y, z), np.full(110, .88), np.full(110, 1.09)) - .0002], 1, section=np.array([(-.006, -.001), (.006, -.001), (.006, .0008), (-.006, .0008)])[:, ::-1], up=(0, 0, 1)))
    for s in (1, -1): q = np.linspace(.590, .715, 14); k.add("dash", "black", *[sweep(np.c_[1.320 + .012 * i - wrap(q), s * q, bis(lambda z: dash(1.320 + .012 * i - wrap(q), s * q, z), np.full(14, .88), np.full(14, 1.06)) - .0002], 1, section=np.array([(-.0035, -.001), (.0035, -.001), (.0035, .0008), (-.0035, .0008)])[:, ::-1], up=(0, 0, 1)) for i in range(4)])
    k.add("dash", "dash_accent", rbox((1.500, -.330, .7640), (.010, .036, .0020), .001, 1)); k.add("dash", "trim_silver", rbox((1.5080, -.330, .7840), (.0020, .034, .0016), .001, 1))
    # ---------- console: laterais macias, tampo preto brilhante com fio claro em volta do seletor
    ztop = lambda x: np.interp(x, [1.46, 1.590, 1.604, 1.880, 1.960, 2.12], [.692, .692, .688, .628, .612, .598]); hw = lambda x: np.interp(x, [1.48, 1.60, 1.88, 2.10, 2.40], [.126, .126, .112, .106, .104])
    SL, CP = (1.722, -.0480), (1.985, 0.)
    def cons(x, y, z):
        F = smax(smax(np.abs(y) - hw(x), z - ztop(x), .008), smax(1.42 - x, x - 2.42, .03), .02); F = smax(F, .25 - z, .02)
        F = smax(F, -box(x, y, z, (SL[0], SL[1], .670), (.082, .0230, .040), .006), .003); F = smax(F, -box(x, y, z, (CP[0], CP[1], .610), (.074, .076, .062), .024), .004)
        return smin(F, smax(box(x, y, z, (2.255, 0, .668), (.145, .086, .042), .024), -9., .01), .006)
    m = refine(mesh(cons, (1.38, -.160, .23), (2.46, .160, .74), .0052), cons, passes=1)
    arm, m = cut(m, lambda x, y, z: np.maximum(.640 - z, 2.095 - x), cons); top, m = cut(m, lambda x, y, z: np.maximum(np.maximum(ztop(x) - .012 - z, np.abs(y) - hw(x) - .002), np.maximum(1.440 - x, x - 1.893)), cons); poc, m = cut(m, lambda x, y, z: np.maximum(np.maximum(np.abs(x - SL[0]) - .090, np.abs(y - SL[1]) - .030), np.maximum(z - ztop(x) + .010, .60 - z)), cons); cop, m = cut(m, lambda x, y, z: np.maximum(np.maximum(np.abs(x - CP[0]) - .080, np.abs(y) - .082), np.maximum(z - ztop(x) + .004, .52 - z)), cons)
    for mt, q in (("leather", arm), ("gloss_black", top), ("trim_silver", poc), ("black", cop), ("dash_hard", m)): k.add("console", mt, q)
    zp = lambda x: ztop(x) + .0008; tampo = lambda P, r, mt, no="console", o=.0: k.add(no, mt, sweep(np.c_[P, zp(P[:, 0]) + o], r, 8, closed=True, caps=False))
    tampo(fechado([(1.628, -.0780), (1.640, -.0900), (1.846, -.0830), (1.858, -.0720), (1.858, .0720), (1.846, .0830), (1.640, .0900), (1.628, .0780)], 6), .0016, "chrome"); q = fechado([(1.910, -.0700), (1.925, -.0830), (2.045, -.0810), (2.060, -.0680), (2.060, .0680), (2.045, .0810), (1.925, .0830), (1.910, .0700)], 6); tampo(q, .0040, "trim_silver", o=.0006)
    for s in (1, -1):          # filete claro que desce pela borda do console
        q = curve([(1.532, .8080), (1.566, .7560), (1.600, .7000), (1.640, .6830), (1.760, .6555), (1.880, .6300)], 8); k.add("console", "chrome_dark", sweep(np.c_[q[:, 0], s * (np.interp(q[:, 0], [1.53, 1.60, 1.88], [.1262, .1262, .1122])), q[:, 1]], .0016, 6)); xs = np.linspace(2.125, 2.380, 30); k.add("console", "stitch", sweep(np.c_[xs, np.full(30, s * .070), bis(lambda z: cons(xs, np.full(30, s * .070), z), np.full(30, .66), np.full(30, .76)) + .0002], .0008, 5))
    for y_ in (-.018, .018): k.add("dash", "chrome_dark", rbox((1.4480, y_, .7770), (.0020, .0060, .0022), .0010, 2))          # tomadas USB-C
    k.add("console", "trim_silver", sweep([(1.5990, -.060, .6935), (1.5990, .060, .6935)], .0016, 8)); k.add("console", "metal", sweep([(1.915, y_, .6050) for y_ in np.linspace(-.066, .066, 4)], .0030, 8)); r_ = np.linspace(0, 2 * np.pi, 40, endpoint=False); k.add("console", "chrome_dark", *[sweep(np.c_[CP[0] + .0345 * np.cos(r_), y_ + .0345 * np.sin(r_), np.full(40, .588)], .0022, 6, closed=True, caps=False) for y_ in (-.037, .037)])
    nc = np.array([.21, 0, 1.]); nc /= np.linalg.norm(nc); exc = np.array([nc[2], 0, -nc[0]]); base = lambda x_, y_, h_=0.: np.array([x_, y_, float(ztop(x_))]) + nc * h_; YS = .0330
    def tc(no, mt, x_, half, h_, r=.0018): k.add(no, mt, oriented_box(base(x_, YS, h_), nc, tuple(exc), half, r))          # tecla deitada no tampo: meia altura, meia largura, meio comprimento
    k.node("start_button", base(1.6620, YS)); tc("start_button", "trim_silver", 1.6620, (.0035, .0175, .0105), .0015); escreve(k, "start_button", "key_red", "partida", base(1.6620, YS, .0052), nc, .0095)
    tc("console", "key", 1.6880, (.0030, .0175, .0130), .0010); escreve(k, "console", "icon", "P", base(1.6880, YS, .0042), nc, .0080)
    k.add("console", "black", oriented_box(base(1.7330, YS, -.0020), nc, tuple(exc), (.0030, .0190, .0300), .002)); k.node("shifter", base(1.7330, YS)); sel = lambda x, y, z: (lambda a_, b_, d_: smax(smax(np.abs(b_) - .0150 + .10 * a_, np.abs(d_) - .0165 - .20 * np.maximum(.012 - a_, 0), .004), np.abs(a_ - .0110) - .0125 - .25 * np.maximum(-d_, 0), .005))((x - 1.7330) * nc[0] + (z - float(ztop(1.7330))) * nc[2], y - YS, (x - 1.7330) * exc[0] + (z - float(ztop(1.7330))) * exc[2])
    m = mesh(sel, (1.700, YS - .024, .640), (1.766, YS + .024, .710), .0018); a_, m = cut(m, lambda x, y, z: (x - 1.7330) * exc[0] + (z - float(ztop(1.7330))) * exc[2] - .0100, sel); k.add("shifter", "gloss_black", a_); k.add("shifter", "trim_silver", m); [escreve(k, "shifter", "icon", tx_, base(1.7330 + d_, YS, .0262 - .10 * abs(d_)), nc, .0052) for tx_, d_ in (("R", -.0100), ("N", -.0015), ("D", .0070))]
    k.node("handbrake", base(1.7880, YS)); tc("handbrake", "key", 1.7880, (.0045, .0185, .0130), .0020); tc("handbrake", "trim_silver", 1.8010, (.0040, .0185, .0012), .0028, .0008); escreve(k, "handbrake", "icon_red", "P", base(1.7860, YS, .0066), nc, .0085); tc("console", "key", 1.8200, (.0040, .0185, .0120), .0015); escreve(k, "console", "icon", "AUTO", base(1.8165, YS, .0057), nc, .0042); escreve(k, "console", "icon", "P", base(1.8240, YS, .0057), nc, .0052)
    # ---------- volante, coluna e hastes
    tilt = 24; piv = np.array([1.708, DY, .888]); ax = np.array([np.cos(np.radians(tilt)), 0, np.sin(np.radians(tilt))]); poe_volante(k, volante, piv, tilt, ("emblem", "chrome"))
    for nm, sp in (("steering", False), ("steering_sport", True)):
        for s in (1, -1): k.add(nm, "alu" if sp else "key", xform(xform(mesh(lambda x, y, z: smax(box(x, y, z, (-.046, s * .122, .038), (.0030, .017, .034), .003), -(np.hypot(y - s * .100, z + .02) - .035), .004), (-.056, min(s * .08, s * .160), -.02), (-.036, max(s * .08, s * .160), .08), .004), rot=("y", -tilt)), piv))
    coluna(k, piv, ax); pedais(k); bancos(k)

# ---------- bancos inteiriços: apoio de cabeça junto do encosto, ombros claros, miolo preto em gomos e vivo vermelho
def banco():
    """Origem no centro do assento, x para trás; encosto deitado 20 graus."""
    from interior import rot2, bis1
    T = 20; W_ = .262; ins = .160; H_ = .815; R2 = lambda x, z: rot2(x, z, .215, .02, -T); gomo = lambda q, p: .0055 * np.exp(-((np.abs((q + p / 2) % p - p / 2)) / .0042)**2)
    def assento(x, y, z):
        a = np.abs(y); aba = step01(ins - .012, .236, a); top = .058 + .050 * aba * step01(-.262, -.150, x) - .020 * step01(-.16, -.27, x) - .010 * np.cos(np.clip(a / ins, 0, 1) * np.pi / 2) + .014 * step01(-.02, -.20, x)
        g = .009 * np.exp(-((a - ins - .003) / .0045)**2) + gomo(x + .19, .052) * (a < ins) * (x > -.20); F = smax(z - top + g, -.085 - z, .045); F = smax(F, a - W_ - .006 * step01(.02, .08, z), .045); return smax(F, np.abs(x + .012) - .276 - .022 * (1 - (y / W_)**2), .060)
    meio = lambda Z_: np.interp(Z_, [0, .30, .42, .485], [ins, ins - .012, ins - .034, ins - .062])
    def encosto(x, y, z):
        X_, Z_ = R2(x, z); X_, Z_ = X_ - .235, Z_ - .02; a = np.abs(y); lar = np.interp(Z_, [0, .12, .34, .46, .54, .60, .66, .74, .81], [.232, .250, .264, .252, .216, .168, .142, .134, .118]); ii = meio(Z_); aba = step01(ii - .010, lar - .028, a) * step01(.600, .44, Z_) * step01(-.02, .10, Z_)
        fr = -.052 - .066 * aba - .012 * np.exp(-((Z_ - .19) / .13)**2) - .026 * step01(.56, .68, Z_) * step01(.13, .05, a); g = .009 * np.exp(-((a - ii - .003) / .0045)**2) * (Z_ < .485) + .007 * np.exp(-((Z_ - .487) / .0045)**2) * (a < ii + .01) + gomo(Z_ - .02, .052) * (a < ii) * (Z_ < .480)
        F = smax(fr - X_ + g, X_ - .056 + .030 * step01(.50, .78, Z_), .042); F = smax(F, a - lar, .040); return smax(F, np.abs(Z_ - H_ / 2) - H_ / 2, .050)
    F = lambda x, y, z: smin(assento(x, y, z), encosto(x, y, z), .014); m = refine(mesh(F, (-.34, 0, -.11), (.66, .31, .90), .0066, half=True), F, passes=1)
    def miolo(x, y, z): X_, Z_ = R2(x, z); Z_ = Z_ - .02; ii = meio(Z_); return np.where(x < .17, np.maximum(np.maximum(np.abs(y) - ins, .025 - z), -.235 - x), np.maximum(np.maximum(np.abs(y) - ii, X_ - .250), np.maximum(Z_ - .485, .025 - z)))
    def claro(x, y, z):      # ombros, apoio de cabeça e canto da frente das abas do assento
        X_, Z_ = R2(x, z); Z_ = Z_ - .02; a = np.abs(y); ombro = np.maximum(.315 + .55 * np.maximum(a - .20, 0) - Z_, X_ - .232); frente = np.maximum(np.maximum(ins + .004 - a, x + .040 - .5 * (a - ins)), .040 - z); return np.where(x < .17, frente, ombro)
    i, o = cut(m, miolo, F); cl, o = cut(o, claro, F); D = {"fabric_dark": mirror(i), "leather_accent": mirror(cl)}
    vi = []; xs = np.linspace(-.262, .130, 40); ya = np.full(40, .2300); z_ = bis1(lambda z: assento(xs, ya, z), np.full(40, 0.), np.full(40, .2)); vi.append(np.c_[xs, ya, z_ + .0004])
    s = np.linspace(.090, .770, 80); ye = np.interp(s, [.09, .34, .46, .54, .60, .66, .74, .77], [.226, .238, .226, .192, .148, .124, .116, .104]); ye = np.convolve(np.pad(ye, 4, mode="edge"), np.ones(9) / 9, "valid"); th = np.radians(T); P_ = lambda q: (.215 + q * np.cos(th) + s * np.sin(th), .02 + s * np.cos(th) - q * np.sin(th)); lo, hi = np.full(80, -.17), np.full(80, .02)
    for _ in range(34): md = (lo + hi) / 2; px, pz_ = P_(md); f = encosto(px, ye, pz_) < 0; hi, lo = np.where(f, md, hi), np.where(f, lo, md)
    px, pz_ = P_(hi); vi.append(np.c_[px - .0004, ye, pz_]); viv = merge(*[sweep(q * [1, s_, 1], .0019, 6) for q in vi for s_ in (1, -1)])
    # letreiro GT bordado no alto do encosto
    gt = [np.array(q) for q in ([(.0014, .0026), (.0039, .0040), (.0074, .0040), (.0095, .0022), (.0095, -.0022), (.0074, -.0040), (.0031, -.0040), (.0019, -.0024), (.0019, -.0002), (.0053, -.0002)], [(-.0095, .0040), (-.0012, .0040)], [(-.0053, .0040), (-.0053, -.0040)])]; bo = []
    for q in gt:
        q = np.concatenate([np.linspace(q[i_], q[i_ + 1], 5) for i_ in range(len(q) - 1)]) * 3.4; Zq = .560 + q[:, 1]; q = q * [-1, 1]; lo, hi = np.full(len(q), -.17), np.full(len(q), .02); PQ = lambda u_: (.215 + u_ * np.cos(th) + Zq * np.sin(th), .02 + Zq * np.cos(th) - u_ * np.sin(th))
        for _ in range(34): md = (lo + hi) / 2; ax_, az_ = PQ(md); f = encosto(ax_, q[:, 0], az_) < 0; hi, lo = np.where(f, md, hi), np.where(f, lo, md)
        ax_, az_ = PQ(hi); bo.append(sweep(np.c_[ax_ - .0004, q[:, 0], az_], .0021, 6))
    base = lambda x, y, z: smax(smax(np.abs(np.abs(y) - .258) - .016, polygon(x, z, [(-.215, -.075), (-.190, -.020), (.02, .000), (.20, .035), (.285, .055), (.285, -.020), (.225, -.095), (-.17, -.105)], .012), .010), -9., .01); bs = mesh(base, (-.24, .23, -.13), (.32, .29, .09), .0055); D["dash_hard"] = merge(bs, flip_y(bs), rbox((.02, .20, -.142), (.25, .018, .014), .006), rbox((.02, -.20, -.142), (.25, .018, .014), .006), rbox((.05, 0, -.095), (.20, .19, .02), .01))
    D["metal_dark"] = merge(*[rbox((.02, s_ * .20, -.160), (.27, .024, .008), .003) for s_ in (1, -1)]); D["key"] = merge(xform(rbox((0, 0, 0), (.040, .005, .011), .005, 2), rot=("y", 8), move=(-.100, .277, -.040)), xform(rbox((0, 0, 0), (.011, .005, .017), .005, 2), rot=("y", 8), move=(-.030, .277, -.034)), xform(lathe([(0, .012), (.020, .012), (.024, .008), (.024, -.002)], 32, "y"), (.200, .274, .012)))
    return {"leather": mirror(o), "stitch": merge(viv, *bo), **D}
def bancos(k):
    S = banco()
    for s, yy in (("l", DY), ("r", -DY)):
        for q in [q for q in k.parts if q[0] == "seat_f" + s]: del k.parts[q]
        for mt, m in S.items(): k.add("seat_f" + s, mt, xform(m if yy > 0 or mt == "stitch" else flip_y(m), (X(2.10), yy, Z(.575))))
    from interior import rot2
    dx, dz = X(3.0) - 3.0, Z(.655) - .655; i, o = merge(*k.parts.pop(("seat_rear", "leather_accent"))), merge(*k.parts.pop(("seat_rear", "leather"))); ZR = lambda x, z: rot2(x - dx, z - dz, 3.17, .62, -24)
    def claro(x, y, z): X_, Z_ = ZR(x, z); a = np.abs(np.abs(y) - .38); return np.maximum(np.maximum(.98 - Z_, X_ - 3.20), np.abs(y) * 0 + .16 - np.abs(y))
    c, o = cut(o, claro, None); k.add("seat_rear", "leather", o); k.add("seat_rear", "leather_accent", c); k.add("seat_rear", "fabric_dark", i)
def teto(k):
    """Teto e para-sóis escuros, como no esportivo de verdade."""
    _teto(k); k.parts.setdefault(("structure", "fabric_dark"), []).extend(k.parts.pop(("structure", "headliner"), []))
