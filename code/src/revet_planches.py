import json,os,urllib.request,cv2,numpy as np,collections
from concurrent.futures import ThreadPoolExecutor as TP
from PIL import Image,ImageDraw,ImageFont
O=json.load(open('revet/index.json',encoding='utf8'));RT={'living_street','pedestrian','residential','tertiary','tertiary_link','primary','primary_link','secondary','service','unclassified'}
G=collections.OrderedDict()
for o in O:
    if o['h'] in RT and o['photo'] and (o['nom'] or o['L']>25):G.setdefault((o['z'],o['nom'] or 'way%d'%o['id'],o['s']),[]).append(o)
S=[]
for k,v in sorted(G.items()):
    # trois lieux répartis au plus par rue et par revêtement déclaré
    n=min(3,max(1,round(sum(1 for _ in v)/1.5)));v=sorted(v,key=lambda o:(o['p'][0]+o['p'][1]));S+=[v[int((i+.5)*len(v)/n)] for i in range(n)]
print(len(G),'rues x revêtement',len(S),'photos')
def dl(o):
    f='revet/ph/'+o['photo']['id'][:13]+'.jpg'
    if not os.path.exists(f):
        for _ in range(3):
            try:
                d=urllib.request.urlopen(urllib.request.Request(o['photo']['url'],headers={'User-Agent':'generic-client'}),timeout=25).read();im=cv2.imdecode(np.frombuffer(d,'u1'),1);cv2.imwrite(f,cv2.resize(im,(1280,round(1280*im.shape[0]/im.shape[1])),interpolation=cv2.INTER_AREA));break
            except Exception as e:x=e
        else:print('échec',f,x)
    return f
with TP(12) as p:F=list(p.map(dl,S))
fo=ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf',13);C,Rr=6,7;w,h=318,196
for s in range(0,len(S),C*Rr):
    im=Image.new('RGB',(C*(w+2),Rr*(h+18)),'white');d=ImageDraw.Draw(im)
    for j,(o,f) in enumerate(zip(S[s:s+C*Rr],F[s:s+C*Rr])):
        x,y=j%C*(w+2),j//C*(h+18)
        if os.path.exists(f):a=Image.open(f);H=a.height;a=a.crop((0,int(H*.42),a.width,min(H,int(H*.42)+int(a.width*h/w)))).resize((w,h),Image.LANCZOS);im.paste(a,(x,y+16))
        d.text((x+2,y+1),f"{s+j} {o['nom'][:27] or o['id']} [{o['s'] or '?'}]",fill='black',font=fo)
    im.save(f'revet/pl{s//(C*Rr):02d}.jpg',quality=88)
json.dump(S,open('revet/lot.json','w',encoding='utf8'),ensure_ascii=False);print((len(S)-1)//(C*Rr)+1,'planches')
