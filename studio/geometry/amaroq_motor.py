"""Amaroq — cofre do V6 3.0 turbodiesel, de comprido: capa preta larga com dois bancos de três gomos e o emblema na frente, turbo entre os bancos no fundo do "V",
caixa de ar à esquerda, bateria grande junto da parede, reservatório de água e filtro de diesel à direita, e a tampa preta do radiador."""
from apoio import *
from golfe19_rosto import badge, disco
def altura_capo(x, y): x, y = np.broadcast_arrays(np.asarray(x, float), np.asarray(y, float)); return bis(lambda z: raw(x, y, z), np.full(x.shape, .75), np.full(x.shape, 1.32))

def motor(k):
    cx, cy_ = .740, -.190; NX = .700
    def gira(m): q = m.v - [cx, cy_, 0]; n = m.n; return Mesh(np.c_[q[:, 1] + NX, -q[:, 0], q[:, 2]], m.f, np.c_[n[:, 1], -n[:, 0], n[:, 2]])      # o conjunto comum é atravessado; aqui ele fica de comprido
    for (no, mt), L in k.parts.items():
        if no in ("engine_block", "gearbox", "belt_drive", "alternator"): L[:] = [gira(m) for m in L]
    for q in list(k.parts):
        if q[0] in ("valve_cover", "spark_plugs", "intake_manifold", "manifold", "hoses", "coolant_tank", "battery", "charge_pipe") or (q[0] in ("intake_stock", "oil") and q[1] != "engine_plastic") or q[0] == "oil": k.parts.pop(q)
    for q in [q for q in k.nodes if q == "spark_plugs"]: k.nodes.pop(q)
    perto = lambda x, y, r: (lambda c: np.hypot(c[0] - x, c[1] - y) < r)
    def tira(no, mt, cond):
        if (no, mt) in k.parts: k.parts[(no, mt)] = [m for m in k.parts[(no, mt)] if not cond(m.v.mean(0))]
    tira("engine_bay", "engine_plastic", perto(.860, .505, .06)); tira("engine_bay", "engine_plastic", perto(.880, .0, .12)); tira("engine_bay", "hose_sport", perto(.43, -.47, .06)); tira("engine_bay", "engine_plastic", perto(.43, -.47, .06))
    # turbo do fundo do "V": vai com o eixo da peça, para as trocas da oficina
    d = np.array([1.085 - .515, -.065, .085])
    for no in ("turbo_stock", "turbo_hybrid", "turbo_big"):
        for (n, mt), L in k.parts.items():
            if n == no: L[:] = [Mesh(m.v + d, m.f, m.n) for m in L]
        if no in k.nodes and any(k.nodes[no]["pivot"]): k.nodes[no]["pivot"] = [float(a) for a in np.array(k.nodes[no]["pivot"]) + d]
    # ---------- bancos do "V", cabeçotes e coletores de escape
    def bancos(x, y, z):
        a = np.abs(y); u = (a - .150) * .80 + (z - .900) * .60; v = -(a - .150) * .60 + (z - .900) * .80; F = smax(smax(np.abs(x - .765) - .225, np.abs(u) - .115, .012), np.abs(v) - .062, .012); return F - .004 * step01(.3, .8, np.cos(x * 2 * np.pi / .15)) * step01(.05, .04, np.abs(v))
    k.add("engine_block", "alu", mirror(refine(mesh(bancos, (.52, 0, .74), (1.01, .31, 1.06), .007, half=True), bancos)))
    cil = (.615, .765, .915); col = lambda x, y, z: np.minimum.reduce([smin(capsule(x, y, z, (c, .285, .845), (c + .03, .325, .800), .021), capsule(x, y, z, (.60, .328, .795), (1.02, .318, .790), .026), .018) for c in cil]); both(k, "manifold", "cast", mesh(col, (.55, .24, .74), (1.07, .37, .89), .0055))
    # ---------- capa: quadro largo, dois bancos com três gomos e canal central
    PL = [(.505, -.215), (.505, .215), (.540, .262), (.930, .262), (.975, .225), (.975, .110), (.930, .080), (.930, -.080), (.975, -.110), (.975, -.225), (.930, -.262), (.540, -.262)]
    tz = np.linspace(.45, 1.05, 25); base = np.minimum.reduce([altura_capo(tz, np.full(25, y)) for y in (0, .13, .25)]) - .062; print("capo", altura_capo(np.array([.5, .7, .9, 1.1]), 0.).round(3)); topo = lambda x, y: np.minimum(np.interp(x, tz, base), 1.105) - .030 * (np.abs(y) / .26)**3
    def capa(x, y, z):
        a = np.abs(y); D_ = polygon(x, y, PL, .014); t = topo(x, y) - .014 - .030 * step01(.60, .50, x); barra = smax(np.abs(x - .765) - .175, np.abs(a - .118) - .034, .012); t = t + .0170 * step01(.004, -.004, barra)      # duas barras lisas, uma por banco
        for c in (.625, .705, .785, .865): t = t + .0110 * step01(.003, -.004, smax(np.abs(x - c) - .026, np.abs(a - .196) - .038, .008))      # dentes por fora de cada barra
        t = t - .0090 * step01(.004, -.004, smax(a - .056, np.abs(x - .80) - .165, .01)) * step01(.60, .66, x)
        t = t - .0030 * step01(.0050, .0010, np.abs(D_ + .017)); return smax(z - t, smax(D_ - .22 * np.maximum(t - z, 0), t - .085 - z, .004), .012)
    m = refine(mesh(capa, (.47, -.30, .93), (1.03, .30, 1.13), .0040), capa); k.add("valve_cover", "engine_plastic", m); alto = lambda x, y: float(bis(lambda z: -capa(np.array(x), np.array(y), z) * -1, np.array(1.02), np.array(1.13)))
    c = np.array([.720, 0, alto(.720, 0) + .0012]); fr = np.array([-1., 0, 0]); O_ = np.zeros(3); deita = lambda m, h: Mesh(np.c_[m.v[:, 2], m.v[:, 1], -m.v[:, 0]] + c + [0, 0, h], m.f, np.c_[m.n[:, 2], m.n[:, 1], -m.n[:, 0]]); k.add("valve_cover", "chrome", deita(badge(O_, fr, .030), .003)); k.add("valve_cover", "gloss_black", deita(disco(O_, fr, .0375, .006), .0012)); k.add("valve_cover", "trim_silver", *[rbox((.765, s * .0845, alto(.765, .100) - .0002), (.150, .0014, .0010), .0006, 1) for s in (1, -1)])
    # ---------- tampa e vareta do óleo, tubos de diesel de alta pressão, chicote
    k.add("oil", "yellow", xform(lathe([(0, .022), (.020, .022), (.027, .016), (.028, -.01)], 12, "z", angle=20), (.560, -.300, 1.000)), sweep(curve([(.500, .285, .80), (.480, .292, .92), (.476, .296, 1.000)], 6), .0040, 8), xform(sweep(np.c_[.013 * np.cos(np.linspace(0, 6.28, 20)[:-1]), 0 * np.zeros(19), .013 * np.sin(np.linspace(0, 6.28, 20)[:-1])], .0042, 8, closed=True, caps=False), (.476, .296, 1.014)))
    k.add("oil", "metal", sweep([(.560, -.300, .90), (.560, -.300, .995)], .020, 16)); both(k, "engine_bay", "metal", *[sweep(curve([(c, .270, .945), (c + .012, .300, .955), (c + .03, .305, .900)], 6), .0042, 8) for c in cil]); both(k, "engine_bay", "black", sweep(curve([(.52, .285, .955), (.70, .300, .968), (.90, .298, .972), (1.06, .27, .960)], 8), .0085, 10))
    # ---------- admissão: duto da caixa de ar até o turbo, no fundo; coletor e tubo do intercooler
    p = curve([(.560, .300, .900), (.640, .345, .975), (.800, .372, 1.000), (.960, .335, 1.020), (1.060, .235, 1.040), (1.085, .085, 1.000)], 18); s = np.linspace(0, 1, len(p)); k.add("intake_stock", "hose", sweep(p, .036 + .003 * np.cos(s * 2 * np.pi * 26) * step01(.55, .62, s) * step01(.92, .86, s), 22)); [k.add("intake_stock", "metal", sweep(p[i:i + 4], .0395, 24)) for i in (3, len(p) - 9)]
    k.add("intake_manifold", "engine_plastic", mesh(lambda x, y, z: smin(capsule(x, y, z, (.62, 0, .955), (.96, 0, .955), .046), capsule(x, y, z, (.62, 0, .955), (.500, -.10, .930), .036), .02), (.44, -.17, .87), (1.02, .06, 1.01), .007)); k.add("intake_manifold", "alu", xform(lathe([(0, .020), (.040, .020), (.044, .014), (.044, -.014), (.036, -.02)], 28, "x"), (.480, -.115, .927)))
    k.node("charge_pipe"); k.add("charge_pipe", "hose", sweep(curve([(.470, -.120, .925), (.430, -.200, .900), (.425, -.330, .840), (.420, -.385, .700), (.350, -.390, .600)], 10), .0300, 20))
    # ---------- água: reservatório à direita, mangueiras grossas do radiador
    c = np.array([.620, -.480, .955]); es = lambda x, y, z: smin(box(x, y, z, c, (.085, .066, .060), .034), box(x, y, z, c + [0, 0, -.003], (.090, .071, .0035), .003), .004); q, lq = cut(mesh(es, tuple(c - [.11, .09, .08]), tuple(c + [.11, .09, .08]), .0055), lambda x, y, z: c[2] - .008 - z, es); k.add("coolant_tank", "white", q); k.add("coolant_tank", "coolant", lq); k.add("coolant_tank", "black", xform(lathe([(0, .026), (.028, .025), (.032, .018), (.032, -.006)], 16, "z", angle=20), c + [0, 0, .060]))
    k.add("hoses", "hose", sweep(curve([(.360, .250, .900), (.420, .235, .930), (.470, .170, .925), (.520, .120, .900)], 10), .0210, 16), sweep(curve([(.620, -.420, .930), (.590, -.375, .930), (.540, -.330, .880), (.500, -.250, .820)], 8), .0120, 12), sweep(curve([(.360, -.270, .600), (.420, -.240, .590), (.480, -.150, .620)], 8), .0210, 16))
    # ---------- filtro de diesel, bateria grande com alça, caixa de fusíveis, lavador
    c = np.array([.800, -.470, .900]); k.add("engine_bay", "alu", xform(lathe([(0, .055), (.040, .055), (.046, .049), (.046, -.075), (.040, -.082), (0, -.082)], 32, "z"), c)); k.add("engine_bay", "black", xform(lathe([(0, .078), (.030, .078), (.049, .070), (.049, .052)], 24, "z", angle=20), c)); k.add("engine_bay", "hose", sweep(curve([c + [0, .02, .076], c + [.0, .07, .095], c + [.05, .12, .080], c + [.09, .15, .03]], 8), .0065, 10))
    b = np.array([1.040, -.445, .955]); k.add("battery", "black", rbox(b, (.090, .150, .092), .008)); k.add("battery", "engine_plastic", rbox(b + [0, 0, .094], (.092, .152, .009), .005)); k.add("battery", "white", rbox(b + [-.010, .010, .1032], (.050, .070, .0006), .0004, 1)); k.add("battery", "red_part", rbox(b + [-.062, .115, .112], (.022, .024, .012), .005), sweep(curve([b + [-.062, .115, .115], b + [-.12, .16, .118], b + [-.14, .22, .06], b + [-.16, .25, .0]], 8), .0075, 10)); k.add("battery", "metal", rbox(b + [-.062, -.115, .110], (.016, .016, .008), .003)); k.add("battery", "metal_dark", rbox(b + [-.094, 0, .0], (.004, .120, .014), .003))
    k.add("engine_bay", "engine_plastic", mesh(lambda x, y, z: box(x, y, z, (.850, .475, .930), (.085, .080, .055), .012) - .0025 * step01(.004, .002, np.abs(z - .955)) - .002 * step01(.3, .7, np.cos(x * 2 * np.pi / .03)) * step01(.975, .980, z), (.75, .38, .86), (.95, .57, 1.0), .0050)); c = np.array([.460, -.500, .930]); k.add("engine_bay", "hose_sport", xform(lathe([(0, .016), (.031, .015), (.036, .009), (.036, -.006)], 28, "z", angle=30), c)); k.add("engine_bay", "white", xform(lathe([(.026, .0), (.028, -.020), (.040, -.034), (.040, -.16), (0, -.161)], 24, "z"), c))
    # ---------- servo-freio com cilindro mestre, módulo do ABS e tubos, chicote com presilhas e tampões das paredes
    tira("engine_bay", "white", perto(1.155, -.24, .10)); tira("engine_bay", "yellow", perto(1.155, -.24, .10)); tira("engine_bay", "hose_sport", perto(1.155, -.24, .10)); c = np.array([1.205, .360, 1.030])
    q = lathe([(1e-4, .075), (.045, .075), (.060, .064), (.108, .040), (.120, .030), (.124, .022), (.120, .014), (.112, -.030), (0, -.032)], 44, "x"); k.add("engine_bay", "black", Mesh(q.v * [-1, 1, 1] + c, q.f[:, ::-1], q.n * [-1, 1, 1]))
    k.add("engine_bay", "alu", sweep([c + [-.070, 0, 0], c + [-.185, 0, 0]], .022, 20)); k.add("engine_bay", "white", rbox(c + [-.130, 0, .048], (.050, .030, .026), .010)); k.add("engine_bay", "yellow", xform(lathe([(0, .016), (.022, .015), (.025, .009), (.025, -.004)], 20, "z", angle=20), c + [-.145, 0, .076]))
    b = np.array([.960, .500, .900]); k.add("engine_bay", "alu", rbox(b, (.045, .035, .045), .005)); k.add("engine_bay", "black", rbox(b + [.0, 0, .062], (.050, .040, .018), .006)); [k.add("engine_bay", "metal", sweep(curve([b + [-.030 + .02 * i, -.036, .020], b + [-.030 + .02 * i, -.062, .035 + .006 * i], b + [.05 + .02 * i, -.075, .060 + .006 * i], c + [-.165 + .012 * i, -.024, -.004]], 8), .0030, 7)) for i in range(4)]
    for s in (1, -1):
        w = curve([(.40, s * .585, .985), (.60, s * .590, 1.010), (.80, s * .580, 1.015), (.90, s * .500, 1.090), (1.05, s * .52, 1.080), (1.19, s * .54, 1.060)], 10); k.add("engine_bay", "black", sweep(w, .0095 + .0010 * (np.arange(len(w)) % 2), 10)); [k.add("engine_bay", "engine_plastic", xform(lathe([(.0095, -.008), (.0135, -.006), (.0135, .006), (.0095, .008)], 14, "x"), w[i])) for i in (4, 14, 23, 44)]
        [k.add("engine_bay", "rubber", xform(lathe([(0, .004), (.012, .004), (.017, .002), (.018, -.002)], 20, "x"), (1.2085, s * yy, zz), ("y", 180))) for yy, zz in ((.10, 1.085), (.24, 1.085))]
    k.add("engine_bay", "alu", mesh(lambda x, y, z: smax(smax(np.abs(x - 1.196 - .0022 * np.sin(y * 150) * np.sin(z * 150)) - .003, np.abs(y + .02) - .240, .004), np.abs(z - 1.000) - .090, .004), (1.185, -.27, .90), (1.207, .23, 1.10), .0046))      # manta de calor atrás do turbo
    # ---------- tampa preta do radiador: da grade até o radiador, presa numa travessa
    lx, ly = np.meshgrid(np.linspace(.10, .46, 74), np.linspace(0, .64, 90), indexing="ij"); from scipy.interpolate import RegularGridInterpolator as RG_; g = RG_((np.linspace(.10, .46, 74), np.linspace(0, .64, 90)), altura_capo(lx, ly), bounds_error=False, fill_value=None); alt = lambda x, y: g(np.stack(np.broadcast_arrays(x, np.abs(y)), -1)).reshape(np.broadcast(x, y).shape)
    yf = np.linspace(0, .62, 50); xf_ = bis(lambda x: -raw(x, yf, np.full(50, 1.030)), np.full(50, -.02), np.full(50, .75)); fr_ = lambda y: np.interp(np.abs(y), yf, xf_); fundo_ = lambda y: np.interp(np.abs(y), [0, .16, .30, .46, .56], [.385, .380, .350, .345, .375])
    cima_ = lambda x, y: np.minimum(alt(x, y) - .060, 1.150) - .0040 * step01(.006, .003, np.abs(np.abs(y) % .15 - .075)) - .050 * step01(.075, .040, x - fr_(y))
    band = lambda x, y, z: smax(np.abs(z - cima_(x, y)) - .0048, smax(smax(fr_(y) + .034 - x, x - fundo_(y), .012), np.abs(y) - .555, .015), .004); tira("engine_bay", "engine_plastic", lambda c: abs(c[1]) < .02 and c[0] < .36); k.add("engine_bay", "engine_plastic", mirror(refine(mesh(band, (.0, 0, .88), (.42, .58, 1.18), .0055, half=True), band)))
    yy = np.linspace(-.60, .60, 60); k.add("engine_bay", "black", sweep(np.c_[fundo_(yy) - .030, yy, cima_(fundo_(yy) - .030, yy) - .026], 1, section=np.array([(-.024, -.016), (.024, -.016), (.024, .016), (-.024, .016)]), up=(0, 0, 1)))
    for x, y in ((.330, .06), (.310, .24), (.300, .42)): z = float(cima_(np.array(x), np.array(y))) + .0045; both(k, "engine_bay", "metal_dark", xform(lathe([(0, .006), (.006, .0055), (.0105, .003), (.0115, 0)], 18, "z"), (x, y, z)))
    for q in [q for q, L in k.parts.items() if not L]: k.parts.pop(q)
