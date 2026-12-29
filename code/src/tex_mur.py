"""Enduit et pierre de taille : textures claires neutres, teintées par couleur de sommet (motif 3,2 m)"""
import sys;sys.path.insert(0,'src')
import numpy as np,cv2
from tex import bruit,normale
n=1024;a,b,c=bruit(n,7,3),bruit(n,6,11),bruit(n,8,23);z=lambda a:(a-a.mean())/a.std()
a,b,c=z(a),z(b),z(c);e=.93+.022*a+.016*b+.014*c;im=np.dstack([e*1.004,e,e*.992]);cv2.imwrite('data/tex/enduit.png',(im[...,::-1]*255).clip(0,255).astype('u1'));cv2.imwrite('data/tex/enduit_n.png',normale((c*.5+b*.35).astype('f4'),1.)[...,::-1])
# pierre de taille : assises 0,32 m, joints fins, blocs légèrement nuancés
g=np.random.default_rng(4);H=np.ones((n,n),'f4');T=np.zeros((n,n),'f4');ph=n//10
for i in range(10):
    x=int(g.integers(0,n));L=[]
    while sum(L)<n-120:L.append(int(g.integers(150,290)))
    L.append(n-sum(L));y0,y1=i*n//10,(i+1)*n//10
    for l in L:
        t=g.normal(0,.014);ix=np.arange(x,x+l)%n;T[y0:y1,ix]=t;H[y0:y1,ix[:3]]=0;x+=l
    H[y0:y0+3]=0
J=cv2.GaussianBlur(H,(0,0),1.1);e=.93+T+.02*a+.02*c+.012*b;e=e*(.80+.20*J);im=np.dstack([e*1.0,e*(.995+T*.3),e*(.985-T*.5)]);cv2.imwrite('data/tex/taille.png',(im[...,::-1]*255).clip(0,255).astype('u1'));cv2.imwrite('data/tex/taille_n.png',normale((J*2.2+c*.18+T*4).astype('f4'),1.)[...,::-1])
