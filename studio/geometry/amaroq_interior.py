"""Interior da Amaroq: o que muda por ser picape. A cabine acaba numa parede com vidro, e a tampa da caçamba abre para baixo.
Portas, forros, avesso do capô e moldura do para-brisa são os geradores comuns."""
import sys
import interior as I
from interior import *

def vidros(x, y, z):
    a = np.abs(y); f = np.maximum(np.maximum(polygon(a, z, B.WS, .0), B.pillar(x, y, z)), np.maximum(x - B.WS_X, 1.255 - z)); return np.minimum(f, np.maximum(polygon(a, z, B.RGV, .0), 3.45 - x))
_vaos = I.vaos
def vaos(): dF, dR, dd, _, half = _vaos(); return dF, dR, dd, vidros, half
I.vaos = vaos

def tampa_cacamba(k):
    """Chapa de dentro da tampa, com bordas pintadas, nervuras, travas nos lados e braços dobráveis; o batente é a própria caçamba."""
    fim = lambda y, z: B.tail(np.clip(z, .8, 1.3)) - B.rear_x(np.abs(y)); zr = np.array([.93, 1.04, 1.15, 1.26])
    def F(x, y, z):
        t = fim(y, z) - x; a = np.abs(y); rib = sum(np.exp(-((z - q) / .014)**2) for q in zr) * step01(.60, .56, a); f = smax(.007 - t, t - B.CTAMPA + .006 * rib, .005); return smax(smax(f, a - .686, .008), np.maximum(z - 1.336, .802 - z), .008)
    m = refine(mesh(F, (5.12, 0, .78), (5.27, .72, 1.36), .0066, half=True), F); dentro_, borda = cut(m, lambda x, y, z: np.maximum(x - fim(y, z) + B.CTAMPA - .016, np.maximum(np.abs(y) - .672, .815 - z)), F); k.add("tailgate", "clad", mirror(dentro_)); k.add("tailgate", "paint", mirror(borda))
    both(k, "tailgate", "metal_dark", rbox((5.215, .688, 1.250), (.020, .006, .034), .003), sweep([(5.190, .672, 1.170), (5.186, .674, 1.000), (5.196, .676, .870)], 1, section=np.array([(-.012, -.0022), (.012, -.0022), (.012, .0022), (-.012, .0022)]), up=(0, 1, 0))); both(k, "structure", "chrome", sweep([(5.222, .700, 1.235), (5.222, .694, 1.235), (5.222, .694, 1.268), (5.222, .700, 1.268)], .004, 8))
    both(k, "tailgate", "metal_dark", xform(lathe([(0, .030), (.011, .030), (.011, -.030), (0, -.030)], 16), (B.PIV["tailgate"][0], .600, B.PIV["tailgate"][2] - .004)))
I.mala = tampa_cacamba

def main(h):
    k = Kit(); dF, dR, dd, glassf, half = vaos(); XF = 3.70
    vao = lambda g: (lambda x, y, z: np.maximum(dd(x, z) + g, .35 - np.abs(y)))
    out = lambda x, y, z: raw(x, y, z) + .026; m = mesh(out, (.0, 0, .30), (XF, B.HW, 1.86), h, half=True)
    for f in (vao(-.026), glassf, lambda x, y, z: np.maximum(B.arch(x, z, .430), .50 - np.abs(y)), lambda x, y, z: np.maximum(np.maximum(polygon(x, np.abs(y), B.HOOD) - .012, B.HOOD_Z - .12 - z), x - B.HOOD[:, 0].max() + .09), lambda x, y, z: np.maximum(x - .74, z - 1.03), lambda x, y, z: np.maximum(3.56 - x, z - 1.37)): _, m = cut(m, f, out)
    cola_, m = cut(m, lambda x, y, z: np.maximum(np.maximum(1.30 - x, x - 1.80), np.maximum(1.20 - z, np.abs(y) - .775)), out); k.add("structure", "black", mirror(cola_)); k.add("structure", "jamb", mirror(m)); av, _ = cut(m, lambda x, y, z: np.maximum(z - .92, 1.40 - x), out); k.add("structure", "black", mirror(reverse(Mesh(av.v - av.n * .004, av.f, av.n))))
    k.add("structure", "black", rbox((3.590, 0, .930), (.010, .800, .430), .006)); k.add("structure", "carpet", rbox((3.572, 0, .925), (.008, .790, .435), .005))      # parede de trás da cabine
    inn = lambda x, y, z: raw(x, y, z) + .050 + .030 * step01(.075, .045, dd(x, z)) * step01(.26, .56, np.abs(y)); m = mesh(inn, (1.40, 0, .42), (XF, B.HW - .0185, 1.84), h, half=True)
    for f in (pela_lata(vao(.037)), pela_lata(glassf), lambda x, y, z: x - 1.455, lambda x, y, z: np.maximum(B.arch(x, z, .406), .43 - np.abs(y)), lambda x, y, z: np.maximum(3.56 - x, z - 1.345)): _, m = cut(m, f, inn)
    lo, up = cut(m, lambda x, y, z: z - 1.285, inn); k.add("structure", "headliner", mirror(reverse(up))); k.add("structure", "dash_hard", mirror(reverse(lo)))
    # assoalho com túnel, degrau do banco de trás, parede corta-fogo
    fl = lambda x, y, z: smax(smin(smin(box(x, y, z, (2.50, 0, .420), (1.10, .800, .050), .02), box(x, y, z, (2.30, 0, .500), (.88, .130, .115), .06), .07), box(x, y, z, (3.28, 0, .545), (.30, .740, .115), .05), .05), -np.maximum(np.minimum(B.arch(x, z, .400), 9.), .520 - np.abs(y)), .01)
    k.add("structure", "carpet", mesh(fl, (1.38, -.83, .355), (3.62, .83, .70), .017), rbox((1.425, 0, .830), (.022, .760, .370), .01))
    for s in (1, -1): k.add("structure", "rubber", rbox((2.02, s * .40, .4745), (.24, .22, .0035), .003), rbox((2.92, s * .42, .4745), (.17, .24, .0035), .003)); k.add("structure", "dash_hard", rbox((2.30, s * .800, .478), (.50, .030, .012), .006), rbox((3.12, s * .800, .478), (.28, .030, .012), .006))      # tapetes e soleiras
    portas(k, half)
    for d, x0, x1 in (("f", 1.93, 2.590), ("r", 2.700, 3.390)): xs = np.linspace(x0, x1, 40); zs = B.belt_z(xs) + .004; ysd = bis1(lambda y: raw(xs, y, zs), np.full(40, .5), np.full(40, 1.0)); q = np.clip(np.minimum(xs - x0, x1 - xs) / .07, 0, 1); both(k, f"door_{d}%s", "rubber", sweep(np.c_[xs, ysd - .040 + .028 * (1 - q)**2, zs], np.maximum(q, .12)**.5, section=np.array([(-.032, -.006), (.032, -.006), (.030, .004), (-.030, .004)]), up=(0, 0, 1)))      # pestanas dos vidros
    q = np.array(B.RGV)[1:-1]; q = q[q[:, 0] > 0]; q = np.r_[q, (q * [-1, 1])[::-1]]; px = -bis1(lambda x: raw(-x, q[:, 0], q[:, 1]), np.full(len(q), -3.50), np.full(len(q), -3.90)); k.add("structure", "black", sweep(np.c_[px - .030, q], 1, section=np.array([(-.026, -.014), (.026, -.014), (.026, .014), (-.026, .014)]), closed=True, caps=False, up=(1, 0, 0)))      # moldura por dentro do vidro de trás
    B.teto(k)
    k.tuck(raw, skip=("seat*",)); cola, aba = moldura(lambda x, y, z: .050 + .030 * step01(.075, .045, dd(x, z)) * step01(.26, .56, np.abs(y))); em_cima, em_baixo = cut(aba, lambda x, y, z: 1.275 - z); k.add("structure", "black", cola); k.add("structure", "headliner", em_cima); k.add("structure", "dash_hard", em_baixo); k.save("interior")
if __name__ == "__main__": main(float(sys.argv[1]) if len(sys.argv) > 1 else .014)
