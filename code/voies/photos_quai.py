import json,math,io,urllib.request,numpy as np,sys
from concurrent.futures import ThreadPoolExecutor
from PIL import Image,ImageDraw
from pyproj import Transformer
sys.path[:0]=['src'];import quai_ligne as Q
from shapely.geometry import Point
I=Transformer.from_crs(2154,4326,always_xy=True);T=Transformer.from_crs(4326,2154,always_xy=True);H={'User-Agent':'generic-client'}
g=lambda u:urllib.request.urlopen(urllib.request.Request(u,headers=H),timeout=30).read()
def cell(x):
    y=float(np.interp(x,Q.M[:,0],Q.M[:,1]));a=I.transform(845000+x,6318600+y-9);b=I.transform(845000+x+20,6318600+y+7)
    return json.loads(g('https://api.panoramax.xyz/api/search?bbox=%.6f,%.6f,%.6f,%.6f&datetime=2025-08-01T00:00:00Z/2025-08-31T23:59:59Z&limit=500'%(*a,*b)))['features']
with ThreadPoolExecutor(6) as ex:F={f['id']:f for c in ex.map(cell,range(350,690,20)) for f in c}
L=[]
for f in F.values():
    p=f['properties']
    if (p.get('pers:interior_orientation') or {}).get('field_of_view')!=360:continue
    x,y=T.transform(*f['geometry']['coordinates'][:2]);x-=845000;y-=6318600;L.append((Q.AXE.project(Point(x,y)),x,y,p['view:azimuth'],f['assets']['sd']['href'],p['datetime'],f['collection'],Q.AXE.distance(Point(x,y))))
import collections;print(len(L),collections.Counter(q[6][:8]+q[5][8:13] for q in L));m=collections.Counter(q[6] for q in L if q[7]<5).most_common(1)[0][0]
L=sorted([q for q in L if q[7]<6 and q[5][8:13]=='22T14' or q[6]==m],key=lambda q:q[5]);json.dump(L,open('v/casc.json','w'));print('série',len(L),L[0][5],L[-1][5],[round(q[0]) for q in L])
def b(q):
    im=Image.open(io.BytesIO(g(q[4]))).convert('RGB');w,h=im.size;e0,e1=13.,4.;A=np.asarray(im)[int(h*(90-e0)/180):int(h*(90-e1)/180)];A=np.roll(A,-int((-q[3]/360+.5)*w)%w,1);return Image.fromarray(A).resize((1900,18),Image.LANCZOS),im.size
with ThreadPoolExecutor(12) as ex:B=list(ex.map(b,L))
print(B[0][1]);n=len(B);
for part in range(0,n,60):
    W=Image.new('RGB',(1900,18*len(B[part:part+60])+16));D=ImageDraw.Draw(W)
    for a in range(0,360,10):D.text((a*1900/360,2),str(a),fill='yellow')
    for k,(im,_) in enumerate(B[part:part+60]):
        W.paste(im,(0,16+18*k));D.text((2,18+18*k),'%d'%(part+k),fill='red')
    W.save('v/casc_%d.png'%(part//60))
