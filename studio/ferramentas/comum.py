"""Base das ferramentas do Studio: eventos em JSON para a fila, leitura de malhas e campo de distância de uma malha qualquer."""
import json, os, pathlib, sys, time
import numpy as np
R = pathlib.Path(__file__).resolve().parents[2]; sys.path.insert(0, str(R / "studio/geometry")); sys.stdout.reconfigure(encoding="utf8", line_buffering=True); T0 = time.time()
def ev(etapa, pct, **k):
    print(json.dumps(dict(etapa=etapa, pct=round(float(pct), 3), s=round(time.time() - T0, 1), **k), ensure_ascii=False, default=lambda o: o.item()), flush=True)
def roda(main):
    try: main()
    except SystemExit as e:
        if e.code: ev("erro", 1, erro=str(e.code)); sys.exit(1)
    except BaseException as e:
        import traceback; traceback.print_exc(); ev("erro", 1, erro=f"{type(e).__name__}: {e}"[:300]); sys.exit(1)

# eixos do Studio: x para trás, y para a esquerda do carro, z para cima. GLB: y para cima, z para a frente de quem olha
def abre(p):
    import trimesh
    if pathlib.Path(p).suffix.lower() not in (".glb", ".gltf", ".obj", ".stl", ".ply"): raise SystemExit("Formato não aceito: use GLB, OBJ, STL ou PLY.")
    m = trimesh.load(p, force="mesh", process=False); v = np.asarray(m.vertices); f = np.asarray(m.faces)[:, ::-1]      # o sistema do Studio é espelhado: a ordem das faces inverte
    if pathlib.Path(p).suffix.lower() in (".glb", ".gltf", ".obj"): v = np.c_[-v[:, 2], v[:, 0], v[:, 1]]       # frente da imagem (+z do GLB) vira -x
    else: v = v * [1, -1, 1]
    return trimesh.Trimesh(v, f, process=True, merge_norm=True, merge_tex=True)
def grava(m, p, normais=None):
    import trimesh
    v = np.asarray(m.vertices); p = pathlib.Path(p); p.parent.mkdir(parents=True, exist_ok=True)
    q = trimesh.Trimesh(np.c_[v[:, 1], v[:, 2], -v[:, 0]], np.asarray(m.faces)[:, ::-1], process=False); n = np.asarray(m.vertex_normals if normais is None else normais); q.vertex_normals = np.c_[n[:, 1], n[:, 2], -n[:, 0]]; q.export(p)

class Campo:
    """Distância com sinal de uma malha fechada, contínua até a segunda derivada: aceita os mesmos cortes, vincos e forros da geometria feita à mão."""
    def __init__(s, m, h, folga=.08, liso=0., espelha=False):
        from scipy import ndimage as nd
        from scipy.spatial import cKDTree
        import trimesh
        lo, hi = m.vertices.min(0) - folga, m.vertices.max(0) + folga
        if espelha: hi[1] = max(hi[1], -lo[1]); lo[1] = -hi[1]
        n = np.ceil((hi - lo) / h).astype(int) + 1
        if espelha: n[1] += 1 - n[1] % 2; lo[1] = -h * (n[1] // 2)
        s.lo, s.h, s.n = lo, h, n; area = m.area; k = int(min(3_000_000, max(200_000, area / (h * .45)**2))); P, fi = trimesh.sample.sample_surface(m, k, seed=1)
        bc = trimesh.triangles.points_to_barycentric(m.triangles[fi], P); N = (m.vertex_normals[m.faces[fi]] * bc[..., None]).sum(1); N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9); tr = cKDTree(P)
        # conta exata só numa faixa junto da superfície; longe dela basta a distância da grade
        oc = np.zeros(n, bool); I = np.clip(np.rint((P - lo) / h).astype(int), 0, n - 1); oc[tuple(I.T)] = True; far = nd.distance_transform_edt(~oc).astype("f4") * h; ev("medindo a superfície", .2)
        faixa = far <= 2.3 * h; lb, _ = nd.label(~faixa); fora = lb == lb[0, 0, 0]; vol = np.where(fora, far, -far).astype("f4"); ii = np.argwhere(faixa); q = lo + ii * h; f = np.empty(len(q), "f4")
        for a in range(0, len(q), 60000):
            u = q[a:a + 60000]; d, j = tr.query(u, k=4, workers=6); w = 1 / (d + h * .2)**2; f[a:a + 60000] = (((u[:, None] - P[j]) * N[j]).sum(-1) * w).sum(1) / w.sum(1); ev("medindo a superfície", .2 + .4 * a / len(q))
        vol[tuple(ii.T)] = f
        if espelha: vol = (vol + vol[:, ::-1]) / 2
        if liso: vol = nd.gaussian_filter(vol, liso / h, mode="nearest")
        s.vol = vol; s.c = nd.spline_filter(vol, 3, output=np.float32)
    def __call__(s, x, y, z):
        from scipy import ndimage as nd
        x, y, z = np.broadcast_arrays(x, y, z); q = np.stack([(np.asarray(a, float).ravel() - s.lo[i]) / s.h for i, a in enumerate((x, y, z))])
        return nd.map_coordinates(s.c, q, order=3, prefilter=False, mode="nearest").reshape(x.shape)
    def salva(s, p): np.savez_compressed(p, vol=s.vol.astype("f2") if False else s.vol, lo=s.lo, h=s.h)
    @classmethod
    def le(k, p):
        from scipy import ndimage as nd
        d = np.load(p); s = k.__new__(k); s.vol, s.lo, s.h = d["vol"], d["lo"], float(d["h"]); s.n = np.array(s.vol.shape); s.c = nd.spline_filter(s.vol, 3, output=np.float32); return s
