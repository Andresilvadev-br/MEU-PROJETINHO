"""folha.py saida colunas largura img...: junta imagens numa folha"""
import sys;from PIL import Image
o,c,w=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]);I=[Image.open(f).convert('RGB') for f in sys.argv[4:]];I=[i.resize((w,int(i.height*w/i.width)),3) for i in I];R=[I[k:k+c] for k in range(0,len(I),c)]
S=Image.new('RGB',(w*c,sum(max(i.height for i in r) for r in R)));y=0
for r in R:
    for k,i in enumerate(r):S.paste(i,(k*w,y))
    y+=max(i.height for i in r)
S.save(o)
