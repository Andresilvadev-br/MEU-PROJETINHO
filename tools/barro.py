"""Desenho do barro no carro, em duas texturas pequenas que vão no jogo.
  jato.png: simula os pingos que a roda arremessa na lateral. Vermelho = em que momento cada ponto fica coberto (0 primeiro, 1 por último); verde = espessura; azul = poeira manchada.
  casca.png: superfície de lama de verdade, das fotos CC0 do Poly Haven (red_dirt_mud_01 e brown_mud_02). Vermelho = claro e escuro; verde e azul = relevo; alfa = altura.
Uso: .tools/venv-studio/Scripts/python -X utf8 tools/barro.py   (precisa de studio/workspace/fotos_cc0; ver studio/mundo/fotos.py)"""
from pathlib import Path
import numba as nb, numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter
RAIZ = Path(__file__).resolve().parents[1]; SAI = RAIZ / "game/modules/render/sujeira"; FOTO = RAIZ / "studio/workspace/fotos_cc0"
W, H = 2048, 1024; X0, X1, Y1 = -.8, 1.6, 1.2; ESC = W / (X1 - X0); RODA = .33       # metros: x a partir do cubo (para trás é positivo), y a partir do chão

@nb.njit(cache=True)
def pinga(ordem, alto, P):
    for k in range(P.shape[0]):
        x, y, a, b, c, s, t, g = P[k]; m = int(a * 2.6) + 2; xi, yi = int(x), int(y)
        for j in range(max(yi - m, 0), min(yi + m + 1, ordem.shape[0])):
            for i in range(max(xi - m, 0), min(xi + m + 1, ordem.shape[1])):
                u = (i - x) * c + (j - y) * s; v = -(i - x) * s + (j - y) * c
                u = u / (a * 1.9) if u < 0 else u / a                              # cabeça redonda, cauda comprida para o lado de onde veio
                v = v / (b * (1. + min(u, 0.) * .75)) if u > -1.3 else 9.
                r = u * u + v * v
                if r < 1.:
                    o = t + .05 * r
                    if o < ordem[j, i]: ordem[j, i] = o
                    alto[j, i] += g * (1. - r) * (1. - .55 * alto[j, i])

def jato(n=210000, seed=5):
    R = np.random.default_rng(seed); q = R.random(n); arco = q < .42; leque = (q >= .42) & (q < .93)
    ang = np.where(arco, R.uniform(-.55, np.pi + .55, n), 0.); d = R.exponential(np.where(R.random(n) < .75, .035, .11), n)          # beira do para-lama: denso junto ao pneu e ralo longe
    x = np.cos(ang) * (RODA + .045 + d); y = RODA + np.sin(ang) * (RODA + .045 + d); dx = np.cos(ang) + .5 * np.sin(ang); dy = np.sin(ang) - .5 * np.cos(ang)
    # leque: sai da parte de trás do pneu rente à lateral, em arco, e cai com a gravidade
    v = R.uniform(1.2, 6.5, n); a = np.clip(R.normal(.18, .30, n), -.15, 1.25); t = R.exponential(.055, n) + .008; lx = RODA * .80 + v * np.cos(a) * t; ly = .15 + R.uniform(0, .20, n) + v * np.sin(a) * t - 4.9 * t * t
    x = np.where(leque, lx, x); y = np.where(leque, ly, y); dx = np.where(leque, np.cos(a) * v, dx); dy = np.where(leque, np.sin(a) * v - 9.8 * t, dy)
    solto = ~arco & ~leque; x = np.where(solto, R.uniform(X0, X1, n), x); y = np.where(solto, R.exponential(.16, n) + .02, y)
    perto = np.exp(-np.maximum(np.hypot(x, y - RODA) - RODA - .03, 0) / .16); tam = np.exp(R.normal(-.25, .62, n)) * (1.2 + 3.6 * perto * R.random(n)); tam = np.clip(tam, .7, 17)
    al = 1 + R.exponential(.7, n) * np.clip(np.hypot(dx, dy) / 3, .2, 1.6); al = np.minimum(al, 4.); nrm = np.hypot(dx, dy) + 1e-6
    quando = np.clip(R.random(n) ** .8 * (1.12 - .34 * perto), 0, 1); grosso = np.clip(tam / 11, .05, .8) * R.uniform(.5, 1, n)
    P = np.c_[(x - X0) * ESC, H - y * ESC, tam * al ** .5, tam / al ** .35, dx / nrm, -dy / nrm, quando, grosso]
    # do que ficou grosso, um pouco escorre
    e = R.random(n) < .012 * perto; k = int(e.sum()); L = R.uniform(8, 46, k); esc = np.c_[P[e, 0], P[e, 1] + L * .6, L, R.uniform(1., 2.4, k), np.zeros(k), np.ones(k), np.clip(P[e, 6] + .12, 0, 1), np.full(k, .35)]
    P = np.r_[P, esc]; ordem = np.full((H, W), 1.06, np.float32); alto = np.zeros((H, W), np.float32); pinga(ordem, alto, P[np.argsort(P[:, 6])].astype(np.float64))
    return np.clip(ordem / 1.06, 0, 1), gaussian_filter(np.clip(alto, 0, 1), .8)

def nuvem(seed, f):
    R = np.random.default_rng(seed); s = sum(gaussian_filter(R.normal(size=(H, W)), (f / 2 ** k * (1.6 if k > 2 else 1), f / 2 ** k), mode="wrap") * (f / 2 ** k) * .62 ** k for k in range(6)); s = (s - s.mean()) / s.std(); return np.clip(.5 + s * .2, 0, 1)

if __name__ == "__main__":
    SAI.mkdir(exist_ok=True); o, a = jato(); Image.fromarray((np.dstack([o, a, nuvem(3, 90)]) * 255 + .5).astype(np.uint8)).save(SAI / "jato.png", optimize=True)
    abre = lambda n, m, T=512: np.asarray(Image.open(FOTO / n).convert(m).resize((T, T), Image.LANCZOS), np.float32) / 255
    c = abre("red_dirt_mud_01_cor.jpg", "L"); c = c / gaussian_filter(c, 60, mode="wrap") * .5; nr = abre("red_dirt_mud_01_nor.jpg", "RGB"); n2 = abre("brown_mud_02_nor.jpg", "RGB"); h = abre("brown_mud_02_alt.jpg", "L"); h = (h - h.min()) / np.ptp(h); c2 = abre("brown_mud_02_cor.jpg", "L"); c2 = c2 / gaussian_filter(c2, 60, mode="wrap") * .5
    Image.fromarray((np.clip(np.dstack([c * .55 + c2 * .45, (nr[..., 0] + n2[..., 0]) / 2, (nr[..., 1] + n2[..., 1]) / 2, h]), 0, 1) * 255 + .5).astype(np.uint8), "RGBA").save(SAI / "casca.png", optimize=True)
    v = np.concatenate([np.clip((n - o) / .08, 0, 1) * (.4 + .6 * a) for n in (.3, .6, .95)]); Image.fromarray((255 - v * 200).astype(np.uint8)).resize((1024, 1536)).save(RAIZ / "build/amostras/jato_ver.png"); print([round(float((o < n).mean()), 2) for n in (.3, .6, .95)], [f"{p.name} {p.stat().st_size // 1024} KB" for p in SAI.glob("*.png")])
