"""Leva marcas feitas nas fotos de estudo até a superfície do modelo e escreve as coordenadas para os contornos do corpo.
marca.py <corpo_forma> <linhas.json>: [[nome, [[vista, [[u, v], ...]], ...], [modos]]]; modos: yz, xz, xy, u (|y|+x, z: frente) e t (|y|+L-x, z: traseira)."""
import sys, json, importlib
from foto3 import *
M = importlib.import_module(sys.argv[1]); c = cams(sys.argv[1].split("_")[0]); F = lambda x, y, z: M.raw(x, np.abs(y), z)
for nome, itens, modos in json.loads(open(sys.argv[2], encoding="utf8").read()):
    H = [bate(c[v], p, F, .004) for v, pts in itens for p in pts]; print("##", nome, *(["fora:", [i for i, (q, s) in enumerate(H) if s > .012]] if any(s > .012 for _, s in H) else []))
    for m in modos: print("  ", m, " ".join("(%.3f, %.3f)" % dict(yz=(abs(y), z), xz=(x, z), xy=(x, abs(y)), u=(abs(y) + x, z), t=(abs(y) + M.L - x, z))[m] for (x, y, z), _ in H))
