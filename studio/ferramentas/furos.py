"""Procura buracos na cabine: do olho do motorista olha para todos os lados e acusa a direção em que não há nem vidro nem peça virada para dentro.
furos.py <id> [imagem.png]      sai com erro se achar um buraco maior que LIMITE"""
import struct
from comum import *
V = R / "game/vehicles"; N = 512                       # pontos por lado de cada face do cubo: perto de 0,18 grau
LIMITE = .06                                            # graus quadrados: o tamanho de um risco que já aparece dirigindo
DOIS = ("black", "gloss_black", "clad", "roof_paint", "paint")          # o jogo desenha estes dos dois lados (material_lib.gd e paint.gdshader)
FORA = ("opt_", "colisor")                              # peça que o jogador pode não ter não serve para tapar buraco
TIPO = {5126: "<f4", 5125: "<u4", 5123: "<u2", 5121: "u1"}
FACES = [("frente", (-1, 0, 0), (0, 0, -1), (0, 1, 0)), ("trás", (1, 0, 0), (0, 0, 1), (0, 1, 0)), ("esquerda", (0, 0, 1), (-1, 0, 0), (0, 1, 0)), ("direita", (0, 0, -1), (1, 0, 0), (0, 1, 0)), ("cima", (0, 1, 0), (0, 0, -1), (1, 0, 0)), ("baixo", (0, -1, 0), (0, 0, -1), (-1, 0, 0))]
def matriz(n):
    if "matrix" in n: return np.array(n["matrix"], float).reshape(4, 4).T
    x, y, z, w = n.get("rotation", (0, 0, 0, 1)); M = np.eye(4); M[:3, :3] = np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]]) * n.get("scale", (1, 1, 1)); M[:3, 3] = n.get("translation", (0, 0, 0)); return M
def triangulos(p):
    """Todos os triângulos do pacote na posição de fábrica: vidro conta dos dois lados, o resto só de frente, como no jogo."""
    b = open(p, "rb").read(); n = struct.unpack("<I", b[12:16])[0]; j = json.loads(b[20:20 + n]); d = memoryview(b)[28 + n:]
    def le(i):
        a = j["accessors"][i]; w = j["bufferViews"][a["bufferView"]]; o = w.get("byteOffset", 0) + a.get("byteOffset", 0); k = dict(SCALAR=1, VEC3=3)[a["type"]]; return np.frombuffer(d, TIPO[a["componentType"]], a["count"] * k, o).reshape(-1, k) if "byteStride" not in w or w["byteStride"] == k * np.dtype(TIPO[a["componentType"]]).itemsize else np.ndarray((a["count"], k), TIPO[a["componentType"]], d, o, (w["byteStride"], np.dtype(TIPO[a["componentType"]]).itemsize))
    so, vi = [], []
    def anda(i, M):
        q = j["nodes"][i]; nm = q.get("name", ""); M = M if nm == "root" else M @ matriz(q)           # a ficha do carro mede a partir da raiz
        if "mesh" in q and not nm.startswith(FORA) and "-convcol" not in nm and "_lod" not in nm:
            for s in j["meshes"][q["mesh"]]["primitives"]:
                v = le(s["attributes"]["POSITION"]) @ M[:3, :3].T + M[:3, 3]; t = v[le(s["indices"]).reshape(-1, 3)]; mt = j["materials"][s["material"]]["name"]; (vi if mt.startswith("glass") else so).append(np.concatenate([t, t[:, ::-1]]) if mt in DOIS else t)
        for c in q.get("children", []): anda(c, M)
    for i in j["scenes"][j.get("scene", 0)]["nodes"]: anda(i, np.eye(4))
    return np.concatenate(so), np.concatenate(vi)
def pinta(T, f):
    """Marca os pontos da face do cubo cobertos por pelo menos um triângulo."""
    _, z, x, y = f; P = np.stack([T @ np.array(x, float), T @ np.array(y, float), T @ np.array(z, float)], -1); e = 1e-3; tela = np.zeros((N, N), bool)
    perto = P[..., 2] > e; k = perto.sum(1); D = [P[k == 3]]
    for i in range(3):                                  # corta no plano da câmera o que passa por ela
        a, b, c = P[:, i], P[:, (i + 1) % 3], P[:, (i + 2) % 3]; corta = lambda u, v: u + (v - u) * ((e - u[:, 2]) / (v[:, 2] - u[:, 2]))[:, None]
        s = (k == 1) & perto[:, i]; D.append(np.stack([a[s], corta(a[s], b[s]), corta(a[s], c[s])], 1)); s = (k == 2) & ~perto[:, i]; ab, ac = corta(a[s], b[s]), corta(a[s], c[s]); D += [np.stack([ab, b[s], c[s]], 1), np.stack([ab, c[s], ac], 1)]
    P = np.concatenate(D); q = (P[..., :2] / P[..., 2:] * .5 + .5) * N - .5; lo = np.ceil(np.maximum(q.min(1), 0)).astype(int); hi = np.floor(np.minimum(q.max(1), N - 1)).astype(int); on = (hi >= lo).all(1); q, lo, hi = q[on], lo[on], hi[on]; t = (hi - lo + 1).max(1); g = 1
    while g < 2 * N:
        s = (t <= g) & (t > g // 2)
        for i in range(0, s.sum(), max(1, 4_000_000 // (g * g))):
            w = np.nonzero(s)[0][i:i + max(1, 4_000_000 // (g * g))]; u = np.arange(g); X, Y = lo[w, 0, None, None] + u[None, None, :], lo[w, 1, None, None] + u[None, :, None]; d = np.broadcast_to((X <= hi[w, 0, None, None]) & (Y <= hi[w, 1, None, None]), (len(w), g, g)).copy(); Q = q[w]; L = []
            for a in range(3): A, B = Q[:, a, :, None, None], Q[:, (a + 1) % 3, :, None, None]; L.append((B[:, 0] - A[:, 0]) * (Y - A[:, 1]) - (B[:, 1] - A[:, 1]) * (X - A[:, 0]))
            d &= ((L[0] >= 0) & (L[1] >= 0) & (L[2] >= 0)) | ((L[0] <= 0) & (L[1] <= 0) & (L[2] <= 0)); i_, y_, x_ = np.nonzero(d); tela[lo[w][i_, 1] + y_, lo[w][i_, 0] + x_] = True
        g *= 2
    return tela
def furos(cid, imagem=None):
    from scipy import ndimage as nd
    olho = np.array(json.load(open(V / cid / "animations.json", encoding="utf8"))["eye"], float); so, vi = triangulos(V / cid / "model.glb"); so, vi = so - olho, vi - olho; n = np.cross(so[:, 1] - so[:, 0], so[:, 2] - so[:, 0]); so = so[np.einsum("ij,ij->i", n, so[:, 0]) < 0]; R_, I = [], []
    for f in FACES:
        a, b = pinta(so, f), pinta(vi, f); h = ~(a | b); r, k = nd.label(h, np.ones((3, 3))); u = (np.arange(N) + .5) / N * 2 - 1; X, Y = np.meshgrid(u, u); area = (2 / N) ** 2 / (1 + X * X + Y * Y) ** 1.5 * (180 / np.pi) ** 2
        I.append(np.stack([a * 90 + b * 60 + h * 255, a * 90 + b * 90, a * 90 + b * 130], -1)[::-1].astype(np.uint8))
        for i in range(1, k + 1):
            m = r == i; s = area[m].sum()
            if s < LIMITE: continue
            d = np.array(f[1]) + X[m].mean() * np.array(f[2]) + Y[m].mean() * np.array(f[3]); R_.append((s, f[0], np.degrees(np.arctan2(-d[2], -d[0])), np.degrees(np.arctan2(d[1], np.hypot(d[0], d[2])))))
    if imagem: from PIL import Image; Image.fromarray(np.concatenate([np.concatenate(I[:3], 1), np.concatenate(I[3:], 1)])).save(imagem)
    return sorted(R_, reverse=True)
def main():
    r = furos(*sys.argv[1:3]); [print(f"buraco de {s:.2f} graus², {l}: {abs(a):.0f}° para a {'direita' if a > 0 else 'esquerda'}, {e:+.0f}° de altura") for s, l, a, e in r[:25]]; ev("erro" if r else "pronto", 1, **({"erro": f"{len(r)} buracos, {sum(q[0] for q in r):.1f} graus² no total"} if r else {"buracos": 0})); sys.exit(1 if r else 0)
if __name__ == "__main__": roda(main)
