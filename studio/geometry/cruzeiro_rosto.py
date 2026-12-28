"""Chevrolê Cruzeiro — o que é só dele por fora: asa cromada que sobe até os faróis, grade em seis lados com lâminas onduladas, neblina em "C", lanternas largas e vidros contornados de cromado.
Contornos medidos nas fotos de estudo (distância pelo contorno da carroceria, altura)."""
from apoio import *
from acessorios import *
import emblema as EMB

def emblema(k, no, fn, z0, w, h, fora=.006, s=1):
    """Emblema próprio da marca fictícia: placa preta de seis pontas, aro prateado e um C largo de cantos cortados, tudo em sólido. s = 1 na frente, -1 atrás (o C abre sempre para a direita de quem olha)."""
    C = [(w, 0), (w * .66, h), (-w * .66, h), (-w, 0), (-w * .66, -h), (w * .66, -h)]; Y_, Z_ = [q.ravel() for q in np.meshgrid(np.linspace(-w, w, 13), np.linspace(-h, h, 7))]; X_ = fn(Y_, z0 + Z_)[:, 0]
    co = np.linalg.lstsq(np.c_[np.ones(len(Y_)), Z_, Y_**2, Z_**2 * 0], X_, rcond=None)[0]; pl = lambda y, z: co[0] + co[1] * (z - z0) + co[2] * y * y; folga = float((s * (pl(Y_, z0 + Z_) - X_)).max())
    base = lambda x, y, z: s * (pl(y, z) - x) - folga - fora          # positivo para fora do carro
    a, b, e, c = h * .80, h * .66, h * .27, h * .30; LC = [(a, b), (-a + c, b), (-a, b - c), (-a, -b + c), (-a + c, -b), (a, -b), (a, -b + 2 * e), (-a + 2.3 * e, -b + 2 * e), (-a + 2.3 * e, b - 2 * e), (a, b - 2 * e)]
    pol = lambda y, z: polygon(y, z - z0, C, .002); placa_ = lambda x, y, z: (lambda t: smax(smax(t, -(t + .016), .001), pol(y, z), .0014))(base(x, y, z))
    aro = lambda x, y, z: (lambda t: smax(smax(t - .0022, -(t + .005), .001), np.abs(pol(y, z) + .0028) - .0024, .0010))(base(x, y, z))
    letra = lambda x, y, z: (lambda t: smax(smax(t - .0034, -(t + .001), .0004), polygon(s * y, z - z0, LC), .0009))(base(x, y, z))
    lo, hi = (float(X_.min()) - fora - .022, -w - .006, z0 - h - .006), (float(X_.max()) + fora + .022, w + .006, z0 + h + .006)
    for mt, g, q in (("gloss_black", placa_, .0020), ("trim_silver", aro, .0011), ("trim_silver", letra, .0011)): k.add(no, mt, refine(mesh(g, lo, hi, q), g, lmin=.0007))

def faixa(pb, pt, fn=front_pt, depth=0., thick=.012, n=80):
    """Como strip, mas cada ponto de uma linha tem o seu par na outra (as quinas casam) e o relevo pode variar: depth é número ou lista, um valor por ponto."""
    pb, pt = np.asarray(pb, float), np.asarray(pt, float); m = (pb + pt) / 2; d = np.r_[0, np.cumsum(np.hypot(*np.diff(m, axis=0).T))]; t = np.unique(np.r_[np.linspace(0, d[-1], n), d]); n = len(t); g = lambda p: np.c_[np.interp(t, d, p[:, 0]), np.interp(t, d, p[:, 1])]; e = np.interp(t, d, np.broadcast_to(depth, d.shape))[:, None]
    A, Z = g(pb), g(pt); q = np.array([0, 0, .06, .5, .94, 1, 1])[:, None]; dd = np.array([thick, .0016, 0, -.0008, 0, .0016, thick]); G = A[:, None] * (1 - q) + Z[:, None] * q; v = fn(G[..., 0], G[..., 1], -(e + dd)); ids = lambda i, j: i * 7 + j
    f = [w for i in range(n - 1) for j in range(6) for w in ([ids(i, j), ids(i + 1, j), ids(i + 1, j + 1)], [ids(i, j), ids(i + 1, j + 1), ids(i, j + 1)])]
    for i in (0, n - 1): f += [[ids(i, 0), ids(i, j), ids(i, j + 1)][::1 if i == 0 else -1] for j in range(1, 6)]
    m = autonormal(v.reshape(-1, 3), np.array(f), 50); c = v[n // 2, 3]; o = normals(raw, c[None])[0]; return m if (m.n @ o).mean() > 0 else reverse(m)

def alisa(k, no, mat):
    """Refaz as normais da chapa depois que ela foi afinada: sem isso os pontos novos ficam com normal diferente dos vizinhos e a dobra fica granulada."""
    L_ = k.parts.get((no, mat), [])
    for i, m in enumerate(L_):
        a = np.c_[m.v[:, 0], np.abs(m.v[:, 1]), m.v[:, 2]]; s = np.where(m.v[:, 1] < 0, -1, 1)[:, None] * [0, 1, 0] + [1, 0, 1]; na = normals(body, a); on = (np.abs(body(*a.T)) < .0006) & ((na * m.n * s).sum(1) > .90); q = macia(Mesh(a[on], np.zeros((1, 3), int), na[on]), body); n = m.n.copy(); n[on] = q.n * s[on]; L_[i] = Mesh(m.v, m.f, n)

def afina(k, no, mat):
    """Divide a malha nos vincos da chapa, só na face de fora (a dobra da borda fica como está): com poucos pontos no vinco o reflexo saía picotado."""
    L_ = k.parts.get((no, mat), [])
    for i, m in enumerate(L_):
        a = np.c_[m.v[:, 0], np.abs(m.v[:, 1]), m.v[:, 2]]; s = np.where(m.v[:, 1] < 0, -1, 1)[:, None] * [0, 1, 0] + [1, 0, 1]; on = (np.abs(body(*a.T)) < .0006) & ((normals(body, a) * m.n * s).sum(1) > .90); fora = on[m.f].all(1)
        cara, resto = Mesh(m.v, m.f[fora], m.n), Mesh(m.v, m.f[~fora], m.n); cara = refine(clean(cara), lambda x, y, z: body(x, np.abs(y), z), 7., .0022, 3); L_[i] = merge(cara, clean(resto))

def espelho(k, c):
    """Retrovisor do Cruzeiro: gota deitada, alta por dentro e fina na ponta de fora, metade de baixo preta e pé largo saindo da porta."""
    c = np.array(c, float); Q = curve([(-.098, .000), (-.086, .040), (-.050, .064), (.000, .064), (.052, .046), (.092, .016), (.108, -.012), (.098, -.040), (.066, -.058), (.010, -.066), (-.050, -.068), (-.086, -.052), (-.098, .000)], 6)[:-1]; xr = c[0] + .052; A = .066
    sec = lambda y, z: polygon(y - c[1], z - c[2], Q)
    def concha(x, y, z):
        q = np.maximum(sec(y, z) / A + 1, 0); f = smax(((np.abs(np.minimum(x - c[0] - .02, 0) / .112)**2.2 + q**2.2)**(1 / 2.2) - 1) * A, x - xr, .007); return smax(f, -np.maximum(sec(y, z) + .0085, xr - .010 - x), .002)
    pa, pb_ = np.array([c[0] - .012, c[1] - .020, c[2] - .050]), np.array([c[0] + .004, c[1] - .120, c[2] - .082]); dp_ = pb_ - pa
    def pe(x, y, z):      # um braço só, chato e inclinado, que nasce dentro da casca e entra na porta
        t = np.clip(((x - pa[0]) * dp_[0] + (y - pa[1]) * dp_[1] + (z - pa[2]) * dp_[2]) / (dp_ @ dp_), 0, 1); return (np.sqrt(((x - pa[0] - t * dp_[0]) / 2.0)**2 + (y - pa[1] - t * dp_[1])**2 + (z - pa[2] - t * dp_[2])**2) - (.0185 + .006 * t)) * .8
    lo_, hi_ = c + (-.13, -.15, -.15), c + (.09, .13, .09); m = mesh(concha, lo_, hi_, .0030); linha_ = lambda x, y, z: z - c[2] + .016 - .06 * (y - c[1])
    aro, m = cut(m, lambda x, y, z: xr - .011 - x, concha); lo, up = split(m, linha_, concha, .0016); both(k, "mirror_%s", "paint", up); both(k, "mirror_%s", "gloss_black", lo, aro, mesh(lambda x, y, z: smax(pe(x, y, z), -raw(x, y, z) - .010, .002), lo_, hi_, .0040))
    t = np.linspace(0, 2 * np.pi, 96, endpoint=False); a, b = np.zeros(96), np.full(96, .20)
    for _ in range(40): md = (a + b) / 2; ins = sec(c[1] + md * np.cos(t), c[2] + md * np.sin(t)) < -.0088; a, b = np.where(ins, md, a), np.where(ins, b, md)
    rr = np.linspace(0, 1, 7)[1:]; V = np.array([[xr - .0065, c[1], c[2]]] + [[xr - .0065 - .0015 * q * q, c[1] + q * l * np.cos(u), c[2] + q * l * np.sin(u)] for q in rr for l, u in zip(a, t)])
    f = [[0, 1 + i, 1 + (i + 1) % 96] for i in range(96)] + [w for r_ in range(5) for i in range(96) for w in ([1 + r_ * 96 + i, 1 + (r_ + 1) * 96 + i, 1 + (r_ + 1) * 96 + (i + 1) % 96], [1 + r_ * 96 + i, 1 + (r_ + 1) * 96 + (i + 1) % 96, 1 + r_ * 96 + (i + 1) % 96])]
    N = np.c_[np.ones(len(V)), .022 * (V[:, 1:] - c[1:]) / .1]; N /= np.linalg.norm(N, axis=1)[:, None]; both(k, "mirror_%s", "mirror", Mesh(V, np.array(f), N))
    y = np.linspace(c[1] + .026, c[1] + .100, 24); z = c[2] - .0165 + .06 * (y - c[1]); x = bis(lambda x: concha(x, y, z), np.full(24, c[0] - .16), np.full(24, c[0] + .035)); both(k, "mirror_%s", "light_turn", sweep(np.c_[x, y, z], .0030, 8))

def disco(k, no, p, n, pecas, seg=40):
    """Peças torneadas viradas para a direção n, nos dois lados do carro."""
    n = np.asarray(n, float); n = n / np.linalg.norm(n); t = np.cross([0, 0, 1.], n); t /= np.linalg.norm(t); R_ = np.stack([n, t, np.cross(n, t)], 1)
    for mt, perf in pecas:
        m = lathe(perf, seg, "x"); m = Mesh(m.v @ R_.T + p, m.f, m.n @ R_.T); both(k, no, mt, m if (m.n @ n).mean() > 0 or mt == "gloss_black" else reverse(m))

def rosto(k, P):
    mm = lambda m: mirror(m, False); sy = lambda p: [(-y_, z_) for y_, z_ in p[::-1] if y_ > 0] + list(p); yf = lambda p: [(float(front_pt(u, z)[1]), z) for u, z in p]; ar = np.linspace(0, 2 * np.pi, 11)[:-1]
    FU = lambda no, mat, pb, pt, **q: both(k, no, mat, strip(pb, pt, **q)); FY = lambda mat, pb, pt, **q: k.add("bumper_f", mat, strip(sy(pb), sy(pt), fn=front_y, **q)); RU = lambda no, mat, pb, pt, d=.010, n=24, **q: both(k, no, mat, strip(pb, pt, fn=rear_pt, depth=d, n=n, **q))
    fio = lambda no, mat, p, off, sec, fn=front_pt, n=8: both(k, no, mat, sweep(fn(*np.array(curve(p, n) if n else p).T, off), 1, section=np.c_[sec[0] * np.cos(ar), sec[1] * np.sin(ar)], up=(0, 0, 1)))
    # ---------- faróis: friso cromado no alto, caixa do farol alto por dentro, projetor no meio, luz diurna embaixo e pisca na ponta
    back, wall = recess(P["lens_head"], .046); both(k, "body", "lamp_dark", back, wall); both(k, "body", "lens_clear", hem(P["lens_head"], .005))
    FU("body", "trim_silver", [(0.6251, 0.7635), (0.7234, 0.7723), (0.8368, 0.7791), (1.0424, 0.7919), (1.1712, 0.8119), (1.2823, 0.8312), (1.4471, 0.8633)], [(0.6358, 0.7675), (0.7270, 0.7778), (0.8405, 0.7861), (1.0381, 0.8019), (1.1782, 0.8251), (1.3066, 0.8468), (1.4590, 0.8693)], depth=.010, thick=.014, n=70)
    FU("body", "chrome", [(0.5356, 0.7003), (0.6024, 0.7051), (0.6924, 0.7153), (0.7450, 0.7311), (0.7990, 0.7608)], [(0.5410, 0.7082), (0.6164, 0.7596), (0.7054, 0.7674), (0.7673, 0.7713), (0.8085, 0.7732)], depth=.030, thick=.012, n=40)
    FU("body", "light_high", [(0.5822, 0.7106), (0.6390, 0.7154), (0.6908, 0.7222), (0.7332, 0.7371)], [(0.6070, 0.7482), (0.6582, 0.7571), (0.7152, 0.7629), (0.7586, 0.7668)], depth=.026, thick=.008, n=30)
    for t in np.linspace(.06, .94, 11): a_ = np.interp(t, [0, .35, .7, 1], [.585, .640, .690, .730]), np.interp(t, [0, .35, .7, 1], [.712, .717, .724, .739]); b_ = np.interp(t, [0, .35, .7, 1], [.606, .655, .710, .752]), np.interp(t, [0, .35, .7, 1], [.750, .759, .765, .769]); FU("body", "chrome_dark", [(a_[0] - .0011, a_[1]), (a_[0] + .0011, a_[1])], [(b_[0] - .0011, b_[1]), (b_[0] + .0011, b_[1])], depth=.0245, thick=.004, n=3)
    FU("body", "trim_silver", [(0.5191, 0.6954), (0.7054, 0.7073), (0.7546, 0.7216), (0.8126, 0.7523), (0.8475, 0.7741)], [(0.5192, 0.7003), (0.7025, 0.7133), (0.7490, 0.7292), (0.8050, 0.7588), (0.8356, 0.7771)], depth=.013, thick=.018, n=44)
    FU("body", "gloss_black", [(0.7775, 0.7111), (0.8487, 0.6965), (0.9770, 0.6973), (1.0697, 0.7087), (1.1375, 0.7364)], [(0.8680, 0.7746), (0.9321, 0.7810), (1.0349, 0.7874), (1.1069, 0.7973), (1.1669, 0.8063)], depth=.041, thick=.004, n=40)
    p = front_pt(.988, .7600, -.034); n_ = np.array([-1., .22, .03]); disco(k, "body", p, n_, (("chrome", [(.0400, -.012), (.0415, .004), (.0385, .0065), (.0350, .004), (.0345, -.010)]), ("gloss_black", [(.0345, -.012), (.0345, .001), (.0315, .003), (.0305, -.012)]), ("lamp_dark", [(0, .0080), (.012, .0070), (.022, .0035), (.0305, -.005)]), ("light_low", [(0, .0100), (.008, .0094), (.0135, .0074)]), ("chrome_dark", [(.0140, .0078), (.0165, .0072), (.0180, .0058)])))
    FU("body", "light_drl", [(0.7647, 0.7017), (0.7963, 0.6947), (0.8464, 0.6856), (0.9754, 0.6859), (1.0739, 0.6962), (1.1508, 0.7240), (1.1946, 0.7673), (1.2604, 0.8054)], [(0.7589, 0.7087), (0.7906, 0.7056), (0.8497, 0.6946), (0.9758, 0.6948), (1.0634, 0.7056), (1.1352, 0.7320), (1.1795, 0.7773), (1.2495, 0.8140)], depth=.012, thick=.012, n=80)
    FU("body", "chrome", [(1.1620, 0.7275), (1.1927, 0.7374), (1.2193, 0.7673), (1.2757, 0.8055)], [(1.1840, 0.7574), (1.2010, 0.7733), (1.2259, 0.7963), (1.2669, 0.8135)], depth=.024, thick=.010, n=24)
    tb, tt_ = [(1.2177, 0.7404), (1.2583, 0.7455), (1.3117, 0.7676), (1.3695, 0.8057)], [(1.2422, 0.7715), (1.2762, 0.7995), (1.3114, 0.8117), (1.3745, 0.8208)]; meio_ = [(a_ + (c_ - a_) * .24, b_ + (d_ - b_) * .24) for (a_, b_), (c_, d_) in zip(tb, tt_)]
    FU("body", "light_turn", tb, meio_, depth=.0205, thick=.010, n=24); FU("body", "trim_silver", meio_, tt_, depth=.0220, thick=.010, n=24)
    for t in np.linspace(.05, .95, 13): a_, b_ = [np.array([np.interp(t, [0, .35, .7, 1], [p_[i][q] for i in range(4)]) for q in (0, 1)]) for p_ in (meio_, tt_)]; FU("body", "chrome_dark", [(a_[0] - .0008, a_[1]), (a_[0] + .0008, a_[1])], [(b_[0] - .0008, b_[1]), (b_[0] + .0008, b_[1])], depth=.0208, thick=.003, n=3)
    # ---------- boca: fenda de cima com treliça, asa cromada, moldura fina de seis lados e quatro lâminas onduladas
    back, wall = recess(P["open_face"], .052); k.add("bumper_f", "black", mm(back)); k.add("bumper_f", "gloss_black", mm(wall))
    for z0, z1, s1 in ((.722, .742, .50), (.695, .722, .45)): FY("gloss_black", yf([(.10, z0 - .003), (.30, z0 + .004), (s1, z1 - .003)]), yf([(.10, z0 + .003), (.30, z0 + .010), (s1 + .004, z1 + .004)]), depth=.016, thick=.016, n=70)
    for i, u in enumerate(np.linspace(.12, .47, 6)): FU("bumper_f", "gloss_black", [(u + .030, .683 + .06 * max(u - .3, 0)), (u + .037, .683 + .06 * max(u - .3, 0))], [(u - .008, .750), (u - .001, .750)], depth=.019, thick=.014, n=4)
    ab = [(0.1338, 0.6392), (0.3433, 0.6492), (0.4044, 0.6556), (0.4456, 0.6558), (0.4863, 0.6889), (0.5330, 0.7209), (0.5953, 0.7594), (0.6151, 0.7829)]; at = [(0.1193, 0.6757), (0.3535, 0.6971), (0.4123, 0.7054), (0.4465, 0.7138), (0.4866, 0.7294), (0.5277, 0.7513), (0.5824, 0.7729), (0.6036, 0.7889)]
    Yc = lambda no, mat, pb, pt, dep, **q: k.add(no, mat, faixa(sy(pb), sy(pt), fn=front_y, depth=np.r_[dep[:0:-1], dep], **q)); Yc("bumper_f", "trim_silver", [(0, .6370)] + yf(ab), [(0, .6740)] + yf(at), np.array([-.017, -.015, -.010, -.008, -.006, -.005, -.0045, -.004, -.003]), thick=.034, n=170)
    hx = [(0.4324, 0.6472), (0.5209, 0.6175), (0.5950, 0.5926), (0.6109, 0.5758), (0.6059, 0.5620), (0.5896, 0.5340), (0.5394, 0.4716), (0.4861, 0.4207), (0.4324, 0.3926), (0.3450, 0.3755), (0.1698, 0.3596)]; fx = [(0.4453, 0.6583), (0.5287, 0.6258), (0.6015, 0.6025), (0.6243, 0.5823), (0.6201, 0.5615), (0.5990, 0.5290), (0.5471, 0.4638), (0.4959, 0.4134), (0.4385, 0.3814), (0.3453, 0.3637), (0.1698, 0.3476)]
    both(k, "bumper_f", "trim_silver", faixa(hx, fx, depth=-.0035, thick=.030, n=120)); FY("trim_silver", [(0, .3580)] + yf([(0.1730, 0.3599)]), [(0, .3460)] + yf([(0.1730, 0.3478)]), depth=-.0035, thick=.030, n=24)
    LAM = ([(0, .5785), (0.1814, 0.5772), (0.2576, 0.5853), (0.3230, 0.6127), (0.4366, 0.6248)], [(0, .5215), (0.1982, 0.5195), (0.2394, 0.5236), (0.3070, 0.5609), (0.4124, 0.5730), (0.5877, 0.5850)], [(0, .4635), (0.1979, 0.4619), (0.2333, 0.4698), (0.2915, 0.5007), (0.4154, 0.5125), (0.5825, 0.5335)], [(0, .3980), (0.1846, 0.4047), (0.2540, 0.4419), (0.3798, 0.4548), (0.5334, 0.4726)])
    for l in LAM:
        c = [l[0]] + yf(l[1:]); lo = [(a, b - .0038) for a, b in c]; hi = [(a, b + .0036) for a, b in c]; FY("trim_silver", lo, hi, depth=.0045, thick=.010, n=110); FY("gloss_black", [(a, b - .0085) for a, b in c], [(a, b + .0045) for a, b in c], depth=.012, thick=.034, n=110)
    zi = [lambda u: .640 + 0 * u] + [lambda u, l=l: np.interp(u, *np.array(l).T) for l in LAM] + [lambda u: np.interp(u, [.1689, .3427, .4296, .4832], [.3560, .3720, .3890, .4170])]
    for a, b in zip(zi[:-1], zi[1:]):                                       # treliça escura entre as lâminas: cada vareta nasce numa lâmina e termina na outra
        for u in np.arange(.070, .64, .074):
            p_ = np.array([(u, float(a(u))), (u - .052, float(b(u - .052)))]);
            if u > .10 and (polygon(*p_.T, B.HEXA) < .002).all(): FU("bumper_f", "black", [(p_[0, 0] - .004, p_[0, 1]), (p_[1, 0] - .004, p_[1, 1])], [(p_[0, 0] + .004, p_[0, 1]), (p_[1, 0] + .004, p_[1, 1])], depth=.020, thick=.022, n=8)
    EMB.poe(k, "bumper_f", "chevrolet", front_y(0., .6550, .0230), (-1., 0, .05), .0800, .024); k.add("bumper_f", "black", rbox(front_y(0., .515, .030), (.026, .110, .040), .004, 1))      # suporte da placa
    # ---------- neblina: nicho preto, aletas de lado, moldura cromada em "C" e farol redondo
    back, wall = recess(P["open_intake"], .048); k.add("bumper_f", "black", mm(back)); k.add("bumper_f", "clad", mm(wall))
    FU("bumper_f", "trim_silver", [(1.1021, 0.5493), (0.9964, 0.5263), (0.9110, 0.5043), (0.8269, 0.4585), (0.7860, 0.4184), (0.7743, 0.4024), (0.7936, 0.3833), (0.8489, 0.3672), (0.9813, 0.3662), (1.1903, 0.3688)], [(1.1035, 0.5604), (0.9982, 0.5383), (0.8901, 0.5123), (0.8043, 0.4864), (0.7216, 0.4235), (0.6826, 0.3864), (0.7243, 0.3628), (0.8064, 0.3499), (0.9791, 0.3517), (1.1991, 0.3583)], depth=-.0035, thick=.030, n=130)
    for z_, u0, u1 in ((.4660, 1.000, 1.110), (.4150, 1.000, 1.120)): FU("bumper_f", "gloss_black", [(u0, z_ - .010), (u1, z_ - .006)], [(u0, z_ - .003), (u1, z_ + .006)], depth=.016, thick=.022, n=20)
    p = front_pt(.938, .4390, -.020); n_ = normals(raw, p[None])[0] * [1, .6, .2]
    disco(k, "bumper_f", p, n_, (("clad", [(.060, -.034), (.0605, .012), (.0570, .0165), (.0535, .0150), (.0520, -.030)]), ("chrome_dark", [(.0520, .004), (.0440, -.012), (.0300, -.024), (.0200, -.028)]), ("gloss_black", [(0, -.030), (.026, -.030)]), ("light_low", [(0, -.0170), (.010, -.0185), (.0165, -.0235)]), ("lens_clear", [(0, .0060), (.026, .0045), (.0525, .0010)])))
    FU("bumper_f", "clad", [(1.128, .3735), (1.196, .3735)], [(1.066, .5400), (1.108, .5420)], depth=np.float64(.004), thick=.030, n=20)
    p = front_pt(1.045, .5080, -.012); disco(k, "bumper_f", p, normals(raw, p[None])[0], (("black", [(0, .004), (.008, .0035), (.0095, 0)]),), 20)
    for y_, z_, no, fn in ((.309, .612, "bumper_r", rear_y), (.985, .650, "bumper_r", rear_pt)): p = fn(y_, z_, .0); disco(k, no, p, normals(raw, p[None])[0], (("paint", [(0, .0015), (.0085, .0015), (.0100, -.0010)]),), 20)
    # ---------- lanternas partidas na divisa da tampa: guia de luz em "Y" por fora e em "L" na tampa, faixa branca embaixo
    CLR = [(0.4785, 0.9262), (0.8390, 0.9265), (0.9073, 0.9009), (0.9521, 0.8877), (0.5137, 0.8876)]; t_in, t_out = split(P["lens_tail"], lambda x, y, z: B.gate(x, y, z), body, .0036)
    for nd, m in (("tailgate", t_in), ("body", t_out)):
        if not len(m.f): continue
        clr, red = cut(m, lambda x, y, z: polygon(B.u_rear(x, y), z, CLR, .003), body); back, wall = recess(red, .034, True); both(k, nd, "red_part", back); both(k, nd, "lamp_dark", wall); back, wall = recess(clr, .034, True) if len(clr.f) else (None, None); both(k, nd, "lamp_dark", *[q for q in (back, wall) if q is not None]) if back is not None else None; both(k, nd, "lens_red", hem(red, .004))
        if len(clr.f): both(k, nd, "lens_clear", hem(clr, .004))
    LI = lambda no, mat, c, w, d=.010, n=30: RU(no, mat, [(t_, z_ - w) for t_, z_ in c], [(t_, z_ + w) for t_, z_ in c], d, n)
    RU("body", "light_tail", [(0.7401, 0.9354), (0.8465, 0.9365), (0.8944, 0.9310), (0.9628, 0.9167), (0.9968, 0.8969)], [(0.7377, 0.9494), (0.8360, 0.9520), (0.8861, 0.9540), (0.9484, 0.9479), (1.0415, 0.9245)], .010, 40); RU("body", "light_tail", [(0.8980, 0.9460), (0.9329, 0.9539), (0.9433, 0.9700), (0.9467, 0.9880)], [(0.8756, 0.9541), (0.9088, 0.9640), (0.9235, 0.9780), (0.9287, 0.9920)], .0095, 24)
    RU("tailgate", "light_tail", [(0.4702, 0.9338), (0.5656, 0.9363), (0.6317, 0.9379), (0.6701, 0.9478), (0.6896, 0.9739), (0.6905, 1.0059)], [(0.4578, 0.9478), (0.5651, 0.9508), (0.6155, 0.9549), (0.6420, 0.9658), (0.6589, 0.9838), (0.6586, 1.0120)], .010, 50)
    RU("body", "light_brake", [(0.7502, 0.9679), (0.8253, 0.9700), (0.8792, 0.9760), (0.8986, 0.9930)], [(0.7605, 1.0100), (0.8234, 1.0170), (0.8390, 1.0162), (0.8937, 1.0030)], .024, 24); RU("tailgate", "light_brake", [(0.4865, 0.9627), (0.5643, 0.9658), (0.6142, 0.9729)], [(0.5231, 0.9828), (0.5787, 0.9939), (0.6330, 1.0039)], .024, 24)
    for z_ in (1.0265,): LI("tailgate", "light_tail", [(0.5543, 1.0059), (0.6256, 1.0199), (0.6828, 1.0264)], .0022, .008, 24); LI("body", "light_tail", [(0.7277, 1.0284), (0.7834, 1.0292), (0.9428, 1.0203)], .0022, .008, 24)
    RU("body", "light_turn", [(0.7349, 0.8939), (0.7965, 0.8940), (0.8881, 0.8940)], [(0.7500, 0.9224), (0.7982, 0.9224), (0.8421, 0.9225)], .020, 16); RU("tailgate", "light_reverse", [(0.5296, 0.8937), (0.6159, 0.8937)], [(0.5080, 0.9223), (0.6090, 0.9223)], .020, 16); RU("tailgate", "chrome", [(0.6198, 0.8937), (0.6637, 0.8938)], [(0.6130, 0.9223), (0.6710, 0.9224)], .022, 8)
    # ---------- para-choque traseiro: refletores na quina recuada
    rb = [(0.6354, 0.5757), (0.7078, 0.5746), (0.8172, 0.5716), (0.9046, 0.5691), (0.9718, 0.5671)]; rt = [(0.6004, 0.5937), (0.7093, 0.6057), (0.8193, 0.6102), (0.9120, 0.5948), (0.9852, 0.5705)]; dp = lambda p: .017 * step01(1.05, .62, np.array(p)[:, 0])
    for mt, e_ in (("red_part", -.0035),): both(k, "bumper_r", mt, faixa(rb, rt, fn=rear_pt, depth=dp(rb) + e_, thick=.012 if mt == "red_part" else .0015, n=40))
    # ---------- tampa: régua cromada com câmera e luzes de placa, emblema por cima
    k.add("tailgate", "trim_silver", strip(sy([(0, .9690), (0.2501, 0.9722), (0.3302, 0.9743), (0.3721, 0.9807)]), sy([(0, .9955), (0.2500, 0.9983), (0.3350, 0.9963), (0.3741, 0.9867)]), fn=rear_y, depth=-.0075, thick=.030, n=90))
    for s in (1, -1): k.add("tailgate", "light_dome", rbox(rear_y(s * .100, .9645, -.004), (.006, .024, .003), .0015))
    k.add("tailgate", "black", rbox(rear_y(.175, .9605, -.002), (.010, .014, .009), .003)); k.add("tailgate", "gloss_black", xform(lathe([(0, .004), (.005, .003), (.007, 0)], 20, "x"), rear_y(.175, .9590, .007)))
    EMB.poe(k, "tailgate", "chevrolet", rear_y(0., 1.0360, .0060), (1., 0, .02), .0640, .014)
    # ---------- contorno cromado dos vidros: acompanha cada porta e fecha nas pontas, na carroceria
    # o contorno sai do próprio recorte dos vidros, deslocado 7 mm para fora: a moldura não tem como desencontrar do vidro
    tip_f, tip_t = B.DLO_F[:len(B.DLO_F)], B.DLO_T; xs = np.linspace(tip_f[-1, 0] + .012, 3.56, 90); O_ = np.r_[tip_f[1:-1], np.c_[xs, B.dlo_top(xs)], tip_t[2:-1][::-1], np.c_[np.linspace(3.545, 1.41, 70), B.belt_z(np.linspace(3.545, 1.41, 70))]]
    t = np.r_[0, np.cumsum(np.hypot(*np.diff(np.r_[O_, O_[:1]], axis=0).T))]; q = np.linspace(0, t[-1], 1500, endpoint=False); O_ = np.c_[np.interp(q, t, np.r_[O_[:, 0], O_[0, 0]]), np.interp(q, t, np.r_[O_[:, 1], O_[0, 1]])]
    for _ in range(60): O_ = .5 * O_ + .25 * np.roll(O_, 1, 0) + .25 * np.roll(O_, -1, 0)
    T_ = np.roll(O_, -1, 0) - np.roll(O_, 1, 0); T_ /= np.linalg.norm(T_, axis=1, keepdims=True); N_ = np.c_[-T_[:, 1], T_[:, 0]]; N_ = N_ if ((O_ - O_.mean(0)) * N_).sum() > 0 else -N_; O_ = O_ + N_ * .0070
    k0 = int(np.argmin(np.abs(O_[:, 0] - 2.0) + 9 * (O_[:, 1] > 1.2))); O_ = np.roll(O_, -k0, 0); xb = B.bcut(O_[:, 1]); xr = np.interp(O_[:, 1], *np.array(sorted([(z, x) for x, z in B.RD if x > 3.40])).T)
    zona = np.select([O_[:, 0] < 1.404, O_[:, 0] < xb, O_[:, 0] < xr], [0, 1, 2], 3); br = np.r_[0, np.where(np.diff(zona))[0] + 1, len(zona)]
    for a, b in zip(br[:-1], br[1:]):
        c = O_[a:b]
        if len(c) < 9: continue
        c = np.r_[[c[0] + (c[1] - c[0]) * .35], c[1:-1], [c[-1] + (c[-2] - c[-1]) * .35]]; friso(k, ("body", "door_f%s", "door_r%s", "body")[zona[a]], "chrome", side_pt(c[:, 0], c[:, 1], .0010), (.0062, .0036), up=(0, 1, 0))
    both(k, "body", "gloss_black", offset(P["trim_tri"], -.0015), offset(P["trim_cego"], -.0015))
    for no in ("door_fl", "door_fr"):                                      # o vidro da ponta é fixo, separado por uma coluna fina
        L_ = k.parts.get((no, "gloss_black"), []); fx_ = [m for m in L_ if len(m.v) and m.v[:, 0].max() < B.TRI + .004 and m.v[:, 2].min() > .90 and m.v[:, 0].min() > 1.36]; k.parts[(no, "gloss_black")] = [m for m in L_ if not any(m is q for q in fx_)]; k.add(no, "glass_side", *[offset(m, -.004) for m in fx_])
    zt_ = float(B.dlo_top(B.TRI)); both(k, "door_f%s", "gloss_black", strip([(B.TRI - .011, .985), (B.TRI - .011, zt_ + .004)], [(B.TRI + .011, .985), (B.TRI + .011, zt_ + .012)], fn=side_pt, depth=-.0005, thick=.016, n=20))
    for d, (hx_, hz_) in B.HANDLE.items(): x = np.linspace(hx_ - .080, hx_ + .080, 20); q = (x - hx_) / .088; both(k, f"door_{d}%s", "chrome", sweep(side_pt(x, np.full(20, hz_ + .001), .0135 + .012 * (1 - q**4)), 1 - .3 * q**6, section=np.array([(.0035 * np.cos(a), .0090 * np.sin(a)) for a in ar]), up=(0, 0, 1)))
    xs = np.linspace(1.965, 3.420, 60); friso(k, "body", "black", roof_pt(xs, np.interp(xs, *np.array(B.ROOF[2:-1]).T), -.0005), (.0042, .0030), up=(0, 0, 1))
    k.add("body", "black", flip_y(sweep(anel(side_pt, 3.800, .905, .078, .072, .050, .0002), .0016, 6, closed=True, caps=False)))      # tampa do combustível, no lado direito
    espelho(k, (1.590, .905, 1.034))
    # calha preta por baixo da base do para-brisa: sem ela sobra uma fresta por onde o motorista vê o lado de fora
    yy = np.linspace(-.745, .745, 80); xx = B.base_x(yy); so = lambda dx: np.c_[xx + dx, yy, bis(lambda z: raw(xx + dx, yy, z), np.full(80, .80), np.full(80, 1.25)) - .0028]; F = np.stack([so(-.022), so(-.008), so(.004), so(.014), so(.026), np.c_[xx + .030, yy, np.full(80, .940)]], 1); w = F.shape[1]
    q = np.array([v for i in range(79) for j in range(w - 1) for v in ([i * w + j, i * w + j + 1, i * w + j + w + 1], [i * w + j, i * w + j + w + 1, i * w + j + w])]); q = autonormal(F.reshape(-1, 3), q, 60); k.add("body", "black", q, reverse(q))
    # antena: base baixa preta e haste inclinada para trás
    x0 = 3.235; z0 = float(roof_pt(x0, 0.)[2]); bar = lambda x, y, z: smax(((np.abs((x - x0) / .085)**2.4 + np.abs(y / .031)**2.4)**(1 / 2.4) - np.sqrt(np.clip(1 - np.clip((z - z0 + .010) / .046, 0, 1)**2, 0, 1))) * .031, z - z0 - .036, .004)
    k.add("body", "black", mesh(lambda x, y, z: smax(bar(x, y, z), -raw(x, y, z) - .006, .002), (x0 - .10, -.045, z0 - .05), (x0 + .10, .045, z0 + .06), .0030)); b_ = np.array([x0 + .052, 0, z0 + .016]); k.add("body", "rubber", sweep([b_, b_ + [.02, 0, .034], b_ + [.115, 0, .190]], [.0050, .0036, .0026], 10))
    placas(k, .8750, .5150, (-.016, .058)); kits(k, .74, .205, .262, (1.46, 3.10), .330, (4.480, 1.1080, .50), (4.450, 1.392, 4.390, 1.113)); [afina(k, q, "paint") for q in ("tailgate", "bumper_r", "bumper_f")]; alisa(k, "tailgate", "paint"); alisa(k, "bumper_r", "paint")

def escape(k):
    linha_escape(k, [(1.30, .05, .290), (1.50, .04, .235), (1.80, .04, .205), (2.70, .04, .205), (3.10, .02, .240), (3.50, -.10, .300), (3.95, -.30, .315)], ((4.22, -.34, .372), np.array((.120, .25, .062))), 4.470, .345, [(-.520, .027)], .50)
