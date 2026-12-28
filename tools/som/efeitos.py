"""Sons avulsos do carro (portas, tampas, chaves, freio de mão, limpador, vidro, buzina, pancada), feitos do zero por síntese modal. Sem gravação de terceiros.
Cada som tem várias tomadas (nome.wav, nome_2.wav, nome_3.wav): o jogo sorteia, para duas batidas de porta nunca saírem iguais.
  .tools/venv-studio/Scripts/python -X utf8 tools/som/efeitos.py"""
import sys, wave, numpy as np; from pathlib import Path; from scipy.signal import butter, sosfilt, fftconvolve
SR = 48000; OUT = Path(__file__).resolve().parents[2] / "game/audio"; R = np.random.default_rng(71)
T = lambda s: np.arange(int(s * SR)) / SR
def bp(x, lo=None, hi=None, o=2):
    if lo and hi: s = butter(o, [lo, hi], "band", fs=SR, output="sos")
    else: s = butter(o, lo or hi, "high" if lo else "low", fs=SR, output="sos")
    return sosfilt(s, x)
def ru(s, lo=None, hi=None, o=2): return bp(R.normal(size=int(s * SR)), lo, hi, o)
def pulso(ms):
    """Força de um toque: meia onda. Quanto mais mole a borracha, mais longo o pulso e menos agudo passa."""
    n = max(int(ms * SR / 1000), 2); return np.sin(np.pi * np.arange(n) / n) ** 2
def chapa(dur, f0, n, perda, bate, brilho=1.0):
    """Painel de chapa: modos espalhados como numa placa, agudos morrendo antes. perda = fração de energia por radiano (carro forrado ~0.05)."""
    t = T(dur); y = np.zeros(len(t)); f = f0 * (1 + np.arange(n) * R.uniform(.55, .85, n)) * R.uniform(.94, 1.06, n); a = R.normal(size=n) / (1 + (f / (900 * brilho)) ** 1.3)
    for fi, ai in zip(f, a):
        if fi < SR * .4: y += ai * np.exp(-np.pi * fi * perda * (1 + fi / 2600) * t) * np.sin(2 * np.pi * fi * t)
    y = fftconvolve(y, pulso(bate))[:len(t)]; return y / max(abs(y).max(), 1e-9)
def metal(dur, fs, tau, bate=.25):
    t = T(dur); y = sum(R.uniform(.5, 1) * np.exp(-t / (tau * (2200 / f) ** .5)) * np.sin(2 * np.pi * f * R.uniform(.97, 1.03) * t + R.uniform(0, 6)) for f in fs); y = fftconvolve(y, pulso(bate))[:len(t)]; return y / max(abs(y).max(), 1e-9)
def trinco(g=1.0): return metal(.09, [1750, 2480, 3370, 4650, 6120], .006 * g) * .8 + metal(.09, [620, 940], .009) * .5
def ar(dur, tau, hi): t = T(dur); return ru(dur, 50, hi) * np.exp(-t / tau) * np.minimum(t / .004, 1) / 2.2
def junta(partes, s):
    y = np.zeros(int(s * SR))
    for t0, x, g in partes: i = int(max(t0, 0) * SR); n = min(len(x), len(y) - i); y[i:i + n] += x[:n] * g if n > 0 else 0
    f = int(.02 * SR); y[-f:] *= np.linspace(1, 0, f); return y
def grava(nome, y, pico, tomada=1):
    y = np.asarray(y); y = np.tanh(y / abs(y).max() * 1.15); y = y / abs(y).max() * pico; p = OUT / (nome + ("" if tomada == 1 else f"_{tomada}") + ".wav")
    with wave.open(str(p), "wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((y * 32767).astype("<i2").tobytes())
def laco(x, f=.2): n = int(f * SR); w = np.linspace(0, 1, n); y = x[:-n].copy(); y[:n] = y[:n] * np.sqrt(w) + x[-n:] * np.sqrt(1 - w); return y
j = lambda a, b: R.uniform(a, b)

def porta_fecha(): return junta([(0, trinco(), .30 * j(.8, 1.2)), (.006, chapa(.5, 62, 26, .10, 5.5), 1.0), (.006, chapa(.4, 118, 30, .07, 2.4), .34), (.004, ar(.3, .045, 380), .55), (.019 + j(0, .005), trinco(1.3), .42), (.030, chapa(.4, 210, 24, .06, 1.2), .10), (.055 + j(0, .01), chapa(.3, 95, 12, .12, 3), .13)], .62)
def porta_abre(): return junta([(0, metal(.1, [880, 1420, 2350], .012), .5), (.028 + j(0, .008), trinco(), .9), (.036, chapa(.35, 105, 20, .10, 3), .42), (.05, ar(.3, .07, 900), .20), (.16, ru(.35, 300, 1500) * np.sin(np.pi * T(.35) / .35) ** 2, .02)], .6)
def capo_fecha(): return junta([(0, chapa(.9, 48, 40, .035, 3.2, 1.6), 1), (.005, trinco(1.6), .6), (.004, ar(.4, .06, 420), .5), (.045 + j(0, .012), chapa(.6, 90, 30, .04, 2, 1.5), .3), (.05, trinco(), .22)], 1.0)
def capo_abre(): return junta([(0, trinco(1.4), .8), (.012, chapa(.4, 130, 24, .05, 1.5, 1.4), .5), (.22 + j(0, .04), metal(.15, [410, 760, 1330, 2100], .02), .35), (.27, chapa(.4, 100, 20, .06, 3), .22)], .8)
def mala_fecha(): return junta([(0, chapa(.7, 54, 34, .06, 4.2, 1.2), 1), (.004, ar(.45, .075, 300), .8), (.012, trinco(1.4), .5), (.034 + j(0, .008), trinco(), .3)], .85)
def tecla(f, tau, corpo): return junta([(0, metal(.06, [f, f * 1.62, f * 2.5], tau, .15), .7), (0, metal(.06, [corpo, corpo * 1.8], .006, .5), .8), (0, ru(.03, 2500, 9000) * np.exp(-T(.03) / .0015) / 3, .25)], .1)
def botao(): return junta([(0, tecla(2300 * j(.95, 1.05), .003, 520), 1), (.045 + j(0, .02), tecla(2900 * j(.95, 1.05), .002, 700), .45)], .16)
def cambio(): return junta([(0, chapa(.25, 140, 14, .14, 2.5), .9), (0, metal(.1, [780, 1260, 2050], .007, .5), .5), (.035 + j(0, .01), metal(.08, [1100, 1900], .005, .4), .35)], .3)
def freio_mao():
    p = []; t = .0
    for i in range(9): p.append((t, junta([(0, metal(.07, [1380, 2240, 3400, 5100], .005), 1), (0, chapa(.12, 190, 12, .12, 1.0), .45)], .13), .55 + .05 * i + j(-.08, .08))); t += .042 + .004 * i + j(-.004, .004)
    return junta(p + [(t, chapa(.25, 95, 12, .12, 3), .25)], .75)
def cinto(): return junta([(0, ru(.42, 900, 5200) * np.sin(np.pi * T(.42) / .42) ** .7 * (1 + .6 * np.sin(2 * np.pi * 46 * T(.42))) / 6, .30), (.40, metal(.12, [1650, 2950, 4300, 6700], .009), .9), (.403, metal(.1, [520, 830], .010, .5), .7)], .62)
def limpador():
    d = 1.3; t = T(d); y = np.zeros(len(t))
    for a in (0., .65):                                                       # ida e volta; a borracha vira no fim do curso
        k = np.clip((t - a) / .58, 0, 1); v = np.sin(np.pi * k) * ((t >= a) & (t < a + .58)); y += ru(d, 500, 3800) / 3 * v ** 1.5 * .5 + ru(d, 120, 420) / 3 * v * .5 + .10 * np.sin(2 * np.pi * np.cumsum(330 + 90 * v) / SR) * v ** 3 * (1 + .5 * np.sin(2 * np.pi * 27 * t))
    motor = .10 * np.sin(2 * np.pi * 92 * t) + .05 * np.sin(2 * np.pi * 276 * t); y += motor * np.minimum(np.minimum(t / .03, (d - t) / .03), 1)
    return y + junta([(.60, chapa(.2, 160, 10, .16, 3), .30), (1.24, chapa(.05, 150, 10, .16, 3), .25)], d)
def vidro():
    t = T(2.2); w = 2 * np.pi * np.cumsum(118 * (1 + .012 * np.sin(2 * np.pi * 2.1 * t) + .004 * np.cumsum(R.normal(size=len(t))) / SR ** .5)) / SR; y = sum(a * np.sin(k * w + p) for k, a, p in ((1, .5, 0), (2, .8, 1), (3, .35, 2), (6, .30, .5), (11, .12, 3), (12, .22, 1), (24, .05, 2)))
    return laco(y * .5 + ru(2.2, 700, 4200) / 3 * (.35 + .1 * np.sin(w / 4)) + ru(2.2, 90, 300) / 3 * .3)
def vidro_fim(): return junta([(0, chapa(.3, 88, 14, .13, 6), 1), (.01, metal(.08, [640, 1080], .008, 1.), .15)], .32)
def buzina():
    t = T(1.4); y = 0                                                          # dois discos: a corneta reforça de 1,8 a 3,5 kHz
    for f, g in ((422., 1.), (508., .85)):
        w = 2 * np.pi * f * (1 + .0012 * np.sin(2 * np.pi * 5.3 * t)) * t; y = y + g * sum(np.sin(k * w + k * k * .3) * (1 / k ** .55) * (1 + 2.2 * np.exp(-((k * f - 2500) / 900) ** 2)) / (1 + (k * f / 5200) ** 4) for k in range(1, 18))
    return laco(y, .2)
def pancada(): return junta([(0, chapa(1.1, 38, 46, .035, 4, 2.0), 1), (0, chapa(.6, 160, 44, .03, 1.1, 3.0), .5), (.002, ar(.6, .09, 600), .8), (.012 + j(0, .02), ru(.6, 1500, 8000) * np.exp(-T(.6) / .055) / 3, .35)] + [(j(.06, .5), metal(.2, [j(1400, 5200) for _ in range(4)], .02), j(.03, .12)) for _ in range(14)], 1.25)

LISTA = {"porta_fecha": (porta_fecha, .85, 4), "porta_abre": (porta_abre, .5, 3), "capo_fecha": (capo_fecha, .9, 3), "capo_abre": (capo_abre, .5, 2), "mala_fecha": (mala_fecha, .85, 3), "seta_on": (lambda: tecla(1950, .004, 640), .42, 1), "seta_off": (lambda: tecla(1480, .004, 510), .36, 1), "botao": (botao, .35, 3), "cambio": (cambio, .5, 3), "freio_mao": (freio_mao, .5, 3), "cinto": (cinto, .4, 3),
         "limpador": (limpador, .32, 3), "vidro_loop": (vidro, .33, 1), "vidro_fim": (vidro_fim, .4, 2), "buzina_loop": (buzina, .6, 1), "batida": (pancada, .95, 4)}
if __name__ == "__main__":
    for n, (f, pico, k) in LISTA.items():
        for i in range(1, k + 1): grava(n, f(), pico, i)
        print(n, k)
