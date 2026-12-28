"""sobrepoe.py <id> <corpo> <carro> <vista> x0 y0 x1 y1 [escala] : fotografa o modelo com a câmera da foto real e monta foto | modelo | mistura no recorte pedido (pixels da foto)"""
import sys,json,subprocess,pathlib,numpy as np
ST=pathlib.Path(__file__).resolve().parents[2].as_posix()
from PIL import Image
sys.path[:0]=[ST+'/ferramentas'];from foto3 import cams,D
i,corpo,carro,v=sys.argv[1:5];x0,y0,x1,y1=map(int,sys.argv[5:9]);S=float(sys.argv[9]) if len(sys.argv)>9 else 2;W=f'{ST}/workspace/{i}/'
c=cams(carro)[v];R=np.array(c['R']);M=np.diag([1,-1,1]);foto=Image.open(D/c['foto']).convert('RGB');w,h=foto.size
# o estudo usa y para a esquerda; o Blender é destro: fotografa espelhado e desvira a imagem
r,u,f=R;x=-(M@r);y=M@u;z=-(M@f)
json.dump(dict(loc=(M@np.array(c['C'])).tolist(),rot=np.stack([x,y,z],1).tolist(),lens=c['f']*36/1280,cx=(w/2-c['uc']),cy=c['vc']-h/2),open(W+f'cam_{v if v in("tras","f34") else "n1"}.json','w'))
n=v if v in('tras','f34') else 'n1'
if '-n' not in sys.argv: subprocess.run(['bash','ferramentas/bancada/so_fora.sh',i,corpo,'0','ref_'+n],cwd=ST,stdout=subprocess.DEVNULL)
m=Image.open(W+f'foto_ref_{n}.png').convert('RGB').transpose(Image.FLIP_LEFT_RIGHT);t=Image.new('RGB',(w,h));t.paste(m,((w-1280)//2,(h-720)//2))
cr=lambda q:q.crop((x0,y0,x1,y1)).resize((int((x1-x0)*S),int((y1-y0)*S)),3)
a,b=cr(foto),cr(t);g=Image.blend(a,b,.5);o=Image.new('RGB',(a.width*(1 if '-v' in sys.argv else 2),a.height*(3 if '-v' in sys.argv else 2)))
P=[(0,0),(0,a.height),(0,2*a.height)] if '-v' in sys.argv else [(0,0),(a.width,0),(0,a.height)]
for q,p in zip((a,b,g),P):o.paste(q,p)
o.save(ST+'/workspace/v_s.png');o.save(f'{ST}/workspace/v_s_{v}.png');print(o.size)
