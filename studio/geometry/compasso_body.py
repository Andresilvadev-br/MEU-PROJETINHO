"""Jipe Compasso — carroceria. x cresce do para-choque dianteiro para trás, y para a esquerda, z para cima (metros).
Cotas medidas na foto lateral do dossiê com o entre-eixos de 2.636 mm como régua; nenhuma foto ou malha de terceiros entra no modelo."""
import sys
import numpy as np
from sdfkit import *

L, FA, RA, RW, HW = 4.404, .920, 3.556, .352, .9095

# ---------- curvas-mestras
hood = spline([(-.05, .925), (.05, .965), (.112, 1.000), (.165, 1.034), (.27, 1.080), (.43, 1.122), (.64, 1.156), (.84, 1.177), (1.0, 1.190), (1.2, 1.196), (1.5, 1.182), (2.0, 1.172), (2.5, 1.186), (3.1, 1.212), (3.6, 1.246), (4.0, 1.256), (4.25, 1.245), (4.45, 1.215)])
plan = spline([(0, .842), (.4, .868), (.92, .882), (1.5, .886), (2.2, .889), (2.9, .889), (3.556, .884), (3.90, .868), (4.15, .838), (4.42, .785)])
nose = spline([(.20, .32), (.25, .235), (.29, .165), (.325, .085), (.352, .036), (.378, .026), (.405, .034), (.445, .052), (.48, .050), (.53, .036), (.59, .020), (.645, .009), (.70, .006), (.755, .010), (.79, .020), (.83, .040), (.88, .058), (.93, .078), (.97, .100), (1.0, .122), (1.06, .20), (1.15, .40)])
tail = spline([(.15, 3.98), (.25, 4.045), (.30, 4.085), (.34, 4.130), (.37, 4.187), (.42, 4.292), (.46, 4.362), (.50, 4.394), (.55, 4.404), (.60, 4.403), (.64, 4.393), (.70, 4.392), (.76, 4.386), (.86, 4.372), (.92, 4.357), (.98, 4.344), (1.08, 4.348), (1.15, 4.340), (1.20, 4.318), (1.24, 4.284), (1.32, 4.20), (1.5, 4.0)])
below = spline([(-.82, .110), (-.72, .066), (-.63, .046), (-.55, .044), (-.45, .031), (-.33, .015), (-.25, .006), (-.205, .001), (-.16, .005), (-.11, .012), (-.06, .012), (-.022, .006), (0, 0), (.1, -.028)])
roof = spline([(1.70, 1.478), (1.80, 1.530), (1.90, 1.567), (2.0, 1.592), (2.12, 1.609), (2.35, 1.624), (2.65, 1.630), (2.95, 1.627), (3.25, 1.618), (3.5, 1.605), (3.72, 1.588), (3.84, 1.566), (3.92, 1.531), (4.0, 1.470), (4.13, 1.358), (4.26, 1.245), (4.34, 1.175)])
belt_y = spline([(1.0, .835), (1.5, .862), (2.0, .876), (2.5, .880), (3.0, .876), (3.5, .862), (3.8, .842), (4.15, .800), (4.35, .765)])
shoulder = spline([(0, .870), (.5, .930), (1.0, .966), (1.45, .995), (2.1, 1.030), (2.5, 1.055), (3.0, 1.083), (3.35, 1.100), (3.8, 1.112), (4.4, 1.118)])
belt_z = spline([(1.2, 1.108), (1.42, 1.119), (1.75, 1.137), (2.1, 1.152), (2.5, 1.172), (2.9, 1.190), (3.1, 1.202), (3.3, 1.234), (3.5, 1.284), (3.7, 1.300)])

front_c, rear_c = .055, .215
def nslope(f, t, e=1e-3): return np.sqrt(1 + ((f(t + e) - f(t - e)) / (2 * e))**2)

# caixas de roda em trapézio: abertura medida; a moldura é a mesma forma aumentada
_AF = np.array([(-.350, -.60), (-.362, -.05), (-.357, .10), (-.320, .270), (-.280, .348), (-.220, .404), (-.140, .432), (.03, .446), (.175, .444), (.258, .426), (.312, .376), (.360, .250), (.400, .118), (.428, 0), (.44, -.60)])
_AR = np.array([(-.400, -.60), (-.396, -.03), (-.354, .150), (-.296, .310), (-.246, .390), (-.176, .432), (-.056, .447), (.094, .447), (.214, .436), (.284, .396), (.344, .286), (.392, .150), (.416, 0), (.425, -.60)])
def _suave(P): return np.r_[P[:2], curve(P[2:-1], 7), P[-1:]]
_AF, _AR = _suave(_AF), _suave(_AR)
def _abre(P, x, z, xa): return polygon(x - xa, z - RW, P, .0)
def arch(x, z, r): return np.minimum(_abre(_AF, x, z, FA), _abre(_AR, x, z, RA)) - (r - .380)
def arch_r(x, z, r): return _abre(_AR, x, z, RA) - (r - .380)

def side_y(x, z):
    t = z - shoulder(x); q = smax(t - .060, 0 * t, .03); up = .16 * t + .42 * q + 2.2 * q * q
    soft = .006 + .07 * step01(1.15, .45, x) + .040 * step01(3.7, 4.1, x)
    y = plan(x) - smax(up, below(np.clip(t, -.82, .1)), soft)
    y = y - .020 * step01(.44, .32, z) * step01(.55, .25, x) - .030 * step01(.62, .42, z) * step01(3.95, 4.3, x)
    for xa in (FA, RA):
        r = np.hypot(x - xa, (z - RW) * .92); y = y + .021 * step01(.66, .46, r)
    return y

def wind_x(y, z): return 1.158 + (z - 1.2) * 1.80 + .36 * (z - 1.2)**2 + .100 * (np.abs(y) / .75)**2.2

def lower(x, y, z):
    a = np.abs(y); fade = step01(.12, .45, x) * step01(1.9, 1.3, x)
    dome = .015 * step01(.030, -.030, a - .405 - .105 * (x - .2)) * fade                       # o centro do capô é mais alto, com um vinco de cada lado
    top = (z - (hood(x) + dome - .066 * (a / .75)**2.7)) / 1.03
    side = a - side_y(x, z)
    xf = nose(z) + .295 * (a / .86)**2.4 + .02 * (a / .86)**9
    front = (xf - x) / np.minimum(nslope(nose, z), 2.2)
    xr = tail(z) - (rear_c + .035 * step01(.80, .60, z)) * (a / .84)**3.4
    rear = (x - xr) / np.minimum(nslope(tail, z), 1.6)
    F = smax(top, front, .035)
    F = smax(F, side, .045 + .060 * step01(1.3, .5, x))
    F = smax(F, rear, .070)
    bot = .285 + .025 * step01(.45, .1, x) + .055 * step01(3.9, 4.25, x)
    return smax(F, bot - z, .05)

def _gh(x, y, z): t = z - 1.0; return (np.abs(y) - (belt_y(x) - .455 * t - .07 * t * np.abs(t))) / 1.11
def upper(x, y, z, piso=1.05):
    a = np.abs(y)
    top = (z - (roof(x) - .040 * (a / .60)**2.2)) / nslope(roof, x); ws = (wind_x(y, z) - x) / 2.15
    F = smax(_gh(x, y, z), top, .050); F = smax(F, ws, .032)
    return smax(smax(F, x - 4.312 + rear_c * (a / .84)**3.4, .03), piso - z, .03)
def pillar(x, y, z): return _gh(x, y, z) - (wind_x(y, z) - x) / 2.15 + .016
def raw(x, y, z): return smin(lower(x, y, z), upper(x, y, z), .030)

def u_front(x, y): return np.abs(y) + x - front_c * (np.abs(y) / .84)**3
def u_rear(x, y): return np.abs(y) + (L - x)
def _raiz(f, a, b):
    s = f(a) > 0
    for _ in range(44): m = (a + b) / 2; a, b = (m, b) if (f(m) > 0) == s else (a, m)
    return (a + b) / 2
def _f(p):  # ponto visto de frente (y, z) -> distância pelo contorno
    y, z = p; return float(u_front(_raiz(lambda x: raw(x, y, z), -.05, .8), y)), z
def _l(p):  # ponto visto de lado (x, z), na metade da frente
    x, z = p; return float(u_front(x, _raiz(lambda y: raw(x, y, z), .2, 1.05))), z
def _t(p): y, z = p; return float(u_rear(_raiz(lambda x: raw(x, y, z), L + .05, 3.8), y)), z
def _lt(p): x, z = p; return float(u_rear(x, _raiz(lambda y: raw(x, y, z), .2, 1.05))), z

# ---------- contornos
def rib(pts, n=8): return curve(pts, n)
LAMP = np.r_[[_f((.520, .962)), _f((.600, .971)), _l((.27, .984)), _l((.36, .991)), _l((.45, .996))], rib([_l((.52, .994)), _l((.560, .986)), _l((.566, .974)), _l((.548, .944)), _l((.505, .902)), _l((.455, .879))], 4), [_l((.36, .867)), _l((.27, .862)), _f((.640, .860)), _f((.615, .866)), _f((.585, .888)), _f((.560, .894)), _f((.520, .895))]]
GRILLE = np.r_[[(-.1, .962), (.500, .959)], rib([(.514, .945), (.516, .905), (.508, .860), (.488, .822), (.462, .804)], 4), [(-.1, .802)]]
FAIXA = np.r_[[(-.1, .738), _f((.440, .738)), _f((.52, .748)), _f((.62, .762)), _l((.19, .768))], rib([_l((.235, .762)), _l((.268, .742)), _l((.292, .700)), _l((.318, .640)), _l((.330, .604)), _l((.318, .588))], 4), [_l((.20, .590)), _f((.600, .594))], rib([_f((.560, .604)), _f((.530, .626)), _f((.500, .652)), _f((.465, .663))], 4), [_f((.40, .665)), (-.1, .665)]]
INTAKE = np.r_[[(-.1, .594), (.42, .594)], rib([(.455, .584), (.478, .552), (.500, .500), (.515, .455), (.508, .425), (.485, .409)], 4), [(-.1, .409)]]
BLADE = np.r_[[(-.1, .352), (.50, .354)], rib([(.560, .360), (.592, .374), (.575, .392), (.540, .399)], 4), [(-.1, .399)]]
TAILL = np.r_[[_t((.470, 1.172)), _t((.60, 1.173)), _lt((4.20, 1.174)), _lt((4.06, 1.168))], rib([_lt((3.985, 1.157)), _lt((3.945, 1.135)), _lt((3.940, 1.110)), _lt((3.968, 1.062)), _lt((4.010, 1.016)), _lt((4.060, .993))], 4), [_lt((4.14, .988)), _t((.68, .988)), _t((.640, .990)), _t((.606, 1.020)), _t((.560, 1.030)), _t((.505, 1.038))], rib([_t((.480, 1.052)), _t((.440, 1.105)), _t((.415, 1.146)), _t((.425, 1.165))], 4)]
dlo_top = spline([(1.90, 1.468), (2.0, 1.507), (2.15, 1.533), (2.35, 1.542), (2.6, 1.543), (2.9, 1.536), (3.2, 1.521), (3.48, 1.500)])
_x = np.linspace(2.0, 3.44, 30); _xb = np.linspace(3.44, 1.46, 30)
DLO = np.r_[rib([(1.432, 1.138), (1.470, 1.180), (1.56, 1.262), (1.70, 1.360), (1.85, 1.445), (2.0, 1.507)], 6), np.c_[_x, dlo_top(_x)][1:], rib([(3.470, 1.496), (3.492, 1.465), (3.522, 1.395), (3.540, 1.340), (3.530, 1.306), (3.490, float(belt_z(3.49)) + .006)], 5), np.c_[_xb, belt_z(_xb) + .006]]
def dlo(x, z, grow=0.0): return polygon(x, z, DLO) - grow
base_x = lambda y: 1.082 + .085 * (np.abs(y) / .75)**2.2
WS = [(-.1, 1.10), (.80, 1.10), (.79, 1.22), (.755, 1.30), (.72, 1.38), (.68, 1.46), (.63, 1.54), (.62, 1.552), (-.1, 1.572)]
RG = np.r_[[(3.90, -.1), (3.90, .560)], rib([(4.00, .588), (4.10, .612), (4.158, .612), (4.196, .575), (4.236, .44), (4.262, .22), (4.268, .02)], 5), [(4.268, -.1)]]
ROOF = [(1.5, -.1), (1.5, .72), (1.95, .604), (2.4, .600), (3.1, .592), (3.5, .580), (3.715, .568), (3.715, -.1)]
HOOD = np.r_[[(-.2, -.1), (-.2, .56), (.20, .60)], rib([(.28, .690), (.36, .748), (.46, .772), (.65, .776), (.90, .770), (1.10, .760), (1.24, .750)], 5), [(1.34, .745), (1.34, -.1)]]
bcut = lambda z: np.interp(z, [.385, .50, .60, .70, .82, .90, 1.0, 1.10, 1.18, 1.30, 1.57], [2.457, 2.447, 2.440, 2.437, 2.439, 2.450, 2.460, 2.471, 2.490, 2.505, 2.541])
_xf = np.linspace(2.0, float(bcut(1.56)), 9); _xr = np.linspace(float(bcut(1.56)), 3.27, 12); _zb = [1.30, 1.18, 1.10, 1.0, .90, .82, .70, .60, .50, .385]
FD = np.r_[rib([(1.437, .385), (1.420, .53), (1.405, .66), (1.396, .80), (1.396, .92), (1.400, 1.06), (1.408, 1.118)], 4), rib([(1.425, 1.166), (1.54, 1.272), (1.69, 1.378), (1.85, 1.466), (2.0, float(dlo_top(2.0)) + .025)], 5), np.c_[_xf, dlo_top(_xf) + .025][1:], np.c_[bcut(_zb), _zb]]
RD = np.r_[np.c_[bcut(_zb[::-1]), _zb[::-1]], np.c_[_xr, dlo_top(_xr) + .025], rib([(3.292, 1.530), (3.303, 1.495), (3.328, 1.385), (3.352, 1.290), (3.372, 1.238), (3.405, 1.168), (3.425, 1.085), (3.433, 1.0), (3.433, .88), (3.425, .80)], 5), [(3.38, .77), (3.31, .70), (3.24, .55), (3.19, .385)]]
FB = [(-.3, .10), (.66, .10), (.66, .81), (.535, .940), (.45, .990), (-.3, .990)]
RB = [(3.875, .10), (3.875, .830), (4.018, 1.004), (4.6, 1.004), (4.6, .10)]
GATE = np.r_[[(-.1, .757)], rib([(.490, .758), (.535, .764), (.566, .785), (.584, .830), (.594, .900), (.600, .985), (.604, 1.08), (.606, 1.168)], 5), [(.607, 1.30), (-.1, 1.30)]]
HANDLE = {"f": (2.268, 1.043), "r": (3.212, 1.092)}
lowz = spline([(0, .450), (.15, .452), (.45, .446), (1.0, .438), (1.45, .441), (1.6, .458), (1.75, .468), (2.1, .481), (2.5, .492), (2.8, .497), (3.0, .487), (3.1, .484), (3.5, .505), (3.90, .568), (4.05, .578), (4.2, .592), (4.42, .600)])
def cladline(x, z): return smin(arch(x, z, .443), z - lowz(np.clip(x, 0, 4.41)), .020)
def door_f2(x, z, poly): return polygon(x, z, poly)
def quarter(x, z): return np.maximum(dlo(x, z), 3.345 - .21 * (z - 1.28) - x)

def body(x, y, z):
    F = raw(x, y, z); a = np.abs(y)
    F = F - .008 * step01(.002, -.010, cladline(x, z)) * step01(.55, .62, a) * step01(4.30, 4.15, x)                       # molduras saltadas
    for hx, hz in HANDLE.values(): F = F + .015 * step01(1.0, .30, np.sqrt(((x - hx) / .070)**2 + ((z - hz) / .036)**2)) * (a > .6)
    fr = step01(.62, .45, x)
    F = F + .016 * step01(.004, -.016, polygon(a, z, [(-.2, .93), (.44, .93), (.40, .900), (-.2, .900)])) * 0
    F = F + .010 * step01(.006, -.012, np.abs(z - .772) - .012) * step01(.55, .40, a) * fr                                  # vinco abaixo da grade
    rr = step01(4.05, 4.15, x)
    F = F + .020 * step01(.010, -.020, polygon(a, z, [(-.2, 1.128), (.385, 1.128), (.300, .955), (-.2, .955)])) * rr        # rebaixo da placa
    F = F + .012 * step01(.010, -.012, np.maximum(a - .52, np.abs(z - .640) - .022)) * rr                                   # degrau da tela do para-choque
    return F

# ---------- medidas para a casca e os geradores comuns
CAIXA = ((-.02, 0, .22), (4.43, .95, 1.66)); ARCO_Y = .52; WS_X = 2.05; RG_Z = 1.262; HOOD_Z = .967; ROOF_Z = 1.45; GATE_X = 3.72; GATE_Z = .735; PARA_X = 1.402; PORTA_PLASTICA = 1
DIV = [(2.368, .172, 1.2), (2.585, .045, 1.2), (3.225, .0, 1.2), (3.361, -.21, 1.28)]
TRI = 1.640; LANT_Z = 1.080; TRINCO = (.150, 0, .930); FECHO = {"f": (2.415, .92), "r": (3.385, .95)}; FECHO_T = (4.275, 0, .800)
FRENTE_FINA = 0; TETO = "paint"
RODAS = dict(pneus=(("225_55_18", .225, .55, 18, 0),), aros=(("stock", "quina", 18, .178),), discos=(.305, .330, .350), esp=.028, tras=(.278, .012), furo=.055)
PIV = dict(hood=(1.260, 0, 1.190), tailgate=(3.730, 0, 1.565), door_f=(1.420, .868, .80), door_r=(2.470, .872, .80), mirror=(1.600, .830, 1.165))
COLUNA_A = ([1.12, 1.19, 1.28, 1.37, 1.45, 1.507, 1.56], [1.425, 1.480, 1.585, 1.715, 1.860, 2.0, 2.30])
MX = [(0, 0), (.25, .28), (.855, .92), (1.16, 1.27), (1.31, 1.42), (1.69, 1.79), (2.10, 2.19), (2.376, 2.45), (3.0, 3.09), (3.29, 3.43), (3.47, 3.72), (4.0, 4.17), (4.272, 4.404)]
MZ = [(.25, .30), (.30, .385), (.575, .670), (.70, .820), (1.0, 1.155), (1.02, 1.178), (1.466, 1.600)]
MZG = [(.70, .800), (.80, .905), (1.07, 1.245), (1.137, 1.300), (1.385, 1.548)]
SY = 1.03
TAMPA_LADO = [(3.715, 1.80), (3.715, 1.505), (3.745, 1.488), (3.778, 1.461), (3.844, 1.400), (3.920, 1.322), (3.950, 1.292), (3.985, 1.268), (4.030, 1.254), (4.089, 1.246), (4.155, 1.238), (4.6, 1.232), (4.6, 1.8)]      # divisa vista de lado: a tampa abraça a coluna
def gate(x, y, z): return smin(np.maximum(polygon(np.abs(y), z, GATE, .01), z - 1.25), polygon(x, z, TAMPA_LADO, .004), .010)
FRIT = (1.236, 1.548); GT_K = (1.246, .30); CUBO = .709; LIMP_Z = 1.216; LIMP = (("wiper_l", .50, -.17, .61), ("wiper_r", -.12, -.56, -.05))
def caixa(xa, th):
    P = _AF if xa < 2 else _AR; a, b = np.full(np.shape(th), .2), np.full(np.shape(th), .62)
    for _ in range(36): m = (a + b) / 2; q = _abre(P, xa + m * np.cos(th), RW + m * np.sin(th), xa) < .0035; a, b = np.where(q, m, a), np.where(q, b, m)
    a = np.minimum(a, (RW - .290) / np.maximum(-np.sin(th), 1e-6)); return xa + a * np.cos(th), RW + a * np.sin(th)
def escape(k): import compasso_rosto; compasso_rosto.escape(k)
PISO = .080; FORRO_X = 1.415; COSTURA = "stitch_light"; FALANTE = .100
def fundo(x, y, z):
    """Quanto a chapa interna da tampa recua para dar lugar às lanternas e ao nicho da placa."""
    return .046 * step01(.012, .002, polygon(u_rear(x, y), z, TAILL)) + .024 * step01(.022, .010, polygon(np.abs(y), z, [(-.2, 1.128), (.385, 1.128), (.300, .955), (-.2, .955)]))
def skid(x, y, z): return np.where(x < 2, polygon(np.abs(y), z, BLADE, .003), 9.)
def cortes(P, m):
    fr = lambda x: x - 1.2
    P["lens_head"], m = split(m, lambda x, y, z: np.maximum(polygon(u_front(x, y), z, LAMP, .003), fr(x)), body, .004)
    P["open_grille"], m = split(m, lambda x, y, z: np.maximum(polygon(np.abs(y), z, GRILLE, .003), x - .5), body, .002)
    P["open_faixa"], m = split(m, lambda x, y, z: np.maximum(polygon(u_front(x, y), z, FAIXA, .003), fr(x)), body, .002)
    P["open_intake"], m = split(m, lambda x, y, z: np.maximum(polygon(np.abs(y), z, INTAKE, .004), x - .45), body, .002)
    P["lens_tail"], m = split(m, lambda x, y, z: np.maximum(polygon(u_rear(x, y), z, TAILL, .003), 3.4 - x), body, .004)
    return m
def build(h=.010, log=print): import casca; return casca.build(sys.modules[__name__], h, log)
MOTOR = dict(d=(.07, 0, .145), cil=4, turbo=1, vareta=0)
def motor(k): import compasso_motor; compasso_motor.motor(k)
def rosto(k, P): import compasso_rosto; compasso_rosto.rosto(k, P)
def painel(k): import compasso_cabine; compasso_cabine.painel(k)
def teto(k): import compasso_cabine; compasso_cabine.teto(k)
if __name__ == "__main__": import casca; casca.prova(sys.modules[__name__])
