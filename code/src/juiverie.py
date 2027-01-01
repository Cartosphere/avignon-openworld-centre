"""Haut de la rue de la Vieille Juiverie : mur de soutènement et rampe vers la terrasse du Rocher.
Le relevé au mètre y faisait un talus ; tracé et altitudes repris sur les points LiDAR HD bruts (rue 30,4 m, rampe de 30,7 à 33,9 m, parapet 1,05 m au-dessus de la rampe)."""
import numpy as np,shapely
from shapely.geometry import Polygon,LineString
W=[(-23.75,72.6),(-24.1,76.),(-25.0,80.),(-26.05,83.5),(-27.2,86.8),(-28.3,90.),(-29.6,93.5),(-31.3,97.7)];N=[W[-1],(-27.6,99.1),(-23.9,100.5),(-21.5,101.4),(-21.6,108.9)]
S5=[(-21.1,73.3),(-23.8,89.6)];A_=lambda p:np.array(p,float)
RUE=Polygon([*W,(-33.,97.5),(-33.,92.),(-29.,72.6)]);RAMPE=Polygon([*W,*[(-29.,98.5),(-27.6,99.1),(-23.9,100.5),(-21.5,101.4),(-20.,101.4),(-20.,93.),S5[1],S5[0]]]).buffer(0)
TERR=Polygon([(-21.5,101.4),(-21.6,108.9),(-19.,108.9),(-19.,101.4)]);PARC=Polygon([*N,(-25.,112.),(-33.,112.),(-33.,97.5)]).buffer(0)
YR=[72.6,74.,77.,80.,83.,86.,89.,92.,97.];ZR=[30.95,31.4,31.85,32.35,32.82,33.28,33.75,33.9,34.0]
def niveau(p,z,k):
    x,y=p[:,0],p[:,1]
    if k=='rue':t=np.minimum(z,np.interp(y,[72,80,90],[30.55,30.42,30.32]));w=np.clip((x+33.)/1.2,0,1)
    elif k=='rampe':
        t=np.interp(y,YR,ZR)+1.25*np.clip((x+23.)/2.2,0,1)*np.clip((y-97.)/4,0,1);w=np.where(y<93,1.,np.clip((-20.-x)/1.5,0,1))
    elif k=='terr':t=np.full(len(z),35.2);w=np.clip((-19.-x)/1.5,0,1)
    else:t=np.minimum(z,np.interp(y,[101,104,108],[29.6,29.9,30.3]));w=np.clip(np.minimum((x+33.)/1.5,(112.-y)/1.5),0,1)
    return z*(1-w)+t*w
def terrain(T):
    from verger import triangles
    if T.get('juiverie'):return T
    v=T['v'].astype(float);f=np.asarray(T['f']);Z={'rue':RUE,'rampe':RAMPE,'terr':TERR.difference(RAMPE),'parc':PARC.difference(RUE).difference(RAMPE)};Z={k:g.difference(LineString(W+N[1:]).buffer(.02)) for k,g in Z.items()};U=shapely.union_all(list(Z.values()));mur=LineString(W+N[1:]).buffer(.02)
    shapely.prepare(U);t3=shapely.polygons(v[f][:,:,:2]);tou=shapely.intersects(U,t3);nv,nf,n=[v],[f[~tou]],len(v)
    for t in np.where(tou)[0]:
        c=v[f[t]];co=np.linalg.lstsq(np.c_[c[:,:2]-c[0,:2],np.ones(3)],c[:,2],rcond=None)[0];pl=lambda p:np.clip(np.c_[p-c[0,:2],np.ones(len(p))]@co,c[:,2].min(),c[:,2].max())
        L=[(t3[t].difference(U).difference(mur),None)]+[(t3[t].intersection(g),k) for k,g in Z.items() if g.intersects(t3[t])]
        for g,k in L:
            for h in shapely.get_parts(g):
                if h.geom_type!='Polygon' or h.area<1e-5:continue
                for A in triangles(shapely.get_parts(shapely.segmentize(h,1.5))):
                    a2=(A[1,0]-A[0,0])*(A[2,1]-A[0,1])-(A[1,1]-A[0,1])*(A[2,0]-A[0,0])
                    if abs(a2)<2e-5:continue
                    A=A if a2>0 else A[::-1];z=pl(A);nv.append(np.c_[A,z if k is None else niveau(A,z,k)]);nf.append(np.arange(n,n+3)[None]);n+=3
    V,F=np.concatenate(nv),np.concatenate(nf);us=np.unique(F);mp=np.full(len(V),-1);mp[us]=np.arange(len(us));T=dict(T);T['v'],T['f'],T['juiverie']=V[us].astype(T['v'].dtype),mp[F].astype(f.dtype),True
    print('rue de la Vieille Juiverie : %d facettes recoupées'%tou.sum());return T
def ruptures(RU):
    """le mur du Rocher ne barre plus le haut de la rampe ; les deux nouveaux murs s'ajoutent"""
    RU=dict(RU);l=dict(RU['s5']);l['p']=l['p'][2:];l['e']=[e for e in l['e'] if (A_(e[0])[1]+A_(e[1])[1])/2<89.6 and (A_(e[0])[0]+A_(e[1])[0])/2>-23.9];RU['s5']=l
    def pose(n,P,haut,bas,par):
        q=np.array(shapely.segmentize(LineString(P),2.5).coords);e=[]
        for a,b in zip(q[:-1],q[1:]):
            d=(b-a)/np.hypot(*(b-a));e.append((a,b,np.array([haut(a),haut(b)]),np.array([bas(a),bas(b)]),(a+b)/2+np.array([-d[1],d[0]])*.5))
        RU[n]=dict(n=n,t='mur',p=[tuple(c) for c in P],par=par,e=e)
    pose('juiverie',W,lambda p:float(np.interp(p[1],YR,ZR)),lambda p:float(np.interp(p[1],[72,80,90],[30.55,30.42,30.32])),.91)
    pose('juiverie_nord',N,lambda p:34.0+1.2*float(np.clip((p[0]+25.)/3.5,0,1)),lambda p:float(np.interp(p[1],[97.7,101,104,108],[30.0,29.6,29.9,30.3])),.91);return RU
def sols(D='site/data/'):
    """rampe et terrasse : revêtement de la terrasse voisine au lieu de l'herbe"""
    import cv2
    M=cv2.imread(D+'masque.png',cv2.IMREAD_UNCHANGED);P=cv2.imread(D+'pave.png',cv2.IMREAD_UNCHANGED);g=RAMPE.union(TERR).buffer(.6).union(Polygon([(-23.8,89.6),(-20,101.4),(-15,101.),(-17,88)]))
    F=cv2.imread(D+'profil.png',cv2.IMREAD_UNCHANGED);co=lambda I,q:tuple(int(c) for c in I[int((352-85)*q),int((352-17.5)*q)])
    for I,f in((M,lambda q:(0,0,255)),(P,lambda q:co(P,q)),(F,lambda q:co(F,q))):
        q=I.shape[0]/704.;c=f(q);cv2.fillPoly(I,[np.round(np.c_[(np.array(g.exterior.coords)[:,0]+352)*q,(352-np.array(g.exterior.coords)[:,1])*q]).astype('i4')],c);print(I.shape,c)
    cv2.imwrite(D+'masque.png',M);cv2.imwrite(D+'pave.png',P);cv2.imwrite(D+'profil.png',F,[cv2.IMWRITE_PNG_COMPRESSION,9])
if __name__=='__main__':sols()
