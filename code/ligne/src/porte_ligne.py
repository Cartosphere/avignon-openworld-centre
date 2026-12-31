"""Porte de la Ligne, porte Saint-Joseph et poterne Saint-Lazare (carré ligne).
Plan : BD TOPO (IGN) ; hauteurs : LiDAR HD (IGN) ; axe de la rue : OpenStreetMap. Composition des deux faces de la porte de la Ligne :
photos libres de Wikimedia Commons et de Panoramax, consultées et non reproduites. Intérieur du passage et porte latérale : estimés."""
import numpy as np,triangle as tr
from shapely.geometry import Polygon,box
from prim import *
from ordre import *
from eglises import contour
from remparts import _mitre
import portes_ville as PV
O=np.array([734.,434.]);p_=lambda *a:np.array(a,float)-O
MAT='calcaire';FOND,MOUL,CLAIR=(.60,.54,.44),(.88,.81,.68),(.98,.92,.79)   # nu et joints, moulures, pierres en relief
SO,SE,NO,NE=p_(416.3,224.8),p_(430.8,226.4),p_(419.1,233.8),p_(426.5,234.3)
AO=np.array([p_(*q) for q in((419.1,233.8),(418.2,231.9),(417.4,230.8),(416.6,230.2),(415.6,230.0))])   # aile ouest, de la travée au pilier d'angle
AE=np.array([p_(*q) for q in((430.2,231.75),(428.6,232.0),(427.2,233.0),(426.5,234.3))])                # aile est, du pilier d'angle à la travée
ZT=27.93;ZC=26.0                       # terrasse ; dessous de la corniche des ailes
NU=((0,416.2),(556,583),(640,668))  # courtines sans mâchicoulis (photos Panoramax)
def lisse(x):return any(a<x+O[0]<b for a,b in NU)
def coupe(REM):
    """scinde les courtines là où leur couronnement change"""
    from shapely.geometry import LineString
    X=[e-O[0] for q in NU for e in q];R=[]
    for g in REM:
        P=np.asarray(g.coords)[:,:2];l=[P[0]]
        for a,c in zip(P[:-1],P[1:]):
            for x in sorted([x for x in X if min(a[0],c[0])+1.5<x<max(a[0],c[0])-1.5],reverse=bool(a[0]>c[0])):k=a+(c-a)*(x-a[0])/(c[0]-a[0]);l.append(k);R.append(LineString(l));l=[k]
            l.append(c)
        R.append(LineString(l))
    return R
def est(b):c=b['P'].centroid;return b['nature']=='Tour, donjon' and np.hypot(*(np.array([c.x,c.y])-p_(423.3,229.5)))<6
def arbres(A):
    A=np.asarray(A);x,y=A[:,0]+O[0],A[:,1]+O[1];k=((x<434)&(y>350))|(x<350)|((abs(x-423.2)<8.5)&(y>223)&(y<240));print('arbres retirés',int(k.sum()));return A[~k]
def mobilier(I):
    """rien dans la porte ni dans le coin qui appartient au carré de l'île"""
    n=0;R={}
    for k,L in I.items():
        try:
            M=[]
            for q in L:
                x,y=float(q[0])+O[0],float(q[1])+O[1]
                if (x<434 and y>350) or (abs(x-423.2)<8 and 224<y<236):n+=1
                else:M.append(q)
            R[k]=M
        except(TypeError,IndexError,ValueError):R[k]=L
    print('objets retirés',n);return R
def courbe(P,n=9):
    """arrondit une ligne brisée sans déplacer ses sommets"""
    from scipy.interpolate import CubicSpline
    d=np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T))];return CubicSpline(d,P,bc_type='natural')(np.linspace(0,d[-1],n))
def balaye(s,mat,P,prof):
    """profil [(saillie, altitude)...] poussé le long de P, extérieur à droite"""
    n=np.array([(lambda u:np.array([u[1],-u[0]]))((c-a)/np.hypot(*(c-a))) for a,c in zip(P[:-1],P[1:])]);d=np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T))]
    V={e:_mitre(P,e,n) for e in {e for e,_ in prof}};h=np.r_[0,np.cumsum(np.hypot(*np.diff(np.array(prof),axis=0).T))]+prof[0][1]
    for i in range(len(P)-1):
        for (e0,z0),(e1,z1),h0,h1 in zip(prof[:-1],prof[1:],h[:-1],h[1:]):
            s.quad(mat,[[*V[e0][i],z0],[*V[e0][i+1],z0],[*V[e1][i+1],z1],[*V[e1][i],z1]],np.array([[d[i],h0],[d[i+1],h0],[d[i+1],h1],[d[i],h1]])/E_)
    return V
def bloc(F,pol,e,mat=None):
    """pierre de contour quelconque, en saillie de e"""
    for g in getattr(pol,'geoms',[pol]):
        if g.is_empty or g.geom_type!='Polygon' or g.area<1e-3:continue
        q=np.array(g.exterior.coords)[:-1];q=q if Polygon(q).exterior.is_ccw else q[::-1];n=len(q);t=tr.triangulate(dict(vertices=q,segments=[(i,(i+1)%n) for i in range(n)]),'p');f=t['triangles'];T=t['vertices'][f];k=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]);f=np.where((k>0)[:,None],f,f[:,::-1])
        F.s.tri(mat or F.m,np.array([F.P(x,z,e) for x,z in t['vertices']]),f,CLAIR)
        for i in range(n):a,b=q[i],q[(i+1)%n];F.s.quad(mat or F.m,[F.P(*a,-.02),F.P(*b,-.02),F.P(*b,e),F.P(*a,e)],None,np.repeat([MOUL],4,0))
def bossage(F,x0,x1,z0,z1,e=.06,h=.37,j=.05,creux=None):
    """assises horizontales séparées par des joints creux ; creux : polygone à respecter"""
    n=max(1,int(round((z1-z0)/(h+j))));p=(z1-z0)/n
    for i in range(n):
        g=box(x0,z0+i*p,x1,z0+(i+1)*p-j);bloc(F,g if creux is None else g.difference(creux),e)
def arcade(F,xm,w,zs,re,n,plafond,e,clef):
    """claveaux rayonnants à joints creux, clef saillante (demi-largeur bas, haut, dessous, dessus, saillie)"""
    lim=box(xm-9,zs-.02,xm+9,plafond);k0,k1,kz0,kz1,ke=clef;K=Polygon([(xm-k0,kz0),(xm+k0,kz0),(xm+k1,kz1),(xm-k1,kz1)])
    for i in range(n):
        a,b=np.pi*i/n+.012,np.pi*(i+1)/n-.012;t=np.linspace(a,b,4);R=re+.55
        q=np.r_[np.c_[xm+(w+.03)*np.cos(t),zs+(w+.03)*np.sin(t)],[[xm+R*np.cos(b),zs+R*np.sin(b)],[xm+R*np.cos(a),zs+R*np.sin(a)]]]
        bloc(F,Polygon(q).buffer(0).intersection(lim).intersection(box(xm-re,0,xm+re,99)).difference(K.buffer(.02)),e)
    bloc(F,K,ke)
def anneau(s,F,xm,W,zs,w,za,e,sens):
    """joue intérieure entre la chambre (W) et l'arc (w), au retrait e, vue du passage"""
    g=Polygon(contour(xm,W,-.7,zs,0,18)).difference(Polygon(contour(xm,w,-.8,za,0,18)))
    for q in getattr(g,'geoms',[g]):
        r=np.array(q.exterior.coords)[:-1];n=len(r);t=tr.triangulate(dict(vertices=r,segments=[(i,(i+1)%n) for i in range(n)]),'p');f=t['triangles'];T=t['vertices'][f];k=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]);s.tri('rempart',np.array([F.P(x,z,-e) for x,z in t['vertices']]),np.where((k<0)[:,None],f,f[:,::-1]))
def bornes(F,xm,w,sol):
    for g in(-1,1):
        c=np.array(F.P(xm+g*(w+.12),0,.32)[:2]);z=float(sol(*c));tour(F.s,MAT,c,[(.30,z-.2),(.29,z+.35),(.22,z+.68),(.12,z+.8),(.01,z+.83)],10)
def ligne(s,sol,GT):
    n0=sum(s.ntri().values());g=float(sol(*((NO+NE)/2+[0,.6])));gs=float(sol(*(p_(423.9,225.0))));bas=-.9
    # --- face vers le Rhône
    F=Fac(s,NE,NO,g,MAT);xm=F.L/2;w,zs=1.87,3.57;top=ZT-g;s.teinte=FOND;F.perce([arc(xm,w,bas+.1,zs,0,18)],bas,top,ep=.9);s.teinte=MOUL
    arcade(F,xm,w,zs,2.66,13,5.86,.065,(.19,.26,zs+w+.02,5.98,.20))
    for q in(-1,1):
        X=lambda a,b:sorted((xm+q*a,xm+q*b))
        bossage(F,*X(w+.02,2.66),.30,5.86,.065,creux=box(xm-2.66,zs,xm+2.66,9));F.bx(*X(w+.02,2.70),bas,.30,.12)
        a,b=X(2.72,3.52);F.bx(a,b,.42,5.74,.15);F.bx(a-.07,b+.07,bas,.42,.22)
        for z0,z1,e in((5.74,5.84,.19),(5.84,5.95,.23),(5.95,6.10,.28)):F.bx(a-(e-.15),b+(e-.15),z0,z1,e)
        bossage(F,*X(3.54,F.L/2),.30,5.86,.055);F.bx(*X(3.54,F.L/2),bas,.30,.10)
    F.bx(0,F.L,6.10,6.22,.10);F.bx(0,F.L,6.22,6.30,.15)
    z=F.corniche(-.04,F.L+.04,7.05,[(.09,.08),(.10,.15),(.07,.20),(.15,.34),(.08,.40)]);F.bx(-.02,F.L+.02,z,top-.12,.12);F.bx(-.05,F.L+.05,top-.12,top+.02,.18)
    # plaque sur le pilastre de droite, vu du quai
    x=xm+3.12;F.peint(x-.36,x+.36,2.45,3.05,.185,.14,(.78,.77,.72))
    for i,t in enumerate(('PORTE','DE LA LIGNE')):F.texte(t,x,2.80-i*.20,.075,GT,(.12,.11,.10),.18)
    bornes(F,xm,w,sol)
    # --- ailes concaves
    zg=min(g,gs)-.9;PR=[(0.,zg),(0.,ZC),(.08,ZC+.03),(.08,ZC+.12),(.17,ZC+.17),(.27,ZC+.30),(.27,ZC+.37),(-.28,ZC+.44),(-.28,ZT)];H=[]
    for k,P in enumerate((courbe(AO),courbe(AE,8))):
        V=balaye(s,MAT,P,PR);H.append(V[-.28]);d=np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T))]
        for a,b,m in((P[0],P[1],'t' if k==0 else 'p'),(P[-2],P[-1],'p' if k==0 else 't')):
            f=Fac(s,a,b,g,MAT);l=min(f.L,.5);x0=0 if (k==0)==(m=='t') else f.L-l;bossage(f,x0,x0+l,.30,ZC-g-.12,.06);f.bx(x0,x0+l,bas,.30,.11)
        i=len(P)//2-1
        if k==0:f=Fac(s,P[i],P[i+1],g,MAT);f.plaque(R_(f.L/2-.11,f.L/2+.11,5.05,5.80),.012,'sombre');f.bx(f.L/2-.17,f.L/2+.17,4.97,5.05,.05)
        # about de la corniche contre la courtine
        e=P[-1] if k==0 else P[0];u=(P[-1]-P[-2]) if k==0 else (P[0]-P[1]);u=u/np.hypot(*u);N=np.array([u[1],-u[0]])*(1 if k==0 else -1)
        q=[[*(e+N*a),zz] for a,zz in PR[1:]]+[[*(e+N*-.28),ZC]];c=np.mean(q,0);
        for a,b in zip(q,q[1:]+q[:1]):s.add(MAT,[a,b,c,a,c,b],[[0,1,2],[3,4,5]],uvn(np.array([a,b,c,a,c,b]),np.array([[*u,0.]]*6)))
    # --- flancs au-dessus des courtines
    for a,b in((AO[-1],SO),(SE,AE[0])):f=Fac(s,a,b,0,MAT);f.perce([],zg,ZT)
    # --- face vers la ville
    S=Fac(s,SO,SE,gs,MAT);xs=float((p_(423.9,225.64)-SO)@S.u);ws,zz=1.92,3.72;ts=ZT-gs;s.teinte=FOND;S.perce([arc(xs,ws,bas+.1,zz,0,18)],bas,ts,ep=.9);s.teinte=MOUL
    arcade(S,xs,ws,zz,2.78,13,6.42,.06,(.21,.30,zz+ws+.02,6.46,.30))
    for q in(-1,1):
        X=lambda a,b:sorted((xs+q*a,xs+q*b))
        bossage(S,*X(ws+.02,3.22),.34,zz,.06);bossage(S,*X(2.80,3.22),zz,6.42,.06);S.bx(*X(ws+.02,3.26),bas,.34,.13)
        S.bx(*X(3.26,3.52),.34,6.42,.03);b=(S.L-xs) if q>0 else xs;S.bx(*X(3.26,b),bas,.34,.10);S.bx(*X(b-.5,b),.34,6.42,.03)
    S.corniche(-.03,S.L+.03,6.42,[(.12,.07),(.13,.12),(.10,.20)]);S.bx(-.02,S.L+.02,ts-.10,ts+.02,.05)
    for q,l in((-1,('RUE DU REMPART','DE LA LIGNE')),(1,('RUE DU REMPART','SAINT-LAZARE'))):
        x=xs+q*2.62;S.peint(x-.30,x+.30,2.32,2.66,.085,.05,(.02,.05,.22))
        for i,t in enumerate(l):S.texte(t,x,2.52-i*.125,.055,GT,(.9,.9,.9),.09)
    bornes(S,xs,ws,sol)
    # --- chambre voûtée entre les deux arcs
    W=2.30;zv=23.62;cf=contour(0,W,-.7,zv,0,18);cf[[0,-1],1]=min(g,gs)-.7
    A=[np.array([*F.P(xm-x,0,-.9)[:2],z]) for x,z in cf];B=[np.array([*S.P(xs+x,0,-.9)[:2],z]) for x,z in cf];m=np.array([*((F.a+F.c)/2+(S.a+S.c)/2)/2,g+1.6]);m[:2]=(np.array(F.P(xm,0,0)[:2])+np.array(S.P(xs,0,0)[:2]))/2
    for i in range(len(cf)-1):PV.quadv(s,'rempart',[A[i],A[i+1],B[i+1],B[i]],m)
    anneau(s,F,xm,W,zv-g,w,zs,.9,-1);anneau(s,S,xs,W,zv-gs,ws,zz,.9,-1)
    # porte de service dans la joue ouest
    a,b=A[0][:2],B[0][:2];f=Fac(s,b,a,min(g,gs)+.05,MAT) if np.cross(a-b,m[:2]-b)<0 else Fac(s,a,b,min(g,gs)+.05,MAT);x=f.L*.42;f.peint(x-.5,x+.5,0,2.1,.03,-.03,(.09,.055,.035));f.ruban([(x-.6,0),(x-.6,2.2),(x+.6,2.2),(x+.6,0)],-.02,.07,.18)
    # --- terrasse
    t=np.r_[[NE],[NO],H[0],[SO],[SE],H[1]];pol=Polygon(t).buffer(0);pol=max(getattr(pol,'geoms',[pol]),key=lambda q:q.area);r=np.array(pol.exterior.coords)[:-1];n=len(r);k=tr.triangulate(dict(vertices=r,segments=[(i,(i+1)%n) for i in range(n)]),'p');f=k['triangles'];T=k['vertices'][f];c=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]);s.tri(MAT,np.c_[k['vertices'],np.full(len(k['vertices']),ZT)],np.where((c>0)[:,None],f,f[:,::-1]))
    print('porte de la Ligne : %d triangles, sol quai %.2f, ville %.2f, arc %.2f m'%(sum(s.ntri().values())-n0,g,gs,2*w))
def joseph(s,sol,GT):
    PV.grande(s,sol,GT,'Saint-Joseph',p_(587.9,205.6),(-.33,-.944),2.0,2.75,.12,None,R=5.,inter=True)
def lazare(s,sol,GT):
    c=p_(920.,69.);v=np.array([-.08,-.997]);v/=np.hypot(*v);H=sorted([h for dz in(.5,1.,1.4,1.8) for h in PV.faces(s,c,v,float(sol(*c))+dz,R=7.)],key=lambda h:h[0]);print('parements',[round(h[0],2) for h in H])
    if len(H)<2:print('poterne Saint-Lazare : mur introuvable',len(H));return
    a,b=c+v*(H[0][0]),c+v*(H[-1][0]);za,zb=float(sol(*(a-v*.8)))+.02,float(sol(*(b+v*.8)))+.02;D=np.hypot(*(b-a));n=max(1,int(np.ceil(abs(za-zb)/.17)));q=lambda d:za+(zb-za)*(np.floor(min(max(d/D,0),.999)*(n+1))/n if abs(za-zb)>.08 else d/D)
    PV.coude(s,[a,b],.62,q,2.25);print('poterne Saint-Lazare : épaisseur %.1f m, quai %.2f, rue %.2f, %d marches'%(D,za,zb,n))
def place(s,sol,GT):
    ligne(s,sol,GT)
    s.teinte=None
    for f in(joseph,lazare):f(s,sol,GT)
