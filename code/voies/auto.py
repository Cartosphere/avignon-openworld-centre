"""Conduite libre : rues ouvertes aux voitures (OpenStreetMap) sur tous les secteurs praticables et l'île de la Barthelasse. -> voies/auto_osm.json (axes OpenStreetMap), que couloir.py recale ensuite -> site/data/auto.json
Repère centre, en mètres. Une rue : [classe, sens unique, demi-largeur, vitesse, nom, x0,y0,dx,dy...] en décimètres."""
import json,os,numpy as np
from pyproj import Transformer
from shapely.geometry import LineString,box
from shapely.ops import unary_union
SE=dict(centre=(0,0),gare=(-50,-742),est=(734,-350),ouest=(-742,-50),sudest=(734,-1134),lyon=(1518,-350),sudouest=(-834,-834),ile=(42,742),villeneuve=(-742,734),ligne=(734,434))
TR=Transformer.from_crs(4326,2154,always_xy=True);Z=unary_union([box(x-392,y-392,x+392,y+392) for x,y in SE.values()]).buffer(3).buffer(-3)
ILE=box(-1100,300,4300,4300) # campagne de l'île : la visite arrête elle-même la voiture au bord du terrain
def lit():
    vu=set()
    for s in SE:
        d='data/' if s=='centre' else s+'/data/'
        for f in('osm_rue_tout.json','osm_rue.json','osm.json','osm_ile.json'):
            if os.path.exists(d+f):
                J=json.load(open(d+f,encoding='utf8'));J=J.get('elements',J) if isinstance(J,dict) else J
                for e in J:
                    if e['type']=='way' and e['id'] not in vu and 'highway' in e.get('tags',{}) and e.get('geometry') and all(e['geometry']) and len(e['geometry'])>1:vu.add(e['id']);yield e
CL=['primary','secondary','tertiary','unclassified','residential','living_street','service'];VI=[50,50,50,30,30,20,20];DL=[1.75,1.75,1.7,1.6,1.6,1.7,1.5]
def rues():
    W=[]
    for e in lit():
        t=e['tags'];h=t['highway'].replace('_link','')
        if h not in CL or t.get('area')=='yes':continue
        if t.get('access') in('no','private') or t.get('motor_vehicle') in('no','private','permit') or t.get('motorcar') in('no','private') or t.get('vehicle') in('no','private') or t.get('highway')=='service' and t.get('service') in('drive-through','driveway','emergency_access'):continue
        g=np.array([[p['lon'],p['lat']] for p in e['geometry']]);x,y=TR.transform(g[:,0],g[:,1]);q=np.c_[x-845000,y-6318600]
        if not (Z.intersects(LineString(q)) or ILE.intersects(LineString(q))):continue
        c=CL.index(h);ow=t.get('oneway');un=ow in('yes','-1') or t.get('junction')=='roundabout'
        if ow=='-1':q=q[::-1]
        try:la=float(t.get('lanes',0))
        except ValueError:la=0
        try:w=float(t.get('width','0').split()[0].replace(',','.'))
        except ValueError:w=0
        if not w:w=(la or(1 if un else 2))*2*DL[c]
        try:v=int(t.get('maxspeed',''))
        except ValueError:v=VI[c]
        W.append(dict(q=q,c=c,un=un,w=w/2,v=min(v,50),n=t.get('name',''),id=e['id'],t=t))
    return W
if __name__=='__main__':
    W=rues();N=sorted({w['n'] for w in W});R=[]
    for w in W:
        q=np.round(w['q']*10).astype(int);q=q[np.r_[True,(np.diff(q,axis=0)!=0).any(1)]]
        if len(q)<2:continue
        d=np.diff(q,axis=0);R.append([w['c'],int(w['un']),round(w['w'],1),w['v'],N.index(w['n']),*q[0].tolist(),*d.ravel().tolist()])
    json.dump(dict(noms=N,rues=R),open('voies/auto_osm.json','w',encoding='utf8'),ensure_ascii=False,separators=(',',':'))
    print('rues',len(R),'km %.1f'%(sum(np.hypot(*np.diff(w['q'],axis=0).T).sum() for w in W)/1e3),os.path.getsize('voies/auto_osm.json')//1024,'ko')
