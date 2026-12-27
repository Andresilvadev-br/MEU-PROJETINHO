"""Ronda Cívico — painel baixo em camadas, quadro com tela entre dois mostradores, pilha central preta, console de paredes altas e volante com raio em "V"."""
from cabine_comum import *
from cabine_comum import teto

def volante(sport):
    """Volante redondo no plano yz local, eixo x para o motorista: almofada em escudo, braços com moldura prateada e raio inferior em "V"."""
    k = {}; R = .185; t = np.linspace(0, 2 * np.pi, 97)[:-1]; y, z = R * np.sin(t), R * np.cos(t); z = np.where((z < -.158) & bool(sport), -.158 - (-.158 - z) * .25, z); path = np.c_[np.zeros(96), y, z]; r = .0162 + (.0022 if sport else .0014) * (np.abs(np.sin(t)) > .72); k["leather"] = sweep(path, r, 16, closed=True, caps=False, up=(1, 0, 0))
    padp = [(-.001, .058), (.046, .056), (.068, .046), (.074, .026), (.070, -.006), (.056, -.040), (.036, -.062), (-.001, -.066)]
    pad = lambda x, y, z: smax(polygon(np.abs(y), z, padp, .010), np.abs(x + .016 + 1.5 * (y * y + z * z)) - .032, .015)
    arm = lambda x, y, z: smax(polygon(np.abs(y), z, [(.055, .040), (.120, .040), (.180, .026), (.180, -.004), (.140, -.022), (.105, -.044), (.055, -.040)], .003), np.abs(x + .022) - .010, .006)
    leg = lambda x, y, z: smax(polygon(np.abs(y), z, [(-.001, -.04), (.050, -.040), (.040, -.100), (.030, -.172), (-.001, -.172)], .002), np.abs(x + .025) - .008, .005)
    k["dash_soft"] = mesh(pad, (-.075, -.095, -.085), (.03, .095, .080), .0042); k["dash_hard"] = mesh(arm, (-.05, -.20, -.06), (.01, .20, .06), .0042); k["gloss_black"] = mesh(leg, (-.05, -.065, -.186), (.01, .065, 0), .0042); tr, b, X0 = [], [], -.0105
    for s in (1, -1):
        o = curve([(.080, .036), (.122, .0355), (.162, .024), (.172, .008), (.148, -.012), (.118, -.032), (.098, -.040), (.072, -.036)], 6); tr.append(sweep(np.c_[np.full(len(o), X0), s * o[:, 0], o[:, 1]], .0034, 8))
        o = curve([(.066, -.046), (.049, -.070), (.038, -.112), (.029, -.158)], 6); tr.append(sweep(np.c_[np.full(len(o), X0 - .003), s * o[:, 0], o[:, 1]], 1, section=np.array([(-.003, -.0085), (.003, -.0085), (.0045, 0), (.003, .0085), (-.003, .0085)])))
        for yy, zz, w_, h_ in ((.104, .018, .011, .008), (.104, -.004, .011, .008), (.104, -.024, .010, .006), (.136, .008, .013, .013)): b.append(rbox((-.0112, s * yy, zz), (.0022, w_, h_), .0018, 2))
    k["trim_silver"] = merge(*tr); k["dash_accent"] = merge(*b); q = np.array([(.024, .024), (-.024, .024), (-.029, .018), (-.024, -.020), (-.018, -.025), (.018, -.025), (.024, -.020), (.029, .018)]); k["emblem"] = sweep(np.c_[np.full(8, .0145), q], .0022, 8, closed=True, caps=False)
    if sport: k["stitch_light"] = sweep(path[[94, 95, 0, 1, 2]], r[0] + .0006, 16, up=(1, 0, 0))
    return k

def quadro(k, pts, r=.004, mat="trim_silver", no="dash"): k.add(no, mat, sweep(np.asarray(pts, float), r, 8, closed=True, caps=False))

def painel(k):
    W = .752; wrap = lambda y: .080 * (np.abs(y) / .74)**2.2; cowl = lambda y: step01(.250, .175, np.abs(y - DY)); arco = lambda y: cowl(y) * (1 - .22 * np.clip((y - DY) / .2, -1, 1)**2)
    prof = [(1.10, .960), (1.20, .990), (1.32, 1.004), (1.44, 1.000), (1.53, .990), (1.578, .976), (1.594, .960), (1.594, .944), (1.588, .880), (1.578, .864), (1.592, .858), (1.612, .834), (1.614, .806), (1.602, .792), (1.616, .780), (1.618, .706), (1.600, .655), (1.55, .622), (1.44, .600), (1.10, .600)]
    VC = [(.012, .934), (.138, .934), (.152, .926), (.136, .872), (.012, .872)]; VE = [(.560, .918), (.700, .912), (.716, .900), (.706, .846), (.690, .838), (.580, .846), (.560, .862)]      # difusores do meio e das pontas
    lev = lambda x, y, z: z - .052 * arco(y) * step01(.90, .985, z)
    BIN = lambda y, z: smax(polygon(np.abs(y - DY), z, [(-.001, .790), (.125, .790), (.178, .812), (.192, .850), (.184, .905), (.150, .962), (.090, .990), (-.001, .998)], .012), -9., .01)
    pil = lambda z: np.interp(z, [.56, .66, .75, .86], [.128, .132, .140, .150])
    def dash(x, y, z):
        X_ = x + wrap(y); Z_ = lev(x, y, z); F = polygon(X_, Z_, prof, .008); F = smax(F, np.abs(y) - W, .02)
        F = smin(F, smax(smax(np.abs(y - DY) - .205, np.abs(z - .90) - .125, .05), polygon(X_, Z_, [(1.40, .78), (1.612, .79), (1.622, .84), (1.628, .955), (1.612, .978), (1.40, .985)], .010), .02), .018)
        cs = smax(np.abs(y) - pil(z), polygon(X_, z, [(1.45, .60), (1.680, .585), (1.668, .640), (1.644, .700), (1.640, .860), (1.620, .872), (1.45, .872)], .004), .014); F = smin(F, cs, .010)
        F = smin(F, smax(np.abs(y - DY) - .19, polygon(X_, z, [(1.46, .60), (1.632, .650), (1.640, .770), (1.50, .79)]), .03), .03)
        F = smax(F, -smax(BIN(y, z), 1.545 - x, .006), .006)
        F = smax(F, -smax(polygon(np.abs(y), z, VC, .003), 1.545 - X_, .005), .003); F = smax(F, -smax(polygon(np.abs(y), z, VE, .004), 1.545 - X_, .005), .003)
        F = smax(F, -box(X_, y, z, (1.690, 0, .606), (.090, .098, .022), .010), .004)
        return F + .005 * np.exp(-(np.abs(np.maximum(np.abs(y + .42) - .225, np.abs(z - .700) - .058)) / .003)**2) * (X_ > 1.48)
    m = mesh(dash, (1.08, -.785, .575), (1.72, .785, 1.075), .0055); glo, m = cut(m, lambda x, y, z: np.maximum(np.maximum(np.abs(y) - pil(z) + .020, np.maximum(.632 - z, z - .862)), 1.600 - x), dash)
    fundo, m = cut(m, lambda x, y, z: np.maximum(np.minimum(np.minimum(polygon(np.abs(y), z, VC, .003), polygon(np.abs(y), z, VE, .004)) + .001, BIN(y, z) + .003), np.maximum(1.50 - x - wrap(y), x + wrap(y) - 1.585 - .035 * cowl(y))), dash)
    band, m = cut(m, lambda x, y, z: np.maximum(np.maximum(z - .8600, .7935 - z), np.maximum(1.560 - x - wrap(y), np.maximum(.150 - np.abs(y), .205 - np.abs(y - DY)))), dash); mid, m = cut(m, lambda x, y, z: np.maximum(np.maximum(z - .7930, .712 - z), np.maximum(1.560 - x - wrap(y), y + .150)), dash); up, low = cut(m, lambda x, y, z: .866 - z, dash)
    for mt, q in (("gloss_black", glo), ("black", fundo), ("dash_accent", band), ("dash_soft", merge(up, mid)), ("dash_hard", low)): k.add("dash", mt, q)
    face = lambda y, z, off=0.: bis(lambda x: dash(x, y, z), np.full(np.broadcast(y, z).shape, 1.20), np.full(np.broadcast(y, z).shape, 1.76)) + off
    def linha(mat, y, z, r, off=.0): y, z = np.broadcast_arrays(np.asarray(y, float), np.asarray(z, float)); k.add("dash", mat, sweep(np.stack([face(y, z, off), y, z], -1), r, 8))
    linha("chrome", np.linspace(-.730, -.158, 70), .7945, .0028, .001); linha("chrome", np.linspace(.590, .730, 24), .7945, .0028, .001); linha("stitch_light", np.linspace(-.700, -.160, 60), .7820, .0010, .0005); y = np.linspace(-.54, .12, 80); k.add("dash", "stitch_light", sweep(np.c_[1.545 - wrap(y), y, bis(lambda z: dash(1.545 - wrap(y), y, z), np.full(80, .93), np.full(80, 1.05)) + .0004], .0010, 5))
    # difusores: molduras prateadas, aletas e tecla do pisca-alerta entre os do meio
    for s in (1, -1):
        q = curve([(.010, .937), (.139, .937), (.156, .9275), (.139, .869), (.010, .869)], 1); xq = 1.594 - wrap(q[:, 0]); quadro(k, np.c_[xq, s * q[:, 0], q[:, 1]], .0032); a1 = lambda z: np.interp(z, [.872, .926], [.134, .150])
        aletas(k, lambda u: 1.578 - wrap(u), lambda z: s * .014, lambda z: s * a1(z), (.884, .896, .908, .920), .011); k.add("dash", "black", *[rbox((1.566, s * yy, .903), (.010, .0012, .028), .0008, 1) for yy in np.linspace(.034, .126, 5)]); k.add("dash", "trim_silver", rbox((1.590 - wrap(.08), s * .080, .902), (.003, .011, .0026), .0015, 2))
        q = np.array(VE); c = q.mean(0); q = c + (q - c) * 1.05; quadro(k, np.c_[1.592 - wrap(q[:, 0]), s * q[:, 0], q[:, 1]], .0038); y0, y1 = (.566, .708) if s > 0 else (-.708, -.566)
        aletas(k, lambda u: 1.576 - wrap(u), y0, y1, (.858, .870, .882, .894, .905), .011); k.add("dash", "trim_silver", rbox((1.587 - wrap(.63), s * .632, .882), (.003, .012, .0026), .0015, 2))
    k.add("dash", "dash_accent", rbox((1.590, 0, .903), (.006, .0085, .030), .002)); k.add("dash", "red_part", sweep([(1.5970, -.0048, .8985), (1.5970, .0048, .8985), (1.5970, 0, .9070)], .0009, 5, closed=True, caps=False))
    # quadro: tela de 7 pol. no meio, mostradores laterais de temperatura e combustível e divisórias prateadas
    xq = 1.560; k.add("dash", "gloss_black", rbox((xq, DY, .888), (.006, .094, .074), .004)); k.node("screen_cluster", (xq + .0075, DY, .888), size=[.182, .130], tilt=0.)
    for s in (1, -1):
        k.add("dash", "black", rbox((xq - .002, DY + s * .142, .872), (.005, .046, .062), .004)); a = np.radians(np.linspace(100, 176, 16)); p = np.c_[np.full(16, xq + .005), DY + s * (.108 - .060 * np.cos(a)) * 1., .842 + .062 * np.sin(a)]; k.add("dash", "chrome_dark", sweep(p, .0024, 6)); k.add("dash", "ambient", sweep(p[:8] + [.001, s * -.008, -.006], .0010, 5))
        o = [(1.606, DY + s * .118, .975), (1.590, DY + s * .108, .930), (1.590, DY + s * .092, .830), (1.606, DY + s * .088, .800)]; k.add("dash", "trim_silver", sweep(curve(o, 6), 1, section=np.array([(-.012, -.0035), (.010, -.0035), (.014, 0), (.010, .0035), (-.012, .0035)]), up=(0, 1, 0)))
    b = np.array([(.0, .787), (.125, .787), (.181, .809), (.196, .850), (.188, .907), (.153, .965), (.092, .993), (.0, 1.001)]); b = np.r_[b, (b * [-1, 1])[::-1][1:-1]]; quadro(k, np.c_[face(DY + b[:, 0] * 1.01, .89 + (b[:, 1] - .89) * 1.01, .0005), DY + b[:, 0], b[:, 1]], .0030)
    # tela central, comandos do lado e climatização
    n1 = np.array([1., 0, .06]); n1 /= np.linalg.norm(n1); t1 = np.cross((0, 0, 1), n1); w1 = np.cross(n1, t1); c = np.array([1.6430, 0, .7860]); k.add("dash", "gloss_black", oriented_box(c, n1, (0, 0, 1), (.0060, .121, .0680), .005)); cs = c + t1 * -.0 ; k.node("screen_center", cs + n1 * .0072, size=[.196, .116], tilt=float(np.degrees(np.arctan2(n1[2], n1[0]))))
    k.add("dash", "dash_accent", *[oriented_box(c + n1 * .0066 + t1 * (.110) + w1 * h, n1, (0, 0, 1), (.0012, .0068, .0075), .001) for h in (-.042, -.021, 0, .021, .042)])
    for s in (1, -1): linha("trim_silver", s * (pil(np.linspace(.640, .864, 24)) - .013), np.linspace(.640, .864, 24), .0036, .001)
    xc = float(face(np.array(0.), np.array(.683))); k.add("dash", "gloss_black", rbox((xc + .001, 0, .683), (.005, .110, .0205), .004)); k.add("dash", "gloss_black", rbox((xc + .0062, 0, .692), (.0006, .050, .0070), .0005, 1))
    for yy in (-.088, .088): botao_giratorio(k, (xc + .005, yy, .683), .0205, .016)
    for yy in np.linspace(-.050, .050, 5): k.add("dash", "dash_accent", rbox((xc + .0064, yy, .6715), (.0016, .0092, .0058), .0012, 2))
    linha("trim_silver", np.linspace(-.106, .106, 24), .6560, .0024, .0005); k.add("dash", "red_part", rbox((xc + .0082, .050, .6715), (.0006, .0026, .0014), .0005, 1))
    yb = DY - .205; pb = np.array([float(face(np.array(yb), np.array(.735))) + .001, yb, .735]); k.node("start_button", pb); k.add("start_button", "red_part", xform(lathe([(0, .009), (.0135, .009), (.016, .006), (.016, -.004)], 32, "x"), pb)); k.add("dash", "chrome", xform(lathe([(.0165, .001), (.0165, .005), (.020, .005), (.021, -.002)], 32, "x"), pb))
    for i, yy in enumerate((.560, .590, .620)): k.add("dash", "dash_accent", rbox((float(face(np.array(yy), np.array(.735))) + .001, yy, .735), (.003, .0125, .0135), .002, 2))
    # ---------- console: paredes altas que nascem da pilha central, alavanca com coifa, teclas nas faixas prateadas, porta-copos e apoio de braço
    ztop = lambda x: np.interp(x, [1.60, 1.76, 2.00, 2.12], [.572, .562, .542, .535]); par = lambda x: np.interp(x, [1.60, 1.66, 1.74, 1.84, 1.98, 2.06, 2.12], [.800, .730, .650, .598, .566, .553, .540]); meia = lambda x: np.interp(x, [1.60, 1.75, 1.95, 2.12], [.142, .136, .124, .112])
    def cons(x, y, z):
        a = np.abs(y); F = smax(smax(a - meia(x), z - ztop(x), .012), smax(1.56 - x, x - 2.52, .03), .02); F = smax(F, .16 - z, .02)
        w = smax(smax(np.abs(a - meia(x) + .0085) - .0085, z - par(x), .008), np.maximum(1.58 - x, x - 2.14), .004); F = smin(F, smax(w, .30 - z, .01), .004)
        for xx, yy in ((2.075, .040), (2.155, -.036)): F = smax(F, -(np.maximum(np.hypot(x - xx, y - yy) - .038, .460 - z)), .004)
        F = smax(F, -box(x, y, z, (1.680, 0, .575), (.060, .096, .034), .014), .005); return smin(F, box(x, y, z, (2.375, 0, .590), (.165, .098, .050), .026), .008)
    m = mesh(cons, (1.52, -.16, .14), (2.56, .16, .84), .0075); arm, m = cut(m, lambda x, y, z: np.maximum(.552 - z, 2.215 - x), cons); cen, m = cut(m, lambda x, y, z: np.maximum(np.maximum(ztop(x) - .006 - z, np.abs(y) - .062), np.maximum(1.745 - x, x - 2.005)), cons); k.add("console", "leather", arm); k.add("console", "gloss_black", cen); k.add("console", "dash_hard", m)
    for s in (1, -1):
        xs = np.linspace(1.770, 2.035, 26); k.add("console", "trim_silver", sweep(np.c_[xs, np.full(26, s * .087), ztop(xs) + .0012], 1, section=np.array([(-.022, -.002), (.022, -.002), (.0205, .0015), (-.0205, .0015)]), up=(0, 0, 1))); xs = np.linspace(1.625, 2.10, 50); k.add("console", "stitch_light" if False else "dash_soft", sweep(np.c_[xs, s * (meia(xs) - .0085), par(xs) + .0005], .0075, 10))
    for s, xx, h_ in ((1, 1.945, .016), (-1, 1.995, .016), (-1, 1.955, .016), (-1, 1.915, .016)): k.add("console", "dash_accent", rbox((xx, s * .087, float(ztop(xx)) + .0030), (h_, .0165, .0022), .0018, 2))
    k.add("console", "led_green" if False else "light_turn", rbox((1.985, -.087, float(ztop(1.985)) + .0055), (.0016, .0050, .0004), .0003, 1))
    sx = 1.870; sz = float(ztop(1.87)) + .002; k.node("shifter", (sx, 0, sz)); kn = lambda x, y, z: smax(smin(np.sqrt(((x - sx + .012) / .031)**2 + (y / .0245)**2 + ((z - sz - .172) / .040)**2) * .0245 - .0245, capsule(x, y, z, (sx + .002, 0, sz + .09), (sx - .008, 0, sz + .16), .0170), .018), sz + .085 - z, .004)
    k.add("shifter", "leather", mesh(kn, (sx - .06, -.045, sz + .07), (sx + .05, .045, sz + .23), .0035)); k.add("shifter", "chrome", xform(lathe([(.0150, -.006), (.0195, 0), (.0150, .008)], 24, "z"), (sx, 0, sz + .086))); k.add("shifter", "trim_silver", rbox((sx + .021, 0, sz + .132), (.0022, .0095, .018), .002, 2))
    coifa = lambda x, y, z: smax(np.maximum(np.abs(x - sx) / 1.55, np.abs(y)) * .6 + np.hypot((x - sx) / 1.55, y) * .4 - (.036 - .27 * (z - sz)) + .0024 * np.cos((z - sz) * 2 * np.pi / .017), np.maximum(z - sz - .086, sz - .012 - z), .006); k.add("shifter", "leather", mesh(coifa, (sx - .08, -.06, sz - .02), (sx + .08, .06, sz + .10), .0036))
    q = np.array([(-.110, .052), (-.098, .064), (.120, .064), (.132, .052), (.132, -.052), (.120, -.064), (-.098, -.064), (-.110, -.052)]); quadro(k, np.c_[q[:, 0] + sx, q[:, 1], ztop(q[:, 0] + sx) + .0012], .0030, "trim_silver", "console")
    xh = 1.995; zh = float(ztop(xh)); k.node("handbrake", (xh, .087, zh + .002)); k.add("handbrake", "dash_accent", rbox((xh, .087, zh + .0045), (.016, .0165, .0040), .003, 2)); k.add("handbrake", "red_part", rbox((xh - .008, .087, zh + .0088), (.0012, .0055, .0004), .0003, 1))
    [k.add("console", "chrome", xform(lathe([(.038, 0), (.0395, .0022), (.0425, 0)], 40, "z"), (xx, yy, float(ztop(xx)) + .0002))) for xx, yy in ((2.075, .040), (2.155, -.036))]
    # ---------- volante, coluna e hastes
    tilt = 24; piv = np.array([1.765, DY, .850]); ax = np.array([np.cos(np.radians(tilt)), 0, np.sin(np.radians(tilt))])
    for nm, sp in (("steering", False), ("steering_sport", True)):
        k.node(nm, piv, axis=[float(a) for a in ax])
        for mt, m in volante(sp).items(): k.add(nm, mt, xform(xform(m, rot=("y", -tilt)), piv))
        for s in (1, -1): k.add(nm, "alu" if sp else "dash_accent", xform(xform(mesh(lambda x, y, z: smax(box(x, y, z, (-.050, s * .122, .034), (.0030, .017, .044), .003), -(np.hypot(y - s * .098, z + .03) - .035), .004), (-.06, min(s * .08, s * .165), -.03), (-.04, max(s * .08, s * .165), .09), .004), rot=("y", -tilt)), piv))
    coluna(k, piv, ax, -.25); pedais(k)
