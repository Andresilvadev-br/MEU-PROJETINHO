"""Ronda Cívico — o que é só dele por fora: boca preta com asa cromada, faróis de blocos, neblina em "C", lanternas em bumerangue, tampa e escape."""
from apoio import *
from acessorios import *

def rosto(k, P):
    mm = lambda m: mirror(m, False); sy = lambda p: [(-y_, z_) for y_, z_ in p[::-1] if y_ > 0] + list(p)
    FU = lambda no, mat, pb, pt, **q: both(k, no, mat, strip(pb, pt, **q)); FY = lambda mat, pb, pt, **q: k.add("bumper_f", mat, strip(sy(pb), sy(pt), fn=front_y, **q)); RU = lambda no, mat, pb, pt, d=.010, n=24, **q: both(k, no, mat, strip(pb, pt, fn=rear_pt, depth=d, n=n, **q))
    # ---------- faróis: sete blocos de LED em fila, luz diurna por baixo e pisca na ponta de fora
    back, wall = recess(P["lens_head"], .036); both(k, "body", "lamp_dark", back, wall); both(k, "body", "lens_clear", hem(P["lens_head"], .005))
    ub = np.linspace(.640, 1.120, 8); zb = lambda u: np.interp(u, [.60, .77, .90, 1.10, 1.225], [.608, .617, .633, .675, .706]); zt = lambda u: np.interp(u, [.60, .70, .877, 1.10, 1.205], [.644, .680, .711, .750, .765])
    for i, (u0, u1) in enumerate(zip(ub[:-1], ub[1:])):
        u1 -= .010; e = .022; mt = "light_low" if i % 2 == 0 else "light_high"; b0, b1 = zb(u0) + .013, zb(u1) + .013; t0, t1 = zt(u0 + e) - .007, zt(u1 + e) - .007
        FU("body", mt, [(u0 + .006, b0 + .010), (u1 - .006, b1 + .010)], [(u0 + e, t0 - .010), (u1 + e - .006, t1 - .010)], depth=.017, n=8); FU("body", "chrome", [(u0, b0), (u1, b1)], [(u0 + e, t0), (u1 + e, t1)], depth=.021, n=8)
    q = np.linspace(.625, 1.205, 14); FU("body", "light_drl", [(u, zb(u) + .001) for u in q], [(u, zb(u) + .0085) for u in q], depth=.009)
    FU("body", "light_turn", [(1.165, .705), (1.225, .717)], [(1.190, .752), (1.275, .765)], depth=.014, n=10)
    # ---------- boca: fundo preto, fenda superior com aletas, asa cromada que sobe por cima dos faróis e grade inferior
    back, wall = recess(P["open_face"], .034); k.add("bumper_f", "black", mm(back)); k.add("bumper_f", "gloss_black", mm(wall))
    for z_ in (.659, .676): FY("gloss_black", [(0, z_ - .0035), (.25, z_ - .002), (.360, z_ + .002)], [(0, z_ + .0035), (.25, z_ + .005), (.366, z_ + .009)], depth=.012, thick=.014, n=60)
    for y_ in (.09, .18, .27): [k.add("bumper_f", "gloss_black", strip([(s * y_ - .003, .650), (s * y_ + .003, .650)], [(s * y_ - .003, .690), (s * y_ + .003, .690)], fn=front_y, depth=.013, thick=.012, n=3)) for s in (1, -1)]
    FY("chrome", [(0, .574), (.16, .5735), (.26, .575), (.315, .583), (.345, .603), (.366, .632)], [(0, .640), (.16, .641), (.26, .643), (.325, .649), (.358, .663), (.380, .690)], depth=-.007, thick=.034, n=110)
    FU("bumper_f", "chrome", [(.470, .658), (.560, .668), (.700, .694), (.877, .7255), (1.10, .7645), (1.27, .784)], [(.482, .698), (.619, .7125), (.755, .7295), (.930, .754), (1.105, .777), (1.29, .790)], depth=-.001, thick=.022, n=60)
    FY("gloss_black", [(0, .528), (.20, .530), (.31, .541), (.40, .566)], [(0, .560), (.20, .561), (.30, .570), (.375, .592)], depth=.002, thick=.026, n=90)
    FU("bumper_f", "gloss_black", [(.545, .556), (.62, .562), (.75, .596), (.90, .620)], [(.500, .600), (.590, .592), (.740, .604), (.890, .625)], depth=.012, thick=.016, n=30)
    fc = lambda y, z: polygon(np.abs(y) + front_y(y, z)[..., 0], z, B.FACE); k.add("bumper_f", "black", tela(front_y, lambda y, z: np.maximum(fc(y, z) + .004, np.maximum(z - .528, np.abs(y) - .40)), -.40, .40, .464, .530, .016, cel=.0165, fio=.0042, passo=.0030, alt=.75))
    a = np.linspace(0, 2 * np.pi, 11)[:-1]; zc = .607; r_ = sweep(anel(front_y, 0., zc, .047, .041, .022, .012), 1, section=np.c_[.0072 * np.cos(a), .0060 * np.sin(a)], up=(1, 0, 0), closed=True, caps=False); k.add("bumper_f", "chrome", r_)      # moldura do emblema; a letra vem da ficha
    k.add("bumper_f", "gloss_black", strip([(-.041, zc - .035), (.041, zc - .035)], [(-.041, zc + .035), (.041, zc + .035)], fn=front_y, depth=-.0095, thick=.010, n=12))
    # ---------- tomada inferior, neblina e moldura cromada em "C"
    back, wall = recess(P["open_intake"], .050); k.add("bumper_f", "black", mm(back)); k.add("bumper_f", "clad", mm(wall)); it = lambda y, z: polygon(np.abs(y) + front_y(y, z)[..., 0], z, B.INTAKE)
    k.add("bumper_f", "black", tela(front_y, lambda y, z: np.maximum(it(y, z) + .004, np.abs(y) - .44), -.45, .45, .270, .385, .020, cel=.022, fio=.0050, passo=.0036, grossura=.010, alt=.7))
    for z_ in (.318, .352, .386): FU("bumper_f", "gloss_black", [(.60, z_ - .004), (.85, z_ - .003), (1.02, z_ - .003)], [(.60, z_ + .003), (.85, z_ + .004), (1.02, z_ + .004)], depth=.026, thick=.012, n=20)
    FU("bumper_f", "chrome", [(.392, .3505), (.54, .3975), (.757, .4275), (.955, .4365), (1.000, .426), (1.100, .320), (1.052, .3005)], [(.374, .3575), (.537, .4120), (.757, .4430), (.962, .4530), (1.026, .442), (1.138, .318), (1.088, .2885)], depth=-.004, thick=.026, n=90)
    p = front_pt(.972, .352, -.016); n = normals(raw, p[None])[0] * [1, 1, .25]; n /= np.linalg.norm(n); R_ = np.stack([n, np.cross([0, 0, 1.], n) / np.linalg.norm(np.cross([0, 0, 1.], n)), np.cross(n, np.cross([0, 0, 1.], n) / np.linalg.norm(np.cross([0, 0, 1.], n)))], 1)
    disco = lambda perf: (lambda m: Mesh(m.v @ R_.T + p, m.f, m.n @ R_.T))(lathe(perf, 36, "x")); 
    for mt, perf in (("gloss_black", [(.050, -.030), (.052, .010), (.047, .013), (.043, .010), (.043, -.028)]), ("chrome", [(0, -.022), (.020, -.018), (.036, -.006), (.0425, .006)]), ("light_low", [(0, -.012), (.011, -.012), (.011, -.017)]), ("lens_clear", [(0, .0125), (.025, .0112), (.043, .0075)])):
        m = disco(perf); both(k, "bumper_f", mt, m if (m.n @ n).mean() > 0 or mt == "gloss_black" else reverse(m))
    for y_, z_, no, fn in ((.235, .425, "bumper_f", front_y), (.690, .535, "bumper_f", front_y), (.225, .545, "bumper_r", rear_y), (.735, .600, "bumper_r", rear_y)): both(k, no, "paint", xform(lathe([(0, .002), (.008, .002), (.0095, 0)], 20, "x"), fn(y_, z_, .0)))
    # pisca lateral âmbar no canto do para-choque
    both(k, "body", "light_turn", strip([(.512, .584), (.602, .586)], [(.486, .620), (.648, .628)], fn=side_pt, depth=-.0035, thick=.008, n=14))
    # ---------- lanternas em bumerangue, partidas na divisa da tampa
    CLR = [(.838, .926), (.950, .920), (.968, .892), (.930, .843), (.86, .806), (.735, .775)]; t_in, t_out = split(P["lens_tail"], lambda x, y, z: B.gate(x, y, z), body, .0036)
    for nd, m in (("tailgate", t_in), ("body", t_out)):
        if not len(m.f): continue
        back, wall = recess(m, .030, True); both(k, nd, "lamp_dark", back, wall); clr, red = cut(m, lambda x, y, z: polygon(B.u_rear(x, y), z, CLR, .004), body); both(k, nd, "lens_red", hem(red, .004))
        if len(clr.f): both(k, nd, "lens_clear", hem(clr, .004))
    LI = lambda no, mat, c, w, d=.009, n=30: RU(no, mat, [(t_, z_ - w) for t_, z_ in c], [(t_, z_ + w) for t_, z_ in c], d, n)
    LI("tailgate", "light_tail", [(.595, 1.0285), (.70, 1.0285), (.800, 1.016)], .0045); LI("tailgate", "light_tail", [(.690, 1.0125), (.76, 1.0055), (.822, .992)], .0045, n=16)
    RU("body", "light_tail", [(.845, 1.002), (.95, .988), (1.05, .970), (1.095, .955), (1.108, .93), (1.090, .870), (1.045, .822), (.93, .792), (.80, .768), (.705, .752)], [(.850, 1.012), (.955, .998), (1.055, .981), (1.108, .962), (1.123, .93), (1.105, .862), (1.052, .812), (.932, .781), (.80, .7575), (.700, .7425)], .009, 90)
    RU("body", "light_brake", [(.862, .975), (.95, .963), (1.025, .946), (1.048, .925), (1.036, .880), (1.004, .848), (.92, .815), (.80, .786)], [(.866, .985), (.955, .973), (1.036, .956), (1.062, .927), (1.050, .873), (1.012, .838), (.924, .8045), (.80, .776)], .012, 70)
    RU("body", "light_turn", [(.862, .876), (.930, .876)], [(.858, .915), (.940, .910)], .020, 12); RU("body", "light_reverse", [(.780, .796), (.862, .818)], [(.822, .866), (.915, .866)], .020, 12)
    # ---------- para-choque traseiro: bolsa com refletor e aleta, difusor com friso cromado
    back, wall = recess(P["open_bolsa"], .034); k.add("bumper_r", "black", mm(back)); k.add("bumper_r", "gloss_black", mm(wall)); RU("bumper_r", "red_part", [(1.070, .409), (1.150, .412)], [(1.050, .519), (1.112, .514)], .0045, 12); RU("bumper_r", "lens_red", [(1.070, .409), (1.150, .412)], [(1.050, .519), (1.112, .514)], .0020, 12, thick=.002)
    RU("bumper_r", "gloss_black", [(.650, .4625), (.76, .454), (1.04, .456)], [(.646, .4655), (.76, .469), (1.04, .467)], -.004, 30, thick=.030)
    back, wall = recess(P["open_difusor"], .036); k.add("bumper_r", "black", mm(back)); k.add("bumper_r", "clad", mm(wall)); RY = lambda mat, pb, pt, **q: k.add("bumper_r", mat, strip(sy(pb), sy(pt), fn=rear_y, **q))
    RY("chrome", [(0, .3615), (.40, .3625), (.47, .3580), (.512, .3485)], [(0, .3785), (.40, .3805), (.463, .3725), (.514, .3515)], depth=-.004, thick=.034, n=110); RY("clad", [(0, .308), (.40, .309), (.535, .314)], [(0, .345), (.40, .346), (.505, .340)], depth=.004, thick=.026, n=80)
    # ---------- tampa: régua com luzes de placa sobre o nicho e moldura do emblema
    k.add("tailgate", "gloss_black", strip([(-.285, .846), (.285, .846)], [(-.262, .859), (.262, .859)], fn=rear_y, depth=.012, thick=.012, n=40)); [k.add("tailgate", "light_dome", rbox(rear_y(s * .115, .849, -.014), (.004, .026, .004), .0015)) for s in (1, -1)]; k.add("tailgate", "black", rbox(rear_y(0., .8475, -.010), (.006, .050, .007), .003))
    k.add("tailgate", "chrome", sweep(anel(rear_y, 0., .943, .043, .037, .020, .003), 1, section=np.c_[.0060 * np.cos(a), .0050 * np.sin(a)], up=(1, 0, 0), closed=True, caps=False)); k.add("tailgate", "gloss_black", strip([(-.038, .911), (.038, .911)], [(-.038, .975), (.038, .975)], fn=rear_y, depth=-.0025, thick=.006, n=12))
    # ---------- frisos: moldura cromada das janelas, canaleta do teto
    xs = np.linspace(2.03, 3.33, 46); par = np.r_[curve([(1.408, .970), (1.500, 1.046), (1.628, 1.132), (1.780, 1.240), (1.890, 1.293), (2.03, float(B.dlo_top(2.03)) + .033)], 8), np.c_[xs, B.dlo_top(xs) + .033][1:], curve([(3.33, float(B.dlo_top(3.33)) + .033), (3.45, 1.236), (3.60, 1.180), (3.73, 1.137), (3.812, 1.107)], 8)[1:]]
    friso(k, "body", "chrome", side_pt(par[:, 0], par[:, 1], .0005), (.0058, .0036), up=(0, 1, 0)); xs = np.linspace(1.965, 3.455, 60); friso(k, "body", "black", roof_pt(xs, np.interp(xs, *np.array(B.ROOF[2:-1]).T), -.0005), (.0042, .0030), up=(0, 0, 1))
    c = anel(side_pt, 3.737, .918, .112, .068, .036, .0002); k.add("body", "black", sweep(c, .0016, 6, closed=True, caps=False))                                             # tampa do combustível, no lado esquerdo
    retrovisor(k, (1.632, .905, 1.018), ("paint", "gloss_black", "gloss_black"), .098, .062, haste=((-.020, -.108, -.066), (0, -.040, -.046)), seta=(-.075, -.018, -.036, .084))
    # antena em barbatana de tubarão
    x0 = 3.300; z0 = float(roof_pt(x0, 0.)[2]); bar = lambda x, y, z: smax(smax(np.abs(y) - .026 * np.sqrt(np.clip(1 - np.clip((z - z0 + .006) / .062, 0, 1), 0, 1)) - .001, z - z0 - .058 + .55 * np.maximum(x0 + .055 - x, 0) + 5 * np.maximum(x0 + .055 - x, 0)**2, .008), np.maximum(x - x0 - .085 + .25 * (z - z0), x0 - .10 - x), .006)
    k.add("body", "paint", mesh(lambda x, y, z: smax(bar(x, y, z), -raw(x, y, z) - .006, .002), (x0 - .12, -.04, z0 - .05), (x0 + .11, .04, z0 + .08), .0032))
    placas(k, .762, .408, (.004, .010)); kits(k, .76, .188, .246, (1.44, 3.10), .300, (4.440, 1.062, .52), (4.420, 1.335, 4.360, 1.072))

def escape(k):
    linha_escape(k, [(1.30, .05, .290), (1.50, .04, .235), (1.80, .04, .205), (2.70, .04, .205), (3.10, .02, .240), (3.50, -.10, .300), (3.90, -.30, .315)], ((4.17, -.36, .345), np.array((.130, .27, .070))), 4.505, .278, [(-.606, .037)], .50)
