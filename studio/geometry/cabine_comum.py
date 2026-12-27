"""Partes da cabine que se repetem: teto, retrovisor interno, cintos, pedais, difusores, botões e subwoofer. As cotas são do carro de referência e passam por X e Z."""
from apoio import *
from corpo import X, Z, SY
from comandos import Painel, simbolo, plano, tecla, contorno
DY = .37                                   # motorista
_GL = dict(J=[[(.55, 1), (.55, .25), (.42, .03), (.16, .03), (0, .24)]], I=[[(0, 0), (0, 1)]], P=[[(0, 0), (0, 1), (.40, 1), (.56, .87), (.56, .59), (.40, .46), (0, .46)]], E=[[(.50, 1), (0, 1), (0, 0), (.50, 0)], [(0, .5), (.42, .5)]],
           R=[[(0, 0), (0, 1), (.40, 1), (.56, .87), (.56, .59), (.40, .46), (0, .46)], [(.30, .46), (.58, 0)]])
def letras(t, h, x, z, r, larg=1.):
    """Letras em relevo no plano do volante, lidas por quem dirige; z é o centro da linha."""
    w = [(.0 if c == "I" else .56 if c in "JPR" else .50) * larg for c in t]; tot = sum(w) + .34 * larg * (len(t) - 1); u = -tot / 2; o = []
    for c, l in zip(t, w): o += [sweep([(x, -(u + a * larg) * h, z + (b - .5) * h) for a, b in q], r, 10) for q in _GL[c]]; u += l + .34 * larg
    return merge(*[m if np.einsum("ij,ij->", m.v[m.f[:, 0]], np.cross(m.v[m.f[:, 1]], m.v[m.f[:, 2]])) > 0 else Mesh(m.v, m.f[:, ::-1], -m.n) for m in o])      # o traço em curva saía do avesso
def redonda(meia, n=132):
    """Contorno fechado e liso da almofada a partir da metade direita, de cima para baixo."""
    from scipy.interpolate import CubicSpline
    p = np.asarray(meia, float)[1:-1]; q = np.r_[p, (p * [-1, 1])[::-1]]; q = np.r_[q, q[:1]]; t = np.r_[0, np.cumsum(np.sqrt(np.linalg.norm(np.diff(q, axis=0), axis=1)))]; return CubicSpline(t, q, bc_type="periodic")(np.linspace(0, t[-1], n, endpoint=False))
def ficha(chave, padrao):
    """Bloco da ficha de obra do carro (studio/veiculos/<id>.json); sem ele vale o padrão, então carro novo já nasce completo."""
    import json, os, pathlib
    for p in (pathlib.Path(__file__).parents[1] / "veiculos").glob("*.json"):
        c = json.load(open(p, encoding="utf8"))
        if c.get("corpo") == os.environ.get("STUDIO_CORPO", "tairus_body"): return {**padrao, **c.get(chave, {})}
    return padrao
VOLANTE = dict(esq=[dict(tipo="grade", faixa=[0, .34], teclas=[["fone:verde"], ["desliga:vermelho"]]), dict(tipo="setas", faixa=[.34, 1], teclas=["cima", "baixo", "esq", "dir", "OK"])],
               dir=[dict(tipo="grade", faixa=[0, .34], teclas=[["dist"], ["faixa"]]), dict(tipo="setas", faixa=[.34, 1], teclas=["SET+", "SET-", "RES", "piloto", "CANC"])])
def comandos(k, pod, parte="", x=-.0124, mat="black"):
    """Teclas dos dois lados do volante dentro da moldura pod (metade direita, em metros). O desenho vem de "volante" na ficha do carro."""
    F = ficha("volante", VOLANTE)
    for nome, lado in (("esq", -1), ("dir", 1)):          # lado esquerdo de quem dirige = y positivo
        if nome + parte not in F: continue
        P = Painel(pod, lado=lado); P.fundo(mat, .0006); P.monta(F[nome + parte])
        for mt, m in P.em((x, 0, 0), (0, -1, 0), (0, 0, 1), (1, 0, 0)).items(): k[mt] = merge(k[mt], m) if mt in k else m
def poe_volante(k, volante, piv, tilt, marca=("emblem",)):
    """Volante de série e esportivo. A marca vai numa peça à parte, presa ao de série, e continua no lugar quando o jogador troca o volante."""
    for nm, sp in (("steering", False), ("steering_sport", True)):
        k.node(nm, piv, axis=[float(np.cos(np.radians(tilt))), 0, float(np.sin(np.radians(tilt)))])
        if not sp: k.node("steering_badge", piv, "steering")
        for mt, m in volante(sp).items():
            if mt not in marca or not sp: k.add("steering_badge" if mt in marca else nm, mt, xform(xform(m, rot=("y", -tilt)), piv))

def teto(k):
    # ---------- retrovisor interno, para-sóis, luz de teto, cintos
    A, C = X(1.855) - 1.855, Z(1.285) - 1.285; S, T = X(2.05) - 2.05, Z(1.372) - 1.372
    k.add("structure", "black", xform(mesh(lambda x, y, z: smin(box(x - .10 * np.abs(y) * 0, y, z, (1.855, .0, 1.285), (.010, .115, .032), .014), capsule(x, y, z, (1.842, 0, 1.30), (1.850, 0, 1.36), .008), .01), (1.80, -.14, 1.23), (1.90, .14, 1.38), .005), (A, 0, C)) if A or C else mesh(lambda x, y, z: smin(box(x - .10 * np.abs(y) * 0, y, z, (1.855, .0, 1.285), (.010, .115, .032), .014), capsule(x, y, z, (1.842, 0, 1.30), (1.850, 0, 1.36), .008), .01), (1.80, -.14, 1.23), (1.90, .14, 1.38), .005))
    k.add("structure", "mirror", rbox((1.8665 + A, 0, 1.285 + C), (.001, .108, .026), .0006, 2)); k.add("structure", "headliner", rbox((2.05 + S, .33, 1.372 + T), (.085, .17, .009), .008), rbox((2.05 + S, -.33, 1.372 + T), (.085, .17, .009), .008)); k.add("structure", "dash_hard", rbox((2.10 + S, 0, 1.392 + T), (.055, .075, .010), .008)); k.add("structure", "light_dome", rbox((2.10 + S, .035, 1.381 + T), (.022, .020, .002), .001), rbox((2.10 + S, -.035, 1.381 + T), (.022, .020, .002), .001))
    both(k, "structure", "rubber", sweep([(X(2.44), .640 * SY, Z(1.25)), (X(2.42), .672 * SY, Z(.95)), (X(2.40), .690 * SY, Z(.50))], 1, section=np.array([(-.0008, -.023), (.0008, -.023), (.0008, .023), (-.0008, .023)]), up=(0, 1, 0))); k.add("console", "red_part", rbox((X(2.22), .125, Z(.640)), (.012, .006, .022), .003), rbox((X(2.22), -.125, Z(.640)), (.012, .006, .022), .003))
    # ---------- subwoofer opcional
    A, C = X(3.78) - 3.78, Z(.745) - .745; mv = (lambda m: xform(m, (A, 0, C))) if A or C else (lambda m: m)
    k.node("opt_subwoofer"); k.add("opt_subwoofer", "carpet", mv(mesh(lambda x, y, z: smax(box(x, y, z, (3.78, 0, .745), (.17, .44, .145), .012), .0 + (3.63 + .35 * (z - .60)) - x, .01), (3.55, -.47, .58), (3.98, .47, .91), .010)))
    for yy in (-.215, .215): k.add("opt_subwoofer", "rubber", xform(lathe([(.045, -.012), (.100, -.004), (.112, .012), (.124, -.001)], 48, "x"), (3.957 + A, yy, .745 + C))); k.add("opt_subwoofer", "chrome_dark", xform(lathe([(0, .012), (.028, .008), (.046, -.012)], 40, "x"), (3.957 + A, yy, .745 + C)), xform(lathe([(.123, 0), (.125, .006), (.138, .006), (.140, -.004)], 48, "x"), (3.953 + A, yy, .745 + C)))

def pedais(k):
    A, C = X(1.345) - 1.345, Z(.42) - .42
    for nm, yy, w_, h_, x0, z0 in (("pedal_gas", .275, .024, .060, 1.345 + A, .405 + C), ("pedal_brake", .385, .040, .028, 1.355 + A, .440 + C)):
        k.node(nm, (x0 - .06, yy, .64 + C)); nn = np.array([1., 0, .55]); k.add(nm, "pedal", oriented_box(np.array([x0, yy, z0]), nn, (0, 0, 1), (.004, w_, h_), .003)); k.add(nm, "metal_dark", sweep([(x0 - .06, yy, .64 + C), (x0 - .035, yy, .52 + C), (x0 - .008, yy, z0)], .007, 8)); k.add(nm, "rubber", *[oriented_box(np.array([x0 + .004 + dz * -.55, yy, z0 + dz]) + 0, nn, (0, 0, 1), (.0025, w_ * .8, .003), .001) for dz in np.linspace(-h_ * .6, h_ * .6, 4)])
    k.add("console", "pedal", oriented_box(np.array([1.32 + A, .555, .42 + C]), np.array([1., 0, .7]), (0, 0, 1), (.004, .035, .085), .003))

def aletas(k, x, y0, y1, zs, prof=.009, mat="black", grossura=.0012):
    """Aletas horizontais de difusor; x(y) dá a posição de cada ponto."""
    for zz in zs: q = np.linspace(y0(zz) if callable(y0) else y0, y1(zz) if callable(y1) else y1, 10); k.add("dash", mat, sweep(np.c_[x(q), q, np.full(10, zz)], 1, section=np.array([(-grossura, -prof), (grossura, -prof), (grossura, prof), (-grossura, prof)])[:, ::-1], up=(0, 0, 1)))
def botao_giratorio(k, c, r=.0165, alto=.018):
    k.add("dash", "dash_accent", xform(lathe([(.0, alto), (r * .82, alto), (r * .97, alto - .003), (r, 0)], 36, "x"), c)); k.add("dash", "trim_silver", xform(lathe([(r + .0003, alto - .008), (r + .0013, alto - .006), (r + .0013, .004), (r + .0003, .002)], 36, "x"), c))
def coluna(k, piv, ax, x0=-.29, x1=.01):
    """Coluna de direção e hastes de seta e limpador."""
    k.add("dash", "dash_hard", mesh(lambda x, y, z: smax(capsule(x, y, z, piv - ax * .20, piv - ax * .075, .046), -1, .01), (piv[0] + x0, piv[1] - .07, piv[2] - .185), (piv[0] + x1, piv[1] + .07, piv[2] + .055), .007))
    for s in (1, -1): a = piv - ax * .085 + [0, s * .04, 0]; k.add("dash", "dash_hard", sweep([a, a + [.006, s * .07, .012], a + [.016, s * .125, .024]], [.0065, .0065, .0095], 10))
