"""Fiati Fastbeque — recortes, folgas e medidas da carroceria. A superfície está em fastbeque_forma.py.
Os contornos foram medidos nas cinco vistas do dossiê com a mesma câmera que acertou a forma; nenhuma foto ou malha de terceiros entra no modelo."""
import sys
from fastbeque_forma import *
from fastbeque_forma import _abre, _gh, _AF, _AR

front_c, rear_c = .0, .0
def u_front(x, y): return np.abs(y) + x
def u_rear(x, y): return np.abs(y) + (L - x)
def rib(pts, n=8): return curve(pts, n)
belt_z = spline([(1.28, 1.003), (1.475, 1.018), (1.655, 1.038), (1.905, 1.055), (2.155, 1.071), (2.407, 1.085), (2.661, 1.098), (2.865, 1.112), (3.071, 1.133), (3.248, 1.159), (3.347, 1.185)])

# ---------- frente: (distância pelo contorno, altura) ou (y, z)
LAMP = np.r_[[(.469, .884), (.627, .898), (.790, .910), (.972, .928), (1.127, .943)], rib([(1.230, .949), (1.290, .945), (1.300, .934), (1.215, .902)], 4), rib([(1.110, .848), (1.040, .818), (.977, .804), (.879, .797), (.751, .798), (.649, .804), (.567, .815)], 3), [(.509, .819), (.476, .859)]]
CILIO = [(.547, .935), (.470, .881), (.627, .893), (.790, .905), (.972, .923), (1.127, .938), (1.292, .942), (1.435, .966), (1.40, 1.02), (.60, 1.02)]      # peça pintada entre o capô e o farol
FACE = np.r_[[(-.2, .883), (.374, .882), (.435, .819), (.495, .817)], rib([(.498, .770), (.497, .732), (.487, .710), (.454, .680), (.420, .655), (.394, .643), (.352, .638)], 4), [(-.2, .637)]]
GRADE = np.r_[[(-.2, .876), (.371, .875), (.433, .812)], rib([(.434, .765), (.433, .718), (.416, .691), (.384, .667), (.350, .657)], 4), [(-.2, .657)]]
SAIA = ([0, .703, .736, .784, .858, .914, .983, 1.077, 1.30], [.498, .501, .494, .463, .408, .340, .339, .344, .356])                                          # divisa entre a pintura e o plástico
TOMADA = np.r_[[(-.2, .489), (.547, .486)], rib([(.565, .479), (.592, .443), (.632, .396), (.648, .379), (.625, .373)], 3), [(.397, .369), (-.2, .368)]]
LAMINA = np.r_[[(-.2, .362), (.397, .362), (.620, .366)], rib([(.644, .361), (.660, .339), (.666, .320), (.657, .299), (.631, .286)], 4), [(.401, .288), (-.2, .291)]]
VAO = np.r_[[(.728, .684), (.862, .684)], rib([(.888, .678), (.905, .648), (.947, .535), (.962, .440), (.960, .385), (.942, .392)], 4), [(.854, .452), (.774, .515)], rib([(.752, .555), (.728, .620), (.721, .660)], 4)]
# ---------- traseira: (distância pelo contorno, altura) ou (y, z)
LANT = np.r_[[(.407, 1.070), (.492, 1.072), (.642, 1.075), (.860, 1.077), (1.066, 1.081), (1.234, 1.085), (1.370, 1.0865)], rib([(1.440, 1.087), (1.452, 1.080), (1.405, 1.064), (1.312, 1.031), (1.262, 1.001), (1.205, .987), (1.150, .984)], 4), [(1.057, .984), (.913, .985), (.809, .988), (.660, .990)], rib([(.542, .994), (.496, 1.008), (.454, 1.041)], 4)]
NICHO = np.r_[[(-.2, 1.10), (.290, 1.10), (.305, 1.060)], rib([(.322, 1.026), (.351, .997), (.395, .975), (.480, .965)], 4), rib([(.489, .955), (.443, .918), (.369, .867), (.314, .833), (.277, .822)], 4), [(-.2, .821)]]
BARRA = [(-.2, 1.078), (.292, 1.076), (.267, 1.048), (.242, 1.026), (-.2, 1.026)]
GATE = np.r_[[(-.1, .704), (.450, .704)], rib([(.498, .707), (.535, .722), (.558, .751), (.574, .786), (.591, .844), (.611, .928), (.624, 1.021), (.635, 1.105), (.628, 1.145), (.600, 1.175), (.584, 1.210)], 4), [(.575, 1.26), (.573, 1.36)], rib([(.568, 1.42), (.540, 1.456), (.440, 1.482)], 4), [(-.1, 1.500)]]
GATE_BAIXO = np.r_[GATE[:-8][GATE[:-8][:, 1] < 1.11], [(.66, 1.16), (.70, 1.7), (-.1, 1.7)]]
GATE_TOPO = np.r_[[(3.343, -.1), (3.342, .01), (3.332, .165)], rib([(3.316, .332), (3.313, .430), (3.335, .500), (3.385, .540), (3.450, .560), (3.615, .573), (3.835, .567), (3.965, .559), (4.024, .562), (4.084, .574), (4.150, .592), (4.200, .614), (4.240, .645)], 4), [(4.27, .75), (5.0, .75), (5.0, -.1)]]
SAIA_T = ([0, .205, .660, 1.015, 1.086, 1.174, 1.430, 1.519, 1.70], [.667, .667, .671, .628, .589, .535, .522, .492, .43])
REFLETOR = [(.645, .632), (.806, .626), (1.034, .614), (1.040, .634), (1.012, .652), (.831, .657), (.655, .655)]
# ---------- lateral (x, z)
dlo_top = spline([(1.757, 1.361), (1.859, 1.397), (1.960, 1.421), (2.061, 1.434), (2.162, 1.441), (2.314, 1.445), (2.567, 1.444), (2.768, 1.434), (2.919, 1.417), (3.070, 1.388), (3.221, 1.348), (3.321, 1.311)])
_x = np.linspace(1.960, 3.221, 28); _xb = np.linspace(3.248, 1.655, 30)
DLO = np.r_[rib([(1.232, 1.010), (1.305, 1.076), (1.405, 1.146), (1.580, 1.260), (1.656, 1.307), (1.757, 1.360), (1.859, 1.397), (1.960, float(dlo_top(1.960)))], 5), np.c_[_x, dlo_top(_x)][1:], rib([(3.221, float(dlo_top(3.221))), (3.321, 1.311), (3.371, 1.290), (3.386, 1.264), (3.374, 1.222), (3.340, 1.184), (3.248, float(belt_z(3.248)))], 5)[1:], np.c_[_xb, belt_z(_xb)][1:], rib([(1.655, float(belt_z(1.655))), (1.560, 1.016), (1.475, 1.006), (1.350, 1.003), (1.262, 1.001)], 4)[1:]]
def dlo(x, z, grow=0.0): return polygon(x, z, DLO) - grow
bcut = lambda z: np.interp(z, [.366, .496, .636, .761, .886, .986, 1.077, 1.204, 1.342, 1.484], [2.251, 2.255, 2.274, 2.292, 2.309, 2.324, 2.348, 2.378, 2.411, 2.445])
_zb = [1.342, 1.204, 1.077, .986, .886, .761, .636, .496, .340]
FD = np.r_[rib([(1.322, .340), (1.319, .40), (1.312, .490), (1.297, .632), (1.291, .781), (1.295, .911), (1.305, 1.006), (1.324, 1.100), (1.384, 1.176), (1.480, 1.250), (1.632, 1.348), (1.758, 1.410), (1.884, 1.448), (2.061, 1.476), (2.263, 1.487), (2.446, 1.486)], 4), np.c_[bcut(_zb), _zb]]
RD = np.r_[np.c_[bcut(_zb[::-1]), _zb[::-1]], [(2.446, 1.486)], rib([(2.667, 1.479), (2.869, 1.461), (3.070, 1.427), (3.250, 1.383), (3.371, 1.342), (3.421, 1.306), (3.438, 1.264), (3.430, 1.215), (3.403, 1.134), (3.337, 1.023), (3.272, .916), (3.184, .790), (3.098, .665), (3.008, .524), (2.958, .439), (2.915, .380), (2.880, .340)], 4)]
HANDLE = {"f": (2.140, .963), "r": (3.100, 1.004)}
MOLD_F = np.r_[rib([(.390, .360), (.401, .504), (.431, .604), (.480, .688), (.554, .753), (.662, .793), (.786, .811), (.909, .809), (1.033, .785), (1.158, .716), (1.233, .617), (1.273, .508), (1.300, .390)], 5), [(1.31, .10), (.39, .10)]]
MOLD_T = np.r_[rib([(2.893, .400), (2.903, .488), (2.922, .589), (2.970, .689), (3.059, .773), (3.184, .821), (3.361, .839), (3.539, .826), (3.662, .786), (3.757, .717), (3.813, .627), (3.847, .526), (3.862, .420)], 5), [(3.87, .10), (2.893, .10)]]
def moldura(x, z): return np.minimum(polygon(x, z, MOLD_F), polygon(x, z, MOLD_T))
FB = [(-.3, .05), (.64, .05), (.64, .680), (.533, .778), (.442, .866), (.36, .945), (-.3, .945)]
RB = [(3.70, .05), (3.70, .735), (3.732, .773), (3.821, .889), (3.914, 1.010), (3.955, 1.055), (4.9, 1.055), (4.9, .05)]
# ---------- por cima (x, |y|)
RG = np.r_[[(3.503, -.1), (3.505, .195), (3.507, .287)], rib([(3.500, .440), (3.488, .500), (3.505, .540), (3.560, .5565), (3.700, .560), (3.835, .554), (3.971, .545), (4.060, .534), (4.119, .521), (4.190, .487), (4.232, .407), (4.255, .280), (4.270, .150), (4.278, .0)], 4), [(4.278, -.1)]]
ROOF = np.r_[[(1.5, -.1), (1.5, .72)], rib([(1.840, .566), (2.06, .556), (2.40, .545), (2.80, .528), (3.12, .500), (3.24, .472), (3.302, .425), (3.306, .332), (3.324, .165), (3.334, .01)], 5), [(3.335, -.1)]]
HOOD = np.r_[[(.119, -.1), (.119, .0), (.135, .186), (.145, .293), (.158, .401), (.182, .510)], rib([(.239, .623), (.318, .703), (.385, .742), (.460, .764), (.632, .784), (.807, .791), (.920, .791), (.975, .781), (1.030, .762), (1.079, .742), (1.150, .714)], 5), [(1.26, .685), (1.45, .67), (1.45, -.1)]]
WS = np.r_[[(-.1, 1.0), (.80, 1.0), (.79, 1.10), (.72, 1.130), (.690, 1.210), (.657, 1.317), (.627, 1.408)], rib([(.614, 1.434), (.592, 1.446), (.545, 1.451), (.445, 1.457)], 4), [(.231, 1.462), (-.1, 1.463)]]
base_x = lambda y: 1.205 + .070 * (np.abs(y) / .70)**2.4

lowz = lambda x: np.interp(x, [0, 1.308, 1.657, 2.251, 2.709, 2.883, 3.7], [.350, .360, .372, .393, .405, .406, .406])
def cladline(x, z): return z - lowz(x)
def door_f2(x, z, poly): return np.maximum(polygon(x, z, poly), .003 - cladline(x, z))
def quarter(x, z): return np.full(np.broadcast(x, z).shape, 9.)          # o vidro fixo deste carro fica dentro da porta traseira
VIDRO_PORTA = 1

def body(x, y, z):
    F = raw(x, y, z); a = np.abs(y); lat = step01(.55, .66, a)
    for hx, hz in HANDLE.values(): F = F + .015 * step01(1.0, .30, np.sqrt(((x - hx) / .062)**2 + ((z - hz) / .040)**2)) * (a > .6)
    F = F - .0060 * step01(.004, -.010, moldura(x, z)) * lat                                                                  # molduras dos arcos saltadas
    vz = np.interp(x, [1.35, 2.255, 2.658, 2.90], [.418, .466, .485, .488]); F = F - .013 * step01(vz + .004, vz - .020, z) * step01(1.315, 1.38, x) * step01(2.945, 2.89, x) * lat      # degrau no pé das portas
    rr = step01(4.05, 4.15, x)
    F = F + .017 * step01(.034, -.050, polygon(a, z, NICHO, .030)) * rr                                                      # nicho da placa
    for zz, p in ((.601, .005), (.520, .004)): F = F + p * np.exp(-((z - zz) / .021)**2) * step01(3.95, 4.1, x)          # vincos do para-choque
    u = np.where(x < 1., a + x, 9.); fr = step01(.75, .60, x)
    F = F + .007 * step01(.010, -.004, polygon(a, z, FACE)) * fr                                                              # a moldura da grade fica um pouco recuada
    return F - .010 * step01(.012, -.010, polygon(a, z, LAMINA, .004)) * fr                                                    # lâmina prateada saltada

# ---------- medidas para a casca e os geradores comuns
CAIXA = ((-.03, 0, .18), (4.47, .95, 1.58)); ARCO_Y = .52; WS_X = 1.95; RG_Z = 1.200; HOOD_Z = .905; ROOF_Z = 1.38; GATE_X = 3.30; GATE_Z = .690; PARA_X = 1.302
DIV = [(2.251, .325, 1.081), (2.463, .175, 1.088), (3.050, .058, 1.133), (3.078, .058, 1.133)]
TRI = 1.600; LANT_Z = 1.035; TRINCO = (.170, 0, .893); FECHO = {"f": (2.285, .86), "r": (3.180, .87)}; FECHO_T = (4.262, 0, .780)
FRENTE_FINA = 0; COSTURA = "stitch_light"
RODAS = dict(pneus=(("215_45_18", .215, .45, 18, 0),), aros=(("stock", "losango", 18, .178),), discos=(.305, .330, .345), esp=.028, tras=(.203, .010), tambor=1, furo=.049)
PIV = dict(hood=(1.195, 0, 1.075), tailgate=(3.350, 0, 1.490), door_f=(1.322, .842, .72), door_r=(2.318, .858, .72), mirror=(1.560, .800, 1.060))
COLUNA_A = ([1.011, 1.076, 1.145, 1.260, 1.306, 1.361, 1.397, 1.434, 1.446], [1.235, 1.305, 1.405, 1.580, 1.656, 1.757, 1.859, 2.061, 2.32])
MX = [(0, 0), (.25, .245), (.855, .838), (1.16, 1.215), (1.31, 1.335), (1.69, 1.685), (2.10, 2.070), (2.376, 2.325), (3.0, 2.945), (3.29, 3.300), (3.47, 3.420), (4.0, 4.130), (4.272, 4.440)]
MZ = [(.25, .262), (.30, .325), (.575, .620), (.70, .752), (1.0, 1.060), (1.02, 1.081), (1.466, 1.536)]
MZG = [(.70, .738), (.80, .845), (1.07, 1.180), (1.137, 1.240), (1.385, 1.478)]
SY = 1.03
def gate(x, y, z): return np.maximum(polygon(np.abs(y), z, GATE_BAIXO, .004), polygon(x, np.abs(y), GATE_TOPO, .004))
FRIT = (1.130, 1.440); GT_K = (1.226, .525); CUBO = .709; LIMP_Z = 1.112; LIMP = (("wiper_l", .52, -.14, .60), ("wiper_r", -.10, -.54, -.04))
def caixa(xa, th):
    P = _AF if xa < 2 else _AR; a, b = np.full(np.shape(th), .2), np.full(np.shape(th), .62)
    for _ in range(36): m = (a + b) / 2; q = _abre(P, xa + m * np.cos(th), RW + m * np.sin(th), xa) < .0035; a, b = np.where(q, m, a), np.where(q, b, m)
    return xa + a * np.cos(th), np.maximum(RW + a * np.sin(th), .268)
def escape(k): import fastbeque_rosto; fastbeque_rosto.escape(k)
PISO = .030; FORRO_X = 1.345; FALANTE = .100; FILETE = "trim_silver"
def skid(x, y, z): return np.full(np.shape(x), 9.)
def fundo(x, y, z):
    """Quanto a chapa interna da tampa recua para dar lugar às lanternas e ao nicho da placa."""
    return .040 * step01(.012, .002, polygon(u_rear(x, y), z, LANT)) + .022 * step01(.022, .010, polygon(np.abs(y), z, NICHO))
def lado_y(x, z): t = z - 1.0; return np.where(z > 1.04, belt_y(x) - cabine[0] * t - cabine[1] * t * np.abs(t), -9.)      # lateral da cabine, sem o para-brisa
def so_lado(x, y, z): return np.where(z > 1.02, np.maximum((wind_x(y, z) - x) / 2.0 - _gh(x, y, z), -_gh(x, y, z) - .085), -9.)      # mais perto do para-brisa que da lateral não é porta
_gx, _ga = np.linspace(3.2, 4.46, 90), np.linspace(0, .74, 50); _gz = None
def so_tampa(x, y, z):
    """O forro da tampa acompanha só a chapa dela: em cima até 6 cm abaixo do teto, atrás até 17 cm para dentro. Sem isso nascia uma aba solta sob o ombro."""
    global _gz
    from scipy.interpolate import RegularGridInterpolator as RG_
    if _gz is None:
        X_, A_ = np.meshgrid(_gx, _ga, indexing="ij"); a, b = np.full(X_.shape, .75), np.full(X_.shape, 1.60)
        for _ in range(30): m = (a + b) / 2; q = raw(X_, A_, m) < 0; a, b = np.where(q, m, a), np.where(q, b, m)
        _gz = RG_((_gx, _ga), a, bounds_error=False, fill_value=None)
    x, y, z = np.broadcast_arrays(x, y, z); a = np.abs(y); topo = _gz(np.stack([x, a], -1).reshape(-1, 2)).reshape(x.shape)
    return np.minimum(topo - z - .060, tail(z) - rear_x(a, z) - x - .170)
def cortes(P, m):
    fr = lambda x: x - 1.2; hd = lambda x, y, z: np.maximum(polygon(x, np.abs(y), HOOD, .01), HOOD_Z - z)
    P["tri_corpo"], P["glass_door_f"] = split(P["glass_door_f"], lambda x, y, z: polygon(x, z, FD) * -1, body, .0036)                      # a ponta do triângulo do espelho fica no para-lama
    P["lens_head"], m = split(m, lambda x, y, z: np.maximum(polygon(u_front(x, y), z, LAMP, .003), fr(x)), body, .003)
    P["cilio"], m = split(m, lambda x, y, z: np.maximum(np.maximum(polygon(u_front(x, y), z, CILIO, .002), -hd(x, y, z)), fr(x)), body, .003)
    P["face"], m = split(m, lambda x, y, z: np.maximum(polygon(np.abs(y), z, FACE, .002), x - .6), body, .002)
    P["open_grade"], P["face"] = split(P["face"], lambda x, y, z: polygon(np.abs(y), z, GRADE, .002), body, .001)
    P["open_vao"], m = split(m, lambda x, y, z: np.maximum(polygon(u_front(x, y), z, VAO, .003), fr(x)), body, .002)
    P["lens_tail"], m = split(m, lambda x, y, z: np.maximum(polygon(u_rear(x, y), z, LANT, .002), 3.6 - x), body, .004)
    P["barra_t"], m = split(m, lambda x, y, z: np.maximum(polygon(np.abs(y), z, BARRA, .002), 4.1 - x), body, .002)
    P["moldura"], m = split(m, lambda x, y, z: np.maximum(np.maximum(moldura(x, z), .50 - np.abs(y)), .262 - z), body, .003)
    P["moldura_porta"], P["moldura"] = split(P["moldura"], lambda x, y, z: np.maximum(polygon(x, z, RD, .006), .40 - np.abs(y)), body, g_ := .0036)
    P["saia_f"], m = split(m, lambda x, y, z: np.maximum(z - np.interp(u_front(x, y), *SAIA), x - .42), body, .002)
    P["open_tomada"], P["saia_f"] = split(P["saia_f"], lambda x, y, z: np.maximum(polygon(np.abs(y), z, TOMADA, .002), x - .6), body, .002)
    P["lamina"], P["saia_f"] = split(P["saia_f"], lambda x, y, z: np.maximum(polygon(np.abs(y), z, LAMINA, .002), x - .6), body, .002)
    P["saia_t"], m = split(m, lambda x, y, z: np.maximum(z - np.interp(u_rear(x, y), *SAIA_T), 3.72 - x), body, .002)
    P["refletor"], P["saia_t"] = split(P["saia_t"], lambda x, y, z: np.maximum(polygon(u_rear(x, y), z, REFLETOR, .002), 3.9 - x), body, .002)
    P["faixa_t"], P["saia_t"] = split(P["saia_t"], lambda x, y, z: .5035 - z, body, .002)                                    # na versão Limited a faixa de cima é pintada
    return m
def build(h=.010, log=print): import casca; return casca.build(sys.modules[__name__], h, log)
MOTOR = dict(d=(.0, 0, .045), cil=4, turbo=1, vareta=0)
def motor(k): import fastbeque_motor; fastbeque_motor.motor(k)
def rosto(k, P): import fastbeque_rosto; fastbeque_rosto.rosto(k, P)
def painel(k): import fastbeque_cabine; fastbeque_cabine.painel(k)
def teto(k): import fastbeque_cabine; fastbeque_cabine.teto(k)
if __name__ == "__main__": import casca; casca.prova(sys.modules[__name__])
