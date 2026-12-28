"""Relevo da região: planície litorânea, morros da zona da mata, serra e tabuleiro, com o rio escavado."""
import numpy as np
from scipy.interpolate import CubicSpline
from scipy.ndimage import gaussian_filter
from .base import *

TIPOS = {   # meia pista, calçada ou acostamento já incluído, piso, tipo no desenho da pista
    "avenida": dict(w=10.8, cant=2.0, piso=1, des=1, calc=3.2), "avenida_simples": dict(w=6.6, cant=0, piso=1, des=3, calc=3.0), "coletora": dict(w=5.4, cant=0, piso=2, des=0, calc=2.4),
    "rua": dict(w=4.2, cant=0, piso=2, des=0, calc=2.2), "pedra": dict(w=3.7, cant=0, piso=3, des=4, calc=1.9), "simples": dict(w=5.0, cant=0, piso=1, des=3, calc=0), "terra": dict(w=3.3, cant=0, piso=4, des=5, calc=0), "br": dict(w=14.5, cant=4.0, piso=1, des=2, calc=0),
}


def curva(pts, passo=4.0, retas=()):
    """Passa uma curva suave pelos pontos. Trechos em 'retas' (de, até) ficam retos de verdade."""
    p = np.asarray(pts, float); q = [p[0]]
    for i in range(1, len(p)):
        reto = any(a <= i - 1 and i <= b for a, b in retas); n = 6 if reto else 1
        if reto:
            a, b = next((a, b) for a, b in retas if a <= i - 1 and i <= b); L = p[b] - p[a]; t = np.dot(p[i] - p[a], L) / np.dot(L, L); alvo = p[a] + L * t; ini = q[-1]
            for k in range(1, n + 1): q.append(ini + (alvo - ini) * k / n)
        else: q.append(p[i])
    q = np.array(q); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]
    c = CubicSpline(s, q, axis=0); f = c(np.linspace(0, s[-1], int(s[-1]) + 1)); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(f, axis=0), axis=1))]
    n = max(int(round(L[-1] / passo)), 2); t = np.linspace(0, L[-1], n + 1)
    return np.stack([np.interp(t, L, f[:, k]) for k in (0, 1)], 1)


def normais(p):
    d = np.gradient(p[:, :2], axis=0); d /= np.linalg.norm(d, axis=1)[:, None]; return d, np.stack([-d[:, 1], d[:, 0]], 1)


def segs(p, z): return np.concatenate([p[:-1], z[:-1, None], p[1:], z[1:, None]], 1).astype(np.float64)


def costa(x, y):
    """Distância até a praia, em metros: positiva em terra, negativa no mar. Na frente de uma cidade a linha fica lisa."""
    p = np.array(REGIAO["costa"]["pontos"], float); q = curva(p, 40.0); b = np.full(x.shape, 1e9, np.float32); zz = np.zeros(x.shape, np.float32); passo = float(x[0, 1] - x[0, 0]); fita(b, zz, segs(q, np.zeros(len(q))), 30000.0, passo)
    fora = np.zeros(x.shape, np.uint8); pol = np.vstack([q, [[90000, -90000], [90000, 90000], [q[0][0], 90000]]]); poligono(fora, pol[:, 0], pol[:, 1], 1, passo, 0.0); lisa = np.ones(x.shape, np.float32)
    for c in REGIAO["cidades"]: lisa = np.minimum(lisa, suave(c["raio"] * 1.0, c["raio"] * 1.7, np.hypot(x - c["centro"][0], y - c["centro"][1])))
    return np.where(fora > 0, -b, b) + REGIAO["costa"]["ondas"] * fbm(x * .4, y, 1500, 2, SEM + 1) * lisa


def macro():
    n = TAM // 16 + 1; g = np.arange(n) * 16.0; x, y = np.meshgrid(g, g); R = REGIAO["relevo"]
    dc = costa(x, y); macro.dc = dc
    h = np.where(dc > 0, 2.0 + 5.5 * suave(60, 1400, dc) + 0.0022 * np.clip(dc - 1400, 0, None), np.maximum(dc * 0.02, -14))
    m = R["morros"]; k = suave(m["x0"] - 1500, m["x0"] + 600, x) * (1 - suave(m["x1"] - 700, m["x1"] + 900, x)); r = fbm(x, y, m["onda"], 3, SEM + 2, .42)
    h = h + k * (m["altura"] * (np.clip(r + .35, 0, None) ** 1.3) + 6 * fbm(x, y, 2200, 2, SEM + 3))
    cr = 1 - np.abs(fbm(x, y, 1500, 5, SEM + 4, .48))
    for s in R["serras"]: d = np.hypot(x - s["centro"][0], y - s["centro"][1]) / s["raio"]; h = h + s["altura"] * np.clip(1 - d, 0, 1) ** 1.35 * (.45 + .62 * cr) * suave(80, 900, dc)
    t = R["tabuleiro"]; d = np.hypot(x - t["centro"][0], y - t["centro"][1]) / t["raio"] + .16 * fbm(x, y, 900, 3, SEM + 5); h = h + t["altura"] * (1 - suave(.55, 1.0, d))
    for X, Y, r_, al in REGIAO.get("lajedos", []):                            # inselbergue: paredão de pedra que sobe do agreste plano
        d = np.hypot(x - X, y - Y) / r_ + .22 * fbm(x, y, 130, 3, SEM + 50); h = h + al * (1 - suave(.42, 1.0, d)) * (.86 + .3 * fbm(x, y, 70, 2, SEM + 51))
    # o rio manda no terreno em volta: vale largo que desce sempre para o mar
    rio = REGIAO["rio"]; rp = curva(rio["pontos"], 12.0); nv = np.linspace(1, 0, len(rp)) ** 1.5 * (rio["nivel"][0] - rio["nivel"][1]) + rio["nivel"][1]
    b = np.full(h.shape, 1e9, np.float32); zz = np.zeros(h.shape, np.float32); fita(b, zz, segs(rp, nv), 1600.0, 16.0); zz = np.where(b < 1e8, zz, 0)
    v = suave(90, 900, b); alvo = zz + 5.0 + 5.0 * suave(60, 500, b); novo = np.where(h > alvo, alvo + (h - alvo) * v, np.where(b < 700, np.maximum(h, zz + 3.2), h)); q = suave(40, 520, dc); h = h * (1 - q) + novo * q
    # cidade em chão suave: as ruas seguem o terreno sem corte nem aterro
    for c in REGIAO["cidades"] + REGIAO["cidades_futuras"]:
        r = c.get("raio", 620); d = np.hypot(x - c["centro"][0], y - c["centro"][1]); lis = gaussian_filter(h, c.get("liso", 16 if r > 1000 else 9), mode="nearest"); k = (1 - suave(r * .92, r * 1.35, d)) * suave(60, 420, dc)
        h = h * (1 - k) + np.maximum(lis, 4.6) * k if r > 1000 else h * (1 - k) + np.maximum(lis, 3.5) * k
    return gaussian_filter(h, .8).astype(np.float32), rp, nv


def natural(M, rp, nv):
    """Altura natural na grade de 2 m, com ondulação miúda fora das cidades e o leito do rio."""
    g = np.arange(NH, dtype=np.float32) * PASSO
    from scipy.ndimage import map_coordinates
    H = np.empty((NH, NH), np.float32); cid = np.zeros((NH, NH), np.float32)
    for j in range(0, NH, 512):
        y, x = np.meshgrid(g[j:j + 512], g, indexing="ij"); H[j:j + 512] = map_coordinates(M, [y / 16, x / 16], order=3, mode="nearest")
        for c in REGIAO["cidades"]:
            cid[j:j + 512] = np.maximum(cid[j:j + 512], 1 - suave(c["raio"] * .9, c["raio"] * 1.1, np.hypot(x - c["centro"][0], y - c["centro"][1])))
        q = REGIAO.get("dunas")
        if q and g[j] < 3600: dc = map_coordinates(macro.dc, [y / 16, x / 16], order=1, mode="nearest"); m = suave(q["x"][0], q["x"][0] + 250, x) * suave(q["x"][1], q["x"][1] - 250, x) * suave(85, 170, dc) * (1 - suave(470, 620, dc)) * (1 - cid[j:j + 512]) * (y < 3400); H[j:j + 512] += m * q["altura"] * np.clip(1 - 2.3 * np.abs(fbm(x + .5 * y, y * 1.7, 190, 2, SEM + 52)), 0, 1) ** 1.6
        fora = (1 - cid[j:j + 512]) * suave(1.5, 5, H[j:j + 512]); H[j:j + 512] += fora * (.9 * fbm(x, y, 70, 3, SEM + 6) + .5 * fbm(x, y, 190, 2, SEM + 7))
    b = np.full((NH, NH), 1e9, np.float32); zz = np.zeros((NH, NH), np.float32); fita(b, zz, segs(rp, nv), 120.0, float(PASSO))
    lar = REGIAO["rio"]["largura"] / 2; perto = b < 119; leito = zz - 2.6 + 6.5 * suave(lar - 7, lar + 16, b)
    H = np.where(perto, np.where(b < lar + 16, np.minimum(H, leito), H), H).astype(np.float32); return H, b, zz, cid


def perfil(p, H, tipo, rio_d, rio_z, fix0=None, fix1=None, folga=None, plano=(8, 8)):
    """Cota da estrada: segue o terreno sem lombo nem rampa forte e passa por cima do rio. Devolve também o que vira ponte e o que vira túnel."""
    ij = np.clip(np.round(p / PASSO).astype(int), 0, NH - 1); chao = H[ij[:, 1], ij[:, 0]].astype(float); z = chao.copy(); passo = np.linalg.norm(p[1] - p[0]); N = len(z)
    agua = rio_d[ij[:, 1], ij[:, 0]] < REGIAO["rio"]["largura"] / 2 + 22; ponte = np.zeros(N, bool); piso = np.full(N, -1e9); m = max(int(40 / passo), 1)
    for a, b in corridas(agua, 1): ponte[a:b] = True; piso[max(a - m, 0):b + m] = rio_z[ij[:, 1], ij[:, 0]][a:b].max() + 7.0; z[max(a - m, 0):b + m] = piso[a]
    sg = (folga or {"br": 95, "simples": 55, "terra": 22}[tipo]) / passo; gmax = {"br": .05, "simples": .09, "terra": .1}[tipo] * passo
    z = gaussian_filter(z, sg, mode="nearest"); n = int(220 / passo)
    for f, fim in ((fix0, 0), (fix1, 1)):
        if f is None: continue
        q = np.arange(N) if fim == 0 else N - 1 - np.arange(N); t = 1 - suave(0, 1, q / n); z = z * (1 - t) + f * t
    vao = np.maximum(np.linalg.norm(np.diff(p, axis=0), axis=1), .5); vao = np.minimum(vao, np.median(vao) * 1.5); gm = gmax / passo * vao; dist = np.r_[0, np.cumsum(vao)]
    gm = np.where((dist[1:] < plano[0]) & (fix0 is not None) | (dist[-1] - dist[:-1] < plano[1]) & (fix1 is not None), 0, gm); acu = np.r_[0, np.cumsum(gm)]       # plano dentro da rotatória
    sobe = lambda v: np.maximum(np.maximum.accumulate(v + acu) - acu, np.maximum.accumulate((v - acu)[::-1])[::-1] + acu); desce = lambda v: -sobe(-v)
    def aperta(z):                                                           # a curva de rampa máxima mais perto do pedido: média entre o menor teto e o maior piso com essa rampa
        for f, q in ((fix0, acu), (fix1, acu[-1] - acu)):
            if f is not None: z = np.clip(z, f - q, f + q)
        return np.maximum((sobe(z) + desce(z)) / 2, sobe(piso))
    z = aperta(np.maximum(z, piso)); z = gaussian_filter(gaussian_filter(z, 18 / passo, mode="nearest"), 8 / passo, mode="nearest")
    for f, q in ((fix0, dist), (fix1, dist[-1] - dist)):                      # chega na cota exata e quase plana
        if f is not None: e = f - z[0 if q[0] == 0 else -1]; z = z + e * (1 - suave(0, 1, q / max(60, abs(e) * 45)))
    for f, q, h in ((fix0, dist, plano[0]), (fix1, dist[-1] - dist, plano[1])):
        if f is not None: z = f + (z - f) * suave(0, 1, (q - h * .8) / (h * 1.2 + 10))
    w = TIPOS[tipo]["w"]; d, nn = normais(p); lado = np.min([H[tuple(np.clip(np.round((p + nn * o) / PASSO).astype(int), 0, NH - 1).T[::-1])] for o in (-w, 0, w)], 0); tunel = np.zeros(N, bool); borda = int(90 / passo)
    if tipo != "terra":
        for a, b in corridas(lado - z > 8.5, int(56 / passo)): tunel[a:b] = (lado - z)[a:b].max() > 12
        for a, b in corridas((z - chao > 7.5) & ~ponte, int(36 / passo)): ponte[a:b] = True
        for a, b in corridas(~ponte, 1):                              # duas pontes quase juntas viram uma só
            if 0 < a and b < N and b - a < 40 / passo: ponte[a:b] = True
        tunel[:borda] = tunel[-borda:] = False; ponte[:int(20 / passo)] = ponte[-int(20 / passo):] = False; tunel &= ~ponte
    return z, ponte, tunel


def corridas(m, minimo):
    m = np.r_[False, m, False]; d = np.diff(m.astype(int)); return [(a, b) for a, b in zip(np.where(d == 1)[0], np.where(d == -1)[0]) if b - a >= minimo]
