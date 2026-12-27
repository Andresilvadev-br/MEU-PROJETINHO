"""Projetinho Studio — kit de superfícies implícitas.

Um campo F(x, y, z) < 0 dentro do sólido. A malha é extraída, projetada de volta na
superfície exata e recebe normais analíticas: o reflexo fica liso mesmo com recortes.
"""
import numpy as np
from scipy.interpolate import PchipInterpolator, CubicSpline
from skimage import measure


# ---------- combinação ----------
def smax(a, b, k):
    """Máximo suave de classe C2: o reflexo não quebra na transição."""
    h = np.maximum(k - np.abs(a - b), 0.0) / k
    return np.maximum(a, b) + h * h * h * k / 6.0

def smin(a, b, k): return -smax(-a, -b, k)

def step01(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * t * (t * (t * 6 - 15) + 10)

def spline(pts, smooth=True):
    p = np.asarray(pts, float)
    f = CubicSpline(p[:, 0], p[:, 1], bc_type="natural") if smooth else PchipInterpolator(p[:, 0], p[:, 1])
    lo, hi = p[0, 0], p[-1, 0]
    dl, dh = float(f(lo, 1)), float(f(hi, 1))
    def g(x):
        x = np.asarray(x, float); c = np.clip(x, lo, hi)
        return f(c) + (x < lo) * (x - lo) * dl + (x > hi) * (x - hi) * dh
    return g


# ---------- primitivas ----------
def box(x, y, z, c, h, r=0.0):
    qx, qy, qz = np.abs(x - c[0]) - h[0] + r, np.abs(y - c[1]) - h[1] + r, np.abs(z - c[2]) - h[2] + r
    return np.sqrt(np.maximum(qx, 0)**2 + np.maximum(qy, 0)**2 + np.maximum(qz, 0)**2) + np.minimum(np.maximum(qx, np.maximum(qy, qz)), 0) - r

def capsule(x, y, z, a, b, r):
    a, b = np.asarray(a, float), np.asarray(b, float); d = b - a
    t = np.clip(((x - a[0]) * d[0] + (y - a[1]) * d[1] + (z - a[2]) * d[2]) / max(d @ d, 1e-12), 0, 1)
    return np.sqrt((x - a[0] - t * d[0])**2 + (y - a[1] - t * d[1])**2 + (z - a[2] - t * d[2])**2) - r

def tube(x, y, z, pts, r, k=0.004):
    out = None
    for a, b in zip(pts[:-1], pts[1:]):
        c = capsule(x, y, z, a, b, r)
        out = c if out is None else smin(out, c, k)
    return out

def cyl(x, y, z, c, axis, r, h, rd=0.003):
    p = [x - c[0], y - c[1], z - c[2]]; a = "xyz".index(axis); o = [i for i in range(3) if i != a]
    dr, dh = np.sqrt(p[o[0]]**2 + p[o[1]]**2) - r + rd, np.abs(p[a]) - h + rd
    return np.minimum(np.maximum(dr, dh), 0) + np.sqrt(np.maximum(dr, 0)**2 + np.maximum(dh, 0)**2) - rd

def torus(x, y, z, c, axis, R, r):
    p = [x - c[0], y - c[1], z - c[2]]; a = "xyz".index(axis); o = [i for i in range(3) if i != a]
    return np.sqrt((np.sqrt(p[o[0]]**2 + p[o[1]]**2) - R)**2 + p[a]**2) - r

def polygon(u, v, verts, r=0.0):
    """Distância com sinal a um polígono 2D, cantos arredondados por r."""
    P = np.asarray(verts, float); n = len(P)
    d = np.full(np.shape(u), 1e9); s = np.ones(np.shape(u))
    for i in range(n):
        a, b = P[i], P[i - 1]; e = b - a; wx, wy = u - a[0], v - a[1]
        t = np.clip((wx * e[0] + wy * e[1]) / max(e @ e, 1e-12), 0, 1)
        d = np.minimum(d, (wx - e[0] * t)**2 + (wy - e[1] * t)**2)
        c1, c2, c3 = v >= a[1], v < b[1], e[0] * wy > e[1] * wx
        s = np.where((c1 & c2 & c3) | (~c1 & ~c2 & ~c3), -s, s)
    return s * np.sqrt(d) - r

def curve(pts, n=10):
    """Polilinha densa passando pelos pontos (Catmull-Rom centrípeta por comprimento)."""
    p = np.asarray(pts, float); t = np.r_[0, np.cumsum(np.sqrt(np.linalg.norm(np.diff(p, axis=0), axis=1)))]
    return CubicSpline(t, p, bc_type="natural")(np.linspace(0, t[-1], (len(p) - 1) * n + 1))


# ---------- malha ----------
class Mesh:
    def __init__(s, v, f, n=None): s.v, s.f, s.n = np.asarray(v, float).reshape(-1, 3), np.asarray(f, int).reshape(-1, 3), n
    def copy(s): return Mesh(s.v.copy(), s.f.copy(), None if s.n is None else s.n.copy())
    def compact(s):
        used = np.unique(s.f); m = np.full(len(s.v), -1); m[used] = np.arange(len(used))
        return Mesh(s.v[used], m[s.f], None if s.n is None else s.n[used])
    def where(s, keep_face): return Mesh(s.v, s.f[keep_face], s.n).compact()
    def centers(s): return s.v[s.f].mean(1)

def gradient(F, v, e=8e-4):
    g = np.empty_like(v)
    for i in range(3):
        d = np.zeros(3); d[i] = e
        g[:, i] = (F(*(v + d).T) - F(*(v - d).T)) / (2 * e)
    return g

def normals(F, v):
    g = gradient(F, v); return g / np.maximum(np.linalg.norm(g, axis=1, keepdims=True), 1e-9)

def project(F, v, it=3, lock_y0=False):
    v = v.copy(); on = np.abs(v[:, 1]) < 1e-6
    for _ in range(it):
        g = gradient(F, v); s = F(*v.T) / np.maximum((g * g).sum(1), 1e-6)
        s = np.clip(s, -0.01, 0.01); v -= s[:, None] * g
        if lock_y0: v[on, 1] = 0
    return v

def mesh(F, lo, hi, h, half=False):
    """Extrai F=0 na caixa [lo, hi]. half: y começa exatamente em 0 para depois espelhar."""
    ax = [np.arange(lo[i], hi[i] + h, h) for i in range(3)]
    if half: ax[1] = np.arange(0, hi[1] + h, h)
    nx = len(ax[0]); vol = np.empty([len(a) for a in ax], np.float32)
    Y, Z = np.meshgrid(ax[1], ax[2], indexing="ij")
    for i in range(0, nx, 16):
        xs = ax[0][i:i + 16]
        vol[i:i + 16] = F(np.broadcast_to(xs[:, None, None], (len(xs),) + Y.shape), Y[None], Z[None])
    v, f, _, _ = measure.marching_cubes(vol, 0.0, spacing=(h, h, h))
    v = v + [ax[0][0], ax[1][0], ax[2][0]]
    v = project(F, v, lock_y0=half); f = f[:, ::-1]
    n = normals(F, v)
    if half: on = np.abs(v[:, 1]) < 1e-6; n[on, 1] = 0; n /= np.linalg.norm(n, axis=1, keepdims=True)
    m = Mesh(v, f, n)
    fn = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]])
    if (fn * n[f].mean(1)).sum() < 0: m.f = m.f[:, ::-1]
    return clean(m)

def clean(m):
    a = np.linalg.norm(np.cross(m.v[m.f[:, 1]] - m.v[m.f[:, 0]], m.v[m.f[:, 2]] - m.v[m.f[:, 0]]), axis=1)
    return m.where(a > 1e-12)

def cut(m, field, F=None, level=0.0):
    """Divide a malha na curva field = level. Retorna (dentro, fora)."""
    s = field(*m.v.T) - level
    s = np.where(np.abs(s) < 1e-7, 1e-7, s); pos = s > 0
    fp = pos[m.f]; k = fp.sum(1); mix = (k > 0) & (k < 3)
    if not mix.any():
        return m.where(k == 0), m.where(k == 3)
    T = m.f[mix]; P = pos[T]
    lone_pos = P.sum(1) == 1
    idx = np.where(lone_pos, P.argmax(1), (~P).argmax(1))
    r = np.arange(len(T)); A = T[r, idx]; B = T[r, (idx + 1) % 3]; C = T[r, (idx + 2) % 3]
    E = np.sort(np.r_[np.c_[A, B], np.c_[A, C]], axis=1)
    U, inv = np.unique(E, axis=0, return_inverse=True); inv = inv.ravel()
    a, b = m.v[U[:, 0]], m.v[U[:, 1]]; sa, sb = s[U[:, 0]], s[U[:, 1]]
    t0, t1 = np.zeros(len(U)), np.ones(len(U)); t = sa / (sa - sb)
    for _ in range(5):
        p = a + (b - a) * t[:, None]; q = field(*p.T) - level
        same = (q > 0) == (sa > 0); t0 = np.where(same, t, t0); t1 = np.where(same, t1, t)
        t = 0.5 * (t0 + t1)
    p = a + (b - a) * t[:, None]
    y0 = (np.abs(a[:, 1]) < 1e-6) & (np.abs(b[:, 1]) < 1e-6)
    if F is not None:
        g = gradient(F, p); p = p - np.clip(F(*p.T) / np.maximum((g * g).sum(1), 1e-6), -.004, .004)[:, None] * g
        nn = normals(F, p)
    else:
        nn = m.n[U[:, 0]] * (1 - t[:, None]) + m.n[U[:, 1]] * t[:, None]; nn /= np.linalg.norm(nn, axis=1, keepdims=True)
    p[y0, 1] = 0; nn[y0, 1] = 0
    base = len(m.v); AB = base + inv[:len(T)]; AC = base + inv[len(T):]
    V, N = np.r_[m.v, p], np.r_[m.n, nn]
    tip = np.c_[A, AB, AC]; quad = np.r_[np.c_[AB, B, C], np.c_[AB, C, AC]]
    pin = np.r_[m.f[k == 3], tip[lone_pos], quad[np.r_[~lone_pos, ~lone_pos]]]
    neg = np.r_[m.f[k == 0], tip[~lone_pos], quad[np.r_[lone_pos, lone_pos]]]
    return clean(Mesh(V, neg, N).compact()), clean(Mesh(V, pin, N).compact())

def split(m, field, F, gap=0.0035):
    """Separa em dois painéis deixando uma folga real entre eles."""
    a, rest = cut(m, field, F, -gap / 2); _, b = cut(rest, field, F, gap / 2)
    return a, b

def boundary(m, skip_y0=True):
    E = np.r_[m.f[:, [0, 1]], m.f[:, [1, 2]], m.f[:, [2, 0]]]; S = np.sort(E, 1)
    _, i, c = np.unique(S, axis=0, return_index=True, return_counts=True); B = E[i[c == 1]]
    if skip_y0: B = B[~((np.abs(m.v[B[:, 0], 1]) < 1e-6) & (np.abs(m.v[B[:, 1], 1]) < 1e-6))]
    return B

def hem(m, depth=0.012, radius=0.0016):
    """Dobra a borda para dentro, com um pequeno raio que pega a luz como chapa estampada."""
    B = boundary(m)
    if len(B) == 0: return m
    ids = np.unique(B); mp = np.full(len(m.v), -1); mp[ids] = np.arange(len(ids))
    out = np.zeros((len(ids), 3))                       # direção tangente para fora do painel
    d = m.v[B[:, 1]] - m.v[B[:, 0]]; o = np.cross(d, m.n[B[:, 0]])
    np.add.at(out, mp[B[:, 0]], o); np.add.at(out, mp[B[:, 1]], o)
    n = m.n[ids]; out -= (out * n).sum(1, keepdims=True) * n
    for _ in range(4):                                  # a direção de cada ponto acompanha a dos vizinhos: aresta curtinha do corte não entorta mais a dobra
        s = out * .5; a, b = mp[B[:, 0]], mp[B[:, 1]]; np.add.at(s, a, out[b] * .25); np.add.at(s, b, out[a] * .25); out = s
    out -= (out * n).sum(1, keepdims=True) * n
    out /= np.maximum(np.linalg.norm(out, axis=1, keepdims=True), 1e-12); p = m.v[ids]
    V, N, Fc = [m.v], [m.n], [m.f]; base = len(m.v)
    prev = ids[mp[B]]
    rings = [(np.pi / 6 * i) for i in (1, 2, 3)]
    for a in rings:
        V.append(p + out * radius * np.sin(a) * .6 - n * radius * (1 - np.cos(a))); N.append(n * np.cos(a) + out * np.sin(a))
        cur = base + mp[B]; Fc += [np.c_[prev[:, 1], prev[:, 0], cur[:, 0]], np.c_[prev[:, 1], cur[:, 0], cur[:, 1]]]
        prev = cur; base += len(ids)
    V.append(p + out * radius * .6 - n * depth); N.append(out); cur = base + mp[B]
    Fc += [np.c_[prev[:, 1], prev[:, 0], cur[:, 0]], np.c_[prev[:, 1], cur[:, 0], cur[:, 1]]]
    return Mesh(np.concatenate(V), np.concatenate(Fc), np.concatenate(N))

def mirror(m, weld=True):
    k = np.abs(m.v[:, 1]) < 1e-6 if weld else np.zeros(len(m.v), bool)
    v2, n2 = m.v * [1, -1, 1], m.n * [1, -1, 1]; idx = np.arange(len(m.v)) + len(m.v); idx[k] = np.nonzero(k)[0]
    return Mesh(np.r_[m.v, v2], np.r_[m.f, idx[m.f][:, ::-1]], np.r_[m.n, n2]).compact()

def flip_y(m): return Mesh(m.v * [1, -1, 1], m.f[:, ::-1], m.n * [1, -1, 1])

def merge(*ms):
    ms = [m for m in ms if m is not None and len(m.f)]; o = np.cumsum([0] + [len(m.v) for m in ms])
    return Mesh(np.concatenate([m.v for m in ms]), np.concatenate([m.f + a for m, a in zip(ms, o)]), np.concatenate([m.n for m in ms]))

def offset(m, d): return Mesh(m.v + m.n * d, m.f, m.n)

def reverse(m): return Mesh(m.v, m.f[:, ::-1], -m.n)

def subdivide(m, F, clip=.002):
    """Divide cada triângulo em quatro e encosta os pontos novos na superfície exata."""
    E = np.sort(np.r_[m.f[:, [0, 1]], m.f[:, [1, 2]], m.f[:, [2, 0]]], 1); U, inv = np.unique(E, axis=0, return_inverse=True); inv = inv.ravel(); n = len(m.f)
    p = (m.v[U[:, 0]] + m.v[U[:, 1]]) / 2; y0 = np.abs(p[:, 1]) < 1e-6; g = gradient(F, p); p = p - np.clip(F(*p.T) / np.maximum((g * g).sum(1), 1e-6), -clip, clip)[:, None] * g; q = normals(F, p); p[y0, 1] = 0; q[y0, 1] = 0; q /= np.linalg.norm(q, axis=1, keepdims=True)
    b = len(m.v); ab, bc, ca = b + inv[:n], b + inv[n:2 * n], b + inv[2 * n:]; f = m.f
    return Mesh(np.r_[m.v, p], np.r_[np.c_[f[:, 0], ab, ca], np.c_[ab, f[:, 1], bc], np.c_[ca, bc, f[:, 2]], np.c_[ab, bc, ca]], np.r_[m.n, q])

def tuck(m, F, margin=.026, zmin=.32):
    """Impede que peças internas atravessem a lataria: o que passar da margem volta para dentro."""
    v = m.v.copy(); a = np.c_[v[:, 0], np.abs(v[:, 1]), v[:, 2]]; d = F(*a.T); on = (d > -margin) & (v[:, 2] > zmin)
    if not on.any(): return m, 0
    for _ in range(3):
        g = gradient(F, a[on]); q = (g * g).sum(1); a[on] -= g * (np.minimum(np.maximum(F(*a[on].T) + margin, 0) / np.maximum(q, .15), .03) * (q > .04))[:, None]      # onde o campo não aponta para fora, não mexe: sem isso o ponto dispara
    v[on] = np.c_[a[on, 0], np.maximum(a[on, 1], 0) * np.where(v[on, 1] < 0, -1, 1), a[on, 2]]; return Mesh(v, m.f, m.n), int(on.sum())

def refine(m, F, ang=16., lmin=.0016, passes=2, clip=.004):
    """Afina a malha só nas quinas: divide as arestas em que a normal vira mais que ang graus e encosta os pontos na superfície exata.
    Sem isso a quina arredondada fica com menos de um ponto por raio e o reflexo serrilha."""
    for _ in range(passes):
        T = m.f; n = len(T); E = np.sort(np.r_[T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]], 1); U, inv = np.unique(E, axis=0, return_inverse=True); inv = inv.ravel()
        on = ((m.n[U[:, 0]] * m.n[U[:, 1]]).sum(1) < np.cos(np.radians(ang))) & (np.linalg.norm(m.v[U[:, 0]] - m.v[U[:, 1]], axis=1) > lmin)
        if not on.any(): break
        p = (m.v[U[on, 0]] + m.v[U[on, 1]]) / 2; y0 = (np.abs(m.v[U[on, 0], 1]) < 1e-6) & (np.abs(m.v[U[on, 1], 1]) < 1e-6)
        for _ in range(2): g = gradient(F, p); p = p - np.clip(F(*p.T) / np.maximum((g * g).sum(1), 1e-6), -clip, clip)[:, None] * g
        q = normals(F, p); p[y0, 1] = 0; q[y0, 1] = 0; q /= np.maximum(np.linalg.norm(q, axis=1, keepdims=True), 1e-9)
        idx = np.full(len(U), -1); idx[on] = len(m.v) + np.arange(on.sum()); M = np.c_[idx[inv[:n]], idx[inv[n:2 * n]], idx[inv[2 * n:]]]; k = (M >= 0).sum(1); out = [T[k == 0]]
        s = k == 3; a, b, c = T[s].T; ab, bc, ca = M[s].T; out += [np.c_[a, ab, ca], np.c_[ab, b, bc], np.c_[ca, bc, c], np.c_[ab, bc, ca]]
        for r in range(3):                       # gira o triângulo para a aresta marcada ser a primeira
            t, e = np.roll(T, -r, 1), np.roll(M, -r, 1); s = (k == 1) & (e[:, 0] >= 0); a, b, c = t[s].T; x = e[s, 0]; out += [np.c_[a, x, c], np.c_[x, b, c]]
            s = (k == 2) & (e[:, 2] < 0); a, b, c = t[s].T; x, y = e[s, 0], e[s, 1]; out += [np.c_[x, b, y], np.c_[a, x, y], np.c_[a, y, c]]
        m = clean(Mesh(np.r_[m.v, p], np.concatenate(out), np.r_[m.n, q]))
    return m
