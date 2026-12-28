"""placa.py <arquivo.py | -c código> args: roda um gerador do Studio com as superfícies calculadas na placa de vídeo (mesma precisão dupla).
Função que a placa não sabe calcular volta sozinha para o processador. PLACA_LOG=1 mostra quais."""
import sys, os, runpy, time, collections; t0 = time.time()
GEO = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "geometry"); sys.path.insert(0, GEO)
import numpy as np, sdfkit as S
from skimage import measure
import skimage.measure.pnpoly, skimage.measure._find_contours, scipy.ndimage, scipy.signal
sys.path.append(os.path.join(os.path.dirname(GEO), "..", ".tools", "venv-ai", "Lib", "site-packages"))
import torch
DV = torch.device("cuda"); D = torch.float64; NOPE = collections.Counter(); RUIM = set(); T = collections.Counter()
class Volta(Exception): pass
def tt(a):
    if isinstance(a, G): return a.t
    if torch.is_tensor(a): return a
    if isinstance(a, (bool, int, float)): return a
    if isinstance(a, np.generic): return a.item()
    if isinstance(a, np.ndarray):
        if a.dtype == object: raise Volta("object")
        if a.ndim == 0: return a.item()
        a = np.ascontiguousarray(a); r = torch.from_numpy(a if a.flags.writeable else a.copy()).to(DV); return r.to(D) if r.dtype in (torch.float32,) else r
    if isinstance(a, (list, tuple)) and not any(isinstance(q, G) for q in a): return tt(np.asarray(a))
    raise Volta(type(a).__name__)
def ten(a, ref=None): a = tt(a); return a if torch.is_tensor(a) else torch.as_tensor(a, device=DV, dtype=torch.bool if isinstance(a, bool) else D)
def par(f): return lambda a, b: G(f(ten(a), ten(b)))
def um(f): return lambda a: G(f(ten(a)))
def pot(a, b):
    a, b = tt(a), tt(b)
    if b == 2 if not torch.is_tensor(b) else False: return G(a * a)
    return G(torch.pow(ten(a), b))
U = dict(add=lambda a, b: G(tt(a) + tt(b)), subtract=lambda a, b: G(tt(a) - tt(b)), multiply=lambda a, b: G(tt(a) * tt(b)), divide=lambda a, b: G(tt(a) / tt(b)), true_divide=lambda a, b: G(tt(a) / tt(b)), power=pot,
    float_power=pot, maximum=par(torch.maximum), minimum=par(torch.minimum), hypot=par(torch.hypot), arctan2=par(torch.atan2), greater=lambda a, b: G(ten(a) > ten(b)), less=lambda a, b: G(ten(a) < ten(b)), greater_equal=lambda a, b: G(ten(a) >= ten(b)),
    less_equal=lambda a, b: G(ten(a) <= ten(b)), equal=lambda a, b: G(ten(a) == ten(b)), not_equal=lambda a, b: G(ten(a) != ten(b)), logical_and=par(torch.logical_and), logical_or=par(torch.logical_or), logical_xor=par(torch.logical_xor), bitwise_and=par(torch.bitwise_and),
    bitwise_or=par(torch.bitwise_or), bitwise_xor=par(torch.bitwise_xor), logical_not=um(torch.logical_not), invert=um(torch.bitwise_not), negative=um(torch.neg), positive=um(lambda a: a), absolute=um(torch.abs), fabs=um(torch.abs), sqrt=um(torch.sqrt), square=um(lambda a: a * a),
    sin=um(torch.sin), cos=um(torch.cos), tan=um(torch.tan), exp=um(torch.exp), log=um(torch.log), tanh=um(torch.tanh), arctan=um(torch.atan), arcsin=um(torch.asin), arccos=um(torch.acos), floor=um(torch.floor), ceil=um(torch.ceil), rint=um(torch.round), sign=um(torch.sign),
    remainder=lambda a, b: G(torch.remainder(ten(a), ten(b))), mod=lambda a, b: G(torch.remainder(ten(a), ten(b))), isfinite=um(torch.isfinite), isnan=um(torch.isnan))
FN = {}
def fn(*fs):
    def d(g): [FN.__setitem__(f, g) for f in fs]; return g
    return d
@fn(np.where)
def _(c, a, b): return G(torch.where(ten(c).bool(), ten(a), ten(b)))
@fn(np.clip)
def _(x, a=None, b=None, **k):
    a, b = k.get("a_min", a), k.get("a_max", b); r = ten(x)
    if a is not None: r = torch.maximum(r, ten(a))
    if b is not None: r = torch.minimum(r, ten(b))
    return G(r)
@fn(np.interp)
def _(x, xp, fp, left=None, right=None, period=None):
    if left is not None or right is not None or period is not None: raise Volta("interp")
    x, xp, fp = ten(x), ten(xp), ten(fp); i = torch.clamp(torch.searchsorted(xp, x.contiguous(), right=True), 1, len(xp) - 1); a, b = xp[i - 1], xp[i]; r = fp[i - 1] + (fp[i] - fp[i - 1]) * ((x - a) / (b - a)); return G(torch.where(x <= xp[0], fp[0], torch.where(x >= xp[-1], fp[-1], r)))
@fn(np.shape)
def _(a): return tuple(a.t.shape)
@fn(np.ndim)
def _(a): return a.t.ndim
@fn(np.size)
def _(a, axis=None): return a.t.numel()
@fn(np.broadcast_to)
def _(a, s, subok=False): return G(ten(a).expand(s))
@fn(np.broadcast_arrays)
def _(*a, **k): return tuple(G(q) for q in torch.broadcast_tensors(*[ten(q) for q in a]))
@fn(np.zeros_like)
def _(a, *q, **k): return G(torch.zeros_like(a.t))
@fn(np.ones_like)
def _(a, *q, **k): return G(torch.ones_like(a.t))
@fn(np.full_like)
def _(a, v, *q, **k): return G(torch.full_like(a.t, tt(v)))
@fn(np.stack)
def _(a, axis=0, **k): return G(torch.stack(torch.broadcast_tensors(*[ten(q) for q in a]), axis))
@fn(np.concatenate)
def _(a, axis=0, **k): return G(torch.cat([ten(q) for q in a], axis))
def red(f): return lambda a, axis=None, **k: G(f(ten(a), axis) if axis is not None else f(ten(a), tuple(range(ten(a).ndim))))
FN[np.max] = FN[np.amax] = red(torch.amax); FN[np.min] = FN[np.amin] = red(torch.amin); FN[np.sum] = red(lambda t, a: torch.sum(t, a)); FN[np.mean] = red(lambda t, a: torch.mean(t, a)); FN[np.ravel] = lambda a, **k: G(a.t.reshape(-1)); FN[np.reshape] = lambda a, s, **k: G(a.t.reshape(s)); FN[np.any] = lambda a, axis=None, **k: G(a.t.bool().any() if axis is None else a.t.bool().any(axis)); FN[np.all] = lambda a, axis=None, **k: G(a.t.bool().all() if axis is None else a.t.bool().all(axis)); FN[np.copy] = lambda a, **k: G(a.t.clone())
class G(np.lib.mixins.NDArrayOperatorsMixin):
    __slots__ = ("t",); __array_priority__ = 1000
    def __init__(s, t): s.t = t
    shape = property(lambda s: tuple(s.t.shape)); ndim = property(lambda s: s.t.ndim); size = property(lambda s: s.t.numel()); T = property(lambda s: G(s.t.permute(*range(s.t.ndim - 1, -1, -1)))); dtype = property(lambda s: np.dtype(bool) if s.t.dtype == torch.bool else np.dtype(float))
    def __len__(s): return len(s.t)
    def __iter__(s): return (G(q) for q in s.t.unbind(0))
    def __bool__(s): return bool(s.t)
    def __float__(s): return float(s.t)
    def _i(s, k): return tuple(s._i(q) for q in k) if isinstance(k, tuple) else (ten(k) if isinstance(k, (G, np.ndarray, list)) else k)
    def __getitem__(s, k): return G(s.t[s._i(k)])
    def __setitem__(s, k, v): v = tt(v); s.t[s._i(k)] = v if not torch.is_tensor(v) or v.dtype == s.t.dtype else v.to(s.t.dtype)
    def __array__(s, *a, **k): raise Volta("__array__")
    def __array_ufunc__(s, u, m, *a, **k):
        if m == "reduce" and u in (np.maximum, np.minimum, np.add) and not set(k) - {"axis"}: return FN[{"maximum": np.max, "minimum": np.min, "add": np.sum}[u.__name__]](a[0], axis=k.get("axis", 0))
        if m != "__call__" or k or u.__name__ not in U: raise Volta(u.__name__ + "." + m + str(list(k)))
        return U[u.__name__](*a)
    def __array_function__(s, f, ts, a, k):
        if f not in FN: raise Volta(f.__name__)
        return FN[f](*a, **k)
    def __getattr__(s, n):
        q = dict(astype=lambda d=None, **k: G(s.t.to(D) if d in (float, np.float64, np.float32) else s.t.bool() if d is bool else s.t.to(torch.int64)), copy=lambda *a: G(s.t.clone()), reshape=lambda *a: G(s.t.reshape(*a)), ravel=lambda: G(s.t.reshape(-1)), sum=lambda axis=None, **k: FN[np.sum](s, axis), max=lambda axis=None, **k: FN[np.max](s, axis), min=lambda axis=None, **k: FN[np.min](s, axis), mean=lambda axis=None, **k: FN[np.mean](s, axis), any=lambda axis=None: FN[np.any](s, axis), all=lambda axis=None: FN[np.all](s, axis), clip=lambda a=None, b=None: FN[np.clip](s, a, b)).get(n)
        if q is None: raise Volta("." + n)
        return q
# ---------- substitutos que entendem os dois mundos
_sp, _pg = S.spline, S.polygon
def spline(pts, smooth=True):
    g0 = _sp(pts, smooth); p = np.asarray(pts, float); f = S.CubicSpline(p[:, 0], p[:, 1], bc_type="natural") if smooth else S.PchipInterpolator(p[:, 0], p[:, 1]); lo, hi = p[0, 0], p[-1, 0]; dl, dh = float(f(lo, 1)), float(f(hi, 1)); q = []
    def g(x):
        if not isinstance(x, G): return g0(x)
        if not q: q.extend((ten(f.x), ten(f.c)))
        X, C = q; x = x.t.to(D); c = x.clamp(lo, hi); i = torch.clamp(torch.searchsorted(X, c.contiguous(), right=True) - 1, 0, len(X) - 2); d = c - X[i]
        return G(((C[0][i] * d + C[1][i]) * d + C[2][i]) * d + C[3][i] + torch.clamp(x - lo, max=0) * dl + torch.clamp(x - hi, min=0) * dh)
    return g
def polygon(u, v, verts, r=0.0):
    if not (isinstance(u, G) or isinstance(v, G)): return _pg(u, v, verts, r)
    u, v = torch.broadcast_tensors(ten(u), ten(v)); P = np.asarray(verts, float); d = torch.full(u.shape, 1e18, dtype=D, device=DV); s = torch.zeros(u.shape, dtype=torch.bool, device=DV)
    ids = range(len(P)); n = u.numel()
    if len(P) > 24 and n > 2000:                         # arestas que comprovadamente não mudam nem a distância nem o lado ficam de fora
        q = torch.stack([u.min(), u.max(), v.min(), v.max()]).tolist(); c = np.array([(q[0] + q[1]) / 2, (q[2] + q[3]) / 2]); mr = np.hypot(q[1] - q[0], q[3] - q[2]) / 2
        A_, B_ = P, np.roll(P, 1, 0); e = B_ - A_; tt_ = np.clip(((c - A_) * e).sum(1) / np.maximum((e * e).sum(1), 1e-12), 0, 1); dc = np.linalg.norm(c - A_ - e * tt_[:, None], axis=1)
        ids = np.flatnonzero((dc <= dc.min() + 2 * mr + 1e-9) | ((np.minimum(A_[:, 1], B_[:, 1]) <= q[3]) & (np.maximum(A_[:, 1], B_[:, 1]) >= q[2]))).tolist()
    ids = list(ids); K = int(1.2e7 // max(n, 1))
    if K >= 4 and len(ids) > 3:                          # muitas arestas de uma vez, quando cabem na memória
        A_ = ten(P[ids]); B_ = ten(P[[i - 1 for i in ids]]); ue, ve = u.unsqueeze(-1), v.unsqueeze(-1); par_ = torch.zeros(u.shape, dtype=torch.int64, device=DV)
        for j in range(0, len(ids), K):
            ax, ay, bx, by = A_[j:j + K, 0], A_[j:j + K, 1], B_[j:j + K, 0], B_[j:j + K, 1]; ex, ey = bx - ax, by - ay; wx, wy = ue - ax, ve - ay
            t = ((wx * ex + wy * ey) / torch.clamp(ex * ex + ey * ey, min=1e-12)).clamp(0, 1); d = torch.minimum(d, ((wx - ex * t)**2 + (wy - ey * t)**2).amin(-1))
            c1, c2, c3 = ve >= ay, ve < by, ex * wy > ey * wx; par_ += ((c1 & c2 & c3) | ~(c1 | c2 | c3)).sum(-1)
        d = torch.sqrt(d); return G(torch.where(par_ % 2 == 1, -d, d) - r)
    for i in ids:
        a, b = P[i].tolist(), P[i - 1].tolist(); ex, ey = b[0] - a[0], b[1] - a[1]; wx, wy = u - a[0], v - a[1]; t = ((wx * ex + wy * ey) / max(ex * ex + ey * ey, 1e-12)).clamp(0, 1); d = torch.minimum(d, (wx - ex * t)**2 + (wy - ey * t)**2)
        c1, c2, c3 = v >= a[1], v < b[1], ex * wy > ey * wx; s ^= (c1 & c2 & c3) | ~(c1 | c2 | c3)
    d = torch.sqrt(d); return G(torch.where(s, -d, d) - r)
def tenta(F, *a):
    k = getattr(F, "__code__", F)
    if k in RUIM: return None
    try:
        r = F(*[G(q) for q in a]); r = ten(r)
        return r.expand(a[0].shape) if r.shape != a[0].shape else r
    except Exception as e:
        RUIM.add(k); NOPE[f"{getattr(F, '__module__', '')}:{getattr(k, 'co_firstlineno', '?')} {type(e).__name__} {str(e)[:70]}"] += 1; return None
MIN = int(os.environ.get('PLACA_MIN', 900))
def _grad(F, v, e):
    n = len(v); E = torch.eye(3, dtype=D, device=DV) * e; r = tenta(F, *torch.cat([v + E[0], v - E[0], v + E[1], v - E[1], v + E[2], v - E[2]]).T)
    if r is None: return None
    r = r.reshape(6, n); return torch.stack([r[0] - r[1], r[2] - r[3], r[4] - r[5]], 1) / (2 * e)
_g0, _p0 = S.gradient, S.project
def gradient(F, v, e=8e-4):
    t = time.time(); r = _grad(F, ten(np.asarray(v, float)), e) if len(v) >= MIN else None; o = _g0(F, v, e) if r is None else r.cpu().numpy(); T["grad cpu" if r is None else "grad placa"] += time.time() - t; return o
def project(F, v, it=3, lock_y0=False):
    if len(v) < MIN: return _p0(F, v, it, lock_y0)
    t = time.time(); q = ten(np.asarray(v, float)).clone(); on = q[:, 1].abs() < 1e-6
    for _ in range(it):
        g = _grad(F, q, 8e-4); f = None if g is None else tenta(F, *q.T)
        if f is None: r = _p0(F, v, it, lock_y0); T["proj cpu"] += time.time() - t; return r
        q = q - (f / torch.clamp((g * g).sum(1), min=1e-6)).clamp(-.01, .01)[:, None] * g
        if lock_y0: q[on, 1] = 0
    T["proj placa"] += time.time() - t; return q.cpu().numpy()
_m0 = S.mesh
def mesh(F, lo, hi, h, half=False):
    t = time.time(); ax = [np.arange(lo[i], hi[i] + h, h) for i in range(3)]
    if half: ax[1] = np.arange(0, hi[1] + h, h)
    if len(ax[0]) * len(ax[1]) * len(ax[2]) < 4000: return _m0(F, lo, hi, h, half)
    vol = np.empty([len(a) for a in ax], np.float32); A = [ten(a) for a in ax]; n = max(1, int(3e6 / (len(ax[1]) * len(ax[2]))))
    for i in range(0, len(ax[0]), n):
        x, y, z = torch.meshgrid(A[0][i:i + n], A[1], A[2], indexing="ij"); r = tenta(F, x, y, z)
        if r is None: o = _m0(F, lo, hi, h, half); T["malha cpu"] += time.time() - t; return o
        vol[i:i + n] = r.float().cpu().numpy()
    T["campo placa"] += time.time() - t; t = time.time()
    v, f, _, _ = measure.marching_cubes(vol, 0.0, spacing=(h, h, h)); T["cubos cpu"] += time.time() - t; v = v + [ax[0][0], ax[1][0], ax[2][0]]; v = project(F, v, lock_y0=half); f = f[:, ::-1]; n = S.normals(F, v)
    if half: on = np.abs(v[:, 1]) < 1e-6; n[on, 1] = 0; n /= np.linalg.norm(n, axis=1, keepdims=True)
    m = S.Mesh(v, f, n); fn_ = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]])
    if (fn_ * n[f].mean(1)).sum() < 0: m.f = m.f[:, ::-1]
    return S.clean(m)
S.spline, S.polygon, S.gradient, S.project, S.mesh = spline, polygon, gradient, project, mesh
T["abrir a placa"] = time.time() - t0
if __name__ == "__main__":
    a = sys.argv[1:]
    try:
        if a[0] == "-c": sys.argv = ["-c"] + a[2:]; exec(compile(a[1], "-c", "exec"), {"__name__": "__main__"})
        else: a[0] = os.path.abspath(a[0]); sys.argv = a; runpy.run_path(a[0], run_name="__main__")
    finally:
        if os.environ.get("PLACA_LOG"):
            print(f"tempo {time.time() - t0:.1f}s |", ", ".join(f"{k} {v:.1f}" for k, v in T.most_common())); [print("  voltou ao processador:", n, k) for k, n in NOPE.most_common(20)]
