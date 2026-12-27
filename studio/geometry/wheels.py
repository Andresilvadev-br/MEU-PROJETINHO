"""Rodas, pneus e freios. Eixo em y, face externa voltada para +y, centro na origem."""
from solids import *
from sdfkit import *

def tire(w=.205, aspect=.55, rim=17, sport=False, seg=264):
    rr = rim * .0254 / 2; R = rr + w * aspect; h = w / 2; sw = h * 1.06
    side = [(rr - .004, .80 * h), (rr + .006, .90 * h), (rr + .016, .93 * h), (rr + .022, .915 * h), (rr + .3 * (R - rr), .99 * sw), (rr + .33 * (R - rr), sw * 1.012), (rr + .36 * (R - rr), sw), (rr + .58 * (R - rr), sw * .995), (rr + .60 * (R - rr), sw * 1.006), (rr + .62 * (R - rr), sw * .99), (R - .020, .93 * h), (R - .010, .885 * h), (R - .004, .81 * h)]
    gr = [.50, .17] if not sport else [.42, .14]; tread = []; y = .78 * h
    for g in gr:
        c = g * h; tread += [(R - .0022 * (y / h)**2, y), (R - .001, c + .0055), (R - .0082, c + .0042), (R - .0082, c - .0042), (R - .001, c - .0055)]; y = c - .012
    half = side + tread + [(R, .006)]; p = np.array(half + [(a, -b) for a, b in half[::-1]]); n = len(p)
    t = np.linspace(0, 2 * np.pi, seg, endpoint=False); I, T = np.meshgrid(np.arange(n), t, indexing="ij"); r, yy = p[I, 0].copy(), p[I, 1]
    k = np.round(T / (2 * np.pi) * seg).astype(int); on = r > R - .0065; diag = (k + np.round(np.abs(yy) / h * 5).astype(int)) % (6 if not sport else 11) == 0
    outer = np.abs(yy) > gr[0] * h + .007; r = np.where(on & diag & (outer | ~np.array(sport)), r - .0055, r)
    m = autonormal(np.stack([r * np.cos(T), yy, r * np.sin(T)], -1).reshape(-1, 3), _grid(n, seg, False, True), 30)
    return m if ((m.v[m.f].mean(1) * [1, 0, 1]) * m.n[m.f].mean(1)).sum() > 0 else Mesh(m.v, m.f[:, ::-1], -m.n)

from solids import _grid

def rim(design, dia=17, w=.165, h=.0025, pcd=.05):
    rr = dia * .0254 / 2; ro = rr + .008; yo = w / 2 + .004
    barrel = lathe([(rr - .004, -yo), (ro, -yo + .002), (ro - .002, -yo + .010), (rr - .010, -yo + .018), (rr - .030, -.030), (rr - .030, .030), (rr - .012, yo - .016), (ro - .002, yo - .009), (ro, yo - .002), (ro - .004, yo), (rr - .006, yo - .001), (rr - .012, yo - .010), (rr - .018, yo - .024), (rr - .036, .026), (rr - .036, -.028), (rr - .014, -yo + .016), (rr - .004, -yo)], 96, angle=30)
    n, tw = {"stock": (5, .20), "lamina": (10, .30), "forged": (7, 0), "quina": (5, 0), "decimo": (5, 0), "losango": (5, 0)}[design]; b0 = np.pi / 5 if design in ("decimo", "losango") else .3; re = rr - (.005 if design in ("stock", "quina", "decimo", "losango") else .012)
    def yface(r): q = np.clip((r - .05) / (re - .05), 0, 1); return .020 + (yo - (.026 if design in ("stock", "quina", "decimo", "losango") else .034)) * (.35 + .65 * q**1.5)
    def spokes(x, y, z):
        r = np.sqrt(x * x + z * z); a = np.arctan2(z, x) - tw * (r / rr)**1.5; s = 2 * np.pi / n; a = (a + s / 2) % s - s / 2; t = r * np.sin(a); q = np.clip((r - .05) / (re - .05), 0, 1)
        yf = .020 + (yo - (.026 if design in ("stock", "quina", "decimo", "losango") else .034)) * (.35 + .65 * q**1.5); at = np.abs(t)
        if design == "stock":     # cinco lâminas largas inclinadas, cada uma com um raio fino ao lado
            th = .030; d = np.minimum(np.abs(t + .016 + .020 * q) - (.0125 + .0290 * q), np.abs(t - .020 - .034 * q) - (.0070 + .0125 * q))
        elif design == "lamina":  # dez lâminas direcionais
            c, hw, th = 0, .0085 + .004 * q, .034; d = at - hw
        elif design == "quina":   # cinco raios em Y de cantos vivos; os braços se encontram perto do aro
            u = r * np.cos(a); hw_ = .0200 + .05 * np.maximum(.105 - r, 0); th = .032; f0, f1 = np.array([.52 * re, 0.]), np.array([.905 * re, .435 * re]); e = f1 - f0; q2 = np.clip(((u - f0[0]) * e[0] + at * e[1]) / (e @ e), 0, 1.2)
            d = np.minimum(np.maximum(at - hw_, u - .60 * re), np.hypot(u - f0[0] - q2 * e[0], at - q2 * e[1]) - (.0195 + .0020 * q2))
        elif design == "decimo":  # dez raios retos em cinco pares que se abrem do cubo ao aro, cada um com aresta no meio
            f0, f1 = np.array([.052, .019]), re * np.array([np.cos(np.pi / 10), np.sin(np.pi / 10)]); e = f1 - f0; g = r * np.cos(a); q2 = np.clip(((g - f0[0]) * e[0] + (at - f0[1]) * e[1]) / (e @ e), 0, 1); dd = np.hypot(g - f0[0] - q2 * e[0], at - f0[1] - q2 * e[1]); d = dd - (.0118 + .0030 * q2); yf = yf - .30 * dd; th = .034
        elif design == "losango": # cinco pares de raios paralelos presos ao cubo por um "V"; braços diagonais fecham losangos com o par vizinho
            g = r * np.cos(a); d = np.full(np.shape(r), 9.); th = .032
            c25, s25 = re * np.cos(np.radians(25)), re * np.sin(np.radians(25))
            for p0, p1, w0, w1 in (((.235 * re, 0.), (.35 * re, .036), .0085, .0085), ((.35 * re, .036), (.985 * re, .0440), .0085, .0090), ((.35 * re, .036), (c25, s25), .0085, .0095)):
                f0, e = np.array(p0), np.array(p1) - np.array(p0); q2 = np.clip(((g - f0[0]) * e[0] + (at - f0[1]) * e[1]) / (e @ e), 0, 1); d = np.minimum(d, np.hypot(g - f0[0] - q2 * e[0], at - f0[1] - q2 * e[1]) - (w0 + (w1 - w0) * q2))
            d = smin(d, np.maximum(.930 * re - r, np.minimum(at - .044, s25 - at + .0)), .004)      # sapatas polidas que unem as pontas no aro
        else:                     # sete raios em Y, forjada
            o = np.clip((q - .48) / .52, 0, 1); c, hw, th = .036 * o**1.1, .0098 - .0012 * q, .030; d = np.abs(at - c) - hw
        F = smax(smax(d, y - yf - .15 * 0, .007), yf - th - y, .006); F = smax(F, r - re - .012, .003)
        F = smin(F, smax(smax(r - .066, y - .034, .008), .004 - y, .006), .012)
        F = smin(F, np.sqrt((np.maximum(np.abs(r - re) - .007, 0))**2 + (y - yf + .014)**2) - .011, .012)
        for i in range(5):        # furos dos parafusos (5x100)
            b = 2 * np.pi * i / 5 + b0; F = smax(F, -np.maximum(np.hypot(x - pcd * np.cos(b), z - pcd * np.sin(b)) - .0115, .016 - y), .003)
        return smax(F, -(np.maximum(r - .029, .028 - y)), .003)
    m = mesh(spokes, (-ro, .0, -ro), (ro, yo + .004, ro), h)
    face, rest = cut(m, lambda x, y, z: yface(np.hypot(x, z)) - (.0062 if design == 'decimo' else .0024) - y, spokes); cap = lathe([(0, .033), (.022, .033), (.0275, .031), (.028, .026)], 40); hubm = []
    for i in range(5):
        b = 2 * np.pi * i / 5 + b0; hubm.append(xform(lathe([(0, .030), (.0065, .030), (.0085, .028), (.0088, .012)], 6, angle=20), (pcd * np.cos(b), 0, pcd * np.sin(b))))
    return dict(face=face, pocket=merge(rest, barrel), cap=cap, bolts=merge(*hubm))

def disc(d=.276, th=.024, hat=.075):
    r = d / 2; y0 = -.010; p = [(hat, .012), (hat, y0 + th / 2), (r - .002, y0 + th / 2), (r, y0 + th / 2 - .002)]
    m = [lathe([(0, .013), (hat - .004, .013), (hat, .010), (hat, y0 + th / 2), (r - .0015, y0 + th / 2), (r, y0 + th / 2 - .0015), (r, y0 + .005), (r - .02, y0 + .004), (r - .02, y0 - .004), (r, y0 - .005), (r, y0 - th / 2 + .0015), (r - .0015, y0 - th / 2), (hat - .02, y0 - th / 2)], 72, angle=25)]
    for i in range(36):
        a = 2 * np.pi * i / 36; m.append(xform(rbox((r - .016, y0, 0), (.014, .0055, .0016), .0008, 1), rot=("y", np.degrees(a))))
    return merge(*m)

def drum(d=.203):
    """Tambor de freio: copo com nervura na borda, dois furos de saque na face e o cubo no centro."""
    r = d / 2 + .010; return merge(lathe([(0, .014), (.034, .014), (.036, .012), (.036, .0085), (r - .014, .0070), (r - .004, .0040), (r, -.002), (r, -.026), (r + .004, -.028), (r + .004, -.033), (r, -.035), (r + .002, -.040), (r - .003, -.041)], 80, "y", angle=28), *[xform(rbox((r + .0005, -.014, 0), (.0022, .011, .0022), .0010, 1), rot=("y", a)) for a in np.arange(0, 360, 12)])

def caliper(d=.276, big=0, h=.0042):
    r = d / 2; hw = [.62, .72, .95][big]; dep = [.036, .040, .045][big]
    def F(x, y, z):
        R = np.sqrt(x * x + z * z); a = np.arctan2(z, x); t = a * r
        f = smax(smax(np.abs(R - r + .020) - .034, np.abs(a) * r - hw * r * .55, .016), np.abs(y + .010) - dep, .014)
        f = smax(f, -(np.maximum(np.abs(y + .010) - .0155, R - r - .004)), .003)
        for s in (-1, 1):
            f = smin(f, np.sqrt((R - r + .022)**2 + (t - s * .027)**2 + (np.maximum(np.abs(y + .010) - dep, 0))**2 * 1.4) - .019, .008)
        return smax(f, -(np.sqrt((R - r - .012)**2 + (y + .010)**2) - .012 + .4 * np.maximum(np.abs(t) - .02, 0)), .004)
    return mesh(F, (.02, -.07, -.13), (r + .03, .05, .13), h)

def main():
    from corpo import B
    k = Kit(); R = getattr(B, "RODAS", dict(pneus=(("205_55_17", .205, .55, 17, 0), ("215_50_17", .215, .50, 17, 1), ("215_45_18", .215, .45, 18, 1), ("225_45_18", .225, .45, 18, 1)), aros=(("stock", "stock", 17, .165), ("lamina", "lamina", 18, .190), ("forged", "forged", 18, .203)), discos=(.276, .312, .345), esp=.024, tras=(.230, .010), furo=.05))
    for nm, w, a, r, s in R["pneus"]: k.add("tire_" + nm, "rubber", tire(w, a, r, bool(s)))
    for nm, d, dia, w in R["aros"]:
        p = rim(d, dia, w, pcd=R["furo"]); n = "rim_" + nm; k.add(n, "rim_face", p["face"]); k.add(n, "rim_pocket", p["pocket"]); k.add(n, "emblem", p["cap"]); k.add(n, "chrome", p["bolts"])
    for i, (nm, d) in enumerate(zip(("stock", "sport", "race"), R["discos"])):
        k.add("disc_" + nm, "disc", disc(d, R["esp"] + .002 * i)); k.add("caliper_" + nm, "caliper", caliper(d, i))
    if R.get("tambor"): k.add("disc_rear", "disc", drum(R["tras"][0])); k.add("caliper_rear", "metal_dark", xform(lathe([(.030, -.050), (R["tras"][0] / 2 + .008, -.050), (R["tras"][0] / 2 + .011, -.046), (R["tras"][0] / 2 + .009, -.042), (.030, -.042)], 64, "y"), (0, 0, 0)))
    else: k.add("disc_rear", "disc", disc(*R["tras"])); k.add("caliper_rear", "caliper", caliper(R["tras"][0], 0))
    k.save("wheels")
if __name__ == "__main__": main()
