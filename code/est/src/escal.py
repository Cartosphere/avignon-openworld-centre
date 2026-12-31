"""Passage et grand escalier de l'ancien hôpital Sainte-Marthe, redessinés aux cotes d'un relevé photo 360° (deux volées droites autour d'un vide, palier nord, galerie sud).
Cotes : calage de neuf vues sur les arêtes communes, puis mise à l'échelle sur la façade et la cour (BD TOPO). Statues, tableaux et papiers : évocations."""
import numpy as np
from prim import *
from stpierre import ruban
from horloge import Fa
SL,ACA,GR,FER,PL=(.350,.358,.372),(.42,.235,.155),(.80,.755,.695),(.10,.095,.09),(.70,.68,.635)
A=7.6;XB=4.72;P0,P1,P2,P3,P4=-.70,-2.65,-3.20,-12.90,-15.0;ZE,ZN,ZG,ZC,ZP=.96,4.62,7.14,12.9,6.02
def escalier(S,S0,N,M,h):
    """N : mur nord du hall (cadre), M : menuiserie, h : outils du hall"""
    MUR,SOL,BOIS,OBJ,LAMPE,CIEL=h['MUR'],h['SOL'],h['BOIS'],h['OBJ'],h['LAMPE'],h['CIEL'];mu,baie,de,rampe,entab,pil=h['mu'],h['baie'],h['de'],h['rampe'],h['entab'],h['pil'];m=N.L/2;g=N.g;P=lambda x,z,e:N.P(m+x,z,e)
    mu2=lambda Q:(mu(Q),mu(Q[::-1]));F=lambda x0,p0,x1,p1:Fa(S,N.q(m+x0,p0),N.q(m+x1,p1),g,None);re=lambda x,l,z0,z1:np.array([[x-l,z0],[x+l,z0],[x+l,z1],[x-l,z1]])
    sol=lambda x0,x1,p0,p1,z,c=GR:M.aplat(SOL,[P(x0,z,p0),P(x1,z,p0),P(x1,z,p1),P(x0,z,p1)],c,True)
    baie_h=lambda x,r,zi,z0=0.:baie(x,r,zi,None,z0,19)
    # sols et plafonds
    sol(-A,A,P3,0.,0.);sol(-1.35,1.95,P4-.4,P3,0.);sol(-A,A,P4,P3,ZN);sol(-A,A,P2,-.35,ZG)
    # mur du hall côté passage, mur de fond de la cage (deux ordonnances superposées)
    f=F(A,P0,-A,P0);f.mur(0,2*A,0,ZP,[baie_h(A-x,r,z) for x,r,z in((-6.4,1.10,4.),(0,1.5,3.65),(6.4,1.10,4.))],ep=.02)
    M.aplat(MUR,[P(-A,ZP,P0),P(A,ZP,P0),P(A,ZP,P2),P(-A,ZP,P2)],(.80,.77,.70),True)
    OUV=[baie_h(XB-3.1,.46,2.95,1.28),baie_h(XB,1.40,3.60),baie_h(XB+3.1,.46,2.95,1.28)]
    w=F(XB,P2,-XB,P2);w.mur(0,2*XB,0,ZP,OUV,ep=.55);d=F(-XB,P1,XB,P1);d.mur(0,2*XB,0,ZP,OUV,ep=.02)
    for x in(-XB,XB):mu2([P(x,0,P1),P(x,0,P2),P(x,ZP,P2),P(x,ZP,P1)])
    N.b(m-A,m+A,ZP+.02,ZG-.02,P2+.02,-.36);W=F(A,P2,-A,P2);entab(W,0,A+XB,.03,ZP);W.b(0,2*A-2.88,ZG-.03,ZG+.02,0,.10)
    for x in(XB-1.95,XB+1.95):pil(w,x,.24,.13,ZP)
    for x in(XB-4.45,XB+4.45):pil(w,x,.22,.11,ZP)
    for c in(w,d): # archivoltes, impostes et chambranles des jours
        for l,e,o in((.10,.05,0),(.07,.10,.10)):
            ruban(S,c.P,[(XB+(1.4+l/2+o)*np.cos(t),3.6+(1.4+l/2+o)*np.sin(t)) for t in np.linspace(np.pi,0,25)],-.02,e,l)
            for s in(-3.1,3.1):k=.46+l/2+o;ruban(S,c.P,[(XB+s-k,1.28),(XB+s-k,2.95)]+[(XB+s+k*np.cos(t),2.95+k*np.sin(t)) for t in np.linspace(np.pi,0,17)]+[(XB+s+k,1.28)],-.02,e*.8,l)
        for s in(-1,1):c.b(XB+s*1.55-.17,XB+s*1.55+.17,3.45,3.60,-.27,.12);c.b(XB+s*1.55-.15,XB+s*1.55+.15,0,.42,0,.09)
        c.b(XB-.10,XB+.10,4.98,5.34,0,.18)
        for s in(-3.1,3.1):c.b(XB+s-.62,XB+s+.62,1.16,1.28,0,.09);c.b(XB+s-.09,XB+s+.09,3.40,3.68,0,.13)
        for a,b in((0,XB-1.72),(XB+1.72,2*XB)):c.b(a,b,0,.38,0,.05);c.b(a,b,.38,.43,0,.03)
    # murs latéraux, percés de leurs portes
    PT=[(-1.72,.52,ZE,ZE+2.25),(-1.72,.56,ZG,ZG+2.45),(-14.05,.60,ZN,ZN+2.65)] # palier bas, galerie, palier nord
    for g_ in(-1,1):
        w=F(A,P4,A,-.35) if g_>0 else F(-A,-.35,-A,P4);X=(lambda p:p-P4) if g_>0 else (lambda p:-.35-p)
        w.mur(0,w.L,0,ZC,[re(X(p),l,a,b) for p,l,a,b in PT],ep=.45)
        for k,(p,l,a,b) in enumerate(PT):
            for r,e,o in((.085,.045,0),(.085,.08,.08)):
                q=l+r/2+o;ruban(S,w.P,[(X(p)-q,a),(X(p)-q,b+r/2+o),(X(p)+q,b+r/2+o),(X(p)+q,a)],-.02,e,r)
            if k<2:
                w.b(X(p)-l-.2,X(p)+l+.2,b+.19,b+.40,0,.05)
                for s,z,t,e in((.26,b+.40,.06,.10),(.33,b+.46,.10,.20),(.38,b+.56,.05,.26)):w.b(X(p)-l-s,X(p)+l+s,z,z+t,0,e)
            if k==0:w.fronton(X(p),l+.38,b+.60,.42,0,.22,.07)
            x=X(p)
            if k==2 and g_>0:M.aplat(OBJ,[w.P(x-l,a,-.44),w.P(x+l,a,-.44),w.P(x+l,b,-.44),w.P(x-l,b,-.44)],CIEL,True)
            elif k==2:M.r(w,x-l,x+l,a,b,-.30,True,OBJ,(.06,.27,.31),True);M.r(w,x-.04,x+.04,a+.1,b-.1,-.29,True,OBJ,(.10,.36,.40))
            else:M.vantail(w,x-l,x+l,a,b,-.30,((a+.16,a+.85),(a+1.,b-.14)),mo=.11);M.bouton(w,x-l+.12,a+1.02,-.30)
        # moulure rampante et main courante de la volée
        c=[(P2,ZE),(P3,ZN)] if g_>0 else [(P3,ZN),(P2,ZG)];ruban(S,w.P,[(X(p),z+1.24) for p,z in c],-.02,.07,.13);ruban(S,w.P,[(X(p),z+.10) for p,z in c],-.02,.045,.34);M.fil(w,[(X(p),z+.93) for p,z in c],.085,.042,.042,(.56,.57,.58))
        for t in np.linspace(.06,.94,6):p=c[0][0]+(c[1][0]-c[0][0])*t;z=c[0][1]+(c[1][1]-c[0][1])*t+.90;M.bloc(w,X(p)-.012,X(p)+.012,z-.05,z,0,.085,OBJ,(.5,.5,.5))
        # grand tableau sombre
        a,b,z0,z1=((-8.95,-6.55,7.15,9.95) if g_>0 else (-8.55,-6.55,9.05,11.4));a,b=sorted((X(a),X(b)));M.panneau(w,a,b,z0,z1,.05,1,((0,-.05),(0,.03),(.05,.05),(.10,.015),(.13,.02)),(.30,.21,.11));M.r(w,a+.13,b-.13,z0+.13,z1-.13,.075,True,OBJ,(.075,.062,.052));rg=np.random.default_rng(5+g_)
        for k in range(15):x=rg.uniform(a+.45,b-.45);z=rg.uniform(z0+.4,z1-.7);r=rg.uniform(.10,.30);v=np.array([.20,.135,.085])*rg.uniform(.5,1.4);t=np.linspace(0,2*np.pi,9)[:-1];S0.add(OBJ,[w.P(x+r*np.cos(q)*.7,z+r*1.2*np.sin(q),.078+.0008*k) for q in t],[[0,i,i+1] for i in range(1,7)],None,[tuple(v)]*8)
        w.b(0,w.L,ZC-.42,ZC-.34,0,.06);w.b(0,w.L,ZC-.34,ZC-.18,0,.14);w.b(0,w.L,ZC-.18,ZC,0,.24)
        for p in(-5.1,-9.5): # consoles à volutes sous les poutres
            for k in range(7):t=k/6;w.b(X(p)-.2,X(p)+.2,ZC-1.75+k*.18,ZC-1.57+k*.18,0,.12+.62*t**1.6)
            w.b(X(p)-.25,X(p)+.25,ZC-.52,ZC-.42,0,.80)
    # mur de la galerie et sa grande porte cintrée
    w=F(A,-.35,-A,-.35);x=A-.45;w.mur(0,2*A,ZG,ZC,[baie(x,.98,ZG+3.0,None,ZG,21)],ep=.35)
    for r,e,o in((.10,.05,0),(.09,.09,.10),(.07,.13,.19)):k=.98+r/2+o;ruban(S,w.P,[(x-k,ZG),(x-k,ZG+3.0)]+[(x+k*np.cos(t),ZG+3.+k*np.sin(t)) for t in np.linspace(np.pi,0,25)]+[(x+k,ZG)],-.02,e,r)
    w.b(x-.11,x+.11,ZG+3.95,ZG+4.42,0,.20);V=[w.P(*q,-.22) for q in baie(x,.98,ZG+3.0,None,ZG,21)];S0.add(BOIS,V,[[0,i,i+1] for i in range(1,len(V)-1)],None,[ACA]*len(V))
    for a,b in((x-.94,x-.03),(x+.03,x+.94)):
        for z0,z1 in((.12,1.05),(1.18,2.15),(2.28,2.95)):M.panneau(w,a,b,ZG+z0,ZG+z1,-.21,1,((0,0),(.03,.02),(.06,.0),(.10,.012)),ACA)
    M.fil(w,[(x,ZG),(x,ZG+3.95)],-.20,.05,.04,ACA);w.b(0,2*A,ZC-.34,ZC-.18,0,.14);w.b(0,2*A,ZC-.18,ZC,0,.24)
    # mur nord : trois portes, deux hautes fenêtres, une petite, table lisse
    w=F(-A,P4,A,P4);D=(-5.7,.30,6.35);FE=((-5.7,.78,9.0,12.15),(.30,.72,10.65,12.15),(6.35,.78,9.0,12.15));w.mur(0,2*A,ZN,ZC,[re(A+x,.78,ZN,ZN+2.95) for x in D]+[re(A+x,l,a,b) for x,l,a,b in FE],ep=.50)
    for x in D:
        x+=A;w.b(x-.95,x+.95,ZN+2.95,ZN+3.03,0,.05)
        for a,b in((x-.78,x-.005),(x+.005,x+.78)):M.vantail(w,a,b,ZN,ZN+2.95,-.20,((ZN+.14,ZN+.80),(ZN+.92,ZN+1.86),(ZN+1.98,ZN+2.82)),c=ACA,cp=ACA,mo=.10)
        M.bouton(w,x+.09,ZN+1.05,-.20,1)
    for x,l,a,b in FE:
        x+=A;M.aplat(OBJ,[w.P(x-l,a,-.48),w.P(x+l,a,-.48),w.P(x+l,b,-.48),w.P(x-l,b,-.48)],CIEL,True);k=(.60,.62,.60);n=max(2,int((b-a)/.42))
        for c in(-l+.04,0,l-.04):M.fil(w,[(x+c,a),(x+c,b)],-.45,.08,.06,k)
        for z in(a+.04,a+(b-a)*(.70 if l>.75 else .5),b-.04):M.fil(w,[(x-l,z),(x+l,z)],-.45,.09,.06,k)
        for c in(-l/2,l/2):M.fil(w,[(x+c,a),(x+c,b)],-.46,.022,.03,k)
        for z in np.linspace(a,b,n+1)[1:-1]:M.fil(w,[(x-l,z),(x+l,z)],-.46,.022,.03,k)
        w.b(x-l-.12,x+l+.12,a-.12,a,0,.08)
    w.b(A-.45,A+1.05,8.75,9.75,0,.05);M.r(w,A-.38,A+.98,8.82,9.68,.055,True,OBJ,(.60,.575,.53));w.b(0,2*A,ZC-.34,ZC-.18,0,.14);w.b(0,2*A,ZC-.18,ZC,0,.24)
    # rez-de-chaussée du fond : baie de la cour entre deux niches à statues, consoles sous le palier
    w=F(-XB,P3,XB,P3);w.mur(0,2*XB,0,ZN-.30,[re(XB+.30,1.35,0,3.15)]+[baie(XB+x,.50,2.55,None,.95,15) for x in(-2.9,2.95)],ep=.45);w.b(0,2*XB,ZN-.32,ZN-.03,-.5,.10);w.b(0,2*XB,ZN-.03,ZN+.01,-.3,.16)
    for r,e,o in((.12,.05,0),(.10,.10,.12)):k=1.35+r/2+o;ruban(S,w.P,[(XB+.3-k,0),(XB+.3-k,3.15+r/2+o),(XB+.3+k,3.15+r/2+o),(XB+.3+k,0)],-.02,e,r)
    for x in(-4.4,-1.75,-.35,.95,2.3,4.4):
        for k in range(6):w.b(XB+x-.13,XB+x+.13,3.50+k*.135,3.64+k*.135,0,.08+.30*(k/5)**1.5)
    for x in(-4.4,-1.75,2.3,4.4):w.b(XB+x-.17,XB+x+.17,0,.42,0,.10);w.b(XB+x-.14,XB+x+.14,.42,3.50,0,.06)
    for i,x in enumerate((-2.9,2.95)):
        x+=XB;T=np.linspace(0,np.pi,9)
        for r,e,o in((.09,.04,0),(.05,.08,.09)):k=.50+r/2+o;ruban(S,w.P,[(x-k,.95),(x-k,2.55)]+[(x+k*np.cos(t),2.55+k*np.sin(t)) for t in np.linspace(np.pi,0,19)]+[(x+k,.95)],-.02,e,r)
        for a,b in zip(T[:-1],T[1:]):
            q=lambda v,u:w.P(x+.5*np.cos(v)*np.cos(u),2.55+.5*np.sin(u),-.44*np.sin(v)*np.cos(u)-.01);A_,B_=[(x+.5*np.cos(v),-.44*np.sin(v)-.01) for v in(a,b)];mu2([w.P(A_[0],.95,A_[1]),w.P(A_[0],2.55,A_[1]),w.P(B_[0],2.55,B_[1]),w.P(B_[0],.95,B_[1])][::-1])
            for u0,u1 in zip(np.linspace(0,np.pi/2,5)[:-1],np.linspace(0,np.pi/2,5)[1:]):mu2([q(a,u0),q(b,u0),q(b,u1),q(a,u1)])
        mu([w.P(x-.5,.95,-.45),w.P(x+.5,.95,-.45),w.P(x+.5,.95,0),w.P(x-.5,.95,0)]);w.b(x-.62,x+.62,.80,.95,0,.24);w.b(x-.50,x+.50,.16,.80,0,.17);w.b(x-.60,x+.60,0,.16,0,.24)
        M.r(w,x-.36,x+.36,.38,.62,.176,True,OBJ,(.62,.59,.54));figure(S0,w,x,.95,-.10,i)
    a,b=-1.05,1.65 # passage vers la cour : baies vitrées
    for x in(a,b):mu2([P(x,0,P3-.44),P(x,0,P4-.4),P(x,ZN-.3,P4-.4),P(x,ZN-.3,P3-.44)])
    M.aplat(MUR,[P(a,3.4,P3-.4),P(b,3.4,P3-.4),P(b,3.4,P4-.4),P(a,3.4,P4-.4)],(.82,.80,.75),True);w=F(a,P4-.4,b,P4-.4);M.r(w,0,2.7,0,3.4,-.02,True,OBJ,CIEL)
    for x in(.03,.68,1.35,2.02,2.67):M.fil(w,[(x,0),(x,3.4)],.02,.07,.05,(.30,.31,.31))
    for z in(.06,.9,2.35,3.36):M.fil(w,[(0,z),(2.7,z)],.02,.07,.05,(.30,.31,.31))
    # limons : murs sous les volées, moulure rampante
    for x,z0,z1 in((XB,ZE,ZN),(-XB,ZG,ZN)):mu2([P(x,0,P2),P(x,0,P3),P(x,z1,P3),P(x,z0,P2)]);w=F(x,P2,x,P3) if x<0 else F(x,P3,x,P2);X=(lambda p:P2-p) if x<0 else (lambda p:p-P3);ruban(S,w.P,[(X(P2),z0-.14),(X(P3),z1-.14)][::1 if x<0 else -1],-.02,.09,.12);ruban(S,w.P,[(X(P2),z0-.42),(X(P3),z1-.42)][::1 if x<0 else -1],-.02,.05,.06);w.b(0,w.L,0,.34,0,.04)
    mu2([P(-A,0,P2+.01),P(-XB,0,P2+.01),P(-XB,ZP,P2+.01),P(-A,ZP,P2+.01)]);mu2([P(-A,0,P2),P(-XB,0,P2),P(-XB,ZP,P2),P(-A,ZP,P2)])
    w=F(-XB,P2,-XB,P3);rg=np.random.default_rng(8);M.bloc(w,2.3,7.1,1.22,2.12,.01,.05,OBJ,(.56,.38,.24)) # panneau d'affichage du mur ouest
    for k in range(26):x=rg.uniform(2.4,6.75);z=rg.uniform(1.27,1.80);l,q=rg.choice([.15,.21,.30]),rg.choice([.15,.21,.29]);M.r(w,x,x+l,z,z+q,.053+.0006*k,True,OBJ,[(.90,.89,.85),(.88,.86,.80),(.82,.72,.42),(.72,.30,.26),(.55,.66,.72)][int(rg.choice(5,p=[.4,.3,.1,.1,.1]))])
    for x in(1.55,3.9):w.b(x-.42,x+.42,2.55,3.15,0,.03);M.r(w,x-.39,x+.39,2.58,3.12,.033,True,OBJ,(.66,.57,.46));h['grave'](w,x,3.02,(.2,.3,.27,.31,.22),.036,.018,.085,(.44,.36,.28))
    # emmarchements d'ardoise : perrons latéraux du passage, volées
    for g_ in(-1,1):
        x0,x1=sorted((g_*(XB-.15),g_*A));M.bloc(N,m+x0,m+x1,0,ZE,P2,P0,SOL,SL)
        for k in range(5):x0,x1=sorted((g_*(XB-.15-(5-k)*.31),g_*(XB-.1)));M.bloc(N,m+x0,m+x1,.16*k,.16*(k+1),P1+.01,P0-.01,SOL,SL)
    def volee(x0,x1,n,z0,z1,p0,p1):
        k_=(z1-z0)/n;t=(p1-p0)/n
        for k in range(n):a,b=sorted((p0+k*t,p1));M.bloc(N,m+x0,m+x1,z0+k_*k-.02,z0+k_*(k+1),a,b,SOL,SL);q=p0+k*t;s=1 if p1<p0 else -1;a,b=sorted((q,q+s*.03));M.bloc(N,m+x0,m+x1,z0+k_*(k+1)-.045,z0+k_*(k+1)+.002,a,b,SOL,SL)
    volee(XB+.02,A,23,ZE,ZN,P2-.05,P3);volee(-A,-XB-.02,20,ZN,ZG,P3,P2)
    # balustrades : volées, palier, galerie
    rampe(N,m+XB,ZE+.16,ZN+.06,P2-.1,P3,34);rampe(N,m-XB,ZN+.12,ZG+.02,P3,P2-.1,34);R=Fa(S,N.q(m,0),N.q(m,-1),g,None)
    for p,z,xs in((P3+.02,ZN+.01,(-XB,-1.55,1.65,XB)),(P2-.02,ZG+.02,(-XB,-1.95,1.95,XB,A-.05))):
        for a,b in zip(xs[:-1],xs[1:]):rampe(R,-p,z,z,a,b,max(3,int((b-a)/.29)))
        for x in xs:de(N,m+x,p,z,1.0,.16)
    de(N,m+XB,P2-.02,ZE,1.12,.17)
    # plafond peint, poutres, spots et lanterne
    M.aplat(MUR,[P(-A,ZC,P4),P(-A,ZC,-.35),P(A,ZC,-.35),P(A,ZC,P4)],PL,True)
    for x in np.arange(-A+.3,A,.30):M.aplat(OBJ,[P(x-.006,ZC-.004,P4),P(x-.006,ZC-.004,-.35),P(x+.006,ZC-.004,-.35),P(x+.006,ZC-.004,P4)],(.42,.41,.38),True)
    for p in(-5.1,-9.5):M.bloc(N,m-A,m+A,ZC-.42,ZC-.01,p-.21,p+.21,MUR,PL)
    ro=lambda x,p,z,r,s:S0.add(OBJ,[P(x+r*np.cos(t),z,p+r*np.sin(t)) for t in np.linspace(0,2*np.pi,11)[:-1]],[[0,i,i+1] if s>0 else [0,i+1,i] for i in range(1,9)]+[[0,i+1,i] if s>0 else [0,i,i+1] for i in range(1,9)],None,[LAMPE]*10)
    for x in(-4.8,0,4.8):
        for p in(-2.7,-7.3,-12.2):ro(x,p,ZC-.012,.09,1)
    for x in(-3.6,3.6):
        for p in(-4.6,-7.2,-9.8):ro(x,p,.012,.07,1)
    c=N.q(m+.35,-7.3);z0=9.45;tour(S0,OBJ,c,[(.012,g+z0+1.25),(.012,g+ZC)],5,0,FER);tour(S0,OBJ,c,[(.0,g+z0-.18),(.05,g+z0-.12),(.02,g+z0-.04),(.10,g+z0)],8,0,FER);tour(S0,OBJ,c,[(.04,g+z0+.30),(.055,g+z0+.42),(.03,g+z0+.62)],8,0,LAMPE);Y=np.linspace(0,2*np.pi,7);L=lambda t,r,z:np.array([*(c+r*np.array([np.cos(t),np.sin(t)])),g+z0+z])
    def tige(a,b,e=.011):
        a,b=np.asarray(a),np.asarray(b);d=b-a;d/=np.linalg.norm(d);u=np.cross(d,[.3,.5,.81]);u/=np.linalg.norm(u);v=np.cross(d,u);V=[q+e*(u*np.cos(t)+v*np.sin(t)) for q in(a,b) for t in(0,2.1,4.2)];S0.add(OBJ,V,[[0,1,4],[0,4,3],[1,2,5],[1,5,4],[2,0,3],[2,3,5]],None,[FER]*6)
    for a,b in zip(Y[:-1],Y[1:]):
        for r,z in((.15,.0),(.27,.14),(.27,.82),(.17,1.02)):tige(L(a,r,z),L(b,r,z))
        for q in((.15,.0,.27,.14),(.27,.14,.27,.82),(.27,.82,.17,1.02),(.17,1.02,.01,1.27)):tige(L(a,q[0],q[1]),L(a,q[2],q[3]))
        o=(a+b)/2;tige(L(o,.24,.14),L(o,.24,.82),.007);tige(L(a,.27,.82),L(a,.35,.90),.008);tige(L(a,.35,.90),L(a,.31,.98),.008)
def figure(S0,w,x,z,e,i,C=(.735,.705,.635)):
    """silhouette drapée sur socle, évocation sans portrait : 0 la robe longue et le rouleau, 1 la tunique et la pierre portée"""
    n=26;H=[(0,.27,.20),(.05,.27,.20),(.45,.23,.17),(.80,.215,.16),(1.05,.20,.145),(1.25,.235,.15),(1.36,.22,.14),(1.42,.10,.09),(1.47,.065,.07),(1.53,.085,.095),(1.62,.095,.11),(1.70,.075,.09),(1.745,.012,.012)];h_=[a for a,_,_ in H];hh=np.unique(np.r_[h_,np.linspace(0,1.36,24),np.linspace(1.36,1.745,18)]);H=[(a,np.interp(a,h_,[q[1] for q in H]),np.interp(a,h_,[q[2] for q in H])) for a in hh];n=44;t=np.linspace(0,2*np.pi,n+1)[:-1];V=[]
    for h,a,b in H:k=.13*max(0,1-h/1.3);r=1+k*np.sin(7*t+h*2.4+i)+k*.5*np.sin(13*t+1.7*i);V+=[w.P(x+a*r_*np.cos(q)+.03*np.sin(h*2),z+h,e-.06+b*r_*np.sin(q)) for q,r_ in zip(t,r)]
    F=[T for k in range(len(H)-1) for j in range(n) for T in([k*n+j,k*n+(j+1)%n,(k+1)*n+(j+1)%n],[k*n+j,(k+1)*n+(j+1)%n,(k+1)*n+j])];S0.add('hall_mobilier_objet',V,F+[f[::-1] for f in F],None,[C]*len(V))
    def bras(a,b,r):
        a,b=np.asarray(a,float),np.asarray(b,float);d=b-a;d/=np.linalg.norm(d);u=np.cross(d,[.2,.9,.3]);u/=np.linalg.norm(u);v=np.cross(d,u);q=np.linspace(0,2*np.pi,8)[:-1];V=np.array([w.P(*(p+k*(u*np.cos(s)+v*np.sin(s)))[[0,2,1]]) for p,k in((a,r),(b,r*.7)) for s in q]);F=np.array([T for j in range(7) for T in([j,(j+1)%7,7+(j+1)%7],[j,7+(j+1)%7,7+j])]);S0.add('hall_mobilier_objet',V,F.tolist()+F[:,::-1].tolist(),None,[C]*len(V))
    q=lambda s,y,h:(x+s,e-.06+y,z+h)
    if i:bras(q(.21,0,1.30),q(.30,.12,1.06),.065);bras(q(.30,.12,1.06),q(.20,.16,1.36),.05);tour(S0,'hall_mobilier_objet',w.q(x+.21,e),[(.0,w.g+z+1.38),(.13,w.g+z+1.42),(.15,w.g+z+1.52),(.10,w.g+z+1.62),(.0,w.g+z+1.63)],8,.3,C);bras(q(-.21,0,1.30),q(-.25,.10,.98),.065);bras(q(-.25,.10,.98),q(-.06,.20,1.0),.05)
    else:
        for s in(-1,1):bras(q(s*.21,0,1.30),q(s*.26,.09,1.02),.075);bras(q(s*.26,.09,1.02),q(s*.05,.22,1.05),.055)
        bras(q(-.10,.24,.92),q(.10,.24,1.20),.03)
