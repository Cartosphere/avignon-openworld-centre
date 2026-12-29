"""Jardin du Rocher des Doms : relevé 3DGS de l'auteur -> fichier compact dans le repère de la visite.
14 octets par splat, rangés par blocs de 256 (ordre de Morton), le tout compressé en gzip."""
import numpy as np,json,gzip,sys,cv2
from scipy.spatial import cKDTree
from scipy import ndimage as nd
T=np.load('lcc/doms1_pose.npz');R=json.load(open('data/repere.json'));cg,sg=np.cos(R['g']),np.sin(R['g'])
A=np.array([[cg,sg,0],[0,0,1],[sg,-cg,0]]);RT=A@T['R'];tr=A@(T['t']-[0,0,R['alt']])
pa=np.loadtxt('doms/poses.csv',delimiter=',')[:,1:4]@RT.T+tr;pa=pa[::10]
def ply(n):
    f=open('doms/point_cloud_%d.ply'%n,'rb');k=0
    while True:
        l=f.readline()
        if l.startswith(b'element vertex'):k=int(l.split()[-1])
        if l.startswith(b'end_header'):break
    a=np.fromfile(f,'<f4',k*17).reshape(k,17);return a
def monde(a):return (a[:,:3].astype('f8')@RT.T+tr).astype('f4')
def qrot(q): # produit de la rotation globale et de celle de chaque splat (w,x,y,z)
    from scipy.spatial.transform import Rotation as Ro
    w=Ro.from_matrix(RT).as_quat();a=np.array([w[3],w[0],w[1],w[2]]);b=q/np.linalg.norm(q,axis=1,keepdims=True).clip(1e-9)
    return np.c_[a[0]*b[:,0]-a[1]*b[:,1]-a[2]*b[:,2]-a[3]*b[:,3],a[0]*b[:,1]+a[1]*b[:,0]+a[2]*b[:,3]-a[3]*b[:,2],a[0]*b[:,2]-a[1]*b[:,3]+a[2]*b[:,0]+a[3]*b[:,1],a[0]*b[:,3]+a[1]*b[:,2]-a[2]*b[:,1]+a[3]*b[:,0]]
# zone : près du chemin parcouru et assez dense
a2=ply(2);P2=monde(a2);X0,Z0=pa[:,0].min()-32,pa[:,2].min()-32;N=512;C=(max(np.ptp(pa[:,0]),np.ptp(pa[:,2]))+64)/N
def ij(P):return ((P[:,0]-X0)/C).astype(int),((P[:,2]-Z0)/C).astype(int)
def dans(i,j):return (i>=0)&(i<N)&(j>=0)&(j<N)
D=np.zeros((N,N));i,j=ij(P2);m=dans(i,j)&(1/(1+np.exp(-a2[:,9]))>.3);np.add.at(D,(j[m],i[m]),1);D=cv2.GaussianBlur(D,(0,0),1.2/C)/C**2
gx,gz=np.meshgrid(X0+(np.arange(N)+.5)*C,Z0+(np.arange(N)+.5)*C);dp=cKDTree(pa[:,[0,2]]).query(np.c_[gx.ravel(),gz.ravel()])[0].reshape(N,N)
Z=(D>70)&(dp<17)|(dp<4);Z=nd.binary_closing(Z,iterations=int(4/C));Z=nd.binary_opening(Z,iterations=int(2.5/C));Z=nd.binary_fill_holes(Z);l,n=nd.label(Z);Z=l==1+np.argmax(np.bincount(l.ravel())[1:])
din=nd.distance_transform_edt(Z)*C;print('zone',int(Z.sum()*C*C),'m²')
cv2.imwrite('site/data/parc_zone.png',(np.clip(din/4,0,1)*255).astype('u1'));cv2.imwrite('doms/zone.png',np.hstack([(np.clip(din/4,0,1)*255),(D/300*255).clip(0,255)]))
def choix(a,P):
    al=1/(1+np.exp(-a[:,9]));s=np.exp(a[:,10:13]);i,j=ij(P);m=dans(i,j)&(al>.03);m[m]&=Z[j[m],i[m]];hb=P[:,1]<48;m&=hb&(s.max(1)<1.6)&(P[:,1]>pa[:,1].min()-5)
    return m
def range_(P,s,q,c,al,out):
    # ordre de Morton
    k=((P-P.min(0))/(np.ptp(P,axis=0).max()+1e-6)*2097151).astype(np.uint64)
    def e(v):
        v=(v|v<<np.uint64(32))&np.uint64(0x1f00000000ffff);v=(v|v<<np.uint64(16))&np.uint64(0x1f0000ff0000ff);v=(v|v<<np.uint64(8))&np.uint64(0x100f00f00f00f00f);v=(v|v<<np.uint64(4))&np.uint64(0x10c30c30c30c30c3);return (v|v<<np.uint64(2))&np.uint64(0x1249249249249249)
    o=np.argsort(e(k[:,0])|e(k[:,1])<<np.uint64(1)|e(k[:,2])<<np.uint64(2));o=o[:len(o)//256*256];P,s,q,c,al=P[o],np.log(s[o].clip(5e-4)),q[o],c[o],al[o];n=len(o);b=n//256
    def bloc(v):w=v.reshape(b,256,3);lo,hi=w.min(1),w.max(1);return lo.astype('<f4'),hi.astype('<f4'),(np.round((w-lo[:,None])/(hi-lo).clip(1e-6)[:,None]*255)).astype('u1').reshape(n,3)
    pl,ph,pq=bloc(P);sl,sh,sq=bloc(s);q=q*np.where(np.take_along_axis(q,np.abs(q).argmax(1)[:,None],1)<0,-1,1);im=np.abs(q).argmax(1);r=np.array([[1,2,3],[0,2,3],[0,1,3],[0,1,2]])[im];qq=np.round((np.take_along_axis(q,r,1)*2**.5*.5+.5)*255).clip(0,255).astype('u1')
    al=np.clip(al,0,1);h=np.array([n,b],'<u4').tobytes()+np.c_[pl,ph,sl,sh].astype('<f4').tobytes();corps=b''.join(v.T.tobytes() for v in(pq,sq,qq))+im.astype('u1').tobytes()+c.T.tobytes()+np.round(al*255).astype('u1').tobytes()
    d=gzip.compress(h+corps,6);open(out,'wb').write(d);print(out,n,'splats','%.1f Mo'%(len(d)/1e6))
MNT=np.load('data/mnt.npy')
def lot(a,P,m):
    a=a[m];P=P[m];c=np.clip(.5+.28209479*a[:,6:9],0,1);L=(P-[0,-R['alt'],0])@A;h=L[:,2]-nd.map_coordinates(MNT,[L[:,1]+419.5,L[:,0]+429.5],order=1,mode='nearest')
    # franges bleues : le ciel capté au bord des feuilles est ramené à la teinte du feuillage
    mx=np.maximum(c[:,0],c[:,1]);f=np.clip((h-1.7)/.6,0,1)*np.clip((c[:,2]-mx*.98)/.06,0,1);sa=np.clip(((c[:,2]-mx)/c[:,2].clip(.02)-.16)/.2,0,1)[:,None];t=np.c_[c[:,1]*.92,np.maximum(c[:,1],c[:,0]*.9),c[:,1]*.72]*sa+np.c_[c[:,:2],np.minimum(c[:,2],mx*.97)]*(1-sa);c=c*(1-f[:,None])+t*f[:,None]
    return P,np.exp(a[:,10:13]),qrot(a[:,13:17]),(c*255).round().astype('u1'),1/(1+np.exp(-a[:,9]))
KT=cKDTree(pa[:,[0,2]]);bas=lambda Q:Q[:,1]-pa[cKDTree(pa[:,[0,2]]).query(Q[:,[0,2]])[1],1]<.9;PR=float(sys.argv[1]) if len(sys.argv)>1 else 7
a1=ply(1);P1=monde(a1);m1=choix(a1,P1);m2=choix(a2,P2);print('dans la zone',m1.sum(),m2.sum())
g=1.5;cel=lambda P:np.round(P/g).astype(np.int64)@[1,4096,16777216]
u=np.unique(np.concatenate([np.round(P1[m1]/g),np.round(P2[m2]/g)]).astype(np.int64),axis=0);pr=u[(KT.query((u*g)[:,[0,2]])[0]<PR)&bas(u*g)]@np.array([1,4096,16777216]);m1&=np.isin(cel(P1),pr);m2&=~np.isin(cel(P2),pr) # niveau fin seulement au plus près du chemin
L=[np.concatenate(v) for v in zip(lot(a1,P1,m1),lot(a2,P2,m2))];print('fins',m1.sum(),'moyens',m2.sum());range_(*L,'site/data/parc.bin')
a3=ply(3);P3=monde(a3);range_(*lot(a3,P3,choix(a3,P3)),'site/data/parc_leger.bin')
json.dump(dict(x=float(X0),z=float(Z0),c=float(C*N)),open('site/data/parc.json','w'))
