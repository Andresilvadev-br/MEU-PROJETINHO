"""Construções da região: casas, sobrados, lojas, prédios, galpões e os estabelecimentos. Medidas em metros, frente para -y."""
from .relevo import *
from .camadas import *

CASA = [(.93, .80, .55), (.55, .75, .78), (.88, .62, .50), (.95, .90, .78), (.62, .78, .58), (.90, .72, .78), (.70, .72, .86), (.96, .84, .42), (.86, .45, .36), (.93, .93, .90), (.45, .66, .72), (.80, .86, .70)]
CASA = [tuple(round(v ** 1.45, 3) for v in c) for c in CASA]              # tinta de parede em luz linear: sem isto tudo vira pastel
MADEIRA = [(.30, .42, .55), (.22, .38, .28), (.46, .24, .14), (.88, .88, .84), (.60, .16, .12), (.20, .34, .52)]
PREDIO = [(.84, .76, .62), (.72, .58, .42), (.62, .40, .30), (.50, .60, .64), (.86, .82, .74), (.70, .66, .58), (.42, .52, .46), (.80, .62, .44), (.88, .87, .83)]
DESTAQUE = [(.52, .20, .13), (.18, .28, .38), (.62, .42, .20), (.24, .24, .25), (.88, .86, .80), (.22, .36, .30)]
PORTAO = [(.24, .26, .28), (.86, .87, .88), (.40, .20, .13), (.18, .30, .42), (.55, .57, .58)]
TELHA = (1, 1, 1); LAJE = (.72, .71, .68)


class Obra:
    """Uma construção: malha de perto, volumes de longe, obstáculos, peças soltas e chão do lote."""
    def __init__(s, w, d, r): s.m, s.lo, s.ob, s.pe, s.w, s.d, s.r = Malha(), Malha(), [], [], w, d, r; s.patio = None; s.entrada = None; s.saida = None

    def cor(s, l): return l[int(s.r.random() * len(l))]

    def vol(s, x0, x1, y0, y1, z1, cam, cor, topo=None, ctopo=LAJE, ex=0.0):
        s.lo.caixa(x0, x1, y0, y1, -.5, z1, cam, cor, "fted", 1.0, ex); s.lo.quad((x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1), topo or C["concreto"], ctopo)

    def bloco(s, x0, x1, y0, y1, topo): s.ob.append(((x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) / 2, (y1 - y0) / 2, topo))

    def face(s, x, z, w, h, cam, cor=(1, 1, 1), y=0.0, sai=.03, uv=None, ex=None, peit=False):
        """Janela, porta ou letreiro aplicado na frente."""
        if cam in (C["aluminio"], C["veneziana"]):
            if cam == C["aluminio"] and s.r.random() < .5: cam = C["cortina"]
            s.m.quad((x - .09, y - .015, z - .09), (x + w + .09, y - .015, z - .09), (x + w + .09, y - .015, z + h + .09), (x - .09, y - .015, z + h + .09), C["reboco"], (.93, .92, .89), None, 0, .5)        # moldura
        y -= sai; s.m.quad((x, y, z), (x + w, y, z), (x + w, y, z + h), (x, y, z + h), cam, cor, uv or ((0, 1), (1, 1), (1, 0), (0, 0)), s.r.random() * 60 if ex is None else ex)
        if peit: s.m.caixa(x - .06, x + w + .06, y - .10, y + sai, z - .07, z, C["concreto"], (.86, .85, .82), "fedcb")

    def letreiro(s, x, z, w, k, y=0.0, sai=.12, h=None):
        cam, (u0, v0, u1, v1) = letreiro(k); h = h or w / 4; s.m.caixa(x, x + w, y - sai, y, z, z + h, C["pintado"], (.25, .26, .27), "edcb"); s.face(x, z, w, h, cam, (1, 1, 1), y - sai, .002, ((u0, v1), (u1, v1), (u1, v0), (u0, v0)), 0.0)

    def paredes(s, x0, x1, y0, y1, z0, z1, frente, lado, cam_lado="reboco_velho"):
        s.m.caixa(x0, x1, y0, y1, z0, z1, C["reboco"], frente, "f", .5); s.m.caixa(x0, x1, y0, y1, z0, z1, C[cam_lado], lado, "ted", .5)

    def lado(s, c):
        """Acabamento das laterais: quase sempre pintado, às vezes branco, reboco cru ou tijolo."""
        q = s.r.random()
        if q < .52: return tuple(v * .96 for v in c), "reboco"
        if q < .80: return (.86, .84, .78), "reboco"
        return ((.74, .69, .60), "reboco_velho") if q < .91 else ((1, 1, 1), "tijolo")

    def mureta(s, x0, x1, y0, y1, z0, z1, cor, cam="reboco", g=.15):
        """Platibanda dos lados e do fundo, com espessura e topo."""
        s.m.caixa(x0, x0 + g, y0, y1, z0, z1, C[cam], cor, "edc", .5); s.m.caixa(x1 - g, x1, y0, y1, z0, z1, C[cam], cor, "edc", .5); s.m.caixa(x0 + g, x1 - g, y1 - g, y1, z0, z1, C[cam], cor, "ftc", .5)

    def telhado2(s, x0, x1, y0, y1, z, alt, beiral=.45, empena=(1, 1, 1), cam="telha", eixo="x"):
        """Duas águas com a cumeeira ao longo de eixo."""
        m = s.m; b = beiral; c = C[cam]
        if eixo == "x":
            ym = (y0 + y1) / 2; k = alt / (ym - y0); q = z - b * k
            m.quad((x0 - b, y0 - b, q), (x1 + b, y0 - b, q), (x1 + b, ym, z + alt), (x0 - b, ym, z + alt), c, TELHA, None, 0, .5); m.quad((x1 + b, y1 + b, q), (x0 - b, y1 + b, q), (x0 - b, ym, z + alt), (x1 + b, ym, z + alt), c, TELHA, None, 0, .5)
            m.quad((x0 - b, ym, z + alt - .06), (x1 + b, ym, z + alt - .06), (x1 + b, y0 - b, q - .06), (x0 - b, y0 - b, q - .06), C["madeira"], (.6, .45, .32), None, 0, .5)
            m.quad((x0 - b, y0 - b, q - .07), (x1 + b, y0 - b, q - .07), (x1 + b, y0 - b, q), (x0 - b, y0 - b, q), C["madeira"], (.6, .45, .32)); m.quad((x1 + b, y1 + b, q - .3), (x0 - b, y1 + b, q - .3), (x0 - b, y1 + b, q), (x1 + b, y1 + b, q), C["madeira"], (.6, .45, .32))
            for x, f in ((x0, 1), (x1, 0)): t = [(x, y1, z), (x, y0, z), (x, ym, z + alt)]; t = t if f else t[::-1]; m.tris(t, [(0, 1, 2)], [(p[1] * .5, -p[2] * .5) for p in t], None, C["reboco"], empena)
        else:
            xm = (x0 + x1) / 2; k = alt / (xm - x0); q = z - b * k
            m.quad((x0 - b, y1 + b, q), (x0 - b, y0 - b, q), (xm, y0 - b, z + alt), (xm, y1 + b, z + alt), c, TELHA, None, 0, .5); m.quad((x1 + b, y0 - b, q), (x1 + b, y1 + b, q), (xm, y1 + b, z + alt), (xm, y0 - b, z + alt), c, TELHA, None, 0, .5)
            for y, f in ((y0, 1), (y1, 0)): t = [(x0, y, z), (x1, y, z), (xm, y, z + alt)]; t = t if f else t[::-1]; m.tris(t, [(0, 1, 2)], [(p[0] * .5, -p[2] * .5) for p in t], None, C["reboco"], empena)

    def caixa_dagua(s, x, y, z):
        for a, b in ((-.5, -.5), (.5, -.5), (.5, .5), (-.5, .5)): s.m.caixa(x + a - .08, x + a + .08, y + b - .08, y + b + .08, z, z + .9, C["concreto"], (.7, .69, .66), "fted")
        s.pe.append(("caixa_dagua", x, y, z + .9, s.r.random() * 6, 1.0))

    def muro(s, x0, x1, y, h, cor, cam="chapisco", g=.15):
        if x1 - x0 < .05: return
        s.m.caixa(x0, x1, y, y + g, -.8, h, C[cam], cor, "fted", .5); s.m.caixa(x0 - .02, x1 + .02, y - .03, y + g + .03, h, h + .07, C["concreto"], (.8, .79, .76), "ftedc")

    def chao(s, x0, x1, y0, y1, cam="concreto", cor=(.8, .79, .76), z=.0, passo=6.0):
        nx, ny = max(int((x1 - x0) / passo), 1), max(int((y1 - y0) / passo), 1)
        s.patio = s.patio or []; s.patio.append((x0, x1, y0, y1, nx, ny, C[cam], cor, z))


def casa_platibanda(o):
    w, d, r = o.w, o.d, o.r; c = o.cor(CASA); md = o.cor(MADEIRA); h = 3.5 + .6 * r.random(); pl = h + .9 + .5 * r.random(); f = tuple(min(v * 1.22, 1) for v in c); fd = d * .72; m = o.m
    lc, lm = o.lado(c); o.paredes(0, w, 0, fd, -.8, 2.7, c, lc, lm); m.caixa(0, w, 0, .18, 2.7, pl, C["reboco"], c, "ftedc", .5); o.mureta(0, w, .18, fd, 2.7, h + .15, lc, lm)
    for z, e, a in ((h - .05, .09, .14), (pl - .06, .12, .16)): m.caixa(-.02, w + .02, -e, 0, z, z + a, C["reboco"], f, "fedcb", .5)
    if r.random() < .55:                                                 # desenho na platibanda, comum no interior
        n = max(int(w / 1.4), 2); lw = w / n
        for i in range(n): m.caixa(i * lw + lw * .2, (i + 1) * lw - lw * .2, -.05, 0, h + .3, pl - .22, C["reboco"], f, "fedcb", .5)
    m.caixa(0, w, -.04, 0, -.8, .55, C["reboco"], tuple(v * .62 for v in c), "fedc", .5)
    k = 3 if w > 6.4 else 2; lw = w / k; pt = int(r.random() * k)
    for i in range(k):
        x = i * lw + lw / 2
        if i == pt: o.face(x - .48, 0, .96, 2.2, C["porta"], md)
        else: o.face(x - .62, 1.0, 1.24, 1.25, C["veneziana"] if r.random() < .7 else C["aluminio"], md if r.random() < .8 else (.9, .9, .9), peit=True)
        m.caixa(x - .72, x + .72, -.05, 0, 2.32, 2.42, C["reboco"], f, "fedcb", .5)
    z0, z1 = pl - .25, 2.7; m.quad((0, .18, z0), (w, .18, z0), (w, fd + .4, z1), (0, fd + .4, z1), C["telha"], TELHA, None, 0, .5); o.vol(0, w, 0, fd, h + .15, C["reboco"], c, C["telha"], TELHA); o.bloco(0, w, 0, fd, 4); fundo(o, fd)


def fundo(o, y):
    """Quintal murado com uma árvore de vez em quando."""
    if o.d - y < 1.5: return
    m = o.m; q = o.r.random(); c, k = ((.86, .84, .78), "reboco") if q < .45 else ((.80, .75, .66), "chapisco") if q < .75 else ((1, 1, 1), "tijolo") if q < .88 else (o.cor(CASA), "reboco"); m.caixa(0, .14, y, o.d, -.8, 2.0, C[k], c, "edc", .5); m.caixa(.14, o.w, o.d - .14, o.d, -.8, 2.0, C[k], c, "ftc", .5)
    if o.r.random() < .5: o.chao(.14, o.w, y, o.d - .14 - (o.d - y) * (.45 if o.r.random() < .6 else 0), "laje", (.86, .84, .80))
    if o.r.random() < .42 and o.d - y > 3: o.pe.append((["mangueira", "coqueiro", "oiti"][int(o.r.random() * 3)], o.w * .5, (y + o.d) / 2, 0, o.r.random() * 6, .75 + .4 * o.r.random()))


def casa_muro(o):
    w, d, r = o.w, o.d, o.r; c = o.cor(CASA); cm = o.cor(CASA) if r.random() < .5 else (.9, .89, .85); pg = o.cor(PORTAO); y0 = 3.6 + r.random() * 1.6; y1 = min(y0 + 9, d - 1.5); h = 3.0; m = o.m; gl = 2.9 if w > 7.5 else 2.5; esq = r.random() < .5; gx = .5 if esq else w - .5 - gl; px = gx + gl + .5 if esq else gx - 1.5
    a = sorted([(gx, gx + gl), (px, px + .95)]); x = 0; hm = 2.1 + .5 * r.random()
    for u, v in a: o.muro(x, u, 0, hm, cm, "chapisco" if r.random() < .5 else "reboco"); x = v
    o.muro(x, w, 0, hm, cm); o.face(gx, 0, gl, hm, C["portao"], pg, .06, 0); o.face(px, 0, .95, hm, C["portao"], pg, .06, 0, ((0, 1), (.4, 1), (.4, 0), (0, 0)))
    m.caixa(0, .14, .15, d, -.8, 2.0, C["reboco"], cm, "edc", .5); m.caixa(.14, w, d - .14, d, -.8, 2.0, C["reboco"], cm, "ftc", .5); o.paredes(.6, w - .6, y0, y1, -.8, h, c, tuple(v * .95 for v in c), "reboco"); o.chao(0, w, 0, y0, "laje" if r.random() < .7 else "calcada_lisa")
    n = 2 if w < 8 else 3
    for i in range(n):
        x = .6 + (w - 1.2) * (i + .5) / n
        if i == 0: o.face(x - .45, .1, .9, 2.1, C["porta"], o.cor(MADEIRA), y0)
        else: o.face(x - .75, 1.0, 1.5, 1.15, C["aluminio"], (.92, .93, .94), y0, peit=True)
    if r.random() < .5 and d > 13:                                       # segundo pavimento com varanda
        o.paredes(.6, w - .6, y0, y1, h, 2 * h, c, c, "reboco"); m.caixa(.5, w - .5, y0 - 1.3, y0, h - .12, h + .04, C["concreto"], (.85, .84, .8), "fedcb"); m.caixa(.55, w - .55, y0 - 1.25, y0 - 1.2, h, h + 1.0, C["cobogo"] if r.random() < .5 else C["aluminio"], (.95, .95, .95), "ft", 1.0)
        for i in range(n): x = .6 + (w - 1.2) * (i + .5) / n; o.face(x - .7, h + .1, 1.4, 2.1, C["aluminio"], (.92, .93, .94), y0)
        o.telhado2(.6, w - .6, y0, y1, 2 * h, 1.5, .5, c); o.vol(.6, w - .6, y0, y1, 2 * h + .8, C["reboco"], c, C["telha"], TELHA)
    elif r.random() < .8: o.telhado2(.6, w - .6, y0, y1, h, 1.5, .6, c); o.vol(.6, w - .6, y0, y1, h + .8, C["reboco"], c, C["telha"], TELHA)
    else: m.quad((.4, y0 - .2, h), (w - .4, y0 - .2, h), (w - .4, y1, h), (.4, y1, h), C["concreto"], LAJE, None, 0, .5); m.caixa(.4, w - .4, y0 - .2, y1, h - .15, h, C["concreto"], (.9, .89, .86), "fted"); o.caixa_dagua(w * .7, (y0 + y1) / 2, h); o.vol(.6, w - .6, y0, y1, h, C["reboco"], c)
    o.bloco(0, w, 0, .2, 2.4); o.bloco(.6, w - .6, y0, y1, 6)
    if r.random() < .3: o.pe.append(("coqueiro" if r.random() < .5 else "arbusto", w * (.75 if esq else .25), y0 * .5, 0, r.random() * 6, .8))


def sobrado(o):
    w, d, r = o.w, o.d, o.r; c = o.cor(CASA); fd = d * .8; h = 3.1; m = o.m; bruto = r.random() < .28; lc, lado = ((1, 1, 1), "tijolo") if bruto else o.lado(c); n = 2 if r.random() < .75 else 3
    o.paredes(0, w, 0, fd, -.8, h * n, c, lc, lado)
    if r.random() < .6 and w > 5.4: o.face(.35, 0, 2.6, 2.4, C["portao"], o.cor(PORTAO)); o.face(w - 1.5, 0, .95, 2.15, C["porta"], o.cor(MADEIRA))
    else: o.face(.5, 0, .95, 2.15, C["porta"], o.cor(MADEIRA)); o.face(w - 2.2, 1, 1.5, 1.2, C["aluminio"], (.9, .91, .92), peit=True)
    for a in range(1, n):
        z = a * h; m.caixa(0, w, -.95, 0, z - .14, z, C["concreto"], (.86, .85, .81), "fedcb"); q = r.random()
        if q < .4: m.caixa(.03, w - .03, -.93, -.85, z, z + .95, C["cobogo"], (.95, .93, .9), "ftc")
        elif q < .75: m.caixa(.03, w - .03, -.93, -.87, z, z + 1.0, C["aluminio"], (.3, .31, .33), "ftc")
        else: m.caixa(0, w, -.95, -.8, z, z + .9, C["reboco"], c, "ftedc", .5)
        k = 2 if w < 7 else 3
        for i in range(k): x = w * (i + .5) / k; o.face(x - .65, z + (.05 if i == 0 else .9), 1.3, 2.1 if i == 0 else 1.25, C["aluminio"] if r.random() < .7 else C["veneziana"], (.9, .91, .92) if r.random() < .7 else o.cor(MADEIRA))
    z = h * n; m.quad((0, 0, z), (w, 0, z), (w, fd, z), (0, fd, z), C["laje"], LAJE, None, 0, .25); o.vol(0, w, 0, fd, z, C["reboco"], c); m.caixa(-.03, w + .03, -.12, 0, z - .16, z + .06, C["concreto"], (.86, .85, .81), "fedcb")
    if bruto:
        for x in (.2, w - .2, w / 2): m.caixa(x - .1, x + .1, .1, .3, z, z + 1.1, C["concreto"], (.68, .67, .64), "fted")
        o.caixa_dagua(w * .3 + r.random() * w * .4, fd * .6, z)
    elif r.random() < .55: o.telhado2(.05, w - .05, .05, fd - .05, z, 1.35, .4, c); o.lo.quad((0, 0, z + .1), (w, 0, z + .1), (w, fd, z + .1), (0, fd, z + .1), C["telha"], TELHA)
    else: m.caixa(0, w, 0, .15, z, z + .9, C["reboco"], c, "ftedc", .5); o.mureta(0, w, .15, fd, z, z + .9, lc, lado); o.caixa_dagua(w * .3 + r.random() * w * .4, fd * .6, z)
    o.bloco(0, w, 0, fd, 9); fundo(o, fd)


def loja(o, k, alto=None):
    w, d, r = o.w, o.d, o.r; c = o.cor(CASA) if r.random() < .6 else (.92, .91, .87); n = alto if alto is not None else int(r.random() * 3); h = 3.6; H = h + 3.0 * n; fd = d * .9; m = o.m
    lc, lm = o.lado(c); o.paredes(0, w, 0, fd, -.8, H + .1, c, lc, lm); m.caixa(0, w, 0, .16, H + .1, H + .7, C["reboco"], c, "ftedc", .5); o.mureta(0, w, .16, fd, H + .1, H + .6, lc, lm); q = max(int(w / 3.2), 1); lw = w / q
    for i in range(q): o.face(i * lw + .18, 0, lw - .36, 2.65, C["vitrine"] if r.random() < .45 else C["enrolar"], (1, 1, 1) if r.random() < .5 else o.cor(PORTAO))
    lh = min(w * .92 / 4, 1.15); lw2 = lh * 4; o.letreiro((w - lw2) / 2, 2.85, lw2, k, 0, .14, lh)
    if r.random() < .6: m.caixa(0, w, -1.5, 0, 2.68, 2.8, C["concreto"], (.88, .87, .83), "fedcb") if lh < .9 else m.caixa(0, w, -1.3, 0, 2.7, 2.78, C["metalica"], o.cor(MADEIRA), "fedcb")
    for a in range(n):
        z = h + .55 + a * 3
        for i in range(max(int(w / 2.6), 1)): x = w * (i + .5) / max(int(w / 2.6), 1); o.face(x - .7, z + .5, 1.4, 1.35, C["aluminio"], (.9, .91, .92), peit=True)
    m.caixa(-.02, w + .02, -.1, 0, H + .55, H + .75, C["reboco"], tuple(v * .8 for v in c), "fedcb", .5); m.quad((0, 0, H + .1), (w, 0, H + .1), (w, fd, H + .1), (0, fd, H + .1), C["ondulada"], (.8, .8, .78), None, 0, .5); o.vol(0, w, 0, fd, H + .6, C["reboco"] if n == 0 else C["predio_a"], c, C["ondulada"], (.8, .8, .78)); o.bloco(0, w, 0, fd, H)


def torre(o, x0, x1, y0, y1, z0, n, cam, cor, varanda=True, cam2="predio_c"):
    """Corpo de prédio: um vão de textura por janela e um por andar."""
    h = 3.0; z1 = z0 + n * h; m = o.m; ex = o.r.random() * 40
    for a, b, l in (((x0, y0), (x1, y0), cam), ((x1, y1), (x0, y1), cam), ((x0, y1), (x0, y0), cam2), ((x1, y0), (x1, y1), cam2)):
        v = max(round(np.hypot(b[0] - a[0], b[1] - a[1]) / 3.3), 1)
        for M in (m, o.lo): M.quad((*a, z0), (*b, z0), (*b, z1), (*a, z1), C[l], cor, ((0, n), (v, n), (v, 0), (0, 0)), ex)
    for M in (m, o.lo): M.quad((x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1), C["laje"], LAJE, None, 0, .25)
    m.caixa(x0 - .05, x1 + .05, y0 - .05, y0 + .15, z1, z1 + 1.0, C["reboco"], cor, "ftedc", .5); m.caixa(x0 - .05, x1 + .05, y1 - .15, y1 + .05, z1, z1 + 1.0, C["reboco"], cor, "ftedc", .5); m.caixa(x0 - .05, x0 + .15, y0, y1, z1, z1 + 1, C["reboco"], cor, "edc", .5); m.caixa(x1 - .15, x1 + .05, y0, y1, z1, z1 + 1, C["reboco"], cor, "edc", .5)
    if cam != "predio_vidro":                                              # faixa de cor de alto a baixo e pestana entre os andares
        q = o.cor(DESTAQUE); lw = (x1 - x0) / max(round((x1 - x0) / 3.3), 1); a = x0 + lw * int(o.r.random() * max(round((x1 - x0) / 3.3), 1))
        for M in (m, o.lo):
            for x in (a - .32, a + lw - .32): M.quad((max(x, x0), y0 - .05, z0), (min(x + .64, x1), y0 - .05, z0), (min(x + .64, x1), y0 - .05, z1), (max(x, x0), y0 - .05, z1), C["reboco"], q, None, 0, .5)
            for x, s_ in ((x0 - .05, 1), (x1 + .05, -1)): y = (y0 + y1) / 2; M.quad((x, y + .9 * s_, z0), (x, y - .9 * s_, z0), (x, y - .9 * s_, z1), (x, y + .9 * s_, z1), C["reboco"], q, None, 0, .5)
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2; [M.caixa(cx - 2.2, cx + 2.2, cy - 1.8, cy + 1.8, z1, z1 + 4.2, C["reboco"], cor, "ftedc", .5) for M in (m, o.lo)]
    if varanda:
        k = max(round((x1 - x0) / 3.3), 1); lw = (x1 - x0) / k; vs = [i for i in range(k) if (i + int(ex)) % 2 == 0]
        for a in range(n):
            for i in vs: z = z0 + a * h; m.caixa(x0 + i * lw + .1, x0 + (i + 1) * lw - .1, y0 - 1.25, y0, z - .12, z + .05, C["concreto"], (.9, .89, .86), "fedcb"); m.caixa(x0 + i * lw + .14, x0 + (i + 1) * lw - .14, y0 - 1.22, y0 - 1.17, z + .05, z + 1.05, C["predio_vidro"], (.8, .95, .92), "ft", .3)
    return z1


def predio(o, n):
    w, d, r = o.w, o.d, o.r; c = o.cor(PREDIO); y0, y1 = 6.0, min(d - 3, 6 + 17); x0, x1 = 2.2, w - 2.2; m = o.m
    o.muro(0, w * .28, 0, 2.6, (.93, .92, .9), "reboco"); o.muro(w * .28 + 3.2, w - 3.4, 0, 2.6, (.93, .92, .9), "reboco"); o.face(w * .28, 0, 3.2, 2.5, C["portao"], (.2, .21, .23), .05, 0); m.caixa(w - 3.4, w - .4, 0, 2.6, -.5, 3.0, C["azulejo"], (.95, .95, .95), "ftedc"); o.face(w - 3.0, .9, 2.2, 1.3, C["predio_vidro"], (.6, .7, .7)); o.chao(0, w, 0, d, "calcada")
    for x in np.linspace(x0 + .5, x1 - .5, 4):                             # pilotis e garagem no térreo
        for y in (y0 + .5, y1 - .5): m.caixa(x - .25, x + .25, y - .25, y + .25, -.5, 3.2, C["concreto"], (.86, .85, .82), "fted")
    m.caixa(x0 + 2, x1 - 2, y0 + 3, y1 - 1, -.5, 3.2, C["reboco"], c, "fted", .5); m.quad((x0, y1, 3.2), (x1, y1, 3.2), (x1, y0, 3.2), (x0, y0, 3.2), C["concreto"], (.7, .7, .68), None, 0, .5); o.lo.caixa(x0, x1, y0, y1, -.5, 3.2, C["concreto"], (.5, .5, .5), "fted")
    torre(o, x0, x1, y0, y1, 3.2, n, "predio_b" if r.random() < .6 else "predio_a", c); o.bloco(x0, x1, y0, y1, 60); o.bloco(0, w * .28, 0, .2, 2.6); o.bloco(w * .28 + 3.2, w, 0, .2, 2.6); o.bloco(w * .28, w * .28 + 3.2, 0, .15, 2.5)
    for x in (1.2, w - 1.2): o.pe.append(("coqueiro", x, 3.6, 0, r.random() * 6, .9))


def predio_centro(o, n, k):
    w, d, r = o.w, o.d, o.r; c = o.cor(PREDIO); m = o.m; vidro = r.random() < .25 and n > 5; fd = min(d * .92, 20)
    m.caixa(0, w, 0, fd, -.8, 4.2, C["azulejo"] if r.random() < .4 else C["reboco"], tuple(v * .9 for v in c), "fted", .5); q = max(int(w / 3.6), 1); lw = w / q
    for i in range(q): o.face(i * lw + .2, 0, lw - .4, 2.9, C["vitrine"] if r.random() < .7 else C["enrolar"], (1, 1, 1))
    lh = min(w * .8 / 4, 1.1); o.letreiro((w - lh * 4) / 2, 3.02, lh * 4, k, 0, .16, lh); m.caixa(0, w, -1.8, 0, 4.15, 4.35, C["concreto"], (.88, .87, .84), "fedcb"); o.lo.caixa(0, w, 0, fd, -.5, 4.2, C["reboco"], c, "fted"); m.caixa(0, w, 0, fd, 4.2, 4.21, C["concreto"], LAJE, "c")
    torre(o, 0, w, 0, fd, 4.2, n, "predio_vidro" if vidro else "predio_a", (.75, .85, .88) if vidro else c, not vidro and r.random() < .4, "predio_c"); o.bloco(0, w, 0, fd, 60)


def galpao(o, k=None, frente=0.0, cor=None, vidro=False, h=None):
    w, d, r = o.w, o.d, o.r; c = cor or o.cor([(.88, .88, .84), (.66, .74, .78), (.86, .80, .66), (.75, .77, .72)]); h = h or 6.0 + 1.5 * r.random(); m = o.m; y0 = frente; y1 = d - .5
    o.paredes(0, w, y0, y1, -.8, h, c, (.82, .81, .77), "chapisco"); o.telhado2(0, w, y0 + .3, y1, h - .2, w * .13, .2, c, "metalica", "y"); m.caixa(0, w, y0 - .02, y0 + .25, h, h + w * .13 + .3, C["reboco"], c, "ftedc", .5)
    q = max(int(w / 5.2), 1); lw = w / q
    for i in range(q): o.face(i * lw + .5, 0, lw - 1.0, min(4.2, h - 1.8), C["vitrine"] if vidro and i != q - 1 else C["enrolar"], (1, 1, 1) if vidro else (.62, .66, .70), y0, .04, None if vidro and i != q - 1 else ((0, 1.4), (1.6, 1.4), (1.6, 0), (0, 0)))
    if k is not None: lh = min(w * .85 / 4, h * .34); o.letreiro((w - lh * 4) / 2, h - lh * .45, lh * 4, k, y0, .2, lh)
    o.vol(0, w, y0, y1, h + w * .07, C["reboco"], c, C["metalica"], TELHA); o.bloco(0, w, y0, y1, h)
    if frente > 2: o.chao(0, w, 0, frente); o.entrada = (w / 2, frente * .5)


def posto(o, k):
    w, d, r = o.w, o.d, o.r; m = o.m; o.chao(0, w, 0, d, "concreto", (.74, .73, .71)); cx = w / 2; a, b = 8.5, 4.6; y = 9.0; h = 5.2; marca = (.05, .42, .26) if k == indice("POSTO AURORA") else (.75, .22, .10)
    m.caixa(cx - a, cx + a, y - b, y + b, h, h + .9, C["pintado"], marca, "fted"); m.caixa(cx - a - .01, cx + a + .01, y - b - .01, y + b + .01, h + .55, h + .7, C["pintado"], (.98, .86, .2), "fted"); m.quad((cx - a, y + b, h), (cx + a, y + b, h), (cx + a, y - b, h), (cx - a, y - b, h), C["metalica"], (.95, .95, .95)); m.quad((cx - a, y - b, h + .9), (cx + a, y - b, h + .9), (cx + a, y + b, h + .9), (cx - a, y + b, h + .9), C["metalica"], (.8, .8, .8))
    o.lo.caixa(cx - a, cx + a, y - b, y + b, h, h + .9, C["pintado"], marca)
    for x in (cx - 5.2, cx + 5.2):
        m.caixa(x - .6, x + .6, y - 2.8, y + 2.8, 0, .16, C["meio_fio"], (.95, .85, .3), "ftedc"); o.bloco(x - .45, x + .45, y - 2.6, y + 2.6, 2.4)
        for yy in (y - 1.6, y + 1.6): o.pe.append(("bomba", x, yy, .16, 0, 1.0))
        m.caixa(x - .17, x + .17, y - .17, y + .17, 0, h, C["pintado"], (.93, .93, .93), "fted")
    y0 = d - 8; o.paredes(2, w - 2, y0, d - 1, -.5, 4.0, (.95, .95, .93), (.9, .9, .88), "reboco"); q = int((w - 4) / 3.4)
    for i in range(q): o.face(2.3 + i * (w - 4) / q, 0, (w - 4) / q - .5, 2.7, C["vitrine"], (1, 1, 1), y0)
    o.letreiro(w / 2 - 2.4, 2.8, 4.8, k, y0, .15, 1.15); m.quad((2, y0, 4), (w - 2, y0, 4), (w - 2, d - 1, 4), (2, d - 1, 4), C["ondulada"], (.8, .8, .8), None, 0, .5); o.vol(2, w - 2, y0, d - 1, 4, C["reboco"], (.95, .95, .93)); o.bloco(2, w - 2, y0, d - 1, 4)
    m.caixa(1.0, 1.35, 1.2, 1.55, 0, 6.5, C["pintado"], (.9, .9, .9), "fted"); cam, (u0, v0, u1, v1) = letreiro(k); m.quad((.2, 1.1, 5.2), (4.6, 1.1, 5.2), (4.6, 1.1, 6.3), (.2, 1.1, 6.3), cam, (1, 1, 1), ((u0, v1), (u1, v1), (u1, v0), (u0, v0))); m.quad((4.6, 1.6, 5.2), (.2, 1.6, 5.2), (.2, 1.6, 6.3), (4.6, 1.6, 6.3), cam, (1, 1, 1), ((u0, v1), (u1, v1), (u1, v0), (u0, v0))); o.bloco(.9, 1.45, 1.1, 1.65, 6)
    o.entrada = (cx, y); o.luz = [(cx - 5, y, h - .1), (cx + 5, y, h - .1)]


def ferro_velho(o, k):
    w, d, r = o.w, o.d, o.r; m = o.m; o.chao(0, w, 0, d, "terra", (1, 1, 1)); o.muro(0, w / 2 - 3.5, 0, 2.6, (.7, .5, .36), "tijolo"); o.muro(w / 2 + 3.5, w, 0, 2.6, (.7, .5, .36), "tijolo"); o.bloco(0, w / 2 - 3.5, 0, .2, 2.6); o.bloco(w / 2 + 3.5, w, 0, .2, 2.6)
    for x in (w / 2 - 3.6, w / 2 + 3.4): m.caixa(x, x + .2, 0, .2, 0, 5.2, C["galvanizado"], (.5, .4, .3), "fted")
    o.letreiro(w / 2 - 3.4, 4.0, 6.8, k, .1, .1, 1.2); m.caixa(0, .15, 0, d, -.5, 2.4, C["tijolo"], (1, 1, 1), "edc", .5); m.caixa(w - .15, w, 0, d, -.5, 2.4, C["tijolo"], (1, 1, 1), "edc", .5); m.caixa(0, w, d - .15, d, -.5, 2.4, C["tijolo"], (1, 1, 1), "ftc", .5)
    for i in range(9):                                                      # pilhas de carrocerias prensadas
        x = 2.5 + r.random() * 3 if i % 2 else w - 5.5 - r.random() * 2; y = 5 + i * (d - 9) / 9; n = 2 + int(r.random() * 3)
        for q in range(n): cc = o.cor([(.5, .2, .15), (.3, .35, .42), (.6, .55, .45), (.45, .42, .4), (.2, .3, .22)]); s = r.random() * .3; m.caixa(x + s, x + s + 3.4, y, y + 1.7, q * .75, q * .75 + .7, C["metalica"], cc, "ftedc", .8)
        o.bloco(x, x + 3.7, y, y + 1.7, 3)
    o.vol(1, w - 1, d * .2, d - 1, 1.6, C["metalica"], (.45, .35, .3)); o.entrada = (w / 2, 4)


def concessionaria(o, k):
    w, d, r = o.w, o.d, o.r; m = o.m; y0 = 9; h = 6.2; o.chao(0, w, 0, d, "calcada", (.95, .95, .95)); m.caixa(0, w, y0, d - 1, -.5, h, C["predio_vidro"], (.75, .85, .88), "fed", .25); m.caixa(0, w, y0, d - 1, -.5, h, C["reboco"], (.9, .9, .9), "t"); m.caixa(-.4, w + .4, y0 - 1.6, d - .8, h, h + 1.1, C["pintado"], (.96, .97, .98), "ftedcb"); o.letreiro(w / 2 - 4.4, h + .02, 8.8, k, y0 - 1.6, .06, 1.06)
    for x in np.linspace(.8, w - .8, 4): m.tubo([(x, y0 - 1.2, 0), (x, y0 - 1.2, h)], .16, 8, C["pintado"], (.9, .9, .92))
    o.vol(0, w, y0, d - 1, h + 1, C["predio_vidro"], (.8, .88, .9)); o.bloco(0, w, y0, d - 1, h); o.entrada = (w / 2, 4.5)


def igreja(o):
    w, d, r = o.w, o.d, o.r; m = o.m; c = (.96, .95, .91); f = (.93, .74, .36); x0, x1 = w * .24, w * .76; h = 9.0; o.paredes(x0, x1, 2, d - 1, -.8, h, c, c, "reboco"); o.telhado2(x0, x1, 2.4, d - 1, h, 3.6, .3, c, "telha", "y"); xm = w / 2
    n = 12; t = np.linspace(0, 1, n); al = [(x0 + (x1 - x0) * a, h + 3.8 * np.sin(np.pi * a) ** .7 + .7 * np.sin(np.pi * a * 3) ** 2) for a in t]          # frontão recortado
    for (xa, za), (xb, zb) in zip(al, al[1:]): m.quad((xa, 1.9, h - .1), (xb, 1.9, h - .1), (xb, 1.9, zb), (xa, 1.9, za), C["reboco"], c, None, 0, .5); m.quad((xa, 1.8, za - .05), (xb, 1.8, zb - .05), (xb, 2.5, zb), (xa, 2.5, za), C["reboco"], f, None, 0, .5); m.quad((xb, 2.5, h), (xa, 2.5, h), (xa, 2.5, za), (xb, 2.5, zb), C["reboco"], c, None, 0, .5)
    for a, b in ((w * .06, x0), (x1, w * .94)):                                # duas torres sineiras com cúpula
        m.caixa(a, b, 1.6, 1.6 + (b - a), -.8, 14, C["reboco"], c, "fted", .5); o.vol(a, b, 1.6, 1.6 + b - a, 16, C["reboco"], c)
        for z in (4.6, h, 13.8): m.caixa(a - .14, b + .14, 1.46, 1.74 + (b - a), z, z + .28, C["reboco"], f, "ftedcb", .5)
        for z, hh in ((10, 2.6), (5.6, 2.0)): o.face((a + b) / 2 - .55, z, 1.1, hh, C["veneziana"], (.25, .34, .46), 1.6)
        q = np.linspace(0, 1, 7); m.tubo([((a + b) / 2, 1.6 + (b - a) / 2, 14 + 2.6 * u) for u in q], np.maximum((b - a) * .5 * np.sqrt(np.clip(1 - q ** 2, 0, 1)), .06), 10, C["azulejo"], (.75, .85, .95)); m.caixa((a + b) / 2 - .05, (a + b) / 2 + .05, 1.55 + (b - a) / 2, 1.65 + (b - a) / 2, 16.5, 17.8, C["pintado"], (.2, .2, .2), "fted")
    for x in (x0, x1): m.caixa(x - .25, x + .25, 1.75, 2, -.8, h, C["reboco"], f, "fed", .5)
    m.caixa(x0, x1, 1.8, 2, h - .3, h, C["reboco"], f, "fcb", .5); o.face(xm - 1.2, 0, 2.4, 4.0, C["porta"], (.20, .34, .28), 2); [o.face(xm + k * 2.6 - .5, 5.2, 1.0, 2.0, C["aluminio"], (.9, .85, .6), 2) for k in (-1, 0, 1)]
    for i in range(3): m.caixa(x0 - .5 + i * .3, x1 + .5 - i * .3, .5 + i * .4, 2, -.5 + 0, .15 * (i + 1), C["concreto"], (.85, .83, .78), "fedc")
    o.vol(x0, x1, 2, d - 1, h + 2, C["reboco"], c, C["telha"], TELHA); o.bloco(x0, x1, 2, d - 1, h); o.bloco(w * .06, w * .94, 1.6, 6, 14); m.caixa(xm - .06, xm + .06, 2.1, 2.2, h + 4, h + 5.6, C["pintado"], (.2, .2, .2), "fted"); m.caixa(xm - .45, xm + .45, 2.1, 2.2, h + 5, h + 5.12, C["pintado"], (.2, .2, .2), "ftcb")


def escola(o, k):
    w, d, r = o.w, o.d, o.r; m = o.m; c = (.95, .93, .86); f = (.12, .36, .62); o.muro(0, w * .4, 0, 2.2, c, "reboco"); o.muro(w * .4 + 4, w, 0, 2.2, c, "reboco"); o.face(w * .4, 0, 4, 2.2, C["portao"], f, .05, 0); o.letreiro(w * .4 - .6, 2.7, 5.2, k, .1, .1, 1.3); o.chao(0, w, 0, d, "concreto"); o.paredes(1, w - 1, 9, 18, -.6, 6.6, c, c, "reboco"); o.telhado2(1, w - 1, 9, 18, 6.6, 1.8, .8, c); n = int((w - 2) / 3.4)
    m.caixa(1, w - 1, 8.96, 9, -.5, 1.1, C["reboco"], f, "fc", .5)
    for a in range(2):
        for i in range(n): o.face(1.4 + i * (w - 2) / n, 1.2 + a * 3.3, 2.4, 1.3, C["aluminio"], (.92, .93, .94), 9, peit=True)
    o.vol(1, w - 1, 9, 18, 7.4, C["predio_a"], c, C["telha"], TELHA); o.bloco(1, w - 1, 9, 18, 7); o.bloco(0, w * .4, 0, .2, 2.2); o.bloco(w * .4 + 4, w, 0, .2, 2.2)


def hotel(o, n, k):
    """Hotel da orla: base larga com recepção de vidro, varanda em todo andar e o nome no alto."""
    w, d, r = o.w, o.d, o.r; m = o.m; c = o.cor([(.93, .93, .90), (.90, .84, .72), (.74, .86, .88), (.94, .80, .68)]); y0 = 7.5; y1 = min(d - 1.5, y0 + 16); q = (.18, .30, .38); o.chao(0, w, 0, d, "calcada")
    m.caixa(1, w - 1, y0 - 2, y1, -.6, 4.4, C["reboco"], (.95, .94, .91), "ted", .5); m.caixa(1, w - 1, y0 - 2, y0 - 1.98, -.6, 4.4, C["predio_vidro"], (.75, .85, .88), "f", .3); m.caixa(.4, w - .4, y0 - 5.5, y1, 4.4, 4.8, C["pintado"], (.96, .96, .95), "ftedcb"); [m.tubo([(x, y0 - 5.0, 0), (x, y0 - 5.0, 4.4)], .18, 8, C["pintado"], (.94, .94, .94)) for x in np.linspace(1.4, w - 1.4, 4)]
    x0, x1 = 2.5, w - 2.5; z = torre(o, x0, x1, y0, y1, 4.8, n, "predio_b", c, False); k_ = max(round((x1 - x0) / 3.3), 1); lw = (x1 - x0) / k_
    for a in range(n):
        zz = 4.8 + a * 3.0; m.caixa(x0, x1, y0 - 1.5, y0, zz - .14, zz + .04, C["concreto"], (.95, .95, .93), "fedcb"); m.caixa(x0 + .05, x1 - .05, y0 - 1.46, y0 - 1.42, zz + .04, zz + 1.0, C["predio_vidro"], (.75, .92, .95), "ft", .3); o.lo.caixa(x0, x1, y0 - 1.5, y0, zz - .14, zz + .9, C["pintado"], (.84, .90, .91), "fed")
        for i in range(0, k_ + 1, 2): m.caixa(x0 + i * lw - .07, x0 + i * lw + .07, y0 - 1.5, y0, zz, zz + 2.9, C["reboco"], c, "fed")
    h = 1.6; o.letreiro(w / 2 - 2 * h, z + .2, 4 * h, k, y0 - .1, .2, h); o.letreiro(w / 2 - 2.4, 4.75, 4.8, k, y0 - 5.45, .1, 1.1); o.lo.caixa(1, w - 1, y0 - 2, y1, -.5, 4.6, C["reboco"], (.92, .92, .9)); o.bloco(1, w - 1, y0 - 2, y1, 60)
    for x in (1.0, w - 1.0): o.pe.append(("coqueiro", x, 2.2, 0, r.random() * 6, 1.0))


def restaurante(o, k):
    """Restaurante de beira de praia: varanda de madeira coberta de telha, mesas e salão atrás."""
    w, d, r = o.w, o.d, o.r; m = o.m; c = o.cor([(.95, .90, .78), (.36, .62, .68), (.93, .62, .40), (.92, .92, .88)]); y0 = 7.0; y1 = d - 1.0; o.chao(0, w, 0, d, "madeira", (.82, .66, .48)); o.paredes(.4, w - .4, y0, y1, -.6, 3.6, c, c, "reboco"); o.telhado2(.4, w - .4, y0, y1, 3.6, 1.8, .6, c); q = max(int(w / 3.2), 2)
    for i in range(q): o.face(.8 + i * (w - 1.6) / q, 0, (w - 1.6) / q - .4, 2.6, C["vitrine"], (1, 1, 1), y0)
    m.quad((0, 1.2, 2.75), (w, 1.2, 2.75), (w, y0 + .1, 3.7), (0, y0 + .1, 3.7), C["telha"], TELHA, None, 0, .5); m.quad((0, y0, 3.62), (w, y0, 3.62), (w, 1.2, 2.67), (0, 1.2, 2.67), C["madeira"], (.62, .45, .3), None, 0, .5)
    for x in np.linspace(.3, w - .3, q + 1): m.caixa(x - .09, x + .09, 1.3, 1.48, 0, 2.8, C["madeira"], (.55, .38, .24), "fted")
    for i in range(q):
        for y in (2.8, 5.0): x = (i + .5) * w / q; m.tubo([(x, y, 0), (x, y, .72)], .05, 5, C["pintado"], (.3, .3, .3)); m.tubo([(x, y, .70), (x, y, .76)], np.array([.48, .48]), 10, C["madeira"], (.7, .5, .32), 1, True); [m.caixa(x + a - .2, x + a + .2, y - .2, y + .2, 0, .45, C["pintado"], (.93, .93, .9), "ftedc") for a in (-.85, .85)]
    o.letreiro(w / 2 - 2.6, 3.0, 5.2, k, 1.2, .1, 1.25); o.vol(.4, w - .4, 1.2, y1, 4.2, C["reboco"], c, C["telha"], TELHA); o.bloco(.4, w - .4, y0, y1, 4.5); o.bloco(0, w, 1.2, 1.5, 2.8)
    o.luz = [(w / 2, 4.0, 2.7)]


def chale(o):
    """Chalé de serra: telhado que desce quase até o chão, madeira aparente, varanda no alto e chaminé."""
    w, d, r = o.w, o.d, o.r; m = o.m; c = o.cor([(.95, .93, .87), (.90, .80, .62), (.80, .62, .46), (.72, .80, .74)]); md = o.cor([(.36, .22, .14), (.46, .30, .18), (.25, .20, .17)]); y0 = 5.0; y1 = min(d - 1.5, y0 + 9.5); x0, x1 = 1.1, w - 1.1; xm = w / 2; h = 2.7; alt = (x1 - x0) * .62
    o.chao(xm - 1.2, xm + 1.2, 0, y0, "laje", (.8, .78, .74)); o.paredes(x0, x1, y0, y1, -.8, h, c, c, "reboco"); m.caixa(x0 - .03, x1 + .03, y0 - .04, y1 + .04, -.8, .75, C["rocha"], (.80, .76, .70), "fted", .5); o.telhado2(x0, x1, y0 - .9, y1 + .3, h, alt, .75, md, "telha", "y"); m.tris([(x0, y0, h), (x1, y0, h), (xm, y0, h + alt)], [(0, 1, 2)], [(x0 * .5, 0), (x1 * .5, 0), (xm * .5, -alt * .5)], None, C["madeira"], md)
    for s in (-1, 1): m.quad(*((lambda q: q if s < 0 else q[::-1])([(xm + s * ((x1 - x0) / 2 + .75), y0 - 1.72, h - .93), (xm, y0 - 1.72, h + alt - .03), (xm, y0 - 1.72, h + alt + .28), (xm + s * ((x1 - x0) / 2 + .75), y0 - 1.72, h - .62)][::-1])), C["madeira"], tuple(v * .8 for v in md))
    m.caixa(x0 + .6, x1 - .6, y0 - 1.3, y0, h - .02, h + .14, C["madeira"], md, "fedcb"); [m.caixa(x - .05, x + .05, y0 - 1.28, y0 - 1.18, h + .1, h + 1.05, C["madeira"], md, "fted") for x in np.arange(x0 + .7, x1 - .6, .42)]; m.caixa(x0 + .6, x1 - .6, y0 - 1.32, y0 - 1.16, h + 1.0, h + 1.1, C["madeira"], md, "ftedcb")
    [m.caixa(x - .08, x + .08, y0 - 1.25, y0 - 1.09, 0, h, C["madeira"], md, "fted") for x in (x0 + .7, x1 - .7)]; o.face(xm - .5, 0, 1.0, 2.15, C["porta"], md, y0); [o.face(x - .6, .95, 1.2, 1.15, C["aluminio"], (.62, .44, .30), y0) for x in (x0 + 1.25, x1 - 1.25)]; o.face(xm - .8, h + .15, 1.6, 1.95, C["aluminio"], (.62, .44, .30), y0)
    cx = xm + (x1 - x0) * .24; m.caixa(cx - .35, cx + .35, y1 - 3, y1 - 2.3, h, h + alt + .5, C["tijolo"], (.85, .75, .7), "ftedc"); L_ = o.lo; k = alt / ((x1 - x0) / 2); q = h - .75 * k; L_.caixa(x0, x1, y0, y1, -.5, h, C["reboco"], c, "fted"); L_.quad((x0 - .75, y1, q), (x0 - .75, y0 - 1.6, q), (xm, y0 - 1.6, h + alt), (xm, y1, h + alt), C["telha"], TELHA); L_.quad((x1 + .75, y0 - 1.6, q), (x1 + .75, y1, q), (xm, y1, h + alt), (xm, y0 - 1.6, h + alt), C["telha"], TELHA); L_.tris([(x0, y0, h), (x1, y0, h), (xm, y0, h + alt)], [(0, 1, 2)], [(0, 0), (1, 0), (.5, 1)], None, C["madeira"], md)
    o.bloco(x0, x1, y0, y1, h + alt); [o.pe.append(("arbusto", x, y0 - 2.2, 0, r.random() * 6, .55)) for x in (x0 + .6, x1 - .6)]
    if r.random() < .5: o.pe.append(("pinheiro", (1.4, w - 1.4)[int(r.random() * 2)], 1.8, 0, r.random() * 6, .6 + .3 * r.random()))
    if d - y1 > 2 and r.random() < .5: o.pe.append(("pinheiro", w / 2, d - .8, 0, r.random() * 6, .8 + .3 * r.random()))


def pousada(o, k):
    """Pousada de dois pavimentos com varanda corrida, telha de barro e jardim na frente."""
    w, d, r = o.w, o.d, o.r; m = o.m; c = o.cor(CASA); f = (.96, .95, .91); y0 = 5.5; y1 = d - 1.2; h = 3.0; o.muro(0, w * .5 - 2, 0, 1.1, f, "reboco"); o.muro(w * .5 + 2, w, 0, 1.1, f, "reboco"); o.chao(0, w, 0, y0, "laje"); o.paredes(.5, w - .5, y0, y1, -.6, 2 * h, c, c, "reboco"); o.telhado2(.5, w - .5, y0 - 1.6, y1, 2 * h, 1.9, .5, c); m.caixa(.4, w - .4, y0 - 1.6, y0, h - .12, h + .05, C["madeira"], (.7, .52, .36), "fedcb"); m.caixa(.45, w - .45, y0 - 1.55, y0 - 1.48, h, h + 1.0, C["cobogo"], (.95, .95, .92), "ft"); q = max(int(w / 3.0), 2)
    for i in range(q):
        x = .5 + (w - 1) * (i + .5) / q; m.caixa(x - (w - 1) / q / 2, x - (w - 1) / q / 2 + .16, y0 - 1.6, y0 - 1.44, 0, 2 * h, C["madeira"], (.6, .42, .28), "fted")
        for a in range(2): o.face(x - .5, a * h + .06, 1.0, 2.15, C["porta"] if (i + a) % 2 else C["veneziana"], o.cor(MADEIRA), y0)
    o.letreiro(w / 2 - 1.9, 1.5, 3.8, k, .1, .1, .95); [m.caixa(w / 2 + s * 1.9 - .06, w / 2 + s * 1.9 + .06, .02, .14, 0, 2.5, C["madeira"], (.5, .36, .24), "fted") for s in (-1, 1)]; o.vol(.5, w - .5, y0 - 1.5, y1, 2 * h + .8, C["reboco"], c, C["telha"], TELHA); o.bloco(.5, w - .5, y0 - 1.6, y1, 7); o.bloco(0, w * .5 - 2, 0, .2, 1.2); o.bloco(w * .5 + 2, w, 0, .2, 1.2)
    for x in (w * .15, w * .85): o.pe.append((["coqueiro", "flamboyant", "arbusto"][int(r.random() * 3)], x, 2.4, 0, r.random() * 6, .7))


def mirante(o, k):
    """Recuo asfaltado na beira do vale: vagas, guarda-corpo de madeira, bancos, luneta e placa."""
    w, d, r = o.w, o.d, o.r; m = o.m; o.chao(0, w, 0, d - 3, "concreto", (.46, .46, .47)); o.chao(0, w, d - 3, d, "calcada", (.95, .92, .85), .06)
    for i in range(9): x = 10 + i * 3.1; m.quad((x, d - 8.4, .13), (x + .12, d - 8.4, .13), (x + .12, d - 3.4, .13), (x, d - 3.4, .13), C["pintado"], (.9, .9, .88))
    for x in np.arange(.3, w, 2.4): m.caixa(x - .09, x + .09, d - .35, d - .17, -1, 1.12, C["madeira"], (.58, .40, .26), "ftedc")
    for z in (.5, .98): m.caixa(.2, w - .2, d - .32, d - .22, z, z + .13, C["madeira"], (.66, .47, .30), "ftedcb")
    o.bloco(0, w, d - .5, d, 1.15); [o.pe.append(("banco", x, d - 1.6, .17, np.pi, 1.0)) for x in (w * .3, w * .7)]
    m.tubo([(w / 2, d - 1.3, 0), (w / 2, d - 1.3, 1.15)], .07, 8, C["pintado"], (.12, .28, .42)); m.tubo([(w / 2, d - 1.65, 1.28), (w / 2, d - .95, 1.34)], .11, 8, C["pintado"], (.14, .32, .48), 1, True); o.letreiro(3.2, 1.7, 4.8, k, d - 3.4, .12, 1.2); [m.caixa(x - .08, x + .08, d - 3.36, d - 3.2, 0, 2.9, C["madeira"], (.5, .34, .22), "fted") for x in (3.5, 7.7)]; o.bloco(3.3, 7.9, d - 3.5, d - 3.2, 3)
    for x in (1.6, w - 1.6): o.pe.append(("arbusto", x, d - 1.4, 0, r.random() * 6, .8))
    o.entrada = (w / 2, d * .5); o.luz = [(w * .3, d - 2, 4.2), (w * .7, d - 2, 4.2)]; [m.tubo([(w * a, d - 2, 0), (w * a, d - 2, 4.3)], .05, 6, C["galvanizado"], (.5, .5, .5)) for a in (.3, .7)]


def patio_encontro(o, k):
    """Pátio dos encontros de carro: asfalto liso, vagas em espinha, palco pequeno, varal de luzes e trailer de lanche."""
    w, d, r = o.w, o.d, o.r; m = o.m; o.chao(0, w, 0, d, "concreto", (.40, .40, .41))
    for i in range(15):
        x = 4 + i * 3.4
        for y in (d - 7, d - 19): m.quad((x, y, .13), (x + .12, y, .13), (x + 1.62, y + 5, .13), (x + 1.5, y + 5, .13), C["pintado"], (.92, .78, .12))
    for x in np.arange(4, w, 13.0):
        for y in (d - 13.5, d - .8): m.tubo([(x, y, 0), (x, y, 5.2)], .07, 6, C["galvanizado"], (.45, .46, .48)); o.bloco(x - .12, x + .12, y - .12, y + .12, 5); o.luz = (getattr(o, "luz", None) or []) + [(x, y, 5.0)]
        if x + 13 < w: [m.caixa(x + a * 13 / 8 - .06, x + a * 13 / 8 + .06, d - 13.56, d - 13.44, 4.75 - .5 * np.sin(np.pi * a / 8), 4.9 - .5 * np.sin(np.pi * a / 8), C["pintado"], (1, .8, .45), "ftedcb", 1, -1.0) for a in range(1, 8)]
    m.caixa(2, 8, 5, 7.6, .4, 2.9, C["pintado"], (.86, .22, .12), "ftedcb"); m.quad((2.6, 4.97, 1.3), (6.6, 4.97, 1.3), (6.6, 4.97, 2.4), (2.6, 4.97, 2.4), C["vitrine"], (1, 1, 1), ((0, 1), (1, 1), (1, 0), (0, 0))); m.quad((2.4, 3.4, 2.5), (6.8, 3.4, 2.5), (6.8, 5, 2.85), (2.4, 5, 2.85), C["ondulada"], (.95, .75, .2)); o.bloco(2, 8, 5, 7.6, 3); [m.tubo([(x, 5.1, .35), (x, 5.35, .35)], .34, 10, C["pintado"], (.05, .05, .05), 1, True) for x in (3.4, 6.6)]
    o.letreiro(w - 12, 3.6, 8.4, k, 1.2, .14, 2.1); [m.caixa(x - .1, x + .1, 1.24, 1.44, 0, 5.6, C["galvanizado"], (.5, .5, .52), "fted") for x in (w - 11.6, w - 4)]; o.bloco(w - 12, w - 3.6, 1.0, 1.5, 6); o.entrada = (w / 2, d * .45)


def fazenda(o, k):
    """Sede de sítio: casa de alpendre, curral, galpão e caixa d'água, com porteira na estrada."""
    w, d, r = o.w, o.d, o.r; m = o.m; c = o.cor([(.95, .94, .90), (.93, .82, .58), (.72, .84, .86), (.92, .70, .56)]); hx = 5 + r.random() * 4; y0, y1 = 16, 26; o.chao(w / 2 - 3, w / 2 + 3, 0, 14, "terra", (1, 1, 1)); o.chao(hx - 2, w - 3, 11, 15.5, "terra", (1, 1, 1))
    o.paredes(hx, hx + 13, y0, y1, -.8, 3.1, c, c, "reboco"); o.telhado2(hx - 1.6, hx + 14.6, y0 - 2.6, y1 + .4, 3.0, 2.7, .3, c); m.caixa(hx, hx + 13, y0 - .03, y0, -.6, .8, C["reboco"], tuple(v * .55 for v in c), "f", .5)
    for x in np.linspace(hx - 1.2, hx + 14.2, 6): m.caixa(x - .1, x + .1, y0 - 2.4, y0 - 2.2, -.2, 3.0, C["madeira"], (.55, .40, .27), "fted")
    md = o.cor(MADEIRA); [o.face(hx + 1.1 + i * 3.1, .9 if i != 1 else 0, 1.2, 1.2 if i != 1 else 2.15, C["veneziana"] if i != 1 else C["porta"], md, y0) for i in range(4)]; o.vol(hx - 1, hx + 14, y0 - 2, y1, 4.2, C["reboco"], c, C["telha"], TELHA); o.bloco(hx, hx + 13, y0, y1, 5)
    gx = min(hx + 19, w - 13); m.caixa(gx, gx + 11, 24, 35, -.5, 3.8, C["madeira"], (.52, .38, .27), "fted", .5); o.telhado2(gx, gx + 11, 24, 35, 3.8, 2.0, .5, (.6, .45, .32), "ondulada"); o.vol(gx, gx + 11, 24, 35, 4.8, C["madeira"], (.5, .37, .27), C["ondulada"], (.75, .74, .72)); o.bloco(gx, gx + 11, 24, 35, 5); o.face(gx + 3.5, 0, 4, 3.2, C["portao"], (.4, .28, .2), 24)
    o.caixa_dagua(hx + 16, 21, 2.4); [m.caixa(hx + 16 + a - .1, hx + 16 + a + .1, 21 + b - .1, 21 + b + .1, 0, 2.5, C["madeira"], (.5, .37, .26), "fted") for a in (-.5, .5) for b in (-.5, .5)]
    for a, b in ((0, w / 2 - 2.4), (w / 2 + 2.4, w)):                          # cerca da frente e mourões da porteira
        for x in np.arange(a + .1, b, 2.2): m.caixa(x - .07, x + .07, .5, .64, -.6, 1.25, C["madeira"], (.5, .38, .28), "ftedc")
        for z in (.45, .8, 1.12): m.caixa(a, b, .55, .59, z, z + .05, C["madeira"], (.62, .5, .38), "ftcb")
        o.bloco(a, b, .4, .7, 1.2)
    for x in (w / 2 - 2.5, w / 2 + 2.5): m.caixa(x - .16, x + .16, .4, .72, -.6, 3.5, C["madeira"], (.45, .32, .22), "ftedc")
    m.caixa(w / 2 - 2.9, w / 2 + 2.9, .46, .66, 3.2, 3.45, C["madeira"], (.45, .32, .22), "ftedcb"); [o.pe.append((["mangueira", "coqueiro", "oiti", "algaroba"][int(r.random() * 4)], x, y, 0, r.random() * 6, .8 + .5 * r.random())) for x, y in ((3, 10), (w - 4, 12), (hx + 3, 32), (w - 6, 21))]


def sitio(o, k=None):
    """Casa de sítio: porta e janela, puxada de telha atrás, cisterna branca de placa, terreiro de barro, galinheiro e varal."""
    w, d, r = o.w, o.d, o.r; m = o.m; c = o.cor([(.94, .92, .86), (.90, .74, .50), (.66, .82, .86), (.88, .62, .54), (.74, .84, .62)]); hx = 4 + r.random() * max(w - 20, 1); y0, y1 = 13, 20; x1 = hx + 8.5; o.chao(hx - 3, x1 + 5, 4, 13, "terra", (1, 1, 1)); o.chao(w / 2 - 1.6, w / 2 + 1.6, 0, 4, "terra", (1, 1, 1))
    o.paredes(hx, x1, y0, y1, -.8, 2.9, c, (.86, .82, .74), "reboco"); o.telhado2(hx, x1, y0, y1, 2.9, 1.7, .5, c); m.caixa(hx, x1, y0 - .03, y0, -.6, .7, C["reboco"], tuple(v * .5 for v in c), "f", .5); md = o.cor(MADEIRA); o.face(hx + 3.7, 0, 1.0, 2.1, C["porta"], md, y0); [o.face(hx + e, .95, 1.1, 1.1, C["veneziana"], md, y0) for e in (1.2, 6.1)]
    for x in np.linspace(hx + .1, x1 - .1, 4): m.caixa(x - .08, x + .08, y0 - 2.1, y0 - 1.94, -.2, 2.4, C["madeira"], (.52, .38, .26), "fted")
    m.quad((hx - .3, y0 - 2.4, 2.35), (x1 + .3, y0 - 2.4, 2.35), (x1 + .3, y0, 2.95), (hx - .3, y0, 2.95), C["telha"], TELHA, None, 0, .5); m.quad((hx - .3, y0, 2.9), (x1 + .3, y0, 2.9), (x1 + .3, y0 - 2.4, 2.3), (hx - .3, y0 - 2.4, 2.3), C["madeira"], (.5, .38, .27), None, 0, .5); o.luz = getattr(o, "luz", []) + [(hx + 4.2, y0 - .4, 2.5)]
    cx, cy = (x1 + 3.4, y1 - 1); t = np.array([0, .9, 1.3, 1.55]); m.tubo([(cx, cy, z) for z in (-.3, 1.5, 1.62, 2.05)], np.array([1.75, 1.75, 1.6, .15]), 16, C["reboco"], (.95, .95, .93), .5); o.bloco(cx - 1.6, cx + 1.6, cy - 1.6, cy + 1.6, 2)
    o.vol(hx, x1, y0, y1, 3.9, C["reboco"], c, C["telha"], TELHA); o.bloco(hx, x1, y0, y1, 4)
    for a, b in ((0, w / 2 - 2), (w / 2 + 2, w)):
        for x in np.arange(a + .1, b, 1.1): m.caixa(x - .04, x + .04, .5, .58, -.5, 1.05 + .2 * r.random(), C["madeira"], (.50, .40, .31), "ftedc")
        for z in (.35, .85): m.caixa(a, b, .52, .56, z, z + .04, C["madeira"], (.58, .47, .36), "ftc")
        o.bloco(a, b, .4, .7, 1.1)
    for x in (hx - 2.2, x1 + 1.2): m.caixa(x - .05, x + .05, 25, 25.1, -.3, 1.9, C["madeira"], (.5, .38, .28), "ftedc")
    o.pe += [("mangueira", w - 4, 7, 0, r.random() * 6, .8 + .3 * r.random()), ("bananeira", 2.5, y1 + 4, 0, r.random() * 6, 1.0), ("bananeira", 4.6, y1 + 6, 0, r.random() * 6, .85), ("bananeira", 3.0, y1 + 8, 0, 1, 1.1), (("coqueiro", "juazeiro", "oiti")[int(r.random() * 3)], w - 5, d - 5, 0, r.random() * 6, .9)]


def terreno_baldio(o):
    w, d, r = o.w, o.d, o.r; o.muro(0, w, 0, 1.8, (.85, .82, .76), "chapisco" if r.random() < .5 else "tijolo"); o.bloco(0, w, 0, .2, 1.8)
    for i in range(3): o.pe.append((["arbusto", "capim", "mangueira"][i], w * (.2 + .6 * r.random()), d * (.2 + .6 * r.random()), 0, r.random() * 6, .8 + .4 * r.random()))


ABERTOS = ("oficina", "posto", "concessionaria", "lava_jato", "garagem", "usados", "estetica", "preparadora", "rodas_pneus", "autodromo", "mirante", "encontro", "pedagio")
I_ = lambda *t: [indice(x) for x in t]
COMERCIO = {"serrano": I_("CAFÉ DA SERRA", "CHOCOLATES", "PADARIA", "MERCEARIA", "TECIDOS", "FARMÁCIA", "ÓTICA", "PIZZARIA"), "interior": I_("MERCEARIA", "BODEGA", "ARMAZÉM", "PADARIA", "FARMÁCIA", "BAR DO", "AÇOUGUE", "TECIDOS", "MERCADINHO", "SORVETERIA", "CASA DAS", "FERRAGENS"), "litoral": I_("SURF", "SORVETERIA", "PEIXARIA", "BAR DO", "LANCHONETE", "FARMÁCIA", "LOJA DA MODA", "ÓTICA", "PADARIA", "MERCADINHO"), "motores": I_("AUTOPE", "AUTO EL", "RODAS", "FERRAGENS", "LANCHONETE", "BAR DO", "PADARIA", "CASA DAS", "BANCO", "CELULAR", "FARMÁCIA")}
HOTEL = I_("HOTEL CORAL", "GRANDE HOTEL", "POUSADA MAR", "POUSADA JAN"); REST = I_("MARÉ ALTA", "PEIXARIA", "LANCHONETE", "SORVETERIA", "CHURRASCARIA"); AUTO = I_("AUTOPE", "FUNILARIA", "RETÍFICA", "AUTO CENTER", "GALPÃO 7", "NORDESTE", "DEPÓSITO", "AUTO EL")


def especiais():
    """Estabelecimentos que toda cidade principal tem. A oficina do jogador vem primeiro."""
    I = indice
    return [dict(id="oficina", f="galpao", k=I("PROJETINHO"), w=20, d=26, tipo="oficina", kw=dict(frente=9.0, cor=(.13, .16, .17), h=7.0)), dict(id="posto_1", f="posto", k=I("POSTO AURORA"), w=30, d=27, tipo="posto"), dict(id="pneus", f="galpao", k=I("AUTO CENTER"), w=18, d=22, tipo="rodas_pneus", kw=dict(frente=7.0, cor=(.95, .78, .1))),
            dict(id="concessionaria", f="concessionaria", k=I("CONCESS"), w=30, d=26, tipo="concessionaria"), dict(id="mercado", f="galpao", k=I("SUPERMERCADO"), w=34, d=32, tipo="mercado", kw=dict(frente=11.0, cor=(.93, .92, .9), vidro=True)), dict(id="preparadora", f="galpao", k=I("NORDESTE"), w=17, d=22, tipo="preparadora", kw=dict(frente=6.5, cor=(.2, .2, .22))),
            dict(id="usados", f="concessionaria", k=I("GARAGEM DO"), w=26, d=22, tipo="usados"), dict(id="funilaria", f="galpao", k=I("FUNILARIA"), w=16, d=22, tipo="funilaria", kw=dict(frente=6.0, cor=(.72, .2, .16))), dict(id="posto_2", f="posto", k=I("POSTO AURORA"), w=30, d=27, tipo="posto"), dict(id="retifica", f="galpao", k=I("RETÍFICA"), w=18, d=22, tipo="retifica", kw=dict(frente=6.0)),
            dict(id="estetica", f="galpao", k=I("BRILHO"), w=15, d=20, tipo="estetica", kw=dict(frente=6.0, cor=(.12, .2, .32), vidro=True)), dict(id="escola", f="escola", k=I("ESCOLA"), w=34, d=24, tipo="escola"), dict(id="ferro_velho", f="ferro_velho", k=I("FERRO"), w=28, d=28, tipo="ferro_velho"), dict(id="rodas", f="loja", k=I("RODAS"), w=14, d=16, tipo="rodas_pneus", kw=dict(alto=0)),
            dict(id="estacionamento", f="galpao", k=I("ESTACION"), w=16, d=24, tipo="garagem", kw=dict(frente=5.0))]


CID = {}                                                                 # cidade que está sendo construída
ARVORES = {"serrano": ["pinheiro", "pinheiro", "ipe", "pinheiro", "oiti"], "capital": ["mangueira", "ipe", "oiti", "oiti", "flamboyant"], "interior": ["oiti", "oiti", "algaroba", "ipe", "algaroba"], "litoral": ["coqueiro", "coqueiro", "coqueiro", "oiti", "flamboyant"], "motores": ["oiti", "oiti", "ipe", "mangueira", "oiti"]}


def zona(cid, p, centro, rua):
    if "zona" in rua: return rua["zona"]
    if rua["tipo"] in ("avenida", "avenida_simples"): return "avenida_centro" if np.linalg.norm(p - centro) < cid.get("nucleo", 620) else ("orla" if rua["nome"].endswith("Beira-Rio") else "avenida")
    b = min(cid["bairros"], key=lambda b: np.linalg.norm(p - b["ponto"])) if "zona" not in rua else rua; return b["zona"]


def escolhe(z, rua, resta, r, esp, p, usados, centro):
    q = r.random(); com = 12 + int(r.random() * 32)
    if com in (32, 34): com = 17
    grande = rua["tipo"] in ("avenida", "avenida_simples", "coletora")
    if esp and grande and resta > esp[0]["w"] and all(np.linalg.norm(p - u) > CID.get("vao", 105 if "lugares" not in CID else 62) for u in usados) and (len(usados) > 0 or np.linalg.norm(p - centro) < 900): e = esp.pop(0); usados.append(p.copy()); return dict(e, esp=True)
    if z == "centro": t = [("loja", .46), ("predio_centro", .24 if np.linalg.norm(p - centro) < 480 else .05), ("casa_platibanda", .24), ("sobrado", 1)]
    elif z == "avenida_centro": t = [("predio_centro", .55), ("loja", .35), ("casa_platibanda", .10)]
    elif z == "orla": t = [("predio", .62), ("casa_muro", .22), ("predio_centro", .16)]
    elif z == "avenida": t = [("loja", .46), ("galpao", .16), ("predio_centro", .14), ("casa_muro", .14), ("predio", .10)]
    elif z == "interior_centro": t = [("casa_platibanda", .50), ("loja", .42), ("sobrado", .06), ("terreno_baldio", .02)]
    elif z == "interior": t = [("casa_platibanda", .70), ("casa_muro", .10), ("loja", .06), ("sobrado", .05), ("terreno_baldio", .09)]
    elif z == "serra_centro": t = [("chale", .40), ("loja", .32), ("pousada", .18), ("casa_platibanda", .10)]
    elif z == "serra": t = [("chale", .66), ("casa_muro", .14), ("pousada", .10), ("terreno_baldio", .10)]
    elif z == "motores": t = [("galpao", .40), ("loja", .26), ("sobrado", .14), ("casa_platibanda", .12), ("terreno_baldio", .08)]
    elif z == "orla_mar": t = [("hotel", .34), ("predio", .26), ("restaurante", .22), ("casa_muro", .10), ("loja", .08)]
    elif z == "litoral": t = [("casa_muro", .30), ("casa_platibanda", .24), ("pousada", .16), ("sobrado", .16), ("loja", .10), ("terreno_baldio", .04)]
    elif z == "misto": t = [("casa_platibanda", .30), ("sobrado", .24), ("loja", .16), ("galpao", .12), ("casa_muro", .14), ("terreno_baldio", .04)]
    elif z == "popular": t = [("casa_platibanda", .42), ("sobrado", .40), ("loja", .08), ("casa_muro", .06), ("terreno_baldio", .04)]
    else: t = [("casa_muro", .64), ("sobrado", .16), ("casa_platibanda", .10), ("predio", .02), ("loja", .05), ("terreno_baldio", .03)]
    for f, k in t:
        q -= k
        if q <= 0: break
    u = r.random(); w, d = {"loja": (6 + 6 * u, 16), "predio_centro": (11 + 7 * u, 22), "casa_platibanda": (5.2 + 2.6 * u, 17), "sobrado": (5.5 + 2.5 * u, 15), "predio": (22 + 6 * u, 27), "casa_muro": (8 + 4 * u, 19), "galpao": (14 + 8 * u, 24), "terreno_baldio": (9 + 4 * u, 18), "hotel": (24 + 10 * u, 27), "restaurante": (13 + 6 * u, 19), "pousada": (14 + 5 * u, 20), "chale": (9 + 4 * u, 18)}[f]
    kw = {}
    an = CID.get("andares", 1.0); per = CID.get("perfil", "capital"); com = COMERCIO[per][int(r.random() * len(COMERCIO[per]))] if per in COMERCIO else com
    if f == "predio": kw = dict(n=int(((9 if z in ("orla", "orla_mar") else 5) + 10 * r.random()) * max(an, .5)))
    if f == "hotel": kw = dict(n=int(5 + 9 * r.random()), k=HOTEL[int(r.random() * len(HOTEL))])
    if f == "restaurante": kw = dict(k=REST[int(r.random() * len(REST))])
    if f == "pousada": kw = dict(k=HOTEL[2 + int(r.random() * 2)])
    if f == "galpao" and per == "motores": kw = dict(k=AUTO[int(r.random() * len(AUTO))])
    if f == "predio_centro": kw = dict(n=int(2 + (10 if np.linalg.norm(p - centro) < 480 else 4) * r.random() ** 1.5 * an), k=com)
    if f == "loja": kw = dict(k=com)
    return dict(f=f, w=w, d=d, kw=kw)


def ergue(T, S, dados, esc, orig, d, w, prof, r, z):
    f = esc["f"]
    if f in ("predio", "hotel", "restaurante", "pousada", "posto", "concessionaria", "escola", "ferro_velho", "galpao") and (prof < esc["d"] * .7 or w < esc["w"] * .8): esc = dict(f="loja", kw=dict(k=17 if CID.get("perfil", "capital") not in COMERCIO else COMERCIO[CID["perfil"]][0]), d=prof)if not esc.get("esp") else esc; f = esc["f"]
    if esc.get("esp") and prof < esc["d"] * .7: dados["sem_lugar"].append(esc["id"])
    o = Obra(w, prof, r); kw = dict(esc.get("kw", {}))
    if "k" in esc and "k" in globals()[f].__code__.co_varnames[:globals()[f].__code__.co_argcount]: kw["k"] = esc["k"]
    globals()[f](o, **kw); poe(T, S, dados, o, orig, d, esc)


def poe(T, S, dados, o, orig, d, esc=None):
    n = np.array([-d[1], d[0]]); W = lambda x, y: orig + d * x + n * y; c = W(o.w / 2, o.d / 2); ca = np.array([W(0, 0), W(o.w, 0), W(o.w, o.d), W(0, o.d)]); z0 = float(T.z1(*W(o.w / 2, 0))) + .15; xf = (*orig, z0, d[0], d[1]); an = np.arctan2(d[1], d[0])
    S.malha("cidade", junta(o.m, xf), c); S.malha("longe", junta(o.lo, xf), c)
    for x, y, u, v, topo in o.ob: S.obstaculo(*W(x, y), u, v, an, z0 + topo)
    for t, x, y, z, a, e in o.pe:
        q = W(x, y); chao = z == 0; S.instancia(t, *q, T.z1(*q) if chao else z0 + z, a + an, e)
        if t in ("coqueiro", "mangueira", "oiti"): S.obstaculo(*q, .2, 0, 0, z0 + 5)
    for x, y, z in getattr(o, "luz", []): S.lampada(*W(x, y), z0 + z, 2)
    for x0, x1, y0, y1, nx, ny, cam, cor, z in o.patio or []:                       # piso do lote acompanha o terreno
        m = Malha(); gx, gy = np.linspace(x0, x1, nx + 1), np.linspace(y0, y1, ny + 1); P = np.array([[np.r_[W(x, y), 0] for x in gx] for y in gy]); P[..., 2] = T.z(P[..., 0].ravel(), P[..., 1].ravel()).reshape(P.shape[:2]) + .10 + z
        P[0, :, 2] += .05
        for j in range(ny):
            for i in range(nx): m.quad(*(tuple(q) for q in (P[j, i], P[j, i + 1], P[j + 1, i + 1], P[j + 1, i])), cam, cor, tuple((gx[a] * .5, gy[b] * .5) for a, b in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))))
        b = list(P[0]) + list(P[1:, -1]) + list(P[-1, ::-1][1:]) + list(P[1:-1, 0][::-1])                      # borda do piso desce até o chão
        for e0, e1 in zip(b, b[1:] + b[:1]): m.quad((e0[0], e0[1], e0[2] - .7), (e1[0], e1[1], e1[2] - .7), tuple(e1), tuple(e0), C["concreto"], (.78, .77, .73), None, 0, .5)
        S.malha("cidade", m.arrays(), c); T.pol2.append((np.array([W(x0, y0), W(x1, y0), W(x1, y1), W(x0, y1)]), 4 if cam == C["terra"] else 7))
    if esc and esc.get("esp"):
        e = W(*(o.entrada or (o.w / 2, 3))); dados["lugares"].append(dict(id=esc["id"], tipo=esc["tipo"], nome=LETREIROS[esc["k"]][0], x=round(float(e[0]), 2), y=round(float(e[1]), 2), z=round(float(T.z1(*e)), 2), ang=round(float(np.arctan2(-n[1], -n[0])), 4), w=round(float(o.w), 1), aberto=esc["tipo"] in ABERTOS, sai=[round(float(v), 2) for v in W(*(o.saida or (o.w / 2, -6)))], larg=round(float(o.w), 1), fundo=round(float(o.d), 1), cidade=CID.get("id", "")))


def praca(T, S, dados, I, matriz, r):
    """Praça com piso, canteiros, bancos, coreto e, na principal, a igreja matriz."""
    c = I.mean(0)
    if not dentro(I, c + 11 * np.stack([np.cos(np.arange(8) * np.pi / 4), np.sin(np.arange(8) * np.pi / 4)], 1)).all():      # quadra torta: usa o ponto mais longe das ruas
        g = np.stack(np.meshgrid(*[np.arange(I[:, k].min(), I[:, k].max(), 3.0) for k in (0, 1)]), -1).reshape(-1, 2); g = g[dentro(I, g)]; B = np.roll(I, -1, 0) - I; t = np.clip(((g[:, None] - I) * B).sum(-1) / ((B * B).sum(-1) + 1e-9), 0, 1); c = g[np.linalg.norm(g[:, None] - I - t[..., None] * B, axis=-1).min(1).argmax()]
    e = [(np.linalg.norm(I[(i + 1) % len(I)] - I[i]), i) for i in range(len(I))]; i = max(e)[1]; d = I[(i + 1) % len(I)] - I[i]; d /= np.linalg.norm(d); n = np.array([-d[1], d[0]]); Q = np.stack([(I - c) @ d, (I - c) @ n], 1); x0, y0 = Q.min(0); x1, y1 = Q.max(0); W = lambda x, y: c + d * x + n * y; p = 4.0; m = Malha(); usado = []
    if matriz: o = Obra(17, 26, r); igreja(o); L = o.w; a = W(-L / 2, y1 - 28); poe(T, S, dados, o, a, d); usado.append((-L / 2 - 2, L / 2 + 2, y1 - 30, y1))
    canteiro = lambda x, y: (abs(x) > 6 and abs(y) > 6 and int(np.floor((abs(x) - 6) / 15)) * 15 + 6 + 11.5 > abs(x) and int(np.floor((abs(y) - 6) / 15)) * 15 + 6 + 11.5 > abs(y))
    for a in np.arange(x0, x1, p):
        for b in np.arange(y0, y1, p):
            q = np.array([W(a, b), W(a + p, b), W(a + p, b + p), W(a, b + p)]); cx, cy = a + p / 2, b + p / 2
            if not dentro(I, q).all(): continue
            igr = any(u - 1 < cx < v + 1 and s < cy < t for u, v, s, t in usado)
            if canteiro(cx, cy) and not igr:
                if r.random() < .16: t = ["ipe", "flamboyant", "mangueira", "coqueiro"][int(r.random() * 4)]; h = W(cx, cy); S.instancia(t, *h, T.z1(*h), r.random() * 6, .8 + .4 * r.random()); S.obstaculo(*h, .25, 0, 0, 50)
                continue
            z = T.z(*q.T) + .15; m.quad(*(tuple((*q[k], z[k])) for k in range(4)), C["calcada"], (1, 1, .97), ((a * .25, b * .25), ((a + p) * .25, b * .25), ((a + p) * .25, (b + p) * .25), (a * .25, (b + p) * .25))); T.pol2.append((q, 5))
            for k in range(4): e0, e1 = (*q[k], z[k]), (*q[(k + 1) % 4], z[(k + 1) % 4]); m.quad((*q[k], z[k] - .4), (*q[(k + 1) % 4], z[(k + 1) % 4] - .4), e1, e0, C["meio_fio"], (.9, .9, .86), None, 0, .5)
    S.malha("cidade", m.arrays(), c)
    for k in range(8): u = k * np.pi / 4 + .4; q = c + 8.2 * np.array([np.cos(u), np.sin(u)]); S.instancia("banco", *q, T.z1(*q) + .15, u + np.pi / 2); S.obstaculo(*q, .9, .3, u + np.pi / 2, T.z1(*q) + .6)
    k = Malha(); a = np.linspace(0, 2 * np.pi, 9)[:-1]; z = T.z1(*c) + .15                    # coreto
    k.tubo([(0, 0, -.3), (0, 0, .7)], 3.2, 8, C["concreto"], (.9, .88, .82), .5, True); [k.tubo([(2.8 * np.cos(u), 2.8 * np.sin(u), .7), (2.8 * np.cos(u), 2.8 * np.sin(u), 3.6)], .07, 6, C["pintado"], (.95, .95, .92)) for u in a]; k.tubo([(0, 0, 3.6), (0, 0, 4.3), (0, 0, 5.4)], np.array([3.5, 2.2, .08]), 8, C["telha"], (1, 1, 1), .5); k.tubo([(0, 0, 3.62), (0, 0, 3.5)], np.array([3.5, 3.4]), 8, C["madeira"], (.7, .55, .4), .5, True)
    S.malha("cidade", junta(k, (*c, z, 1, 0)), c); S.obstaculo(*c, 3.2, 0, 0, z + 5)
