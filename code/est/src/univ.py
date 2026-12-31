"""Campus Hannah-Arendt (ancien hôpital Sainte-Marthe) et Villa Créative.
Implantation et hauteurs : BD TOPO et LiDAR HD (travées calées sur les lucarnes, 3,00 m à l'ouest, 2,96 m à l'est). Ordonnance et hall : vues Panoramax consultées, non reproduites.
Le mur ouest et le plafond du hall ne figurent sur aucune vue : ils sont complétés sobrement, par symétrie."""
import numpy as np
from prim import *
from stpierre import ruban
from horloge import Fa
import hallu as HU,sud as SU
SKIP=set();U980,VILLA=980,1623
O_=(np.array([118.8,175.9]),np.array([174.9,192.3]));PV=(np.array([175.2,191.3]),np.array([198.1,198.0]));E_=(np.array([197.8,199.4]),np.array([285.1,217.7]));G0=19.32
def _sur(w,a,c,t=.9):
    u=(c-a)/np.hypot(*(c-a));n=np.array([u[1],-u[0]]);q=[(w[k]-a) for k in 'ac'];return w['N']@n>.95 and all(abs(p@n)<t and -1<p@u<np.hypot(*(c-a))+1 for p in q)
def remplace(w):
    if w['b'] in(VILLA,SU.BSUD):return True
    if w['b']!=U980:return False
    if any(_sur(w,*s) for s in(O_,PV,E_)):return True
    m=(w['a']+w['c'])/2;return w['L']<2.2 and min(np.hypot(*(m-p)) for p in(O_[1],PV[0],PV[1],E_[0]))<1.6
ARB=[]
def arbres(A):
    """les arbres du jardin de la Villa viennent du scan ; les tilleuls du campus restent à leur place"""
    ARB.clear();ARB.extend(map(tuple,A));return A
def surb(s,w,z0,z1,fl,n=7):return np.array([[s-w,z0],[s+w,z0]]+[[s+w*np.cos(t),z1+fl*np.sin(t)] for t in np.linspace(0,np.pi,n)])
def bandeau(f,s0,s1,z,h,d,e=0.):f.b(s0,s1,z,z+h,e,e+d)
BL=(.55,.60,.63)
def cadre_surb(f,s,w,z0,z1,fl,l=.17,d=.07,e=0.):
    ruban(f.S,f.P,[(s-w-l/2,z0),(s-w-l/2,z1)],e-.02,e+d,l);ruban(f.S,f.P,[(s+w+l/2,z1),(s+w+l/2,z0)],e-.02,e+d,l);t=np.linspace(np.pi,0,7);ruban(f.S,f.P,[(s+(w+l/2)*np.cos(a),z1+(fl+l/2)*np.sin(a)) for a in t],e-.02,e+d,l)
def fen(f,s,w,z0,z1,e=0.,col=BL,t='fen_c'):
    if f.v:f.v('vitre',f.q(s,e-.27),f.g+z0,f.an,(1,2*w,z1-z0));f.v(t,f.q(s,e-.25),f.g+z0,f.an,(1,2*w,z1-z0),col)
def plat(f,s0,s1,z0,z1,e,col,m='taille'):
    f.S.quad(m,[f.P(s0,z0,e),f.P(s1,z0,e),f.P(s1,z1,e),f.P(s0,z1,e)],None,np.repeat([col],4,0))
def tuyau(f,s,z0,z1):f.S.add('mobilier',*_cyl(f.q(s,.11),.055,f.g+z0,f.g+z1),None,np.repeat([(.10,.105,.11)],12,0))
def _cyl(c,r,z0,z1,n=6):
    P=reg(c,r,n);i=np.arange(n);j=(i+1)%n;return np.r_[np.c_[P,np.full(n,z0)],np.c_[P,np.full(n,z1)]],np.r_[np.c_[i,j,j+n],np.c_[i,j+n,i+n]]
def aile(S,a,c,s0,pas,vit,coin):
    """deux niveaux et lucarnes rondes de zinc ; frontons triangulaires et cintrés alternés"""
    f=Fa(S,a,c,G0,vit);X=[s0+pas*k for k in range(60) if s0+pas*k<f.L-1.];X=[x for x in X if x>1.];O=[]
    for x in X:O+=[surb(x,.56,1.72,4.16,.2),np.array([[x-.56,7.86],[x+.56,7.86],[x+.56,10.62],[x-.56,10.62]])]
    f.mur(0,f.L,-.8,13.5,O);bandeau(f,0,f.L,-.8,2.05,.07) if 0 else f.b(0,f.L,-.8,1.12,0,.07);f.b(0,f.L,1.12,1.22,0,.11);f.b(0,f.L,6.62,6.80,0,.12);f.b(0,f.L,11.32,11.45,0,.10);f.b(0,f.L,13.06,13.24,0,.18);f.b(0,f.L,13.24,13.40,0,.40);f.b(0,f.L,13.40,13.62,0,.55)
    for k,x in enumerate(X):
        fen(f,x,.56,1.72,4.36);cadre_surb(f,x,.56,1.72,4.16,.2);f.b(x-.82,x+.82,1.56,1.72,0,.13)
        for g in(-1,1):f.b(x+g*.93-.09,x+g*.93+.09,4.5,4.92,0,.17) # consoles
        (f.fronton if k%2 else f.cintre)(x,1.18,4.92,.72 if k%2 else .52,0,.30)
        fen(f,x,.56,7.86,10.62);f.cadre(x,7.86,10.62,.56,l=.17,d=.07);f.b(x-.86,x+.86,7.68,7.86,0,.15);f.b(x-.86,x+.86,10.86,11.0,0,.16)
        for g in(-1,1):f.b(x+g*.72-.1,x+g*.72+.1,6.80,7.68,0,.055) # montants qui relient l'allège au bandeau
        f.b(x-.36,x+.36,7.02,7.42,0,.04)
        lucarne(f,x)
        if k%3==2:tuyau(f,x+pas/2,.2,13.1)
        elif coin and k<11:f.b(x+pas/2-.40,x+pas/2+.40,1.9,3.9,0,.03) # tables gravées des donateurs
    return f
ZN=(.50,.53,.56)
def lucarne(f,x):
    """œil-de-bœuf : face de pierre moulurée, capot de zinc"""
    f.b(x-.62,x+.62,13.62,13.86,-.45,.16);t=np.linspace(0,2*np.pi,13);z=14.42;r=.33;R=.58
    ruban(f.S,f.P,[(x+(r+.11)*np.cos(a),z+(r+.11)*np.sin(a)) for a in t],-.18,.10,.22);V=[f.P(x+r*np.cos(a),z+r*np.sin(a),-.10) for a in t[:-1]];f.S.tri('sombre',V,[[0,i,i+1] for i in range(1,11)])
    for g in(-1,1):f.b(x+g*.62-.10,x+g*.62+.10,13.86,14.3,-.35,.08)
    h=np.linspace(np.pi,0,9);C=np.repeat([ZN],4,0)
    for a,b in zip(h[:-1],h[1:]):
        p=lambda q,e,k=0:f.P(x+(R+.12)*np.cos(q),14.42+(R+.10)*np.sin(q),e);f.S.add('mobilier',[p(a,.22),p(b,.22),p(b,-1.5),p(a,-1.5)],[[0,1,2],[0,2,3],[0,2,1],[0,3,2]],None,C)
    for g in(-1,1):f.S.add('mobilier',[f.P(x+g*.70,13.6,.05),f.P(x+g*.70,14.42,.05),f.P(x+g*.70,14.42,-1.5),f.P(x+g*.70,13.6,-1.5)],[[0,1,2],[0,2,3],[0,2,1],[0,3,2]],None,C)
PO=12.1;PW=1.78;PZ=4.62 # axe, demi-largeur et naissance de la porte
def pavillon(S,vit):
    f=Fa(S,*PV,G0,vit);L=f.L;F1=[2.35,5.25,L-5.05,L-2.15];O=[]
    for x in F1:O+=[surb(x,.68,1.45,4.55,.24),np.array([[x-.62,8.2],[x+.62,8.2],[x+.62,11.3],[x-.62,11.3]])]
    P=np.array([[PO-PW,.02],[PO+PW,.02]]+[[PO+PW*np.cos(t),PZ+PW*np.sin(t)] for t in np.linspace(0,np.pi,15)]);f.mur(0,L,-.8,14.3,O+[np.array([[PO-.95,8.0],[PO+.95,8.0],[PO+.95,11.7],[PO-.95,11.7]])]+[P],ep=.35)
    n=np.linspace(0,np.pi,15) # ébrasement profond de la porte
    for a,b in zip(P[1:-1],P[2:]):S.quad('pierre',[f.P(*a,-.3),f.P(*b,-.3),f.P(*b,-1.0),f.P(*a,-1.0)][::-1])
    S.quad('pierre',[f.P(PO-PW,.02,-1.),f.P(PO-PW,.02,-.3),f.P(PO-PW,PZ,-.3),f.P(PO-PW,PZ,-1.)][::-1])
    cadre_surb(f,PO,PW,0,PZ,PW,.30,.16)
    f.b(PO-.26,PO+.26,PZ+PW-.05,PZ+PW+.55,0,.34)
    f.b(0,PO-PW-.32,-.8,1.05,0,.10);f.b(PO+PW+.32,L,-.8,1.05,0,.10)
    for x in(0.02,L-.77): # chaînes d'angle à refends
        for k in range(12):f.b(x,x+.75,1.1+k*.47,1.1+k*.47+.42,0,.07);k<11 and f.b(x,x+.75,7.9+k*.47,7.9+k*.47+.42,0,.07)
    f.corniche(0,L,6.25,0,.46,.80,.62);f.corniche(0,L,13.3,0,.5,.8,.7);f.b(0,L,12.75,12.88,0,.1)
    for x in F1:
        fen(f,x,.68,1.45,4.8);cadre_surb(f,x,.68,1.45,4.55,.24,.2,.09);f.b(x-.98,x+.98,1.27,1.45,0,.15);f.b(x-.16,x+.16,4.72,5.25,0,.24)
        for g in(-1,1): # guirlandes de la clef
            for k in range(4):f.b(x+g*(.20+k*.13)-.07,x+g*(.20+k*.13)+.07,4.98-.05*k+.03*(k==3),5.16-.05*k,0,.15-.02*k)
        fen(f,x,.62,8.2,11.3);f.cadre(x,8.2,11.3,.62,l=.2,d=.09);f.b(x-.95,x+.95,8.0,8.2,0,.16);f.b(x-.95,x+.95,11.55,11.7,0,.2)
    fen(f,PO,.95,8.,11.7);f.cadre(PO,8.,11.7,.95,l=.24,d=.12)
    CX=[PO-3.95,PO-2.62,PO+2.62,PO+3.95]
    for x in CX:
        f.b(x-.52,x+.52,-.8,1.05,0,1.16);f.colonne(x,.66,.36,1.05,6.25);f.pilastre(x,.34,1.05,6.25,0,.16);f.b(x-.48,x+.48,7.0,7.75,0,1.08);f.colonne(x,.62,.31,7.75,13.3);f.pilastre(x,.30,7.75,13.3,0,.14)
    for x0,x1 in((CX[0]-.6,CX[1]+.6),(CX[2]-.6,CX[3]+.6)):f.b(x0,x1,6.25,6.52,0,1.12);f.b(x0-.08,x1+.08,6.52,6.72,0,1.24);f.b(x0-.16,x1+.16,6.72,6.92,0,1.42);f.b(x0,x1,13.3,13.62,0,1.06);f.b(x0-.1,x1+.1,13.62,14.0,0,1.3)
    f.b(CX[1]+.5,CX[2]-.5,6.52,6.70,0,.95);f.b(CX[1]+.5,CX[2]-.5,6.70,6.92,0,1.30)
    from teinturiers import grille
    a,b=f.q(CX[1]+.35,1.18),f.q(CX[2]-.35,1.18);z=G0+6.92;grille(S,a,b,z,z,1.0,.12)
    w=CX[3]+.7-PO;f.b(PO-w,PO+w,14.0,14.22,0,1.35);f.fronton(PO,w,14.22,2.35,0,1.2,.16);V=[f.P(PO-w,14.2,-3.),f.P(PO,16.55,-3.),f.P(PO,16.55,1.2),f.P(PO-w,14.2,1.2),f.P(PO+w,14.2,-3.),f.P(PO+w,14.2,1.2)];S.add('tuile',V,[[0,3,2],[0,2,1],[1,2,5],[1,5,4],[0,1,4]])
    return f
PLA=-1;INTER=[] # emprises intérieures, chargées seulement à l'approche de la porte
def parvis(S,f,z,INST):
    """marbre rosé devant la porte, stabilisé, bancs, mâts, balustrade du jardin bas"""
    r=np.random.default_rng(21);w=.62;put=lambda t,q,an,c=16777215.:INST.setdefault(t,[]).append((float(q[0]),float(q[1]),z(*q),float(an),1.,1.,1.,c,1));CO=[(.80,.72,.65),(.77,.72,.67),(.73,.71,.68),(.82,.71,.64),(.79,.75,.69)]
    e=.12
    while e<12.4:
        s=PO-10.2-r.uniform(0,.5)
        while s<PO+10.2:
            l=r.uniform(.9,1.5);a,b=max(s,PO-10.2),min(s+l,PO+10.2)-.008;s+=l
            if b-a<.1 or(e<1.3 and any(abs((a+b)/2-(PO+g*3.3))<1.9 for g in(-1,1))):continue
            Q=[f.q(a,e+w-.008),f.q(b,e+w-.008),f.q(b,e),f.q(a,e)];S.add('taille',[[*q,z(*q)+.018] for q in Q],[[0,1,2],[0,2,3]],[[a/2,e/2],[b/2,e/2],[b/2,(e+w)/2],[a/2,(e+w)/2]],np.repeat([np.array(CO[r.integers(5)])*r.uniform(.93,1.05)],4,0))
        e+=w
    for s in np.r_[np.arange(-52,-2,12.5),np.arange(27,104,12.5)]:
        q=f.q(s,6.6);S.add('mobilier',*_cyl(q,.055,z(*q)-.1,z(*q)+4.6,8),None,np.repeat([(.20,.21,.22)],16,0));S.add('mobilier',*_cyl(q,.075,z(*q)+4.6,z(*q)+5.1,8),None,np.repeat([(.95,.93,.78)],16,0))
    for s in np.r_[np.arange(-44,-3,6.),np.arange(25,100,6.)]:
        q=np.asarray(f.q(s,12.2))
        if all(np.hypot(q[0]-a[0],q[1]-a[1])>1.3 for a in ARB):
            for g in(-.62,.62):boite(S,'taille',q+f.u*g,f.u,.05,.17,z(*q)-.1,z(*q)+.40)
            c=(.13,.08,.05);P=rect(q,f.u,.95,.21);zz=z(*q);V=np.r_[np.c_[P,np.full(4,zz+.40)],np.c_[P,np.full(4,zz+.46)]];S.add('mobilier',V,[[0,1,5],[0,5,4],[1,2,6],[1,6,5],[2,3,7],[2,7,6],[3,0,4],[3,4,7],[4,5,6],[4,6,7]],None,np.repeat([c],8,0))
    for a,b in((-46.,PO-7.5),(PO+7.5,98.)):
        n=int((b-a)/3.3)
        for k in range(n):
            s0,s1=a+(b-a)*k/n,a+(b-a)*(k+1)/n;p,q=f.q(s0,14.7),f.q(s1,14.7);zz=max(z(*p),z(*q));B_=Fa(S,p,q,zz,None);B_.balustrade(.16,B_.L-.16,-.05,0,.92);B_.b(-.17,.17,-.5,.98,-.17,.17)
    c0,c1=np.array([122.4,177.6]),np.array([126.6,162.8]);u=(c1-c0)/np.hypot(*(c1-c0));L=np.hypot(*(c1-c0)) # grille d'entrée rue Pasteur
    from teinturiers import grille
    for t in(.5,5.2,10.1,L-.4):
        p=c0+u*t;boite(S,'taille',p,u,.38,.38,z(*p)-.4,z(*p)+3.3);boite(S,'taille',p,u,.48,.48,z(*p)+3.3,z(*p)+3.55)
    for a,b in((.9,4.8),(10.5,L-.8)):p,q=c0+u*a,c0+u*b;grille(S,p,q,z(*p),z(*q),2.7,.13)
    p=f.q(PO+9.4,11.2);boite(S,'taille',p,f.u,.42,.07,z(*p)-.1,z(*p)+2.15) # totem d'orientation, sans texte
def villa(S,vit,z):
    """Villa Créative : façades relevées sur le scan 3D de Cartosphere (écart médian de 10 cm avec le LiDAR HD)"""
    V=[np.array(p,float) for p in((66.5,189.5),(55.8,187.3),(52.3,203.2),(15.3,195.1),(18.9,178.9),(8.6,176.6),(1.3,209.9),(11.6,212.2),(13.,205.5),(27.9,208.8),(27.,212.),(28.8,214.3),(32.8,215.1),(35.4,213.5),(35.9,210.9),(50.3,213.8),(48.9,220.4),(51.6,220.9),(47.9,239.3))];g=18.75;VE=(.33,.42,.36);BC=(.72,.74,.72)
    def fac(a,c,gf=(),et=(),sb=(),door=(),h=12.55,gr=0.):
        f=Fa(S,a,c,g,vit);L=f.L;O=[]
        for x,w in gf:O.append(surb(x,w,3.05,5.45,.14))
        for x,w in et:O.append(np.array([[x-w,7.75],[x+w,7.75],[x+w,10.55],[x-w,10.55]]))
        for x in sb:O.append(np.array([[x-.33,.45],[x+.33,.45],[x+.33,1.1],[x-.33,1.1]]))
        for x,w,z0,z1 in door:O.append(np.array([[x-w,z0],[x+w,z0],[x+w,z1],[x-w,z1]]))
        f.mur(0,L,-.8,h,O);[f.b(a_,b_,1.55,1.72,0,.10) for a_,b_ in zip([0]+[x+w+.1 for x,w,z0,z1 in door if z0<2.],[x-w-.1 for x,w,z0,z1 in door if z0<2.]+[L])];f.b(0,L,6.45,6.68,0,.14);f.b(0,L,11.5,11.62,0,.08);f.b(0,L,12.2,12.36,0,.22);f.b(0,L,12.36,12.62,0,.42)
        for x,w in gf:fen(f,x,w,3.05,5.59,0,VE);cadre_surb(f,x,w,3.05,5.45,.14,.16,.06);f.b(x-w-.2,x+w+.2,2.88,3.05,0,.13)
        for x,w in et:
            fen(f,x,w,7.75,10.55,0,BC);f.cadre(x,7.75,10.55,w,l=.16,d=.06);f.b(x-w-.22,x+w+.22,7.58,7.75,0,.14);f.b(x-.07,x+.07,7.75,10.55,-.24,-.02);f.b(x-w,x+w,9.52,9.66,-.24,-.02)
        for x in sb:plat(f,x-.33,x+.33,.45,1.1,-.25,(.05,.06,.05))
        for x,w,z0,z1 in door:S.add('mobilier',[f.P(x-w,z0,-.24),f.P(x+w,z0,-.24),f.P(x+w,z1,-.24),f.P(x-w,z1,-.24)],[[0,1,2],[0,2,3]],None,[(.045,.05,.055)]*4);f.cadre(x,z0,z1,w,l=.2,d=.08)
        return f
    q=lambda *X:[(x,.62) for x in X]
    # nord (arrière) : de l'est vers l'ouest dans le sens des façades
    n1=fac(V[15],V[14],q(1.7,5.3,8.9,12.6),q(1.7,5.3,8.9,12.6),(1.7,5.3,8.9,12.6));n2=fac(V[9],V[8],q(1.7,5.3,9.,12.6),q(1.7,5.3,9.,12.6),(1.7,5.3,9.,12.6));fac(V[14],V[13],h=12.55);p=fac(V[13],V[12],(),[(1.53,.55)],(),(),13.);a_=fac(V[12],V[11],(),[(2.05,.7)],(),[(2.05,.86,0.,3.7)],13.);fac(V[11],V[10],(),[(1.4,.45)],(),(),13.);fac(V[10],V[9]);a_.fronton(2.05,1.75,4.35,1.05,0,.38)
    for x in(.75,3.35):a_.pilastre(x,.17,0.,4.35,0,.10)
    a_.b(.6,3.5,4.1,4.35,0,.12)
    for k in range(18): # couverture du corps central
        pass
    fac(V[8],V[7],q(3.4),q(3.4),(3.4,));fac(V[7],V[6],q(3.,),q(3.,),(3.,));w1=fac(V[6],V[5],[(x,.5) for x in(3.7,5.5,10.5,12.3,19.9,21.7,26.,27.8,32.)],[(x,.5) for x in(3.7,5.5,11.,12.3,20.3,21.4,26.2,28.,32.)],(4.6,20.8,27.,32.),[(16.2,.85,2.1,5.6)])
    s=fac(V[5],V[4],[(4.,.72)],[(4.,.72)],(4.,));s.fronton(5.27,5.5,12.62,2.0,0,.4,.16)
    fac(V[4],V[3],[(2.2,.8),(6.4,.7),(8.2,.7),(12.3,.7),(14.2,.7)],[(2.2,.4),(7.3,.8),(13.4,.8)]);k=[2.4,6.,9.8,13.3,25.6,29.2,32.8,35.6];k2=[x for x in k if x<37];fac(V[3],V[2],q(*k2),q(*k2),(),[(18.9,1.,1.9,5.6)]);fac(V[2],V[1],[(2.4,.7),(4.2,.7),(8.6,.7),(10.4,.7),(14.4,.8)],[(3.3,.8),(9.5,.8),(14.4,.4)]);s=fac(V[1],V[0],[(5.4,.72)],[(5.4,.72)],(5.4,));s.fronton(5.46,5.6,12.62,2.0,0,.4,.16)
    # galerie couverte de la cour : ardoise au sol, poteaux de fonte, garde-corps, auvent
    c=[V[4],V[3],V[2],V[1]];G=[]
    from shapely.geometry import LineString,Polygon
    for a,b in zip(c[:-1],c[1:]):pass
    ln=LineString(c);d=3.6;of=ln.parallel_offset(d,'right',join_style=2);o=np.array(of.coords)
    if np.hypot(*(o[0]-c[0]))>np.hypot(*(o[-1]-c[0])):o=o[::-1]
    zg=g+1.72
    for i in range(3):
        a,b,a2,b2=c[i],c[i+1],o[i],o[i+1];Q=lambda h,h2:[[*a2,h2],[*b2,h2],[*b,h],[*a,h]];X=np.array(Q(zg,zg));X=X if np.cross(X[1]-X[0],X[2]-X[0])[2]>0 else X[::-1];S.quad('taille',X,None,np.repeat([(.40,.42,.46)],4,0));T=np.array(Q(zg+4.75,zg+3.85));T=T if np.cross(T[1]-T[0],T[2]-T[0])[2]>0 else T[::-1];S.add('tuile',T,[[0,1,2],[0,2,3]]);S.quad('taille',[[*p_[:2],p_[2]-.08] for p_ in T[::-1]],None,np.repeat([(.30,.20,.13)],4,0))
        f=Fa(S,b2,a2,g,vit);n_=np.array([f.N[0],f.N[1]]);m_=((a+b)/2-(a2+b2)/2)@n_;
        if m_>0:f=Fa(S,a2,b2,g,vit)
        f.b(0,f.L,-.8,1.72,-.25,0);ng=max(2,int(round(f.L/3.4)))
        from teinturiers import grille
        for k_ in range(ng+1):S.add('mobilier',*_cyl(f.q(.1+(f.L-.2)*k_/ng,-.12),.06,zg,zg+3.9,8),None,np.repeat([(.035,.04,.042)],16,0))
        mi=f.L/2;seg=[(.15,mi-1.9),(mi+1.9,f.L-.15)] if i==1 else [(.15,f.L-3.2)] if i==0 else [(3.2,f.L-.15)]
        for s0,s1 in seg:grille(S,f.q(s0,-.12),f.q(s1,-.12),zg,zg,.95,.14)
        if i==1:
            for k_ in range(9):f.b(mi-1.8,mi+1.8,-.5,1.72*(9-k_)/9,0,.32*(k_+1))
    # grille sur l'avenue
    a,b=np.array([15.8,141.6]),np.array([79.,149.6]);u=(b-a)/np.hypot(*(b-a));L=np.hypot(*(b-a));n=18
    for k in range(n):
        p,q_=a+u*L*k/n,a+u*L*(k+1)/n;zz=max(z(*p),z(*q_));B_=Fa(S,p,q_,zz,None);B_.b(0,B_.L,-.5,.62,-.17,.17);B_.b(-.02,B_.L+.02,.62,.72,-.21,.21);grille(S,p,q_,zz+.72,zz+.72,1.45,.13)
        if k%3==0:B_.b(-.22,.22,-.5,2.3,-.22,.22);B_.b(-.28,.28,2.3,2.45,-.28,.28)
    for p in((8.2,141.2),(14.2,141.5)):p=np.array(p);boite(S,'pierre',p,u,.34,.34,z(*p)-.4,z(*p)+3.1);boite(S,'pierre',p,u,.44,.44,z(*p)+3.1,z(*p)+3.35)
class Calque(Scene):
    """dessine la pierre en calcaire lisse, à la teinte demandée"""
    def __init__(s,S,col,mat='calcaire'):Scene.__init__(s);s.S=S;s.col=col;s.mat=mat
    def add(s,mat,V,F,UV=None,C=None):
        V=np.asarray(V,'f8').reshape(-1,3)
        if mat=='pierre' or s.mat!='calcaire' and mat=='taille':mat=s.mat;C=np.repeat([s.col],len(V),0)
        s.S.add(mat,V,F,UV,C)
def place(S0,z,texte,B,INST,vit,RO):
    global ZH
    S=Calque(S0,(.95,.875,.725));SH=Calque(S0,(.83,.795,.72),'hall_mur');SV=Calque(S0,(.90,.845,.74));INTER.clear();aile(S,*O_,2.31,3.0,vit,True);aile(S,*E_,1.04,2.96,vit,False);f=pavillon(S,vit);ZH=max(.16,max(z(*f.q(PO+x,-e)) for x in np.linspace(-9,9,19) for e in np.linspace(.6,28.,35))-G0+.03);print('sol du hall',round(ZH,2),'depuis le parvis',round(z(*f.q(PO,.5))-G0,2));HU.entree(SH,S0,f,PO,PW,PZ);HU.hall(SH,S0,f,G0,ZH,PO,PW,PZ,INTER);parvis(S,f,z,INST);SU.place(S0,z,INST,vit,Calque);villa(SV,vit,z)
    a,b=O_[1],PV[0] # retours du pavillon
    for a,c in((O_[1],PV[0]),(PV[1],E_[0])):
        h=Fa(S,a,c,G0,vit)
        if h.L>.2:S.quad('pierre',[h.P(0,-.8),h.P(h.L,-.8),h.P(h.L,14.3),h.P(0,14.3)]);S.quad('pierre',[h.P(0,-.8),h.P(h.L,-.8),h.P(h.L,14.3),h.P(0,14.3)][::-1])
    __import__('json').dump(INTER,open('data/interieurs.json','w'));print('campus et villa posés')
