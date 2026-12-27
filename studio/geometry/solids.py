"""Sólidos paramétricos (torneados, varridos, extrudados) e gravação de peças."""
import numpy as np, pathlib
from sdfkit import Mesh, merge

import os; OUT = pathlib.Path(__file__).parents[1] / "workspace" / os.environ.get("STUDIO_OBRA", "")

def autonormal(v, f, angle=38):
    """Normais suaves com quebra em cantos vivos."""
    v, f = np.asarray(v, float), np.asarray(f, int)
    fn = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]); ar = np.linalg.norm(fn, axis=1); ok = ar > 1e-14
    f, fn = f[ok], fn[ok]; un = fn / np.linalg.norm(fn, axis=1, keepdims=True)
    q = np.round(v / 1e-5).astype(np.int64); _, pid = np.unique(q, axis=0, return_inverse=True); pid = pid.ravel()
    c = pid[f].ravel(); fi = np.repeat(np.arange(len(f)), 3); o = np.argsort(c, kind="stable"); cs = c[o]; st = np.r_[0, np.nonzero(np.diff(cs))[0] + 1, len(cs)]
    N = np.empty((len(c), 3)); ca = np.cos(np.radians(angle))
    for a, b in zip(st[:-1], st[1:]):
        k = o[a:b]; u = un[fi[k]]; w = fn[fi[k]]; N[k] = ((u @ u.T) > ca).astype(float) @ w
    N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-12)
    V = v[f].reshape(-1, 3); key = np.c_[pid[f].ravel(), np.round(N * 500).astype(np.int64)]
    _, i, inv = np.unique(key, axis=0, return_index=True, return_inverse=True)
    return Mesh(V[i], inv.ravel().reshape(-1, 3), N[i])

def _grid(nu, nv, wu, wv):
    i, j = np.meshgrid(np.arange(nu if wu else nu - 1), np.arange(nv if wv else nv - 1), indexing="ij"); i, j = i.ravel(), j.ravel()
    a, b, c, d = i * nv + j, ((i + 1) % nu) * nv + j, ((i + 1) % nu) * nv + (j + 1) % nv, i * nv + (j + 1) % nv
    return np.r_[np.c_[a, b, c], np.c_[a, c, d]]

def orient(m, center=None):
    c = m.v.mean(0) if center is None else np.asarray(center)
    if ((m.v[m.f].mean(1) - c) * m.n[m.f].mean(1)).sum() < 0: return Mesh(m.v, m.f[:, ::-1], -m.n)
    return m

def lathe(profile, seg=64, axis="y", closed=False, angle=38, arc=2 * np.pi):
    """Perfil [(raio, posição no eixo)] girado."""
    p = np.asarray(profile, float); full = arc > 6.28; t = np.linspace(0, arc, seg, endpoint=not full)
    R, T = np.meshgrid(np.arange(len(p)), t, indexing="ij"); r, h = p[R, 0], p[R, 1]
    c, s = r * np.cos(T), r * np.sin(T); v = {"y": np.stack([c, h, s], -1), "x": np.stack([h, c, s], -1), "z": np.stack([c, s, h], -1)}[axis].reshape(-1, 3)
    return autonormal(v, _grid(len(p), seg, closed, full), angle)

def sweep(path, r, seg=12, caps=True, up=(0, 0, 1), section=None, closed=False, angle=50):
    """Tubo ou perfil varrido por uma linha 3D."""
    p = np.asarray(path, float); n = len(p); t = np.gradient(p, axis=0) if not closed else np.roll(p, -1, 0) - np.roll(p, 1, 0)
    t /= np.maximum(np.linalg.norm(t, axis=1, keepdims=True), 1e-12); r = np.broadcast_to(r, (n,))
    a = np.linspace(0, 2 * np.pi, seg, endpoint=False); sec = np.c_[np.cos(a), np.sin(a)] if section is None else np.asarray(section, float); m = len(sec)
    u = np.cross(np.asarray(up, float), t[0]); u = u if np.linalg.norm(u) > 1e-3 else np.cross((1, 0.1, 0), t[0]); V = []
    for i in range(n):
        u = u - t[i] * (u @ t[i]); u /= np.linalg.norm(u); w = np.cross(t[i], u); V.append(p[i] + r[i] * (sec[:, :1] * u + sec[:, 1:] * w))
    v = np.concatenate(V); f = _grid(n, m, closed, True)
    if caps and not closed:
        c0, c1 = len(v), len(v) + 1; v = np.r_[v, p[:1], p[-1:]]; j = np.arange(m); k = (j + 1) % m; o = (n - 1) * m
        f = np.r_[f, np.c_[np.full(m, c0), j, k], np.c_[np.full(m, c1), o + k, o + j]]
    q = autonormal(v, f, angle); s = 0.0
    fn = np.cross(q.v[q.f[:, 1]] - q.v[q.f[:, 0]], q.v[q.f[:, 2]] - q.v[q.f[:, 0]]); s = (q.v[q.f].mean(1) * fn).sum()
    return q if s > 0 or closed and abs(s) < 1e-12 else Mesh(q.v, q.f[:, ::-1], -q.n)

def xform(m, move=(0, 0, 0), rot=None, scale=1.0):
    v, n = m.v * scale, m.n
    if rot is not None:
        ax, deg = rot; a = np.radians(deg); i, j = {"x": (1, 2), "y": (2, 0), "z": (0, 1)}[ax]; R = np.eye(3); R[i, i] = R[j, j] = np.cos(a); R[i, j] = -np.sin(a); R[j, i] = np.sin(a)
        v, n = v @ R.T, n @ R.T
    return Mesh(v + np.asarray(move, float), m.f, n)

def torno(*a, **k):
    """lathe com as faces sempre para fora, seja qual for o sentido em que o perfil foi escrito."""
    m = lathe(*a, **k); p = m.v[m.f]; n = np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0]); w = np.linalg.norm(n, axis=1); c = p.mean(1); o = (c * w[:, None]).sum(0) / w.sum()
    return m if (n * (c - o)).sum() >= 0 else Mesh(m.v, m.f[:, ::-1], -m.n)
def rbox(c, h, r=.004, n=3):
    """Caixa com cantos arredondados, leve."""
    g = []
    h = np.asarray(h, float); r = min(r, h.min() * .98); a = np.linspace(0, np.pi / 2, n + 1); q = 4 * (n + 1); V = []
    for lat in np.r_[np.linspace(-np.pi / 2, 0, n + 1), np.linspace(0, np.pi / 2, n + 1)]:
        for k in range(4):
            for b in a + k * np.pi / 2:
                d = np.array([np.cos(lat) * np.cos(b), np.cos(lat) * np.sin(b), np.sin(lat)]); s = np.array([1 if k in (0, 3) else -1, 1 if k in (0, 1) else -1, 1 if lat > 0 or (lat == 0 and len(V) >= q * (n + 1)) else -1])
                V.append(s * (h - r) + d * r)
    V = np.array(V); rows = 2 * (n + 1); f = _grid(rows, q, False, True); top = (rows - 1) * q
    f = np.r_[f, np.c_[np.zeros(q - 2, int), np.arange(1, q - 1), np.arange(2, q)], np.c_[np.full(q - 2, top), top + np.arange(1, q - 1), top + np.arange(2, q)]]
    m = autonormal(V, f, 40); fn = np.cross(m.v[m.f[:, 1]] - m.v[m.f[:, 0]], m.v[m.f[:, 2]] - m.v[m.f[:, 0]]); out = (fn * m.v[m.f].mean(1)).sum(1) > 0
    F = np.where(out[:, None], m.f, m.f[:, ::-1]); m = Mesh(m.v, F, m.n); s = np.sign((m.n * m.v).sum(1)); m.n = m.n * np.where(s == 0, 1, s)[:, None]
    return Mesh(m.v + np.asarray(c, float), m.f, m.n)

class Kit:
    """Conjunto de peças: nó -> material -> malha, com pivô e pai."""
    def __init__(s): s.parts, s.nodes = {}, {}
    def node(s, name, pivot=(0, 0, 0), parent="", **meta): s.nodes[name] = dict(pivot=[float(p) for p in pivot], parent=parent, **meta); return name
    def add(s, node, material, *meshes):
        if node not in s.nodes: s.node(node)
        ms = [m for m in meshes if m is not None and len(m.f)]
        if ms: s.parts.setdefault((node, material), []).extend(ms)
    def tuck(s, F, skip=(), margin=.026):
        """Aplica a trava contra a lataria em todas as peças, menos nas que ficam expostas por projeto."""
        from sdfkit import tuck
        for (n, mt), ms in s.parts.items():
            if n in skip or any(n.startswith(q[:-1]) for q in skip if q.endswith("*")): continue
            c = 0
            for i, m in enumerate(ms): ms[i], k = tuck(m, F, margin); c += k
            if c: print(f"  trava da lataria: {n}|{mt}: {c} pontos recolhidos")
    def save(s, name):
        import json
        OUT.mkdir(exist_ok=True); d = {}
        for (n, mt), ms in s.parts.items():
            m = merge(*ms); k = f"{n}|{mt}"; d[k + ".v"], d[k + ".f"], d[k + ".n"] = m.v.astype("f4"), m.f.astype("i4"), m.n.astype("f4")
        d["nodes"] = np.array(json.dumps(s.nodes)); np.savez(OUT / f"{name}.npz", **d); t = sum(len(d[k]) for k in d if k.endswith(".f")); print(f"{name}: {len(s.nodes)} nós, {t} triângulos")
