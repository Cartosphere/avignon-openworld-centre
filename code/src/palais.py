"""Façades du Palais : maillage en relief depuis le scan (recalé), haut prolongé jusqu'au toit LiDAR HD"""
import numpy as np,pickle,cv2,fast_simplification as fs
from scipy import ndimage as nd
D=np.load('data/mns_bati.npy');m=np.isnan(D);D=D[tuple(nd.distance_transform_edt(m,return_distances=False,return_indices=True))]
mnt=np.load('data/mnt.npy');O=pickle.load(open('data/relief.pkl','rb'));dx,dy,dz,th=np.load('data/recale.npy');Rr=np.array([[np.cos(th),-np.sin(th)],[np.sin(th),np.cos(th)]]);o=np.array([20,-10.]);G=lambda p:(p-o)@Rr.T+o+[dx,dy]
if __name__=='__main__':
    R=.06;out={}
    for n,r in O.items():
        H_=int(({'A':84.5,'B':63,'D':69.5}[n]-r['z0'])/R);d,w=r['D'].astype(float),r['W'].astype(float);pd=max(0,H_-d.shape[0]);d=np.pad(d,((0,pd),(0,0)),mode='edge');w=np.pad(w,((0,pd),(0,0)));r=dict(r,col=np.pad(r['col'],((0,pd),(0,0),(0,0)),mode='edge'),W=w.astype('f4'));h,L=d.shape;x=(np.arange(L)+.5)*R
        # nu du mur : ligne de toit = max LiDAR 0,5-3 m derrière le nu
        xy=r['p0']+r['u']*x[:,None];zt=[]
        for e in(.6,1.2,1.8,2.6):
            q=G(xy-r['N']*e);zt.append(D[((q[:,1]+420)/.5).astype(int),((q[:,0]+430)/.5).astype(int)])
        zt=np.max(zt,0);zt=nd.median_filter(zt,61);zt=zt-r['z0']-dz # hauteur locale
        q=G(xy+r['N']*1.5);zs=nd.map_coordinates(mnt,[q[:,1]+419.5,q[:,0]+429.5],order=1)-r['z0']-dz
        # dernière ligne fiable par colonne, prolongée
        ok=w>.45;top=np.array([(np.where(ok[:,i])[0].max() if ok[:,i].any() else 0) for i in range(L)]);top=nd.median_filter(top,41);D2=d.copy();C2=r['col'].astype(float).copy()
        Z=np.arange(h)[:,None];
        band=np.stack([np.median(d[max(0,t-40):max(1,t-8),i]) for i,t in enumerate(top)]);band=nd.median_filter(band,25)
        a=np.clip((Z-(top[None]-6))/6.,0,1);D2=d*(1-a)+band[None]*a
        stone=np.median(C2[ok],0);out[n]=dict(r,D2=nd.median_filter(D2,3),top=top,zt=zt,zs=zs,a=a,stone=stone);print(n,'toit',np.percentile(zt+r['z0'],[5,50,95]).round(1),'sol',np.percentile(zs+r['z0'],[5,50,95]).round(1),'dernier fiable',np.percentile(top*R+r['z0'],[5,50,95]).round(1),stone.round())
    pickle.dump(out,open('data/relief2.pkl','wb'))
