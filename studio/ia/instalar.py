"""Baixa e confere os modelos da IA 3D (fora do repositório). Retoma de onde parou.
instalar.py [mini] [mv] [texto] [--conferir]     sem nomes: só o essencial (mini)"""
import hashlib, os, pathlib, sys, time
os.environ.update(HF_HUB_DISABLE_TELEMETRY="1", HF_HUB_DISABLE_SYMLINKS_WARNING="1"); sys.stdout.reconfigure(encoding="utf8", line_buffering=True)
from huggingface_hub import HfApi, snapshot_download
BASE = pathlib.Path(__file__).resolve().parents[2] / ".tools/ia/modelos"; T = "tencent/Hunyuan3D-2"; D = "Tencent-Hunyuan/HunyuanDiT-v1.1-Diffusers-Distilled"; s = lambda d: [d + "/*.yaml", d + "/*.safetensors"]
GRUPOS = {"mini": [(T + "mini", s("hunyuan3d-dit-v2-mini-turbo") + s("hunyuan3d-vae-v2-mini-turbo"))], "mv": [(T + "mv", s("hunyuan3d-dit-v2-mv-turbo")), (T, s("hunyuan3d-vae-v2-0-turbo"))], "texto": [(D, ["*.json", "*.txt", "*.model", "*/*.safetensors"])]}

REV = {T + "mini": "f90a0f7df7d5e6f71109cf333f6a95a0ae3194a6", T + "mv": "3a761b539b29fe4ff64714813aa9560fd66f5de0", T: "9cd649ba6913f7a852e3286bad86bfa9a2d83dcf", D: "527cf2ecce7c04021975938f8b0e44e35d2b1ed9"}      # as mesmas versões em todas as máquinas

def arquivos(repo, pat):
    from fnmatch import fnmatch
    return [f for f in HfApi().model_info(repo, revision=REV[repo], files_metadata=True).siblings if any(fnmatch(f.rfilename, p) for p in pat + ["LICENSE*", "NOTICE*"])]
def confere(repo, pat, fundo):
    ruim = []
    for f in arquivos(repo, pat):
        p = BASE / repo / f.rfilename; ok = p.exists() and p.stat().st_size == f.size
        if ok and fundo and f.lfs:
            h = hashlib.sha256()
            with open(p, "rb") as q:
                while b := q.read(1 << 24): h.update(b)
            ok = h.hexdigest() == f.lfs.sha256
        if not ok: ruim.append(f.rfilename)
    return ruim
def main():
    a = sys.argv[1:]; so = "--conferir" in a; falta = 0
    for g in [q for q in a if q in GRUPOS] or ["mini"]:
        for repo, pat in GRUPOS[g]:
            for t in range(0 if so else 6):
                try: snapshot_download(repo, revision=REV[repo], local_dir=BASE / repo, allow_patterns=pat + ["LICENSE*", "NOTICE*"], max_workers=4); break
                except Exception as e: print(f"{repo}: conexão caiu ({type(e).__name__}), tentativa {t + 2}"); time.sleep(3)
            r = confere(repo, pat, True); falta += len(r); print("OK   " if not r else "FALTA", repo, ", ".join(r))
    sys.exit(1 if falta else 0)
if __name__ == "__main__": main()
