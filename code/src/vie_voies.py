"""Vie des secteurs sud-est, est et sud-ouest : passants sur les trottoirs et allées, circulation qui traverse les passages sous voies, voitures garées.
1p, 1r, 1k (en parallèle) puis 1 : cases, itinéraires et places à essayer -> voies/_voies.json ; 2 : hauteurs mesurées dans la visite (voies/vie_mesures.json) -> ajout à vie.json / vie.bin."""
import sys,json,pickle,numpy as np,cv2,shapely,os,shutil,heapq
from pyproj import Transformer
from shapely.geometry import LineString,Polygon,Point,box
from shapely.ops import unary_union
from shapely.strtree import STRtree
from shapely.affinity import translate
from scipy import ndimage as nd
from scipy.spatial import cKDTree
sys.path.insert(0,'src')
R=json.load(open('site/data/repere.json'));cg,sg,k=np.cos(R['g']),np.sin(R['g']),R['k']
NV=dict(sudest=(734,-1134),lyon=(1518,-350),sudouest=(-834,-834));VX=dict(gare=(-50,-742),est=(734,-350),ouest=(-742,-50))
bo=lambda o,h=388:box(o[0]-h,o[1]-h,o[0]+h,o[1]+h);NEUF=unary_union([bo(o) for o in NV.values()]);TOUT=unary_union([NEUF]+[bo(o,392) for o in VX.values()]).buffer(3).buffer(-3)
E_=sys.argv[1];sv=lambda n,d:json.dump(d,open('voies/_%s.json'%n,'w'))
if E_=='1':
    d={n:json.load(open('voies/_%s.json'%n)) for n in 'PRK'};cR=cKDTree(np.concatenate([np.array(r['p'])[:,:2] for r in d['R']]));d['K']=[k_ for k_ in d['K'] if cR.query(k_[:2])[0]>2.1];json.dump(dict(P=np.array(d['P']).round(2).ravel().tolist(),np_=len(d['P']),R=d['R'],K=d['K']),open('voies/_voies.json','w'));print({n:len(v) for n,v in d.items()})
elif E_ in('1p','1r','1k'):
    import time;t0=time.time();top=lambda n:print('  %s %.0f s'%(n,time.time()-t0),flush=True)
    import passages_fer as PF
    PA=[PF.Rue(q,None) for q in PF.P];PC=np.array([r.at(.5)[0]+PF.OFF[q['s']] for q,r in zip(PF.P,PA)]);TR=Transformer.from_crs(4326,2154,always_xy=True)
    PZ=unary_union([translate(r.poly,*PF.OFF[q['s']]) for q,r in zip(PF.P,PA)]).buffer(12)
    def xy(e):g=np.array([[p['lon'],p['lat']] for p in e['geometry']]);x,y=TR.transform(g[:,0],g[:,1]);return np.c_[x-845000,y-6318600]
    ok=lambda e:e['type']=='way' and e.get('geometry') and all(e['geometry']) and len(e['geometry'])>1;lit=lambda f:[e for e in(lambda d:d.get('elements',d) if isinstance(d,dict) else d)(json.load(open(f,encoding='utf8')))]
    ES={s:lit(s+'/data/osm_rue_tout.json')+lit(s+'/data/osm.json') for s in NV};EV=[e for s in VX for e in lit(s+'/data/'+('osm_rue_tout.json' if os.path.exists(s+'/data/osm_rue_tout.json') else 'osm_rue.json'))]
    TT={s:(lambda v:(cKDTree(v[:,:2]),v[:,2]))(np.asarray(pickle.load(open(s+'/data/terrain.pkl','rb'))['v'],float)+[*o,0]) for s,o in{**VX,**NV}.items()}
    def zs(P):
        P=np.asarray(P);z=np.full(len(P),np.nan)
        for s,o in{**VX,**NV}.items():
            m=(np.abs(P-o)<=392).all(1)
            if m.any():z[m]=np.median(TT[s][1][TT[s][0].query(P[m],k=4)[1]],1)
        return z
    # ---- passants
    top('lecture')
    L=dict(pedestrian=3.,living_street=1.8,footway=1.3,path=1.1,track=1.3,cycleway=1.1,steps=1.2,residential=1.6);PP=[];BA={}
    for s,(ox,oy) in(NV.items() if E_=='1p' else ()):
        B=translate(unary_union([b['P'].buffer(.5) for b in pickle.load(open(s+'/data/bat.pkl','rb'))]),ox,oy);BA[s]=B;G=[translate(pickle.load(open(s+'/data/rue.pkl','rb'))['tro'],ox,oy).buffer(-.25)];vu=set()
        for e in ES[s]:
            if not ok(e) or 'highway' not in e.get('tags',{}) or e['id'] in vu:continue
            vu.add(e['id']);t=e['tags'];h=t['highway'];q=xy(e)
            if h not in L or t.get('access') in('private','no') or t.get('foot') in('no','private') or t.get('bridge') not in(None,'no') or(t.get('tunnel') not in(None,'no') and not LineString(q).intersects(PZ)):continue
            G.append(Polygon(q).buffer(0) if t.get('area')=='yes' and len(q)>3 else LineString(q).buffer(L[h]))
        for q,r in zip(PF.P,PA): # trottoirs des passages
            if q['s']==s:
                for side in(r.g,r.d):i=side+(r.m-side)*np.minimum(.9/np.maximum(np.hypot(*(r.m-side).T),.1),1)[:,None];G.append(translate(LineString(i),ox,oy).buffer(.45))
        W=776;Z=unary_union([g for g in G if not g.is_empty]).difference(B).intersection(bo((ox,oy),386));c=np.arange(W)-387.5;X,Y=np.meshgrid(c+ox,c+oy);shapely.prepare(Z);m=shapely.contains_xy(Z,X.ravel(),Y.ravel());P=np.c_[X.ravel(),Y.ravel()][m];PP.append(np.c_[P,zs(P)]);print(s,'cases à pied',len(P))
    if E_=='1p':P=np.concatenate(PP);sv('P',P[np.isfinite(P[:,2])].round(2).tolist());top('passants');sys.exit()
    # ---- circulation : graphe orienté sur tous les secteurs couverts
    GR={'primary','primary_link','secondary','secondary_link','tertiary','tertiary_link','unclassified','residential'};LS={e['id'] for s_ in('sudest','lyon') for e in ES[s_] if e.get('tags',{}).get('highway')=='living_street'};GV={};cle=lambda p:(round(p[0],1),round(p[1],1));W_=[];deg={};vus=set()
    for e in[e for v in ES.values() for e in v]+EV:
        t=e.get('tags',{})
        if not ok(e) or e['id'] in vus or (t.get('highway') not in GR and e['id'] not in LS) or t.get('access') in('no','private') or t.get('motor_vehicle') in('no','private','permit') or t.get('bridge') not in(None,'no'):continue
        q=xy(e)
        if t.get('tunnel') not in(None,'no') and not LineString(q).intersects(PZ):continue
        vus.add(e['id']);W_.append((t,q))
        for p in q:deg[cle(p)]=deg.get(cle(p),0)+1
        for p in(q[0],q[-1]):deg[cle(p)]=deg.get(cle(p),0)+2
    PO=dict(living_street=2.6,residential=2.2,unclassified=1.8,tertiary=1.2)
    for t,q in W_:
        h=t['highway'];s_=0;ow=t.get('oneway');ro=t.get('junction')=='roundabout'
        for e in range(1,len(q)):
            if deg[cle(q[e])]>1:
                r=q[s_:e+1];s_=e;L_=float(np.hypot(*np.diff(r,axis=0).T).sum());a_,b_=cle(r[0]),cle(r[-1])
                if a_==b_:continue
                un=ow in('yes','-1') or ro
                if ow!='-1':GV.setdefault(a_,[]).append((b_,L_*PO.get(h,1),r,h,un))
                if ow=='-1' or(ow!='yes' and not ro):GV.setdefault(b_,[]).append((a_,L_*PO.get(h,1),r[::-1],h,un))
    ZI=TOUT.buffer(-4);no=set(GV)|{x[0] for v in GV.values() for x in v};de={n:ZI.contains(Point(n)) for n in no};IN=[n for n in GV if not de[n]];OU={n for n in no if not de[n]};print('noeuds',len(no),'entrées',len(IN),'sorties',len(OU))
    tb=unary_union([translate(b['P'],*{**VX,**NV}[s]).buffer(0) for s in{**VX,**NV} for b in pickle.load(open(s+'/data/bat.pkl','rb'))]);top('bâti');SEG=np.concatenate([shapely.linestrings(np.stack([q[:-1],q[1:]],1)) for g in shapely.get_parts(tb) for r in[g.exterior,*g.interiors] for q in[np.asarray(r.coords)[:,:2]]]);ST=STRtree(SEG);shapely.prepare(tb)
    top('graphe et façades')
    rng=np.random.default_rng(23);RO=[];us={};VI=dict(primary=11.5,primary_link=9,secondary=10.5,secondary_link=9,tertiary=8.5,tertiary_link=8,residential=6.5,unclassified=7.,living_street=5.);lg=lambda q:np.hypot(*np.diff(q,axis=0).T).sum();pas={}
    dn=lambda w:NEUF.contains(Point(w[2].mean(0)))
    PW=[[w for v in GV.values() for w in v if LineString(w[2]).distance(Point(c))<9] for c in PC]
    for es in(range(1500) if E_=='1r' else ()):
        a=IN[rng.integers(len(IN))];vide=[i for i in range(len(PC)) if pas.get(i,0)<2 and i not in(0,2)];ci=vide[es%len(vide)] if vide and es%3 else None;al={id(w):.08 for w in PW[ci]} if ci is not None else {};D={a:0};pr={};T_=[(0,a)];fa=set()
        while T_:
            d,n=heapq.heappop(T_)
            if n in fa:continue
            fa.add(n)
            for w in GV.get(n,[]):
                if n in pr and pr[n][0]==w[0]:continue
                c=d+w[1]*al.setdefault(id(w),float(rng.uniform(.5,2.8)))
                if c<D.get(w[0],1e18):D[w[0]]=c;pr[w[0]]=(n,w);heapq.heappush(T_,(c,w[0]))
        S=[n for n in D if n in OU and n!=a and np.hypot(n[0]-a[0],n[1]-a[1])>260]
        if not S:continue
        def suit(n):
            c=[]
            while n!=a:n,w=pr[n];c.append(w)
            return c[::-1]
        if ci is not None:
            ids={id(w) for w in PW[ci]};S=[n for n in S if any(id(w) in ids for w in suit(n))]
            if not S:continue
        n=S[rng.integers(len(S))];ch=[]
        while n!=a:n,w=pr[n];ch.append(w)
        ch=ch[::-1];Lt=sum(lg(w[2]) for w in ch);nf=[w for w in ch if dn(w)];lo=sum(lg(w[2]) for w in nf);nv=sum(lg(w[2]) for w in nf if us.get(id(w),0)<2);q=np.concatenate([w[2] for w in ch]);l=LineString(q);pp=[i for i,c in enumerate(PC) if l.distance(Point(c))<9];np_=[i for i in pp if pas.get(i,0)<3]
        if lo<200 or(nv<.22*lo and not np_) or Lt>2600:continue
        pts=[];vit=[]
        for w in ch:
            q=w[2];sc=np.r_[0,np.cumsum(np.hypot(*np.diff(q,axis=0).T))];x=np.arange(0,sc[-1],1.);f=lambda u:np.c_[np.interp(u,sc,q[:,0]),np.interp(u,sc,q[:,1])];c=f(x);d=f(np.minimum(x+.5,sc[-1]))-f(np.maximum(x-.5,0));d/=np.maximum(np.hypot(*d.T),1e-6)[:,None]
            pts.append(c+(0. if w[4] else 1.5 if w[3] not in('residential','living_street') else 1.05)*np.c_[d[:,1],-d[:,0]]);vit.append(np.full(len(x),VI[w[3]]))
        c=np.concatenate(pts);v=np.concatenate(vit)
        if len(c)<150:continue
        for _ in range(2):c=np.c_[nd.gaussian_filter1d(c[:,0],2.4,mode='nearest'),nd.gaussian_filter1d(c[:,1],2.4,mode='nearest')]
        for _ in range(3): # la caisse garde 1,3 m entre son axe et les façades
            pc=shapely.points(c);l_=shapely.shortest_line(pc,SEG[ST.nearest(pc)]);e=shapely.get_coordinates(shapely.get_point(l_,-1));d=c-e;n_=np.hypot(*d.T);f_=(n_<1.35)&~shapely.contains_xy(tb,c[:,0],c[:,1]);c[f_]+=d[f_]/np.maximum(n_[f_],.05)[:,None]*(1.4-n_[f_])[:,None];c=np.c_[nd.gaussian_filter1d(c[:,0],1.5,mode='nearest'),nd.gaussian_filter1d(c[:,1],1.5,mode='nearest')]
        th=np.unwrap(np.arctan2(*np.gradient(c,axis=0).T[::-1]));cr=np.abs(nd.gaussian_filter1d(np.gradient(th),2));v=np.maximum(np.minimum(v,np.sqrt(2.2/np.maximum(cr,1e-3))),2.2)
        for i in range(len(v)-2,-1,-1):v[i]=min(v[i],np.sqrt(v[i+1]**2+3.2))
        z_=zs(c);ins=shapely.contains_xy(TOUT,c[:,0],c[:,1])&np.isfinite(z_);lb,nb=nd.label(ins)
        if not nb:continue
        m_=lb==1+np.argmax(np.bincount(lb)[1:])
        if m_.sum()<150:continue
        for w in ch:us[id(w)]=us.get(id(w),0)+1
        for i in pp:pas[i]=pas.get(i,0)+1
        RO.append(dict(p=np.c_[c,z_][m_][::2].round(2).tolist(),v=v[m_][::2].round(2).tolist()))
        if len(RO)>=64:break
    if E_=='1r':sv('R',RO);top('itinéraires');print('itinéraires',len(RO),'essais',es,'longueur moyenne %.0f m'%np.mean([2*len(r['p']) for r in RO]));print('passages desservis',{q['n']:pas.get(i,0) for i,q in enumerate(PF.P)});sys.exit()
    # ---- stationnement cartographié
    PK=[];rues=[LineString(q) for t,q in W_];RT=STRtree(rues)
    def angle(p):
        g=rues[RT.nearest(Point(p))];s=g.project(Point(p));a,b=[np.array(g.interpolate(x).coords[0]) for x in(max(0,s-1),min(g.length,s+1))];return float(np.arctan2(b[1]-a[1],b[0]-a[0]))
    vu=set()
    for s in NV:
        for e in ES[s]:
            t=e.get('tags',{});c_=(e['type'],e['id'])
            if c_ in vu or t.get('parking') in('underground','multi-storey') or e['type']=='relation' or t.get('building'):continue
            vu.add(c_)
            if e['type']=='node' and t.get('amenity')=='parking_space':x,y=TR.transform(e['lon'],e['lat']);p=(x-845000,y-6318600);PK.append((*p,angle(p)));continue
            if not ok(e):continue
            if t.get('amenity')=='parking':
                q=xy(e)
                if len(q)<4:continue
                g=Polygon(q).buffer(0)
                if g.area<12 or g.is_empty:continue
                mr=g.minimum_rotated_rectangle;r=np.array(mr.exterior.coords);u=r[1]-r[0];v=r[2]-r[1]
                if np.hypot(*u)<np.hypot(*v):u,v=v,u
                lu,lv=np.hypot(*u),np.hypot(*v);u/=lu;v/=lv;o=np.array(mr.centroid.coords[0]);a=np.arctan2(u[1],u[0])
                if lv<3.4:RG=[(0,5.6,a)]
                elif lv<7:RG=[(0,2.5,a+np.pi/2)]
                else:RG=[(w,2.5,a+np.pi/2) for y0 in np.arange(-lv/2,lv/2-5,16.) for w in(y0+2.6,y0+13.4) if w<lv/2-2.4]
                for w,p_,an in RG:
                    for c in np.arange(-lu/2+p_/2,lu/2-p_/2+.01,p_):
                        p=o+u*c+v*w
                        if g.buffer(.4).contains(Point(p)):PK.append((*p,an))
            elif 'highway' in t:
                l=LineString(xy(e))
                for co,sg_ in(('left',1),('right',-1)):
                    if {t.get('parking:'+co),t.get('parking:both')}&{'yes','lane','street_side','half_on_kerb','on_kerb'}:
                        for c in np.arange(6,l.length-6,5.7):a,b=[np.array(l.interpolate(x).coords[0]) for x in(c-1,c+1)];d=(b-a)/np.hypot(*(b-a));p=(a+b)/2+sg_*2.75*np.array([-d[1],d[0]]);PK.append((*p,np.arctan2(d[1],d[0])))
    A=np.concatenate([(lambda a:np.c_[a[a[:,3]>=1.8][:,:2]+o,])(np.load(s+'/data/arbres.npy')) for s,o in NV.items()]);tA=cKDTree(A);K=[];n0=len(PK)
    for p in PK:
        q=np.array(p[:2])
        if not NEUF.buffer(-3).contains(Point(q)) or tA.query(q)[0]<1.6 or tb.distance(Point(q))<1. or PZ.contains(Point(q)):continue
        if all(np.hypot(*(q-r[:2]))>2.3 for r in K) and rng.random()<.84:K.append(np.array(p,float))
    K=np.array(K);sv('K',np.c_[K[:,:2],zs(K[:,:2]),K[:,2]].round(3).tolist());top('places');print('places',len(K),'sur',n0)
else:
    from scipy.sparse import coo_matrix;from scipy.sparse.csgraph import dijkstra,connected_components
    J=json.load(open('voies/_voies.json'));M=json.load(open('voies/vie_mesures.json'));P=np.array(J['P']).reshape(-1,3);nn=lambda L:np.array([np.nan if a is None else a for a in L],float);y=nn(M['P']);o=np.isfinite(y);print('praticables',o.sum(),'/',len(P));P,y=P[o,:2],y[o]
    t=cKDTree(P);I=t.query_pairs(1.5,output_type='ndarray');I=I[abs(y[I[:,0]]-y[I[:,1]])<.32];C=np.hypot(*(P[I[:,0]]-P[I[:,1]]).T);S=coo_matrix((C,(I[:,0],I[:,1])),shape=(len(P),)*2).tocsr();n,l=connected_components(S,directed=False);gr=np.bincount(l);rng=np.random.default_rng(29);T=[]
    for s,oo in NV.items():
        d=(np.abs(P-oo)<388).all(1);w=(.25+sum(np.exp(-((P-np.array(a))**2).sum(1)/3600) for a in PTS[s]))*d if 'PTS' in globals() else d*1.;w[gr[l]<150]=0;src=rng.choice(len(P),95,replace=False,p=w/w.sum());D,pr=dijkstra(S,directed=False,indices=src,return_predecessors=True,limit=260);n0=len(T)
        for a in range(len(src)):
            m=np.isfinite(D[a])&(D[a]>45);q=w*m
            if m.sum()<30 or q.sum()<=0:continue
            b=rng.choice(len(P),p=q/q.sum());c=[b]
            while c[-1]!=src[a]:c.append(pr[a,c[-1]])
            Q=np.c_[P[c],y[c]];T.append(np.c_[[nd.gaussian_filter1d(Q[:,i],1.6 if i<2 else .7,mode='nearest') for i in range(3)]].T)
        print(s,'trajets',len(T)-n0,'ensembles',np.sort(np.bincount(l[d]))[::-1][:5])
    for f in('vie.bin','vie.json'):
        if not os.path.exists('ref/voies_av_'+f):shutil.copy('site/data/'+f,'ref/voies_av_'+f)
    j=json.load(open('ref/voies_av_vie.json'));bi=open('ref/voies_av_vie.bin','rb').read();o=len(bi)//6;tr=lambda x,yy:((x*cg+yy*sg)*k,(x*sg-yy*cg)*k)
    def ajoute(X,h,Yy):
        global bi,o
        a,b=tr(X,Yy);c0=[int(round(np.mean(q))) for q in(a,b)];v=np.c_[(a-c0[0])*25,h*100,(b-c0[1])*25].round();assert np.abs(v).max()<32767,'hors format';v=v.astype('<i2');bi+=v.tobytes();r=[o,len(v)];o+=len(v);return r,c0
    for t in T:t=t[np.r_[0:len(t)-1:2,len(t)-1]];r,c0=ajoute(t[:,0],t[:,2],t[:,1]);j['pieds'].append(r+c0)
    i=0;ga=0
    for r in J['R']:
        n=len(r['p']);h=nn(M['R'][i:i+n]);i+=n;q=np.array(r['p']);v=np.array(r['v']);m=~np.isfinite(h);lb,c=nd.label(m)
        for z in range(1,c+1): # une gêne trop longue coupe l'itinéraire : on garde le plus long morceau
            f=np.flatnonzero(lb==z)
            if len(f)>9:print('coupé sur',2*len(f),'m vers',q[f[0]][:2].round(),end=' ; ');m[f]=False;h[f]=np.inf
        gd,nb=nd.label(np.isfinite(h)|m);
        if not nb:continue
        g=gd==1+np.argmax(np.bincount(gd)[1:]);q,v,h,m=q[g],v[g],h[g],m[g]
        if len(q)<70:print('écarté');continue
        if m.any():h[m]=np.interp(np.flatnonzero(m),np.flatnonzero(~m),h[~m])
        h=nd.gaussian_filter1d(h,1.);r_,c0=ajoute(q[:,0],h,q[:,1]);j['routes'].append(r_+[[int(a*10) for a in v]]+c0);ga+=1
    nk=0
    for (x,yy,z,a),h in zip(J['K'],M['K']):
        if h is None:continue
        pe=(h[2]-h[1])/3.5
        if rng.random()<.5:a+=np.pi;pe=-pe
        p,q=tr(x,yy);p1,q1=tr(x+np.cos(a),yy+np.sin(a));j['parc']+=[round(p,2),round(sum(h)/3,2),round(q,2),round(float(np.arctan2(p1-p,q1-q)),3),round(float(np.arctan(pe)),3)];nk+=1
    open('site/data/vie.bin','wb').write(bi);json.dump(j,open('site/data/vie.json','w'),separators=(',',':'));print('\ntrajets',len(T),'itinéraires',ga,'/',len(J['R']),'garées',nk,'vie.bin',len(bi)//1024,'ko, vie.json',os.path.getsize('site/data/vie.json')//1024,'ko')
