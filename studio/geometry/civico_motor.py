"""Ronda Cívico — cofre do 2.0 aspirado: tampa de válvulas nervurada com quatro bobinas, vareta laranja, caixa de ar e bandeja plástica da frente."""
from apoio import *
from solids import _grid

def motor(k):
    for q in (("valve_cover", "engine_plastic"), ("valve_cover", "dash_accent"), ("spark_plugs", "engine_plastic"), ("spark_plugs", "red_part"), ("coolant_tank", "coolant"), ("coolant_tank", "engine_plastic")): k.parts.pop(q, None)
    k.parts[("hoses", "hose")] = k.parts[("hoses", "hose")][:-3] if len(k.parts[("hoses", "hose")]) > 6 else k.parts[("hoses", "hose")]
    # tampa de válvulas: corpo alto atrás e degrau das bobinas na frente
    def tampa(x, y, z):
        yy = y + .19; f = smax(box(x, y, z, (.705, -.19, .800), (.070, .218, .052), .016), -9., .01); f = f + .003 * step01(.0035, .001, np.abs(np.abs(yy) - .150)) * step01(.835, .848, z) - .003 * step01(.030, .026, np.abs(x - .715)) * step01(.150, .144, np.abs(yy)) * step01(.840, .850, z)
        d = box(x, y, z, (.625, -.19, .778), (.034, .205, .040), .010); return smin(f, d, .010)
    k.add("valve_cover", "engine_plastic", refine(mesh(tampa, (.57, -.43, .72), (.80, .06, .88), .0045), tampa)); cy = np.linspace(-.335, -.045, 4)
    for yy in cy:
        k.add("spark_plugs", "engine_plastic", mesh(lambda x, y, z: smin(box(x, y, z, (.618, yy, .828), (.026, .023, .014), .008), box(x, y, z, (.583, yy, .820), (.014, .016, .011), .004), .004), (.55, yy - .04, .79), (.66, yy + .04, .86), .0032)); k.add("spark_plugs", "metal", xform(lathe([(0, .008), (.005, .008), (.006, 0)], 6, "z", angle=20), (.636, yy + .015, .840)))
        k.add("spark_plugs", "black", sweep(curve([(.570, yy, .818), (.552, yy + .006, .812), (.548, yy + .030, .800)], 6), .0045, 8))
    k.add("engine_bay", "black", sweep([(.548, yy, .800) for yy in np.linspace(-.38, .04, 12)], .0085, 10)); k.add("oil", "hose_orange", xform(rbox((0, 0, 0), (.0045, .015, .013), .004, 2), (.606, -.190, .888)), xform(lathe([(0, .012), (.012, .010), (.0135, 0), (.008, -.030)], 18, "z"), (.606, -.190, .862)))
    # protetor de calor do escape, bomba de ar e suporte de alumínio na frente do bloco
    esc = lambda x, y, z: smax(np.abs(box(x, y, z, (.560, -.170, .710), (.030, .080, .060), .020)) - .0020, z - .762, .004); k.add("manifold", "alu", mesh(esc, (.51, -.27, .63), (.61, -.07, .78), .0042)); k.add("manifold", "metal_dark", xform(lathe([(0, .028), (.008, .026), (.010, .010), (.013, 0)], 6, "x", angle=20), (.524, -.170, .715), ("y", 180)))
    # reservatório claro à direita do motor, com tampa e mangueira
    m = lambda x, y, z: smin(box(x, y, z, (.800, -.520, .775), (.075, .062, .052), .026), box(x, y, z, (.770, -.470, .800), (.040, .036, .034), .016), .02); k.add("coolant_tank", "white", mesh(m, (.70, -.60, .70), (.90, -.41, .85), .006)); k.add("coolant_tank", "engine_plastic", xform(lathe([(0, .024), (.022, .024), (.026, .018), (.026, -.006)], 14, "z", angle=20), (.770, -.480, .838))); k.add("hoses", "hose", sweep(curve([(.735, -.470, .795), (.690, -.460, .790), (.660, -.445, .760), (.640, -.430, .700)], 8), .010, 10))
    # caixa de ar com tampa inclinada e duto sanfonado até a borboleta
    k.add("intake_stock", "engine_plastic", mesh(lambda x, y, z: smax(box(x, y, z, (.560, .400, .772), (.112, .128, .050), .010), z - .800 - .20 * (x - .56) - .004 * step01(.3, .7, np.cos((y - .40) * 2 * np.pi / .045)) * step01(.10, .085, np.abs(x - .57)), .006), (.43, .25, .70), (.69, .55, .86), .0052))
    s = np.linspace(0, 1, 60); p = curve([(.650, .330, .790), (.720, .275, .815), (.800, .190, .800), (.880, .100, .735), (.900, .055, .690)], 20); p = np.stack([np.interp(s, np.linspace(0, 1, len(p)), p[:, i]) for i in range(3)], 1); k.add("intake_stock", "hose", sweep(p, .036 + .0040 * np.cos(s * 2 * np.pi * 10), 22))
    # fluido de freio e caixa de fusíveis alta
    k.add("engine_bay", "white", mesh(lambda x, y, z: box(x, y, z, (1.120, .250, .800), (.034, .042, .030), .014), (1.06, .19, .75), (1.18, .31, .85), .006)); k.add("engine_bay", "black", xform(lathe([(0, .020), (.022, .020), (.025, .014), (.025, 0)], 14, "z", angle=20), (1.120, .250, .826)))
    # bandeja entre o farol e o radiador: segue o avesso do capô, com recorte do trinco, grelha e presilhas
    BD = [(.185, -.1), (.205, .30), (.262, .500), (.330, .600), (.520, .600), (.500, .520), (.455, .440), (.440, .30), (.440, -.1)]
    def band(x, y, z):
        t = -raw(x, y, z); a = np.abs(y); f = smax(np.abs(t - .044 - .012 * step01(.105, .125, a) * step01(.42, .40, x) * 0 - .014 * step01(.42, .36, x) * step01(.200, .180, a)) - .0048, smax(polygon(x, a, BD, .012), .56 - z, .004), .004); f = smax(f, -np.maximum(a - .038, np.abs(x - .275) - .055), .004)
        for j in range(5): f = smax(f, -np.maximum(np.abs(y - .330 - .020 * j) - .005, np.abs(x - .355) - .035), .003)
        return f
    m = refine(mesh(band, (.12, -.63, .56), (.56, .63, .86), .0062), band); k.add("engine_bay", "engine_plastic", m); pr = lathe([(0, .004), (.0045, .0042), (.006, .0028), (.0105, .0024), (.0115, 0)], 20, "z")
    def senta(m, x, y, sobe=0.0):
        zs = np.linspace(.95, .56, 500); f = band(np.full(500, x), np.full(500, y), zs)
        if (f < 0).sum() < 2: return None
        i = int(np.argmax(f < 0)); p = np.array([x, y, zs[i]]); n = normals(band, p[None])[0]; a = np.cross((0, 1., 0), n); a /= np.linalg.norm(a); R = np.stack([a, np.cross(n, a), n], 1); return Mesh(m.v @ R.T + p + n * sobe, m.f, m.n @ R.T)
    for x, y in ((.215, .08), (.225, .20), (.240, .33), (.285, .46), (.345, .56), (.425, .12), (.425, .25), (.470, .50)):
        for s_ in (1, -1):
            q = senta(pr, x, s_ * y, -.0006)
            if q is not None: k.add("engine_bay", "metal_dark", q)
    for w_, x, y, mt in ((.034, .330, -.420, "white"), (.022, .385, -.420, "yellow")):
        q = senta(rbox((0, 0, 0), (w_ * .55, .020, .0008), .0005, 1), x, y)
        if q is not None: k.add("engine_bay", mt, q)
    b = np.array([.955 + .05, .400, .735 - .03]); k.add("battery", "red_part", rbox(b + [-.045, .045, .115], (.024, .052, .016), .005)); k.add("battery", "metal_dark", rbox(b + [.018, 0, .0945], (.012, .123, .0018), .001, 1))
    for (n, mt), L_ in list(k.parts.items()):       # o que passaria por dentro da bandeja sai
        if n.startswith("intake_"):
            for i, m in enumerate(L_): c = m.v[m.f].mean(1); L_[i] = Mesh(m.v, m.f[(-raw(*c.T) > .062) | (c[:, 0] > .54)], m.n)
