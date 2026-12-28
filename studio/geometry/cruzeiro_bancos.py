"""Bancos do Chevrolê Cruzeiro, por código: frente com abas laterais e encosto de cabeça separado, traseiro de três lugares com arco costurado.
O banco da frente fica em coordenadas locais (origem no centro do assento, x para trás); o de trás já sai na posição do carro."""
from solids import *
from sdfkit import *

def _zero(f, a, b, n=36):
    a, b = np.array(a, float), np.array(b, float)
    for _ in range(n): m = (a + b) / 2; s = f(m) < 0; a, b = np.where(s, m, a), np.where(s, b, m)
    return (a + b) / 2
_g = lambda d, w=.0080: np.exp(-(d / w)**2)

def gira(x, z, cx, cz, graus): t = np.radians(graus); a, b = x - cx, z - cz; return a * np.cos(t) + b * np.sin(t), -a * np.sin(t) + b * np.cos(t)
def volta(p, q, cx, cz, graus): t = np.radians(graus); return cx + p * np.cos(t) - q * np.sin(t), cz + p * np.sin(t) + q * np.cos(t)
def ponteado(P, r=.0010, passo=.0075):
    """Linha de costura aparente: pontos curtos que entram no couro nas pontas."""
    P = np.asarray(P, float); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; o = []
    for t in np.arange(.003, d[-1] - passo, passo): o.append(sweep(np.stack([np.interp(np.linspace(t, t + passo * .68, 3), d, P[:, i]) for i in range(3)], -1), r, 5))
    return merge(*o)

def frente():
    INC, CX, CZ = -21, .205, .010; ins = lambda x: .150 + .012 * step01(.1, -.25, x)
    arco = lambda a: -.165 + .030 * (a / .15)**2                                    # costura em arco perto da borda da frente
    def assento(x, y, z):
        a = np.abs(y); aba = step01(.140, .195, a) * step01(.300, .215, a); topo = .050 + .016 * step01(.05, -.24, x) - .010 * np.cos(np.clip(a / .15, 0, 1) * np.pi / 2) * step01(-.30, 0, x) + .036 * aba * step01(-.30, -.12, x)
        s = .0075 * _g(a - ins(x)) + .0065 * _g(x - arco(a)) * (a < .150) + .005 * _g(x - .085) * (a < .150)
        w = .264 - .016 * step01(.05, .26, x) - .018 * step01(-.18, -.30, x); return smax(smax(smax(z - topo + s, -.085 - z, .045), a - w, .050), np.abs(x + .010) - .282 + .020 * (a / .26)**2, .070)
    def encosto(x, y, z):
        p, q = gira(x, z, CX, CZ, INC); a = np.abs(y); w = .256 - .010 * step01(.10, .0, q) - .046 * step01(.36, .62, q); aba = step01(.128, .188, a) * step01(.60, .34, q) * step01(-.02, .10, q)
        s = .0075 * _g(a - .142 + .030 * step01(.30, .56, q)) * (q < .575) + .0062 * (_g(q - .200 - .3 * a * a) + _g(q - .405 + .5 * a * a)) * (a < .142)
        fr = -.046 - .046 * aba + .010 * np.cos(np.clip(a / .15, 0, 1) * np.pi / 2) - .014 * np.exp(-((q - .19) / .13)**2) + .020 * step01(.44, .62, q)
        tr = .058 - .026 * step01(.30, .62, q) - .030 * (a / .25)**4; F = smax(fr - p + s, p - tr + .004 * _g(a - .175 + .02 * q) + .004 * _g(q - .10) * (a < .175), .045); return smax(smax(F, a - w, .050), np.abs(q - .305) - .325 + .030 * (a / .22)**2, .075)
    corpo = lambda x, y, z: smin(assento(x, y, z), encosto(x, y, z), .012)
    def cabeca(x, y, z):
        p, q = gira(x, z, CX, CZ, INC); a = np.abs(y); q = q - .742; w = .132 - .022 * step01(.02, .10, q) - .010 * step01(-.02, -.09, q); return smax(smax(np.abs(p - .006 + .020 * (q / .09)**2) - .046 + .0045 * _g(a - .070 - .2 * q), a - w, .040), np.abs(q) - .094, .050)
    m = mesh(corpo, (-.34, 0, -.11), (.62, .30, .68), .0062, half=True); h = mesh(cabeca, (.30, 0, .56), (.70, .17, .92), .0060, half=True)
    def meio(x, y, z): p, q = gira(x, z, CX, CZ, INC); a = np.abs(y); return np.where(p > .0, np.maximum(a - .142 + .030 * step01(.30, .56, q), np.maximum(q - .575, p - .02)), np.maximum(np.maximum(a - ins(x), arco(a) - x), .012 - z))
    i, o = cut(m, meio, corpo); L = []
    xs = np.linspace(-.235, .150, 60)
    for d in (.0085, .0125): ys = ins(xs) + d; L.append(np.c_[xs, ys, _zero(lambda z: assento(xs, ys, z), np.full(60, -.03), np.full(60, .16)) + .0004])
    ya = np.linspace(-.138, .138, 50); xa = arco(np.abs(ya)) - .0085; L.append(np.c_[xa, ya, _zero(lambda z: assento(xa, ya, z), np.full(50, -.03), np.full(50, .16)) + .0004]); q = np.linspace(.090, .560, 70)
    def no_encosto(y, q): pp = _zero(lambda p: -encosto(volta(p, q, CX, CZ, INC)[0], y, volta(p, q, CX, CZ, INC)[1]), np.full(len(q), -.17), np.full(len(q), .0)); X_, Z_ = volta(pp - .0004, q, CX, CZ, INC); return np.c_[X_, y, Z_]
    for d in (.0085, .0125): L.append(no_encosto(.142 - .030 * step01(.30, .56, q) + d, q))
    st = merge(*[ponteado(l) for l in L]); st = merge(st, flip_y(merge(*[ponteado(L[j]) for j in (0, 1, 3, 4)])))
    ha, hb = volta(.004, .600, CX, CZ, INC), volta(.004, .690, CX, CZ, INC); hastes = [sweep([(ha[0], s * .058, ha[1]), (hb[0], s * .058, hb[1])], .0065, 12) for s in (1, -1)]
    luvas = [xform(xform(lathe([(.0066, .012), (.013, .010), (.015, .002), (.015, -.010)], 20, "z"), rot=("y", INC)), (volta(.004, .628, CX, CZ, INC)[0], s * .058, volta(.004, .628, CX, CZ, INC)[1])) for s in (1, -1)]
    base = [rbox((.02, s * .205, -.135), (.235, .017, .020), .006) for s in (1, -1)]; saia = mesh(lambda x, y, z: smax(polygon(x, z, [(-.215, -.078), (-.185, -.020), (.200, -.012), (.262, .050), (.290, .020), (.262, -.082)], .010), np.abs(y - .262) - .013, .006), (-.24, .24, -.10), (.31, .285, .07), .0055)
    return dict(leather=merge(mirror(o), mirror(h)), leather_accent=mirror(i), stitch=st, chrome=merge(*hastes), dash_hard=merge(saia, flip_y(saia), *luvas, rbox((.02, 0, -.095), (.215, .195, .018), .010), rbox((-.090, .279, -.038), (.050, .006, .010), .005), rbox((.045, .279, -.030), (.030, .006, .012), .005)), metal_dark=merge(*base))

def traseiro():
    INC, CX, CZ = -25, 3.215, .600; lug = lambda a: np.abs(a - .375)
    def assento(x, y, z):
        a = np.abs(y); topo = .662 + .012 * step01(2.98, 2.80, x) - .020 * np.exp(-((a - .375) / .13)**2) * step01(2.76, 2.95, x); arc = np.hypot((x - 3.10) / .235, (a - .375) / .150) - 1
        s = .0075 * _g(a - .165) + .006 * _g(arc * .16) * (x < 3.10) + .006 * _g(x - 2.815) * (a > .165); return smax(smax(smax(z - topo + s, .500 - z, .045), np.abs(x - 3.000) - .262 + .012 * (a / .6)**2, .070), a - .655, .055)
    def encosto(x, y, z):
        p, q = gira(x, z, CX, CZ, INC); a = np.abs(y); arc = np.hypot((q - .10) / .300, (a - .375) / .150) - 1; s = .0075 * _g(a - .165) + .006 * _g(arc * .16) * (q > .10) + .005 * _g(q - .22) * (lug(a) < .140)
        fr = -.052 + .016 * np.exp(-((a - .375) / .12)**2) * step01(.62, .40, q) - .010 * np.exp(-((q - .18) / .12)**2) - .008 * step01(.150, .120, a) * step01(.56, .50, q); return smax(smax(smax(fr - p + s, p - .055, .040), a - .640 + .11 * step01(.42, .68, q), .055), np.abs(q - .310) - .325, .065)
    corpo = lambda x, y, z: smin(assento(x, y, z), encosto(x, y, z), .012)
    def cabecas(x, y, z):
        p, q = gira(x, z, CX, CZ, INC); a = np.abs(y); f = smax(smax(np.abs(p - .004) - .042 + .004 * _g(lug(a) - .085), lug(a) - .138 + .25 * np.maximum(q - .69, 0), .036), np.abs(q - .690) - .068, .045); return np.minimum(f, smax(smax(np.abs(p - .004) - .036, a - .108, .030), np.abs(q - .672) - .048, .036))
    m = mesh(corpo, (2.70, 0, .47), (3.72, .68, 1.22), .0078, half=True); h = mesh(cabecas, (3.35, 0, 1.08), (3.72, .56, 1.36), .0070, half=True)
    def meio(x, y, z): p, q = gira(x, z, CX, CZ, INC); a = np.abs(y); return np.where(p > -.13, np.maximum(np.maximum(np.hypot((q - .10) / .300, (a - .375) / .150) - 1, -.05 - q + .10) * .15, p - .02), np.maximum(np.hypot((x - 3.10) / .235, (a - .375) / .150) * .15 - .15, .60 - z))
    i, o = cut(m, meio, corpo); t = np.linspace(np.pi / 2 + .12, 1.5 * np.pi - .12, 60); L = []
    for f_ in (1.055, 1.085): xa, ya = 3.10 + .235 * f_ * np.cos(t), .375 + .150 * f_ * np.sin(t); L.append(np.c_[xa, ya, _zero(lambda z: assento(xa, ya, z), np.full(60, .56), np.full(60, .76)) + .0005])
    t = np.linspace(.12, np.pi - .12, 60)
    for f_ in (1.055,): qa, ya = .10 + .300 * f_ * np.sin(t), .375 + .150 * f_ * np.cos(t); pp = _zero(lambda p: -encosto(volta(p, qa, CX, CZ, INC)[0], ya, volta(p, qa, CX, CZ, INC)[1]), np.full(60, -.16), np.full(60, .0)); X_, Z_ = volta(pp - .0005, qa, CX, CZ, INC); L.append(np.c_[X_, ya, Z_])
    st = merge(*[ponteado(l, .0011, .0085) for l in L]); fv = []; vm = []
    for yy in (.135, -.135, .205): fv.append(xform(rbox((0, 0, 0), (.020, .013, .036), .006), rot=("y", -32), move=(3.150, yy, .690))); vm.append(xform(rbox((0, 0, .0365), (.012, .0085, .0012), .001, 2), rot=("y", -32), move=(3.150, yy, .690)))
    ha, hb = volta(.004, .600, CX, CZ, INC), volta(.004, .670, CX, CZ, INC); hs = [sweep([(ha[0], y_, ha[1]), (hb[0], y_, hb[1])], .006, 10) for y_ in (.32, .43, .05, -.05, -.32, -.43)]
    return dict(leather=merge(mirror(o), mirror(h)), leather_accent=mirror(i), stitch=merge(st, flip_y(st)), black=merge(*fv), red_part=merge(*vm), chrome=merge(*hs))
