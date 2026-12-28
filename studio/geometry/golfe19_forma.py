"""Wolks Golfe GT 2019 — forma da carroceria (só a superfície). x cresce do para-choque dianteiro para trás, y para a esquerda, z para cima (metros).
Cotas medidas em fotos de estudo com o entre-eixos de 2.631 mm como régua; nenhuma foto ou malha de terceiros entra no modelo."""
import numpy as np
from sdfkit import *

L, FA, RA, RW, HW = 4.268, .853, 3.484, .317, .8995

# ---------- curvas-mestras, acertadas pelo contorno das cinco vistas (ferramentas/acerta_forma.py)
T = dict(
    hood=[(0.02, 0.6406), (0.06, 0.7003), (0.11, 0.7451), (0.16, 0.7734), (0.23, 0.8027), (0.3, 0.8241), (0.387, 0.8461), (0.49, 0.8722), (0.593, 0.8958), (0.696, 0.9134), (0.799, 0.9287), (0.902, 0.9447), (1.005, 0.9617), (1.1, 0.9724), (1.25, 0.9613), (1.5, 0.9245), (2, 0.8922), (2.6, 0.8827), (3.1, 0.8900), (3.5, 0.8954), (3.9, 0.9416), (4.1, 0.9604), (4.3, 0.9730)],
    crown=[(0, 0.0959), (0.6, 0.0579), (1.1, 0.0286), (1.6, 0.0197), (2.4, 0.0369), (3.2, 0.0552), (3.8, 0.0639), (4.3, 0.0720)],
    plan=[(0, 0.8175), (0.42, 0.8508), (0.83, 0.8764), (1.43, 0.9042), (2.13, 0.9033), (2.8, 0.8885), (3.36, 0.8710), (3.75, 0.8342), (4, 0.7902), (4.27, 0.7414)],
    nose=[(0.16, 0.0360), (0.2, 0.0134), (0.25, 0.0029), (0.3, 0.0009), (0.35, 0.0042), (0.41, 0.0029), (0.47, 0.0001), (0.52, 0.0097), (0.57, 0.0405), (0.62, 0.0697), (0.67, 0.1018), (0.72, 0.1358), (0.78, 0.2044), (0.85, 0.3443), (0.95, 0.5876)],
    tail=[(0.16, 4.1031), (0.22, 4.1623), (0.28, 4.2066), (0.33, 4.2328), (0.38, 4.2500), (0.44, 4.2620), (0.5, 4.2680), (0.56, 4.2661), (0.61, 4.2541), (0.65, 4.2096), (0.69, 4.1796), (0.73, 4.1807), (0.78, 4.1937), (0.84, 4.1975), (0.9, 4.1883), (0.94, 4.1731), (0.98, 4.1401), (1.03, 4.1001), (1.08, 4.0639), (1.14, 4.0191), (1.2, 3.9700), (1.27, 3.9019), (1.34, 3.8335), (1.42, 3.7499)],
    below=[(-0.65, 0.0482), (-0.52, 0.0147), (-0.42, 0.0023), (-0.32, -0.0000), (-0.22, -0.0018), (-0.12, -0.0019), (-0.04, 0.0046), (0, -0.0056), (0.1, -0.0222)],
    roof=[(1.35, 1.1240), (1.6, 1.2552), (1.8, 1.3308), (1.95, 1.3781), (2.08, 1.4094), (2.2, 1.4296), (2.41, 1.4489), (2.6, 1.4532), (2.77, 1.4512), (2.98, 1.4478), (3.18, 1.4422), (3.39, 1.4297), (3.6, 1.4160), (3.75, 1.4024), (3.9, 1.3836), (4.05, 1.3584)],
    belt_y=[(1, 0.7221), (1.4, 0.7628), (1.8, 0.7826), (2.2, 0.7946), (2.6, 0.7959), (3, 0.7809), (3.4, 0.7574), (3.8, 0.7111), (4.1, 0.6534)],
    shoulder=[(0, 0.6400), (0.4, 0.6900), (0.7, 0.7160), (1, 0.7340), (1.31, 0.7515), (1.77, 0.7850), (2.39, 0.8110), (2.74, 0.8235), (3.2, 0.8400), (3.7, 0.8580), (4, 0.8680), (4.3, 0.8740)],
    bico=[(0, -0.0113), (0.2, 0.0074), (0.4, 0.0346), (0.5, 0.0624), (0.6, 0.1108), (0.7, 0.1808), (0.8, 0.2980), (0.9, 0.4517)],
    rabo=[(0, -0.0005), (0.2, 0.0117), (0.4, 0.0204), (0.5, 0.0406), (0.6, 0.0752), (0.7, 0.1415), (0.8, 0.2454), (0.9, 0.3810)],
    rabo_alto=[(0.5, -0.0188), (0.85, 0.0207), (1.2, 0.0722)],
    lado=[0.9090, 0.1068, -5.4894],
    vidro=[1.1781, 1.5202, 0.8929],
    cabine=[0.3966, 0.3012, 0.0275])
def arma():
    for n, v in T.items(): globals()[n] = spline(v) if np.ndim(v) == 2 else v
arma()

def nslope(f, t, e=1e-3): return np.sqrt(1 + ((f(t + e) - f(t - e)) / (2 * e))**2)

# caixas de roda medidas na lateral, em relação ao cubo
_px = lambda P, u, v: [((a - u) * .002667, (v - b) * .002667) for a, b in P]
_AF = np.array(_px([(323, 960), (324, 883), (326, 840), (330, 807), (341, 777), (353, 757), (368, 739), (386, 724), (406, 712), (436, 701), (466.7, 697), (501, 699), (521, 705), (539, 714), (556, 727), (569, 742.6), (582, 759), (592, 777), (598.5, 822), (603, 860), (604, 960)], 465, 831))
_AR = np.array(_px([(1317, 960), (1317.5, 883), (1319, 845), (1323, 815), (1330, 792), (1338, 773), (1349, 757), (1361, 742.6), (1375, 730), (1391, 720), (1425, 707), (1456, 703), (1490, 706), (1524, 719), (1542, 732), (1558, 746), (1571, 762), (1581, 780.5), (1592.5, 815), (1597, 853), (1597, 960)], 1451.5, 841))
def _suave(P): return np.r_[P[:2], curve(P[2:-1], 9), P[-1:]]
_AF, _AR = _suave(_AF), _suave(_AR)
def _abre(P, x, z, xa):
    """Distância até o contorno da caixa de roda. A mais de 12 cm dela basta a distância até o retângulo em volta."""
    u, v = x - xa, z - RW; (a, c), (b, d) = P.min(0), P.max(0); q = np.hypot(np.maximum(np.maximum(a - u, u - b), 0), np.maximum(np.maximum(c - v, v - d), 0))
    return q if np.size(q) and np.min(q) > .12 else polygon(u, v, P, .0)
def arch(x, z, r): return np.minimum(_abre(_AF, x, z, FA), _abre(_AR, x, z, RA)) - (r - .380)
def arch_r(x, z, r): return _abre(_AR, x, z, RA) - (r - .380)

_ombro = spline([(.0, 0), (.12, 0), (.30, .014), (.42, .025), (.60, .027), (.85, .020), (1.10, .013), (1.35, .009), (1.60, 0)]); _omb = lambda x: _ombro(np.clip(x, 0, 1.6))
def side_y(x, z):
    t = z - shoulder(x); s = np.minimum(t, .100); q = smax(s - .050, 0 * s, .03); up = lado[0] * s + lado[1] * q + lado[2] * q * q + .42 * (t - s)
    soft = .005 + .05 * step01(.85, .35, x) + .025 * step01(3.8, 4.1, x)
    y = plan(x) - smax(up, below(np.clip(t, -.75, .1)), soft)
    for xa in (FA, RA): r = np.hypot(x - xa, (z - RW) * .95); y = y + .014 * step01(.56, .42, r) * step01(-.02, .05, shoulder(x) - z)      # para-lama abre em volta da roda
    y = y - .0085 * step01(.001, -.013, t) * step01(-.20, -.03, t) * step01(1.0, 1.35, x) * step01(4.0, 3.75, x)
    y = y - _omb(x) * step01(-.025, .032, t)      # sobre o farol o para-lama recolhe antes do capô
    y = y - .040 * np.exp(-((x - .47) / .12)**2) * step01(.50, .64, z) * step01(.775, .70, z)      # o canto do para-lama fecha na altura do farol
    y = y + .0065 * step01(.068, .026, arch(x, z, .380)) * step01(.20, .26, z)      # aba dos para-lamas, com quina
    return y

def wind_x(y, z): t = z - 1.0; return vidro[0] + vidro[1] * t + vidro[2] * t * np.abs(t) + .085 * (np.abs(y) / .65)**2.2
_meio = lambda a: a * np.tanh(a / .10)          # tangente reta no meio do carro: sem isso os dois lados se encontram num vinco
def front_x(a): return bico(_meio(np.minimum(a, .9)))
def rear_x(a, z=1.): return rabo(_meio(np.minimum(a, .9))) + rabo_alto(np.clip(z, .5, 1.2)) * np.minimum(a / .75, 1.2)**2

def _ny(f, y, *k): return np.sqrt(1 + ((f(y + 2e-3, *k) - f(np.maximum(y - 2e-3, 0), *k)) / 4e-3)**2)
_vc = spline([(0., .37), (.158, .454), (.238, .510), (.317, .547), (.581, .625), (1.032, .720), (1.2, .745), (1.6, .790)], False)      # linha do vinco do capô
def lower(x, y, z):
    a = np.abs(y); fade = step01(.12, .45, x) * step01(1.6, 1.1, x)
    dome = .012 * step01(.020, -.020, a - _vc(np.clip(x, 0, 1.6))) * fade      # centro do capô mais alto, com um vinco de cada lado
    alto = np.interp(x, [1.15, 1.30, 1.55, 2.0, 2.6, 3.2, 3.6, 3.85], [.0, .90, .985, 1.01, 1.035, 1.045, 1.03, .93])      # sob os vidros a lateral sobe até a cabine, sem vala na cintura
    top = (z - (np.maximum(hood(x), alto) + dome - crown(x) * (a / .75)**2.6)) / 1.05
    side = a - side_y(x, z)
    front = (nose(z) + front_x(a) - x) / np.minimum(nslope(nose, z), 2.2) / _ny(front_x, a)
    rear = (x - (tail(z) - rear_x(a, z))) / np.minimum(nslope(tail, z), 1.8) / _ny(rear_x, a, z)
    F = smax(top, front, .030)
    F = smax(F, side, .030 + .035 * step01(1.1, .5, x) + .05 * step01(3.1, 3.7, x))
    F = smax(F, rear, .030 + .025 * step01(.80, 1.0, z))          # a ponta da tampa é arredondada: quina viva serrilha o reflexo
    bot = np.interp(x, [0, .5, .9, 1.3, 3.0, 3.6, 4.0, 4.3], [.178, .178, .200, .205, .205, .215, .225, .225])
    return smax(F, bot - z, .035)

def _gh(x, y, z): t = z - 1.0; return (np.abs(y) - (belt_y(x) - cabine[0] * t - cabine[1] * t * np.abs(t))) / 1.13
def upper(x, y, z, piso=.84):
    a = np.abs(y)
    top = (z - (roof(x) - cabine[2] * (a / .60)**2.2)) / nslope(roof, x); ws = (wind_x(y, z) - x) / 2.0
    F = smax(_gh(x, y, z), top, .055); F = smax(F, ws, .030)
    return smax(smax(F, (x - tail(z) + rear_x(a, z)) / _ny(rear_x, a, z), .055), piso - z, .03)
def pillar(x, y, z): return _gh(x, y, z) - (wind_x(y, z) - x) / 2.0 + .018
def raw(x, y, z): return smin(lower(x, y, z), upper(x, y, z), .026 + .09 * step01(3.2, 3.8, x) * step01(4.25, 4.0, x))      # a coluna traseira escorre para o ombro sem degrau

def u_front(x, y): return np.abs(y) + x - front_x(np.abs(y)) * .4
def u_rear(x, y): return np.abs(y) + (L - x)

def medidas():
    """Diferença para as cotas oficiais: comprimento, altura e largura da carroceria (o ajuste usa como régua)."""
    z = np.linspace(.18, .75, 58); a = np.full(58, RA); xs = np.linspace(1.4, 3.6, 12)
    return np.array([np.min(nose(z)), np.max(tail(z)) - L, np.max(roof(np.linspace(2.2, 3.4, 40))) - 1.456, np.max(side_y(np.r_[a, a - 1.0, a - 2.631], np.r_[z, z, z] + .15)) - HW, *np.maximum(belt_y(xs) - side_y(xs, np.full(12, 1.0)) + .012, 0)])
