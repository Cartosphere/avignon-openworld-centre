import json,glob,sys,os,urllib.request,concurrent.futures as cf,numpy as np,pyproj,time
import pycolmap
name,seq,x0,y0,x1,y1=sys.argv[1],sys.argv[2],*map(float,sys.argv[3:7])
T=pyproj.Transformer.from_crs(4326,2154,always_xy=True)
F=json.load(open(glob.glob(f"data/px/{seq}*.json")[0]))
S=[]
for f in F:
    x,y=T.transform(*f["c"]);x-=845000;y-=6318600
    if x0<x<x1 and y0<y<y1:S.append((f,x,y))
D=f"data/sfm/{name}";os.makedirs(D+"/img",exist_ok=True)
def dl(t):
    f=t[0];p=f"{D}/img/{f['p']['geovisio:rank_in_collection']:05d}.jpg"
    if not os.path.exists(p):open(p,"wb").write(urllib.request.urlopen(urllib.request.Request(f["sd"],headers={"User-Agent":"generic-client"}),timeout=40).read())
    return os.path.basename(p)
with cf.ThreadPoolExecutor(4) as e:N=list(e.map(dl,S))
G={n:(t[1],t[2]) for n,t in zip(N,S)};json.dump(G,open(D+"/gps.json","w"));print("photos",len(N),flush=True)
t=time.time();db=D+"/db.db"
if os.path.exists(db):os.remove(db)
ro=pycolmap.ImageReaderOptions();ro.camera_model="OPENCV";ro.camera_params="780,780,1024,540,0,0,0,0"
eo=pycolmap.FeatureExtractionOptions();eo.sift.max_num_features=5000;eo.num_threads=6
pycolmap.extract_features(db,D+"/img",camera_mode=pycolmap.CameraMode.SINGLE,reader_options=ro,extraction_options=eo)
print("sift",time.time()-t,flush=True)
po=pycolmap.SequentialPairingOptions();po.overlap=8;po.quadratic_overlap=False
mo=pycolmap.FeatureMatchingOptions();mo.num_threads=6
pycolmap.match_sequential(db,matching_options=mo,pairing_options=po)
print("match",time.time()-t,flush=True)
o=pycolmap.IncrementalPipelineOptions();o.num_threads=6
R=pycolmap.incremental_mapping(db,D+"/img",D,options=o)
for i,r in R.items():
    print(i,r.summary());
    im=[m for m in r.images.values() if m.has_pose];src=np.array([m.projection_center() for m in im]);dst=np.array([[*G[m.name],0] for m in im]);
    print([ (c.model,np.round(c.params,3)) for c in r.cameras.values()])
print("total",time.time()-t)
