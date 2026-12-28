"""Chevrolê Cruzeiro — forma da carroceria (só a superfície). x cresce do para-choque dianteiro para trás, y para a esquerda, z para cima (metros).
Cotas medidas em fotos de estudo com o entre-eixos de 2.700 mm como régua; nenhuma foto ou malha de terceiros entra no modelo."""
import numpy as np
from sdfkit import *

L, FA, RA, RW, HW = 4.665, .905, 3.605, .3234, .9035

# ---------- curvas-mestras, acertadas pelo contorno das cinco vistas (ferramentas/acerta_forma.py)
T = dict(
    hood=[(0, 0.7900), (0.09, 0.8480), (0.16, 0.8720), (0.252, 0.9030), (0.344, 0.9230), (0.437, 0.9370), (0.529, 0.9470), (0.713, 0.9680), (0.897, 0.9840), (1.07, 1.0020), (3, 1.0428), (3.6, 1.0804), (4, 1.1076), (4.2, 1.1137), (4.35, 1.1087), (4.49, 1.1017), (4.56, 1.1004)],
    crown=[(0, 0.1219), (0.3, 0.1148), (0.6, 0.0925), (0.85, 0.0397), (1.05, 0.0086), (1.5, 0.0208), (2.2, 0.0298), (3, 0.0437), (3.6, 0.0825), (4, 0.1052), (4.7, 0.1093)],
    plan=[(0, 0.8659), (0.4, 0.8901), (0.899, 0.9119), (1.5, 0.8970), (2.2, 0.9053), (3, 0.9172), (3.599, 0.9211), (3.95, 0.8965), (4.25, 0.8348), (4.64, 0.7725)],
    nose=[(0.1, 0.1581), (0.15, 0.0982), (0.2, 0.0592), (0.25, 0.0429), (0.3, -0.0108), (0.35, -0.0133), (0.45, -0.0046), (0.55, -0.0021), (0.62, -0.0065), (0.68, 0.0254), (0.73, 0.0749), (0.78, 0.1107), (0.84, 0.1773), (0.9, 0.2958)],
    tail=[(0.1, 4.1824), (0.2, 4.3774), (0.257, 4.4646), (0.28, 4.5485), (0.35, 4.6119), (0.414, 4.6345), (0.5, 4.6457), (0.58, 4.6474), (0.68, 4.6397), (0.73, 4.6155), (0.77, 4.5952), (0.87, 4.5950), (0.935, 4.6023), (1, 4.6145), (1.03, 4.6230), (1.07, 4.6409), (1.11, 4.6620), (1.16, 4.5605)],
    below=[(-0.75, 0.1255), (-0.68, 0.0664), (-0.63, 0.0485), (-0.58, 0.0485), (-0.53, 0.0465), (-0.47, 0.0453), (-0.42, 0.0415), (-0.385, 0.0328), (-0.33, 0.0402), (-0.25, 0.0518), (-0.17, 0.0594), (-0.1, 0.0689), (-0.05, 0.0542), (-0.018, 0.0409), (0, 0.0326), (0.1, -0.0103)],
    roof=[(1.62, 1.2805), (1.82, 1.3646), (2, 1.4306), (2.19, 1.4616), (2.37, 1.4823), (2.556, 1.4883), (2.74, 1.4842), (3.017, 1.4706), (3.2, 1.4504), (3.478, 1.3957), (3.66, 1.3277), (3.847, 1.2588), (4.03, 1.2033), (4.17, 1.1663), (4.3, 1.1402), (4.5, 1.0955)],
    belt_y=[(1.2, 0.7820), (1.4, 0.7796), (1.7, 0.8064), (2.1, 0.8207), (2.5, 0.8062), (3, 0.7801), (3.3, 0.7631), (3.6, 0.7302), (3.9, 0.6814), (4.2, 0.6460), (4.5, 0.6219)],
    shoulder=[(0, 0.8971), (0.5, 0.9285), (0.9, 0.9240), (1.3, 0.8958), (1.6, 0.8919), (2.12, 0.9080), (2.68, 0.9510), (3.11, 0.9731), (3.45, 0.9919), (3.8, 1.0117), (4.12, 1.0175), (4.7, 1.0043)],
    frente=[-0.1085, 0.6000, 0.0768],
    traseira=[0.0908, 0.0641, 0.4479],
    vidro=[0.9000, 2.4200, 0.1500, 0.1000],
    cabine=[0.1832, 0.7127, 0.0155])
def arma():
    for n, v in T.items(): globals()[n] = spline(v) if np.ndim(v) == 2 else v
arma()
belt_z = spline([(1.30, .955), (1.42, .964), (1.68, .994), (1.895, 1.014), (2.243, 1.040), (2.592, 1.061), (2.857, 1.077), (3.124, 1.092), (3.397, 1.107), (3.60, 1.120)])

def nslope(f, t, e=1e-3): return np.sqrt(1 + ((f(t + e) - f(t - e)) / (2 * e))**2)

_AF = np.array([(-.392, -.6), (-.385, -.110), (-.356, .027), (-.308, .162), (-.253, .262), (-.171, .343), (-.087, .387), (.015, .402), (.120, .390), (.230, .340), (.318, .250), (.372, .132), (.392, -.003), (.400, -.08), (.404, -.6)])
_AR = np.array([(-.378, -.6), (-.372, -.066), (-.362, .059), (-.322, .187), (-.264, .288), (-.180, .364), (-.080, .408), (.004, .417), (.101, .402), (.212, .354), (.312, .268), (.373, .166), (.408, .054), (.420, -.06), (.426, -.6)])
def _suave(P): return np.r_[P[:2], curve(P[2:-1], 6), P[-1:]]
_AF, _AR = _suave(_AF), _suave(_AR)
def _abre(P, x, z, xa): return polygon(x - xa, z - RW, P, .0)
def arch(x, z, r): return np.minimum(_abre(_AF, x, z, FA), _abre(_AR, x, z, RA)) - (r - .380)
def arch_r(x, z, r): return _abre(_AR, x, z, RA) - (r - .380)

def side_y(x, z):
    t = z - shoulder(x); q = smax(t - .045, 0 * t, .03); up = .26 * t + .50 * q + 2.0 * q * q
    soft = .006 + .05 * step01(.75, .35, x) + .030 * step01(3.9, 4.3, x)
    y = plan(x) - smax(up, below(np.clip(t, -.75 + .13 * step01(3.88, 4.15, x), .1)), soft)
    for xa in (FA, RA):
        r = np.hypot(x - xa, (z - RW) * .95); y = y + .014 * step01(.60, .40, r) * step01(-.02, .05, shoulder(x) - z)      # para-lama abre em volta da roda
    return y

def wind_x(y, z): t = z - 1.0; return vidro[0] + vidro[1] * t + vidro[2] * t * np.abs(t) + vidro[3] * (np.abs(y) / .65)**2.2
def front_x(a): return frente[0] * (a / .84)**2.1 + frente[1] * (a / .84)**4.2
def rear_x(a, z=1.): f = step01(.66, .60, z) * step01(.26, .34, z); return (traseira[0] * (a / .84)**2.1 + traseira[1] * (a / .84)**9) * (1 + traseira[2] * step01(.80, .95, z)) + f * (.17 * smax(a - .485, 0 * a, .02) - .060 * (a / .84)**2.1)      # quina vertical do para-choque

def lower(x, y, z):
    a = np.abs(y)
    vinc = .012 * step01(.030, -.030, a - .470 - .16 * (x - .3)) * step01(.20, .50, x) * step01(1.6, 1.2, x)      # centro do capô mais alto, com um vinco de cada lado
    top = (z - (hood(x) + vinc - crown(x) * (a / .75)**2.5)) / 1.05
    side = a - side_y(x, z)
    df = 2.1 * frente[0] * (a / .84)**1.1 / .84 + 4.2 * frente[1] * (a / .84)**3.2 / .84
    front = (nose(z) + front_x(a) * (1 - frente[2] * step01(.55, .75, z)) - x) / np.sqrt(np.minimum(nslope(nose, z), 2.2)**2 + np.minimum(df, 3.)**2)
    rear = (x - (tail(z) - rear_x(a, z))) / np.minimum(nslope(tail, z), 1.8)
    F = smax(top, front, .025)
    F = smax(F, side, .035 + .05 * step01(1.2, .5, x))
    F = smax(F, rear, .055 + .065 * step01(.98, .82, z))
    bot = .200 + .045 * step01(.55, 1.2, x) + step01(4.0, 4.45, x) * (.030 + .075 * step01(.76, .52, a))
    return smax(F, bot - z, .035)

def _gh(x, y, z): t = z - 1.0; return (np.abs(y) - (belt_y(x) - cabine[0] * t - cabine[1] * t * np.abs(t))) / 1.13
def upper(x, y, z, piso=.93):
    a = np.abs(y)
    top = (z - (roof(x) - cabine[2] * (a / .60)**2.2)) / nslope(roof, x); ws = (wind_x(y, z) - x) / 2.10
    F = smax(_gh(x, y, z), top, .055); F = smax(F, ws, .030)
    return smax(smax(F, x - 4.50 + rear_x(a), .03), piso - z, .03)
def pillar(x, y, z): return _gh(x, y, z) - (wind_x(y, z) - x) / 2.10 + .020
def raw(x, y, z): return smin(lower(x, y, z), upper(x, y, z), .035)
def medidas():
    """Diferença para as medidas de fábrica (comprimento e largura), usada pelo acerta_forma."""
    z = np.linspace(.3, .8, 26); X, Z = np.meshgrid(np.linspace(1.5, 3.7, 23), np.linspace(.35, .95, 25)); return np.array([np.max(tail(z)) - np.min(nose(z)) - L, 2 * np.max(side_y(X, Z)) - 1.807]) * .5
