"""Empacota os ciclos da bancada em .som: cada faixa cortada num ponto calmo do ciclo e comprimida 5:1.
O leitor fica em native/src/som/granular.h; os dois têm de andar juntos."""
import struct, numpy as np, numba as nb
from scipy.signal import resample_poly
TAB = np.array([1, 7, 21, 45, 84, 138, 211, 304, 421, 562, 731, 928, 1157, 1419, 1715, 2048], np.int64); Q = np.array([.75, -.75, 2.5, -2.5, 4.5, -4.5, 7., -7.])
_d = np.array([[int(np.ceil(t * q - .5)) if t * q < 0 else int(np.floor(t * q + .5)) for q in Q] for t in TAB], np.int64)

@nb.njit(cache=True)
def _codifica(x, D):
    n = len(x); nb_ = (n + 19) // 20; out = np.zeros(nb_, np.uint64); h = np.zeros(4, np.int64); w = np.array([0, 0, -(1 << 13), 1 << 14], np.int64); ant = 0; erro = 0.
    for b in range(nb_):
        mel = 1e30; mh = h.copy(); mw = w.copy(); ms = np.uint64(0); me = 0; mr = 0.
        for t in range(16):
            e = (t + ant) & 15; hh = h.copy(); ww = w.copy(); s = np.uint64(e); c = 0.; cr = 0.
            for k in range(20):
                i = b * 20 + k; v = x[i] if i < n else 0; p = (hh[0] * ww[0] + hh[1] * ww[1] + hh[2] * ww[2] + hh[3] * ww[3]) >> 13; r = v - p; qi = 0; bd = 1 << 60
                for q in range(8):
                    dd = abs(r - D[e, q])
                    if dd < bd: bd = dd; qi = q
                d = D[e, qi]; y = min(max(p + d, -32768), 32767); er = float(v - y); pen = ((ww[0] * ww[0] + ww[1] * ww[1] + ww[2] * ww[2] + ww[3] * ww[3]) >> 18) - 0x8ff; pen = max(pen, 0); c += er * er + float(pen) * float(pen); cr += er * er; s = (s << np.uint64(3)) | np.uint64(qi)
                if c > mel: break
                dl = d >> 4
                for z in range(4): ww[z] += -dl if hh[z] < 0 else dl
                hh[0] = hh[1]; hh[1] = hh[2]; hh[2] = hh[3]; hh[3] = y
            if c < mel: mel = c; mh = hh; mw = ww; ms = s; me = e; mr = cr
        h = mh; w = mw; ant = me; out[b] = ms; erro += mr
    return out, erro

def codifica(x):
    o, e = _codifica(x.astype(np.int64), _d); return b"\0" * 16 + o.astype(">u8").tobytes(), 10 * np.log10((x.astype(float) ** 2).sum() / max(e, 1.))

FAIXAS = (("escape", 1), ("admissao", 2), ("comb", 2))                     # a segunda coluna divide a taxa: admissão e bloco não têm nada acima de 12 kHz

def corte(G, chave, nm):
    """O ponto do ciclo em que emendar dois ciclos faz menos barulho: pouca energia e pouca diferença entre um ciclo e outro."""
    acc = np.zeros(360)
    for (i, j), g in G.items():
        x = g[chave]; m = g["marca"]; g2 = np.array([np.interp(np.linspace(a, b, 361)[:-1], np.arange(len(x)), x) for a, b in zip(m[:-1], m[1:])]); s = np.abs(g2).mean(0) + 2 * g2.std(0); acc += s / s.mean()
    acc = np.convolve(np.r_[acc, acc[:40]], np.ones(25) / 25, "same")[:360]; k = int(np.argmin(acc[13:347])) + 13; return k / 360

def grava(dest, rp, mp, G, cil, selo):
    from concurrent.futures import ThreadPoolExecutor
    cortes = [corte(G, c, len(mp)) for c, _ in FAIXAS]; ped = []
    def ponto(ij):
        g = G[ij]; r = struct.pack("<f", g["inf"]["imep"]); sn = []
        for (c, div), ct in zip(FAIXAS, cortes):
            x = g[c].astype(np.float64); m = g["marca"].astype(float); x = resample_poly(x, 1, div) if div > 1 else x; m = m / div; m = m[:-1] + ct * np.diff(m); mk = np.round(m).astype(np.int32); fim = min(len(x), mk[-1] + 8); x = x[:fim]; ini = max(0, mk[0] - 8); x = x[ini:]; mk = mk - ini; gan = max(np.abs(x).max(), 1e-6) / 32000; b, s = codifica(np.round(x / gan).astype(np.int32)); sn.append(s)
            r += struct.pack("<fii", gan, len(mk), len(x)) + mk.astype("<i4").tobytes() + b
        return r, sn
    with ThreadPoolExecutor(16) as ex: ped = list(ex.map(ponto, sorted(G)))
    cab = b"PSOM" + struct.pack("<4i", 1, len(rp), len(mp), cil) + struct.pack("<3f", *cortes) + rp.astype("<f4").tobytes() + np.abs(mp).astype("<f4").tobytes()
    with open(dest, "wb") as f: f.write(cab + b"".join(p[0] for p in ped) + b"SELO" + bytes.fromhex(selo))
    return np.array([p[1] for p in ped]), cortes
