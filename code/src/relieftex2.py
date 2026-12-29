import numpy as np,pickle,cv2,sys
sys.path.insert(0,'src')
from tex import pierre,normale
from scipy import ndimage as nd
O=pickle.load(open('data/relief3.pkl','rb'));p,ph=pierre(1024,3.2,.34,(214,190,152),.38,.4);R=.06;CIB=np.array([212,188,150],'f4')
def plate(im,m,sg):
    """retire l'éclairage basse fréquence, ramène au calcaire"""
    w=cv2.GaussianBlur(m.astype('f4'),(0,0),sg);lp=cv2.GaussianBlur(im*m[...,None],(0,0),sg)/np.maximum(w,1e-3)[...,None];g=lp.mean(2,keepdims=True);d=im/np.maximum(g,10);c=d/np.maximum((lp/np.maximum(g,10)),.2);return np.clip((c**1.25)*CIB,0,255)
for n,r in O.items():
    h,l=r['D2'].shape;k=3 if l<1000 else 2.;W,H=int(l*k),int(h*k);col=r['col'].astype('f4');cv=r['W'].astype('f4');rs=lambda a,i=cv2.INTER_LINEAR:cv2.resize(a.astype('f4'),(W,H),interpolation=i)
    c=rs(plate(col,cv>.3,22),cv2.INTER_CUBIC);y=((np.arange(H)+.5)/k*R)[:,None];x=((np.arange(W)+.5)/k*R)[None]
    haut={'A':16.8,'B':99,'D':17.4}[n];a=np.clip(1-cv*1.6,0,1);top=nd.median_filter(r['top'],61)*R;a=np.maximum(a,np.clip((np.arange(h)[:,None]*R-(np.minimum(top,haut)[None]-.7))/.7,0,1));a=np.clip(cv2.GaussianBlur(rs(a),(0,0),4),0,1)[...,None]
    # bas du relevé : ombres et passants figés dans la photo, remplacés par la pierre
    if n=='D':a[:]=1
    if n=='A':a=np.maximum(a,np.clip((14.6-y)/.5,0,1)[...,None])
    q=int(round(3.2/R*k));st=cv2.resize(p,(q,q),interpolation=cv2.INTER_AREA).astype('f4');sh=cv2.resize(ph.astype('f4'),(q,q),interpolation=cv2.INTER_AREA);t=lambda z:np.tile(z,(H//q+1,W//q+1,*([1]*(z.ndim-2))))[:H,:W];S=t(st);SH=t(sh);g=cv2.resize(np.random.default_rng(2).normal(0,1,(H//90+2,W//90+2)).astype('f4'),(W,H),interpolation=cv2.INTER_CUBIC);S=S*(1+.03*g)[...,None]
    out=c*(1-a)+S*a;pw=np.zeros((H,W),'f4')
    if n=='A':
        z=np.load('data/pal_A.npz');I=z['im'][::-1,:,::-1].astype('f4');C=z['cov'][::-1].astype('f4');h2,l2=C.shape;m=C*((np.arange(h2)[:,None]*R>14)&(np.arange(h2)[:,None]*R<33.4)&(np.arange(l2)[None]*R>13.7)&(np.arange(l2)[None]*R<31.6))
        I=plate(I,m,30);m=cv2.erode(m,np.ones((9,9)));I=cv2.resize(I,(W,int(h2*k)),interpolation=cv2.INTER_CUBIC);m=cv2.resize(m,(W,int(h2*k)))
        # travées 4-6, hors champ photo : reprise des travées 2-3
        X=x[0];src=X.copy()
        for a0,a1,b0,b1 in((30.2,31.9,24.15,25.75),(31.9,35.1,25.9,30.),(35.1,37.,24.15,25.75),(37.,40.2,20.1,24.),(40.2,42.1,24.15,25.75),(42.1,45.3,25.9,30.)):q_=(X>=a0)&(X<a1);src[q_]=b0+(X[q_]-a0)/(a1-a0)*(b1-b0)
        mx=np.broadcast_to((src/R*k-.5).astype('f4'),(I.shape[0],W)).copy();my=np.broadcast_to(np.arange(I.shape[0],dtype='f4')[:,None],mx.shape).copy();I=cv2.remap(I,mx,my,cv2.INTER_LINEAR);m=cv2.remap(m,mx,my,cv2.INTER_LINEAR);m=m*(X<45.3)[None]
        I=I[:H];m=m[:H];I=np.pad(I,((0,H-len(I)),(0,0),(0,0)));pw=np.pad(m,((0,H-len(m)),(0,0)))
    if n=='D' and False:
        z=np.load('data/palhd_D.npz');I0=z['im'][::-1,:,::-1].astype('f4');C=z['cov'][::-1].astype('f4');yy=np.arange(C.shape[0])[:,None]*.03+16;xx=np.arange(C.shape[1])[None]*.03;m=C*((yy>17.2)&(yy<30.4)&((xx<7.6)|((xx>19.)&(xx<30)))|(yy>16.8)&(yy<20)&(xx>20)&(xx<30));I0=plate(I0,m,60);m=cv2.erode(m,np.ones((17,17)));w,hh=int(C.shape[1]*.03/R*k),int(C.shape[0]*.03/R*k);I1=cv2.resize(I0,(w,hh),interpolation=cv2.INTER_AREA);m1=cv2.resize(m,(w,hh));j=int(16/R*k);I=np.zeros((H,W,3),'f4');I[j:j+hh,:w]=I1;pw[j:j+hh,:w]=m1
    pw=np.clip(cv2.GaussianBlur(pw,(0,0),7),0,1);pw=np.clip(pw*2-1,0,1)[...,None]
    if pw.any():out=out*(1-pw)+I*pw
    v=np.clip(cv2.GaussianBlur(rs(r['vit']),(0,0),1.),0,1)[...,None];yb=np.sin(y*np.pi/.32)**20*.5;vi=np.array([44,50,56],'f4')*(1+.35*yb[...,None]);out=out*(1-v)+vi*v*(1)
    # patine : coulures sous le couronnement, pied assombri
    co=cv2.GaussianBlur(np.random.default_rng(4).random((1,W)).astype('f4'),(0,0),3);co=(co-co.min())/np.ptp(co);out*=(1-.16*co*np.clip((y-22)/9,0,1))[...,None]
    dep=rs(r['D2'],cv2.INTER_CUBIC);hp=np.clip(dep-cv2.GaussianBlur(dep,(0,0),8),-.25,.25);cv2.imwrite(f'data/tex/relief{n}.png',out[::-1,:,::-1].clip(0,255));m=normale((hp*8*(1-a[...,0])+SH*.25*np.maximum(a[...,0]-pw[...,0]*.6,0))[::-1],1.2);cv2.imwrite(f'data/tex/relief{n}_n.png',m[...,::-1]);print(n,W,H)
cv2.imwrite('prev/ptex.jpg',np.hstack([cv2.resize(i,(int(i.shape[1]*900/i.shape[0]),900),interpolation=cv2.INTER_AREA) for i in (cv2.imread(f'data/tex/relief{n}.png') for n in 'ABD')]))
