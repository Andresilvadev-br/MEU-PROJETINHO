"""Chevrolê Cruzeiro — cofre do 1.4 turbo: capa larga de degraus com poço do óleo, turbina e escudo prateados à mostra na frente, sanfona da admissão, tubo preto da pressurização, módulo aletado e caixa de fusíveis."""
from apoio import *

def motor(k):
    P = k.parts
    for q in [q for q in P if q[0] in ("valve_cover", "spark_plugs", "coolant_tank", "ecu", "battery", "oil") or q in (("intake_stock", "engine_plastic"), ("intake_stock", "hose"), ("charge_pipe", "hose"))]: P.pop(q)
    # peças comuns que este carro não tem no mesmo lugar: caixa de fusíveis, reservatório de freio e bocal do lavador
    for q in (("engine_bay", "white"), ("engine_bay", "yellow"), ("engine_bay", "hose_sport"), ("engine_bay", "engine_plastic")):
        if q in P: P[q][:] = [m for m in P[q] if (lambda c: not (c[2] > .70 and np.abs(c[1]) > .12 or c[2] > .84))(m.v.mean(0))]
        if not P.get(q, 1): P.pop(q)
    # ---------- capa do motor: contorno em degraus na frente, platô saltado que sobe na diagonal, poço da tampa de óleo e rebaixo redondo
    PL = [(.900, -.395), (.905, .085), (.880, .118), (.640, .130), (.560, .118), (.552, .020), (.600, -.010), (.612, -.120), (.560, -.150), (.545, -.215), (.505, -.245), (.492, -.400), (.530, -.428), (.840, -.432)]
    PT = [(.880, -.300), (.888, .060), (.700, .085), (.650, .030), (.672, -.130), (.630, -.190), (.590, -.300), (.700, -.345)]
    topo = lambda x, y: .9150 + .012 * step01(.55, .80, x) - .050 * step01(.60, .50, x) - .030 * np.clip((np.abs(y + .155) - .20) / .09, 0, 1)**2
    def capa(x, y, z):
        d = polygon(x, y, PL, .014); e = polygon(x, y, PT, .014); t = topo(x, y) + .0110 * step01(.010, -.012, e)
        for c, l in ((.780, .0022), (.740, .0022)): t = t - l * np.exp(-((x - c - .10 * (y + .15)) / .0030)**2) * step01(.0, -.03, e)      # dois frisos atravessados
        f = smax(z - t, d - .12 * np.maximum(t - z, 0), .016); f = smax(f, .800 - z, .004)
        poco = lambda a, b, r, fundo: np.maximum(np.hypot(x - a, y - b) - r, fundo - z); f = smax(f, -poco(.700, -.350, .040, .884), .007); f = smax(f, -poco(.625, .078, .021, .872), .006); return smax(f, -poco(.822, -.262, .020, .800), .006)
    k.add("valve_cover", "engine_plastic", refine(mesh(capa, (.47, -.45, .79), (.93, .15, .955), .0058), capa))
    # tampa do óleo no fundo do poço, com pega, e argola amarela da vareta
    c = np.array([.700, -.350, .885]); k.add("oil", "black", xform(lathe([(0, .016), (.024, .016), (.029, .012), (.030, 0)], 32, "z"), c), rbox(c + [0, 0, .021], (.0055, .025, .008), .003)); k.add("oil", "yellow", rbox(c + [.013, 0, .0165], (.0035, .010, .0008), .0005, 1))
    an = np.linspace(0, 2 * np.pi, 28)[:-1]; k.add("oil", "yellow", sweep(np.c_[.822 + .013 * np.cos(an), 0 * an - .262, .945 + .013 * np.sin(an)], .0042, 10, closed=True, caps=False), rbox((.822, -.262, .925), (.006, .007, .008), .003)); k.add("oil", "metal", sweep([(.822, -.262, .70), (.822, -.262, .925)], .0035, 8))
    # bobinas escondidas sob a capa: aparecem ao tirar a tampa na oficina
    for yy in np.linspace(-.335, -.045, 4): k.add("spark_plugs", "engine_plastic", rbox((.735, yy, .822), (.024, .017, .016), .005)); k.add("spark_plugs", "red_part", rbox((.712, yy, .8385), (.008, .011, .002), .0015, 2))
    # ---------- frente do motor: escudo térmico dobrado, atuador, carcaça da corrente e chicote
    def escudo(x, y, z):
        q = x - .505 - .10 * (z - .80); r = .0035 * np.cos((y + .10) * 2 * np.pi / .058); t = smax(np.abs(q + r * step01(.86, .83, z)) - .0013, np.maximum(np.abs(y + .075) - .125 + .25 * np.maximum(.78 - z, 0), np.maximum(z - .850, .695 - z)), .0012)
        ab = smax(np.abs(z - .850 + .10 * (x - .53)) - .0013, np.maximum(np.abs(y + .075) - .120, np.abs(x - .540) - .036), .0012); return smin(t, ab, .006)
    k.add("manifold", "alu", refine(mesh(escudo, (.47, -.215, .685), (.585, .060, .865), .0036), escudo)); hx = lathe([(0, .006), (.0055, .006), (.0065, 0)], 6, "x")
    for y, z in ((-.17, .825), (.02, .825), (-.165, .73), (.015, .73)): k.add("manifold", "metal_dark", xform(Mesh(hx.v * [-1, 1, 1], hx.f[:, ::-1], hx.n * [-1, 1, 1]), (.503, y, z)))
    k.add("manifold", "metal", sweep(curve([(.488, -.215, .74), (.478, -.13, .775), (.478, .00, .772), (.500, .060, .72)], 10), .0065, 12))
    cil = lambda x, y, z: smin(cyl(x, y, z, (.545, -.300, .795), "y", .038, .055, .008), smin(cyl(x, y, z, (.545, -.368, .795), "y", .028, .018, .005), box(x, y, z, (.560, -.300, .745), (.030, .042, .040), .010), .012), .008); k.add("manifold", "alu", mesh(cil, (.48, -.40, .69), (.62, -.23, .85), .0042))
    tam = lambda x, y, z: smax(box(x, y, z, (.560, .165, .770), (.052, .036, .080), .022) - .0025 * step01(.2, .8, np.cos(z * 2 * np.pi / .024)), -(np.hypot(x - .540, z - .800) - .014), .004); k.add("intake_manifold", "alu", mesh(tam, (.49, .115, .67), (.63, .215, .87), .0042))
    for p in ([(.500, -.255, .860), (.478, -.262, .80), (.470, -.262, .72), (.500, -.25, .62)], [(.600, -.02, .868), (.560, .010, .862), (.520, .075, .820), (.500, .10, .74)], [(.555, .215, .80), (.60, .250, .83), (.66, .280, .84)]): k.add("engine_bay", "black", sweep(curve(p, 10), .0095, 12))
    k.add("engine_bay", "black", rbox((.482, -.262, .800), (.014, .019, .024), .005), rbox((.545, -.030, .866), (.022, .026, .012), .005))
    # ---------- admissão: caixa de ar atrás do farol direito, luva do sensor e sanfona que desce para a turbina
    cx = lambda x, y, z: smax(smin(box(x, y, z, (.800, -.515, .800), (.092, .066, .085), .022), box(x, y, z, (.800, -.515, .838), (.098, .072, .005), .004), .003), z - .905 + .25 * np.maximum(.76 - x, 0), .016) - .0025 * step01(.2, .8, np.cos(y * 2 * np.pi / .036)) * step01(.89, .90, z)
    k.add("intake_stock", "engine_plastic", mesh(cx, (.69, -.60, .70), (.91, -.43, .92), .0055))
    luva = curve([(.722, -.505, .835), (.660, -.500, .828), (.610, -.492, .818)], 8); k.add("intake_stock", "engine_plastic", sweep(luva, np.interp(np.linspace(0, 1, len(luva)), [0, .15, .2, .8, .85, 1], [.050, .050, .046, .046, .049, .049]), 32)); k.add("intake_stock", "black", rbox((.655, -.500, .884), (.020, .012, .012), .004))
    s = np.linspace(0, 1, 110); p = curve([(.618, -.494, .820), (.550, -.480, .806), (.480, -.445, .780), (.420, -.375, .752), (.392, -.270, .735), (.392, -.130, .725), (.420, .000, .718)], 20); p = np.stack([np.interp(s, np.linspace(0, 1, len(p)), p[:, i]) for i in range(3)], 1)
    k.add("intake_stock", "hose", sweep(p, .0390 + .0052 * np.cos(s * 2 * np.pi * 17) * step01(.0, .05, s) * step01(.72, .62, s), 28)); 
    for i in (3, 104): k.add("intake_stock", "metal", sweep(p[i:i + 4], .0455 if i < 9 else .0410, 28))
    k.add("intake_stock", "engine_plastic", sweep(curve([(.735, -.545, .80), (.60, -.590, .80), (.43, -.585, .785), (.30, -.545, .765), (.255, -.470, .760)], 12), .030, 18))
    # ---------- pressurização: tubo preto que contorna a capa por trás e desce à frente do câmbio
    p = curve([(.895, -.170, .855), (.925, -.050, .868), (.918, .080, .872), (.860, .175, .868), (.760, .222, .850), (.640, .245, .815), (.520, .250, .740), (.440, .240, .640), (.40, .21, .560)], 14); n = len(p); q = np.linspace(0, 1, n)
    k.add("charge_pipe", "engine_plastic", sweep(p, .0325 + .0030 * sum(np.exp(-((q - c_) / .006)**2) for c_ in (.455, .475, .495)), 28)); k.add("charge_pipe", "metal", sweep(p[int(n * .16):int(n * .16) + 3], .0350, 28))
    # ---------- arrefecimento: reservatório claro com líquido rosa atrás, tampa preta com aviso amarelo e mangueiras
    tq = lambda x, y, z: smin(box(x, y, z, (.985, .330, .835), (.062, .080, .062), .034), box(x, y, z, (.940, .275, .850), (.030, .035, .040), .020), .02) - .0018 * np.exp(-((z - .842) / .0025)**2); m = mesh(tq, (.90, .22, .75), (1.07, .43, .92), .0055); ro, br = cut(m, lambda x, y, z: z - .826, tq); k.add("coolant_tank", "coolant", ro); k.add("coolant_tank", "white", br)
    c = np.array([.985, .345, .895]); k.add("coolant_tank", "black", xform(lathe([(0, .026), (.028, .026), (.033, .020), (.033, 0)], 14, "z", angle=20), c)); a = np.linspace(0, 2 * np.pi, 40)[:-1]; k.add("coolant_tank", "yellow", sweep(np.c_[c[0] + .022 * np.cos(a), c[1] + .022 * np.sin(a), 0 * a + c[2] + .0262], .0011, 6, closed=True, caps=False), rbox(c + [0, 0, .0265], (.004, .012, .0006), .0004, 1))
    for q_ in ([(.930, .262, .868), (.880, .245, .895), (.800, .170, .898), (.740, .150, .870), (.690, .160, .800)], [(.940, .300, .800), (.870, .310, .800), (.780, .300, .790), (.690, .250, .740), (.620, .200, .660)]): k.add("hoses", "hose", sweep(curve(q_, 12), .0115, 14))
    k.add("engine_bay", "white", mesh(lambda x, y, z: box(x, y, z, (1.095, .215, .868), (.036, .044, .030), .014), (1.04, .15, .82), (1.15, .28, .91), .006)); c = np.array([1.085, .215, .900]); k.add("engine_bay", "black", xform(lathe([(0, .020), (.022, .020), (.026, .014), (.026, 0)], 14, "z", angle=20), c)); k.add("engine_bay", "yellow", xform(lathe([(0, .0208), (.011, .0208), (.0115, .019)], 24, "z"), c))
    # ---------- módulo do motor: alumínio aletado, em pé e inclinado, com dois conectores e chicotes grossos
    n_ = np.array([-.55, .20, .81]); n_ /= np.linalg.norm(n_); u = np.cross((0, 1., 0), n_); u /= np.linalg.norm(u); w = np.cross(n_, u); R = np.stack([u, w, n_], 1); c = np.array([.655, .375, .828]); po = lambda m: Mesh(m.v @ R.T + c, m.f, m.n @ R.T)
    k.add("ecu", "alu", po(rbox((0, 0, 0), (.082, .058, .010), .004)), *[po(rbox((-.030 + .0105 * i, .006, .013), (.0020, .046, .006), .0015, 1)) for i in range(9)]); k.add("ecu", "black", po(rbox((-.062, -.022, .018), (.016, .024, .014), .004)), po(rbox((-.062, .030, .018), (.016, .024, .014), .004))); k.add("ecu", "white", po(rbox((.070, .0, .0112), (.008, .030, .0006), .0004, 1)))
    for q_ in ([(.605, .350, .845), (.575, .350, .800), (.560, .390, .760), (.600, .460, .770), (.700, .490, .790)], [(.610, .400, .850), (.585, .420, .815), (.590, .470, .800), (.680, .478, .815), (.770, .455, .850), (.900, .440, .855)]): t_ = curve(q_, 14); k.add("engine_bay", "black", sweep(t_, .0135 + .0011 * np.cos(np.arange(len(t_)) * 2.1), 14))
    k.add("engine_bay", "yellow", rbox((.560, .398, .768), (.014, .017, .012), .004))
    # ---------- central elétrica e bateria: base alta com tampa em pirâmide truncada, travas e cabo vermelho
    bs = lambda x, y, z: box(x, y, z, (.835, .535, .775), (.108, .068, .095), .010); k.add("battery", "black", mesh(bs, (.71, .45, .66), (.96, .62, .89), .006))
    def tp(x, y, z): h = np.clip((z - .862) / .05, 0, 1); f = smax(smax(np.maximum(np.abs(x - .835) - .114 + .022 * h, np.abs(y - .535) - .074 + .018 * h), z - .912, .008), .858 - z, .002); return f + .0022 * step01(.0045, .002, np.abs(np.maximum(np.abs(x - .835) - .070, np.abs(y - .535) - .035))) * step01(.900, .908, z)
    k.add("battery", "engine_plastic", refine(mesh(tp, (.71, .45, .85), (.96, .62, .92), .0048), tp)); k.add("battery", "engine_plastic", *[rbox(p_, h_, .003) for p_, h_ in (((.722, .505, .866), (.006, .012, .018)), ((.722, .565, .866), (.006, .012, .018)), ((.948, .535, .866), (.006, .014, .018)))]); k.add("battery", "white", rbox((.835, .535, .9105), (.030, .018, .0006), .0004, 1)); k.add("battery", "red_part", rbox((.735, .478, .846), (.012, .012, .009), .004), sweep(curve([(.735, .478, .846), (.690, .470, .835), (.640, .480, .790), (.60, .47, .72)], 10), .0070, 10))
    # ---------- painel preto da frente, preso por presilhas, com etiqueta e trinco
    BD = [(.120, -.1), (.128, .30), (.165, .480), (.225, .585), (.330, .615), (.400, .610), (.395, .560), (.345, .500), (.318, .380), (.312, -.1)]
    def band(x, y, z):
        t = -raw(x, y, z); a_ = np.abs(y); f = smax(np.abs(t - .042 - .010 * step01(.275, .30, x) * step01(.40, .34, a_) - .0035 * step01(.2, .8, np.cos((a_ - .20) * 2 * np.pi / .16)) * step01(.17, .19, x) * step01(.265, .245, x)) - .0048, smax(polygon(x, a_, BD, .012), .600 - z, .004), .004); return smax(f, -np.maximum(a_ - .045, np.abs(x - .215) - .045), .004)
    k.add("engine_bay", "engine_plastic", mirror(refine(mesh(band, (.09, 0, .58), (.42, .64, .95), .0058, half=True), band))); pr = lathe([(0, .004), (.0045, .0042), (.006, .0028), (.0105, .0024), (.0115, 0)], 20, "z")
    def senta(m, x, y, sobe=0.):
        zs = np.linspace(1.0, .55, 500); f = band(np.full(500, x), np.full(500, y), zs); i = int(np.argmax(f < 0)); p = np.array([x, y, zs[i]]); n = normals(band, p[None])[0]; a = np.cross((0, 1., 0), n); a /= np.linalg.norm(a); R = np.stack([a, np.cross(n, a), n], 1); return Mesh(m.v @ R.T + p + n * sobe, m.f, m.n @ R.T)
    for x, y in ((.165, .12), (.168, .30), (.205, .47), (.290, .570), (.300, .10), (.300, .28), (.335, .45), (.375, .588)):
        for s_ in (1, -1): k.add("engine_bay", "black", senta(pr, x, s_ * y, -.0004))
    k.add("engine_bay", "white", senta(rbox((0, 0, 0), (.026, .040, .0007), .0004, 1), .262, -.17)); k.add("engine_bay", "yellow", senta(rbox((0, 0, 0), (.026, .008, .0007), .0004, 1), .262, -.219)); k.add("engine_bay", "black", senta(rbox((0, 0, 0), (.004, .034, .0004), .0003, 1), .252, -.17, .0008), senta(rbox((0, 0, 0), (.004, .034, .0004), .0003, 1), .272, -.17, .0008))
    for (n, mt), L_ in list(P.items()):       # o que passaria por dentro do painel da frente sai
        if n.startswith("intake_"):
            for i, m in enumerate(L_): c = m.v[m.f].mean(1); L_[i] = Mesh(m.v, m.f[(-raw(*c.T) > .060) | (c[:, 0] > .43)], m.n)
