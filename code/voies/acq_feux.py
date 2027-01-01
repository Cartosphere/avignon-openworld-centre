"""Feux, stops, cédez-le-passage et passages piétons d'OpenStreetMap sur l'emprise de la visite (requête Overpass, quelques dizaines de ko). -> voies/_feux_osm.json"""
import json,sys,time,urllib.request,urllib.parse
B='43.9330,4.7900,43.9620,4.8300'
q=f'[out:json][timeout:60];(node[highway~"^(traffic_signals|stop|give_way)$"]({B});node[highway=crossing]({B});node[traffic_sign]({B}););out body;way[highway]({B})->.w;(node(w.w)[highway~"^(traffic_signals|stop|give_way|crossing)$"];)->.n;way(bn.n)[highway~"^(primary|secondary|tertiary|unclassified|residential|living_street|service|primary_link|secondary_link|tertiary_link)$"];out body geom;'
for u in('https://overpass-api.de/api/interpreter','https://overpass.kumi.systems/api/interpreter'):
    try:
        d=urllib.request.urlopen(urllib.request.Request(u,data=urllib.parse.urlencode({'data':q}).encode(),headers={'User-Agent':'maquette-3d/1.0'}),timeout=55).read();json.loads(d);open('voies/_feux_osm.json','wb').write(d);print(u,len(d)//1024,'ko');break
    except Exception as e:print(u,e)
