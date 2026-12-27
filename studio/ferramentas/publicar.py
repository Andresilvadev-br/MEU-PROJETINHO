"""Leva uma peça do Studio para o jogo, com ficha e licença. publicar.py pasta_da_peca
Categorias: carro (peça de fábrica, usada pelos geradores: só guarda a origem), bancos, volantes, rodas (servem em qualquer carro) e oficina (objetos do cenário)."""
from comum import *
import shutil, glbw
from sdfkit import Mesh
import partir
CAT = dict(carro=(None, None, None, 0), bancos=("seats", "seats", ["seat_fl", "seat_fr"], 30000), volantes=("steering", "steering", ["steering"], 26000), rodas=("wheels", "wheels", None, 60000), oficina=("props", None, None, 30000))
def guarda(d, pid):
    """Origem reproduzível, fora da área de trabalho."""
    src = R / "studio/fontes" / pid; src.mkdir(parents=True, exist_ok=True)
    for q in ("peca.json", "malha.glb", "tratada.glb", "entrada.png", "entrada.json", "malha.json"):
        if (d / q).exists(): shutil.copy2(d / q, src / q)
    return src
def main():
    d = pathlib.Path(sys.argv[1]); p = json.load(open(d / "peca.json", encoding="utf8")); o = p.get("origem", {}); cat = p["categoria"]
    if cat not in CAT: raise SystemExit("Escolha uma categoria: " + ", ".join(CAT))
    if not o.get("autor") or not o.get("licenca"): raise SystemExit("Preencha autor e licença antes de publicar.")
    kind, slot, pontos, teto = CAT[cat]; pid = p["id"]; guarda(d, pid)
    if cat == "carro": ev("pronto", 1, pasta=f"studio/fontes/{pid}"); return
    ev("lendo", 0); t = abre(d / "tratada.glb"); m = Mesh(t.vertices, t.faces, np.asarray(t.vertex_normals)); ps = [q for q in partir.separa(m, p["receita"]) if q[1] != "descartar"]
    n = sum(len(q[2].f) for q in ps); r = min(1, teto / max(n, 1)); ev("reduzindo", .4, de=n, para=min(n, teto)); prim = [(mt, glbw.carro(k.v), k.f[:, ::-1], glbw.carro(k.n)) for _, mt, k in ((a, b, partir.reduz(c, r)) for a, b, c in ps)]
    out = R / "game/parts" / kind / pid; nomes = {f"{pid}_{q}": q for q in pontos} if pontos else {pid: None}; glbw.grava(out / "model.glb", [(k, prim, (0, 0, 0)) for k in nomes], raiz="root")
    lic = dict(autor=o["autor"], licenca=o["licenca"], **{k: o[k] for k in ("fonte", "ferramenta") if o.get(k)}); f = dict(schema="projetinho.part/1", kind=kind, id=pid, name=p["nome"], model="model.glb", license=lic)
    if pontos: f.update(slot=slot, mount=nomes, replace=True)
    if cat == "rodas": f = {**json.load(open(R / "game/parts/wheels/ypsilon/part.json", encoding="utf8")), **f, **p.get("ficha", {})}
    if cat == "oficina": f.update(p.get("ficha", {}) or dict(pos=[0, 0, 0], rot=0))
    if (out / "part.json").exists(): f = {**json.load(open(out / "part.json", encoding="utf8")), **f}
    (out / "part.json").write_text(json.dumps(f, ensure_ascii=False, indent=1), encoding="utf8")
    ev("importando no jogo", .7); import subprocess; g = next((R / ".tools/godot").glob("Godot_*_console.exe")); subprocess.run([str(g), "--headless", "--path", str(R / "game"), "--import"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); import validar
    ruim, av = validar.peca(f"{kind}/{pid}"); [print("AVISO " + q) for q in av]
    if ruim: raise SystemExit("Reprovada: " + "; ".join(ruim))
    ev("pronto", 1, pasta=f"game/parts/{kind}/{pid}", triangulos=sum(len(q[2]) for q in prim))
if __name__ == "__main__": roda(main)
