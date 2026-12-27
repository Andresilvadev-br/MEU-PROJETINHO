"""Separa uma malha tratada em partes com material e exporta a peça: vários níveis de detalhe, colisor, medidas e folha de dados.
partir.py malha.glb receita.json saida.glb
receita: {"material": "leather", "partes": [{"nome", "material", "vista": "lado|frente|cima", "contorno": [[u, v]...], "fatia": [min, max]?}], "soltas": bool, "colisor": "casco|caixa|nenhum", "niveis": [1, .4, .12]}
Vistas: lado = (x, z), frente = (y, z), cima = (x, y), em metros, no sistema do Studio (x para trás, y para a esquerda, z para cima)."""
from comum import *
from sdfkit import Mesh, cut, polygon
import glbw
VISTA = {"lado": (0, 2, 1), "frente": (1, 2, 0), "cima": (0, 1, 2)}
def separa(m, rec):
    """-> lista (nome, material, Mesh)"""
    out = []; resto = m
    for p in rec.get("partes", []):
        i, j, k = VISTA[p["vista"]]; C = np.asarray(p["contorno"], float); f = p.get("fatia")
        def campo(x, y, z, C=C):
            q = (x, y, z); d = polygon(q[i], q[j], C)
            return d if not f else np.maximum(d, np.maximum(f[0] - q[k], q[k] - f[1]))
        d, resto = cut(resto, campo)
        if len(d.f): out.append((p["nome"], p["material"], d))
        else: ev("aviso", .3, texto=f"a parte {p['nome']} ficou vazia: confira o contorno")
    if len(resto.f): out.append((rec.get("nome_resto", "corpo"), rec["material"], resto))
    return out
def soltas(m, minimo=.004):
    import trimesh
    t = trimesh.Trimesh(m.v, m.f, vertex_normals=m.n, process=False); ps = sorted(t.split(only_watertight=False), key=lambda q: -q.area); tot = sum(p.area for p in ps); return [Mesh(p.vertices, p.faces, np.asarray(p.vertex_normals)) for p in ps if p.area > minimo * tot]
def reduz(m, r):
    """Menos triângulos, com as normais da malha original."""
    if r >= 1 or len(m.f) < 60: return m
    import fast_simplification as fs
    from scipy.spatial import cKDTree
    v, f = fs.simplify(m.v.astype("f4"), m.f.astype("i4"), 1 - r); return Mesh(v, f, m.n[cKDTree(m.v).query(v)[1]])
def exporta(partes, saida, niveis=(1, .4, .12), colisor="casco", nome="peca"):
    """GLB com um nó por parte e nível (nome, nome_lod1, nome_lod2) e o colisor (-convcolonly, reconhecido pelo Godot)."""
    import trimesh
    nos, tri = [], []
    for l, r in enumerate(niveis):
        q = [(n, m, reduz(k, r)) for n, m, k in partes]; tri.append(sum(len(k.f) for _, _, k in q)); nos += [(n + (f"_lod{l}" if l else ""), [(m, glbw.ver(k.v), k.f[:, ::-1], glbw.ver(k.n))], (0, 0, 0)) for n, m, k in q]
    V = np.concatenate([p[2].v for p in partes]); G = glbw.ver(V)
    if colisor != "nenhum":
        c = trimesh.convex.convex_hull(G) if colisor == "casco" else trimesh.creation.box(bounds=[G.min(0), G.max(0)]); nos.append((nome + "-convcolonly", [("colisor", c.vertices, c.faces, c.vertex_normals)], (0, 0, 0)))
    glbw.grava(saida, nos); return tri, np.ptp(V, 0)
def main():
    src, rec, out = sys.argv[1:4]; rec = json.load(open(rec, encoding="utf8")); ev("lendo", 0); t = abre(src); m = Mesh(t.vertices, t.faces, np.asarray(t.vertex_normals)); ev("separando", .2)
    ps = separa(m, rec)
    ps = [q for q in ps if q[1] != "descartar"]
    if rec.get("soltas"): ps = [(f"{n}_{i + 1}" if len(q) > 1 else n, mt, k) for n, mt, a in ps for q in [soltas(a)] for i, k in enumerate(q)]
    ev("níveis de detalhe e colisor", .5); tri, d = exporta(ps, out, rec.get("niveis", [1, .4, .12]), rec.get("colisor", "casco"), rec.get("nome", "peca"))
    ev("pronto", 1, partes=[dict(nome=n, material=k, faces=len(a.f)) for n, k, a in ps], faces_por_nivel=tri, medidas=[round(float(q), 4) for q in d], arquivo_kb=os.path.getsize(out) >> 10)
if __name__ == "__main__": roda(main)
