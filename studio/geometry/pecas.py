"""Peças feitas no Projetinho Studio (IA, importadas ou modeladas à parte) usadas pelos geradores dos carros.
A origem fica em studio/fontes/<id>: malha tratada, receita de partes e materiais, autor e licença."""
import json, pathlib, sys
import numpy as np
S = pathlib.Path(__file__).parents[1]; sys.path.insert(0, str(S / "ferramentas"))
from sdfkit import Mesh, merge
def peca(pid, escala=1., pos=(0, 0, 0)):
    """Devolve {material: malha} no referencial do Studio (x para trás, y+ esquerda, z para cima)."""
    import comum, partir
    d = S / "fontes" / pid; p = json.load(open(d / "peca.json", encoding="utf8")); t = comum.abre(d / "tratada.glb"); m = Mesh(np.asarray(t.vertices), t.faces, np.asarray(t.vertex_normals)); g = {}
    for _, mt, k in partir.separa(m, p["receita"]):
        if mt != "descartar": g.setdefault(mt, []).append(Mesh(k.v * escala + np.array(pos), k.f, k.n))
    return {a: merge(*b) for a, b in g.items()}
