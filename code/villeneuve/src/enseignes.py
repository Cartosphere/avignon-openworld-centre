"""Commerces réels (OpenStreetMap, ODbL) rattachés à leur façade : nom, largeur de vitrine, enseigne. Aucun logo : le nom seul, en lettres neutres."""
import json,numpy as np,shapely,os,re,unicodedata
from shapely import STRtree
from pyproj import Transformer
VIT={'restaurant','cafe','bar','pub','fast_food','ice_cream','bank','pharmacy','post_office','bureau_de_change','nightclub'}
MUR={'theatre','cinema','hotel','guest_house','library','arts_centre'} # pas de vitrine : lettres sur le mur
OFF={'estate_agent','insurance','travel_agent','employment_agency','telecommunication'}
GEN=dict(tobacco='Tabac',pharmacy='Pharmacie',bakery='Boulangerie',butcher='Boucherie',hairdresser='Coiffure',laundry='Laverie',florist='Fleurs',newsagent='Presse',optician='Opticien',shoe_repair='Cordonnerie') # commerce sans nom dans OSM : son métier
VUS=[dict(nom='Violette',g='pastry',p=(147.1,-2.6),ens=[.19,.20,.215])] # Fotoshi, @jlzimmermann, CC BY 4.0 (consultée)
norme=lambda s:re.sub(r'[^a-z0-9]','',unicodedata.normalize('NFD',s.lower()))
def genre(t):
    """(famille, vitrine ?) ou None ; ni locaux vides, ni professions libérales, ni œuvres ou lieux de culte"""
    if any(k.startswith(('disused','abandoned','was:')) for k in t) and not t.get('shop'):return None
    s=t.get('shop')
    if s:return None if s in('vacant','no') else (s,True)
    a=t.get('amenity')
    if a in VIT:return a,True
    if a in MUR:return a,False
    if t.get('tourism') in('hotel','guest_house','gallery'):return t['tourism'],t['tourism']=='gallery'
    if t.get('office') in OFF:return t['office'],True
def lire(org):
    T=Transformer.from_crs(4326,2154,always_xy=True);E={}
    for f in('osm_rue','osm'):
        d=json.load(open(f'data/{f}.json',encoding='utf8'));d=d if isinstance(d,list) else d.get('elements',[])
        for e in d:
            t=e.get('tags',{});g=genre(t);n=(t.get('name') or t.get('brand') or (GEN.get(g[0]) if g else '') or '').strip()
            if not g or not re.search(r'\w',n) or len(n)>38:continue
            try:
                if float(str(t.get('level','0')).split(';')[0].split(',')[0])>=1:continue
            except ValueError:pass
            if 'lon' in e:lo,la=e['lon'],e['lat']
            elif 'center' in e:lo,la=e['center']['lon'],e['center']['lat']
            elif e.get('geometry'):lo,la=(np.mean([p[k] for p in e['geometry']]) for k in('lon','lat'))
            else:continue
            x,y=T.transform(lo,la);E.setdefault((e['type'],e['id']),dict(nom=n,g=g[0],vit=g[1],p=np.array([x-org[0],y-org[1]]),rue=t.get('addr:street') or t.get('contact:street') or '',noeud=e['type']=='node'))
    R=[]
    for e in sorted(E.values(),key=lambda e:not e['noeud']): # le même lieu est parfois saisi deux fois (point et bâtiment)
        if all(norme(e['nom'])!=norme(q['nom']) or np.hypot(*(e['p']-q['p']))>25 for q in R):R.append(e)
    for e in VUS: # devantures constatées sur photo, sans mur attribué par le relevé
        if all(norme(e['nom'])!=norme(q['nom']) or np.hypot(*(np.array(e['p'])-q['p']))>40 for q in R):R.append(dict(e,p=np.array(e['p']),vit=True,rue='',noeud=True))
    return R
def attribue(E,W,B,ok,voies):
    """chaque lieu -> mur sur rue le plus proche (même bâtiment, puis même rue de préférence) ; puis partage de la largeur du mur"""
    tb=STRtree([b['P'] for b in B]);tv=STRtree([g for g,_ in voies]);par={}
    for i,w in enumerate(W):par.setdefault(w['b'],[]).append(i)
    ou={};rue={}
    def bon(i):
        if i not in ou:ou[i]=bool(W[i]['vis'] and W[i]['L']>=2.2 and ok(W[i]))
        return ou[i]
    def nr(i):
        if i not in rue:
            w=W[i];q=shapely.Point((w['a']+w['c'])/2+w['N']*2);j=tv.query(q.buffer(14));rue[i]={norme(voies[k][1]) for k in j if voies[k][0].distance(q)<14}
        return rue[i]
    C={};perdu=[]
    for e in E:
        p=shapely.Point(e['p']);best=None
        for b in tb.query(p.buffer(14)):
            db=B[b]['P'].distance(p)
            if db>12:continue
            for i in par.get(b,[]):
                w=W[i];u=(w['c']-w['a'])/w['L'];x=float((e['p']-w['a'])@u);d=float(np.hypot(*(e['p']-w['a']-u*np.clip(x,0,w['L']))))
                s=d+(0 if db==0 else 2+db)+(7 if e['rue'] and norme(e['rue']) not in nr(i) else 0)+max(0,3.2-w['L'])*1.5
                if d<22 and (best is None or s<best[0]) and bon(i):best=(s,i,float(np.clip(x,0,w['L'])))
        if best is None or best[0]>24:perdu.append(e['nom']);continue
        C.setdefault(best[1],[]).append(dict(e,x=best[2]))
    for i,q in C.items():
        L=W[i]['L'];q.sort(key=lambda e:e['x']);m=max(1,int((L-.3)//2.3))
        for e in q[m:]:perdu.append(e['nom'])
        del q[m:];n=len(q);X=np.array([e['x'] for e in q]);lar=min(5.2,(L-.3)/n)
        lo,hi=.15+lar/2,L-.15-lar/2;X=np.clip(X,lo,max(lo,hi))
        for _ in range(60):
            for k in range(n-1):
                r=lar-(X[k+1]-X[k])
                if r>0:X[k]-=r/2;X[k+1]+=r/2
            X=np.clip(X,lo,max(lo,hi))
        for e,x in zip(q,X):e['x0'],e['x1']=float(x-lar/2),float(x+lar/2)
    return C,perdu
def plaques(W,ok,voies):
    """noms de rues : une plaque au premier angle de chaque côté, aux carrefours des voies nommées"""
    from collections import defaultdict
    N=defaultdict(set)
    for g,n in voies:
        for p in g.coords:N[tuple(np.round(p[:2],1))].add(n)
    J=[(np.array(p),s) for p,s in N.items() if len(s)>1];M=np.array([(w['a']+w['c'])/2 for w in W]);P={};nb=0;vu=set()
    tv=STRtree([g for g,_ in voies])
    for p,s in J:
        for i in np.where(np.hypot(*(M-p).T)<30)[0]:
            w=W[i]
            if w['L']<1.6 or not w['vis']:continue
            m=(w['a']+w['c'])/2+w['N']*1.5;q=shapely.Point(m);j=[k for k in tv.query(q.buffer(12)) if voies[k][0].distance(q)<12]
            if not j:continue
            k=min(j,key=lambda k:voies[k][0].distance(q));n=voies[k][1]
            if n not in s:continue
            for x,e in((.55,w['a']),(w['L']-.55,w['c'])):
                d=np.hypot(*(e-p))
                if d<17:
                    v=voies[k][0].interpolate(voies[k][0].project(q));cote=np.sign((np.array(v.coords[0][:2])-m)@w['N']);c=(n,tuple(p),round(float(np.arctan2(w['N'][1],w['N'][0]))*2))
                    P.setdefault(c,[]).append((d,int(i),float(x),n))
    R={}
    D=defaultdict(list)
    for c,l in sorted(P.items(),key=lambda t:min(t[1])[0]):
        for d,i,x,n in sorted(l):
            w=W[i];q=w['a']+(w['c']-w['a'])/w['L']*x
            if any(np.hypot(*(q-o))<22 for o in D[n]):break
            if ok(w):D[n].append(q);R.setdefault(i,{})[n]=x;break
    return {i:[(x,n) for n,x in d.items()] for i,d in R.items()}

def cale_stores(INST,SIG):
    if not any(q['fond'] and q['g'] in VIT for q in SIG):return
    """stores bannes : sous le bandeau du commerce réel et à sa largeur ; un store sans commerce à proximité reste où il est"""
    K=[q for q in SIG if q['fond'] and q['g'] in VIT];P=np.array([q['p'] for q in K]);N=np.array([[np.cos(q['an']),np.sin(q['an'])] for q in K]);T=np.array([q['p'][:2] for q in SIG if q['g']!='plaque']);pris=set();n=[0,0]
    for k in[k for k in INST if k.startswith('store_')]:
        o=[]
        for q in INST[k]:
            d=np.hypot(P[:,0]-q[0],P[:,1]-q[1])+9*(N@[np.cos(q[3]),np.sin(q[3])]<.9);i=int(np.argmin(d))
            if d[i]<6.5 and i not in pris:
                pris.add(i);c=K[i];sz=.55;o.append((float(P[i,0]-N[i,0]*.2),float(P[i,1]-N[i,1]*.2),float(P[i,2]-c['h']/2-.52*sz),c['an'],1.,(c['l']-.1)/4.1,sz,*q[7:]));n[0]+=1
            elif np.hypot(T[:,0]-q[0],T[:,1]-q[1]).min()<4.5:n[1]+=1
            else:o.append(q)
        INST[k]=o
    print('stores calés',n[0],'retirés',n[1])
