"""Wolks Golfe GT 2019 — cofre do 2.0 turbo de injeção direta: capa larga com emblema e letreiro, caixa de ar nervurada ligada por duto sanfonado,
bateria e fusíveis à esquerda do carro, reservatório redondo à direita, vareta amarela e a tampa preta do radiador com as etiquetas."""
from apoio import *

def motor(k):
    caixa_roda = lambda x, y, z: np.maximum(B.arch(x, z, .396), .455 - np.abs(y)); q = ("engine_bay", "jamb"); k.parts[q] = [cut(m, caixa_roda)[1] for m in k.parts[q]]      # a parede do cofre não aparece por baixo do para-lama
    def tira(no, mt, cond=lambda c: True): L = k.parts.get((no, mt), []); L[:] = [m for m in L if not cond(m.v.mean(0))]; (k.parts.pop((no, mt), None) if not L else None)
    def anda(no, d, cond=lambda c: True):
        for (n, mt), L in k.parts.items():
            if n == no:
                for i, m in enumerate(L):
                    if cond(m.v.mean(0)): L[i] = Mesh(m.v + np.array(d), m.f, m.n)
    perto = lambda x, y, r=.09: (lambda c: np.hypot(c[0] - x, c[1] - y) < r)
    for q in (("valve_cover", "engine_plastic"), ("valve_cover", "dash_accent"), ("coolant_tank", "coolant"), ("coolant_tank", "engine_plastic"), ("intake_stock", "engine_plastic"), ("intake_stock", "hose"), ("intake_stock", "metal")): k.parts.pop(q, None)
    tira("engine_bay", "engine_plastic", perto(.760, .505)); tira("engine_bay", "hose_sport"); tira("engine_bay", "engine_plastic", perto(.33, -.47, .04)); tira("oil", "yellow"); anda("battery", (-.165, -.025, .030)); anda("engine_bay", (-.02, .500, -.005), perto(1.055, -.24, .06))
    # ---------- capa do motor: painel central rebaixado, faixa perfurada na frente, moldura do emblema e nervuras de pega
    PL = [(.462, -.300), (.462, .085), (.500, .140), (.560, .152), (.800, .152), (.838, .120), (.838, -.305), (.800, -.345), (.560, -.345), (.500, -.335)]; PC = [(.578, -.300), (.578, .020), (.560, .050), (.560, .120), (.780, .120), (.780, -.300)]; PF = [(.508, -.255), (.545, -.225), (.545, .000), (.508, .030)]
    topo = lambda x, y: np.interp(x, [.44, .49, .56, .80, .84], [.796, .838, .8560, .8660, .8600]) - .012 * ((y + .10) / .25)**2; EM = (.668, -.195)
    def capa(x, y, z):
        d = polygon(x, y, PL, .010); e = polygon(x, y, PC, .008); f_ = polygon(x, y, PF, .005); r = np.hypot(x - EM[0], y - EM[1]); t = topo(x, y) - .0048 * step01(.003, -.004, np.maximum(e, .056 - r)) + .0030 * step01(.0035, .001, np.abs(r - .056)) - .0040 * step01(.003, -.003, f_) - .0030 * step01(.0046, .0004, np.abs(d + .020)) * step01(.560, .555, x)
        for i in range(4): t = t + .0042 * step01(.0095, .0020, np.maximum(np.abs(x - .640 - .028 * i), np.abs(y - .078) - .030))
        return smax(z - t, smax(d - .16 * np.maximum(t - z, 0), .760 - z, .004), .016)
    k.add("valve_cover", "engine_plastic", refine(mesh(capa, (.42, -.385, .745), (.875, .195, .885), .0036), capa))
    tz = lambda x, y: bis(lambda z: capa(x, y, z), np.full(np.shape(x), .80), np.full(np.shape(x), .90)); a, b = np.meshgrid(np.arange(.512, .543, .0062), np.arange(-.235, .012, .0070), indexing="ij"); b[1::2] += .0035; q = polygon(a, b, PF, .005) < -.004; a, b = a[q], b[q]; h = tz(a, b) + .0003; w = np.arange(6) * np.pi / 3; V = np.stack([a[:, None] + .0022 * np.cos(w), b[:, None] + .0024 * np.sin(w), np.repeat(h[:, None], 6, 1)], -1).reshape(-1, 3); T = (np.array([[0, 1, 2], [0, 2, 3], [0, 3, 4], [0, 4, 5]])[None] + 6 * np.arange(len(a))[:, None, None]).reshape(-1, 3); m = Mesh(V, T, np.tile([0, 0, 1.], (len(V), 1))); k.add("valve_cover", "black", m if np.cross(V[1] - V[0], V[2] - V[0])[2] > 0 else Mesh(V, T[:, ::-1], m.n))
    from golfe19_rosto import badge
    e = badge(np.zeros(3), np.array([1., 0, 0]), .040); c = np.array([*EM, float(tz(np.array([EM[0]]), np.array([EM[1]]))[0]) + .0020]); k.add("valve_cover", "chrome", Mesh(np.c_[e.v[:, 2], e.v[:, 1], e.v[:, 0]] + c, e.f[:, ::-1], np.c_[e.n[:, 2], e.n[:, 1], e.n[:, 0]]))
    # ---------- coletor de admissão nervurado, por baixo da frente da capa, com a válvula de alumínio
    man = lambda x, y, z: smin(capsule(x, y, z, (.425, -.290, .735), (.425, .030, .735), .040), box(x, y, z, (.440, -.13, .765), (.030, .165, .020), .008), .012) - .0040 * step01(.35, .75, np.cos(y * 2 * np.pi / .020)); k.add("intake_manifold", "engine_plastic", mesh(man, (.37, -.345, .68), (.49, .085, .80), .0042)); k.add("intake_manifold", "alu", xform(lathe([(0, .040), (.020, .040), (.024, .034), (.024, -.03), (.028, -.032), (.028, -.040)], 28, "x"), (.372, -.080, .690)))
    k.add("hoses", "hose", sweep(curve([(.470, -.170, .812), (.440, -.185, .822), (.425, -.235, .812), (.430, -.300, .792), (.470, -.375, .770), (.540, -.400, .735)], 10), .0125, 14))
    # ---------- caixa de ar com tampa nervurada, aba com parafusos e duto sanfonado que passa por trás da capa
    ar = lambda x, y: .8030 + .16 * (x - .47) - .05 * np.maximum(y - .42, 0)
    def caixa(x, y, z):
        t = ar(x, y)
        for i in range(4): s = np.abs(x - .405 - .043 * i); t = t + .0065 * step01(.0165, .0105, s) * step01(.122, .113, np.abs(y - .350)) + .0045 * step01(.0165, .0105, s) * step01(-.003, .005, y - .345) * step01(.122, .113, np.abs(y - .350))
        f = smax(box(x, y, z, (.470, .350, .720), (.106, .146, .200), .012) + .10 * np.maximum(z - .74, 0), z - t, .006); return np.maximum(smin(f, box(x, y, z, (.470, .350, .728), (.116, .156, .0065), .004), .004), .585 - z)
    k.add("intake_stock", "engine_plastic", refine(mesh(caixa, (.34, .180, .580), (.60, .520, .845), .0038), caixa)); [k.add("intake_stock", "metal_dark", xform(lathe([(0, .012), (.0045, .012), (.0060, .008), (.0075, 0)], 14, "z"), (x_, y_, .7340))) for x_ in (.362, .578) for y_ in (.215, .305, .395, .485)]
    p = curve([(.560, .262, .775), (.610, .250, .812), (.672, .228, .846), (.745, .185, .858), (.800, .120, .846), (.822, .050, .815), (.826, .000, .780)], 24); s = np.linspace(0, 1, len(p)); k.add("intake_stock", "hose", sweep(p, .0400 + .0036 * np.cos(s * 2 * np.pi * 17) * step01(.16, .22, s) * step01(.86, .80, s), 26)); i = int(len(p) * .17); k.add("intake_stock", "metal", sweep(p[i:i + 5], .0432, 28))
    # ---------- bateria com etiqueta, polo coberto e caixa de fusíveis alta ao lado
    b = np.array([.790, .375, .680 + .030]); k.add("battery", "white", rbox(b + [-.020, .070, .0935], (.036, .024, .0006), .0004, 1)); k.add("battery", "engine_plastic", rbox(b + [.058, -.060, .108], (.030, .044, .018), .006)); k.add("battery", "metal_dark", rbox(b + [-.092, 0, .020], (.004, .100, .050), .003))
    k.add("engine_bay", "engine_plastic", mesh(lambda x, y, z: smin(box(x, y, z, (.700, .565, .765), (.092, .046, .058), .010) - .0022 * step01(.004, .002, np.abs(z - .795)), box(x, y, z, (.610, .555, .750), (.018, .040, .050), .006), .004), (.57, .50, .69), (.80, .625, .84), .0050)); k.add("engine_bay", "white", rbox((.700, .560, .8238), (.030, .022, .0006), .0004, 1))
    # ---------- reservatório redondo com líquido rosa, tampa preta e mangueiras
    c = np.array([.700, -.500, .770]); es = lambda x, y, z: smin(smin(np.sqrt(((x - c[0]) / .088)**2 + ((y - c[1]) / .078)**2 + ((z - c[2]) / .066)**2) * .070 - .070, box(x, y, z, c + [0, 0, -.004], (.080, .072, .0040), .002), .005), box(x, y, z, c + [.0, .055, .012], (.030, .036, .022), .010), .012); cx, lq = cut(mesh(es, tuple(c - [.11, .10, .08]), tuple(c + [.11, .11, .08]), .0050), lambda x, y, z: c[2] - .006 - z, es); k.add("coolant_tank", "white", cx); k.add("coolant_tank", "coolant", lq)
    k.add("coolant_tank", "black", xform(lathe([(0, .028), (.030, .027), (.034, .022), (.034, .004), (.024, -.004)], 18, "z", angle=20), c + [.005, -.006, .060])); k.add("coolant_tank", "stitch", *[sweep([c + [.005 + .013 * u, -.006 + .013 * v, .0885] for u, v in ((-.7, -1), (-.7, 1), (1, 0))], .0010, 5, closed=True, caps=False)])
    for q in ([(.700, -.440, .800), (.690, -.420, .820), (.655, -.408, .815), (.610, -.400, .785), (.560, -.420, .740)], [(.660, -.455, .770), (.600, -.455, .765), (.500, -.470, .740), (.400, -.450, .700), (.330, -.380, .690)], [(.300, -.340, .700), (.330, -.300, .715), (.380, -.250, .705), (.430, -.260, .680)]): k.add("hoses", "hose", sweep(curve(q, 10), .0125 if q[0][0] > .35 else .021, 14))
    # ---------- vareta, bocal de óleo, lavador azul, protetor de calor e tirantes pintados da frente
    t = np.linspace(0, 2 * np.pi, 24, endpoint=False); k.add("oil", "yellow", sweep(np.c_[.585 + .0165 * np.cos(t), np.full(24, -.392) + .005 * np.sin(t), .842 + .0165 * np.sin(t)], .0040, 8, closed=True, caps=False), sweep([(.580, -.390, .826), (.576, -.386, .780), (.570, -.380, .700)], .0050, 8)); k.add("oil", "black", xform(lathe([(0, .020), (.022, .020), (.026, .014), (.026, -.010)], 12, "z", angle=20), (.515, -.372, .800)))
    c = np.array([.352, .500, .752]); k.add("engine_bay", "hose_sport", xform(lathe([(0, .016), (.031, .015), (.036, .009), (.036, -.006)], 28, "z", angle=30), c)); k.add("engine_bay", "white", xform(lathe([(.026, .0), (.028, -.020), (.040, -.034), (.040, -.12), (0, -.121)], 24, "z"), c))
    pc = lambda x, y, z: smax(np.abs(x - .955 + .35 * np.maximum(z - .80, 0) - .0030 * np.sin(y * 210) * np.sin(z * 210)) - .0042, smax(np.abs(y + .06) - .300, np.abs(z - .795) - .075, .01), .002); k.add("engine_bay", "alu", mesh(pc, (.915, -.375, .70), (.980, .255, .885), .0042))
    for yy in (-.30, -.10, .10, .22): k.add("engine_bay", "metal", xform(lathe([(0, .008), (.006, .008), (.011, .003), (.013, 0)], 16, "z"), (1.075, yy, .894)))
    tr = np.array([(.170, .455), (.260, .540), (.360, .612), (.450, .640)]); zt = roof_z(tr[:, 0], tr[:, 1]) - .058; both(k, "engine_bay", "jamb", sweep(curve(np.c_[tr, zt], 8), 1, section=np.array([(-.022, -.012), (.022, -.012), (.024, .006), (.016, .011), (-.016, .011), (-.024, .006)]), up=(0, 0, 1)))
    # ---------- tampa preta do radiador e fechamento até a grade, seguindo o avesso do capô
    BD = [(.150, -.1), (.150, .395), (.168, .420), (.262, .420), (.280, .395), (.284, .215), (.318, .110), (.322, -.1)]; B2 = [(.062, -.1), (.070, .300), (.098, .470), (.140, .470), (.144, .40), (.144, -.1)]
    def band(x, y, z, P=BD, fundo=.050): return smax(np.abs(-raw(x, y, z) - fundo) - .0050, smax(polygon(x, np.abs(y), P, .010), .60 - z, .004), .004)
    b2 = lambda x, y, z: band(x, y, z, B2, .062) + .004 * step01(.006, .003, np.abs(np.abs(y) % .12 - .06)); k.add("engine_bay", "engine_plastic", mirror(refine(mesh(band, (.13, 0, .60), (.34, .45, .90), .0055, half=True), band)), mirror(refine(mesh(b2, (.04, 0, .58), (.16, .50, .86), .0055, half=True), b2)))
    pr = lathe([(0, .004), (.0045, .0042), (.006, .0028), (.0105, .0024), (.0115, 0)], 20, "z")
    def senta(m, x, y, F=band, sobe=0.):
        zs = np.linspace(.92, .58, 500); f = F(np.full(500, x), np.full(500, y), zs)
        if (f < 0).sum() < 2: return None
        i = int(np.argmax(f < 0)); p = np.array([x, y, zs[i]]); n = normals(F, p[None])[0]; a = np.cross((0, 1., 0), n); a /= np.linalg.norm(a); R = np.stack([a, np.cross(n, a), n], 1); return Mesh(m.v @ R.T + p + n * sobe, m.f, m.n @ R.T)
    for x, y, F in ((.165, .400, band), (.262, .400, band), (.120, .100, b2), (.120, .240, b2), (.125, .380, b2)): [k.add("engine_bay", "metal_dark", senta(pr, x, s_ * y, F, -.0004)) for s_ in (1, -1)]
    for mt, x, y, hx, hy in (("yellow", .235, -.330, .012, .030), ("white", .212, -.330, .009, .030), ("white", .228, -.150, .013, .026), ("white", .226, -.020, .018, .060)): k.add("engine_bay", mt, senta(rbox((0, 0, 0), (hx, hy, .0005), .0003, 1), x, y, band, .0002 if mt != "black" else .0006))
    # peças comuns que passariam por dentro das tampas da frente
    for (n, mt), L in list(k.parts.items()):
        if n.startswith("intake_") and n != "intake_manifold" and n != "intake_stock":
            for i, m in enumerate(L): q = m.v[m.f].mean(1); L[i] = Mesh(m.v, m.f[(-raw(*q.T) > .066) | (q[:, 0] > .46)], m.n)
def roof_z(x, y): return bis(lambda z: raw(x, y, z), np.full(len(x), .55), np.full(len(x), 1.1))
