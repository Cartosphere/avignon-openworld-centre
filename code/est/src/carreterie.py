"""Rue Carreterie : clocher des Augustins, halle ouverte de la place des Carmes, portail gothique du n° 23 (secteur est).
Hauteurs, plans et pentes : LiDAR HD et BD TOPO. Dessin d'après photos Panoramax (référence visuelle), ornements simplifiés.
Le clocher est posé sur le mur de la BD TOPO ; le LiDAR le place 2 m plus près de l'axe, comme toutes les façades voisines."""
import numpy as np,triangle as tr
from prim import *
from ordre import *
from eglises import Mur,contour
IDS={951,1625}
lin=lambda h:tuple((int(h[i:i+2],16)/255)**2.2 for i in(0,2,4))
def AM(s,V,F,C):s.add('mobilier',V,F,None,np.asarray(C,float)) # couleurs linéaires
def barre(s,a,b,e,c,f=None):
    """barre de section carrée 2e (ou 2e x 2f), entre deux points"""
    a,b=np.asarray(a,float),np.asarray(b,float);d=b-a;d/=np.linalg.norm(d);u=np.cross(d,[0,0,1.]);u=np.array([1.,0,0]) if np.linalg.norm(u)<1e-3 else u/np.linalg.norm(u);v=np.cross(d,u);f=f or e
    K=np.array([p+u*x*e+v*y*f for p in(a,b) for x,y in((-1,-1),(1,-1),(1,1),(-1,1))]);m=K.mean(0)
    for q in((0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(3,2,1,0),(4,5,6,7)):
        V=K[list(q)]
        if np.cross(V[1]-V[0],V[2]-V[0])@(V.mean(0)-m)<0:V=V[::-1]
        AM(s,V,[[0,1,2],[0,2,3]],[np.array(c)*(1. if q[0]!=4 else .95)]*4)
# ---------------------------------------------------------------- clocher des Augustins
def clocher(s):
    s.clair=True;s.teinte=(.90,.83,.70);u=np.array([.846,.533]);u/=np.hypot(*u);v=np.array([-u[1],u[0]]);c=np.array([-185.5,203.15])-v*2.42;b0,b=2.66,2.46
    fer=lin('2E2D2B');or_=lin('B9923E')
    for h,(z0,z1) in((b0,(17.9,29.4)),(b,(29.4,39.9))):
        R=rect(c,u,h,h)
        for i in range(4):
            F=Mur(s,R[i],R[(i+1)%4],0.);L=F.L
            if h==b0:
                F.fin(z0,z1);F.corniche(-.06,L+.06,29.1,((.16,.10),(.14,.02)))
                if i==2: # rue : porte basse en arc brisé, contrefort à l'angle ouest, moulures du soubassement
                    F.bx(-.02,L+.02,18.6,20.0,.10);F.corniche(.9,L-.3,20.0,((.10,.16),(.12,.10)));F.bx(L-.95,L+.05,18.5,27.2,.62);F.bx(L-.9,L,27.2,27.9,.38);F.bx(L-.86,L-.05,27.9,28.5,.18)
                    q=np.array(arc(L-1.5,.36,18.9,20.3,.5,8));F.plaque(q,.13,lin('3A2A20'));F.ruban(contour(L-1.5,.42,18.9,20.3,.5),.1,.20,.14)
                    for z in(22.6,26.):F.plaque(R_(1.5,1.66,z,z+1.1),.02,'sombre')
            else:
                if i in(2,3,0):
                    for z in(31.2,):F.plaque(R_(L/2-.10,L/2+.10,z,z+1.2),.02,'sombre')
                F.fin(z0,z1)
                if i in(2,3): # cadran sans fond : douze repères sombres, une aiguille dorée
                    x,z=L/2,36.1
                    for k in range(12):
                        t=np.pi/6*k;p=np.array([x+1.32*np.sin(t),z+1.32*np.cos(t)]);F.peint(p[0]-.15,p[0]+.15,p[1]-.15,p[1]+.15,.05,-.02,lin('2B2724'))
                    t=np.radians(-62);d=np.array([np.sin(t),np.cos(t)]);n=np.array([-d[1],d[0]]);o=np.array([x,z]);F.plaque([o-d*.3-n*.05,o-d*.3+n*.05,o+d*1.02+n*.03,o+d*1.15,o+d*1.02-n*.03][::-1],.10,or_);F.plaque([(x+.09*np.cos(a),z+.09*np.sin(a)) for a in np.arange(8)*np.pi/4],.11,or_)
                # galerie sur mâchicoulis
                n=7;p=(L+1.)/n
                for k in range(n+1):
                    x=-.5+p*k;F.bx(x-.13,x+.13,38.5,38.85,.24);F.bx(x-.13,x+.13,38.85,39.2,.44);F.bx(x-.13,x+.13,39.2,39.6,.62)
                F.bx(-.64,L+.64,39.6,39.95,.66,-.3);F.corniche(-.68,L+.68,39.95,((.10,.72),(.08,.66)));F.bx(-.64,L+.64,40.1,41.0,.64,.40);F.bx(-.70,L+.70,41.0,41.14,.70,.34)
                for k in range(n):x=-.5+p*(k+.5);F.plaque([(x+.17*np.cos(a),40.58+.24*np.sin(a)) for a in np.linspace(0,2*np.pi,9)[:-1]],.655,'sombre')
    prisme(s,'pierre',rect(c,u,3.05,3.05),39.7,40.05)
    a0=np.arctan2(u[1],u[0])+np.pi/8;r=2.42;R=reg(c,r,8,a0)
    for i in range(8): # étage octogonal des cloches
        F=Mur(s,R[i],R[(i+1)%8],0.);q=np.array(arc(F.L/2,.46,42.6,45.3,.5,10));F.O.append(q);F.fin(40.,47.5,ep=.45);F.plaque(q,-.43,'sombre');F.ruban(contour(F.L/2,.53,42.6,45.3,.5),-.02,.08,.13)
        for z in np.arange(42.8,45.9,.45):F.bx(F.L/2-.46,F.L/2+.46,z,z+.07,-.10,-.40)
        F.bx(F.L/2-.04,F.L/2+.04,42.6,46.,-.04,-.16);F.corniche(-.06,F.L+.06,41.9,((.12,.10),(.10,.04)));F.corniche(-.10,F.L+.10,47.1,((.14,.10),(.14,.22),(.14,.32)))
        boite(s,'pierre',R[i],(R[i]-c)/r,.16,.16,40.,47.1);p=c+(R[i]-c)*1.06;prisme(s,'pierre',rect(p,(R[i]-c)/r,.15,.15),47.5,48.4,False);prisme(s,'pierre',rect(p,(R[i]-c)/r,.19,.19),48.4,49.5,False,np.repeat([p],4,0)+rect([0,0],u,.01,.01))
    prisme(s,'pierre',R,47.2,47.52)
    # pyramide ajourée : arêtes, ceintures et remplages de pierre, le ciel au travers
    rz=lambda z:np.interp(z,[47.5,53.],[2.0,.82]);P=lambda i,z,k=1.:[*(reg(c,rz(z)*k,8,a0)[i%8]),z];T=np.array([.90,.83,.70])*.92
    for i in range(8):
        barre(s,P(i,47.5),P(i,53.),.115,T)
        for z in(47.62,49.3,50.9,52.2,52.95):barre(s,P(i,z),P(i+1,z),.075 if z<52.9 else .12,T)
        for z0,z1 in((47.62,49.3),(49.3,50.9),(50.9,52.2)):m=(np.array(P(i,z0))+P(i+1,z0))/2;h=(np.array(P(i,z1))+P(i+1,z1))/2;k=z1-.42;barre(s,m,h,.045,T);barre(s,P(i,k),h,.045,T);barre(s,P(i+1,k),h,.045,T)
    prisme(s,'pierre',reg(c,.95,8,a0),52.95,53.15,True,None,True)
    # campanile de fer forgé, cloche et girouette
    for i in range(8):
        a=a0+np.pi/4*i;d=np.array([np.cos(a),np.sin(a)]);Q=[(.80,53.1),(.80,54.5),(.66,55.2),(.40,55.75),(.10,56.05)]
        for (r0,z0),(r1,z1) in zip(Q[:-1],Q[1:]):barre(s,[*(c+d*r0),z0],[*(c+d*r1),z1],.026,fer)
        e=np.array([np.cos(a+np.pi/4),np.sin(a+np.pi/4)])
        for z in(53.55,54.5):barre(s,[*(c+d*.8),z],[*(c+e*.8),z],.022,fer)
    tour(s,'mobilier',c,[(.44,53.75),(.40,53.85),(.30,54.15),(.25,54.5),(.14,54.68),(.0,54.72)],14,0,lin('5E6A58'));tour(s,'mobilier',c,[(.0,53.76),(.43,53.76)][::-1],14,0,lin('2B2C28'));barre(s,[*(c-u*.8),54.78],[*(c+u*.8),54.78],.035,fer)
    barre(s,[*c,54.7],[*c,57.3],.022,fer);barre(s,[*(c-u*.45),56.75],[*(c+u*.35),56.75],.016,fer);AM(s,[[*(c+u*.18),56.6],[*(c+u*.62),56.6],[*(c+u*.62),56.95],[*(c+u*.18),56.95]],[[0,1,2],[0,2,3],[0,2,1],[0,3,2]],[fer]*4)
    s.teinte=None;s.clair=False
# ---------------------------------------------------------------- halle de la place des Carmes
def halle(s,B,sol):
    from shapely.geometry import Polygon
    r=np.array(Polygon(B[951]['ring'][0]).minimum_rotated_rectangle.exterior.coords)[:4];e0,e1=r[1]-r[0],r[2]-r[1];g=e0 if np.hypot(*e0)>np.hypot(*e1) else e1;k=e1 if g is e0 else e0
    ua=g/np.hypot(*g);va=np.array([-ua[1],ua[0]]);C=r.mean(0);w=max(5.2,np.hypot(*k)/2);Lh=np.hypot(*g)/2-w;PT=lambda a,b:C+ua*a+va*b
    print('halle : axe',ua.round(2),'demi-largeur %.2f faîtage %.2f m'%(w,2*Lh));ZF,ZE=26.35,24.12;zt=lambda d:ZF-(ZF-ZE)*(d/w)**1.06
    zinc=lin('A9AFB2');bois=lin('A98A64');ac=lin('4A443E');verre=lin('CFE0E6')
    n=10;D=[0,.35,1.5,2.7,3.9,w];H=[(Lh,np.pi/2*(1-2*i/n)) for i in range(n+1)]+[(-Lh,-np.pi/2-np.pi*i/n) for i in range(n+1)] # tour de la rive, a le long du faîtage
    H=[*H];m=len(H);P=lambda j,d:PT(H[j%m][0]+d*np.cos(H[j%m][1]),d*np.sin(H[j%m][1]))
    def nappe(q,c,haut):
        V=np.array(q);nn=np.cross(V[1]-V[0],V[2]-V[0]);nn=nn if np.linalg.norm(nn)>1e-9 else np.cross(V[2]-V[0],V[3]-V[0])
        if (nn[2]>0)!=haut:V=V[::-1]
        AM(s,V,[[0,1,2],[0,2,3]],[c]*4)
    for j in range(m):
        droit=j%(n+1)==n # long pan
        for d0,d1 in zip(D[:-1],D[1:]):
            ve=droit and d0==.35
            for haut,dz in((True,0),(False,-.16)):nappe([[*P(j,d0),zt(d0)+dz],[*P(j+1,d0),zt(d0)+dz],[*P(j+1,d1),zt(d1)+dz],[*P(j,d1),zt(d1)+dz]],verre if ve else zinc if haut else bois,haut)
        a,b=P(j,w),P(j+1,w);V=np.array([[*a,ZE-.20],[*b,ZE-.20],[*b,ZE+.02],[*a,ZE+.02]]);V=V if np.cross(V[1]-V[0],V[2]-V[0])[:2]@((a+b)/2-C)>0 else V[::-1];AM(s,V,[[0,1,2],[0,2,3]],[zinc]*4)
        if droit: # joints debout et chevrons du long pan
            sg=np.sin(H[j][1]);N=int(2*Lh/.62)
            for q in range(1,N):
                a_=-Lh+2*Lh*q/N;barre(s,[*PT(a_,sg*1.5),zt(1.5)+.02],[*PT(a_,sg*(w-.02)),zt(w)+.02],.014,np.array(zinc)*.88,.03)
                if q%2:barre(s,[*PT(a_,sg*.2),zt(.2)-.22],[*PT(a_,sg*(w-.1)),zt(w-.1)-.22],.035,np.array(bois)*.8,.06)
        else:barre(s,[*P(j,.4),zt(.4)+.02],[*P(j,w-.02),zt(w)+.02],.014,np.array(zinc)*.88,.03)
    barre(s,[*PT(-Lh,0),ZF+.02],[*PT(Lh,0),ZF+.02],.09,np.array(zinc)*.9,.05);tour(s,'mobilier',PT(Lh,0),[(.05,ZF),(.05,ZF+.9),(.13,ZF+1.),(.0,ZF+1.2)],8,0,zinc)
    # poteaux et fermes treillis
    def treillis(p,q,zb0,zb1,fl,N,bas=None):
        """poutre treillis entre deux points : membrure haute sous le toit, basse cintrée"""
        p,q=np.array(p,float),np.array(q,float);t=np.linspace(0,1,N+1);X=p+(q-p)*t[:,None];dd=[abs((x-C)@va) if abs((x-C)@ua)<=Lh else np.hypot(abs((x-C)@ua)-Lh,(x-C)@va) for x in X];h=np.array([zt(min(d,w))-.30 for d in dd]);l=zb0+(zb1-zb0)*t+fl*4*t*(1-t);l=np.minimum(l,h-.10)
        for i in range(N):
            barre(s,[*X[i],h[i]],[*X[i+1],h[i+1]],.05,ac);barre(s,[*X[i],l[i]],[*X[i+1],l[i+1]],.05,ac);barre(s,[*X[i],l[i]] if i%2 else [*X[i],h[i]],[*X[i+1],h[i+1]] if i%2 else [*X[i+1],l[i+1]],.026,ac)
            if 0<i:barre(s,[*X[i],l[i]],[*X[i],h[i]],.022,ac)
    b=w*.62;A=np.linspace(-Lh,Lh,5)
    for sg in(-1,1):
        for a in A:
            p=PT(a,sg*b);z=float(sol(p));tour(s,'mobilier',p,[(.20,z-.1),(.20,z+.12),(.115,z+.16),(.115,23.45),(.17,23.5),(.17,23.6)],12,0,ac);treillis(p,PT(a,sg*(w-.12)),23.35,ZE-.3,0,3)
        for a0_,a1 in zip(A[:-1],A[1:]):treillis(PT(a0_,sg*b),PT(a1,sg*b),23.3,23.3,.45,8)
    for a in A:treillis(PT(a,-b),PT(a,b),23.35,23.35,.85,10)
    for g in(-1,1): # croupes arrondies : fermes rayonnantes
        for t in(-50,-20,20,50):
            d=np.array([g*np.cos(np.radians(t)),np.sin(np.radians(t))]);treillis(PT(g*Lh,0)+(ua*d[0]+va*d[1])*.3,PT(g*Lh,0)+(ua*d[0]+va*d[1])*(w-.12),24.0,ZE-.3,0,7)
    return [(PT(a,sg*b)) for a in A for sg in(-1,1)],PT,Lh,w
# ---------------------------------------------------------------- portail gothique
def portail(s,sol):
    a,c=np.array([-164.6,231.4]),np.array([-176.4,223.2]);u=(c-a)/np.hypot(*(c-a));p=lambda x:a+u*x;s.clair=True;s.teinte=(.90,.82,.66)
    z=float(sol(p(13.7)+np.array([.571,-.821])*.6))-.03;n=np.array([.571,-.821]);X1,X0=17.55,9.25;F=Mur(s,p(X1)+n*.30,p(X0)+n*.30,z);L=F.L;x=X1-13.8;W=2.75;zs=4.05;k=.12
    F.O.append(np.array(arc(x,W,0,zs,k,18)));E=[]
    for i in range(7):
        xl=.62+i*1.02+.5;q=np.array(arc(xl,.36,7.25,9.0,.45,8));F.O.append(q);E.append((xl,q))
    F.fin(-.4,10.,ep=.28,prof=None);S0,S1=F.a,F.c
    for P_,sg in((S0,1),(S1,-1)):pq=[[*P_,z-.4],[*(P_-n*.32),z-.4],[*(P_-n*.32),z+10],[*P_,z+10]];s.quad('pierre',pq[::-sg])
    som=lin('5A4C3C')
    for i,(r,e) in enumerate(((.10,.02),(.30,-.04),(.50,-.10),(.70,-.16))): # voussures en retrait, alternance de tores clairs et de gorges sombres
        F.ruban(contour(x,W-r,zs-.02,zs-.02,k,16),-.27,e,.13);F.ruban(contour(x,W-r-.10,zs,zs,k,16),-.27,e-.07,.09,c=tuple(np.array(som)*(1+.15*i)))
    for g in(-1,1):F.bx(*sorted((x+g*(W-.80),x+g*(W+.02))),0,zs-.16,-.02,-.29);F.bx(*sorted((x+g*(W-.86),x+g*(W+.08))),zs-.16,zs+.06,.05,-.29);F.bx(*sorted((x+g*(W-.86),x+g*(W+.3))),0,.5,.07,-.29)
    F.plaque(np.array(arc(x,W-.78,3.3,zs,k,14)),-.09,lin('D9CFB8')) # tympan muré
    gris=lin('5E6B78');F.plaque(np.array([(x-1.95,0),(x+1.95,0),(x+1.95,3.3),(x+1.,3.46),(x,3.52),(x-1.,3.46),(x-1.95,3.3)]),-.07,gris)
    for q in(x-1.9,x-.98,x-.03,x+.92,x+1.84):F.peint(q,q+.06,.02,3.3,-.04,-.1,tuple(np.array(gris)*.8))
    F.bx(x-2.,x+2.,3.3,3.4,-.01,-.12)
    for xl,q in E: # arcature aveugle : fond, meneaux, redents
        F.plaque(q,-.22,lin('C9BB9C'));F.ruban(contour(xl,.41,7.25,9.0,.45,8),-.02,.05,.10);o=(xl,9.02)
        for dx,dz,r in((0,.22,.15),(-.17,-.05,.13),(.17,-.05,.13)):
            t=np.linspace(0,2*np.pi,10);F.ruban([(o[0]+dx+r*np.cos(a),o[1]+dz+r*np.sin(a)) for a in t],-.2,-.05,.05)
        F.bx(xl-.03,xl+.03,7.25,8.75,-.07,-.22)
    F.corniche(0,L,7.05,((.08,.06),(.10,.12)));F.bx(-.03,L+.03,0,.45,.05)
    for g in(0,1): # petit toit de tuiles
        q=[F.P(-.1,10.02,.75),F.P(L+.1,10.02,.75),F.P(L+.1,10.42,-.32),F.P(-.1,10.42,-.32)];s.quad('tuile' if g==0 else 'pierre',q if g==0 else [[*t[:2],t[2]-.09] for t in q][::-1])
    q=[F.P(-.1,9.93,.75),F.P(L+.1,9.93,.75),F.P(L+.1,10.02,.75),F.P(-.1,10.02,.75)];s.quad('pierre',q)
    s.teinte=None;s.clair=False
def place(s,B,sol):
    n0=sum(s.ntri().values());clocher(s);n1=sum(s.ntri().values());r=halle(s,B,sol);globals().update(HALLE=r);n2=sum(s.ntri().values());portail(s,sol);print('rue Carreterie : clocher %d, halle %d, portail %d triangles'%(n1-n0,n2-n1,sum(s.ntri().values())-n2));return r
# ---------------------------------------------------------------- mobilier relevé sur les photos d'octobre 2024, abscisses à 1 ou 2 m près
# massifs : début, fin, côté (1 nord, -1 sud), genre (b bordure de pierre, g ganivelle de bois, m muret), abscisses des jeunes arbres
MASSIFS=[(99,101.4,-1,'b',()),(107.5,111.5,-1,'b',()),(114,117,-1,'b',()),(124,127.5,-1,'b',()),(133.5,137,-1,'b',()),(151,155,1,'b',(153.5,)),(181,185,-1,'b',(183,)),(197,199.5,-1,'g',(198.3,)),(204,207.5,-1,'g',()),(211,215,-1,'g',()),(217.5,221,-1,'g',()),(225,227.5,-1,'g',(226.2,)),(232,235.5,1,'g',(233.7,)),(239.5,243,1,'g',()),(269,273,-1,'b',()),(276.5,281.5,-1,'m',(279,)),(287.5,292.5,-1,'m',(290,)),(318.5,325,1,'g',(321.5,)),(342,345,-1,'g',(343.5,)),(382,385.5,-1,'g',(383.7,)),(415.5,419,1,'g',(417.2,)),(445,448.5,-1,'b',()),(469,473,-1,'g',(471,))]
BOULES=[(264.,-1),(266.2,-1),(301.5,-1),(392.,1),(394.5,1)]
def bloc(s,c,u,l,w,z0,z1,col,dx=0.,zx=None):
    """boîte l x w d'axe u ; zx : hauteur du bord avant si le dessus est en pente"""
    u=np.asarray(u,float);v=np.array([-u[1],u[0]]);K=[np.asarray(c)+u*a*l/2+v*b*w/2 for a,b in((-1,-1),(1,-1),(1,1),(-1,1))];zt=[z1,z1,z1,z1] if zx is None else [zx,zx,z1,z1];V=np.array([[*k,z0] for k in K]+[[*k,z] for k,z in zip(K,zt)])
    for q in((0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,6,7)):AM(s,V[list(q)],[[0,1,2],[0,2,3]],[np.array(col)]*4)
def mobilier(s,INST,sol):
    import json;J=json.load(open('data/carr_profil.json'));S,C,T,hn,hs=(np.array(J[k]) for k in('s','c','t','hn','hs'));r=np.random.default_rng(23)
    f=lambda a,x:np.array([np.interp(x,S,a[:,i]) for i in(0,1)]);z_=lambda p:float(np.ravel(sol(p))[0]);B=[];plantes=[];arbres=[];cote=lambda x,g:np.interp(x,S,hn if g>0 else hs)
    gris=lin('9C9A94');beton=lin('BDB5A3');terre=lin('4A3D30');bois=lin('9A8466');pose=0
    def rep(x,g,d):t=f(T,x);t/=np.hypot(*t);n=np.array([-t[1],t[0]])*g;return f(C,x)+n*d,t,n
    for a,b,g,k,ar in MASSIFS:
        x=(a+b)/2;m=min(cote(q,g) for q in np.arange(a,b+.1,.5));w=min(1.7,m-1.25-1.6)
        if w<.75:print('massif écarté, rue trop étroite',a,round(float(m),2));continue
        d=m-1.25-w/2;c,t,n=rep(x,g,d);L=b-a;z=min(z_(c+t*L/2*i+n*w/2*j) for i in(-1,0,1) for j in(-1,1));h=dict(b=.17,g=.17,m=.52)[k];e=.14 if k=='m' else .10;co=beton if k=='m' else gris
        for o,l,w_ in((n*(w/2-e/2),L,e),(-n*(w/2-e/2),L,e),(t*(L/2-e/2),e,w),(-t*(L/2-e/2),e,w)):bloc(s,c+o,t,l,w_,z-.12,z+h,co)
        bloc(s,c,t,L-2*e+.02,w-2*e+.02,z,z+h-.05,terre);zt=z+h-.05;B.append((c,L/2+.9));pose+=1
        if k=='g': # ganivelle : lattes fendues, hauteurs inégales
            P=[c+t*(-L/2+.16)+n*(w/2-.16)*j+t*q for j in(-1,1) for q in np.arange(0,L-.3,.15)]+[c+t*(L/2-.16)*j+n*(-w/2+.16+q) for j in(-1,1) for q in np.arange(0,w-.3,.15)]
            for p in P:barre(s,[*p,zt-.03],[*(p+r.normal(0,.012,2)),zt+.50+r.uniform(-.05,.06)],.022,np.array(bois)*r.uniform(.8,1.15),.012)
        N=max(2,int(L/1.15));bas=k=='g'
        for i in range(N):
            p=c+t*(-L/2+L*(i+.5)/N)+t*r.uniform(-.12,.12)+n*r.uniform(-.1,.1)*w;ra=min(r.uniform(.62,.9),w*.62);plantes.append([*p,zt+ra*.8,ra,r.uniform(.55,.85) if bas and r.random()<.6 else r.uniform(.85,1.25),int(300*ra)])
        for q in ar:p=rep(q,g,d)[0];arbres.append([*p,zt,r.uniform(4.2,5.2),r.uniform(.8,1.05)]);[barre(s,[*(p+o),zt],[*(p+o),zt+1.5],.035,bois) for o in(t*.33,-t*.33,n*.3)]
    for x,g in BOULES:
        c=rep(x,g,cote(x,g)-1.75)[0];z=z_(c);tour(s,'mobilier',c,[(.34*np.cos(q),z-.02+.34*np.sin(q)) for q in np.linspace(0,np.pi/2,6)],14,0,lin('C6BFAF'))
    # conteneurs enterrés : deux bornes verre et emballages, deux bornes ordures, à la place des bacs du modèle
    for x,ta in((95.,'B08E1E'),(97.6,'2F7A55'),(103.2,'8D9290'),(105.6,'8D9290')):
        c,t,n=rep(x,-1,cote(x,-1)-2.15);z=z_(c);bloc(s,c,t,1.75,1.5,z-.05,z+.025,lin('A3A39C'));v=np.array([-t[1],t[0]]);o=lin('5F6257');bloc(s,c,t,.95,.78,z,z+1.34,o,0,z+1.02) if v@n>0 else bloc(s,c,-t,.95,.78,z,z+1.34,o,0,z+1.02)
        q=c-n*.16;bloc(s,c-n*.385,t,.62,.05,z+.72,z+.98,lin(ta));bloc(s,c-n*.41,t,.40,.03,z+.79,z+.92,lin('1E1F1E'));bloc(s,c+n*.1,t,.84,.5,z+1.24,z+1.36,lin(ta));B.append((c,1.2))
    for x,g,co in((486.5,1,'C2502E'),(486.5,-1,'9DB53A')): # deux grands pots
        c=rep(x,g,min(cote(x,g)-1.3,3.6))[0];z=z_(c);tour(s,'mobilier',c,[(.42,z),(.68,z+.98),(.76,z+.98),(.76,z+1.14),(.68,z+1.14),(.66,z+1.05),(.0,z+1.03)],18,0,lin(co));plantes.append([*c,z+1.3,.5,.45,70])
    # terrasses : sous la halle, devant le Cul de Poule, face au Citron Pressé
    _,PT,Lh,w=HALLE;u=PT(1,0)-PT(0,0);A=[];an=float(np.arctan2(u[1],u[0]))
    for a in np.arange(-Lh+1.2,Lh+.5,2.5):
        for b in(-1.6,.8):
            if r.random()<.82:A.append((PT(a+r.normal(0,.12),b+r.normal(0,.12)),an))
    for x in(129.3,131.2):c,t,n=rep(x,-1,cote(x,-1)-2.2);A.append((c,float(np.arctan2(t[1],t[0]))))
    F=lambda q,an,k:INST.setdefault(k,[]).append((float(q[0]),float(q[1]),z_(q),an,1.,1.,1.,16777215.,1))
    for p,a in A:
        F(p,a,'table')
        for k in range(2 if r.random()<.4 else 4):q=a+k*np.pi+(np.pi/2 if k>1 else 0)+r.normal(0,.12);F(p+.64*np.array([np.cos(q),np.sin(q)]),q,'chaise')
    for a in np.linspace(-Lh,Lh,6): # dés de pierre au bord du trottoir de la halle
        D=[PT(a,g*(w+.55)) for g in(-1,1)];c=min(D,key=lambda p:np.hypot(*(C-p).T).min());z=z_(c)
        if np.hypot(*(C-c).T).min()>3.3:bloc(s,c,u,.5,.5,z-.03,z+.42,lin('CFC5B0'))
    ax=lambda q:np.hypot(*(C-np.array(q[:2],float)).T).min()
    n0=len(INST.get('conteneur',[]));INST['conteneur']=[q for q in INST.get('conteneur',[]) if ax(q)>8.5]
    for k in('arceau','corbeille','banc','borne'):INST[k]=[q for q in INST.get(k,[]) if all(np.hypot(*(np.array(q[:2],float)-c))>l for c,l in B) and (k=='arceau' or ax(q)>2.9)]
    a,b=np.array([-164.6,231.4]),np.array([-176.4,223.2]);l=np.hypot(*(b-a));e=(b-a)/l;nn=np.array([.571,-.821])
    def devant(q):o=np.array(q[:2],float)-a;return 9.3<o@e<17.5 and abs(o@nn)<.9
    t0=len(INST.get('tuyau',[]));INST['tuyau']=[q for q in INST.get('tuyau',[]) if not devant(q)]
    json.dump(dict(arbustes=[[round(float(v),3) for v in p] for p in plantes],arbres=[[round(float(v),3) for v in p] for p in arbres]),open('data/massifs_carr.json','w'))
    print('rue Carreterie : %d massifs, %d arbustes, %d jeunes arbres, %d tables ; %d bacs et %d descentes retirés'%(pose,len(plantes),len(arbres),len(A),n0-len(INST['conteneur']),t0-len(INST['tuyau'])))
HALLE=None
