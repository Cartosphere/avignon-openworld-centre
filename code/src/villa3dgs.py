"""Villa Créative : relevé 3DGS de l'auteur -> même format compact que le jardin du Rocher (voir parc3dgs.py)."""
import numpy as np,json,gzip,sys,cv2,pickle,types
from scipy.spatial import cKDTree
from scipy.spatial.transform import Rotation as Ro
from scipy import ndimage as nd
sys.path.insert(0,'src');from lcc import lire
src=open('src/parc3dgs.py',encoding='utf8').read();ns={'np':np,'gzip':gzip};exec(src[src.index('def range_'):src.index('MNT=')],ns);range_=ns['range_']
R=json.load(open('data/repere.json'));cg,sg=np.cos(R['g']),np.sin(R['g']);A=np.array([[cg,sg,0],[0,0,1],[sg,-cg,0]])
J=json.load(open('est/villa/pose.json'));M3=np.eye(3);M3[:2,:2]=J['M'];tl=np.array([*J['t'],J['z']]);RT=A@M3;OE=np.array([734.,-350.,-R['alt']])
D_='J:/Drive partagés/Technologies Immersives/villa creative/lcc-result'
def est(p):return p.astype('f8')@M3.T+tl
def quat(q):
    v=np.stack([q&1023,(q>>10)&1023,(q>>20)&1023],1)/1023*2**.5-.5**.5;k=(q>>30)&3;g=np.sqrt(np.clip(1-(v**2).sum(1),0,1));o=np.empty((len(q),4))
    for i in range(4):
        m=k==i;r=[j for j in range(4) if j!=i];o[m,i]=g[m]
        for a,b in enumerate(r):o[m,b]=v[m,a]
    return o
po=np.array([a['T'] for a in json.load(open('est/villa/poses.json'))['poses']])[::12];pe=est(po);sol=cKDTree(pe[:,:2])
X0,Y0,N,C=-26.,132.,512,.24
s2=np.load('est/villa/s2.npz');p2=est(s2['p'])
def ij(e):return ((e[:,0]-X0)/C).astype(int),((e[:,1]-Y0)/C).astype(int)
def dans(i,j):return (i>=0)&(i<N)&(j>=0)&(j<N)
i,j=ij(p2);m=dans(i,j)&(s2['c'][:,3]>80);D=np.zeros((N,N));np.add.at(D,(j[m],i[m]),1);D=cv2.GaussianBlur(D,(0,0),1./C)/C**2
gx,gy=np.meshgrid(X0+(np.arange(N)+.5)*C,Y0+(np.arange(N)+.5)*C);dp=sol.query(np.c_[gx.ravel(),gy.ravel()])[0].reshape(N,N)
Z=(D>32)&(dp<15)|(dp<3.5);Z=nd.binary_closing(Z,iterations=int(2.5/C))
B=pickle.load(open('est/data/bat.pkl','rb'));bv=np.zeros((N,N),'u1')
from shapely.geometry import Polygon,Point;from shapely.ops import unary_union;import shapely
COUR=Polygon([(18.9,178.9),(15.3,195.1),(52.3,203.2),(55.8,187.3)]).buffer(5.6,join_style=2)
BAT=unary_union([b['P'].buffer(1.3) for b in B if b['P'].distance(Point(30,190))<75]);shapely.prepare(BAT)
for k,b in enumerate(B):
    P=b['P'].buffer(-1.7,join_style=2)
    if k==1623:P=P.difference(COUR) # la galerie d'ardoise est relevée, on la garde
    for g in getattr(P,'geoms',[P]):
        if g.is_empty:continue
        q=np.array(g.exterior.coords)[:,:2]
        if q[:,0].max()<X0 or q[:,0].min()>X0+N*C or q[:,1].max()<Y0 or q[:,1].min()>Y0+N*C:continue
        t=np.zeros((N,N),'u1');f=lambda c:[np.round((np.array(c)[:,:2]-[X0,Y0])/C).astype('i4')];cv2.fillPoly(t,f(q),1);[cv2.fillPoly(t,f(h.coords),0) for h in g.interiors];bv|=t
Z&=bv==0;l0=np.array([[13.,140.6],[80.,149.2]]);u=l0[1]-l0[0];Z&=((gx-l0[0,0])*-u[1]+(gy-l0[0,1])*u[0])/np.hypot(*u)>-1.1 # la grille sur l'avenue ferme le jardin
Z=nd.binary_opening(Z,iterations=int(1.2/C));l,n=nd.label(Z);Z=l==1+np.argmax(np.bincount(l.ravel())[1:]);din=nd.distance_transform_edt(Z)*C;print('zone',int(Z.sum()*C*C),'m²')
# carte : repère du monde (x, z), 512 px
W=lambda e:(e+OE)@A.T
co=W(np.array([[x,y,19.] for x in(X0,X0+N*C) for y in(Y0,Y0+N*C)]));wx,wz=co[:,0].min(),co[:,2].min();wc=max(np.ptp(co[:,0]),np.ptp(co[:,2]));a_=(np.arange(N)+.5)/N*wc;ax,az=np.meshgrid(wx+a_,wz+a_)
L=np.c_[ax.ravel(),np.zeros(N*N),az.ravel()]@A;L[:,:2]-=OE[:2];zi=nd.map_coordinates(np.clip(din/4,0,1),[(L[:,1]-Y0)/C-.5,(L[:,0]-X0)/C-.5],order=1,cval=0).reshape(N,N)
cv2.imwrite('site/data/villa_zone.png',(zi*255).astype('u1'));cv2.imwrite('est/villa/zone.png',np.hstack([np.flipud(np.clip(din/4,0,1)*255),np.flipud((D/300*255).clip(0,255))]))
ch=W(pe-[0,0,.0]);ch=ch[::3];json.dump(dict(x=float(wx),z=float(wz),c=float(wc),chemin=np.round(ch,2).ravel().tolist(),d=[11,13.5],plein='villa.bin',leger='villa_leger.bin'),open('site/data/villa.json','w'))
def choix(e,c,s):
    i,j=ij(e);m=dans(i,j)&(c[:,3]>9)&(s.max(1)<1.1)&(e[:,2]<37)&(e[:,2]>16.5);m[m]&=Z[j[m],i[m]];return m
AUTOS=[(-10.,1.6,169.5,184.5,0),(7.5,14.,221.,229.5,0)] # véhicules garés : plaques et inscriptions fondues dans la couleur voisine
def retouche(p,c,s,q,e,m):
    c=c.copy();f=c[:,:3].astype('f4')/255;mx,mn=f.max(1),f.min(1)
    k=np.where(m&(e[:,2]>22.6)&(mn>.52)&((mx-mn)<.20*mx))[0];d=~shapely.contains_xy(BAT,e[k,0],e[k,1]);m=m.copy();m[k[d]]=False # ciel pris dans les branches
    for x0,x1,y0,y1,_ in AUTOS:
        w=np.where(m&(e[:,0]>x0)&(e[:,0]<x1)&(e[:,1]>y0)&(e[:,1]<y1)&(e[:,2]>18.26)&(e[:,2]<21.4))[0]
        if len(w)<100:continue
        a=c[w,3]/255.;t=cKDTree(e[w]);u=np.unique(np.round(e[w]/.09).astype(int),axis=0,return_inverse=True);n=u[1].max()+1;iv=u[1].ravel();W_=np.bincount(iv,a,n)[:,None]+1e-6;cm=np.stack([np.bincount(iv,a*f[w,i],n) for i in range(3)],1);pc=np.stack([np.bincount(iv,a*e[w,i],n) for i in range(3)],1)/W_
        V=cKDTree(pc);G=V.query(pc,k=110)[1];K=W_[G].sum(1);mo=cm[G].sum(1)/K;c[w,:3]=(mo[iv]*255).clip(0,255)
    return p,c,s,q,e,m
def lot(p,c,s,q,e,m):
    r=Ro.from_matrix(RT)*Ro.from_quat(quat(q[m]));o=r.as_quat()[:,[3,0,1,2]];return W(e[m]).astype('f4'),s[m].astype('f8'),o,c[m,:3],c[m,3]/255
def niveau(k):
    p,c,s,q=lire(D_,k);e=est(p);return p,c,s,q,e,choix(e,c,s)
from concurrent.futures import ThreadPoolExecutor as TP
with TP(3) as x:n3,n4,_=list(x.map(lambda f:f(),[lambda:niveau(3),lambda:niveau(4),lambda:0]))
n2=(s2['p'],s2['c'],s2['s'],s2['q'],p2,choix(p2,s2['c'],s2['s']))
with TP(3) as x:n2,n3,n4=list(x.map(lambda n:retouche(*n),(n2,n3,n4)))
# contrôle de l'orientation : les points des façades doivent être plats contre le mur
g=1.5;cel=lambda e:np.round(e/g).astype(np.int64)@[1,4096,16777216]
P=np.unique(np.round(np.concatenate([n2[4][n2[5]],n3[4][n3[5]]])/g).astype(np.int64),axis=0);pr=P[(sol.query((P*g)[:,:2])[0]<float(sys.argv[1]) )&((P*g)[:,2]<27)]@np.array([1,4096,16777216])
n2[5][:]&=np.isin(cel(n2[4]),pr);n3[5][:]&=~np.isin(cel(n3[4]),pr);print('fins',n2[5].sum(),'moyens',n3[5].sum(),'léger',n4[5].sum())
with TP(2) as x:list(x.map(lambda a:range_(*a),[(*[np.concatenate(v) for v in zip(lot(*n2),lot(*n3))],'site/data/villa.bin'),(*lot(*n4),'site/data/villa_leger.bin')]))
