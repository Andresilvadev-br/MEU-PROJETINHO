"""Descobre a câmera de uma foto de referência a partir de pontos conhecidos do carro, para sobrepor o modelo nela."""
import sys, json, numpy as np
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation as Rot
import exterior as X
from solids import OUT
def S(x, z): return X.side_pt(np.array([x]), np.array([z]))[0]
def U(u, z): return X.rear_pt(np.array([u]), np.array([z]))[0]
c1 = lambda x, y: (640 + x / 3, 80 + y / 3); c2 = lambda x, y: (40 + x / 2.5, 80 + y / 2.5)
# nome: (3D esperado, incerteza por eixo em metros, pixel)
SET = sys.argv[1] if len(sys.argv) > 1 else "tras"
PTS = {
 "cubo_d": ((.855, .825, .325), (.003, .02, .006), c2(197, 1037)), "cubo_t": ((3.421, .820, .325), (.003, .02, .006), c2(1380, 1178)),
 "maca_d": (S(2.242, .866), (.015, .012, .010), c2(760, 588)), "maca_t": (S(3.100, .922), (.015, .012, .010), c2(1213, 546)),
 "vidro_t": (S(3.60, 1.150), (.03, .02, .02), c2(1607, 297)),
 "lant_baixo": (U(1.205, .893), (.015, .015, .010), c1(235, 703)), "lant_ponta": (U(1.392, .985), (.02, .015, .02), c1(152, 575)),
 "emblema": ((4.15, 0, .985), (.015, .001, .012), c1(1218, 570)),
}
PAR = {"div_baixo": ((4.08, .602, .895), (.02, .06, .01), c1(531, 697), c1(1660, 697)), "div_cima": ((4.07, .610, 1.052), (.02, .06, .015), c1(552, 487), c1(1650, 493)), "vidro_canto": ((3.93, .54, 1.13), (.06, .12, .04), c1(500, 405), c1(1548, 428)), "refl": ((4.15, .75, .47), (.05, .08, .04), c1(425, 1195), c1(1775, 1165))}
if SET == "f34":
    PTS = {"cubo_d": ((.855, .825, .325), (.003, .02, .006), (557, 537)), "cubo_t": ((3.421, .820, .325), (.003, .02, .006), (1155, 412)), "maca_d": (S(2.242, .866), (.015, .012, .010), (930, 273)), "maca_t": (S(3.100, .922), (.015, .012, .010), (1095, 237)),
        "vidro_t": (S(3.592, 1.172), (.02, .02, .015), (1137, 165)), "farol_t": (X.front_pt(np.array([1.42]), np.array([.826]))[0], (.03, .02, .015), (432, 341)), "emblema": ((.02, 0, .700), (.02, .001, .015), (105, 396)), "aplique": ((1.29, .858, .845), (.02, .01, .01), (668, 317))}
    PAR = {"vidro_baixo": ((1.25, .69, 1.03), (.10, .08, .04), (603, 249), (352, 238)), "teto_diant": ((1.98, .57, 1.38), (.10, .08, .05), (765, 113), (592, 109))}
W1, H1 = {"n1": (1320, 688), "n2": (1320, 727), "n3": (1320, 705)}.get(SET, (1280, 720)); w = lambda x, y: (x - W1 / 2 + 640, y - H1 / 2 + 360)      # fotos recortadas no centro para 1280x720
if SET == "n1":
    PTS = {"teto": ((2.45, 0, 1.467), (.15, .001, .005), w(660.5, 250)), "emblema": ((.03, 0, .700), (.02, .001, .05), w(660.5, 423))}
    PAR = {"espelho": ((1.545, .985, 1.035), (.02, .008, .02), w(449, 332), w(876, 332)), "pneu": ((.83, .765, 0), (.03, .01, .004), w(480, 586), w(841, 586)), "farol_t": ((.69, .73, .828), (.08, .05, .03), w(470, 390), w(853, 390)), "vidro_baixo": ((1.22, .66, 1.02), (.05, .05, .03), w(500, 342), w(822, 342))}
if SET == "n2":
    PTS = {"cubo_d": ((.855, .825, .325), (.003, .02, .006), w(682, 526)), "cubo_t": ((3.421, .820, .325), (.003, .02, .006), w(923, 475)), "maca_d": (S(2.242, .866), (.015, .012, .010), w(826, 384)), "maca_t": (S(3.100, .922), (.015, .012, .010), w(894, 370)),
        "vidro_t": (S(3.592, 1.172), (.02, .02, .015), w(903, 333)), "farol_t": ((.69, .73, .828), (.08, .05, .03), w(632, 402)), "emblema": ((.03, 0, .700), (.03, .001, .05), w(400, 433)), "pneu_d": ((.855, .77, 0), (.02, .03, .004), w(672, 603)), "pneu_t": ((3.421, .77, 0), (.02, .03, .004), w(916, 551))}
    PAR = {"vidro_baixo": ((1.22, .66, 1.02), (.08, .06, .03), w(688, 355), w(440, 350)), "espelho": ((1.55, .97, 1.05), (.04, .03, .03), w(765, 345), w(434, 342))}
    del PAR["espelho"]
if SET == "n1": PAR = {k: (a, b, d, c) for k, (a, b, c, d) in PAR.items()}      # de frente, a esquerda da imagem é a direita do carro
kn, pn = list(PTS), list(PAR); n = len(kn)
def proj(cam, P):
    q = (np.asarray(P, float) * [1, -1, 1] - cam[:3]) @ Rot.from_rotvec(cam[3:6]).as_matrix(); return np.c_[640 + cam[7] * 30 + cam[6] * 1e3 * q[:, 0] / -q[:, 2], 360 + cam[8] * 30 - cam[6] * 1e3 * q[:, 1] / -q[:, 2]]
P0 = np.array([PTS[k][0] for k in kn]); S0 = np.array([PTS[k][1] for k in kn]); Q0 = np.array([PTS[k][2] for k in kn]); P1 = np.array([PAR[k][0] for k in pn]); S1 = np.array([PAR[k][1] for k in pn]); QL = np.array([PAR[k][2] for k in pn]); QR = np.array([PAR[k][3] for k in pn])
def res(v):
    cam, d0, d1 = v[:9], v[9:9 + 3 * n].reshape(-1, 3), v[9 + 3 * n:].reshape(-1, 3); a, b = P0 + d0 * S0, P1 + d1 * S1
    return np.r_[(proj(cam, a) - Q0).ravel() / 1.5, (proj(cam, b) - QL).ravel() / 1.5, (proj(cam, b * [1, -1, 1]) - QR).ravel() / 1.5, d0.ravel(), d1.ravel(), cam[7:9] * (1 if SET[0] == "n" else 1e4), (cam[6] - 2.234) * 200 * (SET == "n1"), cam[1] * 50 * (SET == "n1")]
best = None
for az in {"tras": (35, 50, 65), "n1": (180,)}.get(SET, (115, 130, 145)):
    for dist, f in (((11.1, 2.234),) if SET == "n1" else ((7, 1.8), (12, 3.0))):
        a = np.radians(az); d = np.array([np.cos(a), -np.sin(a), .12]); c = np.array([2.6, 0, .7]) + d * dist; z = d / np.linalg.norm(d); x = np.cross([0, 0, 1], z); x /= np.linalg.norm(x); R = np.c_[x, np.cross(z, x), z]
        r = least_squares(res, np.r_[c, Rot.from_matrix(R).as_rotvec(), f, 0, 0, np.zeros(3 * (n + len(pn)))], loss="soft_l1", x_scale="jac", max_nfev=300)
        if best is None or r.cost < best.cost: best = r
v = best.x; cam = v[:9]; d0 = v[9:9 + 3 * n].reshape(-1, 3); d1 = v[9 + 3 * n:].reshape(-1, 3)
print("custo", round(best.cost, 2), "camera", cam[:3].round(3), "f px", round(cam[6] * 1e3))
for k, p, e, q in zip(kn, P0, d0, proj(cam, P0) - Q0): print(f"{k:12s} erro sem ajuste {q.round(1)} px  ajuste {(e * S0[kn.index(k)] * 1000).round(0)} mm")
for k, p, e in zip(pn, P1, d1): print(f"{k:12s} medido {(p + e * S1[pn.index(k)]).round(3)}")
json.dump({"loc": cam[:3].tolist(), "rot": Rot.from_rotvec(cam[3:6]).as_matrix().tolist(), "lens": cam[6] * 1e3 * 36 / 1280, "cx": cam[7] * 30, "cy": cam[8] * 30}, open(OUT / f"cam_{SET}.json", "w"))
