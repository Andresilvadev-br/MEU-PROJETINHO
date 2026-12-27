"""Projetinho Studio: imagem -> malha 3D, na própria placa de vídeo, com Hunyuan3D-2GP.
Roda no ambiente .tools/venv-ai, sem internet. Escreve uma linha JSON por evento, para a fila do Studio acompanhar.

gerar3d.py saida.glb frente.png [esquerda=.. tras=.. direita=..] [--modelo mini|mv] [--passos 8] [--detalhe 256] [--faces 60000] [--semente 7]"""
import argparse, hashlib, json, os, pathlib, sys, time
R = pathlib.Path(__file__).resolve().parents[2]; IA = R / ".tools/ia"
os.environ.update(HY3DGEN_MODELS=str(IA / "modelos"), HF_HUB_OFFLINE="1", TRANSFORMERS_OFFLINE="1", HF_HUB_DISABLE_TELEMETRY="1", DO_NOT_TRACK="1")
sys.path.insert(0, str(IA / "Hunyuan3D-2GP")); sys.stdout.reconfigure(encoding="utf8", line_buffering=True)
real = sys.stdout; sys.stdout = sys.stderr                      # as bibliotecas falam demais: só os eventos vão para a saída
T0 = time.time()
def ev(etapa, pct, **k): print(json.dumps(dict(etapa=etapa, pct=round(pct, 3), s=round(time.time() - T0, 1), **k), ensure_ascii=False), file=real, flush=True)

MODELOS = {"mini": ("tencent/Hunyuan3D-2mini", "hunyuan3d-dit-v2-mini-turbo"), "mv": ("tencent/Hunyuan3D-2mv", "hunyuan3d-dit-v2-mv-turbo")}
LICENCA = "Tencent Hunyuan 3D 2.0 Community License: uso e distribuição dos resultados proibidos na União Europeia, no Reino Unido e na Coreia do Sul"

def abre(p):
    """Imagem com fundo transparente. Sem transparência, recorta o fundo liso pela cor dos cantos."""
    import numpy as np
    from PIL import Image
    im = Image.open(p).convert("RGBA"); a = np.asarray(im).copy()
    if a[..., 3].min() > 250:
        from scipy import ndimage as nd
        c = np.median(np.r_[a[:8, :8, :3].reshape(-1, 3), a[:8, -8:, :3].reshape(-1, 3), a[-8:, :8, :3].reshape(-1, 3), a[-8:, -8:, :3].reshape(-1, 3)], 0)
        bg = np.abs(a[..., :3].astype(int) - c).max(-1) < 22; lb, _ = nd.label(bg); borda = set(np.unique(np.r_[lb[0], lb[-1], lb[:, 0], lb[:, -1]])) - {0}
        m = ~np.isin(lb, list(borda)); lb, n = nd.label(nd.binary_opening(m, iterations=2))
        if n: m = nd.binary_dilation(lb == 1 + np.argmax(nd.sum(m, lb, range(1, n + 1))), iterations=2) & m
        if not .02 < m.mean() < .97: raise SystemExit(f"Não consegui separar o fundo de {p}: use fundo liso ou PNG transparente.")
        a[..., 3] = (nd.gaussian_filter(m.astype(float), .8) * 255).astype("uint8"); im = Image.fromarray(a)
    return im

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("saida"); ap.add_argument("imagens", nargs="+"); ap.add_argument("--modelo", default="mini", choices=MODELOS); ap.add_argument("--passos", type=int, default=8)
    ap.add_argument("--detalhe", type=int, default=256); ap.add_argument("--faces", type=int, default=60000); ap.add_argument("--semente", type=int, default=7); ap.add_argument("--perfil", type=int, default=4); a = ap.parse_args()
    ev("carregando", 0)
    import torch
    from mmgp import offload
    from hy3dgen.shapegen import Hunyuan3DDiTFlowMatchingPipeline as Pipe, FloaterRemover, DegenerateFaceRemover, FaceReducer
    if not torch.cuda.is_available(): raise SystemExit("Placa NVIDIA não encontrada.")
    nomes = {"frente": "front", "esquerda": "left", "tras": "back", "direita": "right"}; vistas = {}
    for q in a.imagens:
        k, _, p = q.partition("=") if q.split("=")[0] in nomes else ("frente", "", q); vistas[nomes[k]] = p
    im = {k: abre(p) for k, p in vistas.items()}; repo, sub = MODELOS[a.modelo]
    pipe = Pipe.from_pretrained(repo, subfolder=sub, use_safetensors=True, device="cpu"); ev("carregando", .10)
    pipe.enable_flashvdm(mc_algo="mc")                 # decodifica só perto da superfície: bem mais rápido
    Pipe._execution_device = property(lambda _: torch.device("cuda"))
    offload.profile({"model": pipe.model, "vae": pipe.vae, "conditioner": pipe.conditioner}, profile_no=a.perfil, verboseLevel=0, **({"budgets": {"*": 2200}} if a.perfil not in (1, 3) else {}))
    ev("carregando", .18, vram_livre_mb=torch.cuda.mem_get_info()[0] >> 20); t1 = time.time(); torch.cuda.reset_peak_memory_stats()
    def passo(i, t, o):
        ev("gerando a forma", .18 + .5 * (i + 1) / a.passos, passo=i + 1, de=a.passos)
    with torch.inference_mode():
        m = pipe(image=im if a.modelo == "mv" else im["front"], num_inference_steps=a.passos, guidance_scale=5.0, octree_resolution=a.detalhe, num_chunks=8000, generator=torch.manual_seed(a.semente), mc_algo="mc", enable_pbar=False, callback=passo, callback_steps=1, output_type="trimesh")[0]
    pico, res = torch.cuda.max_memory_allocated() >> 20, torch.cuda.max_memory_reserved() >> 20; ev("limpando a malha", .85, faces=len(m.faces), vram_pico_mb=pico)
    bruto = len(m.faces); m = DegenerateFaceRemover()(FloaterRemover()(m))
    if len(m.faces) > a.faces: m = FaceReducer()(m, max_facenum=a.faces)
    s = pathlib.Path(a.saida); s.parent.mkdir(parents=True, exist_ok=True); m.export(s)
    info = dict(schema="projetinho.ia/1", modelo=f"{repo}/{sub}", passos=a.passos, detalhe=a.detalhe, semente=a.semente, imagens={k: dict(arquivo=pathlib.Path(p).name, sha256=hashlib.sha256(open(p, "rb").read()).hexdigest()) for k, p in vistas.items()},
                faces_brutas=bruto, faces=len(m.faces), fechada=bool(m.is_watertight), vram_pico_mb=pico, vram_reservada_mb=res, segundos_geracao=round(time.time() - t1, 1), segundos_total=round(time.time() - T0, 1), licenca=LICENCA)
    s.with_suffix(".json").write_text(json.dumps(info, ensure_ascii=False, indent=1), encoding="utf8"); ev("pronto", 1, **{k: info[k] for k in ("faces", "fechada", "vram_pico_mb", "vram_reservada_mb", "segundos_geracao", "segundos_total")})

if __name__ == "__main__":
    try: main()
    except SystemExit as e:
        if e.code: ev("erro", 1, erro=str(e.code)); sys.exit(1)
    except BaseException as e:
        import traceback; traceback.print_exc(); ev("erro", 1, erro=f"{type(e).__name__}: {e}"[:300]); sys.exit(1)
