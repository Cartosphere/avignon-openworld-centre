"""Une photo Panoramax par portion de rue, choisie dans l'axe, pour lire la composition du sol.
-> revet/index.json"""
import json,glob,numpy as np,sys
from pyproj import Transformer
from shapely.geometry import LineString,box
TR=Transformer.from_crs(4326,2154,always_xy=True)
PH=[];vu=set()
fs=glob.glob('data/px/*.json')+glob.glob('gare/data/px/*.json')+['gare/data/px_rue.json','gare/data/px_gare.json']
for f in fs:
    J=json.load(open(f,encoding='utf8'));F=J if isinstance(J,list) else J['features']
    for q in F:
        if q['id'] in vu:continue
        vu.add(q['id']);p=q.get('properties') or q['p'];c=q['geometry']['coordinates'] if 'geometry' in q else q['c'];x,y=TR.transform(*c[:2]);io=p.get('pers:interior_orientation') or {}
        th=(q['assets'].get('sd') or q['assets']['thumb'])['href'] if 'assets' in q else p['geovisio:thumbnail'].replace('thumb.jpg','sd.jpg')
        PH.append((x-845000,y-6318600,p.get('view:azimuth'),io.get('field_of_view'),p.get('datetime','')[:10],q['id'],th))
print(len(PH),'photos',PH[0]);A=np.array([[a[0],a[1],a[2] if a[2] is not None else -1,a[3] or 0] for a in PH]);print('fov',np.unique(A[:,3],return_counts=True))
SEG=[];ids=set()
for f in('data/osm_rue.json','gare/data/osm_rue.json'):
    for e in json.load(open(f,encoding='utf8')):
        t=e.get('tags',{})
        if e['type']!='way' or 'highway' not in t or e['id'] in ids or t.get('tunnel') or t['highway'] in('corridor','platform','elevator'):continue
        ids.add(e['id']);g=np.array([[p['lon'],p['lat']] for p in e['geometry'] if p]);x,y=TR.transform(g[:,0],g[:,1]);l=LineString(np.c_[x-845000,y-6318600]) if len(g)>1 else None
        if l is None:continue
        z=[k for k,b in(('centre',box(-348,-348,348,348)),('gare',box(-50-388,-742-388,-50+388,-742+388))) if l.intersects(b)]
        if not z:continue
        SEG.append((e['id'],t,l,z[0]))
O=[];R={}
for i,t,l,z in SEG:
    if t['highway'] in('footway','path','steps','cycleway') and l.length<18:continue
    n=max(1,round(l.length/70))
    for k in range(n):
        s=l.length*(k+.5)/n;p=np.array(l.interpolate(s).coords[0]);u=np.array(l.interpolate(min(l.length,s+2)).coords[0])-np.array(l.interpolate(max(0,s-2)).coords[0]);az=np.degrees(np.arctan2(u[0],u[1]))%180
        d=np.hypot(A[:,0]-p[0],A[:,1]-p[1]);da=np.abs((A[:,2]%180-az+90)%180-90);pan=A[:,3]>300;da=np.where(pan,0,da);ok=(d<14)&(da<22)&(A[:,2]>=0)
        # préférence : proche, dans l'axe, récent
        an=np.array([float(a[4][:4] or 2015) for a in PH]) if 'an' not in R else R['an'];R['an']=an
        c=d+da*.25+(2025-an)*1.2+np.where(ok,0,1e6);j=int(np.argmin(c));O.append(dict(id=i,k=k,z=z,nom=t.get('name',''),h=t['highway'],s=t.get('surface',''),w=t.get('width',''),L=round(l.length),p=p.round(1).tolist(),photo=None if c[j]>1e5 else dict(id=PH[j][5],url=PH[j][6],d=round(float(d[j]),1),date=PH[j][4],fov=PH[j][3],az=PH[j][2],axe=float(az))))
json.dump(O,open('revet/index.json','w',encoding='utf8'),ensure_ascii=False)
v=[o for o in O if o['photo']];print(len(O),'portions',len(v),'avec photo',len({o['photo']['id'] for o in v}),'photos distinctes');import collections
print('sans photo',collections.Counter((o['h'],o['s']) for o in O if not o['photo']).most_common(12));print(collections.Counter(o['photo']['date'][:4] for o in v))
