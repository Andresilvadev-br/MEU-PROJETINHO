"""Rosto das Saveros: faróis de refletor com lâmina prateada que nasce na grade, grade de duas travessas, entrada larga embaixo, nichos em L, lanternas em C, placas, emblemas, retrovisores e letreiros.
Contornos medidos nas fotos de estudo (distância pelo contorno da carroceria, altura)."""
from apoio import *
from acessorios import *
from cruzeiro_rosto import faixa, disco, espelho
import savero_body as B_

def badge(c, n, s):
    """Emblema próprio da Wolks: três cristas dentro de um hexágono."""
    n = np.asarray(n, float); n = n / np.linalg.norm(n); o = []; t = np.cross((0, 0, 1), n); t /= np.linalg.norm(t); w = np.cross(n, t); hexa = [(s * np.sin(a), s * .92 * np.cos(a)) for a in np.arange(7) * np.pi / 3]
    o.append(sweep([c + t * a + w * b for a, b in hexa[:-1]], s * .085, 8, closed=True, caps=False)); zig = [(-.62, .30), (-.34, -.42), (0, .16), (.34, -.42), (.62, .30)]; o.append(sweep([c + t * a * s + w * b * s for a, b in zig], s * .10, 8)); return merge(*o)
def rodela(k, no, c, n, r, mat="gloss_black", esp=.010, aro="trim_silver", par=False):
    """Disco preto com aro e o emblema por cima."""
    n = np.asarray(n, float); n = n / np.linalg.norm(n); t = np.cross((0, 0, 1), n); t /= np.linalg.norm(t); R = np.stack([n, t, np.cross(n, t)], 1); G = lambda pf: (lambda m: Mesh(m.v @ R.T + c, m.f, m.n @ R.T))(lathe(pf, 56, "x")); ad = (lambda mt, m: both(k, no, mt, m)) if par else (lambda mt, m: k.add(no, mt, m))
    ad(mat, G([(0, 0), (r * .93, 0), (r * .95, -.001), (r * .95, -esp)][::-1])); ad(aro, G([(r * .92, -.002), (r * .92, .0016), (r * .95, .0030), (r * .985, .0016), (r, -.002), (r, -.006)][::-1])); ad("black", G([(r * .99, -.005), (r * .97, -esp)][::-1])); ad("emblem", badge(c + n * .0015, n, r * .74))

def rosto(k, P):
    T = B_.TREND; mm = lambda m: mirror(m, False); sy = lambda p: [(-y_, z_) for y_, z_ in p[::-1] if y_ > 0] + list(p); yf = lambda p: [(float(front_pt(u, z)[1]), z) for u, z in p]; ar = np.linspace(0, 2 * np.pi, 11)[:-1]
    FU = lambda no, mat, pb, pt, **q: both(k, no, mat, faixa(pb, pt, **q)); FY = lambda mat, pb, pt, **q: k.add("bumper_f", mat, faixa(sy(pb), sy(pt), fn=front_y, **q)); RU = lambda no, mat, pb, pt, d=.010, n=24, **q: both(k, no, mat, faixa(pb, pt, fn=rear_pt, depth=d, n=n, **q))
    prata = "trim_silver"
    # ---------- faróis
    back, wall = recess(P["lens_head"], .066); both(k, "body", "lamp_dark", back, wall); both(k, "body", "lens_clear", hem(P["lens_head"], .005))
    FU("body", prata, [(.553, .7035), (.7718, .7023), (.8172, .6902), (.9034, .6560), (1.0204, .6548), (1.1365, .6665), (1.185, .6915), (1.2880, .7930)], [(.556, .7125), (.7763, .7140), (.8262, .7021), (.9114, .6700), (1.0239, .6650), (1.123, .6773), (1.1513, .6952), (1.2350, .7950)], depth=.011, thick=.020, n=90)
    lo, hi = [(.8580, .7235), (.9182, .6915), (.9831, .6735), (1.0769, .6765), (1.1040, .6905)], [(.8870, .7795), (.9500, .7835), (1.0100, .7865), (1.0741, .7885), (1.1060, .7700)]
    # refletor em concha, com a borda recortada no desenho do farol, lâmpada com tampinha e máscara preta em volta
    c = front_pt(1.030, .7300, -.018); n_ = np.array([-1., .30, .02]); n_ /= np.linalg.norm(n_); t_ = np.cross([0, 0, 1.], n_); t_ /= np.linalg.norm(t_); R_ = np.stack([n_, t_, np.cross(n_, t_)], 1); POL = np.array(lo + hi[::-1])
    def concha(r0, r1, d=0.): m = lathe([(r, -.040 + r * r * 3.2 + d) for r in np.linspace(r0, r1, 22)], 90, "x"); m = Mesh(m.v @ R_.T + c, m.f, m.n @ R_.T); m = m if (m.n @ n_).mean() > 0 else reverse(m); return cut(m, lambda x, y, z: np.maximum(polygon(B.u_front(x, y), z, POL, .004), raw(x, y, z) + .005))[0]
    both(k, "body", "chrome", concha(.012, .20)); both(k, "body", "light_low", concha(.016, .036, .0008)); alta, _ = cut(concha(.040, .062, .0008), lambda x, y, z: .7300 - z); both(k, "body", "light_high", alta)
    for g_ in np.radians(np.arange(0, 360, 20)):      # gomos do refletor
        r = np.linspace(.040, .15, 16); q = c + (np.c_[-.0394 + r * r * 3.2, r * np.cos(g_), r * np.sin(g_)]) @ R_.T; ok = (polygon(B.u_front(q[:, 0], q[:, 1]), q[:, 2], POL, .004) < 0) & (raw(*q.T) < -.006)
        if ok.sum() > 3: q = q[ok]; both(k, "body", "chrome_dark", sweep(q, .0007, 5))
    FU("body", "black", [(a - .010, b - .006) for a, b in lo], [(a - .001, b + .001) for a, b in lo], depth=.016, thick=.040, n=44); FU("body", "black", [(.602, .7735), (.7200, .7790), (.8700, .7830), (.9500, .7862), (1.0741, .7915), (1.1200, .7930), (1.2200, .8010)], [(.6120, .7815), (.7158, .7895), (.8700, .7990), (.9496, .8040), (1.0741, .8140), (1.1466, .8200), (1.2700, .8290)], depth=.012, thick=.040, n=60)
    FU("body", "black", [(.7900, .7180), (.8480, .7180)], [(.8350, .7800), (.8800, .7830)], depth=.016, thick=.030, n=10)
    p = c - n_ * .010; disco(k, "body", p, n_, (("chrome", [(.0125, -.030), (.0130, .004), (.0115, .007), (.0100, .004)]), ("chrome_dark", [(0, .0090), (.006, .0085), (.0098, .0050), (.0100, -.004)])), 28)
    FU("body", "lamp_dark", [(.606, .7195), (.7850, .7185)], [(.642, .7690), (.8290, .7775)], depth=.026, thick=.010, n=24); FU("body", "light_drl", [(.6200, .7230), (.7780, .7220)], [(.6500, .7640), (.8110, .7720)], depth=.0230, thick=.006, n=24)
    for t in np.linspace(.05, .95, 11): a0, a1 = .620 + .158 * t, .650 + .161 * t; FU("body", "chrome_dark", [(a0 - .0009, .7230), (a0 + .0009, .7230)], [(a1 - .0009, .7640 + .008 * t), (a1 + .0009, .7640 + .008 * t)], depth=.0222, thick=.003, n=3)
    FU("body", "light_turn", [(.6300, .6800), (.7200, .6740), (.8050, .6680)], [(.6000, .6945), (.7200, .6955), (.8090, .6850)], depth=.0230, thick=.006, n=24)
    for t in np.linspace(.08, .92, 12): u = .62 + .18 * t; FU("body", "chrome_dark", [(u, .6795 - .0110 * t), (u + .0016, .6795 - .0110 * t)], [(u, .6945 - .0085 * t), (u + .0016, .6945 - .0085 * t)], depth=.0222, thick=.003, n=3)
    # ---------- grade: moldura preta, travessa prateada que segue o farol, segunda travessa e colunas
    back, wall = recess(P["open_face"], .050); k.add("bumper_f", "black", mm(back)); k.add("bumper_f", "gloss_black", mm(wall))
    FY("gloss_black", [(0, .7690)] + yf([(.30, .7690), (.50, .7700), (.592, .7720)]), [(0, .7805)] + yf([(.30, .7805), (.4915, .7822), (.606, .7836)]), depth=-.002, thick=.040, n=90)
    FY("gloss_black", [(0, .5932)] + yf([(.2583, .5933), (.4666, .5937), (.5316, .5968), (.6887, .6124), (.8700, .6298)]), [(0, .6060)] + yf([(.2583, .6062), (.4600, .6066), (.5250, .6100), (.6800, .6240), (.8560, .6370)]), depth=.001, thick=.040, n=110)
    FY(prata, [(0, .7025)] + yf([(.1905, .7040), (.3014, .7040), (.3167, .7040), (.4976, .7038), (.5217, .7036), (.5500, .7035)]), [(0, .7110)] + yf([(.1905, .7100), (.2950, .7103), (.3235, .7192), (.4910, .7190), (.5250, .7130), (.5500, .7128)]), depth=.004, thick=.036, n=130)
    FY("clad", [(0, .6430)] + yf([(.1716, .6431), (.2790, .6433), (.3090, .6450), (.4750, .6450), (.5050, .6433), (.6200, .6400), (.7400, .6385)]), [(0, .6551)] + yf([(.1722, .6551), (.2790, .6552), (.3090, .6643), (.4750, .6641), (.5050, .6552), (.6150, .6550), (.7300, .6470)]), depth=.007, thick=.040, n=130)
    for u in (.092, .182, .317, .455, .552, .635): FU("bumper_f", "black", [(u - .0035, .600), (u + .0035, .600)], [(u - .0030, .650), (u + .0040, .650)], depth=.013, thick=.030, n=4)
    for u in (.120, .235, .356, .500): FU("bumper_f", "black", [(u - .0035, .710), (u + .0035, .710)], [(u - .0010, .775), (u + .0060, .775)], depth=.015, thick=.030, n=4)
    FY("black", [(0, .712)] + yf([(.30, .712), (.55, .712)]), [(0, .772)] + yf([(.30, .772), (.575, .772)]), depth=.024, thick=.010, n=60)              # a faixa de cima é fechada
    for a, b in ((.10, .325), (.482, .62)): FU("bumper_f", "black", [(a, .656), (b, .656)], [(a, .703), (b, .703)], depth=.022, thick=.010, n=16)
    c = front_y(0., .6870, .010); c[0] = min(c[0], front_y(.06, .6870, .010)[0], front_y(0., .750, .004)[0]); rodela(k, "bumper_f", c, (-1., 0, .10), .0720, esp=.030)
    # ---------- entrada de baixo
    back, wall = recess(P["open_intake"], .050); k.add("bumper_f", "black", mm(back)); k.add("bumper_f", "gloss_black", mm(wall))
    FY("black", [(0, .4836)] + yf([(.20, .4830), (.45, .4790), (.600, .4640)]), [(0, .4995)] + yf([(.20, .4990), (.45, .4960), (.585, .4760)]), depth=.010, thick=.034, n=70)
    FY("black", [(0, .4060)] + yf([(.20, .4060), (.3474, .4050), (.3838, .4045), (.4753, .4040), (.5144, .4030), (.6780, .4000)]), [(0, .4330)] + yf([(.20, .4328), (.3474, .4292), (.3838, .4166), (.4753, .4128), (.5144, .4234), (.6700, .4201)]), depth=.010, thick=.034, n=110)
    for u in (.082, .205, .330, .455): FU("bumper_f", "black", [(u, .345), (u + .007, .345)], [(u - .004, .408), (u + .003, .408)], depth=.016, thick=.028, n=4)
    for u in (.31, .46): FU("bumper_f", "black", [(u, .425), (u + .007, .425)], [(u, .485), (u + .007, .485)], depth=.018, thick=.026, n=4)
    FY("black" if T else "skid", [(0, .3345)] + yf([(.0666, .3345), (.1112, .3345), (.1477, .3345), (.1856, .3345), (.3631, .3345), (.3925, .3345), (.4872, .3345), (.5335, .3350), (.660, .3370)]), [(0, .3415)] + yf([(.0620, .3415), (.0900, .3560), (.1477, .3555), (.1856, .3545), (.3631, .3490), (.3925, .3409), (.4872, .3390), (.5335, .3440), (.672, .3505)]), depth=.002, thick=.030, n=150)
    p = front_y(0., .4560, .012); k.add("bumper_f", "plate", rbox(p - [.004, 0, 0], (.0015, .200, .065), .001, 1)); k.add("bumper_f", "black", rbox(p + [.001, 0, 0], (.003, .206, .071), .001, 1), rbox(p + [.022, 0, 0], (.022, .15, .05), .003, 1))
    # ---------- nichos em L: aro largo por fora, fundo recuado com aletas; farol de neblina só na Extrema
    dn = lambda x, y, z: polygon(B.u_front(x, y), z, B_.NEB, .003) + .0235; dentro_, aro = cut(P["trim_neblina"], dn, body); both(k, "bumper_f", "clad", hem(aro, .018)); back, wall = recess(dentro_, .030); both(k, "bumper_f", "clad", wall); both(k, "bumper_f", "black", back)
    for z0, u0, u1 in ((.528, .775, .985), (.418, .905, 1.050), (.372, .915, 1.055), (.330, .925, 1.055)) + (((.482, .850, 1.040),) if T else ()): FU("bumper_f", "clad", [(u0, z0 - .010), (u1, z0 - .010)], [(u0 - .006, z0 + .006), (u1, z0 + .006)], depth=.012, thick=.022, n=20)
    def neblina(no):
        p = front_pt(*B_.FAROL_NEB, -.010); n_ = normals(raw, p[None])[0] * [1, .55, .2]
        disco(k, no, p, n_, (("clad", [(.053, -.030), (.0535, .006), (.0505, .0100), (.0470, .0085), (.0455, -.024)]), ("chrome", [(.0455, .002), (.0400, -.010), (.0280, -.018), (.0160, -.020)]), ("light_low", [(0, -.0110), (.009, -.0125), (.0160, -.0190)]), ("lens_clear", [(0, .0070), (.026, .0055), (.0460, .0020)])))
    if not T: neblina("bumper_f")
    else: k.node("kit_neblina"); neblina("kit_neblina")
    # ---------- lanternas: caixa preta, C vermelho com o freio no meio e parte clara embaixo
    back, wall = recess(P["lens_tail"], .036); both(k, "body", "lamp_dark", back, wall); lt = hem(P["lens_tail"], .004); v_, resto = cut(lt, lambda x, y, z: polygon(B.u_rear(x, y), z, [(.60, .8290), (.665, .8290), (.8860, .7890), (.8860, .8010), (.8660, .9870), (.60, .9900)], .002)); c_, resto = cut(resto, lambda x, y, z: polygon(B.u_rear(x, y), z, [(.60, .8290), (.665, .8290), (.8860, .7890), (.8580, .7400), (.60, .7370)], .002)); both(k, "body", "lens_red", v_); both(k, "body", "lens_clear", c_); both(k, "body", "gloss_black", resto)
    RU("body", "light_tail", [(.6835, .9663), (.8529, .9629)], [(.6881, .9827), (.8343, .9827)], .010, 20)
    RU("body", "light_tail", [(.6790, .8420), (.8755, .8080)], [(.6860, .8660), (.8640, .8380)], .010, 24); RU("body", "light_tail", [(.8160, .8440), (.8740, .8330)], [(.8092, .9565), (.8603, .9562)], .010, 14); RU("body", "light_tail", [(.6735, .8600), (.6976, .8570)], [(.6884, .9577), (.7078, .9577)], .010, 14)
    RU("body", "light_brake", [(.7237, .8705), (.7903, .8612)], [(.7271, .9466), (.7935, .9467)], .016, 14); RU("body", "light_reverse", [(.6690, .7430), (.7660, .7440)], [(.6690, .8170), (.7660, .7960)], .012, 16); RU("body", "light_turn", [(.7710, .7440), (.8528, .7450)], [(.7710, .7950), (.8790, .7780)], .012, 16)
    for u in np.linspace(.675, .860, 17): zt = np.interp(u, [.669, .879], [.815, .778]); RU("body", "chrome_dark", [(u - .0008, .745), (u + .0008, .745)], [(u - .0008, zt), (u + .0008, zt)], .0112, 3, thick=.003)
    # ---------- tampa e para-choque de trás: emblema, placa com nicho, câmera, luzes de placa, sensores
    c = rear_y(0., .9250, .008); c[0] = max(c[0], rear_y(0., .975, .004)[0]); rodela(k, "tailgate", c, (1., 0, .05), .0520, esp=.022)
    q = lambda y, z: np.array([bis(lambda x: body(x, abs(y), z), L + .05, L - .30), y, z]); p = q(0., .4650) + [.014, 0, 0]; k.add("bumper_r", "plate", rbox(p + [.004, 0, 0], (.0015, .200, .065), .001, 1)); k.add("bumper_r", "black", rbox(p, (.004, .206, .071), .001, 1), rbox(p - [.016, 0, 0], (.016, .15, .05), .003, 1))
    for y_ in (.11, -.11): b = q(y_, .5460); k.add("bumper_r", "black", rbox(b - [.004, 0, 0], (.012, .030, .009), .004)); k.add("bumper_r", "light_dome", rbox(b + [.002, 0, -.009], (.005, .020, .002), .001))
    if not T:
        b = q(.0, .5480); k.add("bumper_r", "black", rbox(b, (.012, .013, .011), .004)); k.add("bumper_r", "gloss_black", xform(lathe([(0, .004), (.005, .003), (.007, 0)], 20, "x"), b + [.012, 0, -.002]))
        for y_, z_ in ((.300, .578),): p = rear_y(y_, z_, .0045); disco(k, "bumper_r", p, normals(raw, p[None])[0], (("black", [(0, .0012), (.0085, .0012), (.0100, -.0030)]),), 20)
        p = rear_pt(.800, .5760, .001); disco(k, "bumper_r", p, normals(raw, p[None])[0], (("black", [(0, .0012), (.0085, .0012), (.0100, -.0030)]),), 20)
    # ---------- lateral: maçaneta com chave, retrovisores, calha do teto, tampa do combustível, emblema da coluna e grafismos
    hx, hz = B_.HANDLE["f"]; x = np.linspace(hx - .094, hx + .092, 26); q_ = (x - hx) / .094; p = side_pt(x, np.full(26, hz), .004 + .016 * (1 - q_**4)); sec = np.array([(.0080 * np.cos(a), .0130 * np.sin(a)) for a in np.linspace(0, 2 * np.pi, 16, endpoint=False)]); both(k, "door_f%s", "paint", sweep(p, 1 - .22 * q_**6, section=sec, up=(0, 0, 1)))
    p = side_pt(hx + .072, hz, .0205); disco(k, "door_f%s", p, normals(raw, p[None])[0], (("black", [(0, .0010), (.0050, .0010), (.0062, -.002)]), (prata, [(.0050, .0014), (.0068, .0018), (.0085, -.002)])), 24)
    par = np.array(B_.PIV["mirror"]); espelho(k, (1.478, .841, .980))
    if not T:
        for s in "lr": k.parts[("mirror_" + s, "gloss_black")] = k.parts.get(("mirror_" + s, "gloss_black"), []) + k.parts.pop(("mirror_" + s, "paint"), [])
    xs = np.linspace(1.87, B_.XR - .075, 60); friso(k, "body", "black", roof_pt(xs, np.interp(xs, *np.array(B_.ROOF[2:-1]).T), -.0010), (.0050, .0028), up=(0, 0, 1))
    xs = np.linspace(1.392, 2.508, 60); friso(k, "door_f%s", "black", side_pt(xs, B_.belt_z(xs) + .0012, .0016), (.0105, .0080), up=(0, 1, 0))           # pestana de borracha do vidro
    def na_lata(x, z, off): y = bis(lambda y: body(x, y, z), np.full(np.shape(x), .5), np.full(np.shape(x), .95)); return np.stack([x, y + off, z], -1)
    k.add("body", "black", flip_y(sweep(anel(na_lata, 3.560, .905, .082, .072, .050, .0011), .0021, 6, closed=True, caps=False)))
    if not T:
        p = side_pt(3.172, 1.225, .0005); rodela(k, "body", p, normals(raw, p[None])[0], .0270, esp=.004, aro="chrome_dark", par=True)
        montanha(k, 3.050, .684)
    else: faixas(k)
    yy = np.linspace(-.655, .655, 80); xx = B.base_x(yy); so = lambda dx: np.c_[xx + dx, yy, bis(lambda z: raw(xx + dx, yy, z), np.full(80, .80), np.full(80, 1.25)) - .0028]; F = np.stack([so(-.022), so(-.008), so(.004), so(.014), so(.026), np.c_[xx + .030, yy, np.full(80, .930)]], 1); w = F.shape[1]
    f_ = np.array([v for i in range(79) for j in range(w - 1) for v in ([i * w + j, i * w + j + 1, i * w + j + w + 1], [i * w + j, i * w + j + w + 1, i * w + j + w])]); f_ = autonormal(F.reshape(-1, 3), f_, 60); k.add("body", "black", f_, reverse(f_))
    # antena inclinada para trás
    x0 = 2.455 if T else 3.025; z0 = float(roof_pt(x0, 0.)[2]); bar = lambda x, y, z: smax(((np.abs((x - x0) / .055)**2.2 + np.abs(y / .024)**2.2)**(1 / 2.2) - np.sqrt(np.clip(1 - np.clip((z - z0 + .008) / .036, 0, 1)**2, 0, 1))) * .024, z - z0 - .027, .004)
    k.add("body", "black", mesh(lambda x, y, z: smax(bar(x, y, z), -raw(x, y, z) - .006, .002), (x0 - .08, -.04, z0 - .05), (x0 + .08, .04, z0 + .05), .0030)); b_ = np.array([x0 + .010, 0, z0 + .018]); k.add("body", "rubber", sweep([b_, b_ + [.018, 0, .030], b_ + [.105, 0, .185]], [.0050, .0034, .0024], 10))
    kits_picape(k)

def montanha(k, x, z):
    """Desenho próprio: serra de três picos com faces claras e escuras; o nome EXTREME vai embaixo, na montagem."""
    for P, mt in (([(-.054, 0), (-.034, .030), (-.0245, .0175), (-.032, .010), (-.038, 0)], "trim_silver"), ([(-.034, 0), (-.0225, .0195), (.002, .056), (-.004, .030), (.002, .018), (-.008, 0)], "chrome_dark"),
                  ([(-.004, 0), (.005, .0165), (-.0005, .0290), (.005, .0530), (.0265, .0185), (.0170, 0)], "trim_silver"), ([(.0205, 0), (.0290, .0165), (.0380, .0290), (.0560, 0)], "chrome_dark")):
        P = np.array(P); c = P.mean(0); n = len(P); Q = np.r_[P, [c]] + [x, z]; v = np.r_[side_pt(Q[:, 0], Q[:, 1], .0013), side_pt(Q[:n, 0], Q[:n, 1], -.001)]; j = np.arange(n); i = (j + 1) % n
        m = autonormal(v, np.r_[np.c_[j, i, np.full(n, n)], np.c_[j, n + 1 + j, n + 1 + i], np.c_[j, n + 1 + i, i]], 20); both(k, "body", mt, m if m.n[:, 1].sum() > 0 else reverse(m))
def faixas(k):
    """Grafismo da Trend: barras que engrossam e escurecem da porta até o estribo embutido."""
    X = [(1.592, 1.608), (1.678, 1.712), (1.790, 1.838), (1.910, 1.980), (2.032, 2.128), (2.185, 2.312), (2.338, 2.540), (2.572, 2.830)]
    zc = lambda x: .478 + (x - 2.10) * .0590; hh = lambda x: np.interp(x, [1.59, 2.83], [.058, .072])
    for i, (a, b) in enumerate(X):
        n = max(3, int((b - a) / .02)); f = lambda s: [(q + s * .012, float(zc(q) + s * hh(q))) for q in np.linspace(a, b, n)]; both(k, "body" if i == 7 else "door_f%s", "chrome_dark" if i < 4 else "clad", faixa(f(-1), f(1), fn=side_pt, depth=-.0007, thick=.0009, n=n))
    for z_ in (.440, .464, .488, .512, .536):          # grade no fundo do estribo
        a, b = np.interp(z_, [.42, .55], [2.880, 2.900]), np.interp(z_, [.42, .55], [3.085, 3.140]); xs = np.linspace(a, b, 14); both(k, "body", "black", sweep(side_pt(xs, np.full(14, z_), -.0285), 1, section=np.array([(-.004, -.0022), (.006, -.0010), (.006, .0010), (-.004, .0022)]), up=(0, 0, 1)))
def kits_picape(k):
    """Peças opcionais na medida da picape: lábio e saias. Asa e difusor não combinam com a tampa que abre para baixo."""
    W = .66; y = np.linspace(-W, W, 70); p = front_y(y, .262 + .020 * (np.abs(y) / W)**4, .010); k.add("kit_front_lip", "gloss_black", sweep(p, 1, section=np.array([(-.040, -.006), (.022, -.010), (.026, .004), (-.040, .010)]) @ np.array([[0, 1.], [1, 0]]), up=(0, 0, 1)))
    xs = np.linspace(1.42, 3.13, 50); both(k, "kit_skirts", "gloss_black", sweep(side_pt(xs, B_.soleira(xs) + .004, .004), 1, section=np.array([(-.030, -.020), (.030, -.026), (.034, -.012), (-.020, .030)]), up=(0, 1, 0)))
def escape(k): linha_escape(k, [(1.30, .05, .270), (1.50, .04, .225), (1.80, .04, .205), (2.70, .10, .205), (3.10, .22, .240), (3.40, .30, .330), (3.70, .34, .400), (3.95, .34, .380)], ((4.04, .34, .335), np.array((.140, .15, .060))), 4.350, .312, [(.420, .024)], .44)
