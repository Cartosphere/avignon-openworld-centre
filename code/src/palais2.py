"""Palais des Papes : haut des façades reconstitué d'après l'élévation Panoramax redressée (cotes relevées à 6 cm) -> data/relief3.pkl"""
import numpy as np,pickle,cv2
from scipy import ndimage as nd
R=.06;O=pickle.load(open('data/relief2.pkl','rb'));Y=lambda h:(np.arange(h)+.5)[:,None]*R;X=lambda l:((np.arange(l)+.5)*R)[None]
def ogive(x,y,c,w,yb,ys,ya):
    """masque d'une baie brisée : demi-largeur w, naissance ys, sommet ya"""
    h=ya-ys;Rr=(h*h+w*w)/(2*w);dx=np.abs(x-c);return (y>yb)&(dx<w)&((y<ys)|((y>=ys)&(((dx+Rr-w)**2+(y-ys)**2)<Rr**2)))
F={}
for n,r in O.items():
    d=r['D2'].astype('f4').copy();h,l=d.shape;x,y=np.broadcast_to(X(l),(h,l)),np.broadcast_to(Y(h),(h,l));fen=[]
    if n=='A':
        ni=[(14.,18.2),(20.1,24.),(25.9,30.),(31.9,35.1),(37.,40.2),(42.1,45.3)];ref=int(12/R)
        col=np.median(d[int(20/R):int(26/R)],0);pil=np.concatenate([col[int((b+.5)/R):int((a-.5)/R)] for (_,b),(a,_) in zip(ni[:-1],ni[1:])]);dp=float(np.median(pil));dn=float(np.median(np.concatenate([col[int((a+.6)/R):int((b-.6)/R)] for a,b in ni])));print('A pilastres %.2f niches %.2f'%(dp,dn))
        H=(y>13.4)&(x>13.9);d2=np.where(H,dp,d);m=np.zeros_like(H)
        for a,b in ni:m|=ogive(x,y,(a+b)/2,(b-a)/2,13.4,26.2,28.7)
        d2=np.where(H&m,min(dn,dp-.75),d2);d2=np.where(H&m&(np.abs(y-21.7)<.11),d2+.12,d2);d2=np.where((x>45.4)&H,np.median(d[int(20/R):int(26/R),int(46.5/R):int(49.5/R)]),d2);d=d2
        # baies relevées sur la photo redressée (travées 1 à 3) ; travées 4 à 6 : mêmes cotes que la reprise de texture de relieftex2.py
        BA=[('petite',15.16,25.94,.40,1.2),('petite',15.71,25.94,.40,1.2),('croisee',16.42,19.07,1.25,1.85),('petite',16.06,14.28,.83,1.54),
            ('petite',20.21,25.94,.40,1.2),('petite',20.75,25.94,.40,1.2),('petite',22.62,25.94,.40,1.2),('petite',23.19,25.94,.40,1.2),('petite',21.96,14.23,.87,1.72),
            ('petite',28.32,25.94,.38,1.2),('petite',28.87,25.94,.38,1.2),('croisee',27.52,19.12,1.40,1.85),('petite',27.24,13.57,.88,1.65)]
        fen+=BA
        for a0,a1,b0,b1 in((31.9,35.1,25.9,30.),(37.,40.2,20.1,24.),(42.1,45.3,25.9,30.)):
            q=(a1-a0)/(b1-b0);fen+=[(t,a0+(c-b0)*q,yb,w*q,hh) for t,c,yb,w,hh in BA if b0<c<b1]
        fen+=[('petite',6.4,27.1,1.4,2.4),('petite',10.2,34,.7,1.5),('petite',5,38,.9,1.8)];zt=np.where(X(l)[0]<13.7,np.nan,33.2)
    if n=='D':
        fr=nd.maximum_filter1d(np.percentile(d[int(17.5/R):int(19.2/R)],70,axis=0),int(5/R));fr=nd.gaussian_filter1d(fr,30);k=x[0]<47.6;up=np.where(k,fr-.5,np.median(d[int(14/R):int(20/R)],0));up[~k]=np.median(up[~k][20:-20])
        ni=[(-.3,3.6),(5.1,8.95),(10.4,15.6),(17.,20.95),(22.3,26.2),(27.7,31.6),(33.1,36.8),(38.4,42.2),(43.8,47.5)];T=r['top'][None]*R
        ap=(y>15.2)&(y<19.95)&k[None];m=np.zeros_like(ap);dm=np.median(np.where((y>12)&(y<15),d,np.nan)[int(12/R):int(15/R)],0)
        for a_,b_ in ni:m|=ogive(x,y,(a_+b_)/2,(b_-a_)/2,3,15.9,18.3)
        W=np.clip((y-15.2)/.8,0,1);ferme_=np.where(m,np.minimum(dm[None],fr[None]-.7),fr[None]);d=np.where(ap,np.where((r['W']>.5)&(y<T-.5)&(y<17.2),d,ferme_),d)
        a=np.clip((y-19.9)/.12,0,1);d=np.where((y>19.6)&(y<20.25)&k[None],fr[None]+.18,d*(1-a)+up[None]*a)
        fen+=[('gothique',3.4,21.2,1.9,4.7),('gothique',19.7,20.5,1.75,4.2),('petite',27.2,24.9,.75,1.4),('croisee',33.,26.,1.3,2.),('croisee',37.6,26.,1.3,2.),('croisee',43.5,26.,1.3,2.),('petite',35.2,21.5,.7,1.5),('petite',41,21.5,.7,1.5),('petite',52,25,.8,1.8),('petite',58,25,.8,1.8),('petite',55,32,.8,1.8),('petite',55,14,.8,1.8)];zt=np.where(X(l)[0]<30.4,30.3,np.nan);r['front']=fr
    if n=='B':zt=np.full(l,np.nan)
    glace=np.zeros((h,l),'f4')
    for t,c,yb,w,hh in fen:
        if not 0<c<l*R:continue
        ys=yb+hh-w*.55 if t!='croisee' else yb+hh;m=ogive(x,y,c,w/2,yb,ys,yb+hh+(.001 if t=='croisee' else 0)) if t!='croisee' else (np.abs(x-c)<w/2)&(y>yb)&(y<yb+hh)
        if t in('lancette','croisee','gothique'):m=m&~(np.abs(x-c)<.07)
        if t=='croisee':m=m&~(np.abs(y-yb-hh*.6)<.08)
        ca=nd.binary_dilation(m,iterations=5)&~nd.binary_dilation(m,iterations=2);d=np.where(ca,d+.05,d);d=np.where(m,d-.32,d);glace=np.maximum(glace,m)
        if t=='gothique':ga=ogive(x,y,c,w/2+.45,yb+hh*.5,ys,yb+hh+.7)&~ogive(x,y,c,w/2+.22,yb,ys,yb+hh+.35);d=np.where(ga,d+.22,d)
    F[n]=dict(r,D2=d,zfix=zt,vit=glace)
    g=((d-np.percentile(d,1))/(np.percentile(d,99)-np.percentile(d,1)+1e-6)*220+20).clip(0,255).astype('u1');cv2.imwrite(f'prev/rel_{n}.jpg',g[::-1])
pickle.dump(F,open('data/relief3.pkl','wb'))
