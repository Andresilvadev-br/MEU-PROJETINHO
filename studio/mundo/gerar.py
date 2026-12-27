"""World Studio: gera o mundo inteiro a partir de regiao.json.
Uso: python -m mundo.gerar [texturas] [mundo] [validar] [mapa]   (dentro de studio/)"""
import hashlib, sys, time
from collections import Counter
from PIL import Image
from .margem import *
from . import pecas as PC
from . import texturas as TX

ARV = ("coqueiro", "mangueira", "oiti", "ipe", "flamboyant", "mata", "mata2")


def pinta(T):
    for P, v in T.pol0:                                                  # miolo das quadras: quintal de terra e mato
        g = np.zeros((1, 1)); poligono(T.quadra, P[:, 0], P[:, 1], 1, float(PASSO), 0.0)
    for P, v in T.pol: poligono(T.piso, P[:, 0], P[:, 1], v, 1.0, .5)
    for P, v in T.pol2: poligono(T.piso, P[:, 0], P[:, 1], v, 1.0, .5)
    # o terreno desenhado afunda sob o que é pavimentado, para não furar a pista
    from scipy.ndimage import minimum_filter
    pav = (T.piso > 0) & (T.piso != 6); k = minimum_filter(pav, 3)[::PASSO, ::PASSO]; k2 = minimum_filter(pav, 5)[::PASSO, ::PASSO]; a = np.zeros((NH, NH), np.uint8); a[:-1, :-1] = k * 7 + k2 * 11; T.afunda = np.maximum(T.afunda, a)


def cor_macro(T, S):
    """Cor da região a 4 m por ponto, vista de longe e no mapa."""
    p = 2; c = T.cob[::p, ::p][:-1, :-1].astype(np.float32) / 255; base = np.ones((*c.shape[:2], 3), np.float32) * [.24, .31, .11]; g = np.arange(c.shape[0], dtype=np.float32) * 4; x, y = np.meshgrid(g, g); base *= (.82 + .5 * fbm(x, y, 130, 3, 5) * .5 + .1)[..., None]
    for i, q in enumerate(((.50, .30, .18), (.84, .76, .60), (.42, .39, .35), (.38, .47, .16))): base = base * (1 - c[..., i:i + 1]) + np.array(q, np.float32) * c[..., i:i + 1]
    pi = T.piso[::4, ::4]; tab = np.array([[0, 0, 0], [.22, .22, .23], [.25, .25, .25], [.40, .39, .37], [.52, .32, .2], [.62, .60, .56], [.8, .7, .5], [.6, .59, .56], [.1, .2, .3], [.3, .3, .3]], np.float32); m = pi > 0; base[m] = tab[pi[m]]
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


def grava_mundo(T, S, dados):
    d = SAIDA / "setores"; d.mkdir(parents=True, exist_ok=True); [f.unlink() for f in d.glob("*.set")]; maior = Counter(); verts = {}
    for sy in range(NSET):
        for sx in range(NSET):
            s = (sx, sy); ox, oy = sx * LADO, sy * LADO; a, b = sy * 128, sx * 128; q = (slice(a, a + NP), slice(b, b + NP)); h = T.H[q]; h0 = float(h.min()); esc = max(float(h.max()) - h0, .01) / 65535; B = {"h": np.round((h - h0) / esc).astype("<u2"), "af": T.afunda[q], "cob": T.cob[q], "piso": T.piso[oy:oy + LADO, ox:ox + LADO]}; cab = {"h0": round(h0, 5), "he": esc, "m": {}, "i": {}}
            if (T.D[q] > -500).any(): B["d"] = np.round(T.D[q], 3).astype("<f4")
            for gp in ("cidade", "via", "fios", "agua"):
                if (s, gp) in S.m:
                    nv, ni, pt = bloco_malha(S.m[(s, gp)], ox, oy); cab["m"][gp] = [nv, ni]; maior[gp] += ni // 3; verts[(gp, s)] = ni // 3
                    for n, p in zip(("p", "n", "u", "v", "c", "i"), pt): B[f"{gp}.{n}"] = p
            L = {}
            for (e, t), l in S.inst.items():
                if e == s: L[t] = l
            for t, l in sorted(L.items()):
                for q_, l_ in quadrantes(l, ox, oy) if t in ARV or t in ("cana", "capim", "arbusto") else [(4, l)]: cab["i"][f"{t}@{q_}"] = len(l_); B[f"i.{t}@{q_}"] = matrizes(l_, ox, oy)
            if s in S.obst: k = np.array(S.obst[s], "f8"); k[:, 0] -= ox; k[:, 1] -= oy; B["ob"] = k.astype("<f4")
            if s in S.luz: k = np.array(S.luz[s], "f8"); B["luz"] = np.stack([k[:, 0] - ox, k[:, 2], -(k[:, 1] - oy), k[:, 3]], 1).astype("<f4")
            lb = [l for l in dados["lombadas"] if S.de(l[0], l[1]) == s]
            if lb: k = np.array(lb, "f8"); k[:, 0] -= ox; k[:, 1] -= oy; B["lomb"] = k.astype("<f4")
            grava(d / f"p_{sx}_{sy}.set", cab, B)
            B, cab = {}, {"m": {}, "i": {}}
            if (s, "longe") in S.m:
                nv, ni, pt = bloco_malha(S.m[(s, "longe")], ox, oy); cab["m"]["longe"] = [nv, ni]
                for n, p in zip(("p", "n", "u", "v", "c", "i"), pt): B[f"longe.{n}"] = p
            for t in ARV:
                if t in L: cab["i"][t + "@4"] = len(L[t]); B[f"i.{t}@4"] = matrizes(L[t], ox, oy)
            if B: grava(d / f"l_{sx}_{sy}.set", cab, B)
    return maior, verts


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
    vias = rodovias(T, S, dados); diz("rodovias", [f'{v["r"]["id"]} {v["L"][-1] / 1000:.1f} km' for v in vias]); lotes = plataformas(T, vias)
    for c in REGIAO["cidades"]: cidade(T, S, dados, c); diz(c["nome"], dados["construcoes"], "construções")
    pinta(T); margens(T, S, dados, vias, lotes)
    for P, v in T.pol2[-len(lotes) * 3:]: poligono(T.piso, P[:, 0], P[:, 1], v, 1.0, .5)
    diz("piso"); n = paisagem(T, S, vias); rio(T, S); diz("paisagem", n, "touceiras de cana"); pe = grava_pecas(); diz("peças", pe)
    m, v = grava_mundo(T, S, dados); diz("setores", dict(m)); mc = cor_macro(T, S); Image.fromarray(mc[::-1]).save(SAIDA / "texturas" / "regiao.png")
    H = T.H[::8, ::8]; grava(SAIDA / "macro.set", {"n": len(H), "passo": 16.0}, {"h": H.astype("<f4")})
    for v_ in vias: dados["vias"].append(dict(n=v_["r"]["nome"], t=v_["r"]["tipo"], p=[[round(float(a), 1) for a in q] for q in v_["p"][::5]] + [[round(float(a), 1) for a in v_["p"][-1]]]))
    dados["vias"] = dobra(circula(dados["vias"], T.aneis), T.piso)
    j = {k: REGIAO[k] for k in ("nome", "cidades_futuras")}; j.update(setores=NSET, lado=LADO, vias=dados["vias"], lugares=dados["lugares"], cidades=[dict(nome=c["nome"], centro=c["centro"], raio=c["raio"]) for c in REGIAO["cidades"]], rio=[[round(float(a), 1) for a in q] for q in T.rp[::4]])
    (SAIDA / "regiao.json").write_text(json.dumps(j, ensure_ascii=False, separators=(",", ":"), sort_keys=True), encoding="utf8"); tam = sum(f.stat().st_size for f in (SAIDA / "setores").glob("*")); diz("gravado", f"{tam / 1e6:.0f} MB", "sem lugar:", dados["sem_lugar"], "lugares:", [l["id"] for l in dados["lugares"]])
    km = sum(np.linalg.norm(np.diff(np.array(v["p"]), axis=0), axis=1).sum() for v in dados["vias"]) / 1000; diz(f"malha {km:.1f} km; triângulos por setor, os cinco mais cheios:", sorted(v.items(), key=lambda q: -q[1])[:5])
    return T, S, dados


def luzes():
    """Todos os postes da região num arquivo só, e o mapa do que eles clareiam no chão: a cidade fica acesa inteira, sem depender da distância do carro."""
    from .validar import le
    P = []
    for f in sorted((SAIDA / "setores").glob("p_*.set")):
        x, y = (int(k) for k in f.stem.split("_")[1:]); b = le(f)[1]
        if "luz" in b: a = np.frombuffer(b["luz"], "<f4").reshape(-1, 4); P.append(np.stack([a[:, 0] + x * LADO, a[:, 2] - y * LADO, a[:, 1], a[:, 3]], 1))      # leste, -norte, altura, tipo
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
