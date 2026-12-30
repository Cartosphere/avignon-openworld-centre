"""Passants du secteur est : cases praticables -> site/_est.json (étape 1) ; hauteurs mesurées dans la visite -> trajets ajoutés à vie.json / vie.bin (étape 2)."""
import sys,json,pickle,numpy as np,cv2,shapely,os,shutil
from pyproj import Transformer
from shapely.geometry import LineString,Polygon,Point,box
from shapely.ops import unary_union
from scipy import ndimage as nd
R=json.load(open('site/data/repere.json'));cg,sg,k=np.cos(R['g']),np.sin(R['g']),R['k'];OX,OY=734,-350;X0,Y0,W,H=-388,-388,776,776
if sys.argv[1]=='1':
    TR=Transformer.from_crs(4326,2154,always_xy=True)
    def xy(e):g=np.array([[p['lon'],p['lat']] for p in e['geometry']]);x,y=TR.transform(g[:,0],g[:,1]);return np.c_[x-845734,y-6318250]
    E=json.load(open('est/data/osm_rue.json',encoding='utf8'));B=unary_union([b['P'].buffer(.5) for b in pickle.load(open('est/data/bat.pkl','rb'))])
    L=dict(pedestrian=3.2,living_street=3.,footway=1.3,path=1.,residential=2.2,unclassified=2.2,service=1.6,tertiary=0,steps=1.2);G=[]
    for e in E:
        t=e.get('tags',{});h=t.get('highway')
        if e['type']!='way' or h not in L or not e.get('geometry') or not all(e['geometry']) or len(e['geometry'])<2 or t.get('access') in('private','no') or t.get('tunnel'):continue
        q=xy(e);g=Polygon(q).buffer(0) if t.get('area')=='yes' and len(q)>3 else LineString(q)
        if h=='tertiary':G+=[LineString(q).parallel_offset(s*5.2).buffer(.8) for s in(-1,1)]
        elif h in('residential','unclassified') :G+=[LineString(q).buffer(w) for w in(2.4,)]
        else:G.append(g.buffer(L[h] if g.geom_type=='LineString' else 0))
    G+=[LineString([(-250,-270),(-205,-310),(-170,-335)]).buffer(2),LineString([(122,171),(176,187),(200,192),(284,212)]).buffer(4)]
    Z=unary_union(G).difference(B).intersection(box(-380,-380,380,380));m=np.zeros((H,W),'u1')
    for q in shapely.get_parts(Z):
        if q.geom_type=='Polygon':
            t=np.zeros((H,W),'u1');cv2.fillPoly(t,[np.c_[np.array(r.coords)[:,0]-X0-.5,np.array(r.coords)[:,1]-Y0-.5].round().astype('i4') for r in[q.exterior,*q.interiors]],1);m|=t
    j,i=np.nonzero(m);P=np.c_[i+X0+.5,j+Y0+.5];o=shapely.contains_xy(Z,P[:,0],P[:,1]);P=P[o]
    T=pickle.load(open('est/data/terrain.pkl','rb'));from scipy.spatial import cKDTree;v=np.asarray(T['v']);z=np.median(v[cKDTree(v[:,:2]).query(P,k=4)[1],2],1);print('cases',len(P));json.dump(np.c_[P,z].round(2).ravel().tolist(),open('site/_est.json','w'))
else:
    from scipy.sparse import coo_matrix;from scipy.sparse.csgraph import dijkstra,connected_components
    P=np.array(json.load(open('site/_est.json'))).reshape(-1,3);y=np.array([np.nan if a is None else a for a in json.load(open('doms/recu.json'))],float);o=np.isfinite(y);print('praticables',o.sum(),'/',len(P));P,y=P[o,:2],y[o];ix=(P[:,0]-X0).astype(int);iy=(P[:,1]-Y0).astype(int);G=np.full((H+2,W+2),-1);G[iy,ix]=np.arange(len(P));I=[];J=[];C=[]
    for dx,dy in((1,0),(0,1),(1,1),(1,-1)):
        a=np.arange(len(P));b=G[iy+dy,ix+dx];w=(b>=0)&(np.abs(y-y[b])<.3)
        if dx and dy:w&=(G[iy,ix+dx]>=0)&(G[iy+dy,ix]>=0)
        I.append(a[w]);J.append(b[w]);C.append(np.hypot(dx,dy)*np.ones(w.sum()))
    S=coo_matrix((np.concatenate(C),(np.concatenate(I),np.concatenate(J))),shape=(len(P),)*2).tocsr();n,l=connected_components(S,directed=False);gr=np.bincount(l);rng=np.random.default_rng(5)
    A=np.array([[-200,-318],[-250,-268],[-150,-345],[190,190],[150,182],[240,204],[34,150]],float);w=.06+sum(np.exp(-((P-a)**2).sum(1)/1800) for a in A);w[gr[l]<150]=0;p=w/w.sum()
    src=rng.choice(len(P),90,replace=False,p=p);D,pr=dijkstra(S,directed=False,indices=src,return_predecessors=True,limit=200);T=[]
    for a in range(len(src)):
        m=np.isfinite(D[a])&(D[a]>40);q=w*m
        if m.sum()<30:continue
        for b in rng.choice(len(P),2,replace=False,p=q/q.sum()):
            c=[b]
            while c[-1]!=src[a]:c.append(pr[a,c[-1]])
            Q=np.c_[P[c],y[c]];T.append(np.c_[[nd.gaussian_filter1d(Q[:,i],1.6 if i<2 else .7,mode='nearest') for i in range(3)]].T)
    if not os.path.exists('ref/vie_av.bin'):shutil.copy('site/data/vie.bin','ref/vie_av.bin');shutil.copy('site/data/vie.json','ref/vie_av.json')
    j=json.load(open('ref/vie_av.json'));bi=open('ref/vie_av.bin','rb').read();o=len(bi)//6
    for t in T:
        t=t[np.r_[0:len(t)-1:2,len(t)-1]];x,yy=t[:,0]+OX,t[:,1]+OY;v=np.c_[(x*cg+yy*sg)*k*25,t[:,2]*100,(x*sg-yy*cg)*k*25].round().astype('<i2');bi+=v.tobytes();j['pieds'].append([o,len(v)]);o+=len(v)
    open('site/data/vie.bin','wb').write(bi);json.dump(j,open('site/data/vie.json','w'),separators=(',',':'));print('trajets est',len(T),'vie.bin',len(bi)//1024,'ko')
