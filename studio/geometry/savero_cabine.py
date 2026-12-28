"""Painel das Saveiros: aba do quadro de ponteiros, friso metálico de ponta a ponta, difusores com moldura prateada, coluna central em escudo com a tela
(na Trendline, tampa no lugar do rádio), três botões de ar, câmbio manual com coifa, freio de mão de alavanca e três pedais."""
import comandos as _cm
from cabine_comum import *
from cruzeiro_cabine import tabela, quadro, teclado, ponteado, coluna_a
import savero_body as B_
T = B_.TREND
_a = _cm._arc
_cm.SIMB.update(mudo=[([(-.40, .12), (-.22, .12), (-.22, -.12), (-.40, -.12)], 0), ([(-.22, .12), (.0, .32), (.0, -.32), (-.22, -.12)], 0), [(.12, .14), (.38, -.14)], [(.12, -.14), (.38, .14)]],
    farol=[_a((-.02, 0), .26, 90, -90, 10) + [(-.02, .26)], [(-.14, .18), (-.42, .18)], [(-.14, 0), (-.42, 0)], [(-.14, -.18), (-.42, -.18)]], porta=[[(-.30, -.34), (-.30, .06), (-.10, .34), (.30, .34), (.30, -.34), (-.30, -.34)], [(-.30, .04), (.30, .04)]],
    marchas=[[(-.36, .34), (-.36, -.34)], [(-.12, .34), (-.12, -.34)], [(.12, .34), (.12, -.34)], [(.36, .0), (.36, -.34)], [(-.36, 0), (.36, 0)], [(.36, .34), (.36, 0)]])
INCL = np.radians(12); C0 = np.array([1.606, 0, .806]); EN, EV = np.array([np.cos(INCL), 0, np.sin(INCL)]), np.array([np.sin(INCL), 0, -np.cos(INCL)])
def pl(y, v, h=0.):
    y, v, h = np.broadcast_arrays(*[np.asarray(q, float) for q in (y, v, h)]); return C0 + v[..., None] * EV + h[..., None] * EN + y[..., None] * np.array([0, 1., 0])

def volante(sport):
    """Três raios e base reta: almofada em escudo com friso prateado em V e raio de baixo vazado; a Trendline fica sem o friso."""
    k = {}; R = .185; t = np.linspace(0, 2 * np.pi, 145)[:-1]; y, z = R * np.sin(t), R * np.cos(t); z = np.where(z < -.128, -.128 - .040 * np.tanh((-.128 - z) / .040), z); path = np.c_[np.zeros(144), y, z]; pega = np.exp(-((np.abs(t - np.pi) - np.radians(112)) / .30)**2) + np.exp(-((np.abs(t - np.pi) - np.radians(68)) / .20)**2) * .5
    sec = np.array([(np.cos(a), np.sin(a) * 1.10) for a in np.linspace(0, 2 * np.pi, 19)[:-1]]); k["dash_soft"] = sweep(path, .0158 + .0022 * pega, 18, section=sec, closed=True, caps=False, up=(1, 0, 0))
    k["black"] = merge(*[sweep(path[[i - 1, i]] + (path[[i]] - path[[i - 1]]) * [[.25], [-.25]], (.0158 + .0022 * pega[i]) + .0004, 18, section=sec, up=(1, 0, 0)) for i in (14, 130, 71)])
    PD = redonda([(-.001, .0545), (.036, .0530), (.066, .0455), (.082, .0300), (.0835, .0120), (.075, -.0160), (.0580, -.0560), (.0440, -.0760), (.0260, -.0825), (-.001, -.0835)]); pad = lambda x, y, z: smax(polygon(y, z, PD, .006), np.abs(x + .012 + 1.5 * y * y + .9 * (z + .02)**2) - .036, .015)
    braco = lambda x, y, z: smax(polygon(np.abs(y), z, [(.050, .034), (.100, .033), (.178, .026), (.180, -.010), (.150, -.018), (.100, -.026), (.050, -.050)], .004), np.abs(x + .024 - .10 * np.maximum(np.abs(y) - .10, 0)) - .011, .006)
    def perna(x, y, z): a = np.abs(y); f = polygon(a, z, [(-.001, -.060), (.060, -.056), (.054, -.090), (.0485, -.176), (-.001, -.176)], .003); f = smax(f, -polygon(a, z, [(-.05, -.092), (.0330, -.092), (.0290, -.136), (.0240, -.1405), (-.05, -.1405)], .004), .004); return smax(f, np.abs(x + .022) - .010, .005)
    k["dash_hard"] = mesh(pad, (-.075, -.10, -.11), (.035, .10, .075), .0026); br = mesh(braco, (-.05, -.20, -.075), (.012, .20, .05), .0028); k["gloss_black" if not T else "black2"] = merge(br, mesh(perna, (-.05, -.075, -.19), (.004, .075, -.03), .0026))
    if T: k["black"] = merge(k["black"], k.pop("black2"))
    sup = lambda yy, zz: bis(lambda x: np.minimum(np.minimum(pad(x, yy, zz), braco(x, yy, zz)), perna(x, yy, zz)), np.full(len(yy), -.030), np.full(len(yy), .035)); X0 = -.0112
    if not T:
        o = curve([(.0845, .0300), (.0865, .0110), (.0775, -.0170), (.0605, -.0570), (.0455, -.0785), (.0265, -.0855), (0, -.0866), (-.0265, -.0855), (-.0455, -.0785), (-.0605, -.0570), (-.0775, -.0170), (-.0865, .0110), (-.0845, .0300)], 6)
        k["trim_silver"] = sweep(np.c_[np.full(len(o), X0 + .0040), o * 1.030], np.interp(np.arange(len(o)), [0, 8, len(o) - 9, len(o) - 1], [.0012, .0036, .0036, .0012]), 8)
    comandos(k, [(.0905, .0275), (.120, .0265), (.150, .0225), (.1560, .0170), (.1540, -.0040), (.1450, -.0085), (.1150, -.0130), (.0850, -.0165)], x=-.0128)          # teclas nos raios: de série na Extreme, do pacote da central na Trendline
    from golfe19_rosto import badge; xb = float(sup(np.zeros(1), np.full(1, .004))[0]); k["emblem"] = badge(np.array([xb + .0026, 0, .004]), np.array([1., 0, 0]), .0235); L_ = xform(lathe([(1e-4, .0), (.0270, .0), (.0285, -.0020), (.0285, -.012)][::-1], 6, "x"), (xb + .0012, 0, .004)); k["gloss_black"] = merge(*([k["gloss_black"]] if "gloss_black" in k else []), L_)          # emblema próprio: hexágono com o W em relevo
    if not T: u = np.radians(np.linspace(196, 330, 90)); k["stitch_light"] = merge(*[ponteado(np.c_[np.full(90, -.0165), s * (R - .0045) * np.sin(u), np.maximum((R - .0045) * np.cos(u), -.158)], .0008, .0065) for s in (1, -1)])
    if sport: k["red_part"] = sweep(path[[142, 143, 0, 1, 2]], .0158 * 1.1 + .0006, 18, up=(1, 0, 0))
    return k

def pedais3(k):
    """Embreagem, freio e acelerador suspensos. Extreme: chapa de alumínio com garras de borracha; Trendline: borracha nervurada."""
    A, C = X(1.345) - 1.345, Z(.42) - .42; ez = np.array([1., 0, .55]); ez /= np.linalg.norm(ez); ex = np.array([0, -1., 0]); ey = np.array([-ez[2], 0, ez[0]])
    for nm, yy, P, x0, z0 in (("pedal_gas", .258, [(-.021, .066), (.021, .066), (.024, -.060), (-.018, -.066)], 1.350, .398), ("pedal_brake", .362, [(-.031, .036), (.031, .036), (.025, -.034), (-.025, -.034)], 1.362, .432), ("pedal_clutch", .470, [(-.031, .036), (.031, .036), (.025, -.034), (-.025, -.034)], 1.362, .432)):
        x0 += A; z0 += C; o = np.array([x0, yy, z0]); k.node(nm, (x0 - .06, yy, .64 + C)); b = np.abs(np.array(P)).max(0) + .004; ct = contorno(lambda p, q: polygon(p, q, P, .008), (-b[0], b[0], -b[1], b[1]), h=.0008, n=72)
        k.add(nm, "rubber" if T else "pedal", plano(tecla(ct, .004, .0015, .004), o, ex, ey, ez)); n = 5 if nm == "pedal_gas" else 3
        for v in np.linspace(-b[1] * .66, b[1] * .66, n):
            for u in ((0,) if T else (-.0115, .0115)): k.add(nm, "rubber", plano(rbox((0, 0, 0), (.0185 if T and n == 3 else .0125 if T else .0075, .0026, .0022), .0018, 2), o + ey * v + ex * u + ez * .0045, ex, ey, ez))
        k.add(nm, "metal_dark", sweep(curve([(x0 - .060, yy, .64 + C), (x0 - .045, yy, .55 + C), (x0 - .020, yy, z0 + .035), (x0 - .006, yy, z0)], 6), .0065, 10), xform(lathe([(.0, .018), (.011, .018), (.011, -.018), (.0, -.018)], 16, "y"), (x0 - .060, yy, .64 + C)))
    k.add("console", "rubber" if T else "pedal", oriented_box(np.array([1.33 + A, .580, .41 + C]), np.array([1., 0, .7]), (0, 0, 1), (.004, .030, .085), .003)); k.add("console", "metal_dark", rbox((1.285 + A, .365, .66 + C), (.030, .165, .022), .008))

PINO = (1.872, 0., .455)          # centro em que a alavanca gira, abaixo da coifa
def cambio(k, ztop):
    """Alavanca das cinco marchas. O pomo segue as fotos: tampa redonda preta inclinada para o motorista com o desenho R 1 3 5 / 2 4, aro cromado,
    corpo que afina para baixo e colarinho; a coifa é uma peça só, presa na moldura, que o jogo dobra junto com a alavanca (nó shifter_boot)."""
    sx, sy, sp = PINO; k.node("shifter", PINO); L_ = lambda p, n=48: lathe(p, n, "z"); INC = 9.; TP = 17.
    pos = lambda m: xform(xform(m, rot=("y", INC)), (sx, sy, sp))          # a haste já nasce deitada para trás
    H0, H1 = .134, .206          # do colarinho ao centro da tampa, medidos ao longo da haste
    corpo = lambda x, y, z: smax(np.hypot(x, y) - np.interp(z, [H0, H0 + .012, H0 + .028, H0 + .046, H0 + .060, H1 + .02], [.0150, .0158, .0182, .0212, .0226, .0228]), np.maximum(H0 - z, z - (H1 - .0035) + x * np.tan(np.radians(TP - INC))), .0035)
    m = mesh(corpo, (-.03, -.03, H0 - .006), (.03, .03, H1 + .014), .0014); k.add("shifter", "dash_soft" if T else "leather", pos(m))
    tampa = lambda q: pos(xform(xform(q, rot=("y", TP - INC)), (0, 0, H1 - .0035)))          # plano da tampa, virado para o motorista
    k.add("shifter", "chrome" if not T else "dash_accent", tampa(L_([(.0226, -.0040), (.0236, -.0022), (.0237, .0004), (.0228, .0024), (.0208, .0030), (.0203, .0020)], 72))); k.add("shifter", "gloss_black", tampa(L_([(.0206, .0012), (.0198, .0032), (.0150, .0046), (.0080, .0054), (1e-4, .0057)][::-1], 72)))
    dom = lambda x, y: .0064 - .0031 * (np.hypot(x, y) / .0198)**2.2; grava = lambda q: tampa(Mesh(np.c_[q.v[:, :2], dom(q.v[:, 0], q.v[:, 1]) + q.v[:, 2]], q.f, q.n)); g = lambda q: plano(q, (0, 0, 0), (0, -1, 0), (-1, 0, 0), (0, 0, 1))
    c0, c1, c2, c3, dv = -.0093, -.0031, .0031, .0093, .0042; tr = [[(c0, dv), (c0, 0), (c3, 0), (c3, dv)], [(c1, dv), (c1, -dv)], [(c2, dv), (c2, -dv)]]
    fino = lambda p: np.concatenate([np.linspace(a_, b_, 7)[:-1] for a_, b_ in zip(np.array(p[:-1], float), np.array(p[1:], float))] + [np.array(p[-1:], float)])
    k.add("shifter", "icon", *[grava(g(_cm.fita(fino(p), .00072))) for p in tr], *[grava(g(xform(numero(n, .0042), (u, v, .0002)))) for n, u, v in (("R", c0, .0083), ("1", c1, .0083), ("3", c2, .0083), ("5", c3, .0083), ("2", c1, -.0083), ("4", c2, -.0083))])
    k.add("shifter", "chrome" if not T else "key", pos(L_([(.0152, H0 - .0035), (.0166, H0 - .0025), (.0166, H0 + .0015), (.0154, H0 + .0025)]))); k.add("shifter", "dash_hard", pos(L_([(.0128, H0 - .030), (.0140, H0 - .012), (.0146, H0)])), pos(L_([(.0060, .0), (.0060, H0 - .02)], 16)))
    # ---------- moldura: aro preto encaixado no console e filete em U por fora
    a_, b_ = .058, .0560; cx = 1.868; t = np.linspace(0, 2 * np.pi, 97)[:-1]; sup = lambda a, b, n=4.2: np.c_[cx + a * np.sign(np.cos(t)) * np.abs(np.cos(t))**(2 / n), b * np.sign(np.sin(t)) * np.abs(np.sin(t))**(2 / n)]
    q = sup(a_ + .019, b_ + .0095); k.add("console", "gloss_black" if not T else "dash_accent", sweep(np.c_[q, ztop(q[:, 0]) + .0010], 1, section=np.array([(-.0100, -.006), (.0085, -.006), (.0085, .0012), (.0055, .0034), (-.0070, .0034), (-.0100, .0012)]), closed=True, caps=False, up=(0, 0, 1)))
    U = curve([(1.768, .0755), (1.850, .0760), (1.920, .0735), (1.948, .0620), (1.960, .0300), (1.962, 0), (1.960, -.0300), (1.948, -.0620), (1.920, -.0735), (1.850, -.0760), (1.768, -.0755)], 6); k.add("console", "dash_accent" if T else "trim_silver", sweep(np.c_[U, ztop(U[:, 0]) + .0018 - .0030 * step01(1.80, 1.768, U[:, 0])], np.interp(U[:, 0], [1.768, 1.82], [.25, 1.]), section=np.array([(-.0032, -.004), (.0032, -.004), (.0024, .0026), (-.0024, .0026)]), up=(0, 0, 1)))
    # ---------- coifa: do quadro ao colarinho, com quina em cada canto, faces que afundam e dobras que morrem nas pontas
    nt, ns = 144, 44; th = np.linspace(0, 2 * np.pi, nt + 1)[:-1]; s = np.linspace(0, 1, ns); cimo = pos(Mesh(np.array([[0, 0, H0 - .008]]), np.zeros((0, 3), int), np.array([[0, 0, 1.]]))).v[0]; V = []; z0 = float(ztop(cx)) + .001; n = 4.2
    for u in s:
        rol = np.clip(u / .16, 0, 1); w = np.clip((u - .16) / .84, 0, 1); ss = w * w * (3 - 2 * w); e = n + (2 - n) * ss
        k_ = 1.0 - .11 * np.sin(rol * np.pi / 2)**2 if u < .16 else np.nan          # bainha estofada junto da moldura
        esc = k_ if u < .16 else .89 * (1 - w)**1.35 + .0
        ra, rb = a_ * esc + .0168 * (ss if u >= .16 else 0) , b_ * esc + .0168 * (ss if u >= .16 else 0)
        xy = np.c_[ra * np.sign(np.cos(th)) * np.abs(np.cos(th))**(2 / e), rb * np.sign(np.sin(th)) * np.abs(np.sin(th))**(2 / e)]
        env = np.sin(np.pi * w)**1.1; dob = env * (.0062 * np.cos(4 * th + np.pi) + .0034 * np.abs(np.sin(4.0 * th + .6 + 1.2 * w)) - .0042 * np.exp(-((((th - .9 - .5 * w) + np.pi) % (2 * np.pi) - np.pi) / .16)**2) - .0046 * np.exp(-((((th - 2.6 + .4 * w) + np.pi) % (2 * np.pi) - np.pi) / .20)**2) - .0040 * np.exp(-((((th - 4.4 - .3 * w) + np.pi) % (2 * np.pi) - np.pi) / .15)**2) - .0038 * np.exp(-((((th - 5.6 + .5 * w) + np.pi) % (2 * np.pi) - np.pi) / .18)**2))
        r = np.linalg.norm(xy, axis=1, keepdims=True); xy = xy * (1 + dob[:, None] / np.maximum(r, .01)); alt = .0105 * np.sin(rol * np.pi * .72) if u < .16 else np.interp(w, [0, .25, .55, .82, 1], [.0105 * np.sin(np.pi * .72), .0165, .0345, .0585, float(cimo[2] - z0)]); c_ = np.array([cx + (cimo[0] - cx) * ss * (u >= .16), 0.]); V.append(np.c_[c_ + xy, np.full(nt, z0 + alt + (0 if u < .16 else 1) * env * .0022 * np.cos(4 * th))])
    P_ = np.stack(V); f = _grid2(ns, nt); m = autonormal(P_.reshape(-1, 3), f, 62); m = m if (m.n[:, :2] * (m.v[:, :2] - [cx, 0])).sum() > 0 else reverse(m); mb = "leather"; k.node("shifter_boot", (cx, 0, z0)); k.add("shifter_boot", mb if not T else "dash_soft", m)
    if not T:
        fora = lambda i, j: P_[i, j] + np.array([0, 0, .0006]); k.add("shifter_boot", "stitch_light", ponteado(np.array([P_[5, j % nt] + [0, 0, .0009] for j in range(nt + 1)]), .0006, .0055)); j = 0; k.add("shifter_boot", "stitch_light", *[ponteado(P_[7:-3, jj] + [.0007, 0, .0005], .0006, .0055) for jj in (2, nt - 2)])
    import json, os, pathlib
    (pathlib.Path(__file__).parents[1] / "workspace" / os.environ.get("STUDIO_OBRA", ".") / "boot.json").write_text(json.dumps(dict(node="shifter_boot", pivot=[cx, 0.0, round(z0, 4)], z0=round(z0, 4), z1=round(float(cimo[2]), 4), eixo=list(PINO))))          # o jogo dobra a coifa por aqui
    k.add("shifter_boot", "black", xform(lathe([(.0172, -.004), (.0182, -.001), (.0182, .004), (.0170, .007)], 40, "z"), (cimo[0], 0, cimo[2] - .002)))

def _grid2(a, b):
    i, j = np.meshgrid(np.arange(a - 1), np.arange(b), indexing="ij"); i, j = i.ravel(), j.ravel(); q = (j + 1) % b; return np.r_[np.c_[i * b + j, i * b + q, (i + 1) * b + q], np.c_[i * b + j, (i + 1) * b + q, (i + 1) * b + j]]
_NUM = {"R": [[(0, 0), (0, 1), (.36, 1), (.54, .86), (.54, .62), (.36, .48), (0, .48)], [(.28, .48), (.56, 0)]], "1": [[(.08, .78), (.30, 1), (.30, 0)]], "2": [[(.02, .80), (.14, .97), (.36, 1), (.52, .86), (.52, .66), (.02, 0), (.56, 0)]], "3": [[(.04, 1), (.52, 1), (.26, .60), (.46, .52), (.54, .30), (.44, .06), (.22, 0), (.02, .10)]], "4": [[(.40, 0), (.40, 1), (.0, .28), (.58, .28)]], "5": [[(.50, 1), (.10, 1), (.05, .56), (.32, .62), (.52, .44), (.52, .18), (.34, 0), (.12, 0), (.0, .12)]]}
def numero(c, h):
    """Algarismo de traço cheio, centrado na origem."""
    P = [np.array(q, float) for q in _NUM[c]]; a = np.concatenate(P); m = (a.max(0) + a.min(0)) / 2; return merge(*[_cm.fita((q - m) * h, h * .17) for q in P])

def painel(k):
    W = .748; wrap = lambda y: .085 * (np.abs(y) / .74)**2.3; d_ = lambda y: np.abs(y - DY); AY = np.abs
    def liso(p, n=3):
        p = np.asarray(p, float)
        for _ in range(n): q = np.roll(p, -1, 0); p = np.stack([p * .75 + q * .25, p * .25 + q * .75], 1).reshape(-1, 2)
        return p
    PROF = tabela(liso([(1.06, .905), (1.14, .934), (1.28, .955), (1.43, .955), (1.525, .940), (1.562, .918), (1.578, .880), (1.580, .820), (1.574, .772), (1.558, .762), (1.546, .700), (1.525, .630), (1.500, .575), (1.44, .552), (1.06, .552)]), .010, 1.0, 1.80, .50, 1.07)
    ABA = tabela(liso([(1.26, .87), (1.34, .958), (1.43, .994), (1.525, 1.009), (1.592, 1.006), (1.606, .995), (1.600, .955), (1.594, .86), (1.586, .785), (1.26, .775)]), .010, 1.0, 1.80, .50, 1.17)
    BOCA = [(-.2, .800), (.112, .800), (.146, .811), (.163, .838), (.163, .878), (.148, .917), (.118, .945), (.074, .963), (.037, .969), (-.2, .970)]; TQ = 15.; xq = lambda z: 1.530 - (z - .885) * np.tan(np.radians(TQ))
    ESC = [(-.2, .0), (.168, .0), (.163, .024), (.146, .062), (.124, .150), (.116, .206), (.106, .217), (-.2, .217)]; EC = tabela(liso(ESC, 2), .006, 0, .80, -.15, .50); BC = tabela(liso(BOCA, 2), .010, 0, .80, .50, 1.09); boca = lambda y, z: BC(d_(y), z)
    VC = np.array([(.150, .918), (.156, .910), (.150, .854), (.142, .848), (-.196, .848), (-.206, .856), (-.200, .870), (-.166, .912), (-.154, .918)]); VD = np.array([(-.500, .908), (-.508, .912), (-.672, .894), (-.682, .886), (-.698, .846), (-.690, .841), (-.546, .846), (-.536, .852)]); VE = np.array([(.588, .914), (.596, .919), (.676, .902), (.688, .892), (.700, .848), (.692, .842), (.600, .846), (.592, .852)])
    f_ = [tabela(p, .003, -.80, .80, .50, 1.09) for p in (VC, VD, VE)]; vents = lambda y, z: np.minimum(np.minimum(f_[0](y, z), f_[1](y, z)), f_[2](y, z))
    zf = lambda y: .797 - .010 * step01(.30, .72, AY(y)); mf = lambda y: .0150 - .0050 * step01(.55, .74, AY(y)); friso = lambda y, z: np.maximum(smax(AY(z - zf(y)) - mf(y), np.where(y > 0, .600 - y, .218 + y), .007), AY(y) - .735)      # < 0 na faixa metálica
    LUVA = lambda y, z: np.maximum(AY(y + .440) - .232 + .10 * (z - .66), AY(z - .660) - .082)
    def escudo(x, z): return (x - C0[0]) * EV[0] + (z - C0[2]) * EV[2], (x - C0[0]) * EN[0] + (z - C0[2]) * EN[2]
    def dash(x, y, z):
        X_ = x + wrap(y); F = PROF(X_, z); F = smax(F, AY(y) - W, .025); D = d_(y); F = smin(F, smax(D - .194, ABA(X_, np.minimum(z + .070 * (D / .19)**2.6, 1.15)), .030), .035); F = smin(F, smax(D - .140, polygon(X_, z, [(1.45, .59), (1.585, .640), (1.598, .745), (1.49, .785)]), .03), .03)
        v, h = escudo(x, z); F = smin(F, smax(smax(h + .012, AY(y) - .178 + .28 * np.maximum(v, 0), .012), smax(-.010 - v, v - .205, .02), .012), .012)
        g = friso(y, z); F = F - .0022 * step01(.001, -.0015, g) * (X_ > 1.5) + .0035 * np.exp(-(g / .0022)**2) * (X_ > 1.5); F = F + .0022 * np.exp(-((z - .934 + .10 * np.maximum(AY(y) - .3, 0)) / .004)**2) * (X_ > 1.48) * (D > .22)
        F = smax(F, -smax(boca(y, z), xq(z) - x, .004), .006); F = smax(F, -smax(vents(y, z), 1.520 - X_, .004), .003); return F + .0055 * np.exp(-(LUVA(y, z) / .0040)**2) * (X_ > 1.44)
    m = refine(mesh(dash, (1.02, -.780, .530), (1.66, .780, 1.035), .0042), dash, 13., .0012)
    def coluna_(x, y, z): v, h = escudo(x, z); a = AY(y); E = smax(EC(a, v), np.maximum(h, -.060 - h), .005); E = smax(E, -smax(np.maximum(a - .109, AY(v - .082) - .0655), -.0035 - h, .002), .002); return smax(E, -smax(polygon(a, v, [(-.2, .1545), (.1085, .1545), (.1035, .2085), (-.2, .2085)], .006), -.0035 - h, .002), .002)
    _, m = cut(m, lambda x, y, z: (lambda v, h: np.maximum(EC(AY(y), v) - .0012, -.055 - h))(*escudo(x, z)), dash); glo = mirror(mesh(coluna_, (1.50, 0, .560), (1.70, .185, .830), .0030, half=True))
    fundo, m = cut(m, lambda x, y, z: np.minimum(np.maximum(boca(y, z) + .002, x + wrap(y) - 1.590), np.maximum(vents(y, z) + .001, PROF(x + wrap(y), z) + .0040)), dash); fr, m = cut(m, lambda x, y, z: np.maximum(friso(y, z), 1.5 - x - wrap(y)), dash); cima, baixo = cut(m, lambda x, y, z: .790 - z, dash)
    for mt, q in (("dash_accent", glo), ("black", fundo), ("trim_silver", fr), ("dash_soft", cima), ("dash_hard", baixo)): k.add("dash", mt, q)
    cheio_ = lambda y, z: np.full(np.broadcast(y, z).shape, 1.20); face = lambda y, z, off=0.: bis(lambda x: dash(x, y, z), cheio_(y, z), cheio_(y, z) + .52) + off; alto = lambda x, y, off=0.: bis(lambda z: dash(x, y, z), np.full(np.broadcast(x, y).shape, .86), np.full(np.broadcast(x, y).shape, 1.05)) + off; pele = lambda y, z, off=0.: bis(lambda x: PROF(x + wrap(y), z), cheio_(y, z), cheio_(y, z) + .52) + off
    def assenta(m, y, z, h=0.):
        p = np.array([float(face(np.array(y), np.array(z))), y, z]); n = normals(dash, p[None])[0]; e1 = np.array([0, -1., 0]); e1 -= n * (e1 @ n); e1 /= np.linalg.norm(e1); e2 = np.array([0, 0, 1.]); e2 -= n * (e2 @ n) + e1 * (e2 @ e1); e2 /= np.linalg.norm(e2); return plano(m, p + n * h, e1, e2, n)
    # ---------- difusores: moldura prateada, aletas, divisória e tecla
    for V, f, cs in ((VC, f_[0], (.075, -.095)), (VD, f_[1], (-.612,)), (VE, f_[2], (.645,))):
        q = np.r_[V, V[:1]]; q = np.concatenate([np.linspace(a, b, max(2, int(np.linalg.norm(b - a) / .012)), endpoint=False) for a, b in zip(q[:-1], q[1:])]); quadro(k, np.c_[pele(q[:, 0], q[:, 1], .0008), q], .0030, "trim_silver" if not T else "dash_accent")
        g = np.linspace(-.72, .72, 1200)
        for zz in np.linspace(.858, .904, 5):
            u = g[f(g, np.full(1200, zz)) < -.002]
            if len(u) < 3: continue
            u = np.linspace(u[0], u[-1], 16); k.add("dash", "dash_hard", sweep(np.c_[1.562 - wrap(u), u, np.full(16, zz)], 1, section=np.array([(-.0013, -.012), (.0013, -.012), (.0013, .012), (-.0013, .012)])[:, ::-1], up=(0, 0, 1)))
        for y in cs: k.add("dash", "key", rbox((1.576 - wrap(y), y, .881), (.006, .017, .0042), .002, 2)); (None if T else k.add("dash", "chrome", rbox((1.5822 - wrap(y), y, .881), (.0008, .0135, .0012), .0006, 1)))
    k.add("dash", "dash_accent" if T else "trim_silver", sweep(np.array([(1.578, .010, .917), (1.579, -.010, .849)]), 1, section=np.array([(-.004, -.0022), (.004, -.0022), (.004, .0022), (-.004, .0022)]), up=(1, 0, 0)))
    teclado(k, "dash", (float(face(np.array(-.02), np.array(.832))) + .0004, -.022, .8310), (0, -1, 0), (0, 0, 1), (1, 0, 0), [(-.150, .0100), (.158, .0100), (.166, -.0085), (-.150, -.0085)], [dict(tipo="grade", faixa=[0, 1], teclas=[["trava", "vidro", "alerta:vermelho", "faixa", "porta"]])], "dash_accent")
    # ---------- saída do para-brisa e grelhas do alto
    yy = np.linspace(-.55, .55, 90); xx = 1.150 - .55 * wrap(yy); k.add("dash", "black", sweep(np.c_[xx, yy, alto(xx, yy, .0006)], 1, section=np.array([(-.013, -.002), (.013, -.002), (.012, .0014), (-.012, .0014)]), up=(0, 0, 1))); [k.add("dash", "dash_hard", rbox((float(xx[i]), float(yy[i]), float(alto(xx[i:i + 1], yy[i:i + 1])[0]) + .0018), (.011, .0012, .0012), .0006, 1)) for i in range(3, 88, 4)]
    # ---------- quadro de instrumentos
    t = np.radians(TQ); nq, uq = np.array([np.cos(t), 0, np.sin(t)]), np.array([-np.sin(t), 0, np.cos(t)]); cq = np.array([xq(.885), DY, .885]) + nq * .0030; k.add("dash", "black", plano(tecla(contorno(lambda p, q: polygon(np.abs(p), .885 + q * np.cos(t), BOCA, .012) - .0035, (-.19, .19, -.10, .10), h=.001, n=160), .0, .0008), cq - nq * .001, (0, -1, 0), uq, nq)); k.node("screen_cluster", cq + nq * .0004, size=[.326, .163], tilt=TQ)
    na = lambda y_, u, h=0.: cq + np.asarray(y_)[..., None] * np.array([0, 1., 0]) + np.asarray(u)[..., None] * uq + h * nq; a = np.radians(np.linspace(0, 360, 121))[:-1]
    for s in (1, -1): k.add("dash", "chrome" if not T else "trim_silver", sweep(na(s * .0930 + .0590 * np.cos(a), -.011 + .0590 * np.sin(a), .0040), .0017, 8, closed=True, caps=False)); k.add("dash", "black", sweep(na(s * .0930 + .0620 * np.cos(a), -.011 + .0620 * np.sin(a), .0024), .0032, 6, closed=True, caps=False))
    # ---------- coluna central: tela, botões de ar
    ex, ey = np.array([0, -1., 0]), -EV
    k.add("dash", "gloss_black", oriented_box(pl(0, .0820, .0004), EN, (0, 0, 1), (.0040, .1080, .0645), .0035)); k.node("screen_center", pl(0, .0820, .0047), size=[.202, .1136], tilt=float(np.degrees(INCL)))
    G = np.array([(-.1060, .1570), (.1060, .1570), (.1010, .2060), (-.1010, .2060)]); q = np.r_[G, G[:1]]; q = np.concatenate([np.linspace(a_, b_, 14)[1:-1] for a_, b_ in zip(q[:-1], q[1:])]); quadro(k, pl(q[:, 0], q[:, 1], .0008), .0024, "dash_accent" if T else "trim_silver"); fp = tecla(contorno(lambda p, q_: polygon(np.abs(p), -q_, [(-.2, -.0225), (.1040, -.0225), (.0995, .0225), (-.2, .0225)], .004), (-.11, .11, -.03, .03), h=.001, n=120), .0008, .0006, .002); k.add("dash", "black", plano(fp, pl(0, .1815, -.0030), ex, ey, EN))
    for y, ang, marcas in ((.0660, 40, 9), (0, 60, 7), (-.0660, 90, 6)):
        g = lambda m: plano(m, pl(y, .1810, -.0022), ex, ey, EN); r = .0195; k.add("dash", "dash_accent", g(lathe([(r * 1.10, .0008), (r * 1.10, .0040), (r, .0055), (r * .96, .0050), (r * .94, .0030), (1e-4, .0030)][::-1], 44, "z"))); th = np.radians(ang); bar = rbox((0, 0, .0095), (r * .90, .0046, .0075), .003); k.add("dash", "key", g(xform(bar, rot=("z", ang)))); k.add("dash", "chrome", g(xform(rbox((0, 0, .0172), (r * .80, .0026, .0008), .0006, 2), rot=("z", ang))))
        for w in np.radians(np.linspace(-130, 130, marcas)): c = np.array([np.sin(w), np.cos(w)]) * r * 1.22; k.add("dash", "icon", g(xform(rbox((0, 0, .0036), (.0011, .0011, .0003), .0002, 1), (c[0], c[1], 0))))
    # ---------- lado do motorista: comando dos faróis, porta-objetos; porta-luvas do outro lado
    L_ = lambda p: lathe(p, 40, "z"); yl, zl = .612, .690; k.add("dash", "black", assenta(L_([(1e-4, .0035), (.0310, .0035), (.0330, .0015), (.0335, -.004)]), yl, zl)); k.add("dash", "key", assenta(xform(rbox((0, 0, .0110), (.0052, .0225, .0095), .004), rot=("z", 12)), yl, zl)); k.add("dash", "chrome", assenta(xform(rbox((0, 0, .0207), (.0028, .0195, .0007), .0006, 2), rot=("z", 12)), yl, zl)); [k.add("dash", "icon", assenta(xform(simbolo(n_, .0055), (u_, v_, 0)), yl, zl, .0038)) for n_, u_, v_ in (("O", -.012, .024), ("farol", .0245, .008), ("dist", .021, .020))]
    pl_ = lambda a, b, h, r: tecla(contorno(lambda p, q: smax(np.abs(p) - a, np.abs(q) - b, r), (-a - .002, a + .002, -b - .002, b + .002), h=.0008, n=96), h, .0012); k.add("dash", "black", assenta(pl_(.052, .0140, .0008, .004), -.445, .715)); k.add("dash", "dash_accent", assenta(xform(pl_(.048, .0080, .0052, .003), (0, .0030, 0)), -.445, .715)); k.add("dash", "black", assenta(pl_(.070, .0150, .0010, .005), .600, .625))
    # ---------- console baixo
    ztop = lambda x: np.interp(x, [1.50, 1.62, 1.680, 1.745, 1.775, 1.96, 2.02, 2.08, 2.45], [.545, .540, .520, .512, .508, .497, .478, .465, .460]); meia = lambda x: np.interp(x, [1.50, 1.62, 1.78, 2.00, 2.45], [.106, .108, .100, .092, .086]); COPOS = ((1.690, .040, .034), (1.690, -.042, .034)); XB = 2.44
    def cons(x, y, z):
        a = AY(y); F = smax(smax(a - meia(x) + .10 * np.maximum(ztop(x) - .10 - z, 0), z - ztop(x), .012), smax(1.44 - x, x - XB, .03), .02); F = smax(F, .16 - z, .02); w = smax(smax(np.abs(a - meia(x) + .0110) - .0110, z - ztop(x) - .066 * step01(1.90, 1.60, x), .007), np.maximum(1.46 - x, x - 1.96), .006); F = smin(F, w, .006)
        for xx, yy, r in COPOS: F = smax(F, -np.maximum(np.hypot(x - xx, y - yy) - r, .455 - z), .004)
        F = smax(F, -box(x, y, z, (2.375, 0, .47), (.045, .055, .035), .012), .005); return smax(F, -box(x, y, z, (2.155, 0, .49), (.085, .020, .055), .012), .005)
    k.add("console", "dash_hard", refine(mesh(cons, (1.42, -.14, .14), (2.47, .14, .63), .0042), cons, 13., .0012)); teclado(k, "console", (1.560, 0, .5750), (0, -1, 0), (-.35, 0, .937), (.937, 0, .35), [(-.056, .013), (.056, .013), (.056, -.013), (-.056, -.013)], [dict(tipo="grade", faixa=[0, 1], teclas=[["tomada", "som"] if not T else ["tomada"]])], "black"); k.add("console", "dash_hard", rbox((1.535, 0, .5725), (.022, .088, .024), .006))
    for xx, yy, r in COPOS: k.add("console", "dash_accent", xform(lathe([(r, 0), (r + .0014, .0020), (r + .0040, .0003)], 48, "z"), (xx, yy, float(ztop(xx)) + .0002))); k.add("console", "rubber", xform(lathe([(1e-4, .0), (r - .002, .0)], 40, "z"), (xx, yy, .4565)))
    cambio(k, ztop)
    # ---------- freio de mão
    hx, hy, hz = 2.225, 0., .478; k.node("handbrake", (hx, hy, hz)); pt = curve([(hx, hy, hz), (hx - .055, hy, hz + .014), (hx - .125, hy, hz + .036), (hx - .205, hy, hz + .058)], 8); k.add("handbrake", "dash_hard", sweep(pt[4:], np.interp(np.arange(len(pt) - 4), [0, 6, len(pt) - 5], [.0100, .0145, .0135]), 18, up=(0, 1, 0))); e = pt[-1]; k.add("handbrake", "trim_silver" if not T else "key", xform(lathe([(.0137, .004), (.0142, .0), (.0128, -.010), (1e-4, -.0125)][::-1], 28, "x"), e))
    cf = lambda x, y, z: smax(np.hypot(y - hy, (z - (hz + .004 + (hx - x) * .25)) * .8) - .0180, np.maximum(hx - .070 - x, x - hx - .020), .008); k.add("handbrake", "dash_soft", mesh(cf, (hx - .09, hy - .03, hz - .03), (hx + .035, hy + .03, hz + .06), .0032))
    # ---------- volante, coluna, hastes e chave
    tilt = 22; piv = np.array([1.820, DY, .880]); ax = np.array([np.cos(np.radians(tilt)), 0, np.sin(np.radians(tilt))]); poe_volante(k, volante, piv, tilt); a_ = lambda p: xform(xform(p, rot=("y", -tilt)), piv); co = lambda x, y, z: smax(box(x, y, z, (0, 0, 0), (.115, .056, .046), .030), -9., .01); k.add("dash", "dash_hard", a_(xform(mesh(co, (-.13, -.07, -.06), (.13, .07, .06), .0055), (-.180, 0, -.008))))
    for s in (1, -1):
        q = curve([(-.086, s * .040, .006), (-.082, s * .085, .012), (-.076, s * .135, .020), (-.070, s * .172, .026)], 7); k.add("dash", "dash_hard", a_(sweep(q, np.interp(np.arange(len(q)), [0, 4, 13, len(q) - 1], [.0065, .0070, .0100, .0092]), 14, up=(1, 0, 0)))); k.add("dash", "dash_accent", a_(sweep(q[13:15], .0106, 14, up=(1, 0, 0))))
        for i, nm in enumerate(("cima", "baixo") if s < 0 else ("dist", "esq")): k.add("dash", "icon", a_(plano(simbolo(nm, .0085), q[16 + i * 2] + [.0106, 0, 0], (0, -1, 0), (0, 0, 1), (1, 0, 0))))
    pc = np.array([-.110, -.050, -.034]); k.add("dash", "dash_hard", a_(xform(lathe([(.0215, .020), (.0225, .016), (.0240, -.050)], 32, "x"), pc))); k.add("dash", "chrome", a_(xform(lathe([(.0150, .0205), (.0190, .0212), (.0212, .0200)], 32, "x"), pc)))      # chave na coluna, que é o botão de partida do jogo
    c = a_(Mesh((pc + [.021, 0, 0])[None], np.zeros((0, 3), int), np.array([[1., 0, 0]]))).v[0]; k.node("start_button", c); R_ = lambda m: xform(xform(m, rot=("y", -tilt)), c); k.add("start_button", "metal", R_(xform(lathe([(1e-4, .001), (.0148, .001), (.0150, -.004)], 32, "x"), (0, 0, 0)))); k.add("start_button", "metal", R_(rbox((.010, 0, 0), (.012, .0012, .0040), .0006, 1))); k.add("start_button", "key", R_(rbox((.036, 0, -.002), (.018, .0055, .0130), .0045, 4))); k.add("start_button", "chrome", R_(xform(lathe([(.0088, .0), (.0100, .0010), (.0112, .0)], 24, "y"), (.052, 0, .010))))
    pedais3(k)

def teto(k):
    """Espelho interno, para-sóis que acompanham o forro, luz de teto e cintos: o teto da Saveiro é mais baixo e curvo que o comum."""
    from savero_interior import vidros
    gx, gy = np.linspace(1.60, 2.80, 121), np.linspace(0, .60, 31); GX, GY = np.meshgrid(gx, gy, indexing="ij"); Zt = bis(lambda z: raw(GX, GY, z), np.full(GX.shape, 1.20), np.full(GX.shape, 1.65)) - .053
    from scipy.interpolate import RegularGridInterpolator; ip = RegularGridInterpolator((gx, gy), Zt, bounds_error=False, fill_value=None); zt = lambda x, y: ip(np.stack(np.broadcast_arrays(x, np.abs(y)), -1))
    ini = lambda y: float(gx[np.argmax(vidros(gx, np.full(121, y), zt(gx, np.full(121, y)) + .05) > .050)]); x0 = np.array([ini(.18), ini(.34), ini(.50)]) + .012; xi = lambda y: np.interp(np.abs(y), [.18, .34, .50], x0)
    def sol(x, y, z): a = np.abs(y); u = x - xi(a); return smax(np.abs(z - zt(x, a) + .0125) - .0075, smax(smax(np.abs(u - .080) - .078, np.abs(a - .322) - .150, .030), -1., .001), .006)
    k.add("structure", "headliner", mirror(refine(mesh(sol, (x0.min() - .02, .14, 1.25), (x0.max() + .20, .54, 1.52), .0036), sol, 8., .0014, 2), False)); xc = float(ini(.0)); ze = zt(xc + .02, 0.).item()
    both(k, "structure", "dash_hard", *[rbox((float(xi(q)) + .012, q, zt(float(xi(q)) + .012, q).item() - .006), (.010, .012, .008), .004) for q in (.155, .490)])
    k.add("structure", "black", mesh(lambda x, y, z: smin(smax(box(x + .012 * (np.abs(y) / .11)**2, y, z, (xc - .030, 0, ze - .062), (.011, .112, .030), .016), -1., .001), capsule(x, y, z, (xc - .036, 0, ze - .040), (xc + .012, 0, ze - .002), .008), .010), (xc - .08, -.13, ze - .10), (xc + .03, .13, ze + .012), .0045)); yy = np.linspace(-.104, .104, 21)
    k.add("structure", "mirror", sweep(np.c_[xc - .030 + .0116 - .012 * (np.abs(yy) / .11)**2, yy, np.full(21, ze - .062)], 1, section=np.array([(-.0005, -.0245), (.0005, -.0245), (.0005, .0245), (-.0005, .0245)]), up=(0, 0, 1)))
    xl = xc + .230; zl = zt(xl, 0.).item(); k.add("structure", "dash_hard", rbox((xl, 0, zl - .006), (.050, .068, .009), .007)); k.add("structure", "light_dome", rbox((xl, 0, zl - .0150), (.024, .050, .0015), .001))
    ys = lambda z, t: float(bis(lambda y: raw(np.array([2.585 if T else 2.70]), y, np.array([z])), np.array([.3]), np.array([1.]))[0]) - t; xc_ = 2.585 if T else 2.690; both(k, "structure", "rubber", sweep([(xc_, ys(1.24, .098), 1.240), (xc_, ys(.95, .100), .950), (xc_ - .010, ys(.60, .105), .560)], 1, section=np.array([(-.0008, -.023), (.0008, -.023), (.0008, .023), (-.0008, .023)]), up=(0, 1, 0)), rbox((xc_, ys(1.24, .094), 1.250), (.018, .010, .032), .006)); k.add("console", "red_part", rbox((2.200, .118, .560), (.012, .006, .022), .003), rbox((2.200, -.118, .560), (.012, .006, .022), .003))
    coluna_a(k)
    if T: return
    # ---------- alto-falante de agudos no pé da coluna, só na Extreme
    q = np.array([1.385, .665, 1.010]); n = np.array([.55, -.80, .22]); n /= np.linalg.norm(n); e1 = np.array([.8, .58, 0.]); e1 -= n * (e1 @ n); e1 /= np.linalg.norm(e1); e2 = np.cross(n, e1); e2 *= np.sign(e2[2]); f = lambda a, b, h: plano(tecla(contorno(lambda u, v: smax(np.abs(u + .25 * v) - a, np.abs(v) - b, .008), (-.05, .05, -.04, .04), h=.0008, n=72), h, .0012, .012), q, e1, e2, n); both(k, "structure", "dash_hard", f(.0270, .0250, .0040)); both(k, "structure", "black", f(.0215, .0195, .0052))
