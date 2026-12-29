import numpy as np,json,cv2
from scipy import ndimage as nd
T=np.load('lcc/doms1_pose.npz');f=open('doms/mesh.ply','rb');nv=nf=0
while True:
    l=f.readline()
    if l.startswith(b'element vertex'):nv=int(l.split()[-1])
    if l.startswith(b'element face'):nf=int(l.split()[-1])
    if l.startswith(b'end_header'):break
V=np.fromfile(f,'<f4',nv*3).reshape(nv,3).astype('f8')@T['R'].T+T['t'];F=np.fromfile(f,np.dtype([('n','u1'),('i','<u4',3)]),nf)['i'].astype(int);np.savez('doms/mesh.npz',V=V.astype('f4'),F=F.astype('i4'));print(V.min(0),V.max(0),len(F))
f=open('doms/point_cloud_2.ply','rb');n=0
while True:
    l=f.readline()
    if l.startswith(b'element vertex'):n=int(l.split()[-1])
    if l.startswith(b'end_header'):break
a=np.fromfile(f,'<f4',n*17).reshape(n,17);P=a[:,:3].astype('f8')@T['R'].T+T['t'];al=1/(1+np.exp(-a[:,9]));c=(np.clip(.5+.28209479*a[:,6:9],0,1)*255).astype('u1')
x0,y0,x1,y1=70,95,120,150;r=8;W,H=(x1-x0)*r,(y1-y0)*r
def pix(Q):return ((Q[:,0]-x0)*r).astype(int),((y1-Q[:,1])*r).astype(int)
Zm=np.full((H,W),np.nan);i,j=pix(V);m=(i>=0)&(i<W)&(j>=0)&(j<H)&(V[:,2]<57);o=np.argsort(V[m,2]);Zm[j[m][o],i[m][o]]=V[m,2][o]
i,j=pix(P);m=(i>=0)&(i<W)&(j>=0)&(j<H)&(al>.3)&(P[:,2]<55.6)&(P[:,2]>53);I=np.zeros((H,W,3),'u1');o=np.argsort(P[m,2]);I[j[m][o],i[m][o]]=c[m][o][:,::-1]
hz=cv2.applyColorMap(((np.nan_to_num(Zm,nan=53)-53.5)/3*255).clip(0,255).astype('u1'),cv2.COLORMAP_TURBO);hz[np.isnan(Zm)]=0
out=np.hstack([I,hz]);
for g in range(x0,x1,10):cv2.putText(out,str(g),((g-x0)*r,12),0,.4,(255,255,255),1);cv2.line(out,((g-x0)*r,0),((g-x0)*r,H),(70,70,70),1)
for g in range(y0,y1,10):cv2.putText(out,str(g),(0,(y1-g)*r),0,.4,(255,255,255),1);cv2.line(out,(0,(y1-g)*r),(W,(y1-g)*r),(70,70,70),1)
cv2.imwrite('doms/bassin.png',out)
