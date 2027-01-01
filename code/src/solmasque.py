"""Masque de sol (R pavé, G herbe, B enrobé) + ortho avec falaises en roche + points d'arrivée dégagés"""
import numpy as np,json,cv2,pickle
from PIL import Image
from scipy import ndimage as nd
from shapely.geometry import shape,LineString,Point,Polygon
from shapely.ops import unary_union,polygonize
from shapely import affinity
mnt=np.load('data/mnt.npy');mnt=np.where(np.isnan(mnt),np.nanmedian(mnt),mnt);B=pickle.load(open('data/bat.pkl','rb'));N=704
rgb=np.asarray(Image.open('data/ortho_ss.png').convert('RGB'))[int((480-352)/.2):,:][:3520,int((-352+430)/.2):][:,:3520].astype('f4')
P=lambda g,s=1.:np.round(np.c_[(np.asarray(g)[:,0]+352)*s,(352-np.asarray(g)[:,1])*s]).astype('i4')
z=mnt[int(420-352):int(420+352),int(430-352):int(430+352)][::-1];gy,gx=np.gradient(nd.gaussian_filter(z,.7));pente=np.hypot(gx,gy)
bat=np.zeros((N,N),'u1')
for b in B:cv2.fillPoly(bat,[P(b['P'].exterior.coords)],1)
sm=cv2.resize(cv2.GaussianBlur(rgb,(0,0),4),(N,N),interpolation=cv2.INTER_AREA);vert=np.clip((sm[...,1]-np.maximum(sm[...,0],sm[...,2])*.985)/9,0,1);vert*=(bat==0);roc=np.clip((pente-.85)/.5,0,1)*(bat==0)*(nd.maximum_filter(bat,3)==0)
# extérieur des remparts : enrobé
f=json.load(open('data/construction_lineaire.json'));R=np.zeros((N,N),'u1')
for q in f:
    if q['properties']['nature_detaillee']=='Rempart':
        g=affinity.translate(shape(q['geometry']),-845000,-6318600)
        for h in getattr(g,'geoms',[g]):cv2.polylines(R,[P(h.coords)],False,1,4)
R=cv2.morphologyEx(R|bat,cv2.MORPH_CLOSE,np.ones((23,23),'u1'));R[0:0]=0
# enceinte reconstituée à la main (points le long du rempart, repère local)
enc=[(-352,-240),(-318,-140),(-284,-55),(-226,25),(-162,103),(-105,163),(-64,180),(-6,209),(60,226),(130,235),(178,205),(229,197),(352,220),(352,-352),(-352,-352)]
I=np.zeros((N,N),'u1');cv2.fillPoly(I,[P(enc)],1);I=cv2.GaussianBlur(I.astype('f4'),(0,0),1.2)
T=json.load(open('data/troncon_de_route.json'));A=np.zeros((N,N),'u1')
for q in T:
    p=q['properties']
    if p.get('nature') in('Sentier','Escalier'):continue
    g=affinity.translate(shape(q['geometry']),-845000,-6318600)
    if str(p.get('importance')) in('1','2','3','4'):
        for h in getattr(g,'geoms',[g]):cv2.polylines(A,[P(h.coords)],False,1,8)
enr=np.maximum(1-I,.0);enr=np.maximum(enr,cv2.GaussianBlur(A.astype('f4'),(0,0),1.5)*0)*(1-vert)
yy_,xx_=np.mgrid[0:N,0:N];X_=xx_-352;Y_=352-yy_;dm=((X_>30)&(X_<205)&(Y_>24)&(z>41.5)&(bat==0));dm=cv2.GaussianBlur(dm.astype('f4'),(0,0),1.5);I=I*(1-dm);enr=np.maximum(enr,dm*(1-vert))
m=np.dstack([I*(1-vert)*(1-roc),vert*(1-roc),enr*(1-roc)]);cv2.imwrite('site/data/masque.png',(m[...,::-1]*255).clip(0,255).astype('u1'))
# falaise
import sys;sys.path.insert(0,'src');from tex import bruit
b=bruit(1024,7,3);b2=bruit(1024,6,16);t=lambda a:np.tile(a,(4,4))[:3520,:3520];y=np.linspace(0,1,3520)[:,None]
r=np.array([196,184,160.])*(1+.13*t(b)+.07*t(b2))[...,None];r*=(1-.35*np.clip(t(b2)-1.1,0,1))[...,None];k=cv2.resize(roc.astype('f4'),(3520,3520),interpolation=cv2.INTER_LINEAR)[...,None];rgb=rgb*(1-k*.85)+r*k*.85
# emprises débordant sur la rue (dévers des toits) : bande de 1,2 m autour du bâti teintée par la rue voisine
bb=cv2.resize(bat,(3520,3520),interpolation=cv2.INTER_NEAREST);rgb=rgb.clip(0,255).astype('u1')
bd=(cv2.dilate(bb,np.ones((21,21),'u1'))-bb)>0;libre=((bb==0)&~bd);w=libre.astype('f4');cl=cv2.GaussianBlur(rgb.astype('f4')*w[...,None],(0,0),9)/np.maximum(cv2.GaussianBlur(w,(0,0),9),1e-3)[...,None];ok=cv2.GaussianBlur(w,(0,0),9)>.02
al=(bd&ok).astype('f4');al=cv2.GaussianBlur(al,(0,0),2)*(bb==0);rgb=(rgb*(1-al[...,None]*.8)+cl*al[...,None]*.8).clip(0,255).astype('u1');Image.fromarray(rgb).save('data/tex/ortho2.png')
# points d'arrivée
L=[['Place du Palais',12,-66,70,-62,54,60],['Petit Palais',18,72,0,122,42,45],['Pont Saint-Bénézet, depuis la berge',-62,238,-125,250,24,70],['Porte du Rocher',-120,182,-80,170,26,50],['Remparts, boulevard de la Ligne',60,250,-2,208,25,70],['Rocher des Doms',102,152,118,120,56,60],['Belvédère sur le Rhône',96,222,-120,300,18,200],["Place de l'Horloge",-43.0,-266.0,-60,-243,38],['Basilique Saint-Pierre',98,-255,124,-250,44,40]]
D=np.load('data/mns_bati.npy');veg=np.nan_to_num(np.load('data/veg.npy')-mnt,nan=0)[68:772,78:782][::-1];arb=np.load('data/arbres.npy');libreg=(nd.binary_dilation(bat,iterations=2)==0)&(pente<.25)&(veg<1.5)
for a in arb:
    if a[3]>1.8:cv2.circle(q0:=libreg.astype('u1'),tuple(P([(a[0],a[1])])[0].tolist()),int(np.ceil(a[4]+1.5)),0,-1);libreg=q0>0
for q in f:
    g=affinity.translate(shape(q['geometry']),-845000,-6318600);q0=libreg.astype('u1')
    for h in getattr(g,'geoms',[g]):cv2.polylines(q0,[P(np.asarray(h.coords)[:,:2])],False,0,4)
    libreg=q0>0
eau=z<16.8;libreg&=~eau;H=np.where(bat>0,99.,0);DD=np.nan_to_num(D[::2,::2],nan=0)[68:772,78:782][::-1];S=np.maximum(np.where(bat>0,DD,0),np.where(veg>2.5,z+veg,z));O=[]
yy,xx=np.where(libreg);X=np.c_[xx-352+.5,352-yy-.5]
for n,x,y,a,b,c,dm in L:
    d=np.hypot(X[:,0]-x,X[:,1]-y);k=np.where(d<dm*.75)[0];best=None
    for i in k[np.argsort(d[k])][::3]:
        p=X[i];e=z[yy[i],xx[i]]+1.6;t=np.linspace(.04,.86,60);li=p+(np.array([a,b])-p)*t[:,None];h=e+(c-e)*t;s=S[(352-li[:,1]).astype(int).clip(0,703),(li[:,0]+352).astype(int).clip(0,703)];bl=(s>h).mean();sc=d[i]/dm*.6+bl*2.5
        if best is None or sc<best[0]:best=(sc,p,bl)
    print(n,None if best is None else (best[1].round(),round(best[2],2)));O.append([n,*(best[1].tolist() if best else (x,y)),a,b,c])
zs=lambda x,y:float(mnt[int(y+420),int(x+430)])
O.insert(1,['Parvis de la cathédrale',40,15.5,70,11,58]);O.insert(4,['Sur le pont',-92.5,204.8,-172,315,25.5])
for n,a,b in(['Rue de la Banasterie',(258.4,77.7),(268.6,121.5)],['Rue de la Balance',(-65.5,-30.9),(-68.6,-75.8)],['Rue Saint-Étienne',(-219,-98.3),(-257,-74.2)],['Rue Racine',(-118.9,-152.3),(-117,-107.3)],['Rue Joseph-Vernet',(-199.1,-170.3),(-208.6,-214.3)]):O.append([n,*a,*b,zs(*b)+4])
for o in O:
    if o[0].startswith('Pont Saint-Bénézet, depuis'):o[1:3]=[-44,229]  # au sec : le point calculé tombait dans le Rhône
json.dump(O,open('site/data/lieux.json','w',encoding='utf8'),ensure_ascii=False)
