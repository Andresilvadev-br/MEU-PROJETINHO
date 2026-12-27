"""Peças externas que se repetem de carro para carro: retrovisor, rack, telas em colmeia, limpador traseiro, placas, kits e escape."""
from apoio import *
from apoio import _o

def hexa(u, z, cel, alt=1.0):
    """Distância até a parede da célula de uma colmeia (0 na parede, cresce para o centro)."""
    r = np.array([cel, cel * 3**.5]); p = np.stack([np.asarray(u, float), np.asarray(z, float) / alt], -1); a = (p % r) - r / 2; b = ((p - r / 2) % r) - r / 2
    g = np.abs(np.where(((a**2).sum(-1) < (b**2).sum(-1))[..., None], a, b)); return cel / 2 - np.maximum(g[..., 0], g[..., 0] * .5 + g[..., 1] * .75**.5)
def tela(fn, campo, u0, u1, z0, z1, depth, cel=.014, fio=.0024, passo=.0018, grossura=.005, alt=1.0):
    """Tela em colmeia vazada que acompanha a lataria; campo(u, z) < 0 é a área ocupada."""
    nu, nz = int((u1 - u0) / passo) + 2, int((z1 - z0) / passo) + 2; U, Z = np.meshgrid(np.linspace(u0, u1, nu), np.linspace(z0, z1, nz), indexing="ij"); cu, cz = max(4, nu // 6), max(4, nz // 6)
    from scipy.ndimage import map_coordinates
    gu, gz = np.meshgrid(np.linspace(u0, u1, cu), np.linspace(z0, z1, cz), indexing="ij"); P = fn(gu, gz, -depth); ij = np.stack(np.meshgrid(np.linspace(0, cu - 1, nu), np.linspace(0, cz - 1, nz), indexing="ij"))
    V = np.stack([map_coordinates(P[..., i], ij, order=3, mode="nearest") for i in range(3)], -1); a = np.arange(nu * nz).reshape(nu, nz); f = np.r_[np.c_[a[:-1, :-1].ravel(), a[1:, :-1].ravel(), a[1:, 1:].ravel()], np.c_[a[:-1, :-1].ravel(), a[1:, 1:].ravel(), a[:-1, 1:].ravel()]]
    w = np.maximum(campo(U, Z), hexa(U, Z, cel, alt) - fio / 2).ravel(); v, w, f = V.reshape(-1, 3), w.copy(), f; w[np.abs(w) < 1e-7] = 1e-7
    s = w < 0; n = s[f].sum(1); O = [f[n == 3]]; nv = [v]; base = len(v)                          # recorte simples: triângulo cortado pela linha zero
    for q, dentro in ((1, True), (2, False)):
        t = f[n == q]; m = s[t] if dentro else ~s[t]; i = m.argmax(1); t = np.stack([t[np.arange(len(t)), (i + j) % 3] for j in range(3)], 1); A, B_, C = t.T
        pab = v[A] + (v[B_] - v[A]) * (w[A] / (w[A] - w[B_]))[:, None]; pac = v[A] + (v[C] - v[A]) * (w[A] / (w[A] - w[C]))[:, None]; k = len(t); ia, ic = base + np.arange(k), base + k + np.arange(k); base += 2 * k; nv += [pab, pac]
        O += [np.c_[A, ia, ic]] if dentro else [np.c_[ia, B_, C], np.c_[ia, C, ic]]
    v, f = np.concatenate(nv), np.concatenate(O); _, i, inv = np.unique(np.round(v / 1e-6).astype(np.int64), axis=0, return_index=True, return_inverse=True); f = inv.ravel()[f]; v = v[i]; f = f[(f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 2] != f[:, 0])]
    us = np.unique(f); mp = np.full(len(v), -1); mp[us] = np.arange(len(us)); v, f = v[us], mp[f]; N = normals(raw, v); fn_ = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]); f = f if (fn_ * N[f[:, 0]]).sum() > 0 else f[:, ::-1]
    m = Mesh(v, f, N); e = boundary(m, False); ids = np.unique(e); mp = np.full(len(v), -1); mp[ids] = np.arange(len(ids)); k = len(ids); a, b = mp[e[:, 0]], mp[e[:, 1]]; bk = v[ids] - N[ids] * grossura
    return merge(m, autonormal(np.r_[v[ids], bk], np.r_[np.c_[a, b, b + k], np.c_[a, b + k, a + k]], 40))

def anel(fn, c, zc, w, h, r, off, n=12):
    a = np.linspace(0, np.pi / 2, n); p = np.concatenate([np.c_[c + sy * (w - r) + r * np.cos(a + t), zc + sz * (h - r) + r * np.sin(a + t)] for sy, sz, t in ((1, 1, 0), (-1, 1, np.pi / 2), (-1, -1, np.pi), (1, -1, 1.5 * np.pi))]); return fn(p[:, 0], p[:, 1], off)

def retrovisor(k, c, mats=("paint", "gloss_black", "gloss_black"), larg=.104, alt=.070, haste=((-.045, -.112, -.066), (0, -.042, -.050)), seta=(-.075, -.022, -.042, .090), faixa=-.028, h=.0032):
    """Carcaça trapezoidal de cantos arredondados; o espelho é recortado da própria seção, dentro de um rebaixo."""
    c = np.array(c, float); xr = c[0] + .046; q0, q1 = c + haste[0], c + haste[1]
    def section(y, z): dy = y - c[1]; a = np.abs(dy / larg); b = np.abs((z - c[2] - .05 * dy) / (alt - .11 * dy)); return ((a**3.6 + b**3.6)**(1 / 3.6) - 1) * alt
    def shell(x, y, z):
        q = np.maximum(section(y, z) / alt + 1, 0); dome = ((np.abs(np.minimum(x - c[0], 0)) / .092)**2.3 + q**2.3)**(1 / 2.3)
        f = smax((dome - 1) * alt, x - xr, .008); f = smax(f, -np.maximum(section(y, z) + .0085, xr - .009 - x), .002); return smin(f, capsule(x, y, z, q0, q1, .017), .018)
    m = mesh(shell, c + (-.125, -.142, -.116), c + (.105, .148, .114), h); rim, m = cut(m, lambda x, y, z: np.maximum(xr - .010 - x, c[1] - .077 - y), shell); lo, up = cut(m, lambda x, y, z: z - (c[2] + faixa) - .10 * (y - c[1]), shell)
    both(k, "mirror_%s", mats[0], up); both(k, "mirror_%s", mats[1], lo); both(k, "mirror_%s", mats[2], rim)
    t = np.linspace(0, 2 * np.pi, 96, endpoint=False); lo_, hi_ = np.zeros(96), np.full(96, .20)
    for _ in range(40): md = (lo_ + hi_) / 2; ins = section(c[1] + md * np.cos(t), c[2] + md * np.sin(t)) < -.0090; lo_, hi_ = np.where(ins, md, lo_), np.where(ins, hi_, md)
    rr = np.linspace(0, 1, 7)[1:]; V = np.array([[xr - .0060, c[1], c[2]]] + [[xr - .0060 - .0015 * q * q, c[1] + q * l * np.cos(u), c[2] + q * l * np.sin(u)] for q in rr for l, u in zip(lo_, t)])
    f = [[0, 1 + i, 1 + (i + 1) % 96] for i in range(96)] + [w for r_ in range(5) for i in range(96) for w in ([1 + r_ * 96 + i, 1 + (r_ + 1) * 96 + i, 1 + (r_ + 1) * 96 + (i + 1) % 96], [1 + r_ * 96 + i, 1 + (r_ + 1) * 96 + (i + 1) % 96, 1 + r_ * 96 + (i + 1) % 96])]
    N = np.c_[np.ones(len(V)), .022 * (V[:, 1:] - c[1:]) / .1]; N /= np.linalg.norm(N, axis=1)[:, None]; both(k, "mirror_%s", "mirror", Mesh(V, np.array(f), N))
    dx, dz, y0, y1 = seta; y = np.linspace(c[1] + y0, c[1] + y1, 22); q = project(shell, np.c_[np.full(22, c[0] + dx), y, c[2] + dz + .05 * (y - c[1])], 8); both(k, "mirror_%s", "light_turn", sweep(q, .0030, 6))

def rack(k, X0, X1, ys, alto=.064, larg=.0125, pe=(.345, .295), rampa=(.42, .40), mat="rail", vao=.027, h=.0042):
    """Barra achatada com pés maciços que nascem do teto e vão livre no meio."""
    xs = np.linspace(X0 - .02, X1 + .02, 120); rail_y = spline(ys); rz = roof_pt(xs, rail_y(xs))[:, 2]; e = np.clip(np.minimum((xs - X0) / rampa[0], (X1 - xs) / rampa[1]), 0, 1); tz = rz + alto * np.sin(e * np.pi / 2)**.9 - .004
    def F(x, y, z):
        t, b = np.interp(x, xs, tz), np.interp(x, xs, rz); foot = np.maximum(step01(X0 + pe[0], X0 + pe[0] - .010, x - .25 * (z - b)), step01(X1 - pe[1], X1 - pe[1] + .010, x + .25 * (z - b))); bot = (t - vao) * (1 - foot) + (b - .010) * foot
        w = larg - .10 * np.maximum(z - t + .012, 0); return smax(smax(np.abs(y - rail_y(x)) - w, z - t, .007), np.maximum(bot - z, np.maximum(X0 - x, x - X1)), .004)
    y = rail_y(xs); both(k, "body", mat, mesh(F, (X0 - .02, y.min() - .024, rz.min() - .05), (X1 + .02, y.max() + .036, tz.max() + .03), h))

def antena(k, x, para=(.105, .165), r=(.0042, .0026)): p = roof_pt(x, 0.); k.add("body", "black", xform(lathe([(0, .020), (.010, .018), (.017, .006), (.020, -.012)], 24, "z"), p), sweep([p + [0, 0, .010], p + [para[0], 0, para[1]]], list(r), 8))
def limpador_traseiro(k, eixo, y1, sobe=.0):
    """Palheta deitada sobre o vidro traseiro, com a base no eixo (y, z)."""
    y = np.linspace(eixo[0], y1, 18); z = eixo[1] + sobe * np.linspace(0, 1, 18); k.add("tailgate", "rubber", sweep(rear_y(y, z, .006), .0050, 6))
    k.add("tailgate", "black", sweep(rear_y(y, z + .010, .012), .0062, 6), oriented_box(rear_y(eixo[0], eixo[1] + .004, .012), normals(raw, rear_y(eixo[0], eixo[1])[None])[0], np.array([0, 0, 1.]), (.016, .034, .017), .010))
def placas(k, tras, frente, folga=(.001, .010)):
    p = rear_y(0., tras, folga[0]); k.add("tailgate", "plate", rbox(p + [.002, 0, 0], (.0015, .200, .058), .001, 1)); k.add("tailgate", "black", rbox(p - [.002, 0, 0], (.002, .206, .063), .001, 1))
    p = front_y(0., frente, folga[1]); k.add("bumper_f", "plate", rbox(p - [.004, 0, 0], (.0015, .200, .065), .001, 1)); k.add("bumper_f", "black", rbox(p + [.001, 0, 0], (.003, .206, .071), .001, 1), rbox(p + [.012, 0, 0], (.012, .15, .05), .003, 1))
def friso(k, no, mat, p, sec=(.006, .0035), up=(0, 1, 0)):
    a = np.linspace(0, 2 * np.pi, 11)[:-1]; both(k, no, mat, sweep(p, 1, section=np.c_[sec[0] * np.cos(a), sec[1] * np.sin(a)], up=up))

def kits(k, W, z_labio, z_saia, x_saia, z_dif, asa, gt):
    """Lábio, saias, difusor, asa rente à tampa e asa GT, na medida do carro. asa: (x, z, meia largura) da borda de apoio; gt: (x, z) da lâmina e (x, z) da lataria onde os suportes pisam, a 36 cm do centro."""
    y = np.linspace(-W, W, 70); p = front_y(y, z_labio + .030 * (np.abs(y) / W)**4, .012); k.add("kit_front_lip", "gloss_black", sweep(p, 1, section=np.array([(-.040, -.006), (.022, -.010), (.026, .004), (-.040, .010)]) @ np.array([[0, 1.], [1, 0]]), up=(0, 0, 1)))
    xs = np.linspace(*x_saia, 50); both(k, "kit_skirts", "gloss_black", sweep(side_pt(xs, np.full(50, z_saia), .006), 1, section=np.array([(-.030, -.020), (.030, -.026), (.034, -.012), (-.020, .030)]), up=(0, 1, 0)))
    x0 = float(rear_y(0., z_dif)[0]); [k.add("kit_diffuser", "gloss_black", rbox((x0 - .055, yv, z_dif + .005), (.10, .0045, .045), .003, 1)) for yv in np.linspace(-.40, .40, 7)]
    y = np.linspace(-.90 * W, .90 * W, 60); k.add("kit_diffuser", "gloss_black", sweep(rear_y(y, z_dif + .02 * (np.abs(y) / (.9 * W))**4, .010), 1, section=np.array([(-.012, -.03), (.012, -.03), (.008, .012), (-.012, .012)]), up=(0, 0, 1)))
    ax, az, aw = asa; lip = lambda x, y, z: smax(smax(np.abs(z - (az + .30 * np.maximum(x - ax, 0) + 1.2 * np.maximum(x - ax, 0)**2 - .030 * (y / aw)**2)) - .008, np.abs(y) - aw, .012), np.maximum(ax - .05 - x, x - ax - .125 + .06 * (y / aw)**2), .008)
    k.node("wing_lip", parent="tailgate"); k.add("wing_lip", "paint", mesh(lip, (ax - .07, -aw - .04, az - .06), (ax + .15, aw + .04, az + .10), .006))
    gx, gz, px, pz = gt; dz = gz - pz
    def g(x, y, z):
        w = smax(np.abs(z - gz - .30 * (x - gx + .02) - 1.1 * (x - gx + .02)**2) - .010 * np.clip(1.4 - np.abs(x - gx + .05) * 6, .25, 1), smax(np.abs(x - gx) - .110, np.abs(y) - .70, .004), .008); e = box(x, np.abs(y), z, (gx, .705, gz - .005), (.135, .004, .062), .003)
        a = np.abs(y); pe = box(x, a, z - (x - px) * -.10, (px, .36, pz + .002), (.062, .022, .006), .004)      # sapata
        return np.minimum(np.minimum(np.minimum(w, e), box(x - (gx - px) * np.clip((z - pz) / dz, 0, 1), a, z, (px, .36, pz + dz / 2 - .004), (.040, .005, dz / 2), .003)), pe)
    k.node("wing_gt", parent="tailgate"); k.add("wing_gt", "gloss_black", mesh(g, (min(gx, px) - .20, -.73, pz - .02), (max(gx, px) + .17, .73, gz + .09), .006))

def linha_escape(k, tubo, abafador, x_fim, z_fim, orig, dupla=.50, meio=(1.9, 2.25)):
    """Tubo, abafador intermediário, silencioso e três opções de ponteira. orig = [(y, raio)] da ponteira de fábrica."""
    k.add("exhaust_line", "exhaust", sweep(curve(tubo, 8), .027, 14)); q = np.array(tubo)[:, :]; ym, zm = np.interp(np.mean(meio), q[:, 0], q[:, 1]), np.interp(np.mean(meio), q[:, 0], q[:, 2]); k.add("exhaust_line", "exhaust", sweep([(meio[0], ym, zm + .004), (meio[1], ym, zm + .004)], .062, 20))
    c, d = abafador; c = np.array(c); k.add("exhaust_line", "exhaust", mesh(lambda x, y, z: box(x, y, z, c, d, min(d) * .8), c - d - .03, c + d + .03, .012))
    for nm, l in {"exhaust_stock": orig, "exhaust_dual": [(dupla, .036), (-dupla, .036)], "exhaust_quad": [(s * (dupla + e), .033) for s in (1, -1) for e in (.045, -.045)]}.items():
        for y, r in l:
            xf = x_fim - (.03 if nm == "exhaust_stock" else 0); k.add(nm, "chrome", xform(lathe([(r - .004, -.13), (r, -.128), (r, -.004), (r - .002, 0), (r - .006, -.004), (r - .007, -.12)], 32, "x"), (xf, y, z_fim)))
            k.add(nm, "exhaust", sweep([(c[0] + d[0] * .6, np.clip(y, c[1] - d[1] * .8, c[1] + d[1] * .8), c[2]), (xf - .12, y, z_fim)], r * .8, 12))
