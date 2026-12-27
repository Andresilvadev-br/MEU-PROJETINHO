"""Desenha as bordas dos painéis da prova (body_preview.npz) sobre uma foto lateral, para medir o desvio.
sobrepor.py foto saida uF vF px_por_m FA RW sentido(1 frente à direita) x0 x1 z0 z1 escala"""
import sys, pathlib, numpy as np
from PIL import Image, ImageDraw
W = pathlib.Path(__file__).parents[1] / "workspace"; f, out = sys.argv[1:3]; uF, vF, k, FA, RW, sg, x0, x1, z0, z1, S = map(float, sys.argv[3:14])
im = Image.open(f).convert("RGB"); U = lambda x: uF + sg * (FA - x) * k; V = lambda z: vF + (RW - z) * k; a, b = sorted((U(x0), U(x1)))
c = im.crop((int(a), int(V(z1)), int(b), int(V(z0)))).resize((int((x1 - x0) * S), int((z1 - z0) * S)), Image.LANCZOS); c = c.transpose(Image.FLIP_LEFT_RIGHT) if sg > 0 else c
d = ImageDraw.Draw(c); D = np.load(W / "body_preview.npz"); cor = dict(glass=(0, 255, 255), lens=(255, 0, 255), clad=(255, 200, 0), door=(0, 255, 0), bumper=(255, 90, 0), hood=(90, 160, 255), tailgate=(255, 255, 0))
for n in sorted({q[:-2] for q in D.files if q != 'rodas'}):
    v, F = D[n + ".v"], D[n + ".f"]; m = v[:, 1] > .30; q = np.round(v / 1e-5).astype(np.int64); _, i, inv = np.unique(q, axis=0, return_index=True, return_inverse=True); F = inv.ravel()[F]; v = v[i]
    N = D[n + ".n"][i]; E = np.sort(np.r_[F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]], 1); u, j, ct = np.unique(E, axis=0, return_index=True, return_counts=True); e = u[ct == 1]
    P = v[F]; fn = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); fy = fn[:, 1] / np.maximum(np.linalg.norm(fn, axis=1), 1e-12); lado = np.tile(fy > .12, 3)      # contorno visto de lado: aresta entre face virada para nós e face de costas
    inv2 = np.unique(E, axis=0, return_inverse=True)[1].ravel(); s = np.zeros(len(u)); np.add.at(s, inv2, lado); sil = u[(ct == 2) & (s == 1)] if n in ("clad",) else u[:0]
    col = next((c_ for p, c_ in cor.items() if n.startswith(p)), (255, 255, 255))
    for a, b in np.r_[e, sil]:
        if v[a, 1] > .45: d.line([((v[a, 0] - x0) * S, (z1 - v[a, 2]) * S), ((v[b, 0] - x0) * S, (z1 - v[b, 2]) * S)], fill=col, width=1)
c.save(out)
