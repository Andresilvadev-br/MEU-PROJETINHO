"""Jipe Compasso — painel com faixa acolchoada e friso cromado, tela vertical flutuante, console inclinado e volante de três raios."""
from cabine_comum import *
from cabine_comum import teto
import re

def volante(sport):
    """Volante redondo no plano yz local, eixo x para o motorista: almofada larga, braços com moldura prateada e raio inferior em "U"."""
    k = {}; R = .186; t = np.linspace(0, 2 * np.pi, 97)[:-1]; y, z = R * np.sin(t), R * np.cos(t); z = np.where((z < -.158) & bool(sport), -.158 - (-.158 - z) * .25, z); path = np.c_[np.zeros(96), y, z]; r = .0158 + (.0022 if sport else .0008) * (np.abs(np.sin(t)) > .72); k["leather"] = sweep(path, r, 16, closed=True, caps=False, up=(1, 0, 0))
    padp = [(-.001, .054), (.050, .052), (.074, .044), (.082, .028), (.080, -.002), (.066, -.030), (.040, -.052), (-.001, -.056)]
    pad = lambda x, y, z: smax(polygon(np.abs(y), z, padp, .006), np.abs(x + .016 + 1.6 * (y * y + z * z)) - .031, .014)
    arm = lambda x, y, z: smax(polygon(np.abs(y), z, [(.06, .034), (.120, .036), (.180, .030), (.180, -.010), (.130, -.024), (.06, -.026)], .003), np.abs(x + .022) - .010, .006)
    leg = lambda x, y, z: smax(smax(polygon(np.abs(y), z, [(-.001, -.04), (.062, -.026), (.056, -.090), (.050, -.172), (-.001, -.172)], .002), -polygon(np.abs(y), z, [(-.001, -.066), (.034, -.066), (.028, -.146), (-.001, -.146)], .010), .003), np.abs(x + .024) - .008, .005)
    k["dash_soft"] = mesh(pad, (-.075, -.105, -.08), (.03, .105, .085), .0042); k["dash_hard"] = merge(mesh(arm, (-.05, -.20, -.05), (.01, .20, .06), .0042), mesh(leg, (-.05, -.080, -.186), (.01, .080, 0), .0042)); tr, b, X0 = [], [], -.0105
    for s in (1, -1):
        o = curve([(.086, .034), (.124, .0355), (.166, .030), (.176, .012), (.160, -.012), (.130, -.024), (.092, -.026)], 6); tr.append(sweep(np.c_[np.full(len(o), X0), s * o[:, 0], o[:, 1]], .0030, 8)); o = curve([(.050, -.066), (.045, -.110), (.040, -.150)], 6); tr.append(sweep(np.c_[np.full(len(o), X0 - .001), s * o[:, 0], o[:, 1]], .0046, 8))
        for yy, zz, w_ in ((.108, .018, .012), (.134, .018, .010), (.156, .016, .008), (.108, -.002, .012), (.134, -.002, .010), (.155, -.001, .008)): b.append(rbox((-.0112, s * yy, zz), (.0022, w_, .0076), .0018, 2))
    o = curve([(-.040, -.150), (-.024, -.160), (.024, -.160), (.040, -.150)], 6); tr.append(sweep(np.c_[np.full(len(o), X0 - .001), o], .0046, 8)); k["trim_silver"] = merge(*tr); k["dash_accent"] = merge(*b)
    k["gloss_black"] = rbox((.0115, 0, .008), (.0022, .034, .0098), .0018, 2); q = np.array([(.030, .0118), (-.030, .0118), (-.036, .006), (-.036, -.006), (-.030, -.0118), (.030, -.0118), (.036, -.006), (.036, .006)]); k["emblem"] = sweep(np.c_[np.full(8, .0135), q[:, 0], q[:, 1] + .008], .0018, 6, closed=True, caps=False)
    if sport: k["stitch_light"] = sweep(path[[94, 95, 0, 1, 2]], r[0] + .0006, 16, up=(1, 0, 0))
    return k

def painel(k):
    wrap = lambda y: .085 * (np.abs(y) / .74)**2.2; cowl = lambda y: step01(.255, .190, np.abs(y - DY)); W = .757
    prof = [(1.26, 1.112), (1.44, 1.144), (1.590, 1.143), (1.640, 1.131), (1.646, 1.118), (1.628, 1.104), (1.628, 1.070), (1.648, 1.058), (1.668, 1.010), (1.664, .955), (1.646, .926), (1.632, .918), (1.640, .905), (1.632, .840), (1.590, .775), (1.50, .735), (1.26, .735)]
    VENT = [(-.600, 1.0865, .098, .0135), (.632, 1.0865, .070, .0135)]; tz = lambda z: np.interp(z, [.945, .960, 1.010, 1.020], [.078, .090, .112, .112])
    def dash(x, y, z):
        X_ = x + wrap(y); Z_ = z - .062 * cowl(y) * step01(1.02, 1.125, z); F = polygon(X_, Z_, prof, .008); F = smax(F, np.abs(y) - W, .02)
        cs = smax(np.abs(y) - np.interp(z, [.74, .86, .94, 1.04], [.128, .130, .116, .134]), polygon(X_, z, [(1.45, .735), (1.640, .735), (1.676, .790), (1.682, .872), (1.668, .900), (1.672, .935), (1.688, .960), (1.690, 1.046), (1.64, 1.062), (1.45, 1.062)], .004), .014); F = smin(F, cs, .012)
        kn = smax(np.abs(y - DY) - .20, polygon(X_, z, [(1.50, .74), (1.650, .80), (1.655, .870), (1.52, .89)]), .03); F = smin(F, kn, .03)
        for yy, zz, a, b in VENT: F = smax(F, -box(X_, y, z, (1.63, yy, zz), (.040, a, b), .010), .003)
        F = smax(F, -smax(np.maximum(np.abs(y) - tz(z), 1.650 - X_), np.abs(z - .982) - .028, .006), .003)                            # difusores centrais em trapézio
        F = smax(F, -box(X_, y, z, (1.70, 0, .768), (.075, .100, .026), .012), .004)                                                   # nicho do carregador
        return F + .005 * np.exp(-(np.abs(np.maximum(np.abs(y + .40) - .215, np.abs(z - .835) - .062)) / .003)**2) * (X_ > 1.50)          # porta-luvas
    m = mesh(dash, (1.15, -.785, .71), (1.72, .785, 1.215), .0055); up_ = lambda y, z: z - .062 * cowl(y) * step01(1.02, 1.125, z)
    ctr = lambda y, z: np.maximum(np.abs(y) - .127, np.maximum(.905 - z, z - 1.055)); glo, m = cut(m, lambda x, y, z: np.maximum(ctr(y, z), 1.60 - x), dash)
    band, m = cut(m, lambda x, y, z: np.maximum(np.maximum(up_(y, z) - 1.106, 1.064 - z), 1.560 - x - wrap(y)), dash); mid, m = cut(m, lambda x, y, z: np.maximum(np.maximum(z - 1.064, .921 - z), 1.600 - x - wrap(y)), dash); up, low = cut(m, lambda x, y, z: 1.060 - z, dash)
    for mt, q in (("gloss_black", glo), ("black", band), ("leather_accent", mid), ("dash_soft", up), ("dash_hard", low)): k.add("dash", mt, q)
    face = lambda y, z, off=0.: bis(lambda x: dash(x, y, z), np.full(np.broadcast(y, z).shape, 1.30), np.full(np.broadcast(y, z).shape, 1.76)) + off
    def linha(mat, y, z, r, off=.0): y, z = np.broadcast_arrays(np.asarray(y, float), np.asarray(z, float)); k.add("dash", mat, sweep(np.stack([face(y, z, off), y, z], -1), r, 8))
    # friso cromado: corre sob a faixa acolchoada e contorna a pilha central por baixo
    c_ = curve([(-.735, .934), (-.45, .922), (-.24, .919), (-.170, .916), (-.142, .906), (-.118, .888), (-.09, .884), (.09, .884), (.118, .888), (.142, .906), (.170, .916), (.24, .919), (.50, .922), (.735, .934)], 9); linha("trim_silver", c_[:, 0], c_[:, 1], .0044, .001)
    y = np.linspace(-.715, .715, 120); k.add("dash", "stitch_light", sweep(np.c_[1.585 - wrap(y), y, 1.1505 + .062 * cowl(y)], .0011, 5)); linha("stitch_light", np.linspace(-.715, -.16, 60), 1.0440, .0010, .0005); linha("ambient", np.linspace(-.72, -.14, 60), 1.0675, .0014, .0)
    for yy, zz, a, b in VENT:
        q = np.array([(a - .008, b), (-a + .008, b), (-a, b - .006), (-a, -b + .006), (-a + .008, -b), (a - .008, -b), (a, -b + .006), (a, b - .006)]); k.add("dash", "gloss_black", sweep(np.c_[1.6315 - wrap(yy + q[:, 0]), yy + q[:, 0], zz + q[:, 1]], .0022, 6, closed=True, caps=False)); aletas(k, lambda u: 1.619 - wrap(u), yy - a + .004, yy + a - .004, (zz - .0045, zz + .0045)); k.add("dash", "trim_silver", rbox((1.630 - wrap(yy), yy, zz), (.003, .012, .0024), .0015, 2))
    aletas(k, lambda u: np.full(len(u), 1.678), lambda z: -tz(z) + .003, lambda z: tz(z) - .003, (.964, .976, .988, 1.000), .010); k.add("dash", "black", *[rbox((1.668, yy, .982), (.008, .0012, .026), .0008, 1) for yy in np.linspace(-.075, .075, 7)]); [k.add("dash", "trim_silver", rbox((1.687, s * .052, .982), (.003, .013, .0024), .0015, 2)) for s in (1, -1)]
    q = np.array([(-.114, 1.0125), (-.092, .955), (-.082, .9515), (.082, .9515), (.092, .955), (.114, 1.0125)]); k.add("dash", "trim_silver", sweep(np.c_[np.full(6, 1.6895), q], .0018, 6))
    for s in (1, -1):                                                                                                                   # saídas de ar nas pontas, sobre o painel
        for i in range(5): k.add("dash", "black", rbox((1.505 - wrap(.655) + .013 * i, s * .655, 1.1475), (.0028, .050, .0022), .001, 1))
    # quadro digital de 10,25 pol. sob o capelo
    n = np.array([1., 0, .20]); n /= np.linalg.norm(n); t_ = np.cross((0, 0, 1), n); w_ = np.cross(n, t_); c = np.array([1.6440, DY, 1.1080]); k.add("dash", "gloss_black", oriented_box(c, n, (0, 0, 1), (.008, .168, .060), .006)); k.node("screen_cluster", c + n * .0092, size=[.292, .104], tilt=float(np.degrees(np.arctan2(n[2], n[0]))))
    hx = [(-.174, .034), (-.150, .063), (.150, .063), (.174, .034), (.166, -.040), (.146, -.060), (-.146, -.060), (-.166, -.040)]; k.add("dash", "dash_hard", sweep([c + n * .006 + t_ * a + w_ * b for a, b in hx], .0042, 8, closed=True, caps=False))
    # tela central vertical, destacada do painel
    n1 = np.array([1., 0, .12]); n1 /= np.linalg.norm(n1); t1 = np.cross((0, 0, 1), n1); w1 = np.cross(n1, t1); c = np.array([1.6900, 0, 1.1340]); k.add("dash", "gloss_black", oriented_box(c, n1, (0, 0, 1), (.0090, .126, .0815), .007)); k.node("screen_center", c + n1 * .0102, size=[.232, .1258], tilt=float(np.degrees(np.arctan2(n1[2], n1[0]))))
    o = np.array([(.118, .0835), (-.118, .0835), (-.1275, .074), (-.1275, -.074), (-.118, -.0835), (.118, -.0835), (.1275, -.074), (.1275, .074)]); k.add("dash", "trim_silver", sweep([c + n1 * .004 + t1 * a + w1 * b for a, b in o], .0030, 8, closed=True, caps=False)); k.add("dash", "black", rbox((1.655, 0, 1.105), (.030, .070, .045), .010))
    for i, yy in enumerate(np.linspace(-.100, .100, 8)): k.add("dash", "dash_accent", rbox((1.6910, yy, 1.0335), (.0030, .0105, .0055), .002, 2))
    k.add("dash", "red_part", rbox((1.6940, 0, 1.0335), (.0016, .0045, .0035), .0012, 2)); linha("trim_silver", np.linspace(-.118, .118, 30), 1.0220, .0014, .0005)
    # climatização: dois botões giratórios e duas fileiras de teclas
    xc = float(face(np.array(0.), np.array(.838))); k.add("dash", "gloss_black", rbox((xc + .002, 0, .8380), (.006, .124, .0275), .005))
    for yy in (-.098, .098): botao_giratorio(k, (xc + .007, yy, .840), .0190, .016)
    for yy in np.linspace(-.060, .060, 5): [k.add("dash", "dash_accent", rbox((xc + .0085, yy, zz), (.0018, .0118, .0072), .0014, 2)) for zz in (.848, .828)]
    k.add("dash", "red_part", rbox((xc + .0105, .060, .848), (.0008, .0030, .0020), .0006, 1)); k.add("dash", "ambient", rbox((xc + .0105, .060, .828), (.0008, .0030, .0020), .0006, 1))
    pb = np.array([float(face(np.array(DY - .185), np.array(1.010))) + .001, DY - .185, 1.010]); k.node("start_button", pb); k.add("start_button", "dash_accent", xform(lathe([(0, .009), (.0135, .009), (.016, .006), (.016, -.004)], 32, "x"), pb)); k.add("dash", "chrome", xform(lathe([(.0165, .001), (.0165, .005), (.020, .005), (.021, -.002)], 32, "x"), pb))
    pf = np.array([float(face(np.array(.635), np.array(.985))) - .001, .635, .985]); botao_giratorio(k, pf - [0, 0, .095] - [.024, 0, 0], .0200, .014)                                                                          # comando dos faróis, à esquerda do volante
    # ---------- console inclinado, alavanca com coifa, freio eletrônico, porta-copos e apoio de braço
    ztop = lambda x: np.interp(x, [1.60, 1.80, 2.06, 2.20], [.800, .790, .768, .760])
    def cons(x, y, z):
        F = smax(smax(np.abs(y) - .112, z - ztop(x), .020), smax(1.56 - x, x - 2.56, .03), .02); F = smax(F, .30 - z, .02)
        for yy in (.043, -.043): F = smax(F, -(np.maximum(np.hypot(x - 2.145 - (.055 if yy < 0 else -.045) * 0, y - yy) - .037, .690 - z)), .004)
        F = smax(F, -box(x, y, z, (1.690, 0, .800), (.062, .084, .034), .014), .005); return smin(F, box(x, y, z, (2.40, 0, .795), (.165, .098, .050), .026), .008)
    m = mesh(cons, (1.52, -.14, .28), (2.60, .14, .88), .0085); arm, m = cut(m, lambda x, y, z: np.maximum(.755 - z, 2.24 - x), cons); top, m = cut(m, lambda x, y, z: np.maximum(np.maximum(ztop(x) - .030 - z, np.abs(y) - .094), np.maximum(1.62 - x, x - 2.215)), cons); k.add("console", "leather", arm); k.add("console", "gloss_black", top); k.add("console", "dash_hard", m)
    for s in (1, -1): xs = np.linspace(1.60, 2.20, 30); k.add("console", "trim_silver", sweep(np.c_[xs, np.full(30, s * .1005), ztop(xs) - .0035], .0026, 6))
    sx, sz = 1.905, .782; k.node("shifter", (sx, 0, sz)); kn = lambda x, y, z: smax(smin(np.sqrt(((x - sx + .010) / .029)**2 + (y / .0255)**2 + ((z - sz - .170) / .042)**2) * .0255 - .0255, capsule(x, y, z, (sx, 0, sz + .09), (sx - .008, 0, sz + .15), .0155), .018), sz + .085 - z, .004)
    k.add("shifter", "leather", mesh(kn, (sx - .06, -.045, sz + .07), (sx + .05, .045, sz + .23), .0035)); k.add("shifter", "chrome", xform(lathe([(.0145, -.004), (.0195, 0), (.0145, .006)], 24, "z"), (sx - .001, 0, sz + .087)))
    coifa = lambda x, y, z: smax(np.maximum(np.abs(x - sx) / 1.5, np.abs(y)) * .6 + np.hypot((x - sx) / 1.5, y) * .4 - (.040 - .32 * (z - sz)) + .0024 * np.cos((z - sz) * 2 * np.pi / .017), np.maximum(z - sz - .088, sz - .012 - z), .006); k.add("shifter", "leather", mesh(coifa, (sx - .08, -.06, sz - .02), (sx + .08, .06, sz + .10), .0036))
    q = np.array([(-.082, .046), (-.070, .058), (.070, .058), (.082, .046), (.082, -.046), (.070, -.058), (-.070, -.058), (-.082, -.046)]); k.add("console", "chrome", sweep(np.c_[q[:, 0] + sx, q[:, 1], ztop(q[:, 0] + sx) + .0015], .0030, 6, closed=True, caps=False))
    k.node("handbrake", (2.040, 0, .772)); k.add("handbrake", "dash_accent", rbox((2.040, 0, .7745), (.013, .017, .0055), .003, 2)); k.add("handbrake", "red_part", rbox((2.040, 0, .7803), (.0040, .0050, .0006), .0004, 1)); k.add("console", "chrome", sweep([(2.022, -.022, .7705), (2.058, -.022, .7690), (2.058, .022, .7690), (2.022, .022, .7705)], .0018, 6, closed=True, caps=False))
    k.add("console", "dash_accent", *[rbox((2.040, s * yy, .7715), (.011, .0125, .0030), .002, 2) for s in (1, -1) for yy in (.043, .073)]); [k.add("console", "chrome", xform(lathe([(.037, 0), (.0385, .0022), (.0415, 0)], 40, "z"), (2.145, yy, .7640))) for yy in (.043, -.043)]
    # ---------- volante, coluna e hastes
    tilt = 24; piv = np.array([1.800, DY, 1.056]); ax = np.array([np.cos(np.radians(tilt)), 0, np.sin(np.radians(tilt))])
    for nm, sp in (("steering", False), ("steering_sport", True)):
        k.node(nm, piv, axis=[float(a) for a in ax])
        for mt, m in volante(sp).items(): k.add(nm, mt, xform(xform(m, rot=("y", -tilt)), piv))
        for s in (1, -1): k.add(nm, "alu" if sp else "trim_silver", xform(xform(mesh(lambda x, y, z: smax(box(x, y, z, (-.050, s * .122, .034), (.0030, .017, .044), .003), -(np.hypot(y - s * .098, z + .03) - .035), .004), (-.06, min(s * .08, s * .165), -.03), (-.04, max(s * .08, s * .165), .09), .004), rot=("y", -tilt)), piv))
    coluna(k, piv, ax); pedais(k)
