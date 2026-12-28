"""quem.py <obra> px,py,pz:ax,ay,az:fov u,v ... : que peça aparece em cada ponto da foto (u,v de 0 a 1), câmera nas medidas do jogo."""
import numpy as np, sys
ob,cam=sys.argv[1:3]; p,a,fov=cam.split(':'); S=lambda s:(lambda q:np.array([2.1665+q[2],-q[0],q[1]]))([float(v) for v in s.split(',')]); o=S(p); f=S(a)-o; f/=np.linalg.norm(f)
r=np.cross([0,0,1.],f); r/=np.linalg.norm(r); up=np.cross(f,r); T=np.tan(np.radians(float(fov)/2)); P=[]
import os
for n in ('exterior','batentes','interior','cabine','tampas','enginebay'):
    D=np.load(f'workspace/{ob}/{n}.npz',allow_pickle=True)
    for k in D.keys():
        if k.endswith('.v'): P.append((n[:4],k[:-2],D[k][D[k[:-1]+'f']]))
for s in sys.argv[3:]:
    u,v=map(float,s.split(',')); d=f+r*(2*u-1)*T*16/9+up*(1-2*v)*T; d/=np.linalg.norm(d); R=[]
    for n,k,t in P:
        e1,e2=t[:,1]-t[:,0],t[:,2]-t[:,0]; h=np.cross(d,e2); q=(e1*h).sum(1); q[np.abs(q)<1e-14]=np.inf; g=o-t[:,0]; a_=(g*h).sum(1)/q; c=np.cross(g,e1); b=(c@d)/q; w=(e2*c).sum(1)/q
        for j in np.where((a_>=0)&(b>=0)&(a_+b<=1)&(w>.02))[0]: R.append((round(float(w[j]),4),n,k,(o+d*w[j]).round(3).tolist()))
    R.sort(); L=[]
    for q in R:
        if not L or L[-1][2]!=q[2]: L.append(q)
    print(s,' > '.join(f'{q[0]} {q[1]}:{q[2]} {q[3]}' for q in L[:3]))
