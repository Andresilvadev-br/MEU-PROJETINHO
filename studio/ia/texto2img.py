"""Projetinho Studio: texto -> imagem de entrada, na própria placa, com o HunyuanDiT que acompanha o Hunyuan3D-2GP.
Assim a peça nasce de uma imagem nossa, sem depender de foto de terceiros. Texto em inglês ou chinês funciona melhor.
texto2img.py saida.png "descrição" [--semente 1] (vários textos: "um||outro") [--quantas 1] [--passos 25] [--lado 1024]      várias: saida_1.png, saida_2.png..."""
import argparse, gc, json, os, pathlib, sys, time
R = pathlib.Path(__file__).resolve().parents[2]; M = R / ".tools/ia/modelos/Tencent-Hunyuan/HunyuanDiT-v1.1-Diffusers-Distilled"
os.environ.update(HF_HUB_OFFLINE="1", TRANSFORMERS_OFFLINE="1", HF_HUB_DISABLE_TELEMETRY="1", DO_NOT_TRACK="1"); sys.stdout.reconfigure(encoding="utf8", line_buffering=True); real = sys.stdout; sys.stdout = sys.stderr; T0 = time.time()
def ev(etapa, pct, **k): print(json.dumps(dict(etapa=etapa, pct=round(pct, 3), s=round(time.time() - T0, 1), **k), ensure_ascii=False), file=real, flush=True)
EXTRA = ", single object, centered, full object in frame, three-quarter view, plain white background, studio product photo, sharp, highly detailed"
NEG = "text, watermark, logo, cropped, out of frame, blurry, low quality, multiple objects, people, hands, shadow, dark background"

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("saida"); ap.add_argument("texto"); ap.add_argument("--semente", type=int, default=1); ap.add_argument("--quantas", type=int, default=1); ap.add_argument("--passos", type=int, default=25); ap.add_argument("--lado", type=int, default=1024); ap.add_argument("--puro", action="store_true"); a = ap.parse_args()
    ev("lendo o texto", 0)
    import torch
    from diffusers import HunyuanDiTPipeline as P
    if not M.exists(): raise SystemExit("Modelo de imagem não instalado: rode studio/ia/instalar.py texto")
    kw = dict(torch_dtype=torch.float16, local_files_only=True); cuda = torch.device("cuda")
    with torch.inference_mode():
        # 1: só os leitores de texto na placa; 2: só o gerador. Juntos não cabem em 6 GB
        p = P.from_pretrained(M, transformer=None, vae=None, safety_checker=None, feature_extractor=None, requires_safety_checker=False, **kw); textos = a.texto.split("||"); E = [{} for _ in textos]
        for i, enc in enumerate((p.text_encoder, p.text_encoder_2)):
            enc.to(cuda); s = "" if i == 0 else "_2"
            for e, tx in zip(E, textos):
              r = p.encode_prompt(prompt=tx + ("" if a.puro else EXTRA), device=cuda, dtype=torch.float16, num_images_per_prompt=1, do_classifier_free_guidance=True, negative_prompt=NEG, max_sequence_length=77 if i == 0 else 256, text_encoder_index=i)
              e.update({"prompt_embeds" + s: r[0], "negative_prompt_embeds" + s: r[1], "prompt_attention_mask" + s: r[2], "negative_prompt_attention_mask" + s: r[3]})
            enc.to("cpu"); torch.cuda.empty_cache()
        del p, enc; gc.collect(); ev("carregando o gerador", .15); p = P.from_pretrained(M, text_encoder=None, text_encoder_2=None, tokenizer=None, tokenizer_2=None, safety_checker=None, feature_extractor=None, requires_safety_checker=False, **kw).to(cuda); p.vae.enable_tiling(); p.set_progress_bar_config(disable=True); feitos = []
        N = a.quantas * len(textos)
        for q in range(N):
            tx, e = textos[q // a.quantas], E[q // a.quantas]
            def passo(pipe, i, t, k):
                ev("desenhando", .25 + .7 * (q + (i + 1) / a.passos) / N, passo=i + 1, de=a.passos)
                return k
            im = p(**e, num_inference_steps=a.passos, width=a.lado, height=a.lado, guidance_scale=6.0, generator=torch.Generator("cuda").manual_seed(a.semente + q % a.quantas), callback_on_step_end=passo).images[0]
            f = pathlib.Path(a.saida); f = f if N == 1 else f.with_name(f"{f.stem}_{q + 1}{f.suffix}"); f.parent.mkdir(parents=True, exist_ok=True); im.save(f); feitos.append(str(f))
            f.with_suffix(".json").write_text(json.dumps(dict(schema="projetinho.ia/1", modelo=M.name, texto=tx, semente=a.semente + q % a.quantas, passos=a.passos, licenca="Tencent Hunyuan Community License: fora da União Europeia, do Reino Unido e da Coreia do Sul"), ensure_ascii=False, indent=1), encoding="utf8")
    ev("pronto", 1, arquivos=feitos, vram_pico_mb=torch.cuda.max_memory_allocated() >> 20)
if __name__ == "__main__":
    try: main()
    except SystemExit as e:
        if e.code: ev("erro", 1, erro=str(e.code)); sys.exit(1)
    except BaseException as e:
        import traceback; traceback.print_exc(); ev("erro", 1, erro=f"{type(e).__name__}: {e}"[:300]); sys.exit(1)
