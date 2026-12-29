import numpy as np,cv2,json
from scipy import ndimage as nd
# couleur du sol vue de dessus, d'après les splats bas (sous les arbres), au pas de l'ortho
T=np.load('lcc/doms1_pose.npz');M=np.load('data/mnt.npy');acc=None
O=cv2.imread('data/ortho.png');print('ortho',O.shape)
k=O.shape[0]/704;x0,y0,x1,y1=55,60,165,175;W,H=int((x1-x0)*k),int((y1-y0)*k);S=np.zeros((H,W,3));N=np.zeros((H,W))
for f in ('doms/point_cloud_1.ply','doms/point_cloud_2.ply'):
    h=open(f,'rb');n=0
    while True:
        l=h.readline()
        if l.startswith(b'element vertex'):n=int(l.split()[-1])
        if l.startswith(b'end_header'):break
    a=np.fromfile(h,'<f4',n*17).reshape(n,17);P=a[:,:3].astype('f8')@T['R'].T+T['t'];al=1/(1+np.exp(-a[:,9]));c=np.clip(.5+.28209479*a[:,6:9],0,1)
    z=P[:,2]-nd.map_coordinates(M,[P[:,1]+419.5,P[:,0]+429.5],order=1,mode='nearest');i=((P[:,0]-x0)*k).astype(int);j=((y1-P[:,1])*k).astype(int);m=(z>-.6)&(z<.45)&(al>.35)&(i>=0)&(i<W)&(j>=0)&(j<H);w=al[m]*np.exp(-np.abs(z[m])*2)*np.exp(a[m,10:13]).max(1).clip(.005,.2)
    for q in range(3):np.add.at(S[...,q],(j[m],i[m]),w*c[m,2-q])
    np.add.at(N,(j[m],i[m]),w);print(f,n,m.sum())
s=1.0;Sg=np.stack([nd.gaussian_filter(S[...,q],s) for q in range(3)],-1);Ng=nd.gaussian_filter(N,s);S2=np.stack([nd.gaussian_filter(S[...,q],5) for q in range(3)],-1);N2=nd.gaussian_filter(N,5)
t=np.percentile(Ng[Ng>0],20);a=np.clip(Ng/t,0,1)[...,None];C=(Sg/np.maximum(Ng,1e-9)[...,None])*a+(S2/np.maximum(N2,1e-9)[...,None])*(1-a);cv2.imwrite('doms/sol_scan.png',(C*255).clip(0,255).astype('u1'))
np.savez_compressed('doms/sol_scan.npz',C=(C*255).clip(0,255).astype('u1'),N=(N2>np.percentile(N2[N2>0],8)))
r=O[int((352-y1)*k):int((352-y1)*k)+H,int((x0+352)*k):int((x0+352)*k)+W];cv2.imwrite('doms/cmp.png',cv2.resize(np.hstack([r,(C*255).clip(0,255).astype('u1')]),(1500,int(1500*H/W/2))))
