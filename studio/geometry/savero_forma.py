"""Wolks Savero (Extrema e Trend) — forma da carroceria (só a superfície), comum às duas até a coluna central. x cresce do para-choque dianteiro para trás,
y para a esquerda, z para cima (metros). Cotas medidas em fotos de estudo com o entre-eixos de 2.752 mm como régua; nenhuma foto ou malha de terceiros entra no modelo.
A caçamba nasce fechada (maciça até a borda); savero_casca abre a boca e savero_cacamba faz o que há dentro."""
import os
import numpy as np
from sdfkit import *

TREND = "trend" in os.environ.get("STUDIO_CORPO", "")          # cabine simples e caçamba longa; sem isto, cabine dupla de duas portas
L, FA, RA, RW, HW = 4.493, .876, 3.628, .3135, .8605
XR, XRS = (2.721, -.25) if TREND else (3.326, -.29)             # parede de trás da cabine na altura da caçamba e quanto ela deita

# ---------- curvas-mestras, acertadas pelo contorno das vistas (ferramentas/acerta_forma.py)
T = dict(
    hood=[(0.156, 0.8071), (0.196, 0.8595), (0.226, 0.8723), (0.296, 0.8955), (0.396, 0.9234), (0.516, 0.9511), (0.656, 0.9756), (0.806, 0.9983), (0.956, 1.0178), (1.106, 1.0328), (1.556, 1.014), (2.256, 1.0229), (2.956, 1.0491), (3.556, 1.0876), (4.056, 1.1265), (4.456, 1.157)],
    crown=[(0.056, 0.1173), (0.356, 0.0979), (0.656, 0.0734), (0.956, 0.0523), (1.156, 0.0385), (1.556, 0.0172), (2.256, 0.0187), (3.056, 0.0227), (4.556, 0.0247)],
    plan=[(0.056, 0.7279), (0.456, 0.7558), (0.876, 0.7833), (1.456, 0.7968), (2.056, 0.8132), (2.756, 0.8281), (3.356, 0.8271), (3.756, 0.8009), (4.156, 0.7644), (4.456, 0.7254)],
    nose=[(0.2, 0.1876), (0.24, 0.0891), (0.28, 0.0452), (0.33, 0.0075), (0.37, 0.0047), (0.42, 0.001), (0.48, 0.0007), (0.53, 0.0051), (0.56, 0.0178), (0.6, 0.0562), (0.63, 0.0741), (0.67, 0.0797), (0.72, 0.0803), (0.78, 0.1001), (0.82, 0.1401), (0.86, 0.1816), (0.92, 0.2852)],
    tail=[(0.25, 4.0211), (0.3, 4.2416), (0.335, 4.3867), (0.36, 4.4436), (0.42, 4.4903), (0.5, 4.4867), (0.56, 4.4937), (0.62, 4.48), (0.65, 4.4522), (0.68, 4.4158), (0.72, 4.4147), (0.8, 4.4235), (0.9, 4.4232), (0.98, 4.416), (1.03, 4.3972), (1.08, 4.3742), (1.12, 4.3416)],
    below=[(-0.75, 0.1215), (-0.65, 0.074), (-0.55, 0.0444), (-0.45, 0.0149), (-0.35, -0.0046), (-0.25, -0.0071), (-0.15, -0.0106), (-0.06, -0.001), (0, 0.0051), (0.1, 0.0186)],
    roof=[(1.556, 1.333), (1.756, 1.410), (1.906, 1.449), (2.056, 1.477), (2.256, 1.502), (2.456, 1.5180), (2.656, 1.5245), (2.956, 1.5205), (3.256, 1.504), (3.456, 1.488)],
    belt_y=[(1.156, 0.6566), (1.37, 0.6734), (1.7, 0.6865), (2.1, 0.6993), (2.5, 0.7072), (3, 0.7149), (3.456, 0.7199)],
    shoulder=[(0.056, 0.6278), (0.556, 0.6871), (0.956, 0.7271), (1.356, 0.7619), (1.856, 0.7871), (2.456, 0.808), (3.056, 0.823), (3.656, 0.8364), (4.056, 0.8431), (4.556, 0.849)],
    frente=[0.3574, -0.0802, -0.4104],
    traseira=[-0.0009, 0.1172, 0.5284],
    vidro=[1.0106, 1.4313, 0.8173, 0.137],
    cabine=[0.2984, 0.0821, 0.0638])
def arma():
    for n, v in T.items(): globals()[n] = spline(v) if np.ndim(v) == 2 else v
arma()
def nslope(f, t, e=1e-3): return np.sqrt(1 + ((f(t + e) - f(t - e)) / (2 * e))**2)

def arch(x, z, r): return np.minimum(np.hypot(x - FA, z - RW), np.hypot(x - RA, z - RW)) - r
def arch_r(x, z, r): return np.hypot(x - RA, z - RW) - r

def side_y(x, z):
    t = z - shoulder(x); q = smax(t - .06, 0 * t, .05); up = .10 * t + .45 * q
    y = plan(x) - smax(up, below(np.clip(t, -.75, .1)), .020)
    for xa in (FA, RA):
        r = np.hypot(x - xa, (z - RW) * .95); y = y + .012 * step01(.62, .42, r) * step01(-.02, .06, shoulder(x) - z)      # para-lama abre em volta da roda
    return y

def wind_x(y, z): t = z - 1.0; return vidro[0] + vidro[1] * t + vidro[2] * t * np.abs(t) + vidro[3] * (np.abs(y) / .65)**2.2
def front_x(a): return frente[0] * (a / .80)**2.1 + frente[1] * (a / .80)**5.
def rear_x(a, z=1.): return traseira[0] * (a / .80)**2.1 + traseira[1] * (a / .80)**9 * (1 + traseira[2] * step01(.70, .62, z))

_LINHA = np.array([(1.30, .912), (1.4876, .9265), (1.7792, .9465), (2.1116, .971), (2.4228, .9915), (2.777, 1.0235), (3.04, 1.055), (3.40, 1.070)]).T
def cab(x): return step01(1.14, 1.36, x) * step01(XR - .02, XR - .30, x)      # trecho da cabine: ali o ombro acaba na linha dos vidros e o vidro desce liso até ele
def lower(x, y, z):
    a = np.abs(y)
    vinc = .010 * step01(.030, -.030, a - .40 - .14 * (x - .3)) * step01(.18, .45, x) * step01(1.5, 1.1, x)      # centro do capô mais alto, com um vinco de cada lado
    w = cab(x); top = (z - ((hood(x) + vinc - crown(x) * (a / .72)**2.5) * (1 - w) + np.interp(x, *_LINHA) * w)) / 1.05
    side = a - side_y(x, z)
    df = 2.1 * frente[0] * (a / .80)**1.1 / .80 + 5. * frente[1] * (a / .80)**4 / .80
    front = (nose(z) + front_x(a) * (1 - frente[2] * step01(.55, .72, z)) - x) / np.sqrt(np.minimum(nslope(nose, z), 2.2)**2 + np.minimum(df, 3.)**2)
    rear = (x - (tail(z) - rear_x(a, z))) / np.minimum(nslope(tail, z), 1.8)
    F = smax(top, front, .025)
    F = smax(F, side, .030 + .055 * step01(1.3, .5, x))
    F = smax(F, rear, .045 + .05 * step01(.70, .60, z))
    bot = .205 + .030 * step01(.55, 1.2, x) + step01(3.95, 4.35, x) * (.060 + .03 * step01(.76, .52, a))
    return smax(F, bot - z, .035)

def wall_x(y, z): return XR + XRS * (z - 1.10) - .035 * (np.abs(y) / .70)**6
def _gh(x, y, z): t = z - 1.0; return (np.abs(y) - (belt_y(x) - cabine[0] * t - cabine[1] * t * np.abs(t))) / 1.10
def upper(x, y, z, piso=.80):
    a = np.abs(y)
    top = (z - (roof(x) - cabine[2] * (a / .60)**2.4)) / nslope(roof, x); ws = (wind_x(y, z) - x) / 2.05
    F = smax(_gh(x, y, z), top, .070); F = smax(F, ws, .030)
    return smax(smax(F, (x - wall_x(y, z)) / 1.04, .035), piso - z, .03)
def pillar(x, y, z): return _gh(x, y, z) - (wind_x(y, z) - x) / 2.05 + .020
def raw(x, y, z): return smin(lower(x, y, z), upper(x, y, z), .035 - .023 * cab(x) + .05 * step01(XR - .35, XR - .10, x))
def medidas():
    """Diferença para as medidas de fábrica (comprimento e largura), usada pelo acerta_forma."""
    z = np.linspace(.34, .8, 26); X, Z = np.meshgrid(np.linspace(.8, 3.7, 23), np.linspace(.40, .95, 25)); return np.array([np.max(tail(z)), np.min(nose(z)), np.max(side_y(X, Z)) - .850, np.max(roof(np.linspace(2, 2.5, 20))) - 1.536]) - [L, 0, 0, 0]
