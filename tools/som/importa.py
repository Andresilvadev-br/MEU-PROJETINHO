"""Transforma gravações reais de um motor em banco do jogo (.som), no lugar da bancada simulada.
Só use gravação sua ou com licença escrita que permita modificar e distribuir; anote a origem no campo "licenca".
  .tools/venv-studio/Scripts/python -X utf8 tools/som/importa.py gravacao.json game/audio/motores/<motor>.som
gravacao.json: {"licenca": "...", "autor": "...", "cil": 4, "pontos": [{"rpm": 2000, "map": 0.3, "escape": "a.wav", "cofre": "b.wav"}, ...]}
Precisa de rotação firme em cada WAV (3 s ou mais) e de todos os giros em todas as pressões de coletor (map, em bar): a grade tem de ficar completa."""
import hashlib, json, sys, wave, numpy as np; from pathlib import Path; from scipy.signal import resample_poly
sys.path.insert(0, str(Path(__file__).parent)); import psom
SR = 48000
def le(p):
    with wave.open(str(p)) as w:
        n = w.getsampwidth(); c = w.getnchannels(); b = w.readframes(w.getnframes()); sr = w.getframerate()
    if n == 2: x = np.frombuffer(b, "<i2") / 32768.
    elif n == 3: q = np.frombuffer(b, np.uint8).reshape(-1, 3).astype(np.int32); x = ((q[:, 0] | q[:, 1] << 8 | q[:, 2] << 16) << 8 >> 8) / 8388608.
    else: raise SystemExit(f"{p}: use WAV de 16 ou 24 bits")
    x = x.reshape(-1, c).mean(1); g = np.gcd(sr, SR); return resample_poly(x, SR // g, sr // g) if sr != SR else x
def ciclos(x, rpm):
    """Acha onde cada ciclo (duas voltas) começa: período pela autocorrelação perto do giro dito, depois cada ciclo casado com o anterior."""
    n0 = SR * 120. / rpm; y = x - x.mean(); L = int(min(len(y), n0 * 40)); F = np.fft.rfft(y[:L], 2 * L); ac = np.fft.irfft(abs(F) ** 2)[:L]; a, b = int(n0 * .93), int(n0 * 1.07); n = a + int(np.argmax(ac[a:b])); q = ac[n] / ac[0]
    if q < .35: raise SystemExit(f"{rpm} rpm: a gravação não repete no ritmo desse giro (semelhança {q:.2f}). Confira a rotação.")
    m = [int(np.argmax(abs(y[:n])))]; j = max(int(n * .012), 2); w = int(n * .5)
    while m[-1] + 2 * n + j + w < len(y) and len(m) < 40:
        r = y[m[-1]:m[-1] + w]; c = [np.dot(r, y[m[-1] + n + d:m[-1] + n + d + w]) for d in range(-j, j + 1)]; m.append(m[-1] + n - j + int(np.argmax(c)))
    if len(m) < 7: raise SystemExit(f"{rpm} rpm: gravação curta demais, só {len(m) - 1} ciclos")
    return np.array(m), q
def importa(ficha, dest):
    d = json.loads(Path(ficha).read_text(encoding="utf8")); base = Path(ficha).parent
    if not str(d.get("licenca", "")).strip() or not str(d.get("autor", "")).strip(): raise SystemExit("Falta dizer a licença e o autor da gravação.")
    rs = sorted({float(p["rpm"]) for p in d["pontos"]}); ms = sorted({float(p["map"]) for p in d["pontos"]}); G = {}
    for p in d["pontos"]:
        e = le(base / p["escape"]); c = le(base / p["cofre"]) if p.get("cofre") else e * .5; m, q = ciclos(e, p["rpm"]); n = min(len(e), len(c)); m = m[m < n - 16]; print(f"{p['rpm']:.0f} rpm, {p['map']} bar: {len(m) - 1} ciclos, semelhança {q:.2f}")
        # um microfone no cofre pega tudo junto: vai na admissão, e a combustão fica muda para não contar duas vezes
        G[rs.index(float(p["rpm"])), ms.index(float(p["map"]))] = {"escape": e[:n], "admissao": c[:n], "comb": np.zeros(n) + 1e-6 * np.sin(np.arange(n) * .05), "marca": m, "inf": {"imep": float(p.get("imep", 10 * p["map"]))}}
    if len(G) != len(rs) * len(ms) or len(rs) < 2 or len(ms) < 2: raise SystemExit(f"Grade incompleta: {len(rs)} giros x {len(ms)} pressões pedem {len(rs) * len(ms)} gravações (mínimo 2 x 2), vieram {len(G)}.")
    psom.grava(Path(dest), np.array(rs), np.array(ms), G, int(d["cil"]), hashlib.sha1(json.dumps(d, sort_keys=True).encode()).hexdigest()); print("gravado:", dest)
if __name__ == "__main__":
    if len(sys.argv) != 3: raise SystemExit(__doc__)
    importa(sys.argv[1], sys.argv[2])
