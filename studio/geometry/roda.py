"""Projetinho Wheel Studio — núcleo das rodas. Tudo sai de números: a ficha em studio/rodas/<id>.json descreve o desenho e este
arquivo devolve a malha. Eixo da roda em y (+y = lado de fora), origem no plano central da tala, medidas em metros.

Os raios são "traços" dentro de uma fatia da roda. Cada ponto é [raio, desvio lateral] em fração do raio do aro."""
import numpy as np
from skimage import measure
from sdfkit import Mesh, merge, smax, smin, step01, cut
from solids import torno as lathe, sweep, rbox, xform, autonormal, _grid

IN = .0254
PADRAO = dict(
    n=5, fase=90.0, aro=17, tala=7.0, et=45, furos=[5, 100], cubo=57.1,
    concavidade=.020, perfil=1.6, recuo=.011, espessura=.030, arredonda=.0045, saida=.16, fusao=.006, fusao2=.010, curva=0.0, largura=1.0, r_raio=.985,
    cubo_r=.200, tracos=[dict(p=[[.10, 0], [.98, 0]], w=[.05, .06])],
    anel=dict(larg=.030, desce=.0, esp=.012), chanfro=.0022, face="rim_face", fundo="rim_pocket", tambor="rim_barrel",
    calota=dict(r=.0290, letra="", moldura=1), parafuso=dict(af=.017, alt=.013, cor="chrome", poço=.0125), bico=1, peso=1)


def ficha(d):
    """Completa a ficha com os valores padrão e confere os limites que fariam uma roda impossível."""
    f = {**PADRAO, **d}
    for k in ("anel", "calota", "parafuso"): f[k] = {**PADRAO[k], **d.get(k, {})}
    lim = dict(n=(3, 20), aro=(13, 24), tala=(4, 13), et=(-40, 65), concavidade=(-.01, .075), espessura=(.012, .06), largura=(.4, 2.2), curva=(-60, 60), arredonda=(.001, .012), perfil=(.5, 5))
    for k, (a, b) in lim.items():
        if not a <= f[k] <= b: raise SystemExit(f"{k}: {f[k]} fora do limite ({a} a {b})")
    f["n"] = int(f["n"]); f["furos"] = [int(f["furos"][0]), float(f["furos"][1])]      # a janela do Studio grava tudo como número com vírgula
    f["rr"] = f["aro"] * IN / 2; f["yt"] = f["tala"] * IN / 2                         # raio do assento do talão e meia tala
    f["yl"] = f["yt"] + .0105 - f["recuo"]; f["yh"] = f["yl"] - f["concavidade"]       # face junto ao aro e junto ao cubo
    f["ym"] = f["et"] * .001                                                           # plano que encosta no cubo do carro
    f["yh"] = max(f["yh"], f["ym"] + .013)
    f["pcd"] = f["furos"][1] * .0005
    return f


def _traco(u, t, p, w):
    """Distância ao traço, com a largura variando ao longo dele, e distância à linha do meio."""
    d = np.full(np.shape(u), 9.0); c = d.copy()
    for i in range(len(p) - 1):
        a, e = p[i], p[i + 1] - p[i]; L = max(e @ e, 1e-12)
        q = np.clip(((u - a[0]) * e[0] + (t - a[1]) * e[1]) / L, 0, 1); m = np.hypot(u - a[0] - q * e[0], t - a[1] - q * e[1])
        k = m - (w[i] + (w[i + 1] - w[i]) * q); j = k < d; d = np.where(j, k, d); c = np.where(j, m, c)
    return d, c


class Roda:
    def __init__(s, d):
        s.f = f = ficha(d); s.rr = f["rr"]; s.re = f["r_raio"] * s.rr; s.T = []
        for q in f["tracos"]:
            p = np.array(q["p"], float) * s.rr; w = np.array(q["w"], float) * s.rr * .5 * f["largura"]
            w = np.interp(np.linspace(0, 1, len(p)), np.linspace(0, 1, len(w)), w)
            for sg in ((1, -1) if q.get("espelho") else (1,)): s.T.append((p * [1, sg], w, q))

    def _chao(s, r):
        f = s.f; r0 = f["cubo_r"] * s.rr; q = np.clip((r - r0) / (s.re - r0), 0, 1); return f["yh"] + (f["yl"] - f["yh"]) * q**f["perfil"]

    def _plano(s, x, z):
        """Parte que só depende da vista de frente: para cada traço, distância e altura da face."""
        f = s.f; r = np.hypot(x, z); a = np.arctan2(z, x) - np.radians(f["fase"]) - np.radians(f["curva"]) * np.clip(r / s.rr, 0, 1.2)**1.4
        sec = 2 * np.pi / f["n"]; a = (a + sec / 2) % sec - sec / 2; y0 = s._chao(r); out = []
        for p, w, q in s.T:
            d = np.full(np.shape(r), 9.0); c = d.copy()
            for k in (-1, 0, 1):
                dk, ck = _traco(r * np.cos(a + k * sec), r * np.sin(a + k * sec), p, w); j = dk < d; d = np.where(j, dk, d); c = np.where(j, ck, c)
            plano = (q.get("alt", 0.), bool(q.get("pintado"))) if not q.get("vinco") else None; j = next((i for i, o in enumerate(out) if plano and o[3] == plano), -1)
            if j >= 0: out[j] = (smin(out[j][0], d, f["fusao2"]), *out[j][1:])      # traços da mesma altura viram um desenho só: a face fica plana, sem calombo na junta
            else: out.append((d, y0 + q.get("alt", 0.) - q.get("vinco", 0.) * (np.sqrt(c * c + .0022**2) - .0022), q, plano))
        return r, a, y0, out

    def campo(s, x, y, z):
        f = s.f; r, a, y0, tr = s._plano(x, z); rb = f["arredonda"]; F = None; th = f["espessura"]
        for d, yf, q, _ in tr:
            g = smax(d - f["saida"] * np.maximum(yf - y, 0) * .5, y - yf, rb); g = smax(g, yf - th * q.get("esp", 1.) - y, .005); g = np.maximum(g, r - s.rr + .001)
            F = g if F is None else smin(F, g, f["fusao"])
        # cubo: prato que recebe os parafusos e encosta no carro
        rc = f["pcd"] + .0165; hub = smax(smax(r - rc - .10 * np.maximum(f["yh"] - y, 0), y - f["yh"] - .0005, .006), f["ym"] - y, .002); F = smin(F, hub, .010)
        # anel que recebe a ponta dos raios e morre dentro do tambor
        n = f["anel"]; ya = f["yl"] - n["desce"] - .0 - n.get("incl", 0.) * (s.rr - r); ra = s.rr * (1 - n["larg"]); F = smin(F, smax(smax(smax(ra - r, y - ya, .0035), ya - n["esp"] - y, .004), r - s.rr + .0005, .001), .007)
        for i in range(f["furos"][0]):
            b = np.radians(f["fase"] + f.get("furo_giro", 180. / f["furos"][0])) + 2 * np.pi * i / f["furos"][0]; q = np.hypot(x - f["pcd"] * np.cos(b), z - f["pcd"] * np.sin(b)); yb = f["ym"] + .0085
            F = smax(F, -np.maximum(q - f["parafuso"]["poço"] - .06 * np.maximum(y - yb, 0), yb - y), .0025); F = np.maximum(F, -(q - .0075))
        return smax(F, -(r - f["calota"]["r"] - .0006), .0016)

    def marca(s, x, y, z):
        """Negativo onde a ferramenta de diamante passou: topo dos raios, para dentro do chanfro."""
        r, a, y0, tr = s._plano(x, z); b = s.f["chanfro"]; D = None
        for d, yf, q, _ in tr:
            if q.get("pintado"): continue
            g = np.maximum(d + b, yf - .0042 - y); D = g if D is None else np.minimum(D, g)
        if s.f["anel"].get("face"):
            n = s.f["anel"]; ya = s.f["yl"] - n["desce"] - n.get("incl", 0.) * (s.rr - r); D = np.minimum(D, np.maximum(np.maximum(s.rr * (1 - n["larg"]) - r + b, r - s.rr + .003), ya - .0042 - y))
        D = np.maximum(D, r - s.re * .990); return np.maximum(D, s.f["calota"]["r"] + .0035 - r)

    def normais(s, v, F=None, e=5e-4):
        F = F or s.campo; g = np.stack([F(*(v + d).T) - F(*(v - d).T) for d in np.eye(3) * e], -1); return g / np.maximum(np.linalg.norm(g, axis=1, keepdims=True), 1e-9)

    def raios(s, h=.0015):
        """Marching cubes sobre a roda inteira; a vista de frente é calculada uma vez só e reaproveitada em cada fatia de profundidade."""
        R = s.rr + .003; ax = np.arange(-R, R + h, h); X, Z = np.meshgrid(ax, ax, indexing="ij"); y0 = s.f["ym"] - .012; ys = np.arange(min(y0, s.f["yh"] - .045), s.f["yt"] + .014, h); V = np.empty((len(ax), len(ys), len(ax)), "f4"); D = s._plano(X, Z); guarda = s._plano; s._plano = lambda x, z: D
        try:
            for j, y in enumerate(ys): V[:, j] = s.campo(X, y, Z)
        finally: s._plano = guarda
        v, f, _, _ = measure.marching_cubes(V, 0.); v = v * h + [ax[0], ys[0], ax[0]]
        for _ in range(3): g = np.stack([s.campo(*(v + d).T) - s.campo(*(v - d).T) for d in np.eye(3) * 5e-4], -1) / 1e-3; v = v - np.clip(s.campo(*v.T) / np.maximum((g * g).sum(1), .2), -h * .6, h * .6)[:, None] * g
        m = Mesh(v, f, s.normais(v)); fn = np.cross(m.v[f[:, 1]] - m.v[f[:, 0]], m.v[f[:, 2]] - m.v[f[:, 0]])
        if (fn * m.n[f].mean(1)).sum() < 0: m = Mesh(m.v, f[:, ::-1], m.n)
        return m

    def tambor(s, seg=192):
        """Perfil J: aba, assento do talão, ressalto de segurança e canal central. Superfície torneada, círculo perfeito."""
        rr, w = s.rr, s.f["yt"]; e = .0052
        def lado(q): return [(rr + .0005, q * (w - .018)), (rr + .0012, q * (w - .004)), (rr + .0030, q * (w - .0010)), (rr + .0115, q * (w + .0002)), (rr + .0148, q * (w + .0018)), (rr + .0166, q * (w + .0046)), (rr + .0171, q * (w + .0070)), (rr + .0164, q * (w + .0092)), (rr + .0146, q * (w + .0104)), (rr + .0120, q * (w + .0105)), (rr + .0060, q * (w + .0098)), (rr + .0020, q * (w + .0080)), (rr - .0015, q * (w + .0040)), (rr - .0040, q * (w - .0040)), (rr - .0052, q * (w - .018))]
        fora, dentro = lado(1), lado(-1); canal = rr - .0185
        ext = [(rr + .0022, w - .023), (rr - .0005, w - .029), (canal + .002, w - .043), (canal, w - .050), (canal, -w * .10), (canal + .002, -w * .10 - .008), (rr - .0015, -w + .040), (rr + .0018, -w + .024)]; inte = [(rr - .0062, -w + .030), (canal - e + .001, -w * .10 - .016), (canal - e, -w * .10), (canal - e, w - .054), (canal - e + .002, w - .044), (rr - .0070, w - .030)]
        p = dentro[::-1][-1:] + dentro[1:] + inte + fora[::-1] + ext; return lathe(p, seg, "y", closed=True, angle=32)

    def parafusos(s):
        f = s.f; b = f["parafuso"]; af, h = b["af"] / 2, b["alt"]; y0 = f["ym"] + .0085; N = 48; t = np.arange(N) * 2 * np.pi / N; hexa = lambda k: af / np.cos((t + np.pi / 6) % (np.pi / 3) - np.pi / 6) * k; circ = lambda r: np.full(N, r)
        P = [(circ(.0110), 0), (circ(.0118), .0008), (circ(.0114), .0022), (np.minimum(hexa(1.0), af * 1.12), .0032), (np.minimum(hexa(1.0), af * 1.12), h - .0022), (np.minimum(hexa(.985), af * 1.05), h - .0008), (circ(af * .93), h), (circ(af * .55), h - (.0012 if b.get("oco") else -.0008)), (circ(1e-4), h - (.0030 if b.get("oco") else -.0012))]
        V = np.concatenate([np.stack([r * np.cos(t), np.full(N, y), r * np.sin(t)], -1) for r, y in P]); m = autonormal(V, _grid(len(P), N, False, True)[:, ::-1], 26)
        if (m.n[:, 1] * 1).sum() < 0: m = Mesh(m.v, m.f[:, ::-1], -m.n)
        return merge(*[xform(m, (f["pcd"] * np.cos(a), y0, f["pcd"] * np.sin(a))) for a in np.radians(f["fase"] + f.get("furo_giro", 180. / f["furos"][0])) + 2 * np.pi * np.arange(f["furos"][0]) / f["furos"][0]])

    def calota(s):
        c = s.f["calota"]; r = c["r"]; y = s.f["yh"] + c.get("alt", -.0005); out = {"rim_cap": lathe([(1e-4, y + .0012), (r * .45, y + .0010), (r * .70, y + .0002), (r * .74, y - .0006), (r * .80, y - .0006), (r * .86, y + .0006), (r - .0012, y), (r, y - .0014), (r, y - .012)], 72, "y", angle=30)}
        e = []
        if c.get("moldura"): e.append(lathe([(r * .735, y - .0008), (r * .75, y + .0006), (r * .79, y + .0006), (r * .805, y - .0008)], 72, "y", angle=40))
        for q in MARCAS.get(c["letra"], ()): e.append(sweep([(-u * r * .5, y + .0016, v * r * .5) for u, v in q], r * .050, 10, up=(0, 1, 0)))
        if e: out["emblem"] = merge(*e)
        return out

    def miudos(s):
        """Bico do pneu e contrapesos de balanceamento."""
        f = s.f; out = {}; sec = 360. / f["n"]
        if f["bico"]:
            a = np.radians(f["fase"] + f.get("bico_giro", sec / 2)); r0 = s.rr - .016; y0 = f["yt"] - .012; m = lathe([(.0060, -.010), (.0062, .000), (.0050, .003), (.0044, .016), (.0040, .018)], 20, "y"); t = lathe([(.0040, .017), (.0046, .0175), (.0046, .0275), (.0038, .029), (1e-4, .0292)], 18, "y")
            g = lambda q: xform(xform(xform(q, rot=("z", -18)), (r0, y0, 0)), rot=("y", -np.degrees(a))); out["rubber_part"] = g(m); out["alu"] = g(t)
        if f["peso"]:
            c = s.rr - .0185 - .0052 - .0022; W = []
            for i in range(5): W.append(xform(xform(rbox((0, 0, 0), (.0020, .0085, .0088), .0012, 2), (c, -f["yt"] * .35, 0)), rot=("y", 40 + i * 4.6)))
            out["alu"] = merge(out["alu"], *W) if "alu" in out else merge(*W)
        return out

    def tudo(s, h=.0015):
        """Todas as partes: material -> malha."""
        f = s.f; m = s.raios(h); P = {}
        if f["face"] != f["fundo"]: P[f["face"]], m = cut(m, s.marca, s.campo)
        P[f["fundo"]] = m; t = s.tambor()
        if f.get("aba"):      # aba de fora do aro com outro acabamento (ausente: o aro inteiro é o tambor)
            c = t.v[t.f].mean(1); j = (c[:, 1] > f["yt"] - .001) & (np.hypot(c[:, 0], c[:, 2]) > s.rr - .004); q = Mesh(t.v, t.f[j], t.n); t = Mesh(t.v, t.f[~j], t.n); P[f["aba"]] = merge(P[f["aba"]], q) if f["aba"] in P else q
        P[f["tambor"]] = t; P[f["parafuso"]["cor"]] = s.parafusos()
        for k, q in {**s.calota(), **s.miudos()}.items(): P[k] = merge(P[k], q) if k in P else q
        return P


# marcas próprias dos carros do jogo, em traços (u, v) dentro da calota
_h = [(np.cos(a), np.sin(a)) for a in np.radians(np.arange(30, 391, 60))]
MARCAS = {"W": [_h, [(-.55, .42), (-.28, -.42), (0, .30), (.28, -.42), (.55, .42)]], "R": [[(-.78, .72), (.78, .72), (.62, -.72), (-.62, -.72), (-.78, .72)], [(-.26, -.44), (-.26, .44), (.14, .44), (.30, .30), (.30, .10), (.14, -.02), (-.26, -.02)], [(.04, -.02), (.32, -.44)]],
          "F": [[(x - .10, .55), (x + .10, -.55)] for x in (-.54, -.18, .18, .54)], "J": [[(a - .92 + o, b * .62 - .31) for a, b in q] for o, c in ((0, "J"), (.62, "I"), (.80, "P"), (1.34, "E")) for q in dict(J=[[(.42, 1), (.42, .22), (.30, .02), (.12, .02), (0, .22)]], I=[[(.02, 0), (.02, 1)]], P=[[(0, 0), (0, 1), (.30, 1), (.42, .87), (.42, .59), (.30, .46), (0, .46)]], E=[[(.42, 1), (0, 1), (0, 0), (.42, 0)], [(0, .5), (.36, .5)]])[c]],
          "C": [[(.46, .42), (.22, .62), (-.20, .62), (-.46, .36), (-.46, -.36), (-.20, -.62), (.22, -.62), (.46, -.42)]],
          "P": [[(-.36, -.62), (-.36, .62), (.18, .62), (.42, .40), (.42, .10), (.18, -.10), (-.36, -.10)]]}
