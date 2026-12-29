# poses par troncon : SIFT, correspondance matricielle CPU, SfM. args: nom, puis liste "seq:r0-r1"
import sys,os,json,glob,time,urllib.request,concurrent.futures as cf,numpy as np,torch,pyproj,pycolmap,shutil
pycolmap.logging.minloglevel=2
torch.set_num_threads(4)
name=sys.argv[1];D=f"data/sfm/{name}";os.makedirs(D+"/img",exist_ok=True);NF=3000;OV=6
T=pyproj.Transformer.from_crs(4326,2154,always_xy=True);S=[]
for a in sys.argv[2:]:
    q,r=a.split(":");r0,r1=map(int,r.split("-"))
    for f in json.load(open(glob.glob(f"data/px/{q}*.json")[0])):
        k=f["p"]["geovisio:rank_in_collection"]
        if r0<=k<=r1:x,y=T.transform(*f["c"]);S.append((f"{q}_{k:05d}.jpg",f["sd"],x-845000,y-6318600,q))
S.sort()
def dl(t):
    p=f"{D}/img/{t[0]}"
    for k in range(4):
        if os.path.exists(p) and os.path.getsize(p)>5000:return
        try:open(p,"wb").write(urllib.request.urlopen(urllib.request.Request(t[1],headers={"User-Agent":"generic-client"}),timeout=40).read())
        except Exception as e:time.sleep(2+4*k)
t0=time.time()
with cf.ThreadPoolExecutor(4) as e:list(e.map(dl,S))
S=[s for s in S if os.path.exists(f"{D}/img/{s[0]}")];json.dump({s[0]:s[2:4] for s in S},open(D+"/gps.json","w"));print("photos",len(S),"%.0fs"%(time.time()-t0),flush=True)
db=D+"/db.db"
for x in glob.glob(D+"/db.db*"):os.remove(x)
ro=pycolmap.ImageReaderOptions();ro.camera_model="OPENCV";ro.camera_params=os.environ.get("CAM","780,780,1024,540,0,0,0,0")
eo=pycolmap.FeatureExtractionOptions();eo.sift.max_num_features=NF;eo.sift.first_octave=0;eo.max_image_size=1600;eo.num_threads=5
pycolmap.extract_features(db,D+"/img",camera_mode=pycolmap.CameraMode.SINGLE,reader_options=ro,extraction_options=eo);print("sift %.0fs"%(time.time()-t0),flush=True)
d=pycolmap.Database.open(db);I={im.name:im.image_id for im in d.read_all_images()}
def desc(i):
    x=d.read_descriptors(i);x=np.asarray(getattr(x,"data",x)).astype("f4");return torch.from_numpy(x/np.maximum(np.linalg.norm(x,axis=1,keepdims=True),1e-6))
De={s[0]:desc(I[s[0]]) for s in S};xy=np.array([s[2:4] for s in S]);Pa=[]
for i in range(len(S)):
    dd=np.hypot(*(xy-xy[i]).T)
    for j in range(i+1,len(S)):
        if (S[j][4]==S[i][4] and j-i<=OV) or (dd[j]<7 and (j-i)%2==0):Pa.append((i,j))
with open(D+"/pairs.txt","w") as f:
    for i,j in Pa:
        A,B=De[S[i][0]],De[S[j][0]];M=A@B.T;v,k=M.topk(2,1);b=M.argmax(0);ok=(b[k[:,0]]==torch.arange(len(A)))&(torch.arccos(v[:,0].clamp(-1,1))<.8*torch.arccos(v[:,1].clamp(-1,1)))
        a=torch.where(ok)[0];m=torch.stack([a,k[a,0]],1).numpy().astype("u4")
        if len(m)>=15:d.write_matches(I[S[i][0]],I[S[j][0]],m);f.write(f"{S[i][0]} {S[j][0]}\n")
d.close();print("paires",len(Pa),"%.0fs"%(time.time()-t0),flush=True)
pycolmap.verify_matches(db,D+"/pairs.txt");print("verif %.0fs"%(time.time()-t0),flush=True)
o=pycolmap.IncrementalPipelineOptions();o.num_threads=5;o.min_model_size=8;o.ba_global_frames_ratio=1.3;o.ba_global_points_ratio=1.3;o.extract_colors=False
R=pycolmap.incremental_mapping(db,D+"/img",D,options=o)
for i,r in R.items():print("modele",i,"images",r.num_reg_images(),"pts",r.num_points3D(),"err %.2f"%r.compute_mean_reprojection_error(),[np.round(c.params,3).tolist() for c in r.cameras.values()])
print("total %.0fs"%(time.time()-t0))
