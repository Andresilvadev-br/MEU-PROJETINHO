"""folha.py saida.png colunas largura imagem...: junta vistas numa folha."""
import sys
from PIL import Image
o, c, w = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); I = [Image.open(f).convert("RGB") for f in sys.argv[4:]]; h = round(w * I[0].height / I[0].width); r = -(-len(I) // c); S = Image.new("RGB", (w * c, h * r))
for i, m in enumerate(I): S.paste(m.resize((w, h), Image.LANCZOS), (i % c * w, i // c * h))
S.save(o)
