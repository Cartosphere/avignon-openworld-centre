"""Lumière indirecte : visibilité du ciel et rebond du soleil sur les façades, dans une grille 4 m x 4 m x 2,5 m au-dessus du sol.
usage : lumiere.py demi-emprise sortie.npz   (dossier courant : secteur)"""
import sys,pickle,json,numpy as np,numba as nb,time
from scipy.spatial import cKDTree
from scipy import ndimage as nd
t0=time.time();H,out=float(sys.argv[1]),sys.argv[2];CX,CZ,NZ,NR=4.,2.5,14,72;HEURES=[9,10.5,13.5,15.6,17,18.3];DECL=-9.5
nb.set_num_threads(int(sys.argv[3]) if len(sys.argv)>3 else 6)
R=json.load(open('data/repere.json'));M=pickle.load(open('data/scene_vis.pkl','rb'))['m'];T=[]
for k in M:
    if k in('eau','feuille','jardin_feuille','mobilier','tronc','or','tuile','trottoir','bassin'):continue
    V,F=M[k][:2];t=np.asarray(V,'f8')[F];a=np.linalg.norm(np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]),axis=1)/2;T.append(t[a>(.02 if k=='sol' else .12)])
T=np.concatenate(T).astype('f4');G=2.;E=H+40;n=int(2*E/G);T=T[(np.abs(T[:,:,:2]).max((1,2))<E)]
lo=np.floor((T[:,:,:2].min(1)+E)/G).astype(int).clip(0,n-1);hi=np.floor((T[:,:,:2].max(1)+E)/G).astype(int).clip(0,n-1);c=(hi-lo+1).prod(1);I=np.repeat(np.arange(len(T)),c);o=np.arange(c.sum())-np.repeat(np.cumsum(c)-c,c);w=(hi-lo+1)[I,0];cel=(lo[I,0]+o%w)*n+lo[I,1]+o//w;k=np.argsort(cel,kind='stable');I=I[k];deb=np.searchsorted(cel[k],np.arange(n*n+1))
zmx=np.full(n*n,-99.,'f4');np.maximum.at(zmx,cel[k],T[I,:,2].max(1)) # sommet de chaque case : saute les cases survolées
TN=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]);TN=(TN/np.linalg.norm(TN,axis=1)[:,None]).astype('f4')
def soleil(h):
    H_=np.radians((h-13.7)*15);d=np.radians(DECL);L=np.radians(R['lat']);sa=np.sin(L)*np.sin(d)+np.cos(L)*np.cos(d)*np.cos(H_);el=np.arcsin(sa);az=np.arccos(np.clip((np.sin(d)-sa*np.sin(L))/(np.cos(el)*np.cos(L)),-1,1));az=2*np.pi-az if H_>0 else az
    v=np.array([np.sin(az)*np.cos(el),max(.045,sa),-np.cos(az)*np.cos(el)]);v/=np.linalg.norm(v);c,s=np.cos(R['g']),np.sin(R['g']);return v[0]*c+v[2]*s,v[0]*s-v[2]*c,v[1]
SO=np.array([soleil(h) for h in HEURES],'f4')
@nb.njit(fastmath=True)
def tir(o,d,T,I,deb,zmx,n,E,G,mx,anyhit): # parcours exact des cases (DDA)
    i=int((o[0]+E)/G);j=int((o[1]+E)/G);si=1 if d[0]>0 else -1;sj=1 if d[1]>0 else -1;dx=abs(G/d[0]) if abs(d[0])>1e-7 else 1e9;dy=abs(G/d[1]) if abs(d[1])>1e-7 else 1e9
    tx=(((i+(si>0))*G-E)-o[0])/d[0] if abs(d[0])>1e-7 else 1e9;ty=(((j+(sj>0))*G-E)-o[1])/d[1] if abs(d[1])>1e-7 else 1e9;t=0.;best=mx;sg=0
    while t<best and 0<=i<n and 0<=j<n:
        tn=min(tx,ty);c=i*n+j
        if min(o[2]+d[2]*t,o[2]+d[2]*min(tn,mx))<=zmx[c]:
            for q in range(deb[c],deb[c+1]):
                A=T[I[q]];e0=A[1,0]-A[0,0];e1=A[1,1]-A[0,1];e2=A[1,2]-A[0,2];f0=A[2,0]-A[0,0];f1=A[2,1]-A[0,1];f2=A[2,2]-A[0,2]
                p0=d[1]*f2-d[2]*f1;p1=d[2]*f0-d[0]*f2;p2=d[0]*f1-d[1]*f0;de=e0*p0+e1*p1+e2*p2
                if abs(de)<1e-9:continue
                s0=o[0]-A[0,0];s1=o[1]-A[0,1];s2=o[2]-A[0,2];u=(s0*p0+s1*p1+s2*p2)/de
                if u<0 or u>1:continue
                q0=s1*e2-s2*e1;q1=s2*e0-s0*e2;q2=s0*e1-s1*e0;v=(d[0]*q0+d[1]*q1+d[2]*q2)/de
                if v<0 or u+v>1:continue
                l=(f0*q0+f1*q1+f2*q2)/de
                if l>.03 and l<best:
                    best=l;sg=(I[q]+1) if de>0 else -(I[q]+1)
                    if anyhit:return sg,best
        t=tn
        if tx<ty:tx+=dx;i+=si
        else:ty+=dy;j+=sj
    return sg,best
@nb.njit(parallel=True,fastmath=True)
def calc(P,D,T,TN,I,deb,zmx,n,E,G,SO):
    N=len(P);K=len(D);S=len(SO);A=np.zeros((N,1+S,4),np.float32);env=np.zeros(N,np.float32)
    for r in nb.prange(N):
        o=P[r];ph=(r*.61803398875)%1.*6.2831853;ca=np.cos(ph);sa=np.sin(ph);h=np.empty(3,np.float32)
        d=np.empty(3,np.float32)
        for k in range(K):
            d[0]=D[k,0]*ca-D[k,1]*sa;d[1]=D[k,0]*sa+D[k,1]*ca;d[2]=D[k,2];g,t=tir(o,d,T,I,deb,zmx,n,E,G,260.,False)
            if g==0:
                if d[2]>0:
                    A[r,0,0]+=1
                    for q in range(3):A[r,0,1+q]+=d[q]
                continue
            if g<0:env[r]+=1
            m=TN[abs(g)-1];sg=-1. if m[0]*d[0]+m[1]*d[1]+m[2]*d[2]>0 else 1.
            for q in range(3):h[q]=o[q]+d[q]*(t-.05)
            for s in range(S):
                co=sg*(m[0]*SO[s,0]+m[1]*SO[s,1]+m[2]*SO[s,2])
                if co<=.01:continue
                g2,_=tir(h,SO[s],T,I,deb,zmx,n,E,G,320.,True)
                if g2==0:
                    A[r,1+s,0]+=co
                    for q in range(3):A[r,1+s,1+q]+=co*d[q]
        for s in range(1+S):
            A[r,s,0]/=K
            for q in range(3):A[r,s,1+q]*=3./K
        env[r]/=K
    return A,env
Z=pickle.load(open('data/terrain.pkl','rb'))['v'].astype(float);NX=int(2*H/CX);x=(np.arange(NX)+.5)*CX-H;X,Y=np.meshgrid(x,x);Zg=Z[cKDTree(Z[:,:2]).query(np.c_[X.ravel(),Y.ravel()],k=4)[1],2].mean(1).reshape(NX,NX);Zg=nd.gaussian_filter(Zg,.6)
z=Zg[None]+.6+np.arange(NZ)[:,None,None]*CZ;P=np.stack([np.broadcast_to(X,z.shape),np.broadcast_to(Y,z.shape),z],-1).reshape(-1,3).astype('f4')
i=np.arange(NR)+.5;f=np.arccos(1-2*i/NR);a=np.pi*(1+5**.5)*i;D=np.c_[np.cos(a)*np.sin(f),np.sin(a)*np.sin(f),np.cos(f)].astype('f4')
print('triangles',len(T),'cellules',len(P),'prépa %.0f s'%(time.time()-t0),flush=True);calc(P[:8],D,T,TN,I,deb,zmx,n,E,G,SO);t1=time.time();Q=len(P)//40;calc(P[::40].copy(),D,T,TN,I,deb,zmx,n,E,G,SO);print('estimation %.0f s'%((time.time()-t1)*40),flush=True)
A,env=calc(P,D,T,TN,I,deb,zmx,n,E,G,SO);A=A.reshape(NZ,NX,NX,-1,4);bad=(env.reshape(NZ,NX,NX)>.22)
ix=nd.distance_transform_edt(bad,sampling=(1.5,1,1),return_distances=False,return_indices=True);A=A[tuple(ix)] # cellules dans les murs : valeur de la rue voisine
g=(~bad).astype('f4');w=nd.uniform_filter(g,3)+1e-3 # lissage entre cellules valides
for s in range(A.shape[3]):
    for q in range(4):A[...,s,q]=np.where(bad,A[...,s,q],.45*A[...,s,q]+.55*nd.uniform_filter(A[...,s,q]*g,3)/w)
np.savez(out,A=A.astype('f4'),Z=Zg.astype('f4'),H=H,heures=HEURES);print('fini %.0f s'%(time.time()-t0),'dans les murs %.0f %%'%(100*bad.mean()),'ciel moyen à 1 m',A[0,...,0,0].mean().round(3))
