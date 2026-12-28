"""Wolks Golfe GT 2019 — recortes, folgas e medidas da carroceria. A superfície está em golfe19_forma.py.
Os contornos foram medidos em cinco vistas com a mesma câmera que acertou a forma; nenhuma foto ou malha de terceiros entra no modelo."""
import sys
from golfe19_forma import *
from golfe19_forma import _abre, _gh, _AF, _AR

front_c, rear_c = .0, .0
def u_front(x, y): return np.abs(y) + x
def u_rear(x, y): return np.abs(y) + (L - x)
def rib(pts, n=8): return curve(pts, n)
belt_z = spline([(1.30, .904), (1.345, .906), (1.62, .935), (2.0, .972), (2.385, .995), (2.65, 1.001), (2.936, 1.004), (3.2, 1.009), (3.342, 1.013), (3.46, 1.016)])

# ---------- frente: (distância pelo contorno, altura) ou (y, z)
LAMP = np.r_[[(.499, .586), (.609, .675), (.694, .698), (.843, .7295), (.946, .748)], rib([(1.046, .762), (1.105, .7655), (1.165, .7655), (1.215, .7625)], 4), rib([(1.306, .7450), (1.372, .7255), (1.384, .7180), (1.374, .7040)], 4), rib([(1.326, .660), (1.255, .612), (1.206, .5950), (1.128, .5910)], 4), [(1.056, .5895), (.909, .5835), (.781, .5745), (.692, .5700), (.614, .5740), (.544, .5815)]]
FACE = [(-.2, .679), (.300, .679), (.4535, .6775), (.409, .586), (.400, .580), (-.2, .576)]
GRADE = [(-.2, .672), (.300, .672), (.4430, .6710), (.4055, .5900), (.398, .5860), (-.2, .5820)]
TOMADA = np.r_[[(-.2, .427), (.585, .4255)], [(.560, .380), (.539, .341)], rib([(.518, .312), (.500, .291), (.480, .277), (.462, .2695), (.430, .2650)], 3), [(-.2, .2640)]]
MOLDC = np.r_[[(.516, .2520), (.541, .300), (.578, .345), (.612, .388), (.645, .4275)], rib([(.690, .4320), (.722, .4430), (.770, .4560)], 3), [(.962, .4720)], rib([(1.085, .4795), (1.140, .4710), (1.178, .4500), (1.200, .4050), (1.204, .3650)], 4), [(1.190, .309), (1.172, .2480)]]      # moldura escura do canto
VAO = np.r_[[(.560, .2870), (.588, .3300), (.622, .3750), (.655, .4180)], [(.692, .4235), (.915, .4370)], rib([(1.040, .4425), (1.095, .4350), (1.126, .4120), (1.140, .3730)], 4), rib([(1.137, .3050), (1.120, .2830), (1.087, .2740)], 4), [(.940, .2870), (.783, .2950)]]      # nicho dentro dela
SOBR = np.r_[[(.689, .4360)], rib([(.700, .4530), (.722, .4650), (.760, .4745)], 3), [(.963, .4920), (1.196, .5110), (1.262, .5080)], [(1.215, .4300), (1.190, .4640), (1.140, .4800), (1.085, .4880), (.962, .4805), (.770, .4640), (.722, .4500)]]      # vinco pintado sobre a moldura
LABIO = .2160
# ---------- traseira: (distância pelo contorno, altura) ou (y, z)
LANT = np.r_[rib([(.436, .866), (.4395, .884), (.456, .904), (.482, .926), (.522, .9415), (.580, .9490)], 4), [(.645, .9535), (.811, .9620), (.920, .9660), (1.032, .9680), (1.060, .9600), (1.105, .8980), (1.170, .8480), (1.238, .8035), (1.100, .8045), (.909, .8060), (.735, .8090)], rib([(.660, .8180), (.549, .8395), (.470, .8560)], 3)]
NICHO = [(-.2, .588), (.244, .588), (.262, .567), (.300, .521), (.335, .464), (.350, .430), (-.2, .430)]
GATE_BAIXO = np.r_[[(-.1, .6155), (.429, .6155)], rib([(.475, .6190), (.506, .6295), (.537, .6525), (.560, .6760), (.576, .7010), (.586, .7390), (.592, .8000)], 4), [(.6000, .9640), (.700, .9690), (.80, 1.02), (.80, 1.7), (-.1, 1.7)]]
GATE = np.r_[GATE_BAIXO[:-5], [(.6, .964), (.690, .980), (.655, 1.06), (.60, 1.20), (.545, 1.32), (.50, 1.40), (-.1, 1.42)]]
_gz, _gxx = [.90, .968, 1.000, 1.021, 1.069, 1.195, 1.294, 1.335, 1.409, 1.44], [3.935, 3.932, 3.926, 3.912, 3.880, 3.801, 3.735, 3.702, 3.661, 3.648]
gate_x = lambda z: np.interp(z, _gz, _gxx)          # borda da tampa vista de lado
DIFUSOR = np.r_[[(-.2, .367), (.500, .366)], rib([(.579, .3645), (.683, .3560), (.774, .3340), (.858, .2990), (.945, .2560), (1.000, .2360), (1.089, .2290)], 4), [(1.20, .225), (1.20, .05), (-.2, .05)]]
REFLETOR = [(.628, .4420), (.977, .4350), (1.095, .4270), (1.200, .3990), (1.170, .3960), (.703, .4070)]
# ---------- lateral (x, z)
dlo_top = spline([(1.534, 1.103), (1.640, 1.161), (1.746, 1.215), (1.830, 1.251), (1.908, 1.280), (2.061, 1.322), (2.213, 1.346), (2.377, 1.361), (2.578, 1.367), (2.760, 1.364), (2.936, 1.357), (3.191, 1.344), (3.290, 1.335)])
_x = np.linspace(1.534, 3.250, 44); _xb = np.linspace(3.430, 1.345, 30)
DLO = np.r_[[(1.270, .9230), (1.284, .9550), (1.310, .9790)], np.c_[_x, dlo_top(_x)], rib([(3.250, float(dlo_top(3.250))), (3.310, 1.3320), (3.350, 1.3120), (3.380, 1.2720), (3.426, 1.1800), (3.462, 1.0900), (3.470, 1.0550), (3.460, 1.0250), (3.430, float(belt_z(3.430)))], 5)[1:], np.c_[_xb, belt_z(_xb)][1:], [(1.300, .9035), (1.280, .9080)]]
def dlo(x, z, grow=0.0): return polygon(x, z, DLO) - grow
bcut = lambda z: np.interp(z, [.285, .433, .588, .700, .815, .900, 1.000, 1.120, 1.374, 1.45], [2.403, 2.394, 2.392, 2.396, 2.404, 2.420, 2.449, 2.472, 2.522, 2.536])
_zb = [1.374, 1.240, 1.120, 1.000, .900, .815, .700, .588, .433, .240]
_xf = np.linspace(1.560, 2.505, 24); _xr = np.linspace(2.545, 3.240, 18)
FD = np.r_[rib([(1.356, .240), (1.340, .300), (1.317, .433), (1.302, .583), (1.297, .663), (1.304, .748), (1.323, .826), (1.353, .908)], 5), [(1.385, .978), (1.440, 1.072)], np.c_[_xf, dlo_top(_xf) + .024], np.c_[bcut(_zb), _zb]]
RD = np.r_[np.c_[bcut(_zb[::-1]), _zb[::-1]], np.c_[_xr, dlo_top(_xr) + .024], rib([(3.300, 1.357), (3.362, 1.335), (3.402, 1.284), (3.448, 1.190), (3.484, 1.098), (3.493, 1.055), (3.484, 1.020), (3.448, 1.000)], 4), rib([(3.400, .934), (3.341, .856), (3.239, .718), (3.140, .578), (3.045, .447), (2.963, .335)], 4), rib([(2.930, .306), (2.905, .270), (2.890, .240)], 3)]
HANDLE = {"f": (2.274, .859), "r": (3.197, .891)}
FB = [(-.3, .05), (.78, .05), (.78, .625), (.686, .641), (.612, .6585), (.545, .6535), (.479, .6500), (.40, .660), (.30, .700), (-.3, .700)]
RB = [(3.60, .05), (3.60, .600), (3.723, .665), (3.774, .736), (3.820, .8015), (3.835, .815), (4.9, .815), (4.9, .05)]
# ---------- por cima (x, |y|)
RG = np.r_[[(3.776, -.1), (3.776, .36)], rib([(3.777, .430), (3.784, .485), (3.808, .537), (3.850, .578), (3.894, .612), (3.925, .642), (3.945, .660)], 4), [(3.985, .668), (4.6, .67), (4.6, -.1)]]
ROOF = np.r_[[(1.5, -.1), (1.5, .72)], [(1.900, .545), (2.10, .548), (2.40, .546), (2.80, .538), (3.20, .526), (3.50, .512), (3.690, .498)], [(3.690, -.1)]]
HOOD = np.r_[[(-.02, -.1), (-.02, .745), (.300, .752)], rib([(.480, .7630), (.626, .7630), (.789, .7650), (.900, .7710), (.992, .7755), (1.060, .7760), (1.105, .7715), (1.145, .7560), (1.190, .7300)], 5), [(1.27, .690), (1.45, .67), (1.45, -.1)]]
WS = np.r_[[(-.1, .90), (.80, .90), (.755, .950), (.713, .985), (.664, 1.097), (.596, 1.249)], rib([(.566, 1.312), (.552, 1.329), (.530, 1.337), (.480, 1.341)], 4), [(.345, 1.3435), (-.1, 1.347)]]
base_x = lambda y: 1.146 + .090 * (np.abs(y) / .70)**2.4

lowz = lambda x: np.interp(x, [0, 1.19, 1.20, 1.45, 2.90, 3.14, 3.15], [.0, .0, .2130, .2140, .2150, .2160, .0])
def cladline(x, z): return z - lowz(x)
def door_f2(x, z, poly): return np.maximum(polygon(x, z, poly), .003 - cladline(x, z))
def quarter(x, z): return 9. + 0. * (x + z)          # o vidro fixo deste carro fica dentro da porta traseira
VIDRO_PORTA = 1; BOCA_RAIO = .010; TAMPAO = .56; FORRO = "fabric_dark"; AVESSO_LISO = 1; AVESSO_RECUO = .016; FOLGA_FORRO = .004; BOCA_LIMPA = .010; BORRACHA = .029; BOCA_FIO = .034          # boca da mala com quina arredondada, tampão na largura do vão e forro escuro no teto e nas colunas
mont_x = lambda z: 1.543 + .23 * (z - 1.10)          # coluneta do vidrinho fixo da porta da frente

_lisa = raw
def raw(x, y, z):
    """A forma com o degrau da tampa: ela desce reta por trás da borda do para-choque. Fica aqui para as chapas de dentro seguirem o mesmo degrau."""
    F = _lisa(x, y, z)
    if np.size(x) and np.max(x) < 3.95: return F
    return F + np.clip(tail(z) - 4.1835, 0, .10) / 1.35 * step01(.018, .006, polygon(np.abs(y), z, GATE_BAIXO)) * step01(.735, .715, z) * step01(3.95, 4.05, x)

def body(x, y, z):
    F = raw(x, y, z); a = np.abs(y); lat = step01(.55, .66, a)
    for hx, hz in HANDLE.values(): F = F + .014 * step01(1.0, .30, np.sqrt(((x - hx) / .062)**2 + ((z - hz) / .036)**2)) * (a > .6)
    vz = np.interp(x, [1.30, 1.41, 1.80, 2.276, 2.70, 2.878, 2.98, 3.06], [.330, .358, .386, .406, .424, .428, .414, .380]); F = F + .0085 * step01(vz + .003, vz - .016, z) * step01(vz - .16, vz - .03, z) * step01(1.33, 1.44, x) * step01(3.04, 2.90, x) * lat      # vinco no pé das portas: a chapa entra embaixo dele
    rr = step01(3.95, 4.05, x)
    F = F + .020 * step01(.010, -.014, polygon(a, z, NICHO)) * rr                                                            # nicho da placa
    F = F - .0045 * step01(.4470, .4400, z) * step01(.330, .345, a) * rr * step01(.24, .30, z)                               # vinco que segue até os refletores
    F = F + .0035 * np.exp(-((z - .8745) / .006)**2) * step01(.56, .44, a) * rr                                                # vinco da tampa na altura do emblema
    u = np.where(x < 1., a + x, 9.); fr = step01(.62, .50, x)
    return F

# ---------- medidas para a casca e os geradores comuns
FAROL_LIMPO = 1; CAIXA = ((-.03, 0, .13), (4.30, .95, 1.50)); ARCO_Y = .52; WS_X = 1.99; RG_Z = 1.0175; HOOD_Z = .6830; ROOF_Z = 1.30; GATE_X = 3.640; GATE_Z = .602; PARA_X = 1.302
DIV = [(2.365, .251, 1.000), (2.543, .097, 1.000), (3.142, .094, 1.016), (3.170, .094, 1.016)]
TRI = 1.385; LANT_Z = .885; TRINCO = (.170, 0, .715); FECHO = {"f": (2.372, .79), "r": (3.255, .83)}; FECHO_T = (4.055, 0, .690)
FRENTE_FINA = 0; TETO = "paint"; COSTURA = "stitch_red"
PIV = dict(hood=(1.135, 0, .980), tailgate=(3.672, 0, 1.398), door_f=(1.325, .850, .66), door_r=(2.425, .868, .66), mirror=(1.480, .830, .940))
COLUNA_A = ([.93, 1.0, 1.103, 1.215, 1.280, 1.322, 1.346, 1.362], [1.290, 1.345, 1.534, 1.746, 1.908, 2.061, 2.213, 2.40])
MX = [(0, 0), (.25, .245), (.855, .853), (1.16, 1.190), (1.31, 1.335), (1.69, 1.705), (2.10, 2.110), (2.376, 2.400), (3.0, 3.030), (3.29, 3.460), (3.36, 3.535), (3.47, 3.610), (4.0, 4.020), (4.272, 4.268)]
MZ = [(.25, .165), (.30, .213), (.42, .395), (.575, .548), (.70, .674), (1.0, .972), (1.02, .992), (1.466, 1.444)]
MZG = [(.70, .661), (.80, .770), (1.07, 1.005), (1.137, 1.045), (1.385, 1.372)]
SY = 1.02
def gate(x, y, z): return np.maximum(polygon(np.abs(y), z, GATE_BAIXO, .003), (gate_x(z) - x) * .82)
FRIT = (1.020, 1.312); GT_K = (1.030, .46); CUBO = .706; LIMP_Z = 1.004; LIMP = (("wiper_l", .54, -.12, .60), ("wiper_r", -.10, -.54, -.04))
def caixa(xa, th):
    P = _AF if xa < 2 else _AR; a, b = np.full(np.shape(th), .2), np.full(np.shape(th), .62)
    for _ in range(36): m = (a + b) / 2; q = _abre(P, xa + m * np.cos(th), RW + m * np.sin(th), xa) < .0035; a, b = np.where(q, m, a), np.where(q, b, m)
    return xa + a * np.cos(th), np.maximum(RW + a * np.sin(th), .216)
def escape(k): import golfe19_rosto; golfe19_rosto.escape(k)
PISO = -.020; FORRO_X = 1.365; FALANTE = .100; FILETE = "trim_silver"
def skid(x, y, z): return np.full(np.shape(x), 9.)
def fundo(x, y, z):
    """Quanto a chapa interna da tampa recua para dar lugar às lanternas."""
    return .040 * step01(.050, .002, polygon(u_rear(x, y), z, LANT))
def lado_y(x, z): t = z - 1.0; return np.where(z > .985, belt_y(x) - cabine[0] * t - cabine[1] * t * np.abs(t), -9.)      # lateral da cabine, sem o para-brisa
def so_lado(x, y, z): return np.where(z > .965, np.maximum((wind_x(y, z) - x) / 2.0 - _gh(x, y, z), -_gh(x, y, z) - .085), -9.)      # mais perto do para-brisa que da lateral não é porta
_tx, _ta = np.linspace(3.5, 4.29, 90), np.linspace(0, .76, 50); _tz = None
def so_tampa(x, y, z):
    """O forro da tampa acompanha só a chapa dela: em cima até 6 cm abaixo do teto, atrás até 17 cm para dentro."""
    global _tz
    from scipy.interpolate import RegularGridInterpolator as RG_
    if _tz is None:
        X_, A_ = np.meshgrid(_tx, _ta, indexing="ij"); a, b = np.full(X_.shape, .62), np.full(X_.shape, 1.50)
        for _ in range(30): m = (a + b) / 2; q = raw(X_, A_, m) < 0; a, b = np.where(q, m, a), np.where(q, b, m)
        _tz = RG_((_tx, _ta), a, bounds_error=False, fill_value=None)
    x, y, z = np.broadcast_arrays(x, y, z); a = np.abs(y); topo = _tz(np.stack([x, a], -1).reshape(-1, 2)).reshape(x.shape)
    return np.minimum(topo - z - .060, tail(z) - rear_x(a, z) - x - .170)
def cortes(P, m):
    fr = lambda x: x - 1.0
    P["tri_corpo"], P["glass_door_f"] = split(P["glass_door_f"], lambda x, y, z: polygon(x, z, FD) * -1, body, .0036)                      # a ponta do vidro da frente fica no para-lama
    P["tri_vidro"], P["glass_door_f"] = split(P["glass_door_f"], lambda x, y, z: x - mont_x(z), body, .024)                               # vidrinho fixo e coluneta
    ponta, P["tri_vidro"] = cut(P["tri_vidro"], lambda x, y, z: x - TRI + .002, body); P["glass_door_f"] = merge(ponta, P["glass_door_f"])      # a pontinha da frente é preta
    P["lens_head"], m = split(m, lambda x, y, z: np.maximum(polygon(u_front(x, y), z, LAMP, .002), fr(x)), body, .004)
    P["face"], m = split(m, lambda x, y, z: np.maximum(polygon(np.abs(y), z, FACE, .001), x - .32), body, .002)
    P["open_grade"], P["face"] = split(P["face"], lambda x, y, z: polygon(np.abs(y), z, GRADE, .001), body, .001)
    P["moldc"], m = split(m, lambda x, y, z: np.maximum(polygon(u_front(x, y), z, MOLDC, .002), fr(x)), body, .002)
    P["open_vao"], P["moldc"] = split(P["moldc"], lambda x, y, z: polygon(u_front(x, y), z, VAO, .002), body, .001)
    P["open_tomada"], m = split(m, lambda x, y, z: np.maximum(polygon(np.abs(y), z, TOMADA, .001), x - .30), body, .002)
    P["labio"], m = split(m, lambda x, y, z: np.maximum(z - LABIO, x - .60), body, .003)
    P["lens_tail"], m = split(m, lambda x, y, z: np.maximum(polygon(u_rear(x, y), z, LANT, .002), 3.6 - x), body, .004)
    P["difusor"], m = split(m, lambda x, y, z: np.maximum(polygon(u_rear(x, y), z, DIFUSOR, .001), 3.75 - x), body, .003)
    P["open_esc"], P["difusor"] = split(P["difusor"], lambda x, y, z: np.hypot(np.abs(y) - .549, np.maximum(z - .272, 0)) - .0610, body, .001)          # nichos dos escapes, abertos embaixo
    P["refletor"], m = split(m, lambda x, y, z: np.maximum(polygon(u_rear(x, y), z, REFLETOR, .002), 3.8 - x), body, .003)
    P["sob_aer"], m = split(m, lambda x, y, z: np.maximum(gate(x, y, z), np.maximum(x - 3.764 - .010 * step01(.40, .55, np.abs(y)), 1.300 - z)), body, .0)      # trecho do teto que o defletor cobre
    return m
def build(h=.010, log=print): import casca; return casca.build(sys.modules[__name__], h, log)
MOTOR = dict(d=(.0, 0, -.055), cil=4, turbo=1, vareta=0)
def motor(k): import golfe19_motor; golfe19_motor.motor(k)
def rosto(k, P): import golfe19_rosto; golfe19_rosto.rosto(k, P)
def painel(k): import golfe19_cabine; golfe19_cabine.painel(k)
def teto(k): import golfe19_cabine; golfe19_cabine.teto(k)
if __name__ == "__main__": import casca; casca.prova(sys.modules[__name__])
def BOCA_PRETA(x, y, z):
    """Parte do batente da mala que aparece por trás do vidro traseiro com a tampa fechada: sai preta."""
    return np.maximum(polygon(x, np.abs(y), RG) - .025, .974 - z)
