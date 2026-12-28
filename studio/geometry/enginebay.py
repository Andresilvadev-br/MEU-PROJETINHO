"""Cofre e motor transversal de três ou quatro cilindros, com peças separadas por posição de preparação.
Escrito nas cotas do Tairus; B.MOTOR desloca o conjunto e diz quantos cilindros tem e se há turbo."""
from solids import *
from sdfkit import *
from exterior import both
from corpo import B, raw

def hose(k, node, mat, pts, r, clamp=True):
    p = curve(pts, 9); k.add(node, mat, sweep(p, r, 14))
    if clamp:
        for i, j in ((1, 2), (-3, -2)): d = p[j] - p[i]; d /= np.linalg.norm(d); k.add(node, "alu", sweep([p[i], p[i] + d * .009], r + .002, 16))

def turbo(c, s=1.0):
    """Caracol do compressor (alumínio), carcaça da turbina (ferro) e corpo central; eixo em y."""
    c = np.asarray(c, float); o = {}
    def vol(y0, R0, r0, r1, ex):
        def F(x, y, z):
            X, Y, Z = (x - c[0]) / s, (y - c[1]) / s, (z - c[2]) / s; R = np.hypot(X, Z); a = (np.arctan2(Z, X) - ex) % (2 * np.pi); r = r0 + (r1 - r0) * a / (2 * np.pi)
            v = np.hypot(R - R0 - r * .35, Y - y0) - r; d = smax(R - R0 - .004, np.abs(Y - y0) - .015, .006); q = smin(v, d, .010); e = np.array([np.cos(ex), np.sin(ex)]); t = np.array([-e[1], e[0]]); p = e * (R0 + r1 * .35)
            return s * smin(q, capsule(X, Y, Z, (p[0], y0, p[1]), (p[0] - t[0] * .085, y0, p[1] - t[1] * .085), r1 * .95), .010)
        return F
    lo, hi = c - np.array([.13, .10, .13]) * s, c + np.array([.13, .10, .13]) * s
    F = vol(.045, .034, .010, .021, np.pi * .5); inlet = lambda x, y, z: smin(F(x, y, z), s * smax(cyl((x - c[0]) / s, (y - c[1]) / s, (z - c[2]) / s, (0, .078, 0), "y", .030, .024), -(np.hypot((x - c[0]) / s, (z - c[2]) / s) - .0235), .003), .006 * s); o["alu"] = mesh(inlet, lo, hi, .0045)
    T = vol(-.042, .032, .012, .023, np.pi * 1.25); o["hot"] = mesh(lambda x, y, z: smin(T(x, y, z), s * cyl((x - c[0]) / s, (y - c[1]) / s, (z - c[2]) / s, (0, -.075, 0), "y", .032, .018), .008), lo, hi, .0045); o["cast"] = merge(xform(lathe([(.026, -.024), (.026, -.016), (.018, -.012), (.018, .016), (.030, .020), (.030, .028)], 32), c), sweep([c + [0, 0, .02], c + [0, 0, .055]], .008, 10)); return o

def main():
    k = Kit(); E = lambda *a: k.add(*a); M = {**dict(d=(0., 0., 0.), cil=3, turbo=1), **getattr(B, "MOTOR", {})}; D = np.array(M["d"], float); cy = np.linspace(-.32, -.06, 3) if M["cil"] == 3 else np.linspace(-.335, -.045, M["cil"]); tb = M["turbo"]
    # cofre: paredes, longarinas, torres
    def bay(x, y, z):
        a = np.abs(y); w = smax(.605 - a - .08 * step01(.9, .3, x) * 0, a - .70, .02); w = smax(w, np.maximum(z - .845, .28 - z), .02); w = smax(w, np.maximum(.24 - x, x - 1.16), .01); t = smax(np.sqrt((x - .885)**2 + (a - .60)**2) - .092 - .25 * np.maximum(.86 - z, 0), np.maximum(z - .885, .60 - z), .02); f = box(x, y, z, (1.140, 0, .62), (.012, .76, .36), .01); return smax(smin(smin(w, t, .035), f, .03), -np.maximum(np.hypot(x - .855, z - .329) - .418, .452 - a), .010)      # deixa livre a caixa de roda
    m = refine(mesh(bay, (.22, 0, .26), (1.17, .78, 1.0), .010, half=True), bay)
    pad = lambda x, y, z: np.maximum(1.110 - x, np.maximum(polygon(np.abs(y), z, [(-.1, .36), (.40, .36), (.54, .52), (.56, .80), (.52, .895), (-.1, .895)], .02), 0 * x - 1)); mat, m = cut(m, pad, bay); k.add("engine_bay", "carpet", mirror(offset(mat, .007))); k.add("engine_bay", "jamb", mirror(m))      # manta acústica na parede corta-fogo
    for yy in (-.46, -.23, 0., .23, .46):
        for zz in (.62, .86): E("engine_bay", "black", xform(lathe([(0, .013), (.003, .012), (.005, .006), (.006, 0)], 16, "z"), (1.120, yy, zz), ("y", -90)))
    E("engine_bay", "black", rbox((.68, 0, .252), (.46, .60, .006), .004), rbox((.225, 0, .772), (.030, .54, .018), .010), rbox((1.115, 0, .930), (.045, .62, .012), .008)); both(k, "engine_bay", "metal_dark", xform(lathe([(0, .020), (.022, .020), (.024, .012), (.045, .010), (.048, 0)], 28, "z"), (.885, .600, .884)))
    for a in range(3): both(k, "engine_bay", "alu", xform(lathe([(0, .008), (.006, .008), (.0075, 0)], 6, "z", angle=20), (.885 + .036 * np.cos(a * 2.094), .600 + .036 * np.sin(a * 2.094), .892)))
    # bloco, cárter, cabeçote
    def block(x, y, z):
        F = smax(box(x, y, z, (.660, -.19, .555), (.115, .205, .130), .015), -1, .01); ribs = .006 * step01(.30, .80, np.cos(y * 2 * np.pi / .046)) * step01(.105, .095, np.abs(z - .555)); F = F - ribs * .8; pan = box(x, y, z, (.655, -.19, .365), (.100, .175, .070), .030); hd = box(x, y, z, (.640, -.19, .735), (.105, .205, .055), .012); F = smin(smin(F, pan, .015), hd, .006)
        return smin(F, smin(cyl(x, y, z, (.700, .12, .500), "y", .150 - .22 * np.clip(y - .06, 0, .3), .13, .02), box(x, y, z, (.735, .20, .455), (.10, .11, .10), .04), .03), .015)
    m = mesh(block, (.48, -.43, .27), (.90, .36, .82), .008); gb, bl = cut(m, lambda x, y, z: .022 - y, block); k.add("engine_block", "block", bl); k.add("gearbox", "alu", gb)
    cover = lambda x, y, z: smax(box(x, y, z, (.640, -.19, .812), (.112, .200, .030), .018) - .003 * step01(.20, .80, np.cos((x - .64) * 2 * np.pi / .032)) * step01(.112, .119, np.abs(y + .19)) * step01(.089, .082, np.abs(x - .64)), -1, .01); k.add("valve_cover", "engine_plastic", refine(mesh(cover, (.51, -.41, .77), (.77, .03, .86), .0045), cover)); k.add("valve_cover", "dash_accent", rbox((.640, -.19, .845), (.058, .100, .003), .0025))
    for yy in cy: k.add("spark_plugs", "engine_plastic", rbox((.705, yy, .858), (.022, .016, .013), .005), sweep([(.725, yy, .860), (.752, yy, .855), (.765, yy + .02, .835)], .006, 8)); k.add("spark_plugs", "red_part", rbox((.692, yy, .8725), (.008, .012, .002), .0015, 2))
    k.add("engine_bay", "engine_plastic", sweep(curve([(.765, -.30, .835), (.775, -.15, .838), (.775, .05, .832), (.80, .25, .80)], 8), .009, 10)); k.add("oil", "yellow", xform(lathe([(0, .020), (.016, .020), (.024, .016), (.025, 0)], 12, "z", angle=20), (.585, -.345, .843)))
    if M.get("vareta", 1): k.add("oil", "yellow", sweep(curve([(.535, -.30, .60), (.505, -.30, .78), (.50, -.30, .855)], 6), .003, 8), xform(torus_m(.010, .0035), (.50, -.30, .866)))
    # admissão: coletor com três dutos, borboleta; caixa de ar original e admissão fria
    man = lambda x, y, z: smin(box(x, y, z, (.845, -.19, .700), (.052, .195, .060), .035), 9 + 0 * x, .01)
    def f(x, y, z):
        F = man(x, y, z)
        for yy in cy: F = smin(F, capsule(x, y, z, (.84, yy, .73), (.74, yy, .745), .023), .015)
        return F
    k.add("intake_manifold", "engine_plastic", mesh(f, (.70, -.41, .62), (.92, .03, .79), .0065)); k.add("intake_manifold", "alu", xform(lathe([(.028, -.03), (.036, -.028), (.036, .025), (.028, .028)], 32), (.850, .040, .705)), rbox((.850, .045, .752), (.022, .018, .018), .005))
    k.node("intake_stock"); k.add("intake_stock", "engine_plastic", mesh(lambda x, y, z: smin(box(x, y, z, (.42, .43, .690), (.120, .115, .095), .022) - .003 * step01(.10, .70, np.cos(x * 2 * np.pi / .035)) * step01(.755, .765, z), box(x, y, z, (.42, .43, .700), (.126, .121, .006), .004), .004), (.28, .29, .58), (.56, .57, .81), .0050)); hose(k, "intake_stock", "hose", [(.44, .325, .715), (.44, .26, .73), (.425, .20, .715), (.415, .145, .690)], .030); k.add("intake_stock", "engine_plastic", sweep(curve([(.34, .43, .74), (.28, .43, .80), (.21, .40, .835), (.165, .36, .84)], 6), .030, 14))
    k.node("intake_cold"); hose(k, "intake_cold", "hose_sport", [(.34, .43, .640), (.40, .36, .70), (.43, .25, .725), (.415, .145, .690)], .035); k.add("intake_cold", "red_part", mesh(lambda x, y, z: smax(cyl(x, y, z, (.33, .45, .635), "y", .066, .070, .01) - .004 * np.cos(np.arctan2(z - .635, x - .33) * 30), -1, .01), (.24, .36, .55), (.42, .54, .72), .0045)); k.add("intake_cold", "alu", xform(lathe([(0, .012), (.055, .010), (.060, 0)], 40), (.33, .520, .635)))
    # turbos trocáveis, coletor e downpipe; o aspirado só tem coletor e escape
    for nm, s in (("turbo_stock", 1.0), ("turbo_hybrid", 1.10), ("turbo_big", 1.30))[0 if tb else 1:]:      # no aspirado só existem como kit de conversão
        k.node(nm)
        for mt, m in turbo((.415, .065, .690), s).items(): k.add(nm, mt, m)
        k.add(nm, "alu", xform(lathe([(0, .022), (.020, .022), (.026, .014), (.026, -.014), (.020, -.02), (0, -.02)], 24, "z"), (.375, .16, .60))); k.add(nm, "metal", sweep([(.375, .16, .62), (.385, .03, .66)], .004, 8))
    alvo = lambda q: ((.47 - .04 * q, -.10 + .12 * q, .675 - .005 * q), .024 + .002 * (q > .99)) if M["cil"] == 3 else ((.47 - .04 * q, -.13 + .15 * q, .675 - .005 * q), .023)
    def col(x, y, z):
        F = None
        for i, yy in enumerate(cy):
            q = i / (len(cy) - 1); p, r = alvo(q) if i != 1 or len(cy) != 3 else ((.46, -.05, .672), .024); c_ = capsule(x, y, z, (.545, yy, .72), p, r); F = c_ if F is None else smin(F, c_, .015)
        return F
    k.add("manifold", "cast", mesh(col, (.38, -.38, .62), (.58, .07, .77), .0065) if M["cil"] != 3 else mesh(col, (.38, -.36, .62), (.58, .07, .77), .0065))
    k.add("manifold", "alu", mesh(lambda x, y, z: smax(np.abs(box(x, y, z, (.49, -.21, .752), (.075, .135, .030), .028)) - .0015, .748 - z, .004), (.40, -.36, .74), (.58, -.06, .79), .005)); k.node("downpipe_stock"); k.node("downpipe_sport"); dp = curve([(.415, -.015, .690), (.36, -.06, .62), (.36, -.08, .50), (.46, -.06, .34), (.75, .0, .245), (1.30, .06, .205)], 8); k.add("downpipe_stock", "hot", sweep(dp, .028, 14), sweep(dp[13:22], .048, 20)); k.add("downpipe_sport", "exhaust", sweep(dp, .037, 16), sweep(dp[14:18], .046, 20))
    for cp in ("charge_pipe",) if tb else ("turbo_hybrid", "turbo_big"): hose(k, cp, "hose", [(.375, .11, .60), (.36, .20, .52), (.45, .33, .46), (.70, .36, .56), (.86, .22, .68), (.855, .085, .705)], .026)
    # correia de acessórios
    for (x, z), r in (((.66, .47), .070), ((.545, .60), .032), ((.60, .72), .040), ((.755, .62), .045)): k.add("belt_drive", "metal_dark", xform(lathe([(0, -.012), (r * .35, -.014), (r * .4, -.006), (r * .85, -.006), (r, -.012), (r - .003, -.006), (r, 0), (r - .003, .006), (r, .012), (0, .012)], 40), (x, -.425, z)))
    import math
    hull = [(.66, .47, .070), (.755, .62, .045), (.60, .72, .040), (.545, .60, .032)]; P = []
    for i in range(4):
        (xa, za, ra), (xb, zb, rb) = hull[i], hull[(i + 1) % 4]; d = np.array([xb - xa, zb - za]); l = np.linalg.norm(d); d /= l; nn = np.array([d[1], -d[0]]); ca = (ra - rb) / l; nn = nn * math.sqrt(1 - ca * ca) + d * ca; P.append((np.array([xa, za]) + nn * ra, np.array([xb, zb]) + nn * rb, i, nn))
    pts = []
    for i in range(4):
        a, b, _, n0 = P[i]; pts += [a * (1 - t) + b * t for t in np.linspace(0, 1, 8)]; j = (i + 1) % 4; cx = np.array(hull[j][:2]); r = hull[j][2]; a0 = math.atan2(n0[1], n0[0]); a1 = math.atan2(P[j][3][1], P[j][3][0]); da = (a1 - a0 + math.pi * 2) % (2 * math.pi); da = da if da < math.pi * 1.5 else da - 2 * math.pi; pts += [cx + r * np.array([math.cos(a0 + da * t), math.sin(a0 + da * t)]) for t in np.linspace(0, 1, 10)[1:-1]]
    k.add("belt_drive", "belt", sweep([(p[0], -.425, p[1]) for p in pts], 1, section=np.array([(-.0025, -.010), (.0025, -.010), (.0025, .010), (-.0025, .010)]), closed=True, caps=False, up=(0, 1, 0))); k.add("alternator", "alu", mesh(lambda x, y, z: cyl(x, y, z, (.545, -.35, .60), "y", .058, .055, .012) - .003 * np.cos(np.arctan2(z - .60, x - .545) * 14), (.47, -.42, .53), (.62, -.28, .67), .006))
    # arrefecimento
    for nm, t in (("radiator_stock", .016), ("radiator_sport", .026)):
        k.node(nm); k.add(nm, "alu" if t > .02 else "metal_dark", rbox((.235, 0, .560), (t, .305, .190), .004, 1), *[rbox((.235 - t - .0006, 0, z), (.0012, .300, .0012), .0004, 1) for z in np.linspace(.38, .74, 34)]); k.add(nm, "engine_plastic" if t < .02 else "alu", rbox((.235, .325, .560), (t + .006, .024, .195), .008), rbox((.235, -.325, .560), (t + .006, .024, .195), .008))
    k.add("fan_shroud", "engine_plastic", mesh(lambda x, y, z: smax(box(x, y, z, (.285, 0, .560), (.018, .300, .185), .01), -(np.hypot(np.abs(y) - .150, z - .560) - .132), .006), (.25, -.31, .36), (.32, .31, .76), .008))
    for s, nm in ((1, "fan_l"), (-1, "fan_r")): k.node(nm, (.290, s * .150, .560)); k.add(nm, "engine_plastic", xform(lathe([(0, .016), (.034, .014), (.038, -.012)], 28, "x"), (.290, s * .15, .56)), *[xform(xform(rbox((0, .080, 0), (.0025, .046, .017), .002, 1), rot=("y", 28)), rot=("x", a), move=(.290, s * .15, .56)) for a in np.arange(7) * 360 / 7])
    k.node("coolant_tank"); k.add("coolant_tank", "coolant", mesh(lambda x, y, z: box(x, y, z, (.62, .505, .770), (.075, .058, .060), .035), (.52, .43, .69), (.72, .58, .85), .007)); k.add("coolant_tank", "engine_plastic", xform(lathe([(0, .026), (.024, .026), (.028, .020), (.028, -.004)], 14, "z", angle=20), (.62, .505, .832))); hose(k, "hoses", "hose", [(.250, -.30, .72), (.33, -.32, .78), (.43, -.35, .77), (.545, -.33, .755)], .019); hose(k, "hoses", "hose", [(.250, .30, .42), (.36, .30, .40), (.50, .16, .42), (.58, .06, .47)], .019); hose(k, "hoses", "hose", [(.60, .46, .73), (.55, .36, .76), (.50, .22, .77), (.56, .03, .76)], .010)
    # intercooler frontal opcional
    for nm, z, hh, t in (("opt_ic_front", .450, .075, .028), ("opt_ic_front_big", .450, .115, .040)):
        k.node(nm); k.add(nm, "alu", rbox((.165, 0, z), (t, .270, hh), .004, 1), *[rbox((.165 - t - .0008, 0, zz), (.0016, .265, .0022), .0006, 1) for zz in np.linspace(z - hh * .85, z + hh * .85, int(hh * 150))], rbox((.165, .295, z), (t, .030, hh * .9), .015), rbox((.165, -.295, z), (t, .030, hh * .9), .015))
    # bateria, caixa de fusíveis, ECU, fluido de freio, água do limpador
    k.add("battery", "black", rbox((.955, .400, .735), (.088, .120, .085), .006)); k.add("battery", "engine_plastic", rbox((.955, .400, .826), (.090, .122, .008), .004)); k.add("battery", "red_part", rbox((.905, .480, .842), (.020, .018, .010), .005)); k.add("battery", "metal", rbox((.905, .320, .840), (.016, .014, .008), .003)); k.add("battery", "red_part", sweep(curve([(.905, .48, .848), (.84, .46, .86), (.80, .36, .83), (.78, .28, .78)], 6), .006, 8)); k.add("battery", "white", rbox((.965, .400, .8345), (.045, .070, .0006), .0003, 1))
    k.add("ecu", "alu", rbox((1.055, .120, .800), (.018, .095, .070), .006), *[rbox((1.035, .120 + .018 * i, .800), (.006, .004, .062), .002, 1) for i in range(-4, 5)]); k.add("engine_bay", "engine_plastic", rbox((.760, .505, .800), (.055, .055, .035), .010), rbox((.760, .505, .838), (.057, .057, .005), .004)); k.add("engine_bay", "white", mesh(lambda x, y, z: box(x, y, z, (1.055, .360 - .60, .870), (.032, .045, .030), .015), (1.00, -.31, .82), (1.10, -.17, .92), .006)); k.add("engine_bay", "yellow", xform(lathe([(0, .02), (.018, .02), (.021, .014), (.021, 0)], 12, "z", angle=20), (1.055, -.24, .898))); k.add("engine_bay", "metal_dark", xform(lathe([(0, .05), (.06, .045), (.105, .02), (.105, -.02), (.07, -.045), (0, -.05)], 40, "x"), (1.085, .360, .80 - .08))) if False else None
    k.add("engine_bay", "hose_sport", xform(lathe([(0, .012), (.022, .012), (.026, .004), (.026, -.01)], 14, "z", angle=20), (.33, -.47, .800))); k.add("engine_bay", "engine_plastic", sweep([(.33, -.47, .60), (.33, -.47, .79)], .020, 14))
    if D.any():
        for ms in k.parts.values(): ms[:] = [Mesh(m.v + D, m.f, m.n) for m in ms]
        for q in k.nodes.values(): q["pivot"] = [float(a) for a in np.array(q["pivot"]) + D] if any(q["pivot"]) else q["pivot"]
    # calha do para-lama: fecha o vão entre a borda da lataria e a parede do cofre, com a borracha que veda o capô
    xs = np.linspace(.27, 1.165, 90) + D[0]; hp = B.HOOD[(B.HOOD[:, 1] > .3) & (B.HOOD[:, 0] < B.HOOD[:, 0].max() - .02)]; hp = hp[np.argsort(hp[:, 0])]; ye = np.interp(xs, hp[:, 0], hp[:, 1]); lo_, hi_ = np.full(90, .55) + D[2], np.full(90, 1.20) + D[2]
    for _ in range(34): md = (lo_ + hi_) / 2; q = raw(xs, ye, md) < 0; lo_, hi_ = np.where(q, md, lo_), np.where(q, hi_, md)
    ze = (lo_ + hi_) / 2; rail = [(ye + .020, ze - .023), (ye - .002, ze - .024), (ye - .022, ze - .029), (ye - .028, ze - .033), (ye - .029, ze - .040), (ye - .024, ze - .046), (np.maximum(ye, .600) + .004, ze - .080), (np.maximum(ye, .600) + .014, ze - .096), (np.maximum(ye, .600) + .016, np.full(90, .50) + D[2])]
    G = np.array([np.c_[xs, a, b] for a, b in rail]); rl = autonormal(G.reshape(-1, 3), np.array([w for i in range(len(rail) - 1) for j in range(89) for w in ([i * 90 + j, (i + 1) * 90 + j, (i + 1) * 90 + j + 1], [i * 90 + j, (i + 1) * 90 + j + 1, i * 90 + j + 1])]), 50)
    rl = rl if rl.n[:90, 2].mean() > 0 else reverse(rl); both(k, "engine_bay", "jamb", rl); both(k, "engine_bay", "rubber", sweep(np.c_[xs[3:-3], ye[3:-3] - .013, ze[3:-3] - .0215], .0055, 10)); [both(k, "engine_bay", "metal_dark", xform(lathe([(0, .005), (.005, .005), (.006, 0)], 6, "z"), (xs[i], ye[i] - .023, ze[i] - .0285))) for i in (12, 34, 56, 78)]
    if hasattr(B, "motor"): B.motor(k)
    q = ("engine_bay", "jamb")
    if q in k.parts: k.parts[q] = [cut(m, lambda x, y, z: raw(x, y, z) + .0040)[0] for m in k.parts[q]]      # chapa do cofre nunca passa da lataria
    k.tuck(raw, skip=("downpipe*", "opt_ic*", "gearbox")); k.save("enginebay")
def torus_m(R, r): t = np.linspace(0, 2 * np.pi, 21)[:-1]; return sweep(np.c_[R * np.cos(t), 0 * t, R * np.sin(t)], r, 8, closed=True, caps=False)
if __name__ == "__main__": main()
