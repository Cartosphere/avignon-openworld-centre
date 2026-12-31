"""Île de la Barthelasse hors des carrés détaillés : version simplifiée mais praticable à pied.
Contour : BD TOPO (surfaces en eau). Routes, chemins, parkings : OpenStreetMap. Relief : MNT IGN à 5 m. Haies, vergers, bois : BD TOPO ; essences et rangs supposés."""
import json,shapely,numpy as np
from shapely.geometry import LineString,Polygon,box,Point
from shapely.ops import unary_union
from shapely import contains_xy as _cx
def contains_xy(g,x,y):shapely.prepare(g);return _cx(g,x,y)
from pyproj import Transformer
TR=Transformer.from_crs(4326,2154,always_xy=True)
LG=dict(secondary=6.4,tertiary=5.4,unclassified=4.2,residential=4.4,living_street=3.8,service=3.2,cycleway=2.6,track=2.6,path=1.3,footway=1.5,bridleway=1.6,pedestrian=3.)
MOU={'unpaved','gravel','fine_gravel','compacted','ground','dirt','earth','grass','pebblestone','sand'}
def terre(E,cad):
    """la terre ferme de l'île, le morceau qui contient les champs du centre"""
    g=cad.difference(unary_union([p for p in E if p.area>20000]).buffer(.2));return next(p for p in g.geoms if p.contains(Point(1000,1800)))
def rive(E,cad):
    """tête du pont du Royaume à Villeneuve : la bande de rive droite entre le pont et le carré de la tour"""
    g=box(-1215,212,-1130,424).difference(unary_union([p for p in E if p.area>20000]).buffer(.2));return max(getattr(g,'geoms',[g]),key=lambda p:p.area)
TABLIER=LineString([(-1110,239.7),(-1165,267.6)]).buffer(11) # aucun arbre sous le tablier
def routes(ile,sol):
    """{classe: polygone} : 1 enrobé, 2 chemin de terre, 3 sentier ; et longueurs"""
    O=json.load(open('ile/data/osm_ile.json',encoding='utf8'));O=O.get('elements',O) if isinstance(O,dict) else O;K={1:[],2:[],3:[]};L={}
    for e in O:
        t=e.get('tags',{});h=t.get('highway','').replace('_link','');g=[p for p in e.get('geometry',[]) or [] if p]
        if e['type']!='way' or len(g)<2:continue
        x,y=TR.transform([p['lon'] for p in g],[p['lat'] for p in g]);c=np.c_[np.array(x)-845000,np.array(y)-6318600]
        if t.get('amenity')=='parking' and len(c)>3:
            p=Polygon(c).buffer(0);p.intersects(ile) and p.area>40 and K[2 if t.get('surface') in MOU else 1].append(p);continue
        if h not in LG or t.get('bridge') not in(None,'no') or t.get('tunnel') not in(None,'no') or t.get('area')=='yes':continue
        l=LineString(c)
        if not l.intersects(ile):continue
        k=3 if h in('path','footway','bridleway') else 2 if h=='track' and t.get('surface') not in('asphalt','paved','concrete') or t.get('surface') in MOU else 1
        try:w=float(t['width'])
        except(KeyError,ValueError):w=LG[h]
        K[k].append(l.buffer(max(1.,min(w,8))/2,cap_style=1 if k>1 else 2,quad_segs=2));L[k]=L.get(k,0)+l.intersection(ile).length
    z=ile.buffer(-1.2).difference(sol.buffer(.6));R={};pris=Polygon()
    for k in(1,2,3):
        g=unary_union(K[k]).buffer(.4,join_style=1,quad_segs=2).buffer(-.4,join_style=1,quad_segs=2).intersection(z).difference(pris.buffer(.05)).simplify(.12);R[k]=unary_union([p for p in getattr(g,'geoms',[g]) if p.geom_type=='Polygon' and p.area>4]);pris=pris.union(R[k])
    return R,L
def contraintes(R,pas=12.):
    """sommets et segments des bords de route"""
    L=[r.segmentize(pas) for g in R.values() for p in getattr(g,'geoms',[g]) for r in[p.exterior,*p.interiors]]
    N=shapely.union_all(L,grid_size=.1);V=[];S=[];n=0 # nœuds communs sur une grille de 10 cm : aucun croisement après arrondi
    for l in getattr(N,'geoms',[N]):
        c=np.round(np.asarray(l.coords)[:,:2],1);V.append(c);S+=[(n+i,n+i+1) for i in range(len(c)-1)];n+=len(c)
    return np.concatenate(V),S
def points(ile,zp,R,bord):
    """semis de sol : 20 m sur le plat, 8 m sur les digues et les talus"""
    x0,y0,x1,y1=ile.bounds;x,y=np.meshgrid(np.arange(x0,x1,8.),np.arange(y0,y1,8.));z=zp(x.ravel(),y.ravel()).reshape(x.shape);p=np.pad(z,2,'edge');c=np.maximum(abs(p[2:-2,:-4]+p[2:-2,4:]-2*z),abs(p[:-4,2:-2]+p[4:,2:-2]-2*z))
    i,j=np.indices(x.shape);k=(c>.8)|((i%3==0)&(j%3==0));q=np.c_[x[k],y[k]];rt=unary_union(list(R.values())).buffer(1.6);q=q[contains_xy(ile.buffer(-3).difference(bord.buffer(4)),q[:,0],q[:,1])];return q[~contains_xy(rt,q[:,0],q[:,1])]
def verger(g,rg):
    """rangs parallèles au grand côté"""
    r=np.asarray(g.minimum_rotated_rectangle.exterior.coords)[:4];a,b=r[1]-r[0],r[2]-r[1]
    if np.hypot(*a)<np.hypot(*b):a,b=b,a
    u=a/np.hypot(*a);v=np.array([-u[1],u[0]]);c=r.mean(0);s,t=np.meshgrid(np.arange(-np.hypot(*a)/2,np.hypot(*a)/2,6.4),np.arange(-np.hypot(*b)/2,np.hypot(*b)/2,8.6));q=c+s.ravel()[:,None]*u+t.ravel()[:,None]*v+rg.normal(0,.12,(s.size,2));return q[contains_xy(g.buffer(-1),q[:,0],q[:,1])]
