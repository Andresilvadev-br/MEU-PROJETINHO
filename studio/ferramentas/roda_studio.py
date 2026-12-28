"""Projetinho Wheel Studio: da ficha em studio/rodas/<id>.json até a roda pronta no jogo.
roda_studio.py <id>[,<id>...] [publicar] [previa] [fotos] [h=0.0015]
  publicar  gera cada medida da ficha (sem esticar nenhuma), reduz e grava em game/parts/wheels/<id>
  previa    monta roda, pneu e freio da medida principal, em malha mais grossa, em studio/workspace/roda_<id>.glb
  fotos     fotografa roda, pneu e freio no Blender em studio/workspace/rr_<id>_*.png"""
from comum import *
import glbw, shutil, subprocess
from concurrent.futures import ProcessPoolExecutor
from sdfkit import merge
S = R / "studio"; TETO = 75_000
jogo = lambda a: np.c_[a[:, 0], a[:, 2], -a[:, 1]]      # Studio (y para fora) -> roda no jogo (-z para fora): só gira, não espelha
def le(i): return json.load(open(S / f"rodas/{i}.json", encoding="utf8"))
def reduz(ent, sai, r):
    """meshoptimizer: menos triângulos preservando normais e a divisa entre os acabamentos."""
    g = R / ".tools/gltfpack/gltfpack.exe"
    if r >= 1: shutil.copy2(ent, sai); return
    if not g.exists(): raise SystemExit("Falta o gltfpack em .tools/gltfpack (github.com/zeux/meshoptimizer, licença MIT)")
    p = subprocess.run([str(g), "-i", str(ent), "-o", str(sai), "-si", f"{r:.4f}", "-se", "0.0012", "-slb", "-noq", "-kn", "-km"], capture_output=True, text=True)
    if p.returncode: raise SystemExit("gltfpack: " + p.stderr[-300:])
def modelo(a):
    """Uma medida: gera, grava e reduz. Roda em processo próprio."""
    d, sai, h, teto = a; from roda import Roda; P = Roda(d).tudo(h); n = sum(len(m.f) for m in P.values()); sai = pathlib.Path(sai); tmp = S / "workspace/rodas_tmp" / f"{d['id']}_{sai.name}"
    glbw.grava(tmp, [("roda", [(k, jogo(m.v), m.f, jogo(m.n)) for k, m in P.items()], (0, 0, 0))]); sai.parent.mkdir(parents=True, exist_ok=True); fixo = sum(len(m.f) for k, m in P.items() if k not in (d.get("face", "rim_face"), d.get("fundo", "rim_pocket")))
    reduz(tmp, sai, min(1, teto / n)); tmp.unlink(); b = sai.read_bytes(); k = json.loads(b[20:20 + int.from_bytes(b[12:16], "little")]); return sai.name, n, sum(k["accessors"][q["indices"]]["count"] // 3 for m in k["meshes"] for q in m["primitives"]), fixo
def medida(d, z): return {**d, "aro": z["rim"], "tala": z["width"], "et": z.get("offset", d.get("et", 45))}
def publica(d, h, ex):
    p = d["publica"]; out = R / "game/parts/wheels" / d["id"]; T = []
    for z in p["sizes"]: T.append(ex.submit(modelo, (medida(d, z), str(out / f"aro{z['rim']}_{z['width']:g}.glb".replace(".", "_", f"{z['width']:g}".count("."))), h, TETO)))
    f = dict(schema="projetinho.part/1", kind="wheels", id=d["id"], name=d["nome"], desc=d["desc"], **{k: p[k] for k in ("brand", "bolt", "quality", "life", "level")}, main=d.get("main", "rim_face"), offset=d.get("et", 45), sizes=[], license=dict(autor="Projetinho Studio", licenca="autoral do projeto", ferramenta="Projetinho Wheel Studio"))
    return out, f, p, T
def pn(d): q = list(d.get("pneu", [205, 55, "touring"])); return int(q[0]), int(q[1]), q[2]
def freios(d):
    """Freio de demonstração da ficha; o do carro sai de studio/veiculos/<id>.json."""
    import freio; q = d.get("freio", [.28, .024]); q = [*q, *["liso", "flutuante"][len(q) - 2:]]; ym = d.get("et", 45) * .001; return dict(disco=freio.disco(q[0], q[1], ym, tipo=q[2]), pinca=freio.pinca(q[0], q[1], ym, q[3], .0026))
def main():
    ids = sys.argv[1].split(","); et = [a for a in sys.argv[2:] if "=" not in a] or ["publicar"]; h = float(next((a[2:] for a in sys.argv if a.startswith("h=")), .0015)); L = {i: le(i) for i in ids}
    if "previa" in et:
        from roda import Roda; from pneu import pneu; import freio; frente = lambda a: np.c_[-a[:, 0], a[:, 2], a[:, 1]]      # lado de fora virado para a câmera
        for i in ids:
            d = L[i]; ev("gerando a prévia", .1, roda=i); P = Roda(d).tudo(max(h, .0024)); q, c, _ = pneu(*pn(d)[:2], d["aro"], d["tala"], pn(d)[2]); ev("pneu e freio", .7); nos = dict(roda=P, pneu={"rubber": merge(q, c)}, **freios(d)); arq = S / f"workspace/roda_{i}.glb"
            glbw.grava(arq, [(k, [(m, frente(o.v), o.f, frente(o.n)) for m, o in G.items()], (0, 0, 0)) for k, G in nos.items()]); ev("prévia", .95, roda=i, arquivo=f"studio/workspace/roda_{i}.glb")
    if "publicar" in et:
        ex = ProcessPoolExecutor(int(os.environ.get("RODAS_JUNTAS", 3)))
        J = {i: publica(L[i], h, ex) for i in ids}; tot = sum(len(j[3]) for j in J.values()); k = 0
        for i, (out, f, p, T) in J.items():
            for z, t in zip(p["sizes"], T): nm, a, b, _ = t.result(); k += 1; ev("gerando", k / tot * .8, roda=i, arquivo=nm, de=a, para=b); f["sizes"].append({**z, "model": nm})
            serve = {z["model"] for z in f["sizes"]}
            for q in out.glob("*.glb"):
                if q.name not in serve: q.unlink(); pathlib.Path(str(q) + ".import").unlink(missing_ok=True)
            (out / "part.json").write_text(json.dumps(f, ensure_ascii=False, indent=1) + "\n", encoding="utf8", newline="\n")
        ev("importando no jogo", .85); g = next((R / ".tools/godot").glob("Godot_*_console.exe")); subprocess.run([str(g), "--headless", "--path", str(R / "game"), "--import"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); import validar
        ruim = []
        for i in ids: r, av = validar.peca(f"wheels/{i}"); ruim += [f"{i}: {q}" for q in r]; [print("AVISO " + i + " " + q) for q in av]
        if ruim: raise SystemExit("Reprovada: " + "; ".join(ruim))
    if "fotos" in et:
        from roda import Roda; from pneu import pneu; b = str(next((R / ".tools/blender").glob("*/blender.exe")))
        for i in ids:
            d = L[i]; W = S / "workspace"; poe = lambda n, P: np.savez(W / n, **{f"{k}.{q}": getattr(m, q) for k, m in P.items() for q in "vfn"}); F = freios(d)
            poe(f"roda_{i}.npz", Roda(d).tudo(.0015)); a, c, _ = pneu(*pn(d)[:2], d["aro"], d["tala"], pn(d)[2]); poe(f"pneu_{i}.npz", {"lado|rubber": a, "banda|rubber": c}); poe(f"freio_{i}.npz", {**{"d|" + k: m for k, m in F["disco"].items()}, **{"p|" + k: m for k, m in F["pinca"].items()}})
            ev("fotografando", .9, roda=i); r = subprocess.run([b, "-b", "--factory-startup", "-P", str(S / "blender/roda_render.py"), "--", str(W / f"roda_{i}.npz"), str(W / f"rr_{i}"), "frente,tq,perto", str(W / f"roda_{i}.blend"), str(W / f"pneu_{i}.npz"), str(W / f"freio_{i}.npz")], capture_output=True, text=True, errors="replace")
            if r.returncode or "Traceback" in r.stdout + r.stderr: raise SystemExit("O Blender falhou: " + (r.stdout + r.stderr)[-400:])
    ev("pronto", 1, rodas=ids)
if __name__ == "__main__": roda(main)
