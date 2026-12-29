# Lointain d'Avignon : BD TOPO, relief et ortho IGN sur un carré de 8 km
import json,urllib.request as R,urllib.parse as P,concurrent.futures as C,time,sys
H={'User-Agent':'Mozilla/5.0'};X,Y,D=845000,6318300,4000
def get(u,n=4):
    for k in range(n):
        try:return R.urlopen(R.Request(u,headers=H),timeout=90).read()
        except Exception as e:
            if k==n-1:raise
            time.sleep(2+k*2)
def wfs(a):
    t,b=a;o=[];s=0
    while 1:
        q=dict(SERVICE='WFS',VERSION='2.0.0',REQUEST='GetFeature',TYPENAMES='BDTOPO_V3:'+t,SRSNAME='EPSG:2154',BBOX=','.join(map(str,b))+',EPSG:2154',OUTPUTFORMAT='application/json',COUNT='5000',STARTINDEX=str(s),SORTBY='cleabs')
        f=json.loads(get('https://data.geopf.fr/wfs/ows?'+P.urlencode(q)))['features'];o+=f;s+=5000
        if len(f)<5000:return t,o
def wms(a):
    n,lay,fmt,b,w=a
    q=dict(SERVICE='WMS',VERSION='1.3.0',REQUEST='GetMap',LAYERS=lay,STYLES='',CRS='EPSG:2154',BBOX=','.join(map(str,b)),WIDTH=w,HEIGHT=w,FORMAT=fmt)
    d=get('https://data.geopf.fr/wms-r/wms?'+P.urlencode(q));open('loin/'+n,'wb').write(d);return n,len(d)
c=2000;T=[('batiment',(X-D+i*c,Y-D+j*c,X-D+(i+1)*c,Y-D+(j+1)*c)) for i in range(4) for j in range(4)]
T+=[(t,(X-D,Y-D,X+D,Y+D)) for t in('surface_hydrographique','zone_de_vegetation','construction_surfacique')]
W=[('mnt_proche.tif','ELEVATION.ELEVATIONGRIDCOVERAGE.HIGHRES','image/geotiff',(X-D,Y-D,X+D,Y+D),1601),('mnt_large.tif','ELEVATION.ELEVATIONGRIDCOVERAGE.HIGHRES','image/geotiff',(X-30000,Y-30000,X+30000,Y+30000),1201),('ortho_large.jpg','HR.ORTHOIMAGERY.ORTHOPHOTOS','image/jpeg',(X-30000,Y-30000,X+30000,Y+30000),2048)]
W+=[(f'ortho_{i}{j}.jpg','HR.ORTHOIMAGERY.ORTHOPHOTOS','image/jpeg',(X-D+i*4000,Y-D+j*4000,X-D+(i+1)*4000,Y-D+(j+1)*4000),4000) for i in range(2) for j in range(2)]
r={};t=time.time()
with C.ThreadPoolExecutor(5) as e:
    a=[e.submit(wfs,x) for x in T];b=[e.submit(wms,x) for x in W]
    for f in a:
        k,v=f.result();r.setdefault(k,{}).update({x['id']:x for x in v})
    for f in b:print(f.result())
for k,v in r.items():json.dump(list(v.values()),open(f'loin/{k}.json','w'));print(k,len(v))
print(round(time.time()-t),'s')
