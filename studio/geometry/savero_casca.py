"""Casca da Savero: a malha da carroceria separada em vidros, revestimentos e painéis com folgas reais. Picape de duas portas: não tem porta traseira nem tampa de vidro;
a caçamba nasce maciça e aqui ganha a boca; o que há dentro dela está em savero_cacamba.py."""
import sys
from sdfkit import *

def build(B, h=.010, log=print):
    body = B.body; P = {}; g = .0036; lado = lambda y, d=.42: d - np.abs(y)
    m = mesh(body, *B.CAIXA, h, half=True); log("malha base", len(m.f))
    _, m = cut(m, lambda x, y, z: np.maximum(B.abertura(x, z), B.ARCO_Y - np.abs(y)), body)
    _, m = cut(m, B.boca, body)
    # ---------- vidros
    P["glass_windshield"], m = split(m, lambda x, y, z: np.maximum(polygon(np.abs(y), z, B.WS, .012), np.maximum(np.maximum(x - B.WS_X, B.base_x(y) - x), B.pillar(x, y, z))), body, .005)
    P["glass_rear"], m = split(m, lambda x, y, z: np.maximum(np.maximum(polygon(np.abs(y), z, B.VIGIA, .001), B.XR - .22 - x), x - B.XR - .02), body, .005)
    sidef = lambda grow: (lambda x, y, z: np.maximum(B.dlo(x, z, grow), lado(y)))
    win, m = cut(m, sidef(0.0), body); P["glass_door_f"], P["trim_bpillar"] = cut(win, lambda x, y, z: x - B.DIV[0][0] - B.DIV[0][1] * (z - B.DIV[0][2]), body)
    if not B.TREND:
        q, m = split(m, lambda x, y, z: np.maximum(polygon(x, z, B.VQ, .001), lado(y)), body, .004); P["glass_quarter"], P["trim_quarter"] = cut(q, lambda x, y, z: polygon(x, z, B.VQ_IN, .001), body)
    # ---------- frente e lanternas
    fr = lambda pol, r=.001: (lambda x, y, z: np.maximum(polygon(B.u_front(x, y), z, pol, r), x - 1.2))
    P["lens_head"], m = split(m, fr(B.LAMP), body, .003); P["open_face"], m = split(m, fr(B.GRADE), body, .002)
    P["open_intake"], m = split(m, fr(B.BOCA), body, .002); P["trim_neblina"], m = split(m, fr(B.NEB), body, .003)
    P["lens_tail"], m = split(m, lambda x, y, z: np.maximum(polygon(B.u_rear(x, y), z, B.TAILL, .001), 4.0 - x), body, .004)
    # ---------- plásticos: molduras dos arcos, saia, soleira e base dos para-choques
    P["clad_moldura"], m = split(m, lambda x, y, z: np.maximum(np.maximum(B.moldura(x, z), .55 - np.abs(y)), z - .95), body, .0016)
    P["clad_soleira"], m = split(m, lambda x, y, z: np.maximum(np.maximum(z - B.soleira(x), np.maximum(1.0 - x, x - 3.5)), .30 - np.abs(y)), body, .002)
    if B.TREND: P["clad_bolso"], m = split(m, lambda x, y, z: np.maximum(polygon(x, z, B.BOLSO) - .010, .5 - np.abs(y)), body, .0016)          # estribo embutido: moldura e fundo em plástico preto
    if not B.TREND:
        s, m = split(m, lambda x, y, z: np.maximum(polygon(x, z, B.SAIA), .5 - np.abs(y)), body, .002); P["clad_door_f"], P["clad_saia"] = split(s, lambda x, y, z: polygon(x, z, B.FD, .004), body, g)
    P["skid_queixo"], m = split(m, lambda x, y, z: np.maximum(z - np.interp(B.u_front(x, y), *np.array(B.QUEIXO).T), x - .62), body, .002)
    # ---------- painéis
    P["hood"], m = split(m, lambda x, y, z: np.maximum(np.maximum(polygon(x, np.abs(y), B.HOOD, .006), B.hood_z(x, y) - z), x - B.base_x(y) + .012), body, g)
    P["bumper_f"], m = split(m, lambda x, y, z: np.maximum(polygon(x, z, B.FB), x - .75), body, g)
    P["tailgate"], m = split(m, lambda x, y, z: np.maximum(np.maximum(B.gate(x, y, z), B.GATE_X - x), B.GATE_Z - z), body, g)
    if not B.TREND: P["clad_faixa"], P["tailgate"] = split(P["tailgate"], lambda x, y, z: np.maximum(polygon(np.abs(y), z, B.FAIXA, .001), 4.2 - x), body, .0004)
    P["clad_bumper_r"], m = split(m, lambda x, y, z: np.maximum(polygon(x, z, B.RB), B.RA + .20 - x), body, g); P["skid_tras"], P["clad_bumper_r"] = split(P["clad_bumper_r"], lambda x, y, z: np.maximum(np.maximum(polygon(np.abs(y), z, B.PRATA, .001), 4.25 - x), .285 - z), body, .002)
    P["roof"], m = split(m, lambda x, y, z: np.maximum(np.maximum(polygon(x, np.abs(y), B.ROOF), B.ROOF_Z - z), x - B.wall_x(y, z) + .030), body, .004)
    P["door_f"], m = split(m, lambda x, y, z: np.maximum(polygon(x, z, B.FD, .004), lado(y, .40)), body, g)
    P["fender_f"], m = split(m, lambda x, y, z: x - B.PARA_X, body, g); P["side"] = m
    s, P["door_f"] = cut(P["door_f"], sidef(.013), body); P["seal_door_f"] = s; s, P["side"] = cut(P["side"], sidef(.013), body); P["seal_side"] = s
    from apoio import sem_lascas; return {k: v for k, v in ((k, sem_lascas(v)) for k, v in P.items()) if len(v.f)}

def prova(B):
    """Malha rápida do corpo, para ver no Blender sem gerar o carro inteiro."""
    import time, pathlib
    t = time.time(); P = build(B, float(sys.argv[1]) if len(sys.argv) > 1 else .012); out = {}; from apoio import sem_lascas, macia
    for k, m in P.items():
        print(f"{k:18s} {len(m.f):7d}  x {m.v[:,0].min():.2f}..{m.v[:,0].max():.2f}  z {m.v[:,2].min():.2f}..{m.v[:,2].max():.2f}  y max {m.v[:,1].max():.3f}")
        if not k.startswith(("open", "lens", "trim")): m = refine(m, B.body, 7., .0024, 3); m = m if k.startswith("glass") else macia(m, B.body, .006)
        mm = mirror(hem(m) if not k.startswith(("glass", "lens", "open", "seal", "trim")) else m); out[k + ".v"], out[k + ".f"], out[k + ".n"] = mm.v.astype("f4"), mm.f.astype("i4"), mm.n.astype("f4")
    import solids; c = solids.rbox(((B.BX0 + B.BX1) / 2, 0, .82), ((B.BX1 - B.BX0) / 2 + .02, .66, .20), .01); out["open_fundo.v"], out["open_fundo.f"], out["open_fundo.n"] = c.v.astype("f4"), c.f.astype("i4"), c.n.astype("f4")
    out["rodas"] = np.array([B.FA, B.RA, B.RW, B.HW - .108, .200]); p = pathlib.Path(__file__).parents[1] / "workspace"; np.savez(p / "body_preview.npz", **out); print(f"{time.time()-t:.1f}s")
