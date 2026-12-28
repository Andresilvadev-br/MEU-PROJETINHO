"""Wolks Tairus — o que é só dele por fora: faróis, lanternas, grades, retrovisores, rack, aerofólio, kits e placas."""
from apoio import *
from apoio import _o
from acessorios import *

def rosto(k, P):
    # ---------- faróis 2025: assinatura em "L" que continua na barra da grade, facho principal e segundo módulo
    back, wall = recess(P["lens_head"], .040); both(k, "body", "lamp_dark", back, wall); both(k, "body", "lens_clear", hem(P["lens_head"], .006))
    both(k, "body", "light_drl", strip([(.606, .773), (.80, .797), (1.02, .824), (1.13, .836)], [(.622, .791), (.80, .814), (1.02, .840), (1.19, .851)]), strip([(1.068, .737), (1.098, .737)], [(1.158, .829), (1.198, .838)], n=8))
    both(k, "body", "light_low", strip([(.722, .728), (.85, .712), (.95, .716), (1.045, .728)], [(.735, .775), (.85, .789), (.95, .801), (1.130, .823)], depth=.016)); both(k, "body", "light_high", strip([(.632, .727), (.700, .725)], [(.640, .766), (.712, .771)], depth=.018, n=8))
    both(k, "body", "light_turn", strip([(.625, .7685), (.80, .7915), (1.10, .8285)], [(.625, .7715), (.80, .7950), (1.10, .8315)], depth=.013))
    # ---------- lâminas pretas dos cantos (cortina de ar)
    back, wall = recess(P["lens_drl"], .010); both(k, "bumper_f", "clad", back, wall); both(k, "bumper_f", "black", strip([(1.000, .400), (1.030, .400)], [(.965, .596), (1.000, .604)], depth=.008, thick=.004, n=16))
    # ---------- lanternas ligadas por uma faixa preta com o emblema
    t_in, t_out = split(P["lens_tail"], lambda x, y, z: np.abs(y) - (.6135 - .152 * (z - .893)), body, .0036); t_mid, t_in = cut(t_in, lambda x, y, z: np.abs(y) - .335, body); k.add("tailgate", "gloss_black", mirror(hem(t_mid, .010)))
    for nd, m in (("tailgate", t_in), ("body", t_out)): back, wall = recess(m, .038, True); both(k, nd, "lamp_dark", back, wall); both(k, nd, "lens_red", hem(m, .006))
    us = lambda z: float(.6135 - .152 * (z - .893) + L - rear_y(np.array([.6135 - .152 * (z - .893)]), np.array([z]))[0, 0])      # onde fica a divisa da tampa
    B2 = lambda *a, mat="light_tail": both(k, "body", mat, tile(*a)); G2 = lambda *a: both(k, "tailgate", "light_tail", tile(*a))
    c = us(1.034); B2((c + .012, 1.185), (c + .012, 1.200), 1.028, 1.037); G2((.590, c - .012), (.560, c - .012), 1.028, 1.041)
    c = us(1.000); B2((1.085, 1.195), (1.075, 1.212), .982, .990); G2((.560, c - .012), (.590, c - .012), .990, 1.012)
    sl = lambda z: .985 + .95 * (1.012 - z); c += .012                                                                       # "C" inclinado do freio, com seta e ré
    B2((c, sl(.990)), (c, sl(1.012)), .990, 1.012, mat="light_brake"); both(k, "body", "light_brake", tile((sl(.940) - .048, sl(.940)), (sl(.990) - .048, sl(.990)), .940, .990, n=8)); B2((c, sl(.940) - .066), (c, sl(.952) - .066), .940, .952, mat="light_brake")
    B2((c, sl(.960) - .066), (c, sl(.980) - .066), .960, .980, mat="light_turn"); B2((c, 1.075), (c, 1.060), .912, .926, mat="light_reverse")
    uu = np.r_[np.linspace(0, .90, 50), .930]; q = rear_pt(uu, np.interp(uu, [0, .25, .65, .93], [.551, .549, .545, .537]), .0065); both(k, "bumper_r", "trim_silver", sweep(q, .0046, 8))      # friso do para-choque
    fr = curve([(.700, .543), (.755, .490), (.800, .474), (.930, .474), (.978, .484), (.982, .506), (.955, .530), (.915, .538)], 6); both(k, "bumper_r", "trim_silver", sweep(rear_pt(fr[:, 0], fr[:, 1], .0060), .0046, 8))        # moldura do refletor
    both(k, "bumper_r", "lens_red", tile((.770, .950), (.722, .925), .496, .528, depth=-.0072, thick=.010))
    # ---------- grades: colmeia de verdade, em relevo
    mm = lambda m: mirror(m, False)
    back, wall = recess(P["open_grille"], .040); k.add("bumper_f", "black", mm(back), mm(wall))
    ring, hole = cut(P["open_intake"], lambda x, y, z: -polygon(np.abs(y), z, B.INNER), body); k.add("bumper_f", "clad", mm(offset(ring, -.009))); w1 = recess(P["open_intake"], .012)[1]; k.add("bumper_f", "black", mm(w1))
    solid, mesh_ = cut(hole, lambda x, y, z: np.minimum(.415 - np.abs(y), .474 - z), body); k.add("bumper_f", "gloss_black", mm(offset(solid, -.024))); back, wall = recess(mesh_, .075); k.add("bumper_f", "black", mm(back), mm(wall)); k.add("bumper_f", "black", mm(recess(hole, .026)[1]))
    F2 = lambda mat, *a, **q: k.add("bumper_f", mat, strip(*a, fn=front_y, **q)); sy = lambda p: [(-y_, z_) for y_, z_ in p[::-1]] + list(p)
    F2("trim_silver", sy([(.002, .767), (.20, .767), (.440, .7665)]), sy([(.002, .793), (.20, .793), (.452, .792)]), depth=-.002, thick=.012, n=90)          # barra que une os faróis
    F2("trim_silver", sy([(.002, .7055), (.425, .7055)]), sy([(.002, .7125), (.427, .7125)]), depth=.000, thick=.010, n=80); F2("gloss_black", sy([(.002, .7165), (.43, .7165)]), sy([(.002, .7215), (.431, .7215)]), depth=.004, thick=.012, n=80)
    for s_ in (1, -1):
        F2("gloss_black", [(s_ * .297, .7225), (s_ * .428, .7225)], [(s_ * .297, .7655), (s_ * .440, .7655)], depth=.008, thick=.016, n=12)
        for y_ in (.178, .085): F2("gloss_black", [(s_ * (y_ - .003), .7225), (s_ * (y_ + .003), .7225)], [(s_ * (y_ - .003), .7655), (s_ * (y_ + .003), .7655)], depth=.012, thick=.014, n=3)
        # aletas da tomada de ar: finas no meio, largas e brilhantes nas pontas
        for pb, pt in (([(.415, .4705), (.45, .4775), (.545, .4850)], [(.415, .4770), (.45, .4920), (.528, .5040)]), ([(.415, .4110), (.45, .4170), (.598, .4260)], [(.415, .4180), (.45, .4320), (.580, .4450)]), ([(.415, .3520), (.45, .3570), (.655, .3670)], [(.415, .3590), (.45, .3720), (.638, .3860)]), ([(.330, .5700), (.42, .5700), (.470, .5660)], [(.330, .5800), (.42, .5800), (.455, .5780)])): F2("gloss_black", [(s_ * y_, z_) for y_, z_ in pb], [(s_ * y_, z_) for y_, z_ in pt], depth=.004, thick=.018, n=24)
        for y_, w_ in ((.413, .006), (.345, .022), (.295, .005), (.178, .004), (.062, .004)): F2("black", [(s_ * (y_ - w_), .312), (s_ * (y_ + w_), .312)], [(s_ * (y_ - w_), .474), (s_ * (y_ + w_), .474)], depth=.022, thick=.018, n=4)
    for z0, h_ in ((.4705, .0070), (.4105, .0075), (.3505, .0080), (.5700, .0100)): F2("gloss_black", [(-.416, z0), (.416, z0)], [(-.416, z0 + h_), (.416, z0 + h_)], depth=.006, thick=.020, n=70)
    for z0 in (.332, .384, .442): F2("black", [(-.412, z0), (.412, z0)], [(-.412, z0 + .003), (.412, z0 + .003)], depth=.036, thick=.010, n=50)
    # emblema próprio: três cristas dentro de um hexágono
    def badge(c, n, s):
        o = []; t = np.cross((0, 0, 1), n); w = np.cross(n, t); hexa = [(s * np.sin(a), s * .92 * np.cos(a)) for a in np.arange(7) * np.pi / 3]
        o.append(sweep([c + t * a + w * b for a, b in hexa[:-1]], s * .085, 8, closed=True, caps=False)); zig = [(-.62, .30), (-.34, -.42), (0, .16), (.34, -.42), (.62, .30)]; o.append(sweep([c + t * a * s + w * b * s for a, b in zig], s * .10, 8)); return merge(*o)
    import emblema as EMB; EMB.poe(k, "bumper_f", "volkswagen", front_y(0., .720, .010), (-1., 0, .16), .0760, .018); EMB.poe(k, "tailgate", "volkswagen", rear_y(0., .994, .004), (1., 0, .02), .0520, .010)
    # ---------- retrovisores
    retrovisor(k, (1.545, .862, 1.056)); rack(k, 1.92, 3.42, [(1.88, .515), (2.3, .505), (2.8, .490), (3.46, .463)]); antena(k, 3.34)
    # aerofólio do teto, com as laterais pretas que fecham o vidro traseiro
    c_fin = spline([(3.40, .470), (3.48, .515), (3.56, .552), (3.64, .570), (3.74, .580), (3.90, .582), (4.0, .580)])
    def top_(x, a): return 1.391 - .10 * (x - 3.45) - .034 * (a / .60)**2.2
    def spo(x, y, z):
        a = np.abs(y); t = top_(x, a); w = c_fin(np.clip(x, 3.40, 4.0)) + .016; blade = smax(smax(np.abs(z - t + .014) - .014, np.maximum(3.445 - x, x - 3.672 + .08 * (a / .55)**3), .012), a - w, .016)
        c = c_fin(np.clip(x, 3.40, 4.0)); fin = smax(np.abs(a - c) - .018, z - t + .006 + .9 * np.maximum(x - 3.655, 0), .010); fin = smax(fin, np.maximum(3.50 - x, raw(x, y, z) - .003 - .055 * step01(3.88, 3.52, x)), .010); fin = smax(fin, -.012 - raw(x, y, z), .004)
        return smin(blade, fin, .012)
    m = mesh(spo, (3.42, -.64, 1.12), (3.90, .64, 1.42), .0040); m1, m2 = cut(m, lambda x, y, z: np.maximum(x - 3.612, np.maximum(np.abs(y) - .528, top_(x, np.abs(y)) - .010 - z)), spo); k.add("tailgate", "paint", m1); k.add("tailgate", "gloss_black", m2)
    y = np.linspace(-.13, .13, 20); k.add("tailgate", "light_brake", sweep(np.c_[3.674 - .10 * (np.abs(y) / .55)**3, y, top_(3.67, np.abs(y)) - .013], .0045, 8))
    def rg(y, x): z = bis(lambda z: raw(x, y, z), np.full(np.shape(y), 1.0), np.full(np.shape(y), 1.5)); p = np.stack([np.broadcast_to(x, np.shape(y)), y, z], -1); return p + normals(raw, p) * .008
    y = np.linspace(.02, .34, 16); q = rg(y, 3.985 - .05 * y); k.add("tailgate", "rubber", sweep(q, .0055, 6)); k.add("tailgate", "black", sweep(q + [0, 0, .010], .006, 6), xform(lathe([(0, .026), (.018, .022), (.022, 0)], 20, "z"), rg(np.array([.0]), np.array([4.005]))[0]))
    # soleira prateada e emblema do para-lama
    xs = np.linspace(1.40, 2.86, 60); e = np.clip(np.minimum((xs - 1.40) / .16, (2.86 - xs) / .22), 0, 1); q = side_pt(xs, .238 + .010 * (xs - 1.4) / 1.46, .010); both(k, "body", "skid", sweep(q, .25 + .75 * e, section=np.array([(-.012, -.020), (.012, -.016), (.016, .010), (-.010, .022)]), up=(0, 1, 0)))
    # ---------- kits aerodinâmicos
    sec = lambda w, t: np.array([(-w, -t), (-w * .2, -t), (w, -t * .3), (w, t * .3), (-w * .2, t), (-w, t)])
    y = np.linspace(-.76, .76, 70); p = front_y(y, .232 + .030 * (np.abs(y) / .76)**4, .012); k.add("kit_front_lip", "gloss_black", sweep(p, 1, section=np.array([(-.040, -.006), (.022, -.010), (.026, .004), (-.040, .010)]) @ np.array([[0, 1.], [1, 0]]), up=(0, 0, 1)))
    xs = np.linspace(1.32, 2.95, 50); p = side_pt(xs, np.full(50, .235), .006); both(k, "kit_skirts", "gloss_black", sweep(p, 1, section=np.array([(-.030, -.020), (.030, -.026), (.034, -.012), (-.020, .030)]), up=(0, 1, 0)))
    for yv in np.linspace(-.40, .40, 7): k.add("kit_diffuser", "gloss_black", rbox((4.15, yv, .285), (.10, .0045, .045), .003, 1))
    y = np.linspace(-.68, .68, 60); p = rear_y(y, .275 + .02 * (np.abs(y) / .68)**4, .010); k.add("kit_diffuser", "gloss_black", sweep(p, 1, section=np.array([(-.012, -.03), (.012, -.03), (.008, .012), (-.012, .012)]), up=(0, 0, 1)))
    lip = lambda x, y, z: smax(smax(np.abs(z - (1.090 + .55 * np.maximum(x - 4.10, 0) + 1.2 * np.maximum(x - 4.10, 0)**2)) - .009, np.abs(y) - .60 + 1.2 * np.maximum(x - 4.12, 0), .012), np.maximum(4.02 - x, x - 4.225 + .10 * (y / .6)**2), .008); k.node("wing_lip", parent="tailgate"); k.add("wing_lip", "paint", mesh(lip, (4.0, -.64, 1.05), (4.25, .64, 1.20), .006))
    def gt(x, y, z):
        w = smax(np.abs(z - 1.395 - .30 * (x - 4.05) - 1.1 * (x - 4.05)**2) - .010 * np.clip(1.4 - np.abs(x - 4.02) * 6, .25, 1), smax(np.abs(x - 4.07) - .110, np.abs(y) - .70, .004), .008); e = box(x, np.abs(y), z, (4.07, .705, 1.390), (.135, .004, .062), .003); s = box(x + (z - 1.26) * .25, np.abs(y), z, (4.075, .36, 1.262), (.040, .005, .130), .003); return np.minimum(np.minimum(w, e), s)
    k.node("wing_gt", parent="tailgate"); k.add("wing_gt", "gloss_black", xform(mesh(gt, (3.88, -.73, 1.10), (4.24, .73, 1.47), .006), (-.03, 0, -.045)))
    # placa
    p = rear_y(0., .866, .001); k.add("tailgate", "plate", rbox(p + [.002, 0, 0], (.0015, .200, .058), .001, 1)); k.add("tailgate", "black", rbox(p - [.002, 0, 0], (.002, .206, .063), .001, 1))
    p = front_y(0., .530, .010); k.add("bumper_f", "plate", rbox(p - [.004, 0, 0], (.0015, .200, .065), .001, 1)); k.add("bumper_f", "black", rbox(p + [.001, 0, 0], (.003, .206, .071), .001, 1), rbox(p + [.012, 0, 0], (.012, .15, .05), .003, 1))

def escape(k):
    pipe = [(1.30, .06, .205), (1.7, .05, .200), (2.6, .05, .200), (3.0, .12, .225), (3.35, .16, .265), (3.62, .10, .285)]
    k.add("exhaust_line", "exhaust", sweep(curve(pipe, 8), .027, 14), sweep([(1.9, .05, .205), (2.25, .05, .205)], .065, 20)); k.add("exhaust_line", "exhaust", mesh(lambda x, y, z: box(x, y, z, (3.86, .0, .330), (.105, .30, .070), .055), (3.7, -.35, .22), (4.0, .35, .44), .012))
    tips = {"exhaust_stock": [(.44, .024)], "exhaust_dual": [(.50, .036), (-.50, .036)], "exhaust_quad": [(.545, .034), (.455, .034), (-.545, .034), (-.455, .034)]}
    for nm, l in tips.items():
        for y, r in l: k.add(nm, "chrome", xform(lathe([(r - .004, -.13), (r, -.128), (r, -.004), (r - .002, 0), (r - .006, -.004), (r - .007, -.12)], 32, "x"), (4.190 if nm != "exhaust_stock" else 3.900, y, .318 if nm != "exhaust_stock" else .236))); k.add(nm, "exhaust", sweep([(3.93, y * .55, .325), (4.07, y, .318)] if nm != "exhaust_stock" else curve([(3.70, y * .60, .300), (3.76, y * .85, .262), (3.81, y, .238), (3.85, y, .236)], 6), r * .8, 12))
