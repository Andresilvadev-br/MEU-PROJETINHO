"""Produz um carro inteiro a partir da ficha de obra em studio/veiculos/<id>.json.
carro.py <id> [gerar[:modulo,...]] [montar] [importar] [validar] [fotos:vista,...]      sem etapas: gerar, montar, importar e validar"""
import re, subprocess, threading
from comum import *
S = R / "studio"; V = R / "game/vehicles"
def blender(): return str(next((R / ".tools/blender").glob("*/blender.exe")))
def godot(): return str(next((R / ".tools/godot").glob("Godot_*_console.exe")))
def corre(cmd, env, quer, cwd=S, falha=r"Error|Traceback|SCRIPT ERROR"):
    p = subprocess.Popen(cmd, cwd=cwd, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT); ruim = []
    for b in p.stdout:
        t = b.decode("utf8", "replace").rstrip()
        if re.search(falha, t) and "HIP" not in t: ruim.append(t)
        elif re.search(quer, t): print(t[:300], flush=True)
    return p.wait(), ruim
def main():
    cid, et = sys.argv[1], sys.argv[2:] or ["gerar", "montar", "importar", "validar"]; f = S / f"veiculos/{cid}.json"
    if not f.exists(): raise SystemExit(f"Não há ficha de obra para {cid}")
    c = json.load(open(f, encoding="utf8")); env = dict(os.environ, STUDIO_CORPO=c["corpo"], STUDIO_OBRA=c.get("obra", ""), PYTHONUTF8="1"); W = S / "workspace" / c.get("obra", ""); (W / "log").mkdir(parents=True, exist_ok=True); N = len(et)
    for i, e in enumerate(et):
        e, _, q = e.partition(":"); a = i / N
        if e == "gerar":
            ms = q.split(",") if q else list(c["modulos"]); ev("gerando a geometria", a, modulos=ms); res = {}; tr = []
            def um(m):
                h = c["modulos"].get(m); log = open(W / f"log/{m}.log", "w", encoding="utf8"); r = subprocess.run([sys.executable, f"geometry/{c.get('geradores', {}).get(m, m)}.py"] + ([str(h)] if h else []), cwd=S, env=env, stdout=log, stderr=subprocess.STDOUT); res[m] = r.returncode; ev("gerando a geometria", a + len(res) / len(ms) / N, modulo=m, ok=r.returncode == 0)
            for m in ms: t = threading.Thread(target=um, args=(m,)); t.start(); tr.append(t)
            [t.join() for t in tr]
            for m, r in res.items():
                if r: print((W / f"log/{m}.log").read_text(encoding="utf8")[-1500:])
            if any(res.values()): raise SystemExit("Falhou: " + ", ".join(m for m, r in res.items() if r))
        elif e == "montar":
            ev("montando no Blender", a); P = lambda k: str(V / cid / k[6:]) if k.startswith("carro:") else str(R / "game" / k[5:]); (V / cid).mkdir(parents=True, exist_ok=True)
            r, ruim = corre([blender(), "-b", "--factory-startup", "-P", "blender/assemble.py", "--", "modulos=" + ",".join(c["modulos"]), f"glb={V / cid / 'model.glb'}", f"origem={c['origem']}", "fora=" + c.get("fora", ""), "pecas=" + json.dumps({P(k): v for k, v in c.get("pecas", {}).items()}), "partes=" + json.dumps(c.get("partes", {})), "textos=" + json.dumps(c.get("textos", {}))], env, r"^GLB|^PECA|^reduzido")
            if r or ruim: print("\n".join(ruim)); raise SystemExit("A montagem falhou no Blender")
            an = V / cid / "animations.json"
            novo = {k: json.loads((W / f"{k}.json").read_text(encoding="utf8")) for k in ("wipers", "tonneau", "boot") if (W / f"{k}.json").exists()}          # medidas que só a geometria sabe
            if novo and an.exists():
                d = json.loads(an.read_text(encoding="utf8")); d.update(novo); an.write_text("{\n" + ",\n".join(f" {json.dumps(k)}: {json.dumps(v, ensure_ascii=False)}" for k, v in d.items()) + "\n}\n", encoding="utf8", newline="\n")
        elif e == "importar":
            ev("importando no jogo", a); r, ruim = corre([godot(), "--headless", "--path", ".", "--import"], env, r"^$^", cwd=R / "game", falha=r"^ERROR|SCRIPT ERROR"); print("\n".join(ruim[:8]))
        elif e == "validar":
            ev("validando", a); import validar, furos; ruim, avisos = validar.veiculo(cid); b = furos.furos(cid, str(W / "furos.png")); [(ruim if q[0] > 1 else avisos).append(f"buraco na cabine: {q[0]:.2f} graus², {abs(q[2]):.0f}° para a {'direita' if q[2] > 0 else 'esquerda'}, {q[3]:+.0f}° de altura") for q in b]; [print(("FALTA  " if t in ruim else "AVISO  ") + t) for t in ruim + avisos]
            if ruim: raise SystemExit(f"{len(ruim)} itens reprovados na validação")
        elif e == "fotos":
            ev("fotografando", a); r, ruim = corre([blender(), "-b", "--factory-startup", "-P", "blender/assemble.py", "--", "modulos=" + ",".join(c["modulos"]), "views=" + (q or "tq_f,tq_r"), "pre=foto", "eixos=" + c.get("eixos", ".855,3.421,.766,.329"), "textos=" + json.dumps(c.get("textos", {}))], env, "^$^"); print("\n".join(ruim))
        else: raise SystemExit("Etapa desconhecida: " + e)
    g = V / cid / "model.glb"; ev("pronto", 1, modelo_mb=round(g.stat().st_size / 1e6, 1) if g.exists() else 0)
if __name__ == "__main__": roda(main)
