"""Assemble les deux secteurs en une seule grille (repère du centre), compacte en octets."""
import numpy as np,gzip,json
from concurrent.futures import ThreadPoolExecutor as X
a,b,e_=np.load('data/lum.npz'),np.load('gare/data/lum.npz'),np.load('est/data/lum.npz');x0,y0,nx,ny=-448,-1140,396,374;NZ=14
A=np.zeros((NZ,ny,nx,7,4),'f4');Z=np.zeros((ny,nx),'f4');V=np.zeros((ny,nx),bool)
from scipy import ndimage as nd
for D,dx,dy in((e_,734,-350),(b,-50,-742),(a,0,0)): # le centre passe par-dessus la gare
    H=float(D['H']);n=int(2*H/4);X_=x0+(np.arange(nx)+.5)*4-dx;Y_=y0+(np.arange(ny)+.5)*4-dy;i=(X_+H)/4-.5;j=(Y_+H)/4-.5;ii=np.where((i>=0)&(i<=n-1))[0];jj=np.where((j>=0)&(j<=n-1))[0];J,I=np.meshgrid(j[jj],i[ii],indexing='ij')
    for k in range(NZ):
        for s in range(7):
            for q in range(4):A[np.ix_([k],jj,ii,[s],[q])]=nd.map_coordinates(D['A'][k,...,s,q],[J,I],order=1)[None,:,:,None,None]
    Z[np.ix_(jj,ii)]=nd.map_coordinates(D['Z'],[J,I],order=1);V[np.ix_(jj,ii)]=True
ix=nd.distance_transform_edt(~V,return_distances=False,return_indices=True);A=A[:,ix[0],ix[1]];Z=Z[ix[0],ix[1]]
o={0:'ciel'};hs=[float(h) for h in a['heures']]
def ec(s):
    k=1. if s==0 else 2.2;q=np.empty(A.shape[:3]+(4,),'u1');q[...,0]=(A[...,s,0]*k*255).clip(0,255);q[...,1:]=(A[...,s,1:]*k/3*127.5+127.5).round().clip(0,255);d=gzip.compress(q.tobytes(),7);open(f'site/data/lum_{s}.bin','wb').write(d);return s,len(d),A[...,s,0].max()
for r in X(4).map(ec,range(7)):print(*r)
open('site/data/lum_sol.bin','wb').write(gzip.compress(np.round(Z*100).astype('<i2').tobytes(),7));json.dump(dict(x0=x0,y0=y0,nx=nx,ny=ny,nz=NZ,c=4,cz=2.5,z0=.6,heures=hs),open('site/data/lum.json','w'))
import cv2;cv2.imwrite('lum.png',np.hstack([cv2.flip(np.uint8(A[1,...,s,0]*255*(2 if s==0 else 3)).clip(0,255),0) for s in(0,3,5)]))
