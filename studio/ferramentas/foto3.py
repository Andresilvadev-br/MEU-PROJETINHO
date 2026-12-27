"""Projeta um corpo em obra nas fotos de estudo, com perspectiva, e leva pontos marcados na foto até a superfície do modelo.
foto3.py <corpo> [h]: gera a malha (ou usa a prova já feita, com h=0) e desenha contorno e divisas sobre a lateral, a frente e a traseira."""
import sys, json, pathlib, importlib, numpy as np
R = pathlib.Path(__file__).parents[1]; sys.path.insert(0, str(R / "geometry")); D = R / "workspace/dossie"
from PIL import Image, ImageDraw
def cams(carro): return json.loads((D / f"cam3_{carro}.json").read_text())
def base(c): f, C, Rm, uc, vc = c["f"], np.array(c["C"], float), np.array(c["R"], float), c["uc"], c["vc"]; return f, C, Rm, uc, vc      # linhas de R: direita, cima, frente
def proj(c, P): f, C, Rm, uc, vc = base(c); q = (np.asarray(P, float) - C) @ Rm.T; return np.stack([uc + f * q[..., 0] / q[..., 2], vc - f * q[..., 1] / q[..., 2]], -1)
def raio(c, uv): f, C, Rm, uc, vc = base(c); d = np.array([(uv[0] - uc) / f, (vc - uv[1]) / f, 1.]) @ Rm; return C, d / np.linalg.norm(d)
def bate(c, uv, F, passo=.01):
    """Primeiro ponto da superfície F = 0 no raio do pixel uv."""
    C, d = raio(c, uv); t = np.arange(.3, 14, passo); p = C + d * t[:, None]; s = F(p[:, 0], np.abs(p[:, 1]), p[:, 2]); i = np.argmax(s < 0)
    if s[i] >= 0: k = np.argmin(s); return p[k], float(s[k])
    a, b = t[i - 1], t[i]
    for _ in range(40): m = (a + b) / 2; q = C + d * m; a, b = (a, m) if F(q[0], abs(q[1]), q[2]) < 0 else (m, b)
    return C + d * b, 0.
if __name__ == "__main__":
    nome = sys.argv[1]; h = float(sys.argv[2]) if len(sys.argv) > 2 else .02; from sdfkit import mesh, mirror
    B = importlib.import_module(nome); c3 = cams(nome.split("_")[0]); cor = dict(glass=(0, 255, 255), lens=(255, 0, 255), open=(255, 160, 0), door=(0, 255, 0), bumper=(255, 90, 0), hood=(90, 160, 255), tailgate=(255, 255, 0), clad=(255, 200, 0))
    if h > 0: m = mirror(mesh(B.raw, (-.05, 0, .05), (B.L + .05, 1.0, 1.75), h, half=True)); G = {"corpo": (m.v, m.f)}
    else: Q = np.load(R / "workspace/body_preview.npz"); G = {n[:-2]: (Q[n], Q[n[:-2] + ".f"]) for n in Q.files if n.endswith(".v")}
    for v, c in c3.items():
        im = Image.open(D / c["foto"]).convert("RGB"); S = c.get("S", 2); x0, y0, x1, y1 = c["corte"]; im = im.crop((x0, y0, x1, y1)).resize(((x1 - x0) * S, (y1 - y0) * S), Image.LANCZOS); d = ImageDraw.Draw(im); C = np.array(c["C"])
        for n, (V, F) in G.items():
            q = np.round(V / 1e-5).astype(np.int64); _, i, inv = np.unique(q, axis=0, return_index=True, return_inverse=True); F = inv.ravel()[F]; V = V[i]; T = V[F]; N = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); vis = ((C - T.mean(1)) * N).sum(1) > 0
            E = np.sort(np.r_[F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]], 1); u, k, ct = np.unique(E, axis=0, return_inverse=True, return_counts=True); s = np.zeros(len(u)); np.add.at(s, k.ravel(), np.tile(vis, 3)); e = u[((ct == 2) & (s == 1)) | ((ct == 1) & (s == 1))]; col = next((w for p, w in cor.items() if n.startswith(p)), (255, 255, 255))
            uv = (proj(c, V) - [x0, y0]) * S
            for a, b in e: d.line([*uv[a], *uv[b]], fill=col, width=1)
        im.save(R / f"workspace/foto3_{v}.png")
