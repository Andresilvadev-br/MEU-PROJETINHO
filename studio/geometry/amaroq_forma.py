"""Wolks Amaroq Extreme V6 — forma da carroceria (só a superfície). x cresce do para-choque dianteiro para trás, y para a esquerda, z para cima (metros).
Picape de cabine dupla: frente e laterais (lower), cabine de traseira em pé (upper) e para-choque traseiro à parte. A caçamba é cavada em amaroq_body.
Cotas medidas em fotos de estudo com o entre-eixos de 3.097 mm como régua; nenhuma foto ou malha de terceiros entra no modelo."""
import numpy as np
from sdfkit import *

L, FA, RA, RW, HW = 5.350, 1.000, 4.097, .3815, .9515

# ---------- curvas-mestras, acertadas pelo contorno das vistas (ferramentas/acerta_forma.py)
T = dict(
    hood=[(0, 1.0132), (0.06, 1.0725), (0.12, 1.1136), (0.2, 1.1456), (0.35, 1.1840), (0.55, 1.2206), (0.8, 1.2564), (1.05, 1.2845), (1.3, 1.3062), (1.6, 1.3046), (2.4, 1.2961), (3.2, 1.3165), (3.6, 1.3420), (3.8, 1.3500), (4.6, 1.3500), (5.3, 1.3500)],
    crown=[(0, 0.0084), (0.3, 0.0265), (0.6, 0.0397), (0.95, 0.0338), (1.3, 0.0129), (1.8, -0.0023), (3.3, -0.0013), (3.7, -0.0192), (5.3, -0.0136)],
    plan=[(0, 0.7809), (0.35, 0.8326), (0.7, 0.8668), (1, 0.8823), (1.45, 0.9054), (1.9, 0.8977), (2.6, 0.8901), (3.3, 0.8848), (3.8, 0.8813), (4.4, 0.8775), (4.8, 0.8634), (5.1, 0.8430), (5.3, 0.8167)],
    nose=[(0.32, 0.1989), (0.36, 0.0992), (0.42, 0.0246), (0.48, 0.0044), (0.55, 0.0008), (0.62, 0.0065), (0.7, 0.0137), (0.76, 0.0172), (0.82, 0.0340), (0.9, 0.0594), (0.97, 0.0720), (1.02, 0.0796), (1.06, 0.1173), (1.1, 0.1883)],
    tail=[(0.45, 5.1064), (0.55, 5.2068), (0.65, 5.2421), (0.8, 5.2572), (0.95, 5.2639), (1.09, 5.2660), (1.2, 5.2582), (1.3, 5.2410), (1.345, 5.2250), (1.4, 5.2030)],
    below=[(-0.8, 0.0764), (-0.68, 0.0398), (-0.6, 0.0158), (-0.52, 0.0022), (-0.45, 0.0055), (-0.38, 0.0148), (-0.28, 0.0159), (-0.18, 0.0137), (-0.08, 0.0118), (0, 0.0127), (0.1, 0.0141)],
    roof=[(1.7, 1.6392), (1.85, 1.7057), (2, 1.7540), (2.2, 1.7905), (2.45, 1.8160), (2.75, 1.8345), (3.05, 1.8449), (3.3, 1.8495), (3.5, 1.8455), (3.7, 1.8268)],
    belt_y=[(1.2, 0.8180), (1.44, 0.8422), (1.8, 0.8678), (2.2, 0.8780), (2.65, 0.8834), (3.1, 0.8851), (3.4, 0.8836), (3.7, 0.8729)],
    shoulder=[(0, 1.0144), (0.5, 1.0432), (0.9, 1.0721), (1.4, 1.0848), (2, 1.0907), (2.7, 1.0992), (3.4, 1.1208), (3.8, 1.1548), (4.5, 1.1624), (5.3, 1.1470)],
    frente=[0.0550, 0.2691, -0.0102],
    traseira=[0.0144, 0.0428],
    vidro=[0.9665, 1.3315, 0.0993, 0.0381],
    cabine=[0.1904, 0.1262, 0.0315],
    costas=[3.7856, 0.1000, 0.0349])
def arma():
    for n, v in T.items(): globals()[n] = spline(v) if np.ndim(v) == 2 else v
arma()
belt_z = spline([(1.45, 1.215), (1.8, 1.235), (2.2, 1.253), (2.58, 1.268), (2.78, 1.280), (3.1, 1.297), (3.4, 1.313), (3.7, 1.33)])

def nslope(f, t, e=1e-3): return np.sqrt(1 + ((f(t + e) - f(t - e)) / (2 * e))**2)

# caixas de roda e alargadores: (x a partir do eixo, z)
_AF = np.array([(-.500, -.6), (-.486, .05), (-.462, .160), (-.418, .270), (-.350, .388), (-.262, .470), (-.150, .502), (.0, .515), (.150, .503), (.262, .462), (.335, .388), (.380, .260), (.420, .100), (.450, -.05), (.470, -.6)])
_AR = np.array([(-.520, -.6), (-.505, .05), (-.485, .170), (-.448, .330), (-.385, .465), (-.292, .548), (-.150, .582), (.0, .590), (.150, .589), (.285, .575), (.362, .520), (.410, .420), (.455, .285), (.520, .110), (.560, -.05), (.575, -.6)])
_OF = np.array([(-.620, -.6), (-.572, .007), (-.540, .134), (-.495, .400), (-.462, .505), (-.410, .578), (-.300, .640), (-.135, .668), (.036, .682), (.209, .683), (.310, .660), (.424, .600), (.500, .505), (.560, .375), (.592, .220), (.625, .05), (.66, -.6)])
_OR = np.array([(-.620, -.6), (-.590, .10), (-.545, .305), (-.495, .480), (-.430, .630), (-.325, .713), (-.135, .748), (.075, .761), (.281, .752), (.400, .700), (.468, .598), (.525, .470), (.560, .360), (.605, .235), (.650, .150), (.70, -.6)])
def _suave(P): return np.r_[P[:2], curve(P[2:-1], 6), P[-1:]]
_AF, _AR, _OF, _OR = map(_suave, (_AF, _AR, _OF, _OR))
def _abre(P, x, z, xa): return polygon(x - xa, z - RW, P, .0)
def arch(x, z, r): return np.minimum(_abre(_AF, x, z, FA), _abre(_AR, x, z, RA)) - (r - .380)
def arch_r(x, z, r): return _abre(_AR, x, z, RA) - (r - .380)
def aba(x, z): return np.minimum(_abre(_OF, x, z, FA), _abre(_OR, x, z, RA))          # dentro do alargador: negativo

def side_y(x, z, ab=1):
    t = z - shoulder(x); q = smax(t - .05, 0 * t, .04); up = .10 * smax(t, 0 * t, .06) + .75 * q + 1.2 * q * q
    y = plan(x) - smax(up, below(np.clip(t, -.80, .1)), .02)
    if ab:
        d = -aba(x, z); y = y + .012 + step01(.0, .140, d) * np.maximum(.977 - .012 - y, 0)          # só vale dentro do alargador: fora dele a lataria usa ab=0
    return y

def wind_x(y, z): t = z - 1.0; return vidro[0] + vidro[1] * t + vidro[2] * t * np.abs(t) + vidro[3] * (np.abs(y) / .65)**2.2
def front_x(a): return frente[0] * (a / .84)**2.1 + frente[1] * (a / .84)**4.2
def rear_x(a, z=1.): return traseira[0] * (a / .84)**2.1 + traseira[1] * (a / .84)**9
_bot = spline([(0, .400), (.30, .352), (.60, .345), (1.5, .395), (3.5, .400), (4.0, .43), (4.6, .500), (5.1, .560)], False)

def paraf(x, y, z):
    """Para-choque traseiro: uma peça que sobra para trás da tampa, mais baixa no meio, onde vai a placa."""
    a = np.abs(y); meio = step01(.50, .38, a); topo = .795 - .085 * meio - .02 * step01(.80, .93, a); base = .545 + .03 * step01(.6, .9, a)
    c = 5.350 - .040 * (a / .84)**2.2 - .10 * step01(.72, .96, a) - .020 * step01(.72, .55, z)
    F = smax(z - topo, base - z, .03); F = smax(F, x - c, .045); F = smax(F, (a - .900 - .035 * step01(5.02, 5.2, x)), .06); return smax(F, 5.04 - x, .03)

def lower(x, y, z, ab=1):
    a = np.abs(y)
    vinc = .017 * step01(.026, -.026, a - .40 - .10 * (x - .3)) * step01(.15, .45, x) * step01(1.6, 1.3, x)      # centro do capô mais alto, com um vinco de cada lado
    top = (z - (hood(x) + vinc - crown(x) * (a / .75)**2.5)) / 1.03
    side = a - side_y(x, z, ab)
    df = 2.1 * frente[0] * (a / .84)**1.1 / .84 + 4.2 * frente[1] * (a / .84)**3.2 / .84
    front = (nose(z) + front_x(a) * (1 + frente[2] * step01(.55, .95, z)) - x) / np.sqrt(np.minimum(nslope(nose, z), 2.2)**2 + np.minimum(df, 3.)**2)
    rear = (x - (tail(z) - rear_x(a, z))) / np.minimum(nslope(tail, z), 1.8)
    F = smax(top, front, .035)
    F = smax(F, side, .045 + .05 * step01(1.3, .6, x) - .020 * step01(3.5, 3.9, x))
    F = smax(F, rear, .030)
    F = smax(F, _bot(x) - z, .035)
    return F

def _gh(x, y, z): t = z - 1.0; return (np.abs(y) - (belt_y(x) - cabine[0] * t - cabine[1] * t * np.abs(t))) / 1.06
def upper(x, y, z, piso=1.12):
    a = np.abs(y)
    top = (z - (roof(x) - cabine[2] * (a / .60)**2.2)) / nslope(roof, x); ws = (wind_x(y, z) - x) / 1.72
    F = smax(_gh(x, y, z), top, .075); F = smax(F, ws, .030)
    tras = x - (costas[0] - costas[1] * (z - 1.3) - costas[2] * (a / .7)**3)
    return smax(smax(F, tras, .055), piso - z, .03)
def pillar(x, y, z): return _gh(x, y, z) - (wind_x(y, z) - x) / 1.72 + .020
def raw(x, y, z, ab=1): return smin(lower(x, y, z, ab), upper(x, y, z), .030)
def medidas():
    """Diferença para as medidas de fábrica (comprimento e largura), usada pelo acerta_forma."""
    z = np.linspace(.42, .9, 26); return np.array([np.min(nose(z)) * 1., 0.])
