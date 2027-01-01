"""Rues et places piétonnes (OpenStreetMap) où la voiture peut passer au pas : sans elles, une rue qui débouche sur une place piétonne est une impasse. -> clé `pietonnes` de site/data/auto.json
Même format qu'une rue, classe 7. Une place (surface) est couverte de bandes parallèles. À relancer après couloir.py."""
import sys,json,numpy as np;sys.path.insert(0,'voies')
from auto import lit,TR,Z
from shapely.geometry import LineString,Polygon
from shapely import get_parts,affinity
J=json.load(open('site/data/auto.json',encoding='utf8'));N=J['noms'];R=[];km=ha=0
def rue(q,w,n):
    q=np.round(np.asarray(q)*10).astype(int);q=q[np.r_[True,(np.diff(q,axis=0)!=0).any(1)]]
    if len(q)<2:return
    if n not in N:N.append(n)
    R.append([7,0,w,10,N.index(n),*q[0].tolist(),*np.diff(q,axis=0).ravel().tolist()])
for e in lit():
    t=e['tags']
    if t['highway']!='pedestrian' and not(t['highway']=='living_street' and t.get('area')=='yes'):continue
    if t.get('access') in('no','private') or t.get('tunnel') or t.get('indoor')=='yes' or t.get('layer','0') not in('0',''):continue
    g=np.array([[p['lon'],p['lat']] for p in e['geometry']]);x,y=TR.transform(g[:,0],g[:,1]);q=np.c_[x-845000,y-6318600];n=t.get('name','')
    if not Z.intersects(LineString(q)):continue
    if t.get('area')=='yes' and len(q)>3:
        P=Polygon(q).buffer(0);ha+=P.area/1e4;b=np.array(P.minimum_rotated_rectangle.exterior.coords);k=np.hypot(*np.diff(b,axis=0).T).argmax();a=np.degrees(np.arctan2(*(b[k+1]-b[k])[::-1]));o=P.centroid;r=affinity.rotate(P,-a,origin=o);x0,y0,x1,y1=r.bounds;m=max(1,int(np.ceil((y1-y0)/6)));h=(y1-y0)/m
        for i in range(m):
            for s in get_parts(r.intersection(LineString([(x0-1,y0+h*(i+.5)),(x1+1,y0+h*(i+.5))]))):
                if s.geom_type=='LineString' and s.length>1:rue(affinity.rotate(s,a,origin=o).coords,round(h/2,1),n)
    else:km+=LineString(q).length/1e3;rue(q,3.,n)
J['pietonnes']=R;json.dump(J,open('site/data/auto.json','w',encoding='utf8'),ensure_ascii=False,separators=(',',':'));print('piétonnes : %d tronçons, %.1f km de rues, %.1f ha de places'%(len(R),km,ha))
