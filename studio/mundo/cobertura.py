"""Confere se o terreno desenhado cobre a pista em algum ponto. Lê os setores prontos. Uso: python -m mundo.cobertura"""
import sys
from multiprocessing import Pool
from .base import *


def le(f):
    b = Path(f).read_bytes(); n = struct.unpack("<I", b[4:8])[0]; c = json.loads(b[8:8 + n]); return c, lambda k, t: np.frombuffer(zlib.decompress(b[8 + n + c["b"][k][0]:8 + n + c["b"][k][0] + c["b"][k][1]]), t)


def chao(f):
    c, q = le(f); h = q("h", "<u2").reshape(129, 129) * c["he"] + c["h0"]; af = q("af", np.uint8).reshape(129, 129); return f.stem, np.where(af == 255, -1000, h - af * .01).astype("f4")


def setor(a):
    """Setor com a pista dele e o chão dos nove em volta: a pista passa da divisa."""
    f, Z = a; c, q = le(f)
    if "via" not in c["m"]: return []
    p = q("via.p", "<f4").reshape(-1, 3); i = q("via.i", "<i4").reshape(-1, 3); t = p[i]; no = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); t = t[(np.abs(no[:, 1]) > .5 * np.linalg.norm(no, axis=1))]; ox, oy = (int(v) * LADO for v in f.stem.split("_")[1:]); r = []
    for w in ((1 / 3, 1 / 3, 1 / 3), (.8, .1, .1), (.1, .8, .1), (.1, .1, .8), (.45, .45, .1), (.45, .1, .45), (.1, .45, .45)):
        k = np.tensordot(t, w, (1, 0)); x, y = k[:, 0] / 2 + 128, -k[:, 2] / 2 + 128; a = np.clip(x.astype(int), 0, 383); b = np.clip(y.astype(int), 0, 383); u, v = x - a, y - b
        g = Z[b, a] * (1 - u) * (1 - v) + Z[b, a + 1] * u * (1 - v) + Z[b + 1, a] * (1 - u) * v + Z[b + 1, a + 1] * u * v; m = g > k[:, 1] - .01; r += [(ox + X, oy + Y, d) for X, Y, d in zip(k[m, 0], -k[m, 2], (g - k[:, 1])[m])]
    return r


def mede(P):
    fs = sorted((SAIDA / "setores").glob("p_*.set")); G = np.full((TAM // 2 + 257, TAM // 2 + 257), -1000, "f4")
    for n, z in P.imap_unordered(chao, fs, 16): x, y = (int(v) * 128 + 128 for v in n.split("_")[1:]); G[y:y + 129, x:x + 129] = z
    def ts():
        for f in fs: x, y = (int(v) * 128 for v in f.stem.split("_")[1:]); yield f, G[y:y + 385, x:x + 385].copy()
    return [v for l in P.imap_unordered(setor, ts(), 16) for v in l]


def main():
    with Pool() as P: r = mede(P)
    from collections import Counter
    g = Counter((int(x // 40 * 40), int(y // 40 * 40)) for x, y, d in r); print(len(r), "pontos de pista cobertos pelo terreno; maior", round(max([d for _, _, d in r] or [0]), 2), "m; lugares", len(g), g.most_common(14)); return 1 if r else 0


if __name__ == "__main__": sys.exit(main())
