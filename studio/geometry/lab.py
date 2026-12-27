"""Oficina do Dyno Lab. x para trás do carro, y para a esquerda, z para cima; o carro fica centrado na origem."""
import math
from solids import *
from sdfkit import *
from exterior import oriented_box

RR, RD, RZ = .17, .20, .329 - math.sqrt((.329 + .17)**2 - .20**2)     # rolos tangentes ao pneu
AX = (-1.283, 1.283)
X0, X1, Y0, Y1, H = -7.5, 7.5, -9.0, 5.5, 4.6                          # sala
k = Kit(); E = k.add
def tube(a, b, r, s=12): return sweep([a, b], r, s)
def cyl_z(x, y, z0, z1, r, n=32, b=.004): return xform(lathe([(0, z1), (r - b, z1), (r, z1 - b), (r, z0 + b), (r - b, z0), (0, z0)], n, "z"), (x, y, 0))
def quad(c, hx, hy, z=0): return rbox((c[0], c[1], z), (hx, hy, .002), .0005, 1)

def room():
    f = .06; E("room", "floor", rbox(((X0 + X1) / 2, (Y0 + Y1) / 2, -.16), ((X1 - X0) / 2, (Y1 - Y0) / 2, f), .001, 1))
    E("room", "wall", rbox((X0 - .1, (Y0 + Y1) / 2, H / 2 - .1), (.1, (Y1 - Y0) / 2 + .2, H / 2 + .1), .001, 1), rbox(((X0 + X1) / 2, Y1 + .1, H / 2 - .1), ((X1 - X0) / 2, .1, H / 2 + .1), .001, 1), rbox(((X0 + X1) / 2, Y0 - .1, H / 2 - .1), ((X1 - X0) / 2, .1, H / 2 + .1), .001, 1))
    # parede do fundo com vão do portão de enrolar
    gy, gw, gh = 0, 1.9, 3.1
    E("room", "wall", rbox((X1 + .1, (Y1 + gw) / 2, H / 2 - .1), (.1, (Y1 - gw) / 2, H / 2 + .1), .001, 1), rbox((X1 + .1, (Y0 - gw) / 2, H / 2 - .1), (.1, (-gw - Y0) / 2, H / 2 + .1), .001, 1), rbox((X1 + .1, 0, (H + gh) / 2), (.1, gw, (H - gh) / 2), .001, 1))
    E("room", "shutter", *[xform(sweep([(0, -gw, 0), (0, gw, 0)], 1, section=[(-.0, -.052), (.022, -.034), (.022, .034), (0, .052)]), (X1 + .06, 0, z)) for z in np.arange(-.04, gh, .104)]); E("room", "steel", *[rbox((X1 - .02, s * (gw + .04), gh / 2 - .05), (.04, .05, gh / 2 + .05), .006) for s in (1, -1)], rbox((X1 - .08, 0, gh + .18), (.16, gw + .12, .18), .02))
    E("room", "ceiling", rbox(((X0 + X1) / 2, (Y0 + Y1) / 2, H + .05), ((X1 - X0) / 2 + .2, (Y1 - Y0) / 2 + .2, .05), .001, 1))
    # treliças e dutos
    for x in (-5, -1.7, 1.7, 5):
        E("room", "truss", tube((x, Y0, H - .12), (x, Y1, H - .12), .032, 10), tube((x, Y0, H - .46), (x, Y1, H - .46), .028, 10)); ys = np.arange(Y0 + .35, Y1, .70)
        E("room", "truss", *[tube((x, y, H - (.12 if i % 2 else .46)), (x, y + .70, H - (.46 if i % 2 else .12)), .014, 8) for i, y in enumerate(ys[:-1])])
    E("room", "duct", sweep([(X0 + .2, -3.4, H - .72), (X1 - .2, -3.4, H - .72)], .20, 28), *[xform(lathe([(.200, -.02), (.212, -.012), (.212, .012), (.200, .02)], 28, "x"), (x, -3.4, H - .72)) for x in np.arange(X0 + .8, X1, 1.4)], *[xform(lathe([(.10, .0), (.16, -.12), (.17, -.12), (.17, -.13), (.0, -.13)], 24, "z"), (x, -3.4, H - .88)) for x in (-4.5, 0, 4.5)])
    # luminárias lineares (a luz de área é criada no motor do jogo no mesmo lugar)
    for i, (x, y, l) in enumerate([(0, 1.55, 2.6), (0, -1.55, 2.6), (0, 4.3, 2.6), (0, -5.6, 2.4), (4.7, 0, .0), (-4.9, 0, .0)]):
        if l: E("room", "steel", rbox((x, y, H - .74), (l, .085, .035), .012)); E("room", "led", rbox((x, y, H - .776), (l - .03, .062, .004), .002, 1)); [E("room", "steel", tube((x + s * l * .8, y, H - .70), (x + s * l * .8, y, H), .004, 6)) for s in (1, -1)]; k.node(f"lamp_{i}", (x, y, H - .79), size=[l * 2, .13])
        else: E("room", "steel", rbox((x, y, H - .74), (.085, 2.0, .035), .012)); E("room", "led", rbox((x, y, H - .776), (.062, 1.97, .004), .002, 1)); k.node(f"lamp_{i}", (x, y, H - .79), size=[.13, 4.0])
    # rodapé, faixas e janelas altas
    E("room", "trim_green", rbox((X0 + .012, (Y0 + Y1) / 2, 1.22), (.010, (Y1 - Y0) / 2, .035), .002, 1), rbox(((X0 + X1) / 2, Y1 - .012, 1.22), ((X1 - X0) / 2, .010, .035), .002, 1), rbox(((X0 + X1) / 2, Y0 + .012, 1.22), ((X1 - X0) / 2, .010, .035), .002, 1)); E("room", "trim_yellow", rbox((X0 + .012, (Y0 + Y1) / 2, 1.165), (.010, (Y1 - Y0) / 2, .012), .002, 1), rbox(((X0 + X1) / 2, Y1 - .012, 1.165), ((X1 - X0) / 2, .010, .012), .002, 1), rbox(((X0 + X1) / 2, Y0 + .012, 1.165), ((X1 - X0) / 2, .010, .012), .002, 1))
    E("room", "black", rbox((X0 + .02, (Y0 + Y1) / 2, -.03), (.015, (Y1 - Y0) / 2, .07), .004), rbox(((X0 + X1) / 2, Y1 - .02, -.03), ((X1 - X0) / 2, .015, .07), .004), rbox(((X0 + X1) / 2, Y0 + .02, -.03), ((X1 - X0) / 2, .015, .07), .004))
    for x in (-5.2, -1.75, 1.75, 5.2):
        E("room", "steel", *[rbox((x, Y0 + .02, z), (1.15, .03, .025), .004) for z in (3.0, 3.85)], *[rbox((x + dx, Y0 + .02, 3.42), (.02, .03, .42), .004) for dx in (-1.14, -.38, .38, 1.14)]); E("room", "window_sky", rbox((x, Y0 + .012, 3.42), (1.13, .004, .41), .001, 1))
    # demarcação da baia do elevador
    for x in (-2.7, 2.7): E("room", "trim_yellow", quad((x, -5.6), .05, 1.75, -.0985))
    for y in (-7.35, -3.85): E("room", "trim_yellow", quad((0, y), 2.75, .05, -.0985))

def dyno():
    # plataforma em volta dos quatro vãos
    bx = [(-3.0, AX[0] - .42), (AX[0] + .42, AX[1] - .42), (AX[1] + .42, 3.0)]; D = lambda x0, x1, y0, y1, mt="deck": E("dyno", mt, rbox(((x0 + x1) / 2, (y0 + y1) / 2, -.05), ((x1 - x0) / 2, (y1 - y0) / 2, .05), .004, 1))
    for a, b in bx: D(a, b, -1.55, 1.55)
    for a in AX: D(a - .42, a + .42, -.42, .42); D(a - .42, a + .42, 1.18, 1.55); D(a - .42, a + .42, -1.55, -1.18)
    for s in (1, -1):
        E("dyno", "hazard", rbox((0, s * 1.535, .001), (3.0, .035, .003), .001, 1)); E("dyno", "steel", rbox((0, s * 1.562, -.05), (3.0, .012, .055), .004))
        E("dyno", "deck", Mesh(*[np.array(q) for q in ramp(3.0, s)]) if False else ramp_mesh(s))
    for a in AX:
        for s in (1, -1): E("dyno", "steel", *[rbox((a + dx, s * .80, .001), (.012, .39, .004), .002, 1) for dx in (-.42, .42)], *[rbox((a, s * y, .001), (.42, .012, .004), .002, 1) for y in (.42, 1.18)]); E("dyno", "black", rbox((a, s * .80, -.42), (.44, .40, .02), .004), *[rbox((a + dx, s * .80, -.24), (.012, .40, .18), .004) for dx in (-.43, .43)])
    for i, a in enumerate(AX):
        for j, d in enumerate((-RD, RD)):
            n = f"roller_{'fr'[i]}{j + 1}"; k.node(n, (a + d, 0, RZ)); prof = [(0, .455), (.05, .455), (RR - .012, .455), (RR, .462), (RR, 1.138), (RR - .012, 1.145), (.05, 1.145), (0, 1.145)]
            for s in (1, -1):
                m = lathe(prof, 72); m = m if s > 0 else flip_y(m); m = orient(m); E(n, "roller", xform(m, (a + d, 0, RZ))); E(n, "hazard_mark", *[xform(xform(rbox((0, s * .80, RR), (.010, .33, .0012), .0004, 1), rot=("y", g)), (a + d, 0, RZ)) for g in (0, 180)]); E(n, "roller_groove", *[xform(xform(rbox((0, s * .80, RR), (.0022, .335, .0007), .0003, 1), rot=("y", g)), (a + d, 0, RZ)) for g in np.arange(0, 360, 7.5)])
            E(n, "steel", xform(tube((0, -.46, 0), (0, .46, 0), .035, 20), (a + d, 0, RZ)))
    # cintas de amarração traseiras com catraca
    for s in (1, -1): E("straps", "strap", sweep(np.array([(1.95, s * .40, .245), (2.55, s * .80, .10), (2.86, s * 1.02, .012)]), 1, section=[(-.0012, -.024), (.0012, -.024), (.0012, .024), (-.0012, .024)], up=(0, 0, 1))); E("straps", "steel", rbox((2.52, s * .78, .115), (.075, .03, .022), .008), rbox((2.88, s * 1.03, .008), (.05, .05, .008), .004), xform(torus(.032, .008), (2.87, s * 1.025, .025)))
    # ventilador dianteiro
    c = (-3.95, 0, .62); k.node("fan_blades", c)
    E("fan", "machine_green", xform(orient(lathe([(.56, -.22), (.60, -.24), (.60, .24), (.56, .22), (.545, .0)], 72, "x", closed=True)), c)); E("fan", "black", *[xform(torus_x(r, .004), (c[0] + .235, 0, c[2])) for r in np.arange(.09, .57, .06)], *[tube((c[0] + .24, .56 * math.cos(a), c[2] + .56 * math.sin(a)), (c[0] + .24, .05 * math.cos(a), c[2] + .05 * math.sin(a)), .004, 6) for a in np.arange(12) * math.pi / 6])
    E("fan_blades", "black", xform(lathe([(0, .09), (.07, .08), (.10, .03), (.10, -.08), (0, -.08)], 36, "x"), c), *[xform(xform(blade(), rot=("x", g)), c) for g in np.arange(8) * 45]); E("fan", "machine_green", rbox((c[0], .42, .10), (.28, .03, .20), .01), rbox((c[0], -.42, .10), (.28, .03, .20), .01), rbox((c[0], 0, -.02), (.30, .50, .035), .012), rbox((c[0] - .30, 0, .62), (.10, .15, .15), .03)); E("fan", "rubber", *[xform(orient(lathe([(0, -.02), (.05, -.02), (.055, 0), (.05, .02), (0, .02)], 24)), (c[0] + dx, s * .53, -.045)) for dx in (-.24, .24) for s in (1, -1)])
    # exaustor de gases ligado à ponteira
    E("exhaust_hose", "hose_orange", ribbed(curve([(2.42, .50, .24), (2.9, .62, .16), (3.9, 1.7, .02), (5.6, 3.6, .02), (6.7, 4.7, .20), (6.9, 5.0, 1.2), (6.9, 5.05, 3.4)], 26), .075)); E("exhaust_hose", "steel", xform(lathe([(.095, -.10), (.105, -.09), (.080, .10), (.075, .10)], 32, "x"), (2.36, .485, .247))); E("room", "duct", sweep([(6.9, 5.05, 3.3), (6.9, 5.05, 4.5)], .10, 24))

def ramp_mesh(s):
    x0, x1 = 3.0, 4.1; v = [(x0, -1.55, 0), (x0, 1.55, 0), (x1, 1.55, -.098), (x1, -1.55, -.098), (x0, -1.55, -.1), (x0, 1.55, -.1)]; f = [(0, 2, 1), (0, 3, 2), (0, 4, 3), (1, 2, 5)]
    m = autonormal(np.array(v, float) * (s, 1, 1), np.array(f)); m = m if m.n[:, 2].max() > .5 else reverse(m); return m
def torus(R, r): t = np.linspace(0, 2 * np.pi, 25)[:-1]; return sweep(np.c_[R * np.cos(t), 0 * t, R * np.sin(t)], r, 8, closed=True, caps=False, up=(0, 1, 0))
def torus_x(R, r): t = np.linspace(0, 2 * np.pi, 65)[:-1]; return sweep(np.c_[0 * t, R * np.cos(t), R * np.sin(t)], r, 6, closed=True, caps=False, up=(1, 0, 0))
def ribbed(p, r): 
    L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; q = np.linspace(0, L[-1], int(L[-1] / .018)); P = np.stack([np.interp(q, L, p[:, i]) for i in range(3)], 1); return sweep(P, r + .005 * (np.arange(len(P)) % 2), 18, angle=60)
def blade():
    n = 9; r = np.linspace(.09, .52, n); tw = np.radians(np.linspace(52, 24, n)); w = np.linspace(.07, .11, n); V = []
    for a in (1, -1): V += [(math.sin(t) * w_ * a * .9, w_ * a * math.cos(t), R) for R, t, w_ in zip(r, tw, w)]
    f = np.array([q for i in range(n - 1) for q in ((i, i + 1, n + i + 1), (i, n + i + 1, n + i))]); return autonormal(np.array(V), np.r_[f, f[:, ::-1] + 0])

def desk():
    x, y = -2.1, 4.15; E("desk", "wood", rbox((x, y, .74), (1.10, .40, .022), .010)); E("desk", "black", *[rbox((x + dx, y + dy, .31), (.025, .025, .41), .004) for dx in (-1.02, 1.02) for dy in (-.34, .34)], rbox((x, y + .36, .55), (1.0, .010, .14), .004))
    for i, (dx, sz) in enumerate(((-.42, (.34, .20)), (.34, (.34, .20)))):
        c = np.array([x + dx, y + .10, 1.10]); n = np.array([-.12 if i else .12, -1, .06]); n = n / np.linalg.norm(n); E("desk", "gloss_black", oriented_box(c, n, (0, 0, 1), (.012, sz[0] + .008, sz[1] + .008), .006)); E("desk", "black", tube(c + [0, .03, -.02], c + [0, .06, -.33], .018), rbox((c[0], c[1] + .05, .768), (.13, .09, .006), .004)); k.node(f"screen_monitor{i + 1}", c + n * .0135, size=[sz[0] * 2, sz[1] * 2], normal=[float(q) for q in n])
    E("desk", "black", rbox((x - .30, y - .20, .772), (.22, .075, .009), .005), rbox((x + .05, y - .19, .774), (.032, .052, .012), .010)); E("desk", "dash_accent", *[rbox((x - .30 + .0365 * (i - 5), y - .20 + .032 * (j - 1.5), .784), (.0155, .0135, .004), .002, 1) for i in range(11) for j in range(4)])
    E("desk", "black", rbox((x + .80, y + .05, .22), (.10, .22, .22), .01)); E("desk", "led_green", rbox((x + .80, y - .172, .36), (.05, .002, .003), .001, 1)); E("desk", "white", cyl_z(x + .62, y - .12, .762, .855, .040)); E("desk", "coffee", cyl_z(x + .62, y - .12, .850, .856, .035)); E("desk", "white", xform(torus_x(.026, .006), (x + .62, y - .165, .81)))
    # cadeira
    cx, cy = x + .1, y - .85; E("desk", "fabric_dark", rbox((cx, cy, .40), (.24, .23, .045), .04), xform(xform(rbox((0, 0, .30), (.22, .035, .30), .035), rot=("x", 10)), (cx, cy - .22, .44))); E("desk", "black", tube((cx, cy, .0), (cx, cy, .36), .025), *[tube((cx, cy, .0), (cx + .28 * math.cos(a), cy + .28 * math.sin(a), -.04), .015, 8) for a in np.arange(5) * 2 * math.pi / 5], *[xform(orient(lathe([(0, -.02), (.028, -.018), (.028, .018), (0, .02)], 16)), (cx + .28 * math.cos(a), cy + .28 * math.sin(a), -.07)) for a in np.arange(5) * 2 * math.pi / 5])
    # telão na parede, atrás da mesa
    c = (x + .2, Y1 - .05, 2.62); E("wall_tv", "gloss_black", rbox(c, (1.36, .035, .78), .012)); k.node("screen_wall", (c[0], c[1] - .037, c[2]), size=[2.68, 1.52], normal=[0., -1., 0.])

def lift():
    y = -5.6
    for s in (1, -1):
        yy = y + s * 1.55; E("lift", "machine_green", rbox((.0, yy + s * .10, 1.45), (.17, .10, 1.55), .02)); E("lift", "steel", rbox((0, yy + s * .02, -.085), (.32, .30, .015), .004)); E("lift", "black", rbox((.0, yy - s * .002, 1.5), (.05, .006, 1.45), .002)); E("lift", "hazard", rbox((0, yy - s * .004, .25), (.17, .004, .10), .002, 1))
    E("lift", "machine_green", rbox((0, y, 3.02), (.12, 1.72, .06), .02)); E("lift", "black", rbox((.22, y + 1.72, 1.25), (.07, .10, .16), .02)); E("lift", "red_part", xform(lathe([(0, .02), (.022, .018), (.024, 0)], 24, "y"), rot=("z", 180), move=(.22, y + 1.61, 1.32))); k.node("lift_arms", (0, y, .10))
    for s in (1, -1):
        yy = y + s * 1.50; E("lift_arms", "machine_green", rbox((0, yy, .16), (.15, .075, .26), .015))
        for dx in (1, -1): a = np.array([dx * .10, yy - s * .06, .02]); b = np.array([dx * .86, y + s * .74, .02]); E("lift_arms", "machine_green", sweep([a, b], 1, section=[(-.055, -.03), (.055, -.03), (.055, .03), (-.055, .03)])); E("lift_arms", "rubber", cyl_z(b[0], b[1], .03, .095, .065))

def furniture():
    # bancada longa na parede esquerda-frontal, morsa, painel de ferramentas
    x, y = 3.1, 5.05; E("bench", "wood", rbox((x, y, .80), (1.55, .36, .030), .010)); E("bench", "machine_red", rbox((x - 1.05, y + .02, .34), (.46, .32, .42), .012), rbox((x + 1.05, y + .02, .34), (.46, .32, .42), .012)); E("bench", "steel", rbox((x, y + .02, .10), (.58, .30, .012), .004), *[rbox((x + s * 1.05, y - .315, z), (.20, .012, .010), .005) for s in (1, -1) for z in (.68, .50, .32, .08)]); E("bench", "black", *[rbox((x + s * 1.05, y - .301, z), (.445, .002, .003), .001, 1) for s in (1, -1) for z in (.595, .415, .20)])
    E("bench", "pegboard", rbox((x, Y1 - .035, 1.72), (1.55, .012, .52), .004))
    v = (x - 1.25, y - .20, .83); E("bench", "vise_blue", rbox((v[0], v[1], v[2] + .03), (.075, .09, .03), .012), rbox((v[0], v[1] + .055, v[2] + .10), (.075, .035, .055), .014), rbox((v[0], v[1] - .075, v[2] + .10), (.075, .028, .055), .014)); E("bench", "steel", tube((v[0], v[1] - .19, v[2] + .07), (v[0], v[1] + .06, v[2] + .07), .014), tube((v[0] - .10, v[1] - .175, v[2] + .07), (v[0] + .10, v[1] - .175, v[2] + .07), .006), *[rbox((v[0], v[1] + d, v[2] + .148), (.07, .006, .012), .002) for d in (.018, -.044)])
    pw = Y1 - .058
    for i in range(9): L = .10 + .022 * i; xx = x - 1.42 + .115 * i; E("bench", "chrome", wrench(xx, pw, 1.72, L))
    for i in range(6): xx = x - .28 + .085 * i; L = .09 + .012 * (i % 3); E("bench", ["handle_red", "handle_yellow", "handle_green"][i % 3], xform(lathe([(0, .055), (.013, .052), (.016, .03), (.013, 0), (.015, -.045), (.009, -.052), (0, -.052)], 14, "z"), (xx, pw, 1.95))); E("bench", "chrome", tube((xx, pw, 1.95 - .05), (xx, pw, 1.95 - .05 - L), .0045, 8))
    for i in range(3): xx = x + .52 + .20 * i; E("bench", "wood", tube((xx, pw, 1.42), (xx, pw, 1.74), .014)); E("bench", "steel", rbox((xx, pw, 1.76), (.058, .018, .022), .006))
    for i in range(8): E("bench", "chrome", xform(orient(lathe([(.008, 0), (.013 + .001 * i, 0), (.013 + .001 * i, .035), (.008, .035)], 18, "z", closed=True)), (x - .28 + .07 * i, pw, 1.40)))
    E("bench", "chrome", tube((x + 1.18, pw, 1.45), (x + 1.18, pw, 1.95), .012), rbox((x + 1.18, pw, 1.97), (.022, .016, .035), .008)); E("bench", "handle_red", tube((x + 1.18, pw, 1.42), (x + 1.18, pw, 1.55), .017))
    E("bench", "white", *[cyl_z(x + .45 + .11 * i, y + .20, .83, 1.05, .040) for i in range(2)]); E("bench", "machine_green", cyl_z(x + .72, y + .20, .83, 1.08, .045)); E("bench", "handle_yellow", cyl_z(x + .84, y + .18, .83, .99, .036)); E("bench", "black", rbox((x - .35, y, .90), (.17, .10, .07), .012), tube((x - .47, y, 1.0), (x - .23, y, 1.0), .010))
    # carrinho de ferramentas
    tx, ty = 1.2, 3.1; E("tool_cart", "machine_red", rbox((tx, ty, .42), (.36, .23, .38), .018)); E("tool_cart", "black", rbox((tx, ty, .812), (.35, .22, .010), .006), *[rbox((tx, ty - .2315, z), (.335, .002, .003), .001, 1) for z in (.68, .58, .47, .33, .17)]); E("tool_cart", "chrome", *[rbox((tx, ty - .243, z), (.30, .008, .007), .004) for z in (.735, .635, .525, .40, .25)], tube((tx + .40, ty - .18, .72), (tx + .40, ty + .18, .72), .012), wrench(tx - .15, ty, .825, .18, flat=True), wrench(tx - .08, ty, .825, .14, flat=True)); E("tool_cart", "rubber", *[xform(orient(lathe([(0, -.018), (.05, -.018), (.055, 0), (.05, .018), (0, .018)], 20)), (tx + dx, ty + dy, -.045)) for dx in (-.28, .28) for dy in (-.17, .17)]); E("tool_cart", "handle_yellow", rbox((tx + .16, ty + .02, .87), (.075, .035, .045), .015), rbox((tx + .20, ty - .06, .855), (.020, .055, .022), .010)); E("tool_cart", "black", tube((tx + .085, ty + .02, .875), (tx + .04, ty + .02, .875), .018))
    # estante de pneus e rodas
    sx = 5.55; E("tire_rack", "steel", *[tube((x_, -.0 + Y1 - d, 0 - .1), (x_, Y1 - d, 2.3), .02, 8) for x_ in (5.0, 6.6) for d in (.12, .62)], *[tube((5.0, Y1 - d, z), (6.6, Y1 - d, z), .016, 8) for d in (.20, .52) for z in (.10, .90, 1.70)])
    for lv in (.10, .90, 1.70):
        for i in range(6): E("tire_rack", "rubber", xform(orient(lathe([(.215, -.09), (.225, -.105), (.29, -.108), (.318, -.095), (.325, -.06), (.325, .06), (.318, .095), (.29, .108), (.225, .105), (.215, .09)], 48, "x", closed=True)), (5.14 + .235 * i, Y1 - .36, lv + .335)))
    # prateleiras com caixas e óleo, armário alto, compressor, extintor, cones, lixeira, quadro elétrico
    ax = -5.4; E("shelf", "steel", *[rbox((ax + dx, Y1 - .10 - dy, 1.0), (.02, .02, 1.1), .003) for dx in (-.9, .9) for dy in (0, .42)], *[rbox((ax, Y1 - .31, z), (.92, .23, .012), .003) for z in (.10, .65, 1.20, 1.75)])
    rng = np.random.default_rng(7)
    for z in (.112, .662, 1.212, 1.762):
        xx = ax - .84
        while xx < ax + .70: w, h = rng.uniform(.07, .16), rng.uniform(.10, .22); mt = ["cardboard", "cardboard", "machine_green", "white", "vise_blue", "handle_yellow"][rng.integers(6)]; E("shelf", mt, rbox((xx + w, Y1 - .31, z + h / 1), (w, rng.uniform(.12, .19), h), .006, 1)); xx += 2 * w + .03
    E("cabinet", "machine_green", rbox((X0 + .36, 3.6, .90), (.30, .85, .98), .015)); E("cabinet", "black", rbox((X0 + .662, 3.6, .90), (.002, .003, .95), .001, 1)); E("cabinet", "chrome", *[rbox((X0 + .675, 3.6 + s * .07, .95), (.012, .010, .09), .005) for s in (1, -1)])
    cx, cy = -6.5, -8.0; E("compressor", "machine_red", xform(orient(lathe([(0, -.62), (.12, -.61), (.21, -.56), (.24, -.48), (.24, .48), (.21, .56), (.12, .61), (0, .62)], 40, "x")), (cx + .15, cy, .32)), rbox((cx + .15, cy, .66), (.16, .12, .09), .02)); E("compressor", "black", rbox((cx - .22, cy, .66), (.12, .10, .10), .03), xform(orient(lathe([(.10, -.02), (.17, -.02), (.17, .02), (.10, .02)], 32, "y", closed=True)), (cx + .15, cy + .20, .72))); E("compressor", "steel", *[rbox((cx + .15 + dx, cy, .0), (.03, .18, .09), .006) for dx in (-.4, .4)])
    for xx, yy in ((X0 + .14, 1.9), (6.9, -8.8)): E("extinguisher", "machine_red", xform(orient(lathe([(0, .0), (.075, .01), (.08, .03), (.08, .42), (.05, .48), (.022, .50), (0, .50)], 32, "z")), (xx, yy, .75))); E("extinguisher", "black", rbox((xx, yy, 1.28), (.05, .014, .02), .006), sweep(curve([(xx + .03, yy, 1.26), (xx + .10, yy, 1.18), (xx + .09, yy, .95)], 8), .010, 8))
    for xx, yy in ((3.9, -2.4), (4.2, -2.9), (-3.4, -2.6)): E("cones", "cone_orange", xform(orient(lathe([(.105, -.085), (.030, .40), (.022, .42), (0, .42)], 32, "z")), (xx, yy, 0)), rbox((xx, yy, -.090), (.15, .15, .010), .006)); E("cones", "white", xform(orient(lathe([(.080, .09), (.056, .21), (.0555, .21), (.0795, .09)], 32, "z")), (xx, yy, 0)))
    E("bin", "machine_green", xform(orient(lathe([(0, -.1), (.20, -.1), (.215, -.08), (.235, .60), (.225, .60), (.21, .55), (0, .55)], 40, "z")), (4.75, 4.95, 0))); E("electrical", "steel", rbox((X0 + .09, -1.9, 1.75), (.07, .28, .38), .012)); E("electrical", "handle_yellow", rbox((X0 + .163, -1.9, 1.92), (.002, .05, .045), .001, 1)); E("electrical", "steel", tube((X0 + .06, -1.9, 2.1), (X0 + .06, -1.9, 4.5), .02, 10))
    # cavalete com espaço para um motor (as peças vêm do próprio veículo)
    ex, ey = -5.0, -2.2; E("engine_stand", "machine_red", rbox((ex, ey, .02), (.45, .035, .03), .008), rbox((ex - .42, ey, .02), (.03, .36, .03), .008), rbox((ex + .42, ey, .02), (.03, .36, .03), .008), rbox((ex + .36, ey, .40), (.04, .04, .40), .008)); E("engine_stand", "rubber", *[xform(orient(lathe([(0, -.015), (.045, -.015), (.045, .015), (0, .015)], 18)), (ex + a, ey + b, -.055)) for a in (-.42, .42) for b in (-.33, .33)]); k.node("engine_display", (ex, ey, .62))
    # letreiro e bandeirola
    k.node("sign", (X0 + .03, -1.2 + 1.2, 3.15), size=[4.6, .8], normal=[1., 0., 0.]); k.node("poster_1", (X0 + .012, -5.0, 2.15), size=[1.5, 1.0], normal=[1., 0., 0.]); k.node("poster_2", (X0 + .012, -7.0, 2.15), size=[1.5, 1.0], normal=[1., 0., 0.])
    E("wall_clock", "black", xform(orient(lathe([(.17, -.02), (.18, 0), (.17, .02), (.155, .02), (.155, .005), (0, .005), (0, -.02)], 48, "x")), (X0 + .03, 4.8, 3.0)))
    # mangueira de ar enrolada
    t = np.linspace(0, 2 * np.pi * 6, 200); E("air_hose", "vise_blue", sweep(np.c_[X0 + .10 + .012 * t / 6.28, -3.1 + .22 * np.cos(t), 1.55 + .22 * np.sin(t)], .010, 8)); E("air_hose", "black", rbox((X0 + .07, -3.1, 1.55), (.05, .10, .10), .02))

def wrench(x, y, z, L, flat=False):
    m = merge(rbox((0, 0, 0), (.0075, .0035, L * .82), .003, 2), xform(orient(lathe([(.010, -.0045), (.017, -.0045), (.017, .0045), (.010, .0045)], 20, "y", closed=True)), (0, 0, L * .88)), rbox((-.010, 0, -L * .88), (.0055, .0045, .016), .002, 1), rbox((.010, 0, -L * .88), (.0055, .0045, .016), .002, 1))
    return xform(xform(m, rot=("x", 90)) if flat else m, (x, y, z))

room(); dyno(); desk(); lift(); furniture(); k.save("lab")
