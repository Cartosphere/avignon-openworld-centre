"""Bosses de sol collées aux façades : le terrain interpolé sous les bâtiments, ou une petite plateforme relevée par le LiDAR puis lissée, déborde en butte sur un trottoir plat.
Chaque butte entourée d'un anneau de sol plan est ramenée à ce plan. Un monticule isolé n'est aplani qu'à moins de 12 m d'un bâtiment et hors des pelouses ; ronds-points, massifs, digues et talus restent.
usage : bosses.py <secteur> [écrire]   -> v/bo/c_<secteur>.npz (avant/après) ; avec « écrire », terrain.pkl et terrain_avant_passages.pkl sont corrigés
À relancer après terrain.py, aplanit.py et sol_passages.py ; bosses_dalles.py reporte l'écart dans les dalles déjà construites."""
import sys,os,json,pickle,numpy as np,shapely
from scipy import ndimage as nd
from scipy.spatial import cKDTree
from shapely.ops import unary_union
from PIL import Image;Image.MAX_IMAGE_PIXELS=None
k=sys.argv[1];rac='' if k=='centre' else k+'/';d=rac+'data/';sys.path.insert(0,rac+'src')
from tin import Tin
S=dict(centre=(0,0),gare=(-50,-742),est=(734,-350),ouest=(-742,-50),sudest=(734,-1134),lyon=(1518,-350),sudouest=(-834,-834),ile=(42,742),villeneuve=(-742,734),ligne=(734,434));ox,oy=S[k]
T=pickle.load(open(d+'terrain.pkl','rb'));V0=np.array(T['v'],float);f=np.asarray(T['f']);v=V0.copy();H=350 if k=='centre' else 392;n=2*H;g=np.arange(-H+.5,H);gx,gy=np.meshgrid(g,g)
B=pickle.load(open(d+'bat.pkl','rb'));U=unary_union([b['P'].buffer(0) for b in B]);shapely.prepare(U);I=shapely.contains_xy(U,gx,gy);near=nd.distance_transform_edt(I,return_distances=False,return_indices=True);DB=nd.distance_transform_edt(~I);VI=shapely.contains_xy(U,v[:,0],v[:,1])
J=json.load(open('site/data/auto.json',encoding='utf8'));L=[np.cumsum(np.array(r[5:]).reshape(-1,2),0)/10-[ox,oy] for r in[*J['rues'],*J.get('pietonnes',[])]];L=shapely.STRtree([shapely.LineString(q) for q in L if len(q)>1])
a=np.asarray(np.load(d+'lhd.npy',mmap_mode='r')[:,:4]);a=a[(a[:,3]==2)&(np.abs(a[:,0])<H)&(np.abs(a[:,1])<H)];LI=np.bincount((a[:,1]+H).astype(int).clip(0,n-1)*n+(a[:,0]+H).astype(int).clip(0,n-1),minlength=n*n).reshape(n,n)>0;del a
# eau : on n'y touche pas ; ruptures franches (marches, murets) : pas davantage
W=unary_union([shapely.Polygon(np.asarray(r)[:,:2]).buffer(0) for r in T['eau'] if len(r)>3]) if len(T['eau']) else shapely.Polygon();EAU=shapely.contains_xy(W.buffer(6),gx,gy) if not W.is_empty else np.zeros_like(I)
e3=np.ptp(v[f][:,:,2],1);ar=np.abs(np.cross(v[f[:,1],:2]-v[f[:,0],:2],v[f[:,2],:2]-v[f[:,0],:2]))/2;raide=(ar<.02)&(e3>.12);RU=np.zeros((n,n),bool);c=v[f[raide]].mean(1);RU[(c[:,1]+H).astype(int).clip(0,n-1),(c[:,0]+H).astype(int).clip(0,n-1)]=True;RU=nd.binary_dilation(RU,iterations=2)
O=np.asarray(Image.open(d+'ortho.png').convert('RGB')).astype(int);OX,OY=(-472,522) if k!='centre' else (-430,480)
def jardin(x,y,a):
    """pelouse ou massif sur la photo aérienne"""
    px,py,r=int((x-OX)/.2),int((OY-y)/.2),max(5,int(np.sqrt(a/np.pi)/.2));p=O[py-r:py+r,px-r:px+r].reshape(-1,3);return np.median(2*p[:,1]-p[:,0]-p[:,2])>6
yy,xx=np.mgrid[-7:8,-7:8];F7=np.hypot(xx,yy)<=7;C=[];z0=Tin(v,f)(gx,gy).filled(np.nan);GI,GJ=np.mgrid[:n,:n];arb=cKDTree(v[:,:2])
for passe in range(3):
    z=Tin(v,f)(gx,gy).filled(np.nan) if passe else z0;bad=I|np.isnan(z);e=nd.minimum_filter(np.where(bad,1e4,z),footprint=F7);e[e>9e3]=np.nan;o=nd.maximum_filter(np.where(np.isnan(e)|bad,-1e4,e),footprint=F7);h=np.where(bad|EAU,0,z-o)
    M=h>.15;l,nl=nd.label(M,np.ones((3,3)));fait=0
    P0=[]
    for i,s in enumerate(nd.find_objects(l)):
        if max(s[0].stop-s[0].start,s[1].stop-s[1].start)<=18:P0.append((i+1,s[0].start,s[0].stop,s[1].start,s[1].stop));continue
        if LI[s][l[s]==i+1].mean()>.5:continue # long relief vu par le LiDAR : bordure, digue, rampe
        for y in range(s[0].start,s[0].stop,10):
            for x in range(s[1].start,s[1].stop,10):P0.append((i+1,y,min(y+10,s[0].stop),x,min(x+10,s[1].stop)))
    for i,y0,y1,x0,x1 in P0:
        w=(slice(max(0,y0-8),min(n,y1+8)),slice(max(0,x0-8),min(n,x1+8)));q=(l[w]==i)&(GI[w]>=y0)&(GI[w]<y1)&(GJ[w]>=x0)&(GJ[w]<x1);na=int(q.sum())
        if na<2 or h[w][q].max()<.28 or DB[w][q].min()>12 or (RU[w]&q).any():continue
        if min(y0,x0)<5 or max(y1,x1)>n-5:continue
        reste=nd.binary_dilation(q,iterations=2)&~q&~bad[w]&(l[w]==i)
        if reste.any() and h[w][reste].mean()>.3:continue # morceau d'un relief plus long : tout ou rien
        D=nd.distance_transform_edt(~q);r=(D>1.9)&(D<6.5)&~bad[w]&~M[w]
        if r.sum()<20:continue
        X,Y,Z=gx[w][r],gy[w][r],z[w][r];cx,cy=float(gx[w][q].mean()),float(gy[w][q].mean());P=np.c_[X-cx,Y-cy,np.ones(len(X))];p_=np.ones(len(X))
        for _ in range(8):co=np.linalg.lstsq(P*p_[:,None],Z*p_,rcond=None)[0];p_=1/(1+(np.abs(Z-P@co)/.1)**2)
        re=np.abs(Z-P@co);pl=lambda x,y:co[0]*(x-cx)+co[1]*(y-cy)+co[2];dz=z[w]-pl(gx[w],gy[w]);pic=float(dz[q].max());an=len(set(((np.arctan2(Y-cy,X-cx)+np.pi)/(2*np.pi)*12).astype(int)%12))
        if not .35<=pic<=3.2 or np.percentile(re,80)>.16 or np.hypot(*co[:2])>.12 or an<4:continue
        dr=float(L.geometries[L.nearest(shapely.Point(cx,cy))].distance(shapely.Point(cx,cy)))
        if dr>25:continue
        sup=float(LI[w][q].mean())
        fac=(DB[w][q]<2.9).mean()>=.5 and DB[w][q].min()<=1.5 and pic<=2.5 and(sup<=.6 or na<=30) # contre une façade ; les plus étendues vues par le LiDAR sont de vraies terrasses
        iso=an>=7 and na<=180 and max(y1-y0,x1-x0)<=18 and(pic>1 or not jardin(cx,cy,na)) # monticule isolé dans une cour ou une ruelle plate
        if not(fac or iso):continue
        # sommets : dehors à moins de 1,5 m de la butte ; dessous, ceux dont la sortie la plus proche est la butte
        qd=nd.binary_dilation(q,iterations=2);R=np.hypot(y1-y0,x1-x0)/2+9;j=np.array(arb.query_ball_point((cx,cy),R))
        if not len(j):continue
        vj=v[j];iy,ix=(vj[:,1]+H).astype(int).clip(0,n-1),(vj[:,0]+H).astype(int).clip(0,n-1);zone=np.zeros((n,n),bool);zone[w]=qd;ny,nx=near[0][iy,ix],near[1][iy,ix]
        dq=cKDTree(np.c_[gx[w][q],gy[w][q]]).query(vj[:,:2])[0];din=VI[j];ok=np.where(din,zone[ny,nx]&(dq<6),dq<2.);av=vj[:,2];zp=pl(vj[:,0],vj[:,1]);ok&=(av-zp<pic+.1)|((din|(dq<1.3))&(av-zp<pic+.8));nv=np.where(ok,np.minimum(av,zp+.03),av)
        if (av-nv).max()<.05:continue
        v[j,2]=nv;fait+=1;C.append(dict(s=k,x=round(cx,1),y=round(cy,1),pic=round(pic,2),a=na,rue=round(dr,1),lidar=round(sup,2),passe=passe,pl=[float(t) for t in co]))
    print(k,'passe',passe,'buttes aplanies',fait)
    if not fait:break
z1=Tin(v,f)(gx,gy).filled(np.nan);b=np.abs(z1-z0)>.1;print(k,len(C),'corrections, sol modifié dehors',int((b&~I).sum()),'m2, max %.2f'%np.nanmax(np.where(I,0,z0-z1)),'sommets',int((np.abs(v[:,2]-V0[:,2])>.02).sum()),'petites <0.3 dans la rue (<4 m axe)',sum(c['rue']<4 for c in C))
np.savez_compressed(f'v/bo/c_{k}.npz',v0=V0,v1=v,f=f,z0=z0.astype('f4'),z1=z1.astype('f4'),I=I);json.dump(C,open(f'v/bo/c_{k}.json','w'))
if 'écrire' in sys.argv:
    dv=V0[:,2]-v[:,2]
    for nom in('terrain','terrain_avant_passages'):
        p=d+nom+'.pkl'
        if not os.path.exists(p):continue
        Q=pickle.load(open(p,'rb'));q=np.array(Q['v'])
        if nom=='terrain':q[:,2]=v[:,2]
        else:
            t,i=cKDTree(V0).query(q.astype(float));k_=t<.02;q[k_,2]-=dv[i[k_]] # mêmes sommets, hors des tranchées
        Q['v']=q
        if np.shape(Q.get('z'))==(2*H+1,2*H+1):
            G=np.arange(-H,H+1.);XX,YY=np.meshgrid(G,G);dd=nd.map_coordinates(np.nan_to_num(z1-z0),[YY+H-.5,XX+H-.5],order=1,mode='nearest');Q['z']=Q['z']+dd
        pickle.dump(Q,open(p,'wb'))
    print(k,'écrit')
