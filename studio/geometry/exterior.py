"""Exterior de qualquer carro do Studio: painéis com pivôs, maçanetas, limpadores, caixas de roda e escape. O rosto (faróis, grades, acessórios) vem do módulo do carro."""
import sys
from apoio import *
from apoio import _o

def cached(h):
    import hashlib, pickle, inspect, sdfkit, casca
    forma = sys.modules.get(B.__name__.replace('_body', '_forma')); key = hashlib.sha1((inspect.getsource(B) + (inspect.getsource(forma) if forma else '') + inspect.getsource(casca) + inspect.getsource(sdfkit) + str(h)).encode()).hexdigest()[:16]; f = OUT / f"cache_body_{key}.pkl"; OUT.mkdir(exist_ok=True)
    if f.exists(): return pickle.loads(f.read_bytes())
    P = B.build(h, log=lambda *a: None); f.write_bytes(pickle.dumps(P)); return P

def main(h):
    P = dict(cached(h)); k = Kit(); H = lambda m, d=.012: hem(m, d)
    for q in ("side", "bumper_r", "tailgate", "clad", "moldura", "moldura_porta"):      # quina com poucos pontos quebra o reflexo em zigue-zague
        if q in P and len(P[q].f): P[q] = refine(P[q], body, 8., .0024)
    for q in ("side", "fender_f", "bumper_r", "tailgate", "door_f", "door_r", "moldura", "moldura_porta", "clad", "lens_tail", "glass_rear"):
        if q in P and hasattr(P[q], "f"): P[q] = macia(P[q], body)
    for q in ("side", "bumper_r"):
        w_ = aba(P[q], lambda x, y, z: np.where(x > B.GATE_X - .02, np.where(z > B.GATE_Z - .01, B.gate(x, y, z), 9.), 9.))
        if w_ is not None: k.add("body", "jamb", mirror(w_, False))
    k.node("body"); k.node("bumper_f"); k.node("bumper_r"); k.node("hood", B.PIV["hood"]); k.node("tailgate", B.PIV["tailgate"]); V = lambda n, sg: (B.PIV[n][0], sg * B.PIV[n][1], B.PIV[n][2])
    for s, sg in (("l", 1), ("r", -1)):
        k.node("door_f" + s, V("door_f", sg)); k.node("door_r" + s, V("door_r", sg)); k.node("window_f" + s, parent="door_f" + s); k.node("window_r" + s, parent="door_r" + s)
        k.node("mirror_" + s, V("mirror", sg), "door_f" + s)
    k.add("body", "paint", mirror(H(P["side"])), mirror(H(P["fender_f"]))); k.add("body", getattr(B, "TETO", "roof_paint"), mirror(H(P["roof"])))
    k.add("body", "clad", mirror(H(offset(P["clad"], .004), .016)))
    if len(P["skid"].f): k.add("body", "skid", mirror(H(offset(P["skid"], .006), .016)))
    k.add("body", "gloss_black", mirror(P["seal_side"])); faixa_ = lambda x, y, z: np.minimum(np.minimum(z - B.FRIT[0], B.FRIT[1] - z), -.024 - np.maximum(polygon(np.abs(y), z, B.WS, .012), B.pillar(x, y, z))); frit = cut(P["glass_windshield"], faixa_, body)[0]; ws_ = offset(cut(P["glass_windshield"], faixa_, body, -.008)[1], -.0015); k.add("body", "glass_front", mirror(ws_)); k.add("body", "gloss_black", mirror(frit)); (both(k, "door_r%s", "glass_side", P["glass_quarter"]) if getattr(B, "VIDRO_PORTA", 0) else k.add("body", "glass_side", mirror(P["glass_quarter"])))
    bf = subdivide(P["bumper_f"], body, .006); k.add("bumper_f", "paint", mirror(H(subdivide(bf, body, .003) if getattr(B, "FRENTE_FINA", 1) else bf))); k.add("bumper_r", "paint", mirror(H(P["bumper_r"]))); k.add("hood", "paint", mirror(H(subdivide(P["hood"], body), .018)))
    gt_k, gt_p = cut(P["tailgate"], lambda x, y, z: np.maximum(B.GT_K[0] - z, B.GT_K[1] - np.abs(y)), body); k.add("tailgate", "paint", mirror(H(subdivide(gt_p, body, .006) if getattr(B, "MALA", 0) else gt_p, .018))); 
    if len(gt_k.f): k.add("tailgate", "gloss_black", mirror(H(gt_k, .018)))      # acabamento preto entre o vidro e a coluna
    k.add("body" if getattr(B, "MALA", 0) else "tailgate", "glass_side", mirror(hem(P["glass_rear"], .005))); fr_ = cut(P["glass_rear"], lambda x, y, z: -np.maximum(polygon(x, np.abs(y), B.RG, .03) + .030, B.RG_Z + .030 - z), body)[0]
    if len(fr_.f): k.add("body" if getattr(B, "MALA", 0) else "tailgate", "black", mirror(offset(fr_, -.0055)))      # faixa preta serigrafada que esconde a cola e o acabamento      # no sedã o vidro fica na carroceria
    for d in "fr":
        both(k, f"door_{d}%s", "paint", H(P[f"door_{d}"], .016)); both(k, f"door_{d}%s", "gloss_black", P[f"seal_door_{d}"]); g_ = P[f"glass_door_{d}"]; both(k, f"window_{d}%s", "glass_side", offset(cut(g_, lambda x, y, z: x - B.TRI, body)[1], -.004))
        if d == "f": both(k, "door_f%s", "gloss_black", cut(g_, lambda x, y, z: x - B.TRI, body)[0])      # triângulo preto do retrovisor
    pil_f, pil_r = cut(P["trim_bpillar"], lambda x, y, z: x - B.bcut(z), body); both(k, "door_f%s", "gloss_black", pil_f); both(k, "door_r%s", "gloss_black", pil_r)
    for d in "fr":
        if "clad_door_" + d in P: both(k, f"door_{d}%s", "clad", H(offset(P["clad_door_" + d], .004), .016))
    B.rosto(k, P)
    if getattr(B, "FAROL_LIMPO", 0):          # a dobra da chapa não aparece dentro do farol, atrás da lente
        dentro = lambda x, y, z: np.maximum(np.maximum(polygon(B.u_front(x, y), z, B.LAMP) + .0012, raw(x, y, z) + .0022), x - 1.2)
        for q in (("body", "paint"), ("hood", "paint"), ("bumper_f", "paint")):
            if q in k.parts: k.parts[q] = [cut(m, dentro)[1] for m in k.parts[q]]
    # ---------- maçanetas
    for d, (hx, hz) in B.HANDLE.items():
        x = np.linspace(hx - .088, hx + .088, 22); q = (x - hx) / .088; p = side_pt(x, np.full(22, hz), .006 + .012 * (1 - q**4)); sec = np.array([(.0085 * np.cos(a), .0135 * np.sin(a)) for a in np.linspace(0, 2 * np.pi, 14, endpoint=False)]); both(k, f"door_{d}%s", getattr(B, "MACANETA", "paint"), sweep(p, 1 - .25 * q**6, section=sec, up=(0, 0, 1)))
    # ---------- frisos, racks, antena, limpadores
    # limpadores: palhetas deitadas na base do vidro; cada braço gira no próprio eixo e a palheta acompanha a curvatura
    from scipy.optimize import least_squares
    from scipy.spatial.transform import Rotation as Rot
    def wsp(y, z, off): y, z = np.broadcast_arrays(np.asarray(y, float), np.asarray(z, float)); x = bis(lambda x: raw(x, y, z), np.full(y.shape, .9), np.full(y.shape, 2.2)); p = np.stack([x, y, z], -1); return p + normals(raw, p.reshape(-1, 3)).reshape(p.shape) * _o(off)
    keys = {}; ZL = B.LIMP_Z
    for nm, y0, y1, py in (*B.LIMP,):
        piv = wsp(py, ZL, .004); yy = np.linspace(y0, y1, 26); zz = ZL + .0115 + .006 * np.linspace(0, 1, 26); foot_ = wsp(yy, zz, .004); k.node(nm, tuple(piv)); hh = np.interp(np.linspace(0, 1, 26), [0, .45, .55, 1], [.0035, .0075, .0075, .0025])
        k.add(nm, "rubber", sweep(foot_ + [0, 0, .001], .0032, 6)); k.add(nm, "black", sweep(wsp(yy, zz, .0125), 1, section=np.array([(-.0075, -.0035), (.0075, -.0035), (.0045, .0035), (-.0030, .0055)]), up=(0, 0, 1)))
        ay = np.linspace(py, yy[13], 14); az = np.interp(np.linspace(0, 1, 14), [0, .3, 1], [ZL + .001, ZL + .008, zz[13]]); arm = wsp(ay, az, np.interp(np.linspace(0, 1, 14), [0, .25, 1], [.010, .020, .021])); k.add(nm, "black", sweep(arm, 1, section=np.array([(-.0075, -.003), (.0075, -.003), (.006, .003), (-.006, .003)]), up=(0, 0, 1)), xform(lathe([(0, .016), (.010, .015), (.013, .008), (.014, -.006)], 20, "z"), piv), rbox(tuple(wsp(yy[13], zz[13], .016)), (.007, .018, .006), .003))
        n0 = normals(raw, wsp((y0 + y1) / 2 * .5 + py * .5, ZL + .098, 0)[None])[0]; t1 = np.cross(n0, [0, 1, 0]); t1 /= np.linalg.norm(t1); t2 = np.cross(n0, t1); Q = []; v = np.zeros(2); L_ = foot_ - piv
        sg = 1 if (Rot.from_rotvec(n0 * .3).apply(L_[-1:])[0, 2] > L_[-1, 2]) else -1
        for a in np.linspace(0, np.radians(78), 14):
            R_ = lambda v: Rot.from_rotvec(t1 * v[0] + t2 * v[1]) * Rot.from_rotvec(n0 * sg * a)
            def err(v):
                p = R_(v).apply(L_) + piv; g = np.maximum(np.linalg.norm(gradient(raw, p), axis=1), .3); d = raw(*p.T) / g - .004; return np.r_[np.where(d < 0, 6 * d, d) * 100, v * .02]
            v = least_squares(err, v).x if a > 0 else np.zeros(2); q = R_(v).as_rotvec(); d = err(v)[:-2]; Q.append(Rot.from_rotvec([-q[0], -q[2], -q[1]]).as_quat().round(6).tolist())      # referencial do jogo: x, z, y
            if a > 1.3: print(f"  {nm}: 78 graus, palheta entre {min(d.min() / 6, 0) * 10 + 4:.1f} e {max(d.max(), 0) * 10 + 4:.1f} mm do vidro")
        keys[nm] = Q
    import json; (OUT / "wipers.json").write_text(json.dumps({"period": 1.35, "keys": keys}))
    # ---------- caixas de roda, molas, braços, assoalho e linha de escape
    for xa in (FA, RA):                     # caixa de roda: forração contínua da borda do para-lama até o fundo, visível por dentro
        th = np.radians(np.linspace(-26, 206, 72)); X_, Z_ = B.caixa(xa, th)
        ye = bis(lambda y: -raw(X_, y, Z_), np.full(72, .98), np.full(72, .45)) - .007; prof_ = [(1.0, None), (1.012, .06), (1.030, .14), (1.040, .5), (1.040, 1.0), (.96, 1.0), (.36, 1.0)]
        G_ = np.stack([np.stack([xa + (X_ - xa) * q, ye if v is None else ye + (.472 - ye) * v, RW + (Z_ - RW) * q], -1) for q, v in prof_]); n_ = len(prof_); f_ = np.array([w for i in range(n_ - 1) for j in range(71) for w in ([i * 72 + j, (i + 1) * 72 + j, (i + 1) * 72 + j + 1], [i * 72 + j, (i + 1) * 72 + j + 1, i * 72 + j + 1])])
        lin = autonormal(G_.reshape(-1, 3), f_, 50); mid = lin.v[:, [0, 2]] - [xa, RW]; lin = lin if (lin.n[:, [0, 2]] * mid).sum() < 0 else reverse(lin); both(k, "body", "black", lin, offset(reverse(lin), 0))
    DR = RW - .329                          # a suspensão acompanha a altura da roda
    for nm, xa in (("f", FA), ("r", RA)):
        t = np.linspace(0, 1, 110); r = .058 if nm == "f" else .052; base = np.array([xa + (.02 if nm == "f" else .14), .575 if nm == "f" else .50, .40 + DR]); hel = base + np.c_[r * np.cos(t * 2 * np.pi * 5.5), r * np.sin(t * 2 * np.pi * 5.5), t * .24] + [0, 0, 0]; both(k, "spring_" + nm + "%s", "spring", sweep(hel, .0065, 8)); both(k, "spring_" + nm + "%s", "metal_dark", sweep([base - [0, 0, .14], base + [0, 0, .12]], .024, 14), sweep([base + [0, 0, .1], base + [0, 0, .28]], .011, 10))
    both(k, "body", "metal_dark", sweep([(FA + .02, .62, .235 + DR), (FA + .05, .42, .225 + DR), (FA + .16, .30, .235 + DR)], [.018, .024, .018], 10), sweep([(FA - .02, .60, .245 + DR), (FA - .10, .32, .235 + DR)], .013, 8), sweep([(RA, .60, .30 + DR), (RA - .18, .56, .33 + DR), (RA - .42, .53, .315 + DR)], .030, 12)); k.add("body", "metal_dark", sweep([(RA - .16, -.56, .32 + DR), (RA - .16, .56, .32 + DR)], .034, 14)); both(k, "body", "metal", xform(lathe([(0, .02), (.062, .02), (.062, -.05), (.035, -.09), (0, -.09)], 24), (FA, B.CUBO, RW)), xform(lathe([(0, .02), (.055, .02), (.055, -.05), (0, -.06)], 24), (RA, B.CUBO, RW)))
    B.escape(k)
    k.save("exterior")
if __name__ == "__main__": main(float(sys.argv[1]) if len(sys.argv) > 1 else .012)
