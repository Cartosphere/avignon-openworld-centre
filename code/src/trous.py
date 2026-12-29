"""Contrôle des murs manquants : depuis des points au sol hors bâtiments, part des rayons qui touchent d'abord l'envers d'une surface."""
import sys,pickle,numpy as np,numba as nb
from shapely import STRtree,points
sys.path.insert(0,'src')
def glb(p):
    """relit une carte exportée : mêmes axes que la scène"""
    import json;b=open(p,'rb').read();n=int.from_bytes(b[12:16],'little');G=json.loads(b[20:20+n]);bi=b[28+n:];R=json.load(open('data/repere.json'));c,q=np.cos(R['g']),np.sin(R['g']);D={5126:'<f4',5122:'<i2',5123:'<u2',5125:'<u4'};M={}
    for nd in G['nodes']:
        if 'mesh' not in nd or nd['name'].startswith('i_'):continue
        for pr in G['meshes'][nd['mesh']]['primitives']:
            def lire(i,k):A=G['accessors'][i];B_=G['bufferViews'][A['bufferView']];d=np.dtype(D[A['componentType']]);st=B_.get('byteStride',d.itemsize*k);r=np.frombuffer(bi,np.uint8,B_['byteLength'],B_['byteOffset'])[:st*A['count']].reshape(A['count'],st)[:,:d.itemsize*k];return np.frombuffer(r.tobytes(),d).reshape(-1,k)
            X=lire(pr['attributes']['POSITION'],3)*np.array(nd.get('scale',[1,1,1]));F=lire(pr['indices'],1).reshape(-1,3).astype(int);e,z,m=X[:,0],X[:,1],-X[:,2];V=np.c_[(e*c-m*q)/R['k'],(e*q+m*c)/R['k'],z+R['alt']];M.setdefault(nd['name'],[]).append(V[F])
    return {k:(np.concatenate(v).reshape(-1,3),np.arange(3*sum(map(len,v))).reshape(-1,3)) for k,v in M.items()}
S=pickle.load(open('data/scene_vis.pkl','rb'))
if len(sys.argv)>2:S=dict(S,m=glb(sys.argv[2]),trous=[])
B=pickle.load(open('data/bat.pkl','rb'));M=S['m'];T=[];NM=[]
for k in M:
    if k in('sol','eau','trottoir','feuille','jardin','jardin_feuille','mobilier','tronc','or','tuile') or k.startswith(('sol_','trot_')) or (k=='sombre' and len(sys.argv)<3):continue
    V,F=M[k][:2];T.append(V[F]);NM+=[k]*len(F)
if len(S.get('trous',[])):q=np.array(S['trous'],float);T+=[q[:,[0,1,2]],q[:,[0,2,3]]]
NM+=['trou']*(sum(map(len,T))-len(NM));NM=np.array(NM);T=np.concatenate(T).astype('f4');G=2.;H=float(sys.argv[1]) if len(sys.argv)>1 else 396;n=int(2*H/G)
lo=np.floor((T[:,:,:2].min(1)+H)/G).astype(int).clip(0,n-1);hi=np.floor((T[:,:,:2].max(1)+H)/G).astype(int).clip(0,n-1);c=(hi-lo+1).prod(1);I=np.repeat(np.arange(len(T)),c);o=np.arange(c.sum())-np.repeat(np.cumsum(c)-c,c);w=(hi-lo+1)[I,0];cel=(lo[I,0]+o%w)*n+lo[I,1]+o//w;k=np.argsort(cel,kind='stable');I=I[k];deb=np.searchsorted(cel[k],np.arange(n*n+1))
@nb.njit(parallel=True)
def tir(O,D,T,I,deb,n,H,G,mx):
    R=np.zeros(len(O),np.int32);X=np.zeros(len(O),np.float32)
    for r in nb.prange(len(O)):
        o,d=O[r],D[r];best=mx;sg=0;t=0.;last=-1
        while t<min(best+G,mx):
            i=int((o[0]+d[0]*t+H)/G);j=int((o[1]+d[1]*t+H)/G);t+=G*.35
            if i<0 or j<0 or i>=n or j>=n:break
            c=i*n+j
            if c==last:continue
            last=c
            for q in range(deb[c],deb[c+1]):
                A=T[I[q]];e=A[1]-A[0];f=A[2]-A[0];p0=d[1]*f[2]-d[2]*f[1];p1=d[2]*f[0]-d[0]*f[2];p2=d[0]*f[1]-d[1]*f[0];de=e[0]*p0+e[1]*p1+e[2]*p2
                if abs(de)<1e-9:continue
                s=o-A[0];u=(s[0]*p0+s[1]*p1+s[2]*p2)/de
                if u<0 or u>1:continue
                q0=s[1]*e[2]-s[2]*e[1];q1=s[2]*e[0]-s[0]*e[2];q2=s[0]*e[1]-s[1]*e[0];v=(d[0]*q0+d[1]*q1+d[2]*q2)/de
                if v<0 or u+v>1:continue
                l=(f[0]*q0+f[1]*q1+f[2]*q2)/de
                if l>.02 and (l<best-1e-3 or (l<best+1e-3 and de>0)):best=min(best,l);sg=(I[q]+1) if de>0 else -(I[q]+1)
        R[r]=sg;X[r]=best
    return R,X
Z=pickle.load(open('data/terrain.pkl','rb'))['v'].astype(float)
from scipy.spatial import cKDTree
g=np.random.default_rng(1);h=H-50;P=g.uniform(-h,h,(60000,2));tr=STRtree([b['P'].buffer(.7) for b in B]);P=np.delete(P,np.unique(tr.query(points(P),predicate='within')[0]),0);P=np.delete(P,np.unique(STRtree([r.buffer(2.6) for r in S['rem']]).query(points(P),predicate='within')[0]),0) if len(S['rem']) else P;P=P[STRtree([b['P'] for b in B]).query_nearest(points(P),return_distance=True,all_matches=False)[1]<12][:20000];z=Z[cKDTree(Z[:,:2]).query(P)[1],2]
if __import__('os').path.exists('data/terrain_av_verger.pkl'): # jardins du palais : niveau du sol posé, points noyés dans les murs écartés
    import verger as VG;import shapely
    p_=points(P);u_=shapely.contains(VG.UP,p_);b_=shapely.contains(VG.LO,p_);z=np.where(u_,VG.zh(P),np.where(b_,VG.ZB,z));k=~shapely.contains(VG.TOUT.boundary.buffer(1.5).union(shapely.LineString(VG.WL).buffer(.9)).union(shapely.LineString(VG.B1E).buffer(1.5)),p_);P,z=P[k],z[k]
O=np.repeat(np.c_[P,z+1.65],12,0);a=g.uniform(0,2*np.pi,len(O));e=g.uniform(-.02,.7,len(O));D=np.c_[np.cos(a)*np.cos(e),np.sin(a)*np.cos(e),np.sin(e)]
R,X=tir(O.astype('f4'),D.astype('f4'),T,I,deb,n,H,G,60.);k=R!=0;print('points',len(P),'rayons touchant',k.sum(),'envers vus %.2f %%'%(100*(R<0).sum()/k.sum()),'| 2 %.2f'%0);b=(R<0).reshape(-1,12).sum(1);np.save('data/trous.npy',np.c_[O[R<0],D[R<0],X[R<0]]);print('points voyant un trou %.1f %%'%(100*(b>0).mean()),'pires',P[np.argsort(-b)[:6]].round(0).tolist())

# contrôle vu du ciel : rayons plongeants, tout doit être touché à l'endroit
U_=[V[F] for k,(V,F,*_) in M.items() if k not in('feuille','tronc')];U_=np.concatenate(U_).astype('f4');lo=np.floor((U_[:,:,:2].min(1)+H)/G).astype(int).clip(0,n-1);hi=np.floor((U_[:,:,:2].max(1)+H)/G).astype(int).clip(0,n-1);c=(hi-lo+1).prod(1);J=np.repeat(np.arange(len(U_)),c);o=np.arange(c.sum())-np.repeat(np.cumsum(c)-c,c);w=(hi-lo+1)[J,0];cl=(lo[J,0]+o%w)*n+lo[J,1]+o//w;k=np.argsort(cl,kind='stable');J=J[k];db=np.searchsorted(cl[k],np.arange(n*n+1))
q=H-60;O2=np.c_[g.uniform(-q,q,(150000,2)),np.full(150000,120.)];a=g.uniform(0,2*np.pi,150000);D2=np.c_[np.cos(a)*.35,np.sin(a)*.35,np.full(150000,-1.)];D2/=np.linalg.norm(D2,axis=1)[:,None];R2,X2=tir(O2.astype('f4'),D2.astype('f4'),U_,J,db,n,H,G,170.);print('vu du ciel : rien %.2f %%, envers %.2f %%'%(100*(R2==0).mean(),100*(R2<0).mean()))
import collections as C
i=-R[R<0]-1;print(C.Counter(NM[i]).most_common(9));nz=np.cross(T[i,1]-T[i,0],T[i,2]-T[i,0]);nz=nz/np.linalg.norm(nz,axis=1)[:,None];print('toit vu par dessous',(nz[:,2]>.35).mean().round(2),'mur',(np.abs(nz[:,2])<.35).mean().round(2))
Y=O[R<0]+D[R<0]*X[R<0][:,None];Tb=STRtree([b['P'].buffer(.3) for b in B]);a_,b_=Tb.query(points(Y[:,:2]),predicate='within');print('batiments',[(k,n,B[k]['nature'],np.round(B[k]['P'].centroid.coords[0]).tolist(),len(B[k]['ring'])) for k,n in C.Counter(b_).most_common(14)]);print('hors batiment',1-len(set(a_))/len(Y))
np.save('data/trous.npy',np.c_[O[R<0],Y])
print('--- amas');mt=NM[i];ce=np.floor(Y[:,:2]/12).astype(int);kk=C.Counter(zip(mt,ce[:,0],ce[:,1]))
for (m_,x_,y_),c_ in kk.most_common(16):
    q=(mt==m_)&(ce[:,0]==x_)&(ce[:,1]==y_);bb=C.Counter(b_[np.isin(a_,np.where(q)[0])]).most_common(1);print(m_,c_,Y[q].mean(0).round(1).tolist(),'n',nz[q].mean(0).round(2).tolist(),'ecart z',Y[q][:,2].std().round(1),'bat',bb and (int(bb[0][0]),bb[0][1]))
