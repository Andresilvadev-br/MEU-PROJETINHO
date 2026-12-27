"""Prova que uma mudança na base não alterou um carro pronto. compara.py antigo.npz novo.npz [outro.npz ...]
Se a peça foi dividida em vários módulos, eles são juntados na ordem dada antes de comparar."""
import json, sys, numpy as np
a = np.load(sys.argv[1]); N = [np.load(f) for f in sys.argv[2:]]; r = 0; nos = {}
for n in N:
    for k, v in json.loads(str(n["nodes"])).items():
        if k not in nos or any(v["pivot"]) or v["parent"]: nos[k] = v
antes = json.loads(str(a["nodes"]))
if antes != nos: r += 1; print("nós diferentes:", [k for k in set(antes) | set(nos) if antes.get(k) != nos.get(k)][:12])
ks = lambda d: {k[:-2] for k in d.files if k.endswith(".v")}
novo = set().union(*map(ks, N))
for k in sorted(ks(a) | novo):
    if k not in ks(a) or k not in novo: print("só no", "antigo" if k in ks(a) else "novo", k); r += 1; continue
    p = [n for n in N if k in ks(n)]; o = np.cumsum([0] + [len(n[k + ".v"]) for n in p]); q = dict(v=np.concatenate([n[k + ".v"] for n in p]), n=np.concatenate([n[k + ".n"] for n in p]), f=np.concatenate([n[k + ".f"] + i for n, i in zip(p, o)]))
    for c in "vfn":
        x, y = a[f"{k}.{c}"], q[c]
        if x.shape != y.shape: print("diferente:", k, c, x.shape, y.shape); r += 1; break
        d = np.abs(x.astype(float) - y).max() if x.size else 0
        if d > (0 if c == "f" else 2e-6): print("diferente:", k, c, d); r += 1; break
print("IGUAIS" if not r else f"{r} DIFERENÇAS", f"({len(ks(a))} peças)"); sys.exit(1 if r else 0)
