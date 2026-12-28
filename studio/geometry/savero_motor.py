"""Cofre das Saveiros: 1.6 16V aspirado. A caixa do filtro de ar é a própria capa do motor, em cima das bobinas; a admissão de plástico fica na frente e o escape atrás,
virado para a parede. Bateria e fusíveis à esquerda do carro, reservatório redondo à direita. Desenho feito pelo que se conhece da família: não há foto do cofre no dossiê."""
from apoio import *
CE = -.17          # centro do motor na largura

def motor(k):
    def tira(no, mt, cond=lambda c: True): L = k.parts.get((no, mt), []); L[:] = [m for m in L if not cond(m.v.mean(0))]; (k.parts.pop((no, mt), None) if not L else None)
    def anda(no, d, cond=lambda c: True):
        for (n, mt), L in k.parts.items():
            if n == no:
                for i, m in enumerate(L):
                    if cond(m.v.mean(0)): L[i] = Mesh(m.v + np.array(d), m.f, m.n)
    perto = lambda x, y, r=.10: (lambda c: np.hypot(c[0] - x, c[1] - y) < r)
    for q in (("valve_cover", "dash_accent"), ("spark_plugs", "red_part"), ("coolant_tank", "coolant"), ("coolant_tank", "engine_plastic"), ("intake_stock", "engine_plastic"), ("intake_stock", "hose"), ("intake_stock", "metal"), ("intake_manifold", "engine_plastic"), ("intake_manifold", "alu"), ("manifold", "alu"), ("oil", "yellow")): k.parts.pop(q, None)
    for mt in ("hose", "alu"): tira("hoses", mt, lambda c: c[1] > .12)          # a mangueira do reservatório comum, que aqui fica do outro lado
    for mt in ("yellow", "white"): tira("engine_bay", mt, lambda c: c[0] > 1.03 and abs(c[1] + .24) < .08)          # etiqueta da caixa comum, que aqui ficaria solta na frente do para-brisa
    for mt in ("jamb", "rubber", "metal_dark"):          # o paralama de dentro para antes do farol: nada de chapa atrás da lente
        L = k.parts.get(("engine_bay", mt), []); L[:] = [q for q in (cut(q, lambda x, y, z: np.maximum(np.maximum(x - np.abs(y) + .055, x - .665), .60 - z))[1] for q in L) if len(q.f)]
    L = k.parts[("engine_bay", "jamb")]; fora, alto = zip(*[cut(q, lambda x, y, z: np.maximum(.925 - z, 1.12 - x))[::-1] for q in L]); k.parts[("engine_bay", "jamb")] = [q for q in fora if len(q.f)]; k.parts.setdefault(("engine_bay", "black"), []).extend(q for q in alto if len(q.f))          # topo da parede de fogo em preto: do banco ele aparece na base do vidro
    # escape para trás: o coletor vira do lado da parede e o cano desce por trás do bloco
    for (n, mt), L in k.parts.items():
        if n in ("manifold", "downpipe_stock", "downpipe_sport"):
            for i, m in enumerate(L):
                w = step01(.36, .58, m.v[:, 2]) if n != "manifold" else np.ones(len(m.v)); v = m.v.copy(); v[:, 0] += (1.44 - 2 * v[:, 0]) * w; L[i] = autonormal(v, m.f[:, ::-1] if n == "manifold" else m.f, 60)
                if n != "manifold": q = L[i]; L[i] = merge(q, Mesh(q.v - q.n * .0004, q.f[:, ::-1], -q.n))
    # ---------- caixa do filtro em cima do motor: corpo largo, tampa com nervuras, rebaixo do emblema, presilhas e pescoço para a frente
    PL = [(.545, -.385), (.545, .020), (.570, .048), (.830, .048), (.868, .010), (.868, -.375), (.840, -.402), (.565, -.402)]; EM = (.655, CE); topo = lambda x, y: .8820 + .035 * (x - .55) - .10 * (y - CE)**2
    def caixa(x, y, z):
        d = polygon(x, y, PL, .012); t = topo(x, y); m = smax(np.abs(x - .660) - .050, np.abs(y - CE) - .078, .012); t = t - .0055 * step01(.003, -.004, m) - .0030 * step01(.0045, .0005, np.abs(d + .022))
        for j in range(5): t = t + .0042 * step01(.0100, .0030, np.maximum(np.abs(x - .755 - .0225 * j), np.abs(y - CE) - .150 + .012 * j))
        for s in (1, -1):
            for j in range(3): t = t + .0036 * step01(.0090, .0030, np.maximum(np.abs(y - CE - s * (.118 + .026 * j)), np.abs(x - .640) - .052))
        f = smax(z - t, smax(d - .10 * np.maximum(t - z, 0), .782 - z, .004), .010); g = smax(d - .0075, np.abs(z - .832) - .0040, .003); return smin(f, g, .003)
    k.add("intake_stock", "engine_plastic", refine(mesh(caixa, (.51, -.44, .765), (.905, .085, .915), .0036), caixa)); k.add("intake_stock", "dash_accent", rbox((.660, CE, float(topo(.66, CE)) - .0052), (.044, .072, .0012), .001))
    from golfe19_rosto import badge
    e = badge(np.zeros(3), np.array([1., 0, 0]), .026); c = np.array([*EM, float(topo(*EM)) - .0024]); k.add("intake_stock", "chrome", Mesh(np.c_[e.v[:, 2], e.v[:, 1], e.v[:, 0]] + c, e.f[:, ::-1], np.c_[e.n[:, 2], e.n[:, 1], e.n[:, 0]]))
    for x_, y_ in ((.553, -.300), (.553, -.060), (.862, -.290), (.862, -.070)): s = 1 if x_ > .7 else -1; k.add("intake_stock", "metal", rbox((x_ + s * .0115, y_, .836), (.0018, .013, .020), .001, 1), rbox((x_ + s * .0095, y_, .857), (.0050, .013, .0018), .001, 1))
    p = curve([(.560, -.020, .838), (.500, .060, .846), (.440, .150, .838), (.375, .240, .806), (.330, .300, .770)], 20); s = np.linspace(0, 1, len(p)); sec = np.array([(1.25 * np.cos(a), .80 * np.sin(a)) for a in np.linspace(0, 2 * np.pi, 27)[:-1]]) * .034
    k.add("intake_stock", "engine_plastic", sweep(p, 1 + .055 * np.cos(s * 2 * np.pi * 11) * step01(.18, .26, s) * step01(.76, .68, s), section=sec, up=(0, 0, 1))); k.add("intake_stock", "engine_plastic", mesh(lambda x, y, z: smax(box(x, y, z, (.300, .330, .765), (.030, .080, .026), .010), -box(x, y, z, (.262, .330, .765), (.030, .070, .017), .006), .003), (.25, .23, .72), (.35, .43, .81), .0045))
    # ---------- coletor de admissão de plástico na frente do cabeçote, com os quatro dutos nervurados e a borboleta
    cy = np.linspace(-.315, -.025, 4)
    def adm(x, y, z):
        f = box(x, y, z, (.468, CE, .640), (.042, .188, .052), .034)
        for yy in cy: f = smin(f, smin(capsule(x, y, z, (.462, yy, .660), (.500, yy, .765), .0235), capsule(x, y, z, (.500, yy, .765), (.600, yy, .768), .0235), .012), .012)
        return f - .0028 * step01(.35, .75, np.cos(y * 2 * np.pi / .0242)) * step01(.735, .715, z)
    k.add("intake_manifold", "engine_plastic", refine(mesh(adm, (.40, -.39, .57), (.62, .05, .81), .0045), adm)); k.add("intake_manifold", "alu", xform(lathe([(.030, -.026), (.037, -.024), (.037, .022), (.029, .026)], 32, "y"), (.470, .046, .665)), rbox((.470, .052, .712), (.024, .017, .018), .005))
    k.add("intake_manifold", "engine_plastic", sweep(curve([(.470, .070, .665), (.480, .110, .680), (.535, .110, .750), (.590, .060, .800)], 12), .029, 20)); k.add("engine_bay", "metal", sweep([(.418, -.335, .742), (.418, -.02, .742)], .0065, 12)); [k.add("engine_bay", "metal_dark", rbox((.424, yy, .735), (.010, .008, .020), .003)) for yy in cy]
    # óleo e vareta, à esquerda da caixa
    k.add("oil", "yellow", sweep([(.5305, -.432, .800), (.530, -.432, .848)], .0032, 8), xform(rbox((0, 0, 0), (.0040, .014, .012), .003, 2), (.530, -.432, .862))); k.add("oil", "metal", sweep(curve([(.600, -.385, .52), (.560, -.420, .66), (.5305, -.432, .802)], 8), .0058, 10)); k.add("oil", "engine_plastic", xform(lathe([(0, .024), (.017, .024), (.024, .019), (.025, .002), (.016, -.05)][::-1], 14, "z", angle=20), (.905, -.330, .845)))
    # ---------- reservatório redondo de água à direita, com nível, tampa e mangueiras
    c = np.array([.905, -.520, .800]); m = lambda x, y, z: smax(smin(np.sqrt((x - c[0])**2 + (y - c[1])**2 + ((z - c[2]) * 1.12)**2) - .072, box(x, y, z, c + [0, 0, -.030], (.060, .055, .030), .02), .02) - .0016 * step01(.0035, .001, np.abs(z - c[2])), 0 * x - 1, .001)
    k.add("coolant_tank", "coolant", mesh(m, c - .10, c + .10, .0050)); k.add("coolant_tank", "engine_plastic", xform(lathe([(0, .030), (.024, .030), (.029, .025), (.029, .002), (.020, -.012)][::-1], 14, "z", angle=20), c + [0, 0, .064]))
    k.add("hoses", "hose", sweep(curve([c + [-.045, .030, .020], c + [-.090, .075, .030], (.800, -.418, .770), (.780, -.405, .700)], 10), .0095, 12), sweep(curve([c + [-.02, .06, -.05], (.870, -.440, .690), (.800, -.420, .620)], 10), .0125, 12))
    # ---------- bateria com capa, alça e etiqueta
    b = np.array([1.005, .400, .755]); k.add("battery", "engine_plastic", rbox(b + [-.094, 0, -.018], (.004, .124, .066), .003), rbox(b + [.018, -.052, .098], (.040, .050, .010), .004)); k.add("battery", "white", rbox(b + [-.0985, .010, -.010], (.0006, .070, .030), .0004, 1))
    # chicote elétrico: do lado das bobinas até a caixa de fusíveis
    k.add("engine_bay", "black", sweep(curve([(.890, -.300, .800), (.905, -.100, .812), (.900, .080, .800), (.860, .260, .790), (.820, .420, .800)], 12), .0110, 12))
