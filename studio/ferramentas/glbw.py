"""Escreve GLB direto dos vetores: um nó pode juntar várias partes com materiais diferentes, como o jogo espera."""
import json, struct, sys, pathlib
import numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "blender")); from materiais import MAT
def material(n):
    if n == "colisor": return dict(name=n)
    if n not in MAT: raise SystemExit(f"Material desconhecido: {n}")
    q = tuple(MAT[n]) + (0,) * (6 - len(MAT[n])); m = dict(name=n, pbrMetallicRoughness=dict(baseColorFactor=[*map(float, q[0]), 1 - q[4] * .8], metallicFactor=float(q[1]), roughnessFactor=float(q[2])))
    if q[4]: m["alphaMode"] = "BLEND"
    if q[5]: m["emissiveFactor"] = [float(min(1, c * q[5])) for c in q[0]]
    return m
def grava(p, nos, raiz=None):
    """nos: [(nome, [(material, v, f, n)], posição)]. raiz: nome do nó pai com o giro do jogo (x para trás vira +z)."""
    B = bytearray(); ac, bv, me, nd, mt = [], [], [], [], []
    def poe(a, alvo, tipo, comp, lim=False):
        while len(B) % 4: B.append(0)
        bv.append(dict(buffer=0, byteOffset=len(B), byteLength=a.nbytes, target=alvo)); B.extend(a.tobytes()); ac.append(dict(bufferView=len(bv) - 1, componentType=comp, count=len(a) if tipo != "SCALAR" else a.size, type=tipo, **(dict(min=a.min(0).tolist(), max=a.max(0).tolist()) if lim else {}))); return len(ac) - 1
    for nome, partes, pos in nos:
        pr = []
        for m, v, f, n in partes:
            if m not in mt: mt.append(m)
            v, n = np.asarray(v, "<f4"), np.asarray(n, "<f4"); n = n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9); a = np.abs(n).argmax(1); r = np.arange(len(v)); uv = np.c_[v[r, np.array([2, 0, 0])[a]], v[r, np.array([1, 2, 1])[a]]].astype("<f4")
            pr.append(dict(attributes=dict(POSITION=poe(v, 34962, "VEC3", 5126, True), NORMAL=poe(n.astype("<f4"), 34962, "VEC3", 5126), TEXCOORD_0=poe(uv, 34962, "VEC2", 5126)), indices=poe(np.asarray(f, "<u4").ravel(), 34963, "SCALAR", 5125), material=mt.index(m)))
        me.append(dict(name=nome, primitives=pr)); nd.append(dict(name=nome, mesh=len(me) - 1, translation=[float(q) for q in pos]))
    top = list(range(len(nd)))
    if raiz: nd.append(dict(name=raiz, children=top, rotation=[0, -2**-.5, 0, 2**-.5])); top = [len(nd) - 1]
    while len(B) % 4: B.append(0)
    j = json.dumps(dict(asset=dict(version="2.0", generator="Projetinho Studio"), scene=0, scenes=[dict(nodes=top)], nodes=nd, meshes=me, materials=[material(m) for m in mt], accessors=ac, bufferViews=bv, buffers=[dict(byteLength=len(B))]), separators=(",", ":")).encode(); j += b" " * (-len(j) % 4)
    p = pathlib.Path(p); p.parent.mkdir(parents=True, exist_ok=True); p.write_bytes(struct.pack("<4sII", b"glTF", 2, 28 + len(j) + len(B)) + struct.pack("<I4s", len(j), b"JSON") + j + struct.pack("<I4s", len(B), b"BIN\0") + B)
# Studio (x trás, y esquerda, z cima) -> arquivo de trabalho (frente para +z) e -> referencial do carro no jogo (x trás, y cima, z esquerda)
ver = lambda a: np.c_[a[:, 1], a[:, 2], -a[:, 0]]
carro = lambda a: np.c_[a[:, 0], a[:, 2], a[:, 1]]
