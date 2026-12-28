"""Bancos das Saveiros, por código. Extreme: centro escuro com três costuras em degrau e abas laterais verde-acinzentadas, traseiro de três lugares com três
encostos de cabeça. Trendline: tecido liso com gomos simples. O da frente fica em coordenadas locais (origem no assento); o de trás, na posição do carro."""
from cruzeiro_bancos import *
from cruzeiro_bancos import _zero, _g

def frente(simples=False):
    INC, CX, CZ = -21, .205, .010; ins = lambda x: .152 + .010 * step01(.1, -.25, x); XF = -.128; deg = lambda y: .034 * step01(-.030, .012, y)
    LX = (-.062, .010, .082); LQ = (.150, .250, .350, .450); IQ = lambda q: .146 - .030 * step01(.34, .58, q)
    def assento(x, y, z):
        a = np.abs(y); aba = step01(.142, .200, a) * step01(.300, .220, a); topo = .050 + .014 * step01(.05, -.24, x) - .010 * np.cos(np.clip(a / .15, 0, 1) * np.pi / 2) * step01(-.30, 0, x) + .034 * aba * step01(-.32, -.10, x)
        s = .0070 * _g(a - ins(x))
        if simples: s = s + .0045 * (_g(a - .050) + _g(a - .100)) * (x > XF)
        else: s = s + .0065 * _g(x - XF) * (a < ins(x)) + sum(.0045 * _g(x - l - deg(y), .006) for l in LX) * (a < ins(x)) + .0045 * _g(a - .246 + .02 * step01(.05, .26, x)) * step01(-.02, .02, z)
        w = .264 - .016 * step01(.05, .26, x) - .020 * step01(-.18, -.30, x); return smax(smax(smax(z - topo + s, -.085 - z, .045), a - w, .050), np.abs(x + .010) - .282 + .022 * (a / .26)**2, .070)
    def encosto(x, y, z):
        p, q = gira(x, z, CX, CZ, INC); a = np.abs(y); w = .256 - .010 * step01(.10, .0, q) - .046 * step01(.36, .62, q); aba = step01(.128, .188, a) * step01(.60, .34, q) * step01(-.02, .10, q)
        s = .0070 * _g(a - IQ(q)) * step01(.565, .535, q)
        if simples: s = s + .0045 * (_g(a - .050) + _g(a - .100)) * (q < .50)
        else: s = s + sum(.0045 * _g(q - l + deg(y), .006) for l in LQ) * (a < IQ(q)) + .006 * _g(q - .545) * (a < IQ(q))
        fr = -.046 - .044 * aba + .010 * np.cos(np.clip(a / .15, 0, 1) * np.pi / 2) - .013 * np.exp(-((q - .19) / .13)**2) + .020 * step01(.44, .62, q)
        tr = .058 - .026 * step01(.30, .62, q) - .030 * (a / .25)**4; F = smax(fr - p + s, p - tr + .004 * _g(a - .175 + .02 * q) + .004 * _g(q - .10) * (a < .175), .045); return smax(smax(F, a - w, .050), np.abs(q - .305) - .325 + .030 * (a / .22)**2, .075)
    corpo = lambda x, y, z: smin(assento(x, y, z), encosto(x, y, z), .012)
    def cabeca(x, y, z):
        p, q = gira(x, z, CX, CZ, INC); a = np.abs(y); q = q - .738; w = .128 - .024 * step01(.02, .10, q) - .010 * step01(-.02, -.09, q); return smax(smax(np.abs(p - .006 + .020 * (q / .09)**2) - .046, a - w, .040), np.abs(q) - .088, .050)
    m = mesh(corpo, (-.34, -.30, -.11), (.62, .30, .68), .0064); h = mesh(cabeca, (.30, 0, .56), (.70, .17, .92), .0062, half=True); al = "fabric" if simples else "leather"; L = []; out = {}
    if simples: out["fabric"] = merge(m, mirror(h))
    else:
        def aba_(x, y, z): p, q = gira(x, z, CX, CZ, INC); a = np.abs(y); return np.where(p > .0, np.maximum(np.maximum(IQ(q) - a, p - .010), q - .60), np.maximum(np.maximum(ins(x) - a, a - .246 + .02 * step01(.05, .26, x)), .012 - z))
        i, o = cut(m, aba_, corpo); out["leather"] = merge(o, mirror(h)); out["leather_accent"] = i
        noa = lambda xx, yy: np.c_[xx, yy, _zero(lambda z: assento(xx, yy, z), np.full(len(xx), -.03), np.full(len(xx), .16)) + .0004]
        def nob(y, q): pp = _zero(lambda p: -encosto(volta(p, q, CX, CZ, INC)[0], y, volta(p, q, CX, CZ, INC)[1]), np.full(len(q), -.17), np.full(len(q), .0)); X_, Z_ = volta(pp - .0004, q, CX, CZ, INC); return np.c_[X_, y, Z_]
        xs = np.linspace(-.235, .150, 60); qs = np.linspace(.090, .560, 70)
        for s in (1, -1): L += [noa(xs, s * (ins(xs) + .009)), nob(s * (IQ(qs) + .009), qs)]
        ya = np.linspace(-.140, .140, 60); L += [noa(np.full(60, XF - .008), ya)] + [noa(l + deg(ya) + .008, ya) for l in LX] + [nob(ya, l - deg(ya) + .008) for l in LQ]
        out["stitch_light"] = merge(*[ponteado(l) for l in L])
    ha, hb = volta(.004, .600, CX, CZ, INC), volta(.004, .690, CX, CZ, INC); hastes = [sweep([(ha[0], s * .058, ha[1]), (hb[0], s * .058, hb[1])], .0065, 12) for s in (1, -1)]
    luvas = [xform(xform(lathe([(.0066, .012), (.013, .010), (.015, .002), (.015, -.010)], 20, "z"), rot=("y", INC)), (volta(.004, .628, CX, CZ, INC)[0], s * .058, volta(.004, .628, CX, CZ, INC)[1])) for s in (1, -1)]
    base = [rbox((.02, s * .205, -.135), (.235, .017, .020), .006) for s in (1, -1)]; saia = mesh(lambda x, y, z: smax(polygon(x, z, [(-.215, -.078), (-.185, -.020), (.200, -.012), (.262, .050), (.290, .020), (.262, -.082)], .010), np.abs(y - .262) - .013, .006), (-.24, .24, -.10), (.31, .285, .07), .0055)
    alav = sweep(curve([(-.10, .279, -.030), (-.06, .286, -.026), (.02, .286, -.018), (.05, .279, -.016)], 5), .0065, 10)
    out.update(chrome=merge(*hastes), dash_hard=merge(saia, flip_y(saia), *luvas, rbox((.02, 0, -.095), (.215, .195, .018), .010), alav, xform(lathe([(.0, .020), (.024, .019), (.028, .014), (.028, 0)], 28, "y"), (.185, .270, .012))), metal_dark=merge(*base)); return out

def traseiro():
    INC, CX, CZ = -12, 2.972, .545; ins, G = .010, .325
    def assento(x, y, z):
        a = np.abs(y); topo = .604 + .012 * step01(2.76, 2.58, x) - .016 * np.exp(-((a - G) / .13)**2) * step01(2.55, 2.72, x)
        s = .0070 * _g(a - .150) + .0060 * _g(x - 2.590) * (a > .150) + sum(.0045 * _g(x - l - .030 * step01(.29, .335, a), .006) for l in (2.66, 2.73, 2.80, 2.87)) * (np.abs(a - G) < .155) + .006 * _g(np.abs(a - G) - .158); return smax(smax(smax(z - topo + s, .455 - z, .040), np.abs(x - 2.755) - .238 + .012 * (a / .6)**2, .060), a - .632, .055)
    def encosto(x, y, z):
        p, q = gira(x, z, CX, CZ, INC); a = np.abs(y); s = .0070 * _g(a - .150) + sum(.0045 * _g(q - l + .030 * step01(.29, .335, a), .006) for l in (.16, .25, .34, .43)) * (np.abs(a - G) < .155) + .006 * _g(np.abs(a - G) - .158)
        fr = -.052 + .014 * np.exp(-((a - G) / .12)**2) * step01(.60, .40, q) - .010 * np.exp(-((q - .18) / .12)**2); return smax(smax(smax(fr - p + s, p - .045, .036), a - .620 + .11 * step01(.42, .66, q), .055), np.abs(q - .295) - .305, .060)
    corpo = lambda x, y, z: smin(assento(x, y, z), encosto(x, y, z), .012)
    def cabecas(x, y, z):
        p, q = gira(x, z, CX, CZ, INC); a = np.abs(y); f = smax(smax(np.abs(p) - .040, np.abs(a - G) - .126 + .25 * np.maximum(q - .68, 0), .036), np.abs(q - .672) - .064, .045); return np.minimum(f, smax(smax(np.abs(p) - .034, a - .104, .030), np.abs(q - .652) - .046, .036))
    m = mesh(corpo, (2.48, 0, .43), (3.22, .66, 1.18), .0078, half=True); h = mesh(cabecas, (2.98, 0, 1.06), (3.24, .50, 1.32), .0070, half=True)
    def aba_(x, y, z): p, q = gira(x, z, CX, CZ, INC); return np.maximum(np.abs(y) * 0 + G + .158 - np.abs(y), np.where(p > -.13, p - .01, .57 - z))
    i, o = cut(m, aba_, corpo); L = []; ya = np.linspace(G - .148, G + .148, 60); d = .030 * step01(.29, .335, ya)
    for l in (2.66, 2.73, 2.80, 2.87): xa = l + d + .008; L.append(np.c_[xa, ya, _zero(lambda z: assento(xa, ya, z), np.full(60, .52), np.full(60, .72)) + .0004])
    for l in (.16, .25, .34, .43): qa = l - d + .008; pp = _zero(lambda p: -encosto(volta(p, qa, CX, CZ, INC)[0], ya, volta(p, qa, CX, CZ, INC)[1]), np.full(60, -.16), np.full(60, .0)); X_, Z_ = volta(pp - .0004, qa, CX, CZ, INC); L.append(np.c_[X_, ya, Z_])
    st = merge(*[ponteado(l, .0011, .0085) for l in L]); fv, vm = [], []
    for yy in (.130, -.130, .190): fv.append(xform(rbox((0, 0, 0), (.018, .013, .034), .006), rot=("y", -22), move=(2.905, yy, .632))); vm.append(xform(rbox((0, 0, .0345), (.011, .0085, .0012), .001, 2), rot=("y", -22), move=(2.905, yy, .632)))
    ha, hb = volta(0, .575, CX, CZ, INC), volta(0, .655, CX, CZ, INC); hs = [sweep([(ha[0], y_, ha[1]), (hb[0], y_, hb[1])], .006, 10) for y_ in (G - .055, G + .055, .05, -.05, -G + .055, -G - .055)]
    return dict(leather=merge(mirror(o), mirror(h)), leather_accent=mirror(i), stitch_light=merge(st, flip_y(st)), black=merge(*fv), red_part=merge(*vm), chrome=merge(*hs))
