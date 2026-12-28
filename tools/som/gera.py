"""Gera o banco de som de um motor rodando a física dele na bancada, com todos os núcleos.
  .tools/venv-studio/Scripts/python -X utf8 tools/som/gera.py                  todos que mudaram
  ... gera.py w3_10t [--de-novo] [--conferir]
A ficha é game/audio/motores/<motor>.json; o resultado, <motor>.som. Só roda de novo se a ficha ou a física mudarem."""
import hashlib, json, os, re, subprocess, sys, tempfile, time; from pathlib import Path
R = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(Path(__file__).parent)); import numpy as np, pban, psom
M = R / "game/audio/motores"; EXE = R / "native/build/Release/bancada.exe"

def selo(d): h = hashlib.sha1(json.dumps(d, sort_keys=True).encode()); g = (R / "native/src/som/gas.h").read_bytes(); h.update(g if d.get("diesel") else re.sub(rb"/\*DIESEL\*/.*?/\*FIM\*/", b"", g)); h.update((R / "tools/som/psom.py").read_bytes()); return h.hexdigest()
def em_dia(p, s):
    if not p.exists(): return False
    b = p.read_bytes()[-24:]; return b[:4] == b"SELO" and b[4:].hex() == s
def compila():
    if EXE.exists() and EXE.stat().st_mtime > max(f.stat().st_mtime for f in (R / "native/src/som").glob("*") if f.name in ("gas.h", "bancada.cpp")): return
    subprocess.run(["cmake", "-S", str(R / "native"), "-B", str(R / "native/build")], check=True, stdout=subprocess.DEVNULL); subprocess.run(["cmake", "--build", str(R / "native/build"), "--config", "Release", "--target", "bancada"], check=True, stdout=subprocess.DEVNULL)
def variante(b, v):
    b = json.loads(json.dumps(b)); 
    for k, x in v.items(): b[k] = x
    return b
def roda(nome, b, dest, s):
    lo, hi = b["giro"]; n = b.get("pontos", 14); rp = np.geomspace(lo, hi, n); g = {k: v for k, v in b.items() if k not in ("giro", "pontos")}; g["rpm"] = [round(float(x), 1) for x in rp]
    with tempfile.TemporaryDirectory() as t:
        f = Path(t) / "f.txt"; o = Path(t) / "o.pban"; f.write_text("\n".join(k + " " + " ".join(map(str, v if isinstance(v, list) else [v])) for k, v in g.items())); t0 = time.time(); subprocess.run([str(EXE), str(f), str(o), str(b.get("ciclos", 14))], check=True, stdout=subprocess.DEVNULL); t1 = time.time(); r, m, G = pban.le(o)
    ruim = [k for k, x in G.items() if not all(np.isfinite(x[c]).all() for c in ("escape", "admissao", "comb"))]
    if ruim: raise SystemExit(f"{nome}: a simulação explodiu em {ruim}")
    sn, ct = psom.grava(dest, r, m, G, g["cil"], s); top = [G[i, len(m) - 1]["inf"] for i in range(len(r))]
    print(f"{nome}: {len(G)} pontos, simulação {t1 - t0:.0f} s, arquivo {dest.stat().st_size / 1e6:.1f} MB, compressão guarda {sn.min(0).round().tolist()} dB, pressão de pico até {max(x['pmax'] for x in top):.0f} bar, imep {max(x['imep'] for x in top):.1f} bar", flush=True)
if __name__ == "__main__":
    a = [x for x in sys.argv[1:] if not x.startswith("-")]; op = set(x for x in sys.argv[1:] if x.startswith("-")); falta = 0; compila() if "--conferir" not in op else None
    for p in sorted(M.glob("*.json")):
        if a and p.stem not in a: continue
        d = json.loads(p.read_text(encoding="utf8"))
        for suf, v in [("", {})] + [("_" + k, v) for k, v in d.get("variantes", {}).items()]:
            b = variante(d["bancada"], v); s = selo(b); dest = M / (p.stem + suf + ".som")
            if em_dia(dest, s) and "--de-novo" not in op: continue
            if "--conferir" in op: print("falta gerar:", dest.name); falta += 1; continue
            roda(p.stem + suf, b, dest, s)
    sys.exit(1 if falta else 0)
