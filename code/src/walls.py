# murs visibles + photos Panoramax candidates. Sortie data/walls.pkl
import pickle,json,glob,numpy as np,pyproj
from shapely import STRtree,points,linestrings,intersects,contains_xy
from shapely.geometry import Polygon
from scipy import ndimage as nd
from scipy.spatial import cKDTree
B=pickle.load(open("data/bat.pkl","rb"));Pl=[b["P"] for b in B];tree=STRtree(Pl);tin=STRtree([p.buffer(-.4) for p in Pl])
D=np.load("data/mns_bati.npy");m=np.isnan(D);D=D[tuple(nd.distance_transform_edt(m,return_distances=False,return_indices=True))]
T=pyproj.Transformer.from_crs(4326,2154,always_xy=True);S=[]
for p in glob.glob("data/px/*.json"):
    F=json.load(open(p));x,y=T.transform([f["c"][0] for f in F],[f["c"][1] for f in F])
    for f,a,b in zip(F,np.array(x)-845000,np.array(y)-6318600):
        if abs(a)<365 and abs(b)<365:S.append((p[8:16],f["p"]["geovisio:rank_in_collection"],a,b,f["p"].get("view:azimuth") or 0,f["sd"]))
S.sort();PX=np.array([(s[2],s[3],s[4]) for s in S]);kt=cKDTree(PX[:,:2]);W=[]
for ib,b in enumerate(B):
    k0=0
    for r,sol in zip(b["ring"],b["sol"]):
        n=len(r)
        for i in range(n):
            j=(i+1)%n;a,c=r[i],r[j];L=np.hypot(*(c-a));za,zc=b["zb"][k0+i],b["zb"][k0+j]
            if L<.3:continue
            u=(c-a)/L;N=np.array([u[1],-u[0]]);q=(a+c)/2+N*.6
            if contains_xy(b["P"],*q):N=-N;q=(a+c)/2+N*.6
            z0=min(sol[i],sol[j]);base=z0
            for t in tree.query(points(q),predicate="within"):
                if t!=ib:
                    g=nd.map_coordinates(D,[[(q[1]+N[1]*.8+420)/.5-.5],[(q[0]+N[0]*.8+430)/.5-.5]],order=0)[0];base=max(base,g)
            top=(za+zc)/2
            W.append(dict(b=ib,k=(k0+i,k0+j),a=a,c=c,L=L,N=N,z0=z0,base=base,za=za,zc=zc,vis=top-base>.6,ph=[]))
        k0+=n
V=[w for w in W if w["vis"]]
for w in V:
    q=(w["a"]+w["c"])/2+w["N"]*.5;I=np.array(kt.query_ball_point(q,28))
    if len(I)==0:continue
    d=PX[I,:2]-q;dist=np.hypot(*d.T);co=d@w["N"]/np.maximum(dist,.1);az=np.radians(PX[I,2]);vx=-d/np.maximum(dist,.1)[:,None];front=vx[:,0]*np.sin(az)+vx[:,1]*np.cos(az)
    g=(co>.25)&(front>.55);I,dist,co=I[g],dist[g],co[g]
    if len(I)==0:continue
    o=np.argsort(dist/co)[:14];I=I[o]
    seg=linestrings(np.stack([np.repeat(q[None],len(I),0),PX[I,:2]],1));bad=np.zeros(len(I),bool)
    h=tin.query(seg,predicate="intersects");bad[h[0]]=True;w["ph"]=I[~bad].tolist()
A=lambda L:sum(w["L"]*((w["za"]+w["zc"])/2-w["base"]) for w in L)
C=[w for w in V if w["ph"]]
print("murs",len(W),"visibles",len(V),"m2 %.0f"%A(V),"| vus par photo",len(C),"m2 %.0f"%A(C),"photos utiles",len({i for w in C for i in w["ph"][:5]}))
pickle.dump((W,S),open("data/walls.pkl","wb"))
import matplotlib;matplotlib.use("Agg");import matplotlib.pyplot as plt
plt.figure(figsize=(12,12))
for w in V:plt.plot([w["a"][0],w["c"][0]],[w["a"][1],w["c"][1]],color="#e33" if w["ph"] else "#bbb",lw=1)
plt.plot(PX[:,0],PX[:,1],",b");plt.axis("equal");plt.savefig("walls.png",dpi=75)
