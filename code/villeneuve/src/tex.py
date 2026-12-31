"""Textures procédurales répétables"""
import numpy as np,cv2
rng=np.random.default_rng(7)
def bruit(n,oct=5,s0=4,g=rng):
    o=np.zeros((n,n));a=1.
    for k in range(oct):
        m=s0*2**k
        if m>n:break
        t=g.random((m,m));t=np.pad(t,((2,2),(2,2)),mode='wrap');z=cv2.resize(t,None,fx=n/m,fy=n/m,interpolation=cv2.INTER_CUBIC);p=int(2*n/m);o+=a*(z[p:p+n,p:p+n]-.5);a*=.55
    return o/np.std(o)
def pierre(n=1024,m=3.2,course=.32,teinte=(214,192,156),contraste=1.,joint=.55):
    """appareil de moyen calcaire, assises réglées ; renvoie rgb, hauteur"""
    H=np.zeros((n,n));I=np.zeros((n,n,3));px=n/m;ny=int(round(m/course));y=0
    for r in range(ny):
        y0,y1=int(r*n/ny),int((r+1)*n/ny);w=rng.uniform(.38,.8,40);k=1
        while w[:k].sum()<m:k+=1
        w=w[:k]*m/w[:k].sum();e=np.r_[0,np.cumsum(w)]*px;of=rng.integers(n)
        for a,b in zip(e[:-1],e[1:]):
            a,b=int(round(a)),int(round(b));c=np.array(teinte)*(1+rng.normal(0,.055*contraste))+rng.normal(0,1.2,3)+np.array([1,0,-1.2])*rng.normal(0,4);xs=(np.arange(a,b)+of)%n
            Y,X=np.mgrid[0:y1-y0,0:b-a];dd=np.minimum(np.minimum(X,b-a-1-X),np.minimum(Y,y1-y0-1-Y))/px;p=np.clip(dd/.022,0,1)
            I[np.ix_(range(y0,y1),xs)]=c;H[np.ix_(range(y0,y1),xs)]=p*(1+rng.normal(0,.12))
    b1,b2=bruit(n,6,8),bruit(n,3,3);gr=rng.normal(0,1,(n,n));gr=gr*.5+cv2.GaussianBlur(gr,(0,0),1.6)*2.2;I*=(1+.03*b1*contraste+.03*b2*contraste+.035*gr)[...,None];I*=(1-joint*.45*(1-np.clip(H,0,1)))[...,None];tr=np.clip(bruit(n,4,12)-1.3,0,1);I*=(1-.25*tr)[...,None]
    H=H+.12*b1-.3*tr+.05*gr;return I.clip(0,255).astype('u1'),H
def normale(H,f=2.):
    gx=(np.roll(H,-1,1)-np.roll(H,1,1))*f;gy=(np.roll(H,-1,0)-np.roll(H,1,0))*f;N=np.dstack([-gx,gy,np.ones_like(H)]);N/=np.linalg.norm(N,axis=2,keepdims=True);return ((N*.5+.5)*255).astype('u1')
def facade(style,n=768,bx=4,fy=3):
    """façade courante : bx travées de 3 m, fy étages de 3,1 m"""
    W,Hh=n,int(n*fy*3.1/(bx*3));p=W/(bx*3.);c={0:(232,214,184),1:(222,190,146),2:(226,220,206),3:(205,184,150)}[style];I=np.ones((Hh,W,3))*c
    N=cv2.resize(bruit(1024,6,4),(W,Hh));I*=(1+.03*N)[...,None]
    if style==3:
        s,_=pierre(1024,3.2,.3,c,1.,.5);k=cv2.resize(s,(int(3.2*p),int(3.2*p)),interpolation=cv2.INTER_AREA);I=np.tile(k,(Hh//len(k)+1,W//len(k)+1,1))[:Hh,:W].astype(float)
    V0=np.array({0:(158,164,154),1:(176,178,172),2:(142,150,156),3:(150,136,118)}[style],float) # une seule teinte de volets par immeuble
    R=lambda x0,x1,y0,y1,col:cv2.rectangle(I,(int(x0*p),int(y0*p)),(int(x1*p)-1,int(y1*p)-1),tuple(float(v) for v in col),-1)
    for f in range(fy):
        for b in range(bx):
            if rng.random()<.1:continue
            x=(b+.5)*3;y=f*3.1+.62;w,h=.52,1.62;v=V0*rng.uniform(.96,1.05)
            R(x-w-.14,x+w+.14,y-.14,y+h+.16,np.array(c)*1.06);R(x-w-.2,x+w+.2,y+h+.1,y+h+.2,np.array(c)*.86)
            ferme=rng.random()<.3
            if ferme:
                R(x-w,x+w,y,y+h,v)
                for q in np.arange(y+.05,y+h,.075):R(x-w+.05,x+w-.05,q,q+.03,v*.8)
                R(x-.012,x+.012,y,y+h,v*.55)
            else:
                R(x-w,x+w,y,y+h,(222,216,204));g=np.array([62,72,82])*rng.uniform(.75,1.2)
                for sx in(-1,1):
                    a=x-w+.07 if sx<0 else x+.03
                    for q in range(3):R(a,a+w-.1,y+.07+q*h/3,y+(q+1)*h/3-.04,g*(1+.12*(2-q)))
                for sx in(-1,1):
                    a,b_=(x-w-.14-.5,x-w-.1) if sx<0 else (x+w+.1,x+w+.14+.5);R(a,b_,y-.03,y+h+.03,v)
                    for q in np.arange(y+.03,y+h,.075):R(a+.05,b_-.05,q,q+.03,v*.8)
                    R(b_,b_+.05,y,y+h,np.array(c)*.72)
    I=cv2.GaussianBlur(I,(0,0),.55);return I.clip(0,255).astype('u1')
if __name__=='__main__':
    w=lambda n,a:cv2.imwrite(f'data/tex/{n}.png',a[...,::-1])
    a,h=pierre();w('pierre',a);w('pierre_n',normale(h));a,h=pierre(1024,3.2,.27,(186,170,142),1.5,.7);w('rempart',a);w('rempart_n',normale(h))
    for i in range(4):w(f'proc{i}',facade(i))
    # tuiles canal
    n=512;y,x=np.mgrid[0:n,0:n]/n;nb=10;t=np.abs(np.sin(np.pi*x*nb));rg=(y*8)%1;H=t+.25*rg;c=np.array([188,130,96.]);j=rng.normal(0,.09,(8,nb));k=j[(y*8).astype(int),(x*nb).astype(int)];I=c*(1+k+.04*bruit(n))[...,None]*(.62+.4*t)[...,None]*(1-.3*(rg<.08))[...,None];w('tuile',I.clip(0,255).astype('u1'));w('tuile_n',normale(H,3))
    T=[cv2.imread(f'data/tex/{q}.png') for q in('pierre','rempart','proc0','proc1','proc2','proc3','tuile')];cv2.imwrite('prev/tex.jpg',np.hstack([cv2.resize(t,(380,int(380*t.shape[0]/t.shape[1])))[:290] for t in T[:5]]))
