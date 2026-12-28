"""Lê o arquivo bruto da bancada (native/src/som/bancada.cpp)."""
import numpy as np
def le(p):
    b = open(p, "rb").read(); h = np.frombuffer(b, "<i4", 6); o = 24; nr, nm = int(h[2]), int(h[3]); rp = np.frombuffer(b, "<f4", nr, o); o += 4 * nr; mp = np.frombuffer(b, "<f4", nm, o); o += 4 * nm; G = {}
    for i in range(nr):
        for j in range(nm):
            n, q = np.frombuffer(b, "<i4", 2, o); o += 8; inf = np.frombuffer(b, "<f4", 6, o); o += 24; mk = np.frombuffer(b, "<i4", q, o); o += 4 * int(q); fx = [np.frombuffer(b, "<f4", n, o + 4 * int(n) * k) for k in range(3)]; o += 12 * int(n)
            G[i, j] = dict(inf=dict(zip(("imep", "pmax", "map", "pcol", "tesc", "wg"), map(float, inf))), marca=mk, escape=fx[0], admissao=fx[1], comb=fx[2])
    return rp, mp, G
