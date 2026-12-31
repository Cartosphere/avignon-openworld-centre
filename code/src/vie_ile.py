"""Voitures et promeneurs de la Barthelasse, ajoutés à vie.json / vie.bin (à relancer après vie_europe.py, en supprimant ref/ile_av_vie.*).
Réseau : OpenStreetMap. Hauteurs : relief des carrés détaillés, sinon maillage simplifié de l'île (loin/ile_sol.npz). Trafic supposé, léger."""
import json,os,shutil,pickle,heapq,numpy as np
from scipy import ndimage as nd
from scipy.spatial import cKDTree
from pyproj import Transformer
TR=Transformer.from_crs(4326,2154,always_xy=True);R=json.load(open('site/data/repere.json'));cg,sg,k=np.cos(R['g']),np.sin(R['g']),R['k'];rng=np.random.default_rng(31)
CAR=dict(ile=(42,742,391),villeneuve=(-742,734,391),ouest=(-742,-50,391),data=(0,0,350));TV={}
for s,(ox,oy,h) in CAR.items():v=np.asarray(pickle.load(open(('' if s=='data' else s+'/')+'data/terrain.pkl','rb'))['v'],float);TV[s]=(cKDTree(v[:,:2]+[ox,oy]),v[:,2])
Z=np.load('loin/ile_sol.npz');V,F=Z['v'],Z['f'];T=V[F];CE=T[:,:,:2].mean(1);kt=cKDTree(CE)
def alt(p):
    """altitude du sol en p (repère centre), nan hors de l'île"""
    p=np.asarray(p,float);z=np.full(len(p),np.nan);_,I=kt.query(p,k=24)
    for j in range(24):
        t=T[I[:,j]];a,b,c=t[:,0],t[:,1],t[:,2];d=(b[:,0]-a[:,0])*(c[:,1]-a[:,1])-(b[:,1]-a[:,1])*(c[:,0]-a[:,0]);d=np.where(abs(d)<1e-9,1e-9,d);u=((p[:,0]-a[:,0])*(c[:,1]-a[:,1])-(p[:,1]-a[:,1])*(c[:,0]-a[:,0]))/d;w=((b[:,0]-a[:,0])*(p[:,1]-a[:,1])-(b[:,1]-a[:,1])*(p[:,0]-a[:,0]))/d
        m=np.isnan(z)&(u>=-1e-3)&(w>=-1e-3)&(u+w<=1.002);z[m]=(a[:,2]+u*(b[:,2]-a[:,2])+w*(c[:,2]-a[:,2]))[m]
    for s,(ox,oy,h) in CAR.items():
        m=(abs(p[:,0]-ox)<h)&(abs(p[:,1]-oy)<h)
        if m.any():d,i=TV[s][0].query(p[m],k=4);w=1/(d+.05)**2;z[m]=(TV[s][1][i]*w).sum(1)/w.sum(1)
    return z
def ligne(P,pas):P=np.asarray(P,float);sc=np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T))];x=np.arange(0,sc[-1],pas);return np.c_[np.interp(x,sc,P[:,0]),np.interp(x,sc,P[:,1])]
O=json.load(open('ile/data/osm_ile.json',encoding='utf8'));O=O.get('elements',O) if isinstance(O,dict) else O
VI=dict(tertiary=13.,unclassified=11.,residential=7.5,living_street=4.5);G={};PI=[];cle=lambda p:(round(p[0],1),round(p[1],1));W=[];deg={}
for e in O:
    t=e.get('tags',{});h=t.get('highway');g=[p for p in e.get('geometry',[]) or [] if p]
    if e['type']!='way' or len(g)<2 or t.get('bridge') not in(None,'no'):continue
    x,y=TR.transform([p['lon'] for p in g],[p['lat'] for p in g]);c=np.c_[np.array(x)-845000,np.array(y)-6318600]
    if h in VI and t.get('surface') in(None,'asphalt','paved'):
        W.append((t,h,c))
        for p in c:deg[cle(p)]=deg.get(cle(p),0)+1
    elif h in('path','footway','track','cycleway'):PI.append((h,c))
for t,h,q in W:
    a=0
    for i in range(1,len(q)):
        if i<len(q)-1 and deg[cle(q[i])]<2:continue
        r=q[a:i+1];a=i;L=float(np.hypot(*np.diff(r,axis=0).T).sum());G.setdefault(cle(r[0]),[]).append((cle(r[-1]),L,r,h))
        if t.get('oneway')!='yes':G.setdefault(cle(r[-1]),[]).append((cle(r[0]),L,r[::-1],h))
N=np.array([n for n in G]);k0=np.isfinite(alt(N));N=N[k0&(N[:,1]>150)]
def chemin(a,b):
    d={a:0.};pr={};H=[(0.,a)]
    while H:
        c,n=heapq.heappop(H)
        if n==b:break
        if c>d[n]:continue
        for w in G.get(n,()):
            e=c+w[1]*(9/VI[w[3]])
            if e<d.get(w[0],1e18):d[w[0]]=e;pr[w[0]]=(n,w);heapq.heappush(H,(e,w[0]))
    if b not in d:return None
    ch=[];n=b
    while n!=a:n,w=pr[n];ch.append(w)
    return ch[::-1]
for f in('vie.bin','vie.json'):
    if not os.path.exists('ref/ile_av_'+f):shutil.copy('site/data/'+f,'ref/ile_av_'+f)
j=json.load(open('ref/ile_av_vie.json'));bi=open('ref/ile_av_vie.bin','rb').read();o=len(bi)//6
def ajoute(c,h):
    global bi,o
    a,b=(c[:,0]*cg+c[:,1]*sg)*k,(c[:,0]*sg-c[:,1]*cg)*k;c0=[int(round((q.min()+q.max())/2)) for q in(a,b)];v=np.c_[(a-c0[0])*25,h*100,(b-c0[1])*25].round();assert np.abs(v).max()<32767;v=v.astype('<i2');bi+=v.tobytes();r=[o,len(v)];o+=len(v);return r,c0
def coupe(c,h):
    """plus long morceau dont le sol est connu"""
    lb,n=nd.label(np.isfinite(h));m=lb==1+np.argmax(np.bincount(lb)[1:]) if n else lb>0;return m
# voitures : trajets de 900 m à 2,4 km qui couvrent le réseau
couv=set();km=0;nr=0;j['ile']=len(j['routes'])
for essai in range(900):
    a,b=[cle(N[i]) for i in rng.integers(0,len(N),2)];D=np.hypot(a[0]-b[0],a[1]-b[1])
    if not 700<D<2300:continue
    ch=chemin(a,b)
    if not ch:continue
    ar=[tuple(sorted((cle(w[2][0]),cle(w[2][-1])))) for w in ch];ne=sum(w[1] for w,q in zip(ch,ar) if q not in couv)
    if ne<450:continue
    c=np.concatenate([ligne(w[2],1.) for w in ch]);v=np.concatenate([np.full(len(ligne(w[2],1.)),VI[w[3]]) for w in ch])
    if np.ptp(c,axis=0).max()>2550:continue
    couv|=set(ar)
    for sens in(1,-1):
        q=c[::sens];u=v[::sens].copy();q=nd.gaussian_filter1d(q,2.2,axis=0,mode='nearest');t=np.gradient(q,axis=0);t/=np.maximum(np.hypot(*t.T),1e-6)[:,None];q=q+1.15*np.c_[t[:,1],-t[:,0]];h=alt(q);m=coupe(q,h)
        if m.sum()<500:continue
        q,u,h=q[m],u[m],h[m];th=np.unwrap(np.arctan2(*np.gradient(q,axis=0).T[::-1]));cr=np.abs(nd.gaussian_filter1d(np.gradient(th),2));u=np.maximum(np.minimum(u,np.sqrt(2.2/np.maximum(cr,1e-3))),2.2)
        for i in range(len(u)-2,-1,-1):u[i]=min(u[i],np.sqrt(u[i+1]**2+3.2))
        s=slice(None,None,2);r,c0=ajoute(q[s],nd.gaussian_filter1d(h[s],1.)-20+.03);j['routes'].append(r+[[int(x*10) for x in u[::6]]]+c0);km+=len(q)/1e3;nr+=1
# promeneurs : berges, digues, chemins des deux carrés d'abord
P=[];
for h,c in PI:
    q=ligne(c,2.)
    if len(q)<45:continue
    z=alt(q);m=coupe(q,z);q,z=q[m][:260],z[m][:260]
    if len(q)<45:continue
    p=q.mean(0);P.append((-2.*int(max(abs(p[0]-42),abs(p[1]-742))<420)-1.5*int(max(abs(p[0]+742),abs(p[1]-734))<420)+rng.random(),q,z))
P.sort(key=lambda a:a[0]);vus=[];n=0
for _,q,z in P:
    m=q[len(q)//2]
    if any(np.hypot(*(m-a))<130 for a in vus) or n>=46:continue
    vus.append(m);n+=1;r,c0=ajoute(q,nd.gaussian_filter1d(z,1.)-20+.02);j['pieds'].append(r+c0)
open('site/data/vie.bin','wb').write(bi);json.dump(j,open('site/data/vie.json','w'),separators=(',',':'));print('île :',nr,'trajets, %.1f km ;'%km,n,'promenades ; total routes',len(j['routes']),'pieds',len(j['pieds']),'octets',len(bi))
