"""Wolks Amaroq Extreme V6 — recortes, folgas e medidas da carroceria. A superfície está em amaroq_forma.py.
Os contornos foram levados das fotos de estudo até a superfície com as câmeras que acertaram a forma; nenhuma foto ou malha de terceiros entra no modelo."""
import sys
import amaroq_forma as _M
from amaroq_forma import *
from amaroq_forma import _abre, _gh, _AF, _AR

front_c, rear_c = .0, .0
def u_front(x, y): return np.abs(y) + x
def u_rear(x, y): return np.abs(y) + (L - x)
def rib(pts, n=8): return curve(pts, n)
def raw(x, y, z): return _M.raw(x, y, z, 0)          # sem os alargadores, que são peça separada
def raw_aba(x, y, z): return _M.raw(x, y, z, 1)

# ---------- frente: (distância pelo contorno, altura)
LAMP = np.r_[[(.585, 1.012), (.710, 1.040), (.960, 1.055), (1.210, 1.070), (1.336, 1.077)], rib([(1.336, 1.050), (1.312, 1.010), (1.282, .965), (1.250, .930), (1.205, .908), (1.130, .886)], 4), [(1.000, .861), (.935, .905), (.875, .948), (.790, .934), (.690, .933)]]
FACE = np.r_[[(-.2, 1.047), (.16, 1.048), (.63, 1.056), (.96, 1.067), (1.30, 1.082), (1.341, 1.083)], rib([(1.341, 1.048), (1.317, 1.006), (1.287, .961), (1.254, .926), (1.208, .904), (1.130, .881)], 4), [(1.000, .855), (.870, .833), (.710, .809), (.540, .797), (.180, .792), (-.2, .790)]]
BOCA = np.r_[[(-.2, .722), (.40, .721)], rib([(.450, .716), (.530, .688), (.660, .610), (.733, .553), (.757, .500), (.764, .452)], 4), [(.690, .450), (.635, .487), (.560, .527), (.400, .534), (-.2, .535)]]
SKID = [(-.2, .533), (.400, .532), (.559, .525), (.634, .485), (.688, .448), (.760, .390), (.970, .20), (-.2, .20)]
NEB = rib([(.873, .690), (.880, .728), (.912, .751), (.985, .764), (1.055, .760), (1.093, .735), (1.120, .670), (1.137, .600), (1.141, .530), (1.122, .503), (1.050, .501), (1.012, .508), (.985, .566), (.925, .612), (.884, .652), (.873, .690)], 4)[:-1]
# ---------- traseira
TAILL = np.r_[rib([(1.103, .864), (1.112, .900), (1.119, 1.030), (1.118, 1.188), (1.108, 1.213), (1.075, 1.223)], 4), [(.789, 1.226), (.768, .862)]]
GATE = [(-.1, .792), (.706, .790), (.690, 1.10), (.672, 1.334), (.667, 1.60), (-.1, 1.60)]
COMB = rib([(3.733, 1.190), (3.752, 1.212), (3.935, 1.216), (3.960, 1.202), (3.964, 1.150), (3.956, 1.085), (3.930, 1.067), (3.770, 1.066), (3.735, 1.095), (3.733, 1.190)], 5)[:-1]
# ---------- lateral (x, z)
_tf = [(1.751, 1.246), (1.780, 1.354), (1.849, 1.450), (1.965, 1.545), (2.104, 1.625), (2.254, 1.680), (2.432, 1.712), (2.640, 1.729)]
_tr = [(2.796, 1.735), (3.148, 1.741), (3.300, 1.741)]
DLO = np.r_[[(1.758, 1.231), (1.748, 1.246)], rib(_tf[1:], 5), _tr, rib([(3.354, 1.738), (3.392, 1.709), (3.408, 1.640), (3.416, 1.545), (3.410, 1.420), (3.391, 1.352), (3.350, 1.320), (3.298, 1.309)], 5), [(2.785, 1.288), (2.580, 1.267), (2.164, 1.247)]]
def dlo(x, z, grow=0.0): return polygon(x, z, DLO) - grow
_bx = [(2.708, 1.830), (2.701, 1.584), (2.672, 1.380), (2.643, 1.265), (2.612, 1.177), (2.604, 1.060), (2.604, .927), (2.614, .761), (2.644, .562), (2.660, .457)]
_bc = spline([(z, x) for x, z in _bx[::-1]]); bcut = lambda z: _bc(np.clip(z, .40, 1.83)); _zb = np.linspace(1.80, .457, 24)
FD = np.r_[rib([(1.690, .427), (1.646, .432), (1.618, .505), (1.566, .671), (1.541, .827), (1.543, .914), (1.553, 1.106), (1.566, 1.213), (1.621, 1.356), (1.722, 1.496), (1.840, 1.600), (1.995, 1.688), (2.182, 1.750), (2.429, 1.786)], 4), np.c_[bcut(_zb), _zb]]
RD = np.r_[np.c_[bcut(_zb[::-1]), _zb[::-1]], [(3.060, 1.808)], rib([(3.300, 1.808), (3.400, 1.800), (3.454, 1.768), (3.476, 1.700), (3.489, 1.521), (3.506, 1.275), (3.513, 1.097), (3.458, .873), (3.392, .679), (3.366, .560), (3.320, .501), (3.240, .474)], 4)]
MACANETA = "gloss_black"
HANDLE = {"f": (2.500, 1.076), "r": (3.364, 1.124)}
FB = [(-.3, .0), (.76, .0), (.76, .850), (.66, .905), (.58, .925), (.48, .930), (.36, .930), (-.3, .930)]
# ---------- por cima (x, |y|) e por trás (|y|, z)
ROOF = [(1.70, -.1), (1.70, .640), (2.05, .610), (2.40, .597), (3.00, .585), (3.655, .570), (3.655, -.1)]
HOOD = np.r_[[(-.2, -.1), (-.2, .84), (.470, .84)], rib([(.505, .822), (.560, .814), (.730, .819), (.909, .819), (1.092, .816), (1.249, .806), (1.351, .785), (1.426, .764), (1.460, .735)], 5), [(1.460, -.1)]]
hood_z = lambda u: np.interp(u, [0, .16, .63, .96, 1.30, 1.345, 1.40], [1.049, 1.050, 1.058, 1.069, 1.084, 1.086, 1.02])
WS = [(-.1, 1.20), (.90, 1.20), (.782, 1.300), (.764, 1.340), (.750, 1.415), (.716, 1.538), (.676, 1.668), (.654, 1.700), (.610, 1.712), (.45, 1.722), (.20, 1.730), (-.1, 1.732)]
RGV = np.r_[[(-.1, 1.420), (.560, 1.420)], rib([(.600, 1.428), (.618, 1.460), (.606, 1.580), (.578, 1.690), (.545, 1.722), (.480, 1.732)], 4), [(-.1, 1.740)]]
base_x = lambda y: wind_x(y, 1.318) - .004
_vq = np.polyfit([.40, .50, .68, .87, 1.0, 1.10, 1.18, 1.26, 1.36], [3.392, 3.408, 3.450, 3.512, 3.553, 3.585, 3.612, 3.640, 3.674], 2); vao = lambda z: np.polyval(_vq, np.clip(z, .36, 1.40))      # fresta regular entre cabine e caçamba

# ---------- caçamba: vão aberto por cima, com a tampa como parede de trás
CX0, CX1, CY, CZ, CTAMPA = 3.790, 5.165, .698, .850, .055
def cacamba(x, y, z):
    a = np.abs(y); fim = tail(np.clip(z, .8, 1.3)) - rear_x(a) - CTAMPA
    F = smax(CX0 - x, x - fim, .02); F = smax(F, a - CY - .010 * step01(1.0, 1.34, z), .035)
    roda = np.maximum(np.hypot(np.maximum(np.abs(x - RA - .01) - .20, 0), np.maximum(z - 1.0, -.2)) - .115, .600 - a)          # caixas de roda aparecem dentro da caçamba
    return smax(smax(F, CZ - z, .030), -roda, .030)

# ---------- molduras da borda e santantônio, pretos como na linha 2026
TOPO_M = 1.3885
borda_m = lambda x: np.interp(x, [3.66, 4.0, 4.5, 5.15], [1.297, 1.311, 1.324, 1.334])          # linha de baixo da moldura, medida em duas fotos
_sobe = lambda z: .5 * (z - 1.258 + np.sqrt((z - 1.258)**2 + .018**2))          # passagem macia onde a lateral passa a subir reta: a quina quebrava o reflexo
def moldura(x, y, z, y0=.6745, enche=0.):
    a = np.abs(y); xf = tail(1.32) - rear_x(a) - .004; F = lower(x, y, 1.258 + 0 * z, 0) + .004 * step01(3.80, 3.67, x) + .16 * _sobe(z) - .0075 + .55 * np.maximum(z - 1.366, 0)
    F = smax(F, z - TOPO_M, .010); F = smax(F + enche, y0 - a, .002); F = smax(F, vao(z) + .0095 - x, .008); return smax(F, borda_m(x) - z, .003)
def moldura_tampa(x, y, z):
    a = np.abs(y); xf = tail(1.32) - rear_x(a); F = smax(x - xf - .0035, z - TOPO_M, .010); F = smax(F, xf - .066 - x, .010); return smax(smax(F, a - .6700, .002), 1.334 - z, .003)
# santantônio: duas velas lisas que continuam a lateral da cabine e um arco estreito na altura do teto. Contorno tirado de três fotos com as câmeras calculadas (workspace/am/santo.py)
_cz = spline([(1.20, .834), (1.30, .809), (1.36, .7930), (1.40, .7815), (1.50, .7510), (1.60, .7185), (1.70, .6830), (1.76, .6590), (1.86, .612)])
_frx = spline([(1.30, 3.684), (1.39, 3.675), (1.50, 3.657), (1.60, 3.645), (1.70, 3.633), (1.86, 3.612)]); _rrx = spline([(1.39, 4.026), (1.50, 3.974), (1.61, 3.920), (1.70, 3.871), (1.765, 3.836), (1.80, 3.819), (1.87, 3.800)])
frx = lambda z: np.where(z > 1.392, _frx(np.clip(z, 1.39, 1.86)) + (vao(1.392) + .0095 - 3.675) * step01(1.60, 1.40, z), vao(z) + .0095)          # a borda da vela continua a linha da fresta da caçamba
def santo(x, y, z):
    a = np.abs(y); zc = np.clip(z, 1.30, 1.86); top = 1.8455 - .0330 * (np.minimum(a, .70) / .60)**2.2; vela = step01(.50, .615, a)
    R = smax((a - _cz(zc) + .035 * (x - 3.66)) * .94, z - top, .085); esp = .036 + (.030 - .036) * (1 - vela)          # casca: por dentro acompanha a face de fora
    F = smax(R, -R - esp, .006); fr = 3.722 - .012 * step01(.24, .12, a); fr = fr + (frx(z) - fr) * vela
    F = smax(F, fr - x, .009); F = smax(F, (x - _rrx(zc) + .016 * step01(.20, .15, a) * step01(1.79, 1.80, z) + 1.18 * R) / 1.62, .004)          # borda de trás chanfrada, virando para dentro
    return smax(F, TOPO_M + .0012 - z, .003)
def canto(F, x, y, z):
    """O canto de trás da cabine vira para dentro e some atrás da vela, com uma fresta fina entre os dois."""
    a = np.abs(y); d = x - frx(z) + .0050; some = .058 * step01(-.034, .014, d)
    F = np.where((z > 1.26) & (d > -.05), smax(F, (a - _cz(np.clip(z, 1.20, 1.86)) - .004 - .030 * step01(1.36, 1.27, z) + some * step01(1.335, 1.350, z)) * .94, .006), F)
    return np.where((z > 1.70) & (a > .46), smax(F, np.where(d > -.05, z - 1.84 + .033 * (a / .6)**2.2 + .062 * step01(-.030, .012, d) * step01(.50, .58, a), -1.), .006), F)

def cladline(x, z): return np.full(np.shape(x), 9.)
def door_f2(x, z, poly): return polygon(x, z, poly)
def quarter(x, z): return np.full(np.shape(x), 9.)
_bt = spline([(1.5, .714), (2.0, .729), (3.13, .770), (4.6, .816), (5.05, .824)]); _bb = spline([(1.5, .655), (2.0, .667), (3.13, .730), (4.6, .762), (5.05, .764)])
def _detalhe(x, y, z):
    a = np.abs(y); F = 0.
    for hx, hz in HANDLE.values(): F = F + .020 * step01(1.0, .45, np.hypot(x - hx + .004, z - hz + .003) / .056) * (a > .6)          # concha redonda das maçanetas
    lado = step01(1.42, 1.62, x) * step01(5.12, 5.02, x) * (a > .55); u = np.clip((_bt(x) - z) / (_bt(x) - _bb(x)), 0, 1)
    F = F - .013 * u * u * (3 - 2 * u) * lado * step01(.44, .56, z)                      # degrau baixo que corre das portas até a lanterna
    om = z - shoulder(x) + .055; F = F + .0035 * step01(-.012, .012, om) * step01(1.30, 1.55, x) * step01(5.15, 5.0, x) * (a > .6) * step01(1.30, 1.2, z)      # linha de ombro
    return F
def ombro(x, y, z):
    """A lateral da caçamba sobe quase reta até a moldura (na cabine ela deita antes): medido em 0,794 m de meia largura na borda."""
    F = lower(x, y, z - _sobe(z), 0) + .16 * _sobe(z) + .004 * step01(3.80, 3.67, x)
    return smax(smax(F, z - np.minimum(borda_m(x) + .030, 1.350), .008), np.maximum(vao(z) - x, 1.20 - z), .003)
def body(x, y, z):
    F = smin(canto(raw(x, y, z) + _detalhe(x, y, z), x, y, z), ombro(x, y, z), .012) + .007 * np.exp(-((x - vao(z)) / .012)**2) * (np.abs(y) > .55) * step01(1.40, 1.36, z)          # as duas chapas viram para dentro na fresta
    return smax(F, -cacamba(x, y, z), .012)
def body_aba(x, y, z): return raw_aba(x, y, z)

def cortes(P, m):
    f = lambda pol, u, lim: (lambda x, y, z: np.maximum(polygon(u(x, y), z, pol, .001), lim(x)))
    fr = lambda x: x - 1.2
    P["lens_head"], m = split(m, f(LAMP, u_front, fr), body, .003)
    P["open_face"], m = split(m, f(FACE, u_front, fr), body, .002)
    P["open_intake"], m = split(m, f(BOCA, u_front, fr), body, .002)
    P["open_fog"], m = split(m, f(NEB, u_front, fr), body, .002)
    P["skid"], m = split(m, lambda x, y, z: np.maximum(polygon(u_front(x, y), z, SKID), x - .75), body, .002)
    P["skid"], sob = cut(P["skid"], lambda x, y, z: np.interp(u_front(x, y), [.0, .42, .53, .60, .70, .80], [.482, .482, .478, .455, .405, .36]) - z, body)          # lâmina prateada fina; o resto é plástico preto
    P["clad"], m = split(m, lambda x, y, z: np.maximum(z - np.interp(u_front(x, y), [.70, .78, .97, 1.3, 1.6], [.450, .436, .378, .362, .36]), x - .75), body, .002); P["clad"] = merge(P["clad"], sob)
    P["lens_tail"], m = split(m, f(TAILL, u_rear, lambda x: 4.7 - x), body, .004)
    return m

CAIXA = ((-.06, 0, .25), (5.44, 1.04, 1.92))
def build(h=.010, log=print):
    from apoio import macia
    P = {}; m = mesh(body, *CAIXA, h, half=True); log("malha base", len(m.f)); g = .0040
    e = mesh(body_aba, (.35, .60, .30), (4.90, 1.02, 1.20), h * .8)          # alargadores: superfície própria, cortada exatamente na linha deles
    e, _ = cut(e, lambda x, y, z: np.maximum(aba(x, z), .66 - y), body_aba); _, e = cut(e, lambda x, y, z: arch(x, z, .380), body_aba)
    q = lambda f, lo, hi: mesh(f, lo, hi, h * .6)
    P["rail"], P["rail_tampa"], P["santo"] = refine(mesh(moldura, (3.62, .64, 1.27), (5.28, .90, 1.42), h * .5), moldura, 8., .0022), refine(mesh(moldura_tampa, (5.12, 0, 1.30), (5.30, .72, 1.42), h * .6, half=True), moldura_tampa, 8., .0022), mesh(santo, (3.58, 0, 1.37), (4.12, .84, 1.88), h * .7, half=True)
    P["rail"] = macia(P["rail"], moldura, .0025); P["vao_canto"] = mesh(lambda x, y, z: np.maximum(np.maximum(moldura(x, y, z, .6708, .004), np.abs(y) - .690), 5.12 - x), (5.10, .66, 1.29), (5.29, .70, 1.40), .002)          # fecha por dentro a fresta entre a moldura e a tampa
    P["bumper_r"] = refine(mesh(paraf, (4.98, 0, .50), (5.40, .98, .84), h * .7, half=True), paraf, 8., .003)          # peça fechada, encaixada por fora da lataria
    e = macia(refine(e, body_aba, 8., .0024), body_aba); P["flare_f"], P["flare_r"] = cut(e, lambda x, y, z: x - 2.5, body_aba)
    P["bed"], m = cut(m, lambda x, y, z: np.maximum(np.maximum(cacamba(x, y, z) - .012, z - 1.340), np.maximum(3.74 - x, x - (tail(z) - rear_x(np.abs(y)) - .030))), body)
    _, m = cut(m, lambda x, y, z: np.maximum(arch(x, z, .380), np.where(x > 2.5, CY + .022, ARCO_Y) - np.abs(y)), body)
    _, m = cut(m, lambda x, y, z: np.maximum(aba(x, z) + .004, .70 - np.abs(y)), body)
    P["glass_windshield"], m = split(m, lambda x, y, z: np.maximum(polygon(np.abs(y), z, WS, .008), np.maximum(np.maximum(np.maximum(x - WS_X, np.abs(x - wind_x(y, z)) - .10), base_x(y) - x), pillar(x, y, z))), body, .005)
    P["glass_rear"], m = split(m, lambda x, y, z: np.maximum(polygon(np.abs(y), z, RGV, .001), np.maximum(3.55 - x, x - 3.80)), body, .005)
    sidef = lambda grow: (lambda x, y, z: np.maximum(dlo(x, z, grow), .42 - np.abs(y)))
    P["tri_in"] = cut(m, lambda x, y, z: np.maximum(np.maximum(dlo(x, z, .034), x - TRI - .012 - .02 * (z - 1.24)), .42 - np.abs(y)), body)[0]          # forro atrás do triângulo do retrovisor
    win, m = cut(m, sidef(0.0), body); corte = lambda i: (lambda x, y, z: x - DIV[i][0] - DIV[i][1] * (z - DIV[i][2]))
    wf, win = cut(win, corte(0), body); pil, win = cut(win, corte(1), body); wr, win = cut(win, corte(2), body); pil2, wq = cut(win, corte(3), body)
    tri, wf = cut(wf, lambda x, y, z: x - TRI - .02 * (z - 1.24), body)
    P["glass_door_f"], P["glass_door_r"], P["glass_quarter"], P["trim_bpillar"], P["trim_tri"] = wf, wr, wq, merge(pil, pil2), tri
    m = cortes(P, m)
    P["hood"], m = split(m, lambda x, y, z: np.maximum(np.maximum(polygon(x, np.abs(y), HOOD, .0), hood_z(u_front(x, y)) - z), x - base_x(y) + .006), body, g)
    P["roof"], m = split(m, lambda x, y, z: np.maximum(polygon(x, np.abs(y), ROOF), ROOF_Z - z), body, .006)
    P["tailgate"], m = split(m, lambda x, y, z: np.maximum(np.maximum(gate(x, y, z), GATE_X - x), GATE_Z - z), body, g)
    P["bumper_f"], m = split(m, lambda x, y, z: np.maximum(polygon(x, z, FB), x - .75), body, g)
    P["door_f"], m = split(m, lambda x, y, z: np.maximum(polygon(x, z, FD, .004), .40 - np.abs(y)), body, g)
    P["door_r"], m = split(m, lambda x, y, z: np.maximum(polygon(x, z, RD, .004), .40 - np.abs(y)), body, g)
    P["fender_f"], m = split(m, lambda x, y, z: np.maximum(x - PARA_X, z - 1.332), body, g)
    P["caixa"], P["side"] = split(m, lambda x, y, z: np.where(z > 1.352, 9., vao(z) - x), body, .013)          # a caçamba é outra peça: há um vão de verdade entre ela e a cabine
    P["canto"], P["side"] = cut(P["side"], lambda x, y, z: np.maximum(np.maximum(frx(z) - .0068 - x, 1.350 - z), np.maximum(.58 - np.abs(y), x - frx(z) - .035)), body); fundo_, P["roof"] = cut(P["roof"], lambda x, y, z: np.maximum(np.maximum(frx(z) - .0068 - x, x - frx(z) - .035), .60 - np.abs(y)), body); P["canto"] = merge(P["canto"], fundo_)          # o que se vê dentro da fresta da vela é preto
    for k in ("door_f", "door_r"): s, P[k] = cut(P[k], sidef(.012), body); P["seal_" + k] = s
    s, P["side"] = cut(P["side"], sidef(.012), body); P["seal_side"] = s
    return P

# ---------- medidas para a casca e os geradores comuns
FAROL_LIMPO = 1; ARCO_Y = .58; WS_X = 2.35; RG_Z = 1.42; HOOD_Z = 1.045; ROOF_Z = 1.60; GATE_X = 5.05; GATE_Z = .770; PARA_X = 1.555; VIDRO_PORTA = 1; PICAPE = 1
DIV = [(2.578, .1545, 1.268), (2.787, .030, 1.290), (3.287, .033, 1.309), (3.305, .033, 1.309)]
TRI = 1.905; LANT_Z = 1.04
def gate(x, y, z): return polygon(np.abs(y), z, GATE)
RG = np.array([(3.40, -.1), (3.40, .618), (3.95, .618), (3.95, -.1)]); MALA = 1; FRENTE_FINA = 0; TETO = "paint"
FRIT = (1.360, 1.706); GT_K = (9., .30); CUBO = .768; LIMP_Z = 1.322; LIMP = (("wiper_l", .56, -.12, .66), ("wiper_r", -.10, -.66, -.02))
PIV = dict(hood=(1.405, 0, 1.235), tailgate=(5.232, 0, .822), door_f=(1.590, .905, .85), door_r=(2.668, .925, .85), mirror=(1.850, .820, 1.265))
TRINCO = (.230, 0, 1.000); FECHO = {"f": (2.565, .93), "r": (3.440, .98)}; FECHO_T = (5.180, 0, 1.20)
COLUNA_A = ([1.246, 1.354, 1.450, 1.545, 1.625, 1.680, 1.712], [1.751, 1.780, 1.849, 1.965, 2.104, 2.254, 2.432])
MX = [(0, 0), (.25, .30), (.855, 1.0), (1.16, 1.41), (1.31, 1.575), (1.69, 1.95), (2.10, 2.32), (2.376, 2.625), (3.0, 3.13), (3.29, 3.46), (3.47, 3.66), (4.0, 4.60), (4.272, 5.25)]
MZ = [(.25, .340), (.30, .400), (.575, .800), (.70, .950), (1.0, 1.255), (1.02, 1.275), (1.466, 1.862)]; MZG = MZ; SY = 1.07
PISO = .170; FORRO_X = 1.63; COSTURA = "stitch_light"; FALANTE = .100
def caixa(xa, th):
    a, b = np.full(np.shape(th), .3), np.full(np.shape(th), .80)
    for _ in range(36): m = (a + b) / 2; q = arch(xa + m * np.cos(th), RW + m * np.sin(th), .380) < .0035; a, b = np.where(q, m, a), np.where(q, b, m)
    a = np.minimum(a, (RW - .355) / np.maximum(-np.sin(th), 1e-6)); return xa + a * np.cos(th), RW + a * np.sin(th)
def skid(x, y, z): return np.full(np.shape(x), 9.)
def lado_y(x, z): t = z - 1.0; return np.where(z > 1.30, belt_y(x) - cabine[0] * t - cabine[1] * t * np.abs(t), -9.)
def so_lado(x, y, z): return np.where(z > 1.28, np.maximum((wind_x(y, z) - x) / 2.10 - _gh(x, y, z), -_gh(x, y, z) - .085), -9.)
MOTOR = dict(d=(.10, 0, .20), cil=6, turbo=1, vareta=0)
_build = build
def build(h=.010, log=print):
    """Para o gerador comum: a caçamba entra na lateral e o para-choque traseiro, que é peça própria, vai à parte."""
    P = _build(h, log); P["side"] = merge(P["side"], P["caixa"]); P["paraf"] = P["bumper_r"]; P["bumper_r"] = Mesh(np.zeros((0, 3)), np.zeros((0, 3), int), np.zeros((0, 3))); return P
def rosto(k, P): import amaroq_rosto; amaroq_rosto.rosto(k, P)
def escape(k): import amaroq_rosto; amaroq_rosto.escape(k)
def motor(k): import amaroq_motor; amaroq_motor.motor(k)
def painel(k): import amaroq_cabine; amaroq_cabine.painel(k)
def teto(k): import amaroq_cabine; amaroq_cabine.teto(k)
if __name__ == "__main__": import casca; casca.build = lambda B, h: build(h); casca.prova(sys.modules[__name__])
