# Volumes : emprises BD TOPO + toits LiDAR HD (2.5D simplifie). Sortie data/bat.pkl
import json,numpy as np,pickle,sys
from shapely.geometry import shape,Polygon,Point
from shapely import contains_xy
from scipy import ndimage as nd
from scipy.spatial import cKDTree
import mapbox_earcut as ec
X0,Y0=-472,-462
mnt=np.load("data/mnt.npy");dsm=np.load("data/mns_bati.npy")
def zsol(x,y):return nd.map_coordinates(mnt,[np.asarray(y)-Y0-.5,np.asarray(x)-X0-.5],order=1,mode="nearest")
# MNS median 0,5 m rempli
m=np.isnan(dsm);i=nd.distance_transform_edt(m,return_distances=False,return_indices=True);D=dsm[tuple(i)];D=nd.median_filter(D,3)
def ztoit(x,y):return nd.map_coordinates(D,[(np.asarray(y)-Y0)/.5-.5,(np.asarray(x)-X0)/.5-.5],order=1,mode="nearest")
import triangle as tr
from matplotlib.tri import Triangulation
B=[]
for f in json.load(open("data/batiment.json")):
    g=shape(f["geometry"]);p=f["properties"]
    for q in getattr(g,"geoms",[g]):
        P=Polygon([(c[0]-846518,c[1]-6318250) for c in q.exterior.coords],[[(c[0]-846518,c[1]-6318250) for c in r.coords] for r in q.interiors]).buffer(0)
        if P.is_empty or P.geom_type!="Polygon" or P.area<6:continue
        c=P.centroid
        if abs(c.x)>394 or abs(c.y)>394:continue
        P=P.simplify(.15);B.append(dict(id=p["cleabs"],P=P,nature=p["nature"],usage=p["usage_1"],h=p["hauteur"] or 6,et=p["nombre_d_etages"]))
print(len(B))
def toit(P,tol,nmax):
    x0,y0,x1,y1=P.bounds;gx,gy=np.meshgrid(np.arange(x0+.25,x1,.5),np.arange(y0+.25,y1,.5));gx,gy=gx.ravel(),gy.ravel()
    In=P.buffer(-.45);k=contains_xy(In,gx,gy) if not In.is_empty else np.zeros(len(gx),bool);gx,gy=gx[k],gy[k]
    ring=[np.array(r.coords)[:-1] for r in [P.exterior,*P.interiors]];bd=np.concatenate(ring);n=P.buffer(-.7)
    q=[(n.boundary.interpolate(n.boundary.project(Point(p))) if not n.is_empty else Point(p)) for p in bd]
    zb=ztoit([p.x for p in q],[p.y for p in q])
    seg=[];o=0
    for r in ring:
        l=len(r);seg+=[(o+i,o+(i+1)%l) for i in range(l)];o+=l
    A=dict(vertices=bd,segments=np.array(seg))
    if len(ring)>1:A["holes"]=np.array([Polygon(r).representative_point().coords[0] for r in ring[1:]])
    gz=ztoit(gx,gy) if len(gx) else gx
    pts=np.c_[bd,zb];t=tr.triangulate(A,"p")
    for it in range(10):
        V=t["vertices"][:,:2]
        if len(V)>len(pts):  # sommets ajoutes (croisements)
            pts=np.r_[pts,np.c_[V[len(pts):],ztoit(V[len(pts):,0],V[len(pts):,1])]]
        if len(gx)<4 or len(pts)>nmax:break
        S=t["triangles"];s=Triangulation(V[:,0],V[:,1],S).get_trifinder()(gx,gy);ok=s>=0
        a,b,c=(pts[S[s,i]] for i in range(3));d=(b[:,0]-a[:,0])*(c[:,1]-a[:,1])-(c[:,0]-a[:,0])*(b[:,1]-a[:,1]);d=np.where(np.abs(d)<1e-9,1,d)
        u=((gx-a[:,0])*(c[:,1]-a[:,1])-(c[:,0]-a[:,0])*(gy-a[:,1]))/d;v=((b[:,0]-a[:,0])*(gy-a[:,1])-(gx-a[:,0])*(b[:,1]-a[:,1]))/d
        e=np.where(ok,np.abs(a[:,2]+u*(b[:,2]-a[:,2])+v*(c[:,2]-a[:,2])-gz),0);f=e>tol
        if not f.any():break
        j=np.where(f)[0];j=j[np.lexsort((-e[j],s[j]))];j=j[np.r_[True,np.diff(s[j])>0]];j=j[np.argsort(-e[j])][:max(4,nmax//4)]
        pts=np.r_[pts,np.c_[gx[j],gy[j],gz[j]]];A["vertices"]=pts[:,:2];k=np.ones(len(gx),bool);k[j]=False;gx,gy,gz=gx[k],gy[k],gz[k]
        t=tr.triangulate(A,"p")
    return pts,t["triangles"],ring,zb
nt=0
for b in B:
    P=b["P"];big=b["nature"] in("Château","Eglise","Chapelle","Monument") or P.area>1800
    pts,t,ring,zb=toit(P,.45 if big else .6,int((90 if big else 26)+P.area/(9 if big else 16)))
    b.update(toit_p=pts,toit_t=t,ring=ring,zb=zb,sol=[zsol(r[:,0],r[:,1]) for r in ring]);nt+=len(t)+2*sum(map(len,ring))
print("triangles",nt);pickle.dump(B,open("data/bat.pkl","wb"))
