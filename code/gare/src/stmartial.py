"""Temple Saint-Martial (ancienne église du collège) et hôtel des postes voisin, siège de l'office de tourisme.
Plan et hauteurs : LiDAR HD et BD TOPO ; dessin des façades : photos Panoramax (référence visuelle), ornements simplifiés."""
import numpy as np
from prim import *
from ordre import *
from stpierre import crochets,pinacle
IDS={343,851};OFF=942
def lancette(F,x,w,z0,zs,p=.5,n=12):return np.array(arc(x,w,z0,zs,p,n))
def temple(s,GT):
    s.clair=True;s.teinte=(.90,.82,.66);Z=33.
    # ---- nef : mur sud, arcs aveugles entre les contreforts, étage ruiné
    F=Fac(s,(24.5,3.6),(50.,1.8));L=F.L;X=[.4,5.5,11.2,16.8,25.1];O=[];H=[]
    for a,b in zip(X[:-1],X[1:]):m=(a+b)/2;w=min((b-a)/2-1.05,1.75);O.append(lancette(F,m,w,18.6,23.4,.35,14));H.append((m,w))
    hau=[lancette(F,m,.78,28.2,29.9,.3,10) for m,_ in H]
    g=np.random.default_rng(4);x=np.r_[0,np.sort(g.uniform(.4,L-.4,17)),L];z=np.clip(32.6+.0*x+g.uniform(-.55,.35,len(x)),31.8,33.2);pr=[(0,16.5),(L,16.5)]+[(a,b) for a,b in zip(x[::-1],z[::-1])]
    F.perce(O+hau,0,0,ep=.7,prof=pr,dos=True)
    for (m,w),h in zip(H,hau):
        F.ruban([(m-w-.12,18.6)]+[(a,b) for a,b in lancette(F,m,w+.12,23.4,23.4,.35,14)[::-1]]+[(m+w+.12,18.6)],-.02,.14,.24)
        F.bx(m-w,m+w,16.6,18.8,-.12,-.75);F.plaque(lancette(F,m,w,18.7,23.4,.35,14),-.62,'taille') # remplage aveugle
        q=lancette(F,m,w*.52,20.6,23.3,.4,12);F.croisee(q,-.5,(.22,.21,.20),2,5,.06);F.ruban([(m-w*.52-.08,20.6)]+[(a,b) for a,b in lancette(F,m,w*.52+.08,23.3,23.3,.4,12)[::-1]]+[(m+w*.52+.08,20.6)],-.64,-.42,.16);F.bx(m-w*.62,m+w*.62,20.42,20.6,-.36,-.64)
        F.ruban([(a,b) for a,b in lancette(F,m,.88,29.9,29.9,.3,10)[::-1]],-.02,.1,.18)
    F.corniche(0,L,27.35,((.12,.1),(.14,.2)))
    for xb,yb in zip(X,(-.9,-2.6,-2.9,-3.4)):
        p=F.a+F.u*xb;q=np.array([p[0]-.25,yb]);D=np.hypot(*(q-p));eperon(s,'pierre',p-F.N*.2,q,.92,[(0,16.5),(0,31.9),(D*.22,31.5),(D*.94,28.2),(D,27.6)]);u=(q-p)/D
        eperon(s,'pierre',p,q+u*.45,1.12,[(0,16.5),(0,19.6),(D+.1,19.6),(D+.45,19.1)]);boite(s,'pierre',q+u*.02,u,.34,.56,24.2,24.45,True)
    # mur nord de la nef, retour ouest, terrasse
    G=Fac(s,(50.3,14.4),(43.4,14.7));q=lancette(G,3.6,.75,24.5,29.4,.5);G.perce([q],17.6,Z,ep=.5);G.croisee(q,-.38,(.2,.2,.2),2,6,.06);G.corniche(0,G.L,Z-.3,((.14,.12),(.16,.24)))
    for a,c in(((22.6,16.),(24.5,3.6)),):Fac(s,a,c).perce([],16.6,Z,dos=True)
    toit(s,[(24.4,3.8,32.35),(50.1,2.,32.35),(50.1,14.6,32.35),(23.,14.6,32.35)]);quadri(s,'pierre',[[50.1,14.5,Z-1],[50.1,1.8,Z-1],[50.1,1.8,37.4],[50.1,14.5,37.4]][::-1],True)
    # ---- abside à pans, hautes lancettes, contreforts à ressauts
    R=np.array([(50.1,1.8),(57.,1.6),(59.7,4.9),(60.1,9.),(57.9,13.),(50.3,14.5)])
    for i in range(5):
        A=Fac(s,R[i],R[i+1]);m=A.L/2;w=min(.95,A.L*.21);q=lancette(A,m,w,24.2,32.6,.55,14);A.perce([q],17.4,36.9,ep=.75);A.plaque(q,-.62,'sombre')
        for k in(-1,0,1):A.bx(m+k*w*.0-(.07),m+k*w*.0+.07,24.2,33.4,-.4,-.62) if k==0 else None
        for g_ in(-1,1):A.ruban([(m+g_*w*.5+.42*w*np.cos(t),32.3+w*.62*np.sin(t)) for t in np.linspace(0,np.pi,9)],-.62,-.42,.1)
        t=np.linspace(0,2*np.pi,13);A.ruban([(m+w*.34*np.cos(k),33.35+w*.34*np.sin(k)) for k in t],-.62,-.42,.1)
        for zz in(26.2,28.3,30.4):A.bx(m-w,m+w,zz-.03,zz+.03,-.5,-.62)
        A.ruban([(m-w-.14,24.1)]+[(a,b) for a,b in lancette(A,m,w+.14,32.6,32.6,.55,14)[::-1]]+[(m+w+.14,24.1)],-.02,.16,.24);A.bx(m-w-.35,m+w+.35,23.85,24.1,.22)
        A.corniche(-.05,A.L+.05,20.4,((.12,.1),(.16,.2)));A.corniche(-.1,A.L+.1,36.3,((.14,.1),(.16,.24),(.3,.32)))
    toit(s,[(*p,36.75) for p in R]);boite(s,'pierre',R[1:5].mean(0)-[4,0],[1,0],.0+.01,.01,36,36.1)
    for p,q in(((50.,1.9),(49.8,-1.)),((57.,1.7),(58.3,-.7)),((59.6,5.),(62.,3.7)),((60.,9.),(62.9,8.5)),((57.9,12.9),(60.1,14.8)),((50.8,14.3),(51.8,17.8))):
        p,q=np.array(p),np.array(q);D=np.hypot(*(q-p));u=(q-p)/D;eperon(s,'pierre',p-u*.3,q,.98,[(0,17.2),(0,37.3),(D*.78,37.3),(D*.86,36.9),(D*.86,30.4),(D+.3,29.7)]);eperon(s,'pierre',p,q+u*.4,1.16,[(0,17.),(0,20.9),(D+.12,20.9),(D+.4,20.4)])
        v=np.array([-u[1],u[0]]);boite(s,'pierre',p+u*D*.45,u,D*.45,.6,36.9,37.25,True);boite(s,'pierre',p+u*(D*.5),u,D*.5+.08,.56,29.3,29.5,True)
    # ---- clocher : souche carrée, octogone à lancettes et gâbles, flèche de pierre jaune à crochets
    c=np.array([40.,16.]);ph=np.pi/8;u=np.array([1.,0]);prisme(s,'pierre',rect(c,u,3.45,3.45),17.6,33.2);prisme(s,'pierre',rect(c,u,3.9,3.9),33.2,33.5);
    s.teinte=(.95,.90,.76);Q=reg(c,3.72,8,ph);prisme(s,'pierre',reg(c,3.9,8,ph),33.4,35.2,True,None,True);prisme(s,'pierre',reg(c,4.05,8,ph),35.2,35.45,True,None,True)
    for i in range(8):
        A=Fac(s,Q[i],Q[(i+1)%8]);m=A.L/2;q=lancette(A,m,.62,36.3,40.4,.6,12);A.perce([q],35.2,43.4,ep=.55,dos=True)
        for z in np.arange(36.8,40.6,.62):A.bx(m-.62,m+.62,z,z+.07,-.18,-.5) # abat-son
        A.plaque(q,-.52,'sombre');A.bx(m-.06,m+.06,36.3,41.,-.1,-.4);A.ruban([(m-.74,36.2)]+[(a,b) for a,b in lancette(A,m,.74,40.4,40.4,.6,12)[::-1]]+[(m+.74,36.2)],-.02,.13,.16)
        A.ruban([(m-.98,41.1),(m,43.35),(m+.98,41.1)],-.02,.16,.17);A.bosse(m,43.45,.16,.2,.14,.03,8)
        for z,e in((43.2,.12),(43.34,.24)):A.bx(-.08,A.L+.08,z,z+.14,e)
        for k in range(5):x=A.L*(k+.5)/5;A.bx(x-.07,x+.07,43.48,44.1,.18,.02)
        A.bx(-.05,A.L+.05,44.1,44.26,.24,-.04)
        d=(Q[i]-c)/3.72;p=c+d*3.95;boite(s,'pierre',p,d,.26,.24,33.6,41.4);pinacle(s,p,d,.2,41.4,44.7,46.4)
    s.teinte=(1.,.80,.42);prisme(s,'pierre',reg(c,2.95,8,ph),43.4,53.4,False,reg(c,.1,8,ph));crochets(s,c,2.95,.1,43.6,53.2,8,13,.15,ph);tour(s,'pierre',c,[(.1,53.2),(.32,53.5),(.12,53.75),(.2,54.),(0,54.3)],8);boite(s,'pierre',c,[1,0],.03,.03,54.2,55.4);boite(s,'pierre',c,[1,0],.28,.03,54.9,54.97,True)
    # ---- annexes nord : bas-côté percé de petites baies cintrées, corps de liaison
    s.teinte=(.82,.77,.66)
    for a,b_,h in(((43.4,14.7),(43.6,19.8),29.4),((43.6,19.8),(37.6,19.6),29.4),((37.6,19.6),(38.6,24.4),29.4)):
        A=Fac(s,a,b_);q=[np.array(arc(x,.5,21.9,24.2,0,10)) for x in([A.L*.25,A.L*.72] if A.L>4 else [])]
        A.perce(q,17.8,h,ep=.6);[A.croisee(k,-.42,(.2,.2,.2),2,4,.05) for k in q];[A.ruban([(x+.6*np.cos(t),24.2+.6*np.sin(t)) for t in np.linspace(0,np.pi,11)],-.02,.06,.2) for x in([A.L*.25,A.L*.72] if A.L>4 else [])];A.corniche(0,A.L,h-.25,((.12,.12),(.13,.2)))
    toit(s,[(37.6,14.5,29.3),(43.6,14.6,29.3),(43.7,19.9,29.2),(37.6,19.7,29.2)]);toit(s,[(22.4,25.4,32.2),(23.,14.4,33.2),(38.,14.4,33.2),(38.8,24.4,32.2)]);quadri(s,'pierre',[[22.4,25.3,17.6],[22.7,14.4,17.6],[22.7,14.4,33.2],[22.4,25.3,33.2]],True);quadri(s,'pierre',[[38.7,24.4,17.6],[38.,14.4,17.6],[38.,14.4,33.3],[38.7,24.4,33.3]],True)
    # ---- frontispice classique de la rue Henri-Fabre
    s.teinte=(.95,.86,.68);A=Fac(s,(39.9,24.35),(28.4,25.95),19.05);L=A.L;m=L/2;o=.32
    door=R_(m-1.08,m+1.08,.0,4.55);A.perce([door],-.9,13.1,ep=.5)
    for g in(0,1): # chaînes à refends des angles
        for k in range(17):
            z=.0+k*.62;w=(.98 if k%2 else 1.18);x0,x1=((-.12,w) if not g else (L-w,L+.12));A.bx(x0,x1,z+.03,z+.59,.13)
    P_=[(1.55,2.6),(L-2.6,L-1.55)]
    A.corniche(-.12,m-2.35,-.7,((1.55,.2),(.14,.3)));A.corniche(m+2.35,L+.12,-.7,((1.55,.2),(.14,.3)))
    for a,b in P_:
        A.bx(a-.22,b+.22,-.7,1.75,.42);A.bx(a-.3,b+.3,1.75,1.88,.54);A.bx(a-.25,b+.25,1.88,2.04,.47);A.bx(a-.28,b+.28,2.04,10.2,.14);A.pilastre(a,b,2.04,10.6,.3,1.12,'acanthe')
    A.corniche(-.12,L+.12,10.6,((.22,.18),(.24,.24),(.1,.32),(.85,.2),(.14,.34)))
    for a,b in P_:A.corniche(a-.12,b+.12,10.6,((.22,.42),(.24,.48),(.1,.56),(.85,.44),(.14,.58)))
    A.modillons(.1,L-.1,12.15,12.38,.62,.46,.2);A.corniche(-.2,L+.2,12.38,((.14,.74),(.2,.84),(.16,.98)))
    t=np.linspace(-1,1,17);w=L/2-.7;f=lambda k:13.0+2.1*(np.sqrt(1-.78*k*k)-np.sqrt(.22))/(1-np.sqrt(.22));q=[(m+w*k,f(k)) for k in t]
    V=np.array([A.P(a,b,.05) for a,b in q]+[A.P(m,12.8,.05)]);k_=len(q);Fm=np.array([[k_,i+1,i] for i in range(k_-1)]);s.tri('pierre',V,Fm);W=V-np.array([*A.N*.6,0]);s.tri('pierre',W,Fm[:,::-1]);A.ruban(q,-.55,.62,.3);A.ruban([(m+(a-m)*.93,13.+(b-13.)*.84) for a,b in q],-.02,.3,.16);A.bosse(m,14.15,.62,.46,.24,.05);A.bosse(m,14.2,.36,.3,.12,.26)
    # porte : pilastres ioniques, frise gravée, fronton cintré brisé et médaillon
    A.ruban([(m-1.2,.0),(m-1.2,4.68),(m+1.2,4.68),(m+1.2,.0)],-.02,.14,.26);A.ruban([(m-1.38,.0),(m-1.38,4.86),(m+1.38,4.86),(m+1.38,.0)],-.02,.08,.12);A.bx(m-.2,m+.2,4.5,5.12,.26)
    for g in(-1,1):
        x=m+g*1.93;A.bx(x-.5,x+.5,-.6,.98,.44);A.bx(x-.55,x+.55,.98,1.1,.52);A.bx(x-.52,x+.52,.0,.16,.5);A.pilastre(x-.34,x+.34,1.1,5.12,.28,.5)
    A.corniche(m-2.4,m+2.4,5.12,((.16,.34),(.12,.4),(.56,.3),(.12,.42),(.12,.56),(.12,.66)));A.texte('ÉGLISE RÉFORMÉE ÉVANGÉLIQUE',m,5.52,.2,GT,(.16,.14,.12),.31)
    for g in(-1,1):
        t=np.linspace(0,1,8);z=6.34+1.25*np.sin(t*1.25)/np.sin(1.25);x=2.45-1.35*t;pts=[(m+g*a,b) for a,b in zip(x,z)];A.ruban(pts[::-g],-.02,.6,.2);A.ruban([(m+g*(a*.95),b-.2) for a,b in zip(x,z)][::-g],-.02,.34,.12)
        V=np.array([A.P(a,b,.08) for a,b in pts]+[A.P(m+g*1.1,6.3,.08)]);k_=len(pts);s.tri('pierre',V,[[k_,i,i+1] if g>0 else [k_,i+1,i] for i in range(k_-1)]);b_=pts[-1];A.bx(min(b_[0],m+g*1.1)-.02,max(b_[0],m+g*1.1)+.02,6.3,b_[1]+.08,.3)
        for i in range(5):a=2.9-i*.42;A.bosse(m+g*(1.02+.1*np.sin(i)),6.75+i*.32,.12,.26,.1,.04,8) # palmes
    t=np.linspace(0,2*np.pi,25);A.ruban([(m+.86*np.cos(k),7.75+.98*np.sin(k)) for k in t],-.02,.2,.2);A.ruban([(m+.68*np.cos(k),7.75+.8*np.sin(k)) for k in t],-.02,.12,.08);A.bosse(m,7.7,.4,.55,.1,.0);A.bosse(m,8.82,.34,.2,.18,.08);A.bx(m-1.05,m+1.05,6.34,6.62,.24)
    A.peint(m-3.3,m-2.64,3.3,5.7,.2,.12,(.20,.21,.22)) # plaque de marbre gris
    # vantaux de bois sculpté : tableaux, imposte à médaillon
    B1,B2,B3=(.055,.026,.017),(.080,.037,.023),(.045,.021,.014);A.peint(m-1.1,m+1.1,.02,4.6,-.36,-.46,B1);A.peint(m-1.08,m+1.08,3.28,3.42,-.26,-.36,B3);A.peint(m-.05,m+.05,.02,3.3,-.26,-.36,B3)
    for g in(-1,1):
        for z0,z1 in((.12,.62),(.78,2.05),(2.2,3.16)):A.peint(m+g*.55-.4,m+g*.55+.4,z0,z1,-.31,-.38,B2);A.peint(m+g*.55-.27,m+g*.55+.27,z0+.12,z1-.12,-.27,-.33,B1)
        A.peint(m+g*.72-.26,m+g*.72+.26,3.55,4.42,-.31,-.38,B2)
    A.ruban([(m+.42*np.cos(k),3.98+.46*np.sin(k)) for k in t],-.38,-.24,.1,None,B3);A.bx(m-1.25,m+1.25,-.5,.03,.5)
    s.teinte=None;s.clair=False
def poste(s,GT,sol):
    """hôtel des postes de la fin du XIXe siècle : soubassement, arcades, étage à pilastres ioniques, corniche à modillons"""
    s.clair=True;s.teinte=(.86,.82,.73)
    def corps(a,c,n,g,ens=None,porte=(),grille=False):
        F=Fac(s,a,c,g);L=F.L;p=L/n;O=[];hau=[];w=min(.98,p*.27)
        for i in range(n):
            x=p*(i+.5);O.append(surbaisse(x,w,(.12 if i in porte else 1.55),4.75,.42));hau.append(R_(x-w*.72,x+w*.72,7.55,10.35))
        F.perce(O+hau,-1.,12.9,ep=.42)
        x0=0
        for i in range(n+1): # soubassement interrompu aux portes
            x1=p*(i+.5)-w-.18 if i in porte else (L if i==n else None)
            if x1 is None:continue
            F.bx(x0-.02,x1+.02,-1.,1.15,.2);F.bx(x0-.02,x1+.02,1.15,1.32,.3);x0=p*(i+.5)+w+.18
            if i==n:break
        if (n-1) in porte or not porte:pass
        for i in range(n):
            x=p*(i+.5);q=O[i];F.croisee(q,-.3,(.045,.05,.055),2 if i not in porte else 2,3,.08);F.ruban([(x-w-.13,q[0][1])]+[(a_,b_) for a_,b_ in q[2:][::-1]*[1,1]+[0,.13]]+[(x+w+.13,q[0][1])],-.02,.1,.22);F.bx(x-.17,x+.17,4.95,5.5,.2)
            if i not in porte:F.bx(x-w-.25,x+w+.25,1.38,1.55,.2)
            q=hau[i];F.croisee(q,-.3,(.42,.41,.38),2,3,.07);F.ruban([(x-w*.72-.12,7.5),(x-w*.72-.12,10.47),(x+w*.72+.12,10.47),(x+w*.72+.12,7.5)],-.02,.09,.2);F.bx(x-w*.72-.32,x+w*.72+.32,7.34,7.52,.24);F.bx(x-w*.72-.25,x+w*.72+.25,10.6,10.75,.16)
            F.peint(x-w*.70,x+w*.70,9.35,10.33,-.2,-.24,(.36,.35,.32)) if i%3==1 else None # stores baissés
        for i in range(n+1):
            x=np.clip(p*i,.36,L-.36);r=.33;F.bx(x-r-.08,x+r+.08,1.32,1.72,.28);F.pilastre(x-r,x+r,1.72,5.85,.2,.32,'ionique' if 0 else 'ionique',0);F.pilastre(x-r*.92,x+r*.92,6.95,11.35,.2,.5)
            F.bx(x-r-.1,x+r+.1,6.5,6.95,.24)
        F.corniche(-.02,L+.02,5.85,((.16,.26),(.36,.2),(.12,.34),(.14,.42)))
        F.corniche(-.02,L+.02,11.35,((.18,.28),(.14,.34),(.5,.22),(.12,.34)));F.modillons(.12,L-.12,12.29,12.55,.72,.58,.22);F.corniche(-.05,L+.05,12.55,((.14,.84),(.16,.95),(.14,1.05)));F.bx(-.05,L+.05,12.9,13.15,.9,-.6)
        return F,O
    g=float(sol(1.,14.));W,O=corps((6.4,31.3),(4.9,-.2),7,19.8,porte=(5,))
    x=W.L/7*5.5;W.peint(x-2.05,x+2.05,5.98,6.42,.27,.2,(.62,.05,.05));W.texte('OFFICE DE TOURISME',x,6.08,.24,GT,(.9,.9,.88),.29)
    corps((26.4,26.2),(6.4,31.3),6,19.5);corps((4.9,-.2),(15.8,-.8),3,19.6)
    s.teinte=None;s.clair=False
def remplace(w):
    """murs de la poste redessinés ici"""
    if w['b']!=OFF:return False
    m=(w['a']+w['c'])/2;return bool(m[0]<6.9 or m[1]>25.6 or (m[1]<0 and m[0]<16.))
def place(s,GT,sol):
    n=sum(s.ntri().values());temple(s,GT);poste(s,GT,sol);print('temple Saint-Martial et poste :',sum(s.ntri().values())-n,'triangles')
