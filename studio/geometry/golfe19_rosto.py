"""Wolks Golfe GT 2019 — o que é só dele por fora: faróis com dois "L" de luz e fio vermelho que atravessa a grade, colmeia, nichos de canto com aletas, lanternas de LED, defletor do teto e escapes separados."""
from apoio import *
from acessorios import *
import acessorios as AC

def colmeia(k, no, campo, u0, u1, z0, z1, depth, cel, fio, grossura, fn=front_y, mat="gloss_black", alt=1.10, passo=.0022):
    """Colmeia deitada (pontas para os lados), como a deste carro: troca os eixos da célula comum só durante a chamada."""
    h = AC.hexa; AC.hexa = lambda u, z, c, a=1.: h(z, u, c, a)
    try: m = AC.tela(fn, campo, u0, u1, z0, z1, depth, cel, fio, passo, grossura, alt)
    finally: AC.hexa = h
    k.add(no, mat, m)
def badge(c, n, s):
    """Emblema próprio da Wolks: três cristas dentro de um hexágono."""
    n = n / np.linalg.norm(n); o = []; t = np.cross((0, 0, 1), n); t /= np.linalg.norm(t); w = np.cross(n, t); hexa = [(s * np.sin(a), s * .92 * np.cos(a)) for a in np.arange(7) * np.pi / 3]
    o.append(sweep([c + t * a + w * b for a, b in hexa[:-1]], s * .085, 8, closed=True, caps=False)); zig = [(-.62, .30), (-.34, -.42), (0, .16), (.34, -.42), (.62, .30)]; o.append(sweep([c + t * a * s + w * b * s for a, b in zig], s * .10, 8)); return merge(*o)
def disco(c, n, r, esp=.006):
    n = n / np.linalg.norm(n); m = lathe([(0, 0), (r * .96, 0), (r, -esp * .3), (r, -esp)], 48, "x"); t = np.cross((0, 0, 1), n); t /= np.linalg.norm(t); w = np.cross(n, t); R = np.stack([n, t, w], 1); return Mesh(m.v @ R.T + c, m.f, m.n @ R.T)

def rosto(k, P):
    mm = lambda m: mirror(m, False); H = lambda m, g=.018: hem(m, g); a = np.linspace(0, 2 * np.pi, 11)[:-1]
    # ---------- faróis: dois "L" brancos, cada um com o fio vermelho por cima, dois módulos e fundo de colmeia
    back, wall = recess(P["lens_head"], .052); both(k, "body", "lamp_dark", back, wall); both(k, "body", "lens_clear", hem(P["lens_head"], .006))
    S = lambda mat, pb, pt, d=.012, n=30, th=.008: both(k, "body", mat, strip(pb, pt, depth=d, n=n, thick=th))
    S("light_drl", [(.519, .5945), (.648, .6030), (.755, .6135), (.775, .6190), (.838, .6800)], [(.537, .6080), (.657, .6160), (.738, .6250), (.752, .6300), (.816, .6830)], .012, 60)
    S("red_part", [(.538, .6095), (.657, .6175), (.736, .6265), (.749, .6315), (.812, .6835)], [(.548, .6170), (.652, .6245), (.727, .6335), (.737, .6385), (.795, .6810)], .011, 60)
    S("light_drl", [(.790, .6130), (.983, .6225), (1.120, .6310), (1.150, .6370), (1.262, .7110)], [(.802, .6275), (.986, .6350), (1.108, .6440), (1.128, .6500), (1.232, .7200)], .012, 60)
    S("red_part", [(.803, .6290), (.986, .6365), (1.106, .6455), (1.125, .6515), (1.227, .7205)], [(.810, .6360), (.988, .6440), (1.097, .6535), (1.112, .6600), (1.211, .7170)], .011, 60)
    S("chrome", [(.655, .6830), (.735, .6885), (.798, .6890)], [(.690, .6905), (.762, .7015), (.806, .6960)], .014, 24)
    S("chrome", [(.985, .7110), (1.090, .7130), (1.200, .7230)], [(1.030, .7330), (1.120, .7440), (1.205, .7400)], .014, 24)
    for u0, u1, z0, z1, mat in ((.672, .722, .6385, .6735, "light_high"),): S("lamp_dark", [(u0 - .012, z0 - .006), (u1 + .046, z0 - .004)], [(u0 - .004, z1 + .006), (u1 + .050, z1 + .010)], .022, 10); S("chrome", [(u0 - .004, z0 - .003), (u1 + .004, z0 - .003)], [(u0 - .004, z1 + .003), (u1 + .004, z1 + .003)], .019, 10); S(mat, [(u0, z0), (u1, z0)], [(u0, z1), (u1, z1)], .016, 10)
    for i in range(5): S("chrome_dark", [(.732, .6440 + .0068 * i), (.762 + .005 * i, .6455 + .0068 * i)], [(.732, .6465 + .0068 * i), (.762 + .005 * i, .6480 + .0068 * i)], .017, 6)
    c = front_pt(.958, .6810, -.030); n = normals(raw, c[None])[0] * .45 + np.array([-.80, 0, .0]); n /= np.linalg.norm(n); both(k, "body", "lamp_dark", disco(c - n * .002, n, .0345, .012)); both(k, "body", "chrome", disco(c + n * .002, n, .0300, .008)); both(k, "body", "light_low", disco(c + n * .008, n, .0245, .010))
    for i in range(6): S("chrome_dark", [(1.030, .6680 + .0068 * i), (1.095 + .009 * i, .6700 + .0068 * i)], [(1.030, .6705 + .0068 * i), (1.095 + .009 * i, .6725 + .0068 * i)], .017, 8)
    S("light_turn", [(1.250, .6330), (1.300, .6720), (1.336, .7110)], [(1.238, .6390), (1.286, .6780), (1.322, .7180)], .013, 24)
    lam = lambda u, z: np.maximum(polygon(u, z, [(.655, .5790), (.780, .5815), (1.056, .5945), (1.150, .6010), (1.190, .6180), (1.120, .6240), (.985, .6165), (.790, .6070), (.665, .5970)]), -.02); colmeia(k, "body", lam, .64, 1.20, .575, .63, .016, .0085, .0016, .004, front_pt, "chrome_dark", 1.1, .0014); L = k.parts[("body", "chrome_dark")]; L.append(flip_y(L[-1]))
    # ---------- grade: moldura preta, colmeia, fio vermelho com fio claro embaixo e emblema no meio
    gr = lambda y, z: polygon(np.abs(y), z, B.GRADE); back, wall = recess(offset(P["open_grade"], -.0055), .045); k.add("bumper_f", "black", mm(back)); k.add("bumper_f", "gloss_black", mm(wall), mm(H(offset(P["face"], -.0055), .012)))
    colmeia(k, "bumper_f", gr, -.46, .46, .575, .682, .006, .0385, .0050, .020)
    faixa = lambda mat, z0, z1, d, th: k.add("bumper_f", mat, strip([(-.4120 - .28 * (z0 - .604), z0), (.4120 + .28 * (z0 - .604), z0)], [(-.4120 - .28 * (z1 - .604), z1), (.4120 + .28 * (z1 - .604), z1)], fn=front_y, depth=d, thick=th, n=90))
    faixa("red_part", .6090, .6170, .0005, .012); faixa("chrome", .6010, .6078, -.0005, .013); faixa("gloss_black", .5850, .6000, .004, .010)
    n = np.array([-1., 0, .20]); c = front_y(0., .6260, .006); k.add("bumper_f", "gloss_black", disco(c, n, .0690, .016)); k.add("bumper_f", "chrome", *[sweep([c + n * .0005 + np.array([0, .0675 * np.sin(q), .0675 * np.cos(q)]) + np.array([.20 * .0675 * np.cos(q), 0, 0]) for q in np.linspace(0, 2 * np.pi, 64, endpoint=False)], .0030, 8, closed=True, caps=False)]); k.add("bumper_f", "emblem", badge(c + n / np.linalg.norm(n) * .003, n, .0520))
    # ---------- tomada de baixo, com o lábio pintado na borda
    it = lambda y, z: polygon(np.abs(y), z, B.TOMADA); back, wall = recess(P["open_tomada"], .060); k.add("bumper_f", "black", mm(back)); k.add("bumper_f", "gloss_black", mm(wall)); colmeia(k, "bumper_f", it, -.60, .60, .255, .435, .010, .0400, .0046, .020)
    q = np.array(B.TOMADA)[1:-1]; q = resample(q, 90); q = q[q[:, 1] < .4240]; q = np.r_[q, (q * [-1, 1])[::-1]]; k.add("bumper_f", "paint", sweep(front_y(q[:, 0], q[:, 1], .0005), 1, section=np.c_[.0062 * np.cos(a), .0045 * np.sin(a)], up=(1, 0, 0)))
    # ---------- cantos: moldura escura, nicho com duas aletas e luz de neblina
    k.add("bumper_f", "clad", mm(H(offset(P["moldc"], .003), .016))); back, wall = recess(P["open_vao"], .048); k.add("bumper_f", "black", mm(back)); k.add("bumper_f", "clad", mm(wall)); F_ = lambda mat, pb, pt, d, th=.010, n=30: both(k, "bumper_f", mat, strip(pb, pt, depth=d, thick=th, n=n))
    F_("clad", [(.563, .2895), (.700, .2960), (.846, .3010), (.852, .3200), (.862, .3480)], [(.652, .4160), (.720, .4235), (.850, .4310), (.895, .4330), (.912, .4350)], .013, .012, 40)
    F_("gloss_black", [(.668, .3225), (.800, .3295), (1.143, .3385)], [(.672, .3330), (.800, .3420), (1.143, .3520)], .001, .022); F_("gloss_black", [(.700, .3740), (.840, .3795), (1.147, .3850)], [(.704, .3835), (.840, .3920), (1.147, .3985)], .001, .022)
    F_("lamp_dark", [(.938, .2880), (1.100, .2840)], [(.962, .4330), (1.092, .4330)], .034, .010, 14); F_("chrome", [(.962, .2990), (1.080, .2960)], [(.978, .4250), (1.080, .4240)], .031, .006, 14); [F_("chrome_dark", [(.962 + .018 * i, .2990), (.964 + .018 * i, .2990)], [(.976 + .0165 * i, .4245), (.978 + .0165 * i, .4245)], .029, .004, 4) for i in range(7)]; F_("lens_clear", [(.955, .2950), (1.086, .2920)], [(.972, .4290), (1.084, .4280)], .025, .003, 14)
    F_("paint", [(.560, .2530), (.783, .2520), (1.110, .2540)], [(.575, .2620), (.783, .2900), (1.108, .2780)], .005, .014, 40)
    q = curve([(.690, .4440), (.720, .4600), (.780, .4715), (.962, .4880), (1.085, .4980), (1.180, .5080), (1.290, .5150)], 14); e_ = np.clip(np.minimum(np.arange(len(q)) / 8., (len(q) - 1 - np.arange(len(q))) / 34.), .02, 1); both(k, "bumper_f", "paint", sweep(front_pt(q[:, 0], q[:, 1], -.0012), e_, section=np.array([(-.0100, -.002), (-.0040, .0026), (0, .0040), (.0050, .0024), (.0100, -.002)])[:, ::-1] * [1, 1], up=(0, 0, 1)))      # vinco pintado sobre a moldura
    # ---------- lâmina preta embaixo do para-choque e pequenos detalhes
    k.add("bumper_f", "gloss_black", mm(H(offset(P["labio"], .004), .022))); u = np.linspace(-1.27, 1.27, 160); p = front_pt(np.abs(u), np.full(160, .1990), .008); p[:, 1] *= np.sign(u); k.add("bumper_f", "gloss_black", sweep(p, 1, section=np.array([(-.020, -.006), (.012, -.007), (.016, .000), (.010, .005), (-.020, .008)]) @ np.array([[0, 1.], [1, 0]]), up=(0, 0, 1)))
    sens = lambda no, fn, y, z: both(k, no, "paint", xform(lathe([(0, .0022), (.0085, .0022), (.0100, 0)], 24, "x"), fn(y, z, .0002))); sens("bumper_f", front_y, .326, .466); both(k, "bumper_f", "paint", disco(front_pt(1.045, .5120, .0022), normals(raw, front_pt(1.045, .5120)[None])[0], .0095, .003))
    c = anel(front_y, -.468, .463, .0265, .0265, .0265, .0002); k.add("bumper_f", "black", sweep(c, .0011, 6, closed=True, caps=False))
    # ---------- lanternas partidas na divisa da tampa
    t_in, t_out = split(P["lens_tail"], lambda x, y, z: B.gate(x, y, z), body, .0040)
    for nd, m in (("tailgate", t_in), ("body", t_out)): back, wall = recess(m, .036, True); both(k, nd, "lamp_dark", back, wall); both(k, nd, "lens_red", hem(m, .004))
    R2 = lambda nd, mat, pb, pt, d=.011, n=24, th=.007: both(k, nd, mat, strip(pb, pt, fn=rear_pt, depth=d, n=n, thick=th))
    R2("tailgate", "light_tail", [(.476, .8790), (.490, .8960), (.512, .9120), (.560, .9165), (.742, .9240)], [(.466, .8820), (.480, .9010), (.506, .9200), (.558, .9245), (.742, .9325)], n=50); R2("body", "light_tail", [(.772, .9250), (.945, .9280)], [(.772, .9335), (.938, .9350)])
    R2("tailgate", "light_tail", [(.478, .8605), (.600, .8590), (.742, .8565)], [(.468, .8720), (.600, .8710), (.742, .8690)]); R2("body", "light_tail", [(.768, .8560), (.900, .8560), (1.142, .8560)], [(.768, .8690), (.900, .8690), (1.122, .8700)], n=30)
    R2("body", "light_tail", [(.776, .8430), (.842, .8215), (1.190, .8180)], [(.790, .8485), (.850, .8290), (1.178, .8255)], n=40)
    for i in range(9): R2("tailgate", "light_brake", [(.497 + .0272 * i, .8765), (.518 + .0272 * i, .8765)], [(.497 + .0272 * i, .8860), (.518 + .0272 * i, .8860)], .015, 5)
    for i in range(6): u0 = .868 + .031 * i; R2("body", "light_brake", [(u0, .8335), (u0 + .025, .8335)], [(u0 + .004, .8520), (u0 + .029, .8520)], .016, 5); R2("body", "light_turn", [(.800 + .024 * i, .9010), (.819 + .024 * i, .9010)], [(.800 + .024 * i, .9110), (.819 + .024 * i, .9110)], .016, 5)
    R2("body", "light_brake", [(.780, .8740), (1.090, .8750)], [(.780, .8820), (1.078, .8830)], .015); R2("tailgate", "light_reverse", [(.622, .8300), (.738, .8265)], [(.590, .8475), (.738, .8490)], .013)
    # ---------- tampa: emblema, frisos e laterais pretas do vidro
    n = np.array([1., 0, .10]); c = rear_y(0., .8770, .002); k.add("tailgate", "gloss_black", disco(c + n * .001, n, .0560, .010)); k.add("tailgate", "chrome", sweep([c + n * .0025 + np.array([-.10 * .0550 * np.cos(q), .0550 * np.sin(q), .0550 * np.cos(q)]) for q in np.linspace(0, 2 * np.pi, 56, endpoint=False)], .0026, 8, closed=True, caps=False)); k.add("tailgate", "emblem", badge(c + n * .005, n, .0425))
    # ---------- para-choque traseiro: difusor preto com nichos dos escapes, friso e refletores
    k.add("bumper_r", "clad", mm(H(offset(P["difusor"], -.004), .020))); q = B.DIFUSOR[1:-3]; q = resample(np.r_[[(.0, .367)], q], 110); p = rear_pt(q[:, 0], q[:, 1], .003); p = np.r_[p, (p * [1, -1, 1])[::-1]]; p = np.r_[p[:110][::-1], (p[:110] * [1, -1, 1])[1:]]; k.add("bumper_r", "gloss_black", sweep(p, 1, section=np.c_[.0065 * np.cos(a), .0060 * np.sin(a)], up=(1, 0, 0)))
    back, wall = recess(P["open_esc"], .090); k.add("bumper_r", "black", mm(back)); k.add("bumper_r", "clad", mm(wall)); t = np.linspace(-.15, np.pi + .15, 40); y, z = .549 + .0665 * np.cos(t), .2720 + .0665 * np.sin(t); both(k, "bumper_r", "clad", sweep(rear_y(y, np.maximum(z, .236), .0005), .0050, 8))
    miolo = [(-.330, .2440), (.330, .2440), (.372, .3500), (-.372, .3500)]; k.add("bumper_r", "gloss_black", strip([(-.372, .3500), (.372, .3500)], [(-.366, .3560), (.366, .3560)], fn=rear_y, depth=-.0045, thick=.016, n=60)); both(k, "bumper_r", "gloss_black", strip([(.326, .2420), (.332, .2420)], [(.369, .3520), (.376, .3520)], fn=rear_y, depth=-.0045, thick=.016, n=10))
    for i in range(7): z0 = .2500 + .0140 * i; y1 = .330 + .042 * (z0 - .244) / .106 - .004; k.add("bumper_r", "black", strip([(-y1, z0), (y1, z0)], [(-y1, z0 + .0075), (y1, z0 + .0075)], fn=rear_y, depth=-.0030, thick=.012, n=60))
    r_ = P["refletor"]; both(k, "bumper_r", "red_part", hem(offset(r_, -.003), .006)); both(k, "bumper_r", "lens_red", offset(r_, .0012)); [sens("bumper_r", rear_y, y, .5740) for y in (.297, .660)]
    q = np.array([(-.473, .380), (-.523, .380), (-.523, .443), (-.473, .443)]); q = np.concatenate([np.linspace(q[i], q[(i + 1) % 4], 8)[:-1] for i in range(4)]); k.add("bumper_r", "black", sweep(rear_y(q[:, 0], q[:, 1], .0006), .0014, 6, closed=True, caps=False))
    # ---------- contorno preto das janelas: cada trecho anda com a sua porta; vidrinho fixo e coluneta na frente
    g = B.DLO; q = resample(np.r_[g, g[:1]], 420)[:-1]; ce = np.roll(q, -1, 0) - np.roll(q, 1, 0); ce /= np.linalg.norm(ce, axis=1)[:, None]; nn = np.c_[-ce[:, 1], ce[:, 0]]; q = q + nn * .0050 * (1 if polygon(*(q + nn * .004).T, g).mean() > 0 else -1); fr = polygon(q[:, 0], q[:, 1], B.FD) < -.003; tr = polygon(q[:, 0], q[:, 1], B.RD) < -.003; ca = ~(polygon(q[:, 0], q[:, 1], B.FD) < .003) & ~(polygon(q[:, 0], q[:, 1], B.RD) < .003)
    for on, nd in ((fr, "door_f%s"), (tr, "door_r%s"), (ca, "body")):
        i0 = int(np.argmax(on & ~np.roll(on, 1))); r = np.roll(np.arange(len(on)), -i0); run = []
        for i in r:
            if on[i]: run.append(i)
            elif run:
                if len(run) > 4: s = q[run]; friso(k, nd, "gloss_black", side_pt(s[:, 0], s[:, 1], .0015), (.0065, .0036), up=(0, 1, 0))
                run = []
        if len(run) > 4: s = q[run]; friso(k, nd, "gloss_black", side_pt(s[:, 0], s[:, 1], .0015), (.0065, .0036), up=(0, 1, 0))
    k.add("body", "glass_side", mirror(P["tri_corpo"])); both(k, "door_f%s", "glass_side", P["tri_vidro"]); z = np.linspace(.932, 1.108, 24); friso(k, "door_f%s", "gloss_black", side_pt(B.mont_x(z), z, -.0015), (.0135, .0040), up=(0, 1, 0))
    # ---------- plaqueta do para-lama, soleira preta e tampa do combustível (lado direito)
    PQ = lambda mat, pb, pt, o: both(k, "body", mat, strip(pb, pt, fn=side_pt, depth=-o, thick=.004, n=16)); PQ("chrome", [(1.160, .7265), (1.200, .7205), (1.292, .7225)], [(1.160, .7295), (1.200, .7375), (1.292, .7480)], .0030); PQ("red_part", [(1.186, .7250), (1.236, .7250)], [(1.202, .7355), (1.236, .7410)], .0040); PQ("gloss_black", [(1.2375, .7250), (1.288, .7260)], [(1.2375, .7415), (1.288, .7445)], .0040)
    xs = np.linspace(1.225, 3.105, 90); both(k, "body", "gloss_black", sweep(side_pt(xs, np.full(90, .2090), .004), 1, section=np.array([(-.014, -.010), (.014, -.011), (.020, -.002), (.012, .005), (-.014, .008)]), up=(0, 1, 0))); both(k, "body", "paint", sweep(side_pt(xs[3:-3], np.full(84, .2330), .001), 1, section=np.array([(-.012, -.010), (.004, -.010), (.0085, -.002), (.0060, .0035), (-.012, .0055)]), up=(0, 1, 0)))
    c = curve([(3.466, .872), (3.488, .915), (3.520, .955), (3.552, .971), (3.620, .9745), (3.694, .9735), (3.722, .962), (3.728, .940), (3.706, .900), (3.676, .866), (3.648, .8530), (3.560, .8495), (3.492, .8500), (3.468, .857), (3.466, .872)], 5)[:-1]; k.add("body", "black", flip_y(sweep(side_pt(c[:, 0], c[:, 1], .0002), .0015, 6, closed=True, caps=False)))
    # ---------- retrovisores na porta, com repetidor em faixa
    espelho(k)
    # ---------- antena em barbatana, defletor do teto e terceira luz
    zt = float(roof_pt(3.493, 0.)[2]); W = lambda x: np.interp(x, [3.413, 3.453, 3.513, 3.548], [.005, .017, .019, .010]); T_ = lambda x: np.interp(x, [3.413, 3.448, 3.493, 3.529, 3.545], [.000, .012, .036, .058, .054])
    fin = lambda x, y, z: smax(smax(np.abs(y) - W(x) * (1 - .62 * np.clip((z - zt) / .05, 0, 1)), z - zt - T_(x), .007), smax(3.415 - x, x - 3.533 - .30 * np.maximum(z - zt, 0), .004), .005); k.add("body", "gloss_black", mesh(fin, (3.393, -.030, zt - .02), (3.573, .030, zt + .07), .0028))
    defletor(k)
    y = np.linspace(-.215, .215, 40); k.add("tailgate", "light_brake", strip([(-.215, 1.3405), (.215, 1.3405)], [(-.215, 1.3480), (.215, 1.3480)], fn=rear_y, depth=-.0012, thick=.004, n=40))
    limpador_traseiro(k, (0., 1.066), -.365, -.026)
    placa(k); pz = float(roof_pt(3.70, .36)[2]); kits(k, .74, .196, .222, (1.30, 3.02), .262, (3.835, 1.3990, .49), (3.900, 1.600, 3.740, pz))

def espelho(k, h=.0030):
    """Retrovisor em gota medido na foto de frente: ponta para fora, capa pintada, faixa clara com o repetidor e casco preto embaixo."""
    O = curve([(1.0245, .978), (1.0225, .995), (1.007, 1.024), (.976, 1.0445), (.945, 1.0525), (.913, 1.0565), (.880, 1.0600), (.856, 1.0600), (.840, 1.0520), (.8275, 1.0300), (.8215, 1.005), (.8190, .980), (.8215, .956), (.828, .9300), (.846, .9180), (.867, .9165), (.913, .9180), (.960, .9225), (.984, .9290), (1.000, .9400), (1.016, .9590), (1.0245, .978)], 5)[:-1]
    c = np.array([1.602, .905, .985]); xr = 1.638; q0, q1 = np.array([1.500, .806, .894]), np.array([1.566, .866, .944])
    def sec(y, z, x=9.):
        s = np.maximum(1 - (np.clip(c[0] - x, 0, .1579) / .158)**2.25, 1e-3)**(1 / 2.25); return s * polygon(c[1] + (y - c[1]) / s, c[2] + (z - c[2]) / s, O)
    def shell(x, y, z):
        f = smax(np.maximum(sec(y, z, x), c[0] - .158 - x), x - xr, .007); f = smax(f, -np.maximum(sec(y, z) + .0080, xr - .010 - x), .002); return smin(f, capsule(x, y, z, q0, q1, .0165), .016)
    m = mesh(shell, (1.430, .775, .870), (1.650, 1.040, 1.075), h); rim, m = cut(m, lambda x, y, z: xr - .009 - x, shell)
    pe, m = cut(m, lambda x, y, z: y - .8455 + .55 * (z - .925), shell); zl = lambda y: np.interp(y, [.860, .8745, 1.03], [.957, .9705, .9905]); lo, up = cut(m, lambda x, y, z: z - zl(y), shell); fx, lo = cut(lo, lambda x, y, z: np.maximum(np.maximum(zl(y) - .0125 - z, .8745 - y), x - 1.606), shell)
    for mt, q in (("paint", up), ("trim_silver", fx), ("gloss_black", lo), ("gloss_black", rim), ("gloss_black", pe)): both(k, "mirror_%s", mt, q)
    y = np.linspace(.882, 1.006, 40); z = zl(y) - .0062; a_, b_ = np.full(40, 1.435), np.full(40, 1.600)
    for _ in range(30): md = (a_ + b_) / 2; d = shell(md, y, z) < 0; a_, b_ = np.where(d, a_, md), np.where(d, md, b_)      # encosta na casca vindo da frente
    both(k, "mirror_%s", "light_turn", sweep(np.c_[a_ - .0004, y, z], .0024, 6))
    t = np.linspace(0, 2 * np.pi, 120, endpoint=False); a_, b_ = np.zeros(120), np.full(120, .20)
    for _ in range(40): md = (a_ + b_) / 2; d = sec(c[1] + md * np.cos(t), c[2] + md * np.sin(t)) < -.0088; a_, b_ = np.where(d, md, a_), np.where(d, b_, md)
    rr = np.linspace(0, 1, 7)[1:]; V = np.array([[xr - .0062, c[1], c[2]]] + [[xr - .0062 - .0015 * q * q, c[1] + q * l * np.cos(u), c[2] + q * l * np.sin(u)] for q in rr for l, u in zip(a_, t)])
    f = [[0, 1 + i, 1 + (i + 1) % 120] for i in range(120)] + [w for r_ in range(5) for i in range(120) for w in ([1 + r_ * 120 + i, 1 + (r_ + 1) * 120 + i, 1 + (r_ + 1) * 120 + (i + 1) % 120], [1 + r_ * 120 + i, 1 + (r_ + 1) * 120 + (i + 1) % 120, 1 + r_ * 120 + (i + 1) % 120])]
    N = np.c_[np.ones(len(V)), .022 * (V[:, 1:] - c[1:]) / .1]; N /= np.linalg.norm(N, axis=1)[:, None]; both(k, "mirror_%s", "mirror", Mesh(V, np.array(f), N))

def defletor(k):
    """Continua o teto para trás em lâmina, com as pontas descendo pelas laterais do vidro. Só a casca: por dentro não passa do forro."""
    from golfe19_forma import roof, cabine
    lip = lambda a: 3.8960 - .105 * (a / .52)**2.6
    def F(x, y, z):
        a = np.abs(y); t = (z - (roof(x) - cabine[2] * (a / .60)**2.2)) / nslope(roof, x); f = smax(B._gh(x, y, z), t, .055) - .0008
        baixo = np.interp(x, [3.66, 3.776, 3.85, 3.90], [1.322, 1.3385, 1.3560, 1.3700]) - step01(.440, .525, a) * np.interp(x, [3.66, 3.74, 3.80, 3.86, 3.90], [.040, .046, .040, .018, .004])
        f = smax(f, x - lip(a) - .25 * np.maximum(1.372 - z, 0) * -1, .006); f = smax(f, baixo - z, .008); f = np.maximum(f, (B.gate_x(z) + .0020 - x) * .82); return smax(f, -.012 - raw(x, y, z), .004)
    from golfe19_forma import nslope
    k.add("tailgate", "paint", refine(mesh(F, (3.63, -.62, 1.25), (3.94, .62, 1.46), .0044), F, passes=1))

def placa(k):
    p = rear_y(0., .4980, .001); k.add("bumper_r", "plate", rbox(p + [.024, 0, 0], (.0015, .200, .058), .001, 1)); k.add("bumper_r", "black", rbox(p + [.018, 0, 0], (.005, .206, .063), .002, 1)); [k.add("bumper_r", "light_dome", rbox(rear_y(s * .10, .5790, -.004), (.004, .022, .004), .0015)) for s in (1, -1)]
    p = front_y(0., .4400, .004); k.add("bumper_f", "plate", rbox(p - [.006, 0, 0], (.0015, .200, .065), .001, 1)); k.add("bumper_f", "black", rbox(p, (.004, .206, .071), .001, 1), rbox(p + [.012, 0, 0], (.012, .15, .05), .003, 1))
def resample(p, n):
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; t = np.linspace(0, d[-1], n); return np.c_[np.interp(t, d, p[:, 0]), np.interp(t, d, p[:, 1])]
def escape(k):
    for (no, _), ms in k.parts.items():          # a mola de trás é curta e fica para dentro, escondida pelo pneu
        if no.startswith("spring_r"):
            for m in ms: m.v = np.c_[m.v[:, 0], m.v[:, 1] - np.sign(m.v[:, 1]) * .07, .388 + (m.v[:, 2] - .388) * .72]
    for s in (1, -1): k.add("exhaust_stock", "black", xform(lathe([(.0005, 0), (.044, 0), (.044, -.004), (.0005, -.004)], 32, "x"), (4.150, s * .549, .2720)))      # fundo escuro da ponteira
    linha_escape(k, [(1.20, .06, .250), (1.45, .05, .215), (1.72, .05, .200), (2.55, .05, .200), (2.95, .12, .225), (3.24, .22, .270), (3.54, .18, .300)], ((3.92, .0, .330), np.array((.105, .36, .070))), 4.262, .2720, [(.549, .0455), (-.549, .0455)], .549)
