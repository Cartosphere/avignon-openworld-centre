"""Rues encaissées : le MNT interpolé sous les murs déborde en talus contre les façades. On borne la pente transversale."""
import pickle,os,shutil,json,numpy as np,shapely
from pyproj import Transformer
from shapely.geometry import LineString,box
from shapely.ops import unary_union
from shapely import STRtree,points,linestrings
if not os.path.exists('data/terrain_brut.pkl'):shutil.copy('data/terrain.pkl','data/terrain_brut.pkl')
T=pickle.load(open('data/terrain_brut.pkl','rb'));B=pickle.load(open('data/bat.pkl','rb'));E=json.load(open('data/osm_rue.json'));TR=Transformer.from_crs(4326,2154,always_xy=True)
U=unary_union([b['P'].buffer(-.15) for b in B]);shapely.prepare(U);C=[]
for e in E:
    h=e['tags'].get('highway')
    if e['type']!='way' or h not in('pedestrian','living_street','residential','tertiary','unclassified','service','footway') or e['tags'].get('bridge') or e['tags'].get('tunnel') or e['tags'].get('area')=='yes':continue
    g=np.array([[p['lon'],p['lat']] for p in e.get('geometry',[]) if p])
    if len(g)<2:continue
    x,y=TR.transform(g[:,0],g[:,1]);l=LineString(np.c_[x-845734,y-6318250]);s=np.arange(.5,l.length,1.);q=shapely.get_coordinates(shapely.line_interpolate_point(l,s))
    if len(q):C.append(q)
C=np.concatenate(C);C=C[(np.abs(C)<391).all(1)];d=shapely.distance(U,points(C));C=C[(d>.6)&(d<7)]
v=T['v'].astype(float).copy()
import matplotlib.tri as mt
it=__import__('tin').Tin(v,T['f']);zc=np.asarray(it(C[:,0],C[:,1]).filled(np.nan));C,zc=C[np.isfinite(zc)],zc[np.isfinite(zc)]
from scipy.spatial import cKDTree
kc=cKDTree(C);nb=kc.query_ball_point(C,3.);zc=np.array([np.median(zc[i]) for i in nb]);zc=np.array([zc[i].mean() for i in nb]);D,I=kc.query(v[:,:2],k=6,distance_upper_bound=13.)
S=np.zeros(len(v));Wt=np.zeros(len(v))
for k in range(6):
    m=np.where(np.isfinite(D[:,k]))[0];c=C[I[m,k]];ok=~shapely.intersects(U,linestrings(np.stack([c,v[m,:2]],1)));m=m[ok];w=1/(D[m,k]+.3)**2;S[m]+=w*zc[I[m,k]];Wt[m]+=w
m=Wt>0;ref=S[m]/Wt[m];dm=D[m,0];dz=v[m,2]-ref;tol=.03+.008*dm;f=np.clip((13.-dm)/3,0,1);n=np.clip(dz,-tol,tol);v[m,2]=ref+n*f+dz*(1-f)
# sommets sous les bâtiments, au ras d'une façade : même niveau que la rue corrigée
ins=shapely.contains(U,points(v[:,:2]));fx=np.where(Wt>0)[0];d_,i_=cKDTree(v[fx,:2]).query(v[ins,:2],distance_upper_bound=6.);o_=np.isfinite(d_);j_=np.where(ins)[0][o_];zr=v[fx[i_[o_]],2];v[j_,2]=zr
ch=np.abs(v[:,2]-T['v'][:,2]);print('sommets corrigés',(ch>.1).sum(),'max %.2f m'%ch.max(),'p95 %.2f'%np.percentile(ch[ch>.1],95));T['v']=v.astype(T['v'].dtype);pickle.dump(T,open('data/terrain_plat.pkl','wb'))
