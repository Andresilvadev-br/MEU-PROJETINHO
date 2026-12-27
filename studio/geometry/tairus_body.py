"""Wolks Tairus — carroceria. x cresce do para-choque dianteiro para trás, y para a esquerda, z para cima (metros)."""
import sys
import numpy as np
from sdfkit import *

L, FA, RA, RW, HW = 4.272, 0.855, 3.421, 0.329, 0.8785

# ---------- curvas-mestras: pontos medidos na foto lateral oficial, com o entre-eixos como régua ----------
hood = spline([(-.05, .690), (.05, .750), (.11, .782), (.18, .824), (.265, .862), (.435, .918), (.605, .954), (.843, .983), (1.10, 1.002), (1.35, 1.018), (2.0, 1.03), (3.0, 1.06), (3.6, 1.092), (3.95, 1.104), (4.13, 1.100), (4.3, 1.085)])
plan = spline([(0, .835), (.4, .855), (.855, .866), (1.5, .864), (2.2, .864), (2.9, .868), (3.42, .874), (3.80, .860), (4.05, .825), (4.27, .770)])
nose = spline([(.12, .20), (.19, .115), (.245, .055), (.285, .030), (.33, .030), (.40, .022), (.47, .012), (.53, .008), (.572, .020), (.606, .048), (.64, .064), (.70, .074), (.76, .086), (.80, .110), (.86, .20), (.95, .36)])
tail = spline([(.15, 4.08), (.25, 4.165), (.34, 4.222), (.46, 4.264), (.58, 4.272), (.645, 4.266), (.685, 4.238), (.725, 4.180), (.78, 4.150), (.86, 4.140), (.95, 4.144), (1.03, 4.142), (1.072, 4.122), (1.12, 4.06), (1.2, 3.95), (1.3, 3.80)])
below = spline([(-.80, .120), (-.70, .078), (-.61, .036), (-.55, .010), (-.51, .002), (-.47, .010), (-.44, .018), (-.40, .019), (-.27, .018), (-.13, .019), (-.055, .015), (-.022, .007), (0, 0), (.1, -.028)])
roof = spline([(1.70, 1.300), (1.85, 1.365), (1.97, 1.408), (2.12, 1.440), (2.38, 1.463), (2.70, 1.466), (3.05, 1.448), (3.30, 1.419), (3.47, 1.388), (3.60, 1.335), (3.70, 1.290), (3.87, 1.206), (4.0, 1.138), (4.11, 1.074)])
belt_y = spline([(1.0, .752), (1.5, .766), (2.0, .780), (2.43, .785), (3.0, .787), (3.59, .782), (3.8, .752), (4.15, .665)])   # largura da cabine, triangulada em três fotos (tri.py)
shoulder = spline([(0, .772), (.5, .798), (.9, .820), (1.364, .849), (1.889, .877), (2.42, .899), (3.012, .925), (3.468, .945), (3.827, .960), (4.3, .975)])   # vinco lateral, medido na foto 3/4
belt_z = spline([(1.2, .954), (1.833, .993), (2.406, 1.024), (3.0, 1.058), (3.24, 1.073), (3.7, 1.100)])

front_c = .052  # recuo extra dos cantos dianteiros
rear_c = .285   # recuo dos cantos traseiros, medido na foto 3/4 de traseira
def nslope(f, t, e=1e-3): return np.sqrt(1 + ((f(t + e) - f(t - e)) / (2 * e))**2)

def side_y(x, z):
    t = z - shoulder(x); q = smax(t - .045, 0 * t, .02); up = .22 * t + .45 * q + 2.5 * q * q
    soft = .007 + .09 * step01(1.15, .45, x) + .060 * step01(3.55, 4.0, x)
    y = plan(x) - smax(up, below(np.clip(t, -.8, .1)), soft)
    y = y - .022 * step01(.42, .30, z) * step01(.55, .25, x)
    y = y - .050 * step01(.86, .62, z) * step01(3.80, 4.15, x)                     # o canto do para-choque fecha mais que a lanterna
    for xa in (FA, RA):
        r = np.hypot(x - xa, z - RW); y = y + .024 * step01(.60, .41, r)
    return y

def wind_x(y, z): return 1.070 + (z - 1.0) * 1.98 + .28 * (z - 1.0)**2 + .085 * (np.abs(y) / .7)**2.2

def lower(x, y, z):
    a = np.abs(y)
    fade = step01(.10, .40, x) * step01(1.6, 1.2, x); dome = (.011 * step01(.022, -.022, a - .355 - .125 * (x - .2)) + .008 * step01(.022, -.022, a - .462 - .165 * (x - .2))) * fade   # dois vincos de cada lado
    top = (z - (hood(x) + dome - .050 * (a / .75)**2.4)) / 1.03
    side = a - side_y(x, z)
    xf = nose(z) + (.245 + front_c) * (a / .84)**3.0 + .02 * (a / .84)**8
    front = (xf - x) / np.minimum(nslope(nose, z), 2.2)
    xr = tail(z) - (rear_c + .045 * step01(.82, .60, z)) * (a / .84)**3.0
    rear = (x - xr) / np.minimum(nslope(tail, z), 1.6)
    F = smax(top, front, .045)                                                      # quina do capô sobre a grade
    F = smax(F, side, .050 + .080 * step01(1.3, .5, x))
    F = smax(F, rear, .085)
    bot = .185 + .03 * step01(.5, 0, x) + .11 * step01(3.7, 4.27, x)
    return smax(F, bot - z, .05)

def upper(x, y, z, piso=.90):
    a = np.abs(y); t = z - 1.0
    side = (a - (belt_y(x) - .50 * t - .06 * t * np.abs(t))) / 1.12
    top = (z - (roof(x) - (.034 * (a / .60)**2.2))) / nslope(roof, x)
    ws = (wind_x(y, z) - x) / 2.30
    F = smax(side, top, .060)
    F = smax(F, ws, .032)
    return smax(smax(F, x - 4.098 + rear_c * (a / .84)**3, .03), piso - z, .03)   # sempre por dentro da traseira, senão faz calombo na divisa da tampa

def pillar(x, y, z):
    """Negativo onde quem manda é o para-brisa; a borda do vidro acompanha a quina da coluna em toda a altura."""
    t = z - 1.0; return (np.abs(y) - (belt_y(x) - .50 * t - .06 * t * np.abs(t))) / 1.12 - (wind_x(y, z) - x) / 2.30 + .016
def raw(x, y, z): return smin(lower(x, y, z), upper(x, y, z), .035)

def u_front(x, y): return np.abs(y) + x - front_c * (np.abs(y) / .84)**3
def u_rear(x, y): return np.abs(y) + (L - x)
def _sq(dx, dz, p): return (np.abs(dx)**p + np.abs(dz)**p)**(1 / p)
def arch(x, z, r, p=2.25): return np.minimum(_sq(x - FA, z - RW, p), _sq(x - RA, z - RW, p)) - r

# ---------- contornos (projeções 2D) ----------
def rib(pts, n=8): return curve(pts, n)
LAMP = np.r_[rib([(.602, .799), (.80, .823), (.955, .840), (1.10, .853), (1.225, .859)], 4), rib([(1.262, .845), (1.225, .800), (1.168, .748), (1.125, .726)], 4), rib([(1.075, .717), (.945, .707), (.855, .699), (.750, .715)], 4), [(.537, .714)]]     # frente 2025: medida nas fotos de frente e 3/4
GRILLE = [(-.1, .797), (.470, .798), (.470, .765), (.436, .703), (-.1, .703)]
INTAKE = np.r_[[(-.1, .607), (.330, .607)], rib([(.398, .592), (.467, .577), (.550, .522), (.631, .489), (.668, .455), (.694, .404), (.702, .366)], 4), rib([(.669, .318), (.607, .308), (.472, .297), (.30, .300)], 4), [(-.1, .300)]]
INNER = np.r_[[(-.1, .588), (.36, .588)], rib([(.467, .567), (.551, .484), (.602, .423), (.653, .362), (.650, .334), (.612, .318)], 4), [(.472, .309), (-.1, .309)]]     # vão interno, sem a moldura
BLADE = [(.705, .603), (.86, .613), (.995, .617), (1.030, .592), (1.092, .386), (1.012, .391), (.905, .572), (.80, .590)]
TAILL = np.r_[[(-.1, .941), (.592, .936), (.804, .899), (.857, .892), (1.189, .887)], rib([(1.230, .925), (1.272, .965), (1.288, .985), (1.272, 1.009), (1.227, 1.036), (1.198, 1.046)], 4), [(1.009, 1.057), (.847, 1.061), (.462, 1.064), (-.1, 1.066)]]
dlo_top = spline([(1.9, 1.272), (2.03, 1.322), (2.258, 1.363), (2.471, 1.374), (2.782, 1.371), (3.126, 1.351), (3.30, 1.315), (3.404, 1.272), (3.56, 1.165)])
_x = np.linspace(2.03, 3.20, 26); _xb = np.linspace(3.40, 1.33, 26)
DLO = np.r_[rib([(1.300, .972), (1.545, 1.090), (1.775, 1.208), (2.03, 1.322)], 6), np.c_[_x, dlo_top(_x)][1:], rib([(3.20, float(dlo_top(3.20))), (3.32, 1.306), (3.41, 1.266), (3.50, 1.203), (3.546, 1.162), (3.530, 1.128), (3.40, float(belt_z(3.40)) + .010)], 5)[1:], np.c_[_xb, belt_z(_xb) + .010][1:]]
def dlo(x, z, grow=0.0): return polygon(x, z, DLO) - grow
base_x = lambda y: 1.088 + .085 * (np.abs(y) / .7)**2.2      # borda de trás do capô: curva única, paralela à base do vidro
WS = [(-.1, .97), (.735, .97), (.735, 1.016), (.710, 1.10), (.690, 1.17), (.660, 1.24), (.630, 1.31), (.600, 1.362), (-.1, 1.384)]
RG = np.r_[[(3.60, -.1), (3.60, .572)], rib([(3.72, .587), (3.85, .590), (3.930, .578), (3.966, .545), (4.011, .325), (4.030, .02)], 5), [(4.031, -.1)]]
ROOF = [(1.6, -.1), (1.6, .59), (1.95, .540), (2.4, .552), (3.1, .538), (3.44, .520), (3.455, -.1)]
def _hx():
    xs = np.linspace(.42, 1.22, 14); return np.c_[xs, .668 + .060 * (xs - .42)]
HOOD = np.r_[[(-.2, -.1), (-.2, .446)], rib([(.08, .446), (.16, .449), (.26, .462), (.33, .488), (.45, .540), (.66, .590), (.85, .628), (1.10, .675), (1.22, .698)], 5), [(1.34, .715), (1.34, -.1)]]
bcut = lambda z: np.interp(z, [.30, .55, .87, 1.026, 1.40], [2.366, 2.371, 2.381, 2.412, 2.484])          # divisa entre as portas
_xf = np.linspace(2.02, float(bcut(1.39)), 8); _xr = np.linspace(float(bcut(1.39)), 3.09, 14); _zb = [1.026, .87, .55, .30]
FD = np.r_[rib([(1.316, .300), (1.296, .42), (1.286, .62), (1.283, .836), (1.290, .945)], 6), rib([(1.300, .998), (1.530, 1.114), (1.760, 1.232), (2.02, float(dlo_top(2.02)) + .026)], 6), np.c_[_xf, dlo_top(_xf) + .026][1:], np.c_[bcut(_zb), _zb]]
RD = np.r_[np.c_[bcut(_zb[::-1]), _zb[::-1]], np.c_[_xr, dlo_top(_xr) + .026], rib([(3.118, 1.372), (3.176, 1.23), (3.238, 1.085), (3.288, .990), (3.292, .915), (3.262, .815), (3.190, .690), (3.077, .5415), (2.99, .40), (2.955, .300)], 6)]
FB = np.r_[[(-.3, .10), (.60, .10), (.60, .50)], rib([(.565, .640), (.52, .715), (.49, .760)], 4), [(.30, .778), (-.3, .778)]]
RB = np.r_[[(3.62, .10), (3.62, .535)], rib([(3.732, .674), (3.791, .747), (3.881, .883), (3.915, .95)], 4), [(4.6, .95), (4.6, .10)]]
GATE = np.r_[[(-.1, .698)], rib([(.500, .699), (.540, .703), (.571, .718), (.592, .751), (.608, .795), (.6145, .842), (.6135, .893), (.588, 1.061)], 5), rib([(.597, 1.136), (.610, 1.185), (.608, 1.242), (.594, 1.303), (.575, 1.342), (.535, 1.368), (.46, 1.385)], 5), [(.40, 1.6), (-.1, 1.6)]]   # traçada sobre a foto, os dois lados conferem
HANDLE = {"f": (2.242, .866), "r": (3.100, .922)}

lowz = spline([(0, .296), (.075, .300), (.135, .360), (.20, .374), (.30, .378), (.60, .366), (1.3, .358), (2.96, .412), (3.60, .470), (3.80, .515), (3.92, .524), (3.973, .533), (4.016, .561), (4.056, .596), (4.091, .608), (4.185, .616), (4.27, .619)])
def cladline(x, z): return smin(arch(x, z, .455, 2.5), z - lowz(np.clip(x, 0, 4.27)), .035)      # negativo onde é plástico
def door_f2(x, z, poly): return np.maximum(polygon(x, z, poly), .003 - cladline(x, z))           # contorno real da porta: a soleira plástica fica na carroceria
def quarter(x, z): return np.maximum(dlo(x, z), 3.250 - .43 * (z - 1.08) - x)                      # vidro fixo traseiro

_B1 = ([0, .345, .424, .474, .595, .762, .95], [.607, .607, .614, .630, .668, .704, .725]); _B2 = ([0, .449, .534, .595, .95], [.642, .640, .645, .668, .668])
def body(x, y, z):
    """Forma final: baixos-relevos esculpidos sobre a superfície-mestra."""
    F = raw(x, y, z); a = np.abs(y)
    hx, hz = np.where(x < 2.6, 2.242, 3.100), np.where(x < 2.6, .866, .922)       # concha das maçanetas
    q = np.sqrt(((x - hx) / .085)**2 + ((z - hz) / .024)**2)
    F = F + .016 * step01(1.0, .25, q) * (a > .6)
    F = F + .016 * step01(.012, -.014, np.maximum(a - .60 + .5 * np.maximum(.43 - z, 0), np.abs(z - .395) - .040)) * (x > 3.9)   # degrau do para-choque traseiro
    on = step01(.52, .34, x); c1 = np.interp(a, _B1[0], _B1[1]); c2 = np.interp(a, _B2[0], _B2[1])
    F = F - .013 * step01(-.008, .026, c1 - z) * step01(.355, .375, z) * step01(.33, .40, a) * on                                   # "bigode": a faixa inclinada salta à frente
    F = F + .012 * step01(-.006, .016, c2 - z) * step01(-.004, .010, z - c1 + .012) * step01(.60, .50, a) * on                       # sombra acima da boca
    F = F - .010 * step01(.308, .292, z) * step01(.222, .245, z) * on                                                             # lábio inferior
    return F

# ---------- medidas que a casca e os geradores comuns pedem
CAIXA = ((-.02, 0, .15), (4.30, .92, 1.54)); ARCO_Y = .50; WS_X = 2.14; RG_Z = 1.085; HOOD_Z = .790; ROOF_Z = 1.30; GATE_X = 3.46; GATE_Z = .655; PARA_X = 1.42
DIV = [(2.326, .21, 1.02), (2.512, .065, 1.02), (3.196, -.43, 1.08), (3.252, -.43, 1.08)]
TRI = 1.475; LANT_Z = .975; TRINCO = (.115, 0, .752); FECHO = {"f": (2.350, .800), "r": (3.205, .840)}; FECHO_T = (4.055, 0, .735)
PIV = dict(hood=(1.255, 0, 1.030), tailgate=(3.470, 0, 1.372), door_f=(1.310, .842, .70), door_r=(2.400, .846, .70), mirror=(1.500, .790, 1.010))
def arch_r(x, z, r): return _sq(x - RA, z - RW, 2.25) - r
def gate(x, y, z): return polygon(np.abs(y), z, GATE, .01)
def skid(x, y, z): return np.where(x < 3, 9., polygon(np.abs(y), z, [(-.1, .1), (.52, .1), (.60, .320), (.50, .335), (-.1, .335)], .01))
def cortes(P, m):
    fr = lambda x: x - 1.6
    P["lens_head"], m = split(m, lambda x, y, z: np.maximum(polygon(u_front(x, y), z, LAMP, .006), fr(x)), body, .004)
    P["open_grille"], m = split(m, lambda x, y, z: np.maximum(polygon(np.abs(y), z, GRILLE, .006), x - .5), body, .003)
    P["open_intake"], m = split(m, lambda x, y, z: np.maximum(polygon(np.abs(y), z, INTAKE, .012), x - .45), body, .002)
    P["lens_drl"], m = split(m, lambda x, y, z: np.maximum(polygon(u_front(x, y), z, BLADE), fr(x)), body, .002)
    P["lens_tail"], m = split(m, lambda x, y, z: np.maximum(polygon(u_rear(x, y), z, TAILL, .006), 3.0 - x), body, .004)
    return m
def build(h=.010, log=print): import casca; return casca.build(sys.modules[__name__], h, log)
FRIT = (1.046, 1.356); GT_K = (1.137, .30); CUBO = .700; LIMP_Z = 1.022; LIMP = (("wiper_l", .47, -.16, .575), ("wiper_r", -.115, -.525, -.045))
def caixa(xa, th): R_ = .3835 / (np.abs(np.cos(th))**2.25 + np.abs(np.sin(th))**2.25)**(1 / 2.25); return xa + R_ * np.cos(th), RW + R_ * np.sin(th)
def escape(k): import tairus_rosto; tairus_rosto.escape(k)
COLUNA_A = ([.96, 1.090, 1.208, 1.322, 1.40], [1.300, 1.545, 1.775, 2.03, 2.33])      # borda da frente da janela: alturas e posições
def painel(k): import tairus_cabine; tairus_cabine.painel(k)
def teto(k): import tairus_cabine; tairus_cabine.teto(k)
def rosto(k, P): import tairus_rosto; tairus_rosto.rosto(k, P)

if __name__ == "__main__": import casca; casca.prova(sys.modules[__name__])
