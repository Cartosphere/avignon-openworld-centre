"""Pont de l'Europe, bras d'Avignon du Rhône (secteur sud-ouest).
Axe, profil du tablier, largeurs, bombement, murets, garde-corps, piles et ducs-d'Albe : LiDAR HD (IGN). Portées, hauteurs des caissons (4,90 m sur pile, 1,80 m à la clé) et inclinaison des âmes : diagnostic publié par le Cerema.
Largeur des caissons, forme des piles, travées d'accès sur les quais : aspect supposé. Mâts : pas de 25,4 m lu dans l'orthophoto."""
import numpy as np,shapely
DEC=np.array([834.,834.]);A_=np.array([9.,-20.]);B_=np.array([-191.5,111.5]);U=(B_-A_)/np.hypot(*(B_-A_));N_=np.array([-U[1],U[0]]);AX=-.2 # écart positif : côté sud, file vers Avignon
S0,S1=-31.,243.;C0,C1=1.5,223.5;PILE=(62.1,163.)
PZ=np.array([(-60,24.43),(-52,24.55),(-44,24.73),(-36,24.93),(-28,25.17),(-20,25.37),(-12,25.53),(-4,25.68),(4,25.83),(12,25.96),(20,26.09),(28,26.22),(36,26.34),(44,26.45),(52,26.53),(60,26.61),(68,26.69),(76,26.77),(84,26.84),(92,26.92),(100,27.0),(108,27.07),(116,27.12),(132,27.14),(148,27.15),(172,27.17),(196,27.17),(220,27.16),(236,27.14),(244,27.08),(268,27.05),(292,27.11)])
zt=lambda s:float(np.interp(s,PZ[:,0],PZ[:,1]))
bomb=lambda x:.055-.0205*(x-.3)               # dévers de la chaussée, x : distance à la glissière centrale
elarg=lambda s,sg:float(np.interp(s,(-28.,-12.),(3.6,0.))) if sg<0 else 0. # la bretelle d'Avignon s'ouvre au nord
P2=lambda s,e:A_+U*s+N_*(e+AX)
axe=lambda x,y:((np.c_[x,y]-A_)@U,(np.c_[x,y]-A_)@N_-AX)
POLY=shapely.Polygon([P2(S0,-13.8),P2(-28,-13.8),P2(-12,-10.2),P2(S1,-10.2),P2(S1,10.2),P2(S0,10.2)])
MATS=np.arange(7.4,240,25.4);LAMPES=[(*(P2(a,sg*6.5)-DEC),zt(a)) for a in MATS for sg in(-1,1)]
def haut(s):
    """hauteur du caisson"""
    if s<C0 or s>C1:return 1.2
    return 1.8+3.1*max(0.,1-min(abs(s-p) for p in PILE)/50.45)**2
def tablier():
    """section (écart, hauteur sous la chaussée) pour le décor lointain : tronçons de 20 m et piles, repère centre"""
    R=[];x=np.linspace(S0,S1,15)
    for a,b in zip(x[:-1],x[1:]):R.append(([*(P2(a,0)-DEC),zt(a)],[*(P2(b,0)-DEC),zt(b)],20.4,.4+haut(a)*.75,.4+haut(b)*.75))
    return R,[(P2(p,0)-DEC,U,1.6,8.,12.,zt(p)-4.8) for p in PILE]
# deux petits ponts routiers au-dessus de l'ancienne voie ferrée des quais, profils du LiDAR : axe (0 : x, 1 : y), bornes, altitudes en long, profil en travers
PETITS=[(1,79.,115.,((72,21.44),(84,21.44),(99,21.42),(108,21.35),(120,21.2)),((133.3,.35),(135.1,.26),(135.12,.15),(142.4,-.11),(142.42,.0),(145.1,-.04))),
 (0,-54.,-26.,((-60,22.59),(-54,22.72),(-48,22.83),(-39,22.9),(-30,22.84),(-24,22.77)),((-116.5,.15),(-114.7,.12),(-114.68,-.04),(-110.,.05),(-109.98,.55),(-109.4,.55),(-109.38,.12),(-107.3,.2)))]
def petit(P,x,y):
    """altitude du tablier en (x, y), nan hors emprise"""
    ax,a,b,L,T=P;s_,t_=(y,x) if ax else (x,y);z=np.interp(s_,*np.array(L).T)+np.interp(t_,*np.array(T).T);return np.where((s_>a)&(s_<b)&(t_>T[0][0])&(t_<T[-1][0]),z,np.nan)
if __name__!='__main__':
    try:
        from prim import *
        import lot as VG
    except ImportError:pass
BET=np.array([.80,.765,.69]);CLAIR=np.array([.84,.79,.69])
def quad(s,mat,Q,vers,C):
    Q=np.asarray(Q,float);n=np.cross(Q[1]-Q[0],Q[2]-Q[0]);n=n if np.abs(n).sum()>1e-9 else np.cross(Q[2]-Q[0],Q[3]-Q[0]);s.quad(mat,Q if n@np.asarray(vers,float)>0 else Q[::-1],None,np.repeat([tuple(C)],4,0))
def pont(s,sol,leger):
    J=VG.Lot();n3=np.array([*N_,0.]);u3=np.array([*U,0.]);P3=lambda x,e,z:[*P2(x,e),z]
    S=np.unique(np.round(np.r_[S0,-28,-26.5,-20,-12,-6,C0,np.arange(C0,C1,6 if leger else 3),*PILE,C1,229,235,240,S1],3))
    for a,b in zip(S[:-1],S[1:]):
        za,zb=zt(a),zt(b);m=(a+b)/2;ha,hb=haut(a+1e-3),haut(b-1e-3);talus=m<-26.5 or m>240
        def f(sg,x0,z0,x1,z1,v,c,mat='enduit',k=1.,l=1.): # k,l : part d'élargissement
            wa,wb=elarg(a,sg),elarg(b,sg);quad(s,mat,[P3(a,sg*(x0+wa*k),za+z0),P3(b,sg*(x0+wb*k),zb+z0),P3(b,sg*(x1+wb*l),zb+z1),P3(a,sg*(x1+wa*l),za+z1)],v,c)
        for sg in(-1,1):
            n=n3*sg;h=(0,0,1);d=(0,0,-1)
            f(sg,.28,bomb(.28),8.02,bomb(8.02),h,(.235,.232,.228),'trottoir',0,1)
            # glissière centrale en béton
            f(sg,.30,.04,.16,.30,n+[0,0,.3],CLAIR,k=0,l=0);f(sg,.16,.30,.10,.80,n,CLAIR,k=0,l=0);f(sg,.10,.80,0,.80,h,CLAIR*1.05,k=0,l=0)
            # muret, passage de service, rive
            f(sg,8.0,-.12,8.06,.42,-n,CLAIR);f(sg,8.06,.42,8.78,.40,h,CLAIR*1.05);f(sg,8.78,.40,8.80,.14,n,CLAIR);f(sg,8.80,.14,9.62,.14,h,CLAIR*.86);f(sg,9.62,.14,9.62,.24,-n,CLAIR);f(sg,9.62,.24,10.05,.24,h,CLAIR);f(sg,10.05,.24,10.05,-.50,n,BET*1.08)
            if talus:f(sg,10.05,-.50,10.05,-3.2,n,BET);continue
            # dessous : encorbellement, âmes inclinées à 17,5 %, hourdis
            f(sg,10.05,-.50,7.5,-.68,d,BET*.62,l=0);ia,ib=[7.5-.175*(q-.68) for q in(ha,hb)];ja,jb=[2.3+.175*(q-.68) for q in(ha,hb)]
            quad(s,'enduit',[P3(a,sg*7.5,za-.68),P3(b,sg*7.5,zb-.68),P3(b,sg*ib,zb-hb),P3(a,sg*ia,za-ha)],n-[0,0,.2],BET*.92)
            quad(s,'enduit',[P3(a,sg*ia,za-ha),P3(b,sg*ib,zb-hb),P3(b,sg*jb,zb-hb),P3(a,sg*ja,za-ha)],d,BET*.66)
            quad(s,'enduit',[P3(a,sg*2.3,za-.5),P3(b,sg*2.3,zb-.5),P3(b,sg*jb,zb-hb),P3(a,sg*ja,za-ha)],-n-[0,0,.2],BET*.55)
            f(sg,2.3,-.5,0,-.5,d,BET*.45,k=0,l=0)
    # la glissière centrale continue sur la levée de Piot
    x=np.arange(S1,464,3.);G=[(P2(q,np.interp(q,(243,268,350,450),(0.,.25,.5,.6))),0) for q in x];G=[(p,min(zt(q),float(sol(*p))+.05) if q<246 else float(sol(*p))) for (p,_),q in zip(G,x)]
    for (p,z),(q,w) in zip(G[:-1],G[1:]):
        for sg in(-1,1):
            for x0,h0,x1,h1,v in((.30,-.15,.16,.28,n3*sg),(.16,.28,.10,.78,n3*sg),(.10,.78,0,.78,(0,0,1))):quad(s,'enduit',[[*(p+N_*sg*x0),z+h0],[*(q+N_*sg*x0),w+h0],[*(q+N_*sg*x1),w+h1],[*(p+N_*sg*x1),z+h1]],v,CLAIR)
    # appuis : piles en rivière à extrémités arrondies, voiles des quais, culées noyées dans les talus
    def voile(x,ep,l,z0,z1,rond):
        if rond:k=5 if leger else 9;t=np.linspace(-np.pi/2,np.pi/2,k);Q=[(ep*np.sin(q)*-1,l+ep*np.cos(q)) for q in t]+[(ep*np.sin(q),-l-ep*np.cos(q)) for q in t]
        else:Q=[(ep,l),(-ep,l),(-ep,-l),(ep,-l)]
        for i in range(len(Q)):
            p,q=Q[i],Q[(i+1)%len(Q)];w=np.array([p[0]+q[0],(p[1]+q[1])*(.4 if rond else 1)]);v=[*(U*(w[0] if abs(p[1]-q[1])>.3 or rond else 0)+N_*(w[1] if abs(p[0]-q[0])>.01 else 0)),0];quad(s,'enduit',[P3(x+p[0],p[1],z0),P3(x+q[0],q[1],z0),P3(x+q[0],q[1],z1),P3(x+p[0],p[1],z1)],v,BET*.88)
        c=np.array([P3(x+p[0],p[1],z1) for p in Q]);s.add('enduit',np.r_[c,[[*P2(x,0),z1]]],[[len(Q),i,(i+1)%len(Q)] for i in range(len(Q))],None,np.repeat([tuple(BET*.95)],len(Q)+1,0))
    for p in PILE:voile(p,1.6,6.8,11.5,zt(p)-5.05,True);[J.bloc(P2(p,e),U,.5,.5,zt(p)-5.1,zt(p)-4.88,(.20,.20,.20)) for e in(-6,-4,4,6)]
    for x in(C0,C1):voile(x,.8,7.6,17.,zt(x)-1.35,False);quad(s,'enduit',[P3(x,-7.5,zt(x)-1.9),P3(x,7.5,zt(x)-1.9),P3(x,7.5,zt(x)-1.15),P3(x,-7.5,zt(x)-1.15)],u3*(1 if x<99 else -1),BET*.6)
    for x,sg in((-26.5,1),(240.,-1)):quad(s,'enduit',[P3(x,-13.6 if x<0 else -10,zt(x)-7),P3(x,10,zt(x)-7),P3(x,10,zt(x)-.5),P3(x,-13.6 if x<0 else -10,zt(x)-.5)],u3*sg,BET*.7)
    # marquage : axe de chaque chaussée discontinu, rives continues ; joints de dilatation
    def bande(a,b,e0,e1,sg,c=(.86,.86,.84)):z=lambda s_,e:zt(s_)+bomb(e)+.012;quad(s,'trottoir',[P3(a,sg*e0,z(a,e0)),P3(b,sg*e0,z(b,e0)),P3(b,sg*e1,z(b,e1)),P3(a,sg*e1,z(a,e1))],(0,0,1),c)
    for sg in(-1,1):
        for a in np.arange(-24,238,13.):bande(a,a+3.,4.05,4.18,sg)
        for a in np.arange(-24,238,8.):b=min(a+8,238);bande(a,b,.72,.88,sg);bande(a,b,7.35,7.5,sg)
        for x in(C0,C1):bande(x-.12,x+.12,.32,7.98,sg,(.10,.10,.10))
    # garde-corps : barreaux plats et large main courante
    pas=.31 if not leger else 2.4;c=(.60,.52,.40);g=np.array([*(U*.065),0]);h=np.array([*(N_*.02),0])
    for sg in(-1,1):
        x=np.arange(-28,241,3.)
        for a,b in zip(x[:-1],x[1:]):
            w=lambda q:sg*(9.86+elarg(q,sg));J.poutre(P3(a,w(a),zt(a)+1.10),P3(b,w(b),zt(b)+1.10),.20,.09,(.78,.74,.65));J.poutre(P3(a,w(a),zt(a)+.30),P3(b,w(b),zt(b)+.30),.07,.05,c)
        X=np.arange(-28,240,pas);C=np.array([P3(q,sg*(9.86+elarg(q,sg)),zt(q)) for q in X]);k=np.array([-g-h,g-h,g+h,-g+h]);V=np.concatenate([C[:,None]+k[None]+[0,0,.28],C[:,None]+k[None]+[0,0,1.06]],1);F=np.array([q for i in range(4) for j in[(i+1)%4] for q in((i,j,j+4),(i,j+4,i+4))]);J.add(V.reshape(-1,3),(F[None]+8*np.arange(len(X))[:,None,None]).reshape(-1,3),c)
    # mâts d'éclairage par paires, à l'extérieur du garde-corps
    for a in MATS:
        for sg in(-1,1):
            p=P2(a,sg*10.02);z=zt(a)-.4;c=(.27,.22,.18);J.rev(p,[(.12,z),(.11,z+4.),(.07,z+10.3)],6 if leger else 10,c);J.poutre([*p,z+10.2],[*(p-N_*sg*1.1),z+10.35],.08,.08,c);J.poutre([*(p-N_*sg*.5),z+10.36],[*(p-N_*sg*1.6),z+10.46],.36,.14,(.45,.42,.38))
    # potences de signalisation tournées vers les véhicules qui arrivent de Villeneuve ; panneaux sans texte
    for x,e0,e1 in((-32.,10.9,-1.2),(242.4,12.1,1.2)):
        z=zt(x);c=(.55,.56,.56);J.poutre([*P2(x,e0),z-1.],[*P2(x,e0),z+6.9],.42,.42,c)
        for d in(6.15,6.8):J.poutre([*P2(x,e0),z+d],[*P2(x,e1),z+d],.28,.22,c)
        for a,b,h0,h1,k in((3.7,7.3,5.95,11.5,(.02,.09,.30)),(-.9 if x<0 else 1.3,2.7 if x<0 else 3.3,5.9,7.2,(.80,.80,.78)),(8.1,10.6,5.9,7.2,(.80,.80,.78))):J.poutre([*P2(x+.3,a),z+(h0+h1)/2],[*P2(x+.3,b),z+(h0+h1)/2],.08,h1-h0,k);J.poutre([*P2(x+.345,a+.12),z+(h0+h1)/2],[*P2(x+.345,b-.12),z+(h0+h1)/2],.01,h1-h0-.24,k if k[0]>.5 else (.03,.13,.42))
    # ducs-d'Albe
    for a,b in((57.8,-27.7),(65.2,28.1),(158.8,-27.6),(165.8,28.1)):p=A_+U*a+N_*b;J.rev(p,[(.6,11.5),(.6,21.3),(.62,21.3),(.62,22.3),(1e-3,22.4)],8 if leger else 16,(.36,.33,.29));J.rev(p,[(.61,21.4),(.63,21.4),(.63,22.1),(.61,22.1)],8 if leger else 16,(.80,.78,.72))
    J.pose(s,'mobilier')
def petits_ponts(s,leger):
    J=VG.Lot();Q=lambda ax,a,t,z:[t,a,z] if ax else [a,t,z]
    for ax,a,b,L,T in PETITS:
        S=np.arange(a,b+.1,3.);z=lambda q:float(np.interp(q,*np.array(L).T));n=np.array([1.,0,0]) if ax else np.array([0,1.,0]);t0,t1=T[0][0],T[-1][0]
        for u,v in zip(S[:-1],S[1:]):
            zu,zv=z(u)+.03,z(v)+.03
            for (p,h),(q,k) in zip(T[:-1],T[1:]):
                large=q-p>2.8;m=abs(q-p)<.05;quad(s,'trottoir' if q-p>.7 else 'enduit',[Q(ax,u,p,zu+h),Q(ax,v,p,zv+h),Q(ax,v,q,zv+k),Q(ax,u,q,zu+k)],n*(1 if h>k else -1) if m else (0,0,1),(.235,.232,.228) if large else CLAIR if m or q-p<.7 else (.56,.54,.49))
            quad(s,'enduit',[Q(ax,u,t0,zu-.95),Q(ax,v,t0,zv-.95),Q(ax,v,t1,zv-.95),Q(ax,u,t1,zu-.95)],(0,0,-1),BET*.6)
            for t,sg,h in((t0,-1,T[0][1]),(t1,1,T[-1][1])):
                w=t+sg*.12;quad(s,'enduit',[Q(ax,u,w,zu-1.05),Q(ax,v,w,zv-1.05),Q(ax,v,w,zv+h+.12),Q(ax,u,w,zu+h+.12)],n*sg,BET);quad(s,'enduit',[Q(ax,u,w,zu+h+.12),Q(ax,v,w,zv+h+.12),Q(ax,v,t-sg*.12,zv+h+.12),Q(ax,u,t-sg*.12,zu+h+.12)],(0,0,1),CLAIR);quad(s,'enduit',[Q(ax,u,t-sg*.12,zu+h-.02),Q(ax,v,t-sg*.12,zv+h-.02),Q(ax,v,t-sg*.12,zv+h+.12),Q(ax,u,t-sg*.12,zu+h+.12)],-n*sg,CLAIR)
                for e,l in((1.12,.07),(.80,.035),(.48,.035)):J.poutre(Q(ax,u,t,zu+h+e),Q(ax,v,t,zv+h+e),l,l,(.42,.45,.45))
                for q in(u,(u+v)/2):J.poutre(Q(ax,q,t,z(q)+h+.1),Q(ax,q,t,z(q)+h+1.14),.06,.06,(.42,.45,.45))
        m=138.8 if ax else None # axe de chaussée
        for u in np.arange(a+1,b-3,4.5):
            if m:h=np.interp(m,*np.array(T).T)+.045;quad(s,'trottoir',[Q(ax,u,m-.06,z(u)+h),Q(ax,u+1.5,m-.06,z(u+1.5)+h),Q(ax,u+1.5,m+.06,z(u+1.5)+h),Q(ax,u,m+.06,z(u)+h)],(0,0,1),(.86,.86,.84))
    J.pose(s,'mobilier')
def arbres(A):
    k=~shapely.contains_xy(POLY.buffer(1.8),A[:,0],A[:,1])&np.all([np.isnan(petit(P,A[:,0],A[:,1])) for P in PETITS],0);print('arbres retirés sous le pont',(~k).sum());return A[k]
def mobilier(I):
    Z=POLY.buffer(.8);n=sum(map(len,I.values()));I={c:[q for q in v if not shapely.contains_xy(Z,q[0],q[1])] for c,v in I.items()};print('mobilier retiré sous le pont',n-sum(map(len,I.values())));return I
def sans_voirie(M):
    """bordures et trottoirs calculés sur le terrain, dans l'emprise des talus et des travées d'accès"""
    for m,V,F,C in M:
        V,F=np.asarray(V),np.asarray(F);c=V[F].mean(1);s_,e_=axe(c[:,0],c[:,1]);k=~(shapely.contains_xy(POLY,c[:,0],c[:,1])&((s_<-19)|(s_>223)|(c[:,2]>22.)))
        for P in PETITS:k&=np.isnan(petit(P,c[:,0],c[:,1]))
        if k.any():yield m,V,F[k],C
def place(s,sol,leger=False):pont(s,sol,leger);petits_ponts(s,leger);print("pont de l'Europe",s.ntri())
