"""Jipe Compasso — o que aparece ao abrir o capô: capa do motor, bandeja plástica da frente com presilhas e duto sanfonado."""
from apoio import *

def motor(k):
    # capa do motor: tampo largo que cai para a frente, com escudo em relevo e o furo da vareta
    PL = [(.500, -.300), (.500, -.050), (.560, .060), (.700, .110), (.930, .110), (.985, .060), (.985, -.430), (.930, -.470), (.640, -.470), (.560, -.420)]
    ES = [(.545, -.255), (.545, -.105), (.600, -.040), (.800, .030), (.890, .030), (.890, -.370), (.800, -.370), (.600, -.315)]
    topo = lambda x, y: 1.050 - .055 * np.maximum(.66 - x, 0) / .16 - .020 * ((y + .18) / .30)**2
    def capa(x, y, z):
        d = polygon(x, y, PL, .012); e = polygon(x, y, ES, .010); t = topo(x, y) + .0075 * step01(.004, -.010, e) - .004 * np.exp(-((e + .022) / .0035)**2); f = smax(z - t, smax(d - .10 * np.maximum(t - z, 0) - .0, np.maximum(.965 - z, 0 * z - 1), .004), .022)
        f = smax(f, -(np.hypot((x - .905) / 1.5, y + .345) - .034), .006); return f
    k.add("valve_cover", "engine_plastic", refine(mesh(capa, (.47, -.50, .955), (1.01, .14, 1.075), .0062), capa)); k.add("valve_cover", "black", xform(lathe([(0, 0), (.050, 0)], 28, "z"), (.905, -.345, 1.000), scale=1.0))
    # bandeja sobre o radiador, que segue o avesso do capô e desce pelas laterais
    BD = [(.150, -.1), (.158, .40), (.205, .580), (.300, .672), (.420, .705), (.900, .712), (.900, .668), (.560, .655), (.455, .590), (.410, .470), (.400, .30), (.400, -.1)]
    def band(x, y, z): t = -raw(x, y, z); return smax(np.abs(t - .046 - .012 * step01(.40, .36, x) * step01(.55, .45, np.abs(y))) - .0062, smax(polygon(x, np.abs(y), BD, .012), .915 - z, .004), .004)
    m = refine(mesh(band, (.10, 0, .90), (.92, .74, 1.16), .0060, half=True), band); k.add("engine_bay", "engine_plastic", mirror(m))
    pr = lathe([(0, .004), (.0045, .0042), (.006, .0028), (.0105, .0024), (.0115, 0)], 20, "z")
    def senta(m, x, y, sobe=0.0):
        """Apoia a peça na face de cima da bandeja, alinhada com a inclinação dela."""
        zs = np.linspace(1.25, .90, 500); f = band(np.full(500, x), np.full(500, y), zs); i = int(np.argmax(f < 0)); p = np.array([x, y, zs[i]]); n = normals(band, p[None])[0]
        a = np.cross((0, 1., 0), n); a /= np.linalg.norm(a); R = np.stack([a, np.cross(n, a), n], 1); return Mesh(m.v @ R.T + p + n * sobe, m.f, m.n @ R.T)
    for x, y in ((.200, 0), (.205, .17), (.215, .33), (.250, .50), (.330, .600), (.490, .682), (.660, .686), (.840, .690), (.300, .12), (.300, .36)):
        for s_ in ((1, -1) if y else (1,)): k.add("engine_bay", "metal_dark", senta(pr, x, s_ * y, -.0006))
    k.add("engine_bay", "yellow", senta(rbox((0, 0, 0), (.007, .012, .0008), .0005, 1), .290, -.22)); k.add("engine_bay", "black", senta(rbox((0, 0, 0), (.022, .055, .0012), .001, 1), .265, .02))
    # duto sanfonado entre a caixa de ar e o motor
    s = np.linspace(0, 1, 60); p = curve([(.560, .285, .905), (.600, .215, .935), (.655, .130, .945), (.715, .060, .945)], 20); p = np.stack([np.interp(s, np.linspace(0, 1, len(p)), p[:, i]) for i in range(3)], 1); r = .040 + .0042 * np.cos(s * 2 * np.pi * 11); k.add("intake_stock", "hose", sweep(p, r, 24))
    # cinta e etiqueta da bateria
    b = np.array([.955, .400, .735]) + [.07, 0, .145]; k.add("battery", "white", rbox(b + [-.045, 0, .0925], (.020, .085, .0008), .0005, 1)); k.add("battery", "vise_blue" if False else "hose_sport", rbox(b + [-.045, -.045, .0935], (.018, .030, .0006), .0004, 1)); k.add("battery", "metal_dark", rbox(b + [.018, 0, .0945], (.012, .123, .0018), .001, 1))
    # a bandeja cobre a tomada de ar comum: o que passaria por cima dela sai
    for (n, mt), L in list(k.parts.items()):
        if n.startswith("intake_"):
            for i, m in enumerate(L):
                c = m.v[m.f].mean(1); L[i] = Mesh(m.v, m.f[(-raw(*c.T) > .070) | (c[:, 0] > .52)], m.n)
