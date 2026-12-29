"""Jardin du Rocher des Doms : bassin et maillage de marche tirés du maillage du relevé de l'auteur (doms/mesh.npz, repère local)."""
import numpy as np,json,gzip,cv2,fast_simplification as fs
from scipy import ndimage as nd
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
R=json.load(open('data/repere.json'));cg,sg=np.cos(R['g']),np.sin(R['g']);A=np.array([[cg,sg,0],[0,0,1],[sg,-cg,0]])*[[R['k']],[1],[R['k']]]
z=np.load('doms/mesh.npz');V=z['V'].astype('f8');F=z['F'];j=json.load(open('site/data/parc.json'))
# bassin : vide entouré par le maillage
x0,y0,x1,y1,r=70,70,120,150,6;W,H=(x1-x0)*r,(y1-y0)*r;c=V[F].mean(1);m=(c[:,2]<56.5)&(c[:,0]>x0)&(c[:,0]<x1)&(c[:,1]>y0)&(c[:,1]<y1);O=np.zeros((H,W),'u1')
for t in V[F[m]][:,:,:2]:cv2.fillConvexPoly(O,np.round((t-[x0,y1])*[r,-r]).astype('i4'),1)
E=nd.binary_dilation(O,iterations=2);l,n=nd.label(~E);b=l==l[int((y1-130)*r),int((94-x0)*r)];b=nd.binary_dilation(b,iterations=3);b=nd.binary_fill_holes(b);b=nd.binary_opening(b,iterations=4);print('bassin',b.sum()/r/r,'m²',[int(v) for v in np.array(np.where(b)).min(1)],[int(v) for v in np.array(np.where(b)).max(1)],'taille',H,W)
an=nd.binary_dilation(b,iterations=4)&~b;v=V[(V[:,0]>x0)&(V[:,0]<x1)&(V[:,1]>y0)&(V[:,1]<y1)&(V[:,2]<56.5)];i,k=((v[:,0]-x0)*r).astype(int),((y1-v[:,1])*r).astype(int);q=an[k.clip(0,H-1),i.clip(0,W-1)];niv=float(np.percentile(V[np.hypot(V[:,0]-96,V[:,1]-125.5)<2.5,2],5));print('niveau',round(niv,2),np.percentile(v[q,2],[2,10,30,50]).round(2))
ct=max(cv2.findContours(b.astype('u1'),cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE)[0],key=len)[:,0].astype(float);ct=np.c_[nd.gaussian_filter1d(ct[:,0],3,mode='wrap'),nd.gaussian_filter1d(ct[:,1],3,mode='wrap')][::6];P=np.c_[x0+ct[:,0]/r,y1-ct[:,1]/r,np.full(len(ct),niv-R['alt'])]@A.T
j['bassin']=P[:,[0,2]].round(2).tolist();j['niveau']=round(float(P[0,1]),2)
# marche : tout ce qui est à moins de 2,2 m du sol, sans les morceaux flottants
Z=cv2.imread('site/data/parc_zone.png',0);X=V.copy();X[:,2]-=R['alt'];X=X@A.T;c=X[F].mean(1);N=Z.shape[0];zz=Z[((c[:,2]-j['z'])/j['c']*N).astype(int).clip(0,N-1),((c[:,0]-j['x'])/j['c']*N).astype(int).clip(0,N-1)]>10
s=np.load('data/mnt.npy');h=c[:,1]+R['alt']-nd.map_coordinates(s,[V[F].mean(1)[:,1]+419.5,V[F].mean(1)[:,0]+429.5],order=1,mode='nearest');F=F[zz&(h<2.2)&(h>-1.5)]
nc,l=connected_components(coo_matrix((np.ones(2*len(F)),(np.r_[F[:,0],F[:,1]],np.r_[F[:,1],F[:,2]])),shape=(len(X),)*2),directed=False);k=np.bincount(l[F[:,0]],minlength=nc);F=F[k[l[F[:,0]]]>900];u,i=np.unique(F,return_inverse=True);v_,f_=fs.simplify(X[u].astype('f4'),i.reshape(-1,3).astype('i4'),target_count=150000,agg=4);print('marche',len(F),'->',len(f_))
lo,hi=v_.min(0),v_.max(0);d=np.array([len(v_),len(f_)],'<u4').tobytes()+np.r_[lo,hi].astype('<f4').tobytes()+np.round((v_-lo)/(hi-lo)*65535).astype('<u2').tobytes();d+=b'\0'*(-len(d)%4)+f_.astype('<u4').tobytes();open('site/data/parc_marche.bin','wb').write(gzip.compress(d,8));print(len(gzip.compress(d,8))/1e6,'Mo');
T=np.load('lcc/doms1_pose.npz');p=np.loadtxt('doms/poses.csv',delimiter=',')[:,1:4]@T['R'].T+T['t'];p[:,2]-=R['alt'];p=p@A.T;g=np.unique(np.round(p/2.5).astype(int),axis=0)*2.5;j['chemin']=g.round(1).ravel().tolist();print('chemin',len(g));json.dump(j,open('site/data/parc.json','w'))
