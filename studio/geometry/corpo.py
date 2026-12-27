"""A carroceria do carro em obra. Os geradores leem daqui, e não de um carro fixo: STUDIO_CORPO diz qual módulo usar.
X, Z e ZG levam uma posição do carro de referência (o Tairus) para o carro em obra: ao longo do carro, em altura e na tampa traseira.
Quem usa escreve a cota do Tairus; o carro novo só informa os pares em MX, MZ e MZG."""
import importlib, os
import numpy as np
B = importlib.import_module(os.environ.get("STUDIO_CORPO", "tairus_body"))
raw, body, L, FA, RA, RW = B.raw, B.body, B.L, B.FA, B.RA, B.RW
def dentro(x, y, z):
    """Profundidade para as peças internas. Em raw a cabine tem um piso logo abaixo dos vidros, que ali parece superfície e faz nascer forro
    no meio do ar; aqui a cabine desce 20 cm. Só muda o miolo (mais de 3 cm para dentro), nunca a superfície."""
    r = raw(x, y, z); p = B.upper.__defaults__[0]; s = lambda a, b, v: np.clip((v - a) / (b - a), 0, 1)
    u = B.upper(x, y, z, p - .20); fundo = s(-.020, -.050, u) * s(-.001, -.005, r)        # bem dentro da cabine a emenda pode quase tocar o zero (capô baixo): ali vale a cabine
    return r - np.maximum(r - u - .012, 0) * np.maximum(s(-.030, -.045, r), fundo) * s(p - .17, p - .10, z)
def mapa(pares):
    if not pares: return lambda v: v
    a, b = np.array(pares, float).T
    return lambda v: np.where(np.asarray(v) < a[0], v - a[0] + b[0], np.where(np.asarray(v) > a[-1], v - a[-1] + b[-1], np.interp(v, a, b)))[()]
X, Z, ZG = mapa(getattr(B, "MX", 0)), mapa(getattr(B, "MZ", 0)), mapa(getattr(B, "MZG", getattr(B, "MZ", 0)))
SY = getattr(B, "SY", 1.)          # largura da cabine em relação ao Tairus
