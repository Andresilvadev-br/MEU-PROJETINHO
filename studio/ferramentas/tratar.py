"""Trata uma malha (da IA ou importada): orientação, simetria, escala real, limpeza, redução, pivô. Mede e grava um GLB.
tratar.py entrada saida.glb [--girar x|y|z:graus ...] [--medida comprimento|largura|altura:metros] [--simetria] [--refazer mm] [--liso mm] [--faces n] [--base chao|centro] [--soltos] [--proporcao comprimento|largura|altura:fator ...] [--cortes arquivo.json]
cortes: [{"vista": "lado|frente|cima", "contorno": [[u, v]...], "fatia": [min, max]?, "raio": m?}] nas medidas finais; o que sai deixa a malha fechada."""
import argparse
from comum import *
def main():
    ap = argparse.ArgumentParser(); ap.add_argument("entrada"); ap.add_argument("saida"); ap.add_argument("--girar", action="append", default=[]); ap.add_argument("--medida", default=""); ap.add_argument("--simetria", action="store_true"); ap.add_argument("--refazer", type=float, default=0); ap.add_argument("--liso", type=float, default=0)
    ap.add_argument("--faces", type=int, default=0); ap.add_argument("--base", default="", choices=["", "chao", "centro"]); ap.add_argument("--soltos", action="store_true"); ap.add_argument("--proporcao", action="append", default=[]); ap.add_argument("--cortes", default=""); a = ap.parse_args(); import trimesh
    ev("lendo", 0); m = abre(a.entrada); antes = len(m.faces); m.update_faces(m.nondegenerate_faces()); m.remove_unreferenced_vertices()
    if a.soltos:
        ps = m.split(only_watertight=False); g = max(p.area for p in ps); m = trimesh.util.concatenate([p for p in ps if p.area > .01 * g]); ev("tirando sobras", .05, removidas=len(ps) - sum(p.area > .01 * g for p in ps))
    for q in a.girar: ax, d = q.split(":"); m.apply_transform(trimesh.transformations.rotation_matrix(np.radians(float(d)), {"x": (1, 0, 0), "y": (0, 1, 0), "z": (0, 0, 1)}[ax]))
    if a.medida:
        q, v = a.medida.split(":"); i = {"comprimento": 0, "largura": 1, "altura": 2}[q]; m.apply_scale(float(v) / m.extents[i])
    for q in a.proporcao: q, v = q.split(":"); e = np.eye(4); i = {"comprimento": 0, "largura": 1, "altura": 2}[q]; e[i, i] = float(v); m.apply_transform(e)
    c = m.bounds.mean(0); C = json.load(open(a.cortes, encoding="utf8")) if a.cortes else []
    if a.simetria: m.apply_translation([0, -c[1], 0])
    if a.base: c = m.bounds.mean(0); m.apply_translation([-c[0], -c[1], -m.bounds[0][2] if a.base == "chao" else -c[2]])
    n = None
    if a.simetria or a.refazer or a.liso or C:
        import sdfkit
        h = (a.refazer or float(m.extents.max()) * 1000 / 220) / 1000; F = Campo(m, h, folga=h * 5, liso=a.liso / 1000, espelha=a.simetria); ev("refazendo a malha", .65); b = m.bounds
        for q in C:
            def F(x, y, z, F0=F, q=q, V={"lado": (0, 2, 1), "frente": (1, 2, 0), "cima": (0, 1, 2)}[q["vista"]]):
                p = (x, np.abs(y) if a.simetria else y, z); d = sdfkit.polygon(p[V[0]], p[V[1]], q["contorno"]); f = q.get("fatia"); d = d if not f else np.maximum(d, np.maximum(f[0] - p[V[2]], p[V[2]] - f[1])); return sdfkit.smax(F0(x, y, z), -d, q.get("raio", h))
        k = sdfkit.mesh(F, b[0] - h * 2, b[1] + h * 2, h, half=a.simetria); k = sdfkit.mirror(k) if a.simetria else k; m = trimesh.Trimesh(k.v, k.f, process=False); n = k.n
    if a.faces and len(m.faces) > a.faces:
        ev("reduzindo", .85); import fast_simplification as fs; v, f = fs.simplify(np.asarray(m.vertices, "f4"), np.asarray(m.faces), 1 - a.faces / len(m.faces)); m = trimesh.Trimesh(v, f, process=True); n = None
    grava(m, a.saida, n); ev("pronto", 1, faces_antes=antes, faces=len(m.faces), fechada=bool(m.is_watertight), medidas=[round(float(q), 4) for q in m.extents], partes=int(m.body_count))
if __name__ == "__main__": roda(main)
