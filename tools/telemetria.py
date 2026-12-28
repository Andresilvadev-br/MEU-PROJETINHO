"""Compara gravações de telemetria (F5 ou menu de comandos no jogo) ou as curvas automáticas de tools/curvas.sh.
   python tools/telemetria.py                    -> todos os .tools/logs/curvas_*.csv
   python tools/telemetria.py a.csv b.csv ...    -> gravações do jogo
Mostra a tabela e grava .tools/logs/comparacao.csv."""
import csv, glob, pathlib, sys
import numpy as np
from scipy.signal import savgol_filter

RAIZ = pathlib.Path(__file__).resolve().parent.parent


def le(p):
    with open(p, encoding="utf8") as f:
        return list(csv.DictReader(f))


def suave(v):
    return savgol_filter(v, 11, 2) if len(v) > 11 else np.asarray(v)


def curva(p):
    """Uma linha por velocidade, da curva com a velocidade segura."""
    L = [r for r in le(p) if r["pe"] == "segura"]
    for v in sorted({int(r["km_h"]) for r in L}):
        q = [r for r in L if int(r["km_h"]) == v]
        t = np.array([float(r["t"]) for r in q]); ay = suave([float(r["ay_g"]) for r in q]); rola = suave([float(r["rola"]) for r in q]); fim = t > 1
        k = np.polyfit(np.abs(ay[t < .6]), np.abs(rola[t < .6]), 1)[0]
        yield dict(carro=p.stem.replace("curvas_", ""), km_h=v, g_max=ay.max(), g_medio=ay[fim].mean(), t90=t[np.argmax(ay > .9 * ay.max())], rola_max=np.abs(rola).max(), rola_por_g=k,
                   deriva_f=np.mean([abs(float(r["deriva_f"])) for r in q if float(r["t"]) > 1]), deriva_t=np.mean([abs(float(r["deriva_r"])) for r in q if float(r["t"]) > 1]),
                   esc_pct=100 * np.mean([int(r["esc"]) for r in q if float(r["t"]) > 1]))


def jogo(p):
    L = le(p); c = lambda k: np.array([float(r[k]) for r in L])
    ay = suave(c("ay_g")); ax = suave(c("ax_g"))
    return dict(carro=p.stem[:44], linhas=len(L), km_h_max=c("km_h").max(), g_lado=np.percentile(abs(ay), 99), g_freio=-np.percentile(ax, 1), g_acelera=np.percentile(ax, 99), rola_max=abs(c("rola_graus")).max(),
                temp_max=max(c(f"temp_c_{r}").max() for r in ("de", "dd", "te", "td")), abs_pct=100 * c("abs").mean(), tcs_pct=100 * c("tcs").mean(), esc_pct=100 * c("esc").mean())


def main():
    a = [pathlib.Path(x) for x in sys.argv[1:]]
    R = [jogo(p) for p in a] if a else [x for p in sorted(glob.glob(str(RAIZ / ".tools/logs/curvas_*.csv"))) for x in curva(pathlib.Path(p))]
    if not R:
        sys.exit("Nenhuma gravação encontrada.")
    f = lambda x: x if isinstance(x, (str, int)) else round(float(x), 2)
    R = [{k: f(v) for k, v in r.items()} for r in R]
    larg = [max(len(str(r[k])) for r in R + [dict(zip(R[0], R[0]))]) for k in R[0]]
    for r in [dict(zip(R[0], R[0]))] + R:
        print("  ".join(str(v).ljust(n) for v, n in zip(r.values(), larg)))
    s = RAIZ / ".tools/logs/comparacao.csv"
    with open(s, "w", newline="", encoding="utf8") as h:
        w = csv.DictWriter(h, R[0]); w.writeheader(); w.writerows(R)
    print("gravado em", s)


main()
