"""Relève les objets nommés d'OpenStreetMap dans les trois secteurs -> data/lieux_osm.json (à lancer avant lieux.py)"""
import json,numpy as np
from pyproj import Transformer
TR=Transformer.from_crs(4326,2154,always_xy=True)
R={}
for d,fn in((0,'data/osm.json'),(0,'data/osm_rue.json'),(1,'gare/data/osm.json'),(1,'gare/data/osm_rue.json'),(2,'est/data/osm.json'),(2,'est/data/osm_rue.json')):
    j=json.load(open(fn,encoding='utf8'));E=j['elements'] if isinstance(j,dict) else j
    for e in E:
        t=e.get('tags') or {};n=t.get('name')
        if not n or e['type']+str(e['id']) in R:continue
        if e.get('geometry'):g=np.array([[p['lon'],p['lat']] for p in e['geometry'] if p])
        elif 'lon' in e:g=np.array([[e['lon'],e['lat']]])
        elif 'center' in e:g=np.array([[e['center']['lon'],e['center']['lat']]])
        elif e.get('members'):g=np.array([[p['lon'],p['lat']] for m in e['members'] for p in m.get('geometry',[]) if p])
        else:continue
        if not len(g):continue
        x,y=TR.transform(g[:,0],g[:,1]);x=x-845000;y=y-6318600
        R[e['type']+str(e['id'])]=dict(n=n,t=t,x=float((x.min()+x.max())/2),y=float((y.min()+y.max())/2),w=float(np.hypot(np.ptp(x),np.ptp(y))),k=len(g))
json.dump(R,open('data/lieux_osm.json','w',encoding='utf8'),ensure_ascii=False)
print(len(R),'objets nommés')
