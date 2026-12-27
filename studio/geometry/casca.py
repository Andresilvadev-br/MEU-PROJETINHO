"""Casca de qualquer carro: extrai a malha da forma do carro (B) e a separa em vidros, revestimentos e painéis com folgas reais.
O módulo do carro traz as curvas, os contornos e a função cortes(P, m), que abre faróis, grades e lanternas."""
import sys
from sdfkit import *

def build(B, h=.010, log=print):
    body = B.body
    P = {}
    m = mesh(body, *B.CAIXA, h, half=True)
    log("malha base", len(m.f)); g = .0036
    _, m = cut(m, lambda x, y, z: np.maximum(B.arch(x, z, .380), B.ARCO_Y - np.abs(y)), body)
    # vidros
    ws_f = lambda x, y, z: np.maximum(polygon(np.abs(y), z, B.WS, .012), np.maximum(np.maximum(x - B.WS_X, B.base_x(y) - x), B.pillar(x, y, z)))
    P["glass_windshield"], m = split(m, ws_f, body, .005)
    rg_f = lambda x, y, z: np.maximum(polygon(x, np.abs(y), B.RG, .015), B.RG_Z - z)
    P["glass_rear"], m = split(m, rg_f, body, .005)
    sidef = lambda grow: (lambda x, y, z: np.maximum(B.dlo(x, z, grow), .42 - np.abs(y)))
    win, m = cut(m, sidef(0.0), body)
    corte = lambda i: (lambda x, y, z: x - B.DIV[i][0] - B.DIV[i][1] * (z - B.DIV[i][2]))          # divisas dos vidros: fim da porta da frente, começo da de trás, fim dela e começo do vidro fixo
    wf, win = cut(win, corte(0), body); pil, win = cut(win, corte(1), body); wr, win = cut(win, corte(2), body); pil2, wq = cut(win, corte(3), body)
    P["glass_door_f"], P["glass_door_r"], P["glass_quarter"] = wf, wr, wq
    P["trim_bpillar"] = merge(pil, pil2)
    m = B.cortes(P, m)
    # revestimento plástico: molduras dos arcos, soleira e base dos para-choques
    clad = lambda x, y, z: np.maximum(B.cladline(x, z), .12 - z)
    P["clad"], m = split(m, clad, body, .002)
    P["skid"], P["clad"] = split(P["clad"], lambda x, y, z: np.maximum(np.maximum(B.skid(x, y, z), np.minimum(x - .5, (B.RA + .379) - x)), .20 - z), body, .003)
    if getattr(B, "PORTA_PLASTICA", 0):                 # a porta leva junto a parte de baixo do revestimento
        for d, pl in (("f", B.FD), ("r", B.RD)): P["clad_door_" + d], P["clad"] = split(P["clad"], lambda x, y, z: np.maximum(polygon(x, z, pl, .006), .40 - np.abs(y)), body, g)
    # painéis
    P["hood"], m = split(m, lambda x, y, z: np.maximum(np.maximum(polygon(x, np.abs(y), B.HOOD, .01), B.HOOD_Z - z), x - B.base_x(y) + .004), body, g)
    P["roof"], m = split(m, lambda x, y, z: np.maximum(polygon(x, np.abs(y), B.ROOF), B.ROOF_Z - z), body, .004)
    P["bumper_f"], m = split(m, lambda x, y, z: np.maximum(polygon(x, z, B.FB), x - .75), body, g)
    P["tailgate"], m = split(m, lambda x, y, z: np.maximum(np.maximum(B.gate(x, y, z), B.GATE_X - x), B.GATE_Z - z), body, g)
    P["bumper_r"], m = split(m, lambda x, y, z: np.maximum(polygon(x, z, B.RB), B.RA + .129 - x), body, g)
    P["door_f"], m = split(m, lambda x, y, z: np.maximum(polygon(x, z, B.FD, .006), .40 - np.abs(y)), body, g)
    P["door_r"], m = split(m, lambda x, y, z: np.maximum(polygon(x, z, B.RD, .006), .40 - np.abs(y)), body, g)
    P["fender_f"], m = split(m, lambda x, y, z: x - B.PARA_X, body, g)
    P["side"] = m
    for k in ("door_f", "door_r"):                        # borracha preta em volta dos vidros
        s, P[k] = cut(P[k], sidef(.014), body); P["seal_" + k] = s
    s, P["side"] = cut(P["side"], sidef(.014), body); P["seal_side"] = s
    return P


def prova(B):
    """Malha rápida de um corpo, para ver no Blender sem gerar o carro inteiro."""
    import time, pathlib
    t = time.time(); h = float(sys.argv[1]) if len(sys.argv) > 1 else .012
    P = build(B, h); out = {}
    for k, m in P.items():
        if len(m.f) == 0: print("VAZIO", k); continue
        print(f"{k:18s} {len(m.f):7d}  x {m.v[:,0].min():.2f}..{m.v[:,0].max():.2f}  z {m.v[:,2].min():.2f}..{m.v[:,2].max():.2f}  y max {m.v[:,1].max():.3f}")
        mm = mirror(hem(m) if not k.startswith(("glass", "lens", "open", "seal", "trim")) else m)
        out[k + ".v"], out[k + ".f"], out[k + ".n"] = mm.v.astype("f4"), mm.f.astype("i4"), mm.n.astype("f4")
    out["rodas"] = np.array([B.FA, B.RA, B.RW, B.HW - .1125, B.RW * .66]); p = pathlib.Path(__file__).parents[1] / "workspace"; p.mkdir(exist_ok=True); np.savez(p / "body_preview.npz", **out); print(f"{time.time()-t:.1f}s")
