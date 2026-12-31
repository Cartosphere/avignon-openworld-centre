"""Efface les ombres portées de l'orthophoto : soleil retrouvé par corrélation avec le MNS, puis rééclairage local. -> data/tex/ortho_ss.png"""
import numpy as np,cv2
from PIL import Image
from scipy import ndimage as nd
mnt=np.load('data/mnt.npy');mnt=np.where(np.isnan(mnt),np.nanmedian(mnt),mnt);b=np.load('data/mns_bati.npy');v=np.load('data/veg.npy')
print(mnt.shape,b.shape,v.shape)
Z=cv2.resize(mnt.astype('f4'),None,fx=2,fy=2,interpolation=cv2.INTER_LINEAR);h=min(Z.shape[0],b.shape[0]);w=min(Z.shape[1],b.shape[1]);Z=Z[:h,:w];S=np.fmax(Z,np.nan_to_num(b[:h,:w],nan=-99))
vv=cv2.resize(np.nan_to_num(v,nan=-99).astype('f4'),None,fx=2,fy=2,interpolation=cv2.INTER_NEAREST)[:h,:w];S=np.fmax(S,vv);sol=(S-Z)<.7
O=np.asarray(Image.open('data/ortho.png').convert('RGB'));r=cv2.resize(O,(w,h),interpolation=cv2.INTER_AREA)[::-1].astype('f4') if abs(O.shape[0]*.2-h*.5)<1.5 and abs(O.shape[1]*.2-w*.5)<1.5 else None
if r is None:print('tailles',O.shape,h,w);H=O[::-1][:int(h*2.5),:int(w*2.5)];r=cv2.resize(H,(w,h),interpolation=cv2.INTER_AREA).astype('f4')
L=np.log(r.mean(2)+4)
def ombre(az,el,S=S,pas=.5,n=110):
    """1 = à l'ombre. az depuis le nord, sens horaire"""
    dx,dy=np.sin(az),np.cos(az);o=np.zeros(S.shape,bool);H=S+.15
    for k in list(range(1,16))+list(range(16,n,2)):
        i,j=int(round(dy*k)),int(round(dx*k));t=np.hypot(i,j)*pas*np.tan(el);Q=np.full_like(S,-99);y0,y1=max(0,-i),min(S.shape[0],S.shape[0]-i);x0,x1=max(0,-j),min(S.shape[1],S.shape[1]-j);Q[y0:y1,x0:x1]=S[y0+i:y1+i,x0+j:x1+j];o|=Q-t>H
    return o
q=(slice(None,None,2),)*2;S2,L2,s2=S[q],L[q],sol[q]&(vv[q]<-50)
def sc(az,el):
    o=ombre(az,el,S2,1.,60);a,b_=L2[s2&o],L2[s2&~o]
    return (b_.mean()-a.mean())/np.sqrt((a.var()+b_.var())/2) if len(a)>5000 else -9
G=[(sc(np.radians(a),np.radians(e)),a,e) for a in range(100,261,16) for e in(30,45,60)];G.sort();g=G[-1]
for st in(8,4,2):
    G=[(sc(np.radians(a),np.radians(e)),a,e) for a in(g[1]-st,g[1],g[1]+st) for e in(g[2]-st,g[2],g[2]+st) if 15<e<75];G.sort();g=G[-1]
print('soleil az %d haut %d contraste %.2f'%(g[1],g[2],g[0]));m=ombre(np.radians(g[1]),np.radians(g[2])).astype('f4')
np.save('data/ombre.npy',m);t=np.clip(((r-20)*.8),0,255).astype('u1')
cv2.imwrite('prev/ombre.jpg',np.hstack([t[::-1,:,::-1],cv2.cvtColor((m[::-1]*255).astype('u1'),cv2.COLOR_GRAY2BGR)])[600:1300])
# --- rééclairage
hh,ww=int(h*2.5),int(w*2.5);H=O[::-1][:hh,:ww].astype('f4');up=lambda a,i=cv2.INTER_LINEAR:cv2.resize(a.astype('f4'),(ww,hh),interpolation=i)
bat=np.nan_to_num(b[:h,:w],nan=-99)>Z+2;arb=(vv>Z+2)&~bat;so=~bat&~arb;m2=m>.5;me=nd.binary_dilation(m2,iterations=1);ma=nd.binary_erosion(m2,iterations=1)
def moy(k,s=16):
    a=cv2.GaussianBlur(k.astype('f4'),(0,0),s);return cv2.GaussianBlur(r*k[...,None].astype('f4'),(0,0),s)/np.maximum(a,1e-4)[...,None],a
R_=np.ones_like(r)
for cl in(so,bat):
    l,al=moy(cl&~me);d,ad=moy(cl&ma);gl=r[cl&~me].mean(0);gd=r[cl&ma].mean(0);t=np.clip(np.minimum(al,ad)/.03,0,1)[...,None];G_=(l*t+gl*(1-t))/np.maximum(d*t+gd*(1-t),3);R_=np.where(cl[...,None],np.clip(G_,1,4.5),R_)
al=up(cv2.GaussianBlur(m,(0,0),.8));loc=cv2.GaussianBlur(H.mean(2),(0,0),1.5);lit=up(moy(so&~me)[0].mean(2));al*=np.clip((lit*.86-loc)/(lit*.22),0,1);al=cv2.GaussianBlur(al,(0,0),1.5)[...,None]
Q=H*(1-al)+np.minimum(H*up(R_),250)*al
lc=moy(so&~me,30)[0];lc=up(lc/np.maximum(lc.mean(2),3)[...,None]);lum=cv2.min(cv2.GaussianBlur(Q.mean(2),(0,0),.7),235.);ch=al*.8*(1-up(bat))[...,None];Q=Q*(1-ch)+lum[...,None]*lc*ch
# houppiers peints au sol : remplacés par le sol voisin
k=up(so.astype('f4'))>.98;k&=~(cv2.dilate(up(arb).astype('f4'),np.ones((9,9)))>.3);F=np.zeros_like(Q);A=np.zeros((hh,ww),'f4');w8=k.astype('f4');pb=up(bat)>.5
for s in(4,9,20,45):
    W_=cv2.GaussianBlur(w8,(0,0),s);C=cv2.GaussianBlur(Q*w8[...,None],(0,0),s)/np.maximum(W_,1e-4)[...,None];t=np.clip(W_/.15,0,1)*(1-A);F+=C*t[...,None];A+=t
F+=Q*(1-A)[...,None];g=cv2.GaussianBlur(np.random.default_rng(1).normal(0,1,(hh,ww)).astype('f4'),(0,0),1.2)*9;F+=g[...,None]
ar=cv2.GaussianBlur(cv2.dilate((up(arb)>.4).astype('f4'),np.ones((7,7))),(0,0),2)*(~pb);Q=Q*(1-ar[...,None])+F*ar[...,None]
Y=O[::-1].astype('f4').copy();Y[:hh,:ww]=Q;Y=Y[::-1].clip(0,255).astype('u1');Image.fromarray(Y).save('data/ortho_ss.png');cv2.imwrite('prev/ss.jpg',cv2.resize(Y[1100:3100,900:3100,::-1],None,fx=.75,fy=.75,interpolation=cv2.INTER_AREA))
