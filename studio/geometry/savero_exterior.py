"""Exterior das Saveros: picape de duas portas com caçamba. Mesmas peças e nomes de nó do exterior comum, sem portas de trás e com a tampa que abre para baixo."""
import sys
from exterior import cached
from apoio import *
from apoio import _o
from savero_cacamba import cacamba

def limpadores(k):
    """Palhetas deitadas na base do vidro; cada braço gira no próprio eixo e a palheta acompanha a curvatura (mesmo método do exterior comum)."""
    from scipy.optimize import least_squares
    from scipy.spatial.transform import Rotation as Rot
    import json
    def wsp(y, z, off): y, z = np.broadcast_arrays(np.asarray(y, float), np.asarray(z, float)); x = bis(lambda x: raw(x, y, z), np.full(y.shape, .9), np.full(y.shape, 2.2)); p = np.stack([x, y, z], -1); return p + normals(raw, p.reshape(-1, 3)).reshape(p.shape) * _o(off)
    keys = {}; ZL = B.LIMP_Z
    for nm, y0, y1, py in B.LIMP:
        piv = wsp(py, ZL, .004); yy = np.linspace(y0, y1, 26); zz = ZL + .0115 + .006 * np.linspace(0, 1, 26); foot_ = wsp(yy, zz, .004); k.node(nm, tuple(piv)); hh = np.interp(np.linspace(0, 1, 26), [0, .45, .55, 1], [.0035, .0075, .0075, .0025])
        k.add(nm, "rubber", sweep(foot_ + [0, 0, .001], .0032, 6)); k.add(nm, "black", sweep(wsp(yy, zz, .0125), 1, section=np.array([(-.0075, -.0035), (.0075, -.0035), (.0045, .0035), (-.0030, .0055)]), up=(0, 0, 1)))
        ay = np.linspace(py, yy[13], 14); az = np.interp(np.linspace(0, 1, 14), [0, .3, 1], [ZL + .001, ZL + .008, zz[13]]); arm = wsp(ay, az, np.interp(np.linspace(0, 1, 14), [0, .25, 1], [.010, .020, .021])); k.add(nm, "black", sweep(arm, 1, section=np.array([(-.0075, -.003), (.0075, -.003), (.006, .003), (-.006, .003)]), up=(0, 0, 1)), xform(lathe([(0, .016), (.010, .015), (.013, .008), (.014, -.006)], 20, "z"), piv), rbox(tuple(wsp(yy[13], zz[13], .016)), (.007, .018, .006), .003))
        n0 = normals(raw, wsp((y0 + y1) / 2 * .5 + py * .5, ZL + .098, 0)[None])[0]; t1 = np.cross(n0, [0, 1, 0]); t1 /= np.linalg.norm(t1); t2 = np.cross(n0, t1); Q = []; v = np.zeros(2); L_ = foot_ - piv
        sg = 1 if (Rot.from_rotvec(n0 * .3).apply(L_[-1:])[0, 2] > L_[-1, 2]) else -1
        for a in np.linspace(0, np.radians(78), 14):
            R_ = lambda v: Rot.from_rotvec(t1 * v[0] + t2 * v[1]) * Rot.from_rotvec(n0 * sg * a)
            def err(v): p = R_(v).apply(L_) + piv; g = np.maximum(np.linalg.norm(gradient(raw, p), axis=1), .3); d = raw(*p.T) / g - .004; return np.r_[np.where(d < 0, 6 * d, d) * 100, v * .02]
            v = least_squares(err, v).x if a > 0 else np.zeros(2); q = R_(v).as_rotvec(); d = err(v)[:-2]; Q.append(Rot.from_rotvec([-q[0], -q[2], -q[1]]).as_quat().round(6).tolist())
            if a > 1.3: print(f"  {nm}: 78 graus, palheta entre {min(d.min() / 6, 0) * 10 + 4:.1f} e {max(d.max(), 0) * 10 + 4:.1f} mm do vidro")
        keys[nm] = Q
    (OUT / "wipers.json").write_text(json.dumps({"period": 1.35, "keys": keys}))

def rodagem(k):
    """Caixas de roda, McPherson na frente, eixo de torção atrás."""
    for xa in (FA, RA):
        th = np.radians(np.linspace(-26, 206, 72)); X_, Z_ = B.caixa(xa, th)
        ye = bis(lambda y: -raw(X_, y, Z_), np.full(72, .98), np.full(72, .45)) - .007; prof_ = [(1.0, None), (1.012, .06), (1.030, .14), (1.040, .5), (1.040, 1.0), (.96, 1.0), (.36, 1.0)]
        G_ = np.stack([np.stack([xa + (X_ - xa) * q, ye if v is None else ye + (.505 - ye) * v, RW + (Z_ - RW) * q], -1) for q, v in prof_]); n_ = len(prof_); f_ = np.array([w for i in range(n_ - 1) for j in range(71) for w in ([i * 72 + j, (i + 1) * 72 + j, (i + 1) * 72 + j + 1], [i * 72 + j, (i + 1) * 72 + j + 1, i * 72 + j + 1])])
        lin = autonormal(G_.reshape(-1, 3), f_, 50); mid = lin.v[:, [0, 2]] - [xa, RW]; lin = lin if (lin.n[:, [0, 2]] * mid).sum() < 0 else reverse(lin); both(k, "body", "black", lin, offset(reverse(lin), 0))
    DR = RW - .329
    for nm, xa in (("f", FA), ("r", RA)):
        t = np.linspace(0, 1, 110); r = .058 if nm == "f" else .052; base = np.array([xa + (.02 if nm == "f" else .10), .575 if nm == "f" else .45, .40 + DR]); hel = base + np.c_[r * np.cos(t * 2 * np.pi * 5.5), r * np.sin(t * 2 * np.pi * 5.5), t * (.24 if nm == "f" else .20)]
        both(k, "spring_" + nm + "%s", "spring", sweep(hel, .0065, 8)); both(k, "spring_" + nm + "%s", "metal_dark", sweep([base - [0, 0, .14], base + [0, 0, .12]], .024, 14), sweep([base + [0, 0, .1], base + [0, 0, .24]], .011, 10))
    both(k, "body", "metal_dark", sweep([(FA + .02, .60, .235 + DR), (FA + .05, .42, .225 + DR), (FA + .16, .30, .235 + DR)], [.018, .024, .018], 10), sweep([(FA - .02, .58, .245 + DR), (FA - .10, .32, .235 + DR)], .013, 8), sweep([(RA, .58, .30 + DR), (RA - .18, .54, .33 + DR), (RA - .42, .51, .315 + DR)], .030, 12)); k.add("body", "metal_dark", sweep([(RA - .16, -.54, .32 + DR), (RA - .16, .54, .32 + DR)], .034, 14)); both(k, "body", "metal", xform(lathe([(0, .02), (.062, .02), (.062, -.05), (.035, -.09), (0, -.09)], 24), (FA, B.CUBO, RW)), xform(lathe([(0, .02), (.055, .02), (.055, -.05), (0, -.06)], 24), (RA, B.CUBO, RW)))

def main(h):
    P = dict(cached(h)); k = Kit(); H = lambda m, d=.012: hem(m, d); tem = lambda q: q in P and len(P[q].f)
    fino = {"side", "tailgate", "clad_faixa", "clad_bumper_r", "skid_tras", "clad_saia", "clad_door_f", "clad_moldura", "door_f", "fender_f", "bumper_f", "hood", "skid_queixo", "clad_soleira"}
    for q in fino:
        if tem(q): P[q] = refine(P[q], body, 7., .0024, 3)
    for q in fino | {"roof", "glass_rear"}:
        if tem(q): P[q] = macia(P[q], body, .006)
    for n in ("body", "bumper_f", "bumper_r"): k.node(n)
    k.node("hood", B.PIV["hood"]); k.node("tailgate", B.PIV["tailgate"]); V = lambda n, sg: (B.PIV[n][0], sg * B.PIV[n][1], B.PIV[n][2])
    for s, sg in (("l", 1), ("r", -1)): k.node("door_f" + s, V("door_f", sg)); k.node("window_f" + s, parent="door_f" + s); k.node("mirror_" + s, V("mirror", sg), "door_f" + s)
    w_ = aba(P["side"], lambda x, y, z: np.where((x > B.GATE_X - .02) & (z > B.GATE_Z - .01), B.gate(x, y, z), 9.))
    if w_ is not None: k.add("body", "jamb", mirror(w_, False))
    k.add("body", "paint", mirror(H(P["side"])), mirror(H(P["fender_f"])), mirror(H(P["roof"])))
    for q in ("clad_moldura", "clad_soleira", "clad_saia", "clad_bolso"):
        if tem(q): k.add("body", "clad", mirror(H(P[q])))
    k.add("bumper_f", "paint", mirror(H(P["bumper_f"]))); k.add("bumper_f", "paint" if B.TREND else "skid", mirror(H(P["skid_queixo"]))); k.add("hood", "paint", mirror(H(P["hood"], .018)))
    k.add("bumper_r", "clad", mirror(H(P["clad_bumper_r"]))); k.add("bumper_r", "clad" if B.TREND else "skid", mirror(H(P["skid_tras"])))
    k.add("tailgate", "paint", mirror(H(P["tailgate"], .018)))
    if tem("clad_faixa"): k.add("tailgate", "clad", mirror(P["clad_faixa"]))
    # ---------- vidros
    k.add("body", "gloss_black", mirror(P["seal_side"])) if tem("seal_side") else None
    faixa_ = lambda x, y, z: np.minimum(np.minimum(z - B.FRIT[0], B.FRIT[1] - z), -.024 - np.maximum(polygon(np.abs(y), z, B.WS, .012), B.pillar(x, y, z))); frit = cut(P["glass_windshield"], faixa_, body)[0]; ws_ = offset(cut(P["glass_windshield"], faixa_, body, -.008)[1], -.0015); k.add("body", "glass_front", mirror(ws_)); k.add("body", "gloss_black", mirror(frit))
    k.add("body", "glass_side", mirror(hem(P["glass_rear"], .005))); fr_ = cut(P["glass_rear"], lambda x, y, z: -polygon(np.abs(y), z, B.VIGIA, .03) - .030, body)[0]; k.add("body", "black", mirror(offset(fr_, -.0055))) if len(fr_.f) else None
    if not B.TREND: k.add("body", "glass_side", mirror(P["glass_quarter"])); k.add("body", "gloss_black", mirror(P["trim_quarter"]))
    if not B.TREND:          # borracha no fundo da fresta do vidro lateral de trás
        q = np.asarray(B.VQ); q = np.concatenate([np.linspace(a, b, max(2, int(np.linalg.norm(b - a) / .012)), endpoint=False) for a, b in zip(q, np.roll(q, -1, 0))]); both(k, "body", "black", sweep(side_pt(q[:, 0], q[:, 1], -.0065), .0062, 8, closed=True, caps=False))
    both(k, "door_f%s", "paint", H(P["door_f"], .016)); both(k, "door_f%s", "gloss_black", P["seal_door_f"]); both(k, "door_f%s", "black", P["trim_bpillar"])
    tri = lambda x, y, z: np.maximum(x - B.TRI + .05 * (z - 1.0) , 0 * z - 9.)      # triângulo preto que segura o retrovisor
    t_, g_ = cut(P["glass_door_f"], tri, body); both(k, "door_f%s", "gloss_black", t_); both(k, "window_f%s", "glass_side", offset(g_, -.004))
    if tem("clad_door_f"): both(k, "door_f%s", "clad", H(P["clad_door_f"], .016))
    B.rosto(k, P); cacamba(k)
    dentro = lambda x, y, z: np.maximum(np.minimum(np.maximum(polygon(B.u_front(x, y), z, B.LAMP) + .0012, raw(x, y, z) + .0022), polygon(B.u_front(x, y), z, [(.535, .702), (.600, .680), (.760, .658), (.800, .650), (.760, .6470), (.600, .660), (.535, .672)])), x - 1.2)
    pe = lambda x, y, z: np.maximum(np.maximum(1.0 - x, x - 1.095), np.maximum(np.abs(y) - .62, z - 1.046)); a, b = zip(*[cut(m, pe) for m in k.parts[("body", "paint")]]); k.parts[("body", "paint")] = list(b); k.add("body", "black", *[m for m in a if len(m.f)])          # pé do para-brisa é preto, não da cor do carro
    for q in (("body", "paint"), ("hood", "paint"), ("bumper_f", "paint")): k.parts[q] = [cut(m, dentro)[1] for m in k.parts[q]]
    limpadores(k); rodagem(k); B.escape(k)
    k.save("exterior")
if __name__ == "__main__": main(float(sys.argv[1]) if len(sys.argv) > 1 else .010)
