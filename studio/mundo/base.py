"""World Studio, base: ruído, pintura das grades globais, malhas por setor e gravação.
Coordenadas do mundo: x leste, y norte, z para cima, em metros. No jogo: (x, z, -y)."""
import json, struct, zlib
from pathlib import Path
import numpy as np
from numba import njit, prange

LADO, PASSO, NP = 256, 2, 129
RAIZ = Path(__file__).resolve().parents[2]
SAIDA = RAIZ / "game" / "world"
REGIAO = json.loads((Path(__file__).parent / "regiao.json").read_text(encoding="utf8"))
SEM = REGIAO["semente"]
NSET = REGIAO["setores"]                       # setores por lado
TAM = NSET * LADO
NH = TAM // PASSO + 1


@njit(cache=True)
def _h(ix, iy, s):
    n = (ix * 374761393 + iy * 668265263 + s * 974634777) & 0xFFFFFFFF
    n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
    return ((n ^ (n >> 16)) & 0xFFFFFFFF) / 4294967295.0


@njit(cache=True)
def _grad(x, y, s):
    ix = int(np.floor(x)); iy = int(np.floor(y)); fx = x - ix; fy = y - iy
    u = fx * fx * fx * (fx * (fx * 6 - 15) + 10); v = fy * fy * fy * (fy * (fy * 6 - 15) + 10)
    r = 0.0
    for j in range(2):
        for i in range(2):
            a = _h(ix + i, iy + j, s) * 6.283185307
            g = np.cos(a) * (fx - i) + np.sin(a) * (fy - j)
            r += g * (u if i else 1 - u) * (v if j else 1 - v)
    return r * 1.5


@njit(parallel=True, cache=True)
def fbm(x, y, onda, oitavas, s, ganho=0.5):
    out = np.zeros(x.shape, np.float32); a = x.ravel(); b = y.ravel(); o = out.ravel()
    for k in prange(a.size):
        f = 1.0 / onda; amp = 1.0; t = 0.0
        for q in range(oitavas):
            t += amp * _grad(a[k] * f, b[k] * f, s + q * 17); f *= 2.03; amp *= ganho
        o[k] = t
    return out


@njit(parallel=True, cache=True)
def _suave(a, b, x, o):
    k = 1.0 / (b - a)
    for i in prange(x.size): t = min(max((x[i] - a) * k, 0.0), 1.0); o[i] = t * t * (3 - 2 * t)


def suave(a, b, x):
    if isinstance(x, np.ndarray) and x.size > 200000 and np.isscalar(a) and np.isscalar(b) and x.dtype in (np.float32, np.float64): x = np.ascontiguousarray(x); o = np.empty(x.shape, x.dtype); _suave(float(a), float(b), x.ravel(), o.ravel()); return o
    t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)


def rng(*k):
    """Sorteio que depende só da semente e do lugar: mudar um bairro não muda os outros."""
    return np.random.default_rng([SEM & 0xFFFFFFFF] + [int(abs(v) * 10) & 0xFFFFFFFF for v in k])


# ---------- pintura nas grades globais
def fita(best, zz, seg, alcance, passo):
    (_fita if best.size > 400000 and seg.shape[0] * (alcance / passo) ** 2 > 20000 else _fita1)(best, zz, np.ascontiguousarray(seg), float(alcance), float(passo))


@njit(parallel=True, cache=True)
def _fita(best, zz, seg, alcance, passo):
    """A mesma conta em faixas de linhas, uma por núcleo."""
    ny = best.shape[0]; n = 48
    for f in prange(n): _faixa(best, zz, seg, alcance, passo, ny * f // n, ny * (f + 1) // n)


@njit(cache=True)
def _fita1(best, zz, seg, alcance, passo): _faixa(best, zz, seg, alcance, passo, 0, best.shape[0])


@njit(cache=True)
def _faixa(best, zz, seg, alcance, passo, l0, l1):
    """Para cada ponto perto da linha: menor distância e cota da linha ali. seg = [ax, ay, az, bx, by, bz]."""
    ny, nx = best.shape
    for k in range(seg.shape[0]):
        ax, ay, az, bx, by, bz = seg[k]; dx = bx - ax; dy = by - ay; l2 = dx * dx + dy * dy + 1e-9
        i0 = max(int((min(ax, bx) - alcance) / passo), 0); i1 = min(int((max(ax, bx) + alcance) / passo) + 2, nx)
        j0 = max(int((min(ay, by) - alcance) / passo), 0, l0); j1 = min(int((max(ay, by) + alcance) / passo) + 2, ny, l1)
        for j in range(j0, j1):
            for i in range(i0, i1):
                px = i * passo - ax; py = j * passo - ay; t = min(max((px * dx + py * dy) / l2, 0.0), 1.0)
                d = np.sqrt((px - t * dx) ** 2 + (py - t * dy) ** 2)
                if d < best[j, i]:
                    best[j, i] = d; zz[j, i] = az + (bz - az) * t


@njit(cache=True)
def poligono(grade, px, py, v, passo, meio, so=-1):
    """Preenche o polígono com v. meio desloca para o centro do ponto; so >= 0 pinta apenas por cima desse valor."""
    ny, nx = grade.shape; n = len(px)
    j0 = max(int(np.floor(py.min() / passo - meio)), 0); j1 = min(int(np.ceil(py.max() / passo - meio)) + 1, ny)
    for j in range(j0, j1):
        y = (j + meio) * passo; xs = []
        for a in range(n):
            b = (a + 1) % n
            if (py[a] > y) != (py[b] > y):
                xs.append(px[a] + (y - py[a]) / (py[b] - py[a]) * (px[b] - px[a]))
        xs.sort()
        for q in range(0, len(xs) - 1, 2):
            i0 = max(int(np.ceil(xs[q] / passo - meio)), 0); i1 = min(int(np.floor(xs[q + 1] / passo - meio)) + 1, nx)
            for i in range(i0, i1):
                if so < 0 or grade[j, i] == so:
                    grade[j, i] = v


@njit(cache=True)
def _dentro(a, p, r):
    n = len(a)
    for k in range(len(p)):
        x = p[k, 0]; y = p[k, 1]; q = False; j = n - 1
        for i in range(n):
            if (a[j, 1] > y) != (a[i, 1] > y) and x < a[j, 0] + (y - a[j, 1]) / (a[i, 1] - a[j, 1]) * (a[i, 0] - a[j, 0]): q = not q
            j = i
        r[k] = q


def dentro(poly, pts):
    p = np.asarray(pts, np.float64); r = np.zeros(len(p), bool); _dentro(np.ascontiguousarray(poly, np.float64), np.ascontiguousarray(p), r); return r


# ---------- malhas
class Malha:
    """Quadriláteros soltos com camada de textura, cor e uv em metros ou 0..1. Ordem anti-horária vista de fora."""
    def __init__(s):
        s.q, s.uv, s.lay, s.cor, s.ex, s.t, s.pe = [], [], [], [], [], [], []

    def quad(s, a, b, c, d, cam, cor=(1, 1, 1), uv=None, ex=0.0, esc=1.0, pe=1.0):
        if uv is None:
            u = np.linalg.norm(np.subtract(b, a)) * esc; v = np.linalg.norm(np.subtract(d, a)) * esc; uv = ((0, v), (u, v), (u, 0), (0, 0))
        s.q.append((a, b, c, d)); s.uv.append(uv); s.lay.append(cam); s.cor.append(cor); s.ex.append(ex); s.pe.append(pe)                 # pe: quanto o pé da parede escurece (poeira e respingo de chuva)

    def caixa(s, x0, x1, y0, y1, z0, z1, cam, cor=(1, 1, 1), lados="ftedc", esc=1.0, ex=0.0, topo=None):
        """f frente (y0), t trás, e esquerda (x0), d direita (x1), c cima, b baixo."""
        P = lambda x, y, z: (x, y, z); pe = .70 if z0 < 0 and z1 - z0 > 1.6 else 1.0
        if "f" in lados: s.quad(P(x0, y0, z0), P(x1, y0, z0), P(x1, y0, z1), P(x0, y0, z1), cam, cor, None, ex, esc, pe)
        if "t" in lados: s.quad(P(x1, y1, z0), P(x0, y1, z0), P(x0, y1, z1), P(x1, y1, z1), cam, cor, None, ex, esc, pe)
        if "e" in lados: s.quad(P(x0, y1, z0), P(x0, y0, z0), P(x0, y0, z1), P(x0, y1, z1), cam, cor, None, ex, esc, pe)
        if "d" in lados: s.quad(P(x1, y0, z0), P(x1, y1, z0), P(x1, y1, z1), P(x1, y0, z1), cam, cor, None, ex, esc, pe)
        if "c" in lados: s.quad(P(x0, y0, z1), P(x1, y0, z1), P(x1, y1, z1), P(x0, y1, z1), topo or cam, cor, None, ex, esc)
        if "b" in lados: s.quad(P(x0, y1, z0), P(x1, y1, z0), P(x1, y0, z0), P(x0, y0, z0), cam, cor, None, ex, esc)

    def arrays(s):
        if not s.q and not s.t: return None
        ps, ns, uvs, u2, cs, ix = [], [], [], [], [], []; n = 0
        if s.q:
            q = np.asarray(s.q, float); m = len(q)
            no = np.cross(q[:, 2] - q[:, 0], q[:, 3] - q[:, 1]); no /= np.linalg.norm(no, axis=1)[:, None] + 1e-12
            ps.append(q.reshape(-1, 3)); ns.append(np.repeat(no, 4, 0)); uvs.append(np.asarray(s.uv, float).reshape(-1, 2))
            u2.append(np.repeat(np.stack([np.asarray(s.lay, float), np.asarray(s.ex, float)], 1), 4, 0)); k = np.repeat(np.asarray(s.cor, float)[:, :3], 4, 0); f = np.asarray(s.pe, float); f = np.stack([f, f, f * 0 + 1, f * 0 + 1], 1).ravel()[:, None]; cs.append(k * f ** [1.0, 1.08, 1.25])
            b = np.arange(m)[:, None] * 4; ix.append((b + np.array([0, 1, 2, 0, 2, 3])).ravel()); n = 4 * m
        for P, T, UV, N, cam, cor, ex in s.t:
            k = len(P); ps.append(P); ns.append(N); uvs.append(UV); u2.append(np.tile([cam, ex], (k, 1)).astype(float))
            cs.append(np.asarray(cor, float) if np.ndim(cor) == 2 else np.tile(np.asarray(cor, float)[:3], (k, 1))); ix.append(np.asarray(T).ravel() + n); n += k
        return [np.concatenate(a) for a in (ps, ns, uvs, u2, cs, ix)]

    def tris(s, P, T, UV, N=None, cam=0, cor=(1, 1, 1), ex=0.0):
        P = np.asarray(P, float); T = np.asarray(T, int).reshape(-1, 3)
        if N is None:
            f = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]); N = np.zeros_like(P)
            for k in range(3): np.add.at(N, T[:, k], f)
            N /= np.linalg.norm(N, axis=1)[:, None] + 1e-12
        s.t.append((P, T, np.asarray(UV, float), N, cam, cor, ex))

    def tubo(s, eixo, raios, lados, cam, cor=(1, 1, 1), esc=1.0, tampa=False):
        eixo = np.asarray(eixo, float); n = len(eixo); raios = np.broadcast_to(raios, n)
        d = np.gradient(eixo, axis=0); d /= np.linalg.norm(d, axis=1)[:, None] + 1e-12
        ref = np.array([0.0, 0, 1]) if abs(d[0][2]) < .8 else np.array([1.0, 0, 0])
        a = np.linspace(0, 2 * np.pi, lados + 1); P, N, UV = [], [], []; L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(eixo, axis=0), axis=1))]
        for i in range(n):
            u = np.cross(ref, d[i]); u /= np.linalg.norm(u) + 1e-12; v = np.cross(d[i], u)
            c = np.cos(a)[:, None] * u + np.sin(a)[:, None] * v; P.append(eixo[i] + c * raios[i]); N.append(c)
            UV.append(np.stack([a / (2 * np.pi) * max(round(2 * np.pi * raios.max() * esc), 1), np.full(lados + 1, L[i] * esc)], 1))
        w = lados + 1; T = [(i * w + j, i * w + j + 1, (i + 1) * w + j + 1, i * w + j, (i + 1) * w + j + 1, (i + 1) * w + j) for i in range(n - 1) for j in range(lados)]
        s.tris(np.concatenate(P), T, np.concatenate(UV), np.concatenate(N), cam, cor)
        if tampa:
            P = np.vstack([eixo[-1], P[-1]]); s.tris(P, [(0, j + 1, j + 2) for j in range(lados)], P[:, :2] * esc, np.tile(d[-1], (len(P), 1)), cam, cor)


def junta(ms, xf=None):
    """Aplica posição e giro (cx, cy, cz, cos, sen) a uma malha e devolve as listas prontas."""
    a = ms.arrays()
    if a is None or xf is None: return a
    cx, cy, cz, c, s = xf; R = np.array([[c, -s, 0], [s, c, 0], [0, 0, 1.0]])
    a[0] = a[0] @ R.T + [cx, cy, cz]; a[1] = a[1] @ R.T; return a


class Setores:
    """Acumula malhas, instâncias, obstáculos e luzes por setor."""
    def __init__(s): s.m, s.inst, s.obst, s.luz = {}, {}, {}, {}

    @staticmethod
    def de(x, y): return int(np.clip(x // LADO, 0, NSET - 1)), int(np.clip(y // LADO, 0, NSET - 1))

    def malha(s, grupo, a, onde):
        if a is not None: s.m.setdefault((s.de(*onde), grupo), []).append(a)

    def instancia(s, tipo, x, y, z, ang=0.0, esc=1.0, cor=(1, 1, 1, 1), incl=0.0):
        s.inst.setdefault((s.de(x, y), tipo), []).append((x, y, z, ang, esc, *cor))

    def obstaculo(s, x, y, u, v, ang, topo):
        """Caixa de meias medidas u, v girada de ang; v = 0 é poste ou tronco de raio u."""
        s.obst.setdefault(s.de(x, y), []).append((x, y, u, v, np.cos(ang), np.sin(ang), topo))

    def lampada(s, x, y, z, tipo=0): s.luz.setdefault(s.de(x, y), []).append((x, y, z, tipo))


def bloco_malha(lista, ox, oy):
    """Junta as malhas de um grupo e devolve os bytes: posição, normal, uv, uv2, cor, índices (sentido da Godot)."""
    ps, ns, uv, u2, cs, ix = [], [], [], [], [], []; n = 0
    for a in lista:
        ps.append(a[0]); ns.append(a[1]); uv.append(a[2]); u2.append(a[3]); cs.append(a[4]); ix.append(a[5] + n); n += len(a[0])
    p, no, uv, u2, c, i = (np.concatenate(k) for k in (ps, ns, uv, u2, cs, ix))
    p = np.stack([p[:, 0] - ox, p[:, 2], -(p[:, 1] - oy)], 1); no = np.stack([no[:, 0], no[:, 2], -no[:, 1]], 1)
    i = i.reshape(-1, 3)[:, ::-1]
    c4 = np.concatenate([c, np.ones((len(c), 1))], 1) if c.shape[1] == 3 else c
    partes = [np.round(p, 3).astype("<f4"), np.round(no, 2).astype("<f4"), np.round(uv, 3).astype("<f4"), np.round(u2, 3).astype("<f4"), np.round(c4, 3).astype("<f4"), i.astype("<i4")]
    return n, i.size, partes


def grava(caminho, cab, blocos):
    """Arquivo de setor: 'SET1', tamanho do cabeçalho, cabeçalho JSON, blocos comprimidos (zlib)."""
    corpo = b""; tab = {}
    for nome, arr in blocos.items():
        b = arr if isinstance(arr, bytes) else np.ascontiguousarray(arr).tobytes(); z = zlib.compress(b, 7); tab[nome] = [len(corpo), len(z), len(b)]; corpo += z
    cab = dict(cab, b=tab); j = json.dumps(cab, separators=(",", ":"), sort_keys=True).encode()
    Path(caminho).parent.mkdir(parents=True, exist_ok=True); Path(caminho).write_bytes(b"SET1" + struct.pack("<I", len(j)) + j + corpo)
