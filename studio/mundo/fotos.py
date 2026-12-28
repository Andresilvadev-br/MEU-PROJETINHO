"""Superfícies reais do Poly Haven (polyhaven.com, licença CC0: uso livre, inclusive em jogo vendido). Baixa uma vez, confere a soma e guarda fora do git."""
import hashlib, json, urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import numpy as np
from PIL import Image

PASTA = Path(__file__).resolve().parents[1] / "workspace" / "fotos_cc0"; LISTA = Path(__file__).parent / "fotos_cc0.json"
NOMES = ["asphalt_01", "asphalt_02", "leafy_grass", "withered_grass", "red_dirt_mud_01", "brown_mud_02", "aerial_beach_01", "rock_face_03", "rock_boulder_dry", "rocky_trail", "cobblestone_floor_08", "farm_soil", "white_plaster_02", "white_rough_plaster", "brick_wall_006", "clay_roof_tiles_02", "concrete_wall_008", "concrete_pavement_02", "rough_plaster_03", "brown_mud_leaves_01"]
MAPAS = {"cor": "Diffuse", "nor": "nor_gl", "asp": "Rough", "alt": "Displacement"}
_abre = lambda u: urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "game-texture-tool/1.0"}), timeout=60).read()


def cataloga():
    """Refaz a lista de endereços e somas. Só quando se troca de superfície."""
    def um(n): j = json.loads(_abre("https://api.polyhaven.com/files/" + n)); return n, {k: {c: j[m]["1k"]["jpg"][c] for c in ("url", "md5", "size")} for k, m in MAPAS.items()}
    with ThreadPoolExecutor(8) as p: LISTA.write_text(json.dumps(dict(p.map(um, NOMES)), indent=1), encoding="utf8")


def baixa():
    PASTA.mkdir(parents=True, exist_ok=True); falta = [(f"{n}_{k}.jpg", d) for n, m in json.loads(LISTA.read_text(encoding="utf8")).items() for k, d in m.items() if not (PASTA / f"{n}_{k}.jpg").exists()]
    def um(q):
        b = _abre(q[1]["url"])
        if not q[1]["url"].startswith("https://dl.polyhaven.org/") or hashlib.md5(b).hexdigest() != q[1]["md5"]: raise SystemExit(f"{q[0]}: o arquivo baixado não confere com o esperado")
        (PASTA / q[0]).write_bytes(b); return len(b)
    if falta:
        with ThreadPoolExecutor(8) as p: print(f"superfícies CC0: {len(falta)} arquivos, {sum(p.map(um, falta)) / 1e6:.0f} MB")


def foto(n, T, media=None, contraste=1.0, cinza=0.0):
    """Cor (0..1), relevo xy, aspereza e altura no tamanho T. 'media' troca a cor média sem mexer no detalhe: tira a luz do dia em que a foto foi feita."""
    a = lambda k, m: np.asarray(Image.open(PASTA / f"{n}_{k}.jpg").convert(m).resize((T, T), Image.LANCZOS), np.float32) / 255
    c = a("cor", "RGB"); v = a("nor", "RGB"); s = a("asp", "L"); h = a("alt", "L"); h = (h - h.min()) / max(float(np.ptp(h)), 1e-3); m = c.mean((0, 1)); l = c.mean(2, keepdims=True)
    if cinza: c = c * (1 - cinza) + l / l.mean() * m * cinza
    q = 1 + (c / np.maximum(m, .02) - 1) * contraste
    return np.clip(q * (np.array(media) if media is not None else m), 0, 1), v[..., :2], s, h


if __name__ == "__main__": cataloga(); baixa()
