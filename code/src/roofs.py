"""Toitures nettes : MNS 0,5 m échantillonné dans l'emprise + jupe verticale, puis décimation quadrique (plans et arêtes conservés)"""
import numpy as np,pickle,triangle as tr,fast_simplification as fs,sys
from scipy import ndimage as nd
from shapely.geometry import Polygon,Point,LineString
from shapely import contains_xy,line_interpolate_point,points,get_coordinates,shortest_line
from concurrent.futures import ProcessPoolExecutor
import cv2
D=np.load('data/mns_bati.npy');m=np.isnan(D);D=D[tuple(nd.distance_transform_edt(m,return_distances=False,return_indices=True))].astype('f4')
for _ in range(2):D=nd.median_filter(D,3)
D=cv2.bilateralFilter(D,7,.35,1.6)
z_=lambda x,y,o=1:nd.map_coordinates(D,[(np.asarray(y)+420)/.5-.5,(np.asarray(x)+430)/.5-.5],order=o,mode='nearest')
GR=np.load('data/mnt.npy')
def nettoie(P):
    """carte locale du MNS : creux parasites (emprise décalée, rue vue dans le toit) et pointes comblés par le voisin valide"""
    x0,y0,x1,y1=P.bounds;i0,j0=max(0,int((x0+430)/.5)-4),max(0,int((y0+420)/.5)-4);i1,j1=int((x1+430)/.5)+5,int((y1+420)/.5)+5;S=D[j0:j1,i0:i1].copy()
    gx,gy=np.meshgrid((np.arange(i0,i0+S.shape[1])+.5)*.5-430,(np.arange(j0,j0+S.shape[0])+.5)*.5-420);k=contains_xy(P,gx.ravel(),gy.ravel()).reshape(S.shape)
    if k.sum()<8:return S,i0,j0
    g=np.nanmin(nd.map_coordinates(np.nan_to_num(GR,nan=99),[gy[k]+419.5,gx[k]+429.5],order=1,mode='nearest'));r=np.percentile(S[k],62);h=r-g;A=P.area
    bas=k&(S<r-max(3.2,.4*h));l,n=nd.label(bas);mauv=np.zeros_like(k)
    for q in range(1,n+1):
        c=l==q;a=c.sum()*.25
        if a<max(14,min(.42*A,45)):mauv|=c
    haut=k&(S>np.percentile(S[k],94)+2.5);l,n=nd.label(haut)
    for q in range(1,n+1):
        c=l==q
        if c.sum()*.25<5:mauv|=c
    mauv=nd.binary_dilation(mauv)&k;ok=k&~mauv
    if ok.sum()<6:return S,i0,j0
    f=S[tuple(nd.distance_transform_edt(~ok,return_distances=False,return_indices=True))];S[~ok]=f[~ok];return S,i0,j0
def un(a):
    i,b=a;P=b['P'];big=i in(2,1,891,892,893,895,292,369)
    if big:z_=globals()['z_']
    else:
        S_,i0_,j0_=nettoie(P);z_=lambda x,y,o=1:nd.map_coordinates(S_,[(np.asarray(y)+420)/.5-.5-j0_,(np.asarray(x)+430)/.5-.5-i0_],order=o,mode='nearest')
    pas=.5;R=[np.array(r.coords)[:-1,:2] for r in [P.exterior,*P.interiors]];bd=[];seg=[];o=0
    for r in R:
        q=[]
        for p,c in zip(r,np.roll(r,-1,0)):
            n=max(1,int(np.hypot(*(c-p))/.6));q.append(p+(c-p)*np.linspace(0,1,n,endpoint=False)[:,None])
        q=np.concatenate(q);n=len(q);seg+=[(o+k,o+(k+1)%n) for k in range(n)];o+=n;bd.append(q)
    B=np.concatenate(bd);n=P.buffer(-.75);n=n if not n.is_empty else P.representative_point();e=get_coordinates(shortest_line(points(B),n)).reshape(-1,2,2)[:,1];zb=z_(e[:,0],e[:,1],0)
    x0,y0,x1,y1=P.bounds;gx,gy=np.meshgrid(np.arange(np.floor(x0*2)/2+.25,x1,pas),np.arange(np.floor(y0*2)/2+.25,y1,pas));gx,gy=gx.ravel(),gy.ravel();I=P.buffer(-.4);k=contains_xy(I,gx,gy) if not I.is_empty else np.zeros(len(gx),bool);gx,gy=gx[k],gy[k]
    A=dict(vertices=np.r_[B,np.c_[gx,gy]],segments=np.array(seg))
    if len(R)>1:A['holes']=np.array([Polygon(r).representative_point().coords[0] for r in R[1:]])
    t=tr.triangulate(A,'p');V=t['vertices'][:,:2];F=t['triangles'];nb=len(B);z=np.r_[zb,z_(gx,gy,0)];
    if len(V)>len(z):z=np.r_[z,z_(V[len(z):,0],V[len(z):,1],0)]
    # jupe
    V3=np.c_[V,z];S=np.c_[B,np.full(nb,z.min()-4)];nV=len(V3);s=np.array(seg);J=np.r_[np.c_[s[:,0],nV+s[:,1],s[:,1]],np.c_[s[:,0],nV+s[:,0],nV+s[:,1]]];G=np.r_[F,J];W=np.r_[V3,S]
    c=W.mean(0);cible=int(max(24,P.area/(2.0 if big else 4.2)+len(R[0])*4+(40 if big else 8)))
    if len(G)>cible:v,f=fs.simplify(((W-c)*1.).astype('f4'),G.astype('i4'),target_count=cible,agg=7);v=v.astype("f8")+c
    else:v,f=W,G
    q=v[f];nn=np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0]);nl=np.linalg.norm(nn,axis=1);bas=(q[:,:,2]<z.min()-1.5).any(1);hz=np.abs(nn[:,2])<.12*np.maximum(nl,1e-9);cen=q.mean(1);db=P.boundary.distance(points(cen[:,:2]));keep=~bas&~(hz&(db<.3))&(nl>1e-6);f=f[keep];nz=nn[keep][:,2];f=np.where((nz>=0)[:,None],f,f[:,::-1])
    # profils de corniche par arête
    us=np.unique(f);bv=v[us];db=P.boundary.distance(points(bv[:,:2]));bv=bv[db<.4];pr=[]
    for r in R:
        for p,c2 in zip(r,np.roll(r,-1,0)):
            L=np.hypot(*(c2-p));u=(c2-p)/max(L,1e-6);t_=(bv[:,:2]-p)@u;d=np.abs((bv[:,:2]-p)@np.array([-u[1],u[0]]));k=(d<.35)&(t_>-.3)&(t_<L+.3);t_=np.clip(t_[k],0,L);zz=bv[k][:,2]
            if len(t_)==0:j=np.argmin(np.hypot(*(bv[:,:2]-(p+c2)/2).T)) if len(bv) else 0;zz=np.array([bv[j,2] if len(bv) else z.mean()]);t_=np.array([L/2])
            o=np.argsort(t_);t_,zz=t_[o],zz[o];g=np.r_[True,np.diff(t_)>.05];pr.append((np.r_[0,t_[g],L] ,np.r_[zz[g][0],zz[g],zz[g][-1]]))
    return i,(v,f,pr)
if __name__=='__main__':
    B=pickle.load(open('data/bat.pkl','rb'));import time;t=time.time()
    with ProcessPoolExecutor(5) as ex:R=dict(ex.map(un,[(i,dict(P=b['P'])) for i,b in enumerate(B)],chunksize=16))
    print(len(R),'toits',sum(len(r[1]) for r in R.values()),'triangles',round(time.time()-t),'s');pickle.dump(R,open('data/roofs.pkl','wb'))
