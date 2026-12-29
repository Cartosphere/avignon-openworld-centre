"""Retire les faces que personne ne peut voir : dos des moulures, mitoyens enfermés, parties enterrées.
Une face est gardée dès qu'un rayon parti d'elle atteint le ciel ou l'endroit d'une autre surface."""
import numpy as np,numba as nb
@nb.njit(parallel=True,cache=True)
def tir(O,D,T,I,deb,n,H,G,zm):
    R=np.zeros(len(O),np.int32);X=np.zeros(len(O))
    for r in nb.prange(len(O)):
        o,d=O[r],D[r];av=1e9;ar=1e9;sg=0;h=(d[0]**2+d[1]**2)**.5;i=int(np.floor((o[0]+H)/G));j=int(np.floor((o[1]+H)/G));si=1 if d[0]>0 else -1;sj=1 if d[1]>0 else -1
        ti=((i+(si>0))*G-H-o[0])/d[0] if abs(d[0])>1e-9 else 1e9;tj=((j+(sj>0))*G-H-o[1])/d[1] if abs(d[1])>1e-9 else 1e9;di=G/abs(d[0]) if abs(d[0])>1e-9 else 1e9;dj=G/abs(d[1]) if abs(d[1])>1e-9 else 1e9
        while i>=0 and j>=0 and i<n and j<n:
            c=i*n+j
            for q in range(deb[c],deb[c+1]):
                A=T[I[q]];e0=A[1,0]-A[0,0];e1=A[1,1]-A[0,1];e2=A[1,2]-A[0,2];f0=A[2,0]-A[0,0];f1=A[2,1]-A[0,1];f2=A[2,2]-A[0,2];p0=d[1]*f2-d[2]*f1;p1=d[2]*f0-d[0]*f2;p2=d[0]*f1-d[1]*f0;de=e0*p0+e1*p1+e2*p2
                if abs(de)<1e-12:continue
                s0=o[0]-A[0,0];s1=o[1]-A[0,1];s2=o[2]-A[0,2];u=(s0*p0+s1*p1+s2*p2)/de
                if u<0 or u>1:continue
                q0=s1*e2-s2*e1;q1=s2*e0-s0*e2;q2=s0*e1-s1*e0;v=(d[0]*q0+d[1]*q1+d[2]*q2)/de
                if v<0 or u+v>1:continue
                l=(f0*q0+f1*q1+f2*q2)/de
                if l>1e-4:
                    if de<0:ar=min(ar,l)
                    elif l<av:av=l;sg=I[q]+1
            t=min(ti,tj)
            if min(av+.05,ar)<t or o[2]+d[2]*t>zm:break
            if ti<tj:i+=si;ti+=di
            else:j+=sj;tj+=dj
        R[r]=-1 if ar<1e8 and ar<av+.05 else sg;X[r]=av
    return R,X
def invisibles(M,cibles,bat,tours=10,lot=5,graine=1,H=480.,G=1.5):
    noms=[m for m in M if m not in('tronc','feuille')];T=np.concatenate([M[m][0][M[m][1]] for m in noms]).astype(float);N=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]);N/=np.maximum(np.linalg.norm(N,axis=1),1e-12)[:,None]
    n=int(2*H/G);lo=np.floor((T[:,:,:2].min(1)+H)/G).astype(int).clip(0,n-1);hi=np.floor((T[:,:,:2].max(1)+H)/G).astype(int).clip(0,n-1);c=(hi-lo+1).prod(1);I=np.repeat(np.arange(len(T)),c);o=np.arange(c.sum())-np.repeat(np.cumsum(c)-c,c);w=(hi-lo+1)[I,1];cel=(lo[I,0]+o//w)*n+lo[I,1]+o%w;k=np.argsort(cel,kind='stable');I=I[k];deb=np.searchsorted(cel[k],np.arange(n*n+1));zm=T[:,:,2].max()+.1
    from shapely import STRtree,points;tr=STRtree([p.buffer(-.03) for p in bat]);ded=np.concatenate([np.full(len(M[m][1]),m in('sol','toit')) for m in noms]);ded&=~(np.concatenate([np.full(len(M[m][1]),m=='toit') for m in noms])&(N[:,2]>.05))
    o=0;g=np.random.default_rng(graine);out={}
    for m in noms:
        nf=len(M[m][1])
        if m in cibles:
            vu=np.zeros(nf,bool)
            for t in range(tours):
                k=np.where(~vu)[0]
                if not len(k):break
                k=np.repeat(k,lot);i=o+k;P=(T[i]*g.dirichlet((.6,.6,.6),len(i))[:,:,None]).sum(1)+N[i]*.004;d=g.normal(size=(len(i),3));d/=np.linalg.norm(d,axis=1)[:,None];d+=N[i]*1.02;d/=np.linalg.norm(d,axis=1)[:,None]
                h_,x_=tir(P,d,T,I,deb,n,H,G,zm);ok=h_>=0;w=np.where(h_>0)[0];w=w[ded[h_[w]-1]]
                if len(w):Y=P[w]+d[w]*x_[w][:,None];ok[w[np.unique(tr.query(points(Y[:,:2]),predicate='within')[0])]]=False # sol ou sous-face de toit vus depuis l'intérieur
                vu[k[ok]]=True
            out[m]=vu
        o+=nf
    return out
