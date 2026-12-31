# MNT 1 m, MNS bati 0.5 m, hauteur arbres 1 m. Repere local, emprise -472..370 / -462..400
import numpy as np
from scipy import ndimage as nd
a=np.load("data/lhd.npy");X0,Y0,W,H=-472,-462,884,984
def ras(p,res,mode):
    w,h=int(W/res),int(H/res);i=((p[:,0]-X0)/res).astype(int).clip(0,w-1);j=((p[:,1]-Y0)/res).astype(int).clip(0,h-1);k=j*w+i
    r=np.full(w*h,np.nan)
    if mode=="mean":
        s=np.bincount(k,p[:,2],w*h);n=np.bincount(k,minlength=w*h);r[n>0]=s[n>0]/n[n>0]
    else:
        r[:]=-1e9;np.maximum.at(r,k,p[:,2]);r[r<-1e8]=np.nan
    return r.reshape(h,w)
def fill(r):
    m=np.isnan(r);i=nd.distance_transform_edt(m,return_distances=False,return_indices=True);return r[tuple(i)]
c=a[:,3];g=ras(a[(c==2)|(c==9)],1,"mean");m=np.isnan(g);d=fill(g)
for _ in range(60): d=np.where(m,nd.uniform_filter(d,5),d)
d=np.where(m,d,nd.gaussian_filter(d,.6));np.save("data/mnt.npy",d.astype("f4"))
b=a[(c==6)|(c==67)|(c==64)|(c==65)|(c==17)];np.save("data/bati_pts.npy",b)
r=ras(b,.5,"max");np.save("data/mns_bati.npy",r.astype("f4"))
v=ras(a[c==5],1,"max");np.save("data/veg.npy",v.astype("f4"))
print(np.isnan(g).mean(),np.nanmin(d),np.nanmax(d))
import matplotlib;matplotlib.use("Agg");import matplotlib.pyplot as plt
f,ax=plt.subplots(1,2,figsize=(18,9));e=[X0,X0+W,Y0,Y0+H]
ax[0].imshow(d,origin="lower",extent=e,cmap="terrain");ax[1].imshow(r,origin="lower",extent=e,cmap="viridis",vmin=15,vmax=80)
for q in ax:q.grid(alpha=.4);q.set_xticks(range(-400,400,50));q.set_yticks(range(-400,401,50));q.tick_params(labelsize=6)
plt.tight_layout();plt.savefig("ras.png",dpi=95)
