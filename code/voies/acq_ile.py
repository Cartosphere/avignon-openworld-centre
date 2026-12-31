"""Données IGN et OpenStreetMap des deux carrés de la Barthelasse, puis routes et chemins de toute l'île"""
import sys,os,json,time,urllib.parse;sys.path.insert(0,'voies');from secteurs import S
s=open('ouest/acq.py',encoding='utf8').read()
for k in('ile','villeneuve'):
    q=S[k];os.chdir(k);print('==',k,flush=True);exec(compile(s.replace('844258,6318550','%d,%d'%q['o']),k,'exec'),globals());os.chdir('..')
from pyproj import Transformer
t=Transformer.from_crs(2154,4326,always_xy=True);a=t.transform(845000-1900,6318600-1300);b=t.transform(845000+4300,6318600+5200);bb=f"{a[1]:.4f},{a[0]:.4f},{b[1]:.4f},{b[0]:.4f}"
Q=f'[out:json][timeout:50];(way["highway"]({bb});way["leisure"]({bb});way["tourism"]({bb});node["tourism"]({bb});node["amenity"]({bb});way["amenity"]({bb});way["barrier"]({bb});way["man_made"]({bb});nwr["place"="island"]({bb});nwr["place"="islet"]({bb}););out geom;'
for u in('https://overpass-api.de/api/interpreter','https://overpass.kumi.systems/api/interpreter','https://overpass.private.coffee/api/interpreter'):
    b=get(u,urllib.parse.urlencode({'data':Q}).encode(),1)
    if b:open('ile/data/osm_ile.json','wb').write(b);print('osm île',len(b),len(json.loads(b)['elements']));break
print('FINI')
