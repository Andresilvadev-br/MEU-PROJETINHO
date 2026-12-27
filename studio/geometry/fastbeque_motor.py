"""Fiati Fastbeque — o que aparece ao abrir o capô: capa larga com escudo em relevo, travessa da frente com presilhas, duto sanfonado, reservatório rosa e lavador."""
from apoio import *

def motor(k):
    PL = [(.468, -.290), (.468, -.010), (.505, .080), (.600, .128), (.880, .128), (.925, .085), (.925, -.440), (.880, -.472), (.640, -.478), (.540, -.425)]
    ES = [(.500, -.100), (.500, .010), (.575, .085), (.815, .098), (.850, .070), (.850, -.170), (.815, -.200), (.575, -.180)]
    topo = lambda x, y: .9560 - .060 * np.maximum(.62 - x, 0) / .16 - .016 * ((y + .17) / .30)**2
    def capa(x, y, z):
        d = polygon(x, y, PL, .012); e = polygon(x, y, ES, .010); t = topo(x, y) + .0080 * step01(.005, -.010, e) - .0035 * np.exp(-((e + .024) / .0035)**2); f = smax(z - t, smax(d - .10 * np.maximum(t - z, 0), -1, .004), .022)
        f = smax(f, -(np.hypot((x - .665) / 1.25, y + .335) - .040), .010); return smax(f, -(np.hypot(x - .835, y + .385) - .015), .005)
    k.add("valve_cover", "engine_plastic", refine(mesh(capa, (.44, -.505, .868), (.955, .155, .985), .0062), capa)); k.add("valve_cover", "black", *[xform(lathe([(0, 0), (r, 0)], 28, "z"), (a, b, .905)) for a, b, r in ((.665, -.335, .054), (.835, -.385, .018))])
    # travessa da frente: acompanha o avesso do capô e desce pelas laterais até as torres
    BD = [(.165, -.1), (.172, .30), (.205, .500), (.285, .615), (.420, .672), (.900, .705), (.900, .664), (.560, .632), (.445, .570), (.392, .450), (.372, .30), (.368, -.1)]
    def band(x, y, z): t = -raw(x, y, z); return smax(np.abs(t - .046 - .014 * step01(.36, .32, x) * step01(.50, .40, np.abs(y))) - .0062, smax(polygon(x, np.abs(y), BD, .012), .840 - z, .004), .004)
    k.add("engine_bay", "engine_plastic", mirror(refine(mesh(band, (.11, 0, .82), (.92, .74, 1.08), .0060, half=True), band)))
    pr = lathe([(0, .004), (.0045, .0042), (.006, .0028), (.0105, .0024), (.0115, 0)], 20, "z")
    def senta(m, x, y, sobe=0.):
        zs = np.linspace(1.12, .80, 500); f = band(np.full(500, x), np.full(500, y), zs); i = int(np.argmax(f < 0)); p = np.array([x, y, zs[i]]); n = normals(band, p[None])[0]
        a = np.cross((0, 1., 0), n); a /= np.linalg.norm(a); R = np.stack([a, np.cross(n, a), n], 1); return Mesh(m.v @ R.T + p + n * sobe, m.f, m.n @ R.T)
    for x, y in ((.215, 0), (.215, .17), (.225, .33), (.262, .50), (.340, .600), (.490, .655), (.660, .672), (.830, .684), (.320, .12), (.325, .30)):
        for s_ in ((1, -1) if y else (1,)): k.add("engine_bay", "metal_dark", senta(pr, x, s_ * y, -.0006))
    k.add("engine_bay", "yellow", senta(rbox((0, 0, 0), (.009, .010, .0008), .0005, 1), .235, .075)); k.add("engine_bay", "black", senta(rbox((0, 0, 0), (.012, .11, .0014), .001, 1), .300, 0.))
    # duto sanfonado entre a caixa de ar e o motor
    s = np.linspace(0, 1, 60); p = curve([(.470, .285, .800), (.515, .215, .832), (.575, .130, .842), (.640, .060, .842)], 20); p = np.stack([np.interp(s, np.linspace(0, 1, len(p)), p[:, i]) for i in range(3)], 1); k.add("intake_stock", "hose", sweep(p, .037 + .0042 * np.cos(s * 2 * np.pi * 11), 24))
    # etiquetas e cinta da bateria
    b = np.array([.955, .400, .780]); k.add("battery", "white", rbox(b + [-.045, 0, .0925], (.020, .085, .0008), .0005, 1)); k.add("battery", "yellow", rbox(b + [-.045, -.045, .0935], (.018, .030, .0006), .0004, 1)); k.add("battery", "hose_sport", rbox(b + [-.045, -.015, .0940], (.018, .012, .0006), .0004, 1)); k.add("battery", "metal_dark", rbox(b + [.018, 0, .0945], (.012, .123, .0018), .001, 1))
    # líquido de arrefecimento rosa, mais à frente que no carro de referência, e tampa amarela do lavador ao lado dele
    for (n, mt), L in list(k.parts.items()):
        if n == "coolant_tank":
            for i, m in enumerate(L): L[i] = Mesh(m.v + [-.115, -.020, .020], m.f, m.n)
    L = k.parts.get(("engine_bay", "hose_sport"), []); L[:] = [m for m in L if m.v[:, 1].mean() > -.3]
    if not L: k.parts.pop(("engine_bay", "hose_sport"), None)
    c = np.array([.640, .590, .900]); k.add("engine_bay", "yellow", xform(lathe([(0, .016), (.026, .016), (.030, .010), (.030, -.006)], 18, "z", angle=20), c), rbox(c + [-.034, 0, .010], (.014, .010, .0035), .003)); k.add("engine_bay", "white", sweep([c - [0, 0, .20], c], .020, 14))
    for (n, mt), L in list(k.parts.items()):       # a travessa cobre a tomada de ar comum
        if n.startswith("intake_"):
            for i, m in enumerate(L): q = m.v[m.f].mean(1); L[i] = Mesh(m.v, m.f[(-raw(*q.T) > .070) | (q[:, 0] > .46)], m.n)
