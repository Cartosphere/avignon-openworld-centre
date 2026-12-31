"""Un arbre du parking des allées de l'Oulle est classé « sol » dans le LiDAR HD : le terrain y montait en cône de 6 m.
Le sol est ramené au plan des alentours, l'arbre est rajouté. À relancer après sudouest/src/terrain.py."""
import numpy as np,pickle
d='sudouest/data/';x,y=267.,361.
m=np.load(d+'mnt.npy');yy,xx=np.mgrid[:m.shape[0],:m.shape[1]];X=xx-471.5;Y=yy-461.5;r=np.hypot(X-x,Y-y);c=(r>=9)&(r<13)
co=np.linalg.lstsq(np.c_[X[c]-x,Y[c]-y,np.ones(c.sum())],m[c].astype(float),rcond=None)[0];pl=lambda a,b:co[0]*(a-x)+co[1]*(b-y)+co[2];po=lambda q:np.clip((10-q)/2,0,1)
np.save(d+'mnt.npy',np.where(r<10,m*(1-po(r))+pl(X,Y)*po(r),m).astype(m.dtype))
for f in('terrain','terrain_avant_passages','terrain_brut','terrain_plat'):
    T=pickle.load(open(d+f+'.pkl','rb'));v=np.array(T['v']);w=po(np.hypot(v[:,0]-x,v[:,1]-y));v[:,2]=v[:,2]*(1-w)+pl(v[:,0],v[:,1])*w;T['v']=v
    if np.shape(T.get('z'))==(785,785):gx,gy=np.meshgrid(np.arange(-392,393.),np.arange(-392,393.));W=po(np.hypot(gx-x,gy-y));T['z']=T['z']*(1-W)+pl(gx,gy)*W
    pickle.dump(T,open(d+f+'.pkl','wb'))
s=np.asarray(np.load(d+'lhd.npy',mmap_mode='r'));k=np.hypot(s[:,0]-x,s[:,1]-y)<6;q=s[k];q=q[(q[:,3]==1)&(q[:,2]>co[2]+2)];h=float(np.percentile(q[:,2],98)-co[2]);A=np.load(d+'arbres.npy')
if not (np.hypot(A[:,0]-266.8,A[:,1]-360.3)<4).any():np.save(d+'arbres.npy',np.r_[A,[[266.8,360.3,pl(266.8,360.3),h,3.6]]])
print('sol %.2f, arbre %.1f m'%(co[2],h))
