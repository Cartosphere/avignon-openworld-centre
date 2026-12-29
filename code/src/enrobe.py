"""Enrobé dessiné grain par grain (granulats de 4 à 12 mm pris dans le bitume), répétable, teinte moyenne calée sur les photos. Remplace la couche 3 de sol_c / sol_n."""
import cv2,numpy as np
from scipy.spatial import cKDTree
rng=np.random.default_rng(5);N=2048;T=2.2;a=cv2.imread('ref/avant_sols/sol_c.jpg');b=cv2.imread('ref/avant_sols/sol_n.jpg');n=b.shape[1]
def fl(s):return np.fft.irfft2(np.fft.rfft2(rng.normal(size=(N,N)))*np.exp(-2*(np.pi*s)**2*(np.fft.fftfreq(N)[:,None]**2+np.fft.rfftfreq(N)[None]**2)),(N,N))
nz=lambda x:(x-x.mean())/x.std()
P=rng.uniform(0,N,(62000,2));R=rng.gamma(4,1.,len(P))*.9+2.2
y,x=np.mgrid[0:N,0:N];w=3.;q=np.stack([(x+nz(fl(2.2))*1.3)%N,(y+nz(fl(2.2))*1.3)%N],-1)
d,i=cKDTree(P,boxsize=N).query(q.reshape(-1,2).clip(0,N-1e-6),k=2,workers=4);d=d.reshape(N,N,2);i=i.reshape(N,N,2)
bord=(d[...,1]-d[...,0]);dome=np.clip(1-(d[...,0]/(R[i[...,0]]*1.15))**2,0,1)*np.clip(bord/1.6,0,1);af=np.clip(nz(fl(60))*.07+.60,.4,.8);dome*=af
ton=rng.normal(0,1,len(P));cl=rng.random(len(P));L=np.where(cl>.94,1.45,np.where(cl<.2,.72,1.))*(1+.13*ton);ch=rng.normal(0,.035,(len(P),3));g=L[i[...,0]]
base=.66+.10*nz(fl(1.2))*.35;v=base*(1-dome)+dome*g*1.12;v*=1+.02*nz(fl(90))+.015*nz(fl(25));C=v[...,None]*(1+ch[i[...,0]]*dome[...,None])
m=a[3*N:4*N].reshape(-1,3).mean(0);C=C/C.mean((0,1))*m;C=m+(C-m)*.62;a[3*N:4*N]=C.clip(0,255).astype('u1')
h=cv2.GaussianBlur(np.tile(dome*2.2+.25*nz(fl(1.)),(1,1)).astype('f4'),(0,0),.8);dx=np.roll(h,-1,1)-np.roll(h,1,1);dy=np.roll(h,-1,0)-np.roll(h,1,0);k=.42;v=np.stack([-dx*k,dy*k,np.ones_like(h)],-1);v=cv2.resize(v.astype('f4'),(n,n),interpolation=cv2.INTER_AREA);v/=np.linalg.norm(v,axis=-1,keepdims=True)
old=b[3*n:4*n];print('normale : écart type avant',old.std((0,1)).round(1),'moyenne',old.mean((0,1)).round());b[3*n:4*n]=((v*.5+.5)*255).round().astype('u1')[...,::-1];print('après',b[3*n:4*n].std((0,1)).round(1))
cv2.imwrite('site/data/sol_c.jpg',a,[1,88]);cv2.imwrite('site/data/sol_n.jpg',b,[1,90]);cv2.imwrite('verif/enr.jpg',np.hstack([a[3*N:3*N+800,:800],cv2.resize(b[3*n:3*n+400,:400],(800,800))]))
import os;print({f:os.path.getsize('site/data/'+f)//1024 for f in('sol_c.jpg','sol_n.jpg')},{f:os.path.getsize('ref/avant_sols/'+f)//1024 for f in('sol_c.jpg','sol_n.jpg')})
