"""Fiati Fastbeque — o que é só dele por fora: grade de aletas verticais, faróis, tomada em trapézio, lanternas partidas, frisos, antena, defletor e kits."""
from apoio import *
from acessorios import *
import emblema as EMB

def rosto(k, P):
    mm = lambda m: mirror(m, False); H = lambda m, g=.018: hem(m, g); a = np.linspace(0, 2 * np.pi, 11)[:-1]
    # ---------- pintura que só este carro tem: molduras dos arcos (a de trás anda com a porta) e peça sobre o farol
    k.add("body", "paint", mirror(H(P["moldura"])), mirror(H(P["cilio"], .010))); both(k, "door_r%s", "paint", H(P["moldura_porta"])); k.add("body", "gloss_black", mirror(P["tri_corpo"]))
    # ---------- faróis: luz diurna fina em cima e módulo de LED embaixo
    back, wall = recess(P["lens_head"], .044); both(k, "body", "lamp_dark", back, wall); both(k, "body", "lens_clear", hem(P["lens_head"], .006))
    S = lambda mat, pb, pt, d=.012, n=30, th=.006: both(k, "body", mat, strip(pb, pt, depth=d, n=n, thick=th))
    S("light_drl", [(.500, .8735), (.606, .8785), (.762, .8865), (.850, .8895), (.940, .8905), (1.040, .8925), (1.150, .9030), (1.225, .9240)], [(.505, .8800), (.617, .8890), (.780, .9000), (.870, .9080), (.959, .9155), (1.090, .9290), (1.190, .9375), (1.262, .9400)], .009, 60)
    zb = lambda u: .8175 + .010 * ((u - .795) / .11)**4; zt = lambda u: np.interp(u, [.68, .73, .80, .87, .91], [.850, .8720, .8790, .8805, .8700])       # refletor largo de facetas em pé, como no carro real
    U = np.linspace(.678, .912, 24); S("chrome", np.c_[U, zb(U) - .0035], np.c_[U, zt(U) + .0030], .036, 40); U = np.linspace(.684, .906, 15)
    for i, (u0, u1) in enumerate(zip(U[:-1], U[1:])):
        u0, u1 = u0 + .0007, u1 - .0007; S("light_high" if i < 4 else "light_low", [(u0, zb(u0) + .001 * (i % 3)), (u1, zb(u1) + .001 * (i % 3))], [(u0, zt(u0) - .0016 * (i % 2)), (u1, zt(u1) - .0016 * (i % 2))], (.022, .027, .024)[i % 3], 3, .010)
    S("chrome_dark", [(.600, .8330), (.640, .8260), (.672, .8230)], [(.598, .8560), (.640, .8620), (.670, .8600)], .034, 16)
    S("light_turn", [(.985, .8350), (1.070, .8550), (1.140, .8800)], [(.980, .8480), (1.060, .8680), (1.130, .8915)], .016, 24)
    # ---------- grade: aletas verticais largas, finas entre elas e fundo de lâminas horizontais
    gr = lambda y, z: polygon(np.abs(y), z, B.GRADE); back, wall = recess(offset(P["open_grade"], -.0065), .040); k.add("bumper_f", "black", mm(back)); k.add("bumper_f", "gloss_black", mm(wall))
    def alcance(y, folga=.003):
        z = np.linspace(.64, .89, 500); d = z[gr(np.full(500, y), z) < -folga]; return (d[0], d[-1]) if len(d) else None
    def aleta(y, larg, d, th, mat, corte=None):
        z0, z1 = corte or alcance(y); [k.add("bumper_f", mat, strip([(s * y - larg, z0), (s * y - larg, z1)], [(s * y + larg, z0), (s * y + larg, z1)], fn=front_y, depth=d, thick=th, n=12)) for s in ((1, -1) if y else (1,))]
    for y in np.arange(7) * .0680:
        if alcance(y): aleta(y, .0046, .004, .034, "engine_plastic"); aleta(y, .0034, .0030, .004, "metal_dark", (alcance(y)[0] + .003, .728)); aleta(y, .0034, .0030, .004, "metal_dark", (.842, alcance(y)[1] - .003))
        if alcance(y + .034): aleta(y + .034, .0016, .016, .020, "engine_plastic")
    for z in np.arange(.668, .872, .0098):
        y = np.linspace(-.43, .43, 90); y = y[gr(y, np.full(90, z)) < -.002]; k.add("bumper_f", "black", sweep(front_y(y, np.full(len(y), z), -.0385), 1, section=np.array([(-.0012, -.007), (.0012, -.007), (.0012, .007), (-.0012, .007)])[:, ::-1], up=(0, 0, 1)))
    for z in (.7280, .8420): y = np.linspace(-.43, .43, 90); y = y[gr(y, np.full(90, z)) < -.002]; k.add("bumper_f", "engine_plastic", sweep(front_y(y, np.full(len(y), z), -.012), .0022, 6))
    k.add("bumper_f", "dash_accent", mm(H(offset(P["face"], -.0065), .010))); k.add("bumper_f", "engine_plastic", mm(H(offset(P["face_alta"], -.0065), .003))); EMB.poe(k, "bumper_f", "fiat", front_y(0., .7850, .0075), (-1., 0, .05), .0580, .024)
    q = B.FACE[2:]; q = np.r_[q, (q * [-1, 1])[::-1]]; q = q[np.r_[True, np.linalg.norm(np.diff(q, axis=0), axis=1) > 1e-4]]; q = resample(q, 170); k.add("bumper_f", "trim_silver", sweep(front_y(q[:, 0], q[:, 1], -.0028), 1, section=np.c_[.0036 * np.cos(a), .0030 * np.sin(a)], up=(1, 0, 0)))
    # ---------- entradas de ar verticais
    back, wall = recess(P["open_vao"], .050); k.add("bumper_f", "black", mm(back)); k.add("bumper_f", "gloss_black", mm(wall))
    both(k, "bumper_f", "gloss_black", strip([(.860, .470), (.848, .560), (.836, .672)], [(.872, .462), (.862, .560), (.850, .672)], depth=.012, thick=.034, n=24)); both(k, "bumper_f", "chrome_dark", strip([(.944, .420), (.934, .535), (.893, .650)], [(.949, .420), (.940, .535), (.899, .650)], depth=.004, thick=.010, n=24))
    # ---------- parte de baixo: plástico, tomada em trapézio e lâmina prateada com dentes
    k.add("bumper_f", "clad", mm(H(offset(P["saia_f"], .0025), .016))); back, wall = recess(P["open_tomada"], .056); k.add("bumper_f", "black", mm(back)); k.add("bumper_f", "clad", mm(wall)); it = lambda y, z: polygon(np.abs(y), z, B.TOMADA)
    for y in np.r_[np.arange(8) * .0683, .530]:       # barras em pé; na ponta fica o nicho aberto do farol de neblina
        z = np.linspace(.36, .50, 300); z = z[(it(np.full(300, y), z) < -.002) & ((y < .5) | (z > .447))]
        if len(z) > 20: aleta(y, .0042, .010, .030, "clad", (z[0], z[-1]))
    for z, w, d, mat, lim in ((.4480, .0030, .014, "clad", 9.), (.4115, .0030, .014, "clad", .478)) + tuple((z, .0010, .030, "black", 9. if z > .449 else .478) for z in np.arange(.376, .486, .0068)):
        y = np.linspace(-.64, .64, 220); y = y[(it(y, np.full(220, z)) < -.003) & (np.abs(y) < lim)]; k.add("bumper_f", mat, sweep(front_y(y, np.full(len(y), z), -d), 1, section=np.array([(-w, -.007), (w, -.007), (w, .007), (-w, .007)])[:, ::-1], up=(0, 0, 1)))
    both(k, "bumper_f", "engine_plastic", strip([(.2850, .4275), (.3960, .4275)], [(.2850, .4725), (.3960, .4725)], fn=front_y, depth=.0040, thick=.014, n=10)); both(k, "bumper_f", "black", strip([(.3395, .4640), (.3425, .4640)], [(.3395, .4735), (.3425, .4735)], fn=front_y, depth=.0034, thick=.002, n=3))      # tampa larga do sensor, com o entalhe no meio
    both(k, "bumper_f", "lamp_dark", strip([(.505, .3980), (.560, .3980)], [(.505, .4310), (.552, .4310)], fn=front_y, depth=.030, thick=.016, n=8)); both(k, "bumper_f", "gloss_black", strip([(.508, .4010), (.556, .4010)], [(.508, .4280), (.549, .4280)], fn=front_y, depth=.0285, thick=.002, n=8))
    # ---------- lâmina prateada: chanfro em cima, vinco no meio e dentes saltados
    LA = offset_poli(B.LAMINA, .0012); D_ = [np.array(p) for p in ([(-.1, .3400), (.092, .3400), (.068, .3585), (-.1, .3585)], [(.249, .3400), (.436, .3400), (.412, .3585), (.273, .3585)])]
    def lam(x, y, z):
        t = raw(x, y, z); dente = np.minimum.reduce([polygon(y, z, p) for p in D_]); p = np.interp(z, [.286, .296, .3410, .3425, .3620], [.0095, .0125, .0160, .0156, .0022]); base = smax(smax((t - p) * .8, -(t + .010), .001), polygon(np.abs(y), z, LA), .0022)
        return smin(base, smax(smax(t - .0158, -(t + .006), .001), dente, .0022), .0012)
    m = mesh(lam, (-.05, 0, .278), (.24, .68, .372), .0030, half=True); k.add("bumper_f", "skid", mirror(refine(m, lam)))
    both(k, "bumper_f", "gloss_black", xform(reverse_x(lathe([(0, .003), (.008, .003), (.0095, 0)], 20, "x")), front_y(.655, .440, .003)))      # sensor de estacionamento, no plástico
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
    yy, zz = np.meshgrid(np.linspace(0, .206, 24), np.linspace(.498, .640, 40)); sai = float(front_y(0., .569)[0] - front_y(yy, zz)[..., 0].min())      # quanto o para-choque avança além do centro da placa
    placas(k, .935, .569, (.003, (sai + .003) / abs(float(normals(raw, front_y(0., .569)[None])[0, 0]))))
    pz = float(roof_pt(4.318, .36)[2]); kits(k, .74, .272, .292, (1.34, 2.86), .330, (4.345, float(roof_pt(4.345, 0.)[2]), .56), (4.285, 1.440, 4.318, pz))

def reverse_x(m): return Mesh(m.v * [-1, 1, 1], m.f[:, ::-1], m.n * [-1, 1, 1])          # peça torneada virada para a frente do carro
def offset_poli(P, d):
    """Polígono encolhido de d, para a peça solta não encostar na vizinha."""
    P = np.asarray(P, float); c = np.array([0., P[:, 1].mean()]); q = P - c; return c + np.c_[q[:, 0] - d * np.sign(q[:, 0]) * (P[:, 0] > 0), q[:, 1] - d * np.sign(q[:, 1])]
def emblema(k):
    """Emblema próprio da marca fictícia: placa preta com aro prateado e FIATI em letras altas e largas. A placa cobre as aletas, então a letra nunca cai no vão da grade."""
    z0, hz, hy = .7850, .0480, .1320; H_, e = .0310, .0062; C = [(-hy, 0), (-hy + .022, hz), (hy - .022, hz), (hy, 0), (hy - .022, -hz), (-hy + .022, -hz)]
    zs = np.linspace(z0 - hz, z0 + hz, 9); xs = front_y(np.zeros(9), zs)[:, 0]; kz = np.polyfit(zs - z0, xs, 1); fundo_ = float((np.polyval(kz, zs - z0) - xs).max())
    base = lambda x, y, z: np.polyval(kz, z - z0) - fundo_ - .0035 + (B.front_x(np.abs(y)) - B.front_x(np.zeros(1))[0]) - x          # positivo para fora do carro
    R = lambda y0, y1, v0, v1: [(y0, v0), (y1, v0), (y1, v1), (y0, v1)]; L_ = []; y = -.0915
    def T(q): L_.append([(a + y, b) for a, b in q])
    w = .034; T(R(0, 2 * e, -H_, H_)); T([(0, H_ - 2 * e), (w - .004, H_ - 2 * e), (w, H_), (0, H_)]); T([(0, -e), (w - .010, -e), (w - .006, e), (0, e)]); y += w + .009
    T(R(0, 2 * e, -H_, H_)); y += 2 * e + .007
    w = .052; T([(0, -H_), (2.1 * e, -H_), (w / 2 + .6 * e, H_), (w / 2 - 1.2 * e, H_)]); T([(w - 2.1 * e, -H_), (w, -H_), (w / 2 + 1.2 * e, H_), (w / 2 - .6 * e, H_)]); T([(.010, -.0165), (w - .010, -.0165), (w - .014, -.0065), (.014, -.0065)]); y += w + .003
    w = .042; T(R(0, w, H_ - 2 * e, H_)); T(R(w / 2 - e, w / 2 + e, -H_, H_)); y += w + .009; T(R(0, 2 * e, -H_, H_)); y += 2 * e
    meio = (y - .0915) / 2; L_ = [[(a - meio, b) for a, b in q] for q in L_]
    placa_ = lambda x, y, z: (lambda t: smax(smax(t, -(t + .012), .001), polygon(y, z - z0, C, .004), .0014))(base(x, y, z))
    aro = lambda x, y, z: (lambda t: smax(smax(t - .0018, -(t + .004), .001), np.abs(polygon(y, z - z0, C, .004) + .0030) - .0017, .0008))(base(x, y, z))
    letra = lambda x, y, z: (lambda t: smax(smax(t - .0042, -(t + .001), .0004), np.minimum.reduce([polygon(y, z - z0, q) for q in L_]), .0011))(base(x, y, z))
    lo, hi = (float(xs.min()) - .022, -hy - .004, z0 - hz - .004), (float(xs.max()) + .030, hy + .004, z0 + hz + .004)
    for mt, f, h in (("gloss_black", placa_, .0022), ("trim_silver", aro, .0012), ("trim_silver", letra, .0012)): k.add("bumper_f", mt, refine(mesh(f, lo, hi, h), f, lmin=.0007))
def resample(p, n):
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; t = np.linspace(0, d[-1], n); return np.c_[np.interp(t, d, p[:, 0]), np.interp(t, d, p[:, 1])]
def escape(k):
    linha_escape(k, [(1.29, .06, .315), (1.47, .05, .265), (1.72, .05, .229), (2.55, .05, .227), (2.95, .14, .250), (3.24, .30, .295), (3.54, .22, .310)], ((3.84, .0, .365), np.array((.110, .34, .078))), 4.330, .285, [(-.50, .026)], .50)
