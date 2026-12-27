"""Cria um carro novo a partir de outro: novo_carro.py "<Nome>" <id do carro base>
Copia a ficha de obra, os módulos de geometria próprios do carro e o pacote do jogo, tudo com nome novo. O carro nasce igual ao de base e já funciona no jogo;
daí se mudam os contornos em studio/geometry/<prefixo>_*.py, a ficha técnica em spec.json e se manda produzir. Nada do carro de base é alterado."""
import re, shutil, unicodedata
from comum import *
S = R / "studio"; V = R / "game/vehicles"
def limpo(t): return re.sub(r"[^a-z0-9]+", "_", unicodedata.normalize("NFKD", t).encode("ascii", "ignore").decode().lower()).strip("_")
def main():
    if len(sys.argv) < 3: raise SystemExit(__doc__)
    nome, base = " ".join(sys.argv[1].split()), sys.argv[2]; cid = limpo(nome); fb = S / f"veiculos/{base}.json"
    if not cid or not cid[0].isalpha(): raise SystemExit("O nome precisa começar com uma letra")
    if not fb.exists(): raise SystemExit(f"Não há ficha de obra para {base}")
    if (S / f"veiculos/{cid}.json").exists() or (V / cid).exists(): raise SystemExit(f"Já existe um carro com o identificador {cid}")
    o = json.load(open(fb, encoding="utf8")); velho = o["corpo"].removesuffix("_body"); usados = {p.name.split("_")[0] for p in (S / "geometry").glob("*_body.py")}
    pal = [p for p in cid.split("_") if p[0].isalpha()]; novo = next((p for p in pal[1:] + pal if p not in usados and len(p) > 2), None) or cid.replace("_", "")
    if novo in usados or list((S / "geometry").glob(novo + "*.py")): novo = cid.replace("_", "")
    ev("copiando a geometria", .1); mods = sorted((S / "geometry").glob(velho + "_*.py")); feitos = []
    try:
        for p in mods:
            t = p.read_text(encoding="utf8"); q = S / "geometry" / p.name.replace(velho + "_", novo + "_", 1); feitos.append(q); q.write_text(re.sub(rf"\b{velho}_", novo + "_", t), encoding="utf8", newline="\n")
        ev("copiando o pacote do jogo", .3); d = V / cid; feitos.append(d); shutil.copytree(V / base, d, ignore=shutil.ignore_patterns("*.import", "*.uid"))
        def muda(p, f):
            j = json.load(open(p, encoding="utf8")); f(j); p.write_text(json.dumps(j, ensure_ascii=False, indent=1) + "\n", encoding="utf8", newline="\n")
        nb = json.load(open(V / base / "vehicle.json", encoding="utf8"))["display_name"]
        muda(d / "vehicle.json", lambda j: j.update(id=cid, display_name=nome)); muda(d / "license.json", lambda j: j.update(title=nome, origin=f"Derivado de {nb}. " + j.get("origin", "")))
        def ficha(j):
            j["note"] = f"Ficha copiada de {nb}: confira e troque os valores, as fontes e a confiança de cada um. " + j.get("note", "")
        muda(d / "spec.json", ficha); f = S / f"veiculos/{cid}.json"; feitos.append(f)
        o.update(id=cid, nome=nome, corpo=novo + "_body", obra=cid); t = json.dumps(o, ensure_ascii=False, indent=1).replace(f"vehicles/{base}/", f"vehicles/{cid}/"); t = re.sub(rf"\b{velho}_(?=[a-z])", novo + "_", t); f.write_text(t + "\n", encoding="utf8", newline="\n")
    except BaseException:
        for q in feitos: shutil.rmtree(q, ignore_errors=True) if q.is_dir() else q.unlink(missing_ok=True)      # só o que esta execução criou
        raise
    ev("conferindo", .9); import validar; ruim, _ = validar.veiculo(cid); [print("FALTA  " + r) for r in ruim]
    print(f"Os letreiros na lataria ainda são os de {nb}: mude em 'textos' na ficha de obra."); ev("pronto", 1, id=cid, geometria=[p.name for p in feitos if p.suffix == ".py"], pasta=str(d), reprovados=len(ruim))
if __name__ == "__main__": roda(main)
