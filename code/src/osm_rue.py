import urllib.request,urllib.parse,json,time
from collections import Counter
bb='43.9482,4.8020,43.9548,4.8110'
q=f'''[out:json][timeout:50];(node["amenity"]({bb});node["highway"~"street_lamp|crossing|bus_stop"]({bb});node["barrier"]({bb});node["historic"]({bb});node["tourism"]({bb});node["natural"="tree"]({bb});node["man_made"]({bb});node["shop"]({bb});way["highway"]({bb});way["amenity"]({bb});way["leisure"]({bb});way["area:highway"]({bb});way["barrier"]({bb});way["man_made"]({bb}););out geom tags;'''
for u in('https://overpass-api.de/api/interpreter','https://overpass.kumi.systems/api/interpreter'):
    try:
        d=json.load(urllib.request.urlopen(urllib.request.Request(u,data=urllib.parse.urlencode({'data':q}).encode(),headers={'User-Agent':'generic-client'}),timeout=45));break
    except Exception as e:print(u,e);d=None
if d:
    E=d['elements'];json.dump(E,open('data/osm_rue.json','w'));c=Counter()
    for e in E:
        t=e.get('tags',{})
        for k in('amenity','highway','barrier','historic','natural','man_made','surface','outdoor_seating','sidewalk','leisure','area:highway'):
            if k in t:c[(e['type'],k,t[k])]+=1
    print(len(E));print(*[f'{k[0][0]} {k[1]}={k[2]}:{v}' for k,v in c.most_common(110)],sep=' | ')
