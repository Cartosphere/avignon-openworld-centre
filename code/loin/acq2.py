import json,urllib.request as R,urllib.parse as P,concurrent.futures as C
H={'User-Agent':'Mozilla/5.0'};X,Y=845000,6318300;D=52000
def g(a):
    n,l,f,w=a;q=dict(SERVICE='WMS',VERSION='1.3.0',REQUEST='GetMap',LAYERS=l,STYLES='',CRS='EPSG:2154',BBOX=f'{X-D},{Y-D},{X+D},{Y+D}',WIDTH=w,HEIGHT=w,FORMAT=f)
    b=R.urlopen(R.Request('https://data.geopf.fr/wms-r/wms?'+P.urlencode(q),headers=H),timeout=90).read();open('loin/'+n,'wb').write(b);return n,len(b),b[:80] if len(b)<5000 else ''
with C.ThreadPoolExecutor(2) as e:print(*e.map(g,[('mnt_large.tif','ELEVATION.ELEVATIONGRIDCOVERAGE.HIGHRES','image/geotiff',1401),('ortho_large.jpg','HR.ORTHOIMAGERY.ORTHOPHOTOS','image/jpeg',3000)]),sep='\n')
