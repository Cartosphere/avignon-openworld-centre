"""Composition du sol rue par rue : profil (chaussée, bords, filets, caniveau) croisé entre OSM, photos Panoramax et orthophoto IGN.
usage : revet.py centre|gare   -> <sortie>/profil.png (R profil, G distance à l'axe, B distance signée au bord de chaussée) et pave.png mis à jour"""
import os,json,sys,pickle,numpy as np,cv2,re
from pyproj import Transformer
from shapely.geometry import LineString,Polygon,Point,box
from shapely.ops import unary_union
from shapely import STRtree,get_parts
from scipy import ndimage as nd
S=sys.argv[1];C=S=='centre';Es=S=='est';D='data/' if C else S+'/data/';O=(os.environ.get('COUTURE','')+S+'/' if os.environ.get('COUTURE') else 'site/data/' if C else 'site/data/'+S+'/');X0,Y0,H=(845000,6318600,352) if C else (845734,6318250,394) if Es else dict(ouest=(844258,6318550,394),sudest=(845734,6317466,394),lyon=(846518,6318250,394),sudouest=(844166,6317766,394),ile=(845042,6319342,394),villeneuve=(844258,6319334,394),ligne=(845734,6319034,394))[S] if S in('ouest','sudest','lyon','sudouest','ile','villeneuve','ligne') else (844950,6317858,394);PM=4;N=2*H*PM
TR=Transformer.from_crs(4326,2154,always_xy=True)
# ---- profils : matière centrale, matière des bords, largeur du filet de pierre (m), caniveau axial (0 non, 1 pierre), bandes sombres (pas m, largeur m)
# matières : 1 enrobé 2 pavés 3 dalles 4 calade 5 stabilisé 6 béton désactivé 7 dalles blondes polies 9 damier noir et blanc
P={1:('enrobé, trottoirs clairs',1,6,.28,0,0,0),2:('enrobé, trottoirs en dalles',1,3,.30,0,0,0),3:('ruelle en enrobé, bords en pierre',1,3,.34,0,0,0),4:('enrobé à caniveau central',1,6,.0,1,0,0),5:('enrobé entre deux bandes de pierre',1,6,.32,0,0,0),6:('pavés entre deux trottoirs de dalles',2,3,.26,0,0,0),7:('pavés de façade à façade',2,3,.24,0,0,0),8:('dalles blondes à bandes sombres',7,7,0,0,4.6,.36),9:('dalles blondes',7,7,0,0,0,0),10:('béton désactivé à bandes de pierre',6,6,.30,0,0,0),11:('calade',4,3,.26,0,0,0),12:('boulevard en enrobé',1,1,.0,0,0,0),13:('grand axe : enrobé, dalles',1,3,.30,0,0,0),14:('damier de la place Crillon',9,9,0,0,0,0),15:('grande voie urbaine, bordure et trottoir en enrobé',1,1,.2,0,0,0),16:('petits pavés bruns de mur à mur, rue des Teinturiers',2,2,0,0,0,0)}
# ---- lecture des photos d'octobre 2024 : (rue, revêtement OSM ou * pour tous) -> profil
V='''Montée Jean XXIII|*|7;Montée Paul Puaux|*|7;Passage Agricol Moureau|*|3;Passage Panier Fleuri|*|7;Place Carnot|*|10;Place Crillon|*|14;Place Daniel Sorano|*|7;Place Georges Pompidou|*|1;Place Henri Manguin|asphalt|3;Place Jérusalem|asphalt|1;Place Jérusalem|paving_stones|10;Place Louis le Cardonnel|*|9;Place Pie|asphalt|1;Place Pie|*|10;Place Puits des Boeufs|sett|7;Place Puits des Boeufs|*|9;Place Saint-Jean le Vieux|*|10;Place de l'Amirande|*|7;Place de l'Horloge|sett|6;Place des Châtaignes|*|11;Place du Change|*|8;Pont Édouard Daladier|*|12;Porte de l'Oulle|*|6;Porte du Rhône|*|1;Rue Armand de Pontmartin|*|3;Rue Bernheim Lyon|sett|7;Rue Bernheim Lyon|*|9;Rue Bertrand|*|3;Rue Carnot|asphalt|5;Rue Carnot|*|9;Rue Chiron|*|7;Rue Corderie|asphalt|1;Rue Corderie|*|10;Rue Favart|*|1;Rue Ferruce|*|3;Rue Florence|*|1;Rue Folco de Baroncelli|*|6;Rue Félicien David|sett|7;Rue Félicien David|*|1;Rue Félix Gras|*|3;Rue Galante|*|6;Rue Grande-Fusterie|*|2;Rue Gérard Philipe|*|7;Rue Jean Vilar|*|6;Rue Joseph Vernet|asphalt|2;Rue Joseph Vernet|*|6;Rue Molière|*|1;Rue Petite Fusterie|*|2;Rue Petite Saunerie|*|3;Rue Peyrolerie|*|7;Rue Racine|*|1;Rue Saint-Agricol|*|2;Rue Saint-Jean le Vieux|*|10;Rue Saint-Étienne|*|3;Rue Sainte-Catherine|*|1;Rue de Mons|unhewn_cobblestone|3;Rue de Mons|*|9;Rue de Pont|*|3;Rue de la Balance|*|2;Rue de la Banasterie|*|1;Rue de la Bancasse|sett|9;Rue de la Bancasse|*|10;Rue de la Bouquerie|*|1;Rue de la Croix|*|4;Rue de la Monnaie|asphalt|1;Rue de la Monnaie|*|7;Rue de la Peyrolerie|*|7;Rue de la Rappe|*|8;Rue de la République|*|13;Rue des Escaliers Sainte-Anne|asphalt|1;Rue des Fourbisseurs|*|8;Rue des Grottes|*|1;Rue des Marchands|*|8;Rue des Trois Colombes|*|4;Rue du Change|*|9;Rue du Four|*|3;Rue du Gal|*|3;Rue du Limas|*|2;Rue du Petit Change|*|9;Rue du Puit de la Reille|*|3;Rue du Rempart de l'Oulle|*|1;Rue du Rempart de la Ligne|*|1;Rue du Rempart du Rhône|*|1;Rue du Vice Légat|*|7;Avenue Maréchal de Lattre de Tassigny|concrete|10;Avenue Monclar|*|12;Avenue du 7e Génie|*|12;Boulevard Raspail|*|12;Cours Jean Jaurès|*|13;Cours du Président Kennedy|*|12;Espace Jean Alesi|*|1;Place Jean Jaurès|*|13;Place Plan de Lunel|*|7;Place de Plan de Lunel|*|7;Place Saint-Didier|*|10;Place de la Principale|*|7;Place des Corps Saints|asphalt|5;Place des Corps Saints|concrete|10;Place des Corps Saints|*|7;Place des Études|*|3;Porte Saint Michel|asphalt|12;Porte Saint Michel|*|10;Porte Saint-Michel|*|10;Porte de la République|*|12;Rue Agricol Perdiguier|*|3;Rue Artaud|*|1;Rue Basile|*|3;Rue Bouquerie|stone|6;Rue Bouquerie|*|3;Rue Boussingault|*|3;Rue Collège de la Croix|*|3;Rue Dorée|*|3;Rue Figuière|*|10;Rue Grivolas|asphalt|5;Rue Grivolas|*|10;Rue Henri Fabre|*|5;Rue Lanterne|*|4;Rue Noël Antoine Biret|*|5;Rue Paul Manivet|*|1;Rue Petite Meuse|*|1;Rue Piot|*|10;Rue Pourquery de Boisserin|*|1;Rue Prévôt|*|10;Rue Pétramale|*|1;Rue Rouge|*|8;Rue Saint-Charles|asphalt|1;Rue Saint-Charles|*|6;Rue Saint-Michel|*|5;Rue Théodore Aubanel|*|3;Rue Théophile Gauthier|*|5;Rue Viala|asphalt|1;Rue Viala|*|7;Rue Victor Hugo|*|1;Rue Violette|*|10;Rue d'Annanelle|*|1;Rue de l'Olivier|*|5;Rue de la Bonneterie|paving_stones|9;Rue de la Bonneterie|*|10;Rue de la Masse|*|3;Rue de la Petite Calade|asphalt|3;Rue de la Petite Calade|*|7;Rue de la Petite Meuse|*|10;Rue de la Porte Évêque|*|3;Rue de la Principale|sett|7;Rue de la Principale|*|10;Rue de la Saraillerie|*|7;Rue des Lices|*|1;Rue des Trois Faucons|*|10;Rue des Études|*|3;Rue du Collège d'Annecy|*|3;Rue du Crucifix|*|4;Rue du Laboureur|*|10;Rue du Petit Paradis|*|10;Rue du Portail Bienson|*|3;Rue du Portail Boquier|*|1;Rue du Portail Magnanen|*|1;Rue du Roi René|asphalt|4;Rue du Roi René|sett|7;Rue du Roi René|*|10;Rue du Vieux Sextier|*|8'''
VU={}
for l in V.replace('\n','').split(';'):n,s,p=l.split('|');VU[(n,s)]=int(p)
IDS={504459688:5,27581409:7}
J=json.load(open('revet/lot.json',encoding='utf8'))
for j,o in enumerate(J): # rue Mignard : la moitié est refaite en dalles
    if o['nom']=='Rue Mignard':IDS[o['id']]=3 if j==226 else 9
GRAND={'primary','primary_link','secondary','tertiary','tertiary_link'};ROUTE=GRAND|{'residential','unclassified','living_street','service'};LG=dict(primary=7.,primary_link=4.5,secondary=6.5,tertiary=5.5,tertiary_link=4,residential=3.6,unclassified=3.6,living_street=3.1,service=3.)
DUR={None,'asphalt'}
def profil(e,t):
    n,s,h=t.get('name',''),t.get('surface'),t['highway']
    if e['id'] in IDS:return IDS[e['id']],'photo'
    for k in((n,s),(n,'*')):
        if k in VU:return VU[k],'photo'
    if h in GRAND or 'oulevard' in n or 'Quai' in n:return 12,'OSM'
    if h=='service':return (12,'OSM') if s in DUR else ({'sett':7,'concrete':10,'paving_stones':9,'unhewn_cobblestone':11}.get(s,0),'OSM')
    if h in('living_street','residential','unclassified','pedestrian') and s in DUR:return (3 if s or h!='pedestrian' else 9),'OSM'
    return {'sett':7,'paving_stones':9,'stone':7,'concrete':10,'concrete:plates':10,'paved':10,'unhewn_cobblestone':11,'cobblestone':11}.get(s,0),'OSM'
from shapely import affinity
D2,dx,dy=('gare/data/',-50,-742) if C else ('data/',-734,350) if Es else ('data/',50,742) # l'autre secteur, pour que la couture ne coupe aucune chaussée
NV=dict(centre=(0,0),gare=(-50,-742),est=(734,-350),ouest=(-742,-50),sudest=(734,-1134),lyon=(1518,-350),sudouest=(-834,-834),ile=(42,742),villeneuve=(-742,734),ligne=(734,434));VO=[('data/' if k_=='centre' else k_+'/data/',*o_) for k_,o_ in NV.items()]
CT=S in('sudest','lyon','sudouest','ile','villeneuve','ligne') or bool(os.environ.get('COUTURE')) # COUTURE=dossier : les anciens secteurs avec tous leurs voisins, pour n'en reprendre que les bords
VO=[(d_,a_-NV[S][0],b_-NV[S][1]) for d_,a_,b_ in VO if 0<max(abs(a_-NV[S][0]),abs(b_-NV[S][1]))<900] if CT else [(D2,dx,dy)]
E=json.load(open(D+'osm_rue.json',encoding='utf8'));_i={(e['type'],e['id']) for e in E};E+=list({(e['type'],e['id']):e for d_,_,_ in VO for e in json.load(open(d_+'osm_rue.json',encoding='utf8')) if (e['type'],e['id']) not in _i}.values());B=pickle.load(open(D+'bat.pkl','rb'));R=pickle.load(open(D+'rue.pkl','rb'));_z=box(-H-20,-H-20,H+20,H+20);bat=[b['P'].buffer(0) for b in B];_u=unary_union(bat);bat+=[g for b in pickle.load(open(D2+'bat.pkl','rb')) for g in[affinity.translate(b['P'].buffer(0),dx,dy)] if g.intersects(_z) and g.intersection(_u).area<.5*g.area];tb=STRtree(bat);CAR=box(-H,-H,H,H)
px=lambda q:np.c_[(np.asarray(q)[:,0]+H)*PM*16,(H-np.asarray(q)[:,1])*PM*16].round().astype('i4')
def xy(e):g=np.array([[p['lon'],p['lat']] for p in e['geometry'] if p]);x,y=TR.transform(g[:,0],g[:,1]);return np.c_[x-X0,y-Y0]
def facade(p,v,m=12.):
    r=LineString([p,p+v*m]);d=m
    for i in tb.query(r):
        g=bat[i].intersection(r)
        if not g.is_empty:d=min(d,Point(p).distance(g))
    return d
ID=np.zeros((N,N),'u1');SC=np.full((N,N),1e9,'f4');AX=np.full((N,N),1e9,'f4');AN=np.zeros((N,N),'f4');U=np.zeros((N,N),'u1');RT=[ID.copy(),SC.copy(),AX.copy(),AN.copy()];TXT=[];aires=np.zeros((N,N),'u1');bilan={}
_c2=unary_union([affinity.translate(pickle.load(open(d_+'rue.pkl','rb'))['ch'],a_,b_).intersection(box(-H-20,-H-20,H+20,H+20)) for d_,a_,b_ in VO]);_cu=R['ch'].union(_c2.intersection(_z));_y=-347 if C else 395;_co=_cu.buffer(4.5,join_style=2).buffer(-4.5,join_style=2).intersection(box(-H-20,-H-20,H+20,H+20).difference(box(11-H,11-H,H-11,H-11)) if CT else box(-401,-H-20,-383,H+20) if Es else box(-H-20,_y-9,H+20,_y+9));_co=_co.union(_cu.buffer(1.6,join_style=2).buffer(-1.6,join_style=2)) if S=='ligne' else _co;CH=_cu.union(_co);cm=np.zeros((N,N),'u1')
def rempli(m,g,v=1):
    for q in get_parts(g):
        if q.geom_type!='Polygon' or q.is_empty:continue
        t=np.zeros((N,N),'u1');cv2.fillPoly(t,[px(r.coords) for r in[q.exterior,*q.interiors]],1,cv2.LINE_8,4);m[t>0]=v
force=np.load(D+'force.npy') if __import__('os').path.exists(D+'force.npy') else np.zeros((N,N),'u1')
A=[];PO=[];VOI=[];ANG={};e_id=lambda q:tuple(q[0])
for e in E:
    t=e.get('tags',{})
    if e['type']!='way' or 'highway' not in t or (t.get('tunnel') and not(S=='ligne' and t['tunnel']=='building_passage')) or t.get('bridge') or len(e.get('geometry',[]))<2:continue
    h=t['highway'];q=xy(e)
    if not LineString(q).intersects(CAR):continue
    p,src=profil(e,t)
    if not p:continue
    if t.get('area')=='yes' and len(q)>3:A.append((p,q,t,src));continue
    if h in('footway','path','cycleway','steps','corridor','platform','track'):continue # portés par la rue ou la place voisine
    A.append((p,q,t,src))
gx,gy=(np.arange(N)+.5)/PM-H,H-(np.arange(N)+.5)/PM
for p,q,t,src in A:
    if t.get('area')=='yes':
        m=np.zeros((N,N),'u1');cv2.fillPoly(m,[px(q)],1,cv2.LINE_8,4);w=m>0;ID[w]=p;aires[w]=p;k=cv2.minAreaRect(q.astype('f4'));an=np.radians(-k[2] if False else k[2])%np.pi;AN[w]=an;continue
for p,q,t,src in A:
    if t.get('area')=='yes':continue
    h=t['highway'];n=t.get('name','');l=LineString(q);dur=t.get('surface') in DUR and h in ROUTE and h!='service';L=l.length;bilan.setdefault((p,src),[0,set()]);bilan[(p,src)][0]+=L;bilan[(p,src)][1].add(n or str(h))
    s=np.arange(0,L+.01,min(1.5,L));c=np.array([l.interpolate(x).coords[0][:2] for x in s]);d=np.gradient(c,axis=0) if len(c)>1 else np.array([[1.,0]]);d/=np.maximum(np.hypot(*d.T),1e-6)[:,None];v=np.c_[-d[:,1],d[:,0]]
    if not(np.abs(c).max(1)<H+15).any():continue
    g=np.array([facade(a,b) for a,b in zip(c,v)]);r=np.array([facade(a,-b) for a,b in zip(c,v)]);k=min(len(g),15)|1;g=nd.median_filter(g,k,mode='nearest');r=nd.median_filter(r,k,mode='nearest')
    if dur or h in GRAND:
        w=np.full(len(c),(6.4 if p==13 else LG[h])/2);m=c
        try:w[:]=float(t.get('width',''))/2 if p!=13 else 3.2
        except ValueError:pass
    else: # rue sans trottoir relevé : chaussée calée entre les deux façades
        etroit=(g+r)<15;m=np.where(etroit[:,None],c+v*((g-r)/2)[:,None],c);W=np.where(etroit,(g+r)/2,7.);w={6:np.minimum(1.7,W-.8),7:np.where(W<4.5,W-.5,2.6),10:np.minimum(1.7,W-.7),11:W-.45,8:W,9:W,5:np.minimum(1.5,W-.6),3:W-.35,4:W}.get(p,np.minimum(W-.4,2.2));w=np.maximum(w,.8);m=np.c_[nd.gaussian_filter1d(m[:,0],2,mode='nearest'),nd.gaussian_filter1d(m[:,1],2,mode='nearest')] if len(m)>5 else m;w=nd.gaussian_filter1d(w,2,mode='nearest')
        a_=np.r_[m+v*w[:,None],(m-v*w[:,None])[::-1]];po=Polygon(a_).buffer(0);PO.append(po.intersection(CAR));p==6 and VOI.append(po)
    ray=9. if h in('pedestrian','living_street') else (float(w.max())+(9 if p==13 else 4.));
    sg=np.diff(m,axis=0);th=np.arctan2(sg[:,1],sg[:,0]);th=np.unwrap(th);An=th.copy();i0=0
    for i in range(1,len(th)+1):
        if i==len(th) or abs(th[i]-np.median(th[i0:i]))>np.radians(14):
            q_=np.average(th[i0:i],weights=np.hypot(*sg[i0:i].T)+1e-6)%np.pi;kk=min(ANG.setdefault(n or e_id(q),[]),key=lambda o:abs((o-q_+np.pi/2)%np.pi-np.pi/2),default=None)
            if kk is not None and abs((kk-q_+np.pi/2)%np.pi-np.pi/2)<np.radians(9):q_=kk
            else:ANG[n or e_id(q)].append(q_)
            An[i0:i]=q_;i0=i
    for a,b,wa,wb,an_ in zip(m[:-1],m[1:],w[:-1],w[1:],An):
        ll=np.hypot(*(b-a))
        if ll<.05:continue
        x0,x1=np.searchsorted(gx,[min(a[0],b[0])-ray,max(a[0],b[0])+ray]);y0,y1=N-np.searchsorted(gy[::-1],[max(a[1],b[1])+ray,min(a[1],b[1])-ray])
        if x1<=x0 or y1<=y0:continue
        X,Y=np.meshgrid(gx[x0:x1],gy[y0:y1]);u=(b-a)/ll;z=np.clip((X-a[0])*u[0]+(Y-a[1])*u[1],0,ll);dd=np.hypot(X-a[0]-z*u[0],Y-a[1]-z*u[1]);sl=np.copysign(dd,(X-a[0])*-u[1]+(Y-a[1])*u[0]);ww=wa+(wb-wa)*z/ll;sc=dd-ww;k=(slice(y0,y1),slice(x0,x1));ar=aires[k];ok=(sc<SC[k])&(dd<ray)&((ar==0)|((sc<.2)&(ar!=p)&(p not in(8,9,10))))
        SC[k][ok]=sc[ok];ID[k][ok]=p;AX[k][ok]=sl[ok];AN[k][ok]=an_
        if dur or h in GRAND: # la chaussée bordée de trottoirs n'appartient qu'à sa propre rue
            ok=(sc<RT[1][k])&(dd<ray);RT[1][k][ok]=sc[ok];RT[0][k][ok]=p;RT[2][k][ok]=sl[ok];RT[3][k][ok]=an_
# une chaussée voisine l'emporte sur son emprise relevée
K=4;PO=[unary_union([g for g in PO if not g.is_empty]).buffer(1.5).buffer(-1.5).difference(unary_union(bat)),CH.intersection(CAR)];GE=[g for o in PO for g in get_parts(o) if g.geom_type=='Polygon' and not g.is_empty];te=STRtree(GE);e_=np.zeros((N,N),'f4');Tt=N//4;mg=16
def tuile(ij):
    i,j=ij;y0,y1,x0,x1=max(0,i*Tt-mg),min(N,(i+1)*Tt+mg),max(0,j*Tt-mg),min(N,(j+1)*Tt+mg);u=np.zeros(((y1-y0)*K,(x1-x0)*K),'u1');bb=box(x0/PM-H,H-y1/PM,x1/PM-H,H-y0/PM)
    for q in te.query(bb):
        g=GE[q].intersection(bb.buffer(1))
        for g in get_parts(g):
            if g.geom_type!='Polygon' or g.is_empty:continue
            f=lambda r:np.c_[((np.asarray(r)[:,0]+H)*PM-x0)*K*16-8,((H-np.asarray(r)[:,1])*PM-y0)*K*16-8].round().astype('i4');t=np.zeros_like(u);cv2.fillPoly(t,[f(r.coords) for r in[g.exterior,*g.interiors]],1,cv2.LINE_8,4);u|=t
    d=cv2.distanceTransform(1-u,cv2.DIST_L2,cv2.DIST_MASK_PRECISE)-cv2.distanceTransform(u,cv2.DIST_L2,cv2.DIST_MASK_PRECISE);d=(d-np.sign(d)*.5)/(PM*K);d=d.clip(-3.5,3.5);d=cv2.resize(d,(x1-x0,y1-y0),interpolation=cv2.INTER_AREA)
    a,b=i*Tt,j*Tt;e_[a:a+Tt,b:b+Tt]=d[a-y0:a-y0+Tt,b-x0:b-x0+Tt]
from concurrent.futures import ThreadPoolExecutor as TP
with TP(4) as ex:list(ex.map(tuile,[(i,j) for i in range(4) for j in range(4)]))
pickle.dump(unary_union(VOI) if VOI else Polygon(),open(D+'voies_pavees.pkl','wb'))
rempli(cm,CH.intersection(CAR));_m=(cv2.distanceTransform(1-cm,cv2.DIST_L2,5)<.62*PM)&(RT[0]>0);ID[_m]=RT[0][_m];SC[_m]=RT[1][_m];AX[_m]=RT[2][_m];AN[_m]=RT[3][_m];aires[_m]=0
pl=(aires>0)&~((SC<.2)&(ID!=aires));e_[pl]=-3.2;AX[pl]=3.2
ID[force>0]=0
if S in('centre','ligne'): # quai de la Ligne : promenade et quai bas en béton
    sys.path.insert(0,'src');import quai_ligne as QL_
    cq=np.zeros((N,N),'u1');rempli(cq,CH)
    for a_,b_ in((-6.,0.),(0.,lambda s:QL_.le(s)+.4)):
        m=np.zeros((N,N),'u1');rempli(m,affinity.translate(QL_.bande(a_,b_),-NV[S][0],-NV[S][1]));k=(m>0)&((cq==0)|(a_==0.));ID[k]=10;e_[k]=-3.2;AX[k]=3.2;AN[k]=0.
G=((AX.clip(-3.18,3.18)+3.2)*40).round().astype('u1');Bc=((e_.clip(-3.18,3.18)+3.2)*40).round().astype('u1');G[ID==0]=255;Bc[ID==0]=0
cv2.imwrite(O+'profil.png',np.dstack([Bc,G,ID*10]),[cv2.IMWRITE_PNG_COMPRESSION,9])
pv=cv2.imread(D+'pave_base.png');ce=np.zeros(256,'u1');bo=ce.copy()
for k,(n,a,b,*_) in P.items():ce[k]={7:3,9:3}.get(a,a);bo[k]={7:3,9:3}.get(b,b)
ty=np.where(e_<0,ce[ID],bo[ID]);w=ID>0;pv[...,2][w]=(ty*30)[w];pv[...,1][w]=np.round(AN/np.pi*255)[w];cv2.imwrite(O+'pave.png',pv);C or os.environ.get('COUTURE') or cv2.imwrite(S+'/site/data/pave.png',pv)
json.dump({'profils':{k:v for k,v in P.items()}},open('site/data/profils.json','w',encoding='utf8'),ensure_ascii=False)
for k,(L,n) in sorted(bilan.items()):print(k,P[k[0]][0],'%.0f m'%L,len(n),'voies',[] if k[1]=='photo' else sorted(n)[:9])
import os;print('surface décrite %.0f m²'%(w.sum()/PM**2),'profil.png',os.path.getsize(O+'profil.png')//1024,'Ko')
# contrôle par l'orthophoto : clarté et teinte médianes, au soleil, par profil
o=cv2.imread(D+'ortho_ss.png');f=5;k=int((480-H)*5),int((430-H)*5) if C else None
if C:
    c=cv2.resize(o[k[0]:k[0]+2*H*5,k[1]:k[1]+2*H*5],(N,N),interpolation=cv2.INTER_AREA).astype(float)
    for p in P:
        m=(ID==p)&(e_<-.4);l=c[m].mean(1) if m.any() else np.array([0]);q=c[m][l>np.percentile(l,70)] if m.any() else np.zeros((1,3));print(p,P[p][0],'clarté %.0f, jaune %.0f'%(np.median(q.mean(1)),np.median(q[:,2]-q[:,0])),end=' | ')
