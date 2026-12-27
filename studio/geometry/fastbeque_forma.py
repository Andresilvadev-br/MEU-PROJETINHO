"""Fiati Fastbeque — forma da carroceria (só a superfície). x cresce do para-choque dianteiro para trás, y para a esquerda, z para cima (metros).
Cotas medidas nas fotos do dossiê com o entre-eixos de 2.533 mm como régua; nenhuma foto ou malha de terceiros entra no modelo."""
import numpy as np
from sdfkit import *

L, FA, RA, RW, HW = 4.440, .838, 3.371, .32535, .887

# ---------- curvas-mestras, acertadas pelo contorno das cinco vistas (ferramentas/acerta_forma.py)
T = dict(
    hood=[(-0.092, 0.8070), (-0.042, 0.8394), (0.013, 0.8969), (0.065, 0.9256), (0.123, 0.9507), (0.181, 0.9721), (0.267, 0.9954), (0.384, 1.0164), (0.499, 1.0286), (0.611, 1.0390), (0.72, 1.0494), (0.827, 1.0603), (0.931, 1.0689), (1.127, 1.0683), (1.427, 1.0256), (2.027, 1.0082), (2.627, 1.0231), (3.127, 1.0526), (3.527, 1.0879), (3.877, 1.1352), (4.127, 1.1639), (4.277, 1.1863), (4.387, 1.1965), (4.527, 1.1968)],
    crown=[(0, -0.0084), (0.627, -0.0112), (1.127, -0.0127), (1.627, -0.0063), (2.427, 0.0178), (3.227, 0.0386), (3.827, 0.0505), (4.227, 0.0628), (4.527, 0.0650)],
    plan=[(0, 0.8351), (0.422, 0.8501), (0.827, 0.8557), (1.427, 0.8567), (2.127, 0.8778), (2.827, 0.8648), (3.357, 0.8579), (3.777, 0.8328), (4.127, 0.7725), (4.467, 0.7196)],
    nose=[(0.22, 0.3050), (0.249, 0.2118), (0.27, 0.1174), (0.3, 0.0154), (0.334, -0.0342), (0.371, -0.0096), (0.42, 0.0035), (0.5, -0.0099), (0.58, -0.0309), (0.66, -0.0457), (0.74, -0.0132), (0.82, 0.0002), (0.88, 0.0191), (0.94, 0.1016), (1, 0.2174), (1.1, 0.5613)],
    tail=[(0.22, 3.7337), (0.258, 3.9820), (0.286, 4.1446), (0.319, 4.2848), (0.362, 4.3764), (0.4, 4.4348), (0.443, 4.4611), (0.497, 4.4697), (0.534, 4.4605), (0.572, 4.4427), (0.609, 4.4200), (0.657, 4.3879), (0.711, 4.3875), (0.781, 4.3963), (0.835, 4.3967), (0.888, 4.3866), (0.942, 4.3741), (0.99, 4.3616), (1.04, 4.3549), (1.09, 4.3691), (1.141, 4.3922), (1.19, 4.3985), (1.25, 4.3808)],
    below=[(-0.75, 0.0276), (-0.6, -0.0033), (-0.48, -0.0058), (-0.36, -0.0070), (-0.24, -0.0025), (-0.12, -0.0006), (0, 0.0168), (0.1, 0.0244)],
    roof=[(1.327, 1.2346), (1.614, 1.4209), (1.719, 1.4685), (1.825, 1.5005), (1.931, 1.5210), (2.037, 1.5337), (2.143, 1.5415), (2.249, 1.5460), (2.4, 1.5485), (2.541, 1.5482), (2.674, 1.5445), (2.888, 1.5318), (3.102, 1.5122), (3.21, 1.4998), (3.317, 1.4856), (3.425, 1.4687), (3.56, 1.4426), (3.641, 1.4235), (3.749, 1.3939), (3.857, 1.3605), (3.965, 1.3247), (4.074, 1.2871), (4.183, 1.2499), (4.291, 1.2191), (4.346, 1.2088), (4.477, 1.1796)],
    belt_y=[(1.027, 0.7521), (1.527, 0.8106), (2.027, 0.8452), (2.527, 0.8403), (3.027, 0.7999), (3.527, 0.7159), (3.927, 0.6472), (4.327, 0.5701)],
    shoulder=[(0, 0.7472), (0.369, 0.8124), (0.647, 0.8561), (0.977, 0.8859), (1.317, 0.9123), (1.827, 0.9538), (2.327, 0.9858), (2.827, 1.0056), (3.307, 1.0248), (3.897, 1.0513), (4.227, 1.0416), (4.527, 1.0175)],
    bico=[(0, 0.0465), (0.2, 0.0635), (0.4, 0.0726), (0.5, 0.0815), (0.6, 0.1110), (0.7, 0.1657), (0.8, 0.2752), (0.9, 0.4188)],
    rabo=[(0, 0.0285), (0.2, 0.0302), (0.4, 0.0375), (0.5, 0.0668), (0.6, 0.1039), (0.7, 0.1656), (0.8, 0.2628), (0.9, 0.3998)],
    rabo_alto=[(0.5, 0.0120), (0.85, 0.0358), (1.2, 0.0613)],
    lado=[0.4007, 0.5075, -1.9688],
    vidro=[1.1053, 0.9098, 1.4588],
    cabine=[0.2624, 0.4349, 0.0423])
def arma():
    for n, v in T.items(): globals()[n] = spline(v) if np.ndim(v) == 2 else v
arma()

def nslope(f, t, e=1e-3): return np.sqrt(1 + ((f(t + e) - f(t - e)) / (2 * e))**2)

# caixas de roda medidas na lateral, em relação ao cubo
_px = lambda P, u, v: [((a - u) * .005003, (v - b) * .005003) for a, b in P]
_AF = np.array(_px([(163.5, 480), (163.8, 385), (165, 356), (169, 336), (175.5, 322), (185, 311), (197, 302), (210, 297), (225, 295), (242, 294.7), (258, 297), (272, 303), (284, 314), (293, 327), (299, 341), (304, 358), (306.5, 385), (307, 480)], 234.5, 370.8))
_AR = np.array(_px([(671, 480), (671, 386), (672, 366), (676, 350), (683, 335), (692, 321), (704, 310), (718, 303), (732, 299), (750, 299), (768, 303), (784, 312), (795, 324), (803, 338), (809, 354), (812, 384), (812, 480)], 740.8, 374.3))
def _suave(P): return np.r_[P[:2], curve(P[2:-1], 6), P[-1:]]
_AF, _AR = _suave(_AF), _suave(_AR)
def _abre(P, x, z, xa): return polygon(x - xa, z - RW, P, .0)
def arch(x, z, r): return np.minimum(_abre(_AF, x, z, FA), _abre(_AR, x, z, RA)) - (r - .380)
def arch_r(x, z, r): return _abre(_AR, x, z, RA) - (r - .380)

def side_y(x, z):
    t = z - shoulder(x); q = smax(t - .050, 0 * t, .03); up = lado[0] * t + lado[1] * q + lado[2] * q * q
    soft = .006 + .05 * step01(.85, .35, x) + .030 * step01(3.7, 4.1, x)
    y = plan(x) - smax(up, below(np.clip(t, -.75, .1)), soft)
    for xa in (FA, RA): r = np.hypot(x - xa, (z - RW) * .95); y = y + .022 * step01(.62, .46, r) * step01(-.02, .05, shoulder(x) - z)      # para-lama abre em volta da roda
    return y

def wind_x(y, z): t = z - 1.0; return vidro[0] + vidro[1] * t + vidro[2] * t * np.abs(t) + .075 * (np.abs(y) / .65)**2.2
_meio = lambda a: a * np.tanh(a / .10)          # tangente reta no meio do carro: sem isso os dois lados se encontram num vinco
def front_x(a): return bico(_meio(np.minimum(a, .9)))
def rear_x(a, z=1.): return rabo(_meio(np.minimum(a, .9))) + rabo_alto(np.clip(z, .5, 1.2)) * np.minimum(a / .75, 1.2)**2

def _ny(f, y, *k): return np.sqrt(1 + ((f(y + 2e-3, *k) - f(np.maximum(y - 2e-3, 0), *k)) / 4e-3)**2)
def lower(x, y, z):
    a = np.abs(y); fade = step01(.12, .45, x) * step01(1.6, 1.1, x)
    dome = .012 * step01(.035, -.035, a - .46 - .20 * (x - .3)) * fade      # centro do capô mais alto, com um vinco de cada lado
    top = (z - (hood(x) + dome - crown(x) * (a / .75)**2.6)) / 1.05
    side = a - side_y(x, z)
    front = (nose(z) + front_x(a) - x) / np.minimum(nslope(nose, z), 2.2) / _ny(front_x, a)
    rear = (x - (tail(z) - rear_x(a, z))) / np.minimum(nslope(tail, z), 1.8) / _ny(rear_x, a, z)
    F = smax(top, front, .030)
    F = smax(F, side, .035 + .04 * step01(1.2, .5, x) + .05 * step01(2.9, 3.6, x))
    F = smax(F, rear, .030 + .025 * step01(.80, 1.0, z))          # a ponta da tampa é arredondada: quina viva serrilha o reflexo
    bot = .258 - .012 * step01(.9, .5, x)
    return smax(F, bot - z, .035)

def _gh(x, y, z): t = z - 1.0; return (np.abs(y) - (belt_y(x) - cabine[0] * t - cabine[1] * t * np.abs(t))) / 1.13
def upper(x, y, z, piso=1.0):
    a = np.abs(y)
    top = (z - (roof(x) - cabine[2] * (a / .60)**2.2)) / nslope(roof, x); ws = (wind_x(y, z) - x) / 2.0
    F = smax(_gh(x, y, z), top, .055); F = smax(F, ws, .030)
    return smax(smax(F, (x - tail(z) + rear_x(a, z)) / _ny(rear_x, a, z), .055), piso - z, .03)
def pillar(x, y, z): return _gh(x, y, z) - (wind_x(y, z) - x) / 2.0 + .018
def raw(x, y, z): return smin(lower(x, y, z), upper(x, y, z), .030 + .09 * step01(3.0, 3.7, x) * step01(4.34, 4.1, x))      # a coluna traseira escorre para o ombro sem degrau

def u_front(x, y): return np.abs(y) + x - front_x(np.abs(y)) * .4
def u_rear(x, y): return np.abs(y) + (L - x)

def medidas():
    """Diferença para as cotas oficiais: comprimento, altura e largura da carroceria (o ajuste usa como régua)."""
    z = np.linspace(.25, 1.18, 60); a = np.full(60, RA)
    return np.array([np.min(nose(z)) + bico(np.zeros(1))[0], np.max(tail(z) - rear_x(0 * z, z)) - L, np.max(roof(np.linspace(2, 3, 40))) - 1.549, np.max(side_y(np.r_[a, a - 1.0, a - 2.533], np.r_[z, z, z])) - HW, *np.maximum(belt_y(np.linspace(1.4, 3.6, 12)) - side_y(np.linspace(1.4, 3.6, 12), np.full(12, 1.0)) + .012, 0)])
