"""Emblemas próprios do jogo, um por marca. Nenhum copia o logotipo da montadora: desenho original, só com formas geométricas.
Cada marca é uma placa preta com metal em relevo e aresta chanfrada, descrita por campos 2D (negativo dentro) em unidades da meia largura.
camadas(marca) devolve (placa, [(campo, altura, chanfro), ...]).    Prévia: py emblema.py saida.png"""
import numpy as np

def pol(P, r=0.):
    """Distância com sinal a um polígono; r arredonda as quinas."""
    P = np.asarray(P, float)
    def f(x, y):
        d = np.full(np.shape(x), 1e9); s = np.zeros(np.shape(x), bool)
        for (ax, ay), (bx, by) in zip(P, np.roll(P, -1, 0)):
            ex, ey = bx - ax, by - ay; wx, wy = x - ax, y - ay; t = np.clip((wx * ex + wy * ey) / (ex * ex + ey * ey), 0, 1); d = np.minimum(d, np.hypot(wx - ex * t, wy - ey * t))
            s ^= ((ay > y) != (by > y)) & (x < (bx - ax) * (y - ay) / (by - ay if by != ay else 1e-12) + ax)
        return np.where(s, -d, d) - r
    return f
une = lambda *F: lambda x, y: np.minimum.reduce([f(x, y) for f in F])
tira = lambda a, b: lambda x, y: np.maximum(a(x, y), -b(x, y))
aro = lambda f, fora, larg: lambda x, y: np.abs(f(x, y) + fora + larg / 2) - larg / 2
circ = lambda r: lambda x, y: np.hypot(x, y) - r
ngon = lambda n, r, g=0., ex=1., ey=1.: [(ex * r * np.cos(np.radians(g) + 2 * np.pi * i / n), ey * r * np.sin(np.radians(g) + 2 * np.pi * i / n)) for i in range(n)]
def fita(L, w):
    """Traço de quina viva (meia-esquadria) ao longo de uma linha quebrada, pontas na horizontal."""
    L = np.asarray(L, float); T = np.diff(L, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; N = np.c_[-T[:, 1], T[:, 0]]; a = []
    for i in range(len(L)):
        if i in (0, len(L) - 1): t = T[0 if i == 0 else -1]; a.append(np.array([w / t[1] * np.sign(1), 0]) * (-1))
        else: m = N[i - 1] + N[i]; a.append(m / (m @ N[i]) * w)
    a = np.array(a)
    for i in (0, len(L) - 1):
        n = N[0 if i == 0 else -1]; a[i] *= np.sign(a[i] @ n)
    return pol(np.r_[L + a, (L - a)[::-1]])

def camadas(m):
    if m == "volkswagen":          # hexágono em pé com três cristas de ponta viva
        p = pol(ngon(6, .92, 90), .08); return p, [(aro(p, .02, .075), .07, .025), (fita([(-.60, .40), (-.31, -.44), (0, .26), (.31, -.44), (.60, .40)], .062), .09, .035)]
    if m == "chevrolet":           # placa deitada de seis pontas e um C de cantos cortados
        p = pol([(.98, 0), (.64, .42), (-.64, .42), (-.98, 0), (-.64, -.42), (.64, -.42)], .02); C = [(.40, .26), (-.26, .26), (-.44, .08), (-.44, -.08), (-.26, -.26), (.40, -.26), (.32, -.125), (-.19, -.125), (-.265, -.05), (-.265, .05), (-.19, .125), (.32, .125)]
        return p, [(aro(p, .025, .06), .08, .025), (pol([(x * 1.22, y * 1.08) for x, y in C]), .11, .045)]
    if m == "honda":               # três lâminas subindo dentro de um escudo largo
        p = pol([(-.74, .62), (.74, .62), (.80, .02), (.42, -.62), (-.42, -.62), (-.80, .02)], .06); L = lambda c, w, a, b, s: pol([(c - w, b), (c + w, b), (c + w, a), (c, a + s), (c - w, a)])
        return p, [(aro(p, 0., .12), .13, .055), (une(L(0, .105, .20, -.46, .22), pol([(-.46, -.02), (-.34, .17), (-.20, .0), (-.20, -.46), (-.31, -.46)]), pol([(.46, -.02), (.34, .17), (.20, .0), (.20, -.46), (.31, -.46)])), .12, .05)]
    if m == "jeep":                # rosa dos ventos: quatro pontas facetadas sobre um anel
        p = circ(.98); E = pol([(0, .80), (.13, .13), (.80, 0), (.13, -.13), (0, -.80), (-.13, -.13), (-.80, 0), (-.13, .13)]); d = .36
        e = pol([(d, d), (.17, .05), (.05, -.05), (-d, -d), (-.17, -.05), (-.05, .05)]); g = pol([(-d, d), (-.05, .17), (.05, .05), (d, -d), (.05, -.17), (-.05, -.05)])
        return p, [(aro(p, .02, .10), .10, .035), (une(tira(aro(circ(.55), 0, .05), lambda x, y: np.minimum(np.abs(x), np.abs(y)) - .16)), .05, .02), (une(e, g), .07, .06), (E, .16, .13)]
    if m == "fiat":                # F de duas asas inclinadas num octógono
        p = pol(ngon(8, .94, 22.5), .05); k = .20; q = lambda P: [(x + k * y, y) for x, y in P]
        return p, [(aro(p, .025, .08), .09, .03), (une(pol(q([(-.42, .46), (.50, .46), (.38, .24), (-.18, .24), (-.18, .09), (-.42, .09)])), pol(q([(-.42, .02), (.32, .02), (.20, -.18), (-.18, -.18), (-.18, -.50), (-.42, -.50)]))), .12, .05)]
    raise KeyError(m)
# acabamento: cor do metal e da placa; placa None = vazada, só o metal sobre a grade
COR = {"volkswagen": ((.95, .97, 1.), (.035, .037, .042)), "chevrolet": ((1., .76, .30), (.035, .037, .042)), "honda": ((.93, .95, .98), None), "jeep": ((.90, .92, .95), (.035, .037, .042)), "fiat": ((.93, .95, .98), (.42, .015, .03))}
MARCAS = ["volkswagen", "chevrolet", "honda", "jeep", "fiat"]

def relevo(m, X, Y):
    """Altura do metal (0 onde só há placa) e máscaras de placa e metal."""
    p, L = camadas(m); h = np.zeros(X.shape); mt = np.zeros(X.shape, bool)
    for f, a, c in L: d = -f(X, Y); h = np.maximum(h, np.where(d > 0, a * np.clip(.25 + .75 * d / c, 0, 1), 0)); mt |= d > 0
    return h, p(X, Y) < 0, mt

_feito = {}
def _dentro(p, a, b, c):
    s = lambda u, v, w: (v[0] - u[0]) * (w[1] - u[1]) - (v[1] - u[1]) * (w[0] - u[0])
    return s(a, b, p) > -1e-12 and s(b, c, p) > -1e-12 and s(c, a, p) > -1e-12
def orelhas(P):
    """Triângulos de um polígono simples em sentido anti-horário."""
    I = list(range(len(P))); T = []; volta = 0
    while len(I) > 3 and volta <= len(I):
        i, j, k = I[0], I[1], I[2]; a, c, d = P[i], P[j], P[k]; ar = (c[0] - a[0]) * (d[1] - a[1]) - (c[1] - a[1]) * (d[0] - a[0])
        if ar > 1e-12 and not any(_dentro(P[q], a, c, d) for q in I[3:]): T.append((i, j, k)); I.pop(1); volta = 0
        elif abs(ar) <= 1e-12: I.pop(1); volta = 0
        else: I.append(I.pop(0)); volta += 1
    return T + [tuple(I[:3])]
def encolhe(P, d):
    """Contorno recuado de d em meia-esquadria."""
    P = np.asarray(P, float); E = np.roll(P, -1, 0) - P; E /= np.linalg.norm(E, axis=1)[:, None]; N = np.c_[-E[:, 1], E[:, 0]]; A = np.roll(N, 1, 0); m = A + N; return P + m / np.maximum((m * N).sum(1), .12)[:, None] * d
def _tri(T):
    from solids import autonormal
    T = np.asarray(T, float).reshape(-1, 3); v, f = np.unique(T.round(7), axis=0, return_inverse=True); return autonormal(v, f.reshape(-1, 3), 20)
def barra(P, a, c, s, pe=0.):
    """Peça maciça: parede reta até um quarto da altura, chanfro até o topo."""
    P = np.asarray(P, float); P = P if (P[:, 0] * np.roll(P[:, 1], -1) - P[:, 1] * np.roll(P[:, 0], -1)).sum() > 0 else P[::-1]
    Q = encolhe(P, c); z3 = lambda R, h: np.c_[np.full(len(R), h), R] * s; A = [z3(P, pe), z3(P, a * .25), z3(Q, a)]; T = []
    for l, m in zip(A, A[1:]):
        for i in range(len(P)): j = (i + 1) % len(P); T += [[l[i], l[j], m[j]], [l[i], m[j], m[i]]]
    return T + [[A[2][i] for i in t] for t in orelhas(Q)]
def ponta(P, a, s):
    """Ponta facetada: do contorno a um cume no centro."""
    P = np.asarray(P, float); P = P if (P[:, 0] * np.roll(P[:, 1], -1) - P[:, 1] * np.roll(P[:, 0], -1)).sum() > 0 else P[::-1]; z = np.c_[np.zeros(len(P)), P] * s; o = np.array([a, 0, 0]) * s; return [[z[i], z[(i + 1) % len(P)], o] for i in range(len(P))]
def moldura(P, larg, a, c, s):
    """Aro de contorno P, com chanfro dos dois lados."""
    P = np.asarray(P, float); P = P if (P[:, 0] * np.roll(P[:, 1], -1) - P[:, 1] * np.roll(P[:, 0], -1)).sum() > 0 else P[::-1]
    A = [np.c_[np.full(len(P), h), encolhe(P, d)] * s for d, h in ((0, 0), (0, a * .25), (c, a), (larg - c, a), (larg, a * .25), (larg, 0))]; T = []
    for l, m in zip(A, A[1:]):
        for i in range(len(P)): j = (i + 1) % len(P); T += [[l[i], l[j], m[j]], [l[i], m[j], m[i]]]
    return T
def quinas(P, r, n=5):
    """Contorno convexo anti-horário com quinas arredondadas para fora de raio r."""
    P = np.asarray(P, float); P = P if (P[:, 0] * np.roll(P[:, 1], -1) - P[:, 1] * np.roll(P[:, 0], -1)).sum() > 0 else P[::-1]; E = np.roll(P, -1, 0) - P; g = np.arctan2(-E[:, 0], E[:, 1]); o = []
    for i in range(len(P)): a, b = g[i - 1], g[i]; b += 2 * np.pi * (b < a); o += [P[i] + r * np.array([np.cos(t), np.sin(t)]) for t in np.linspace(a, b, n)]
    return np.array(o)
def solido(m, s, prof=.012):
    """Malhas exatas do emblema com meia largura s, em pé na origem: x para fora, y para a direita de quem olha, z para cima. Devolve {material: Mesh}."""
    if (m, s, prof) in _feito: return _feito[m, s, prof]
    L = []; pr, l_, a, c = {"volkswagen": ((ngon(6, .92, 90), .08), .075, .07, .025), "chevrolet": (([(.98, 0), (.64, .42), (-.64, .42), (-.98, 0), (-.64, -.42), (.64, -.42)], 0), .06, .08, .022),
        "honda": (([(-.74, .62), (.74, .62), (.80, .02), (.42, -.62), (-.42, -.62), (-.80, .02)], .06), .12, .13, .045), "jeep": ((ngon(48, .98), 0), .10, .10, .035), "fiat": ((ngon(8, .94, 22.5), .05), .08, .09, .03)}[m]
    P = quinas(*pr) if pr[1] else np.asarray(pr[0]); T = moldura(encolhe(P, .02), l_, a, c, s); placa = barra(P, .001, .004, s, -prof / s)
    for f in FORMAS[m]: T += f(s)
    o = {"red_part" if m == "fiat" else "gloss_black": _tri(placa), "emblem_gold" if m == "chevrolet" else "emblem": _tri(T)}; _feito[m, s, prof] = o; return o
def _w():
    L = np.array([(-.60, .40), (-.31, -.44), (0, .26), (.31, -.44), (.60, .40)]); w = .062; T = np.diff(L, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; N = np.c_[-T[:, 1], T[:, 0]]; o = []
    for i in range(5): m = np.array([w / abs(N[0 if i == 0 else -1][0]), 0]) if i in (0, 4) else (N[i - 1] + N[i]) / ((N[i - 1] + N[i]) @ N[i]) * w; o.append(m * (-1 if i in (0, 4) and N[0 if i == 0 else -1] @ m < 0 else 1))
    return np.r_[L + o, (L - o)[::-1]]
_q = lambda P: [(x + .2 * y, y) for x, y in P]; _l = lambda c, w, a, b, d: [(c - w, b), (c + w, b), (c + w, a), (c, a + d), (c - w, a)]
def _arcos(s):
    T = []
    for g in (0, 90, 180, 270): t = np.radians(np.linspace(g + 18, g + 72, 10)); T += barra(np.r_[np.c_[.55 * np.cos(t), .55 * np.sin(t)], np.c_[.50 * np.cos(t[::-1]), .50 * np.sin(t[::-1])]], .05, .015, s)
    return T
_C = [(.40, .26), (-.26, .26), (-.44, .08), (-.44, -.08), (-.26, -.26), (.40, -.26), (.32, -.125), (-.19, -.125), (-.265, -.05), (-.265, .05), (-.19, .125), (.32, .125)]
_d = .36; _E = [(0, .80), (.13, .13), (.80, 0), (.13, -.13), (0, -.80), (-.13, -.13), (-.80, 0), (-.13, .13)]
FORMAS = {"volkswagen": [lambda s: barra(_w(), .09, .030, s)], "chevrolet": [lambda s: barra([(x * 1.22, y * 1.08) for x, y in _C], .11, .040, s)],
    "honda": [lambda s: barra(_l(0, .105, .20, -.46, .22), .12, .045, s), lambda s: barra([(-.46, -.02), (-.34, .17), (-.20, 0), (-.20, -.46), (-.31, -.46)], .12, .045, s), lambda s: barra([(.46, -.02), (.34, .17), (.20, 0), (.20, -.46), (.31, -.46)], .12, .045, s)],
    "jeep": [lambda s: ponta(_E, .16, s), lambda s: ponta([(_d, _d), (0, .10), (-_d, _d), (-.10, 0), (-_d, -_d), (0, -.10), (_d, -_d), (.10, 0)], .10, s), _arcos],
    "fiat": [lambda s: barra(_q([(-.42, .46), (.50, .46), (.38, .24), (-.18, .24), (-.18, .09), (-.42, .09)]), .12, .045, s), lambda s: barra(_q([(-.42, .02), (.32, .02), (.20, -.18), (-.18, -.18), (-.18, -.50), (-.42, -.50)]), .12, .045, s)]}
def pecas(m, c, n, s, prof=.012):
    """O emblema posto no ponto c, virado para n."""
    from sdfkit import Mesh
    n = np.asarray(n, float) / np.linalg.norm(n); t = np.cross((0, 0, 1), n); t /= np.linalg.norm(t); R = np.stack([n, -t, np.cross(n, t)], 1)       # o Studio é canhoto (a montagem espelha y): aqui a letra sai ao contrário para ficar certa no carro
    return {k: Mesh(v.v @ R.T + np.asarray(c, float), v.f[:, ::-1], v.n @ R.T) for k, v in solido(m, s, prof).items()}
def poe(k, no, m, c, n, s, prof=.012): [k.add(no, mt, v) for mt, v in pecas(m, c, n, s, prof).items()]

if __name__ == "__main__":
    import sys; from PIL import Image, ImageDraw, ImageFont
    n, ss = 420, 3; N = n * ss; g = np.linspace(-1.12, 1.12, N); X, Y = np.meshgrid(g, -g); o = Image.new("RGB", (n * 5, n + 50), (92, 98, 108)); dr = ImageDraw.Draw(o)
    for i, m in enumerate(MARCAS):
        h, pl, mt = relevo(m, X, Y); gy, gx = np.gradient(h, g[1] - g[0]); nx, ny = -gx, gy; k = 1 / np.sqrt(nx**2 + ny**2 + 1); nx, ny, nz = nx * k, ny * k, k
        ry = 2 * nz * ny + .30 * Y * nz; rx = 2 * nz * nx + .22 * X; ceu = np.clip(.62 + .5 * ry + .12 * rx, .06, 1); ceu = np.where(ry < -.10, ceu * .55, ceu); ceu = ceu + .35 * np.exp(-((ry - .55) / .16)**2)
        cor = np.empty(X.shape + (3,)); cor[:] = np.array([92, 98, 108]) / 255; mc, pc = COR[m]; cor[pl] = (np.array(pc or (.17, .18, .20)) + (.10 if pc else 0) * np.clip(Y, 0, 1)[..., None]**2)[pl]; cor[mt] = (np.clip(ceu, 0, 1)[..., None] * np.array(mc))[mt]
        im = Image.fromarray((np.clip(cor, 0, 1) * 255).astype(np.uint8)).resize((n, n), Image.LANCZOS); o.paste(im, (i * n, 0)); dr.text((i * n + n / 2, n + 20), m.upper(), fill="white", anchor="mm", font=ImageFont.truetype("arial.ttf", 24))
    o.save(sys.argv[1])
