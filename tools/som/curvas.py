"""Curvas acústicas em oitavas, a partir de game/tests/som_curvas.gd. Escape: Pa a 1 m para 10 kPa na saída da turbina."""
import glob, os, numpy as np
D = "game/tests/out/som/"; F = [31, 63, 90, 125, 180, 250, 355, 500, 710, 1000, 1400, 2000, 2800, 4000, 5600, 8000]; print(" " * 34 + " ".join(f"{f:5d}" for f in F))
for q, g in (("esc", 80.), ("adm", 0.), ("blo", 0.), ("cab", 0.)):
    for p in sorted(glob.glob(D + f"ir_*_{q}.f32")):
        n = os.path.basename(p)[3:-8]
        if q in ("blo", "cab") and "stock" not in n: continue
        h = np.fromfile(p, "<f4"); H = np.abs(np.fft.rfft(h, 48000)); v = [20 * np.log10(np.sqrt((H[int(f / 1.19):int(f * 1.19) + 1] ** 2).mean()) + 1e-9) + g for f in F]; print(f"{q} {n[:29]:30s}" + " ".join(f"{x:5.0f}" for x in v))
