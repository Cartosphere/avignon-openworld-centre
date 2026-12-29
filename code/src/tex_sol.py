"""Six revêtements répétables 1024² : pavés, dalles, calade, enrobé, béton désactivé, stabilisé. Couleur + relief."""
import numpy as np,cv2,sys
from scipy.spatial import cKDTree
from scipy import ndimage as nd
sys.path.insert(0,'src')
from tex import bruit,normale
n=1024;g=np.random.default_rng(21);Y,X=np.mgrid[0:n,0:n];B1,B2,B3=bruit(n,7,4),bruit(n,5,32),bruit(n,3,3);gr=g.normal(0,1,(n,n));gr=.6*gr+1.4*cv2.GaussianBlur(gr,(0,0),1.2)
def pose(id_,dist,pal,jo,joint,arr,usure,m):
    """id_: numéro de pierre, dist: distance au joint (m)"""
    k=id_.max()+1;c=np.array(pal,float)[g.integers(len(pal),size=k)]*(1+g.normal(0,.075,(k,1)))*(1+g.normal(0,.012,(k,3)));I=c[id_];p=np.clip((dist-jo)/arr,0,1);p=p*p*(3-2*p);t=g.normal(0,1,(k,2))[id_];hh=g.normal(0,1,k)[id_]
    I=I*(1+.045*B1+.035*B2+.04*gr)[...,None];s=np.array(joint,float)*(1+.10*gr+.06*B2)[...,None];I=I*(.80+.20*p)[...,None];a=np.clip(dist/jo,0,1)[...,None]**3;I=s*(1-a)+I*a
    H=p*(1+.10*hh)+.05*B2*p+.03*gr+usure*B1*p;return I,H
def appareil(m,ha,lo,la,dec=True):
    """rangs de pierres : hauteur ha, longueurs lo..la"""
    nr=int(round(m/ha));px=n/m;I=np.zeros((n,n),int);D=np.zeros((n,n));k=0;yb=np.round(np.arange(nr+1)*n/nr).astype(int)
    for r in range(nr):
        l=[]
        while sum(l)<m-lo*.5:l.append(g.uniform(lo,la))
        l=np.array(l)*m/sum(l);e=np.round(np.r_[0,np.cumsum(l)]*px).astype(int);of=g.integers(n) if dec else 0
        for a,b in zip(e[:-1],e[1:]):
            y=np.arange(yb[r],yb[r+1]);x=(np.arange(a,b)+of)%n;d=np.minimum(np.minimum(np.arange(b-a)+.5,b-a-.5-np.arange(b-a))[None],np.minimum(y-y[0]+.5,y[-1]+.5-y)[:,None])/px;I[np.ix_(y,x)]=k;D[np.ix_(y,x)]=d;k+=1
    w=(bruit(n,3,48)*.0016);return I,np.maximum(D+w,0)
def voronoi(m,nb,ec=.55):
    k=int(np.sqrt(nb));P=(np.stack(np.meshgrid(np.arange(k),np.arange(k)),-1).reshape(-1,2)+.5+g.uniform(-ec/2,ec/2,(k*k,2)))/k*m;Q=np.concatenate([P+[i*m,j*m] for i in(-1,0,1) for j in(-1,0,1)]);xy=np.c_[X.ravel()+.5,Y.ravel()+.5]*m/n;d,i=cKDTree(Q).query(xy,k=2);D=(d[:,1]-d[:,0])/2;return (i[:,0]%(k*k)).reshape(n,n),D.reshape(n,n)
C=[];N=[]
def ajoute(I,H,f):C.append(I.clip(0,255).astype('u1'));N.append(normale(H,f))
i,d=appareil(2.4,.12,.11,.17);ajoute(*pose(i,d,[(128,120,110),(142,130,114),(112,106,102),(150,134,116),(122,108,98)],.007,(92,84,72),.022,.12,2.4),7.)
i,d=appareil(3.6,.45,.55,1.0);I,H=pose(i,d,[(176,160,138),(186,170,146),(160,142,124),(168,150,136),(192,178,156)],.005,(98,88,76),.009,.05,3.6);ajoute(I,H,4.5)
i,d=voronoi(2.2,22**2);ajoute(*pose(i,d,[(150,136,116),(132,120,106),(166,150,126),(120,108,98),(146,122,104)],.006,(104,92,76),.026,.05,2.2),9.)
i,d=voronoi(2.2,150**2,.9);I,H=pose(i,d,[(92,90,88),(80,79,78),(104,101,97),(70,70,70),(122,117,110)],.0014,(58,57,56),.004,.02,2.2);I*=(1+.05*B3)[...,None];ajoute(I*.98,H,1.6)
i,d=voronoi(2.2,105**2,.9);I,H=pose(i,d,[(178,166,146),(156,144,126),(192,180,160),(140,126,110),(170,150,128)],.002,(150,142,128),.006,.02,2.2);ajoute(I,H,1.8)
i,d=voronoi(2.2,170**2,1.);I,H=pose(i,d,[(196,176,140),(184,164,130),(206,188,154),(172,150,118)],.001,(180,160,126),.004,.02,2.2);I*=(1+.05*B1)[...,None];ajoute(I,H,1.)
cv2.imwrite('site/data/sol_c.jpg',np.concatenate(C)[...,::-1],[1,88]);cv2.imwrite('site/data/sol_n.jpg',np.concatenate(N)[...,::-1],[1,90]);cv2.imwrite('prev/sol.jpg',np.hstack([cv2.resize(np.vstack(q),(420,1260)) for q in(np.hstack([np.vstack(C[:3])]),np.vstack(C[3:]),np.vstack(N[:3]))])[...,::-1])
for k,t in enumerate(('pave','dalle','calade','enrobe','beton','stab')):cv2.imwrite(f'data/tex/sol_{t}.png',C[k][...,::-1]);cv2.imwrite(f'data/tex/sol_{t}_n.png',N[k][...,::-1])
