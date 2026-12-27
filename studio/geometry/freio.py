"""Projetinho Wheel Studio — discos, tambores e pinças. Mesmo eixo da roda (y para fora); ym é o plano em que a roda encosta no cubo."""
import numpy as np
from sdfkit import Mesh, merge, smax, smin, box, cyl, mesh, polygon
from solids import torno as lathe, rbox, xform, sweep
CAMP = .046                                    # do plano da roda ao meio do disco

def disco(d, esp, ym, vent=True, furos=5, pcd=.05, chapeu=None, tipo="liso"):
    r, y0, ch = d / 2, ym - CAMP, chapeu or min(.078, d / 2 - .056); e = esp / 2; ri = ch + .010; p = (e * .36 if vent else e); out = {}; t = lambda q, seg=144, a=30: lathe(q, seg, "y", angle=a)
    def pista(s):
        a, b = y0 + s * e, y0 + s * (e - p); q = [(ri - .004, a - s * .0004), (ri, a), (r - .0012, a), (r, a - s * .0010), (r, b)] + ([(r - .0006, b - s * .0002), (ri + .004, b)] if vent else []); return t(q)
    out["disc"] = merge(pista(1), pista(-1))
    hat = [(.0290, ym - .0005), (ch - .010, ym - .0005), (ch - .0065, ym - .0014), (ch - .0050, ym - .0050), (ch - .0015, y0 + e + .006), (ch + .0015, y0 + e + .0018), (ri - .004, y0 + e - .0004)]; G = [t(hat), t([(.0290, ym - .0005), (.0290, ym - .012)]), t([(ch - .010, y0 - e), (ri - .004, y0 - e + .0004)])]
    # cubo de roda que centraliza, com tampa do rolamento, e furos da fixação
    G.append(t([(1e-4, ym + .009), (.012, ym + .0088), (.0225, ym + .0075), (.0262, ym + .0060), (.0270, ym + .0045), (.0270, ym - .004)], 64)); H = []
    if vent:
        n = 38
        for i in range(n): a = 360. * i / n; G.append(xform(xform(rbox((r - .021, 0, 0), (.0195, max(e - p, .001), .0019), .0012, 1), (0, y0, 0)), rot=("y", a)))
    if tipo != "liso":                             # riscos e furos de alívio, escuros e rentes à pista
        for i in range(8 if tipo == "riscado" else 6):
            for s in (1, -1): H.append(sweep([((ri + .008 + (r - ri - .014) * u) * np.cos(b), y0 + s * (e + .00005), (ri + .008 + (r - ri - .014) * u) * np.sin(b)) for u in np.linspace(0, 1, 9) for b in [2 * np.pi * i / (8 if tipo == "riscado" else 6) + u * .55]], 1, section=np.array([(-.0011, -.0003), (.0011, -.0003), (.0011, .0002), (-.0011, .0002)]), up=(0, 1, 0)))
        if tipo == "furado":
            for i in range(24):
                for j in range(3): a = 2 * np.pi * (i + j * .33) / 24; q = ri + .012 + (r - ri - .022) * j / 2; [H.append(xform(lathe([(1e-4, s * .0002), (.0026, s * .0002), (.0028, 0)], 14, "y"), (q * np.cos(a), y0 + s * e, q * np.sin(a)))) for s in (1, -1)]
    out["disc_hat"] = merge(*G)
    if H: out["black"] = merge(*H)
    return out

def tambor(d, ym):
    r = d / 2 + .010; y = lambda q: ym - q; m = lathe([(.0290, y(.0005)), (r - .022, y(.0005)), (r - .012, y(.0030)), (r - .004, y(.0085)), (r, y(.0150)), (r, y(.0400)), (r + .0035, y(.0415)), (r + .0035, y(.0450)), (r, y(.0465)), (r, y(.0510)), (r + .0040, y(.0525)), (r + .0040, y(.0575)), (r - .003, y(.0590))], 128, "y", angle=28)
    al = [xform(rbox((r + .0004, y(.0275), 0), (.0018, .0115, .0021), .0010, 1), rot=("y", a)) for a in np.arange(0, 360, 10)]; cubo = lathe([(1e-4, ym + .009), (.012, ym + .0088), (.0225, ym + .0075), (.0262, ym + .0060), (.0270, ym + .0045), (.0270, ym - .004)], 64, "y"); sa = [xform(lathe([(1e-4, 0), (.0038, 0), (.0042, .0004)], 16, "y"), (.040 * np.cos(a), ym - .0003, .040 * np.sin(a))) for a in (.9, .9 + np.pi)]
    esp = lathe([(.030, y(.066)), (r + .002, y(.066)), (r + .006, y(.063)), (r + .006, y(.056))], 96, "y"); return {"disc_hat": merge(m, *al, cubo), "black": merge(*sa)}, {"metal_dark": esp}

def pinca(d, esp, ym, tipo="flutuante", h=.0020):
    """flutuante: êmbolo único atrás e dois dedos na frente, com suporte, pinos-guia, pastilhas e mangueira. fixa4 e fixa6: monobloco de competição."""
    r, y0, e = d / 2, ym - CAMP, esp / 2; out = {}; pol = lambda x, z: (np.hypot(x, z), np.arctan2(z, x) * r)
    if tipo == "flutuante":
        def F(x, y, z):
            R, t = pol(x, z); u = y - y0; L = .056
            f = smax(smax(np.abs(R - (r - .016)) - .030, np.abs(t) - L - .10 * np.minimum(R - r, 0), .012), np.maximum(u - e - .0265, -e - .030 - u), .008); f = smax(f, -np.maximum(np.abs(u) - e - .0110, R - r - .0035), .003)
            f = smax(f, -np.maximum(np.maximum(np.abs(t) - .021, np.abs(u) - .0135), r - .008 - R), .004)          # janela de inspeção em cima
            f = smax(f, -np.maximum(np.maximum(np.abs(t) - .016, r - R - .060), np.maximum(R - r + .012, e - u)), .005)   # vão entre os dois dedos
            f = smin(f, smax(np.sqrt((R - r + .030)**2 + t * t) - .0305, np.maximum(-e - .056 - u, u + e + .012), .005), .007)
            for s in (1, -1): f = smin(f, smax(np.sqrt((R - r + .012)**2 + (t - s * .067)**2) - .0120, np.maximum(-e - .030 - u, u + e + .016), .004), .008)
            return smax(f, -(np.sqrt((R - r + .030)**2 + t * t + ((u + e + .060) * 1.0)**2) - .0125), .003)
        out["caliper"] = mesh(F, (r - .075, y0 - e - .062, -.105), (r + .022, y0 + e + .032, .105), h)
        G = []; pt = lambda R, t, u: np.array([R * np.cos(t / r), y0 + u, R * np.sin(t / r)])
        for s in (1, -1):
            G.append(sweep([pt(r - .012, s * .067, -e - .014), pt(r - .012, s * .067, e + .010)], .0065, 14)); G.append(sweep([pt(r - .012, s * .067, -e - .040), pt(r - .012, s * .067, -e - .030)], .0085, 6))
            G.append(sweep([pt(r - .030, s * .070, -e - .020), pt(r + .003, s * .074, -e - .018), pt(r + .008, s * .074, 0), pt(r + .003, s * .074, e + .018), pt(r - .040, s * .070, e + .018)], .0062, 10))
        G.append(sweep([pt(r - .034, -.070, e + .018), pt(r - .034, 0, e + .0195), pt(r - .034, .070, e + .018)], .0050, 10)); out["metal_dark"] = merge(*G)
        out["rubber_part"] = merge(*[sweep([pt(r - .012, s * .067, -e - .015 + .002 * i), pt(r - .012, s * .067, -e - .0142 + .002 * i)], .0098, 16) for s in (1, -1) for i in range(5)], sweep([pt(r - .012, .020, -e - .050), pt(r + .004, .045, -e - .085), pt(r - .010, .075, -e - .120), pt(r - .060, .085, -e - .150)], .0050, 10))
    else:
        k = 3 if tipo == "fixa6" else 2; L = .088 if k == 3 else .072
        def F(x, y, z):
            R, t = pol(x, z); u = y - y0; f = smax(smax(np.abs(R - (r - .018)) - .034, np.abs(t) - L - .12 * np.minimum(R - r, 0), .016), np.abs(u) - e - .034, .012); f = smax(f, -np.maximum(np.abs(u) - e - .0105, R - r - .004), .003)
            for s in (1, -1): f = smax(f, -smax(smax(np.abs(t - s * L * .42) - L * .27, np.abs(u) - .0150, .004), r - .006 - R, .004), .003)
            for i in range(k):
                tt = (i - (k - 1) / 2) * L * (1.10 if k == 2 else .74); f = smin(f, smax(np.sqrt((R - r + .024)**2 + (t - tt)**2) - (.0205 if k == 2 else .0185), np.abs(u) - e - .0385, .003), .005); f = smax(f, -(smax(np.abs(np.sqrt((R - r + .024)**2 + (t - tt)**2) - .0135) - .0008, e + .0372 - np.abs(u), .001)), .001)
            return smax(f, -smax(np.abs(R - r - .006) - .0022, e + .0325 - np.abs(u), .002), .002)
        out["caliper"] = mesh(F, (r - .085, y0 - e - .042, -.125), (r + .024, y0 + e + .042, .125), h); pt = lambda R, t, u: np.array([R * np.cos(t / r), y0 + u, R * np.sin(t / r)])
        out["metal_dark"] = merge(*[sweep([pt(r - .002, s * L * .42, -.016), pt(r - .002, s * L * .42, .016)], .0030, 10) for s in (1, -1)], *[sweep([pt(r + .008, s * (L - .010), -e - .036), pt(r + .008, s * (L - .010), e + .036)], .0045, 6) for s in (1, -1)]); out["rubber_part"] = sweep([pt(r - .012, .020, -e - .034), pt(r + .004, .045, -e - .070), pt(r - .010, .075, -e - .110), pt(r - .060, .085, -e - .150)], .0050, 10)
    lp = .050 if tipo == "flutuante" else L * .82; q = []
    for s in (1, -1): q.append(mesh(lambda x, y, z: smax(smax(np.abs(np.hypot(x, z) - r + .027) - .0245, np.abs(np.arctan2(z, x) * r) - lp, .004), np.abs(y - y0 - s * (e + .0058)) - .0050, .0015), (r - .056, y0 - e - .014, -.10), (r + .004, y0 + e + .014, .10), .0024))
    out["pad"] = merge(*q)
    # chapa de proteção atrás do disco e ponta de eixo
    a0 = np.radians(38); esc = lathe([(.040, y0 - e - .010), (r - .012, y0 - e - .013), (r - .004, y0 - e - .009)], 90, "y", arc=2 * np.pi - 2 * a0); esc = xform(esc, rot=("y", -np.degrees(a0))); esc = merge(esc, Mesh(esc.v, esc.f[:, ::-1], -esc.n)); eixo = lathe([(.041, y0 - e + .002), (.041, y0 - e - .030), (.034, y0 - e - .036), (.034, y0 - e - .060), (1e-4, y0 - e - .060)], 48, "y"); out["metal_dark"] = merge(out["metal_dark"], esc, eixo); return out
