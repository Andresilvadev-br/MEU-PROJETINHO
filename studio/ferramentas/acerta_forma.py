"""Acerta câmeras, pontos e curvas-mestras de um corpo contra fotos de estudo, tudo junto.
acerta_forma.py <marcas.json> [voltas]
marcas.json (fica em workspace/dossie, fora do repositório):
  forma: módulo geometry/<forma>.py com T, arma() e raw();  fotos: {vista: {foto, tam:[w,h], cam:[x,y,z], alvo:[x,y,z], f, corte, S}}
  pontos: {nome: {p:[x,y,z], s:[sx,sy,sz], solto:0|1, vistas:{vista ou "vista/R" (gêmeo do outro lado): [u, v, incerteza em px]}}}
  pares: [[a, b, eixo, distância, sigma]] distâncias conhecidas entre pontos;  contornos: {vista: [[u, v], ...]};  fixas: curvas que não mexem
Escreve as câmeras em workspace/dossie/cam3_<carro>.json e as tabelas acertadas em workspace/forma_<carro>.txt."""
import sys, json, importlib, time, numpy as np
from foto3 import R, D
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation as Rot
Q = json.loads(open(sys.argv[1], encoding="utf8").read()); voltas = int(sys.argv[2]) if len(sys.argv) > 2 else 6; M = importlib.import_module(Q["forma"]); carro = Q["forma"].split("_")[0]
V = list(Q["fotos"]); K = len(V); N = list(Q["pontos"]); P0 = np.array([Q["pontos"][n]["p"] for n in N], float); SG = np.array([Q["pontos"][n]["s"] for n in N], float)
def olha(C, alvo): f = np.array(alvo, float) - C; f /= np.linalg.norm(f); r = np.cross([0, 0, 1], f); r /= np.linalg.norm(r); return np.array([r, np.cross(f, r), f])
C0 = np.array([Q["fotos"][v]["cam"] for v in V], float); R0 = [olha(C0[i], Q["fotos"][v]["alvo"]) for i, v in enumerate(V)]; f0 = np.array([Q["fotos"][v]["f"] for v in V], float); c0 = np.array([Q["fotos"][v]["tam"] for v in V], float) / 2
O = [(i, V.index(k.split("/")[0]), -1 if "/R" in k else 1, *q) for i, n in enumerate(N) for k, q in Q["pontos"][n]["vistas"].items()]; oi, ov, os_ = (np.array([o[j] for o in O]) for j in (0, 1, 2)); oq = np.array([o[3:5] for o in O], float); ow = np.array([o[5] for o in O], float)
def abre(v): c = v[:9 * K].reshape(K, 9); return C0 + c[:, :3] * Q.get("folga_cam", 1.), np.array([Rot.from_rotvec(c[j, 3:6]).as_matrix() @ R0[j] for j in range(K)]), f0 * np.exp(c[:, 6]), c0 + c[:, 7:9] * 30, P0 + v[9 * K:].reshape(-1, 3) * SG
def cam(v):
    C, Rm, f, c, p = abre(v); X = p[oi] * np.c_[np.ones(len(oi)), os_, np.ones(len(oi))]; q = np.einsum("nij,nj->ni", Rm[ov], X - C[ov]); uv = np.c_[c[ov, 0] + f[ov] * q[:, 0] / q[:, 2], c[ov, 1] - f[ov] * q[:, 1] / q[:, 2]]; k = v[:9 * K].reshape(K, 9)
    par = [(p[N.index(a), e] - p[N.index(b), e] - d) / s for a, b, e, d, s in Q.get("pares", [])]; sim = [k[i, 1] * 20 for i, w in enumerate(V) if abs(C0[i, 1]) < 1e-6]
    return np.r_[((uv - oq) / ow[:, None]).ravel(), v[9 * K:], k[:, 7:9].ravel(), k[:, 6] * .3, sim, par]
r = least_squares(cam, np.zeros(9 * K + P0.size), loss="soft_l1", x_scale="jac", max_nfev=400); a0 = r.x
def mostra(a):
    C, Rm, f, c, p = abre(a); e = cam(a)[:2 * len(oi)].reshape(-1, 2) * ow[:, None]
    for j, v in enumerate(V): print(f"{v:7s} f {f[j]:.0f} C {C[j].round(2).tolist()} centro {c[j].round(0).tolist()} erro médio {np.abs(e[ov == j]).mean():.2f} px, pior {np.abs(e[ov == j]).max():.1f}")
    for i, n in enumerate(N):
        ruim = [f"{V[ov[k]]}{'' if os_[k] > 0 else '/R'} {e[k].round(1).tolist()}" for k in np.where(oi == i)[0] if np.abs(e[k]).max() > 2.5 * max(1, ow[k])]; print(f"  {n:9s}{p[i].round(3).tolist()}", *ruim)
print("só câmeras: custo", round(r.cost, 1)); mostra(a0)
if voltas == 0: sys.exit()
uv = np.array([p for v in V for p in Q["contornos"].get(v, [])], float); vi = np.array([V.index(v) for v in V for _ in Q["contornos"].get(v, [])]); na = np.array([i for i, n in enumerate(N) if not Q["pontos"][n].get("solto")])
ref = {n: np.array(v, float) for n, v in M.T.items()}; tam = [(n, len(ref[n])) for n in ref if n not in Q.get("fixas", [])]; nS = sum(k for _, k in tam)
F = lambda p: M.raw(p[..., 0], np.abs(p[..., 1]), p[..., 2]); T0 = np.linspace(.5, Q.get("longe", 18.), 700); G = {}
def raios(a): C, Rm, f, c, p = abre(a); d = np.stack([(uv[:, 0] - c[vi, 0]) / f[vi], (c[vi, 1] - uv[:, 1]) / f[vi], np.ones(len(uv))], -1); d = np.einsum("nij,ni->nj", Rm[vi], d); return C[vi], d / np.linalg.norm(d, axis=1, keepdims=True), p
def minimo(a, cheio=False):
    o, d, p3 = raios(a)
    if G.get("fixo") is not None: P = o + d * G["fixo"][:, None]; return F(P), P, p3
    if cheio or "t" not in G: p = o[:, None] + d[:, None] * T0[None, :, None]; s = np.where((np.abs(p[..., 1]) < 1.15) & (p[..., 0] > -.4) & (p[..., 0] < M.L + .4), F(p), 9.); G["t"] = T0[s.argmin(1)]
    t = G["t"]
    for h, n in ((.8, 41), (.04, 9), (.010, 7), (.004, 5)): g = t[:, None] + np.linspace(-h, h, n); p = o[:, None] + d[:, None] * g[..., None]; s = F(p); k = s.argmin(1); t = g[np.arange(len(g)), k]
    G["ult"] = t; return s.min(1), o + d * t[:, None], p3
def poe(x):
    i = 0
    for n, k in tam:
        v = ref[n].copy(); d = x[i:i + k]; i += k
        if v.ndim == 2: v[:, 1] += d * .01
        else: v = v + d * np.maximum(np.abs(v) * .1, .01)
        M.T[n] = v
    M.arma()
def res(x):
    poe(x[:nS]); a = x[nS:]; s, _, p3 = minimo(a); o = [s / .005, F(p3[na]) / .008, x[:nS] * Q.get('peso', .25), cam(a) * 3, M.medidas() / .002 if hasattr(M, 'medidas') else []]; i = 0
    for n, k in tam:
        if ref[n].ndim == 2: q = ref[n][:, 0]; e = np.diff(x[i:i + k]) / np.maximum(np.diff(q) / np.diff(q).mean(), .4); o.append(np.diff(e) * Q.get('liso', 3.)); o.append(e * Q.get('liso', 3.) * .15)      # a correção sobre a curva inicial não pode ondular
        i += k
    return np.concatenate(o)
def jac(x, n=None):
    poe(x[:nS]); minimo(x[nS:]); G["fixo"] = G["ult"].copy(); r0 = res(x); n = n or len(x); J = np.empty((len(r0), n))
    for i in range(n): y = x.copy(); y[i] += PASSO[i]; J[:, i] = (res(y) - r0) / PASSO[i]
    G["fixo"] = None; return J
PASSO = np.r_[np.full(nS, 2e-3), np.tile([1e-3] * 3 + [1e-5] * 3 + [1e-4] + [1e-3] * 2, K), np.full(P0.size, 2e-3)]; x = np.r_[np.zeros(nS), a0]; t0 = time.time()
for volta in range(voltas):
    so = volta < voltas - 2; n = nS if so else len(x); cauda = x[n:].copy()      # primeiro só a forma, com as câmeras presas; as duas últimas voltas soltam tudo
    poe(x[:nS]); minimo(x[nS:], True); g = lambda z: res(np.r_[z, cauda])
    x = np.r_[least_squares(g, x[:n], jac=lambda z: jac(np.r_[z, cauda], n), loss="soft_l1", x_scale="jac", max_nfev=12).x, cauda]
    poe(x[:nS]); s, P, p3 = minimo(x[nS:], True); print(f"volta {volta}{' (só forma)' if so else ''}: contorno {np.abs(s).mean()*1e3:.1f} mm, pior {np.abs(s).max()*1e3:.0f}; pontos {np.abs(F(p3[na])).mean()*1e3:.1f} mm; {time.time()-t0:.0f} s", flush=True)
a = x[nS:]; mostra(a); C, Rm, f, c, p = abre(a); print("fora da superfície (mm):", {N[i]: round(float(F(p[i])) * 1e3) for i in na if abs(F(p[i])) > .012})
for i in np.argsort(-np.abs(s))[:16]: print(f"  {V[vi[i]]:7s}{uv[i].tolist()}  {s[i]*1e3:6.1f} mm em {P[i].round(2).tolist()}")
fmt = lambda v: "[" + ", ".join(f"({q:g}, {b:.4f})" for q, b in v) + "]" if np.ndim(v) == 2 else "[" + ", ".join(f"{q:.4f}" for q in v) + "]"
(R / f"workspace/forma_{carro}.txt").write_text("T = dict(\n" + ",\n".join(f"    {n}={fmt(v)}" for n, v in M.T.items()) + ")\n", encoding="utf8")
json.dump({v: dict(foto=Q["fotos"][v]["foto"], f=f[j], C=C[j].tolist(), R=Rm[j].tolist(), uc=c[j, 0], vc=c[j, 1], corte=Q["fotos"][v]["corte"], S=Q["fotos"][v]["S"]) for j, v in enumerate(V)}, open(D / f"cam3_{carro}.json", "w"))
