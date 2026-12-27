"""Wolks Tairus — painel, console, volante, pedais e itens do teto."""
from cabine_comum import *
from cabine_comum import teto

def wheel_local(sport):
    """Volante no plano yz local, eixo x apontando para o motorista. Três raios, base achatada, molduras prateadas."""
    k = {}; R = .183; t = np.linspace(0, 2 * np.pi, 97)[:-1]; y, z = R * np.sin(t), R * np.cos(t); z = np.where(z < -.150, -.150 - (-.150 - z) * .22, z); path = np.c_[np.zeros(96), y, z]; r = .0152 + (.0024 if sport else .0010) * (np.abs(np.sin(t)) > .72)
    k["leather"] = sweep(path, r, 16, closed=True, caps=False, up=(1, 0, 0))
    padp = [(-.001, .060), (.052, .058), (.072, .044), (.076, .018), (.066, -.016), (.046, -.048), (.024, -.060), (-.001, -.061)]
    pad = lambda x, y, z: smax(polygon(np.abs(y), z, padp, .004), np.abs(x + .016 + 2.0 * (y * y + z * z)) - .030, .012)
    arm = lambda x, y, z: smax(polygon(np.abs(y), z, [(.05, .034), (.120, .030), (.176, .038), (.176, -.014), (.130, -.024), (.05, -.026)], .003), np.abs(x + .022) - .010, .006)
    leg = lambda x, y, z: smax(smax(polygon(np.abs(y), z, [(-.001, -.05), (.056, -.022), (.042, -.090), (.034, -.166), (-.001, -.166)], .002), -polygon(np.abs(y), z, [(-.001, -.075), (.022, -.075), (.016, -.142), (-.001, -.142)], .004), .003), np.abs(x + .024) - .008, .005)
    k["dash_soft"] = mesh(pad, (-.075, -.095, -.08), (.03, .095, .08), .0042); k["gloss_black"] = mesh(arm, (-.05, -.19, -.05), (.01, .19, .06), .0042); k["dash_hard"] = mesh(leg, (-.05, -.075, -.18), (.01, .075, 0), .0042)
    tr = []; X = -.0105
    for s in (1, -1):
        tr.append(sweep([(X, s * a, b) for a, b in ((.080, .032), (.120, .030), (.170, .037))], .0022, 8)); o = curve([(.172, -.012), (.130, -.023), (.088, -.024), (.062, -.040), (.046, -.095), (.040, -.150)], 7); tr.append(sweep(np.c_[np.full(len(o), X - .001), s * o[:, 0], o[:, 1]], np.linspace(.0030, .0040, len(o)), 8))
    o = curve([(-.040, -.150), (-.020, -.158), (.020, -.158), (.040, -.150)], 6); tr.append(sweep(np.c_[np.full(len(o), X - .002), o], .0038, 8)); k["trim_silver"] = merge(*tr); b = []
    for s in (1, -1):
        for yy, zz, w_ in ((.105, .017, .010), (.130, .018, .010), (.153, .019, .008), (.105, .001, .010), (.130, .000, .010), (.153, .001, .008), (.118, -.013, .016)): b.append(rbox((-.0112, s * yy, zz), (.0022, w_, .0062), .0018, 2))
    k["dash_accent"] = merge(*b); hx = [(.022 * np.sin(a), .0205 * np.cos(a)) for a in np.arange(6) * np.pi / 3]; k["emblem"] = merge(sweep([(.0125, a, b_ + .004) for a, b_ in hx], .0019, 6, closed=True, caps=False), sweep([(.0125, a * .022, b_ * .022 + .004) for a, b_ in ((-.62, .30), (-.34, -.42), (0, .16), (.34, -.42), (.62, .30))], .0020, 6))
    if sport: k["emblem"] = sweep([(.0125, a, b_ + .004) for a, b_ in hx], .0019, 6, closed=True, caps=False)          # peça universal: sem a letra da marca
    if sport: k["stitch"] = sweep(path[[94, 95, 0, 1, 2]], r[0] + .0006, 16, up=(1, 0, 0))
    return k

def painel(k):
    # ---------- painel
    wrap = lambda y: .085 * (np.abs(y) / .72)**2.2; prof = [(1.17, .960), (1.34, .988), (1.50, .986), (1.546, .976), (1.540, .966), (1.530, .850), (1.572, .842), (1.582, .822), (1.560, .770), (1.500, .665), (1.40, .600), (1.17, .600)]
    cowl = lambda y: step01(.245, .195, np.abs(y - DY)); zb = lambda y: .848 + .052 * step01(-.17, -.42, y)                     # capelinho dos instrumentos e base da faixa preta
    VENT = [(-.585, .932, .082, .029), (.652, .915, .040, .034)]
    def dash(x, y, z):
        X = x + wrap(y); Z = z - .046 * cowl(y) * step01(.86, .97, z); q = zb(y) - .848; Z = Z - q * step01(.80, .845, z) * step01(.965, .90, z) * (z < .965); F = polygon(X, Z, prof, .007); F = smax(F, np.abs(y) - .735, .02)
        for yy, zz, a, b in VENT: F = smax(F, -box(X, y, z, (1.55, yy, zz), (.045, a, b), .012), .003)
        for yy in (.073, -.073): F = smax(F, -box(X, y, z, (1.575, yy, .800), (.045, .064, .019), .006), .003)
        for yy, w_ in ((-.395, .215),): F = F + .005 * np.exp(-(np.abs(np.maximum(np.abs(y - yy) - w_, np.abs(z - .700) - .078)) / .003)**2) * (X > 1.45)
        kn = smax(np.abs(y - DY) - .20, polygon(X, z, [(1.50, .70), (1.575, .775), (1.570, .815), (1.45, .82)]), .02); cs = smax(np.abs(y) - .128, polygon(X, z, [(1.45, .60), (1.555, .600), (1.590, .715), (1.590, .775), (1.45, .79)]), .012); return smin(smin(F, kn, .03), cs, .012)
    m = mesh(dash, (1.05, -.76, .57), (1.63, .76, 1.06), .0055); fx = lambda x, y: 1.505 - x - wrap(y)
    band, m = cut(m, lambda x, y, z: np.maximum(np.maximum(z - .966 - .046 * cowl(y), zb(y) - z), fx(x, y)), dash); strip, m = cut(m, lambda x, y, z: np.maximum(np.maximum(z - zb(y), zb(y) - .052 - z), 1.530 - x - wrap(y)), dash); up, low = cut(m, lambda x, y, z: .905 - z, dash)
    k.add("dash", "dash_soft", up); k.add("dash", "gloss_black", band); k.add("dash", "dash_accent", strip); k.add("dash", "dash_hard", low)
    y = np.linspace(-.70, .165, 90); k.add("dash", "trim_silver", sweep(np.c_[1.5475 - wrap(y), y, np.full(90, .9705)], .0024, 8)); k.add("dash", "ambient", sweep(np.c_[1.5455 - wrap(y), y, np.full(90, .9640)], .0014, 6)); y = np.linspace(-.72, .72, 120); k.add("dash", "trim_silver", sweep(np.c_[1.5600 - wrap(y), y, zb(y) - .0015], .0020, 8))
    y = np.linspace(-.70, .70, 90); k.add("dash", "stitch", sweep(np.c_[1.500 - wrap(y), y, .9935 + .046 * cowl(y)], .0011, 5))
    def frame(node, mat, x0, yy, zz, a, b, rr): o = curve([(a, b), (-a, b), (-a, -b), (a, -b)], 1); o = np.array([(a - .010, b), (-a + .010, b), (-a, b - .010), (-a, -b + .010), (-a + .010, -b), (a - .010, -b), (a, -b + .010), (a, b - .010)]); k.add(node, mat, sweep(np.c_[x0 - wrap(yy + o[:, 0]), yy + o[:, 0], zz + o[:, 1]], rr, 6, closed=True, caps=False))
    for yy, zz, a, b in VENT:
        frame("dash", "trim_silver", 1.5375, yy, zz, a, b, .0026)
        for dz in np.linspace(-b * .62, b * .62, 4): q = np.linspace(yy - a + .004, yy + a - .004, 12); k.add("dash", "black", sweep(np.c_[1.526 - wrap(q), q, np.full(12, zz + dz)], 1, section=np.array([(-.0012, -.009), (.0012, -.009), (.0012, .009), (-.0012, .009)])[:, ::-1], up=(0, 0, 1)))
        k.add("dash", "trim_silver", rbox((1.537 - wrap(yy), yy, zz), (.003, .014, .003), .0015, 2))
    for yy in (.073, -.073):
        frame("dash", "gloss_black", 1.5790, yy, .800, .064, .019, .0022)
        for dz in (-.010, 0, .010): q = np.linspace(yy - .061, yy + .061, 8); k.add("dash", "black", sweep(np.c_[np.full(8, 1.566), q, np.full(8, .800 + dz)], 1, section=np.array([(-.0012, -.009), (.0012, -.009), (.0012, .009), (-.0012, .009)])[:, ::-1], up=(0, 0, 1)))
        k.add("dash", "trim_silver", rbox((1.577, yy, .800), (.003, .012, .0026), .0015, 2))
    n = np.array([1., 0, .20]); n /= np.linalg.norm(n)
    c = np.array([1.5465, DY, .938]); k.add("dash", "gloss_black", oriented_box(c, n, (0, 0, 1), (.008, .160, .058), .006)); k.node("screen_cluster", c + n * .0092, size=[.292, .104], tilt=float(np.degrees(np.arctan2(n[2], n[0]))))
    t_ = np.cross((0, 0, 1), n); w_ = np.cross(n, t_); hx = [(-.166, .036), (-.144, .060), (.144, .060), (.166, .036), (.166, -.030), (.140, -.058), (-.140, -.058), (-.166, -.030)]; k.add("dash", "trim_silver", sweep([c + n * .007 + t_ * a + w_ * b for a, b in hx], .0024, 6, closed=True, caps=False))
    c = np.array([1.5560, -.012, .912]); k.add("dash", "gloss_black", oriented_box(c, n, (0, 0, 1), (.0085, .146, .067), .007)); k.node("screen_center", c + n * .0097, size=[.232, .1258], tilt=float(np.degrees(np.arctan2(n[2], n[0]))))
    for i, zz in enumerate((-.045, -.022, 0, .022, .045)): k.add("dash", "dash_accent", *[oriented_box(c + n * .0088 + t_ * s_ * .1305 + w_ * zz, n, (0, 0, 1), (.0006, .0045, .0035), .0004) for s_ in (1, -1)])
    k.add("dash", "red_part", oriented_box(np.array([1.5395, -.190, .895]), n, (0, 0, 1), (.004, .012, .009), .002))
    n2 = np.array([1., 0, 0.]); k.add("dash", "gloss_black", oriented_box(np.array([1.592, 0, .742]), n2, (0, 0, 1), (.005, .112, .024), .004)); k.add("dash", "trim_silver", sweep([(1.594, -.112, .714), (1.594, .112, .714)], .0016, 6))
    for yy in (-.088, .088): k.add("dash", "dash_accent", xform(lathe([(.0, .018), (.0135, .018), (.0160, .015), (.0165, 0)], 36, "x"), (1.596, yy, .742))); k.add("dash", "trim_silver", xform(lathe([(.0168, .010), (.0178, .012), (.0178, .004), (.0168, .002)], 36, "x"), (1.596, yy, .742)))
    for yy in np.linspace(-.052, .052, 6): k.add("dash", "dash_accent", rbox((1.5972, yy, .728), (.0012, .0075, .0045), .001, 2))
    k.node("start_button", (1.735, .060, .668)); k.add("start_button", "dash_accent", xform(lathe([(0, .009), (.0135, .009), (.016, .006), (.016, -.004)], 32, "z"), (1.735, .060, .668))); k.add("dash", "chrome", xform(lathe([(.0165, .001), (.0165, .005), (.020, .005), (.021, -.002)], 32, "z"), (1.735, .060, .668)))
    # ---------- console, alavanca, porta-copos e apoio de braço
    def cons(x, y, z):
        t = .665 - .02 * step01(1.6, 2.0, x); F = smax(smax(np.abs(y) - .104, z - t, .018), smax(1.50 - x, x - 2.42, .03), .02); F = smax(F, .30 - z, .02)
        F = smax(F, -box(x, y, z, (2.02, 0, .665), (.105, .030, .03), .012), .004)
        F = smax(F, -box(x, y, z, (1.605, 0, .665), (.065, .080, .03), .012), .005); return smin(F, box(x, y, z, (2.27, 0, .690), (.155, .092, .045), .025), .008)
    m = mesh(cons, (1.46, -.13, .28), (2.46, .13, .76), .0085); arm, m = cut(m, lambda x, y, z: np.maximum(.655 - z, 2.12 - x), cons); top, m = cut(m, lambda x, y, z: np.maximum(np.maximum(.628 - z, np.abs(y) - .088), np.maximum(1.52 - x, x - 2.10)), cons); k.add("console", "leather", arm); k.add("console", "gloss_black", top); k.add("console", "dash_hard", m)
    k.node("shifter", (1.815, 0, .660)); kn = lambda x, y, z: smax(smin(np.sqrt(((x - 1.808) / .026)**2 + (y / .023)**2 + ((z - .812) / .036)**2) * .023 - .023, capsule(x, y, z, (1.815, 0, .74), (1.808, 0, .80), .0145), .016), .742 - z, .004); m = mesh(kn, (1.76, -.04, .72), (1.86, .04, .87), .0035); fr, bk = cut(m, lambda x, y, z: np.maximum(np.abs(y) - .008, .76 - z), kn); k.add("shifter", "trim_silver", fr); k.add("shifter", "leather", bk); k.add("shifter", "trim_silver", xform(lathe([(.013, -.004), (.0178, 0), (.013, .006)], 24, "z"), (1.814, 0, .744)))
    gt_ = lambda x, y, z: smax(np.maximum(np.abs(x - 1.815) / 1.45, np.abs(y)) * .6 + np.hypot((x - 1.815) / 1.45, y) * .4 - (.036 - .30 * (z - .665)) + .0022 * np.cos((z - .665) * 2 * np.pi / .014), np.maximum(z - .742, .650 - z), .006); k.add("shifter", "leather", mesh(gt_, (1.74, -.06, .64), (1.89, .06, .76), .0036))
    q = np.array([(1.690, .080), (1.705, .090), (1.895, .090), (1.910, .080), (1.910, -.080), (1.895, -.090), (1.705, -.090), (1.690, -.080)]); k.add("console", "trim_silver", sweep(np.c_[q, .6665 - .02 * step01(1.6, 2.0, q[:, 0])], .0018, 6, closed=True, caps=False))
    k.node("handbrake", (2.115, .0, .655)); k.add("handbrake", "leather", sweep(curve([(2.105, 0, .660), (2.04, 0, .668), (1.965, 0, .676), (1.915, 0, .680)], 6), np.interp(np.arange(19), [0, 5, 18], [.011, .0135, .0150])[:len(curve([(2.105, 0, .660), (2.04, 0, .668), (1.965, 0, .676), (1.915, 0, .680)], 6))], 14)); k.add("handbrake", "trim_silver", xform(lathe([(0, .010), (.006, .009), (.0075, .004), (.0075, -.006)], 20, "x"), (1.905, 0, .681), rot=("z", 180)))
    k.add("console", "dash_accent", *[rbox((1.760 + .032 * i, .062, .6655 - .0016 * i), (.012, .012, .0025), .002, 2) for i in range(1, 5)])
    # ---------- volante, coluna e hastes
    tilt = 24; piv = np.array([1.690, DY, .925]); ax = np.array([np.cos(np.radians(tilt)), 0, np.sin(np.radians(tilt))])
    for nm, sp in (("steering", False), ("steering_sport", True)):
        k.node(nm, piv, axis=[float(a) for a in ax])
        for mt, m in wheel_local(sp).items(): k.add(nm, mt, xform(xform(m, rot=("y", -tilt)), piv))
        for s in (1, -1): k.add(nm, "alu" if sp else "gloss_black", xform(xform(mesh(lambda x, y, z: smax(box(x, y, z, (-.050, s * .118, .034), (.0030, .017, .044), .003), -(np.hypot(y - s * .095, z + .03) - .035), .004), (-.06, min(s * .08, s * .16), -.03), (-.04, max(s * .08, s * .16), .09), .004), rot=("y", -tilt)), piv))
    coluna(k, piv, ax)
    pedais(k)
