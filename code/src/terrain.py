import numpy as np,json,pickle
from scipy import ndimage as nd
from shapely.geometry import shape,Polygon,box
from shapely.ops import unary_union
from shapely import contains_xy,affinity
import fast_simplification as fs
X0,Y0=-430,-420;H=350.
mnt=np.load("data/mnt.npy").astype("f8")
# eau
W=[]
for f in json.load(open("data/surface_hydrographique.json")):
    if "coulement" in f["properties"]["nature"]:W.append(affinity.translate(shape(f["geometry"]),-845000,-6318600).buffer(0))
W=unary_union(W).intersection(box(-430,-420,370,480))
a=np.load("data/lhd.npy");e=a[a[:,3]==9];k=contains_xy(W,e[:,0],e[:,1]);zw=float(np.median(e[k,2]));print("niveau Rhone",zw,"m2",W.intersection(box(-350,-350,350,350)).area)
gx,gy=np.meshgrid(np.arange(-350,351.),np.arange(-350,351.))
z=nd.map_coordinates(mnt,[gy-Y0-.5,gx-X0-.5],order=1,mode="nearest")
inw=contains_xy(W,gx.ravel(),gy.ravel()).reshape(gx.shape);d=nd.distance_transform_edt(inw);z=np.where(inw,np.minimum(z,zw-.3-np.minimum(d*.25,3)),z)
n=701;i=np.arange(n*n).reshape(n,n);q=np.stack([i[:-1,:-1],i[:-1,1:],i[1:,1:],i[1:,:-1]],-1).reshape(-1,4);F=np.r_[q[:,[0,1,2]],q[:,[0,2,3]]]
V=np.c_[gx.ravel(),gy.ravel(),z.ravel()]
v,f=fs.simplify(V.astype("f4"),F.astype("i4"),target_count=70000,agg=4)
print(len(v),len(f),v.min(0),v.max(0))
c=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]);b=c[:,2]<0;f[b]=f[b][:,::-1]
w=W.intersection(box(-350,-350,350,350))
pickle.dump(dict(v=v,f=f,zw=zw,eau=[np.array(g.exterior.coords) for g in getattr(w,"geoms",[w]) if g.geom_type=="Polygon"],z=z),open("data/terrain.pkl","wb"))
# arbres : maxima locaux de la canopee
veg=np.load("data/veg.npy");ch=np.nan_to_num(veg-mnt,nan=0).clip(0,32);g=nd.gaussian_filter(ch,.8);T=[]
for r in (5,3,2):
    M=(g==nd.maximum_filter(g,footprint=np.hypot(*np.mgrid[-r:r+1,-r:r+1])<=r))&(g>(9 if r==5 else 4 if r==3 else 2.2))&(g<(99 if r==5 else 9 if r==3 else 4))
    for j,i2 in zip(*np.where(M)):
        x,y=i2+X0+.5,j+Y0+.5;h=ch[j,i2]
        if abs(x)<349 and abs(y)<349 and all(np.hypot(x-t[0],y-t[1])>.55*max(3,(t[4]+r)*.7) for t in T):T.append((x,y,mnt[j,i2],h,r))
O=[]
for x,y,z0,h,r in T:
    j,i2=int(y-Y0),int(x-X0);w=ch[max(0,j-9):j+10,max(0,i2-9):i2+10]>h*.45;yy,xx=np.mgrid[-9:10,-9:10]
    if w.shape!=(19,19):continue
    l,_=nd.label(w);A=((l==l[9,9])&(np.hypot(xx,yy)<9)).sum() if l[9,9] else 4;O.append((x,y,z0,h,float(np.clip(np.sqrt(A/np.pi)*.8,1,6.5))))
np.save("data/arbres.npy",np.array(O));O=np.array(O);print("arbres",len(O),np.percentile(O[:,3],[10,50,90]),np.percentile(O[:,4],[10,50,90]))
