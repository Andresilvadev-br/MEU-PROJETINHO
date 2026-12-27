"""Acabamento interno das portas de qualquer carro.
Cada peça é recortada num desenho plano (x para trás, v = distância abaixo da linha do vidro) com borda arredondada e fresta de verdade, e só depois
é encostada na porta. O desenho vem de "porta" na ficha do carro; o que faltar usa PORTA, então carro novo já nasce com o forro completo.
Medidas em metros; u vai de 0 (frente do forro) a 1 (traseira)."""
from solids import *
from solids import _grid
from sdfkit import *
from comandos import Painel, tecla
from cabine_comum import ficha

PORTA = dict(topo="dash_soft", faixa="gloss_black", l4=[[0, .30], [.30, .345], [.65, .405], [1, .43]], filete="ambient", centro="leather_accent", braco="leather", bisel="trim_silver", costura="stitch", aro="trim_silver", gomos=0,
    l1=[[0, .092], [.35, .080], [1, .084]], l2=[[0, .118], [.35, .128], [1, .122]], l3=[[0, .200], [.45, .232], [1, .236]],                # divisas: topo | faixa | centro | base
    puxador=dict(forma="oval", u=.245, v=.104, a=.070, b=.021), braco_v=[[.20, .186], [.36, .180], [.93, .196], [.95, .262], [.62, .272], [.30, .262], [.17, .222]],
    teclas=[dict(tipo="grade", faixa=[0, .64], teclas=[["vidro", "vidro"], ["vidro", "vidro"]]), dict(tipo="grade", faixa=[.64, 1], teclas=[["trava"], ["espelho"]])], teclas_carona=[dict(tipo="grade", faixa=[0, 1], teclas=[["vidro", "trava"]])], teclas_tras=[dict(tipo="grade", faixa=[0, 1], teclas=[["vidro"]])],
    falante=dict(x=.165, v=.400, r=.076), bolso=dict(u=[.36, .90], v=[.448, .492, .560]))

class Forro:
    def __init__(s, half, topo, fora, espessura, lim):
        """topo(x) altura do alto do forro; fora(x, z) < 0 dentro do forro; espessura(v) distância da lataria até a face; lim = (x0, x1, v máximo)."""
        from scipy.interpolate import RectBivariateSpline; from scipy.ndimage import gaussian_filter
        gx, gz = half.grid; R = RectBivariateSpline(gx, gz, gaussian_filter(half.values, 2.5, mode="nearest")); half = lambda p: R.ev(p[..., 0], p[..., 1])                # sem os vincos da lataria
        s.half, s.topo, s.esp, s.lim, s.p = half, topo, espessura, lim, {}
        s.F0 = lambda x, v: smax(fora(x, topo(x) - v), -v, .012); g = np.arange(lim[0], lim[1], .002); d = s.F0(g, np.full(len(g), .21)) < 0; s.x0, s.x1 = g[d].min(), g[d].max(); s.u = lambda x: (x - s.x0) / (s.x1 - s.x0); s.X = lambda u: s.x0 + (s.x1 - s.x0) * np.asarray(u, float)
    def lin(s, pts): f = spline([(a, b) for a, b in pts]); return lambda x: f(np.clip(s.u(x), 0, 1))
    def pt(s, x, v, t): x, v, t = np.broadcast_arrays(*[np.asarray(q, float) for q in (x, v, t)]); z = s.topo(x) - v; return np.stack([x, s.half(np.stack([x, z], -1)) - t, z], -1)
    def add(s, mat, *m): s.p.setdefault(mat, []).extend(m)
    def loops(s, F, ds=.005, h=.002, cx=None):
        from skimage import measure
        a0, a1, b0, b1 = cx or (s.lim[0] - .01, s.lim[1] + .01, -.02, s.lim[2]); a, b = np.arange(a0, a1, h), np.arange(b0, b1, h); V = np.pad(F(*np.meshgrid(a, b, indexing="ij")), 1, constant_values=1.); o = []
        for c in measure.find_contours(V, 0):
            c = c * h + [a0 - h, b0 - h]; q = np.r_[0, np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))]
            if q[-1] < .03: continue
            t = np.linspace(0, q[-1], max(16, int(q[-1] / ds)), endpoint=False); c = np.c_[np.interp(t, q, c[:, 0]), np.interp(t, q, c[:, 1])]
            for _ in range(3): c = (np.roll(c, 1, 0) + 4 * c + np.roll(c, -1, 0)) / 6
            e = np.roll(c, -1, 0) - np.roll(c, 1, 0); e /= np.maximum(np.linalg.norm(e, axis=1, keepdims=True), 1e-9); n = np.c_[e[:, 1], -e[:, 0]]; m = c + n * .0015; f = F(m[:, 0], m[:, 1]).mean() > F(c[:, 0], c[:, 1]).mean()
            o.append((c, n) if f else (c[::-1], -n[::-1]))                # n aponta sempre para fora da peça
        return o
    def peca(s, F, alt, r=.003, fundo=.012, g=.012, ds=.005, seg=3, cx=None):
        """Peça de contorno F < 0 e altura alt(x, v): parede, borda arredondada de raio r e face com malha de passo g."""
        from scipy.spatial import Delaunay; from skimage.measure import points_in_poly
        V, Q, I, n0 = [], [], [], 0; L_ = s.loops(F, ds, cx=cx)
        for c, n in L_:
            m = len(c); R = [(c, alt(*c.T) - r - fundo)] + [(c - n * r * (1 - np.cos(t)), None) for t in np.linspace(0, np.pi / 2, seg + 1)]; R = [(p, q if q is not None else alt(*p.T) - r + r * np.sin(t)) for (p, q), t in zip(R, np.r_[0, np.linspace(0, np.pi / 2, seg + 1)])]
            V.append(np.concatenate([np.c_[p, q] for p, q in R])); Q.append(_grid(len(R), m, False, True) + n0); I.append(np.arange((len(R) - 1) * m, len(R) * m) + n0); n0 += len(R) * m
        if not V: return None
        P = np.concatenate(V); b = np.concatenate(I); lo, hi = P[:, :2].min(0), P[:, :2].max(0); G = np.stack(np.meshgrid(np.arange(lo[0], hi[0], g), np.arange(lo[1], hi[1], g * .87), indexing="ij"), -1); G[:, 1::2, 0] += g / 2; G = G.reshape(-1, 2); G = G[F(*G.T) < -(r + .95 * g)]; B2 = np.concatenate([(c - n * (r + .5 * g))[::max(1, int(g / ds * .8))] for c, n in L_]); G = np.r_[G, B2[F(*B2.T) < -(r + .4 * g)]]                # fileira de apoio junto da borda
        den = lambda q: np.logical_xor.reduce([points_in_poly(q, P[j, :2]) for j in I])                # dentro do contorno já arredondado, descontados os furos
        w = np.r_[P[b, :2], G]; T = Delaunay(w).simplices; T = T[den(w[T].mean(1))]; idx = np.r_[b, np.arange(len(G)) + n0]; P = np.r_[P, np.c_[G, alt(*G.T)]] if len(G) else P; f = np.concatenate([idx[T]] + Q)
        q = P[f]; e1, e2 = q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]; N = np.cross(e1, e2); k = len(T); face = N[:k, 2] < 0; f[:k][face] = f[:k][face][:, ::-1]                # face para dentro do carro
        i = k
        for (c, n), qd in zip(L_, Q):
            nq = N[i:i + len(qd)]; cen = q[i:i + len(qd)].mean(1); a = np.linalg.norm(cen[:, None, :2] - c[None, ::4], axis=2).argmin(1) * 4; su = (nq[:, :2] * n[a]).sum(1) + nq[:, 2]
            if np.sum(su) < 0: f[i:i + len(qd)] = f[i:i + len(qd)][:, ::-1]
            i += len(qd)
        v = s.pt(*P.T); f = f[:, ::-1]; m = autonormal(v, f, 46); return m if m.n[P.shape[0] - max(len(G), 1):][:, 1].mean() < 0 or not len(G) else Mesh(m.v, m.f[:, ::-1], -m.n)
    def cuba(s, F, alt, fundo, cx, bisel="trim_silver", mat="black", esp=.0022, ds=.004):
        """Nicho com aro metálico, parede e fundo."""
        for c, n in s.loops(F, ds, .001 if cx else .002, cx)[:1]:
            m = len(c); pr = [(.0010, 0, 0), (-.0030, 0, .55), (-.0045, 0, .90), (-.0085, 0, 1.0)]; R = [np.c_[c + n * a, alt(*(c + n * a).T) - fundo * d] for a, _, d in pr]; o = c.mean(0); R.append(np.c_[o + (R[-1][:, :2] - o) * .5, np.zeros(m)]); R[-1][:, 2] = alt(*R[-1][:, :2].T) - fundo; P = np.concatenate(R + [[[*o, float(alt(*o)) - fundo]]]); L_ = len(R); f = _grid(L_, m, False, True); j = np.arange(m); f = np.r_[f, np.c_[(L_ - 1) * m + j, (L_ - 1) * m + (j + 1) % m, np.full(m, L_ * m)]]
            a = autonormal(s.pt(*P.T), f, 50); b = a.n[-1, 1] < 0; f2 = f if b else f[:, ::-1]; k = len(f) - m; a = autonormal(s.pt(*P.T), f2, 50); s.add(mat, a); w = _coerente(P, f, k)
            if w: f3 = f2.copy(); f3[k:] = f3[k:][:, ::-1]; a = autonormal(s.pt(*P.T), f3 if autonormal(s.pt(*P.T), f3, 50).n[-1, 1] < 0 else f3[:, ::-1], 50); s.p[mat][-1] = a
            if bisel: s.add(bisel, s.fio(np.r_[c, c[:1]] + np.r_[n, n[:1]] * .0004, alt, .0006, esp, fecha=True))
    def fio(s, xv, alt, sobe, r, seg=8, fecha=False): xv = np.asarray(xv, float); p = s.pt(xv[:, 0], xv[:, 1], alt(*xv.T) + sobe); return sweep(p[:-1] if fecha else p, r, seg, closed=fecha)
    def ponto(s, xv, alt, passo=.0068, r=.0008):
        """Costura: pontos separados que entram no material."""
        xv = np.asarray(xv, float); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(xv, axis=0), axis=1))]; o = []; ps = lambda t: np.stack([np.interp(t, d, xv[:, i]) for i in (0, 1)], -1)
        t = np.arange(.004, d[-1] - passo, passo); q = np.linspace(0, .70, 3); A = ps((t[:, None] + q * passo).ravel()); P = s.pt(A[:, 0], A[:, 1], alt(*A.T) + np.tile([-.0008, .0008, -.0008], len(t))).reshape(len(t), 3, 3); e = P[:, -1] - P[:, 0]; e /= np.linalg.norm(e, axis=1, keepdims=True); n1 = np.cross(e, [0, 1, 0]); n1 /= np.linalg.norm(n1, axis=1, keepdims=True); n2 = np.cross(e, n1)
        w = np.radians(np.arange(4) * 90); D = np.cos(w)[None, :, None] * n1[:, None] + np.sin(w)[None, :, None] * n2[:, None]; V = P[:, :, None] + r * D[:, None]; N = np.broadcast_to(D[:, None], V.shape); f = _grid(3, 4, False, True); F = (f[None] + 12 * np.arange(len(t))[:, None, None]).reshape(-1, 3); m = Mesh(V.reshape(-1, 3), F, N.reshape(-1, 3).copy())
        c = np.cross(m.v[F[:, 1]] - m.v[F[:, 0]], m.v[F[:, 2]] - m.v[F[:, 0]]); return m if (c * m.n[F[:, 0]]).sum() > 0 else Mesh(m.v, F[:, ::-1], m.n)
def suave(p, n=4):
    """Corta os cantos do polígono várias vezes: curva contínua que nunca sai do desenho."""
    p = np.asarray(p, float)
    q = np.roll(p, -1, 0); t = np.minimum(.30, .034 / np.linalg.norm(q - p, axis=1))[:, None]; p = np.stack([p * (1 - t) + q * t, p * t + q * (1 - t)], 1).reshape(-1, 2)
    for _ in range(n - 1): q = np.roll(p, -1, 0); p = np.stack([p * .75 + q * .25, p * .25 + q * .75], 1).reshape(-1, 2)
    return p
def _coerente(P, f, k):
    """Verdadeiro se a tampa do fundo (faces a partir de k) está virada ao contrário da parede vizinha."""
    a = f[k:k + 1, :2][0]; g = f[:k]; e = {(int(x), int(y)) for t in g for x, y in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0]))}; return (int(a[0]), int(a[1])) in e

def forro(k, d, half, topo, fora, espessura, lim, both):
    """Monta o forro de uma porta (d = f ou r) dos dois lados."""
    C = ficha("porta", PORTA); C = {**C, "falante": {**C["falante"], "r": C["falante"]["r"] * .82}, **C.get("tras", {})} if d == "r" else C; f = Forro(half, topo, fora, espessura, lim); u, X = f.u, f.X; l1, l2, l3 = f.lin(C["l1"]), f.lin(C["l2"]), f.lin(C["l3"]); F0 = f.F0; fr = d == "f"; comp = f.x1 - f.x0
    alm = lambda q, w, a: a * (1 - np.exp(-np.maximum(-q, 0) / w))                # almofadado: sobe rápido na borda e assenta no meio
    e = lambda x, v: f.esp(v)
    ft = lambda x, v: smax(F0(x, v), v - l1(x) + .0008, .004); fx = lambda x, v: smax(smax(F0(x, v), l1(x) - v + .0008, .002), v - l2(x) + .0008, .002); fc = lambda x, v: smax(smax(F0(x, v), l2(x) - v + .0008, .003), v - l3(x) + .0008, .003); fb = lambda x, v: smax(F0(x, v), l3(x) - v + .0008, .003)
    ht = lambda x, v: e(x, v) + .004 + alm(ft(x, v), .016, .009); hx = lambda x, v: e(x, v) + .003; hb0 = lambda x, v: e(x, v) + .002; l4 = f.lin(C["l4"]); hb = lambda x, v: hb0(x, v) + .010 * step01(.022, -.022, v - l4(x)) * step01(.0, .06, v - l3(x))                # vinco largo que desce do braço
    gm = lambda x, v: .0035 * np.abs(np.cos(np.pi * (x + C["gomos"][1] * v) / C["gomos"][0]))**.6 if C["gomos"] else 0.
    hc = lambda x, v: e(x, v) + .002 + alm(fc(x, v), .012, .007) + gm(x, v) * np.clip(-fc(x, v) / .012, 0, 1)
    # nichos: maçaneta, alto-falante, tweeter e porta-objetos
    H = C["puxador"]; px, pv, pa, pb = float(X(H["u"])), H["v"] + float(l1(X(H["u"])) - spline(PORTA["l1"])(PORTA["puxador"]["u"])) * 0, H["a"], H["b"]
    fm = {"oval": lambda x, v: np.hypot(np.maximum(np.abs(x - px) - pa + pb, 0), v - pv) - pb, "reto": lambda x, v: polygon(x, v, np.array([(px - pa, pv - pb), (px + pa, pv - pb), (px + pa, pv + pb), (px - pa, pv + pb)]), .007),
          "asa": lambda x, v: polygon(x, v, np.array([(px - pa, pv - pb * .55), (px + pa * .55, pv - pb), (px + pa, pv - pb * .7), (px + pa * .82, pv + pb), (px - pa * .8, pv + pb)]), .009)}[H["forma"]]; cm = (px - pa - .02, px + pa + .02, pv - pb - .02, pv + pb + .02)
    S = C["falante"]; g_ = np.arange(lim[0], lim[1], .002); q = F0(g_, np.full(len(g_), S["v"])) < 0; sx, sv, sr = float(g_[q].min() + S["x"]) if q.any() else 0., S["v"], S["r"]; fs = lambda x, v: np.hypot(x - sx, v - sv) - sr
    bo = C["bolso"]; b0, b1 = X(bo["u"]); vt, vm, vb = bo["v"]; fp = lambda x, v: smax(smax(np.maximum(b0 - x, x - b1), np.maximum(vt - v, v - vb), .022), F0(x, v) + .030, .02); tx, tv = float(X(.085)), .043; fw = lambda x, v: np.hypot(x - tx, v - tv) - .0185
    furo = lambda F, *g: (lambda x, v: np.max([F(x, v)] + [-(q(x, v) - .0006) for q in g], axis=0)); hh = lambda x, v: np.where(v < l1(x), ht(x, v), hx(x, v)) if False else e(x, v) + .008
    # braço de apoio
    ap = suave([(float(X(a)), b) for a, b in C["braco_v"]]); fa = lambda x, v: polygon(x, v, ap, .004); va = spline([(a, b) for a, b in sorted([p for p in C["braco_v"][:3]])]); v0 = lambda x: va(np.clip(u(x), C["braco_v"][0][0], C["braco_v"][2][0]))
    ha = lambda x, v: .104 + .042 * (lambda t: t / (1 + t**6)**(1 / 6))(np.maximum(v - v0(x), 0) / .046); ga, gb = (.68, .84) if fr else (.60, .80); gx0, gx1 = float(X(ga)), float(X(gb)); fg = lambda x, v: smax(np.maximum(gx0 - x, x - gx1), np.abs(v - v0(x) - .0305) - .0145, .012)
    fgg = lambda x, v: fg(x, v) - .004                # o que fica atrás da pega é recortado, para nada aparecer no fundo dela
    # peças
    f.add("black", f.peca(furo(lambda x, v: F0(x, v) + .003, fm, fgg, *([fs, fp, fw] if fr else [fs, fp])), lambda x, v: e(x, v) - .004, .002, .030, .030, .010, 1))
    f.add(C["topo"], f.peca(furo(ft, fm, *([fw] if fr else [])), ht, .005, .042, .011)); f.add(C["faixa"], f.peca(furo(fx, fm), hx, .0016, .036, .012)); f.add(C["centro"], f.peca(furo(fc, fm, fgg), hc, .0035, .036, .0075 if C["gomos"] else .011)); f.add("dash_hard", f.peca(furo(fb, fs, fp, fgg), hb, .003, .034, .0135))
    f.add(C["braco"], f.peca(furo(fa, fg), ha, .008, .044, .009, .005, 4)); f.cuba(fg, ha, .034, (gx0 - .02, gx1 + .02, .15, .30), None)
    f.cuba(fm, hh, .030, cm, C["bisel"]); f.cuba(fp, hb, .021, None, None, ds=.008)
    lx = px - pa * .16; al = pa * .74; f.add(C["bisel"], f.peca(lambda x, v: smax(fm(x, v) + .0055, x - lx - al * .72, .005), lambda x, v: hh(x, v) - .003 - .010 * (x - lx + al) / (2 * al), .0030, .008, .006, .004, 4, cm)); f.add("key", f.peca(lambda x, v: np.hypot(x - px - pa * .74, (v - pv) * .8) - .0062, lambda x, v: hh(x, v) - .012, .002, .012, .004, .003, 3, cm))
    # porta-objetos: parede da frente saltada, com a boca aberta para cima
    f.add("dash_hard", f.peca(lambda x, v: smax(fp(x, v) - .010, vm - v + .012 * np.exp(-((x - b0 - .06) / .05)**2), .008), lambda x, v: hb(x, v) + .030 - .018 * step01(vm, vb + .02, v), .006, .040, .014, .006, 4))
    # alto-falante: tela com furos e aro
    hs = lambda x, v: hb(x, v) + .0015 + .003 * (1 - np.clip(np.hypot(x - sx, v - sv) / sr, 0, 1)**2)
    def tela(fz, h, cx, cy, r, passo, furinho):
        f.add("dash_accent", f.peca(lambda x, v: fz(x, v) + .002, h, .0015, .008, .012, .005, 2, (cx - r - .01, cx + r + .01, cy - r - .01, cy + r + .01))); a = np.arange(-r, r, passo); G = np.stack(np.meshgrid(a, np.arange(-r, r, passo * .866), indexing="ij"), -1); G[:, 1::2, 0] += passo / 2; G = G.reshape(-1, 2); G = G[np.hypot(*G.T) < r - .008] + [cx, cy]
        w = np.radians(np.arange(6) * 60); P = (G[:, None] + furinho * np.c_[np.cos(w), np.sin(w)]).reshape(-1, 2); V = f.pt(P[:, 0], P[:, 1], h(*P.T) + .0003); F = (np.array([[0, 1, 2], [0, 2, 3], [0, 3, 4], [0, 4, 5]])[None] + 6 * np.arange(len(G))[:, None, None]).reshape(-1, 3); m = autonormal(V, F, 60); f.add("black", m if m.n[:, 1].mean() < 0 else reverse(m))
        t = np.linspace(0, 2 * np.pi, 57); f.add(C["aro"], f.fio(np.c_[cx + r * np.cos(t), cy + r * np.sin(t)], h, .0008, .0024 if r > .03 else .0014, 8, True))
    if q.any(): tela(fs, hs, sx, sv, sr, .0088, .0026)
    if fr: tela(fw, lambda x, v: ht(x, v) + .0008, tx, tv, .0185, .0050, .0015)
    # filete e costuras
    dentro = lambda x, v, m: F0(x, v) < -m
    def linha(fn, m=.012, n=160): x = np.linspace(f.x0, f.x1, n); v = fn(x); o = dentro(x, v, m) & (fm(x, v) > .004); return [np.c_[x, v][j] for j in np.split(np.arange(n), np.flatnonzero(np.diff(o.astype(int))) + 1) if o[j[0]] and len(j) > 6]
    for w in linha(l2): f.add(C["filete"], f.fio(w, hx, .0004, .0017, 8))
    for w in linha(lambda x: l1(x) - .0085): f.add(C["costura"], f.ponto(w, ht))
    for w in linha(lambda x: l2(x) + .0085) + linha(lambda x: l2(x) + .0125): f.add(C["costura"], f.ponto(w, hc))
    x = np.linspace(float(X(C["braco_v"][0][0] + .05)), gx0 - .012, 80); f.add(C["costura"], f.ponto(np.c_[x, v0(x) + .0555], ha))
    # refletor na borda de trás
    g_ = np.arange(f.x0, f.x1, .004); rx = f.x1 - .080; vv = float(l3(f.x1 - .08)) + .085; rx = min(rx, float(g_[F0(g_, np.full(len(g_), vv + .012)) < 0].max()) - .055); ff = lambda x, v: polygon(x, v, np.array([(rx - .024, vv - .0045), (rx + .024, vv - .0045), (rx + .024, vv + .0045), (rx - .024, vv + .0045)]), .003)
    f.add("red_part", f.peca(ff, lambda x, v: hb(x, v) + .002, .0012, .006, .008, .004, 2, (rx - .04, rx + .04, vv - .02, vv + .02)))
    N = f"door_{d}%s"
    f.conta = {mt: sum(len(q.f) for q in m if q is not None) for mt, m in f.p.items()}; print(d, f.conta)
    for mt, m in f.p.items(): both(k, N, mt, *[q for q in m if q is not None])
    # teclas: um conjunto para cada lado, porque só o motorista tem os quatro vidros
    larg = {"f": (.150, .078), "r": (.046, .046)}[d]; cu = float(X(C.get("teclas_u", .32 if fr else .36)))
    for lado, tc, w in (("l", C["teclas"] if fr else C["teclas_tras"], larg[0]), ("r", C["teclas_carona"] if fr else C["teclas_tras"], larg[1])):
        v = v0(cu + w / 2); c0, cx_, cv_ = [f.pt(a, b, ha(np.float64(a), np.float64(b)))[()] for a, b in ((cu, v + .040), (cu + w, v + .040), (cu, v + .006))]; alt_ = np.linalg.norm(cv_ - c0); s_ = 1 if lado == "l" else -1; m3 = np.array([1, s_, 1.])
        c0, cx_, cv_ = c0 * m3, cx_ * m3, cv_ * m3; o = cx_ if lado == "l" else c0; ex = (c0 - cx_) if lado == "l" else (cx_ - c0); ex = ex / np.linalg.norm(ex); ey = cv_ - c0; ey = ey - ex * (ey @ ex); ey /= np.linalg.norm(ey); ez = -np.cross(ex, ey)                # o eixo y do desenho é espelhado na montagem
        P = Painel([(0, 0), (w, 0), (w, alt_), (0, alt_)], .006); P.esc = 1.45; P.fundo("gloss_black", .0014); P.monta(tc if lado == "l" else [dict(m, teclas=[l[::-1] for l in m["teclas"]]) if m["tipo"] == "grade" else m for m in tc])
        for mt, m in P.em(o + ez * .0012, ex, ey, ez).items(): k.add(N % lado, mt, m)
