"""Wolks Amaroq Extreme V6 — o que é só dela por fora: farol com a linha de luz que atravessa a grade, grades em lâminas dentadas, protetor,
santantônio, caçamba, estribos, faixa das portas, lanternas, para-choque com degrau, retrovisor e tudo o que se vê por baixo (chassi, eixo rígido, molas em lâminas e estepe)."""
from apoio import *
from acessorios import *
import acessorios as AC
from golfe19_rosto import badge, disco

mm = lambda m: mirror(m, False)
def faixa(k, no, mat, pb, pt, d=.012, th=.008, n=40, fn=front_pt): both(k, no, mat, strip(pb, pt, fn=fn, depth=d, thick=th, n=n))
def por_x(pts, n):
    """Mesmos cantos, com pontos igualmente espaçados na horizontal: as linhas de cima e de baixo andam juntas."""
    p = np.array(pts, float); u = np.linspace(p[0, 0], p[-1, 0], n); return np.c_[u, np.interp(u, p[:, 0], p[:, 1])]
def lamina(k, no, mat, base, topo, d, th=.016, n=140): u = por_x(base, n), por_x(topo, n); both(k, no, mat, strip_u(*u, d, th))
def strip_u(A, T, d, th, fn=front_pt):
    q = np.array([0, 0, .10, .5, .90, 1, 1])[:, None]; dd = np.array([th, .0014, 0, 0, 0, .0014, th]); G = A[:, None] * (1 - q) + T[:, None] * q; v = fn(G[..., 0], G[..., 1], -(d + np.broadcast_to(dd, G.shape[:2]))); n = len(A)
    ids = lambda i, j: i * 7 + j; f = [w for i in range(n - 1) for j in range(6) for w in ([ids(i, j), ids(i + 1, j), ids(i + 1, j + 1)], [ids(i, j), ids(i + 1, j + 1), ids(i, j + 1)])]
    for i in (0, n - 1): f += [[ids(i, 0), ids(i, j), ids(i, j + 1)][::1 if i == 0 else -1] for j in range(1, 6)]
    m = autonormal(v.reshape(-1, 3), np.array(f), 40); c = v[n // 2, 3]; o = normals(raw, c[None])[0]; return m if (m.n @ o).mean() > 0 else reverse(m)
def dentada(z, u0, u1, passo=.172, fase=.0, h=.0105, salto=.017, liso=None):
    """Lâmina da grade: reta, com um dente em trapézio a cada passo."""
    u = np.linspace(u0, u1, int((u1 - u0) / .006)); t = (u - fase) % passo; s = np.interp(t, [0, .022, .060, .082, passo], [0, 1, 1, 0, 0]) * salto; zz = z(u) if callable(z) else z; return np.c_[u, zz + s], np.c_[u, zz + h + s * 1.12]
def fora_y(x, z, off=0.):
    """Ponto da porta já com o degrau baixo (body), não só a superfície lisa."""
    x, z = np.broadcast_arrays(np.asarray(x, float), np.asarray(z, float)); y = bis(lambda y: body(x, y, z), np.full(x.shape, .72), np.full(x.shape, 1.0)); return np.stack([x, y + off, z], -1)
def tras_y(y, z, off=0.):
    y, z = np.broadcast_arrays(np.asarray(y, float), np.asarray(z, float)); x = bis(lambda x: B.paraf(x, y, z), np.full(y.shape, 5.10), np.full(y.shape, 5.45)); return np.stack([x + off, y, z], -1)

def rosto(k, P):
    H = lambda m, g=.014: hem(m, g)
    # ---------- faróis de LED
    back, wall = recess(P["lens_head"], .060); both(k, "body", "gloss_black", back, wall); both(k, "body", "lens_clear", hem(P["lens_head"], .005)); S = lambda mat, pb, pt, d=.012, n=30, th=.008: faixa(k, "body", mat, pb, pt, d, th, n)
    S("light_drl", [(.632, 1.0135), (.873, 1.0225), (1.075, 1.0345), (1.285, 1.0420)], [(.659, 1.0305), (.871, 1.0395), (1.075, 1.0505), (1.296, 1.0575)], .010, 60)
    S("chrome_dark", [(.640, 1.0070), (.873, 1.0160), (1.075, 1.0280), (1.283, 1.0355)], [(.632, 1.0125), (.873, 1.0215), (1.075, 1.0335), (1.285, 1.0410)], .013, 60)
    for q, mat, luz in (([(.716, .967), (.758, .951), (.858, .967), (.892, .985), (.925, 1.005), (.70, .997)], "chrome", "light_high"), ([(.985, .972), (1.196, .984), (1.222, 1.021), (1.030, 1.007)], "chrome", "light_low")):
        c = np.mean(q, 0); q = np.array(q)
        for g, mt, d in ((1.04, "lamp_dark", .046), (.98, mat, .040), (.70, "chrome_dark", .036), (.50, luz, .030)):
            p = c + (q - c) * g; u = np.linspace(p[:, 0].min() + .001, p[:, 0].max() - .001, 26); from_ = lambda s: np.array([(lambda zz: (zz.min() if s < 0 else zz.max()))(np.array([a[1] + (b[1] - a[1]) * (w - a[0]) / (b[0] - a[0]) for a, b in zip(p, np.roll(p, -1, 0)) if (a[0] - w) * (b[0] - w) <= 0 and a[0] != b[0]])) for w in u]); lo, hi = from_(-1), from_(1); lo, hi = np.where(hi - lo < .002, (lo + hi) / 2 - .001, lo), np.where(hi - lo < .002, (lo + hi) / 2 + .001, hi); both(k, "body", mt, strip_u(np.c_[u, lo], np.c_[u, hi], d, .006))
    for u, z in ((.770, .977), (.845, .985), (1.070, .989), (1.150, .997)): c = front_pt(u, z, -.024); n = np.array([-.93, .36, 0]); both(k, "body", "chrome", disco(c, n, .0165, .010)); both(k, "body", "light_low" if u > 1 else "light_high", disco(c + n * .003, n, .0125, .006))
    S("gloss_black", [(.612, 1.002), (.690, .925), (.870, .936)], [(.632, 1.006), (.700, .943), (.866, .950)], .016, 30); S("gloss_black", [(.862, .950), (.905, .914), (1.000, .866)], [(.886, .963), (.925, .926), (1.015, .880)], .016, 30); S("gloss_black", [(.886, .952), (.918, .980), (.985, 1.006)], [(.876, .962), (.908, .992), (.975, 1.018)], .016, 20)
    S("chrome_dark", [(1.020, .888), (1.062, .896), (1.170, .914)], [(.945, .944), (1.062, .953), (1.198, .966)], .034, 30); [S("chrome", [(1.030 + .0 * i, .9000 + .0105 * i), (1.168 + .005 * i, .9170 + .0105 * i)], [(1.026, .9035 + .0105 * i), (1.169 + .005 * i, .9205 + .0105 * i)], .028, 14) for i in range(4)]
    S("light_turn", [(1.205, .932), (1.248, .965), (1.283, 1.010)], [(1.196, .938), (1.236, .970), (1.268, 1.012)], .014, 24)
    # ---------- grade de cima: fundo preto, linha de luz, friso prateado com dentes e emblema
    LL = lambda x, y, z: polygon(B.u_front(x, y), z, B.LAMP); back, wall = recess(cut(P["open_face"], LL, body)[1], .055); k.add("bumper_f", "black", mm(back)); k.add("bumper_f", "gloss_black", mm(wall)); G = lambda mat, pb, pt, d=.010, th=.016, n=60: faixa(k, "bumper_f", mat, pb, pt, d, th, n)
    G("gloss_black", [(0, .9850), (.527, .9905), (.600, .9990), (.625, 1.0000)], [(0, 1.0440), (.527, 1.0500), (.600, 1.0520), (.650, 1.0530)], .012); G("light_drl", [(0, 1.0040), (.527, 1.0085), (.592, 1.0140)], [(0, 1.0200), (.527, 1.0245), (.622, 1.0310)], .006, .010, 70)
    z1, z2 = (lambda u: .951 + .012 * (u / .58)**2), (lambda u: .833 + np.interp(u, [.45, .67, .86], [0, .022, .034]))
    lamina(k, "bumper_f", "clad", *dentada(z1, .0, .625, .172, .036, .0105, .018), .016); lamina(k, "bumper_f", "clad", *dentada(z2, .0, .860, .172, .036, .0105, .018), .016)
    b = np.linspace(.0, .868, 170); zb = np.interp(b, [0, .53, .74, .875], [.889, .8915, .905, .916]); t = (b - .050) % .172; dente = np.interp(t, [0, .022, .060, .082, .172], [0, 1, 1, 0, 0]) * .0165 * (b < .60); zt = np.interp(b, [0, .53, .74, .875], [.914, .9165, .929, .9365])
    both(k, "bumper_f", "trim_silver", strip_u(np.c_[b, zb], np.c_[b, zt + dente], .004, .022)); both(k, "bumper_f", "chrome", strip_u(np.c_[b, zb + .008], np.c_[b, zt - .0035], .0022, .004))
    for u in np.arange(.086, .60, .086): G("black", [(u - .0035, .800), (u + .0035, .800)], [(u - .0035, 1.0), (u + .0035, 1.0)], .030, .010, 4)
    n = np.array([-1., 0, .06]); c = front_y(0., .9060, .012); k.add("bumper_f", "gloss_black", disco(c, n, .0790, .030)); k.add("bumper_f", "chrome", sweep([c + n * .0015 + np.array([0, .0765 * np.sin(q), .0765 * np.cos(q)]) for q in np.linspace(0, 2 * np.pi, 64, endpoint=False)], .0036, 8, closed=True, caps=False)); k.add("bumper_f", "emblem", badge(c + n * .003, n, .0600))
    # ---------- boca de baixo, neblina e protetor
    back, wall = recess(P["open_intake"], .060); k.add("bumper_f", "black", mm(back)); k.add("bumper_f", "gloss_black", mm(wall))
    for z, u1, f in ((.681, .515, .020), (.623, .640, .034), (.562, .720, .048)): lamina(k, "bumper_f", "clad", *dentada(lambda u, z=z: z + .004 * u, .0, u1, .172, f, .0125, .019), .014, .020)
    for u in np.arange(.086, .62, .086): G("black", [(u - .004, .540), (u + .004, .540)], [(u - .004, .716 if u < .43 else .716 - .55 * (u - .43)), (u + .004, .716 if u < .43 else .716 - .55 * (u - .43))], .034, .010, 4)
    back, wall = recess(P["open_fog"], .034); both(k, "bumper_f", "gloss_black", back, wall); q = np.array([(.945, .701), (.991, .744), (1.055, .748), (1.098, .587), (1.035, .582), (.938, .663)]); c = q.mean(0)
    for g, mt, d in ((1.06, "gloss_black", .020), (.98, "chrome", .016), (.92, "lens_clear", .010)):
        p = c + (q - c) * g; z = np.linspace(p[:, 1].min() + .001, p[:, 1].max() - .001, 24); L_ = [np.array([a[0] + (b_[0] - a[0]) * (w - a[1]) / (b_[1] - a[1]) for a, b_ in zip(p, np.roll(p, -1, 0)) if (a[1] - w) * (b_[1] - w) <= 0 and a[1] != b_[1]]) for w in z]; both(k, "bumper_f", mt, strip(np.c_[[l.min() for l in L_], z], np.c_[[l.max() for l in L_], z], depth=d, thick=.006, n=24))
    [G("chrome_dark", [(.960 + .02 * i, .6340 + .045 * i), (1.082 - .006 * i, .6340 + .045 * i)], [(.960 + .02 * i, .6390 + .045 * i), (1.082 - .006 * i, .6390 + .045 * i)], .012, .005, 6) for i in range(2)]; c = front_pt(1.030, .690, -.013); n = normals(raw, c[None])[0]; both(k, "bumper_f", "light_low", disco(c, n, .0165, .006))
    for y0, y1, w in ((.115, .060, .024), (.330, .215, .024), (.520, .375, .022)): G("clad", [(y1, .398), (y1 + w, .398)], [(y0, .474), (y0 + w, .474)], -.0045, .006, 24)      # nervuras da parte de baixo
    both(k, "bumper_f", "black", xform(lathe([(0, .003), (.0085, .003), (.0100, 0)], 24, "x"), front_y(.322, .504, .0065))); p = front_y(0., .652, .016); k.add("bumper_f", "plate", rbox(p - [.004, 0, 0], (.0015, .200, .065), .001, 1)); k.add("bumper_f", "black", rbox(p + [.001, 0, 0], (.003, .206, .071), .001, 1), rbox(p + [.024, 0, 0], (.022, .15, .05), .003, 1))
    c = fora_y(1.500, 1.0565, .001); both(k, "body", "chrome", rbox(c, (.0385, .004, .0165), .0035)); both(k, "body", "light_turn", rbox(c + [0, .003, 0], (.034, .003, .0125), .003))
    # ---------- alargadores, caçamba, molduras, santantônio
    both(k, "body", "paint", H(P["flare_f"]), H(P["flare_r"])); k.add("body", "clad", mirror(cut(P["bed"], lambda x, y, z: B.tail(np.clip(z, .8, 1.3)) - B.rear_x(np.abs(y)) - B.CTAMPA - .010 - x, body)[1])); both(k, "body", "black", P["rail"]); both(k, "body", "black", P["canto"], P["vao_canto"]); k.add("body", "black", rbox((5.185, 0, .776), (.075, .655, .0025), .001)); k.add("tailgate", "black", mirror(P["rail_tampa"])); k.add("body", "gloss_black", mirror(macia(refine(P["santo"], B.santo, 6., .0012), B.santo, .0025)))
    zz = np.linspace(.46, 1.375, 60); both(k, "body", "black", sweep(np.stack([B.vao(zz), B._cz(np.clip(zz, 1.2, 1.4)) * 0 + np.interp(zz, [.46, .8, 1.1, 1.2, 1.375], [.80, .83, .82, .795, .745]), zz], -1), 1, section=np.array([(-.018, -.022), (.018, -.022), (.018, .022), (-.018, .022)]), up=(0, 1, 0)))      # fundo escuro da fresta entre cabine e caçamba
    c = B.COMB[::2]; k.add("body", "black", sweep(np.stack([c[:, 0], bis(lambda y: np.minimum(body(c[:, 0], y, c[:, 1]), np.where(B.aba(c[:, 0], c[:, 1]) < 0, B.body_aba(c[:, 0], y, c[:, 1]), 9.)), np.full(len(c), .7), np.full(len(c), 1.02)) + .0002, c[:, 1]], -1), .0016, 6, closed=True, caps=False))      # tampa do combustível, só do lado esquerdo
    for y in np.arange(-.56, .57, .08): k.add("body", "clad", rbox((4.46, y, .8535), (.62, .014, .0055), .004, 1))                   # nervuras do assoalho da caçamba
    for x in (3.90, 4.98):                                                                                                             # argolas de amarrar carga
        both(k, "body", "metal", sweep([(x, .690, .930), (x, .655, .930), (x, .655, .975), (x, .690, .975)], .0055, 8), rbox((x, .692, .952), (.030, .004, .045), .003))
    c = np.array([3.777, float(bis(lambda y: B.santo(3.777, y, 1.552), .715, .80)), 1.552]); n = normals(B.santo, c[None])[0]; t = np.cross(n, (0, 0, 1.)); t /= np.linalg.norm(t); w = np.cross(t, n)
    both(k, "body", "metal_dark", disco(c + n * .0016, n, .0400, .003)); anel_ = lambda r, g, o: sweep([c + n * o + r * (t * np.cos(q) + w * np.sin(q)) for q in np.linspace(0, 2 * np.pi, 48, endpoint=False)], g, 6, closed=True, caps=False); both(k, "body", "trim_silver", anel_(.0388, .0018, .0016), anel_(.0225, .0012, .0018), badge(c + n * .0026, n, .0155), *[sweep([c + n * .0026 + r * (t * np.cos(q) + w * np.sin(q)) for r in (.0270, .0340)], .0016, 6) for q in np.arange(16) * np.pi / 8])
    y = np.linspace(-.130, .130, 40); zt = 1.776 - .010 * (y / .13)**2; x = bis(lambda x: B.raw(x, y, zt), np.full(40, 3.60), np.full(40, 3.90)); cr = np.stack([x + .002, y, zt], -1); k.add("body", "black", sweep(cr, 1, section=np.array([(-.006, -.017), (.004, -.016), (.004, .016), (-.006, .017)])[:, ::-1], up=(1, 0, 0))); k.add("body", "light_brake", sweep((cr + [.003, 0, 0])[2:-2], 1, section=np.array([(-.004, -.010), (.005, -.009), (.005, .009), (-.004, .010)])[:, ::-1], up=(1, 0, 0)))      # terceira luz de freio, na cabine, debaixo do arco
    AC.antena(k, 3.42, (.115, .150))
    # ---------- lanternas: moldura preta, bloco de luz e ré
    bloco = lambda x, y, z: polygon(B.u_rear(x, y), z, [(.806, .882), (1.009, .890), (1.011, .914), (1.050, .916), (1.050, .954), (1.011, .956), (1.009, 1.198), (.826, 1.203), (.806, 1.180)], .006); lente, mold = cut(refine(P["lens_tail"], body, 8., .003), bloco, body); both(k, "body", "gloss_black", hem(offset(mold, .001), .020)); back, wall = recess(lente, .016, True); both(k, "body", "gloss_black", back, wall); both(k, "body", "lens_clear", hem(offset(lente, -.0006), .003)); R = lambda mat, pb, pt, d=.006, n=16, th=.005: faixa(k, "body", mat, pb, pt, d, th, n, rear_pt)
    R("lamp_dark", [(.808, .884), (1.006, .892)], [(.812, 1.200), (1.006, 1.196)], .0095, 16, .003); R("light_tail", [(.840, 1.148), (.997, 1.143)], [(.842, 1.181), (.998, 1.177)]); R("light_tail", [(.840, 1.116), (1.003, 1.109)], [(.840, 1.130), (1.004, 1.124)])
    R("light_brake", [(.836, .972), (.998, .973)], [(.836, 1.007), (1.000, 1.006)]); R("light_brake", [(.950, 1.008), (1.000, 1.007)], [(.950, 1.103), (1.003, 1.102)]); R("light_reverse", [(.822, .926), (1.044, .920)], [(.822, .955), (1.046, .949)]); R("red_part", [(.822, .888), (1.004, .891)], [(.822, .919), (1.005, .915)])
    R("lamp_dark", [(.866, 1.008), (.944, 1.008)], [(.868, 1.100), (.946, 1.098)], .0055); [R("light_turn", [(.875, 1.0150 + .0093 * i), (.937, 1.0150 + .0093 * i)], [(.875, 1.0205 + .0093 * i), (.937, 1.0205 + .0093 * i)], .003, 6) for i in range(9)]
    # ---------- tampa: puxador, câmera e emblema
    # maçaneta da tampa: moldura cromada que acompanha a chapa, puxador na cor do carro em cima e concha preta embaixo
    def chapa(y0, y1, z0, z1, off, n=17):
        Y, Z = np.meshgrid(np.linspace(y0, y1, n), np.linspace(z0, z1, n), indexing="ij"); V = np.stack([rear_y(float(u), float(w), off) for u, w in zip(Y.ravel(), Z.ravel())]); I = np.arange(n * n).reshape(n, n); q = np.r_[np.c_[I[:-1, :-1].ravel(), I[1:, :-1].ravel(), I[1:, 1:].ravel()], np.c_[I[:-1, :-1].ravel(), I[1:, 1:].ravel(), I[:-1, 1:].ravel()]]; m = autonormal(V, q, 60); return m if m.n[:, 0].mean() > 0 else reverse(m)
    q = np.linspace(0, 2 * np.pi, 97)[:-1]; e = 7.; r_ = (np.abs(np.cos(q))**e + np.abs(np.sin(q))**e)**(-1 / e); anel = np.stack([rear_y(float(.0780 * u * np.cos(t)), float(1.2590 + .0450 * u * np.sin(t)), .0050) for u, t in zip(r_, q)])
    k.add("tailgate", "chrome", sweep(anel, .0034, 8, closed=True, caps=False)); k.add("tailgate", "gloss_black", chapa(-.0755, .0755, 1.2165, 1.3015, .0042)); k.add("tailgate", "paint", chapa(-.0720, .0720, 1.2580, 1.2985, .0085)); k.add("tailgate", "black", chapa(-.0700, .0700, 1.2560, 1.2582, .0075)); c = rear_y(.052, 1.2365, .0040); k.add("tailgate", "chrome", xform(lathe([(0, .004), (.0075, .0038), (.0095, 0)], 20, "x"), c))
    n = np.array([1., 0, .08]); c = rear_y(0., 1.0870, .002); k.add("tailgate", "gloss_black", disco(c + n * .002, n, .0790, .008)); k.add("tailgate", "chrome", sweep([c + n * .0035 + np.array([0, .0765 * np.sin(q), .0765 * np.cos(q)]) for q in np.linspace(0, 2 * np.pi, 56, endpoint=False)], .0034, 8, closed=True, caps=False)); k.add("tailgate", "emblem", badge(c + n * .005, n, .0600))
    # ---------- para-choque traseiro: pontas cromadas, miolo preto rebaixado com a placa e o degrau
    ponta, miolo = cut(P["paraf"], lambda x, y, z: np.maximum(np.interp(z, [.545, .610, .700, .800], [.60, .50, .455, .415]) - np.abs(y), .560 - z), B.paraf); k.add("bumper_r", "gloss_black", mirror(ponta)); both(k, "door_f%s", "black", offset(P["tri_in"], -.016)); both(k, "body", "black", offset(cut(P["side"], lambda x, y, z: np.maximum(np.maximum(1.22 - z, x - 2.60), .55 - np.abs(y)), body)[0], -.010)); k.add("bumper_r", "clad", mirror(miolo)); k.add("bumper_r", "trim_silver", merge(sweep(tras_y(np.linspace(-.42, .42, 50), np.full(50, .592), .0005), .0045, 8)))
    for y in np.linspace(-.36, .36, 10): k.add("bumper_r", "black", rbox((5.275, y, .711), (.035, .020, .004), .002, 1))
    p = tras_y(0., .650, .0); k.add("bumper_r", "plate", rbox(p + [.006, 0, 0], (.0015, .200, .058), .001, 1)); k.add("bumper_r", "black", rbox(p + [.001, 0, 0], (.004, .206, .063), .002, 1)); [k.add("bumper_r", "light_dome", rbox(tras_y(s * .235, .660, .002), (.003, .008, .018), .001)) for s in (1, -1)]
    [both(k, "bumper_r", "black", xform(lathe([(0, .003), (.0085, .003), (.0100, 0)], 24, "x"), tras_y(y, .700, .000))) for y in (.560, .800)]; both(k, "body", "red_part", rbox((5.060, .902, .690), (.028, .004, .013), .002))
    # ---------- estribos com piso, para-barros e faixa das portas
    def estribo(x, y, z):
        F = smax(np.abs(np.abs(y) - .905) - .082, np.abs(z - .330 + .10 * (np.abs(y) - .905)) - .022, .018); return smax(F, np.abs(x - 2.450) - .925 + .5 * np.maximum(np.abs(y) - .90, 0), .03)
    both(k, "body", "black", mesh(estribo, (1.49, .80, .29), (3.41, 1.01, .38), .008)); xs = np.linspace(1.56, 3.34, 60); both(k, "body", "trim_silver", sweep(np.c_[xs, np.full(60, .978), np.full(60, .3365)], 1, section=np.array([(-.004, -.006), (.004, -.005), (.004, .005), (-.004, .006)]), up=(0, 0, 1)))
    both(k, "body", "rubber", *[rbox((x, .905, .3525), (.300, .007, .003), .002, 1) for x in (1.98, 2.90)], *[rbox((x, .905 + s * .028, .3525 - s * .0028), (.300, .007, .003), .002, 1) for x in (1.98, 2.90) for s in (1, -1)]); both(k, "body", "metal_dark", *[sweep([(x, .84, .325), (x, .66, .360), (x, .47, .430)], .017, 8) for x in (1.72, 2.45, 3.20)])
    for x, z0, z1, mt in ((1.478, .165, .470, "clad"), (4.640, .185, .560, "clad")): both(k, "body", mt, rbox((x, .845, (z0 + z1) / 2), (.0045, .118, (z1 - z0) / 2), .004, 2))
    decalque(k); lona(k)
    # ---------- contorno preto dos vidros, borracha do vidro de trás e retrovisores
    for no, (x0, x1) in (("door_f%s", (1.80, 2.60)), ("door_r%s", (2.70, 3.33))): xs = np.linspace(x0, x1, 40); zs = np.interp(xs, B.DLO[-4:, 0][::-1], B.DLO[-4:, 1][::-1]) - .004; friso(k, no, "gloss_black", side_pt(xs, zs, .002), (.0075, .0040), up=(0, 1, 0))
    AC.retrovisor(k, (1.790, 1.000, 1.345), ("gloss_black", "chrome", "gloss_black"), .112, .080, ((.030, -.205, -.078), (.010, -.070, -.058)), (-.066, -.050, -.040, .092), -.034)
    both(k, "door_f%s", "gloss_black", mesh(lambda x, y, z: np.maximum(smax(ellip(x, y, z, (1.830, .800, 1.268), (.080, .045, .030)), 1.244 - z, .008), -raw(x, y, z) - .004), (1.74, .74, 1.23), (1.93, .86, 1.31), .004))
    pz = float(roof_pt(3.30, .36)[2]); kits(k, .80, .330, .290, (1.55, 3.30), .520, (5.10, 1.372, .60), (4.10, 2.02, 3.40, pz))

def ellip(x, y, z, c, r): return (np.sqrt(((x - c[0]) / r[0])**2 + ((y - c[1]) / r[1])**2 + ((z - c[2]) / r[2])**2) - 1) * min(r)

def decalque(k):
    """Faixa preta das portas com um perfil de serra em camadas, desenho próprio; o nome vem nos letreiros da ficha."""
    from skimage.measure import find_contours
    zb, zt = (lambda x: .5150 + .012 * (x - 1.68)), (lambda x: .6420 + .012 * (x - 1.68))
    for no, x0, x1 in (("door_f%s", 1.690, 2.627), ("door_r%s", 2.668, 3.325)):
        nx, nz = int((x1 - x0) / .010), 22; X_, S_ = np.meshgrid(np.linspace(x0, x1, nx), np.linspace(0, 1, nz), indexing="ij"); Z_ = zb(X_) + (zt(X_) - zb(X_)) * S_
        if no[5] == "f": X_ = X_ - .035 * S_ * np.clip(1 - (X_ - x0) / .3, 0, 1) * 0
        p = fora_y(X_, Z_, .0012); i = np.arange(nx * nz).reshape(nx, nz); f = np.r_[np.c_[i[:-1, :-1].ravel(), i[1:, :-1].ravel(), i[1:, 1:].ravel()], np.c_[i[:-1, :-1].ravel(), i[1:, 1:].ravel(), i[:-1, 1:].ravel()]]; m = autonormal(p.reshape(-1, 3), f, 60); m = m if m.n[:, 1].mean() > 0 else reverse(m); both(k, no, "gloss_black", m)
        gx, gz = np.linspace(x0 + .006, x1 - .006, 420), np.linspace(.04, .96, 70); A, C = np.meshgrid(gx, gz, indexing="ij"); U = A * 7.; V = C * 1.5
        tri = lambda t: 2 * np.abs(t - np.floor(t + .5)); serra = tri(A * 3.1) * .9 + tri(A * 7.3 + .3) * .42 + tri(A * 1.27 + .15) * .8; F = 2.1 * C - serra * (1.15 - .75 * C)      # picos de serra em camadas
        F = F + 9 * (np.abs(A - 2.00) < .200) * (np.abs(C - .5) < .40)
        for lv in np.arange(-1.8, 2.1, .42):
            for c in find_contours(F, lv):
                if len(c) < 24: continue
                x = np.interp(c[:, 0], np.arange(420), gx); s = np.interp(c[:, 1], np.arange(70), gz); d = np.r_[0, np.cumsum(np.hypot(np.diff(x), np.diff(s) * .127))]
                if d[-1] < .05: continue
                w = np.linspace(0, d[-1], max(6, int(d[-1] / .010))); x, s = np.interp(w, d, x), np.interp(w, d, s); both(k, no, "white", sweep(fora_y(x, zb(x) + (zt(x) - zb(x)) * s, .0014), .00075, 3, caps=False))

def lamina_mola(x0, x1, z0, z1, zc, y, larg=.032, esp=.0075, n=30):
    x = np.linspace(x0, x1, n); t = (x - x0) / (x1 - x0); z = z0 * (1 - t) + z1 * t - 4 * ((z0 + z1) / 2 - zc) * t * (1 - t); return sweep(np.c_[x, np.full(n, y), z], 1, section=np.array([(-larg, -esp / 2), (larg, -esp / 2), (larg, esp / 2), (-larg, esp / 2)]), up=(0, 0, 1))

def escape(k):
    """Por baixo: troca a suspensão comum de carro pela da picape, e monta chassi, transmissão, estepe e escape."""
    for q in [q for q in k.parts if q[0].startswith("spring_r")]: del k.parts[q]
    L_ = k.parts[("body", "metal_dark")]; k.parts[("body", "metal_dark")] = [m for m in L_ if not (len(m.v) and m.v[:, 0].min() > RA - .45 and m.v[:, 0].max() < RA + .1 and np.abs(m.v[:, 1]).max() < .62)]
    for m in k.parts[("body", "black")]:                                   # o forro da roda de trás não entra na caçamba
        q = (m.v[:, 0] > 3.4) & (m.v[:, 0] < 4.8) & (np.abs(m.v[:, 1]) < .66) & (m.v[:, 2] > .832); m.v[q, 2] = .832
    # chassi de longarinas e travessas
    for s in (1, -1): k.add("body", "black", sweep(curve([(.34, s * .44, .545), (.80, s * .44, .560), (1.45, s * .43, .480), (2.40, s * .43, .455), (3.45, s * .44, .470), (3.80, s * .50, .600), (4.30, s * .50, .625), (4.85, s * .50, .600), (5.08, s * .50, .600)], 6), 1, section=np.array([(-.034, -.060), (.034, -.060), (.034, .060), (-.034, .060)]), up=(0, 0, 1)))
    k.add("body", "black", *[rbox((x, 0, z), (.035, .44, .035), .010, 1) for x, z in ((.45, .55), (1.62, .455), (2.55, .445), (3.36, .465), (3.70, .600), (4.42, .640), (5.05, .600))]); k.add("body", "clad", rbox((.95, 0, .335), (.42, .36, .010), .008), rbox((1.70, 0, .315), (.30, .28, .008), .006))
    both(k, "body", "black", rbox((2.72, .275, .400), (.42, .115, .080), .035))                                         # tanque de combustível e de Arla
    k.add("body", "cast", sweep([(1.52, 0, .520), (2.10, 0, .500), (2.34, -.02, .490)], [.150, .115, .100], 18), sweep([(2.30, .0, .480), (2.46, .0, .480)], .115, 18)); k.add("body", "metal_dark", sweep([(2.44, .02, .480), (3.20, .01, .440)], .036, 14), sweep([(3.20, .01, .440), (RA - .14, 0, RW)], .036, 14), sweep([(2.36, .13, .470), (1.06, .16, .400)], .026, 12), sweep([(3.12, .01, .444), (3.27, .008, .437)], .055, 14))
    k.add("body", "cast", rbox((FA, .12, .395), (.110, .105, .085), .040)); both(k, "body", "metal_dark", sweep([(FA, .20, .392), (FA, .72, .382)], .017, 10), sweep([(FA + .01, .70, .55), (FA + .03, .56, .665), (FA + .03, .47, .690)], .017, 8))
    # eixo rígido, molas em lâminas, amortecedores e batentes
    k.node("axle_r", (RA, 0, RW)); D = lambda x, y, z: smin(np.sqrt(((x - RA) / 1.0)**2 + y**2 + ((z - RW) / 1.0)**2) - .148, np.maximum(np.hypot(x - RA, z - RW) - .043, np.abs(y) - .735), .045); k.add("axle_r", "cast", mesh(D, (RA - .18, -.76, RW - .18), (RA + .18, .76, RW + .18), .012)); both(k, "axle_r", "metal_dark", *[rbox((RA, .575, RW + .043 + s), (.075, .040, .006), .002) for s in (0, .050)], *[sweep([(RA + a, .575 + b, RW - .055), (RA + a, .575 + b, RW + .105)], .0065, 8) for a in (.045, -.045) for b in (.036, -.036)]); both(k, "axle_r", "metal_dark", rbox((RA, .575, RW - .050), (.070, .044, .007), .002))
    for i, (a, b) in enumerate(((-.640, .700), (-.560, .600), (-.440, .460), (-.300, .310))): z0, z1 = np.interp([RA + a, RA + b], [RA - .640, RA, RA + .700], [.575, .443, .590]) - .0085 * i; both(k, "spring_r%s", "metal_dark", lamina_mola(RA + a, RA + b, z0, z1, .4470 - .0085 * i, .575))
    both(k, "spring_r%s", "metal_dark", xform(lathe([(0, .040), (.026, .040), (.026, -.040), (0, -.040)], 18), (RA - .640, .575, .578)), xform(lathe([(0, .036), (.022, .036), (.022, -.036), (0, -.036)], 18), (RA + .700, .575, .592)), rbox((RA + .715, .575, .635), (.012, .040, .055), .005)); both(k, "spring_r%s", "metal", sweep([(RA + .060, .475, RW - .02), (RA + .150, .470, .560)], .027, 14), sweep([(RA + .150, .470, .560), (RA + .215, .462, .735)], .014, 10)); both(k, "body", "rubber", xform(lathe([(0, 0), (.030, 0), (.026, -.045), (.012, -.060), (0, -.060)], 16, "z"), (RA, .520, .575)))
    # estepe deitado debaixo da caçamba
    c = np.array([4.790, -.02, .470]); k.add("body", "rubber", xform(lathe([(.215, -.098), (.260, -.118), (.345, -.112), (.372, -.080), (.376, 0), (.372, .080), (.345, .112), (.260, .118), (.215, .098)], 64, "z"), c)); k.add("body", "metal_dark", xform(lathe([(0, .02), (.10, .02), (.19, -.07), (.226, -.098), (.232, -.098), (.232, .098), (.215, .098)], 48, "z"), c), sweep([(4.79, -.02, .52), (4.79, -.02, .640)], .020, 10))
    linha_escape(k, [(1.42, -.20, .440), (1.70, -.30, .395), (2.20, -.32, .375), (2.90, -.32, .375), (3.45, -.33, .400), (3.80, -.36, .520), (4.20, -.37, .560), (4.38, -.47, .470), (4.55, -.47, .430)], ((2.55, -.30, .370), np.array((.30, .10, .065))), 5.120, .430, [(-.505, .034)], .62, (1.85, 2.10))

def lona(k):
    """Capota marítima de enrolar: lona entre as bordas da caçamba, com bainha, presilhas e o batente fixo da cabine onde o rolo descansa. As medidas da lona vão para o animations.json (nó tonneau)."""
    X0, W = 3.812, .700; fim = lambda a: B.tail(1.32) - B.rear_x(a) - .069; X1 = float(fim(np.array(0.))); chao = lambda x: B.TOPO_M + .001 + 0 * x
    nx, ny = 230, 36; s = np.linspace(0, 1, nx); v = np.linspace(-1, 1, 2 * ny + 1); v = np.sign(v) * (1 - (1 - np.abs(v))**1.35); S_, V = np.meshgrid(s, v, indexing="ij"); Y = V * W; X_ = X0 + S_ * (fim(np.abs(Y)) - X0); a = np.abs(V)
    costura = lambda q, c: .0016 * np.exp(-((q - c) / .0022)**2); alto = chao(X_) + .0040 + .0190 * (1 - a**2.4) * step01(0, .05, S_) * step01(1, .95, S_) - .0032 * np.exp(-((a - .955) / .010)**2) - sum(.0014 * np.exp(-((X_ - c) / .006)**2) for c in (4.27, 4.73)) * (a < .93)
    alto = np.where(a > .9999, chao(X_) + .0006, alto); topo = np.stack([X_, Y, alto], -1); base = np.stack([X_, Y, np.minimum(chao(X_) - .0008 + (.0190 * (1 - a**2.4) * step01(0, .05, S_) * step01(1, .95, S_)), alto - .0016)], -1); m = 2 * ny + 1; id_ = np.arange(nx * m).reshape(nx, m)
    q = lambda I: np.r_[np.c_[I[:-1, :-1].ravel(), I[1:, :-1].ravel(), I[1:, 1:].ravel()], np.c_[I[:-1, :-1].ravel(), I[1:, 1:].ravel(), I[:-1, 1:].ravel()]]; anel = np.r_[id_[:, 0], id_[-1, 1:], id_[-2::-1, -1], id_[0, -2:0:-1]]; b = np.roll(anel, -1); N = nx * m
    M = autonormal(np.r_[topo.reshape(-1, 3), base.reshape(-1, 3)], np.r_[q(id_), q(id_ + N)[:, ::-1], np.c_[anel, b + N, b][:, [0, 1, 2]], np.c_[anel, anel + N, b + N]], 50); d = np.cross(M.v[M.f[:, 1]] - M.v[M.f[:, 0]], M.v[M.f[:, 2]] - M.v[M.f[:, 0]]); vol = (M.v[M.f[:, 0]] * d).sum()
    k.node("tonneau", (X0 + .1, 0, 1.38), "body"); k.add("tonneau", "fabric", M if vol > 0 else reverse(M))
    k.add("body", "clad", rbox((X0 - .016, 0, 1.380), (.012, .690, .016), .005)); both(k, "body", "metal_dark", *[rbox((x, .6815, 1.362), (.016, .0035, .010), .002) for x in (4.05, 4.50, 4.95)])
    print("LONA", dict(node="tonneau", pivot=[X0 + .1, 1.38], x0=X0, x1=round(X1, 4), z=[[round(float(x), 3), round(float(chao(x)) - .001, 4)] for x in np.linspace(X0, X1, 9)]))
