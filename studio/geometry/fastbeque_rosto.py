"""Fiati Fastbeque — o que é só dele por fora: grade de aletas verticais, faróis, tomada em trapézio, lanternas partidas, frisos, antena, defletor e kits."""
from apoio import *
from acessorios import *

def rosto(k, P):
    mm = lambda m: mirror(m, False); H = lambda m, g=.018: hem(m, g); a = np.linspace(0, 2 * np.pi, 11)[:-1]
    # ---------- pintura que só este carro tem: molduras dos arcos (a de trás anda com a porta) e peça sobre o farol
    k.add("body", "paint", mirror(H(P["moldura"])), mirror(H(P["cilio"], .010))); both(k, "door_r%s", "paint", H(P["moldura_porta"])); k.add("body", "gloss_black", mirror(P["tri_corpo"]))
    # ---------- faróis: luz diurna fina em cima e módulo de LED embaixo
    back, wall = recess(P["lens_head"], .044); both(k, "body", "lamp_dark", back, wall); both(k, "body", "lens_clear", hem(P["lens_head"], .006))
    S = lambda mat, pb, pt, d=.012, n=30, th=.006: both(k, "body", mat, strip(pb, pt, depth=d, n=n, thick=th))
    S("light_drl", [(.528, .8745), (.606, .8785), (.762, .8885), (.904, .9005), (1.040, .9130), (1.150, .9250), (1.225, .9310)], [(.533, .8840), (.617, .8890), (.780, .9000), (.959, .9155), (1.090, .9290), (1.190, .9375), (1.262, .9400)], .009, 60)
    S("chrome_dark", [(.560, .8690), (.762, .8810), (.904, .8925), (1.040, .9040)], [(.560, .8715), (.762, .8835), (.904, .8950), (1.040, .9065)], .013, 40)
    S("chrome", [(.655, .822), (.715, .8135), (.830, .8120), (.925, .8300)], [(.648, .8640), (.722, .8760), (.832, .8850), (.958, .8720)], .034, 40)
    for u0, u1, mat in ((.668, .748, "light_low"), (.762, .842, "light_low"), (.856, .930, "light_high")):
        zc = lambda u: .8465 + .02 * (u - .8); S("lamp_dark", [(u0 - .004, zc(u0) - .0245), (u1 + .004, zc(u1) - .0245)], [(u0 - .004, zc(u0) + .0245), (u1 + .004, zc(u1) + .0245)], .027, 10); S(mat, [(u0 + .006, zc(u0) - .014), (u1 - .006, zc(u1) - .014)], [(u0 + .006, zc(u0) + .014), (u1 - .006, zc(u1) + .014)], .022, 10)
    S("light_turn", [(.985, .843), (1.080, .868), (1.150, .896)], [(.980, .858), (1.068, .882), (1.138, .908)], .016, 24)
    # ---------- grade: aletas verticais largas, finas entre elas e fundo de lâminas horizontais
    gr = lambda y, z: polygon(np.abs(y), z, B.GRADE); back, wall = recess(P["open_grade"], .046); k.add("bumper_f", "black", mm(back)); k.add("bumper_f", "gloss_black", mm(wall))
    def alcance(y, folga=.003):
        z = np.linspace(.64, .89, 500); d = z[gr(np.full(500, y), z) < -folga]; return (d[0], d[-1]) if len(d) else None
    def aleta(y, larg, d, th, mat, corte=None):
        z0, z1 = corte or alcance(y); [k.add("bumper_f", mat, strip([(s * y - larg, z0), (s * y - larg, z1)], [(s * y + larg, z0), (s * y + larg, z1)], fn=front_y, depth=d, thick=th, n=12)) for s in ((1, -1) if y else (1,))]
    for y in np.arange(7) * .0680:
        if alcance(y): aleta(y, .0048, .004, .034, "gloss_black"); aleta(y, .0022, .0028, .004, "chrome_dark", (alcance(y)[0] + .003, .728)); aleta(y, .0022, .0028, .004, "chrome_dark", (.842, alcance(y)[1] - .003))
        if alcance(y + .034): aleta(y + .034, .0016, .016, .020, "gloss_black")
    for z in np.arange(.668, .872, .0098):
        y = np.linspace(-.43, .43, 90); y = y[gr(y, np.full(90, z)) < -.002]; k.add("bumper_f", "black", sweep(front_y(y, np.full(len(y), z), -.0385), 1, section=np.array([(-.0012, -.007), (.0012, -.007), (.0012, .007), (-.0012, .007)])[:, ::-1], up=(0, 0, 1)))
    for z in (.7280, .8420): y = np.linspace(-.43, .43, 90); y = y[gr(y, np.full(90, z)) < -.002]; k.add("bumper_f", "gloss_black", sweep(front_y(y, np.full(len(y), z), -.012), .0022, 6))
    k.add("bumper_f", "chrome_dark", mm(H(P["face"], .010)))
    q = B.FACE[2:]; q = np.r_[q, (q * [-1, 1])[::-1]]; q = q[np.r_[True, np.linalg.norm(np.diff(q, axis=0), axis=1) > 1e-4]]; q = resample(q, 170); k.add("bumper_f", "chrome", sweep(front_y(q[:, 0], q[:, 1], .0005), 1, section=np.c_[.0036 * np.cos(a), .0030 * np.sin(a)], up=(1, 0, 0)))
    # ---------- entradas de ar verticais
    back, wall = recess(P["open_vao"], .050); k.add("bumper_f", "black", mm(back)); k.add("bumper_f", "gloss_black", mm(wall))
    both(k, "bumper_f", "gloss_black", strip([(.860, .470), (.848, .560), (.836, .672)], [(.872, .462), (.862, .560), (.850, .672)], depth=.012, thick=.034, n=24)); both(k, "bumper_f", "chrome_dark", strip([(.944, .420), (.934, .535), (.893, .650)], [(.949, .420), (.940, .535), (.899, .650)], depth=.004, thick=.010, n=24))
    # ---------- parte de baixo: plástico, tomada em trapézio e lâmina prateada com dentes
    k.add("bumper_f", "clad", mm(H(offset(P["saia_f"], .0025), .016))); back, wall = recess(P["open_tomada"], .056); k.add("bumper_f", "black", mm(back)); k.add("bumper_f", "clad", mm(wall)); it = lambda y, z: polygon(np.abs(y), z, B.TOMADA)
    for y in np.arange(9) * .0705 + .0:
        z = np.linspace(.36, .50, 300); z = z[it(np.full(300, y), z) < -.002]
        if len(z) > 20: aleta(y, .0042, .010, .030, "clad", (z[0], z[-1]))
    for z, w, d, mat in ((.4560, .0030, .014, "clad"), (.4110, .0030, .014, "clad")) + tuple((z, .0010, .030, "black") for z in np.arange(.376, .486, .0095)):
        y = np.linspace(-.64, .64, 110); y = y[it(y, np.full(110, z)) < -.003]; k.add("bumper_f", mat, sweep(front_y(y, np.full(len(y), z), -d), 1, section=np.array([(-w, -.007), (w, -.007), (w, .007), (-w, .007)])[:, ::-1], up=(0, 0, 1)))
    for y in (.2975, .3785): both(k, "bumper_f", "gloss_black", strip([(y - .0365, .4090), (y + .0365, .4090)], [(y - .0365, .4480), (y + .0365, .4480)], fn=front_y, depth=.0085, thick=.010, n=6))      # tampas dos sensores
    k.add("bumper_f", "skid", mm(H(offset(P["lamina"], .003), .014)))
    for pb, pt in (([(-.090, .333), (.090, .333)], [(-.067, .356), (.067, .356)]), ([(.251, .333), (.434, .333)], [(.272, .356), (.411, .356)]), ([(.560, .333), (.655, .333)], [(.588, .358), (.640, .357)])):
        m = strip(pb, pt, fn=front_y, depth=-.0090, thick=.010, n=14); k.add("bumper_f", "skid", m) if pb[0][0] < 0 else both(k, "bumper_f", "skid", m)
    for y in (.30, .60): both(k, "bumper_f", "paint", xform(lathe([(0, .003), (.008, .003), (.0095, 0)], 20, "x"), front_y(y, .600 if y < .5 else .560, -.001)))
    # ---------- lanternas partidas na divisa da tampa: barra vermelha que sobe em gancho na ponta
    t_in, t_out = split(P["lens_tail"], lambda x, y, z: B.gate(x, y, z), body, .0036)
    for nd, m in (("tailgate", t_in), ("body", t_out)):
        back, wall = recess(m, .032, True); both(k, nd, "lamp_dark", back, wall); both(k, nd, "lens_red" if nd == "body" else "lens_red", hem(m, .004))
    R2 = lambda nd, mat, pb, pt, d=.010, n=24: both(k, nd, mat, strip(pb, pt, fn=rear_pt, depth=d, n=n))
    R2("body", "light_tail", [(.868, .9960), (1.050, .9960), (1.196, 1.0000)], [(.868, 1.0155), (1.050, 1.0165), (1.180, 1.0190)]); R2("body", "light_tail", [(1.200, 1.0010), (1.262, 1.0290), (1.325, 1.0600)], [(1.178, 1.0170), (1.222, 1.0400), (1.262, 1.0660)], n=20)
    R2("body", "light_brake", [(.868, 1.0220), (1.050, 1.0230), (1.172, 1.0255)], [(.868, 1.0370), (1.050, 1.0390), (1.196, 1.0415)]); R2("body", "light_turn", [(.868, 1.0460), (1.050, 1.0480), (1.196, 1.0500)], [(.868, 1.0620), (1.050, 1.0660), (1.226, 1.0690)])
    R2("tailgate", "light_tail", [(.520, 1.0060), (.660, 1.0030), (.828, .9990)], [(.500, 1.0250), (.660, 1.0220), (.828, 1.0180)]); R2("tailgate", "light_reverse", [(.470, 1.0460), (.660, 1.0440), (.828, 1.0420)], [(.448, 1.0600), (.660, 1.0610), (.828, 1.0600)]); R2("tailgate", "light_brake", [(.500, 1.0300), (.660, 1.0270), (.828, 1.0230)], [(.484, 1.0400), (.660, 1.0380), (.828, 1.0350)])
    # ---------- barra preta sob a ponta da tampa, com câmera e luz de placa
    k.add("tailgate", "gloss_black", mm(hem(offset(P["barra_t"], -.002), .008))); p = rear_y(0., 1.046, .004); k.add("tailgate", "black", rbox(p, (.010, .040, .012), .004)); k.add("tailgate", "gloss_black", xform(lathe([(0, .004), (.006, .003), (.008, 0)], 20, "x"), p + [.010, 0, -.001])); [k.add("tailgate", "light_dome", rbox(rear_y(s * .125, 1.034, .001), (.003, .024, .004), .0015)) for s in (1, -1)]
    # ---------- para-choque traseiro: plástico, refletores e friso prateado
    k.add("bumper_r", "clad", mm(H(offset(P["saia_t"], .0025), .016))); k.add("bumper_r", "paint", mm(H(offset(P["faixa_t"], .0025), .016))); r_ = P["refletor"]; both(k, "bumper_r", "red_part", hem(offset(r_, -.002), .006)); both(k, "bumper_r", "lens_red", offset(r_, .0015))
    sy = lambda p: [(-y, z) for y, z in p[::-1]] + list(p); k.add("bumper_r", "skid", strip(sy([(.002, .400), (.458, .400), (.490, .408), (.540, .457), (.570, .4615), (.654, .456), (.679, .447), (.735, .378)]), sy([(.002, .437), (.474, .436), (.505, .454), (.536, .481), (.567, .4855), (.662, .479), (.692, .463), (.750, .384)]), fn=rear_y, depth=-.0065, thick=.012, n=200))
    for y in (.279, .655): both(k, "bumper_r", "gloss_black", xform(lathe([(0, .003), (.008, .003), (.0095, 0)], 20, "x"), rear_y(y, .562, .0025)))
    x = np.linspace(3.88, 4.30, 40); both(k, "bumper_r", "chrome_dark", sweep(side_pt(x, np.interp(x, [3.88, 4.30], [.500, .507]), .004), np.interp(np.linspace(0, 1, 40), [0, .1, .9, 1], [.001, .0028, .0028, .001]), 6))
    # ---------- friso cromado sob as janelas, que sobe curvo no canto de trás; cada trecho anda com a sua porta
    f = lambda nd, p: friso(k, nd, "chrome", side_pt(p[:, 0], p[:, 1], .0022), (.0085, .0038), up=(0, 1, 0)); x = np.linspace(1.615, 2.3405, 40); f("door_f%s", np.c_[x, B.belt_z(x) - .0085])
    x = np.linspace(2.3490, 3.16, 44); f("door_r%s", np.r_[np.c_[x, B.belt_z(x) - .0085], curve([(3.180, float(B.belt_z(3.18)) - .0085), (3.262, 1.1540), (3.346, 1.1772), (3.383, 1.2180), (3.3955, 1.2560), (3.392, 1.2780)], 8)[1:]])
    # ---------- tampa do combustível, só no lado direito
    c = anel(side_pt, 3.560, .938, .068, .068, .030, .0002); k.add("body", "black", flip_y(sweep(c, .0015, 6, closed=True, caps=False)))
    retrovisor(k, (1.548, .893, 1.112), ("gloss_black", "gloss_black", "gloss_black"), .1005, .056, haste=((-.010, -.105, -.066), (.004, -.040, -.040)), faixa=-.022)
    # ---------- antena em barbatana e defletor na borda do teto, com a terceira luz de freio dentro do vidro
    zt = float(roof_pt(3.16, 0.)[2]); W = lambda x: np.interp(x, [3.05, 3.10, 3.20, 3.235, 3.25], [.006, .021, .030, .028, .020]); T_ = lambda x: np.interp(x, [3.05, 3.085, 3.13, 3.205, 3.228, 3.246], [.000, .020, .046, .050, .044, .006])
    fin = lambda x, y, z: smax(smax(np.abs(y) - W(x) * (1 - .55 * np.clip((z - zt) / .05, 0, 1)), z - zt - T_(x), .008), smax(3.052 - x, x - 3.246, .004), .006); k.add("body", "gloss_black", mesh(fin, (3.03, -.045, zt - .02), (3.27, .045, zt + .06), .0032))
    xa = lambda y: 3.470 - .030 * (np.abs(y) / .5)**2.4; y = np.linspace(-.500, .500, 80); pe = lambda y: np.clip((.500 - np.abs(y)) / .05, .12, 1)**.5
    def defl(x, y, z):
        s = x - xa(y); t = -raw(x, y, z) / 1.05; e = .004 + .0125 * step01(-.060, .040, s); return smax(smax(-t - e, t - .004, .003), smax(np.abs(s + .008) - .046, np.abs(y) - .498 + .10 * np.maximum(s + .02, 0), .010), .004)
    k.add("tailgate", "paint", mesh(defl, (3.37, -.52, 1.40), (3.53, .52, 1.52), .0040))
    y = np.linspace(-.145, .145, 24); k.add("tailgate", "light_brake", sweep(roof_pt(np.full(24, 3.560), y, -.012), 1, section=np.array([(-.011, -.002), (.011, -.002), (.011, .002), (-.011, .002)])[:, ::-1], up=(0, 0, 1))); k.add("tailgate", "black", sweep(roof_pt(np.full(24, 3.560), y * 1.12, -.020), 1, section=np.array([(-.018, -.004), (.018, -.004), (.018, .004), (-.018, .004)])[:, ::-1], up=(0, 0, 1)))
    placas(k, .935, .569, (.003, .006))
    pz = float(roof_pt(4.318, .36)[2]); kits(k, .74, .272, .292, (1.34, 2.86), .330, (4.345, float(roof_pt(4.345, 0.)[2]), .56), (4.285, 1.440, 4.318, pz))

def resample(p, n):
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; t = np.linspace(0, d[-1], n); return np.c_[np.interp(t, d, p[:, 0]), np.interp(t, d, p[:, 1])]
def escape(k):
    linha_escape(k, [(1.29, .06, .315), (1.47, .05, .265), (1.72, .05, .229), (2.55, .05, .227), (2.95, .14, .250), (3.24, .30, .295), (3.54, .22, .310)], ((3.84, .0, .365), np.array((.110, .34, .078))), 4.330, .285, [(-.50, .026)], .50)
