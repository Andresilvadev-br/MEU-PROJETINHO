"""Teclas, símbolos e letras de comando, para volante, portas e painel.
Tudo é desenhado num plano (p para a direita de quem olha, q para cima, h para fora) e levado ao lugar por plano()."""
from solids import *
from solids import _grid
from sdfkit import *

def plano(m, o, ex, ey, ez):
    """Leva do plano de desenho para o lugar: p em ex, q em ey, h em ez. Se os eixos formam um sistema espelhado, as faces são invertidas."""
    R = np.array([ex, ey, ez], float); esp = np.linalg.det(R) < 0; return Mesh(m.v @ R + np.asarray(o, float), m.f[:, ::-1] if esp else m.f, m.n @ R)

# ---------- letras e símbolos em traço, num quadrado de lado 1
LET = dict(A=[[(0, 0), (.3, 1), (.6, 0)], [(.12, .36), (.48, .36)]], C=[[(.58, .82), (.44, 1), (.16, 1), (0, .8), (0, .2), (.16, 0), (.44, 0), (.58, .18)]], D=[[(0, 0), (0, 1), (.34, 1), (.56, .76), (.56, .24), (.34, 0), (0, 0)]],
           E=[[(.5, 1), (0, 1), (0, 0), (.5, 0)], [(0, .52), (.42, .52)]], I=[[(0, 0), (0, 1)]], K=[[(0, 0), (0, 1)], [(.54, 1), (0, .42)], [(.18, .60), (.56, 0)]], L=[[(0, 1), (0, 0), (.48, 0)]], M=[[(0, 0), (0, 1), (.34, .4), (.68, 1), (.68, 0)]],
           N=[[(0, 0), (0, 1), (.56, 0), (.56, 1)]], O=[[(.17, 0), (0, .2), (0, .8), (.17, 1), (.43, 1), (.6, .8), (.6, .2), (.43, 0), (.17, 0)]], P=[[(0, 0), (0, 1), (.38, 1), (.54, .86), (.54, .62), (.38, .48), (0, .48)]],
           R=[[(0, 0), (0, 1), (.38, 1), (.54, .86), (.54, .62), (.38, .48), (0, .48)], [(.28, .48), (.56, 0)]], S=[[(.54, .84), (.40, 1), (.14, 1), (0, .85), (0, .66), (.14, .54), (.40, .47), (.54, .34), (.54, .16), (.40, 0), (.14, 0), (0, .16)]],
           T=[[(0, 1), (.6, 1)], [(.3, 1), (.3, 0)]], U=[[(0, 1), (0, .2), (.16, 0), (.42, 0), (.58, .2), (.58, 1)]], V=[[(0, 1), (.3, 0), (.6, 1)]], W=[[(0, 1), (.2, 0), (.42, .8), (.64, 0), (.84, 1)]], Q=[])
_arc = lambda c, r, a, b, n=9: [(c[0] + r * np.cos(np.radians(t)), c[1] + r * np.sin(np.radians(t))) for t in np.linspace(a, b, n)]
_fone = [(-.30, .30), (-.33, .10), (-.24, -.08), (-.08, -.24), (.10, -.33), (.30, -.30)]
SIMB = dict(cima=[[(-.30, -.14), (0, .16), (.30, -.14)]], baixo=[[(-.30, .14), (0, -.16), (.30, .14)]], esq=[[(.14, .30), (-.16, 0), (.14, -.30)]], dir=[[(-.14, .30), (.16, 0), (-.14, -.30)]],
            mais=[[(-.30, 0), (.30, 0)], [(0, -.30), (0, .30)]], menos=[[(-.30, 0), (.30, 0)]], fone=[(_arc((.29, .29), .50, 183, 267), 1.5), ([(-.30, .37), (-.20, .21)], 2.5), ([(.37, -.30), (.21, -.20)], 2.5)],
            desliga=[(_arc((0, -.40), .50, 138, 42), 1.5), ([(-.44, -.13), (-.26, -.09)], 2.5), ([(.44, -.13), (.26, -.09)], 2.5)],
            voz=[_arc((0, .26), .13, 0, 180, 7) + _arc((0, .02), .13, 180, 360, 7) + [(.13, .26)], _arc((0, .02), .26, 190, 350), [(0, -.24), (0, -.42)], [(-.15, -.42), (.15, -.42)]],
            som=[([(-.42, .13), (-.24, .13), (-.24, -.13), (-.42, -.13)], 0), ([(-.24, .13), (-.02, .34), (-.02, -.34), (-.24, -.13)], 0), _arc((0, 0), .20, -45, 45, 5), _arc((0, 0), .36, -45, 45, 6)],
            piloto=[_arc((0, -.06), .38, -35, 215, 15), [(0, -.06), (.20, .18)], [(-.10, -.34), (.10, -.34)]], faixa=[[(-.40, -.36), (-.14, .36)], [(.40, -.36), (.14, .36)], [(0, .30), (0, .14)], [(0, .02), (0, -.14)], [(0, -.26), (0, -.38)]],
            dist=[[(-.40, .02), (-.40, .20), (-.26, .20), (-.18, .36), (.18, .36), (.26, .20), (.40, .20), (.40, .02), (-.40, .02)], [(-.22, -.14), (.22, -.14)], [(-.32, -.32), (.32, -.32)]], lista=[[(-.32, .24), (.32, .24)], [(-.32, 0), (.32, 0)], [(-.32, -.24), (.32, -.24)]],
            estrela=[[(.42 * np.sin(np.radians(36 * i)) * (1 if i % 2 == 0 else .42), .42 * np.cos(np.radians(36 * i)) * (1 if i % 2 == 0 else .42)) for i in range(11)]],
            prox=[[(-.34, .28), (.06, 0), (-.34, -.28), (-.34, .28)], [(.26, .28), (.26, -.28)]], ant=[[(.34, .28), (-.06, 0), (.34, -.28), (.34, .28)], [(-.26, .28), (-.26, -.28)]],
            vidro=[[(-.40, -.30), (-.40, .02), (-.16, .32), (.40, .32), (.40, -.30), (-.40, -.30)], [(-.40, -.02), (.40, -.02)]], trava=[[(-.28, -.36), (-.28, .04), (.28, .04), (.28, -.36), (-.28, -.36)], [(-.18, .04)] + _arc((0, .20), .18, 180, 0, 8) + [(.18, .04)]],
            espelho=[[(-.36, .22), (.26, .26), (.38, .10), (.34, -.18), (-.26, -.24), (-.38, -.06), (-.36, .22)]], partida=[_arc((0, 0), .34, 120, 420, 16), [(0, .40), (0, .08)]])

def fita(pts, w):
    """Traço plano de largura constante, com junta em esquadria."""
    p = np.asarray(pts, float); fechado = len(p) > 3 and np.allclose(p[0], p[-1])
    if fechado: p = p[:-1]
    n = len(p); d = (np.roll(p, -1, 0) - p) if fechado else np.diff(p, axis=0); d /= np.maximum(np.linalg.norm(d, axis=1, keepdims=True), 1e-9); a = np.c_[-d[:, 1], d[:, 0]]
    if fechado: a0, a1 = np.roll(a, 1, 0), a
    else: a0, a1 = np.r_[a[:1], a], np.r_[a, a[-1:]]
    b = a0 + a1; b = b / np.maximum((b * a1).sum(1, keepdims=True), .55); e, f = p + b * w / 2, p - b * w / 2
    if not fechado: e[0] -= d[0] * w * .35; f[0] -= d[0] * w * .35; e[-1] += d[-1] * w * .35; f[-1] += d[-1] * w * .35
    v = np.zeros((2 * n, 3)); v[:n, :2], v[n:, :2] = e, f; i = np.arange(n if fechado else n - 1); j = (i + 1) % n; F = np.r_[np.c_[i, i + n, j + n], np.c_[i, j + n, j]]
    c = np.cross(v[F[:, 1]] - v[F[:, 0]], v[F[:, 2]] - v[F[:, 0]])[:, 2]; F[c < 0] = F[c < 0][:, ::-1]; return Mesh(v, F, np.tile([0., 0, 1], (2 * n, 1)))
def cheio(p):
    """Polígono convexo preenchido."""
    n = len(p); f = np.c_[np.zeros(n - 2, int), np.arange(1, n - 1), np.arange(2, n)]; ar = (p[:, 0] * np.roll(p[:, 1], -1) - np.roll(p[:, 0], -1) * p[:, 1]).sum(); return Mesh(np.c_[p, np.zeros(n)], f if ar > 0 else f[:, ::-1], np.tile([0., 0, 1], (n, 1)))
def simbolo(nome, tam, w=None):
    """Símbolo de SIMB ou palavra curta, centrado na origem. tam é o lado do símbolo ou a altura da letra."""
    w = w or tam * (.095 if nome in SIMB else .16)
    if nome in SIMB: return merge(*[(fita(np.asarray(q) * tam, w) if not isinstance(q, tuple) else fita(np.asarray(q[0]) * tam, w * q[1]) if q[1] else cheio(np.asarray(q[0]) * tam)) for q in SIMB[nome]])
    lg = lambda c: .5 if c in "+-" else max([a for q in LET[c] for a, _ in q] + [.0]); tot = sum(lg(c) for c in nome) + .26 * (len(nome) - 1); u = -tot / 2; o = []
    for c in nome:
        for q in ([[(0, .5), (.5, .5)]] + ([[(.25, .25), (.25, .75)]] if c == "+" else []) if c in "+-" else LET[c]): o.append(fita((np.asarray(q, float) + [u, -.5]) * tam, w))
        u += lg(c) + .26
    return merge(*o)

# ---------- teclas
def contorno(f, caixa, h=.0006, n=64):
    """Contorno fechado de f(p, q) = 0, com pontos igualmente espaçados."""
    from skimage import measure
    a, b = np.arange(caixa[0], caixa[1] + h, h), np.arange(caixa[2], caixa[3] + h, h); A, B_ = np.meshgrid(a, b, indexing="ij"); V = np.pad(f(A, B_), 1, constant_values=1.); c = max(measure.find_contours(V, 0), key=len)
    c = c[:, ::1] * h + [caixa[0] - h, caixa[2] - h]; s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))]; t = np.linspace(0, s[-1], n, endpoint=False); c = np.c_[np.interp(t, s, c[:, 0]), np.interp(t, s, c[:, 1])]
    for _ in range(2): c = (np.roll(c, 1, 0) + 4 * c + np.roll(c, -1, 0)) / 6
    ar = (c[:, 0] * np.roll(c[:, 1], -1) - np.roll(c[:, 0], -1) * c[:, 1]).sum(); return c if ar > 0 else c[::-1]
def tecla(c, alto, r=.0010, fundo=.003, cava=0.):
    """Corpo da tecla a partir do contorno c (anti-horário): lado reto, canto arredondado e topo; cava > 0 afunda o meio, < 0 abaula."""
    d = np.roll(c, -1, 0) - np.roll(c, 1, 0); d /= np.linalg.norm(d, axis=1, keepdims=True); o = np.c_[d[:, 1], -d[:, 0]]; m = c.mean(0); n = len(c); V = [np.c_[c, np.full(n, -fundo)]]
    for t in np.radians([0, 30, 60, 90]): V.append(np.c_[c - o * r * (1 - np.cos(t)), np.full(n, alto - r + r * np.sin(t))])
    topo = c - o * r
    for q in (.72, .42): V.append(np.c_[m + (topo - m) * q, np.full(n, alto - cava * (1 - q * q))])
    v = np.r_[np.concatenate(V), [[*m, alto - cava]]]; R = len(V); f = _grid(R, n, False, True); k = (R - 1) * n; j = np.arange(n); f = np.r_[f[:, ::-1], np.c_[k + j, k + (j + 1) % n, np.full(n, R * n)]]
    a = autonormal(v, f, 50); a = a if a.n[:, 2].mean() > 0 else Mesh(a.v, a.f[:, ::-1], -a.n)
    t = a.v[:, 2] > alto - cava - 1e-5 if cava >= 0 else a.v[:, 2] > alto - 1e-5; t &= a.n[:, 2] > .8; e = a.v[t, :2] - m; k = 2 * cava / max(np.abs(c - m).max(), 1e-6)**2      # o topo recebe a normal da cava, sem marcar as emendas
    a.n[t] = np.c_[-k * e, np.ones(len(e))] / np.linalg.norm(np.c_[k * e, np.ones(len(e))], axis=1, keepdims=True); return a

class Painel:
    """Teclas que preenchem uma moldura, com frestas que acompanham o contorno. Cada lado é uma lista de módulos, escrita na ficha do carro:
      {"tipo": "grade", "faixa": [0, .4], "teclas": [["fone:verde"], ["desliga:vermelho"]]}   linhas de cima para baixo, da almofada para o aro
      {"tipo": "setas", "faixa": [.4, 1], "teclas": ["cima", "baixo", "aro", "almofada", "OK"]}   quatro direções em volta de uma tecla central
      {"tipo": "redondo", "faixa": [.4, 1], "teclas": [cima, baixo, aro, almofada, meio]}   seletor redondo
    faixa vai de 0 (almofada) a 1 (aro). Tecla: símbolo de SIMB, palavra curta ou dois separados por | (gangorra), com :verde, :vermelho e !vermelha para a tecla vermelha."""
    esc = 1.
    COR = {"": "icon", "verde": "icon_green", "vermelho": "icon_red"}
    def __init__(s, pod, r=.003, lado=1, folga=.0008):
        s.pod, s.lado, s.folga, s.p = np.asarray(pod, float), lado, folga, {}; s.fora = lambda p, q: polygon(lado * p, q, s.pod, r); s.a0, s.a1 = s.pod[:, 0].min() - r, s.pod[:, 0].max() + r; s.q0, s.q1 = s.pod[:, 1].min() - r, s.pod[:, 1].max() + r
        g = np.linspace(s.q0 - .002, s.q1 + .002, 500); s.xs = np.linspace(s.a0, s.a1, 60); d = [polygon(np.full(500, x), g, s.pod, r) < 0 for x in s.xs]; s.lo = np.array([g[k].min() if k.any() else np.nan for k in d]); s.hi = np.array([g[k].max() if k.any() else np.nan for k in d])
        ok = ~np.isnan(s.lo); s.lo, s.hi = np.interp(s.xs, s.xs[ok], s.lo[ok]), np.interp(s.xs, s.xs[ok], s.hi[ok]); q = slice(6, -6); s.sl, s.sh = np.polyfit(s.xs[q], s.lo[q], 2), np.polyfit(s.xs[q], s.hi[q], 2)
    def add(s, mat, m): s.p.setdefault(mat, []).append(m)
    def fresta(s, a, t):
        """Altura da divisa entre duas linhas de teclas: curva suave que acompanha a moldura."""
        lo, hi = np.polyval(s.sl, a), np.polyval(s.sh, a); return lo + (hi - lo) * t if .01 < t < .99 else lo - .01 if t < .5 else hi + .01
    def alt(s, a, t): lo, hi = np.interp(a, s.xs, s.lo), np.interp(a, s.xs, s.hi); return lo + (hi - lo) * t
    def fundo(s, mat, alto=.0): s.add(mat, tecla(contorno(s.fora, s.cx(), n=140), alto, .0006))
    def cx(s): e = sorted((s.lado * s.a0, s.lado * s.a1)); return e[0] - .002, e[1] + .002, s.q0 - .002, s.q1 + .002
    def simb(s, nome, p, q, h, tam, cor="icon"): s.add(cor, xform(simbolo(nome, tam), (p, q, h)))
    def corpo(s, f, txt, vao, alto=.0024, cava=.0007, rc=.0016, mat="key", em=None, esc=1.):
        """f(a, q) < 0 é a região da tecla, antes da folga; a é a distância à almofada."""
        nome, _, cor = txt.partition(":"); mat = "key_red" if "!" in nome else mat; nome = nome.replace("!", "")
        F = lambda p, q: smax(f(s.lado * p, q) + s.folga / 2, s.fora(p, q) + s.folga, rc); c = contorno(F, s.cx(), h=.0004, n=88); s.add(mat, tecla(c, alto, .0009, cava=cava)); m = c.mean(0) if em is None else np.array([s.lado * em[0], em[1]])
        lar, alt_ = vao; l = [q for q in nome.split("|") if q]
        for i, q in enumerate(l):
            d = (.5 - (i + .5) / len(l)) * alt_ * .92 if len(l) > 1 else 0; h_ = alt_ / len(l)
            tam = min(lar * .62, h_ * .66, .0088 * s.esc) * esc if q in SIMB else min(h_ * .36, lar * .80 / (.78 * len(q)), .0046) * esc; z = alto - cava * (1 - min(1, abs(d) / (alt_ / 2))**2) + .00025; s.add(s.COR[cor], xform(simbolo(q, tam), (m[0], m[1] + d, z)))
        if len(l) == 2: s.add("icon", xform(fita([(-lar * .10, 0), (lar * .10, 0)], .0003), (m[0], m[1], alto - cava + .00025)))
    def grade(s, a0, a1, teclas):
        n = len(teclas)
        for i, lin in enumerate(teclas):
            t1, t0 = 1 - i / n, 1 - (i + 1) / n; m = len(lin); pes = np.array([1.6 if "SPORT" in q else 1. for q in lin]); L = a0 + (a1 - a0) * np.r_[0, np.cumsum(pes) / pes.sum()]
            for j, q in enumerate(lin):
                b0, b1 = L[j], L[j + 1]; am = np.linspace(b0, b1, 7)[1:-1]; f = lambda a, q_, b0=b0, b1=b1: np.maximum(np.maximum(b0 - a, a - b1), np.maximum(s.fresta(a, t0) - q_, q_ - s.fresta(a, t1)))
                s.corpo(f, q, (b1 - b0 - s.folga * 2, float((s.alt(am, t1) - s.alt(am, t0)).mean()) - s.folga * 2))
    def setas(s, a0, a1, teclas, meio=.30):
        ac = (a0 + a1) / 2; g = np.linspace(a0, a1, 40); h = (s.alt(g, 1) - s.alt(g, 0)); ac = float((g * h**2).sum() / (h**2).sum()); qc = float(s.alt(ac, .5)); hy = float(s.alt(ac, 1) - s.alt(ac, 0)) / 2; r = hy * meio * 1.25; ac = min(max(ac, a0 + r * 1.55 + .0105), a1 - r * 1.55 - .0135); hx = min(ac - a0, a1 - ac); k = hy / max(hx, 1e-4)
        R = lambda a, q: (np.maximum(np.abs(a - ac) - r * .55, 0)**2.4 + np.abs(q - qc)**2.4)**(1 / 2.4) - r
        lim = lambda a: np.maximum(a0 - a, a - a1); u = lambda a, q: (np.abs(a - ac) * k * .92 - np.abs(q - qc)) / np.hypot(1, k * .92); fora = lambda a, q: s.folga - R(a, q)
        for q_, sg, eixo in ((teclas[0], 1, 1), (teclas[1], -1, 1), (teclas[2], 1, 0), (teclas[3], -1, 0)):
            if eixo: f = lambda a, q, sg=sg: smax(np.maximum(np.maximum(u(a, q), -sg * (q - qc)), lim(a)), fora(a, q), .0006); ce = (ac, qc + sg * (r + (hy - r) * .50)); v = (hx * .9, (hy - r) * 1.35)
            else: f = lambda a, q, sg=sg: smax(np.maximum(np.maximum(-u(a, q), -sg * (a - ac)), lim(a)), fora(a, q), .0006); e = (a1 - ac if sg > 0 else ac - a0); ce = (ac + sg * (r * 1.55 + (e - r * 1.55) * (.37 if sg > 0 else .50)), qc); v = ((e - r * 1.55) * (.72 if sg > 0 else .95), hy * .95)
            s.corpo(f, q_, v, em=ce, cava=.0004)
        s.corpo(lambda a, q: R(a, q) + s.folga * .4, teclas[4], (r * 2.7, r * 1.9), alto=.0030, cava=.0006, em=(ac, qc))
    def redondo(s, a0, a1, teclas):
        g = np.linspace(a0, a1, 60); h = np.minimum(s.alt(g, 1) - s.alt(g, 0), 2 * np.minimum(g - a0, a1 - g)); ac = float(g[h.argmax()]); qc = float(s.alt(ac, .5)); r = float(h.max()) / 2 - .0008
        for _ in range(12):                                        # encosta o seletor no maior círculo que cabe na moldura
            viz = [(ac + x, qc + y) for x in (-.0008, 0, .0008) for y in (-.0008, 0, .0008)]; folg = [min(-float(s.fora(np.array(s.lado * a), np.array(q))), a - a0) for a, q in viz]; ac, qc = viz[int(np.argmax(folg))]; r = max(folg) - .0012
        D = lambda a, q: np.hypot(a - ac, q - qc); rm = r * .42
        s.corpo(lambda a, q: D(a, q) - r, "", (r, r), cava=-.0006, alto=.0022)
        P = s.lado * ac; s.add("trim_silver", xform(torno([(rm + .0002, .0018), (rm + .0005, .0036), (rm + .0014, .0036), (rm + .0018, .0020)], 56, "z"), (P, qc, 0)))
        for n, (dx, dy) in zip(teclas, ((0, 1), (0, -1), (1, 0), (-1, 0))):
            n, _, cor = n.partition(":"); d = (r + rm + .0014) / 2; s.simb(n, P + s.lado * dx * d, qc + dy * d, .00305, (r - rm) * (.56 if n in SIMB else .72 / (.78 * len(n))), s.COR[cor])
        s.corpo(lambda a, q: D(a, q) - rm, teclas[4], (rm * 1.7, rm * 1.6), alto=.0040, cava=.0006, em=(ac, qc))
    def monta(s, modulos):
        for m in modulos: f = m.get("faixa", [0, 1]); A = lambda t: s.a0 + (s.a1 - s.a0) * t; getattr(s, m["tipo"])(A(f[0]) - (.002 if f[0] <= 0 else 0), A(f[1]) + (.002 if f[1] >= 1 else 0), m["teclas"])
        return s
    def em(s, o, ex, ey, ez): return {k: plano(merge(*v), o, ex, ey, ez) for k, v in s.p.items()}
