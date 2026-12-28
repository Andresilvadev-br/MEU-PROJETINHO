"""Interior das Saveiros: cabine de duas portas que acaba na parede da caçamba. Aproveita os métodos do interior comum (medidas da lataria, borrachas, aba do vidro)
e refaz o que lá supõe quatro portas e porta-malas. Cada módulo tem o seu arquivinho savero_interior_*.py, para rodarem em paralelo."""
import sys
from interior import *
import savero_body as B_
T = B_.TREND; X_TRAS = (2.674 if T else 3.227) - .040          # face de dentro da parede de trás da cabine
PORTA = lambda x, z: B.door_f2(x, z, B.FD)

def vidros(x, y, z):
    a = np.abs(y); return np.minimum(np.maximum(np.maximum(polygon(a, z, B.WS, .0), B.pillar(x, y, z)), np.maximum(x - B.WS_X, Z(1.0) - z)), np.maximum(polygon(a, z, B.VIGIA, .001), B.XR - .24 - x))
def meia():
    from scipy.interpolate import RegularGridInterpolator
    gx, gz = np.linspace(1.18, 3.4, 111), np.linspace(.26, 1.47, 118); GX, GZ = np.meshgrid(gx, gz, indexing="ij"); return RegularGridInterpolator((gx, gz), bis1(lambda y: raw(GX, y, GZ), np.full(GX.shape, .40), np.full(GX.shape, .95)), method="linear", bounds_error=False, fill_value=None)

def batentes(k):
    """Vão da porta com espessura: batente na carroceria, quadro interno e caixilho na porta, borrachas, dobradiças e fechadura."""
    half = meia(); dF = PORTA; so_lado = B.so_lado; at = lambda q, t: np.c_[q[:, 0], half(q) - t, q[:, 1]]
    def trilho(q):
        p = at(q, .0285); ok = p[:, 1] + .0285 > B.lado_y(q[:, 0], q[:, 1]) - .0035
        if ok.all(): return [sweep(p, .0052, 8, closed=True, caps=False)]
        i = int(np.where(~ok & np.roll(ok, -1))[0][0]) + 1; p, ok = np.roll(p, -i, 0), np.roll(ok, -i); n = int(np.where(~ok)[0][0]); return [sweep(p[:n], .0052, 8)]
    def ring(x, y, z):
        t, d = -raw(x, y, z), dF(x, z); F = smax(.012 + .020 * step01(.012, -.006, d) - t, t - .074, .008); F = smax(F, -(d + .034), .010); F = smax(F, d - .032, .012)
        F = smax(F, -np.maximum(vidros(x, y, z), x - 2.4), .012); F = np.maximum(F, -(B.quarter(x, z) - .002)); return np.maximum(F, so_lado(x, y, z))
    m = refine(mesh(ring, (1.24, .40, .25), (2.64, B.HW + .0515, 1.46), .0062), ring); trim, m = cut(m, lambda x, y, z: np.minimum(raw(x, y, z) + .050, np.maximum(vidros(x, y, z) - .020, x - 2.4)), ring); qt, m = cut(m, lambda x, y, z: B.quarter(x, z) - .040, ring); (both(k, "structure", "black", qt) if len(qt.f) else None); up, lo = cut(trim, lambda x, y, z: Z(1.02) - z, ring); so, m = cut(m, lambda x, y, z: np.maximum(raw(x, y, z) + .040, z - .60), ring); both(k, "structure", "dash_hard", so); both(k, "structure", "jamb", m); both(k, "structure", "headliner" if T else "headliner_dark", up); both(k, "structure", "dash_hard", lo)
    if not T:          # quadro interno do vidro lateral fixo, para o vidro não terminar no ar
        def aro(x, y, z): t, d = -raw(x, y, z), B.quarter(x, z); return smax(smax(.006 - t, t - .062, .008), np.abs(d - .021) - .025, .006)
        both(k, "structure", "black", mesh(aro, (2.48, .40, .95), (3.16, .80, 1.42), .0065))
    dv = lambda x, z: x - B.DIV[0][0] - B.DIV[0][1] * (z - B.DIV[0][2]); w = lambda x, z: np.maximum(np.maximum(B.dlo(x, z) + .004, dv(x, z) + .004), B.TRI + .005 - x); N = "door_f%s"
    def shell(x, y, z):
        t, q = -raw(x, y, z), dF(x, z); deep = .027 + .027 * step01(-.034, -.054, q) * step01(.965, .925, z - .10 * (x - 2.3)); F = smax(.009 - t, t - deep, .008); F = smax(F, q + .0025, .007); return smax(np.maximum(F, so_lado(x, y, z)), -w(x, z), .007)
    sh = refine(mesh(shell, (1.25, .40, .27), (B.FD[:, 0].max() + .016, B.HW + .0515, 1.44), .0062), shell); lat = half(sh.v[:, [0, 2]]) - sh.v[:, 1]; sh = sh.where((lat - .066 - .05 * step01(.10, .30, sh.v[:, 2] - B.belt_z(sh.v[:, 0])))[sh.f].max(1) < 0)
    cx, sh = cut(sh, lambda x, y, z: np.minimum(np.maximum(raw(x, y, z) + .018, dF(x, z) + .034), np.maximum(B.belt_z(x) - .110 - z, np.maximum(raw(x, y, z) + .007, dF(x, z) + .034 * step01(.0, -.004, z - B.belt_z(x) + .004)))), shell); both(k, N, "jamb", sh); both(k, N, "black", cx)
    lo_, hi_ = (1.20, .27), (2.68, 1.45); both(k, "structure", "rubber", sweep(at(loop(dF, -.036, lo_, hi_), .052), 1, section=np.array([(np.cos(a) * .0085, np.sin(a) * .012) for a in np.linspace(0, 2 * np.pi, 10, endpoint=False)]), closed=True, caps=False, up=(0, 1, 0)))
    both(k, N, "rubber", *trilho(loop(dF, -.017, lo_, hi_)), sweep(at(loop(w, -.001, lo_, hi_), .0170), .0060, 8, closed=True, caps=False)); xh = B.PIV["door_f"][0] - .014
    for zz in (.47, .77):
        yy = float(half([[xh + .02, zz]])[0]); both(k, N, "metal_dark", rbox((xh + .034, yy - .036, zz), (.030, .005, .024), .003)); both(k, "structure", "metal_dark", rbox((xh + .006, yy - .040, zz), (.014, .007, .024), .003), xform(lathe([(0, .030), (.006, .029), (.006, -.029), (0, -.030)], 14, "z"), (xh + .012, yy - .030, zz)))
    xl, zl = B.FECHO["f"]; yl = float(half([[xl, zl]])[0]); both(k, N, "metal_dark", rbox((xl - .020, yl - .030, zl), (.020, .006, .034), .003)); both(k, N, "chrome", rbox((xl - .016, yl - .036, zl), (.010, .003, .010), .002)); xs = xl + .020; both(k, "structure", "chrome", sweep([(xs, yl - .032, zl - .016), (xs, yl - .020, zl - .016), (xs, yl - .020, zl + .016), (xs, yl - .032, zl + .016)], .004, 8))
    k.save("batentes")

def tampas(k):
    """Avesso do capô: painel estampado com nervuras em V e manta."""
    hd = lambda x, y: np.maximum(polygon(x, np.abs(y), B.HOOD, .01), x - B.base_x(y) + .004)
    def hood(x, y, z):
        t, a, d = -raw(x, y, z), np.abs(y), hd(x, y); rib = np.maximum(step01(-.085, -.075, d), step01(.034, .026, np.abs(a - .10 - .42 * (x - .25)) * .92)); F = smax(-.010 - t, t - .011 - .016 * rib, .006); F = smax(F, d + .010, .006); return smax(F, np.maximum(B.HOOD_Z + .012 - z, .05 - x), .004)
    m = refine(mesh(hood, (.02, 0, B.HOOD_Z - .030), (1.13, .76, 1.03), .0062, half=True), hood); pad, m = cut(m, lambda x, y, z: np.maximum(np.maximum(hd(x, y) + .092, .036 - np.abs(np.abs(y) - .10 - .42 * (x - .25)) * .92), raw(x, y, z) + .006), hood)
    k.add("hood", "jamb", mirror(visivel(m))); k.add("hood", "black", mirror(visivel(pad))); k.add("hood", "chrome", sweep([np.array(B.TRINCO) + q for q in ((0, -.022, 0), (0, -.022, -.024), (0, .022, -.024), (0, .022, 0))], .005, 8)); k.save("tampas")

def cabine(k):
    from savero_bancos import frente, traseiro
    for nm, sp in (("seat_f", False), ("seat_sport_f", True)):
        S = seat(True) if sp else frente(T)
        for s, yy in (("l", DY), ("r", -DY)):
            c = (2.115, yy * .972, .572); k.node(nm + s, c); [k.add(nm + s, mt, xform(m if yy > 0 else flip_y(m), c)) for mt, m in S.items() if m is not None]
    if not T: k.node("seat_rear"); [k.add("seat_rear", mt, m) for mt, m in traseiro().items()]
    B.painel(k); k.tuck(raw, skip=("seat*",)); k.save("cabine")

def main(h):
    k = Kit(); half = meia(); dd = PORTA
    vao = lambda g: (lambda x, y, z: np.maximum(np.minimum(dd(x, z) + g, B.quarter(x, z) + .002), .35 - np.abs(y)))
    # ---------- chapa por dentro da lataria, na cor da carroceria: cofre, soleiras e colunas; a caçamba tem o cocho próprio
    out = lambda x, y, z: raw(x, y, z) + .026; m = mesh(out, (.0, 0, .17), (L + .008, B.HW + .0215, 1.54), h, half=True)
    for f in (vao(-.026), vidros, lambda x, y, z: np.maximum(polygon(x, z, B.AF_IN) - .035, .44 - np.abs(y)), lambda x, y, z: np.maximum(polygon(x, z, B.AR_IN) - .035, .44 - np.abs(y)),
              lambda x, y, z: np.maximum(np.maximum(polygon(x, np.abs(y), B.HOOD) - .012, B.HOOD_Z - .09 - z), x - 1.00), lambda x, y, z: np.maximum(x - .62, np.maximum(z - .775, .19 - z)),
              lambda x, y, z: np.maximum(np.maximum(B_.BX0 - .01 - x, .56 - z), np.abs(y) - .690), lambda x, y, z: np.maximum(np.maximum(B.gate(x, y, z) - .02, 4.20 - x), .60 - z), lambda x, y, z: np.maximum(4.20 - x, np.maximum(np.abs(z - B.LANT_Z) - .15, .52 - np.abs(y)))): _, m = cut(m, f, out)
    bv, m = cut(m, lambda x, y, z: np.maximum(vidros(x, y, z) - .045, 1.12 - x), out); k.add("structure", "black", mirror(bv))          # em volta dos vidros a chapa é pintada de preto, como a serigrafia
    cab, m = cut(m, lambda x, y, z: np.maximum(np.maximum(.985 - x, x - X_TRAS - .03), z - np.where(x < 1.35, 1.02, .72)), out); k.add("structure", "jamb", mirror(m)); k.add("structure", "black", mirror(cab), mirror(reverse(Mesh(cab.v - cab.n * .004, cab.f, cab.n))))          # da parede do motor para trás ninguém vê tinta por dentro
    # ---------- forro: teto em cima, plástico embaixo, com parede de trás reta
    inn = lambda x, y, z: smax(raw(x, y, z) + .050 + .030 * step01(.075, .045, dd(x, z)) * step01(.26, .56, np.abs(y)), x - np.interp(z, [.9, 1.10, 1.45], [X_TRAS, X_TRAS, B.XR + .05]), .030)
    m = mesh(inn, (1.14, 0, .28), (B.XR + .02, B.HW - .0185, 1.51), h, half=True)
    for f in (pela_lata(vao(.037)), pela_lata(vidros), lambda x, y, z: x - 1.17): _, m = cut(m, f, inn)
    lo, up = cut(m, lambda x, y, z: z - Z(1.02), inn); k.add("structure", "headliner", mirror(reverse(up))); k.add("structure", "dash_hard", mirror(reverse(lo)))
    k.add("structure", "carpet", rbox((X_TRAS - .012, 0, .72), (.010, .60, .30), .006))
    # ---------- assoalho, túnel e parede corta-fogo; degrau embaixo do banco de trás ou da parede
    x1 = X_TRAS - .02
    def fl(x, y, z):
        f = smin(box(x, y, z, ((1.14 + x1) / 2, 0, .245), ((x1 - 1.14) / 2, .735, .045), .02), box(x, y, z, ((1.17 + x1) / 2, 0, .33), ((x1 - 1.17) / 2, .10, .095), .05), .06)
        return smin(f, box(x, y, z, (2.575, 0, .36), (.065, .66, .10), .03), .04) if T else smin(f, box(x, y, z, (2.90, 0, .355), (.27, .62, .105), .04), .05)
    k.add("structure", "carpet", mesh(fl, (1.12, -.76, .18), (x1 + .02, .76, .52), .016), rbox((1.185, 0, .575), (.02, .70, .33), .01))
    xs = np.linspace(1.30, 2.52, 30); both(k, "structure", "dash_hard", sweep(np.c_[xs, half(np.c_[xs, np.full(30, .36)]) - .095, np.full(30, .335)], 1, section=np.array([(-.030, -.055), (.040, -.055), (.040, .020), (.020, .034), (-.030, .034)]), up=(0, 0, 1)))          # acabamento da soleira
    import porta
    porta.forro(k, "f", half, lambda x: B.belt_z(x) + .006, lambda x, z: smax(PORTA(x, z) + .046, np.interp(z, [.55, .69], [B.FORRO_X, 1.512]) - x, .012), lambda v: .062 + .005 * step01(.10, .02, v) - .004 * step01(.40, .50, v), (B.FORRO_X - .01, 2.575, .78), both)
    xs = np.linspace(1.50, 2.50, 40); zs = B.belt_z(xs) + .004; ysd = bis1(lambda y: raw(xs, y, zs), np.full(40, .4), np.full(40, 1.0)); e = np.clip(np.minimum(xs - 1.50, 2.50 - xs) / .07, 0, 1); both(k, "door_f%s", "black", sweep(np.c_[xs, ysd - .031 + .020 * (1 - e)**2, zs], np.maximum(e, .12)**.5, section=np.array([(-.023, -.006), (.023, -.006), (.021, .003), (-.021, .003)]), up=(0, 0, 1)))
    B.teto(k); k.tuck(raw, skip=("seat*",)); abas(k, dd)
    if not T:          # na Extreme o forro do teto e as colunas são escuros
        for q in ("headliner", "fabric"): k.parts.setdefault(("structure", "headliner_dark"), []).extend(k.parts.pop(("structure", q), []))
    k.save("interior")

def abas(k, dd):
    cola, aba = moldura(lambda x, y, z: .050 + .030 * step01(.075, .045, dd(x, z)) * step01(.26, .56, np.abs(y))); em_cima, em_baixo = cut(aba, lambda x, y, z: Z(1.02) - z); k.add("structure", "black", cola); k.add("structure", "headliner", em_cima); k.add("structure", "dash_hard", em_baixo)
    # o vidro de trás ganha a mesma aba: do vidro até o forro
    g, _ = cut(mesh(raw, (B.XR - .30, 0, 1.02), (B.XR + .08, .70, 1.50), .010, half=True), lambda x, y, z: np.maximum(polygon(np.abs(y), z, B.VIGIA, .001), B.XR - .22 - x), raw); E = boundary(g); u, i = np.unique(E, return_inverse=True); i = i.reshape(E.shape); p = g.v[u]; n = np.tile([.965, 0., .262], (len(u), 1)); N = len(u); v = np.r_[p - n * .0004 + (lambda o: o / np.linalg.norm(o, axis=1)[:, None] * .009)((p - [0, 0, np.ptp(p[:, 2]) / 2 + p[:, 2].min()]) * [0, 1 / .53, 1 / .16]), p - n * .034, p - n * .062 + (p - p.mean(0)) * [0, .05, .06]]; a, b = i.T; f = np.r_[np.c_[a, b, b + N], np.c_[a, b + N, a + N], np.c_[a + N, b + N, b + 2 * N], np.c_[a + N, b + 2 * N, a + 2 * N]]; q = autonormal(v, f, 60); k.add("structure", "black", mirror(q, False), mirror(reverse(q), False))
if __name__ == "__main__": main(float(sys.argv[1]) if len(sys.argv) > 1 else .014)
