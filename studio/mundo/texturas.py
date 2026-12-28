"""Texturas do mundo desenhadas por código: cor (alfa = quanto a tinta do objeto pinta) e relevo (x, y, aspereza, brilho/vidro)."""
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from scipy.ndimage import gaussian_filter, sobel
from .base import *
from .camadas import *
from . import fotos as F

T = 512
FONTE = RAIZ / "studio/mundo/fontes/Inter.woff2"        # Inter, licença OFL ao lado
g = np.arange(T) / T; U, V = np.meshgrid(g, g)


def ru(f, s, o=4):
    """Ruído que emenda nas bordas, 0..1."""
    r = np.random.default_rng(s); a = np.zeros((T, T)); k = 1.0; t = 0
    for i in range(o):
        n = int(f * 2 ** i)
        if n > T // 2: break
        q = r.random((n, n)); q = np.pad(q, 2, mode="wrap"); im = np.asarray(Image.fromarray(q.astype("f4")).resize(((n + 4) * T // n, (n + 4) * T // n), Image.BICUBIC)); m = 2 * T // n; a += k * im[m:m + T, m:m + T]; t += k; k *= .5
    return np.clip(a / t, 0, 1)


def cor(*c): return np.ones((T, T, 3)) * np.array(c)
def mix(a, b, k): return a * (1 - k[..., None]) + b * k[..., None]
def ret(x0, x1, y0, y1): return ((U >= x0) & (U < x1) & (V >= y0) & (V < y1)).astype(float)


def pronto(c, h, asp, tinta=0.0, bri=0.0, forca=2.0):
    """h em unidades arbitrárias de altura; devolve cor RGBA e relevo RGBA."""
    nx = -(np.roll(h, -1, 1) - np.roll(h, 1, 1)) * forca * 8; ny = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * forca * 8; n = 1 / np.sqrt(nx ** 2 + ny ** 2 + 1); f = lambda v: np.broadcast_to(v, (T, T))
    a = np.dstack([c, f(tinta)]); b = np.dstack([nx * n * .5 + .5, ny * n * .5 + .5, f(asp), f(bri)]); return np.clip(a * 255, 0, 255).astype("u1"), np.clip(b * 255, 0, 255).astype("u1")


def suja(c, k, s=5):
    """Escorrido de chuva vindo de cima e mancha de umidade embaixo."""
    e = np.asarray(Image.fromarray(ru(24, s, 3).astype("f4")).resize((T, 8), Image.BICUBIC)).mean(0)[None].repeat(T, 0); e = np.clip((e - .5) * 4, 0, 1) * (1 - V) ** .7; b = np.clip(V * 1.6 - .85 + ru(8, s + 1) * .4, 0, 1); return mix(mix(c, c * .62, e * k), c * np.array([.62, .6, .52]), b * k)


def esquadria(folhas, vid=.55, cx=(.93, .93, .94)):
    """Janela com caixilho: devolve cor, altura, aspereza, vidro."""
    c = cor(*cx); h = np.ones((T, T)); vi = np.zeros((T, T)); n = folhas
    for i in range(n): vi = np.maximum(vi, ret((i + .10) / n + .01, (i + .90) / n - .01, .06, .94))
    c = mix(c, cor(.10, .14, .16) + .07 * (1 - V[..., None]), vi); return c, h - vi * .6, .75 - .67 * vi, vi


def predio(tipo, s):
    """Um vão de 3,3 m por um andar de 3 m."""
    p = cor(.92, .92, .92) * (.94 + .08 * ru(16, s))[..., None]; h = np.zeros((T, T)); as_ = np.full((T, T), .85); vi = np.zeros((T, T)); t = np.ones((T, T))
    def jan(x0, x1, y0, y1, n):
        nonlocal p, h, as_, vi, t
        m = ret(x0, x1, y0, y1); p[:] = mix(p, cor(.9, .9, .9), m); h -= m * .5; q = np.zeros((T, T)); w = (x1 - x0) / n
        for i in range(n): q += ret(x0 + i * w + .012, x0 + (i + 1) * w - .012, y0 + .02, y1 - .02)
        p[:] = mix(p, cor(.12, .17, .19) + .08 * (y1 - V[..., None]), q); vi = np.maximum(vi, q); as_ = np.where(q > 0, .08, as_); t = np.where(m > 0, 0, t); b = ret(x0 - .02, x1 + .02, y1, y1 + .025); p[:] = mix(p, cor(.8, .8, .78), b); h += b * .4
    if tipo == "a": jan(.20, .80, .28, .68, 3); m = ret(.62, .84, .74, .88); p = mix(p, cor(.86, .87, .86), m); q = ret(.64, .82, .765, .855) * (np.sin(V * 700) > 0); p = mix(p, cor(.35, .36, .36), q); h += m * .8; t = t * (1 - m)
    elif tipo == "b": jan(.12, .88, .20, .97, 4)
    else: jan(.26, .74, .28, .62, 2)
    l = ret(0, 1, .975, 1) + ret(0, 1, 0, .012); p = p * (1 - .16 * l[..., None]); return pronto(p, h, as_, t, vi)


def texturas():
    f = {}; r1, r2, r3 = ru(6, 1), ru(40, 2), ru(110, 3, 2)
    f["reboco"] = pronto(cor(.95, .95, .94) * (.965 + .035 * r1 + .02 * r3)[..., None], r3 * .25 + r2 * .15, .9, 1.0)
    m = np.clip((ru(5, 9) - .56) * 7, 0, 1); f["reboco_velho"] = pronto(mix(cor(.92, .91, .88) * (.95 + .05 * r1 + .03 * r3)[..., None], cor(.78, .74, .67), m * .28), r3 * .3 - m * .2, .93, 1 - m * .2)
    # tijolo de oito furos: fiadas de 20 cm em 2 m
    def fiada(nx, ny, desl, junta_, s):
        v = V * ny; l = np.floor(v); u = U * nx + desl * (l % 2); fu, fv = u % 1, v % 1; j = (fu < junta_ * nx / ny * 1.0) | (fv < junta_); rr = np.random.default_rng(s).random((ny, nx + 1)); return j.astype(float), rr[l.astype(int) % ny, np.floor(u).astype(int) % nx], fu, fv
    j, t, fu, fv = fiada(7, 10, .5, .09, 3); f["tijolo"] = pronto(mix(cor(.76, .43, .29) * (.88 + .20 * t)[..., None], cor(.70, .66, .60), j) * (.93 + .10 * r2)[..., None], (1 - j) * .5 + r3 * .2, .93, 0.0)
    j, t, fu, fv = fiada(10, 5, 0, 0, 5); on = np.abs(np.sin(U * np.pi * 10)); ab = fv; q = np.random.default_rng(6).random((5, 10))[np.floor(V * 5).astype(int), np.floor(U * 10).astype(int)]
    f["telha"] = pronto(cor(.72, .36, .23) * ((.62 + .4 * on) * (.86 + .20 * q) * (.82 + .3 * ab) * (.94 + .10 * r1))[..., None], on * 1.6 + ab * .5, .9, 0.0, forca=1.4)
    on = .5 + .5 * np.sin(U * 2 * np.pi * 11); f["ondulada"] = pronto(cor(.72, .71, .68) * ((.75 + .3 * on) * (.92 + .10 * r1))[..., None], on * 1.2, .95, .4)
    on = np.clip(np.sin(U * 2 * np.pi * 8) * 3, -1, 1) * .5 + .5; f["metalica"] = pronto(cor(.80, .82, .84) * ((.82 + .16 * on) * (.88 + .16 * r1))[..., None], on * .8, .42 + .2 * r1, .8)
    f["concreto"] = pronto(cor(.72, .71, .68) * (.91 + .07 * r1 + .08 * r3)[..., None], r3 * .25 + r2 * .1, .93, .55)
    rp = (V * 22) % 1; m = ret(.05, .95, .04, .96) * (1 - ret(.485, .515, 0, 1)); f["veneziana"] = pronto(cor(.92, .92, .92) * (1 - m * (.42 * (rp < .3)))[..., None], .6 - m * .5 + m * rp * .6, .6, 1.0)
    c, h, a, vi = esquadria(2); f["aluminio"] = pronto(c, h, a, (1 - vi) * .9, vi)
    alm = np.maximum.reduce([ret(.12, .46, .08, .42), ret(.54, .88, .08, .42), ret(.12, .46, .5, .92), ret(.54, .88, .5, .92)]); mc = ret(.84, .9, .5, .53); vv = 0.86 + .1 * np.sin(U * 90 + 6 * r1) * r2; c = cor(.9, .9, .9) * (vv - .14 * (alm - gaussian_filter(alm, 5)))[..., None]; f["porta"] = pronto(mix(c, cor(.8, .78, .7), mc), .5 - gaussian_filter(alm, 3) * .4 + mc, .55, 1 - mc)
    rp = (U * 14) % 1; m = ret(.02, .98, .03, .97); f["portao"] = pronto(cor(.9, .9, .9) * (.82 + .18 * (rp > .12) * m + .02 * r1)[..., None], (rp > .12) * .5 * m, .5, 1.0)
    rp = (V * 20) % 1; f["enrolar"] = pronto(suja(cor(.88, .89, .9) * (.66 + .34 * np.sin(rp * np.pi) ** .5)[..., None] * (.92 + .1 * r1)[..., None], .2), np.sin(rp * np.pi) * .8, .45, 1.0)
    c, h, a, vi = esquadria(1, cx=(.82, .83, .84)); pr = ((V * 5) % 1 > .82) & (V > .3); it = np.random.default_rng(8).random((5, 14, 3))[np.floor(V * 5).astype(int), np.floor(U * 14).astype(int)]; al = np.random.default_rng(9).random((5, 14))[np.floor(V * 5).astype(int), np.floor(U * 14).astype(int)]; pro = (V > .3) & ((V * 5) % 1 > 1 - .25 - .5 * al) & ((U * 14) % 1 > .12); c = mix(c, .16 + it * .42, vi * pro * .75); c = mix(c, cor(.4, .33, .25), vi * pr * .8); f["vitrine"] = pronto(c, h, a, (1 - vi) * .5, vi)
    f["predio_a"], f["predio_b"], f["predio_c"] = predio("a", 21), predio("b", 22), predio("c", 23)
    fr = np.minimum((U * 2) % 1, 1 - (U * 2) % 1) < .025; fr |= np.minimum((V * 2) % 1, 1 - (V * 2) % 1) < .02; f["predio_vidro"] = pronto(mix(cor(.20, .30, .34) * (.8 + .3 * np.random.default_rng(2).random((2, 2))[np.floor(V * 2).astype(int), np.floor(U * 2).astype(int)])[..., None], cor(.62, .65, .67), fr.astype(float)), fr * .5, np.where(fr, .4, .06), .3, (~fr).astype(float))
    fu, fv = (U * 4) % 1 - .5, (V * 4) % 1 - .5; b = (np.maximum(abs(fu), abs(fv)) < .36) & ~((abs(fu) < .07) | (abs(fv) < .07)); f["cobogo"] = pronto(mix(cor(.93, .92, .9) * (.9 + .12 * r1)[..., None], cor(.10, .10, .11), b.astype(float)), 1 - gaussian_filter(b.astype(float), 1.5), .85, 1 - b * 1.0)
    fu, fv = (U * 8) % 1, (V * 8) % 1; j = (fu < .04) | (fv < .04); a = np.hypot(abs(fu - .5) - .5, abs(fv - .5) - .5); d = ((abs(a - .33) < .055) | (np.hypot(fu - .5, fv - .5) < .10)); f["azulejo"] = pronto(mix(mix(cor(.95, .96, .97), cor(.14, .30, .60), d.astype(float)), cor(.7, .69, .66), j.astype(float)), 1 - j * .4, np.where(j, .8, .14), .35)
    # calçada portuguesa em ondas: 4 m por repetição
    on = np.sin(U * 2 * np.pi * 2) * .11 + V * 4; pr = ((on % 1) < .42); j, t, fu, fv = fiada(56, 56, .37, .16, 14); f["calcada"] = pronto(mix(mix(cor(.78, .76, .70), cor(.34, .33, .33), pr.astype(float)) * (.78 + .32 * t)[..., None], cor(.45, .43, .39), j * .7) * (.86 + .22 * r1)[..., None], (1 - j) * .4 + t * .1, .82, .1)
    f["meio_fio"] = pronto(cor(.78, .77, .73) * (.8 + .22 * r1 + .12 * r3)[..., None] * (1 - .3 * ((U % 1) < .015))[..., None], r3 * .3, .92, .6)
    f["chapisco"] = pronto(cor(.90, .89, .86) * (.84 + .20 * r3)[..., None], r3 * 1.3 + r2 * .5, .97, 1.0)
    # paralelepípedo: 2 m, fiadas irregulares
    j, t, fu, fv = fiada(10, 16, .5, .13, 18); dm = np.minimum.reduce([fu, 1 - fu, fv, 1 - fv]); al = np.clip(dm * 5, 0, 1) ** .5; f["paralelepipedo"] = pronto(mix(cor(.36, .355, .35), cor(.52, .50, .485) * (.72 + .5 * t)[..., None], al) * (.8 + .28 * r1 + .1 * r3)[..., None], al * 1.5 + t * .4, .80 - .14 * al, 0.0)
    pe = r3 * .6 + ru(200, 31, 1) * .4; tr = np.abs(ru(5, 33, 5) - .5) < .006; f["asfalto"] = pronto(cor(.215, .215, .22) * (.68 + .62 * pe)[..., None] * (1 - .35 * tr)[..., None], pe * .9 - tr * .6, .90, 0.0)
    fb = ru(90, 41, 2); f["grama"] = pronto(mix(mix(cor(.17, .25, .07), cor(.33, .40, .13), fb), cor(.42, .37, .18), np.clip((ru(7, 42) - .58) * 5, 0, .7)), fb * 1.6, .95, 0.0)
    sx = np.clip((ru(70, 45, 2) - .74) * 6, 0, 1); f["terra"] = pronto(mix(mix(cor(.50, .335, .215), cor(.60, .44, .30), ru(9, 46)) * (.84 + .14 * r1 + .16 * r3)[..., None], cor(.58, .49, .39), sx * .6), r2 * .7 + sx * .8, .96, 0.0)
    f["areia"] = pronto(cor(.86, .77, .60) * (.86 + .14 * r1 + .1 * r3)[..., None], r2 * .6 + .4 * np.sin(V * 2 * np.pi * 14 + 5 * r1), .95, 0.0)
    f["rocha"] = pronto(cor(.42, .39, .35) * (.55 + .8 * ru(9, 51, 5))[..., None], ru(9, 51, 5) * 5, .9, 0.0)
    ln = .5 + .5 * np.sin(U * 2 * np.pi * 6); f["canavial"] = pronto(mix(cor(.36, .25, .15), cor(.40, .50, .16), np.clip(ln * 1.5 - .3 + .4 * fb, 0, 1)) * (.8 + .3 * r1)[..., None], ln * 1.4 + fb, .95, 0.0)
    # calçada comum: placas de cimento de 1 m com junta, manchas e um remendo ou outro
    j, t, fu, fv = fiada(4, 4, 0, .022, 71); mp = np.clip((ru(6, 72) - .60) * 6, 0, 1); f["calcada_lisa"] = pronto(mix(cor(.71, .69, .65) * (.90 + .13 * t + .06 * r1 + .07 * r3)[..., None], cor(.42, .40, .36), np.clip(j * .75 + mp * .16, 0, 1)), (1 - j) * .4 + r3 * .3, .93, .85)
    c, h, a, vi = esquadria(2); on = .5 + .5 * np.sin(U * 2 * np.pi * 13 + 1.5 * r1); ab = (np.abs(U - .5) > .13) & (V > .08); f["cortina"] = pronto(mix(c, cor(.70, .68, .62) * (.55 + .45 * on)[..., None], vi * ab * .8), h, a, (1 - vi) * .9, vi)
    mp = np.clip((ru(3, 74, 5) - .50) * 4, 0, 1); f["laje"] = pronto(mix(cor(.76, .75, .72) * (.93 + .08 * r3)[..., None], cor(.52, .51, .48), mp * .5), r3 * .25, .94, .6)
    f["galvanizado"] = pronto(cor(.74, .76, .78) * (.86 + .2 * ru(22, 55, 2))[..., None], r3 * .05, .42, .9)
    ve = .5 + .5 * np.sin(U * 60 + 14 * ru(4, 57) + 3 * np.sin(V * 2 * np.pi)); f["madeira"] = pronto(cor(.50, .33, .20) * (.65 + .45 * ve + .1 * r3)[..., None] * (1 - .5 * ((V * 5) % 1 < .02))[..., None], ve * .3, .7, .5)
    f["pintado"] = pronto(cor(.96, .96, .96) * (.95 + .05 * r1)[..., None], r3 * .04, .38, 1.0)
    return f


def fotografadas(f):
    """Troca as superfícies desenhadas por fotos CC0, com a mesma cor média e o mesmo papel da tinta (alfa)."""
    def uma(n, nome, media, contraste=1.0, tinta=0.0, cinza=0.0, rel=1.0, asp=0.0):
        c, v, s, h = F.foto(nome, T, media, contraste, cinza); f[n] = (np.clip(np.dstack([c, np.full((T, T), tinta)]) * 255, 0, 255).astype("u1"), np.clip(np.dstack([(v - .5) * rel + .5, np.clip(s + asp, .05, 1), np.zeros((T, T))]) * 255, 0, 255).astype("u1"))
    uma("reboco", "white_plaster_02", (.95, .95, .94), .45, 1.0, .9, .7, .15); uma("reboco_velho", "white_rough_plaster", (.90, .885, .85), .75, .85, .2, .8, .1); uma("tijolo", "brick_wall_006", (.70, .42, .30), .9); uma("telha", "clay_roof_tiles_02", (.60, .31, .20), .85)
    uma("concreto", "concrete_wall_008", (.70, .69, .66), 1.0, .55, .7); uma("laje", "concrete_wall_008", (.72, .71, .68), 1.2, .6, .5); uma("chapisco", "rough_plaster_03", (.88, .87, .84), .55, 1.0, .85, .9); uma("calcada_lisa", "concrete_pavement_02", (.66, .64, .60), 1.0)
    uma("asfalto", "asphalt_01", (.25, .25, .255), .9, 0, .8); uma("paralelepipedo", "cobblestone_floor_08", (.44, .425, .41), .9); uma("grama", "leafy_grass", (.29, .33, .14), .9); uma("terra", "red_dirt_mud_01", (.47, .31, .20), .8); uma("areia", "aerial_beach_01", (.80, .72, .57), .8); uma("rocha", "rock_face_03", (.45, .41, .36), .9)


SOLO = [("asphalt_01", (.245, .245, .25), .9, .85, 1.0), ("asphalt_02", (.30, .30, .295), .9, .7, 1.0), ("leafy_grass", (.29, .33, .14), .95, 0, 1.0), ("withered_grass", (.45, .39, .24), 1.0, 0, 1.0), ("red_dirt_mud_01", (.47, .31, .20), .85, 0, 1.0), ("brown_mud_02", (.27, .20, .14), .9, 0, 1.0),
        ("aerial_beach_01", (.80, .72, .57), .9, .3, .9), ("rock_face_03", (.45, .41, .36), .95, .4, 1.0), ("rock_boulder_dry", (.58, .55, .50), .9, 0, 1.0), ("rocky_trail", (.48, .43, .37), .95, 0, 1.0), ("cobblestone_floor_08", (.44, .425, .41), .95, 0, 1.0), None]


def solo():
    """O que fica debaixo do carro, em 1024: cor com a altura no alfa (mistura entre pisos) e relevo com a aspereza."""
    N = 1024; A = np.zeros((N * 3, N * 4, 4), "u1"); B = np.zeros((N * 3, N * 4, 3), "u1")
    for i, q in enumerate(SOLO):
        if q: c, v, s, h = F.foto(q[0], N, q[1], q[2], q[3])
        else:                                                                # canavial: leiras de terra com a palha verde em cima, 6 por repetição
            c0, v0, s0, h0 = F.foto("farm_soil", N, (.33, .23, .15), .8); c1, v1, s1, h1 = F.foto("leafy_grass", N, (.36, .42, .15), 1.0); x = np.arange(N) / N; on = np.sin(x * 2 * np.pi * 6)[None].repeat(N, 0); k = np.clip(on * 1.6 + (h1 - .5) * 2.2, 0, 1)[..., None]; c = c0 * (1 - k) + c1 * k; v = v0 * (1 - k) + v1 * k; v = np.dstack([v[..., 0] - .28 * np.cos(x * 2 * np.pi * 6)[None], v[..., 1]]); s = s0 * (1 - k[..., 0]) + s1 * k[..., 0]; h = np.clip(on * .35 + .5 + (h1 - .5) * .3, 0, 1)
        y, X = i // 4 * N, i % 4 * N; A[y:y + N, X:X + N] = np.clip(np.dstack([c, h]) * 255, 0, 255); B[y:y + N, X:X + N] = np.clip(np.dstack([v, s]) * 255, 0, 255)
    d = SAIDA / "texturas"; Image.fromarray(A).save(d / "solo_cor.png", compress_level=6); Image.fromarray(B).save(d / "solo_relevo.png", compress_level=6)
    for n in ("cor", "relevo"):                                              # mesma importação das outras, com outra divisão
        t = (d / f"{n}.png.import").read_text(encoding="utf8"); o = d / f"solo_{n}.png.import"
        if not o.exists(): import re; t = re.sub(r"(?s)\[remap\].*?\[deps\]", "[remap]\n\nimporter=\"2d_array_texture\"\ntype=\"CompressedTexture2DArray\"\n\n[deps]", t).replace(f"texturas/{n}.png", f"texturas/solo_{n}.png"); t = re.sub(r"dest_files=.*\n", "", t); o.write_text(t.replace("slices/horizontal=8", "slices/horizontal=4").replace("slices/vertical=11", "slices/vertical=3"), encoding="utf8")


_f = {}


def fonte(t):
    if t not in _f:
        _f[t] = ImageFont.truetype(str(FONTE), t)
        try: _f[t].set_variation_by_axes([min(max(t, 14), 32), 750] if len(_f[t].get_variation_axes()) > 1 else [750])
        except OSError: pass
    return _f[t]


def escreve(d, cx, cy, txt, tam, cor_, larg):
    while tam > 8 and d.textlength(txt, font=fonte(tam)) > larg: tam -= 2
    d.text((cx, cy), txt, font=fonte(tam), fill=cor_, anchor="mm")


def letreiros(k):
    im = Image.new("RGB", (T, T)); d = ImageDraw.Draw(im)
    for i in range(4):
        t, f, c, l = LETREIROS[k * 4 + i]; y = i * 128; d.rectangle([0, y, T, y + 128], f); e = (k * 4 + i) % 5
        if e == 1: d.rectangle([8, y + 8, T - 9, y + 119], outline=c, width=4)
        if e == 2: d.rectangle([0, y, 18, y + 128], c); d.rectangle([T - 18, y, T, y + 128], c)
        if e == 3: d.rectangle([0, y + 112, T, y + 128], c)
        escreve(d, T / 2, y + 50, t, 74, c, T - 64); escreve(d, T / 2, y + 95 - 3 * (e == 3), l, 28, c, T - 80)
    return np.asarray(im)


def placas(k):
    im = Image.new("RGB", (T, T), "#8b9094"); d = ImageDraw.Draw(im)
    for i in range(16):
        if k * 16 + i >= len(PLACAS): break
        n = PLACAS[k * 16 + i]; x, y = i % 4 * 128, i // 4 * 128; c = (x + 64, y + 64); B = lambda m, f, **a: d.ellipse([x + m, y + m, x + 128 - m, y + 128 - m], f, **a)
        lo = lambda m, f: d.polygon([(x + 64, y + m), (x + 128 - m, y + 64), (x + 64, y + 128 - m), (x + m, y + 64)], f)
        def seta(pts, cor_="#111", w=11): d.line([(x + a, y + b) for a, b in pts], cor_, w, joint="curve")
        if n == "pare": a = [(x + 64 + 62 * np.cos(q), y + 64 + 62 * np.sin(q)) for q in np.pi / 8 + np.arange(8) * np.pi / 4]; b = [(x + 64 + 56 * np.cos(q), y + 64 + 56 * np.sin(q)) for q in np.pi / 8 + np.arange(8) * np.pi / 4]; d.polygon(a, "#fff"); d.polygon(b, "#c4161c"); escreve(d, *c, "PARE", 44, "#fff", 104)
        elif n.isdigit(): B(2, "#c4161c"); B(16, "#fff"); escreve(d, c[0], c[1] - 6, n, 58, "#111", 80); escreve(d, c[0], c[1] + 30, "km/h", 18, "#111", 60)
        elif n in ("estacionar", "nao_estacionar", "retorno", "sentido"):
            B(2, "#c4161c"); B(16, "#fff")
            if n == "estacionar" or n == "nao_estacionar": escreve(d, *c, "E", 74, "#111", 80)
            elif n == "retorno": seta([(44, 92), (44, 52), (54, 40), (74, 40), (84, 52), (84, 78)]); d.polygon([(x + 68, y + 74), (x + 100, y + 74), (x + 84, y + 96)], "#111")
            else: seta([(64, 96), (64, 50)]); d.polygon([(x + 46, y + 54), (x + 82, y + 54), (x + 64, y + 30)], "#111")
            if n == "nao_estacionar": d.line([(x + 28, y + 28), (x + 100, y + 100)], "#c4161c", 13)
        elif n == "preferencia": d.polygon([(x + 2, y + 10), (x + 126, y + 10), (x + 64, y + 122)], "#c4161c"); d.polygon([(x + 26, y + 24), (x + 102, y + 24), (x + 64, y + 94)], "#fff")
        elif n in ("br", "pn"): d.rounded_rectangle([x + 6, y + 6, x + 122, y + 122], 22, "#fff"); d.rounded_rectangle([x + 13, y + 13, x + 115, y + 115], 17, "#111" if n == "br" else "#1c4f9c"); escreve(d, c[0], c[1] - 18, "BR" if n == "br" else "PN", 34, "#fff", 80); escreve(d, c[0], c[1] + 20, "932" if n == "br" else "015", 46, "#fff", 90)
        elif n == "km": d.rectangle([x + 20, y, x + 108, y + 128], "#0b6b3a"); escreve(d, c[0], c[1] - 24, "km", 34, "#fff", 80); escreve(d, c[0], c[1] + 20, "932", 44, "#fff", 80)
        elif n.startswith("marcador"):
            d.rectangle([x, y, x + 128, y + 128], "#f3c200"); s = 1 if n[-1] == "d" else -1; d.polygon([(c[0] - 44 * s, y + 8), (c[0] - 4 * s, y + 8), (c[0] + 46 * s, y + 64), (c[0] - 4 * s, y + 120), (c[0] - 44 * s, y + 120), (c[0] + 6 * s, y + 64)], "#111")
        else:
            lo(1, "#111"); lo(7, "#f3c200")
            if n == "lombada": d.chord([x + 34, y + 46, x + 94, y + 100], 180, 360, "#111"); d.rectangle([x + 26, y + 73, x + 102, y + 79], "#111")
            elif n in ("curva_d", "curva_e"): s = 1 if n[-1] == "d" else -1; seta([(64 - 8 * s, 96), (64 - 8 * s, 66), (64 + 12 * s, 48)]); d.polygon([(c[0] + 2 * s, y + 38), (c[0] + 30 * s, y + 36), (c[0] + 22 * s, y + 62)], "#111")
            elif n == "rotatoria": d.arc([x + 38, y + 38, x + 90, y + 90], 20, 320, "#111", 11); d.polygon([(x + 78, y + 40), (x + 102, y + 48), (x + 82, y + 66)], "#111")
            elif n == "declive": d.polygon([(x + 34, y + 50), (x + 34, y + 84), (x + 94, y + 84)], "#111")
            elif n == "ponte": d.line([(x + 50, y + 34), (x + 50, y + 94)], "#111", 9); d.line([(x + 78, y + 34), (x + 78, y + 94)], "#111", 9)
            elif n == "pista_molhada": seta([(50, 92), (44, 80), (54, 70), (46, 60)], w=6); seta([(80, 92), (74, 80), (84, 70), (76, 60)], w=6); d.rounded_rectangle([x + 44, y + 34, x + 84, y + 56], 5, "#111")
            elif n == "escola": d.ellipse([x + 50, y + 32, x + 64, y + 46], "#111"); d.ellipse([x + 72, y + 42, x + 84, y + 54], "#111"); d.line([(x + 57, y + 46), (x + 57, y + 74)], "#111", 12); d.line([(x + 78, y + 54), (x + 78, y + 76)], "#111", 10); seta([(57, 74), (48, 94)], w=7); seta([(57, 74), (68, 94)], w=7)
    return np.asarray(im)


def paineis(k, PAINEIS=PAINEIS):
    im = Image.new("RGB", (T, T), "#0a5f35"); d = ImageDraw.Draw(im)
    for i in range(2):
        L = PAINEIS[k * 2 + i]; y = i * 256; d.rectangle([0, y, T, y + 256], "#0a6238"); d.rounded_rectangle([8, y + 8, T - 9, y + 247], 18, outline="#fff", width=5); n = len(L)
        for j, (a, b) in enumerate(L):
            cy = y + 128 + (j - (n - 1) / 2) * 92
            if b in ("↑", "→"):
                escreve(d, 220, cy, a, 58, "#fff", 340); p = np.array([[-9, 34], [-9, -4], [-28, -4], [0, -36], [28, -4], [9, -4], [9, 34]], float); p = p if b == "↑" else np.stack([-p[:, 1], p[:, 0]], 1); d.polygon([(440 + u, cy + v) for u, v in p], "#fff")
            elif b:
                tm = 54
                while d.textlength(a, font=fonte(tm)) > T - 96 - d.textlength(b, font=fonte(46)): tm -= 2
                d.text((36, cy), a, font=fonte(tm), fill="#fff", anchor="lm"); d.text((T - 34, cy), b, font=fonte(46), fill="#fff", anchor="rm")
            else: escreve(d, T / 2, cy, a, 66, "#fff", T - 60)
    return np.asarray(im)


def outdoors(k):
    im = Image.new("RGB", (T, T)); d = ImageDraw.Draw(im)
    for i in range(2):
        a, b, f, c = OUTDOORS[k * 2 + i]; y = i * 256; d.rectangle([0, y, T, y + 256], f); r = np.random.default_rng(k * 2 + i)
        for q in range(7): u = r.integers(0, T); w = r.integers(20, 90); m = tuple(int(int(f[j:j + 2], 16) * .82 + int(c[j:j + 2], 16) * .18) for j in (1, 3, 5)); d.polygon([(u, y), (u + w, y), (u + w - 90, y + 256), (u - 90, y + 256)], m)
        escreve(d, T / 2, y + 105, a, 84, c, T - 44); escreve(d, T / 2, y + 180, b, 38, c, T - 60)
    return np.asarray(im)


def folhas():
    """Atlas de folhagem 1024x1024 com recorte: 4 quadros grandes. Só cor e recorte; a luz atravessa no desenho do jogo."""
    N = 1024; im = Image.new("RGBA", (N * 2, N * 2), (60, 80, 30, 0)); d = ImageDraw.Draw(im); r = np.random.default_rng(77); q = N
    def folha(x, y, a, L, w, c):
        t = np.linspace(0, 1, 9); u = np.array([np.cos(a), np.sin(a)]); v = np.array([-u[1], u[0]]); p = np.array([x, y]) + u * t[:, None] * L; l = v * (np.sin(np.pi * t ** .8) * w)[:, None]; d.polygon([tuple(z) for z in np.vstack([p + l, (p - l)[::-1]])], c); d.line([tuple(p[0]), tuple(p[-1])], tuple(int(z * .8) for z in c[:3]) + (255,), 2)
    # 0: folha de coqueiro, uma palma na horizontal
    d.line([(10, q / 2), (q - 30, q / 2)], (120, 118, 50, 255), 13)
    for i in range(92):
        x = 60 + i * (q - 110) / 92; L = 430 * np.sin(np.pi * min(.08 + i / 92 * .95, 1)) ** .55 + 30
        for s in (1, -1): g_ = int(r.integers(-16, 16)); folha(x, q / 2, s * (1.02 - .35 * i / 92 + r.normal() * .05), L * (.92 + .12 * r.random()), 9.5, (118 + g_, 150 + g_, 58, 255))
    # 1: ramo de folhas largas (mangueira, oiti)
    for i in range(420):
        a = r.random() * 6.28; rr = np.sqrt(r.random()) * q * .40; e = .55 + .45 * r.random(); folha(q + q / 2 + rr * np.cos(a), q / 2 + rr * np.sin(a), a + r.normal() * .8, 92, 15, (int(96 * e + 40), int(130 * e + 44), int(44 * e + 20), 255))
    # 2: florada (ipê, flamboyant): cor vem da tinta
    for i in range(430):
        a = r.random() * 6.28; rr = np.sqrt(r.random()) * q * .42; x, y = q / 2 + rr * np.cos(a), q + q / 2 + rr * np.sin(a); e = int(150 + 105 * r.random()); z = 13 + 9 * r.random()
        for k in range(4): b = a + k * 1.57; d.ellipse([x + 9 * np.cos(b) - z * .6, y + 9 * np.sin(b) - z * .6, x + 9 * np.cos(b) + z * .6, y + 9 * np.sin(b) + z * .6], (e, e, e, 255))
    # 3: cana e capim, de baixo para cima
    for i in range(120):
        dx = float(np.clip(r.normal() * .17, -.36, .36)); x = q * 1.5 + dx * q; L = q * (.55 + .4 * r.random()) * (1 - 1.1 * abs(dx)); a = -np.pi / 2 + dx * .9 + r.normal() * .10; e = .6 + .5 * r.random(); c = (int(138 * e), int(162 * e), int(70 * e), 255); d.line([(x, 2 * q), (x + np.cos(a) * L * .55, 2 * q + np.sin(a) * L * .55)], (int(128 * e), int(120 * e), int(62 * e), 255), 9)
        for k in range(6): b = a + (1 if k % 2 else -1) * (.25 + .5 * r.random()); s0 = L * (.15 + .5 * r.random()); xx = x + np.cos(a) * s0; k_ = min(1.0, max((min(xx - q, 2 * q - xx) - 24) / (L * .42), .05)); folha(xx, 2 * q + np.sin(a) * s0, b, L * .42 * k_, 8, c)
    for x0, y0, k in ((0, q, 0), (q, q, 1)):                                  # cada quadro fica no seu quarto
        m = Image.new('L', im.size, 255); ImageDraw.Draw(m).rectangle([q - 14, q, q + 14, 2 * q], 0); im.paste((60, 80, 30, 0), (0, 0), Image.eval(m, lambda v: 255 - v)) if k == 0 else None
    im = im.resize((N, N), Image.LANCZOS); a = np.asarray(im).astype(float); al = a[..., 3:] / 255; pre = np.dstack([gaussian_filter(a[..., k] * al[..., 0], 6) for k in range(3)]); w = gaussian_filter(al[..., 0], 6)[..., None]; c = np.where(al > .95, a[..., :3], pre / np.maximum(w, 1e-3)); return Image.fromarray(np.dstack([np.clip(c, 0, 255), a[..., 3]]).astype("u1"))


def gera():
    F.baixa(); f = texturas(); fotografadas(f); A = np.zeros((T * TOTAL // 8, T * 8, 4), "u1"); B = np.zeros_like(A); B[..., :2] = 128; B[..., 2] = 200
    def poe(i, a, b): y, x = i // 8 * T, i % 8 * T; A[y:y + T, x:x + T] = a; B[y:y + T, x:x + T] = b
    for n, (a, b) in f.items(): poe(C[n], a, b)
    liso = np.dstack([np.full((T, T), 128, "u1")] * 2 + [np.full((T, T), 110, "u1")]); z = np.zeros((T, T), "u1")
    for k in range(len(LETREIROS) // 4): poe(LETREIRO0 + k if k < 16 else 64 + k, np.dstack([letreiros(k), z]), np.dstack([liso, z + 90]))        # brilho .35: letreiro aceso à noite
    for k in range(2): poe(PLACA0 + k, np.dstack([placas(k), z]), np.dstack([liso, z]))
    for k in range(len(PAINEIS) // 2): poe(PAINEL0 + k, np.dstack([paineis(k), z]), np.dstack([liso, z]))
    L = destinos()[0]; L += [L[-1]] * (len(L) % 2); assert len(L) <= 32, len(L)
    for k in range(len(L) // 2): poe(PAINEL1 + k, np.dstack([paineis(k, L), z]), np.dstack([liso, z]))
    for k in range(len(OUTDOORS) // 2): poe(OUTDOOR0 + k, np.dstack([outdoors(k), z]), np.dstack([liso, z + 70]))
    d = SAIDA / "texturas"; d.mkdir(parents=True, exist_ok=True); Image.fromarray(A).save(d / "cor.png", optimize=False, compress_level=6); Image.fromarray(B).save(d / "relevo.png", compress_level=6); folhas().save(d / "folhas.png"); solo(); return A, B
