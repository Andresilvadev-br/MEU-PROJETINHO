"""Apoio dos geradores: pontos sobre a lataria, faixas em relevo, nichos e peças em par."""
from solids import *
from sdfkit import *
from corpo import B, body, raw, FA, RA, RW, L

def bis(f, a, b, n=40):
    a, b = np.broadcast_arrays(np.asarray(a, float).copy(), np.asarray(b, float).copy()); a, b = a.copy(), b.copy(); fa = f(a) > 0
    for _ in range(n):
        m = (a + b) / 2; s = (f(m) > 0) == fa; a, b = np.where(s, m, a), np.where(s, b, m)
    return (a + b) / 2
def _o(o): return np.asarray(o, float)[..., None] if np.ndim(o) else o
def front_pt(u, z, off=0.0):
    """Ponto da frente a uma distância u do centro, medida pelo contorno em planta (inverso de B.u_front)."""
    u, z = np.broadcast_arrays(np.asarray(u, float), np.asarray(z, float))
    def yy(x):
        y = u - x
        for _ in range(6): y = u - x + B.front_c * (np.maximum(y, 0) / .84)**3
        return y
    x = bis(lambda x: raw(x, yy(x), z), np.full(u.shape, -.02), np.maximum(u * .75, .25)); p = np.stack([x, yy(x), z], -1)
    return p + normals(raw, p.reshape(-1, 3)).reshape(p.shape) * _o(off)
def rear_pt(u, z, off=0.0):
    u, z = np.broadcast_arrays(np.asarray(u, float), np.asarray(z, float)); d = bis(lambda d: raw(L - d, u - d, z), np.full(u.shape, -.02), np.maximum(u * .75, .25))
    p = np.stack([L - d, u - d, z], -1); return p + normals(raw, p.reshape(-1, 3)).reshape(p.shape) * _o(off)
def front_y(y, z, off=0.0):
    y, z = np.broadcast_arrays(np.asarray(y, float), np.asarray(z, float)); x = bis(lambda x: raw(x, y, z), np.full(y.shape, -.03), np.full(y.shape, .5)); p = np.stack([x, y, z], -1)
    return p + normals(raw, p.reshape(-1, 3)).reshape(p.shape) * _o(off)
def rear_y(y, z, off=0.0):
    y, z = np.broadcast_arrays(np.asarray(y, float), np.asarray(z, float)); x = bis(lambda x: raw(x, y, z), np.full(y.shape, L + .078), np.full(y.shape, L - .372)); p = np.stack([x, y, z], -1)
    return p + normals(raw, p.reshape(-1, 3)).reshape(p.shape) * _o(off)
def lamp_pt(u, z, depth):
    """Ponto dentro da lanterna: recua só na horizontal, para as linhas de luz ficarem niveladas."""
    p = rear_pt(u, z); n = normals(raw, p.reshape(-1, 3)).reshape(p.shape); n[..., 2] = 0; n /= np.linalg.norm(n, axis=-1, keepdims=True); return p - n * _o(depth)
def tile(ub, ut, zb, zt, depth=.013, thick=.006, n=28):
    """Guia de luz: faixa entre as alturas zb e zt; ub e ut são os limites (início, fim) embaixo e em cima."""
    q = np.array([0, .0, .12, .5, .88, 1, 1]); dd = np.array([thick, .0012, 0, 0, 0, .0012, thick]); t = np.linspace(0, 1, n)[:, None]
    u = (ub[0] + (ub[1] - ub[0]) * t) * (1 - q) + (ut[0] + (ut[1] - ut[0]) * t) * q; z = np.broadcast_to(zb + (zt - zb) * q, u.shape); v = lamp_pt(u, z, depth + np.broadcast_to(dd, u.shape)); m_ = len(q)
    ids = lambda i, j: i * m_ + j; f = [w for i in range(n - 1) for j in range(m_ - 1) for w in ([ids(i, j), ids(i + 1, j), ids(i + 1, j + 1)], [ids(i, j), ids(i + 1, j + 1), ids(i, j + 1)])]
    for i in (0, n - 1): f += [[ids(i, 0), ids(i, j), ids(i, j + 1)][::1 if i == 0 else -1] for j in range(1, m_ - 1)]
    m = autonormal(v.reshape(-1, 3), np.array(f), 50); return m if m.n[:, 0].mean() > 0 else reverse(m)
def strip(pb, pt, fn=front_pt, depth=.012, thick=.006, n=40):
    """Faixa em relevo entre duas linhas desenhadas no contorno do carro: cada linha é uma lista de (distância, altura)."""
    def res(p):
        p = np.asarray(p, float); d = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]; t = np.linspace(0, d[-1], n); return np.c_[np.interp(t, d, p[:, 0]), np.interp(t, d, p[:, 1])]
    A, Z = res(pb), res(pt); q = np.array([0, 0, .12, .5, .88, 1, 1])[:, None]; dd = np.array([thick, .0012, 0, 0, 0, .0012, thick]); G = A[:, None] * (1 - q) + Z[:, None] * q; v = fn(G[..., 0], G[..., 1], -(depth + np.broadcast_to(dd, G.shape[:2]))); m_ = 7
    ids = lambda i, j: i * m_ + j; f = [w for i in range(n - 1) for j in range(m_ - 1) for w in ([ids(i, j), ids(i + 1, j), ids(i + 1, j + 1)], [ids(i, j), ids(i + 1, j + 1), ids(i, j + 1)])]
    for i in (0, n - 1): f += [[ids(i, 0), ids(i, j), ids(i, j + 1)][::1 if i == 0 else -1] for j in range(1, m_ - 1)]
    m = autonormal(v.reshape(-1, 3), np.array(f), 50); c = v[n // 2, 3]; o = normals(raw, c[None])[0]; return m if (m.n @ o).mean() > 0 else reverse(m)
def side_pt(x, z, off=0.0):
    x, z = np.broadcast_arrays(np.asarray(x, float), np.asarray(z, float)); y = bis(lambda y: raw(x, y, z), np.full(x.shape, .3), np.full(x.shape, 1.0)); p = np.stack([x, y, z], -1)
    return p + normals(raw, p.reshape(-1, 3)).reshape(p.shape) * _o(off)
def roof_pt(x, y, off=0.0):
    x, y = np.broadcast_arrays(np.asarray(x, float), np.asarray(y, float)); z = bis(lambda z: raw(x, y, z), np.full(x.shape, 1.0), np.full(x.shape, 1.7)); p = np.stack([x, y, z], -1)
    return p + normals(raw, p.reshape(-1, 3)).reshape(p.shape) * _o(off)

def both(k, node, mat, *ms):
    """Acrescenta a peça e a sua gêmea do outro lado."""
    m = merge(*ms)
    if "%s" in node: k.add(node % "l", mat, m); k.add(node % "r", mat, flip_y(m))
    else: k.add(node, mat, m, flip_y(m))
def oriented_box(p, n, up, half, r=.004):
    n = n / np.linalg.norm(n); t = np.cross(up, n); t /= np.linalg.norm(t); w = np.cross(n, t); b = rbox((0, 0, 0), half, r); R = np.stack([n, t, w], 1)
    return Mesh(b.v @ R.T + p, b.f, b.n @ R.T)
def recess(m, depth, duplo=False):
    """Fundo recuado com paredes, para grades e nichos de farol. duplo: fechado também visto por trás (lanterna na borda da tampa)."""
    s = Mesh(m.v, m.f, m.n); B_ = boundary(s); back = offset(s, -depth); ids = np.unique(B_); mp = np.full(len(s.v), -1); mp[ids] = np.arange(len(ids)); n = len(ids)
    v = np.r_[s.v[ids], back.v[ids]]; a, b = mp[B_[:, 0]], mp[B_[:, 1]]; w = autonormal(v, np.r_[np.c_[a, b, b + n], np.c_[a, b + n, a + n]], 40)
    return (merge(back, reverse(back)), merge(w, reverse(w))) if duplo else (back, w)
def macia(m, F, r=.013):
    """Normal tirada da superfície exata em volta de cada ponto (média num disco de raio r). Não depende dos triângulos:
    a quina suave fica com vários pontos de largura e o reflexo corre contínuo em vez de fazer zigue-zague."""
    if not len(m.f): return m
    a = np.cross(m.n, np.where(np.abs(m.n[:, :1]) < .8, [[1., 0, 0]], [[0, 1., 0]])); a /= np.maximum(np.linalg.norm(a, axis=1, keepdims=True), 1e-9); b = np.cross(m.n, a); q = m.n * .5
    for k, (raio, peso) in ((6, (r, 1.)), (4, (r * .5, 1.2))):
        for t in np.arange(k) * 2 * np.pi / k: q = q + peso * normals(F, m.v + raio * (np.cos(t) * a + np.sin(t) * b))
    q[np.abs(m.v[:, 1]) < 1e-6, 1] = 0; q /= np.maximum(np.linalg.norm(q, axis=1, keepdims=True), 1e-9); return Mesh(m.v, m.f, np.where((q * m.n).sum(1, keepdims=True) > .2, q, m.n))
def grupos(E, n):
    """Número do pedaço de cada ponto, pelas ligações E."""
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
    return connected_components(coo_matrix((np.ones(len(E)), (E[:, 0], E[:, 1])), shape=(n, n)), directed=False)[1]
def tamanho(v, g):
    """Maior medida de cada pedaço."""
    k = g.max() + 1; lo, hi = np.full((k, 3), 9.), np.full((k, 3), -9.); np.minimum.at(lo, g, v); np.maximum.at(hi, g, v); return (hi - lo).max(1)
def sem_lascas(m, menor=.040):
    """Tira os pedacinhos soltos que sobram de um recorte raso: ao ganhar espessura eles viram pinos atravessando a chapa."""
    if not len(m.f): return m
    g = grupos(np.r_[m.f[:, :2], m.f[:, 1:]], len(m.v)); return m.where(tamanho(m.v, g)[g][m.f[:, 0]] >= menor)
def aba(m, perto, d0=.008, d1=.056):
    """Dobra funda da chapa na borda de um vão, dos dois lados: fecha a fresta entre o painel e o batente."""
    B_ = boundary(m); q = perto(*m.v.T); B_ = B_[(np.abs(q[B_]) < .010).all(1)]
    if not len(B_): return None
    g = grupos(B_, len(m.v)); u = np.unique(B_); q = np.unique(g[u], return_inverse=True)[1]; s = np.zeros(len(m.v)); s[u] = tamanho(m.v[u], q)[q]; B_ = B_[s[B_[:, 0]] >= .035]      # furinho de recorte não ganha dobra
    if not len(B_): return None
    i = np.unique(B_); mp = np.full(len(m.v), -1); mp[i] = np.arange(len(i)); n = len(i); a, b = mp[B_[:, 0]], mp[B_[:, 1]]; w = autonormal(np.r_[m.v[i] - m.n[i] * d0, m.v[i] - m.n[i] * d1], np.r_[np.c_[a, b, b + n], np.c_[a, b + n, a + n]], 60); return merge(w, reverse(w))
