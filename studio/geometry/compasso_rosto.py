"""Jipe Compasso — o que é só dele por fora: grade de sete molduras, faróis, faixa com neblina, lanternas, frisos, aerofólio e kits."""
from apoio import *
from acessorios import *
F_, S_, T_, TS = B._f, B._l, B._t, B._lt            # vista de frente, de lado, de trás e de lado atrás -> distância pelo contorno

def slot(y, z, c, w=.0500, h=.0625, r=.022): q = np.abs(np.asarray(y) - c) - (w - r); v = np.abs(np.asarray(z) - .8855) - (h - r); return np.hypot(np.maximum(q, 0), np.maximum(v, 0)) + np.minimum(np.maximum(q, v), 0) - r
def rosto(k, P):
    mm = lambda m: mirror(m, False)
    # ---------- faróis: assinatura branca em cima, dois módulos de LED e pisca na ponta
    back, wall = recess(P["lens_head"], .042); both(k, "body", "lamp_dark", back, wall); both(k, "body", "lens_clear", hem(P["lens_head"], .006))
    top = [F_((.525, .944)), F_((.60, .952)), S_((.25, .960)), S_((.35, .968)), S_((.44, .972))]; both(k, "body", "light_drl", strip(top, [(u, z + .013) for u, z in top], depth=.010), strip([F_((.523, .918)), F_((.545, .918))], [F_((.523, .950)), F_((.560, .950))], depth=.010, n=10))
    both(k, "body", "chrome_dark", strip([(u, z - .008) for u, z in top], [(u, z - .003) for u, z in top], depth=.012))
    both(k, "body", "light_low", strip([F_((.612, .884)), F_((.655, .880))], [F_((.606, .930)), F_((.668, .932))], depth=.018, n=14)); both(k, "body", "light_high", strip([S_((.235, .880)), S_((.300, .884))], [S_((.225, .934)), S_((.310, .940))], depth=.018, n=14))
    both(k, "body", "chrome", strip([S_((.325, .882)), S_((.385, .888))], [S_((.340, .945)), S_((.425, .950))], depth=.022, n=14)); both(k, "body", "light_turn", strip([S_((.425, .895)), S_((.452, .903))], [S_((.485, .968)), S_((.515, .972))], depth=.012, n=12))
    # ---------- grade: painel preto brilhante com sete molduras e colmeia
    C = [0, .1335, .2670, .4005]; pnl, furo = cut(P["open_grille"], lambda x, y, z: -np.min([slot(np.abs(y), z, c) for c in C], 0), body); k.add("bumper_f", "gloss_black", mm(offset(pnl, -.005))); back, wall = recess(offset(furo, -.004), .038); k.add("bumper_f", "black", mm(back), mm(wall)); k.add("bumper_f", "gloss_black", mm(recess(P["open_grille"], .012)[1]))
    a = np.linspace(0, 2 * np.pi, 11)[:-1]; sec = np.c_[.0068 * np.cos(a), .0052 * np.sin(a)]
    for c in C:
        r_ = sweep(anel(front_y, c, .8855, .0500, .0625, .022, .001), 1, section=sec, up=(1, 0, 0), closed=True, caps=False); t_ = tela(front_y, lambda y, z: slot(y, z, c), c - .050, c + .050, .8225, .9485, .015, cel=.0165, fio=.0038, passo=.0026)
        for m, mt in ((r_, "chrome"), (t_, "gloss_black")): (k.add("bumper_f", mt, m) if c == 0 else both(k, "bumper_f", mt, m))
    # ---------- faixa preta com nicho da neblina
    lim = lambda u, z: polygon(u, z, B.FAIXA); back, wall = recess(P["open_faixa"], .034); k.add("bumper_f", "black", mm(back)); k.add("bumper_f", "gloss_black", mm(wall)); F2 = lambda mat, *a, **q: k.add("bumper_f", mat, strip(*a, fn=front_y, **q)); sy = lambda p: [(-y_, z_) for y_, z_ in p[::-1]] + list(p)
    F2("gloss_black", sy([(.002, .7215), (.435, .7215)]), sy([(.002, .7365), (.440, .7365)]), depth=.003, thick=.022, n=80); F2("gloss_black", sy([(.002, .6665), (.42, .6665)]), sy([(.002, .6790), (.43, .6790)]), depth=.003, thick=.022, n=80)
    for y_ in (0, .095, .19, .285, .375): [F2("gloss_black", [(s * y_ - .004, .676), (s * y_ + .004, .676)], [(s * y_ - .004, .724), (s * y_ + .004, .724)], depth=.010, thick=.016, n=3) for s in ((1, -1) if y_ else (1,))]
    k.add("bumper_f", "black", tela(front_y, lambda y, z: np.maximum(np.abs(y) - .44, np.abs(z - .70) - .023), -.44, .44, .676, .724, .020, cel=.014, fio=.0034, passo=.0030))
    both(k, "bumper_f", "gloss_black", strip([F_((.435, .690)), F_((.52, .690)), F_((.62, .690)), S_((.18, .692)), S_((.285, .694))], [F_((.440, .738)), F_((.52, .704)), F_((.62, .703)), S_((.18, .705)), S_((.283, .707))], depth=.004, thick=.026))      # lâmina que separa neblina e tomada
    U1 = S_((.32, .62))[0]; both(k, "bumper_f", "black", tela(front_pt, lambda u, z: np.maximum(lim(u, z) + .006, z - .690), F_((.49, .64))[0], U1, .594, .692, .018, cel=.014, fio=.0034, passo=.0030))
    uf = F_((.625, .733))[0]; p = front_pt(uf, .733, -.014); n = normals(raw, p[None])[0] * [1, 1, .3]; both(k, "bumper_f", "chrome", oriented_box(p - n * .010, n, np.array([0, 0, 1.]), (.010, .036, .0165), .010)); both(k, "bumper_f", "lens_clear", oriented_box(p + n * .003, n, np.array([0, 0, 1.]), (.004, .032, .0135), .004)); both(k, "bumper_f", "light_low", oriented_box(p + n * .0004, n, np.array([0, 0, 1.]), (.002, .012, .0085), .002))
    # ---------- tomada inferior e lâmina prateada
    back, wall = recess(P["open_intake"], .060); k.add("bumper_f", "black", mm(back)); k.add("bumper_f", "clad", mm(wall)); it = lambda y, z: polygon(np.abs(y), z, B.INTAKE)
    k.add("bumper_f", "black", tela(front_y, lambda y, z: np.maximum(it(y, z) + .004, np.abs(np.abs(y) - .335) * -1 + .012), -.515, .515, .410, .594, .022, cel=.024, fio=.0050, passo=.0040, grossura=.010, alt=.8))
    for s in (1, -1): F2("clad", [(s * .322, .408), (s * .348, .408)], [(s * .322, .594), (s * .348, .594)], depth=.008, thick=.030, n=4)
    F2("gloss_black", [(-.085, .425), (.085, .425)], [(-.085, .545), (.085, .545)], depth=.014, thick=.012, n=10)                                                      # tampa do sensor
    for y_ in (.30, .66): p = front_y(y_, .700 if y_ < .5 else .545, -.001); both(k, "bumper_f", "gloss_black", xform(lathe([(0, .003), (.008, .003), (.0095, 0)], 20, "x"), p))
    # ---------- lanternas com luz em "C", partidas na divisa da tampa
    t_in, t_out = split(P["lens_tail"], lambda x, y, z: np.abs(y) - np.interp(z, [.98, 1.08, 1.18], [.600, .604, .606]), body, .0036)
    for nd, m in (("tailgate", t_in), ("body", t_out)):
        back, wall = recess(m, .034, True); both(k, nd, "lamp_dark", back, wall); red, clr = cut(m, lambda x, y, z: z - 1.112, body); both(k, nd, "lens_red", hem(red, .004)); both(k, nd, "lens_clear", hem(clr, .004)); 
    R2 = lambda nd, mat, pb, pt, d=.010, n=24: both(k, nd, mat, strip(pb, pt, fn=rear_pt, depth=d, n=n)); w = .012
    R2("body", "light_tail", [T_((.613, 1.046)), T_((.70, 1.044)), TS((4.10, 1.046)), TS((4.050, 1.060))], [T_((.613, 1.060)), T_((.70, 1.058)), TS((4.10, 1.060)), TS((4.062, 1.070))]); R2("body", "light_tail", [TS((4.062, 1.052)), TS((4.046, 1.066))], [TS((3.990, 1.146)), TS((3.975, 1.140))], n=18)
    R2("tailgate", "light_tail", [T_((.597, 1.052)), T_((.52, 1.056)), T_((.490, 1.064))], [T_((.597, 1.066)), T_((.52, 1.070)), T_((.497, 1.078))]); R2("tailgate", "light_tail", [T_((.503, 1.060)), T_((.484, 1.066))], [T_((.448, 1.150)), T_((.434, 1.144))], n=16)
    R2("body", "light_brake", [T_((.625, 1.074)), TS((4.110, 1.074))], [T_((.625, 1.106)), TS((4.090, 1.106))]); R2("body", "light_turn", [T_((.625, 1.122)), TS((4.080, 1.122))], [T_((.625, 1.156)), TS((4.055, 1.154))]); R2("tailgate", "light_reverse", [T_((.592, 1.120)), T_((.490, 1.122))], [T_((.592, 1.158)), T_((.462, 1.156))])
    R2("body", "light_tail", [T_((.625, 1.004)), TS((4.100, 1.006))], [T_((.625, 1.030)), TS((4.075, 1.030))], .016)
    # ---------- frisos cromados: moldura das janelas que desce pela coluna e segue sob o vidro traseiro
    xs = np.linspace(2.02, 3.44, 50); par = np.r_[curve([(1.404, 1.142), (1.424, 1.180), (1.53, 1.282), (1.68, 1.390), (1.845, 1.480), (2.0, 1.543)], 8), np.c_[xs, B.dlo_top(xs) + .0375], curve([(3.50, 1.5355), (3.60, 1.520), (3.695, 1.496), (3.765, 1.4545), (3.832, 1.3920), (3.908, 1.3140), (3.940, 1.2830), (3.978, 1.2575), (4.028, 1.2430), (4.089, 1.2350)], 8)]
    friso(k, "body", "chrome", side_pt(par[:, 0], par[:, 1], .001), (.0065, .0040), up=(0, 1, 0)); y = np.linspace(-.590, .590, 80); k.add("tailgate", "chrome", sweep(rear_y(y, 1.2270 + 0 * y, .001), 1, section=np.c_[.0040 * np.cos(a), .0070 * np.sin(a)], up=(0, 0, 1)))
    # tampa: puxador, tela do para-choque, refletores
    p = rear_y(0., .815, .001); k.add("tailgate", "black", rbox(p + [-.002, 0, 0], (.004, .052, .019), .006)); k.add("tailgate", "paint", sweep(rear_y(np.linspace(-.066, .066, 20), .841 + 0 * np.linspace(0, 1, 20), .003), .0055, 10)); [k.add("tailgate", "paint", sweep(rear_y(np.array([s * .066, s * .054]), np.array([.841, .794]), .002), .0045, 10)) for s in (1, -1)]; k.add("tailgate", "paint", sweep(rear_y(np.linspace(-.054, .054, 16), .793 + 0 * np.linspace(0, 1, 16), .002), .0045, 10))
    k.add("tailgate", "black", rbox(rear_y(0., 1.105, -.004), (.006, .045, .010), .003)); [k.add("tailgate", "light_dome", rbox(rear_y(s * .125, 1.120, -.003), (.004, .026, .005), .002)) for s in (1, -1)]
    k.add("bumper_r", "black", strip([(-.50, .622), (.50, .622)], [(-.50, .660), (.50, .660)], fn=rear_y, depth=.0005, thick=.004, n=60)); k.add("bumper_r", "black", tela(rear_y, lambda y, z: np.maximum(np.abs(y) - .485, np.abs(z - .641) - .016), -.49, .49, .622, .660, -.003, cel=.0170, fio=.0040, passo=.0032))
    both(k, "bumper_r", "red_part", strip([T_((.565, .614)), T_((.70, .616)), TS((4.262, .617)), TS((4.225, .618))], [T_((.535, .664)), T_((.68, .668)), TS((4.285, .668)), TS((4.268, .660))], fn=rear_pt, depth=-.0015, thick=.008))
    both(k, "bumper_r", "lens_red", strip([T_((.565, .614)), T_((.70, .616)), TS((4.262, .617)), TS((4.225, .618))], [T_((.535, .664)), T_((.68, .668)), TS((4.285, .668)), TS((4.268, .660))], fn=rear_pt, depth=-.0040, thick=.0024))
    for y_ in (.30, .66): both(k, "bumper_r", "paint", xform(lathe([(0, .002), (.008, .002), (.0095, 0)], 20, "x"), rear_y(y_, .708 if y_ < .5 else .560, 0)))
    # ---------- tampa do combustível, só no lado direito
    c = anel(side_pt, 3.605, 1.055, .108, .066, .034, .0002); k.add("body", "black", flip_y(sweep(c, .0016, 6, closed=True, caps=False)))
    retrovisor(k, (1.640, .908, 1.236), ("gloss_black", "gloss_black", "gloss_black"), .102, .064, haste=((-.034, -.104, -.046), (0, -.036, -.040)))
    rack(k, 2.06, 3.69, [(2.0, .545), (2.5, .553), (3.1, .543), (3.72, .515)], .050, .0170, pe=(.40, .34), rampa=(.60, .60), vao=.031); antena(k, 3.60, (.085, .185))
    # ---------- aerofólio na cor do carro, com a terceira luz de freio
    side_b = spline([(3.72, 1.500), (3.778, 1.4640), (3.87, 1.482), (3.99, 1.506), (4.045, 1.520), (4.10, 1.540)]); topo = lambda x, a: 1.5905 - .058 * (x - 3.72) - .26 * np.maximum(x - 3.95, 0)**2 - .040 * (a / .60)**2.2
    def spo(x, y, z):
        a = np.abs(y); t = topo(x, a); q = step01(.47, .575, a); b = (t - .030) * (1 - q) + np.minimum(side_b(np.clip(x, 3.72, 4.10)), t - .012) * q
        f = smax(z - t, b - z, .008); f = smax(f, B._gh(x, y, z) - .003, .012); return smax(f, np.maximum(3.7215 - x, x - 4.062 + .085 * (a / .55)**3), .010)
    k.add("tailgate", "paint", mesh(spo, (3.70, -.66, 1.42), (4.09, .66, 1.62), .0042)); y = np.linspace(-.155, .155, 20); k.add("tailgate", "light_brake", sweep(np.c_[4.0585 - .085 * (np.abs(y) / .55)**3, y, topo(4.055, np.abs(y)) - .0145], 1, section=np.array([(-.003, -.006), (.004, -.006), (.004, .006), (-.003, .006)]), up=(0, 0, 1)))
    limpador_traseiro(k, (0., 1.262), .36, .012); placas(k, 1.030, .632, (.002, .008))
    kits(k, .78, .316, .300, (1.42, 3.05), .345, (4.205, 1.262, .56), (4.05, 1.745, 3.960, 1.566))

def escape(k):
    linha_escape(k, [(1.37, .06, .350), (1.55, .05, .300), (1.80, .05, .264), (2.7, .05, .262), (3.1, .14, .285), (3.42, .30, .330), (3.72, .22, .345)], ((3.99, .0, .400), np.array((.110, .34, .078))), 4.225, .300, [(-.50, .027)], .52)
