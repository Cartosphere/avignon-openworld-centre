import numpy as np,rasterio,json,os
from shapely.geometry import shape;from shapely import contains_xy,prepare;from shapely.ops import unary_union
X,Y=845734,6319034;L=[]
bat=unary_union([shape(f['geometry']).buffer(.3) for f in json.load(open('ligne/data/batiment.json')) if shape(f['geometry']).bounds[2]>845995]);prepare(bat)
for t in('0846_6319','0846_6320'):
    M=[]
    for k in('MNT','MNS'):
        with rasterio.open(f'lidar/{k}/LHD_FXX_{t}_{k}_O_0M50_LAMB93_IGN69.tif') as r:
            w=rasterio.windows.from_bounds(846000,max(Y-462,r.bounds.bottom),846146,min(Y+522,r.bounds.top),r.transform);a=r.read(1,window=w);tr=r.window_transform(w);M.append(a);print(t,k,a.shape,r.nodata,np.nanmin(a),np.nanmax(a))
    h=min(m.shape[0] for m in M);g,s=M[0][:h],M[1][:h];i,j=np.mgrid[:h,:g.shape[1]];x=tr.c+(j+.5)*.5;y=tr.f-(i+.5)*.5;ok=(g>-50)&(g<200)
    b=contains_xy(bat,x,y)
    L.append(np.c_[x[ok]-X,y[ok]-Y,g[ok],np.full(ok.sum(),2)]);d=ok&(s>-50)&(s-g>.6)
    for n in range(2 ):L.append(np.c_[x[d]-X+.12*n,y[d]-Y+.12*n,s[d],np.where(b[d],6,5)])
    e=ok&(g<14.9);print('eau ?',e.sum())
q=np.concatenate(L).astype('f4');a=np.concatenate([np.load(f'ligne/data/_l_{t}.npy') for t in('0845_6319','0845_6320')]+[q]);np.save('ligne/data/lhd.npy',a);print(len(q),a.shape,a.min(0),a.max(0),dict(zip(*[v.tolist() for v in np.unique(q[:,3],return_counts=True)])),'bati >1000:',sum(shape(f['geometry']).centroid.x>846000 for f in json.load(open('ligne/data/batiment.json'))))
