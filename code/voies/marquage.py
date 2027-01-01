"""Lignes de voies et bandes cyclables des axes dont OpenStreetMap donne le nombre de voies ou la bande. -> site/data/marquage.json
Un trait : [x, y, cap, longueur, largeur] en centimètres (cap en milliradians), repère centre. Rythme réglementaire : T1 (3 m, vide 10 m) entre voies, T3 (3 m, vide 1,33 m) le long des bandes cyclables, continu à l'axe des chaussées à 4 voies et plus.
Positions relatives à l'axe OSM et largeur de voie supposée : le tracé exact des lignes n'est pas relevé."""
import sys,json,os,numpy as np,shapely
from shapely.geometry import LineString,Point
sys.path[:0]=['voies'];import auto as A
W=A.rues();B=[];PI=[]
for s in A.SE:
    d='data/' if s=='centre' else s+'/data/'
    for f in('osm_rue_tout.json','osm_rue.json','osm.json'):
        if not os.path.exists(d+f):continue
        J=json.load(open(d+f,encoding='utf8'));J=J.get('elements',J) if isinstance(J,dict) else J
        for e in J:
            t=e.get('tags',{})
            if e['type']=='node' and t.get('highway') in('crossing','traffic_signals','stop','give_way'):x,y=A.TR.transform(e['lon'],e['lat']);PI.append((round(x-845000,1),round(y-6318600,1)))
            if e['type']=='way' and t.get('bridge') and e.get('geometry') and all(e['geometry']):
                x,y=A.TR.transform([p['lon'] for p in e['geometry']],[p['lat'] for p in e['geometry']]);g=LineString(np.c_[np.array(x)-845000,np.array(y)-6318600]);B.append(g.buffer(9 if 'railway' in t else 7))
PI=np.array(sorted(set(PI)));B=shapely.union_all(B);shapely.prepare(B);SG=np.array([q[1:3] for q in json.load(open('site/data/signaux.json'))['s']])
deg={}
for w in W:
    for i,p in enumerate(np.round(w['q'],1)):deg[tuple(p)]=deg.get(tuple(p),0)+(1 if i in(0,len(w['q'])-1) else 2)
K=np.array([p for p,n in deg.items() if n>2]);DEJA=('Rue de la République','Cours Jean Jaurès','Cours Jean-Jaurès');out=[];n_=dict(voie=0,axe=0,velo=0);km=0
def num(t,k):
    try:return int(float(t.get(k,0)))
    except ValueError:return 0
for w in W:
    t=w['t'];n=num(t,'lanes')
    if t.get('lane_markings')=='no' or w['n'] in DEJA or t.get('tunnel') or t.get('junction')=='roundabout' or w['c']>3 and n<2 or t.get('surface') in('sett','paving_stones','cobblestone','gravel','unpaved','unhewn_cobblestone'):continue
    g=LineString(w['q']);L=g.length
    if L<16:continue
    lw=2*w['w']/max(n,1) if t.get('width') else (3.0 if w['c']<3 else 2.8);lw=min(3.5,max(2.6,lw));TR_=[]
    if n>=2:
        f,b=num(t,'lanes:forward'),num(t,'lanes:backward');ce=None if w['un'] else (b if f and b else n/2 if n%2==0 else None)
        for i in range(1,n):TR_.append(((n/2-i)*lw,'axe' if ce==i and n>=4 else 'voie')) # à gauche de l'axe : sens opposé
    nl=max(n,1 if w['un'] else 2);v=lambda *k:any(t.get(x)=='lane' for x in k)
    dr=v('cycleway','cycleway:both','cycleway:right');ga=v('cycleway:both','cycleway:left') or v('cycleway') and not w['un']
    if dr:TR_.append((-nl*lw/2,'velo'))
    if ga:TR_.append((nl*lw/2,'velo'))
    if not TR_:continue
    km+=L/1e3
    for off,k in TR_:
        pas,l,la={'voie':(13.,3.,.12),'axe':(3.,3.,.12),'velo':(4.33,3.,.15)}[k]
        for s in np.arange(pas/2,L-l/2,pas):
            p=np.array(g.interpolate(s).coords[0]);a=np.array(g.interpolate(max(0,s-1.5)).coords[0]);c=np.array(g.interpolate(min(L,s+1.5)).coords[0]);u=(c-a)/max(np.hypot(*(c-a)),1e-6);q=p+np.array([-u[1],u[0]])*off
            if not A.Z.contains(Point(q)) or np.hypot(*(K-p).T).min()<9 or len(PI) and np.hypot(*(PI-p).T).min()<5.5 or np.hypot(*(SG-q).T).min()<4 or shapely.contains_xy(B,*q):continue
            out.append([*np.round(q*100).astype(int).tolist(),int(round(np.arctan2(u[1],u[0])*1000)),int(l*100),int(la*100)]);n_[k]+=1
# deux axes superposés ou très proches : un seul trait
P=np.array(out);o=[];from scipy.spatial import cKDTree
T=cKDTree(P[:,:2]/100.);m=np.ones(len(P),bool)
for i in range(len(P)):
    if m[i]:
        for j in T.query_ball_point(P[i,:2]/100.,1.1):
            if j>i:m[j]=False
P=P[m];P=P[np.lexsort((P[:,1]//6000,P[:,0]//6000))];json.dump(P.tolist(),open('site/data/marquage.json','w'),separators=(',',':'));print(n_,'gardés',len(P),'km %.1f'%km,os.path.getsize('site/data/marquage.json')//1024,'ko')
