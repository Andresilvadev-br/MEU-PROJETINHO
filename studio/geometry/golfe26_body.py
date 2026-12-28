"""Wolks Golfe GT 2026 — recortes, folgas e medidas da carroceria. A superfície está em golfe26_forma.py.
Os contornos foram medidos em cinco vistas com a mesma câmera que acertou a forma; nenhuma foto ou malha de terceiros entra no modelo."""
import sys
from golfe26_forma import *
from golfe26_forma import _abre, _gh, _AF, _AR

front_c, rear_c = .0, .0
def u_front(x, y): return np.abs(y) + x
def u_rear(x, y): return np.abs(y) + (L - x)
def rib(pts, n=8): return curve(pts, n)
belt_z = spline([(1.30, .920), (1.348, .924), (1.667, .945), (2.007, .963), (2.346, .981), (2.572, .996), (3.026, 1.016), (3.25, 1.022), (3.454, 1.028)])

# ---------- frente: (distância pelo contorno, altura) ou (y, z)
LAMP = np.r_[[(.566, .632), (.585, .662), (.613, .693), (.713, .7015), (.810, .7095), (.900, .7175), (1.000, .7285), (1.105, .7435)], rib([(1.215, .7550), (1.344, .7590), (1.425, .7585), (1.468, .7530)], 4), rib([(1.413, .7275), (1.338, .7195), (1.289, .7130), (1.249, .6910), (1.200, .6575), (1.157, .6350), (1.107, .6180)], 4), [(.999, .6120), (.896, .6105), (.846, .6120), (.808, .6205), (.760, .6290), (.672, .6290), (.606, .6300)]]
FACE = [(-.2, .694), (.184, .692), (.371, .691), (.462, .6955), (.448, .651), (.434, .627), (.307, .618), (.183, .617), (-.2, .616)]      # faixa preta que liga os faróis
BOCA = np.r_[[(-.2, .4910), (.300, .4890), (.450, .4875), (.590, .4890), (.784, .5030), (.905, .5060), (.950, .5010)], rib([(.966, .4860), (1.009, .4130), (1.038, .3520), (1.045, .3080), (1.028, .2830), (.985, .2715)], 4), [(.740, .2725), (.632, .2875), (.545, .3130), (.425, .3110), (.545, .2530), (-.2, .2530)]]
LAMINA = np.r_[[(.418, .3112), (.545, .3130), (.632, .2875), (.740, .2725)], rib([(.985, .2715), (1.028, .2830), (1.045, .3080), (1.038, .3520), (1.009, .4130), (.966, .4860)], 4), rib([(.972, .4960), (.998, .4780), (1.063, .3970), (1.092, .3300), (1.084, .3010), (1.052, .2700), (.957, .2205)], 4), [(.687, .2190), (.612, .2220), (.576, .2380)]]      # lâmina da cor do carro, em "L", por dentro da moldura
MOLDC = np.r_[[(-.2, .5110), (.300, .5055), (.450, .5080), (.600, .5170), (.690, .5255), (.810, .5325)], rib([(.890, .5365), (.970, .5380), (1.012, .5330), (1.050, .5165), (1.080, .4930), (1.124, .4410), (1.176, .3560), (1.192, .3180), (1.180, .2800), (1.121, .2360), (1.074, .2140), (1.008, .1980)], 4), [(-.2, .1980)]]      # moldura em bumerangue
LABIO = .1980
# ---------- traseira: (distância pelo contorno, altura) ou (y, z)
LANT = np.r_[rib([(.441, .9280), (.446, .9370), (.466, .9410)], 3), [(.620, .9455), (.790, .9480), (.945, .9535)], rib([(1.030, .9555), (1.066, .9545), (1.094, .9430), (1.162, .8780), (1.244, .8065)], 4), [(1.097, .8085), (.976, .8030)], rib([(.868, .8020), (.812, .8150), (.756, .8450)], 4), [(.634, .8485), (.572, .8575), (.533, .8745), (.460, .9180)]]
NICHO = [(-.2, .586), (.252, .586), (.272, .566), (.292, .520), (.312, .455), (.318, .404), (-.2, .404)]
GATE_BAIXO = np.r_[[(-.1, .6215), (.450, .6220)], rib([(.557, .6235), (.596, .6325), (.641, .6560), (.667, .6850), (.6745, .7120), (.668, .7650), (.655, .8030)], 4), [(.6000, .8460), (.5900, .9600), (.700, .9750), (.80, 1.03), (.80, 1.7), (-.1, 1.7)]]
GATE = np.r_[GATE_BAIXO[:-5], [(.59, .964), (.690, .985), (.655, 1.07), (.60, 1.21), (.545, 1.33), (.50, 1.41), (-.1, 1.43)]]
_gz, _gxx = [.90, .968, 1.000, 1.021, 1.069, 1.195, 1.294, 1.335, 1.409, 1.44], [3.952, 3.946, 3.938, 3.924, 3.893, 3.818, 3.752, 3.720, 3.679, 3.666]
gate_x = lambda z: np.interp(z, _gz, _gxx)          # borda da tampa vista de lado
DIFUSOR = np.r_[[(-.2, .377), (.314, .377)], rib([(.435, .383), (.499, .3950), (.581, .4030), (.700, .4020), (.804, .3930), (.868, .3640), (.930, .3060), (.990, .2560), (1.080, .2330)], 4), [(1.20, .225), (1.20, .05), (-.2, .05)]]
REFLETOR = [(.472, .5505), (.505, .5545), (.783, .5510), (.828, .5460), (.852, .5330), (.809, .5330), (.670, .5330), (.508, .5380)]
# ---------- lateral (x, z)
dlo_top = spline([(1.543, 1.117), (1.655, 1.182), (1.768, 1.234), (1.881, 1.279), (1.995, 1.319), (2.110, 1.351), (2.225, 1.373), (2.341, 1.385), (2.527, 1.393), (2.689, 1.394), (2.921, 1.385), (3.153, 1.371), (3.315, 1.358)])
_x = np.linspace(1.543, 3.270, 44); _xb = np.linspace(3.430, 1.345, 30)
DLO = np.r_[[(1.262, .9240), (1.284, .9480), (1.320, .9780), (1.432, 1.0480)], np.c_[_x, dlo_top(_x)], rib([(3.270, float(dlo_top(3.270))), (3.330, 1.3530), (3.366, 1.3330), (3.394, 1.2950), (3.432, 1.2220), (3.482, 1.1170), (3.486, 1.0700), (3.470, 1.0380), (3.430, float(belt_z(3.430)))], 5)[1:], np.c_[_xb, belt_z(_xb)][1:], [(1.300, .9205), (1.278, .9210)]]
def dlo(x, z, grow=0.0): return polygon(x, z, DLO) - grow
bcut = lambda z: np.interp(z, [.240, .287, .368, .661, .841, .986, 1.120, 1.385, 1.47], [2.424, 2.418, 2.409, 2.407, 2.428, 2.454, 2.478, 2.530, 2.546])
_zb = [1.400, 1.260, 1.120, .986, .900, .841, .700, .588, .433, .240]
_xf = np.linspace(1.570, 2.512, 24); _xr = np.linspace(2.552, 3.260, 18)
FD = np.r_[rib([(1.372, .240), (1.359, .290), (1.341, .380), (1.317, .500), (1.307, .608), (1.306, .698), (1.319, .800), (1.336, .862), (1.362, .925)], 5), [(1.400, .995), (1.455, 1.085)], np.c_[_xf, dlo_top(_xf) + .024], np.c_[bcut(_zb), _zb]]
RD = np.r_[np.c_[bcut(_zb[::-1]), _zb[::-1]], np.c_[_xr, dlo_top(_xr) + .024], rib([(3.318, 1.379), (3.380, 1.357), (3.420, 1.300), (3.462, 1.210), (3.506, 1.115), (3.509, 1.066), (3.498, 1.033), (3.462, 1.010)], 4), rib([(3.418, .945), (3.375, .870), (3.288, .734), (3.199, .578), (3.090, .419), (3.018, .342)], 4), rib([(2.960, .316), (2.915, .290), (2.895, .240)], 3)]
HANDLE = {"f": (2.284, .856), "r": (3.198, .893)}
FB = [(-.3, .05), (.78, .05), (.78, .655), (.750, .674), (.702, .707), (.653, .733), (.598, .754), (.550, .718), (.440, .668), (.360, .640), (.300, .715), (-.3, .715)]
RB = [(3.61, .05), (3.61, .610), (3.733, .672), (3.784, .738), (3.830, .800), (3.845, .8135), (4.9, .8135), (4.9, .05)]
# ---------- por cima (x, |y|)
RG = np.r_[[(3.776, -.1), (3.776, .36)], rib([(3.777, .430), (3.784, .485), (3.808, .537), (3.850, .578), (3.894, .612), (3.925, .642), (3.950, .660)], 4), [(3.990, .668), (4.6, .67), (4.6, -.1)]]
ROOF = np.r_[[(1.5, -.1), (1.5, .72)], [(1.900, .545), (2.10, .548), (2.40, .546), (2.80, .538), (3.20, .526), (3.50, .512), (3.690, .498)], [(3.690, -.1)]]
HOOD = np.r_[[(-.02, -.1), (-.02, .700), (.290, .7050)], rib([(.340, .7280), (.400, .7530), (.500, .7740), (.640, .7835), (.752, .7885), (.868, .7940), (.983, .7985), (1.055, .7975), (1.105, .7900), (1.145, .7700), (1.190, .7360)], 5), [(1.27, .700), (1.45, .67), (1.45, -.1)]]
WS = np.r_[[(-.1, .90), (.80, .90), (.755, .950), (.713, .985), (.664, 1.097), (.596, 1.249)], rib([(.566, 1.312), (.552, 1.329), (.530, 1.337), (.480, 1.341)], 4), [(.345, 1.3435), (-.1, 1.347)]]
base_x = lambda y: 1.146 + .090 * (np.abs(y) / .70)**2.4

lowz = lambda x: np.interp(x, [0, 1.19, 1.20, 1.45, 2.90, 3.14, 3.15], [.0, .0, .2130, .2140, .2150, .2160, .0])
def cladline(x, z): return z - lowz(x)
def door_f2(x, z, poly): return np.maximum(polygon(x, z, poly), .003 - cladline(x, z))
def quarter(x, z): return 9. + 0. * (x + z)          # o vidro fixo deste carro fica dentro da porta traseira
VIDRO_PORTA = 1; BOCA_RAIO = .010; TAMPAO = .56; FORRO = "fabric_dark"; AVESSO_LISO = 1; AVESSO_RECUO = .016; FOLGA_FORRO = .004; BOCA_LIMPA = .010; BORRACHA = .029; BOCA_FIO = .034          # boca da mala com quina arredondada, tampão na largura do vão e forro escuro no teto e nas colunas
mont_x = lambda z: 1.553 + .23 * (z - 1.10)          # coluneta do vidrinho fixo da porta da frente

_lisa = raw
def raw(x, y, z):
    """A forma com o degrau da tampa: ela desce reta por trás da borda do para-choque. Fica aqui para as chapas de dentro seguirem o mesmo degrau."""
    F = _lisa(x, y, z)
    if np.size(x) and np.max(x) < 3.95: return F
    return F + np.clip(tail(z) - 4.2000, 0, .10) / 1.35 * step01(.018, .006, polygon(np.abs(y), z, GATE_BAIXO)) * step01(.735, .715, z) * step01(3.95, 4.05, x)

def body(x, y, z):
    F = raw(x, y, z); a = np.abs(y); lat = step01(.55, .66, a)
    for hx, hz in HANDLE.values(): F = F + .014 * step01(1.0, .30, np.sqrt(((x - hx) / .062)**2 + ((z - hz) / .036)**2)) * (a > .6)
    vz = np.interp(x, [1.30, 1.41, 1.80, 2.276, 2.70, 2.878, 2.98, 3.06], [.330, .358, .386, .406, .424, .428, .414, .380]); F = F + .0085 * step01(vz + .003, vz - .016, z) * step01(vz - .16, vz - .03, z) * step01(1.33, 1.44, x) * step01(3.04, 2.90, x) * lat      # vinco no pé das portas: a chapa entra embaixo dele
    rr = step01(3.95, 4.05, x)
    F = F + .018 * step01(.010, -.014, polygon(a, z, NICHO)) * rr                                                            # nicho da placa
    F = F + .0030 * np.exp(-((z - .8650) / .006)**2) * step01(.56, .44, a) * rr                                                # vinco da tampa na altura do emblema
    u = np.where(x < 1., a + x, 9.); fr = step01(.62, .50, x)
    F = F + .012 * step01(.004, -.010, polygon(u, z, MOLDC)) * step01(.030, .010, polygon(u, z, BOCA)) * fr                  # moldura da boca entra um pouco no para-choque
    return F

# ---------- medidas para a casca e os geradores comuns
FAROL_LIMPO = 1; CAIXA = ((-.03, 0, .13), (4.32, .95, 1.51)); ARCO_Y = .52; WS_X = 1.99; RG_Z = 1.0175; HOOD_Z = .6930; ROOF_Z = 1.30; GATE_X = 3.640; GATE_Z = .602; PARA_X = 1.302
DIV = [(2.372, .251, 1.000), (2.550, .097, 1.000), (3.135, .127, 1.020), (3.163, .127, 1.020)]
TRI = 1.385; LANT_Z = .885; TRINCO = (.170, 0, .715); FECHO = {"f": (2.372, .79), "r": (3.255, .83)}; FECHO_T = (4.055, 0, .690)
FRENTE_FINA = 0; TETO = "paint"; COSTURA = "stitch_red"
PIV = dict(hood=(1.135, 0, .980), tailgate=(3.672, 0, 1.398), door_f=(1.325, .850, .66), door_r=(2.425, .868, .66), mirror=(1.480, .830, .940))
COLUNA_A = ([.93, 1.0, 1.103, 1.215, 1.280, 1.322, 1.346, 1.362], [1.290, 1.345, 1.534, 1.746, 1.908, 2.061, 2.213, 2.40])
MX = [(0, 0), (.25, .245), (.855, .853), (1.16, 1.190), (1.31, 1.335), (1.69, 1.705), (2.10, 2.110), (2.376, 2.400), (3.0, 3.030), (3.29, 3.460), (3.36, 3.535), (3.47, 3.610), (4.0, 4.020), (4.272, 4.268)]
MZ = [(.25, .165), (.30, .213), (.42, .395), (.575, .548), (.70, .674), (1.0, .972), (1.02, .992), (1.466, 1.444)]
MZG = [(.70, .661), (.80, .770), (1.07, 1.005), (1.137, 1.045), (1.385, 1.372)]
SY = 1.02
def gate(x, y, z): return np.maximum(polygon(np.abs(y), z, GATE_BAIXO, .003), (gate_x(z) - x) * .82)
FRIT = (1.020, 1.312); GT_K = (1.030, .46); CUBO = .706; LIMP_Z = 1.0235; LIMP = (("wiper_l", .54, -.12, .60), ("wiper_r", -.10, -.54, -.04))
def caixa(xa, th):
    P = _AF if xa < 2 else _AR; a, b = np.full(np.shape(th), .2), np.full(np.shape(th), .62)
    for _ in range(36): m = (a + b) / 2; q = _abre(P, xa + m * np.cos(th), RW + m * np.sin(th), xa) < .0035; a, b = np.where(q, m, a), np.where(q, b, m)
    return xa + a * np.cos(th), np.maximum(RW + a * np.sin(th), .216)
def escape(k): import golfe26_rosto; golfe26_rosto.escape(k)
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
    P["moldc"], m = split(m, lambda x, y, z: np.maximum(polygon(u_front(x, y), z, MOLDC, .002), fr(x)), body, .003)
    P["open_boca"], P["moldc"] = split(P["moldc"], lambda x, y, z: polygon(u_front(x, y), z, BOCA, .001), body, .001)
    P["lamina"], P["moldc"] = split(P["moldc"], lambda x, y, z: polygon(u_front(x, y), z, LAMINA, .001), body, .001)
    P["labio"], m = split(m, lambda x, y, z: np.maximum(z - LABIO, x - .60), body, .003)
    P["lens_tail"], m = split(m, lambda x, y, z: np.maximum(polygon(u_rear(x, y), z, LANT, .002), 3.6 - x), body, .004)
    P["friso_t"], m = split(m, lambda x, y, z: np.maximum(np.maximum(gate(x, y, z), z - .6400), np.maximum(3.9 - x, np.abs(y) - .585)), body, .002);      # friso preto no pé da tampa
    P["difusor"], m = split(m, lambda x, y, z: np.maximum(polygon(u_rear(x, y), z, DIFUSOR, .001), 3.75 - x), body, .003)
    P["open_esc"], P["difusor"] = split(P["difusor"], lambda x, y, z: np.hypot(np.abs(y) - .549, np.maximum(z - .275, 0)) - .0640, body, .001)          # nichos dos escapes, abertos embaixo
    P["refletor"], m = split(m, lambda x, y, z: np.maximum(polygon(u_rear(x, y), z, REFLETOR, .001), 3.8 - x), body, .002)
    P["sob_aer"], m = split(m, lambda x, y, z: np.maximum(gate(x, y, z), np.maximum(x - 3.784 - .010 * step01(.40, .55, np.abs(y)), 1.300 - z)), body, .0)      # trecho do teto que o defletor cobre
    return m
def build(h=.010, log=print): import casca; return casca.build(sys.modules[__name__], h, log)
MOTOR = dict(d=(.0, 0, -.055), cil=4, turbo=1, vareta=0)
def motor(k): import golfe26_motor; golfe26_motor.motor(k)
def rosto(k, P): import golfe26_rosto; golfe26_rosto.rosto(k, P)
def painel(k): import golfe26_cabine; golfe26_cabine.painel(k)
def teto(k): import golfe26_cabine; golfe26_cabine.teto(k)
if __name__ == "__main__": import casca; casca.prova(sys.modules[__name__])
def BOCA_PRETA(x, y, z):
    """Parte do batente da mala que aparece por trás do vidro traseiro com a tampa fechada: sai preta."""
    return np.maximum(polygon(x, np.abs(y), RG) - .025, .974 - z)
