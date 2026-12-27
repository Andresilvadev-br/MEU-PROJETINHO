import json, numpy as np
from solids import OUT
from corpo import B
class Cam:
    def __init__(s, n): c = json.load(open(OUT / f"cam_{n}.json")); s.C = np.array(c["loc"]) * [1, -1, 1]; s.R = np.array(c["rot"]); s.f = c["lens"] * 1280 / 36; s.cx = c.get("cx", 0); s.cy = c.get("cy", 0)
    def d(s, p): v = s.R @ np.array([(p[0] - 640 - s.cx) / s.f, -(p[1] - 360 - s.cy) / s.f, -1.]); return v * [1, -1, 1]
    def at(s, p, i, val): d = s.d(p); return s.C + d * (val - s.C[i]) / d[i]
n1, n2, tr = Cam("n1"), Cam("n2"), Cam("tras")
W1 = lambda X, Y: (410 + X / 4.1667, 235 + Y / 4.1667); W2 = lambda X, Y: (330 + X * 1.0203 / 4, 230 + Y * 1.0203 / 4); c2 = lambda x, y: (40 + x / 2.5, 80 + y / 2.5)
print("silhueta de frente -> meia largura se o ponto mais largo estiver em x"); 
sil = [(500, 150), (460, 170), (440, 200), (410, 250), (380, 300), (352, 350), (325, 400), (300, 450), (275, 500), (258, 540), (232, 580), (205, 640)]
for q in sil: print(q, *[f"x={x}: y={abs(n1.at(W1(*q), 0, x)[1]):.3f} z={n1.at(W1(*q), 0, x)[2]:.3f} |" for x in (1.5, 2.0, 2.4, 2.8)])
def at_split(c, p):
    x = 2.43
    for _ in range(6): q = c.at(p, 0, x); x = float(B.bcut(q[2]))
    return q
print("divisa B na foto tras"); [print(at_split(tr, c2(*p)).round(3), "modelo y", round(float(B.belt_y(2.44) - .235 * (at_split(tr, c2(*p))[2] - 1) - .34 * (at_split(tr, c2(*p))[2] - 1)**2), 3)) for p in ((1095, 112), (1060, 180), (1000, 285), (950, 370), (912, 440))]
print("divisa B na foto n2"); [print(at_split(n2, W2(*p)).round(3)) for p in ((1752, 172), (1790, 270), (1825, 370), (1855, 455))]
# borda do vidro: mesma curva nas duas fotos
g1 = np.array([(290, 500), (322, 440), (350, 385), (380, 330), (410, 272), (450, 197)], float); g2 = np.array([(1345, 478), (1375, 425), (1400, 385), (1445, 300), (1480, 238), (1515, 181)], float)
print("borda do vidro"); 
def curve_at(c, g, W, xz):   # y da curva fotografada, para um x e altura z dados
    return
for z in (1.03, 1.10, 1.17, 1.24, 1.31, 1.36):
    best = None
    for x in np.linspace(1.0, 2.3, 261):
        ys = []
        for c, g, W in ((n1, g1, W1), (n2, g2, W2)):
            q = np.array([c.at(W(*p), 0, x) for p in g]); o = np.argsort(q[:, 2]); ys.append(np.interp(z, q[o, 2], np.abs(q[o, 1]), left=np.nan, right=np.nan))
        e = abs(ys[0] - ys[1])
        if e == e and (best is None or e < best[0]): best = (e, x, ys[0])
    print(z, best and [round(v, 3) for v in best], "modelo wind_x", round(float(B.wind_x(best[2], z)), 3) if best else "")
print("base do vidro n2"); [print(n2.at(W2(*p), 1, y).round(3)) for p, y in (((1000, 478), 0.35), ((800, 474), .05), ((1300, 482), .62))]
print("dlo frente n2"); [print(p, "z", [(x, n2.at(W2(*p), 0, x).round(3).tolist()[1:]) for x in xs]) for p, xs in (((1500, 330), (1.6, 1.7)), ((1545, 250), (1.8, 1.9)), ((1590, 195), (1.95, 2.05)), ((1700, 160), (2.25, 2.35)))]
print("rack n1", [(x, n1.at(W1(510, 165), 0, x).round(3).tolist()) for x in (2.0, 2.15, 2.3)], [(x, n1.at(W1(570, 97), 0, x).round(3).tolist()) for x in (2.6, 3.0)])
print("rack n2", [(y, n2.at(W2(1493, 145), 1, y).round(3).tolist()) for y in (.50, .55, .6)])
