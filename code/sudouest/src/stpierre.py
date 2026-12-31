"""Basilique Saint-Pierre : façade flamboyante (1512-1524), clocher octogonal et flèche à crochets.
Implantation et hauteurs du clocher : LiDAR HD (base 41 m, galerie 50-52 m, pointe 63,2 m). Composition : photos, référence visuelle seulement."""
import numpy as np
from prim import *
G0=21.6;CL=np.array([148.,-256.2]);A0=np.radians(-9);UX=np.array([np.cos(A0),np.sin(A0)]);UY=np.array([-UX[1],UX[0]])
def crochets(s,c,r0,r1,z0,z1,n,k,t=.14,ph=0):
    """crochets de feuillage le long des arêtes d'une flèche"""
    for i in range(n):
        a=ph+i*2*np.pi/n;d=np.array([np.cos(a),np.sin(a)])
        for j in range(k):f=(j+.6)/(k+.2);boite(s,'pierre',np.asarray(c)+d*(r0+(r1-r0)*f+t*.7),d,t,t*.55,z0+(z1-z0)*f,z0+(z1-z0)*f+t*1.3,True)
def pinacle(s,c,u,r,z0,z1,z2):
    boite(s,'pierre',c,u,r,r,z0,z1);boite(s,'pierre',c,u,r*1.25,r*1.25,z1-.12,z1,True);prisme(s,'pierre',rect(c,u,r*.95,r*.95),z1,z2,False,rect(c,u,.02,.02));boite(s,'pierre',c,u,r*.45,r*.45,z2-.32,z2-.12,True)
def ruban(s,P,pts,e0,e1,l):
    """moulure de largeur l qui suit une courbe (s,z) en saillie e0..e1"""
    p=np.asarray(pts,float)
    for a,b in zip(p[:-1],p[1:]):
        d=b-a;d/=max(np.hypot(*d),1e-6);n=np.array([-d[1],d[0]])*l/2;q=[a-n,b-n,b+n,a+n];F=[P(*x,e1) for x in q];B=[P(*x,e0) for x in q];s.quad('pierre',F);s.quad('pierre',F[::-1])
        for i in range(4):j=(i+1)%4;s.quad('pierre',[B[i],B[j],F[j],F[i]]);s.quad('pierre',[F[i],F[j],B[j],B[i]])
def claire(s,P,s0,s1,z0,z1,e,pas=.62):
    """garde-corps ajouré : lisses et réseau de losanges"""
    ruban(s,P,[(s0,z0+.06),(s1,z0+.06)],e-.12,e+.12,.12);ruban(s,P,[(s0,z1-.07),(s1,z1-.07)],e-.14,e+.14,.14);n=max(1,int(round((s1-s0)/pas)));w=(s1-s0)/n
    for i in range(n):x=s0+i*w;ruban(s,P,[(x,z0+.1),(x+w,z1-.12)],e-.05,e+.05,.075);ruban(s,P,[(x,z1-.12),(x+w,z0+.1)],e-.05,e+.05,.075)
def ogive(c,w,zs,p=.35,n=12):
    q=arc(c,w,zs,zs,p,n);return q[::-1]
def facade(s,vit):
    a,c=np.array([118.05,-237.4]),np.array([116.1,-249.3]);L=np.hypot(*(c-a));u=(c-a)/L;N=np.array([u[1],-u[0]]);P=lambda x,z,e=0.:[*(a+u*x+N*e),G0+z];m=L/2;T=17.1;E=.25;a_=a+N*E;c_=c+N*E
    # portail à voussures en retrait, puis tympan à deux portes
    W=[(3.45,6.1),(3.0,6.0),(2.55,5.9)];po=lambda w,zs:np.array(arc(m,w,G0+.05,G0+zs,.35,16))
    fe=[np.array(arc(m+q,.72,G0+12.1,G0+14.2,.4,12)) for q in(-1.95,1.95)]
    mur(s,'pierre',a_,c_,G0-.6,G0+T,[po(*W[0]),*fe],ep=.45,fond=None)
    for k in(1,2):
        d=N*(E-.45*k);x0,x1=m-3.9,m+3.9;b0,b1=a+u*x0+d,a+u*x1+d;q=np.array(arc(3.9,W[k][0],G0+.05,G0+W[k][1],.35,16));mur(s,'pierre',b0,b1,G0-.6,G0+11.2,[q],ep=.45,fond=None)
    d=N*(E-1.35);b0,b1=a+u*(m-3.4)+d,a+u*(m+3.4)+d;po2=[np.array([[3.4+q-.88,G0+.05],[3.4+q+.88,G0+.05],[3.4+q+.88,G0+3.7],[3.4+q-.88,G0+3.7]]) for q in(-1.2,1.2)];mur(s,'pierre',b0,b1,G0-.6,G0+11.,po2,ep=.35)
    an=float(np.arctan2(N[1],N[0]))
    for q in(-1.2,1.2):
        if vit:vit('porte_c',a+u*(m+q)+N*(E-1.6),G0+.05,an,(1,1.76,3.65),(.25,.13,.07))
        h=ogive(m+q,.95,3.95,.6,8);t=np.linspace(0,1,8);ruban(s,P,[(m+q-1.0+t_*1.0,3.9+1.6*t_**1.8) for t_ in t],E-1.35,E-1.2,.12);ruban(s,P,[(m+q+1.0-t_*1.0,3.9+1.6*t_**1.8) for t_ in t],E-1.35,E-1.2,.12)
    # trumeau et Vierge à l'Enfant
    t0=a+u*m+N*(E-1.15);boite(s,'pierre',t0,u,.26,.24,G0,G0+2.6);boite(s,'pierre',t0,u,.36,.32,G0+2.6,G0+2.8,True);tour(s,'pierre',t0+N*.05,[(.26,G0+2.8),(.20,G0+3.7),(.24,G0+4.1),(.10,G0+4.3),(.13,G0+4.45),(.0,G0+4.65)],8);boite(s,'pierre',t0,u,.34,.32,G0+4.75,G0+5.2,True)
    for w,zs,l,e in((3.62,6.1,.26,.16),(3.25,6.05,.10,.10)):ruban(s,P,[(m-w,.6)]+[(x,z) for x,z in ogive(m,w,zs,.35,18)]+[(m+w,.6)],E-.02,E+e,l)
    # accolade, niche et fleuron
    zt=ogive(m,3.62,6.1,.35,18)[:,1].max();t=np.linspace(0,1,14)
    for g in(-1,1):
        q=[(m+g*(2.9*(1-v)**1.55+.12),zt-1.35+(13.0-zt+1.35)*v**1.25) for v in t];ruban(s,P,q,E-.02,E+.22,.2)
        for v in(.18,.36,.54,.72,.88):i=int(v*13);boite(s,'pierre',a+u*q[i][0]+u*g*.2+N*(E+.12),u,.2,.12,G0+q[i][1]+.02,G0+q[i][1]+.3,True)
    boite(s,'pierre',a+u*m+N*(E+.15),u,.42,.2,G0+9.95,G0+10.15,True);tour(s,'pierre',a+u*m+N*(E+.17),[(.22,G0+10.15),(.17,G0+11.0),(.2,G0+11.3),(.09,G0+11.5),(.12,G0+11.65),(0,G0+11.85)],8)
    pinacle(s,a+u*m+N*(E+.1),u,.16,G0+12.6,G0+15.6,G0+17.3)
    for z in(13.3,15.):boite(s,'pierre',a+u*m+N*(E+.12),u,.5,.14,G0+z,G0+z+.22,True)
    # fenêtres hautes : réseau et verre
    for q in(-1.95,1.95):
        if vit:pass
        g=np.array(arc(m+q,.74,12.1,14.2,.4,12));V=np.array([P(x,z,E-.3) for x,z in g]);s.tri('sombre',V,np.array([[0,i,i+1] for i in range(1,len(g)-1)]));s.tri('sombre',V,np.array([[0,i+1,i] for i in range(1,len(g)-1)]))
        ruban(s,P,[(m+q,12.1),(m+q,14.2)],E-.3,E-.14,.09);ruban(s,P,ogive(m+q-.36,.33,13.9,.3,6),E-.3,E-.16,.07);ruban(s,P,ogive(m+q+.36,.33,13.9,.3,6),E-.3,E-.16,.07);ruban(s,P,[(m+q-.72,13.),(m+q+.72,13.)],E-.3,E-.2,.05)
        ruban(s,P,[(m+q-.95,11.9)]+list(map(tuple,ogive(m+q,.95,14.2,.4,12)))+[(m+q+.95,11.9)],E-.02,E+.14,.18);t_=ogive(m+q,.95,14.2,.4,12)[:,1].max();pinacle(s,a+u*(m+q)+N*(E+.08),u,.1,G0+t_-.05,G0+t_+.45,G0+t_+1.)
        for r_,h_ in((.55,.14),(.42,.18)):
            t=np.linspace(0,2*np.pi,17);ruban(s,P,[(m+q*1.3+r_*np.cos(v),10.55+r_*np.sin(v)) for v in t],E-.02,E+h_,.12)
    for z,h_,b in((11.55,.2,.16),(T-1.55,.14,.12),(T-.12,.24,.22)):boite(s,'pierre',(a+c)/2+N*(E+b/2),u,L/2,b/2+.05,G0+z,G0+z+h_,True)
    n=int(L/.55)
    for i in range(n):x=(i+.5)*L/n;ruban(s,P,[(x-.26,T-.2),(x,T-.62),(x+.26,T-.2)],E,E+.13,.08)
    claire(s,P,1.2,L-1.2,T+.1,T+1.15,E)
    for g in(-1,1): # pilastres à pinacles
        c0=a+u*(m+g*4.0)+N*(E+.16);boite(s,'pierre',c0,u,.36,.3,G0-.3,G0+1.5);boite(s,'pierre',c0,u,.27,.24,G0+1.5,G0+7.6)
        for z in(1.45,4.3,7.4,10.9):boite(s,'pierre',c0,u,.36,.32,G0+z,G0+z+.22,True)
        for q in(-.2,.2):pinacle(s,c0+u*q+N*.18,u,.09,G0+4.4,G0+5.9,G0+7.3)
        pinacle(s,c0,u,.2,G0+7.6,G0+10.9,G0+11.);pinacle(s,c0,u,.17,G0+11.1,G0+13.6,G0+15.6)
    # tourelles octogonales à flèche
    for x in(-.15,L+.15):
        o=a+u*x+N*.25;ph=np.arctan2(N[1],N[0])+np.pi/8;tour(s,'pierre',o,[(1.75,G0-.6),(1.75,G0+1.4),(1.62,G0+1.6),(1.62,G0+7.6),(1.52,G0+7.8),(1.52,G0+13.7),(1.45,G0+13.9),(1.45,G0+18.3)],8,ph)
        for z in(1.4,7.6,11.6,13.7,18.2,19.4):tour(s,'pierre',o,[(1.45,G0+z-.05),(1.74,G0+z+.05),(1.74,G0+z+.18),(1.45,G0+z+.3)],8,ph)
        q=reg(o,1.5,8,ph)
        for i in range(8):
            A,B=q[i],q[(i+1)%8];l=np.hypot(*(B-A));v=(B-A)/l;M=np.array([v[1],-v[0]]);R=lambda x_,z,e=0.,A=A,v=v,M=M:[*(A+v*x_+M*e),G0+z];claire(s,R,0,l,18.45,19.45,0.,.6);d=(A-o)/np.hypot(*(A-o));boite(s,'pierre',o+d*1.62,d,.2,.13,G0-.4,G0+18.3);pinacle(s,o+d*1.62,d,.13,G0+18.3,G0+19.7,G0+20.7)
            if M@N>.3:
                for z0,z1 in((2.2,5.),(9.,10.6)):ruban(s,R,[(l*.14,z0)]+list(map(tuple,ogive(l/2,l*.36,z1,.4,8)))+[(l*.86,z0)],.1,.24,.1)
                for g in(-1,1):t=np.linspace(0,1,7);ruban(s,R,[(l/2+g*l*.42*(1-v_)**1.5,5.+1.9*v_) for v_ in t],.1,.26,.1)
        tour(s,'pierre',o,[(1.32,G0+18.3),(1.32,G0+19.4),(1.2,G0+19.6),(.12,G0+24.6),(.2,G0+24.8),(.2,G0+25.),(0,G0+25.2)],8,ph);crochets(s,o,1.2,.12,G0+19.6,G0+24.6,8,8,.12,ph)
    # grille du parvis
    if vit:
        n=11;w=(L+1.)/n
        for i in range(n):vit('grille',a+u*(-.5+(i+.5)*w)+N*3.1,G0-.05,an,(1,w,2.1),(.09,.10,.11))
def clocher(s):
    B=lambda x,y:CL+UX*x+UY*y;r=3.75
    prisme(s,'pierre',rect(CL,UX,r,r),36.,41.);boite(s,'pierre',CL,UX,r+.18,r+.18,40.8,41.1,True)
    for i in range(4): # étage des cloches : baies jumelles sous gâble
        d=[UX,UY,-UX,-UY][i];t=[UY,-UX,-UY,UX][i];a,c=CL+d*(r-.15)-t*(r-.15),CL+d*(r-.15)+t*(r-.15);L=2*(r-.15);O=[np.array(arc(L/2+q,.62,41.6,44.6,.35,10)) for q in(-1.05,1.05)]
        mur(s,'pierre',a,c,41.,47.2,O,ep=.7,prof=[[0,41.],[L,41.],[L,43.4],[L/2,47.4],[0,43.4]]);P=lambda x,z,e=0.,a=a,t=t,d=d:[*(a+t*x+d*e),z];ruban(s,P,[(-.1,43.3),(L/2,47.45),(L+.1,43.3)],-.4,.2,.28)
        for q in(-1.05,1.05):ruban(s,P,[(L/2+q-.75,41.6)]+list(map(tuple,ogive(L/2+q,.75,44.6,.35,10)))+[(L/2+q+.75,41.6)],-.02,.13,.13)
        for v in np.linspace(.12,.88,5):
            for g in(-1,1):boite(s,'pierre',a+t*(L/2+g*L/2*(1-v))+d*.05,t,.14,.14,43.3+4.15*v+.12,43.3+4.15*v+.38,True)
        e=B(*[(r-.35,r-.35),(-r+.35,r-.35),(-r+.35,-r+.35),(r-.35,-r+.35)][i]);boite(s,'pierre',e,UX,.62,.62,41.,44.6);pinacle(s,e,UX,.36,44.6,47.4,50.2)
    ph=A0+np.pi/8;R=3.45;q=reg(CL,R,8,ph);tour(s,'pierre',CL,[(R,43.),(R,47.)],8,ph)
    for i in range(8):
        A,C=q[i],q[(i+1)%8];L=np.hypot(*(C-A));t=(C-A)/L;d=np.array([t[1],-t[0]]);mur(s,'pierre',A,C,47.,50.5,[arc(L/2,.52,47.3,49.3,.35,10)],ep=.55);P=lambda x,z,e=0.,A=A,t=t,d=d:[*(A+t*x+d*e),z]
        ruban(s,P,[(L/2-.72,47.3)]+list(map(tuple,ogive(L/2,.72,49.3,.35,10)))+[(L/2+.72,47.3)],-.02,.14,.14);claire(s,P,0,L,50.7,52.,.1,.7);o=(A-CL)/np.hypot(*(A-CL));boite(s,'pierre',A+o*.05,o,.26,.2,47.,50.6);pinacle(s,A+o*.1,o,.17,50.6,52.3,53.9);boite(s,'pierre',A+o*.75,o,.55,.1,50.25,50.45,True)
    for z in(47.,50.5):tour(s,'pierre',CL,[(R,z-.1),(R+.25,z),(R+.25,z+.18),(R-.2,z+.3)],8,ph)
    tour(s,'pierre',CL,[(R-.1,50.6),(2.75,50.7),(.22,62.4),(.36,62.6),(.36,62.9),(.12,63.),(0,63.2)],8,ph);crochets(s,CL,2.75,.22,50.9,62.2,8,16,.16,ph)
    boite(s,'sombre',CL,UX,.04,.04,63.1,65.1);boite(s,'sombre',CL,UX,.42,.035,64.3,64.4,True)
    st=np.array([151.3,-257.9]);tour(s,'pierre',st,[(1.35,20.8),(1.3,41.),(1.25,51.9),(1.4,52.1),(1.4,52.35),(1.1,52.4),(0,52.9)],8,ph)
def baies(s,W):
    """grandes baies du chevet et du flanc"""
    for w in W:
        if w['b']!=672 or not w['vis'] or w['L']<4. or w['N'][0]<-.5:continue
        a,c,N=np.array(w['a']),np.array(w['c']),np.array(w['N']);L=w['L'];mi=(a+c)/2
        if np.hypot(*(mi-CL))<7:continue
        u=(c-a)/L;ch=mi[0]>160;h0,h1=(26.5,34.) if ch else (24.,27.);z=float(np.max(w.get('ztop',99))) if 'ztop' in w else 99;P=lambda x,z,e=0.:[*(a+u*x+N*e),z]
        for x in([L/2] if L<9 else [L*.3,L*.7]):
            l=min(1.15 if ch else .8,L*.24);g=np.array(arc(x,l,h0,h1,.4,12));V=np.array([P(*q,.04) for q in g]);F=np.array([[0,i,i+1] for i in range(1,len(g)-1)]);s.tri('sombre',V,F);s.tri('sombre',V,F[:,::-1]);ruban(s,P,[(x-l-.1,h0)]+list(map(tuple,ogive(x,l+.1,h1,.4,12)))+[(x+l+.1,h0)],-.02,.2,.22);ruban(s,P,[(x,h0),(x,h1+.3)],0,.12,.1);ruban(s,P,[(x-l-.25,h0-.1),(x+l+.25,h0-.1)],0,.26,.2)
            for g_ in(-1,1):ruban(s,P,ogive(x+g_*l/2,l/2-.03,h1-.1,.3,8),0,.11,.09)
            if ch:ruban(s,P,[(x-l,(h0+h1)/2),(x+l,(h0+h1)/2)],0,.12,.12)
def basilique(s,W,vit=None):
    s.clair=True
    try:facade(s,vit);clocher(s);baies(s,W)
    finally:s.clair=False
