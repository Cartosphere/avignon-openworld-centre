"""Extrait LiDAR HD (IGN) autour du pont ferroviaire classique sur le Rhône -> Z:/Avignon_travail/ponts_rail/rail.npy (repère centre)"""
import json,time,numpy as np,urllib.request
from laspy import CopcReader,Bounds
from shapely.geometry import shape
from shapely.affinity import translate
B="https://data.geopf.fr/telechargement/download/LiDARHD-NUALID/NUALHD_1-0__LAZ_LAMB93_OP_2025-03-14/LHD_FXX_%s_PTS_LAMB93_IGN69.copc.laz"
g=[translate(shape(q['geometry']),-845000,-6318600) for q in json.load(open('loin/construction_lineaire.json')) if q['properties']['nature']=='Pont'];g=min(g,key=lambda l:abs(l.centroid.x+1976)+abs(l.centroid.y+1296));l=max(getattr(g,'geoms',[g]),key=lambda q:q.length)
c=np.array([p[:2] for p in l.coords]);print('axe',c.round(1).tolist(),[round(p[2],1) for p in l.coords]);d=c[-1]-c[0];L=np.hypot(*d);u=d/L;n=np.array([-u[1],u[0]]);O=[];brut=0
for t in('0842_6318','0843_6318'):
    for e in range(4):
        try:
            r=CopcReader.open(B%t,http_num_threads=2);h=r.header
            # la bande est lue par carrés de 60 m le long de l'axe
            for s in np.arange(-60,L+60,60.):
                p0=c[0]+u*s;p1=c[0]+u*(s+60);q=np.array([p0+n*35,p0-n*35,p1+n*35,p1-n*35])+[845000,6318600];a=np.maximum(q.min(0),h.mins[:2]);b=np.minimum(q.max(0),h.maxs[:2])
                if (a>=b).any():continue
                p=r.query(Bounds(mins=a,maxs=b));x=np.c_[np.asarray(p.x)-845000,np.asarray(p.y)-6318600,np.asarray(p.z),np.asarray(p.classification)];S=(x[:,:2]-c[0])@u;T=(x[:,:2]-c[0])@n;k=(S>=s)&(S<s+60)&(abs(T)<35);O.append(np.c_[x,S,T][k].astype('f4'))
            print(t,sum(map(len,O)),flush=True);break
        except Exception as x:print(t,str(x)[:120],flush=True);time.sleep(8*(e+1))
    time.sleep(2)
a=np.concatenate(O);np.save('Z:/Avignon_travail/ponts_rail/rail.npy',a);print(a.shape,a.min(0).round(1),a.max(0).round(1),dict(zip(*[v.tolist() for v in np.unique(a[:,3],return_counts=True)])))
