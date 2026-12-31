"""Sols hors de la ville : l'enrobé n'est gardé que sur les routes et les parkings, le reste devient herbe, terre ou stabilisé selon l'orthophoto.
usage : campagne.py ile|villeneuve, après solmasque.py et revet.py ; ouest|sudouest : seulement la part de l'île, à partir des copies ref/avant_ile_*"""
import sys,json,pickle,shutil,numpy as np,cv2
from scipy import ndimage as nd
from shapely.geometry import Polygon,LineString,shape,box
from shapely.ops import unary_union
from shapely import affinity
from pyproj import Transformer
S=sys.argv[1];D=S+'/data/';X0,Y0=dict(ile=(845042,6319342),villeneuve=(844258,6319334),ouest=(844258,6318550),sudouest=(844166,6317766))[S];H=394;N=788;K=4;M=N*K
TR=Transformer.from_crs(4326,2154,always_xy=True);PX=lambda c,k:np.c_[(np.asarray(c)[:,0]+H)*k,(H-np.asarray(c)[:,1])*k].round().astype('i4')
def peint(g,k=K):
    a=np.zeros((N*k,N*k),'u1')
    for p in getattr(g,'geoms',[g]):
        if p.geom_type!='Polygon' or p.is_empty:continue
        cv2.fillPoly(a,[PX(p.exterior.coords,k)],1)
        for t in p.interiors:cv2.fillPoly(a,[PX(t.coords,k)],0)
    return a>0
ILE=affinity.translate(shape(json.load(open('loin/ile_contour.json'))),845000-X0,6318600-Y0);PART=S in('ouest','sudouest')
if PART:
    for f_ in('masque','pave','profil'):shutil.copy(f'ref/avant_ile_{S}_{f_}.png',f'site/data/{S}/{f_}.png')
L=json.load(open(D+'osm.json',encoding='utf8'));L=L.get('elements',L) if isinstance(L,dict) else L;G={}
for e in L:
    t=e.get('tags',{});g=[p for p in e.get('geometry',[]) if p]
    if e['type']!='way' or len(g)<4:continue
    x,y=TR.transform([p['lon'] for p in g],[p['lat'] for p in g]);p=Polygon(np.c_[np.array(x)-X0,np.array(y)-Y0]).buffer(0)
    for k in('amenity','landuse','leisure','natural'):
        if k in t:G.setdefault(t[k],[]).append((p,t))
dur=[pickle.load(open(D+'rue.pkl','rb'))['ch'].buffer(.6)]+[p for p,t in G.get('parking',[]) if t.get('surface') in(None,'asphalt','paved','concrete')]
for q in json.load(open(D+'troncon_de_route.json',encoding='utf8')):
    p=q['properties'];l=p.get('largeur_de_chaussee')
    if p.get('nature') in('Sentier','Escalier','Chemin'):continue
    dur.append(affinity.translate(shape(q['geometry']),-X0,-Y0).buffer((l or 3.6)/2+.8,cap_style=2))
dur=peint(unary_union(dur));B=pickle.load(open(D+'bat.pkl','rb'));bat=peint(unary_union([b['P'] for b in B]))
o=cv2.imread(D+'tex/ortho2.png').astype('f4');c=cv2.resize(o,(M,M),interpolation=cv2.INTER_AREA);b_,g_,r_=[cv2.GaussianBlur(c[...,i],(0,0),2.5) for i in range(3)];lum=(b_+g_+r_)/3;chaud=r_-b_;exg=g_-np.maximum(r_,b_)
mnt=np.load(D+'mnt.npy');veg=np.nan_to_num(np.load(D+'veg.npy')-np.nan_to_num(mnt,nan=20),nan=0)[68:856,78:866][::-1];arb=cv2.resize(cv2.GaussianBlur((veg>2.5).astype('f4'),(0,0),2),(M,M))
r=np.random.default_rng(7);bru=sum(cv2.resize(r.random((n,n)).astype('f4'),(M,M),interpolation=cv2.INTER_CUBIC)*a for n,a in((40,.4),(130,.35),(420,.25)))
db=cv2.distanceTransform((~bat).astype('u1'),cv2.DIST_L2,3)/K
gazon=peint(unary_union([p for k in('grass','park','pitch','garden','orchard') for p,_ in G.get(k,[])]) if G else Polygon())
# enrobé des cours : gris, sans couleur, près du bâti ou de la rue, et sans arbre
cour=(chaud<9)&(exg<1.5)&(lum>85)&(lum<185)&(db<14)&(arb<.35);cour=cv2.morphologyEx(cour.astype('u1'),cv2.MORPH_OPEN,np.ones((13,13),'u1'))>0
dur|=cour&~gazon;dur|=bat
vert=np.clip((exg+2.5)/6,0,1);vert=np.maximum(vert,arb*np.clip((bru-.42)/.12,0,1)*(lum<175));vert=np.maximum(vert,gazon*.9*(lum<170));vert*=~dur
vert=cv2.GaussianBlur(vert.astype('f4'),(0,0),1.6)*~dur
zi=peint(ILE.intersection(box(-H,-H,H,H)));zn=cv2.resize(zi.astype('u1'),(N,N),interpolation=cv2.INTER_NEAREST)>0;m=cv2.imread(f'site/data/{S}/masque.png').astype('f4');m0=m.copy();h=cv2.resize(vert,(N,N),interpolation=cv2.INTER_AREA)*255;roc=np.clip(255-m.sum(2),0,255)/255
m[...,1]=np.maximum(m[...,1]*(cv2.resize(dur.astype('f4'),(N,N),interpolation=cv2.INTER_AREA)<.5),h*(1-roc));m[...,0]=np.minimum(m[...,0],255-m[...,1]);m=np.where(zn[...,None],m,m0) if PART else m;cv2.imwrite(f'site/data/{S}/masque.png',m.clip(0,255).astype('u1'))
# matière : 8 terre, 5 stabilisé clair ; les revêtements décrits par revet.py restent prioritaires
p=cv2.imread(f'site/data/{S}/pave.png');q=p.shape[0];f=lambda a:cv2.resize(a.astype('u1'),(q,q),interpolation=cv2.INTER_NEAREST)>0
p0=p.copy();zp_=f(zi);pr=cv2.imread(f'site/data/{S}/profil.png',cv2.IMREAD_UNCHANGED);z2=cv2.resize(zi.astype('u1'),pr.shape[1::-1],interpolation=cv2.INTER_NEAREST)>0;k=(pr[...,2]==30)&z2;pr[...,2][k]=120;cv2.imwrite(f'site/data/{S}/profil.png',pr) # sur l'île, pas de bords en dalles
k=f(k)&(p[...,2]==90);p[...,2][k]=0;print('bords de pierre retirés',round(k.sum()*(M/q)**2/K/K),'m²')
CHM=[]
for e in json.load(open(D+'osm_rue_tout.json',encoding='utf8')):
    t=e.get('tags',{});h=t.get('highway');u=t.get('surface');g=[q_ for q_ in e.get('geometry',[]) if q_]
    if len(g)<2 or not (u in('ground','dirt','earth','gravel','fine_gravel','compacted','unpaved','grass') or (u is None and h in('track','path'))):continue
    x,y=TR.transform([q_['lon'] for q_ in g],[q_['lat'] for q_ in g]);CHM.append(LineString(np.c_[np.array(x)-X0,np.array(y)-Y0]).buffer({'track':1.7,'path':.8,'footway':1.}.get(h,1.9)+.6))
if CHM:k=f(peint(unary_union(CHM)))&(p[...,2]==30);p[...,2][k]=150;print('chemins de terre',len(CHM),round(k.sum()*(M/q)**2/K/K),'m²')
terre=f(~dur&(vert<.45))&(p[...,2]==0);sta=f(lum>158)&terre;p[...,2][terre]=240;p[...,2][sta]=150;p=np.where(zp_[...,None],p,p0) if PART else p;cv2.imwrite(f'site/data/{S}/pave.png',p)
if PART:print(S,'part île faite');sys.exit()
# sous les arbres, l'orthophoto a été lissée en gris : teinte d'herbe sèche et de terre
w=cv2.GaussianBlur((arb*np.clip(1-exg/8,0,1)*~dur).astype('f4'),(0,0),3)*.85;t=np.dstack([58+20*bru,104+22*bru,98+44*bru]).astype('f4');se=(1-vert)[...,None];t=t*(1-se*.8)+np.float32([78,104,124])*(.8+.4*bru[...,None])*se*.8
w=cv2.resize(w,o.shape[1::-1])[...,None];t=cv2.resize(t,o.shape[1::-1]);cv2.imwrite(D+'tex/ortho2.png',(o*(1-w)+t*w).clip(0,255).astype('u1'))
print(S,'enrobé %.1f ha, herbe %.1f, terre %.1f, stabilisé %.1f'%tuple(a/K/K/1e4 for a in((dur&~bat).sum(),(vert>.45).sum(),(f(~dur)&(p[...,2]==240)).sum()*(M/q)**2,sta.sum()*(M/q)**2)))
