import numpy as np,os
from laspy import CopcReader,Bounds
X,Y=845734,6319034;O=[]
for t,loc in(('0845_6319','lidar/LHD_FXX_0845_6319_PTS_C_LAMB93_IGN69.copc.laz'),('0845_6320','lidar/LHD_FXX_0845_6320_PTS_C_LAMB93_IGN69.copc.laz')):
    r=CopcReader.open(loc);h=r.header;a=np.maximum([X-472,Y-462],h.mins[:2]);b=np.minimum([X+412,Y+522],h.maxs[:2]);p=r.query(Bounds(mins=a,maxs=b));q=np.c_[np.asarray(p.x)-X,np.asarray(p.y)-Y,np.asarray(p.z),np.asarray(p.classification)].astype('f4');np.save(f'ligne/data/_l_{t}.npy',q);O.append(q);print(t,len(q),q.min(0),q.max(0),flush=True)
a=np.concatenate(O);np.save('ligne/data/lhd.npy',a);print('TOTAL',a.shape)
