"""Pont Édouard-Daladier, bateaux à quai et berge des allées de l'Oulle (secteur ouest).
Pont : axe, profil du tablier, abscisses des piles et courbe des voûtes relevés dans le LiDAR HD (IGN) ; deux caissons de béton et pile à avant-becs d'après des descriptions publiées.
Bateaux : position, longueur et hauteur d'après l'orthophoto et le LiDAR ; coque et ponts génériques, sans nom ni marque. Garde-corps, éclairage et passerelles : aspect supposé."""
import numpy as np
from prim import *
import lot as VG
DEC=np.array([742.,50.]);A_=np.array([-657.72,40.19])+DEC;B_=np.array([-352.14,-74.35])+DEC;U=(B_-A_)/np.hypot(*(B_-A_));N_=np.array([-U[1],U[0]])
# profil en long du tablier (abscisse, altitude), médianes du LiDAR
PZ=np.array([(-12,25.75),(-8,25.81),(4,25.99),(16,26.31),(28,26.62),(40,26.89),(52,27.17),(64,27.43),(76,27.69),(88,27.91),(100,28.06),(112,28.17),(124,28.22),(136,28.21),(148,28.15),(160,27.99),(172,27.77),(184,27.49),(196,27.16),(208,26.75),(220,26.32),(232,25.83),(244,25.35),(256,24.90),(268,24.43),(280,23.94),(292,23.47),(304,23.0),(316,22.51),(322,22.27)])
zt=lambda s:float(np.interp(s,PZ[:,0],PZ[:,1]))-.08
# travées : début, fin, naissance ; tout le reste est plein
TRAV=[(19.,35.,18.4,0),(38.5,55.5,18.4,0),(59.,77.,18.2,0),(88.5,163.,15.8,1),(171.,245.,15.8,1),(257.,276.,16.6,0),(278.,298.,17.,0),(300.,317.,16.4,0)]
BET=np.array([.60,.575,.52]);W=6.9
P2=lambda s,e:A_+U*s+N_*e
def sous(s):
    for a,b,z0,m in TRAV:
        if a<=s<=b:c=zt((a+b)/2)-(1.35 if m else 1.15);t=(2*s-a-b)/(b-a);return min(z0+(min(c,zt(s)-1.1)-z0)*np.sqrt(max(0,1-t*t)),zt(s)-1.1)
    return None
def quad(s,mat,Q,vers,C):
    """face tournée vers la direction donnée"""
    Q=np.asarray(Q,float);n=np.cross(Q[1]-Q[0],Q[2]-Q[0]);n=n if np.abs(n).sum()>1e-9 else np.cross(Q[2]-Q[0],Q[3]-Q[0]);s.quad(mat,Q if n@np.asarray(vers,float)>0 else Q[::-1],None,np.repeat([tuple(C)],4,0))
def pont(s,sol,leger):
    J=VG.Lot();n3=np.array([*N_,0.]);u3=np.array([*U,0.]);S=[-10.]
    for a,b,_,m in TRAV:
        k=(14 if not leger else 8) if not m else (40 if not leger else 18);S+=list((a+b)/2-(b-a)/2*np.cos(np.linspace(0,np.pi,k+1)))
    S=np.unique(np.round(np.r_[S,322.,np.arange(-10,322,6.)],3));S=S[np.r_[True,np.diff(S)>.02]];P3=lambda x,e,z:[*P2(x,e),z]
    for a,b in zip(S[:-1],S[1:]):
        m=(a+b)/2;za,zb=zt(a),zt(b);tr_=next((t for t in TRAV if t[0]-1e-3<=m<=t[1]+1e-3),None)
        # chaussée, trottoirs, bordures
        for e0,e1,h,c in((-4.4,4.4,0.,(.235,.232,.228)),(-7.0,-4.4,.24,(.56,.54,.50)),(4.4,7.0,.24,(.56,.54,.50))):quad(s,'trottoir',[P3(a,e0,za+h),P3(b,e0,zb+h),P3(b,e1,zb+h),P3(a,e1,za+h)],(0,0,1),c)
        for e,sg in((-4.4,1),(4.4,-1)):quad(s,'trottoir',[P3(a,e,za),P3(b,e,zb),P3(b,e,zb+.24),P3(a,e,za+.24)],n3*sg,(.62,.60,.56))
        for sg in(-1,1):
            f=lambda e0,z0,e1,z1,v,c:quad(s,'enduit',[P3(a,sg*e0,za+z0),P3(b,sg*e0,zb+z0),P3(b,sg*e1,zb+z1),P3(a,sg*e1,za+z1)],v,np.array(c)*BET)
            f(7.3,-.42,7.3,.30,n3*sg,(1.05,)*3);f(7.3,.30,7.0,.30,(0,0,1),(1.05,)*3);f(7.0,.24,7.0,.30,-n3*sg,(1.,)*3);f(W,-.50,7.3,-.42,(0,0,-1),(.55,)*3)
            # tympans
            if tr_:z0a,z0b=(sous(np.clip(a,tr_[0],tr_[1])),sous(np.clip(b,tr_[0],tr_[1])))
            else:z0a,z0b=[min(float(sol(*P2(x,sg*W))),18.)-1. if not 80<x<250 else 14.5 for x in(a,b)]
            quad(s,'enduit',[P3(a,sg*W,z0a),P3(b,sg*W,z0b),P3(b,sg*W,zb-.42),P3(a,sg*W,za-.42)],n3*sg,BET)
        if tr_:
            z0a,z0b=(sous(np.clip(x,tr_[0],tr_[1])) for x in(a,b));om=.62
            if tr_[3]: # deux caissons séparés
                for sg in(-1,1):
                    quad(s,'enduit',[P3(a,sg*1.5,z0a),P3(b,sg*1.5,z0b),P3(b,sg*W,z0b),P3(a,sg*W,z0a)],np.array([0,0,-1.]),BET*.66)
                    quad(s,'enduit',[P3(a,sg*1.5,z0a),P3(b,sg*1.5,z0b),P3(b,sg*1.5,zb-.5),P3(a,sg*1.5,za-.5)],-n3*sg,BET*.5)
                quad(s,'enduit',[P3(a,-1.5,za-.5),P3(b,-1.5,zb-.5),P3(b,1.5,zb-.5),P3(a,1.5,za-.5)],(0,0,-1),BET*.42)
            else:quad(s,'enduit',[P3(a,-W,z0a),P3(b,-W,z0b),P3(b,W,z0b),P3(a,W,z0a)],np.array([*(U*np.sign((tr_[0]+tr_[1])/2-m)),-.6]),BET*om)
    # joues des piles (verticales sous les naissances)
    for a,b,z0,m in TRAV:
        for x,sg in((a,1),(b,-1)):
            for e0,e1 in(((-W,W),)):quad(s,'enduit',[P3(x,e0,z0-2.5),P3(x,e1,z0-2.5),P3(x,e1,z0+.02),P3(x,e0,z0+.02)],u3*sg,BET*.7)
    # pile en rivière : avant-becs coiffés d'un chaperon à deux pans (faîte à 23,0 m)
    for sg in(-1,1):
        L_=[P2(163.,sg*W),P2(163.,sg*8.6),P2(167.,sg*12.6),P2(171.,sg*8.6),P2(171.,sg*W)];Z=[21.8,21.8,21.2,21.8,21.8]
        for (p,z),(q,w) in zip(zip(L_[:-1],Z[:-1]),zip(L_[1:],Z[1:])):quad(s,'enduit',[[*p,13.5],[*q,13.5],[*q,w],[*p,z]],[*((p+q)/2-P2(167.,sg*W)),0],BET*.95)
        f=[*P2(167.,sg*W),23.];g=[*P2(167.,sg*8.6),23.]
        for x in(163.,171.):p0,p1=[*P2(x,sg*W),21.8],[*P2(x,sg*8.6),21.8];quad(s,'enduit',[p0,p1,g,f],(0,0,1),BET*1.04);V=np.array([p1,[*P2(167.,sg*12.6),21.2],g]);n=np.cross(V[1]-V[0],V[2]-V[0]);s.add('enduit',V if n[2]>0 else V[::-1],[[0,1,2]],None,np.repeat([tuple(BET*1.04)],3,0))
    # tour de culée, rive droite
    for sg in(-1,1):boite(s,'taille',P2(82.7,sg*7.35),U,5.4,.5,14.5,zt(82.7)-.42) if False else None
    # marquage
    for a in np.arange(-6,318,5.):
        for e,l,w in((0.,2.6,.07),):quad(s,'trottoir',[P3(a,e-w,zt(a)+.012),P3(a+l,e-w,zt(a+l)+.012),P3(a+l,e+w,zt(a+l)+.012),P3(a,e+w,zt(a)+.012)],(0,0,1),(.86,.86,.84))
    # garde-corps et mâts
    pas=2.2 if not leger else 6.
    for sg in(-1,1):
        x=np.arange(-9.5,320.5,pas);c=(.50,.53,.52)
        for a,b in zip(x[:-1],x[1:]):
            for h,e in((1.38,.07),(1.05,.03),(.75,.03)):J.poutre(P3(a,sg*7.15,zt(a)+h),P3(b,sg*7.15,zt(b)+h),e,e,c)
        for a in x:J.poutre(P3(a,sg*7.15,zt(a)+.28),P3(a,sg*7.15,zt(a)+1.38),.06,.06,c)
    for i,a in enumerate(np.arange(6,318,26.)):
        sg=1 if i%2 else -1;p=P2(a,sg*6.7);z=zt(a)+.24;c=(.42,.45,.45);J.rev(p,[(.11,z),(.10,z+3.),(.06,z+8.2)],6 if leger else 10,c);J.poutre([*p,z+8.1],[*(p-N_*sg*1.8),z+8.5],.07,.07,c);J.poutre([*(p-N_*sg*1.5),z+8.46],[*(p-N_*sg*2.3),z+8.56],.26,.10,(.72,.72,.68))
    J.pose(s,'mobilier')
LAMPES=[(*(P2(a,(1 if i%2 else -1)*4.8)-DEC),zt(a)+.1) for i,a in enumerate(np.arange(6,318,26.))]
# ---------- bateaux : (proue, poupe, largeur, ponts, couleur de coque, toit-terrasse)
ZE=16.03
BAT=[((-476.,-72.),(-525.,-197.5),11.4,3,'croisiere'),((-468.4,-85.),(-508.2,-186.5),11.,3,'croisiere2'),((-530.4,-211.4),(-558.,-296.),8.8,2,'resto'),((-527.2,-221.),(-556.5,-295.5),8.2,1,'ponton'),((-567.,-314.),(-606.,-417.),11.4,3,'croisiere'),
 ((-767.4,-383.),(-790.4,-417.6),5.6,1,'peniche'),((-729.3,-322.2),(-745.3,-358.8),5.6,1,'peniche'),((-687.5,-252.1),(-706.9,-286.3),5.6,1,'peniche')]
def bateau(s,J,pr,po,w,np_,ty,leger):
    pr,po=np.array(pr)+DEC,np.array(po)+DEC;L=np.hypot(*(pr-po));u=(pr-po)/L;v=np.array([-u[1],u[0]]);h=w/2;P=lambda x,y,z:[*(po+u*x+v*y),z]
    # demi-largeur le long de la coque : poupe carrée arrondie, proue affinée sur 16 %
    lp=L*(.13 if ty!='peniche' else .16);x=np.unique(np.r_[0,.6,1.6,3,np.linspace(4,L-lp,6 if leger else 10),L-lp*np.cos(np.linspace(np.pi/2,0,7))[::-1] if False else L-lp+lp*np.sin(np.linspace(0,np.pi/2,8))])
    def dl(x,k=1.):
        t=np.clip((x-(L-lp))/lp,0,1);r=np.clip(x/2.2,0,1);return h*np.sqrt(np.maximum(1-t**2.2,0))*(.86+.14*np.sqrt(1-(1-r)**2))*k
    COQ={'croisiere':(.86,.87,.87),'croisiere2':(.84,.84,.82),'resto':(.88,.88,.86),'ponton':(.62,.60,.55),'peniche':(.13,.20,.17)}[ty];BLA=(.90,.90,.885);VIT=(.030,.036,.042);PON=(.36,.27,.19) if ty=='croisiere2' else (.24,.33,.20) if ty=='croisiere' else (.45,.43,.40)
    def anneau(z0,z1,mat_c,k0=1.,k1=1.,a=0.,b=None,rec=0.):
        """ceinture verticale autour du bateau entre z0 et z1 ; a,b : bornes en long ; rec : retrait latéral"""
        b=L if b is None else b;X=np.unique(np.clip(x,a,b));y=np.maximum(dl(X)-rec,.05)
        for sg in(-1,1):
            for i in range(len(X)-1):quad(s,'mobilier',[P(X[i],sg*y[i]*k0,z0),P(X[i+1],sg*y[i+1]*k0,z0),P(X[i+1],sg*y[i+1]*k1,z1),P(X[i],sg*y[i]*k1,z1)],[*(v*sg+u*.02),0],mat_c)
        for X_,sg in((a,-1),(b,1)):
            q=max(dl(X_)-rec,.05)
            if q>.1:quad(s,'mobilier',[P(X_,-q*k0,z0),P(X_,q*k0,z0),P(X_,q*k1,z1),P(X_,-q*k1,z1)],[*(u*sg),0],mat_c)
    def pontet(z,c,a=0.,b=None,rec=0.,bas=False):
        b=L if b is None else b;X=np.unique(np.clip(x,a,b));y=np.maximum(dl(X)-rec,.02)
        for i in range(len(X)-1):quad(s,'mobilier',[P(X[i],-y[i],z),P(X[i+1],-y[i+1],z),P(X[i+1],y[i+1],z),P(X[i],y[i],z)],(0,0,-1 if bas else 1),c)
    def rambarde(z,a,b,rec,c=(.80,.81,.80)):
        X=np.arange(a,b,2. if not leger else 6.);y=np.maximum(dl(X)-rec,.05)
        for sg in(-1,1):
            for i in range(len(X)-1):
                for hh in(1.,.55):J.poutre(P(X[i],sg*y[i],z+hh),P(X[i+1],sg*y[i+1],z+hh),.04,.04,c)
            for X_,y_ in zip(X,y):J.poutre(P(X_,sg*y_,z),P(X_,sg*y_,z+1.),.04,.04,c)
    if ty=='peniche':
        anneau(ZE-.5,ZE+1.3,COQ,.94,1.);anneau(ZE+1.3,ZE+1.5,(.75,.72,.62));pontet(ZE+1.5,(.33,.32,.30));a,b=L*.10,L*.80;anneau(ZE+1.5,ZE+2.9,(.72,.68,.58),1,.97,a,b,.75);pontet(ZE+2.9,(.50,.49,.45),a,b,.72)
        for k in np.arange(a+2,b-1.5,3.2):
            for sg in(-1,1):y=sg*(h-.75+.03)*.985;quad(s,'mobilier',[P(k,y,ZE+1.9),P(k+1.3,y,ZE+1.9),P(k+1.3,y,ZE+2.5),P(k,y,ZE+2.5)],[*(v*sg),0],VIT)
        q0,q1=L*.05,L*.17;anneau(ZE+1.5,ZE+4.1,(.82,.80,.74),1,.97,q0,q1,1.);pontet(ZE+4.1,(.6,.6,.57),q0,q1,.7);anneau(ZE+2.9,ZE+3.7,VIT,1.004,.985,q0-.02,q1+.02,.98);return
    if ty=='ponton':
        anneau(ZE-.4,ZE+.9,COQ);pontet(ZE+.9,(.50,.49,.46));a,b=6.,L-14.;anneau(ZE+.9,ZE+1.7,BLA,1,1,a,b,.5);anneau(ZE+1.7,ZE+2.9,VIT,1,1,a,b,.55);anneau(ZE+2.9,ZE+3.4,BLA,1,1,a,b,.45);pontet(ZE+3.4,(.62,.60,.55),a,b,.40);rambarde(ZE+.9,L-13.5,L-1,.2);rambarde(ZE+3.4,a,b,.5);return
    # bateau à passagers : coque, ponts superposés à bandeaux vitrés, terrasse
    anneau(ZE-.5,ZE+.18,(.12,.16,.24),.95,.97);anneau(ZE+.18,ZE+1.5,COQ,.97,1.);z=ZE+1.5;pontet(z,(.5,.49,.46))
    for k in range(np_-1 if np_>1 else 1):
        a=2.2+k*1.2;b=L-lp*(.62+.28*k);re=.16+.12*k;anneau(z,z+.75,BLA,1,1,a,b,re);anneau(z+.75,z+2.05,VIT,1,1,a+.04,b-.04,re+.05);anneau(z+2.05,z+2.55,BLA,1,1,a,b,re-.04);
        for t in np.arange(a+1.,b-1.,2.6 if not leger else 5.2): # montants des baies
            for sg in(-1,1):y=sg*(float(dl(t))-re-.03);quad(s,'mobilier',[P(t,y,z+.72),P(t+.42,y,z+.72),P(t+.42,y,z+2.08),P(t,y,z+2.08)],[*(v*sg),0],BLA)
        z+=2.55
    a,b=2.2+(np_-2)*1.2,L-lp*(.62+.28*(np_-2));pontet(z,PON,a,b,.12);rambarde(z,a+.3,b-.3,.22)
    # timonerie, tauds, bancs
    tb=b-(9. if np_>2 else 5.);c=po+u*tb
    for z0,z1,cc,e in((z,z+.9,BLA,0.),(z+.9,z+1.75,VIT,-.05),(z+1.75,z+2.05,BLA,.18)):
        R=rect(c,u,2.3+e,2.4+e)
        for i in range(4):p,q=R[i],R[(i+1)%4];quad(s,'mobilier',[[*p,z0],[*q,z0],[*q,z1],[*p,z1]],[*((p+q)/2-c),0],cc)
        quad(s,'mobilier',[[*p,z1] for p in R],(0,0,1),BLA)
    for t in np.arange(a+9,tb-8,17.):
        c=po+u*t;hw=w*.27;co=(.30,.33,.37) if ty!='resto' else (.80,.78,.70);R=rect(c,u,4.4,hw);quad(s,'mobilier',[[*p,z+2.35] for p in R],(0,0,1),co);quad(s,'mobilier',[[*p,z+2.31] for p in R],(0,0,-1),co)
        for p in R:J.poutre([*p,z],[*p,z+2.33],.06,.06,(.8,.8,.8))
        if not leger:
            for d in(-2.6,0.,2.6):
                for y in(-hw*.5,hw*.5):q=c+u*d+v*y;J.poutre([*(q-v*.6),z+.42],[*(q+v*.6),z+.42],.45,.06,(.55,.40,.26))
    J.rev(po+u*(tb-3.4),[(.06,z),(.04,z+4.6)],6,(.85,.85,.84))
def bateaux(s,sol,leger):
    J=VG.Lot()
    for b in BAT:bateau(s,J,*b,leger)
    # passerelles et ducs-d'Albe côté quai
    def pass_(p,q,zp,l=1.1):
        p,q=np.array(p)+DEC,np.array(q)+DEC;zq=float(sol(*q))+.12;J.poutre([*p,zp],[*q,zq],l,.12,(.55,.56,.56));d=(q-p)/np.hypot(*(q-p));v=np.array([-d[1],d[0]])
        for sg in(-1,1):J.poutre([*(p+v*sg*l/2),zp+1.],[*(q+v*sg*l/2),zq+1.],.04,.04,(.7,.7,.7));[J.poutre([*(p+(q-p)*t+v*sg*l/2),zp+(zq-zp)*t],[*(p+(q-p)*t+v*sg*l/2),zp+(zq-zp)*t+1.],.04,.04,(.7,.7,.7)) for t in np.linspace(0,1,6)]
    pass_((-487.,-150.),(-476.,-154.5),ZE+1.7);pass_((-539.,-261.),(-527.,-265.),ZE+1.2,1.8);pass_((-580.,-366.),(-568.,-370.5),ZE+1.7)
    for x,y in((-463,-92),(-479,-131),(-497,-172),(-521.5,-228),(-537,-268),(-562,-318),(-577,-357),(-592,-396)):J.rev(np.array([x,y])+DEC+[1.3,-.5],[(.32,12.),(.32,ZE+2.6),(.36,ZE+2.62),(.36,ZE+2.8),(1e-3,ZE+2.95)],8 if leger else 14,(.16,.17,.17))
    J.pose(s,'mobilier')
def axe(x,y):q=np.c_[x,y]-A_;return q@U,q@N_
COIN=lambda x,y:(np.asarray(x)>300)&(np.asarray(y)<-300) # carré déjà dessiné par le secteur de la gare
def arbres(A):
    s_,e_=axe(A[:,0],A[:,1]);k=~COIN(A[:,0],A[:,1])&~((s_>-14)&(s_<326)&(abs(e_)<8.6))
    # les bateaux montent dans la classe végétation haute : aucun arbre sur l'eau
    for pr,po,w,*_ in BAT:
        p,q=np.array(pr)+DEC,np.array(po)+DEC;l=np.hypot(*(p-q));u=(p-q)/l;d=A[:,:2]-q;k&=~((d@u>-3)&(d@u<l+3)&(abs(d@np.array([-u[1],u[0]]))<w/2+1.5))
    print('arbres gardés',k.sum(),'/',len(A));return buissons(A[k])
def buissons(A):
    """arbustes des berges : végétation de 0,6 à 3,5 m du LiDAR, à moins de 14 m de l'eau, un pied tous les 2,4 m au plus"""
    import pickle;from scipy.spatial import cKDTree;from shapely.geometry import Polygon;from shapely.ops import unary_union;from shapely import contains_xy
    a=np.load('data/lhd.npy',mmap_mode='r');m=np.load('data/mnt.npy');E=unary_union([Polygon(np.asarray(r)[:,:2]).buffer(0) for r in pickle.load(open('data/terrain.pkl','rb'))['eau']])
    k=np.isin(a[:,3],[3,4,5]);b=np.asarray(a[k],float);h=b[:,2]-m[np.clip((b[:,1]+462).astype(int),0,983),np.clip((b[:,0]+472).astype(int),0,883)];b=b[(h>.6)&(h<3.5)&(abs(b[:,0])<390)&(abs(b[:,1])<390)];h=b[:,2]-m[(b[:,1]+462).astype(int),(b[:,0]+472).astype(int)]
    k=contains_xy(E.buffer(14),b[:,0],b[:,1])&~contains_xy(E.buffer(-.5),b[:,0],b[:,1]);b,h=b[k],h[k];c=np.floor(b[:,:2]/2.4).astype(int);u,i,n=np.unique(c,axis=0,return_inverse=True,return_counts=True);i=i.ravel();R=[];d=cKDTree(A[:,:2])
    for j in np.flatnonzero(n>14):
        q=b[i==j];z=float(np.percentile(h[i==j],92));p=q[:,:2].mean(0)
        if z<1. or d.query(p)[0]<1.3:continue
        s_,e_=axe([p[0]],[p[1]])
        if -14<s_[0]<326 and abs(e_[0])<8.6 or COIN(*p):continue
        R.append([*p,float(m[int(p[1]+462),int(p[0]+472)]),max(1.85,z),min(1.5,.75+.28*z)])
    print('arbustes de berge',len(R));return np.r_[A,np.array(R).reshape(-1,5)[:,:A.shape[1]]]
def mobilier(I,sol):
    n=0
    for c,v in I.items():
        g=[]
        for q in v:
            a,b=axe([q[0]],[q[1]])
            if COIN(q[0],q[1]) or (-14<a[0]<326 and abs(b[0])<9.):n+=1;continue
            g.append(q)
        I[c]=g
    print('mobilier écarté',n);return I
def place(s,sol,leger=False):pont(s,sol,leger);bateaux(s,sol,leger);print('oulle',s.ntri())
