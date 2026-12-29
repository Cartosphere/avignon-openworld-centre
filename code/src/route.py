import json,numpy as np,heapq,sys
sys.stdout.reconfigure(encoding='utf8')
from pyproj import Transformer
T=Transformer.from_crs(4326,2154,always_xy=True);G={};P={}
st=[]
for e in json.load(open('data/osm_rue.json')):
    if (e.get('tags') or {}).get('highway')=='steps' and e.get('geometry'):
        q=np.array(T.transform([p['lon'] for p in e['geometry']],[p['lat'] for p in e['geometry']])).T-[845000,6318600]
        if np.abs(q).max()<340:st.append(q.round(1).tolist())
from shapely.geometry import LineString,Point
from shapely.ops import unary_union
ST=unary_union([LineString(q) for q in st])
cout=dict(steps=1e4,footway=1.3,path=1.4,pedestrian=1,living_street=1,residential=1,service=1.2,unclassified=1.1,tertiary=1.2,cycleway=1,primary=2.5,secondary=1.8)
def nd(x,y):
    k=(round(x*2),round(y*2));P[k]=(x,y);return k
for e in json.load(open('data/osm_rue.json')):
    g=e.get('geometry');t=e.get('tags') or {};h=t.get('highway')
    if not g or h not in cout or t.get('access')=='private' and h!='footway':continue
    x,y=T.transform([p['lon'] for p in g],[p['lat'] for p in g]);x=np.array(x)-845000;y=np.array(y)-6318600
    for i in range(len(x)-1):
        n=max(1,int(np.hypot(x[i+1]-x[i],y[i+1]-y[i])//4));q=[nd(x[i]+(x[i+1]-x[i])*j/n,y[i]+(y[i+1]-y[i])*j/n) for j in range(n+1)]
        for a,b in zip(q,q[1:]):
            if a!=b:
                loin=1 if ST.distance(Point(P[b]))>3.2 else 25
                d=np.hypot(P[a][0]-P[b][0],P[a][1]-P[b][1])*cout[h]*loin;G.setdefault(a,{})[b]=(d,h,t.get('name',''));G.setdefault(b,{})[a]=(d,h,t.get('name',''))
K=list(G);A=np.array([P[k] for k in K])
def chem(a,b):
    s=K[np.argmin(np.hypot(*(A-a).T))];e=K[np.argmin(np.hypot(*(A-b).T))];D={s:0};pr={};Q=[(0,s)]
    while Q:
        d,u=heapq.heappop(Q)
        if u==e:break
        if d>D[u]:continue
        for v,(w,h,n) in G[u].items():
            if d+w<D.get(v,1e18):D[v]=d+w;pr[v]=u;heapq.heappush(Q,(d+w,v))
    if e not in D:return None
    r=[e]
    while r[-1]!=s:r.append(pr[r[-1]])
    return r[::-1]
E_=[("Palais",16.5,-52.5),("Horloge",-43,-215),("St-Pierre",104,-238.5),("Banasterie",258,78),("Petit Palais",12.5,70),("Cathedrale",44.5,9),("Bassin",88,95),("Belvedere",95,227)]
out=[]
for (n,*a),(m,*b) in zip(E_,E_[1:]):
    r=chem(a,b)
    if not r:print(n,m,'AUCUN');continue
    L=sum(np.hypot(P[u][0]-P[v][0],P[u][1]-P[v][1]) for u,v in zip(r,r[1:]));sg=[]
    for u,v in zip(r,r[1:]):
        w=G[u][v][1:]
        if not sg or sg[-1]!=w:sg.append(w)
    q=np.array([P[k] for k in r]);print(n,'->',m,round(L),'m  max|xy|',np.abs(q).max(0).round(),sg);out.append(q.round(1).tolist())
json.dump(out,open('doms/route0.json','w'))
json.dump(dict(legs=out,steps=st),open('doms/route0.json','w'))
