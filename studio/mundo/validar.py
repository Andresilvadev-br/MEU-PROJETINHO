"""Confere o mundo já gravado: arquivos inteiros, vias ligadas, piso contínuo, obstáculo dentro da pista e lugares alcançáveis.
Uso, dentro de studio/: python -m mundo.validar"""
import json, struct, sys, zlib
from pathlib import Path
import numpy as np
import networkx as nx

SAIDA = Path(__file__).resolve().parents[2] / "game" / "world"
MEIA = {"avenida": 10.8, "avenida_simples": 6.6, "coletora": 5.4, "rua": 4.2, "pedra": 3.7, "simples": 5.0, "terra": 3.3, "br": 12.5, "rotatoria": 6.5}
FAIXA = {"avenida": 4.6, "avenida_simples": 2.7, "coletora": 2.4, "rua": 1.9, "pedra": 1.7, "simples": 1.8, "terra": 1.4, "br": 8.9, "rotatoria": 0.0}


def le(f):
    b = f.read_bytes(); assert b[:4] == b"SET1", f; n = struct.unpack("<I", b[4:8])[0]; cab = json.loads(b[8:8 + n]); corpo = b[8 + n:]
    out = {k: zlib.decompress(corpo[i:i + c]) for k, (i, c, o) in cab["b"].items()}; assert all(len(out[k]) == cab["b"][k][2] for k in out), f
    return cab, out


def main():
    erros = []; diz = lambda ok, t: (print("[ok]   " if ok else "[FALHA]", t), None if ok else erros.append(t))
    d = json.loads((SAIDA / "regiao.json").read_text(encoding="utf8")); ns, L = d["setores"], d["lado"]
    piso = np.zeros((ns * L, ns * L), np.uint8); obs = []; faltam = []
    for y in range(ns):
        for x in range(ns):
            f = SAIDA / "setores" / f"p_{x}_{y}.set"
            if not f.exists(): faltam.append((x, y)); continue
            _, b = le(f); piso[y * L:(y + 1) * L, x * L:(x + 1) * L] = np.frombuffer(b["piso"], np.uint8).reshape(L, L)
            if "ob" in b: o = np.frombuffer(b["ob"], "<f4").reshape(-1, 7).astype(float); obs.append(np.c_[o[:, 0] + x * L, o[:, 1] + y * L, o[:, 2:]])
    diz(not faltam, f"{ns * ns - len(faltam)} setores inteiros e legíveis, faltando {faltam[:5]}"); obs = np.vstack(obs)
    # vias: tudo num só pedaço, sem costura
    G = nx.Graph(); no = lambda p: (round(p[0]), round(p[1]))
    for v in d["vias"]:
        for a, b in zip(v["p"], v["p"][1:]): G.add_edge(no(a), no(b), w=float(np.hypot(a[0] - b[0], a[1] - b[1])))
    partes = sorted(nx.connected_components(G), key=len, reverse=True); km = sum(e[2]["w"] for e in G.edges(data=True)) / 1000
    print(f"       malha de {km:.1f} km em {len(partes)} pedaço(s)"); soltas = []
    for c in partes[1:]:
        P, Q = np.array(list(c), float), np.array(list(partes[0]), float); soltas.append(round(float(min(np.linalg.norm(Q - p, axis=1).min() for p in P)), 1))
    diz(all(s < 30 for s in soltas), f"pedaços soltos a no máximo 30 m da malha principal: {soltas}")
    # piso por baixo do caminho de quem dirige na faixa da direita, nos dois sentidos
    ruins = {}; n = 0
    for v in d["vias"]:
        for P in (np.array(v["p"], float), np.array(v["p"][::-1], float))[:1 if v["t"] == "rotatoria" else 2]:
            for a, b in zip(P, P[1:]):
                C = np.linalg.norm(b - a)
                if C < 1: continue
                u = (b - a) / C; q = a + u * np.arange(0, C, 2.0)[:, None] + np.array([u[1], -u[0]]) * FAIXA[v["t"]]; i = np.clip(q.astype(int), 0, ns * L - 1); fora = np.isin(piso[i[:, 1], i[:, 0]], (0, 5, 6, 8)); n += len(q)
                for w in q[fora]: ruins.setdefault((int(w[0] // 40) * 40, int(w[1] // 40) * 40, v["t"]), []).append(1)
    # a ponta de cada rua cruza a outra pela calçada da esquina no cálculo reto: só conta mancha grande
    grandes = {k: len(v) for k, v in ruins.items() if len(v) >= 6}; diz(not grandes, f"faixa da direita sempre em pista ({n} pontos); manchas: {sorted(grandes.items(), key=lambda q: -q[1])[:8]}")
    # obstáculos em pista
    i = np.clip(obs[:, :2].astype(int), 0, ns * L - 1); dentro = obs[np.isin(piso[i[:, 1], i[:, 0]], (1, 2, 3, 4, 9))]; dentro = dentro[(dentro[:, 3] == 0) | (dentro[:, 2] < 3)]
    patio = np.array([[l["x"], l["y"], l["w"]] for l in d["lugares"]]); dentro = np.array([o for o in dentro if (np.hypot(patio[:, 0] - o[0], patio[:, 1] - o[1]) > patio[:, 2]).all()]).reshape(-1, 7)      # sucata e bombas ficam no pátio do lugar, de propósito
    from scipy.ndimage import minimum_filter
    pista = minimum_filter(np.isin(piso, (1, 2, 3, 4, 9)).astype(np.uint8), 5); i = dentro[:, :2].astype(int); meio = dentro[pista[i[:, 1], i[:, 0]] > 0]
    diz(len(meio) == 0, f"nenhum poste, placa ou defensa no meio da pista: {[tuple(int(c) for c in m[:2]) for m in meio[:10]]} ({len(meio)})")
    P = np.array([p for v in d["vias"] for p in v["p"]], float); longe = [l["id"] for l in d["lugares"] if np.linalg.norm(P - [l["x"], l["y"]], axis=1).min() > 150]; diz(not longe, f"{len(d['lugares'])} lugares perto de via; longe: {longe}")
    print(f"RESULTADO: {len(erros)} falha(s)"); return len(erros)


if __name__ == "__main__": sys.exit(1 if main() else 0)
