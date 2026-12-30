"""Moellons bruts de calcaire, assises irrégulières et joints creux : mur de la prison, flanc de la chapelle. Motif de 3,2 m répétable."""
import numpy as np,cv2,sys
sys.path.insert(0,'src')
from matieres import surface,RUDE,SALE,B,lisse,lum,ecrit,chaud
from scipy.spatial import cKDTree
def faire(nom='rempart2',n=2048,m=3.2,gr=31):
    r=np.random.default_rng(gr);P=[];nl=22
    for j in range(nl):
        y=(j+.5)/nl*m;x=r.uniform(0,.3)
        while x<m-.06:
            w=r.choice([.14,.2,.27,.36],p=[.25,.35,.28,.12])*r.uniform(.8,1.2);P.append((x+w/2,y+r.normal(0,.022)));x+=w
    P=np.array(P);k=len(P);Q=np.concatenate([P+[i*m,j*m] for i in(-1,0,1) for j in(-1,0,1)]);e=np.array([1.,1.8]);Y,X=np.mgrid[0:n,0:n];b1,b2,b3=B(n,6,3,gr),B(n,5,26,gr+1),B(n,5,60,gr+2)
    q=np.c_[(X.ravel()+.5)*m/n+.020*b2.ravel(),(Y.ravel()+.5)*m/n+.016*np.roll(b2,517,0).ravel()]*e;d,i=cKDTree(Q*e).query(q,k=2,workers=4);I=(i[:,0]%k).reshape(n,n);D=((d[:,1]-d[:,0])/2).reshape(n,n).astype('f4')+.004*b3
    F,S=surface(RUDE,n,1.28,260,gr+3),surface(SALE,n,1.28,170,gr+4);ox,oy=r.integers(n,size=(2,k));O=F[(Y+oy[I])%n,(X+ox[I])%n];c=np.array([186.,168.,134.])*(1+r.normal(0,.10,(k,1)))*(1+chaud(r,k,.028));O=O*c[I]
    li=(.42*lisse((b1+.2)/1.4))[...,None];O=O*(1-li)+S*np.array([128,120,102])*li
    j=1-lisse((D-.006)/.016);creux=lisse((np.roll(b1,900,1)+.5)/1.2);mo=S*np.array([176,160,130])*(.94+.05*b3[...,None]);O=O*(1-j[...,None])+(mo*(1-.36*creux[...,None]))*j[...,None]
    l=lum(O)/160;h=lisse(D/.045);H=h*3.4+(l-cv2.GaussianBlur(l,(0,0),12))*1.6+.35*b3+r.normal(0,.5,k)[I]*h;O*=(.88+.14*h)[...,None];ecrit(nom,O,H,3.6);return k
if __name__=='__main__':print(faire(),'pierres')
