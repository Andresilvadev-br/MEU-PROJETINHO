"""Projetinho Wheel Studio — pneu. A banda é montada bloco a bloco: cada costela tem seus sulcos, com paredes e fundo de verdade.
O mesmo desenho roda no jogo (game/modules/garage/tire_mesh.gd), que monta qualquer medida na hora; os números vêm de game/parts/tires/desenhos.json."""
import json, pathlib, numpy as np
from sdfkit import Mesh, merge
from solids import autonormal, _grid
DES = json.load(open(pathlib.Path(__file__).parents[2] / "game/parts/tires/desenhos.json", encoding="utf8"))

def perfil(larg, perf, aro, tala):
    """Lateral de fora para dentro: talão encostado na aba, filete do talão, protetor de aro, flanco e ombro. [(raio, y)]"""
    rr = aro * .0127; R = rr + larg * perf * 1e-5; H = R - rr; b = tala * .0127; S = max(larg * .000515, b + .006); yb = b + .0004
    T = larg * .00047 if larg < 260 else larg * .00048                            # meia largura da banda no solo
    q = [(rr + .0125, yb), (rr + .0185, yb + .0040), (rr + .0205, yb + .0062), (rr + .0225, yb + .0060)]
    fl = lambda t: S - (S - yb - .006) * np.clip((.46 - t) / .30, 0, 1)**2 - (S - T * .985) * np.clip((t - .56) / .40, 0, 1)**2.2
    for t in (.24, .27, .285, .30, .315, .33, .40, .47, .54, .61, .68, .75, .81, .86):
        if H * (1 - t) > .0186: q.append((rr + H * t, fl(t) + (.0011 if t in (.285, .30) else 0)))
    return rr, R, T, [(r, y) for r, y in q if r > rr + .0225 or r <= rr + .0226]
def coroa(R, T, y):
    """Raio da banda: quase reta no meio e arredondada no ombro."""
    u = np.abs(y) / T; return R - .0016 * u**2 - .0090 * np.clip((u - .80) / .20, 0, 1)**2.4
def banda(des, R, T, voltas=None):
    d = DES[des]; n = d["passos"]; P = 2 * np.pi / n; V, F, o = [], [], 0; sg = d.get("sulcos"); prof = d["prof"]
    def quad(a, b, c, e):
        nonlocal o; V.append(np.stack([a, b, c, e], 1).reshape(-1, 3)); k = len(a); i = np.arange(k) * 4 + o; F.append(np.r_[np.c_[i, i + 1, i + 2], np.c_[i, i + 2, i + 3]]); o += 4 * k
    pt = lambda y, a, dp: np.stack([(coroa(R, T, y) - dp) * np.cos(a), np.broadcast_to(y, np.shape(a)), (coroa(R, T, y) - dp) * np.sin(a)], -1)
    K = np.arange(n) * P; cortes = [(-1.0, -1.0)] + [(c - w / 2, c + w / 2) for c, w in sg] + [(1.0, 1.0)]
    for j, (c, w) in enumerate(sg):                                              # canais em volta do pneu: fundo e paredes
        y0, y1 = (c - w / 2) * T, (c + w / 2) * T; m = n * 3; a = np.arange(m) * 2 * np.pi / m; b = a + 2 * np.pi / m; q = .0012; pr = prof
        for ya, da, yb, db in ((y0, 0, y0 + q, pr), (y0 + q, pr, y1 - q, pr), (y1 - q, pr, y1, 0)): quad(pt(ya, a, da), pt(yb, a, db), pt(yb, b, db), pt(ya, b, da))
    for j, c in enumerate(d["costelas"]):
        y0, y1 = cortes[j][1] * T, cortes[j + 1][0] * T; ny = c.get("ny", 4); ys = np.linspace(y0, y1, ny + 1); e = c.get("incl", 0.) * P; f0 = c.get("fase", 0.) * P; arco = c.get("arco", 0.)
        t = (ys - y0) / (y1 - y0); desl = f0 + e * t + arco * P * np.sin(np.pi * t)      # inclinação e curva do sulco ao longo da costela
        L = c["cortes"]; bordas = sorted([(p, w, dd, lim) for p, w, dd, lim in L]); xs = [0.0]; dep = []
        for p, w, dd, lim in bordas: xs += [p - w / 2, p + w / 2]; dep += [None, (dd, lim)]
        xs.append(1.0); dep.append(None); D = np.zeros((ny, len(dep)))
        for i, q in enumerate(dep):
            if q:
                for k in range(ny):
                    if q[1][0] - 1e-6 <= (k + .5) / ny <= q[1][1] + 1e-6: D[k, i] = q[0]
        xa = np.array(xs) * P
        for i in range(len(dep)):
            sub = max(1, round((xs[i + 1] - xs[i]) * P * R / .013)); xx = np.linspace(xa[i], xa[i + 1], sub + 1)
            for k in range(ny):
                dp = D[k, i]
                for u in range(sub):
                    A = lambda y, dy, x: pt(y, K + x + dy, dp); quad(A(ys[k], desl[k], xx[u]), A(ys[k + 1], desl[k + 1], xx[u]), A(ys[k + 1], desl[k + 1], xx[u + 1]), A(ys[k], desl[k], xx[u + 1]))
                    for kk, yy, dy, vz in ((k, ys[k], desl[k], -1), (k + 1, ys[k + 1], desl[k + 1], 1)):      # paredes para as costelas e linhas vizinhas
                        viz = D[k + vz, i] if 0 <= k + vz < ny else (0. if (j == 0 and vz < 0) or (j == len(d["costelas"]) - 1 and vz > 0) else dp)
                        if viz < dp - 1e-6:
                            a, b = (pt(yy, K + xx[u] + dy, viz), pt(yy, K + xx[u] + dy, dp)), (pt(yy, K + xx[u + 1] + dy, viz), pt(yy, K + xx[u + 1] + dy, dp)); quad(a[0], b[0], b[1], a[1]) if vz < 0 else quad(a[0], a[1], b[1], b[0])
                ant = D[k, i - 1] if i else D[k, -1]
                if abs(ant - dp) > 1e-6:
                    x = xa[i]; a = (pt(ys[k], K + x + desl[k], ant), pt(ys[k + 1], K + x + desl[k + 1], ant), pt(ys[k + 1], K + x + desl[k + 1], dp), pt(ys[k], K + x + desl[k], dp)); quad(*a)
    v, f = np.concatenate(V), np.concatenate(F); return v, f
def pneu(larg, perf, aro, tala, des="rua", seg=192):
    rr, R, T, q = perfil(larg, perf, aro, tala); r1 = float(coroa(R, T, T)); q = q + [(r1 - .0065, T * 1.002 + .0012), (r1 - .0022, T * 1.002 + .0004), (r1, T)]
    lados = []
    for sg in (1, -1):
        p = np.array(q); t = np.linspace(0, 2 * np.pi, seg, endpoint=False); v = np.stack([p[:, :1] * np.cos(t), np.repeat(sg * p[:, 1:], seg, 1), p[:, :1] * np.sin(t)], -1).reshape(-1, 3); f = _grid(len(p), seg, False, True); m = autonormal(v, f, 40)
        lados.append(m if (m.n[:, 1] * sg).sum() > 0 else Mesh(m.v, m.f[:, ::-1], -m.n))
    v, f = banda(des, R, T); fn = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]); m = autonormal(v, f, 28)
    return merge(*lados), m, dict(rr=rr, R=R, T=T, q=q)
