"""Freios de cada carro, no eixo da roda (y para fora, centro na origem). Aros e pneus saem do Wheel Studio: roda.py e pneu.py.
As medidas vêm de "freios" na ficha de obra do carro (studio/veiculos/<id>.json), em metros:
discos=[série, esportivo, competição], esp, tras=[diâmetro, espessura], tambor, et=offset da roda de fábrica em mm."""
import json, os, pathlib
from solids import Kit
import freio

PADRAO = dict(discos=(.276, .312, .345), esp=.024, tras=(.230, .010), et=40)
def main():
    fs = [json.load(open(p, encoding="utf8")) for p in (pathlib.Path(__file__).parents[1] / "veiculos").glob("*.json")]; c = next((q for q in fs if q.get("corpo") == os.environ.get("STUDIO_CORPO", "tairus_body")), {})
    k = Kit(); R = {**PADRAO, **c.get("freios", {})}; ym = R["et"] * .001; poe = lambda no, P: [k.add(no, mt, m) for mt, m in P.items()]
    for i, (nm, d, tp, pc) in enumerate(zip(("stock", "sport", "race"), R["discos"], ("liso", "riscado", "furado"), ("flutuante", "fixa4", "fixa6"))):
        e = R["esp"] + .002 * i; poe("disc_" + nm, freio.disco(d, e, ym, tipo=tp)); poe("caliper_" + nm, freio.pinca(d, e, ym, pc))
    d, e = R["tras"]
    if R.get("tambor"): a, b = freio.tambor(d, ym)
    else: a, b = freio.disco(d, e, ym, vent=False, chapeu=min(.072, d / 2 - .050)), freio.pinca(d, e, ym, "flutuante")
    poe("disc_rear", a); poe("caliper_rear", b); k.save("wheels")
if __name__ == "__main__": main()
