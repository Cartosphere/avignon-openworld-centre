"""Feuillage répétable 256² avec découpe : touffes de feuilles, environ trois quarts de plein (de loin, le houppier reste plein)."""
import numpy as np,cv2
from PIL import Image
n=256;S=4;N=n*S;g=np.random.default_rng(8);C=np.zeros((N,N,3),np.float32);A=np.zeros((N,N),np.uint8)
for k in range(1500):
    t=k/1500;x,y=g.uniform(0,N,2);a=g.uniform(0,360);L=g.uniform(.030,.050)*N;c=(.50+.50*t)*g.uniform(.86,1.12)*np.array([1.,.96,.86])*g.uniform(.95,1.05,3)
    for dx in(-N,0,N):
        for dy in(-N,0,N):
            p=(int(x+dx),int(y+dy))
            if -60<p[0]<N+60 and -60<p[1]<N+60:cv2.ellipse(C,p,(int(L),int(L*.46)),a,0,360,tuple(float(v) for v in c),-1);cv2.ellipse(A,p,(int(L),int(L*.46)),a,0,360,255,-1)
z=cv2.GaussianBlur(np.tile(g.normal(0,1,(n//8,n//8)).astype('f4'),(3,3)),(0,0),1.3);z=cv2.resize(z,(3*N,3*N),interpolation=cv2.INTER_CUBIC)[N:2*N,N:2*N];A[z<np.quantile(z,.20)]=0
c=cv2.resize(C,(n,n),interpolation=cv2.INTER_AREA);a=cv2.resize(A,(n,n),interpolation=cv2.INTER_AREA);c=c/c[a>200].mean()*.80
im=Image.fromarray(np.dstack([(c.clip(0,1)*255).astype('u1'),a]).astype('u1'),'RGBA').quantize(48,method=Image.Quantize.FASTOCTREE);im.save('data/tex/feuille.png',optimize=True)
import os;print('plein',(a>127).mean().round(2),os.path.getsize('data/tex/feuille.png'))
