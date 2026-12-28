"""Wolks Golfe GT 2026 — o que é só dele por fora: faróis ligados por barra de luz e fio vermelho, boca larga em colmeia com cinco luzes de cada lado, moldura em bumerangue, lanternas de blocos, defletor do teto e escapes separados."""
from apoio import *
from acessorios import *
import acessorios as AC

# O bico deste carro passa 3,6 cm à frente do zero da régua: a procura da superfície começa 9 cm à frente, e não em cima dela.
def front_y(y, z, off=0.0):
    y, z = np.broadcast_arrays(np.asarray(y, float), np.asarray(z, float)); x = bis(lambda x: raw(x, y, z), np.full(y.shape, -.09), np.full(y.shape, .5)); p = np.stack([x, y, z], -1)
    return p + normals(raw, p.reshape(-1, 3)).reshape(p.shape) * (np.asarray(off, float)[..., None] if np.ndim(off) else off)
def front_pt(u, z, off=0.0):
    u, z = np.broadcast_arrays(np.asarray(u, float), np.asarray(z, float)); x = bis(lambda x: raw(x, u - x, z), np.full(u.shape, -.09), np.maximum(u * .75, .25)); p = np.stack([x, u - x, z], -1)
    return p + normals(raw, p.reshape(-1, 3)).reshape(p.shape) * (np.asarray(off, float)[..., None] if np.ndim(off) else off)
AC.front_y = front_y
_strip = strip
def strip(*a, **k): k.setdefault("fn", front_pt); return _strip(*a, **k)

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

def tela_lisa(campo, y0, y1, z0, z1, d, fn=front_y, h=.004):
    """Fundo fechado que acompanha a frente, só onde campo(y, z) < 0."""
    ny, nz = int((y1 - y0) / h) + 1, int((z1 - z0) / h) + 1; Y, Z_ = np.meshgrid(np.linspace(y0, y1, ny), np.linspace(z0, z1, nz), indexing="ij"); v = fn(Y.ravel(), Z_.ravel(), -d); a = np.arange(ny * nz).reshape(ny, nz); f = np.r_[np.c_[a[:-1, :-1].ravel(), a[1:, :-1].ravel(), a[1:, 1:].ravel()], np.c_[a[:-1, :-1].ravel(), a[1:, 1:].ravel(), a[:-1, 1:].ravel()]]
    on = (campo(Y, Z_).ravel() < 0)[f].any(1); f = f[on]; u = np.unique(f); mp = np.full(len(v), -1); mp[u] = np.arange(len(u)); v, f = v[u], mp[f]; N = normals(raw, v); g = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]); f = f if (g * N[f[:, 0]]).sum() > 0 else f[:, ::-1]; return Mesh(v, f, N)

def rosto(k, P):
    mm = lambda m: mirror(m, False); H = lambda m, g=.018: hem(m, g); a = np.linspace(0, 2 * np.pi, 11)[:-1]
    # ---------- faróis: fio branco em cima, fio vermelho sobre ele, módulo redondo de canto, blocos claros e "L" embaixo
    back, wall = recess(P["lens_head"], .050); both(k, "body", "lamp_dark", back, wall); both(k, "body", "lens_clear", hem(P["lens_head"], .006))
    S = lambda mat, pb, pt, d=.012, n=30, th=.008: both(k, "body", mat, strip(pb, pt, depth=d, n=n, thick=th))
    S("light_drl", [(.592, .6590), (.808, .6785), (1.011, .6995), (1.262, .7205), (1.330, .7280)], [(.600, .6680), (.808, .6885), (1.011, .7105), (1.250, .7320), (1.318, .7385)], .010, 60)
    S("red_part", [(.604, .6725), (.808, .6925), (1.011, .7140), (1.250, .7360), (1.408, .7440)], [(.610, .6810), (.808, .7000), (1.011, .7205), (1.236, .7430), (1.396, .7505)], .009, 60)
    for u0, u1, z0, z1 in ((.690, .752, .641, .661), (.768, .838, .640, .667), (.856, .930, .640, .674)):      # três blocos do farol alto
        S("chrome", [(u0 - .004, z0 - .003), (u1 + .004, z0 - .002)], [(u0 + .002, z1 + .002), (u1 + .010, z1 + .005)], .022, 10); S("light_high", [(u0, z0), (u1, z0 + .001)], [(u0 + .006, z1 - .002), (u1 + .006, z1 + .001)], .018, 10)
    c = front_pt(1.085, .6720, -.030); n = normals(raw, c[None])[0] * .45 + np.array([-.80, 0, .0]); n /= np.linalg.norm(n); both(k, "body", "lamp_dark", disco(c - n * .002, n, .0330, .012)); both(k, "body", "chrome", disco(c + n * .002, n, .0290, .008)); both(k, "body", "light_low", disco(c + n * .008, n, .0240, .010))
    S("light_drl", [(.800, .6260), (.900, .6190), (1.090, .6240), (1.150, .6430), (1.215, .6840)], [(.812, .6330), (.902, .6270), (1.080, .6320), (1.136, .6500), (1.200, .6890)], .013, 50)
    S("light_turn", [(1.225, .6920), (1.300, .7190)], [(1.220, .6990), (1.300, .7250)], .013, 16)
    for i in range(5): S("chrome_dark", [(.960 + .012 * i, .6440), (.964 + .012 * i, .6440)], [(.970 + .012 * i, .6860), (.974 + .012 * i, .6865)], .022, 5)
    # ---------- faixa preta entre os faróis: barra de luz, fio vermelho e emblema
    k.add("bumper_f", "gloss_black", mm(H(offset(P["face"], -.0055), .012)))
    F = lambda mat, y0, y1, pb, pt, d, th: both(k, "bumper_f", mat, strip([(y0, pb[0]), ((y0 + y1) / 2, pb[1]), (y1, pb[2])], [(y0, pt[0]), ((y0 + y1) / 2, pt[1]), (y1, pt[2])], fn=front_y, depth=d, thick=th, n=60))
    F("light_drl", .080, .448, (.6640, .6635, .6680), (.6735, .6735, .6780), .0005, .008); F("red_part", .080, .454, (.6765, .6765, .6810), (.6835, .6835, .6885), .0002, .009)
    n = np.array([-1., 0, .40]); c = front_y(0., .6360, .014); k.add("bumper_f", "gloss_black", disco(c, n, .0690, .016)); k.add("bumper_f", "chrome", *[sweep([c + n * .0005 + np.array([0, .0675 * np.sin(q), .0675 * np.cos(q)]) + np.array([.40 * .0675 * np.cos(q), 0, 0]) for q in np.linspace(0, 2 * np.pi, 64, endpoint=False)], .0030, 8, closed=True, caps=False)]); k.add("bumper_f", "emblem", badge(c + n / np.linalg.norm(n) * .003, n, .0520))
    # ---------- boca: colmeia de células deitadas seguindo o contorno, fechada nos cantos, radar, moldura cinza e lâmina pintada
    back, wall = recess(P["open_boca"], .062); k.add("bumper_f", "black", mm(back)); k.add("bumper_f", "clad", mm(wall))
    CE, AL, DZ = .0752, 1.535, -.0225; h = AC.hexa; AC.hexa = lambda u, z, c, a=1.: h(z - DZ, u, c, a)
    try: m = AC.tela(front_pt, lambda u, z: polygon(u, z, B.BOCA), -.0235, 1.06, .250, .512, .007, CE, .0105, .0026, .026, AL)
    finally: AC.hexa = h
    both(k, "bumper_f", "clad", m); both(k, "bumper_f", "gloss_black", tela_lisa(lambda u, z: np.maximum(polygon(u, z, B.BOCA), .505 - u), .49, 1.06, .255, .512, .020, front_pt))
    k.add("bumper_f", "clad", mm(H(offset(P["moldc"], .004), .020))); lam = P["lamina"]; k.add("bumper_f", "paint", mm(H(lam, .010)))
    F_ = lambda mat, pb, pt, d, th=.010, n=30: both(k, "bumper_f", mat, strip(pb, pt, depth=d, thick=th, n=n))
    F_("paint", [(.576, .2360), (.612, .2210), (.687, .2180), (.957, .2195), (1.052, .2690), (1.090, .3010), (1.099, .3300), (1.066, .3990), (1.000, .4800), (.972, .4990)], [(.418, .3130), (.548, .3150), (.632, .2900), (.740, .2745), (.980, .2735), (1.022, .2850), (1.040, .3080), (1.033, .3520), (1.004, .4130), (.962, .4880)], -.0085, .026, 110)
    y = np.linspace(-.545, .545, 90); k.add("bumper_f", "paint", sweep(front_y(y, .2430 - .006 * (np.abs(y) / .545)**2, .0060), 1, section=np.array([(-.0125, -.012), (-.0110, .002), (.0, .0065), (.0110, .002), (.0125, -.012)]), up=(0, 0, 1)))      # a lâmina segue fina pelo meio
    k.add("bumper_f", "gloss_black", strip([(-.054, .2830), (.054, .2830)], [(-.054, .3950), (.054, .3950)], fn=front_y, depth=-.001, thick=.016, n=20))      # sensor de distância
    for u, z in ((.700, .3911), (.900, .3911), (.800, .3535), (.700, .3159), (.900, .3159)):      # cinco luzes de neblina, uma por célula
        H6 = lambda e: ([(u - .050 * e, z - .0006), (u - .022 * e, z - .0190 * e), (u + .022 * e, z - .0190 * e), (u + .050 * e, z - .0006)], [(u - .050 * e, z + .0006), (u - .022 * e, z + .0190 * e), (u + .022 * e, z + .0190 * e), (u + .050 * e, z + .0006)])
        both(k, "bumper_f", "chrome", strip(*H6(1.0), depth=.0150, thick=.010, n=24)); both(k, "bumper_f", "light_drl", strip(*H6(.80), depth=.0125, thick=.006, n=24))
    # ---------- lâmina de baixo, sensores e tampa do reboque
    k.add("bumper_f", "clad", mm(H(offset(P["labio"], .004), .022))); y = np.linspace(-.838, .838, 150); k.add("bumper_f", "clad", sweep(front_y(y, .2040, .004), np.clip((.850 - np.abs(y)) / .05, .15, 1)**.5, section=np.array([(-.020, -.006), (.012, -.007), (.016, .000), (.010, .005), (-.020, .008)]) @ np.array([[0, 1.], [1, 0]]), up=(0, 0, 1)))
    sens = lambda no, fn, y, z, mat="paint": both(k, no, mat, xform(lathe([(0, .0022), (.0085, .0022), (.0100, 0)], 24, "x"), fn(y, z, .0002))); sens("bumper_f", front_y, .335, .4300, "clad"); both(k, "bumper_f", "clad", disco(front_pt(.887, .4580, -.006), normals(raw, front_pt(.887, .4580)[None])[0], .0100, .004))
    # ---------- lanternas: contorno em "C" de luz, três blocos em cada metade, divisa na tampa
    t_in, t_out = split(P["lens_tail"], lambda x, y, z: B.gate(x, y, z), body, .0040)
    for nd, m in (("tailgate", t_in), ("body", t_out)): back, wall = recess(m, .036, True); both(k, nd, "lamp_dark", back, wall); both(k, nd, "lens_red", hem(m, .004))
    R2 = lambda nd, mat, pb, pt, d=.010, n=40, th=.007: both(k, nd, mat, strip(pb, pt, fn=rear_pt, depth=d, n=n, thick=th))
    R2("tailgate", "light_tail", [(.470, .9290), (.600, .9335), (.735, .9355)], [(.476, .9365), (.600, .9410), (.735, .9430)]); R2("body", "light_tail", [(.775, .9360), (.940, .9405), (1.040, .9410)], [(.775, .9435), (.940, .9480), (1.052, .9480)])
    R2("body", "light_tail", [(1.034, .9405), (1.120, .8800), (1.196, .8215)], [(1.052, .9480), (1.142, .8850), (1.224, .8190)], .010, 30); R2("body", "light_tail", [(.890, .8130), (1.000, .8145), (1.200, .8185)], [(.868, .8290), (1.000, .8305), (1.186, .8335)], .010, 30)
    for i in range(3): R2("tailgate", "light_brake", [(.590 + .0500 * i, .8850), (.630 + .0500 * i, .8850)], [(.582 + .0500 * i, .9140), (.622 + .0500 * i, .9150)], .014, 6); R2("body", "light_brake", [(.790 + .0560 * i, .8800), (.836 + .0560 * i, .8800)], [(.782 + .0560 * i, .9140), (.828 + .0560 * i, .9150)], .014, 6)
    for i in range(4): R2("tailgate", "lens_red", [(.555 + .012 * i, .8620 + .0050 * i), (.735, .8560 + .0060 * i)], [(.553 + .012 * i, .8640 + .0050 * i), (.735, .8580 + .0060 * i)], .013, 20)
    R2("tailgate", "light_reverse", [(.512, .9040), (.548, .9010)], [(.518, .9180), (.560, .9190)], .013, 10); R2("body", "light_turn", [(.800, .8420), (1.080, .8420)], [(.800, .8560), (1.072, .8560)], .014)
    # ---------- tampa: emblema, friso preto no pé
    n = np.array([1., 0, .06]); c = rear_y(0., .8550, .002); k.add("tailgate", "gloss_black", disco(c + n * .001, n, .0560, .010)); k.add("tailgate", "chrome", sweep([c + n * .0025 + np.array([-.06 * .0550 * np.cos(q), .0550 * np.sin(q), .0550 * np.cos(q)]) for q in np.linspace(0, 2 * np.pi, 56, endpoint=False)], .0026, 8, closed=True, caps=False)); k.add("tailgate", "emblem", badge(c + n * .005, n, .0425))
    k.add("tailgate", "gloss_black", mm(H(sem_lascas(P["friso_t"]), .012)))
    # ---------- para-choque traseiro: difusor com nichos dos escapes, friso, refletores finos, sensores e tampa do reboque
    k.add("bumper_r", "clad", mm(H(offset(P["difusor"], -.003), .020))); q = B.DIFUSOR[1:-3]; q = resample(np.r_[[(.0, .377)], q], 110); p = rear_pt(q[:, 0], q[:, 1], .003); p = np.r_[p, (p * [1, -1, 1])[::-1]]; p = np.r_[p[:110][::-1], (p[:110] * [1, -1, 1])[1:]]; k.add("bumper_r", "clad", sweep(p, 1, section=np.c_[.0080 * np.cos(a), .0070 * np.sin(a)], up=(1, 0, 0)))
    back, wall = recess(P["open_esc"], .090); k.add("bumper_r", "black", mm(back)); k.add("bumper_r", "clad", mm(wall)); t = np.linspace(-.15, np.pi + .15, 40); y, z = .549 + .0695 * np.cos(t), .2750 + .0695 * np.sin(t); both(k, "bumper_r", "clad", sweep(rear_y(y, np.maximum(z, .236), .0005), .0055, 8))
    r_ = P["refletor"]; both(k, "bumper_r", "red_part", hem(offset(r_, -.003), .006)); both(k, "bumper_r", "lens_red", offset(r_, .0012)); [sens("bumper_r", rear_y, y, .5780) for y in (.320, .690)]
    q = np.array([(-.440, .410), (-.496, .410), (-.496, .466), (-.440, .466)]); q = np.concatenate([np.linspace(q[i], q[(i + 1) % 4], 8)[:-1] for i in range(4)]); k.add("bumper_r", "black", sweep(rear_y(q[:, 0], q[:, 1], .0006), .0014, 6, closed=True, caps=False))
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
    k.add("body", "glass_side", mirror(P["tri_corpo"])); both(k, "door_f%s", "glass_side", P["tri_vidro"]); z = np.linspace(.940, 1.122, 24); friso(k, "door_f%s", "gloss_black", side_pt(B.mont_x(z), z, -.0015), (.0135, .0040), up=(0, 1, 0))
    # ---------- soleira preta e tampa do combustível (lado direito)
    xs = np.linspace(1.225, 3.105, 90); both(k, "body", "gloss_black", sweep(side_pt(xs, np.full(90, .2090), .004), 1, section=np.array([(-.014, -.010), (.014, -.011), (.020, -.002), (.012, .005), (-.014, .008)]), up=(0, 1, 0))); both(k, "body", "paint", sweep(side_pt(xs[3:-3], np.full(84, .2330), .001), 1, section=np.array([(-.012, -.010), (.004, -.010), (.0085, -.002), (.0060, .0035), (-.012, .0055)]), up=(0, 1, 0)))
    c = curve([(3.466, .872), (3.488, .915), (3.520, .955), (3.552, .971), (3.620, .9745), (3.694, .9735), (3.722, .962), (3.728, .940), (3.706, .900), (3.676, .866), (3.648, .8530), (3.560, .8495), (3.492, .8500), (3.468, .857), (3.466, .872)], 5)[:-1]; k.add("body", "black", flip_y(sweep(side_pt(c[:, 0], c[:, 1], .0002), .0015, 6, closed=True, caps=False)))
    # ---------- retrovisores na porta, com repetidor em faixa
    espelho(k)      # 2 cm mais para fora que no carro anterior: ver PIV
    # ---------- antena em barbatana, defletor do teto e terceira luz
    zt = float(roof_pt(3.493, 0.)[2]); W = lambda x: np.interp(x, [3.413, 3.453, 3.513, 3.548], [.005, .017, .019, .010]); T_ = lambda x: np.interp(x, [3.413, 3.448, 3.493, 3.529, 3.545], [.000, .012, .036, .058, .054])
    fin = lambda x, y, z: smax(smax(np.abs(y) - W(x) * (1 - .62 * np.clip((z - zt) / .05, 0, 1)), z - zt - T_(x), .007), smax(3.415 - x, x - 3.533 - .30 * np.maximum(z - zt, 0), .004), .005); k.add("body", "gloss_black", mesh(fin, (3.393, -.030, zt - .02), (3.573, .030, zt + .07), .0028))
    defletor(k)
    y = np.linspace(-.215, .215, 40); k.add("tailgate", "light_brake", strip([(-.215, 1.3230), (.215, 1.3230)], [(-.215, 1.3380), (.215, 1.3380)], fn=rear_y, depth=-.0012, thick=.004, n=40))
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
    for (no, _), ms in k.parts.items():          # largura com espelhos de 2.073 mm: a concha fica 1,2 cm mais para fora que a do modelo anterior; o pé não sai do lugar
        if no.startswith("mirror_"):
            for m in ms: m.v = m.v + np.c_[np.zeros(len(m.v)), np.sign(m.v[:, 1]) * .012 * step01(.80, .87, np.abs(m.v[:, 1])), np.zeros(len(m.v))]

def defletor(k):
    """Continua o teto para trás em lâmina, com as pontas descendo pelas laterais do vidro. Só a casca: por dentro não passa do forro."""
    from golfe26_forma import roof, cabine
    lip = lambda a: 3.8960 - .105 * (a / .52)**2.6
    def F(x, y, z):
        a = np.abs(y); t = (z - (roof(x) - cabine[2] * (a / .60)**2.2)) / nslope(roof, x); f = smax(B._gh(x, y, z), t, .055) - .0008
        baixo = np.interp(x, [3.66, 3.776, 3.85, 3.90], [1.322, 1.3385, 1.3560, 1.3700]) - step01(.440, .525, a) * np.interp(x, [3.66, 3.74, 3.80, 3.86, 3.90], [.040, .046, .040, .018, .004])
        f = smax(f, x - lip(a) - .25 * np.maximum(1.372 - z, 0) * -1, .006); f = smax(f, baixo - z, .008); f = np.maximum(f, (B.gate_x(z) + .0020 - x) * .82); return smax(f, -.012 - raw(x, y, z), .004)
    from golfe26_forma import nslope
    k.add("tailgate", "paint", refine(mesh(F, (3.63, -.62, 1.25), (3.94, .62, 1.46), .0044), F, passes=1))

def placa(k):
    p = rear_y(0., .4830, .001); k.add("bumper_r", "plate", rbox(p + [.024, 0, 0], (.0015, .200, .058), .001, 1)); k.add("bumper_r", "black", rbox(p + [.018, 0, 0], (.005, .206, .063), .002, 1)); [k.add("bumper_r", "light_dome", rbox(rear_y(s * .10, .5760, -.004), (.004, .022, .004), .0015)) for s in (1, -1)]
    p = front_y(0., .4720, .010); k.add("bumper_f", "plate", rbox(p - [.006, 0, 0], (.0015, .200, .065), .001, 1)); k.add("bumper_f", "black", rbox(p, (.004, .206, .071), .001, 1), rbox(p + [.012, 0, 0], (.012, .15, .05), .003, 1))
def resample(p, n):
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; t = np.linspace(0, d[-1], n); return np.c_[np.interp(t, d, p[:, 0]), np.interp(t, d, p[:, 1])]
def escape(k):
    for (no, _), ms in k.parts.items():          # a mola de trás é curta e fica para dentro, escondida pelo pneu
        if no.startswith("spring_r"):
            for m in ms: m.v = np.c_[m.v[:, 0], m.v[:, 1] - np.sign(m.v[:, 1]) * .07, .388 + (m.v[:, 2] - .388) * .72]
    for s in (1, -1): k.add("exhaust_stock", "black", xform(lathe([(.0005, 0), (.044, 0), (.044, -.004), (.0005, -.004)], 32, "x"), (4.160, s * .549, .2700)))      # fundo escuro da ponteira
    linha_escape(k, [(1.20, .06, .250), (1.45, .05, .215), (1.72, .05, .200), (2.55, .05, .200), (2.95, .12, .225), (3.24, .22, .270), (3.54, .18, .300)], ((3.92, .0, .330), np.array((.105, .36, .070))), 4.274, .2700, [(.549, .0475), (-.549, .0475)], .549)
