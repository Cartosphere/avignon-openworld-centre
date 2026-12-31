"""Vie du secteur ouest : passants (berges, allées, trottoirs du pont), circulation sur le pont Daladier et les boulevards, voitures garées.
1 : cases, itinéraires et places à essayer -> site/_ouest.json ; 2 : hauteurs mesurées dans la visite -> ajout à vie.json / vie.bin."""
import sys,json,pickle,numpy as np,cv2,shapely,os,shutil,heapq
from pyproj import Transformer
from shapely.geometry import LineString,Polygon,Point,box
from shapely.ops import unary_union
from scipy import ndimage as nd
from scipy.spatial import cKDTree
sys.path.insert(0,'ouest/src')
R=json.load(open('site/data/repere.json'));cg,sg,k=np.cos(R['g']),np.sin(R['g']),R['k'];OX,OY=-742,-50;X0,Y0,W,H=-388,-388,776,776
A_=np.array([-657.72,40.19]);B_=np.array([-352.14,-74.35]);U=(B_-A_)/np.hypot(*(B_-A_));N_=np.array([-U[1],U[0]])
import re
_s=open('ouest/src/oulle.py',encoding='utf8').read();PZ=np.array(eval(re.search(r'^PZ=np.array\((\[.*?\])\)',_s,re.M).group(1)))
def pont(P): # abscisse, écart ; sur le tablier ?
    q=np.asarray(P)-A_;s,e=q@U,q@N_;return s,e,(s>-9)&(s<321)&(abs(e)<7.2)
if sys.argv[1]=='1':
    TR=Transformer.from_crs(4326,2154,always_xy=True)
    def xy(e):g=np.array([[p['lon'],p['lat']] for p in e['geometry']]);x,y=TR.transform(g[:,0],g[:,1]);return np.c_[x-845000,y-6318600]
    ok=lambda e:e['type']=='way' and 'highway' in e.get('tags',{}) and e.get('geometry') and all(e['geometry']) and len(e['geometry'])>1
    EO=[e for e in json.load(open('ouest/data/osm_rue_tout.json',encoding='utf8')) if ok(e)];EC=[e for e in json.load(open('data/osm_rue.json',encoding='utf8')) if ok(e)]
    TT={}
    for d,ox,oy in(('data',0,0),('gare/data',-50,-742),('ouest/data',-742,-50)):v=np.asarray(pickle.load(open(d+'/terrain.pkl','rb'))['v'],float)+[ox,oy,0];TT[d]=(cKDTree(v[:,:2]),v[:,2])
    def zs(P):
        P=np.asarray(P);z=np.full(len(P),np.nan)
        for d,m in(('ouest/data',P[:,0]<-350),('data',(P[:,0]>=-350)&(P[:,1]>=-350)),('gare/data',(P[:,0]>=-442)&(P[:,1]<-350))):
            if m.any():z[m]=np.median(TT[d][1][TT[d][0].query(P[m],k=4)[1]],1)
        return z
    # ---- passants
    B=unary_union([b['P'].buffer(.5) for b in pickle.load(open('ouest/data/bat.pkl','rb'))]);B=shapely.affinity.translate(B,OX,OY)
    L=dict(pedestrian=3.2,living_street=3.,footway=1.4,path=1.1,track=1.4,residential=2.2,unclassified=2.2,service=1.6,cycleway=1.2,steps=1.2);G=[]
    for e in EO:
        t=e['tags'];h=t['highway']
        if h not in L or t.get('access') in('private','no') or t.get('tunnel') or t.get('bridge') not in(None,'no'):continue
        q=xy(e);g=Polygon(q).buffer(0) if t.get('area')=='yes' and len(q)>3 else LineString(q);G.append(g.buffer(L[h] if g.geom_type=='LineString' else 0))
    G+=[LineString(p).buffer(w) for p,w in(([(-425,-165),(-450,-200),(-480,-250),(-520,-330)],3.),([(-400,-190),(-440,-190)],6.),([(-390,-250),(-430,-320),(-470,-395)],2.5))]
    Z=unary_union(G).difference(B).difference(LineString([A_-U*12,B_]).buffer(7.6)) if False else unary_union(G).difference(B);m=np.zeros((H,W),'u1');Z=shapely.affinity.translate(Z,-OX,-OY).intersection(box(-385,-385,385,385))
    for q in shapely.get_parts(Z):
        if q.geom_type=='Polygon':t=np.zeros((H,W),'u1');cv2.fillPoly(t,[np.c_[np.array(r.coords)[:,0]-X0-.5,np.array(r.coords)[:,1]-Y0-.5].round().astype('i4') for r in[q.exterior,*q.interiors]],1);m|=t
    j,i=np.nonzero(m);P=np.c_[i+X0+.5,j+Y0+.5];P=P[shapely.contains_xy(Z,P[:,0],P[:,1])]+[OX,OY];z=zs(P);s=np.zeros(len(P))
    # trottoirs du pont : second niveau, rangés à part
    a=np.arange(-8.5,320,1.);Q=np.concatenate([A_+a[:,None]*U+N_*e for e in(-6.2,-5.3,5.3,6.2)]);zq=np.interp(np.tile(a,4),PZ[:,0],PZ[:,1])+.16
    # ---- circulation : graphe orienté, d'un bord à l'autre
    GR={'primary','primary_link','secondary','secondary_link','tertiary','tertiary_link','unclassified','residential'};GV={};cle=lambda p:(round(p[0],1),round(p[1],1));W_=[];deg={};vus=set()
    for e in EO+EC:
        t=e['tags']
        if e['id'] in vus or t['highway'] not in GR or t.get('access') in('no','private') or t.get('motor_vehicle') in('no','private','permit') or t.get('tunnel') not in(None,'no'):continue
        if t['highway'] in('residential','unclassified') and np.median(xy(e)[:,0])>-380:continue
        vus.add(e['id']);q=xy(e);W_.append((t,q))
        for p in q:deg[cle(p)]=deg.get(cle(p),0)+1
        for p in(q[0],q[-1]):deg[cle(p)]=deg.get(cle(p),0)+2
    PO=dict(residential=2.5,unclassified=2.2,tertiary=1.3)
    for t,q in W_:
        h=t['highway'];s_=0;ow=t.get('oneway');ro=t.get('junction')=='roundabout'
        for e in range(1,len(q)):
            if deg[cle(q[e])]>1:
                r=q[s_:e+1];s_=e;L_=float(np.hypot(*np.diff(r,axis=0).T).sum());a_,b_=cle(r[0]),cle(r[-1])
                if a_==b_:continue
                un=ow in('yes','-1') or ro
                if ow!='-1':GV.setdefault(a_,[]).append((b_,L_*PO.get(h,1),r,h,un))
                if ow=='-1' or(ow!='yes' and not ro):GV.setdefault(b_,[]).append((a_,L_*PO.get(h,1),r[::-1],h,un))
    ZO=box(-1130,-438,346,346).difference(box(-350,-442,350,-346)).union(box(-438,-1000,346,-346)) if False else box(-1130,-438,346,346);dd=lambda n:ZO.buffer(-4).contains(Point(n));no=set(GV)|{x[0] for v in GV.values() for x in v};IN=[n for n in GV if not dd(n)];OU={n for n in no if not dd(n)};print('noeuds',len(no),'entrées',len(IN),'sorties',len(OU))
    rng=np.random.default_rng(11);RO=[];us={};VI=dict(primary=11.5,primary_link=9,secondary=10.5,secondary_link=9,tertiary=8.5,tertiary_link=8,residential=6.5,unclassified=6.5)
    for es in range(500):
        a=IN[rng.integers(len(IN))];al={};D={a:0};pr={};T_=[(0,a)];fa=set()
        while T_:
            d,n=heapq.heappop(T_)
            if n in fa:continue
            fa.add(n)
            for w in GV.get(n,[]):
                if n in pr and pr[n][0]==w[0]:continue
                c=d+w[1]*al.setdefault(id(w),float(rng.uniform(.5,2.6)))
                if c<D.get(w[0],1e18):D[w[0]]=c;pr[w[0]]=(n,w);heapq.heappush(T_,(c,w[0]))
        S=[n for n in D if n in OU and n!=a and np.hypot(n[0]-a[0],n[1]-a[1])>260]
        if not S:continue
        n=S[rng.integers(len(S))];ch=[]
        while n!=a:n,w=pr[n];ch.append(w)
        ch=ch[::-1];Lt=sum(np.hypot(*np.diff(w[2],axis=0).T).sum() for w in ch);nv=sum(np.hypot(*np.diff(w[2],axis=0).T).sum() for w in ch if us.get(id(w),0)<2);lo=sum(np.hypot(*np.diff(w[2],axis=0).T).sum() for w in ch if np.median(w[2][:,0])<-350)
        if nv<.25*Lt or lo<150:continue
        for w in ch:us[id(w)]=us.get(id(w),0)+1
        pts=[];vit=[]
        for w in ch:
            q=w[2];sc=np.r_[0,np.cumsum(np.hypot(*np.diff(q,axis=0).T))];x=np.arange(0,sc[-1],1.);f=lambda u:np.c_[np.interp(u,sc,q[:,0]),np.interp(u,sc,q[:,1])];c=f(x);d=f(np.minimum(x+.5,sc[-1]))-f(np.maximum(x-.5,0));d/=np.maximum(np.hypot(*d.T),1e-6)[:,None];o=np.full(len(x),0. if w[4] else 1.6)
            # sur le pont, chaque file tient sa voie, quel que soit l'axe cartographié
            c=c+o[:,None]*np.c_[d[:,1],-d[:,0]];s1,e1,su=pont(c);c[su]=A_+s1[su,None]*U+N_*np.where((d[su]@U)>0,-2.,2.)[:,None];pts.append(c);vit.append(np.full(len(x),VI[w[3]]))
        c=np.concatenate(pts);v=np.concatenate(vit)
        if len(c)<150:continue
        for _ in range(2):c=np.c_[nd.gaussian_filter1d(c[:,0],2.6,mode='nearest'),nd.gaussian_filter1d(c[:,1],2.6,mode='nearest')]
        th=np.unwrap(np.arctan2(*np.gradient(c,axis=0).T[::-1]));cr=np.abs(nd.gaussian_filter1d(np.gradient(th),2));v=np.maximum(np.minimum(v,np.sqrt(2.2/np.maximum(cr,1e-3))),2.2)
        for i in range(len(v)-2,-1,-1):v[i]=min(v[i],np.sqrt(v[i+1]**2+3.2))
        z_=zs(c);s1,e1,su=pont(c);z_[su]=np.interp(s1[su],PZ[:,0],PZ[:,1])-.08;ins=np.array([ZO.contains(Point(p)) for p in c]);lb,nb=nd.label(ins)
        if not nb:continue
        m_=lb==1+np.argmax(np.bincount(lb)[1:])
        if m_.sum()<150:continue
        RO.append(dict(p=np.c_[c,z_][m_][::2].round(2).tolist(),v=v[m_][::2].round(2).tolist()))
        if len(RO)>=22:break
    print('itinéraires',len(RO),'dont par le pont',sum(any(pont(np.array(r['p'])[:,:2])[2]) for r in RO))
    K=np.load('ouest/data/parc.npy');K[:,:2]+=[OX,OY];KZ=zs(K[:,:2])
    # les places du parking ne doivent pas tomber sur un arbre
    A=np.load('ouest/data/arbres.npy');A=A[A[:,3]>=1.8];d=cKDTree(A[:,:2]+[OX,OY]).query(K[:,:2])[0];K,KZ=K[d>1.7],KZ[d>1.7];print('cases',len(P),'pont',len(Q),'places',len(K))
    json.dump(dict(P=np.c_[np.r_[P,Q],np.r_[z,zq]].round(2).ravel().tolist(),np_=len(P),R=RO,K=np.c_[K[:,:2],KZ,K[:,2]].round(3).tolist()),open('site/_ouest.json','w'))
else:
    from scipy.sparse import coo_matrix;from scipy.sparse.csgraph import dijkstra,connected_components
    J=json.load(open('site/_ouest.json'));M=json.load(open('ouest/data/vie_mesures.json'));P=np.array(J['P']).reshape(-1,3);y=np.array([np.nan if a is None else a for a in M['P']],float);tab=np.arange(len(P))>=J['np_'];o=np.isfinite(y);print('praticables',o.sum(),'/',len(P));P,y,tab=P[o,:2],y[o],tab[o]
    t=cKDTree(P);I=t.query_pairs(1.5,output_type='ndarray');w=(abs(y[I[:,0]]-y[I[:,1]])<.32);I=I[w];C=np.hypot(*(P[I[:,0]]-P[I[:,1]]).T);S=coo_matrix((C,(I[:,0],I[:,1])),shape=(len(P),)*2).tocsr();n,l=connected_components(S,directed=False);gr=np.bincount(l);rng=np.random.default_rng(7);print('plus grands ensembles',np.sort(gr)[::-1][:6])
    A=np.array([[-430,-190],[-470,-240],[-400,-240],[-505,-300],[-380,-100],[-600,20],[-500,-15],[-440,-40]],float);w=.05+sum(np.exp(-((P-a)**2).sum(1)/2600) for a in A)+tab*.5;w[gr[l]<150]=0;src=rng.choice(len(P),95,replace=False,p=w/w.sum());D,pr=dijkstra(S,directed=False,indices=src,return_predecessors=True,limit=260);T=[]
    for a in range(len(src)):
        m=np.isfinite(D[a])&(D[a]>45);q=w*m
        if m.sum()<30:continue
        b=rng.choice(len(P),p=q/q.sum());c=[b]
        while c[-1]!=src[a]:c.append(pr[a,c[-1]])
        Q=np.c_[P[c],y[c]];T.append(np.c_[[nd.gaussian_filter1d(Q[:,i],1.6 if i<2 else .7,mode='nearest') for i in range(3)]].T)
    for f in('vie.bin','vie.json'):
        if not os.path.exists('ref/ouest_av_'+f):shutil.copy('site/data/'+f,'ref/ouest_av_'+f)
    j=json.load(open('ref/ouest_av_vie.json'));bi=open('ref/ouest_av_vie.bin','rb').read();o=len(bi)//6;tr=lambda x,yy:((x*cg+yy*sg)*k,(x*sg-yy*cg)*k)
    def ajoute(X,h,Yy):
        global bi,o
        a,b=tr(X,Yy);v=np.c_[a*25,h*100,b*25].round().astype('<i2');bi+=v.tobytes();r=[o,len(v)];o+=len(v);return r
    for t in T:t=t[np.r_[0:len(t)-1:2,len(t)-1]];j['pieds'].append(ajoute(t[:,0],t[:,2],t[:,1]))
    i=0;ga=0
    for r in J['R']:
        n=len(r['p']);h=np.array([np.nan if a is None else a for a in M['R'][i:i+n]],float);i+=n;q=np.array(r['p']);g=~np.isfinite(h)&(q[:,0]>-60)&(q[:,1]>150);h[g]=q[g,2]-20;m=~np.isfinite(h);lb,c=nd.label(m);ev=max(np.bincount(lb)[1:],default=0)
        if ev>14:print('écarté, gêne sur',ev*2,'m vers',q[np.flatnonzero(lb==1+np.argmax(np.bincount(lb)[1:]))[0]][:2]);continue
        if m.any():h[m]=np.interp(np.flatnonzero(m),np.flatnonzero(~m),h[~m])
        h=nd.gaussian_filter1d(h,1.);j['routes'].append(ajoute(q[:,0],h,q[:,1])+[[int(v*10) for v in r['v']]]);ga+=1
    nk=0
    for (x,yy,z,a),h in zip(J['K'],M['K']):
        if h is None:continue
        pe=(h[2]-h[1])/3.5 # pente dans le sens de l'axe relevé
        if rng.random()<.5:a+=np.pi;pe=-pe
        p,q=tr(x,yy);p1,q1=tr(x+np.cos(a),yy+np.sin(a));j['parc']+=[round(p,2),round(sum(h)/3,2),round(q,2),round(float(np.arctan2(p1-p,q1-q)),3),round(float(np.arctan(pe)),3)];nk+=1
    open('site/data/vie.bin','wb').write(bi);json.dump(j,open('site/data/vie.json','w'),separators=(',',':'));print('trajets',len(T),'itinéraires',ga,'/',len(J['R']),'garées',nk,'vie.bin',len(bi)//1024,'ko')
