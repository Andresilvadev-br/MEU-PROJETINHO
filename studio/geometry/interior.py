"""Interior de qualquer carro: estrutura, assoalho, forros, bancos, batentes e avesso das tampas. Painel, console, volante e teto vêm do módulo do carro.
São quatro módulos para rodar em paralelo: interior, batentes, tampas e cabine."""
import sys
from solids import *
from sdfkit import *
from corpo import B, dentro as raw, body, L, FA, RA, RW, X, Z, ZG, SY
from exterior import both, oriented_box

PB = (B.FD[:, 0].max() + B.RD[B.RD[:, 1] > .9][:, 0].min()) / 2   # centro da coluna B
DY = .37                                   # motorista
def rot2(x, z, cx, cz, deg):
    a = np.radians(deg); dx, dz = x - cx, z - cz; return cx + dx * np.cos(a) + dz * np.sin(a), cz - dx * np.sin(a) + dz * np.cos(a)

def seat(sport=False, w=.255):
    """Banco em coordenadas locais: origem no centro do assento, x para trás."""
    ins = .150 if not sport else .140; bol = .030 if not sport else .052; T = 20
    def cushion(x, y, z):
        a = np.abs(y); top = .060 + bol * step01(ins - .01, w - .035, a) - .018 * step01(-.25, .1, x) + .012 * np.cos(np.clip(a / ins, 0, 1) * np.pi / 2)
        g = 0
        for xx in (-.13, .0, .12): g = g + .007 * np.exp(-((x - xx - .10 * (a / ins)**2 * .3) / .006)**2) * (a < ins)
        g = g + .010 * np.exp(-((a - ins) / .006)**2); F = smax(z - top + g, -.075 - z, .04); F = smax(F, a - w, .05); return smax(F, np.abs(x + .0) - .262 - .02 * (1 - (y / w)**2), .06)
    def back(x, y, z):
        X, Z = rot2(x, z, .215, .02, -T); h = .60 if not sport else .66; X = X - .235; Z = Z - .02; a = np.abs(y); ww = w - .055 * step01(.35, h, Z) - (.02 if sport else 0) * step01(.1, 0, Z)
        front = -.050 - bol * 1.15 * step01(ins - .01, w - .04, a) * step01(h, .38, Z) + .018 * np.exp(-((Z - .20) / .12)**2) * -1
        g = 0
        for zz in (.16, .28, .40): g = g + .007 * np.exp(-((Z - zz) / .006)**2) * (a < ins)
        g = g + .010 * np.exp(-((a - ins) / .006)**2) * (Z < h - .08); F = smax(front - X + g, X - .050, .04); F = smax(F, a - ww, .05); return smax(F, np.abs(Z - h / 2) - h / 2, .07)
    def head(x, y, z):
        X, Z = rot2(x, z, .215, .02, -T); return box(X, y, Z, (.215, 0, .765), (.048, .125 - .0, .088), .045)
    def F(x, y, z): f = smin(cushion(x, y, z), back(x, y, z), .015); return smin(f, head(x, y, z), .02) if not sport else smin(f, box(*[(lambda q: (q[0], y, q[1]))(rot2(x, z, .215, .02, -T))[i] for i in range(3)], (.222, 0, .745), (.052, .125, .10), .05), .07)
    m = mesh(F, (-.32, 0, -.10), (.62, .30, .90), .0095, half=True)
    def insert(x, y, z): X, Z = rot2(x, z, .215, .02, -T); return np.maximum(np.maximum(np.abs(y) - ins, np.where(x < .17, .03 - z, X - .235)), np.maximum(Z - .56, -.235 - x))
    i, o = cut(m, insert, F); st = []
    xs = np.linspace(-.22, .14, 26); f0 = lambda x, y: bis1(lambda z: F(x, y, z), 0, .2); st.append(sweep(np.c_[xs, np.full(26, ins + .010), f0(xs, np.full(26, ins + .010)) + .0005], .0014, 5))
    return dict(leather=mirror(o), leather_accent=mirror(i), stitch=merge(st[0], flip_y(st[0])), metal=merge(*[sweep([(.445, s * .055, .60), (.475, s * .055, .70)], .006, 8) for s in (1, -1)]) if not sport else None, dash_hard=merge(rbox((.02, .20, -.13), (.23, .018, .022), .008), rbox((.02, -.20, -.13), (.23, .018, .022), .008), rbox((.05, 0, -.09), (.20, .19, .02), .01), rbox((.02, w + .012, -.045), (.17, .014, .035), .012)))
def bis1(f, a, b):
    a, b = np.float64(a), np.float64(b); lo = None
    for _ in range(34):
        m = (a + b) / 2; s = f(m) < 0; a, b = np.where(s, m, a), np.where(s, b, m)
    return (a + b) / 2

def rear_bench():
    def F(x, y, z):
        a = np.abs(y); g = .010 * np.exp(-((a - .19) / .006)**2) + .008 * np.exp(-((a - .52) / .006)**2); bc = .020 * step01(.24, .36, a) * step01(.62, .46, a)
        c = smax(smax(z - (.655 - bc * .9 + .02 * step01(3.2, 2.8, x)) + g, .50 - z, .05), smax(np.abs(x - 3.00) - .245, a - .64, .05), .05)
        X, Z = rot2(x, z, 3.17, .62, -24); b = smax(smax(np.abs(X - 3.20) - .060 + bc * .8 + g, np.abs(Z - .90) - .30, .06), a - .63 + .10 * step01(.75, 1.2, Z), .05); r = smin(c, b, .02)
        for yy in (.34, 0): r = smin(r, box(X, a if yy else y, Z, (3.195, yy, 1.235), (.042, .115, .062 if yy else .045), .035), .012)
        return r
    m = mesh(F, (2.70, 0, .46), (3.70, .68, 1.32), .011, half=True); i, o = cut(m, lambda x, y, z: np.maximum(np.abs(np.abs(y) - .355) - .155, z - 1.06), F); return mirror(o), mirror(i)

def loop(f, level, lo=(X(1.24), Z(.30)), hi=(X(3.36), Z(1.44)), n=260):
    """Curva fechada f(x, z) = level, com pontos igualmente espaçados."""
    from skimage.measure import find_contours
    st = .004; x, z = np.arange(lo[0], hi[0], st), np.arange(lo[1], hi[1], st); X, Z = np.meshgrid(x, z, indexing="ij"); c = max(find_contours(f(X, Z), level), key=len) * st + np.array(lo); c = c[:-1]
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(np.r_[c, c[:1]], axis=0), axis=1))]; u = np.linspace(0, d[-1], n, endpoint=False); c = np.r_[c, c[:1]]; q = np.c_[np.interp(u, d, c[:, 0]), np.interp(u, d, c[:, 1])]
    for _ in range(3): q = (np.roll(q, 1, 0) + 2 * q + np.roll(q, -1, 0)) / 4
    return q

def frames(k, half, dF, dR, dd, glassf):
    """Vãos das portas com espessura: batente e coluna central na carroceria, quadro interno e caixilho em cada porta, borrachas, dobradiças e fechaduras."""
    so_lado = B.so_lado if hasattr(B, "so_lado") else (lambda x, y, z: -9.)       # carro em que o contorno da porta avança sob o para-brisa: ali não há porta
    at = lambda q, t: np.c_[q[:, 0], half(q) - t, q[:, 1]]
    def trilho(q):
        """Borracha da porta. Onde o contorno avança sob o para-brisa a lateral acaba e a medida pula para dentro: ali a borracha para."""
        p = at(q, .0285); ok = np.ones(len(q), bool)
        if hasattr(B, "lado_y"): ok = p[:, 1] + .0285 > B.lado_y(q[:, 0], q[:, 1]) - .0035
        if ok.all(): return [sweep(p, .0052, 8, closed=True, caps=False)]
        i = int(np.where(~ok & np.roll(ok, -1))[0][0]) + 1; p, ok = np.roll(p, -i, 0), np.roll(ok, -i); n = int(np.where(~ok)[0][0]); return [sweep(p[:n], .0052, 8)]
    def ring(x, y, z):
        t, d = -raw(x, y, z), smin(dF(x, z), dR(x, z), .05); F = smax(.012 + .020 * step01(.012, -.006, d) - t, t - .074, .008); F = smax(F, -(d + .034), .010); F = smax(F, d - .032, .012)      # quinas arredondadas: a grade serrilha a quina viva
        F = smax(F, -np.maximum(glassf(x, y, z), x - X(2.3)), .012); F = np.maximum(F, -(B.quarter(x, z) - .002)); return np.maximum(np.maximum(F, so_lado(x, y, z)), -B.arch_r(x, z, .394))
    m = refine(mesh(ring, (X(1.24), .40, Z(.27)), (X(3.37), B.HW + .0515, Z(1.46)), .0062), ring); trim, m = cut(m, lambda x, y, z: np.minimum(raw(x, y, z) + .050, np.maximum(glassf(x, y, z) - .020, x - X(2.3))), ring); qt, m = cut(m, lambda x, y, z: B.quarter(x, z) - .040, ring); (both(k, "structure", "black", qt) if len(qt.f) else None); up, lo = cut(trim, lambda x, y, z: Z(1.02) - z, ring); both(k, "structure", "jamb", m); both(k, "structure", getattr(B, "FORRO", "headliner"), up); both(k, "structure", "dash_hard", lo)
    dv = lambda i, x, z: x - B.DIV[i][0] - B.DIV[i][1] * (z - B.DIV[i][2]); holes = dict(f=lambda x, z: np.maximum(np.maximum(B.dlo(x, z) + .004, dv(0, x, z) + .004), B.TRI + .005 - x), r=lambda x, z: np.maximum(np.maximum(B.dlo(x, z) + .004, .004 - dv(1, x, z)), dv(2, x, z) + .004))
    if getattr(B, "VIDRO_PORTA", 0):                    # vidro fixo dentro da porta: um vão só, dividido por uma coluneta
        holes["r"] = lambda x, z: np.maximum(B.dlo(x, z) + .004, .004 - dv(1, x, z)); zz = np.linspace(.9, 1.6, 400); xm = (B.DIV[2][0] + B.DIV[3][0]) / 2 + B.DIV[2][1] * (zz - B.DIV[2][2]); on = B.dlo(xm, zz) < .010; q = np.c_[xm[on], zz[on]][::12]
        both(k, "door_r%s", "black", sweep(at(q, .026), 1, section=np.array([(-.012, -.014), (.012, -.014), (.012, .014), (-.012, .014)])[:, ::-1], up=(0, 1, 0)))
    for d, df, x0, x1 in (("f", dF, X(1.27), B.FD[:, 0].max() + .016), ("r", dR, B.RD[:, 0].min() - .016, B.RD[:, 0].max() + .018)):
        w = holes[d]; N = f"door_{d}%s"
        def shell(x, y, z):
            t, q = -raw(x, y, z), df(x, z); deep = .027 + .027 * step01(-.034, -.054, q) * step01(1.01, .97, z - (Z(1.0) - 1.0) - .10 * (x - X(2.3))); F = smax(.009 - t, t - deep, .008); F = smax(F, q + .0025, .007); F = np.maximum(F, -B.arch_r(x, z, .392)); return smax(np.maximum(F, so_lado(x, y, z)), -w(x, z), .007)
        sh = refine(mesh(shell, (x0, .40, Z(.30)), (x1, B.HW + .0515, Z(1.43)), .0062), shell); lat = half(sh.v[:, [0, 2]]) - sh.v[:, 1]; sh = sh.where((lat - .066 - .05 * step01(.10, .30, sh.v[:, 2] - B.belt_z(sh.v[:, 0])))[sh.f].max(1) < 0)      # onde a cabine encontra os ombros há um falso fundo: longe da lateral não é porta
        cx, sh = cut(sh, lambda x, y, z: np.maximum(B.belt_z(x) - .110 - z, np.maximum(raw(x, y, z) + .007, df(x, z) + .034 * step01(.0, -.004, z - B.belt_z(x) + .004))), shell); both(k, N, "jamb", sh); both(k, N, "black", cx)      # caixilho por dentro é preto
        both(k, "structure", "rubber", sweep(at(loop(df, -.036), .052), 1, section=np.array([(np.cos(a) * .0085, np.sin(a) * .012) for a in np.linspace(0, 2 * np.pi, 10, endpoint=False)]), closed=True, caps=False, up=(0, 1, 0)))      # borracha do vão
        both(k, N, "rubber", *trilho(loop(df, -.017)), sweep(at(loop(w, -.001), .0170), .0060, 8, closed=True, caps=False))                                                              # borracha da porta e canaleta do vidro
        xh = B.PIV["door_" + d][0] + (-.014 if d == "f" else .002)
        for zz in (Z(.50), Z(.80)):
            yy = float(half([[xh + .02, zz]])[0]); both(k, N, "metal_dark", rbox((xh + .034, yy - .036, zz), (.030, .005, .024), .003)); both(k, "structure", "metal_dark", rbox((xh + .006, yy - .040, zz), (.014, .007, .024), .003), xform(lathe([(0, .030), (.006, .029), (.006, -.029), (0, -.030)], 14, "z"), (xh + .012, yy - .030, zz)))
        xl, zl = B.FECHO[d]; yl = float(half([[xl, zl]])[0]); both(k, N, "metal_dark", rbox((xl, yl - .030, zl), (.020, .006, .034), .003)); both(k, N, "chrome", rbox((xl + .004, yl - .036, zl), (.010, .003, .010), .002)); xs = xl + .040
        both(k, "structure", "chrome", sweep([(xs, yl - .032, zl - .016), (xs, yl - .020, zl - .016), (xs, yl - .020, zl + .016), (xs, yl - .032, zl + .016)], .004, 8))

def visivel(m, esconde=.0095, teto=.004):
    """Fica só com a face do forro que aparece com a tampa aberta. A outra face, encostada na pintura, sai: assim a chapa pode ser calculada
    grossa (chapa mais fina que a grade nasce cheia de fendas) e a peça vira folha simples, que reduz sem rasgar."""
    m = cut(m, lambda x, y, z: raw(x, y, z) + esconde)[0] if getattr(B, "AVESSO_LISO", 0) else m.where((-raw(*m.v.T)[m.f]).max(1) > esconde); t = -raw(*m.v.T); g = gradient(raw, m.v); m.v = m.v - g * (np.maximum(teto - t, 0) / np.maximum((g * g).sum(1), 1e-6))[:, None]; return m

def lids(k):
    """Avesso do capô e da tampa (reforços, manta, forração) e o batente do porta-malas."""
    # capô: painel interno estampado, com moldura, nervuras em "V" e manta acústica
    hd = lambda x, y: np.maximum(polygon(x, np.abs(y), B.HOOD, .01), x - B.base_x(y) + .004)
    def hood(x, y, z):
        t, a, d = -raw(x, y, z), np.abs(y), hd(x, y); rib = np.maximum(step01(-.085, -.075, d), step01(.034, .026, np.abs(a - .10 - .42 * (x - X(.25))) * .92)); F = smax(-.010 - t, t - .011 - .016 * rib, .006); F = smax(F, d + getattr(B, "AVESSO_RECUO", .010), .006); return smax(F, np.maximum(B.HOOD_Z + .010 - z, X(.05) - x), .004)
    m = refine(mesh(hood, (X(.02), 0, B.HOOD_Z - .030), (B.HOOD[:, 0].max() - .10, B.HOOD[:, 1].max() + .025, Z(1.05)), .0062, half=True), hood); pad, m = cut(m, lambda x, y, z: np.maximum(np.maximum(hd(x, y) + .092, .036 - np.abs(np.abs(y) - .10 - .42 * (x - X(.25))) * .92), raw(x, y, z) + .006), hood)
    k.add("hood", "jamb", mirror(visivel(m))); k.add("hood", "black", mirror(visivel(pad))); k.add("hood", "chrome", sweep([np.array(B.TRINCO) + q for q in ((0, -.022, 0), (0, -.022, -.024), (0, .022, -.024), (0, .022, 0))], .005, 8))
    if getattr(B, "MALA", 0): return mala(k)
    # tampa: quadro pintado na borda, forração plástica com puxador e moldura preta do vidro
    gt = lambda x, y, z: B.gate(x, y, z); GX = B.GATE_X; rg = lambda x, y: polygon(x, np.abs(y), B.RG, .0)
    def gate(x, y, z):
        t, d = -raw(x, y, z) - (B.fundo(x, y, z) if hasattr(B, "fundo") else 0), np.maximum(np.maximum(gt(x, y, z), GX + .008 - x), B.GATE_Z - z); low = step01(ZG(1.085), ZG(1.055), z); deep = .024 + .040 * step01(-.036, -.048, d) * low; F = smax(.006 - t, t - deep, .008); F = smax(F, d + .012 * step01(ZG(.705), ZG(.745), z) - .0015 * step01(ZG(.745), ZG(.705), z), .008 * step01(ZG(.68), ZG(.76), z) + .001)     # embaixo a chapa é quase deitada: folga em z vira vão em x
        F = smax(F, -np.maximum(rg(x, y) + .010, B.RG_Z + .010 - z), .007)
        if hasattr(B, "so_tampa"): F = np.maximum(F, B.so_tampa(x, y, z))
        q = smax(smax(np.abs(np.abs(y) - .30) - .085, np.abs(z - ZG(.800)) - .020, .012), .046 - t, .004); return smax(F, -q, .005)
    m = refine(mesh(gate, (GX - .020, 0, B.GATE_Z - .025), (L + .028, B.GATE[:, 1 - 1].max() + .0455, B.CAIXA[1][2] - .04), .0068, half=True), gate); edge, m = cut(m, lambda x, y, z: np.maximum(-np.maximum(gt(x, y, z), GX + .008 - x) - .040, z - ZG(1.075)), gate); top, m = cut(m, lambda x, y, z: ZG(1.070) - z, gate)
    k.add("tailgate", "jamb", mirror(edge)); k.add("tailgate", "black", mirror(top)); k.add("tailgate", "dash_hard", mirror(m)); k.add("tailgate", "metal_dark", rbox(B.FECHO_T, (.022, .030, .016), .004))
    # batente do porta-malas e borracha
    gd = lambda x, y, z: np.maximum(gt(x, y, z), GX + .008 - x)
    def ring(x, y, z):
        t, d = -raw(x, y, z), gd(x, y, z); F = smax(.030 + .018 * step01(-.002, .006, d) - t, t - .080, .008); F = smax(F, -(d + .034), getattr(B, "BOCA_FIO", .010)); rb = getattr(B, "BOCA_RAIO", 0); return np.maximum(smax(F, d - .034, rb) if rb else np.maximum(F, d - .034), np.maximum(B.GATE_Z + .005 - z, GX - .030 - x))
    m = refine(mesh(ring, (GX - .040, 0, B.GATE_Z - .015), (L - .012, B.GATE[:, 0].max() + .0855, B.CAIXA[1][2] - .08), .0068, half=True), ring); tr, m = cut(m, lambda x, y, z: raw(x, y, z) + .058, ring)
    if hasattr(B, "BOCA_PRETA"): vi, m = cut(m, B.BOCA_PRETA, ring); k.add("structure", "black", mirror(vi))      # o que se vê por trás do vidro com a tampa fechada
    k.add("structure", "jamb", mirror(m)); k.add("structure", getattr(B, "FORRO", "dash_hard"), mirror(tr))
    if hasattr(B, "so_tampa"): k.add("structure", "rubber", sweep(borracha(gd, (GX - .03, 0, B.GATE_Z - .03), (L + .02, B.GATE[:, 0].max() + .05, B.CAIXA[1][2])), .0085, 8, closed=True, caps=False))
    else: q = loop(lambda y, z: np.maximum(polygon(np.abs(y), z, B.GATE, .01), z - ZG(1.392)), -.036, (-.70, B.GATE_Z + .005), (.70, B.CAIXA[1][2] - .08), 240); x = bis1(lambda x: raw(x, q[:, 0], q[:, 1]), np.full(len(q), RA - .2), np.full(len(q), L + .23)); k.add("structure", "rubber", sweep(np.c_[x - .066, q], .0095, 8, closed=True, caps=False))
    k.add("structure", "chrome", sweep([np.array(B.FECHO_T) + q for q in ((-.035, -.018, -.003), (-.035, -.018, .027), (-.035, .018, .027), (-.035, .018, -.003))], .0045, 8))

def borracha(gd, lo, hi):
    """Linha da borracha: a borda da boca, 3,6 cm para dentro da chapa, seguida de ponta a ponta."""
    S = lambda x, y, z: raw(x, y, z) + getattr(B, "BORRACHA", .036); q, _ = cut(mesh(S, lo, hi, .012, half=True), lambda x, y, z: gd(x, y, z) + .022, S); E = boundary(q); viz = {}
    for a, b in E: viz.setdefault(a, []).append(b); viz.setdefault(b, []).append(a)
    ini = min((v for v in viz if len(viz[v]) == 1), key=lambda v: q.v[v, 2]); c, ant = [ini], None      # a linha da borracha é a borda da boca, seguida de ponta a ponta
    while True:
        nx = [v for v in viz[c[-1]] if v != ant]
        if not nx or len(c) > 5000: break
        ant = c[-1]; c.append(nx[0])
    c = q.v[c]; c = np.r_[c, (c * [1, -1, 1])[::-1][1:-1]]; d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(np.r_[c, c[:1]], axis=0), axis=1))]; u = np.linspace(0, d[-1], 260, endpoint=False); c = np.stack([np.interp(u, d, np.r_[c[:, i], c[0, i]]) for i in range(3)], 1)
    for _ in range(4): c = (np.roll(c, 1, 0) + 2 * c + np.roll(c, -1, 0)) / 4
    return c

def mala(k):
    """Porta-malas de sedã: avesso estampado da tampa, braços da dobradiça, batente, canaleta e borracha em volta da boca."""
    gd = lambda x, y, z: np.maximum(np.maximum(B.gate(x, y, z), B.GATE_X - x), B.GATE_Z - z); lo, hi = (B.GATE_X - .03, 0, B.GATE_Z - .03), (L + .02, B.GATE[:, 0].max() + .05, B.PIV["tailgate"][2] + .07); fd = getattr(B, "fundo", lambda x, y, z: 0)
    def tampa(x, y, z):
        t, d, a = -raw(x, y, z) - fd(x, y, z), gd(x, y, z), np.abs(y); rib = np.maximum(step01(-.062, -.048, d), step01(.030, .020, np.minimum(a, np.abs(a - .30)))); F = smax(-.010 + raw(x, y, z), t - .011 - .017 * rib, .006); return smax(F, d + .009, .006)      # maciço até a pintura; a face de cima sai em visivel()
    m = refine(mesh(tampa, lo, hi, .0066, half=True), tampa); k.add("tailgate", "jamb", mirror(visivel(m))); k.add("tailgate", "metal_dark", rbox(np.array(B.FECHO_T) + [-.012, 0, .012], (.018, .034, .022), .005))
    hx, _, hz = B.PIV["tailgate"]; both(k, "tailgate", "metal_dark", sweep(curve([(hx, .47, hz - .070), (hx + .03, .47, hz - .105), (hx + .10, .47, hz - .095), (hx + .16, .47, hz - .062), (hx + .25, .47, hz - .066)], 6), .009, 10))
    both(k, "structure", "metal_dark", rbox((hx - .010, .47, hz - .075), (.030, .016, .022), .004))
    def aro(x, y, z):
        t, d = -raw(x, y, z), gd(x, y, z); F = smax(.030 + .018 * step01(-.002, .006, d) - t, t - .076, .008); return np.maximum(smax(F, -(d + .034), .010), d - .032)
    m = refine(mesh(aro, lo, hi, .0068, half=True), aro); tr, m = cut(m, lambda x, y, z: raw(x, y, z) + .056, aro); k.add("structure", "jamb", mirror(m)); k.add("structure", "dash_hard", mirror(tr))
    c = borracha(gd, lo, hi)
    k.add("structure", "rubber", sweep(c, .0085, 8, closed=True, caps=False)); f = np.array(B.FECHO_T); k.add("structure", "chrome", sweep([f + q for q in ((-.040, -.018, -.020), (-.040, -.018, .010), (-.040, .018, .010), (-.040, .018, -.020))], .0045, 8))

def vaos():
    """Campos comuns: contorno das portas, vidros e meia largura da lataria."""
    dF, dR = (lambda x, z: B.door_f2(x, z, B.FD)), (lambda x, z: B.door_f2(x, z, B.RD)); dd = lambda x, z: np.minimum(dF(x, z), dR(x, z))
    glassf = lambda x, y, z: np.minimum(np.maximum(np.maximum(polygon(np.abs(y), z, B.WS, .0), B.pillar(x, y, z)), np.maximum(x - B.WS_X, Z(1.0) - z)), np.maximum(polygon(x, np.abs(y), B.RG, .0), B.RG_Z - .010 - z))
    from scipy.interpolate import RegularGridInterpolator
    gx, gz = np.linspace(X(1.2), X(3.4), 111), np.linspace(Z(.28), Z(1.45), 118); GX, GZ = np.meshgrid(gx, gz, indexing="ij"); half = RegularGridInterpolator((gx, gz), bis1(lambda y: raw(GX, y, GZ), np.full(GX.shape, .40), np.full(GX.shape, .95)), method="linear", bounds_error=False, fill_value=None)
    return dF, dR, dd, glassf, half

def pela_lata(f):
    """O mesmo campo, lido no ponto da lataria que fica em frente. Peça que mora 5 cm para dentro precisa disto: num vidro deitado o recorte visto de frente abria um vão de um palmo entre o vidro e o forro."""
    def g(x, y, z):
        p = np.stack([np.ravel(q) for q in np.broadcast_arrays(x, y, z)], 1).astype(float)
        for _ in range(2): n = gradient(raw, p); p = p - np.clip(raw(*p.T) / np.maximum((n * n).sum(1), .05), -.12, .12)[:, None] * n
        return f(p[:, 0], np.abs(p[:, 1]), p[:, 2]).reshape(np.shape(x))
    return g

def moldura(fundo):
    """Acabamento em volta do para-brisa por dentro: a cola e uma aba do vidro até o forro, no contorno exato do vidro. fundo(p) é a que profundidade o forro está."""
    vidro = lambda x, y, z: np.maximum(polygon(np.abs(y), z, B.WS, .012), np.maximum(np.maximum(x - B.WS_X, B.base_x(y) - x), B.pillar(x, y, z)))
    m = mesh(raw, (X(1.06), 0, Z(.94)), (B.WS_X + .12, B.HW, B.CAIXA[1][2]), .010, half=True); g, _ = cut(m, vidro, raw); E = boundary(g); q = g.v[E]; E = E[((q[:, :, 0] > X(1.06) + .003) & (q[:, :, 2] > Z(.94) + .003)).all(1)]
    u, i = np.unique(E, return_inverse=True); i = i.reshape(E.shape); p = g.v[u]; lados = (p[:, 0] - B.base_x(p[:, 1]) > .004)[i].all(1)          # a base não leva aba: fica debaixo do painel
    n = normals(raw, p); d = np.maximum(fundo(*p.T), .02)[:, None]; N = len(u)
    fora = gradient(vidro, p); fora -= (fora * n).sum(1, keepdims=True) * n; fora /= np.maximum(np.linalg.norm(fora, axis=1, keepdims=True), 1e-6); fora[np.abs(p[:, 1]) < 1e-6, 1] = 0
    dobra = p - n * (d - .004) + fora * getattr(B, "ABA_L", .060)
    for _ in range(3): g_ = gradient(raw, dobra); dobra = dobra - g_ * (np.maximum(raw(*dobra.T) + .028, 0) / np.maximum((g_ * g_).sum(1), .15))[:, None]
    def faixa(e, *L):
        a, b = e.T; v = np.concatenate(L); f = np.concatenate([np.r_[np.c_[a + j * N, b + j * N, b + (j + 1) * N], np.c_[a + j * N, b + (j + 1) * N, a + (j + 1) * N]] for j in range(len(L) - 1)])
        c = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]); q = np.zeros_like(v); [np.add.at(q, f[:, j], c) for j in range(3)]; q /= np.maximum(np.linalg.norm(q, axis=1, keepdims=True), 1e-12); r = Mesh(v, f, q); return mirror(merge(r, reverse(r)), weld=False)
    return faixa(i, p - n * .003 + fora * np.where(p[:, :1] - B.base_x(p[:, 1:2]) > .004, .010, .024), p - n * .0025 - fora * .018), faixa(i[lados], p - n * .004, p - n * (d * .5 + .002), p - n * (d + .004), dobra)          # cola preta do vidro por baixo da chapa; e a aba, com a última dobra por trás do forro e da coluna

def portas(k, half):
    import porta
    for d, poly, x0, x1 in (("f", B.FD, getattr(B, "FORRO_X", X(1.34)), X(2.45)), ("r", B.RD, X(2.34), X(3.60))):
        porta.forro(k, d, half, lambda x: B.belt_z(x) + .006, lambda x, z: smax(B.door_f2(x, z, poly) + .046, x0 - x, .012), lambda v: .086 + .012 * step01(.10, .02, v) - .010 * step01(.40, .50, v), (x0 - .01, x1, .78), both)
def batentes(k): dF, dR, dd, glassf, half = vaos(); frames(k, half, dF, dR, dd, glassf); k.save("batentes")
def tampas(k): lids(k); k.save("tampas")

B_FONTES = __import__("pathlib").Path(__file__).parents[1] / "fontes"
def cabine(k):
    # ---------- bancos
    for nm, sp in (("seat_f", False), ("seat_sport_f", True)):
        S = seat(sp)
        if not sp and (B_FONTES / "banco_conforto").exists():      # banco de série: malha gerada por IA no Studio, trilho e botões por código. Sem a peça (versão pública), fica o banco inteiro por código
            import pecas; S = {**{q: S[q] for q in ("dash_hard",)}, **pecas.peca("banco_conforto", np.array([.90, .90, .85]), (.030, 0, -.390))}
        for s, yy in (("l", DY), ("r", -DY)):
            k.node(nm + s, (X(2.10), yy, Z(.575)))
            for mt, m in S.items():
                if m is not None: k.add(nm + s, mt, xform(m if yy > 0 else flip_y(m), (X(2.10), yy, Z(.575))))
    o, i = (xform(q, (X(3.0) - 3.0, 0, Z(.655) - .655)) for q in rear_bench()); k.node("seat_rear"); k.add("seat_rear", "leather", o); k.add("seat_rear", "leather_accent", i)
    B.painel(k); k.tuck(raw, skip=("seat*",)); k.save("cabine")

def main(h):
    k = Kit(); dF, dR, dd, glassf, half = vaos()
    # ---------- estrutura: batentes por fora, forração por dentro, com vãos abertos
    opening = lambda g: (lambda x, y, z: np.maximum(np.minimum(dd(x, z) + g, B.quarter(x, z) + .002), .35 - np.abs(y)))
    por_dentro = lambda x, y, z: np.where((x > X(3.10)) & (z < Z(1.0)), np.maximum(B.quarter(x, z) + .002, .35 - np.abs(y)), opening(.037)(x, y, z))      # atrás do banco a lateral do porta-malas é fechada: sem isto a porta aparecia por dentro
    out = lambda x, y, z: raw(x, y, z) + .026; m = mesh(out, (.0, 0, .17), (L + .008, B.HW + .0215, B.CAIXA[1][2] - .04), h, half=True)
    _, m = cut(m, opening(-.026), out); _, m = cut(m, glassf, out); _, m = cut(m, lambda x, y, z: np.maximum(B.arch(x, z, .430), .44 - np.abs(y)), out)
    _, m = cut(m, lambda x, y, z: np.maximum(np.maximum(polygon(x, np.abs(y), B.HOOD) - .012, B.HOOD_Z - .09 - z), x - B.HOOD[:, 0].max() + .11), out); _, m = cut(m, lambda x, y, z: np.maximum(np.maximum(B.gate(x, y, z) - B.BOCA_LIMPA, B.GATE_X - .010 - x), B.GATE_Z - z) if hasattr(B, "BOCA_LIMPA") else np.maximum(np.maximum(B.gate(x, y, z) + .050, B.GATE_X + .06 - x), B.GATE_Z + .045 - z), out)
    _, m = cut(m, lambda x, y, z: np.maximum(x - X(.62), np.maximum(z - Z(.815), .19 - z)), out); _, m = cut(m, lambda x, y, z: np.maximum(RA + .329 - x, np.maximum(np.abs(z - B.LANT_Z) - .10, .55 - np.abs(y))), out); k.add("structure", "jamb", mirror(m))
    av, _ = cut(m, lambda x, y, z: np.maximum(z - Z(.74), X(1.10) - x), out); k.add("structure", "black", mirror(reverse(Mesh(av.v - av.n * .004, av.f, av.n))))      # avesso da caixa de baixo: sem ele se via o chão da oficina por dentro da cabine
    inn = lambda x, y, z: raw(x, y, z) + .050 + .030 * step01(.075, .045, dd(x, z)) * step01(.26, .56, np.abs(y)); m = mesh(inn, (X(1.12), 0, .28), (X(4.10), B.HW - .0185, B.CAIXA[1][2] - .07), h, half=True); _, m = cut(m, pela_lata(por_dentro), inn); _, m = cut(m, pela_lata(glassf), inn); _, m = cut(m, lambda x, y, z: np.minimum(x - X(1.16), X(4.03) - x), inn)
    if getattr(B, "MALA", 0): _, m = cut(m, lambda x, y, z: np.maximum(B.gate(x, y, z) + .030, B.GATE_Z + .03 - z), inn)
    elif hasattr(B, "so_tampa"): _, m = cut(m, lambda x, y, z: np.maximum(np.maximum(B.gate(x, y, z) - .024, B.GATE_X - .018 - x), B.GATE_Z - z), inn)      # o forro acaba escondido no batente
    _, m = cut(m, lambda x, y, z: np.maximum(B.arch(x, z, .406), .43 - np.abs(y)), inn); lo, up = cut(m, lambda x, y, z: z - Z(1.02), inn); k.add("structure", "headliner", mirror(reverse(up))); k.add("structure", "dash_hard", mirror(reverse(lo)))
    # assoalho, túnel, parede corta-fogo e porta-malas
    PI = getattr(B, "PISO", 0.)
    fl = lambda x, y, z: smin(smin(box(x, y, z, ((X(1.12) + X(3.48)) / 2, 0, .255 + PI), ((X(3.48) - X(1.12)) / 2, .74, .045), .02), box(x, y, z, ((X(1.15) + X(3.25)) / 2, 0, .34 + PI), ((X(3.25) - X(1.15)) / 2, .10, .10), .05), .06), box(x, y, z, (X(3.05), 0, .37 + PI), (.34, .68, .13), .05), .05); fl0 = fl; fl = lambda x, y, z: smax(fl0(x, y, z), -np.maximum(np.minimum(B.arch(x, z, .412), 9), .435 - np.abs(y)), .01); wl = xform(xform(lathe([(.02, .440), (.408, .440), (.420, .452), (.420, .800)], 40, angle=30, arc=np.radians(190)), rot=("y", 5)), (RA, 0, RW)); both(k, "structure", "carpet", wl, reverse(wl)); k.add("structure", "carpet", mesh(fl, (X(1.12) - .02, -.76, .20), (X(3.48) + .02, .76, .52), .018))
    k.add("structure", "carpet", rbox((X(3.79), 0, Z(.585)), (.34, .438, .015), .006), rbox((X(1.175), 0, Z(.60)), (.02, .72, .33), .01)); 
    if getattr(B, "MALA", 0): k.add("structure", "carpet", mesh(lambda x, y, z: np.maximum(np.maximum(np.abs(z - B.PRATEL[2]) - .009, raw(x, y, z) + .058), np.maximum(B.PRATEL[0] - x, x - B.PRATEL[1])), (B.PRATEL[0] - .02, -.80, B.PRATEL[2] - .03), (B.PRATEL[1] + .02, .80, B.PRATEL[2] + .03), .010), rbox((B.PRATEL[0] + .015, 0, (B.PRATEL[2] + .30) / 2), (.010, .60, (B.PRATEL[2] - .30) / 2), .004))      # prateleira fixa e divisória atrás do banco
    else: k.add("structure", "black", rbox((X(3.62), 0, Z(1.000)), (.17, getattr(B, "TAMPAO", .52), .008), .006))
    # ---------- forros das portas: espessura medida em metros a partir da lataria
    portas(k, half)
    # ---------- acabamento interno da coluna do para-brisa e pestana de borracha dos vidros
    zz = np.linspace(Z(1.015), Z(1.385), 26); XA, XB = X(.9), X(2.3); bis2 = lambda f, a, b: bis1(f, np.full(26, a), np.full(26, b)); ys = bis2(lambda y: B.pillar(bis2(lambda x: -raw(x, y, zz), XA, XB), y, zz), .40, .78)
    xa = bis2(lambda x: -raw(x, ys - .012, zz), XA, XB); pa = np.c_[xa + .016, ys - .004, zz - .004]; xb = np.interp(zz, *B.COLUNA_A) - .004; yb = bis2(lambda y: raw(xb, y, zz), .3, 1.0); pb = np.c_[xb, yb - .020, zz]
    pm = (pa + pb) / 2 + np.c_[np.full(26, .006), np.full(26, -.010), np.full(26, -.004)]; tq = np.linspace(0, 1, 9)[:, None, None]; G = (1 - tq)**2 * pa + 2 * tq * (1 - tq) * (2 * pm - (pa + pb) / 2) + tq**2 * pb; pil = autonormal(G.reshape(-1, 3), np.array([w for i in range(8) for j in range(25) for w in ([i * 26 + j, (i + 1) * 26 + j, (i + 1) * 26 + j + 1], [i * 26 + j, (i + 1) * 26 + j + 1, i * 26 + j + 1])]), 80)
    if (pil.n[:, 1].mean()) > 0: pil = reverse(pil)
    both(k, "structure", getattr(B, "FORRO", "dash_hard"), pil)
    for d, x0, x1 in (("f", X(1.40), X(2.375)), ("r", X(2.44), X(3.215))): xs = np.linspace(x0, x1, 40); zs = B.belt_z(xs) + .004; ysd = bis1(lambda y: raw(xs, y, zs), np.full(40, .4), np.full(40, 1.0)); both(k, f"door_{d}%s", "rubber", sweep(np.c_[xs, ysd - .040 + .028 * (1 - np.clip(np.minimum(xs - x0, x1 - xs) / .07, 0, 1))**2, zs], np.clip(np.minimum(xs - x0, x1 - xs) / .07, .12, 1)**.5, section=np.array([(-.032, -.006), (.032, -.006), (.030, .004), (-.030, .004)]), up=(0, 0, 1)))
    B.teto(k)
    k.tuck(raw, skip=("seat*",)); cola, aba = moldura(lambda x, y, z: .050 + getattr(B, "FOLGA_FORRO", 0) + .030 * step01(.075, .045, dd(x, z)) * step01(.26, .56, np.abs(y))); em_cima, em_baixo = cut(aba, lambda x, y, z: Z(1.02) - z); k.add("structure", "black", cola); k.add("structure", getattr(B, "FORRO", "headliner"), em_cima); k.add("structure", getattr(B, "FORRO", "dash_hard"), em_baixo)      # depois da trava: a aba tem de encostar no vidro
    k.save("interior")
if __name__ == "__main__" and sys.argv[1:] == ["portas"]: k = Kit(); portas(k, vaos()[-1]); k.save("portas_teste")          # só os forros, para acertar o desenho depressa
elif __name__ == "__main__": main(float(sys.argv[1]) if len(sys.argv) > 1 else .014)
