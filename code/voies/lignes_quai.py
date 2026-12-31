"""lignes de rupture du quai de la Ligne (haut du mur, bord de l'eau) relevées dans le LiDAR HD -> loin/quai.json (repère centre)"""
import numpy as np,json
from scipy.ndimage import median_filter as mf,gaussian_filter1d as gf
from shapely.geometry import LineString
L=[]
for f,ox,oy in(('data/lhd.npy',0,0),('ligne/data/lhd.npy',734,434)):
    a=np.load(f,mmap_mode='r');k=(a[:,0]+ox>200)&(a[:,0]+ox<690)&(a[:,1]+oy>180)&(a[:,1]+oy<275);a=np.array(a[k][:,:4]).astype('f8');a[:,0]+=ox;a[:,1]+=oy;L.append(a[(a[:,0]<345) if ox==0 else (a[:,0]>=345)])
G=np.concatenate(L);G=G[(G[:,3]==2)|(G[:,3]==9)]
l=LineString([(212,251),(233,250),(239,251),(270,252),(318,254),(339,254),(395,256),(439,258),(464,257),(495,254),(515,251),(529,248),(616,225),(644,215),(675,202)]);R=[]
for s in np.arange(4,l.length-4,2.):
    c=np.array(l.interpolate(s).coords[0]);u=np.array(l.interpolate(s+4).coords[0])-np.array(l.interpolate(max(s-4,0)).coords[0]);u/=np.hypot(*u);n=np.array([-u[1],u[0]]);d=G[:,:2]-c;t,e=d@u,d@n;q=abs(t)<1.3;b=np.arange(-14,14,.25);z=np.full(len(b),np.nan)
    for i,v in enumerate(b):
        k=q&(abs(e-v)<.2)
        if k.sum()>1:z[i]=np.median(G[k,2])
    f=np.isfinite(z);zi=np.interp(b,b[f],z[f]);j=[(zi[i-3]-zi[i+3],i) for i in range(4,len(b)-4) if b[i]<3];dz,i=max(j);zh=np.median(zi[max(0,i-9):i-3]);zb=np.median(zi[i+4:i+11]);i0=i-3+int(np.argmax(zi[i-3:i+4]<(zh+zb)/2));w=np.where((b>b[i0]+2.5)&(zi<zb-.75))[0];eau=b[w[0]] if len(w) else np.nan
    R.append([*c,*n,b[i0],zh,zb,dz,eau])
R=np.array(R);ok=np.isfinite(R[:,8]);eau=np.interp(np.arange(len(R)),np.where(ok)[0],R[ok,8]);e=gf(mf(R[:,4],9,mode='nearest'),1.2,mode='nearest');eau=gf(mf(eau,9,mode='nearest'),1.2,mode='nearest');zh=gf(mf(R[:,5],7,mode='nearest'),1.5,mode='nearest');zb=gf(mf(R[:,6],7,mode='nearest'),1.5,mode='nearest')
M=R[:,:2]+R[:,2:4]*e[:,None];E=R[:,:2]+R[:,2:4]*eau[:,None]
for i in range(0,len(R),6):print('(%.0f,%.1f) %.1f>%.1f dz%.1f eau %.1f%s'%(*M[i],zh[i],zb[i],R[i,7],E[i,1],'' if ok[i] else '?'),end=' ; ')
k=np.where(zh-zb>.45)[0];i0,i1=k.min(),k.max()+1;print('\nmur de',M[i0].round(1),'à',M[i1-1].round(1),'écart brut max',np.abs(R[:,4]-e)[i0:i1].max().round(2));eo=[bool(o) for o in ok]
json.dump(dict(M=M[i0:i1].round(3).tolist(),zh=zh[i0:i1].round(3).tolist(),zb=zb[i0:i1].round(3).tolist(),E=E[i0:i1].round(3).tolist(),bord=eo[i0:i1]),open('loin/quai.json','w'))
