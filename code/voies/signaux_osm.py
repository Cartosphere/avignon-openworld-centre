"""Feux, stops et cédez-le-passage des rues praticables, d'après OpenStreetMap (voies/_feux_osm.json). -> site/data/signaux.json
Chaque ligne : [type, x, y, ux, uy, demi-chaussée, voie à droite de l'axe (0) ou toute la largeur (1), carrefour, phase] ; repère centre, u = sens de circulation. Type : 0 feu, 1 stop, 2 cédez le passage.
Carrefours : [cycle, décalage, [début du vert, durée du vert] par phase]. Les durées ne sont publiées nulle part : elles sont supposées ; jaune de 3 s, rouge général de 2 s."""
import json,numpy as np,sys
from pyproj import Transformer
from shapely.geometry import Point
sys.path[:0]=['voies'];from auto import CL,DL,Z,ILE
TR=Transformer.from_crs(4326,2154,always_xy=True);J=json.load(open('voies/_feux_osm.json',encoding='utf8'))['elements'];N={e['id']:e for e in J if e['type']=='node'};W=[e for e in J if e['type']=='way' and e['tags'].get('access') not in('no','private') and e['tags'].get('motor_vehicle') not in('no','private','permit')]
xy=lambda e:(lambda x,y:np.array([x-845000,y-6318600]))(*TR.transform(e['lon'],e['lat']))
deg={}
for w in W:
    for i,n in enumerate(w['nodes']):deg[n]=deg.get(n,0)+(1 if i in(0,len(w['nodes'])-1) else 2)
def larg(t,un):
    c=CL.index(t['highway'].replace('_link',''))
    try:l=float(t.get('lanes',0))
    except ValueError:l=0
    return (l or(1 if un else 2))*DL[c],c
S=[];K={'traffic_signals':0,'stop':1,'give_way':2};sans=0
for w in W:
    t=w['tags'];q=np.array([xy(p) for p in w['geometry']]);ns=w['nodes'];ow=t.get('oneway');un=ow in('yes','-1') or t.get('junction')=='roundabout';s=np.r_[0,np.cumsum(np.hypot(*np.diff(q,axis=0).T))];h,c=larg(t,un);at=lambda u:np.array([np.interp(u,s,q[:,0]),np.interp(u,s,q[:,1])])
    for i,n in enumerate(ns):
        e=N.get(n)
        if not e or e['tags'].get('highway') not in K:
            if not(e and e['tags'].get('crossing')=='traffic_signals' and e['tags'].get('highway')=='crossing'):continue
        g=e['tags'];k=K.get(g['highway'],0);d=g.get('traffic_signals:direction') or g.get('direction') or ''
        ss=[1] if ow=='yes' or t.get('junction')=='roundabout' else [-1] if ow=='-1' else [1] if d=='forward' else [-1] if d=='backward' else None
        carre=deg.get(n,0)>2
        if ss is None:
            if carre or k==0:ss=[1,-1]
            else: # sans sens indiqué : vers le carrefour le plus proche
                js=[j for j,m in enumerate(ns) if j!=i and deg.get(m,0)>2];ss=[1 if s[min(js,key=lambda j:abs(s[j]-s[i]))]>s[i] else -1] if js else []
        for a in ss:
            if carre: # noeud posé au centre du carrefour : la ligne se tient en retrait, sur chaque entrée
                u=s[i]-a*(7. if k==0 else 5.)
                if u<0 or u>s[-1] or (i==0 and a>0) or (i==len(ns)-1 and a<0):
                    if (i==0 and a>0) or (i==len(ns)-1 and a<0):continue
                    u=np.clip(u,0,s[-1])
            else:u=s[i]-a*(2.2 if g.get('crossing') or g['highway']=='crossing' else 0.)
            u=float(np.clip(u,0,s[-1]));p=at(u);v=(at(min(u+1.5,s[-1]))-at(max(u-1.5,0)))*a;L=np.hypot(*v)
            if L<.1:continue
            if not(Z.contains(Point(p)) or ILE.contains(Point(p))):continue
            S.append(dict(k=k,p=p,u=v/L,h=h,un=int(un),c=c,ped=g['highway']=='crossing' or 'crossing' in g,id=n))
# doublons : une même entrée signalée par le feu et par son passage piéton
R=[]
for x in sorted(S,key=lambda x:(x['k'],x['ped'])):
    if any(y['k']==x['k'] and np.hypot(*(y['p']-x['p']))<14 and y['u']@x['u']>.8 and abs((y['p']-x['p'])@[-x['u'][1],x['u'][0]])<3.2 for y in R):continue
    if x['k'] and any(y['k']!=x['k'] and np.hypot(*(y['p']-x['p']))<9 and y['u']@x['u']>.8 for y in R):continue
    R.append(x)
# feu répété à la sortie du même carrefour : seul le premier rencontré est gardé
R=[x for x in R if x['k'] or not any(y is not x and y['k']==0 and y['u']@x['u']>.85 and 0<(x['p']-y['p'])@x['u']<34 and abs((x['p']-y['p'])@[-x['u'][1],x['u'][0]])<4 for y in R)]
F=[i for i,x in enumerate(R) if x['k']==0];gr={i:i for i in F}
def rac(i):
    while gr[i]!=i:i=gr[i]
    return i
for a in F:
    for b in F:
        if a<b and np.hypot(*(R[a]['p']-R[b]['p']))<38:gr[rac(a)]=rac(b)
G={}
for i in F:G.setdefault(rac(i),[]).append(i)
CA=[];QU=[((604,210),0),((413,247),2)]
for n,(r,L) in enumerate(sorted(G.items())):
    c=np.mean([R[i]['p'] for i in L],0);qa=next((q for p,q in QU if np.hypot(*(c-p))<45),None)
    # phases : entrées de même axe ensemble, à 40 degrés près
    ax=[]
    for i in sorted(L,key=lambda i:R[i]['c']):
        th=np.arctan2(R[i]['u'][1],R[i]['u'][0])
        for a in ax:
            d=abs((th-a[0]+np.pi/2)%np.pi-np.pi/2)
            if d<np.radians(42):a[1].append(i);break
        else:ax.append((th,[i]))
    if qa is not None: # les deux portes du quai gardent les feux déjà posés
        for k,(th,I) in enumerate(ax):
            for i in I:R[i]['g']=-1-qa-(0 if abs(np.cos(th))>.75 else 1);R[i]['f']=0
        continue
    ax.sort(key=lambda a:(min(R[i]['c'] for i in a[1]),-len(a[1])))
    if len(ax)==1:ph=[[0,44]];cy=66
    else:
        du=[36,20,14,12][:len(ax)];ph=[];t_=0
        for d in du:ph.append([t_,d]);t_+=d+5
        cy=t_
    for k,(th,I) in enumerate(ax):
        for i in I:R[i]['g']=len(CA);R[i]['f']=k
    CA.append([cy,int(abs(c[0])*7+abs(c[1])*3)%cy,ph])
json.dump(dict(c=CA,s=[[x['k'],*np.round(x['p'],2).tolist(),*np.round(x['u'],3).tolist(),round(x['h'],2),x['un'],x.get('g',0),x.get('f',0)] for x in R]),open('site/data/signaux.json','w'),separators=(',',':'))
from collections import Counter
print('entrées',Counter(x['k'] for x in R),'carrefours à feux',len(CA),'phases',Counter(len(c[2]) for c in CA),'quai',[(np.round(x['p']).tolist(),x['g']) for x in R if x.get('g',0)<0])
if __name__=='__main__' and len(sys.argv)>1:
    import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt;from auto import rues
    f,a=plt.subplots(figsize=(24,20))
    for w in rues():a.plot(*w['q'].T,color='silver' if w['c']<6 else '#eee',lw=1)
    for x in R:
        col=['C%d'%(x.get('f',0)),'red','orange'][x['k']] if x['k'] else ['green','blue','purple','brown'][x.get('f',0)];p,u=x['p'],x['u'];a.annotate('',p,p-u*16,arrowprops=dict(arrowstyle='->',color=col,lw=2));a.plot(*p,'so^'[x['k']],color=col,ms=6)
    a.set_aspect('equal');a.set_xlim(-1000,1250);a.set_ylim(-1250,450);plt.tight_layout();plt.savefig('v/a4.jpg',dpi=80)
