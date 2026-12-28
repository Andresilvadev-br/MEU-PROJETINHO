"""World Studio: gera o mundo inteiro a partir de regiao.json.
Uso: python -m mundo.gerar [texturas] [mundo] [validar] [mapa]   (dentro de studio/)"""
import hashlib, os, sys, time
from multiprocessing import Pool
from collections import Counter
from PIL import Image
from .especial import *
from .campo import *
from .cobertura import mede
from . import pecas as PC
from . import texturas as TX

ARV = ("coqueiro", "mangueira", "oiti", "ipe", "flamboyant", "mata", "mata2", "algaroba", "mandacaru", "pinheiro", "juazeiro", "embauba", "pedra_g", "torre_energia")


def pinta(T):
    for P, v in T.pol0:                                                  # miolo das quadras: quintal de terra e mato
        g = np.zeros((1, 1)); poligono(T.quadra, P[:, 0], P[:, 1], 1, float(PASSO), 0.0)
    for P, v in T.pol: poligono(T.piso, P[:, 0], P[:, 1], v, 1.0, .5)
    for P, v in T.pol2: poligono(T.piso, P[:, 0], P[:, 1], v, 1.0, .5)
    # o terreno desenhado afunda sob o que é pavimentado, para não furar a pista
    from scipy.ndimage import minimum_filter
    pav = (T.piso > 0) & (T.piso != 6); solto = np.repeat(np.repeat(T.D[:-1, :-1] < -500, 2, 0), 2, 1); pav &= ~(np.isin(T.piso, (4, 10, 11)) & solto)          # trilha e beira de açude não têm pista por cima: o que se vê é o próprio terreno
    k = minimum_filter(pav, 3)[::PASSO, ::PASSO]; k2 = minimum_filter(pav, 5)[::PASSO, ::PASSO]; a = np.zeros((NH, NH), np.uint8); a[:-1, :-1] = k * 7 + k2 * 11; T.afunda = np.maximum(T.afunda, a)


def cor_macro(T, S):
    """Cor da região a 4 m por ponto, vista de longe e no mapa."""
    p = 2; c = T.cob[::p, ::p][:-1, :-1].astype(np.float32) / 255; base = np.ones((*c.shape[:2], 3), np.float32) * [.24, .31, .11]; g = np.arange(c.shape[0], dtype=np.float32) * 4; x, y = np.meshgrid(g, g); base *= (.82 + .5 * fbm(x, y, 130, 3, 5) * .5 + .1)[..., None]
    for i, q in enumerate(((.50, .30, .18), (.84, .76, .60), (.42, .39, .35), (.38, .47, .16))): base = base * (1 - c[..., i:i + 1]) + np.array(q, np.float32) * c[..., i:i + 1]
    pi = T.piso[::4, ::4]; tab = np.array([[0, 0, 0], [.22, .22, .23], [.25, .25, .25], [.40, .39, .37], [.52, .32, .2], [.62, .60, .56], [.8, .7, .5], [.6, .59, .56], [.1, .2, .3], [.3, .3, .3], [.30, .20, .13], [.47, .42, .36]], np.float32); m = pi > 0; base[m] = tab[pi[m]]
    for (s, gp), l in S.m.items():                                           # telhados
        if gp != "longe": continue
        for a in l:
            t = a[5].reshape(-1, 3); q = np.where(a[1][t[:, 0], 2] > .95)[0]
            for k in q[::2]:
                v = np.unique(np.r_[t[k], t[k + 1]] if k + 1 < len(t) else t[k]); P = a[0][v]; cc = a[4][v[0]] * ((.62, .32, .21) if abs(a[3][v[0], 0] - C["telha"]) < .1 else (.74, .73, .70)); x0, y0 = (P[:, :2].min(0) / 4).astype(int); x1, y1 = np.ceil(P[:, :2].max(0) / 4).astype(int); base[y0:max(y1, y0 + 1), x0:max(x1, x0 + 1)] = cc
    for (s, t), l in S.inst.items():
        if t in ARV:
            a = np.array([q[:2] for q in l]) / 4; i = np.clip(a.astype(int), 0, base.shape[0] - 1); base[i[:, 1], i[:, 0]] = base[i[:, 1], i[:, 0]] * .35 + np.array([.13, .20, .06]) * .65
    h = T.H[::p, ::p][:-1, :-1]; r = T.rio_d[::p, ::p][:-1, :-1]; base = np.where((h < 0)[..., None], np.array([.10, .30, .36]) + .25 * np.clip(1 + h / 6, 0, 1)[..., None], base); base = np.where((r < REGIAO["rio"]["largura"] / 2 + 2)[..., None], np.array([.20, .26, .20]), base)
    return np.clip(base * 255, 0, 255).astype(np.uint8)


def matrizes(l, ox, oy):
    """Instâncias no formato do MultiMesh da Godot: três linhas de quatro números."""
    k = np.array(l, "f8")[:, :5]; c, s, e, o = np.cos(k[:, 3]) * k[:, 4], np.sin(k[:, 3]) * k[:, 4], k[:, 4], np.zeros(len(k)); return np.stack([c, o, s, k[:, 0] - ox, o, e, o, k[:, 2], -s, o, c, -(k[:, 1] - oy)], 1).round(3).astype("<f4")


def quadrantes(l, ox, oy):
    q = {}
    for i in l: q.setdefault(int(i[0] - ox >= 128) + 2 * int(i[1] - oy >= 128), []).append(i)
    return sorted(q.items())


def grava_setor(tarefa):
    """Um setor em dois arquivos: o de perto, completo, e o de longe."""
    s, G, malhas, inst, obst, luz, lb = tarefa; sx, sy = s; d = SAIDA / "setores"; ox, oy = sx * LADO, sy * LADO; h = G["h"]; h0 = float(h.min()); esc = max(float(h.max()) - h0, .01) / 65535; B = {"h": np.round((h - h0) / esc).astype("<u2"), "af": G["af"], "cob": G["cob"], "piso": G["piso"]}; cab = {"h0": round(h0, 5), "he": esc, "m": {}, "i": {}}; conta = {}
    if (G["d"] > -500).any(): B["d"] = np.round(G["d"], 3).astype("<f4")
    for gp in ("cidade", "via", "tunel", "fios", "agua"):
        if gp in malhas:
            nv, ni, pt = bloco_malha(malhas[gp], ox, oy); cab["m"][gp] = [nv, ni]; conta[gp] = ni // 3
            for n, p in zip(("p", "n", "u", "v", "c", "i"), pt): B[f"{gp}.{n}"] = p
    for t, l in sorted(inst.items()):
        for q_, l_ in quadrantes(l, ox, oy) if t in ARV or t in ("cana", "capim", "arbusto") else [(4, l)]: cab["i"][f"{t}@{q_}"] = len(l_); B[f"i.{t}@{q_}"] = matrizes(l_, ox, oy)
    if obst: k = np.array(obst, "f8"); k[:, 0] -= ox; k[:, 1] -= oy; B["ob"] = k.astype("<f4")
    if luz: k = np.array(luz, "f8"); B["luz"] = np.stack([k[:, 0] - ox, k[:, 2], -(k[:, 1] - oy), k[:, 3]], 1).astype("<f4")
    if lb: k = np.array(lb, "f8"); k[:, 0] -= ox; k[:, 1] -= oy; B["lomb"] = k.astype("<f4")
    grava(d / f"p_{sx}_{sy}.set", cab, B); B, cab = {}, {"m": {}, "i": {}}
    if "longe" in malhas:
        nv, ni, pt = bloco_malha(malhas["longe"], ox, oy); cab["m"]["longe"] = [nv, ni]
        for n, p in zip(("p", "n", "u", "v", "c", "i"), pt): B[f"longe.{n}"] = p
    for t in ARV:
        if t in inst: cab["i"][t + "@4"] = len(inst[t]); B[f"i.{t}@4"] = matrizes(inst[t], ox, oy)
    if B: grava(d / f"l_{sx}_{sy}.set", cab, B)
    return s, conta


def grava_mundo(T, S, dados, turma):
    d = SAIDA / "setores"; d.mkdir(parents=True, exist_ok=True); [f.unlink() for f in d.glob("*.set")]; maior = Counter(); verts = {}; M, I, LB = {}, {}, {}
    for (s, g), l in S.m.items(): M.setdefault(s, {})[g] = l
    for (s, t), l in S.inst.items(): I.setdefault(s, {})[t] = l
    for l in dados["lombadas"]: LB.setdefault(S.de(l[0], l[1]), []).append(l)
    def tarefas():
        for sy in range(NSET):
            for sx in range(NSET): s = (sx, sy); q = (slice(sy * 128, sy * 128 + NP), slice(sx * 128, sx * 128 + NP)); yield s, {"h": T.H[q], "af": T.afunda[q], "cob": T.cob[q], "d": T.D[q], "piso": T.piso[sy * LADO:(sy + 1) * LADO, sx * LADO:(sx + 1) * LADO]}, M.get(s, {}), I.get(s, {}), S.obst.get(s), S.luz.get(s), LB.get(s)
    for s, conta in turma.imap_unordered(grava_setor, tarefas(), 4):
        for g, n in conta.items(): maior[g] += n; verts[(g, s)] = n
    return maior, verts


def compacta(lista):
    """Muitas malhas pequenas viram uma só em precisão simples: ocupa pouco e passa depressa de um processo para o outro."""
    n = np.cumsum([0] + [len(a[0]) for a in lista[:-1]]); c4 = max(a[4].shape[1] for a in lista)
    cor = [a[4] if a[4].shape[1] == c4 else np.concatenate([a[4], np.ones((len(a[4]), 1))], 1) for a in lista]
    return [np.concatenate([a[k] for a in lista]).astype("f4") for k in range(4)] + [np.concatenate(cor).astype("f4"), np.concatenate([a[5] + d for a, d in zip(lista, n)]).astype("i4")]


def _cidade(k, pasta):
    """Uma cidade inteira num processo só dela. Se nem a ficha, nem o código, nem o terreno dela mudaram, usa a que já está pronta em studio/workspace."""
    import pickle
    c = REGIAO["cidades"][k]; h = hashlib.sha256(json.dumps(c, sort_keys=True).encode()); r = c["raio"] * 1.5; x0, y0 = (max(int(v - r) // 2, 0) for v in c["centro"]); x1, y1 = (int(v + r) // 2 for v in c["centro"])
    for n in ("cidade", "construcoes", "vias", "camadas", "relevo", "base"): h.update((Path(__file__).parent / f"{n}.py").read_bytes())
    for n in ("H", "reserva"): h.update(np.load(f"{pasta}/{n}.npy", mmap_mode="r")[y0:y1, x0:x1].tobytes())
    f = RAIZ / "studio/workspace/cidades" / f'{c["id"]}_{h.hexdigest()[:16]}.pkl'
    if f.exists(): return pickle.loads(f.read_bytes())
    s = _ergue_cidade(k, pasta); f.parent.mkdir(parents=True, exist_ok=True); [v.unlink() for v in f.parent.glob(f'{c["id"]}_*.pkl')]; f.write_bytes(pickle.dumps(s, 5)); return s


def _ergue_cidade(k, pasta):
    """Lê o terreno pronto do disco e devolve o que a cidade acrescentou."""
    c = REGIAO["cidades"][k]; T = Terreno.__new__(Terreno); T.pol0, T.pol, T.pol2, T.aneis = [], [], [], []
    for n in ("H", "D", "rio_d", "reserva", "piso", "afunda"): setattr(T, n, np.load(f"{pasta}/{n}.npy", mmap_mode="c"))
    S = Setores(); D = {"vias": [], "lugares": [], "lombadas": [], "sem_lugar": []}; cidade(T, S, D, c); S.m = {k: [compacta(l)] for k, l in S.m.items()}; r = c["raio"] * 1.5; x0, y0 = (max(int(v - r) // 2 * 2, 0) for v in c["centro"]); x1, y1 = (min(int(v + r) // 2 * 2, TAM) for v in c["centro"])
    return c["nome"], (x0, x1, y0, y1), np.array(T.piso[y0:y1, x0:x1]), np.array(T.afunda[y0 // 2:y1 // 2, x0 // 2:x1 // 2]), T.pol0, T.pol, T.pol2, T.aneis, S, D, np.array(T.H[y0 // 2:y1 // 2, x0 // 2:x1 // 2])


def cidades(T, S, dados, turma, diz):
    import tempfile
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as pasta:
        for n in ("H", "D", "rio_d", "reserva", "piso", "afunda"): np.save(f"{pasta}/{n}.npy", getattr(T, n))
        T.__dict__.setdefault("aneis", []); H0 = T.H.copy()
        for nome, (x0, x1, y0, y1), piso, af, p0, p1, p2, an, s, D, H in [q.get() for q in [turma.apply_async(_cidade, (k, pasta)) for k in range(len(REGIAO["cidades"]))]]:
            a = T.piso[y0:y1, x0:x1]; a[:] = np.where(piso > 0, piso, a); a = T.afunda[y0 // 2:y1 // 2, x0 // 2:x1 // 2]; a[:] = np.maximum(a, af); a = T.H[y0 // 2:y1 // 2, x0 // 2:x1 // 2]; a[:] = np.where(H != H0[y0 // 2:y1 // 2, x0 // 2:x1 // 2], H, a); T.pol0 += p0; T.pol += p1; T.pol2 += p2; T.aneis += an; diz(nome, D.get("construcoes", 0), "construções")
            for de, para in ((s.m, S.m), (s.inst, S.inst), (s.obst, S.obst), (s.luz, S.luz)):
                for k, l in de.items(): para.setdefault(k, []).extend(l)
            for k in ("vias", "lugares", "lombadas", "sem_lugar"): dados[k] += D[k]
            dados["construcoes"] = dados.get("construcoes", 0) + D.get("construcoes", 0)


def grava_pecas():
    B, cab = {}, {}
    for nome, p in PC.pecas().items():
        cab[nome] = {"v": p.v, "m": []}
        for (lod, mat), m in sorted(p.mat.items()):
            nv, ni, pt = bloco_malha([m.arrays()], 0, 0); cab[nome]["m"].append([lod, mat, nv, ni])
            for n, a in zip(("p", "n", "u", "v", "c", "i"), pt): B[f"{nome}.{lod}.{mat}.{n}"] = a
    grava(SAIDA / "pecas.set", {"pecas": cab}, B); return {n: [q[3] // 3 for q in c["m"]] for n, c in cab.items()}


def circula(vias, aneis):
    """Rotatória no cadastro: as vias param no meio do anel e o anel vira uma via própria, de mão única no sentido anti-horário."""
    for x, y, R, ri in aneis:
        c = np.array([x, y]); m = (R + ri) / 2; angs = []; novas = []; nome = "Rotatória"
        for v in vias:
            P = np.array(v["p"], float); D = np.linalg.norm(P - c, axis=1)
            if v["t"] == "rotatoria" or D.min() > R + 1: novas.append(v); continue
            pedaco = []; partes = []
            def corte(a, b):                                  # ponto em que o trecho atravessa o meio do anel
                d = b - a; f = a - c; A, B, C = d @ d, 2 * f @ d, f @ f - m * m; r = np.sqrt(max(B * B - 4 * A * C, 0)); ts = [t for t in ((-B - r) / (2 * A), (-B + r) / (2 * A)) if -1e-6 <= t <= 1 + 1e-6]
                return a + d * ts[0] if ts else None
            for i in range(len(P)):
                if i and (D[i] < m) != (D[i - 1] < m):
                    q = corte(P[i - 1], P[i])
                    if q is not None: angs.append(np.arctan2(*(q - c)[::-1])); pedaco.append(q)
                    if D[i] < m: partes.append(pedaco); pedaco = []
                if D[i] >= m: pedaco.append(P[i])
            partes.append(pedaco)
            for q in partes:                                  # estrada que já parava na borda: leva a ponta até o anel
                if len(q) < 1: continue
                q = [np.array(z) for z in q]
                for k, viz in ((0, 1), (-1, -2)):
                    f = q[k] - c; e = np.linalg.norm(f)
                    if m + .5 < e < R + 1: z = c + f / e * m; angs.append(np.arctan2(*(z - c)[::-1])); q = [z] + q if k == 0 else q + [z]
                if len(q) > 1: novas.append(dict(v, p=[[round(float(a), 1) for a in z] for z in q]))
        t = sorted({round(float(a) % (2 * np.pi), 4) for a in angs} | {round(k * np.pi / 10, 4) for k in range(20)}); fixo = [round(float(a) % (2 * np.pi), 4) for a in angs]
        t = [a for a in t if a in fixo or all(abs((a - b + np.pi) % (2 * np.pi) - np.pi) > .12 for b in fixo)]
        anel = [[round(float(x + m * np.cos(a)), 1), round(float(y + m * np.sin(a)), 1)] for a in t]; vias = novas + [dict(n=nome, t="rotatoria", p=anel + anel[:1])]
    return vias


def dobra(vias, piso):
    """Onde só duas ruas se encontram em ângulo, o cadastro faz a mesma curva que o asfalto, e não um bico fora da pista."""
    pontas = {}
    for i, v in enumerate(vias):
        for k in (0, -1): pontas.setdefault(tuple(v["p"][k]), []).append((i, k))
    for q, l in sorted(pontas.items()):
        if len(l) != 2 or l[0][0] == l[1][0]: continue
        q = np.array(q); d = [np.array(vias[i]["p"][1 if k == 0 else -2]) - q for i, k in l]; e = [np.linalg.norm(x) for x in d]
        if min(e) < 16 or np.dot(d[0], d[1]) / (e[0] * e[1]) < -.9: continue
        u, w = d[0] / e[0], d[1] / e[1]; curva = lambda s, h: (lambda t: (q + u * s) * (1 - t) ** 2 + 2 * (q + (u + w) * h) * t * (1 - t) + (q + w * s) * t * t)
        def fora(s, h):                                     # quantos passos de quem anda na faixa caem fora do asfalto, nos dois sentidos
            P = np.array([q + u * (s + k) for k in (6, 4, 2)] + [curva(s, h)(t) for t in np.linspace(0, 1, 30)] + [q + w * (s + k) for k in (2, 4, 6)]); D = np.gradient(P, axis=0); D /= np.linalg.norm(D, axis=1)[:, None]; N = np.c_[-D[:, 1], D[:, 0]] * 1.9
            return sum(int(np.isin(piso[z[:, 1], z[:, 0]], (0, 5, 6, 8)).sum()) for z in ((P + N).astype(int), (P - N).astype(int)))
        s, h = min(((x, y) for x in np.arange(8.0, 27.0, 1.0) for y in (0., 1., 2., 3., -1.) if x < min(e) * .48 or x == 8.0), key=lambda x: (fora(*x), abs(x[1]), x[0])); a, b = q + u * s, q + w * s; bez = curva(s, h); m = bez(.5)
        for (i, k), ini, ts in ((l[0], a, (0, .17, .34)), (l[1], b, (1, .83, .66))):
            pts = [[round(float(c), 1) for c in bez(t)] for t in ts] + [[round(float(c), 1) for c in m]]; vias[i]["p"] = (pts[::-1] + vias[i]["p"][1:]) if k == 0 else (vias[i]["p"][:-1] + pts)
    return vias


def mundo():
    t0 = time.time(); diz = lambda *a: print(f"[{time.time() - t0:6.1f} s]", *a, flush=True)
    T = Terreno(); T.quadra = np.zeros((NH, NH), np.uint8); S = Setores(); dados = {"vias": [], "lugares": [], "lombadas": [], "sem_lugar": []}; diz("relevo")
    prepara(T); vias = rodovias(T, S, dados); diz("rodovias", [f'{v["r"]["id"]} {v["L"][-1] / 1000:.1f} km' for v in vias]); lotes = plataformas(T, vias); assenta(T, S); acudes(T, S, dados, vias); trilhas(T, S, dados, vias); eolicas(T, S, dados, vias); diz("campo", dados["km_trilha"], "km de trilha", len(dados["acudes"]), "açudes", len(dados["vistas"]), "vistas", len(dados["eolicas"]), "eólicas")
    turma = Pool(min(os.cpu_count() or 4, 14)); cidades(T, S, dados, turma, diz)
    autodromo(T, S, dados); orla(T, S, dados); pinta(T); pedagio(T, S, dados, vias); margens(T, S, dados, vias, lotes); assenta(T, S, desce=True)
    for P, v in T.pol2: poligono(T.piso, P[:, 0], P[:, 1], v, 1.0, .5)
    diz("piso"); n = paisagem(T, S, vias); cercas(T, S, vias); rio(T, S); energia(T, S, vias); pedras(T, S); diz("paisagem", n, "touceiras de cana"); pe = grava_pecas(); diz("peças", pe)
    m, v = grava_mundo(T, S, dados, turma)
    for volta in range(3):                                          # confere no que foi gravado: chão que ainda cobre a pista desce ali, só no desenho
        cobre = [q for q in mede(turma) if q[2] > .04]
        if not cobre: break
        for x, y, d in cobre:
            a, b = int(x // PASSO), int(y // PASSO); q = np.s_[max(b - 1, 0):b + 3, max(a - 1, 0):a + 3]; f = T.afunda[q]; T.afunda[q] = np.where(f < 255, np.clip(f.astype(int) + int(d * 100) + 8, 0, 250), f).astype(np.uint8)
        diz(f"{len(cobre)} pontos de barranco baixados"); m, v = grava_mundo(T, S, dados, turma)
    turma.close(); turma.join(); diz("setores", dict(m)); mc = cor_macro(T, S); Image.fromarray(mc[::-1]).save(SAIDA / "texturas" / "regiao.png")
    H = T.H[::8, ::8]; grava(SAIDA / "macro.set", {"n": len(H), "passo": 16.0}, {"h": H.astype("<f4")})
    for v_ in vias: dados["vias"].append(dict(n=v_["r"]["nome"], t=v_["r"]["tipo"], p=[[round(float(a), 1) for a in q] for q in v_["p"][::5]] + [[round(float(a), 1) for a in v_["p"][-1]]]))
    dados["vias"] = dobra(circula(dados["vias"], T.aneis), T.piso) + [dict(n=n_, t="trilha", p=[[round(float(a), 1) for a in q] for q in np.vstack([p[::3], p[-1:]])]) for n_, p in dados["trilhas"]]
    j = {k: REGIAO[k] for k in ("nome", "cidades_futuras")}; j.update({k: dados.get(k, []) for k in ("tuneis", "cancelas", "autodromo", "farol", "acudes", "vistas", "povoados", "eolicas")}); j.update(setores=NSET, lado=LADO, vias=dados["vias"], lugares=dados["lugares"], cidades=[dict(id=c["id"], perfil=c.get("perfil", "capital"), nome=c["nome"], centro=c["centro"], raio=c["raio"]) for c in REGIAO["cidades"]], rio=[[round(float(a), 1) for a in q] for q in T.rp[::4]])
    (SAIDA / "regiao.json").write_text(json.dumps(j, ensure_ascii=False, separators=(",", ":"), sort_keys=True), encoding="utf8"); tam = sum(f.stat().st_size for f in (SAIDA / "setores").glob("*")); diz("gravado", f"{tam / 1e6:.0f} MB", "sem lugar:", dados["sem_lugar"], "lugares:", [l["id"] for l in dados["lugares"]])
    km = sum(np.linalg.norm(np.diff(np.array(v["p"]), axis=0), axis=1).sum() for v in dados["vias"]) / 1000; diz(f"malha {km:.1f} km; triângulos por setor, os cinco mais cheios:", sorted(v.items(), key=lambda q: -q[1])[:5])
    return T, S, dados


def luzes():
    """Todos os postes da região num arquivo só, e o mapa do que eles clareiam no chão: a cidade fica acesa inteira, sem depender da distância do carro."""
    from .validar import le
    P = []
    for f in sorted((SAIDA / "setores").glob("p_*.set")):
        x, y = (int(k) for k in f.stem.split("_")[1:]); b = le(f)[1]
        if "luz" in b: a = np.frombuffer(b["luz"], "<f4").reshape(-1, 4); a = a[a[:, 3] < 2.5]; P.append(np.stack([a[:, 0] + x * LADO, a[:, 2] - y * LADO, a[:, 1], a[:, 3]], 1))      # leste, -norte, altura, tipo
    P = np.vstack(P); n = NSET * LADO // 4; luz = np.zeros((n, n)); alt = np.zeros((n, n)); peso = np.zeros((n, n)); h = 7.6; r = 11
    for x, zn, z, t in P:
        cx, cy = x / 4 - .5, -zn / 4 - .5; ix, iy = int(cx), int(cy); q = np.s_[max(iy - r, 0):iy + r + 1, max(ix - r, 0):ix + r + 1]; yy, xx = np.mgrid[q]; d2 = ((xx - cx) ** 2 + (yy - cy) ** 2) * 16; d = np.sqrt(d2)
        e = h ** 3 / (h * h + d2) ** 1.5 * np.clip((44 - d) / 14, 0, 1); luz[q] += e; w = e + 1e-6; alt[q] += w * z; peso[q] += w
    m = np.stack([np.round(np.sqrt(np.clip(luz / 2, 0, 1)) * 255), np.round(np.clip(alt / np.maximum(peso, 1e-9), 0, 510) / 2)], 2).astype(np.uint8)
    grava(SAIDA / "luzes.set", {"n": n, "postes": len(P)}, {"p": P.astype("<f4"), "mapa": m}); print("postes", len(P))


def marca():
    """Soma de tudo que foi gerado: duas gerações iguais dão a mesma marca."""
    h = hashlib.sha256()
    for f in sorted(SAIDA.rglob("*.set")) + [SAIDA / "regiao.json"]: h.update(f.name.encode()); h.update(f.read_bytes())
    return h.hexdigest()[:16]


if __name__ == "__main__":
    a = sys.argv[1:] or ["texturas", "mundo"]
    if "texturas" in a: TX.gera(); print("texturas prontas")
    if "mundo" in a: mundo()
    if "mundo" in a or "luzes" in a: luzes(); print("marca", marca())
    if "marca" in a: print("marca", marca())
