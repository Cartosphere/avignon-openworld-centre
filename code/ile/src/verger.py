"""Jardins de l'est du palais : Jardin du Palais et Jardin du Pape (terrasse, 26-27 m), Verger Urbain V (en contrebas, 23,45 m).
Emprises, murs, niveaux, pergolas et arbres : LiDAR HD, BD TOPO et orthophoto IGN. Mobilier et plantations : photos du ministère de la Culture et de Panoramax (référence seulement).
Appel seul : pose le terrain sous les jardins. Depuis scene.py : place(s) et arbres(A)."""
import numpy as np,pickle,os,shutil,shapely,triangle as tr
from shapely.geometry import Polygon,box,Point,LineString
from shapely.ops import unary_union
from prim import *
O=np.array([141.3,-99.5]);U_=np.array([11.6,35.3]);U_=U_/np.hypot(*U_);V_=np.array([U_[1],-U_[0]])
ab=lambda a,b:O+U_*a+V_*b
def inv(P):d=np.asarray(P)-O;return d@U_,d@V_
WL=np.array([(152.9,-64.2),(141.3,-99.5),(138.6,-110.2)]);B1E=np.array([(138.6,-110.2),(134.4,-121.6)]) # mur de soutènement, puis pied du rempart
EST=np.array([(165.,-68.3),(171.7,-70.3),(171.,-77.4),(168.6,-85.9),(166.,-94.2),(155.5,-116.6),(153.9,-119.6),(152.8,-121.9)]);SUD=np.array([(152.8,-121.9),(135.,-119.5)])
B=pickle.load(open('data/bat.pkl','rb'));ZB=23.45
LO=Polygon(np.r_[WL,[(134.9,-119.6)],SUD[:1],EST[::-1][1:]]).buffer(0)
NR=np.array([.332,.943]);DN=5.6 # normale nord et recul de la façade derrière la terrasse
def batiment_nord(W,RO,TP):
    """le contour IGN englobe une terrasse à 28,4 m : la façade réelle est 5,6 m en arrière"""
    import horloge as HO
    o=np.array([152.8,-64.]);T_=np.array([NR[1],-NR[0]]);P,F,K=RO[426];Q=np.c_[-(P[:,:2]-o)@NR,(P[:,:2]-o)@T_,P[:,2]];Q,F,_=HO.coupe_x(Q,F,-DN);k=Q[:,0]>-DN-.02;Q[k,2]=36.5;P=np.c_[o-Q[:,:1]*NR+Q[:,1:2]*T_,Q[:,2]];K=dict(K) if isinstance(K,dict) else {i:q for i,q in enumerate(K)};A,E=o+NR*DN,np.array([165.,-68.3])+NR*DN
    for w in W:
        if w['b']!=426:continue
        n=w['k'][0];t,z=K[n]
        if n==0:w['a']=A;c=w['L'];w['L']=float(np.hypot(*(w['c']-A)));t=np.asarray(t)-(c-w['L']);i=t>.05;K[0]=(np.r_[0,t[i]],np.r_[36.5,np.asarray(z)[i]])
        if n==9:w['a'],w['c']=E,A;w['L']=float(np.hypot(*(A-E)));K[9]=(np.array([0,w['L']]),np.array([36.5,36.5]))
        if n==8:w['c']=E;w['L']=float(np.hypot(*(E-w['a'])));K[8]=(np.array([0,w['L']]),np.array([36.7,36.5]))
    RO[426]=(P,F,K);e=TP.get(426)
    if e:d=lambda p:(np.asarray(p)[:2]-o)@NR;e['mur']=[q for q in e['mur'] if d(q[0])+d(q[1])>2*DN];e['fait']=[q for q in e['fait'] if d(q[0])+d(q[1])>2*DN];e['chem']=[q for q in e['chem'] if d(q[:2])>DN]
def _haut():
    z=box(104,-127,160,-40).difference(Polygon(np.r_[WL,B1E[1:],[(200,-122),(200,-64.2)]]));z=z.difference(Polygon([(139,-41.5),(158.3,-48.4),(200,-60),(200,-30),(139,-30)]))
    z=z.difference(Polygon([(136,-111.3),(166,-111.3),(166,-130),(133,-130),(133,-121)])) # ferme la fente le long du rempart, sinon le jardin déborde sur la rue
    for i,e in[q for q in((2,.9),(1,.5),(426,.5),(890,.5)) if q[0]<len(B)]:z=z.difference(B[i]['P'].buffer(-e))
    return next(g for g in getattr(z,'geoms',[z]) if g.contains(Point(145,-80)))
UP=_haut();TOUT=unary_union([UP,LO])
lis=lambda x,a,b:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def zh(P):
    a,b=inv(P);return 26.9-.8*lis(-a,3.5,10.5)*lis(-b,8.5,13.)
def triangles(G):
    """triangles d'un polygone quelconque"""
    import mapbox_earcut as ec
    for g in shapely.get_parts(G):
        if g.geom_type!='Polygon' or g.area<1e-4:continue
        R=[np.array(r.coords)[:-1] for r in(g.exterior,*g.interiors)];Q=np.concatenate(R)
        yield from Q[ec.triangulate_float64(Q,np.cumsum([len(r) for r in R]).astype(np.uint32)).reshape(-1,3).astype(int)]
def terrain():
    # data/terrain_av_verger.pkl est posé par sol.py
    T=pickle.load(open('data/terrain_av_verger.pkl','rb'));v=T['v'].astype(float);f=np.asarray(T['f'])
    bat=unary_union([B[i]['P'] for i in(1,2,426,425,890)]).intersection(TOUT.buffer(5));Z=unary_union([TOUT.buffer(.2),bat]).buffer(0);shapely.prepare(Z)
    tri=shapely.polygons(v[f][:,:,:2]);ded=shapely.contains_properly(Z,tri);tou=shapely.intersects(Z,tri)&~ded
    # triangles à cheval : coupés sur le contour, la rue garde son niveau ; 3 cm de jeu pour ne pas doubler les sommets
    nv,nf,n=[v],[f[~ded&~tou]],len(v);Zi=Z.buffer(-.03)
    def pose(P,z):
        nonlocal n
        nv.append(np.c_[P,z]);nf.append(np.arange(n,n+3)[None]);n+=3
    for t in np.where(tou)[0]:
        q=v[f[t]];M=np.linalg.inv(np.c_[q[:,:2],np.ones(3)]);co=M@q[:,2]
        for G,bas in((tri[t].difference(Z),0),(tri[t].intersection(Zi),1)):
            for P in triangles(G):
                if abs((P[1,0]-P[0,0])*(P[2,1]-P[0,1])-(P[1,1]-P[0,1])*(P[2,0]-P[0,0]))<2e-5:continue
                P=P if (P[1,0]-P[0,0])*(P[2,1]-P[0,1])-(P[1,1]-P[0,1])*(P[2,0]-P[0,0])>0 else P[::-1]
                z=np.c_[P,np.ones(3)]@co;pose(P,np.minimum(z,22.9) if bas else z)
    q=v[f[ded]].reshape(-1,3).copy();q[:,2]=np.minimum(q[:,2],22.9);nv.append(q);nf.append(np.arange(n,n+len(q)).reshape(-1,3))
    V,F=np.concatenate(nv),np.concatenate(nf);_,a,b=np.unique(V.round(4),axis=0,return_index=True,return_inverse=True);F=b.reshape(-1)[F];V=V[a];u,c=np.unique(F,return_inverse=True);V,F=V[u],c.reshape(F.shape)
    print('terrain : triangles sous les jardins',int(ded.sum()),'coupés',int(tou.sum()),'total',len(f),'->',len(F));T['v']=V.astype(T['v'].dtype);T['f']=F.astype(f.dtype);pickle.dump(T,open('data/terrain.pkl','wb'))
GRANDS=[(159.5,-95.5,ZB,15.3,5.6),(166.3,-78.2,ZB,12.5,3.6)]
JEUNES=[(157.5,-78,ZB,4.2,1.1),(162.4,-80.8,ZB,3.6,1.),(159.3,-72,ZB,4.,1.2),(155.2,-73.5,ZB,3.6,1.),(148.4,-104,ZB,4.6,1.2),(149.6,-108.6,ZB,5.,1.3),(158.3,-103.2,ZB,3.6,1.),(155.,-110.4,ZB,4.,1.2),(164.6,-85.2,ZB,3.2,1.1),
        (151.,-53.4,26.9,4.4,1.),(149.8,-57.5,26.9,3.4,1.1),(150.2,-66.2,26.9,3.2,1.1),(119.6,-119.,26.1,4.4,1.3),(112.,-117.,26.1,3.2,1.1)]
def pots():return [ab(a,b) for a in(8.5,19.7,30.3) for b in(-8.2,-6.6,-5.,-3.4,-1.8)]
def arbres(A,vis=True):
    k=~shapely.contains(TOUT.buffer(1.5),shapely.points(A[:,:2]));k&=~((A[:,3]>31)&(A[:,0]>90)&(A[:,0]<125)&(A[:,1]<-90)&(A[:,1]>-125));k&=np.hypot(A[:,0]-122.5,A[:,1]+11.5)>1
    print('arbres du jardin : retirés',int((~k).sum()));q=[(*p,float(zh(p[None])[0])+.42,1.9,.42) for p in pots()] if vis else []
    return np.r_[A[k],np.array(GRANDS+JEUNES+q)]
# couleurs sRGB (matière « jardin ») ; la visite choisit la texture d'après la teinte
C=dict(stab=(.97,.91,.76),souple=(.92,.82,.64),beton=(.88,.86,.80),dalle=(.66,.65,.61),gazon=(.48,.53,.31),pre=(.52,.55,.33),terre=(.45,.35,.25),buis=(.36,.48,.26),lierre=(.15,.27,.09),iris=(.42,.53,.30),lav=(.49,.47,.60),sauge=(.50,.56,.42))
ROU=(.17,.080,.045);ORA=(.62,.30,.075);BO=(.33,.20,.10);INOX=(.55,.57,.58);PIB=(.36,.37,.36);TER=(.45,.17,.075);BRZ=(.07,.085,.06)
class Lot:
    """petits volumes regroupés (matière mobilier, couleurs linéaires)"""
    def __init__(s):s.V=[];s.F=[];s.C=[];s.n=0
    def add(s,V,F,c):V=np.asarray(V,float);s.V.append(V);s.F.append(np.asarray(F,int).reshape(-1,3)+s.n);s.C.append(np.repeat(np.array([c],float),len(V),0) if np.ndim(c)==1 else c);s.n+=len(V)
    def poutre(s,p,q,l,h,c):
        """barre de section l (horizontale) × h, de p à q (centres)"""
        p,q=np.asarray(p,float),np.asarray(q,float);d=q-p;L=np.linalg.norm(d)
        if L<1e-6:return
        d/=L;n=np.cross([0,0,1.],d) if abs(d[2])<.98 else np.array([U_[0],U_[1],0]);n/=np.linalg.norm(n);m=np.cross(d,n);n=n*l/2;m=m*h/2;R=np.array([e+i*n+j*m for e in(p,q) for i,j in((-1,-1),(1,-1),(1,1),(-1,1))])
        for f in((0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,6,7),(3,2,1,0)):s.add(R[list(f)],[[0,1,2],[0,2,3]],c)
    def bloc(s,c,u,a,b,z0,z1,col):s.poutre([*(np.asarray(c)-np.asarray(u)*a),(z0+z1)/2],[*(np.asarray(c)+np.asarray(u)*a),(z0+z1)/2],2*b,z1-z0,col)
    def tube(s,L,r,c,n=6,ouvert=False):
        L=np.asarray(L,float);R=[]
        for i,p in enumerate(L):
            d=L[min(i+1,len(L)-1)]-L[max(i-1,0)];d/=np.linalg.norm(d);k=np.cross([0,0,1.],d);k=k/np.linalg.norm(k) if np.linalg.norm(k)>1e-3 else np.array([1.,0,0]);m=np.cross(d,k);t=np.linspace(np.pi,2*np.pi,n) if ouvert else np.arange(n)*2*np.pi/n;R.append(p+r*(np.cos(t)[:,None]*k+np.sin(t)[:,None]*m))
        V=np.concatenate(R);F=[]
        for i in range(len(L)-1):
            for j in range(n-1 if ouvert else n):a,b=i*n+j,i*n+(j+1)%n;F+=[[a,b,b+n],[a,b+n,a+n]]
        F=np.array(F)
        s.add(V,np.r_[F,F[:,::-1]] if ouvert else F,c)
    def rev(s,c,prof,n,col):
        for (r0,z0),(r1,z1) in zip(prof[:-1],prof[1:]):
            A,B_=reg(c,max(r0,1e-3),n,np.pi/n),reg(c,max(r1,1e-3),n,np.pi/n);i=np.arange(n);j=(i+1)%n;s.add(np.r_[np.c_[A,np.full(n,z0)],np.c_[B_,np.full(n,z1)]],np.r_[np.c_[i,j,j+n],np.c_[i,j+n,i+n]],col)
    def boule(s,c,r,col,fin=False,g=None):
        c=np.asarray(c,float);r=np.broadcast_to(r,3);n,m=(8,5) if fin else (5,3);th=np.linspace(0,np.pi,m+1);V=np.array([[np.sin(t)*np.cos(p),np.sin(t)*np.sin(p),np.cos(t)] for t in th for p in np.arange(n)*2*np.pi/n]);k=1 if g is None else 1+g.normal(0,.09,(len(V),1));F=[]
        for i in range(m):
            for j in range(n):a,b=i*n+j,i*n+(j+1)%n;F+=[[a,a+n,b+n],[a,b+n,b]]
        s.add(c+V*r*k,F,col)
    def pose(s,sc,mat):
        if s.n:sc.add(mat,np.concatenate(s.V),np.concatenate(s.F),None,np.concatenate(s.C))
VERTS=[] # houppes de feuilles de la visite : x,y,z,axe x,axe y,½ longueur,½ largeur,½ hauteur,nombre,taille,r,v,b
def feuilles(c,u,a,b,h,n,t,col):VERTS.append([*[float(q) for q in c],float(u[0]),float(u[1]),a,b,h,int(n),t,*col])
def haie(J,c,u,a,b,z,h,vis,g,col='buis',feu=True):
    c,u=np.asarray(c,float),np.asarray(u,float);v=np.array([-u[1],u[0]]);pr=np.array([(-1,0),(-1.04,.6),(-.86,1.),(0,1.03),(.86,1.),(1.04,.6),(1,0)] if vis else [(-1,0),(-.9,1),(.9,1),(1,0)]);n=max(2,int(a*2/.4)+1) if vis else 2;m=len(pr);x=np.linspace(-a,a,n);k=np.array(C[col])
    P=np.concatenate([np.c_[c+u*q+v*(pr[:,:1]*b),z+pr[:,1]*h] for q in x]);
    if vis:P+=g.normal(0,.022,P.shape)*(np.tile(pr[:,1],n)>0)[:,None]
    F=[[i*m+j,(i+1)*m+j,(i+1)*m+j+1] for i in range(n-1) for j in range(m-1)]+[[i*m+j,(i+1)*m+j+1,i*m+j+1] for i in range(n-1) for j in range(m-1)];o=(n-1)*m;F+=[[0,j,j+1] for j in range(1,m-1)]+[[o,o+j+1,o+j] for j in range(1,m-1)]
    J.add(P,np.array(F),np.clip(k*g.uniform(.86,1.12)*(1+(.10*g.normal(size=(len(P),1)) if vis else 0))*(.72+.34*np.tile(pr[:,1],n))[:,None],0,1))
    if vis and feu:feuilles([*c,z+h*.55],u,a,b*1.02,h*.5,a*b*150+a*h*110,.24,(.95,1.02,.95))
VIS=[True]
def nappe(J,p0,du,dv,nu,nv,ep,g,col,trous=0.):
    """feuillage en nappe (lierre, vigne) : grille bosselée"""
    p0,du,dv=(np.asarray(q,float) for q in(p0,du,dv));N=np.cross(du,dv);N/=np.linalg.norm(N);i,j=np.meshgrid(np.arange(nu+1),np.arange(nv+1),indexing='ij');bord=(i>0)&(i<nu)&(j>0)&(j<nv);e=np.where(bord,g.uniform(.25,1,i.shape),.0)*ep
    P=p0+du*((i+g.uniform(-.25,.25,i.shape)*bord)/nu)[...,None]+dv*((j+g.uniform(-.25,.25,i.shape)*bord)/nv)[...,None]+N*e[...,None];q=lambda a,b:a*(nv+1)+b;F=[]
    for a in range(nu):
        for b in range(nv):
            if g.random()>=trous:F+=[[q(a,b),q(a+1,b),q(a+1,b+1)],[q(a,b),q(a+1,b+1),q(a,b+1)]]
    if not VIS[0]:F=F+[f[::-1] for f in F]
    J.add(P.reshape(-1,3),F,np.clip(np.array(C[col])*g.uniform(.75,1.25,(i.size,1)),0,1))
def pergola(L,P0,P1,l,z,h,vis,pas,bord=0.,travees=None):
    """acier Corten : deux files de poteaux, longerons, lattes. P0->P1 = file côté mur, l = largeur (vers la droite)"""
    P0,P1=np.asarray(P0,float),np.asarray(P1,float);D=np.hypot(*(P1-P0));u=(P1-P0)/D;v=np.array([u[1],-u[0]])*np.sign(l);l=abs(l);n=travees or max(1,round(D/3.8));Z=lambda q:float(z(q[None])[0]) if callable(z) else z;zt=Z((P0+P1)/2)+h
    for i in range(n+1):
        for e in(0,l):q=P0+u*(D*i/n)+v*e;L.poutre([*q,Z(q)-.1],[*q,zt],.11,.11,ROU)
        L.poutre([*(P0+u*(D*i/n)-v*.25),zt+.05],[*(P0+u*(D*i/n)+v*(l+.7)),zt+.05],.07,.14,ROU)
    for e in(0,l):L.poutre([*(P0+v*e-u*.3),zt+.05],[*(P1+v*e+u*.3),zt+.05],.07,.14,ROU)
    for q in np.arange(0,D+.01,pas):L.poutre([*(P0+u*q-v*.3),zt+.15],[*(P0+u*q+v*(l+.8)),zt+.15],.045,.05,ROU)
    if vis:
        for e in(l/3,2*l/3,l+.6):L.poutre([*(P0+v*e-u*.3),zt+.2],[*(P1+v*e+u*.3),zt+.2],.04,.04,ROU)
    return u,v,zt
def grille(L,p,q,z,vis,h=1.0,pas=.125):
    p,q=np.asarray(p,float),np.asarray(q,float);D=np.hypot(*(q-p));u=(q-p)/D
    for e in(.08,h):L.poutre([*p,z+e],[*q,z+e],.04,.035,ROU)
    n=max(1,round(D/1.9))
    for i in range(n+1):w=p+u*(D*i/n);L.poutre([*w,z-.05],[*w,z+h],.05,.05,ROU)
    for x in np.arange(.1,D,pas if vis else .5):w=p+u*x;L.poutre([*w,z+.08],[*w,z+h],.018,.018 if vis else .03,ROU)
def sols(s,vis):
    R=lambda a0,a1,b0,b1:Polygon([ab(a0,b0),ab(a1,b0),ab(a1,b1),ab(a0,b1)]);W=LineString(np.r_[WL,B1E[1:]]);E=LineString(EST[:7]);F_=np.array([120.4,-108.2]);pal=unary_union([B[i]['P'] for i in(1,2,890)])
    bas=[('terre',W.buffer(1.4)),('beton',W.buffer(4.75).intersection(box(100,-130,200,-66.3))),('terre',R(-4.,14.3,4.6,5.7)),('terre',E.buffer(2.1).intersection(box(100,-116.5,200,-50))),('gazon',R(-3.2,14.3,5.7,17.4).buffer(-1.5).buffer(1.5))]+[('gazon',R(14.3+.42*i,14.3+.42*i+.13,5.,17.5)) for i in range(1,5)]+[('beton',R(14.3,16.3,4.6,17.6)),('dalle',R(16.3,21.9,4.6,17.6)),('souple',R(-30,-3.9,4.75,30)),('stab',LO)]
    hau=[('beton',R(a-.75,a+.75,-19.8,-1.)) for a in(8.5,19.7,30.3)]+[('terre',q) for q in massifs(pal)]+[('stab',Point(F_).buffer(4.9,16)),('stab',LineString([F_,ab(-7.,-18.5)]).buffer(.9)),('gazon',R(-2.4,41,-40,-21.6).difference(pal.buffer(2.4))),('pre',R(-40,-8.9,-60,-9.).difference(pal.buffer(1.3))),('stab',UP)]
    for G,Z,nom in((LO,bas,'bas'),(UP,hau,'haut')):
        l=unary_union([G.boundary]+[g.boundary.intersection(G) for _,g in Z]);l=shapely.set_precision(shapely.node(l),.02);P={};S=[]
        for g in getattr(l,'geoms',[l]):
            q=np.asarray(g.coords)
            for a_,b_ in zip(q[:-1],q[1:]):
                i,j=(P.setdefault((round(float(w[0]),3),round(float(w[1]),3)),len(P)) for w in(a_,b_))
                if i!=j:S.append((min(i,j),max(i,j)))
        t=tr.triangulate(dict(vertices=np.array(list(P)),segments=np.array(sorted(set(S)))),'pq20a2.5' if vis else ('pa14' if nom=='haut' else 'p'));v,f=t['vertices'],t['triangles'];c=v[f].mean(1);p=shapely.points(c);k=shapely.contains(G.buffer(.02),p);f,c,p=f[k],c[k],p[k];A=v[f];f=np.where((np.cross(A[:,1]-A[:,0],A[:,2]-A[:,0])>0)[:,None],f,f[:,::-1])
        nz=np.full(len(f),-1);noms=[n for n,_ in Z]
        for i,(_,g) in enumerate(Z):nz[(nz<0)&shapely.contains(g,p)]=i
        for n in set(noms):
            q=np.isin(nz,[i for i,m in enumerate(noms) if m==n])
            if not q.any():continue
            w,e=np.unique(f[q],return_inverse=True);X=v[w];z=np.full(len(X),ZB) if nom=='bas' else zh(X);g=np.random.default_rng(len(X));s.add('jardin',np.c_[X,z],e.reshape(-1,3),None,np.clip(np.array(C[n])*(1+.045*g.normal(size=(len(X),1))),0,1))
def massifs(pal):
    r=[]
    for a0,a1 in((-1.6,7.3),(9.7,18.5),(20.9,29.1),(31.5,39.6)):
        for b0,b1 in((-9.4,-3.),(-19.6,-12.2)):
            q=Polygon([ab(a0,b0),ab(a1,b0),ab(a1,b1),ab(a0,b1)])
            if a0>31:q=Polygon([ab(a0,b) if i<2 else ab(a1,b) for i,b in enumerate((-13.8,-5.4,-5.4,-13.8))]) if b0>-10 else None
            if q is None or q.intersection(pal.buffer(1.8)).area>.35*q.area:continue
            q=q.difference(pal.buffer(1.8)).intersection(UP.buffer(-.9))
            if q.geom_type=='Polygon' and q.area>12:r.append(q)
    return r
def place(s,vis=True):
    g=np.random.default_rng(1365);VIS[0]=vis;J,L=Lot(),Lot();VG_=Lot() if vis else J;VERTS.clear();sols(s,vis);pal=unary_union([B[i]['P'] for i in(1,2,890)]);zt=lambda p:float(zh(np.asarray(p,float)[None])[0])
    def pan(m,a,c,ep,z0,z1,cote=1,rab=.25):
        a,c=np.asarray(a,float),np.asarray(c,float);D=np.hypot(*(c-a));u=(c-a)/D;n=np.array([u[1],-u[0]])*cote;boite(s,m,(a+c)/2+n*ep/2,u,D/2+rab,ep/2,z0,z1)
    # mur de soutènement et parapet (le dernier mètre et demi s'ouvre sur l'escalier)
    d2=(WL[2]-WL[1])/np.hypot(*(WL[2]-WL[1]));F2=WL[2]-d2*1.55
    for a,c,q in((WL[0],WL[1],.2),(WL[1],WL[2],0)):pan('rempart',a,c,.75,22.4,26.86,1,q)
    for a,c in((WL[0],WL[1]),(WL[1],F2)):pan('rempart',a,c,.45,26.8,28.2,1,0);u=(c-a)/np.hypot(*(c-a));n=np.array([u[1],-u[0]]);boite(s,'taille',(a+c)/2+n*.22,u,np.hypot(*(c-a))/2,.29,28.2,28.31)
    for a in(27.5,15.5,4.):prisme(s,'rempart',rect(ab(a,.35),U_,.62,.42),22.4,25.9,True,rect(ab(a,.12),U_,.55,.15))
    # murs est et sud : soubassement épais, chemin de ronde, mur haut en retrait
    for i_,(a,c) in enumerate(zip(EST[:-1],EST[1:])):
        if i_==3:w=np.array([-.94,.27])*.55;a,c=a+w,c+w # une maison s'adosse ici au mur
        pan('rempart',a,c,1.35,21.,26.9,-1);u=(c-a)/np.hypot(*(c-a));n=-np.array([u[1],-u[0]]);boite(s,'rempart',(a+c)/2+n*.55,u,np.hypot(*(c-a))/2+.25,.27,26.8,28.7)
    u=(SUD[1]-SUD[0])/np.hypot(*(SUD[1]-SUD[0]));n=np.array([u[1],-u[0]]);n=n if n[1]<0 else -n;Ls=np.hypot(*(SUD[1]-SUD[0]))
    for a,b,z0,z1 in((-.3,Ls-3.5,22.4,28.9),(Ls-3.5,Ls-1.7,25.85,28.9),(Ls-1.7,Ls+.3,22.4,28.9)):boite(s,'rempart',SUD[0]+u*(a+b)/2+n*.55,u,(b-a)/2,.55,z0,z1,z0>25)
    m=SUD[0]+u*(Ls-2.6)
    for d0,d1,z1 in((-.25,1.6,ZB-.13),(1.55,2.4,ZB-.32)):boite(s,'taille',m+n*(d0+d1)/2,u,.95 if z1>23.2 else 1.3,(d1-d0)/2,22.,z1) # seuil de la porte sud
    tour(s,'rempart',(157.3,-118.7),[(2.55,20.8),(2.45,28.),(1.9,28.),(1.9,27.2),(0,27.2)],18 if vis else 9)
    # mur nord : moellon, lierre, passage vers la place de la Manutention
    a,c=np.array([153.2,-64.75]),np.array([165.2,-68.85]);D=np.hypot(*(c-a));u=(c-a)/D;n=np.array([u[1],-u[0]]);n=n if n[1]<0 else -n
    boite(s,'rempart',(a+c)/2-n*.3,u,D/2+.2,.3,22.4,28.9);m=a+u*2.6;boite(s,'sombre',m+n*.02,u,.75,.02,ZB,ZB+2.35);[boite(s,'taille',m+n*.05+u*e,u,.16,.07,ZB,ZB+2.35) for e in(-.9,.9)];boite(s,'taille',m+n*.05,u,1.06,.07,ZB+2.35,ZB+2.7)
    for x in np.arange(-.7,.71,.14 if vis else .35):L.poutre([*(m+n*.1+u*x),ZB+.05],[*(m+n*.1+u*x),ZB+2.3],.025,.025,ROU)
    q=a+u*4.2+n*.02;nappe(VG_,[*q,ZB+.2],[*(u*(D-4.2)),0],[0,0,5.4],14 if vis else 5,9 if vis else 3,.75,g,'lierre')
    if vis:feuilles([*(a+u*(D+4.2)/2+n*.45),ZB+3.],u,(D-4.2)/2,.35,2.7,1500,.55,(.68,.82,.75))
    # terrasse plantée au-dessus du mur nord, édicule d'angle et façade reculée (LiDAR)
    k=lambda t,d:np.array([152.8,-64.])+NR*d+np.array([NR[1],-NR[0]])*t;q=np.array([k(0,0),k(12.95,0),k(12.95,DN+.2),k(0,DN+.2)]);J.add(np.c_[q,np.full(4,28.42)],[[0,1,2],[0,2,3]],np.array(C['pre'])*.8);boite(s,'pierre',k(1.15,2.8),NR,3.,1.15,22.4,35.2);boite(s,'rempart',k(12.9,2.8),NR,3.,.25,21.5,28.9)
    for t,d in((4.5,1.2),(6.3,3.2),(8.2,1.),(9.6,2.6),(11.6,1.4)):
        r=g.uniform(.6,1.1);VG_.boule([*k(t,d),28.9],[r,r,.8],np.array(C['buis'])*g.uniform(.8,1.1),vis,g)
        if vis:feuilles([*k(t,d),29.],NR,r,r,.8,170,.4,(1.,1.05,.95))
    # escalier entre les deux jardins, au pied du rempart (photo Panoramax de 2017)
    w=(B1E[0]-B1E[1])/np.hypot(*(B1E[0]-B1E[1]));e=np.array([w[1],-w[0]]);N=20;s0=4.3;g_=.3
    for i in range(N):boite(s,'taille',B1E[1]+w*(s0+g_*(i+.5))+e*.62,w,g_/2+.002,.66,22.6,ZB+(26.9-ZB)*(i+1)/N)
    boite(s,'taille',B1E[1]+w*(s0+g_*N+1.6)+e*.62,w,1.6,.66,22.6,26.9);p=B1E[1]+w*s0+e*1.24;q=p+w*g_*N;r=q+w*3.15
    for h in(.5,1.):L.poutre([*p,ZB+h],[*q,26.9+h],.04,.04,ROU);L.poutre([*q,26.9+h],[*r,26.9+h],.04,.04,ROU)
    for x in np.linspace(0,1,8 if vis else 4):k=p+(q-p)*x;L.poutre([*k,ZB+(26.9-ZB)*x-.1],[*k,ZB+(26.9-ZB)*x+1.],.03,.03,ROU)
    L.poutre([*r,26.8],[*r,27.9],.05,.05,ROU)
    # --- Verger Urbain V
    pas=.62 if vis else 1.9;P=[ab(33.6,1.6),ab(.6,1.6)];u,v,z1=pergola(L,P[0],P[1],-3.15 if (np.array([(P[1]-P[0])[1],-(P[1]-P[0])[0]])@V_)<0 else 3.15,ZB,3.55,vis,pas)
    e2=np.array([d2[1],-d2[0]]);e2=e2*np.sign(e2@V_);p,q=WL[1]+d2*.9+e2*1.6,WL[2]+d2*.2+e2*1.7;pergola(L,p,q,3.1*(1 if np.array([(q-p)[1],-(q-p)[0]])@e2>0 else -1),ZB,3.55,vis,pas)
    for a0,a1,t in((12,33.8,.12),(3,11,.5)): # grimpantes : denses au nord (orthophoto), jeunes au sud
        nappe(VG_,[*ab(a0,1.2),z1+.22],[*(U_*(a1-a0)),0],[*(V_*3.9),0],int((a1-a0)/(.9 if vis else 3.)),5 if vis else 2,.28,g,'buis',t+(.4 if vis else 0))
        if vis:feuilles([*ab((a0+a1)/2,3.1),z1+.28],U_,(a1-a0)/2,2.1,.28,(a1-a0)*(46 if t<.3 else 16),.62,(.95,1.05,.85))
    for a in np.arange(1.,34,3.67):
        if vis:feuilles([*ab(a,4.75),ZB+1.5],U_,.16,.16,1.6,34,.34,(1.,1.1,.9))
    grille(L,ab(-3.8,4.85),ab(13.6,4.85),ZB,vis);grille(L,ab(22.5,4.85),ab(33.,4.85),ZB,vis)
    def touffes(p,q,b,pas,n,h,col):
        p,q=np.asarray(p,float),np.asarray(q,float);D=np.hypot(*(q-p));u=(q-p)/D;v=np.array([-u[1],u[0]])
        for x in np.arange(.1,D,pas):
            for _ in range(n):
                k=p+u*(x+g.uniform(-.2,.2))+v*g.uniform(-b,b);t=g.uniform(0,6.28);d=np.array([np.cos(t),np.sin(t)]);o=np.array([-d[1],d[0]])*.025;f=k+d*g.uniform(.05,.28);z=touffes.z(k);VG_.add([[*(k-o),z],[*(k+o),z],[*f,z+h*g.uniform(.65,1.1)]],[[0,1,2]],np.array(C[col])*g.uniform(.8,1.2))
    touffes.z=lambda k:ZB
    touffes(ab(-3.8,5.25),ab(14,5.25),.3,.3 if vis else 1.4,7 if vis else 3,.62,'iris')
    # fontaine sèche : bancs et cubes de béton, buses dans le dallage
    for a,b,l in((22.3,12.,2.4),(15.9,13.,2.4),(16.7,6.6,.5),(21.4,6.6,.5)):L.bloc(ab(a,b),V_,l,.42,ZB-.05,ZB+.52,PIB)
    if vis:
        for a in np.linspace(17.6,20.6,4):
            for b in np.linspace(8,15.5,6):L.rev(ab(a,b),[(.07,ZB+.012),(0,ZB+.014)],8,(.05,.05,.05))
    # longs bancs de bois et arbustes au pied du mur est
    for a,c,t0,t1 in((EST[2],EST[3],1.,7.8),(EST[3],EST[4],.6,8.),(EST[4],EST[5],1.2,10.5)):
        D=np.hypot(*(c-a));u=(c-a)/D;n=np.array([u[1],-u[0]]);n=n if n[0]<0 else -n
        for x in np.arange(t0,t1,2.3):
            m=a+u*(x+1.1)+n*2.45;L.bloc(m,u,1.12,.27,ZB+.36,ZB+.46,ORA);L.bloc(m-n*.24,u,1.12,.035,ZB+.46,ZB+.62,ORA);L.bloc(m,u,1.05,.2,ZB-.02,ZB+.36,ORA)
        for x in np.arange(.6,D-.3,1.15 if vis else 2.3):
            h=g.uniform(.7,1.7);m=a+u*x+n*g.uniform(.7,1.3);r=g.uniform(.4,.65);VG_.boule([*m,ZB+h*.5],[r,r,h*.55],np.array(C[g.choice(['buis','sauge','iris'])])*g.uniform(.8,1.15),vis,g)
            if vis:feuilles([*m,ZB+h*.55],u,r,r,h*.5,130,.30,(1.,1.05,.95))
    if vis: # tuteurs des jeunes arbres
        for x,y,z,h,r in JEUNES[:9]:
            for i,j in((-1,-1),(1,-1),(1,1),(-1,1)):L.tube([[x+i*.42,y+j*.42,z-.05],[x+i*.42,y+j*.42,z+1.35]],.035,BO,5)
            for i,j,k,l in((-1,-1,1,-1),(1,-1,1,1),(1,1,-1,1),(-1,1,-1,-1)):
                for e in(.55,1.28):L.poutre([x+i*.42,y+j*.42,z+e],[x+k*.42,y+l*.42,z+e],.03,.05,BO)
    # aire de jeux : tour de bois, passerelle de cordes, toboggan, animaux sculptés
    f=np.array([-.985,-.17]);f=np.array([(155-147.2),-.5])/np.hypot(155-147.2,.5);T1,T2=np.array([147.2,-112.8]),np.array([153.6,-113.2])
    def touret(c,h,pl):
        k=np.array([-f[1],f[0]])
        for i,j in((-1,-1),(1,-1),(1,1),(-1,1)):q=c+f*i*.95+k*j*.95;L.tube([[*q,ZB-.1],[*q,ZB+h]],.08,BO,6 if vis else 4)
        L.bloc(c,f,1.05,1.05,ZB+pl-.08,ZB+pl,ORA)
        for sg in(-1,1):
            for x in np.arange(-.9,.91,.2 if vis else .6):q=c+f*x+k*sg*.95;L.poutre([*q,ZB+pl],[*q,ZB+pl+.95],.09,.03,BO)
            L.poutre([*(c-f*.95+k*sg*.95),ZB+pl+1.],[*(c+f*.95+k*sg*.95),ZB+pl+1.],.06,.08,BO)
        for i in(-1,1):L.poutre([*(c-f*1.1+k*i*.95),ZB+h],[*(c+f*1.1+k*i*.95),ZB+h],.08,.12,BO)
    touret(T1,4.6,2.1);touret(T2,3.8,2.1);k=np.array([-f[1],f[0]]);p,q=T1+f*1.05,T2-f*1.05;D=np.hypot(*(q-p));fl=lambda x,h:ZB+2.05+h-.35*4*x*(1-x)
    for sg in(-.6,.6):
        for h in(0,.5,1.):L.tube([[*(p+(q-p)*x+k*sg),fl(x,h)] for x in np.linspace(0,1,7 if vis else 3)],.018,(.25,.2,.13),4 if vis else 3)
    for x in np.linspace(.03,.97,16 if vis else 7):L.poutre([*(p+(q-p)*x-k*.6),fl(x,0)],[*(p+(q-p)*x+k*.6),fl(x,0)],.12,.05,BO)
    if vis:
        for x in np.linspace(.05,.95,14):
            for sg in(-.6,.6):L.tube([[*(p+(q-p)*x+k*sg),fl(x,0)],[*(p+(q-p)*(x+.03)+k*sg),fl(x,1.)]],.01,(.25,.2,.13),3)
    a=T1+k*1.;L.tube([[*(a+k*x),ZB+z] for x,z in((0,2.12),(.5,2.05),(1.2,1.6),(2.6,.72),(3.3,.36),(3.9,.3))],.34,INOX,9 if vis else 4,True)
    if vis: # sangliers et ourson de bois
        for x,y,t,e in((144.6,-108.4,.6,.75),(143.4,-110.2,1.4,.5)):
            d=np.array([np.cos(t),np.sin(t)]);c=np.array([x,y]);L.boule([*c,ZB+.55*e],[.6*e*abs(d[0])+.3*e*abs(d[1]),.6*e*abs(d[1])+.3*e*abs(d[0]),.34*e],BO,True);L.boule([*(c+d*.62*e),ZB+.52*e],.24*e,BO,True);L.tube([[*(c+d*.7*e),ZB+.48*e],[*(c+d*1.05*e),ZB+.36*e]],.1*e,BO,6)
            for i in(-.35,.35):
                for j in(-.17,.17):q=c+d*i*e+np.array([-d[1],d[0]])*j*e;L.tube([[*q,ZB],[*q,ZB+.45*e]],.07*e,BO,5)
    # --- Jardin du Palais : massifs réguliers, haies taillées, rigole de pierre, pots
    for q in massifs(pal):
        c=np.array(q.exterior.coords);a_,b_=inv(c[:,:2]);xs=np.arange(a_.min()+.75,a_.max()-.4,1.5);z=26.9
        for i in range(len(c)-1):
            m=(c[i]+c[i+1])/2;d=c[i+1]-c[i];D=np.hypot(*d)
            if D>.3:boite(s,'taille',m,d/D,D/2+.06,.07,zt(m)-.2,zt(m)+.10)
        for i,x in enumerate(xs):
            l=LineString([ab(x,b_.min()-1),ab(x,b_.max()+1)]).intersection(q.buffer(-.45))
            if l.is_empty or l.length<1.5:continue
            e=np.array(l.coords) if l.geom_type=='LineString' else np.array(max(l.geoms,key=lambda t:t.length).coords);m=(e[0]+e[-1])/2;D=np.hypot(*(e[-1]-e[0]));d=(e[-1]-e[0])/D;z=zt(m)
            if i%2==0:haie(J,m,d,D/2,.30,z,.55,vis,g)
            else:
                k_=['lav','sauge','iris'][(i//2+len(xs))%3];touffes.z=lambda k,z=z:z
                if k_=='iris':touffes(e[0],e[-1],.25,.3 if vis else 1.3,7 if vis else 3,.5,'iris')
                else:
                    for x_ in np.arange(.35,D-.2,1.6) if not vis else ():VG_.boule([*(e[0]+d*x_),z+.14],[.6,.31,.26],np.array(C[k_])*g.uniform(.8,1.02))
                    if vis:touffes(e[0],e[-1],.27,.17,8,.42,'sauge')
                    if vis:feuilles([*m,z+.25],d,D/2,.3,.2,D*46,.15,(1.2,1.15,2.) );vis and k_=='lav' and touffes(e[0],e[-1],.28,.22,6,.62,'lav')
    for a0,a1 in((-1.8,7.6),(9.4,18.8),(20.6,29.4),(31.2,39.)):
        for b in(-11.1,-10.5):boite(s,'taille',ab((a0+a1)/2,b),U_,(a1-a0)/2,.11,26.6,26.98)
        boite(s,'bassin',ab((a0+a1)/2,-10.8),U_,(a1-a0)/2,.22,26.6,26.92)
    for a in(8.5,19.7,30.3):boite(s,'taille',ab(a,-10.8),V_,.75,.62,26.6,26.99)
    for p in pots():
        z=zt(p);L.rev(p,[(.27,z),(.40,z+.5),(.45,z+.52),(.45,z+.62),(.38,z+.62),(0,z+.56)] if vis else [(.27,z),(.45,z+.6),(0,z+.56)],12 if vis else 5,TER)
        if not vis:VG_.boule([*p,z+1.55],[.55,.55,.6],C['buis'],False,g);L.poutre([*p,z+.5],[*p,z+1.2],.07,.07,BO)
    # --- Jardin du Pape : grande pergola et fontaine au griffon
    pas=.7 if vis else 2.2;p,q=ab(-4.4,-28.6),ab(-4.4,-4.4);D=pergola(L,p,q,3.2*(1 if np.array([(q-p)[1],-(q-p)[0]])@U_<0 else -1),zh,4.4,vis,pas);z=D[2]
    nappe(VG_,[*ab(-8.,-28),z+.24],[*(V_*8),0],[*(U_*3.8),0],8 if vis else 3,5 if vis else 2,.25,g,'buis',.8 if vis else .45)
    if vis:
        feuilles([*ab(-6.1,-24),z+.25],V_,4.2,1.9,.25,150,.62,(1.,1.1,.85))
        for b in np.arange(-28.6,-4,8.07):feuilles([*ab(-4.4,b),27.9],U_,.15,.15,1.6,30,.34,(1.,1.1,.9))
    c=np.array([120.4,-108.2]);z=zt(c);ph=np.pi/8;Q=lambda r:reg(c,r,8,ph)
    for i,r in enumerate((3.,2.62,2.24)):prisme(s,'taille',Q(r),z-.3 if i==0 else z+.15*i-.01,z+.15*(i+1))
    z+=.45;prisme(s,'taille',Q(1.78),z,z+.12);prisme(s,'taille',Q(1.70),z+.12,z+.80,False);prisme(s,'taille',Q(1.80),z+.80,z+.92,False)
    for r0,r1,z0,z1 in((1.80,1.52,z+.92,z+.92),(1.52,1.52,z+.92,z+.5)): # margelle et paroi intérieure
        A,B_=Q(r0),Q(r1);[s.quad('taille',[[*A[i],z0],[*A[(i+1)%8],z0],[*B_[(i+1)%8],z1],[*B_[i],z1]]) for i in range(8)]
    prisme(s,'bassin',Q(1.53),z+.3,z+.72)
    for i in range(8):boite(s,'taille',Q(1.71)[i],(Q(1.)[i]-c),.07,.09,z+.12,z+.8,False)
    prisme(s,'taille',reg(c,.34,8,ph),z+.4,z+.98);prisme(s,'taille',reg(c,.22,8,ph),z+.98,z+1.62);n=16 if vis else 8;tour(s,'taille',c,[(.22,z+1.55),(.40,z+1.66),(.72,z+1.84),(.76,z+1.93),(.66,z+1.93),(.55,z+1.85),(0,z+1.84)],n);tour(s,'bassin',c,[(.64,z+1.885),(0,z+1.89)],n);tour(s,'taille',c,[(.13,z+1.84),(.10,z+2.15),(.16,z+2.2),(0,z+2.24)],8)
    L.boule([*c,z+2.42],[.20,.12,.15],BRZ,vis);L.boule([c[0]+.17,c[1],z+2.60],[.08,.07,.09],BRZ,vis);L.poutre([c[0]+.22,c[1],z+2.6],[c[0]+.32,c[1],z+2.56],.03,.03,BRZ) # griffon de bronze
    for sg in(-1,1):J_=np.array([[c[0]+.02,c[1]+sg*.09,z+2.45],[c[0]-.22,c[1]+sg*.20,z+2.74],[c[0]-.16,c[1]+sg*.12,z+2.44]]);L.add(J_,[[0,1,2],[0,2,1]],BRZ)
    if vis:
        for i in range(4):t=i*np.pi/2+.4;d=np.array([np.cos(t),np.sin(t)]);L.tube([[*(c+d*x),z+h] for x,h in((.74,1.9),(.90,1.82),(1.02,1.5),(1.08,.72))],.012,(.6,.68,.72),4)
        for _ in range(330): # prairie fleurie
            t,r=g.uniform(0,6.28),g.uniform(5.3,11);k=c+r*np.array([np.cos(t),np.sin(t)])
            if UP.buffer(-1.6).contains(Point(k)) and inv(k)[0]<-9.4:z_=zt(k);touffes.z=lambda k,z_=z_:z_;touffes(k,k+[.12,0],.15,.3,4,g.uniform(.25,.5),g.choice(['iris','iris','sauge','lav']))
    # pavillon de pierre : porte et petites baies
    a,b=np.array([128.4,-106.8]),np.array([125.9,-113.7]);u=(b-a)/np.hypot(*(b-a));n=np.array([u[1],-u[0]]);n=n if n[0]<0 else -n
    for x,z0,w,h in((3.2,26.1,.55,2.3),(1.6,30.4,.4,1.1),(5.4,30.4,.4,1.1)):m=a+u*x;boite(s,'taille',m+n*.03,u,w+.2,.05,z0-.1,z0+h+.22);boite(s,'sombre',m+n*.07,u,w,.02,z0,z0+h)
    J.pose(s,'jardin');VG_ is J or VG_.pose(s,'jardin_feuille');L.pose(s,'mobilier');print('jardins : %d triangles de jardin, %d de mobilier, %d houppes'%(sum(len(q[1]) for q in s.m['jardin']),sum(len(q[1]) for q in s.m['mobilier']),len(VERTS)))
if __name__=='__main__':terrain()
