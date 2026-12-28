"""Confere pacotes do jogo. validar.py                      todos os carros e peças
validar.py veiculo <id> | peca <categoria/id>
Reprovado = o jogo quebra ou falta licença. Aviso = funciona, mas merece atenção."""
import struct
from comum import *
sys.path.append(str(R / "studio/blender")); from materiais import MAT
G = R / "game"; ESQ = dict(spec="projetinho.spec", physics="projetinho.physics", ecu="projetinho.ecu", sound="projetinho.sound", customization="projetinho.customization", animations="projetinho.animations", license="projetinho.license")
FICHA = ["engine.displacement_cc", "engine.cylinders", "engine.compression_ratio", "engine.idle_rpm", "engine.redline_rpm", "engine.cut_rpm", "transmission.ratios", "transmission.final_drive", "transmission.drive", "mass.kerb_kg", "dim.wheelbase_mm", "fuel.tank_l", "aero.cd"]
NOS = ["body", "bumper_f", "bumper_r", "hood", "tailgate", "door_fl", "door_fr", "door_rl", "door_rr", "window_fl", "window_fr", "window_rl", "window_rr", "mirror_l", "mirror_r", "structure", "dash", "steering", "seat_fl", "seat_fr", "seat_rear", "shifter", "handbrake", "pedal_gas", "pedal_brake", "screen_cluster", "screen_center", "start_button", "wiper_l", "wiper_r", "engine_bay", "engine_block", "disc_stock", "caliper_stock", "exhaust_stock", "exhaust_line", "spring_fl", "spring_fr", "spring_rl", "spring_rr"]
def nos_do_carro(an, m):
    """Partes que o modelo tem de ter. Picape de duas portas não tem porta de trás; cabine simples não tem banco traseiro; versão básica pode vir sem central. Isso vai em "sem" no vehicle.json; quem não declara nada é cobrado por tudo."""
    f = set(m.get("sem", [])); q = [n for n in NOS if n not in f]
    for h in ("door_rl", "door_rr"):
        if h in f and h in an.get("hinges", {}): q.append(h)
    if "tonneau" in an: q.append("tonneau")
    if "boot" in an: q.append("shifter_boot")
    return q
LUZES = ["light_low", "light_high", "light_drl", "light_turn", "light_tail", "light_brake", "light_reverse"]
def glb(p):
    """Cabeçalho do GLB, sem carregar a malha."""
    with open(p, "rb") as f:
        m, v, t = struct.unpack("<4sII", f.read(12))
        if m != b"glTF": raise ValueError("não é um GLB")
        n, _ = struct.unpack("<I4s", f.read(8)); j = json.loads(f.read(n))
    ac = j.get("accessors", []); tri = 0; caixa = {}
    for q in j.get("nodes", []):
        if "mesh" not in q or "-convcol" in q.get("name", "") or "_lod" in q.get("name", ""): continue
        for s in j["meshes"][q["mesh"]]["primitives"]:
            a = ac[s["attributes"]["POSITION"]]; tri += (ac[s["indices"]]["count"] if "indices" in s else a["count"]) // 3; o = q.get("translation", [0, 0, 0]); lo, hi = caixa.get(q["name"], ([9e9] * 3, [-9e9] * 3)); caixa[q["name"]] = ([min(lo[i], a["min"][i] + 0 * o[i]) for i in range(3)], [max(hi[i], a["max"][i]) for i in range(3)])
    return dict(nos=[q.get("name", "") for q in j.get("nodes", [])], materiais=[q.get("name", "") for q in j.get("materials", [])], tri=tri, mb=os.path.getsize(p) / 1e6, caixa=caixa, normais=all("NORMAL" in s["attributes"] for q in j.get("nodes", []) if "mesh" in q and "convcol" not in q.get("name", "") for s in j["meshes"][q["mesh"]]["primitives"]))
def le(p, ruim, esq=None):
    if not p.exists(): ruim.append(f"arquivo ausente: {p.name}"); return {}
    try: d = json.load(open(p, encoding="utf8"))
    except ValueError as e: ruim.append(f"{p.name}: JSON inválido ({e})"); return {}
    if esq and d.get("schema", "").split("/")[0] != esq: ruim.append(f"{p.name}: esquema {d.get('schema', 'ausente')}, esperado {esq}")
    return d
def licenca(d, ruim, onde):
    if not (d.get("author") or d.get("autor")) or not (d.get("origin") or d.get("licenca")): ruim.append(f"{onde}: sem autoria e origem registradas")
def modelo(p, ruim, av, teto, nos=()):
    if not p.exists(): ruim.append("modelo 3D ausente: " + p.name); return
    try: g = glb(p)
    except Exception as e: ruim.append(f"{p.name}: {e}"); return
    f = [n for n in nos if n not in g["nos"]]
    if f: ruim.append("faltam partes no modelo: " + ", ".join(f))
    d = [m for m in g["materiais"] if m not in MAT and m != "colisor"]
    if d: ruim.append("materiais desconhecidos: " + ", ".join(d))
    if not g["normais"]: ruim.append("há malha sem normais")
    if g["tri"] > teto: av.append(f"{g['tri']:,} triângulos, acima da meta de {teto:,}".replace(",", "."))
    if g["mb"] > 95: ruim.append(f"arquivo de {g['mb']:.0f} MB: o GitHub recusa acima de 100 MB")
    return g
def veiculo(cid):
    d = G / "vehicles" / cid; ruim, av = [], []; m = le(d / "vehicle.json", ruim, "projetinho.vehicle"); q = {k: le(d / m.get("files", {}).get(k, k + ".json"), ruim, e) for k, e in ESQ.items()}
    if m.get("id") != cid: ruim.append("o id do vehicle.json não bate com a pasta")
    v = q["spec"].get("values", {}); ruim += ["ficha sem " + k for k in FICHA if k not in v]; fo = q["spec"].get("sources", {}); ruim += [f"parâmetro sem fonte: {k}" for k, e in v.items() if e.get("ref") not in fo]
    est = sum(e.get("conf") == "estimado" for e in v.values())
    if v and est / len(v) > .5: av.append(f"{est} de {len(v)} dados da ficha são estimados")
    ac = d / "acustica.json"                                                                 # sem isto o carro fica mudo
    if not ac.exists(): ruim.append("falta acustica.json (escape, admissão e cabine do carro)")
    else:
        mt = le(ac, ruim, "projetinho.acustica").get("motor", "")
        if not (G / f"audio/motores/{mt}.som").exists(): ruim.append(f"motor '{mt}' sem banco de som: rode tools/som/gera.py {mt}")
    licenca(q["license"], ruim, "license.json"); g = modelo(d / "model.glb", ruim, av, 2_500_000, nos_do_carro(q["animations"], m))
    if g:
        f = [x for x in LUZES if x not in g["materiais"]]
        if f: ruim.append("luzes sem material próprio: " + ", ".join(f))
        an = q["animations"]; f = [n for k in ("hinges", "slides") for n in an.get(k, {}) if n not in g["nos"]]
        if f: ruim.append("animação aponta para parte que não existe: " + ", ".join(f))
    return ruim, av
def peca(pid):
    d = G / "parts" / pid; ruim, av = [], []; p = le(d / "part.json", ruim, "projetinho.part"); licenca(p.get("license", {}), ruim, "part.json")
    if p.get("model"):
        g = modelo(d / p["model"], ruim, av, 90_000)
        if g: ruim += [f"montagem aponta para parte que não existe: {k}" for k in p.get("mount", {}) if k not in g["nos"]]
    if pid.startswith("wheels/"):
        for z in p.get("sizes", []):
            if not z.get("model"): ruim.append(f"medida {z.get('rim')} sem arquivo próprio"); continue
            if not z.get("rim_mass"): ruim.append(f"medida {z.get('rim')} sem massa do aro")
            modelo(d / z["model"], ruim, av, 90_000)
    return ruim, av
def main():
    a = sys.argv[1:]; L = [("veiculo", a[1])] if a[:1] == ["veiculo"] else [("peca", a[1])] if a[:1] == ["peca"] else [("veiculo", p.parent.name) for p in sorted((G / "vehicles").glob("*/vehicle.json"))] + [("peca", p.parent.relative_to(G / "parts").as_posix()) for p in sorted((G / "parts").rglob("part.json"))]
    n = 0
    for i, (t, x) in enumerate(L):
        r, w = (veiculo if t == "veiculo" else peca)(x); n += len(r); ev("validando", i / len(L), item=x, ok=not r); print(("REPROVADO " if r else "OK        ") + x); [print("   falta: " + q) for q in r]; [print("   aviso: " + q) for q in w]
    ev("pronto" if not n else "erro", 1, **({"itens": len(L)} if not n else {"erro": f"{n} problemas encontrados"})); sys.exit(1 if n else 0)
if __name__ == "__main__": roda(main)
