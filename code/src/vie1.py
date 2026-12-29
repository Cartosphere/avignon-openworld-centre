"""Vie de rue, étape 1 : cases où un passant peut poser le pied, itinéraires de voitures (sens uniques OSM), places de stationnement cartographiées. -> site/data/_vie1.json (repère de la visite : x, y Lambert - origine du centre)"""
import shapely,json,pickle,numpy as np,cv2,heapq
from pyproj import Transformer
from shapely.geometry import LineString,Polygon,Point,box
from shapely.ops import unary_union
from shapely import get_parts,STRtree,contains_xy,affinity
from scipy import ndimage as nd
TR=Transformer.from_crs(4326,2154,always_xy=True);rng=np.random.default_rng(7);OF={'data/':(0,0),'gare/data/':(-50,-742)}
E={};BA=[];CHs=[];Z={}
for d,(ox,oy) in OF.items():
    for e in json.load(open(d+'osm_rue.json',encoding='utf8')):E.setdefault((e['type'],e['id']),e)
    BA+=[affinity.translate(b['P'].buffer(0),ox,oy) for b in pickle.load(open(d+'bat.pkl','rb'))];CHs.append(affinity.translate(pickle.load(open(d+'rue.pkl','rb'))['ch'],ox,oy))
def xy(e):g=np.array([[p['lon'],p['lat']] for p in e['geometry'] if p]);x,y=TR.transform(g[:,0],g[:,1]);return np.c_[x-845000,y-6318600]
def nxy(e):x,y=TR.transform(e['lon'],e['lat']);return x-845000,y-6318600
import sys;sys.path.insert(0,'src');from tin import Tin
for d,(ox,oy) in OF.items():T=pickle.load(open(d+'terrain.pkl','rb'));Z[d]=(Tin(T['v'],T['f']),ox,oy)
def zs(p):
    p=np.atleast_2d(p);z=np.full(len(p),np.nan)
    for d,(it,ox,oy) in Z.items():
        m=np.isnan(z)
        if m.any():z[m]=np.ma.filled(it(p[m,0]-ox,p[m,1]-oy),np.nan)
    return z
SEC=[box(-346,-346,346,346),box(-438,-1130,338,-354)];ZONE=unary_union(SEC+[box(-346,-355,338,-345)]);bat=unary_union(BA);CH=unary_union(CHs)
X0,Y0,X1,Y1=-440,-1132,348,348;W,H=X1-X0,Y1-Y0
def ras(g,m=None):
    m=np.zeros((H,W),'u1') if m is None else m
    for q in get_parts(g):
        if q.geom_type!='Polygon' or q.is_empty:continue
        t=np.zeros((H,W),'u1');cv2.fillPoly(t,[np.c_[(np.asarray(r.coords)[:,0]-X0-.5)*16,(Y1-np.asarray(r.coords)[:,1]-.5)*16].round().astype('i4') for r in[q.exterior,*q.interiors]],1,cv2.LINE_8,4);m|=t
    return m
wy=[(e['tags'],xy(e),e['id']) for e in E.values() if e['type']=='way' and 'highway' in e.get('tags',{}) and len(e.get('geometry',[]))>1 and all(e['geometry'])]
GR={'primary','primary_link','secondary','tertiary','tertiary_link'};RU={'residential','unclassified','living_street','service'}
large=[(Polygon(q).buffer(0) if t.get('area')=='yes' and len(q)>3 else LineString(q).buffer(10. if t['highway'] in GR else 15. if t['highway']=='pedestrian' else 8.)) for t,q,_ in wy if not t.get('tunnel') and t['highway'] not in('corridor','platform','cycleway') and not(t['highway']=='service')]
cand=ras(unary_union(large).intersection(ZONE))&(1-ras(bat.buffer(.45)))
rapide=ras(unary_union([LineString(q).buffer(4.6 if t['highway']=='primary' else 3.8) for t,q,_ in wy if t['highway'] in GR]));traverse=ras(unary_union([Point(nxy(e)).buffer(4.5) for e in E.values() if e['type']=='node' and e.get('tags',{}).get('highway')=='crossing']))
cand&=~((rapide>0)&(traverse==0));cand=cand.astype('u1')
# mobilier posé dans la maquette
R=json.load(open('site/data/repere.json'));cg,sg,k=np.cos(R['g']),np.sin(R['g']),R['k'];OB=[]
for d in('site/data/','site/data/gare/'):
    I=json.load(open(d+'avignon_inst.json'));B=np.fromfile(d+'avignon_inst.bin','<f4').reshape(-1,8)
    for n in('table','chaise','banc','borne','corbeille','lampadaire','arceau','jardiniere','conteneur','fontaine','fontainette','coffret','boite','borne_pierre','bac_bois','candelabre','plot_pierre','banc_dalle','mat_parvis','corbeille_gare','table_ronde','table_carree','chaise_fil','fauteuil','banc_blanc','corbeille_fer','parasol_ferme','mat_place','bac_plantes','banc_bois','mat_equerre','ardoise'):
        if n in I:q=B[I[n][0]:I[n][0]+I[n][1]];r={'table':.75,'jardiniere':.75,'bac_bois':.9,'fontaine':1.6,'conteneur':1.1,'banc':1.,'arceau':.6,'table_ronde':.6,'table_carree':.65,'banc_blanc':1.,'bac_plantes':.65}.get(n,.45);OB+=[(x/k,z/k,r) for x,z in q[:,[0,2]]]
loc=lambda x,z:(x*cg+z*sg,x*sg-z*cg)
OB=[(*loc(a,b),r) for a,b,r in OB]
for d,(ox,oy) in OF.items():
    for a in np.load(d+'arbres.npy'):OB.append((a[0]+ox,a[1]+oy,.75))
cand&=1-ras(unary_union([Point(a,b).buffer(r+.2) for a,b,r in OB]));cand&=1-ras(affinity.translate(unary_union([b for _,b in pickle.load(open('gare/data/massifs.pkl','rb'))]).buffer(.45),-50,-742)) # massifs plantés du parvis
j,i=np.nonzero(cand);P=np.c_[i+X0+.5,Y1-j-.5];z=zs(P);o=~np.isnan(z);P,z=P[o],z[o];zP=z
cout=np.where(ras(CH)>0,9,np.where(cv2.distanceTransform(cand,cv2.DIST_L2,3)<1.4,2,1)).astype('u1')
cen=[ras(LineString(q).buffer(2.2)) for t,q,_ in wy if t['highway'] in('pedestrian','living_street') and 0];print('cases',len(P))
# escaliers praticables : OSM et emmarchements de la maquette ; partout ailleurs une forte pente est un talus
esc=unary_union([LineString(q).buffer(max(1.6,float(str(t.get('width','3')).split()[0].replace(',','.'))/2+.6)) for t,q,_ in wy if t['highway']=='steps'])
for d,(ox,oy) in OF.items():
    for l in pickle.load(open(d+'ruptures.pkl','rb')).values():
        if l['t']=='marches':
            b=LineString(l['p'])
            if 'n_' in l:from sol import emprise;b=b.union(emprise(l))
            esc=esc.union(affinity.translate(b.buffer(1.5 if 'n_' in l else 2.),ox,oy))
# herbe et roche : masque du sol tiré de l'orthophoto, sauf revêtement connu ou cheminement cartographié
vert=np.zeros(len(P),bool);ch_=unary_union([LineString(q).buffer(1.4) for t,q,_ in wy])
for d,hh,(ox,oy) in(('site/data/',352,(0,0)),('site/data/gare/',394,(-50,-742))):
    M=cv2.imread(d+'masque.png').astype(float)/255;K=cv2.imread(d+'pave.png')[:,:,2];F=cv2.imread(d+'profil.png')[:,:,2];u,w=P[:,0]-ox+hh,hh-(P[:,1]-oy);de=(u>=0)&(w>=0)&(u<2*hh)&(w<2*hh)&((P[:,1]>-350) if hh==352 else (P[:,1]<=-350));g=lambda I:I[(w[de]*I.shape[0]/(2*hh)).astype(int),(u[de]*I.shape[1]/(2*hh)).astype(int)]
    m=g(M);v_=m[:,1];nu=1-m.max(1);vert[de]=((v_>.5)|(nu>.5))&(g(K)<12)&(g(F)==0)
print('herbe et roche',int(vert.sum()),'cases')
rr=lambda g:ras(g)[(Y1-P[:,1]-.5).round().astype(int),(P[:,0]-X0-.5).round().astype(int)]
np.savez_compressed('vie/pied.npz',esc=rr(esc),vert=(vert&(rr(ch_)==0)).astype('u1'),P=P,cout=cout[(Y1-P[:,1]-.5).round().astype(int),(P[:,0]-X0-.5).round().astype(int)])
# ---- voitures : graphe orienté, itinéraires de bord à bord
NON=('no','private','permit');G={};PT={};cle=lambda p:(round(p[0],1),round(p[1],1))
deg={}
CW=[]
for t,q,i in wy:
    h=t['highway']
    if h not in GR|RU or h=='service' or t.get('access') in NON or t.get('motor_vehicle') in NON or t.get('motorcar') in NON or t.get('area')=='yes':continue
    if t.get('surface') not in(None,'asphalt','sett','concrete','paved','paving_stones'):continue
    CW.append((t,q))
    for p in q:deg[cle(p)]=deg.get(cle(p),0)+1
    for p in(q[0],q[-1]):deg[cle(p)]=deg.get(cle(p),0)+2
def pose(a,b,L,q,t):G.setdefault(a,[]).append((b,L,q,t))
for t,q in CW:
    h=t['highway'];s=0;ow=t.get('oneway');rond=t.get('junction')=='roundabout'
    for e in range(1,len(q)):
        if deg[cle(q[e])]>1:
            r=q[s:e+1];L=float(np.hypot(*np.diff(r,axis=0).T).sum());a,b=cle(r[0]),cle(r[-1]);s=e
            if a==b:continue
            if ow!='-1':pose(a,b,L,r,(h,ow in('yes','-1') or rond))
            if ow=='-1' or(ow!='yes' and not rond):pose(b,a,L,r[::-1],(h,ow=='-1'))
noeuds=set(G)|{x[0] for v in G.values() for x in v};dans=lambda n:ZONE.buffer(-3).contains(Point(n))
IN=[n for n in G if not dans(n)];OUT={n for n in noeuds if not dans(n)};print('noeuds',len(noeuds),'entrées',len(IN),'sorties',len(OUT))
VI=dict(primary=11.5,primary_link=9,secondary=10.5,tertiary=8.5,tertiary_link=8,residential=6.5,unclassified=6.5,living_street=4.4);PO=dict(primary=1,primary_link=1,secondary=1,tertiary=1.1,tertiary_link=1.1,residential=2.,unclassified=2.,living_street=2.6)
def chemin(a,B,al):
    D={a:0};pr={};Q=[(0,a)];vu=set()
    while Q:
        d,n=heapq.heappop(Q)
        if n in vu:continue
        vu.add(n)
        if n in B and n!=a and d>B[n]:break
        for w in G.get(n,[]):
            m=w[0];c=d+w[1]*PO[w[3][0]]*al[id(w)]
            if pr.get(n) and pr[n][0]==m:continue
            if c<D.get(m,1e18):D[m]=c;pr[m]=(n,w);heapq.heappush(Q,(c,m))
    return D,pr
SEG=np.concatenate([shapely.linestrings(np.stack([q[:-1],q[1:]],1)) for q in(np.asarray(r.coords)[:,:2] for g in get_parts(bat) for r in[g.exterior,*g.interiors])]);ST=STRtree(SEG);shapely.prepare(bat);RO=[];vus={}
for essai in range(420):
    a=IN[rng.integers(len(IN))];al={id(w):float(rng.uniform(.4,3.2)) for v in G.values() for w in v};D,pr=chemin(a,{},al);S=[n for n in D if n in OUT and n!=a and np.hypot(n[0]-a[0],n[1]-a[1])>140]
    if not S:continue
    n=S[rng.integers(len(S))];ch=[]
    while n!=a:n,w=pr[n];ch.append(w)
    ch=ch[::-1];nv=sum(w[1] for w in ch if vus.get(id(w),0)<2);L=sum(w[1] for w in ch)
    if nv<.22*L and essai>30:continue
    for w in ch:vus[id(w)]=vus.get(id(w),0)+1
    pts=[];vit=[]
    for w in ch:
        q=np.asarray(w[2]);h,un=w[3];s=np.r_[0,np.cumsum(np.hypot(*np.diff(q,axis=0).T))];x=np.arange(0,s[-1],1.);c=np.c_[np.interp(x,s,q[:,0]),np.interp(x,s,q[:,1])];d=(np.interp(np.minimum(x+.5,s[-1]),s,q[:,0])-np.interp(np.maximum(x-.5,0),s,q[:,0]),np.interp(np.minimum(x+.5,s[-1]),s,q[:,1])-np.interp(np.maximum(x-.5,0),s,q[:,1]));l=np.hypot(*d);l=np.maximum(l,1e-6)
        pts.append(c+(0 if un else (1.45 if h in GR else .7))*np.c_[d[1]/l,-d[0]/l]);vit.append(np.full(len(x),VI[h]))
    c=np.concatenate(pts);v=np.concatenate(vit);
    if len(c)<120:continue
    c=np.c_[nd.gaussian_filter1d(c[:,0],2.4,mode='nearest'),nd.gaussian_filter1d(c[:,1],2.4,mode='nearest')]
    for _ in range(4): # la caisse garde 1,3 m entre son axe et les façades
        pc=shapely.points(c);l=shapely.shortest_line(pc,SEG[ST.nearest(pc)]);e=shapely.get_coordinates(shapely.get_point(l,-1));d=c-e;n=np.hypot(*d.T);f=(n<1.35)&~shapely.contains_xy(bat,c[:,0],c[:,1]);c[f]+=d[f]/np.maximum(n[f],.05)[:,None]*(1.4-n[f])[:,None];c=np.c_[nd.gaussian_filter1d(c[:,0],1.6,mode='nearest'),nd.gaussian_filter1d(c[:,1],1.6,mode='nearest')]
    th=np.unwrap(np.arctan2(*np.gradient(c,axis=0).T[::-1]));cr=np.abs(nd.gaussian_filter1d(np.gradient(th),2));v=np.minimum(v,np.sqrt(2.2/np.maximum(cr,1e-3)));v=np.maximum(v,2.2)
    for i in range(len(v)-2,-1,-1):v[i]=min(v[i],np.sqrt(v[i+1]**2+2*1.6))
    m=np.array([ZONE.contains(Point(p)) for p in c]);z=zs(c);m&=~np.isnan(z);lab,n=nd.label(m)
    if not n:continue
    k_=1+np.argmax(np.bincount(lab)[1:]);m=lab==k_
    if m.sum()<120:continue
    RO.append(dict(p=np.c_[c,z][m][::2].round(2).tolist(),v=v[m][::2].round(1).tolist()))
print('itinéraires',len(RO),'points',sum(len(r['p']) for r in RO),'longueur moyenne %.0f m'%np.mean([2*len(r['p']) for r in RO]))
# ---- stationnement cartographié
PK=[];rues=STRtree([LineString(q) for t,q in CW]) 
def angle(p):
    i=rues.nearest(Point(p));g=LineString(CW[i][1]);s=g.project(Point(p));a,b=[np.array(g.interpolate(x).coords[0]) for x in(max(0,s-1),min(g.length,s+1))];return float(np.arctan2(b[1]-a[1],b[0]-a[0])),g.distance(Point(p))
for e in E.values():
    t=e.get('tags',{})
    if t.get('parking') in('underground','multi-storey') or e['type']=='relation':continue
    if e['type']=='node' and t.get('amenity')=='parking_space':p=nxy(e);PK.append((*p,angle(p)[0],'case'))
    elif e['type']=='way' and t.get('amenity')=='parking' and 'tour' not in t.get('name',''):
        g=Polygon(xy(e)).buffer(0)
        if g.area<12:continue
        r=np.array(g.minimum_rotated_rectangle.exterior.coords);u=r[1]-r[0];v=r[2]-r[1]
        if np.hypot(*u)<np.hypot(*v):u,v=v,u
        lu,lv=np.hypot(*u),np.hypot(*v);u/=lu;v/=lv;o=r.mean(0)*0+np.array(g.minimum_rotated_rectangle.centroid.coords[0]);a=np.arctan2(u[1],u[0])
        if lv<3.4:RG=[(0,5.6,a)] # file le long du trottoir
        elif lv<7:RG=[(0,2.5,a+np.pi/2)]
        else:RG=[(w,2.5,a+np.pi/2) for y0 in np.arange(-lv/2,lv/2-5,16.) for w in(y0+2.6,y0+13.4) if w<lv/2-2.4]
        for w,pas,an in RG:
            for s in np.arange(-lu/2+pas/2,lu/2-pas/2+.01,pas):
                p=o+u*s+v*w
                if g.buffer(.4).contains(Point(p)):PK.append((*p,an,'parking'))
    elif e['type']=='way' and 'highway' in t:
        q=xy(e);l=LineString(q);w=2.75
        for co,sg_ in(('left',1),('right',-1)):
            if t.get('parking:'+co)=='yes' or t.get('parking:both')=='yes':
                for s in np.arange(6,l.length-6,5.7):
                    a,b=[np.array(l.interpolate(x).coords[0]) for x in(s-1,s+1)];d=(b-a)/np.hypot(*(b-a));p=(a+b)/2+sg_*w*np.array([-d[1],d[0]]);PK.append((*p,np.arctan2(d[1],d[0]),'rue'))
_ob=STRtree([Point(a,b) for a,b,_ in OB]);_li=lambda p:LineString([(p[0]-1.7*np.cos(p[2]),p[1]-1.7*np.sin(p[2])),(p[0]+1.7*np.cos(p[2]),p[1]+1.7*np.sin(p[2]))]).buffer(1.05);PK=[p for p in PK if len(_ob.query(_li(p),predicate='intersects'))==0];PK=[p for p in PK if ZONE.contains(Point(p[:2])) and bat.distance(Point(p[:2]))>.95];zz=zs(np.array([p[:2] for p in PK]));G_=[]
for p,z_ in zip(PK,zz):
    if not np.isnan(z_) and all(np.hypot(p[0]-q[0],p[1]-q[1])>2.3 for q in G_) and rng.random()<.86:G_.append((round(p[0],2),round(p[1],2),round(p[2],3),round(float(z_),2),p[3]))
from collections import Counter;print('places',len(G_),Counter(p[4] for p in G_))
json.dump(dict(P=np.c_[P,zP.round(2)].ravel().round(2).tolist(),R=RO,K=G_),open('site/data/_vie1.json','w'),separators=(',',':'))
a=np.full((H,W,3),255,'u1');a[ras(bat)>0]=(200,200,200);a[cand>0]=(225,240,225);
for r in RO:cv2.polylines(a,[np.array([[p[0]-X0,Y1-p[1]] for p in r['p']]).astype('i4')],False,(200,80,20),1)
for p in G_:cv2.circle(a,(int(p[0]-X0),int(Y1-p[1])),2,(0,0,255),-1)
cv2.imwrite('verif/vie1.png',a)
