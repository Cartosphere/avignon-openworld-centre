"""Répertoire des lieux : objets nommés d'OpenStreetMap (ODbL) -> site/data/poi.json
Pour chacun : catégorie, position, point d'arrivée dégagé dans la rue la plus proche, en face de la façade.
ligne : [nom, catégorie, x, y, arrivée x, arrivée y, sol visé, article Wikipédia ou 0]"""
import json,pickle,re,sys,unicodedata,numpy as np
from shapely.geometry import Polygon,Point,LineString,box
from shapely.ops import nearest_points
from shapely import STRtree,prepare,contains_xy
from pyproj import Transformer
TR=Transformer.from_crs(4326,2154,always_xy=True);SEC=[('',0,0,350),('gare/',-50,-742,392),('est/',734,-350,392)]
B=[];ZM=[]
for d,ox,oy,h in SEC:
    M=np.load(d+'data/mnt.npy');J=pickle.load(open(d+'data/bat.pkl','rb'))
    for b in J:
        P=Polygon(np.array(b['P'].exterior.coords)[:,:2]+(ox,oy)).buffer(0)
        if P.area>4:B.append((P,float(np.mean(b['sol'][0]))))
G=[p for p,_ in B];ST=STRtree(G);print('bâtiments',len(B))
zone=[box(ox-h,oy-h,ox+h,oy+h) for _,ox,oy,h in SEC]
def dedans(x,y,m=6):return any(z.bounds[0]+m<x<z.bounds[2]-m and z.bounds[1]+m<y<z.bounds[3]-m for z in zone)
# rues praticables à pied, échantillonnées
RUE=[];NR={}
for d in('data/','gare/data/','est/data/'):
    j=json.load(open(d+'osm_rue.json',encoding='utf8'));E=j['elements'] if isinstance(j,dict) else j
    for e in E:
        t=e.get('tags') or {};hw=t.get('highway')
        if not hw or not e.get('geometry') or e['type']!='way' or hw in('steps','motorway','trunk','construction','corridor','platform') or t.get('indoor') or t.get('tunnel') in('yes','building_passage') or t.get('access')=='private' or t.get('layer','0').startswith('-'):continue
        x,y=TR.transform([p['lon'] for p in e['geometry'] if p],[p['lat'] for p in e['geometry'] if p]);c=np.c_[np.array(x)-845000,np.array(y)-6318600]
        if len(c)<2 or e['id'] in NR.get('_',()):continue
        NR.setdefault('_',set()).add(e['id']);l=LineString(c);RUE.append(l)
        if t.get('name') and hw not in('footway',) or t.get('name','').startswith(('Rue','Place','Impasse','Passage','Escalier','Cour')):NR.setdefault(t['name'],[]).append(l)
S=[]
for l in RUE:
    n=max(2,int(l.length/1.5));S+=[l.interpolate(q,True).coords[0] for q in np.linspace(0,1,n)]
S=np.unique(np.round(np.array(S),1),axis=0);S=S[[dedans(*q) for q in S]]
near=ST.query([Point(q) for q in S],'dwithin',.9);ok=np.ones(len(S),bool);ok[near[0]]=False;S=S[ok];print('points de rue libres',len(S))
def libre(a,b,sauf):
    l=LineString([a,b]);return all(i in sauf or l.intersection(G[i]).length<.3 for i in ST.query(l))
def sol(x,y):
    i=ST.nearest(Point(x,y));return round(B[i][1],1)
def arrivee(x,y,grand=False):
    p=Point(x,y);I=[i for i in ST.query(p) if G[i].contains(p)]
    if not I:
        i=int(ST.nearest(p));I=[i] if G[i].distance(p)<5 else []
    d=np.hypot(S[:,0]-x,S[:,1]-y)
    if I:
        g=G[I[0]];K=np.where(d<np.sqrt(g.area)+60)[0];best=None
        for k in K[np.argsort(d[K])][:260]:
            q=Point(S[k]);c=nearest_points(g.boundary,q)[0];dd=c.distance(q)
            if not 3.2<dd<34:continue
            # viser le point de façade le plus proche du nœud OSM
            v=nearest_points(g.boundary,p)[0] if g.contains(p) and g.area>500 else None
            f=np.array((c.x,c.y))
            if v is not None and np.hypot(v.x-f[0],v.y-f[1])<16 and libre(S[k],(v.x,v.y),I[:1]):f=np.array((v.x,v.y))
            ecart=np.hypot(f[0]-x,f[1]-y);n=abs(np.hypot(*(f-S[k]))-12)+.55*ecart
            if best is not None and n>=best[0]:continue
            if libre(S[k],f,I[:1]):best=(n,S[k],f)
        if best:return best[1],best[2]
        k=K[np.argsort(d[K])] if len(K) else ();k=[q for q in k if g.distance(Point(S[q]))>5]
        return (S[k[0]],np.array((x,y))) if len(k) else None # au-dessus des toits voisins
    K=np.argsort(np.abs(d-10))[:60]
    for k in K:
        if d[k]<40 and libre(S[k],(x,y),()):return S[k],np.array((x,y))
    return None
def belle(x,y):
    """grands édifices : l'endroit de la rue d'où l'on voit le plus de façade, à bonne distance"""
    p=Point(x,y);I=[i for i in ST.query(p) if G[i].contains(p)]
    if not I:
        i=int(ST.nearest(p));I=[i] if G[i].distance(p)<8 else []
    if not I:return None
    g=G[I[0]];e=g.exterior;n=max(8,int(e.length/2.5));F=np.array([e.interpolate((k+.5)/n,True).coords[0] for k in range(n)]);A=np.array([e.interpolate(k/n,True).coords[0] for k in range(n+1)])
    t=A[1:]-A[:-1];t/=np.maximum(np.hypot(*t.T),1e-6)[:,None];N=np.c_[t[:,1],-t[:,0]]*(1 if e.is_ccw else -1);d=np.hypot(S[:,0]-x,S[:,1]-y);K=np.where(d<np.sqrt(g.area)+45)[0]
    q=[g.distance(Point(S[k])) for k in K];K=[k for k,v in zip(K,q) if 6<v<30];K=K[::max(1,len(K)//70)];best=None
    for k in K:
        v=F-S[k];D=np.hypot(*v.T);c=-(v*N).sum(1)/np.maximum(D,1e-6);w=np.clip(c-.15,0,1)*np.exp(-((D-19)/17)**2)
        J=[j for j in np.argsort(-w)[:26] if w[j]>.04 and libre(S[k],F[j]+N[j]*.05,I[:1])]
        if not J:continue
        W=w[J];s=W.sum()
        if best is None or s>best[0]:m=(F[J]*W[:,None]).sum(0)/s;best=(s,S[k],F[J][np.argmin(np.hypot(*(F[J]-m).T))])
    return best and best[1:]
plat=lambda s:re.sub(r'[^a-z0-9]+',' ',unicodedata.normalize('NFD',s.lower().replace('œ','oe')).encode('ascii','ignore').decode()).strip()
R=json.load(open('data/lieux_osm.json',encoding='utf8')) # relevé des objets nommés
RESTE={'restaurant','cafe','bar','fast_food','pub','ice_cream','tea','juice'}
NON=re.compile(r'^(salle o?0?[ew]|salle 0|banc|toilet|poubelle|nouvelle|corbeille|accueil$|plan |panneau|le relais du|place de parking|amazon|photomaton|bouche|camera|avignon locators|reperes?|repère|cour de|theatre$|théatre municipal|centre historique|a$|b$|c$|d$|f$|\d+$|2$|statue$|gymnase|réfectoire|bâtiment (est|ouest|sud|central) du|bâtiment (général|technologique|côté)|arts appliqués|amphi|halle$|vins des|remparts d|rue |clocher|eglise saint-pierre|agence web|direction |centre de vacc|stationnement|tri postal|cd84|ccas|préfecture / b|3s$|avignon tourism|billets|capitainerie|inspection acad|établissement|calvaire|hôtel du 18s)',re.I)
def cat(r):
    t=r['t'];n=r['n'];a=t.get('amenity');to=t.get('tourism');h=t.get('historic');b=t.get('building')
    if NON.search(n):return None
    if a in RESTE:return 'table'
    if t.get('shop') or t.get('craft') or a in('pharmacy','marketplace') and n!="Halles d'Avignon":return 'boutique'
    if a in('social_facility','social_centre','clinic','doctors','dentist','childcare','kindergarten','dormitory','nightclub','bank','atm','driving_school','police') :return None
    if re.match(r'(église|eglise|chapelle|ancienne église|cathédrale|basilique|collégiale|temple|synagogue|cloître|couvent|carmel|tour et chapelle|ruines de la chapelle)',n,re.I) and to not in('hotel',):return 'culte'
    if to in('museum','gallery') or n in("Palais du Roure","Maison Jean Vilar","La manufacture") or a=='arts_centre':return 'musee' if a!='arts_centre' or 'onservatoire' in n or 'poésie' in n else 'scene'
    if a in('theatre','cinema'):return 'scene'
    if re.match(r'(porte |poterne |tour |reste des remparts)',n,re.I) and not t.get('public_transport'):return 'rempart'
    if to in('hotel','guest_house','hostel'):return 'dormir'
    if h in('building','castle','monument','tower','yes','ruins') or re.match(r"(hôtel|maison|maisons|immeuble) (de |d'|des |du |achard|lespinasse|et tour|théodore|louis|saurel|madon|casal|sainte)",n,re.I) and (b or h):
        return None if re.search(r'mobilit|intergén|chartreux|département|vins|diocés|culture',n,re.I) else 'hotel'
    if t.get('place')=='square' or t.get('leisure') in('park','garden') or to=='viewpoint':return 'place'
    if a in('university','college','school','library','language_school') or re.search(r'universit|bâtiment (nord|sud)$|pôle sportif|jacques-lecoq|maison de la culture|supérieur|temps libre',n,re.I):return 'etude'
    if a in('townhall','post_office','marketplace','archive','bus_station','ferry_terminal') or b in('train_station','public','commercial') or re.search(r'préfecture|département|chambre de|tourism|office de|mairie|maison des (mobilit|vins)|capitainerie',n,re.I):return 'service'
    return None
FIX={"Theatre des 3 raisins":"Théâtre des 3 raisins","Eglise Saint-Pierre":None,"Avignon-Centre":"Gare d'Avignon-Centre","UAPV, site Chabran":"Université, site Chabran","Bâtiment nord":"Université, bâtiment nord","Bâtiment sud":"Université, bâtiment sud","Chapelle des Pénitents gris":"Chapelle des Pénitents Gris","Chapelle des Pénitents noirs":"Chapelle des Pénitents Noirs","Avignon Université - Campus Hannah Arendt":"Université, campus Hannah-Arendt","Synagogue":"Synagogue d'Avignon","Maison de Forli, dite de la Reine Jeanne":"Maison de la Reine Jeanne","Vestiges Des Arcades Romaines":"Vestiges des arcades romaines","Reste des remparts":"Vestige des premiers remparts","Porte Saint Michel":"Porte Saint-Michel","Accueil":None,"Avignon Baroncelli":"La Poste, Baroncelli","Avignon Place Pie":"La Poste, place Pie","Avignon Portail Matheron":"La Poste, portail Matheron","Avignon Poste":"Gare routière, arrêt Avignon Poste","Avignon République":"La Poste, cours Kennedy","AVIGNON REPUBLIQUE MIGNARD":"La Poste, rue de la République","Mairie - Avignon":"Mairie annexe des Carmes","Préfecture (site historique)":"Préfecture, site historique","Pôle d'Echange Multimodal":"Pôle d'échange multimodal","Ecole internationale de théâtre Jacques-Lecoq":"École internationale de théâtre Jacques-Lecoq","Universite d'Avignon, Formation continue":"Université, formation continue","Bourse du travail CGT (théâtre de la)":"Théâtre de la Bourse du travail","La Salle Avignon Site Campus":"La Salle Avignon, site Campus","Université":None,"Chapelle de la visitation":"Chapelle de la Visitation","Chapelle des franciscains":"Chapelle des Franciscains","Chapelle des Pénitents blancs":"Chapelle des Pénitents Blancs","Chapelle Notre-Dame-de-conversion":"Chapelle Notre-Dame-de-Conversion","Musée Lapidaire":"Musée lapidaire","Champ De Lavande":None,"Théâtre  la Nouvelle Étincelle":"Théâtre la Nouvelle Étincelle"}
L={};manque=[];ORD=dict(rempart=0,culte=1,musee=2,hotel=3,place=4,etude=5,service=6,scene=7,dormir=8,table=9,boutique=10)
for r in sorted(R.values(),key=lambda r:(-('wikipedia' in r['t']),-r['k'])):
    c=cat(r);n=FIX.get(r['n'],r['n'])
    if not c or not n or not dedans(r['x'],r['y']):continue
    n=re.sub(r'\s+',' ',n).strip();k=plat(n)
    if k in L and np.hypot(L[k][2]-r['x'],L[k][3]-r['y'])<140:
        if ORD[c]<ORD[L[k][1]]:L[k][1]=c
        continue
    a=(belle(r['x'],r['y']) if r['k']>2 and c in('culte','musee','hotel','etude','service','rempart') or c=='culte' else None) or arrivee(r['x'],r['y'])
    if n=='Musée du Petit Palais':a=np.array((12.5,70.5)),np.array((-5.9,115.2)) # façade sud, depuis la place : l'arrière est un mur aveugle
    if a is None:manque.append((n,c));continue
    w=r['t'].get('wikipedia','').replace('fr: ','fr:');w=w[3:] if w.startswith('fr:') else 0
    if k in L:k+=' 2'
    L[k]=[n,c,*np.round(a[1],1).tolist(),*np.round(a[0],1).tolist(),sol(*a[1]),w]
nl=len(L)
for n,ls in NR.items(): # rues : au milieu, regard dans l'axe
    if n=='_' or plat(n) in L or NON.search(n) and not n.lower().startswith('rue '):continue
    l=max(ls,key=lambda q:q.length);T=sum(q.length for q in ls)
    if T<14:continue
    for q in(.5,.35,.65,.2,.8):
        p=np.array(l.interpolate(q,True).coords[0]);v=np.array(l.interpolate(min(l.length,q*l.length+14)).coords[0])
        if np.hypot(*(v-p))<3:v=np.array(l.interpolate(max(0,q*l.length-14)).coords[0])
        if dedans(*p,10) and np.hypot(*(v-p))>2 and not any(G[i].distance(Point(p))<.7 for i in ST.query(Point(p).buffer(1))) :
            L[plat(n)]=[n,'place' if n.startswith(('Place','Square','Placette','Plan ','Jardin')) else 'rue',*np.round(v,1).tolist(),*np.round(p,1).tolist(),sol(*p),0];break
X=sorted(L.values(),key=lambda l:plat(re.sub(r"^(le |la |les |l'|l’)",'',l[0],flags=re.I)))
json.dump(X,open('site/data/poi.json','w',encoding='utf8'),ensure_ascii=False,separators=(',',':'))
import collections;print(len(X),'lieux',collections.Counter(l[1] for l in X),'sans arrivée',len(manque),manque[:40]);import os;print(os.path.getsize('site/data/poi.json'))
for c in('culte','musee','rempart','hotel','place','etude','service','scene'):print(c,'; '.join(l[0] for l in X if l[1]==c))
