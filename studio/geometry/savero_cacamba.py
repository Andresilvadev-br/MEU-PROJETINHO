"""Caçamba das Saveros: cocho com caixas de roda e piso nervurado, forro da tampa, bordas, grade do vidro, capota marítima e santantônio (Extrema), ganchos e borda preta (Trend)."""
from apoio import *
import savero_body as B_
XF = 2.674 + .000 if B_.TREND else 3.227                      # parede da frente, por dentro
PISO_Z = .615; LARG = .6185 if B_.TREND else .600; X_T = 4.334   # meia largura do piso e face de dentro da tampa
def larg(z): return np.interp(z, [PISO_Z, .80, 1.02, 1.10], [LARG, .624, .630, .634])
def borda(x): return roof_pt(x, np.full(np.shape(x), .668))[..., 2]
def vao(x, y, z):
    """Vazio da caçamba: negativo onde cabe carga."""
    a = np.abs(y); nerv = .0045 * step01(-.35, .35, np.cos(y * 2 * np.pi / .118)) * step01(.55, .52, a) * step01(XF + .05, XF + .11, x) * step01(4.30, 4.25, x)
    f = smax(a - larg(z), PISO_Z + nerv - z, .022); f = smax(f, XF - .03 * (z - 1.0) * 0 - x, .022)
    r = np.sqrt((x - RA)**2 + (z - RW)**2) - .428; cx = smax(smax(r, .486 - a, .030), z - .768, .040); return smax(f, -cx, .020)

def cacamba(k):
    mat = "paint" if B_.TREND else "clad"
    m = mesh(vao, (XF - .02, 0, PISO_Z - .02), (X_T + .02, .68, 1.12), .010 if B_.TREND else .008, half=True); m = cut(m, lambda x, y, z: np.maximum(np.maximum(x - X_T, z - 1.10), raw(x, y, z) + .012), vao)[0]; k.add("body", mat, mirror(refine(reverse(m), lambda x, y, z: -vao(x, y, z), 16., .008, 1)))
    # borda: tampa de plástico que cobre a emenda entre a lataria e o cocho, dos dois lados e na frente
    moldura(k)
    yy = np.linspace(-.60, .60, 40); zf = float(borda(np.array([B_.BX0 + .05]))[0]); k.add("body", "clad", rbox((XF - .012, 0, zf - .012), (.022, .635, .020), .006))
    # tampa por dentro: chapa com nervuras, borda de cima e trincos
    Xi = lambda z: X_T + .004 + .004 * step01(.03, .0, np.abs(z - .845) - .115)
    def g(x, y, z): a = np.abs(y); return np.maximum(smax(polygon(a, z, B_.GATE) + .006, Xi(z) + .0035 * step01(-.3, .3, np.cos(y * 2 * np.pi / .16)) * step01(.52, .49, a) * step01(.70, .72, z) * step01(.98, .96, z) - x, .008), raw(x, y, z) + .009)
    m = mesh(g, (4.28, 0, .60), (4.56, .64, 1.14), .008, half=True); m = cut(m, lambda x, y, z: -(raw(x, y, z) + .013), g)[0]; k.add("tailgate", mat if B_.TREND else "clad", mirror(m))
    zb = np.r_[np.linspace(.642, 1.02, 30), np.linspace(1.03, 1.080, 12)]; yb = np.interp(zb, B_.GATE[1:-2, 1], B_.GATE[1:-2, 0]) + .0042; xb = bis(lambda x: raw(x, yb, zb), np.full(42, 4.20), np.full(42, 4.60)) - .013          # batente: chapa de dentro que liga a parede da caçamba à beirada da tampa e tampa o avesso da lanterna
    A_ = np.c_[np.full(42, X_T - .012), np.minimum(larg(zb) + .002, .640 - .35 * np.maximum(zb - 1.0, 0)), zb]; Bm = np.c_[np.full(42, X_T + .006), np.minimum(yb + .016, larg(zb)), zb]; C_ = np.c_[xb, yb, zb]; P_ = np.stack([A_, Bm, C_], 1); i = np.arange(41); f = np.concatenate([np.r_[np.c_[i * 3 + j, i * 3 + j + 1, i * 3 + j + 4], np.c_[i * 3 + j, i * 3 + j + 4, i * 3 + j + 3]] for j in (0, 1)]); q = autonormal(P_.reshape(-1, 3), f, 50); q = q if q.n[:, 1].mean() < 0 else reverse(q); both(k, "body", mat, q)
    k.add("tailgate", "black", rbox((X_T - .002, 0, 1.005), (.010, .075, .022), .005)); both(k, "tailgate", "metal", rbox((X_T + .012, .545, .955), (.014, .008, .020), .003)); both(k, "body", "metal", rbox((X_T - .006, .606, .955), (.006, .010, .022), .003))
    s_ = lambda x, y, z: np.maximum.reduce(np.broadcast_arrays(4.300 - x, np.abs(y) - .585, np.abs(z - .598) - .012, raw(x, y, z) + .006)); k.add("body", "clad", mirror(mesh(s_, (4.28, 0, .575), (4.50, .60, .62), .005, half=True)))          # soleira que fecha o vão entre o piso e a tampa aberta
    vigia(k); [gancho(k, x) for x in ((2.93, 3.52, 4.10) if B_.TREND else ())]
    capota(k); (defletor if B_.TREND else santantonio)(k)

def moldura(k):
    """Moldura preta fina em cima da borda: vem da cabine, faz a curva do canto e segue sobre a tampa, na mesma altura e espessura. Só a fresta da tampa a corta."""
    from scipy.ndimage import map_coordinates
    gx, gy = np.linspace(B_.XR, 4.300, 150), np.linspace(0, .68, 50); D_ = roof_pt(*np.meshgrid(gx, gy, indexing="ij"))[..., 2]
    def alto(x, y): x = np.minimum(np.broadcast_to(x, np.broadcast(x, y).shape), 4.300); y = np.minimum(np.abs(y), B_.boca_y(x) + .004); return map_coordinates(D_, [(x - gx[0]) / (gx[1] - gx[0]), y / gy[1]], order=1, mode="nearest")
    def M(x, y, z):
        r = raw(x, y, z); d = alto(x, y); dentro = -polygon(x, np.abs(y), B_.CACAMBA) - .0045 - .014 * step01(4.20, 4.29, x)
        return smax(smax(smax(r - .0040, -r - .013, .003), d - .017 - z, .003), np.maximum(np.maximum(dentro, z - d - .011), B_.XR + .006 - x), .003)
    fy = .5672
    F1 = lambda x, y, z: np.maximum(M(x, y, z), np.minimum(fy + .0018 - np.abs(y), x * 0 + 1)); F2 = lambda x, y, z: np.maximum(M(x, y, z), np.abs(y) - fy + .0018)
    lado = mesh(F1, (B_.XR - .01, .54, .99), (4.42, .80, 1.17), .0033); both(k, "body", "clad", refine(lado, F1, 8., .0014, 2))
    tras = mesh(F2, (4.27, 0, 1.06), (4.42, .59, 1.17), .0033, half=True); k.add("tailgate", "clad", mirror(refine(tras, F2, 8., .0014, 2)))

def gancho(k, x):
    y = .652 if x < 3.8 else .636; p = roof_pt(x, y, .008); both(k, "body", "clad", sweep(curve([p + [-.050, 0, -.004], p + [-.030, 0, .022], p + [-.018, 0, .030], p + [.018, 0, .030], p + [.030, 0, .022], p + [.050, 0, -.004]], 4), .0065, 8), rbox(p + [-.048, 0, 0], (.016, .012, .006), .004), rbox(p + [.048, 0, 0], (.016, .012, .006), .004))
    q = np.array([x + .06, larg(.98) - .006, .985]); both(k, "body", "black", rbox(q, (.012, .006, .012), .004))

def vigia(k):
    """Moldura preta da traseira da cabine, barras de proteção do vidro e luz de freio elevada."""
    XR = B_.XR; back = lambda y, z: bis(lambda x: raw(x, y, z), np.full(np.shape(z), XR - .40), np.full(np.shape(z), XR + .30))
    z = np.linspace(1.100, 1.452, 34); y = np.full(34, .50)
    for _ in range(12): xb = back(y * .96, z); y = side_pt(xb - .022, z)[:, 1]      # quina entre a lateral e a parede de trás
    p = np.c_[xb - .012, y - .004, z]; topo = [np.r_[float(back(np.array([q]), np.array([1.452]))[0]) - .016, q, float(roof_pt(float(back(np.array([q]), np.array([1.452]))[0]) - .016, q)[2]) - .010] for q in (.44, .30, .15, 0)]
    a = np.linspace(0, 2 * np.pi, 13)[:-1]; sec = np.c_[.017 * np.sign(np.cos(a)) * np.abs(np.cos(a))**.6, .013 * np.sign(np.sin(a)) * np.abs(np.sin(a))**.6]
    q = curve(np.r_[p[::3], topo], 3); both(k, "body", "clad", sweep(q, 1, section=sec, up=(0, 1, 0)))
    def painel(x, y, z): a = np.abs(y); r = raw(x, y, z); return np.maximum.reduce(np.broadcast_arrays(r - .0035, -r - .004, -polygon(a, z, B_.VIGIA, .001) + .002, XR - .20 - x, 1.100 - z, z - 1.462, a - np.interp(z, [1.1, 1.45], [.655, .530])))      # chapa preta em volta do vidro
    k.add("body", "clad", mirror(mesh(painel, (XR - .22, 0, 1.08), (XR + .06, .70, 1.48), .005, half=True)))
    q = np.array(B_.VIGIA); q[:, 0] = np.maximum(q[:, 0], 0.); q = np.concatenate([np.linspace(a, b, max(2, int(np.linalg.norm(b - a) / .012)), endpoint=False) for a, b in zip(q[:-1], q[1:])] + [q[-1:]]); both(k, "body", "black", sweep(np.c_[back(q[:, 0], q[:, 1]) - .0070, q], .0066, 8))          # borracha no fundo da fresta do vidro
    for z0 in (1.195, 1.305): yb = np.linspace(-.545, .545, 30); xb = back(yb * .9, np.full(30, z0)) + .024 - .030 * (np.abs(yb) / .545)**10; k.add("body", "black", sweep(np.c_[xb, yb, np.full(30, z0)], .0070, 8))
    zb = 1.441; xb = float(back(np.zeros(1), np.array([zb]))[0]); k.add("body", "clad", rbox((xb - .004, 0, zb), (.016, .118, .018), .005)); k.add("body", "light_brake", rbox((xb + .009, 0, zb), (.006, .060, .011), .003)); both(k, "body", "light_dome", rbox((xb + .009, .085, zb), (.006, .022, .011), .003))

LONA = dict(meia=.606 if B_.TREND else .592, x1=4.342, r0=.024, th=.0085)
def meia(x):          # meia largura da lona: perto da tampa ela fecha acompanhando a curva do canto
    return np.minimum(LONA["meia"], B_.boca_y(x) + .004 - .045 * np.clip((np.asarray(x) - 4.262) / .080, 0, 1)**2)
_QX, _QY = np.linspace(B_.BX0 + .02, 4.352, 90), np.linspace(0, .62, 40); _QD = roof_pt(*np.meshgrid(_QX, _QY, indexing="ij"))[..., 2]
def deck(x, y):          # altura da borda da lataria
    from scipy.ndimage import map_coordinates
    x, y = np.broadcast_arrays(np.clip(x, _QX[0], _QX[-1]), np.minimum(np.abs(y), .612)); return map_coordinates(_QD, [np.ravel((x - _QX[0]) / (_QX[1] - _QX[0])), np.ravel(y / _QY[1])], order=1, mode="nearest").reshape(x.shape)
def queda(x, y): return deck(x, .30) - deck(x, y)          # a borda é abaulada: a lona desce com ela para os lados
def zlona(x): return np.interp(x, _ZX, _ZZ)
_ZX = np.r_[np.linspace(B_.BX0 + .06, 4.27, 8), 4.310, 4.356]; _ZZ = np.r_[[float(roof_pt(q, .30)[2]) + .0065 for q in _ZX[:-2]], float(roof_pt(4.310, .3)[2]) + .0075, float(roof_pt(4.350, .3)[2]) + .010]
def capota(k):
    """Capota marítima de enrolar. A lona é uma malha em faixas finas: o jogo a enrola de trás até a cabine seguindo a espiral escrita em tonneau.json.
    Trilhos dos lados e travessa da frente ficam presos na caçamba."""
    import json, os, pathlib
    W, x0, x1 = LONA["meia"], B_.BX0 + .050, LONA["x1"]; nx, ny = int((x1 - x0) / .008) + 1, 25; X_, Y_ = np.linspace(x0, x1, nx), np.linspace(-W, W, ny); no = "tonneau"; k.node(no, (x0, 0, 1.08), "body")
    slat = np.arange(x1 - .070, x0 + .06, -.128)[::-1]; esm = lambda x: np.exp(-(np.min(np.abs(np.asarray(x)[..., None] - slat), -1) / .012)**2)          # a lona marca de leve em cima de cada vareta
    A, B2 = np.meshgrid(X_, Y_, indexing="ij"); q = np.abs(B2) / W; B2 = B2 * (meia(A) / W); coroa = .0075 * (1 - q**4) + .0016 * esm(A) * (1 - q**8); base = zlona(A) - queda(A, B2); alto = base + .0038 + coroa - .0024 * step01(.965, 1.0, q); baixo = base + .0012 + coroa * .9
    def folha(Z, cima): v = np.c_[A.ravel(), B2.ravel(), Z.ravel()]; i = np.arange((nx - 1) * ny).reshape(nx - 1, ny)[:, :-1].ravel(); f = np.r_[np.c_[i, i + ny, i + ny + 1], np.c_[i, i + ny + 1, i + 1]]; return autonormal(v, f if cima else f[:, ::-1], 50)
    def tira(I, J): v = np.r_[np.c_[A[I, J], B2[I, J], alto[I, J]], np.c_[A[I, J], B2[I, J], baixo[I, J]]]; n = len(v) // 2; i = np.arange(n - 1); f = np.r_[np.c_[i, i + 1, i + 1 + n], np.c_[i, i + 1 + n, i + n]]; m = autonormal(v, f, 50); c = m.v.mean(0) - [(x0 + x1) / 2, 0, 1.08]; return m if (m.n.mean(0) @ c) > 0 else reverse(m)
    al = np.arange(nx); aj = np.arange(ny); k.add(no, "clad", folha(alto, True), folha(baixo, False), tira(al, np.zeros(nx, int)), tira(al, np.full(nx, ny - 1)), tira(np.full(ny, nx - 1), aj), tira(np.zeros(ny, int), aj))
    for s in (1, -1):          # bainha costurada nas bordas
        for d in (.0125, .0165): yy = s * (meia(X_) - d); cz = zlona(X_) - queda(X_, yy) + .0038 + .0075 * (1 - (np.abs(yy) / W)**4) + .0006; k.add(no, "black", sweep(np.c_[X_, yy, cz][:-6], .0007, 4))
    for xs in slat:          # varetas chatas de alumínio por baixo, com ponteira de borracha
        Wx = float(meia(xs)); ya = np.linspace(-Wx + .012, Wx - .012, 21); zc = zlona(xs) - queda(xs, ya) + .0012 + .0075 * .9 * (1 - (np.abs(ya) / W)**4) - .0026; k.add(no, "metal", sweep(np.c_[np.full(21, xs), ya, zc], 1, section=np.array([(-.0095, -.0022), (.0095, -.0022), (.0095, .0022), (-.0095, .0022)]), up=(0, 0, 1))); both(k, no, "rubber", rbox((xs, Wx - .008, float(zlona(xs) - queda(xs, Wx)) + .0006), (.0100, .0070, .0028), .0015, 2))
    k.add(no, "clad", sweep(np.c_[np.full(21, x1 + .002), (yb_ := np.r_[-1, -.985, np.linspace(-.955, .955, 17), .985, 1] * (float(meia(x1)) - .003)), zlona(x1) - queda(x1, yb_) + .0045 + .0070 * (1 - np.abs(np.linspace(-1, 1, 21))**4)], np.r_[.30, .75, np.ones(17), .75, .30], section=np.array([(-.012, -.0045), (.009, -.0050), (.012, -.001), (.009, .0036), (-.012, .0030)]), up=(0, 0, 1)))
    # ---------- o que não se mexe: trilho de alumínio de cada lado, travessa da frente e as duas cintas de prender o rolo
    xt = np.r_[np.linspace(x0 - .03, 4.170, 40), 4.232 - .062 * np.cos(np.linspace(.02, 1, 20) * np.pi / 2)]; yi, ye = meia(xt) - .016, np.minimum(.632, B_.boca_y(xt) + .010); ye = yi + (ye - yi) * np.sqrt(np.clip(1 - ((xt - 4.170) / .0625).clip(0)**2, .002, 1)); zt = zlona(xt) - queda(xt, (yi + ye) / 2) + .0004
    v = np.concatenate([np.c_[xt, yi, zt - .024], np.c_[xt, yi, zt], np.c_[xt, ye, zt - .0012], np.c_[xt, ye, zt - .012], np.c_[xt, yi + .004, zt - .012], np.c_[xt, yi + .004, zt - .024]]); i = np.arange(59); f = np.concatenate([np.r_[np.c_[a * 60 + i, b_ * 60 + i, b_ * 60 + i + 1], np.c_[a * 60 + i, b_ * 60 + i + 1, a * 60 + i + 1]] for a, b_ in zip(range(6), (1, 2, 3, 4, 5, 0))]); t_ = lambda e: np.array([(0, 1, 4), (1, 2, 3), (1, 3, 4), (0, 4, 5)]) * 60 + e; f = np.r_[f, t_(0)[:, ::-1], t_(59)]
    m = autonormal(v, f, 40); m = m if (m.n * (m.v - m.v.mean(0)))[:, 2].mean() > 0 else reverse(m); both(k, "body", "black", m)
    k.add("body", "clad", rbox((x0 - .012, 0, float(zlona(x0)) + .003), (.030, W + .020, .010), .005)); both(k, "body", "black", sweep(curve([(x0 + .018, W * .62, float(zlona(x0)) + .006), (x0 + .006, W * .62, float(zlona(x0)) + .016), (x0 - .010, W * .62, float(zlona(x0)) + .0145), (x0 - .032, W * .62, float(zlona(x0)) + .013)], 4), 1, section=np.array([(-.0012, -.013), (.0012, -.013), (.0012, .013), (-.0012, .013)]), up=(0, 1, 0)))
    _qx, _qy = np.linspace(x0, x1 + .014, 40), np.linspace(0, .62, 16)
    (pathlib.Path(__file__).parents[1] / "workspace" / os.environ.get("STUDIO_OBRA", ".") / "tonneau.json").write_text(json.dumps(dict(node=no, pivot=[round(x0, 4), 1.08], x0=round(x0, 4), x1=x1 + .014, z=[[round(float(a), 4), round(float(b), 4)] for a, b in zip(_ZX, _ZZ)], queda=dict(x=[round(float(a), 4) for a in _qx], y=[round(float(a), 4) for a in _qy], v=[[round(float(b), 5) for b in l] for l in queda(*np.meshgrid(_qx, _qy, indexing="ij"))]), r0=LONA["r0"], th=LONA["th"], time=3.2)))

def santantonio(k):
    """Rack do teto que desce em santantônio até a borda da caçamba, com a régua de luz atravessada."""
    Y = spline([(1.80, .500), (2.3, .520), (2.9, .522), (3.25, .530), (3.45, .586), (3.56, .632), (3.70, .652)], False)
    tz = spline([(1.86, 1.436), (1.96, 1.482), (2.10, 1.517), (2.289, 1.541), (2.565, 1.551), (2.841, 1.545), (3.006, 1.535), (3.200, 1.524), (3.30, 1.505), (3.39, 1.453), (3.458, 1.398), (3.527, 1.308), (3.60, 1.208), (3.69, 1.080)], False)
    bz = spline([(3.06, 1.490), (3.12, 1.476), (3.225, 1.452), (3.30, 1.415), (3.38, 1.345), (3.445, 1.270), (3.513, 1.172), (3.555, 1.086)], False)
    def F(x, y, z):
        a = np.abs(y); xc = np.clip(x, 1.84, 3.70); t = tz(xc); rz = _teto(xc); d = z - t; g = np.sqrt(1 + ((tz(xc + .01) - tz(xc - .01)) / .02)**2); pe = np.maximum(step01(2.18, 2.10, x - .4 * (z - rz)), step01(2.99, 3.02, x))
        b = np.where(x < 3.06, (t - .026) * (1 - pe) + (rz - .012) * pe, np.maximum(bz(np.clip(x, 3.06, 3.60)), 1.062)); w = np.interp(x, [1.84, 1.95, 2.9, 3.05, 3.3, 3.7], [.010, .014, .015, .024, .028, .030])
        f = smax(smax(np.abs(a - Y(xc)) - w, d / g, .012), (b - z) / np.interp(x, [3.2, 3.4], [1.05, 1.7]), .008); return smax(f, np.maximum(1.850 - x, np.maximum(x - 3.72, 1.062 - z)), .004)
    xs = np.linspace(1.84, 3.32, 60); _z = roof_pt(np.minimum(xs, 3.27), np.interp(xs, [1.84, 2.3, 3.3], [.50, .515, .515]))[:, 2]; _teto = lambda x: np.interp(x, xs, _z)
    m = mesh(F, (1.82, .44, 1.04), (3.74, .70, 1.58), .0055); m = refine(m, F, 9., .003, 2); arq, res = cut(m, lambda x, y, z: x - 2.985, F); both(k, "body", "rail", arq); both(k, "body", "clad", res)
    # régua atravessada
    def R_(x, y, z): a = np.abs(y); xc = 3.235 - .06 * (a / .5)**2; zc = 1.583 - .052 * (a / .5)**2.6; t = .0125 - .05 * np.maximum(np.abs(x - xc) - .055, 0); r = smax(smax(np.abs(z - zc - .10 * (x - xc)) - t, np.abs(x - xc) - .085, .008), a - .520, .006); pe = smax(smax(np.abs(a - .505) - .024, np.abs(x - 3.175) - .070, .010), np.abs(z - 1.522) - .026, .008); return smin(r, pe, .022)          # pés largos que assentam a régua em cima dos arcos
    k.add("body", "gloss_black", mirror(mesh(R_, (3.05, 0, 1.485), (3.36, .56, 1.61), .0050, half=True)))
def defletor(k):
    """Defletor traseiro do teto da cabine simples, com dois pés (de série na Trend: é ele que dá a altura máxima de 1576 mm da ficha)."""
    X = 2.66
    def R_(x, y, z): a = np.abs(y); xc = X - .035 * (a / .5)**2; zc = 1.558 - .024 * (a / .5)**2.4; f = smax(smax(np.abs(z - zc - .06 * (x - xc)) - .0125, np.abs(x - xc) - .062, .010), a - .515, .010); rz = 1.495; p = smax(smax(np.abs(a - .488) - .017, np.abs(z - 1.520 - np.interp(x, [X - .30, X - .16, X + .02], [-.035, .010, .030])) - .016, .008), np.abs(x - X + .13) - .165, .010); return smin(f, p, .012)
    m = mesh(R_, (X - .32, 0, 1.44), (X + .10, .55, 1.60), .005, half=True); m = cut(m, lambda x, y, z: -raw(x, y, z) - .012, R_)[0]; k.add("body", "clad", mirror(m))
