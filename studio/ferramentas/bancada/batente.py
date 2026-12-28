"""Folga do pneu dianteiro com o volante todo virado: quanto a chapa entra no pneu, em milímetros, para cada roda e pneu, contra o conjunto de fábrica.
Uso: batente.py <pasta com as saídas de tests/medidas.gd> [carro]. Carro parado, na altura original; não conta suspensão comprimida."""
import json, sys, glob, pathlib, numpy as np
R = pathlib.Path(__file__).resolve().parents[3]; TIPO = {5121: "u1", 5123: "<u2", 5125: "<u4"}
def malha(c):
    b = (R / f"game/vehicles/{c}/model.glb").read_bytes(); n = int.from_bytes(b[12:16], "little"); j = json.loads(b[20:20 + n]); B = b[28 + n:]; out = {}
    def le(k, t, w): a = j["accessors"][k]; v = j["bufferViews"][a["bufferView"]]; return np.frombuffer(B, t, a["count"] * w, v.get("byteOffset", 0) + a.get("byteOffset", 0)).reshape(-1, w)
    for q in j["nodes"]:
        if "mesh" not in q or q["name"].startswith(("disc_", "caliper_", "wheel", "hub", "door", "mirror")): continue
        for p in j["meshes"][q["mesh"]]["primitives"]:
            v = le(p["attributes"]["POSITION"], "<f4", 3) + np.array(q.get("translation", [0, 0, 0])); i = le(p["indices"], TIPO[j["accessors"][p["indices"]]["componentType"]], 1).reshape(-1, 3).astype(int)
            t = v[i]; pts = np.concatenate([v] + [np.einsum("nij,i->nj", t, np.array(w)) for w in ((1/3, 1/3, 1/3), (.5, .5, 0), (0, .5, .5), (.5, 0, .5))]); out.setdefault((q["name"], j["materials"][p["material"]]["name"]), []).append(pts)
    return {k: np.concatenate(v) for k, v in out.items()}
def entra(P, r, w, giro, hub):
    """Maior profundidade de um ponto da chapa dentro do pneu (ombro arredondado em 22 mm)."""
    d = P - hub; c, s = np.cos(giro), np.sin(giro); x = d[:, 0] * c + d[:, 2] * s; z = -d[:, 0] * s + d[:, 2] * c; y = d[:, 1]
    rad = np.hypot(x, y); a = r - rad; l = w / 2 - np.abs(z); o = .022; q = np.where((a < o) & (l < o), o - np.hypot(np.minimum(a, o) - o, np.minimum(l, o) - o), np.minimum(a, l)); q[rad < r * .70] = -1; q[y < -r + .03] = -1; return q
for f in sorted(glob.glob(sys.argv[1] + f"/m_{sys.argv[2] if len(sys.argv) > 2 else '*'}.txt")):
    L = [l.strip().split(";")[1:] for l in open(f, encoding="utf8", errors="replace") if l.startswith("M;")]
    if not L: print(f, "sem medidas"); continue
    c = L[0][0]; an = json.loads((R / f"game/vehicles/{c}/animations.json").read_text(encoding="utf8"))["wheels"]; ph = json.loads((R / f"game/vehicles/{c}/physics.json").read_text(encoding="utf8"))
    wb = an["rear_x"] - an["front_x"]; tr = an["half_track"] * 2; tg = np.tan(np.radians(ph["steering"]["max_wheel_deg"])); dentro = np.arctan(wb * tg / (wb - tr / 2 * tg)); fora = np.arctan(wb * tg / (wb + tr / 2 * tg))
    M = {k: v for k, v in malha(c).items() if k[0] in ('body', 'bumper_f', 'hood') and k[1] in ('paint', 'clad', 'plastic', 'gloss_black', 'paint_black')}      # só o que se vê por fora; a caixa de roda e o cofre ficam escondidos atrás do pneu
    M = {k: v[(np.abs(v[:, 0] - an["front_x"]) < .55) & (v[:, 2] > .2) & (v[:, 1] < 1.0)] for k, v in M.items()}; M = {k: v[np.unique(np.round(v / .003).astype(int), axis=0, return_index=True)[1]] for k, v in M.items() if len(v)}; res = []; ja = {}
    for _, wh, ti, rim, r, wd, sh, st in L:
        q0 = (r, wd, sh)
        if q0 in ja: res.append((ja[q0], wh, ti, int(rim), int(st), float(r))); continue
        r, wd, sh = float(r), float(wd) / 1000, float(sh); hub = np.array([an["front_x"], r, an["half_track"] + sh]); pior = (0, "", 0)
        for g in (0, dentro, -dentro, fora, -fora):
            for k, v in M.items():
                e = entra(v, r, wd, g, hub).max() * 1000
                if e > pior[0]: pior = (e, "/".join(k), round(float(np.degrees(g))))
        ja[q0] = pior; res.append((pior, wh, ti, int(rim), int(st), r))
    b = next(x for x in res if x[4]); print(f"== {c}: fábrica {b[0][0]:.0f} mm em {b[0][1]} a {b[0][2]}°")
    for rim in sorted({x[3] for x in res}):
        q = [x for x in res if x[3] == rim]; p = max(q, key=lambda x: x[0][0]); m = min(q, key=lambda x: x[0][0]); print(f"   aro {rim}: {len(q)} pneus, pior {p[0][0]:.0f} mm ({p[2]}, {p[0][1]}, {p[0][2]}°), melhor {m[0][0]:.0f} mm, acima da fábrica +5 mm: {sum(x[0][0] > b[0][0] + 5 for x in q)}")
