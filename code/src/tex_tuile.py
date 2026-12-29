"""Tuiles canal répétables 1024² (2,2 m) : couverts et courants, rangs de 37 cm. Couleur + relief."""
import sys,numpy as np,cv2;sys.path.insert(0,'src')
from tex import bruit,normale
n=1024;g=np.random.default_rng(31);Y,X=np.mgrid[0:n,0:n]/n;nc,nr=10,6
c=X*nc;i=np.floor(c).astype(int)%nc;u=c-np.floor(c);couv=u<.60
def rang(dec):v=(Y+dec)*nr;return np.floor(v).astype(int)%nr,v-np.floor(v)
dc=g.uniform(-.012,.012,(2,nc));j,w=rang(np.where(couv,dc[0][i],dc[1][i]+.5/nr))
s=np.where(couv,(u/.6-.5)*2,((u-.6)/.4-.5)*2);H=np.where(couv,.30+.70*np.sqrt(np.clip(1-s*s*.98,0,1)),.16*s*s)+.16*w # chaque tuile recouvre la suivante vers le bas
k=(i*2+~couv)*nr+j;pal=np.array([(186,112,76),(170,98,66),(200,130,92),(158,92,66),(192,138,104),(206,146,108),(148,96,74)],float);I=(pal[g.integers(len(pal),size=2*nc*nr+nr)]*(1+g.normal(0,.05,(2*nc*nr+nr,1))))[k]
B1,B2=bruit(n,6,6),bruit(n,5,40);om=np.where(couv,1-.32*np.abs(s)**4,.50+.14*(1-s*s));om=om*(1-.50*np.exp(-w*16))*(1+.05*np.clip(w-.85,0,1))
I=I*(1+.07*B1+.05*B2)[...,None]*om[...,None];li=np.clip(B1*.9+B2*.7-.55,0,1)[...,None];I=I*(1-li*.35)+np.array([150,142,118.])*li*.35*om[...,None]
cv2.imwrite('data/tex/sol_tuile.png',I.clip(0,255).astype('u1')[...,::-1]);N=normale(H+.02*B2,9.);cv2.imwrite('data/tex/sol_tuile_n.png',N[...,::-1] if N.shape[-1]==3 else N)
