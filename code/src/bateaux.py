"""Bateaux du quai de la Ligne : hôtel-restaurant, vedettes de plaisance, vedette de secours, péniches d'habitation ; pontons, bornes et bittes ; bac du Rocher des Doms et ses deux embarcadères.
Position, longueur et largeur : orthophoto IGN. Hauteurs : LiDAR HD quand le bateau y figure. Aspect : photos Panoramax (2025) et Wikimedia Commons (2026), consultées et non reproduites.
Aménagement des péniches (plantes, transats, panneaux solaires) : supposé. Partagé par les secteurs du centre (x < 350), de la Ligne et de l'île (rive nord du bac)."""
import numpy as np
import quai_ligne as Q
ZE=16.06
V=(.0314,.0353,.0431) # verre : teinte reconnue par le nuanceur de la visite (reflets, intérieurs éclairés la nuit)
BL=(.80,.80,.78);CR=(.70,.64,.50);NA=(.020,.045,.13);RG=(.36,.035,.03);AL=(.42,.43,.44);NO=(.035,.035,.04);BOI=(.30,.17,.085);TE=(.36,.25,.16);GR=(.20,.21,.21);VT=(.055,.12,.03);BA=(.018,.030,.16);INO=(.55,.56,.57)
_u=Q.M[-1]-Q.M[-4];_u=_u/np.hypot(*_u)
def pt(s,e):
    """abscisse et écart au mur du quai -> plan ; prolongé en ligne droite au-delà du quai"""
    if s>Q.L:return Q.M[-1]+_u*(s-Q.L)+np.array([-_u[1],_u[0]])*e
    return Q.P(s,e)[0]
def lot():
    try:from lot import Lot
    except ImportError:from verger import Lot
    return Lot()
class Nef:
    """coque et superstructures dans le repère du bateau : x de la poupe à la proue, y à bâbord, z au-dessus de l'eau"""
    def __init__(n,J,po,pr,w,ze=ZE,leger=False):
        po,pr=np.asarray(po,float),np.asarray(pr,float);n.J=J;n.o=po;n.L=float(np.hypot(*(pr-po)));n.u=(pr-po)/n.L;n.v=np.array([-n.u[1],n.u[0]]);n.h=w/2;n.ze=ze;n.leger=leger
    def p(n,x,y,z):return [*(n.o+n.u*x+n.v*y),n.ze+z]
    def f(n,P,vers,c):
        """face convexe, orientée vers `vers` (repère du bateau)"""
        P=np.asarray(P,float);k=np.cross(P[1]-P[0],P[2]-P[0]);P=P if k@np.asarray(vers,float)>0 else P[::-1];m=len(P);n.J.add([n.p(*q) for q in P],[[0,i,i+1] for i in range(1,m-1)],c)
    def b(n,p,q,l,h,c):n.J.poutre(n.p(*p),n.p(*q),l,h,c)
    def bloc(n,x0,x1,y0,y1,z0,z1,c,dessus=None):
        for a,s in((x0,-1),(x1,1)):n.f([(a,y0,z0),(a,y1,z0),(a,y1,z1),(a,y0,z1)],(s,0,0),c)
        for a,s in((y0,-1),(y1,1)):n.f([(x0,a,z0),(x1,a,z0),(x1,a,z1),(x0,a,z1)],(0,s,0),c)
        n.f([(x0,y0,z1),(x1,y0,z1),(x1,y1,z1),(x0,y1,z1)],(0,0,1),dessus or c)
    def coque(n,sh,mo,virures,lp,rake=1.2,flare=.45,mur=.35,pont=GR,liston=None,poupe=.72,carre=False,galbe=2.3):
        """sh : franc-bord ; mo : relevé vers la proue ; virures : [(hauteur du haut, couleur), …], la dernière monte jusqu'au franc-bord"""
        L=n.L;n.lp,n.sh,n.mo,n.poupe,n.carre,n.galbe=lp,sh,mo,poupe,carre,galbe;n.mur=mur;m=8 if n.leger else 14
        X=np.unique(np.r_[0,.25,.6,1.2,2.2,3.5,np.linspace(4.5 if L>14 else 3.6,L-lp,max(3,int((L-lp)/6))),L-lp+lp*np.sin(np.linspace(0,np.pi/2,m))]);X=X[X<=L];n.X=X;t=np.clip((X-(L-lp))/lp,0,1);B=n.larg(X);S=n.franc(X)
        def pt_(i,z,g):f=np.clip((z+.5)/(S[i]+.5),0,1);return (X[i]-rake*t[i]**2*(1-f)+.55*(1-f)*max(0,1-X[i]/2.2),g*max(B[i]*(1-flare*t[i]*(1-f)),.012),z)
        zb=-.5
        for zt,c in virures:
            for g in(-1,1):
                for i in range(len(X)-1):
                    a0,a1=min(zb,S[i]),min(zb,S[i+1]);h0,h1=(S[i],S[i+1]) if zt is None else (min(zt,S[i]),min(zt,S[i+1]))
                    if h0-a0<.002 and h1-a1<.002:continue
                    n.f([pt_(i,a0,g),pt_(i+1,a1,g),pt_(i+1,h1,g),pt_(i,h0,g)],(.25*(t[i]>0),g,0),c)
            h=S[0] if zt is None else zt;n.f([pt_(0,zb,-1),pt_(0,zb,1),pt_(0,h,1),pt_(0,h,-1)],(-1,0,0),c);zb=zt
        c=virures[-1][1];ci=np.array(c)*.8
        for i in range(len(X)-1):
            y0,y1=B[i]*.985,B[i+1]*.985;n.f([(X[i],-y0,S[i]-mur),(X[i+1],-y1,S[i+1]-mur),(X[i+1],y1,S[i+1]-mur),(X[i],y0,S[i]-mur)],(0,0,1),pont)
            for g in(-1,1):
                if mur>.05:n.f([(X[i],g*(y0-.05),S[i]-mur),(X[i+1],g*max(y1-.05,.01),S[i+1]-mur),(X[i+1],g*max(y1-.05,.01),S[i+1]),(X[i],g*(y0-.05),S[i])],(0,-g,0),ci)
                n.b((X[i],g*(y0-.01),S[i]+.02),(X[i+1],g*(y1-.01),S[i+1]+.02),.13,.06,liston or ci)
        n.b((.05,-B[0],S[0]+.02),(.05,B[0],S[0]+.02),.12,.06,liston or ci)
        if mur>.05:n.f([(.12,-B[0],S[0]-mur),(.12,B[0],S[0]-mur),(.12,B[0],S[0]),(.12,-B[0],S[0])],(1,0,0),ci)
    def larg(n,x):
        x=np.asarray(x,float);t=np.clip((x-(n.L-n.lp))/n.lp,0,1);r=np.clip(x/(1.2 if n.carre else 3.5),0,1);return n.h*np.sqrt(np.maximum(1-t**n.galbe,0))*(n.poupe+(1-n.poupe)*np.sqrt(1-(1-r)**2))
    def franc(n,x):return n.sh+n.mo*np.clip((np.asarray(x,float)-.55*n.L)/(.45*n.L),0,1)**2
    def cabine(n,x0,x1,hw,z0,z1,c,toit=None,fen=(),re=.45,deb=.12,av=0.,ar=0.,bout=None,base=None,ep=.09):
        """caisse vitrée : hw demi-largeur (bornée par la coque moins re), av/ar : fruit des façades avant et arrière ; fen : (x, largeur, bas, haut, cintre, cadre)"""
        X=np.unique(np.r_[np.linspace(x0,x1,2 if x1<n.L-n.lp else 7)]);Y=np.minimum(hw,np.maximum(n.larg(X)-re,.25));H=z1-z0;yf=lambda x:float(np.interp(x,X,Y))
        def P(i,g,z):k=(z-z0)/H;return (X[i]-(av*k if i==len(X)-1 else 0)+(ar*k if i==0 else 0),g*Y[i],z)
        for g in(-1,1):
            for i in range(len(X)-1):n.f([P(i,g,z0),P(i+1,g,z0),P(i+1,g,z1),P(i,g,z1)],(.001,g,0),c)
        for i,sg in((0,-1),(len(X)-1,1)):n.f([P(i,-1,z0),P(i,1,z0),P(i,1,z1),P(i,-1,z1)],(sg,0,.01),c)
        t=toit or c;xa,xb=X[0]+ar-deb,X[-1]-av+deb
        for i in range(len(X)-1):
            a,b=(xa if i==0 else X[i]),(xb if i==len(X)-2 else X[i+1]);p,q=Y[i]+deb,Y[i+1]+deb;n.f([(a,-p,z1+ep),(b,-q,z1+ep),(b,q,z1+ep),(a,p,z1+ep)],(0,0,1),t);n.f([(a,-p,z1),(b,-q,z1),(b,q,z1),(a,p,z1)],(0,0,-1),np.array(t)*.7)
            for g in(-1,1):n.f([(a,g*p,z1),(b,g*q,z1),(b,g*q,z1+ep),(a,g*p,z1+ep)],(0,g,0),t)
        for x,p,sg in((xa,Y[0]+deb,-1),(xb,Y[-1]+deb,1)):n.f([(x,-p,z1),(x,p,z1),(x,p,z1+ep),(x,-p,z1+ep)],(sg,0,0),t)
        def contour(l,b,h,cin):
            if not cin:return [(-l/2,b),(l/2,b),(l/2,h),(-l/2,h)]
            a=np.linspace(0,np.pi,5 if n.leger else 8);return [(-l/2,b),(l/2,b)]+[(l/2*np.cos(q),h-l/2+l/2*np.sin(q)) for q in a]
        for x,l,b,h,cin,cad in fen:
            for g in(-1,1):
                for k,(e,cc) in enumerate(((.05,cad),(0.,V))):
                    if cc is None:continue
                    n.f([(x+a,g*(yf(x+a)+.012+.012*k),z) for a,z in contour(l+2*e,b-e,h+e,cin)],(.001,g,0),cc)
        if bout: # baies des façades avant et arrière : (nombre, bas, haut, 'av'|'ar'|'2')
            m,b,h,cote=bout
            for i,sg in((0,-1),(len(X)-1,1)):
                if (sg<0 and cote=='av') or (sg>0 and cote=='ar'):continue
                w=2*Y[i]-.24;d=w/m
                for j in range(m):
                    ya,yb=-Y[i]+.12+j*d+.05,-Y[i]+.12+(j+1)*d-.05;K=lambda y,z:(P(i,1,z)[0]+sg*.02,y,z);n.f([K(ya,b),K(yb,b),K(yb,h),K(ya,h)],(sg,0,.01),V)
    def baies(n,x0,x1,l,vide,b,h,cin=False,cad=None):
        m=max(1,int((x1-x0+vide)/(l+vide)));p=(x1-x0)/m;return [(x0+p*(i+.5),l,b,h,cin,cad) for i in range(m)]
    def rambarde(n,x0,x1,z,re=.15,h=.95,c=BL,pas=1.6,lisses=(1.,.5),cotes=(-1,1),bouts=(),hw=9.):
        X=np.linspace(x0,x1,max(2,int((x1-x0)/(pas*(3 if n.leger else 1)))+1));Y=np.minimum(hw,np.maximum(n.larg(X)-re,.03));Z=z(X) if callable(z) else np.full(len(X),float(z))
        for g in cotes:
            for i in range(len(X)):
                n.b((X[i],g*Y[i],Z[i]),(X[i],g*Y[i],Z[i]+h),.035,.035,c)
                if i:
                    for k in lisses:n.b((X[i-1],g*Y[i-1],Z[i-1]+h*k),(X[i],g*Y[i],Z[i]+h*k),.035,.035,c)
        for i in bouts:
            for k in lisses:n.b((X[i],-Y[i],Z[i]+h*k),(X[i],Y[i],Z[i]+h*k),.035,.035,c)
    def taud(n,x0,x1,hw,z,c,h0=None,fl=.22,mat=AL):
        """toile tendue sur arceaux"""
        A=np.linspace(-1,1,5 if n.leger else 7);zf=lambda a:z-fl*a*a
        for a,b in zip(A[:-1],A[1:]):
            q=[(x0,a*hw,zf(a)),(x1,a*hw,zf(a)),(x1,b*hw,zf(b)),(x0,b*hw,zf(b))];n.f(q,(0,0,1),c);n.f([(x,y,w-.012) for x,y,w in q],(0,0,-1),np.array(c)*.6)
        for g in(-1,1):n.f([(x0,g*hw,z-fl),(x1,g*hw,z-fl),(x1,g*hw,z-fl-.13),(x0,g*hw,z-fl-.13)],(0,g,0),c)
        if h0 is not None:
            for x in(x0+.08,x1-.08):
                for g in(-1,1):n.b((x,g*(hw-.03),h0),(x,g*(hw-.03),z-fl),.035,.035,mat)
    def rev(n,x,y,prof,m,c):n.J.rev(np.array(n.p(x,y,0)[:2]),[(r,n.ze+z) for r,z in prof],m,c)
    def boule(n,x,y,z,r,c):n.J.boule(n.p(x,y,z),r,c,not n.leger)
    def plante(n,x,y,z,g=1.,fleur=None):
        n.rev(x,y,[(.13*g,z),(.18*g,z+.28*g),(.0,z+.28*g)],7,(.38,.14,.07));n.boule(x,y,z+.5*g,(.26*g,.26*g,.30*g),VT)
        if fleur is not None:n.boule(x+.05,y,z+.62*g,(.2*g,.2*g,.17*g),fleur)
    def bouee(n,x,y,z,nx=0,ny=1,r=.29):
        a=np.linspace(0,2*np.pi,9 if n.leger else 13);T=np.array([-ny,nx,0.]);n.J.tube([n.p(*(np.array([x,y,z])+T*r*np.cos(q)+np.array([0,0,1.])*r*np.sin(q))) for q in a],.055,(.62,.12,.02),5)
    def table(n,x,y,z,par=None):
        n.rev(x,y,[(.03,z),(.03,z+.70)],5,NO);n.rev(x,y,[(.40,z+.70),(.40,z+.74),(0,z+.74)],10,(.62,.58,.50))
        for a in(0,np.pi/2,np.pi,1.5*np.pi):
            cx,cy=x+.72*np.cos(a),y+.72*np.sin(a);n.bloc(cx-.2,cx+.2,cy-.2,cy+.2,z+.40,z+.45,TE);d=np.array([np.cos(a),np.sin(a)])*.2;e=np.array([-np.sin(a),np.cos(a)])*.2
            n.b((*(np.array([cx,cy])+d-e),z+.68),(*(np.array([cx,cy])+d+e),z+.68),.03,.34,TE)
            if not n.leger:
                for i in(-1,1):
                    for j in(-1,1):n.b((cx+i*.17,cy+j*.17,z),(cx+i*.17,cy+j*.17,z+.42),.03,.03,NO)
        if par is not None:
            n.rev(x,y,[(.025,z),(.025,z+2.45)],5,TE);m=8;R=[(x+1.45*np.cos(k*np.pi/4),y+1.45*np.sin(k*np.pi/4),z+2.12) for k in range(m)]
            for k in range(m):n.f([R[k],R[(k+1)%m],(x,y,z+2.62)],(0,0,1),np.array(par)*(1 if k%2 else .92));n.f([R[k],R[(k+1)%m],(x,y,z+2.60)],(0,0,-1),np.array(par)*.55)
    def transat(n,x,y,z,c,s=1):
        n.f([(x,y-.28,z+.32),(x+s*.95,y-.28,z+.28),(x+s*.95,y+.28,z+.28),(x,y+.28,z+.32)],(0,0,1),c);n.f([(x,y-.28,z+.32),(x-s*.45,y-.28,z+.78),(x-s*.45,y+.28,z+.78),(x,y+.28,z+.32)],(s,0,1),c);n.f([(x,y-.28,z+.31),(x-s*.45,y-.28,z+.77),(x-s*.45,y+.28,z+.77),(x,y+.28,z+.31)],(-s,0,-1),np.array(c)*.6)
        for g in(-.27,.27):n.b((x+s*.8,y+g,z),(x-s*.1,y+g,z+.33),.03,.03,BOI);n.b((x-s*.3,y+g,z),(x+s*.2,y+g,z+.3),.03,.03,BOI)
    def solaire(n,x,y,z,l=1.6,w=1.,inc=.18):
        a,b=z+.10,z+.10+inc;n.f([(x-l/2,y-w/2,a),(x+l/2,y-w/2,a),(x+l/2,y+w/2,b),(x-l/2,y+w/2,b)],(0,0,1),(.016,.022,.055));n.f([(x-l/2,y-w/2,a-.03),(x+l/2,y-w/2,a-.03),(x+l/2,y+w/2,b-.03),(x-l/2,y+w/2,b-.03)],(0,0,-1),INO)
        for k in(0,.5,1):n.b((x-l/2+l*k,y-w/2,a+.004),(x-l/2+l*k,y+w/2,b+.004),.025,.02,INO)
        for g,h in((-1,a),(1,b)):n.b((x-l/2,y+g*w/2,h+.004),(x+l/2,y+g*w/2,h+.004),.03,.03,INO)
    def hublots(n,X,z,r=.15,cad=INO):
        a=np.linspace(0,2*np.pi,9 if n.leger else 13)[:-1]
        for x in X:
            for g in(-1,1):
                for k,(q,c) in enumerate(((r+.04,cad),(r,V))):n.f([(x+q*np.cos(t),g*(float(n.larg(x+q*np.cos(t)))+.012+.012*k),z+q*np.sin(t)) for t in a],(.001,g,0),c)
    def defenses(n,cote,X,z,c=NO):
        for x in X:
            y=cote*(float(n.larg(x))+.10);n.rev(x,y,[(.01,z-.62),(.11,z-.52),(.11,z-.02),(.01,z+.06)],7,c);n.b((x,y,z),(x,cote*float(n.larg(x)),z+.55),.02,.02,NO)
    def antenne(n,x,y,z,h=1.6):n.rev(x,y,[(.022,z),(.008,z+h)],4,BL)
def amarre(J,a,b,fl=.35,c=(.42,.38,.30),r=.022):
    a,b=np.asarray(a,float),np.asarray(b,float);t=np.linspace(0,1,7);J.tube([a+(b-a)*k-[0,0,fl*4*k*(1-k)] for k in t],r,c,4)
# ---------------------------------------------------------------- les types de bateaux
def restaurant(n,cote):
    """hôtel-restaurant de 80 m : coque bleu nuit, cabines à l'arrière, salle vitrée en arcades à l'avant, terrasse sur le toit"""
    L=n.L;n.coque(1.95,1.15,[(.12,RG),(1.42,NA),(None,BL)],11.,rake=2.3,flare=.42,mur=.28,pont=(.13,.16,.20),liston=(.55,.55,.54),galbe=2.1)
    # cabines
    fen=n.baies(7.,50.,.72,2.4,2.35,3.05,False,(.50,.51,.52));n.cabine(4.2,51.,9,1.65,3.92,BL,(.62,.63,.63),fen,re=.42,deb=.06)
    for g in(-1,1):n.b((4.2,g*(float(n.larg(20))-.40),3.45),(51.,g*(float(n.larg(20))-.40),3.45),.03,.05,(.30,.33,.38))
    # salle du restaurant : baies cintrées, avancée arrondie
    xa,xb=51.,L-6.6;n.cabine(xa,xb,9,1.65,4.02,BL,(.62,.63,.63),n.baies(xa+.4,xb-.5,1.02,.34,2.02,3.74,True,(.30,.32,.36)),re=.42,deb=.20,bout=(3,2.05,3.6,'av'))
    # terrasse : pont bleu, garde-corps, tables et parasols
    zt=4.13;X=np.linspace(15.,xb-1.2,14);Y=n.larg(X)-.62
    for i in range(len(X)-1):n.f([(X[i],-Y[i],zt+.01),(X[i+1],-Y[i+1],zt+.01),(X[i+1],Y[i+1],zt+.01),(X[i],Y[i],zt+.01)],(0,0,1),(.055,.10,.21))
    n.rambarde(5.,xb-.9,zt-.05,.55,1.,BL,1.5,(1.,.66,.33),bouts=(0,-1))
    for i,x in enumerate(np.arange(17.,40.,3.7)):
        for y in(-2.15,2.15):n.table(x,y,zt,[(.72,.68,.56),(.035,.07,.20)][(i+(y>0))%2])
    n.taud(41.,49.5,3.3,zt+2.5,(.74,.72,.66),zt,.12,BL)
    for x in(42.6,45.2,47.8):n.table(x,-1.5,zt);n.table(x,1.5,zt)
    n.cabine(54.,60.6,1.9,zt,zt+2.0,(.50,.50,.49),BL,n.baies(54.3,60.3,1.25,.16,zt+.85,zt+1.8,False,NO),deb=.3,av=.35,bout=(3,zt+.85,zt+1.8,'2'))
    for x,h in((57.,2.2),(58.4,1.5)):n.antenne(x,.6,zt+2.09,h)
    n.rev(56.,-.7,[(.42,zt+2.1),(.42,zt+2.28),(.0,zt+2.34)],12,BL);n.bouee(53.8,2.35,zt+.6,-1,0)
    # guirlande de la terrasse
    P=[(x,g*3.5,zt+2.75) for g in(-1,1) for x in np.linspace(16.,40.,5)]
    for x,y,z in P:n.b((x,y,zt),(x,y,z),.045,.045,BL)
    for i in range(4):
        for j in(0,5):
            a,b=np.array(P[i+j]),np.array(P[i+j+1]);t=np.linspace(0,1,9);C=[a+(b-a)*k-[0,0,1.1*k*(1-k)] for k in t];n.J.tube([n.p(*q) for q in C],.010,NO,3)
            for q in C[1:-1]:n.boule(q[0],q[1],q[2]-.06,.05,(1.,.90,.66))
    # avant : treuil, ancres, plantes, mât
    n.rev(L-4.4,0,[(.30,2.5),(.30,3.2),(.38,3.22),(.0,3.3)],10,NO);n.b((L-4.4,-.8,2.95),(L-4.4,.8,2.95),.30,.30,NO);n.rev(L-1.6,0,[(.05,2.9),(.03,5.0)],6,BL)
    for y in(-2.,2.):
        for x in(L-7.4,L-6.4):n.plante(x-.1,y*(1.25 if x<L-7 else 1.),2.0+.35,1.1,(.45,.03,.05) if x<L-7 else None)
    for g in(-1,1):
        x=L-3.4;y=g*(float(n.larg(x))*.86);n.b((x,y,1.75),(x+.1,y+g*.12,1.15),.10,.12,INO);n.b((x-.42,y+g*.06,1.08),(x+.55,y+g*.10,1.08),.16,.16,INO)
    n.defenses(cote,(10,22,34,46,58,66),1.25);n.hublots(np.arange(9.,50.,4.6),.85,.17)
def vedette(n,st,cq,to,cote,g=0):
    """vedette de plaisance ; st : 'fly' (pont supérieur), 'taud' (cockpit bâché), 'ouverte', 'cabine'"""
    L=n.L;k=np.clip(L/12,.55,1.25);sh=.92*k+.12;n.coque(sh,.50*k,[(.10,NO),(.40*k,cq),(None,BL)] if cq is not BL else [(.10,RG),(.24,(.05,.09,.2)),(None,BL)],L*.44,rake=.09*L,flare=.5,mur=.10 if st!='ouverte' else .32,pont=(.60,.58,.53) if st!='taud' else TE,carre=True,poupe=.86,galbe=2.0)
    a,b=L*.30,L*.70;z=sh-.1;hc=1.05*k+.15
    if st!='ouverte':
        n.cabine(a,b,9,z,z+hc,BL,BL,n.baies(a+.25,b-.5,.95*k+.1,.12,z+hc*.42,z+hc*.88,False,None),re=.45*k,deb=.10,av=.65*k,bout=(3,z+hc*.42,z+hc*.88,'av'))
        X=np.linspace(b,L*.86,3);n.cabine(b-.1,L*.86,.95*k,z+.05,z+.42*k,BL,BL,(),re=.6*k,deb=.02,av=.3)
    if st=='fly':
        zt=z+hc+.09;n.cabine(a+.3,b-1.1*k,9,zt,zt+.5,BL,(.55,.55,.53),(),re=.75*k,deb=.02,av=.45,ep=.03);n.f([(b-1.35*k,-.95*k,zt+.5),(b-1.35*k,.95*k,zt+.5),(b-1.75*k,.85*k,zt+.95),(b-1.75*k,-.85*k,zt+.95)],(1,0,.5),V);n.f([(b-1.37*k,-.95*k,zt+.5),(b-1.37*k,.95*k,zt+.5),(b-1.77*k,.85*k,zt+.95),(b-1.77*k,-.85*k,zt+.95)],(-1,0,-.5),V)
        for y in(-.45,.45):n.bloc(a+.9,a+1.35,y-.22,y+.22,zt+.5,zt+.95,(.55,.52,.44))
        n.b((a+.25,-1.2*k,zt),(a+.25,-1.05*k,zt+1.25),.09,.16,BL);n.b((a+.25,1.2*k,zt),(a+.25,1.05*k,zt+1.25),.09,.16,BL);n.b((a+.25,-1.05*k,zt+1.25),(a+.25,1.05*k,zt+1.25),.2,.08,BL);n.antenne(a+.25,.6,zt+1.28,1.5)
        if to is not None:n.taud(a-1.6*k,a+1.9*k,1.35*k,zt+1.75,to,zt,.2)
    if st in('taud','fly'): # cockpit arrière bâché
        n.taud(.4,a+.25,float(n.larg(L*.2))-.18,z+hc+.55*k,to if to is not None else (.16,.17,.18),z,.24)
        n.bloc(.5,1.05,-n.h*.6,n.h*.6,z,z+.45,(.50,.47,.40))
        for g_ in(-1,1):y=g_*(float(n.larg(L*.24))-.2);n.f([(a-.9*k,y,z+.35),(a+.1,y,z+.35),(a+.1,y,z+hc+.2),(a-.9*k,y,z+hc+.2)],(0,g_,0),V);n.f([(a-.9*k,y-.01*g_,z+.35),(a+.1,y-.01*g_,z+.35),(a+.1,y-.01*g_,z+hc+.2),(a-.9*k,y-.01*g_,z+hc+.2)],(0,-g_,0),V)
    if st=='ouverte': # bateau de travail : portique, mât couché, banc
        n.cabine(L*.36,L*.60,.95,sh-.3,sh+1.25,BL,BL,[(L*.48,1.2,sh+.45,sh+1.05,False,None)],deb=.08,av=.35,bout=(2,sh+.45,sh+1.05,'av'))
        for x in(.5,L*.33):
            for y in(-1,1):n.b((x,y*(float(n.larg(x))-.15),sh-.3),(x,y*(float(n.larg(x))-.3),sh+1.75),.05,.05,AL)
            n.b((x,-float(n.larg(x))+.3,sh+1.75),(x,float(n.larg(x))-.3,sh+1.75),.05,.05,AL)
        n.J.tube([n.p(.2,.15,sh+1.82),n.p(L*.9,.15,sh+1.35)],.075,INO,6);n.bloc(1.2,2.6,-.5,.5,sh-.3,sh+.12,(.42,.05,.04))
    if to is not None and st=='cabine':n.taud(.3,a+.1,float(n.larg(L*.2))-.15,z+hc*.98,to,z,.2)
    n.rambarde(L*.52,L-.12,lambda x:n.franc(x)+.04,.10,.52*k+.1,INO,1.15,(1.,),bouts=())
    n.antenne(b-1.2*k,0,z+hc+.1,1.3);n.defenses(cote,(L*.25,L*.45,L*.62),sh*.72,(.60,.60,.58));n.bouee(.02 if L<9 else .05,.0,sh*.62,-1,0,.24)
    if L>8:n.b((-.05,-n.h*.55,sh+.1),(-.05,n.h*.55,sh+.1),.05,.05,INO);n.b((-.02,.7,sh),(-.45,.7,sh+1.),.025,.025,BOI);n.f([(-.42,.7,sh+.95),(-.30,.7,sh+.55),(-.34,1.25,sh+.45),(-.45,1.25,sh+.86)],(-1,0,0),(.45,.03,.04))
def secours(n,cote):
    """vedette de secours : coque en aluminium, bourrelet rouge à filet jaune, timonerie"""
    L=n.L;n.coque(1.0,.38,[(.52,AL),(.66,(.62,.42,.03)),(None,RG)],L*.36,rake=1.3,flare=.45,mur=.22,pont=(.26,.27,.27),liston=(.40,.03,.03),carre=True,poupe=.92)
    a,b=L*.34,L*.52;n.cabine(a,b,1.05,.80,1.45,RG,RG,(),deb=0,ep=.02);n.cabine(a+.05,b-.05,1.0,1.45,2.72,(.62,.62,.60),(.62,.62,.60),n.baies(a+.15,b-.15,.85,.12,1.65,2.45,False,NO),deb=.12,av=.15,ar=.1,bout=(2,1.65,2.45,'2'))
    n.b((a+.02,-1.07,1.42),(a+.02,1.07,1.42),.03,.12,(.62,.42,.03));n.rev((a+b)/2,0,[(.05,2.8),(.05,3.5)],5,INO);n.b(((a+b)/2,-.7,3.05),((a+b)/2,.7,3.05),.10,.12,(.03,.08,.45));n.antenne((a+b)/2,.4,2.8,1.4);n.bloc(b+.5,b+1.7,-.45,.45,.85,1.3,(.42,.03,.03))
    n.rambarde(.4,L-.7,lambda x:n.franc(x)+.02,.12,.72,INO,1.5,(1.,.5));n.J.tube([n.p(.9+.32*np.cos(q),-.7+.0*q,1.2+.32*np.sin(q)) for q in np.linspace(0,2*np.pi,9)],.12,RG,6)
def peniche(n,ty,cote):
    """péniche d'habitation ; hauteurs du rouf relevées au LiDAR"""
    L=n.L;c=dict(blanche=((.05,.10,.16),(.70,.68,.62),(.76,.74,.68)),verte=((.030,.085,.055),(.68,.63,.50),(.78,.76,.70)),rouille=((.13,.050,.028),(.20,.095,.055),(.30,.20,.13)),bois=((.045,.045,.055),(.34,.055,.04),(.66,.60,.48)))[ty]
    fb=dict(blanche=1.55,verte=1.6,rouille=1.75,bois=1.45)[ty];n.coque(fb,.75,[(.10,NO),(fb-.42,c[0]),(None,c[1])],5.2,rake=.75,flare=.22,mur=.32,pont=(.24,.235,.22),liston=(.045,.045,.05),galbe=2.6,poupe=.80)
    z=fb-.32;hh=dict(blanche=3.35,verte=3.3,rouille=2.65,bois=2.75)[ty]
    n.hublots(np.arange(6.,L-7.,3.1),fb-.72,.14)
    if ty=='blanche': # proue vers l'amont, cockpit devant le rouf
        a,b=1.8,L*.60;n.cabine(a,b,9,z,hh,c[2],(.62,.62,.60),n.baies(a+.8,b-.6,1.15,.95,z+.75,hh-.35,False,(.22,.12,.06)),re=.55,deb=.12,bout=(3,z+.7,hh-.3,'av'))
        for i in range(6):n.solaire(a+2.+i*1.75,-.75,hh+.09,1.65,1.05)
        for i in range(6):n.solaire(a+2.+i*1.75,.55,hh+.09,1.65,1.05)
        n.cabine(b+.9,b+3.6,1.55,z,4.0,(.30,.17,.085),BL,n.baies(b+1.1,b+3.4,1.05,.14,z+1.35,3.75,False,None),deb=.22,av=.15,bout=(3,z+1.35,3.75,'2'))
        n.taud(b+3.9,b+7.,1.9,3.55,(.58,.42,.10),z,.18);n.table(b+5.4,0,z);xs=(b+8.,b+8.6)
        for x in xs:n.plante(x,1.2,z,1.1,(.5,.05,.12));n.plante(x,-1.2,z,1.)
        n.bloc(-1.35,-.35,-.75,.75,.15,.55,(.42,.44,.46));zt=hh+.1
    elif ty=='verte': # marinière à l'arrière, longue maison claire, terrasse bâchée à l'avant
        n.cabine(1.6,5.4,1.9,z,4.15,c[2],BL,n.baies(1.8,5.2,1.0,.14,z+1.45,3.85,False,None),deb=.2,av=.12,ar=.1,bout=(3,z+1.45,3.85,'2'))
        a,b=6.2,L*.70;n.cabine(a,b,9,z,hh,c[2],(.70,.69,.65),n.baies(a+.8,b-.8,1.3,1.1,z+.7,hh-.35,False,(.40,.42,.42)),re=.55,deb=.12)
        for x in np.arange(a+3,b-2,5.2):n.bloc(x-.7,x+.7,-.6,.6,hh+.09,hh+.32,BL,V)
        n.taud(b+.4,b+5.4,2.1,3.35,(.02,.16,.18),z,.2);n.table(b+2.,0,z);n.table(b+4.,.2,z);n.transat(b+6.8,.9,z,(.55,.50,.40));n.transat(b+6.8,-.6,z,(.05,.18,.32));zt=hh+.1
        for x in np.arange(a+1,b,3.6):n.plante(x,cote*1.75,zt,.8,[(.5,.03,.10),None,(.55,.40,.03)][int(x)%3])
    elif ty=='rouille': # ancienne péniche de fret : hiloires, écoutilles, timonerie
        a,b=6.,L-6.5;n.cabine(a,b,9,z,hh-.35,(.17,.085,.05),(.22,.13,.085),n.baies(a+1.4,b-1.,.8,2.6,z+.22,hh-.62,False,(.30,.28,.24)),re=.6,deb=.05)
        for x in np.arange(a+1.,b-.5,1.9):n.b((x,-1.95,hh-.22),(x,1.95,hh-.22),.10,.08,(.13,.06,.035))
        n.cabine(1.5,4.6,1.6,z,4.6,(.30,.19,.11),(.42,.40,.36),n.baies(1.7,4.4,1.05,.16,z+1.75,4.25,False,None),deb=.2,av=.1,bout=(3,z+1.75,4.25,'2'))
        n.bloc(a+17.,a+17.4,-2.3,2.3,z,hh-.1,(.55,.53,.48));n.bloc(b-9.,b-1.,-1.7,1.7,hh-.28,hh+.02,(.30,.20,.125));n.rev(b+2.6,0,[(.28,z),(.28,z+.7),(0,z+.75)],9,NO);zt=hh-.26
        for x in(a+3,a+5.5,a+9.):n.plante(x,cote*1.4,zt,1.05,None if x<a+4 else (.45,.05,.06))
        n.transat(a+12,.4,zt,(.50,.08,.05));n.transat(a+12,-.7,zt,(.55,.50,.40))
    else: # pont en bois, rouf arrière blanc, écoutilles vitrées
        n.cabine(1.4,8.6,9,z,3.1,BL,(.74,.73,.70),n.baies(1.9,8.3,1.05,.5,z+.8,2.75,False,(.05,.05,.06)),re=.5,deb=.18,av=.15,bout=(3,z+.8,2.75,'2'))
        X=np.linspace(8.8,L-4.6,6);Y=n.larg(X)-.45
        for i in range(5):n.f([(X[i],-Y[i],z+.42),(X[i+1],-Y[i+1],z+.42),(X[i+1],Y[i+1],z+.42),(X[i],Y[i],z+.42)],(0,0,1),(.27,.17,.10));[n.f([(X[i],g*Y[i],z),(X[i+1],g*Y[i+1],z),(X[i+1],g*Y[i+1],z+.42),(X[i],g*Y[i],z+.42)],(0,g,0),(.60,.57,.48)) for g in(-1,1)]
        zt=z+.42
        for x in(12.4,21.4):n.bloc(x-1.6,x+1.6,-1.25,1.25,zt,zt+.55,BL,(.66,.66,.63))
        n.taud(15.,19.4,1.8,zt+2.35,(.52,.13,.05),zt,.2);n.table(16.3,0,zt);n.table(18.2,.1,zt);n.bloc(-1.1,-.3,-1.6,1.6,.35,.8,(.42,.05,.035))
        for x in(9.8,14.2,20.,24.2,25.2):n.plante(x,cote*1.75,zt,1.,[(.55,.04,.10),None,(.55,.45,.05)][int(x)%3])
        n.bouee(8.75,1.3,z+1.1,1,0)
    # commun : garde-corps, mât, cheminée, vélos, bittes, défenses
    n.rambarde(L-6.,L-.5,lambda x:n.franc(x)+.02,.10,.7,(.60,.60,.57),1.3,(1.,.5));n.rambarde(.35,5.,fb,.10,.7,(.60,.60,.57),1.3,(1.,.5),bouts=(0,))
    n.rev(L-3.6,0,[(.06,fb+.1),(.045,fb+3.6)],6,(.55,.53,.46));n.b((L-3.6,-.35,fb+3.1),(L-3.6,.35,fb+3.1),.04,.04,(.55,.53,.46))
    x=L*.32;n.rev(x,-.9*cote,[(.07,hh-.1),(.07,hh+.75),(.12,hh+.77),(.12,hh+.86),(0,hh+.92)],8,NO)
    for x in(1.0,L-4.6):
        for g in(-1,1):n.rev(x,g*(float(n.larg(x))-.28),[(.08,fb-.3),(.08,fb+.18),(.12,fb+.2),(0,fb+.26)],7,NO)
    n.defenses(cote,np.linspace(4.,L-6.,5),fb*.6);n.bouee(L*.5,cote*(float(n.larg(L*.5))-.02),fb-.02+.0,0,1,.27)
def bac(n):
    """bac du Rocher des Doms : coque blanche à liston rouge, timonerie et salon vitrés à l'avant, plate-forme couverte à l'arrière ; renvoie les vitrages à part"""
    L=n.L;n.coque(.92,.12,[(.10,(.30,.30,.29)),(None,(.72,.72,.70))],L*.20,rake=.8,flare=.30,mur=.0,pont=(.60,.60,.57),liston=(.42,.02,.03),carre=True,poupe=.94,galbe=3.2)
    z=.94;W=1.78;zt=3.05;v=lot();n2=Nef(v,(0,0),(L,0),2*n.h,0.);xa,xc,xb=2.3,5.6,L-1.75 # arrière ouvert, début du salon, avant
    # allège du salon et de la timonerie, montants, toit
    for g in(-1,1):
        n.f([(xc,g*W,z),(xb,g*W,z),(xb-.12,g*W,z+.78),(xc,g*W,z+.78)],(0,g,0),BL);n.f([(xc,g*(W-.05),z),(xb,g*(W-.05),z),(xb-.12,g*(W-.05),z+.78),(xc,g*(W-.05),z+.78)],(0,-g,0),(.55,.55,.53))
        for x in(xc,xc+1.35,xc+2.7,xb-1.35,xb-.10):n.b((x,g*(W-.02),z+.7),(x-(.30 if x>xb-.2 else 0),g*(W-.02),zt),.07,.09,BL)
        n2.f([(xc+.05,g*(W-.02),z+.80),(xb-.15,g*(W-.02),z+.80),(xb-.42,g*(W-.02),zt-.05),(xc+.05,g*(W-.02),zt-.05)],(0,g,0),(.5,.5,.5))
        for x in(xa-.1,(xa+xc)/2):n.b((x,g*(W-.02),z),(x,g*(W-.02),zt-.04),.06,.06,BL)
        [n.f([(p,g*W,z),(q,g*W,z),(q,g*W,z+.32),(p,g*W,z+.32)],(0,g,0),BL) for p,q in((xa-1.3,xa-.1),(xa+1.15,xc))]
        for h in(.55,.78,1.0):[n.b((p,g*(W-.02),z+h),(q,g*(W-.02),z+h),.035,.035,BL) for p,q in((xa-1.3,xa-.1),(xa+1.15,xc))]
        for x in(xa-1.3,xa-.7,xa+1.15,xa+2.,xa+2.7):n.b((x,g*(W-.02),z),(x,g*(W-.02),z+1.),.035,.035,BL)
        n.bloc(xc+.3,xb-1.7,g*1.45-.22,g*1.45+.22,z+.40,z+.46,BOI);n.bloc(xa+1.3,xc-.2,g*1.42-.2,g*1.42+.2,z+.40,z+.46,BOI) # bancs
        for x in np.arange(xa+.3,xb-1.7,1.5):n.bloc(x-.03,x+.03,g*1.42-.16,g*1.42+.16,z,z+.4,INO)
    n.f([(xb,-W,z),(xb,W,z),(xb-.12,W,z+.78),(xb-.12,-W,z+.78)],(1,0,.1),BL);n.f([(xb-.05,-W,z),(xb-.05,W,z),(xb-.17,W,z+.78),(xb-.17,-W,z+.78)],(-1,0,-.1),(.5,.5,.48))
    for y in(-W+.05,-.62,.62,W-.05):n.b((xb-.12,y,z+.76),(xb-.42,y,zt),.07,.07,BL)
    n2.f([(xb-.13,-W+.05,z+.8),(xb-.13,W-.05,z+.8),(xb-.42,W-.05,zt-.05),(xb-.42,-W+.05,zt-.05)],(1,0,.3),(.5,.5,.5))
    n.bloc(xb-1.0,xb-.5,.15,1.35,z,z+1.0,(.30,.31,.33));n.bloc(xb-1.9,xb-1.5,.5,1.,z,z+.55,(.05,.06,.10));n.bloc(xb-1.55,xb-1.45,.5,1.,z+.5,z+1.15,(.05,.06,.10)) # pupitre et siège
    for x0,x1,h in((xa-.4,xc+.05,zt+.03),(xc-.1,xb-.15,zt)):n.bloc(x0,x1,-W-.10,W+.10,h,h+.09,BL);n.f([(x0,-W-.1,h),(x1,-W-.1,h),(x1,W+.1,h),(x0,W+.1,h)],(0,0,-1),(.6,.6,.58))
    for h in(.55,1.0):n.b((.55,-W+.1,z+h),(.55,W-.1,z+h),.035,.035,BL);[n.b((.55,g*(W-.1),z+h),(xa-1.3,g*(W-.02),z+h),.035,.035,BL) for g in(-1,1)]
    for y in np.linspace(-W+.1,W-.1,14):n.b((.55,y,z),(.55,y,z+1.),.02,.02,BL)
    # avant : coffre, taquets, drapeau ; toit : radar et mâts
    n.bloc(xb+.12,xb+.62,-.7,.7,z,z+.55,(.05,.05,.055),(.42,.10,.03));n.rev(L-.55,-.4,[(.02,z),(.02,z+2.)],4,BOI);n.f([(L-.55,-.4,z+1.95),(L-.62,-.4,z+1.2),(L-.95,-.32,z+1.15),(L-.92,-.34,z+1.8)],(0,-1,0),NA);n.f([(L-.55,-.39,z+1.95),(L-.62,-.39,z+1.2),(L-.95,-.31,z+1.15),(L-.92,-.33,z+1.8)],(0,1,0),NA)
    n.rev(xb-1.6,0,[(.04,zt+.09),(.04,zt+.7)],5,INO);n.b((xb-1.6,-.42,zt+.45),(xb-1.6,.42,zt+.45),.09,.09,BL);n.antenne(xb-1.1,.8,zt+.09,1.9);n.boule(xb-1.6,0,zt+.78,.07,BL);n.bouee(xc-.12,W-.4,z+1.55,-1,0,.27)
    n.b((.2,0,z+.0),(.2,0,z+1.6),.025,.025,BOI)
    for i,c in enumerate((NA,(.75,.75,.73),RG)):n.f([(.18-.17*i,0,z+1.6-.05*i),(.18-.17*(i+1),0,z+1.55-.05*i),(.16-.17*(i+1),0,z+1.12-.05*i),(.16-.17*i,0,z+1.17-.05*i)],(0,1,0),c);n.f([(.18-.17*i,.004,z+1.6-.05*i),(.18-.17*(i+1),.004,z+1.55-.05*i),(.16-.17*(i+1),.004,z+1.12-.05*i),(.16-.17*i,.004,z+1.17-.05*i)],(0,-1,0),c)
    return v
# ---------------------------------------------------------------- le quai : (poupe, proue) en abscisse et écart au mur
FLOTTE=[('resto',(3.6,14.5),(83.6,15.1),9.2,None),('ved',(93.,11.),(99.3,11.),2.7,('cabine',(.05,.09,.2),(.55,.42,.24))),('ved',(102.,10.5),(108.,10.5),2.6,('cabine',(.30,.05,.04),None)),('secours',(107.6,17.6),(119.4,17.5),3.7,None),
 ('ved',(200.,7.75),(210.6,7.5),3.4,('taud',(.05,.10,.12),(.20,.21,.22))),('ved',(211.4,8.05),(223.4,8.),3.9,('cabine',(.05,.09,.2),(.018,.030,.16))),('ved',(222.4,12.9),(236.6,12.8),4.3,('fly',(.018,.035,.12),(.018,.030,.16))),('ved',(224.9,8.2),(237.,8.2),3.9,('fly',(.10,.11,.12),None)),
 ('ved',(240.8,7.9),(251.,7.8),3.5,('ouverte',(.35,.33,.30),None)),('ved',(269.6,8.75),(290.4,9.65),4.1,('taud',(.02,.05,.17),(.018,.030,.16))),('ved',(295.2,10.3),(309.6,12.1),4.0,('taud',(.12,.04,.03),(.42,.36,.27))),
 ('pen',(356.8,17.2),(384.6,19.1),5.0,'blanche'),('pen',(393.6,17.4),(431.,15.7),5.1,'verte'),('pen',(436.6,17.6),(475.2,17.3),5.0,'rouille'),('pen',(487.,19.4),(516.4,19.7),5.2,'bois')]
def arbres(A,ox,oy):
    """les bateaux et les pieux montent dans la classe végétation haute du LiDAR : aucun arbre sur l'eau du quai"""
    A=np.asarray(A);X=A[:,:2]+[ox,oy];k=np.ones(len(A),bool);L=[(pt(*a),pt(*b),w) for _,a,b,w,_ in FLOTTE]+([(SUD['a'],SUD['b'],16.)] if ox==0 else [])
    for p,q,w in L:
        l=np.hypot(*(q-p));u=(q-p)/l;d=X-p;k&=~((d@u>-3)&(d@u<l+3)&(abs(d@np.array([-u[1],u[0]]))<w/2+1.5))
    print('arbres retirés des bateaux',int((~k).sum()));return A[k]
def dans(p,ox):return (p[0]<Q.XC) if ox==0 else p[0]>=Q.XC
def bitte(J,p,z,c=RG):J.bloc(p,(1.,0.),.32,.32,z,z+.03,(.62,.62,.60));J.rev(p,[(.13,z+.02),(.10,z+.24),(.17,z+.27),(.17,z+.34),(0,z+.37)],9,c)
def borne(J,p,u,z):
    """borne d'eau et d'électricité entre deux arceaux rouges"""
    J.bloc(p,u,.17,.17,z,z+1.0,(.60,.60,.58));J.bloc(p,u,.19,.19,z+1.0,z+1.06,(.25,.26,.27));v=np.array([-u[1],u[0]])
    for g in(-1,1):J.tube([[*(p+u*g*.42+v*a),z+h] for a,h in((-.32,0),(-.32,.72),(-.22,.9),(0,.96),(.22,.9),(.32,.72),(.32,0))],.028,RG,6)
PORTE=[] # surfaces où l'on marche : le mobilier n'arrête pas le visiteur, un tablier porteur est caché 2 cm sous le platelage
def porteur(P):P=np.asarray(P,float);PORTE.append(P if np.cross(P[1]-P[0],P[2]-P[0])[2]>0 else P[::-1])
def appuis(s):
    for P in PORTE:s.quad('sombre',P)
    PORTE.clear()
def passerelle(J,a,za,b,zb,l=1.1,h=1.0,treillis=True,c=INO):
    a,b=np.asarray(a,float),np.asarray(b,float);u=(b-a)/np.hypot(*(b-a));v=np.array([-u[1],u[0]]);J.poutre([*a,za],[*b,zb],l,.08,(.38,.39,.39));m=max(2,int(np.hypot(*(b-a))/1.2))
    for g in(-1,1):
        P=[(a+(b-a)*k/m+v*g*l/2,za+(zb-za)*k/m) for k in range(m+1)]
        for i,(p,z) in enumerate(P):
            J.poutre([*p,z],[*p,z+h],.04,.04,c)
            if i:
                q,w=P[i-1]
                for k in(h,.08):J.poutre([*q,w+k],[*p,z+k],.045,.045,c)
                if treillis:J.poutre([*q,w+(.08 if i%2 else h)],[*p,z+(h if i%2 else .08)],.03,.03,c)
                else:J.poutre([*q,w+h*.5],[*p,z+h*.5],.03,.03,c)
def place(s,ox,oy,sol,sig=None,leger=False):
    O=np.array([ox,oy],float);J=lot();n0=sum(s.ntri().values());nb=0;R=[];LE=lambda q:float(Q.le(np.clip(q,0,Q.L)));ZB=lambda q:float(Q.i_(np.clip(q,0,Q.L),Q.ZB))
    for ty,a,b,w,o in FLOTTE:
        A,B=pt(*a),pt(*b);m=(A+B)/2
        if not dans(m,ox):continue
        n=Nef(J,A-O,B-O,w,leger=leger);nb+=1;cote=1 if float(n.v@(pt((a[0]+b[0])/2,0)-m))>0 else -1
        if ty=='resto':
            restaurant(n,cote)
        elif ty=='ved':vedette(n,*o,cote)
        elif ty=='secours':secours(n,cote)
        else:peniche(n,o,cote)
        # amarres vers le quai
        if ty!='secours' and b[0]<Q.L+3 and not(ty=='ved' and a[1]>12):
            for x,ds in((1.,-3.),(n.L-1.6,3.5)):
                q=float(np.clip(a[0]+(b[0]-a[0])*x/n.L+ds,1,Q.L-1));e=LE(q)-.42
                if float(Q.i_(q,Q.BORD))<.5:continue
                P=pt(q,e)-O;R.append((P,ZB(q)));y=cote*float(n.larg(x))*.93;amarre(J,n.p(x,y,float(n.franc(x))+.05),[*P,ZB(q)+.28],.30)
        # passerelle des grands bateaux
        if ty in('resto','pen'):
            for x in((39.,) if ty=='resto' else (n.L*.30,) if b[0]<Q.L else (n.L*.22,n.L*.75)):
                q=a[0]+(b[0]-a[0])*x/n.L;P=np.array(n.p(x,cote*(float(n.larg(x))-.15),0)[:2]);e=LE(q)-1.2 if q<Q.L-25 else None
                if e is None: # au-delà du quai : la berge, première terre à plus de 60 cm au-dessus de l'eau
                    d=(pt(q,0)-O-P);d/=np.hypot(*d);t=next((t for t in np.arange(1.5,14.,.5) if float(sol(*(P+d*t)))>ZE+.6),None)
                    if t is None:continue
                    P2=P+d*(t+.6);z2=float(sol(*P2))+.12
                else:P2=pt(q,e)-O;z2=ZB(q)+.10
                passerelle(J,P,ZE+(1.98 if ty=='resto' else float(n.franc(x))+.05),P2,z2,1.0,treillis=False)
    for p,z in R:bitte(J,p,z)
    # ponton de la vedette de secours : flotteur biseauté, passerelle en treillis, portillon
    if dans(pt(112,12),ox):
        P=[pt(*q)-O for q in((107.8,13.55),(118.6,13.5),(120.,15.45),(107.8,15.5))];c=np.mean(P,0)
        for i in range(4):
            a,b=P[i],P[(i+1)%4];N=np.array([b[1]-a[1],a[0]-b[0]]);N=N if N@((a+b)/2-c)>0 else -N;q=np.array([[*a,ZE-.4],[*b,ZE-.4],[*b,ZE+.52],[*a,ZE+.52]]);k=np.cross(q[1]-q[0],q[2]-q[0])[:2]@N>0;J.add(q if k else q[::-1],[[0,1,2],[0,2,3]],(.30,.31,.32))
        q=np.array([[*p,ZE+.52] for p in P]);J.add(q if np.cross(q[1]-q[0],q[2]-q[0])[2]>0 else q[::-1],[[0,1,2],[0,2,3]],(.42,.43,.44));e=LE(110.6);passerelle(J,pt(110.6,e-.3)-O,ZB(110.6)+.06,pt(110.6,14.)-O,ZE+.62,1.3)
        a,b=pt(109.9,e-.25)-O,pt(111.3,e-.25)-O
        for k in np.linspace(0,1,8):J.poutre([*(a+(b-a)*k),ZB(110.6)],[*(a+(b-a)*k),ZB(110.6)+2.1],.03,.03,INO)
        for h in(.1,1.1,2.1):J.poutre([*a,ZB(110.6)+h],[*b,ZB(110.6)+h],.04,.04,INO)
        J.poutre([*(pt(117.5,LE(117.5))-O),ZB(117)-.5],[*(pt(117.5,13.6)-O),ZE+.35],.12,.12,INO)
    # bornes et bouche d'incendie relevées sur photo
    for q in(75.,117.2,190.3,231.6):
        p=pt(q,LE(q)-1.15)
        if dans(p,ox):u=pt(q+.3,3)-pt(q-.3,3);borne(J,p-O,u/np.hypot(*u),ZB(q))
    p=pt(118.4,2.9)
    if dans(p,ox):J.rev(p-O,[(.13,ZB(118)),(.11,ZB(118)+.08),(.11,ZB(118)+.72),(.14,ZB(118)+.74),(.12,ZB(118)+.88),(0,ZB(118)+.94)],9,RG)
    for q in(121.3,81.2):
        p=pt(q,LE(q)-.45)
        if dans(p,ox):bitte(J,p-O,ZB(q))
    if ox==0:rive_sud(J,O,sol)
    appuis(s);J.pose(s,'mobilier');print('bateaux du quai : %d, %d triangles'%(nb,sum(s.ntri().values())-n0))
# ---------------------------------------------------------------- le bac : embarcadères et parcours
SUD=dict(a=np.array([179.3,282.2]),b=np.array([175.6,302.0]),w=4.1) # axe du ponton flottant (orthophoto)
def rive_sud(J,O,sol):
    a,b=SUD['a']-O,SUD['b']-O;u=(b-a)/np.hypot(*(b-a));v=np.array([-u[1],u[0]]);h=SUD['w']/2;t0=4.2;L=float(np.hypot(*(b-a)))
    J.bloc((a+u*t0+b)/2,u,(L-t0)/2,h,ZE-.35,ZE+.55,(.50,.41,.32));J.bloc((a+u*t0+b)/2,u,(L-t0)/2-.05,h-.05,ZE+.55,ZE+.60,(.54,.45,.36))
    p=a-v*.55-u*1.2;z=float(sol(*p))+.06;p2=a-v*.55+u*13.5;passerelle(J,p,z,p2,ZE+.70,1.75,1.05);w=v*.80;porteur([[*(p-u*.5-w),z-.02],[*(p-u*.5+w),z-.02],[*(p+w),z+.02],[*(p-w),z+.02]]);porteur([[*(p-w),z+.02],[*(p+w),z+.02],[*(p2+w),ZE+.72],[*(p2-w),ZE+.72]])
    c0,c1=a+u*(t0+.1),b-u*.1;w=v*(h-.1);porteur([[*(c0-w),ZE+.58],[*(c0+w),ZE+.58],[*(c1+w),ZE+.58],[*(c1-w),ZE+.58]]) # rampe en treillis posée sur le ponton
    for g,x0,x1 in((-1,t0,L),):
        P=[b*0+a+u*x+v*g*h for x in np.linspace(x0,x1,9)]
        for i,q in enumerate(P):
            J.poutre([*q,ZE+.6],[*q,ZE+1.65],.045,.045,INO)
            if i:[J.poutre([*P[i-1],ZE+.6+k],[*q,ZE+.6+k],.04,.04,INO) for k in(1.05,.7,.35)]
    for k in(.35,.7,1.05):J.poutre([*(b-v*h),ZE+.6+k],[*(b+v*h*.1),ZE+.6+k],.04,.04,INO)
    # quatre pieux et la poutre pare-chocs, côté amont
    for x,y in((181.2,303.9),(183.2,297.4),(184.9,289.6),(186.6,283.2)):
        c=np.array([x,y])-O;J.rev(c,[(.36,12.),(.36,ZE+4.6),(.40,ZE+4.62),(.40,ZE+4.75),(0,ZE+4.8)],12,(.52,.49,.43));J.rev(c,[(.37,ZE+.1),(.37,ZE+1.3)],12,(.24,.12,.07));q=c-v*1.35*-1.;J.poutre([*c,ZE+.75],[*(c+v*1.9),ZE+.75],.12,.16,INO)
    c0,c1=np.array([181.9,304.6])-O,np.array([188.,281.2])-O;J.poutre([*c0,ZE+.25],[*c1,ZE+.25],.55,.9,(.47,.45,.41));w=(c1-c0)/np.hypot(*(c1-c0))
    for k in np.linspace(.2,np.hypot(*(c1-c0))-.2,12):J.poutre([*(c0+w*k),ZE+.7],[*(c0+w*k),ZE+1.65],.04,.04,INO)
    for k in(1.65,1.2):J.poutre([*c0,ZE+k],[*c1,ZE+k],.04,.04,INO)
    J.rev(b+v*(h-.3)-u*.6,[(.10,ZE+.6),(.10,ZE+.95),(.15,ZE+.98),(0,ZE+1.05)],8,NO);J.rev(b+v*(h-.3)-u*9.,[(.10,ZE+.6),(.10,ZE+.95),(.15,ZE+.98),(0,ZE+1.05)],8,NO)
def rive_nord(s,ox,oy,sol,leger=False):
    """petit appontement de la Barthelasse : plate-forme sur pieux et rampe vers le chemin de halage"""
    O=np.array([ox,oy],float);J=lot();c=np.array([73.0,432.0])-O;u=np.array([.995,-.10]);v=np.array([.10,.995]);z=ZE+.95;J.bloc(c,u,3.6,.95,z-.14,z,(.40,.39,.36))
    for a in(-3.2,0.,3.2):J.rev(c+u*a-v*.8,[(.13,12.),(.13,z+.55),(0,z+.6)],8,(.20,.14,.10))
    for k in(1.05,.55):J.poutre([*(c-u*3.55-v*.9),z+k],[*(c-u*3.55+v*.9),z+k],.045,.045,INO);J.poutre([*(c+u*3.55-v*.9),z+k],[*(c+u*3.55+v*.9),z+k],.045,.045,INO);J.poutre([*(c-u*3.55+v*.9),z+k],[*(c-u*.1+v*.9),z+k],.045,.045,INO);J.poutre([*(c+u*1.7+v*.9),z+k],[*(c+u*3.55+v*.9),z+k],.045,.045,INO)
    for a,b in((-3.55,-.9),(-3.55,.9),(3.55,-.9),(3.55,.9),(-.1,.9),(1.7,.9)):J.poutre([*(c+u*a+v*b),z],[*(c+u*a+v*b),z+1.07],.05,.05,INO)
    a=c+u*.8+v*.8;t=next((t for t in np.arange(1.,14.,.25) if float(sol(*(a+v*t)))>z+.1),5.);b=a+v*(t+.7);zb=float(sol(*b))+.05;passerelle(J,a,z-.03,b,zb,1.6,1.05,False);w=u*.74;porteur([[*(a-w),z-.01],[*(a+w),z-.01],[*(b+w),zb+.02],[*(b-w),zb+.02]]);e,g=u*3.5,v*.9;porteur([[*(c-e-g),z-.02],[*(c+e-g),z-.02],[*(c+e+g),z-.02],[*(c-e+g),z-.02]])
    appuis(s);J.pose(s,'mobilier');print('embarcadère nord du bac : rampe %.1f m, berge %.2f'%(t,float(sol(*b))))
def bac_visite(d):
    """modèle du bac pour la visite : d/bac.bin (positions, couleurs) et d/bac.json"""
    import json
    J=lot();n=Nef(J,(0,0),(12.9,0),4.5,0.);v=bac(n);o=0;H={};B=b''
    for k,l in(('corps',J),('vitre',v)):
        P=np.concatenate(l.V)[np.concatenate(l.F).ravel()];C=np.concatenate(l.C)[np.concatenate(l.F).ravel()];P=np.c_[P[:,0]-6.45,P[:,2],-P[:,1]].astype('<f4');C=(np.clip(C,0,1)*255).round().astype('u1');C=np.r_[C.ravel(),np.zeros(-C.size%4,'u1')];H[k]=[len(B),len(P)];B+=P.tobytes()+C.astype('u1').tobytes()
    # parcours : temps (s), x, y, cap (degrés, 0 = nord, sens horaire) ; ligne et quais d'après OpenStreetMap et l'orthophoto, manœuvres supposées
    H['quais']=[[0,172.7,292.,169.5],[34,172.7,292.,169.5],[52,165.,306.,205.],[66,157.,316.,275.],[80,151.,324.,318.],[122,108.,384.,323.],[142,88.,408.,350.],[158,76.5,423.,415.],[172,72.6,428.7,455.7],[209,72.6,428.7,455.7],[224,82.,425.5,470.],[240,98.,410.,496.],[284,147.,340.,507.],[308,164.5,309.,520.],[328,172.7,292.,529.5]];H['cycle']=328;H['nord']=8;H['ze']=ZE
    H['rives']=[[180.2,277.6],[74.4,440.2]] # où l'on descend
    open(d+'/bac.bin','wb').write(B);json.dump(H,open(d+'/bac.json','w'));print('bac :',{k:H[k] for k in('corps','vitre')},len(B)//1024,'ko')
if __name__=='__main__':
    import sys;sys.path[:0]=['ligne/src'];bac_visite(sys.argv[1])
