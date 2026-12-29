"""Musée lapidaire (chapelle du collège des Jésuites), rue de la République : façade à deux ordres redessinée en volume.
Cotes en plan et en hauteur : LiDAR HD ; dessin de l'ordre inférieur : photo Panoramax redressée ; étage : photo Wikimedia Commons consultée, non reproduite."""
import numpy as np
from prim import *
A=np.array([6.2,128.]);D=np.array([11.7,104.7]);L=float(np.hypot(*(D-A)));u=(D-A)/L;N=np.array([u[1],-u[0]]);A=A-N*.95;G0=18.9;m=11.97;ID=1410
P=lambda x,z,e=0.:[*(A+u*x+N*e),G0+z]
def ruban(s,pts,e0,e1,l,mat='pierre'):
    """bandeau en saillie suivant une ligne"""
    pts=np.array(pts,float);d=np.gradient(pts,axis=0);n=np.c_[-d[:,1],d[:,0]];n/=np.maximum(np.hypot(*n.T),1e-9)[:,None];a,b=pts+n*l/2,pts-n*l/2
    for i in range(len(pts)-1):
        q=lambda p,e:P(*p,e)
        for Q in([q(b[i],e1),q(b[i+1],e1),q(a[i+1],e1),q(a[i],e1)],[q(a[i],e1),q(a[i+1],e1),q(a[i+1],e0),q(a[i],e0)],[q(b[i],e0),q(b[i+1],e0),q(b[i+1],e1),q(b[i],e1)]):s.quad(mat,Q)
    for i,sg in((0,-1),(len(pts)-1,1)):
        Q=[P(*b[i],e0),P(*b[i],e1),P(*a[i],e1),P(*a[i],e0)];s.quad(mat,Q[::sg])
def place(s,sol=None):
    n0=sum(s.ntri().values());Lm=L/2
    def bx(x0,x1,z0,z1,e1,e0=-.02):boite(s,'pierre',A+u*(x0+x1)/2+N*(e0+e1)/2,u,(x1-x0)/2,(e1-e0)/2,G0+z0,G0+z1,True)
    def bois(x0,x1,z0,z1,e1,e0,c=(.060,.026,.017)):
        S=Scene();boite(S,'pierre',A+u*(x0+x1)/2+N*(e0+e1)/2,u,(x1-x0)/2,(e1-e0)/2,G0+z0,G0+z1,True)
        for V,F,U,_ in S.m['pierre']:s.add('proc0',V,F,np.tile([.005,.004],(len(V),1)),np.repeat([c],len(V),0))
    def bosse(x,z,rx,rz,h,e=0.,n=14):
        """relief bombé (écu, guirlande, tête)"""
        t=np.linspace(0,2*np.pi,n,endpoint=False);V=[P(x,z,e+h)];F=[]
        for r,k in((.55,.86),(.86,.5),(1.,0.)):V+=[P(x+rx*r*np.cos(a),z+rz*r*np.sin(a),e+h*k) for a in t]
        for i in range(n):
            j=(i+1)%n;F.append([0,1+j,1+i])
            for q in(0,1):a=1+q*n;F+=[[a+i,a+j,a+n+j],[a+i,a+n+j,a+n+i]]
        V=np.array(V);F=np.array(F);c=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]])[:,:2]@N;F=np.where((c>0)[:,None],F,F[:,::-1]);s.tri('pierre',V,F)
    def guirlande(x0,x1,z,f,r=.13,e=0.):
        k=max(5,int((x1-x0)/.17))
        for t in np.linspace(0,1,k):bosse(x0+(x1-x0)*t,z-f*4*t*(1-t),r*(.75+.5*4*t*(1-t)),r*(.75+.5*4*t*(1-t)),r*1.1,e,8)
    def chapiteau(x0,x1,z0,z1,e):
        h=z1-z0;b=x1-x0;bx(x0-.05,x1+.05,z0,z0+h*.09,e+.07);bx(x0,x1,z0+h*.09,z0+h*.86,e+.05);bx(x0-.1,x1+.1,z0+h*.86,z0+h*.93,e+.15);bx(x0-.15,x1+.15,z0+h*.93,z1,e+.2)
        def feuille(x,z,w,hh,r): # feuille d'acanthe : lame nervurée dont la pointe se recourbe
            t=np.array([0,.3,.6,.82,1.,.93]);l=w*np.array([.85,1.,.95,.75,.45,.2]);o=e+.05+r*np.array([.15,.25,.45,.8,1.25,1.5])
            for i in range(5):
                za,zb_=z+hh*t[i],z+hh*t[i+1]
                for g in(-1,1):
                    Q=[P(x,za,o[i]+.05),P(x+g*l[i],za,o[i]-.03),P(x+g*l[i+1],zb_,o[i+1]-.03),P(x,zb_,o[i+1]+.05)];s.quad('pierre',Q);s.quad('pierre',Q[::-1])
        for q in range(4):feuille(x0+b*(q+.5)/4,z0+h*.09,b/8.4,h*.36,.12)
        for q in range(5):feuille(x0+b*q/4,z0+h*.30,b/8.4,h*.38,.15)
        for sg,x in((1,x0),(-1,x1)):
            t=np.linspace(0,3*np.pi,20);ruban(s,[(x+sg*.06+sg*(.15-.013*k)*-np.cos(k),z0+h*.73+(.15-.013*k)*np.sin(k)) for k in t][::sg],e,e+.2,.05)
        bosse((x0+x1)/2,z0+h*.9,.11,.1,.1,e+.18,8)
    def pilastre(x0,x1,z0,z1,e,ch=1.05):bx(x0,x1,z0,z1-ch,e);bx(x0-.07,x1+.07,z0,z0+.16,e+.09);bx(x0-.04,x1+.04,z0+.16,z0+.30,e+.05);chapiteau(x0,x1,z1-ch,z1,e)
    def fronton(x0,x1,z,h,e,courbe=False,brise=0.):
        c=(x0+x1)/2;w=(x1-x0)/2;t=np.linspace(-1,1,15 if courbe else 3);q=[(c+w*k,z+(h*np.sqrt(max(0,1-k*k*.88))-h*.346)*1.53 if courbe else z+h*(1-abs(k))) for k in t]
        if brise:
            t=np.linspace(-1,-brise,7);f=lambda k:z+.08+h*(1-(abs(k)-brise)/(1-brise));a=[(c+w*k,f(k)) for k in t]
            for g in(1,-1):ruban(s,[(c+(x-c)*g,z_) for x,z_ in a][::g],-.02,e,.15)
        else:
            V=np.array([P(x,z_,.06) for x,z_ in q]+[P(c,z,.06)]);k=len(q);F=np.array([[k,i+1,i] for i in range(k-1)]);s.tri('pierre',V,F);ruban(s,q,-.02,e,.15)
    s.clair=True
    # ---- mur de l'ordre inférieur, percé
    dz=.22;O=[arc(m,1.13,dz,3.45,0,16)];portes=(6.98,2*m-6.98);nich=((6.98,1.0),(2*m-6.98,1.0),(2.75,1.),(2*m-2.75,1.))
    for x in portes:O.append(np.array([[x-.56,.3],[x+.56,.3],[x+.56,2.78],[x-.56,2.78]]))
    for x,_ in nich:O.append(arc(x,.53,6.3,8.35,0,12))
    for x,_ in nich:O.append(np.array([[x-.55,4.45],[x+.55,4.45],[x+.55,5.5],[x-.55,5.5]]))
    s.clair=False;gz=[np.c_[q[:,0],q[:,1]+G0] for q in map(np.asarray,O)];mur(s,'pierre',A,A+u*L,G0-.8,G0+13.3,gz,ep=.5,fond=None);s.clair=True
    # fonds : niches cintrées à coquille, tables, portes
    for x,_ in nich:
        t=np.linspace(0,np.pi,9)
        for i in range(8):
            a,b=t[i],t[i+1];q=lambda k,z:P(x+.53*np.cos(k),z,-.5-.0*z-.36*np.sin(k)+.0);s.quad('pierre',[q(b,6.3),q(a,6.3),q(a,8.35),q(b,8.35)])
            V=np.array([q(a,8.35),q(b,8.35),P(x+.5*np.cos((a+b)/2),8.35+.5*np.sin((a+b)/2),-.5),P(x,8.42,-.62)]);z=lambda k:P(x+.53*np.cos(k),8.35+.53*np.sin(k),-.5);s.tri('pierre',np.array([z(a),z(b),P(x,8.45,-.95)]),[[0,1,2],[0,2,1]])
        s.quad('pierre',[P(x-.6,6.31,0),P(x+.6,6.31,0),P(x+.6,6.31,-.9),P(x-.6,6.31,-.9)]);t=np.linspace(0,np.pi,9)
        s.tri('pierre',np.array([P(x,8.35,-.95)]+[P(x+.6*np.cos(k),8.35+.6*np.sin(k),-.96) for k in t]),[[0,i,i+1] for i in range(1,9)]);s.quad('pierre',[P(x-.6,4.4,-.14),P(x+.6,4.4,-.14),P(x+.6,5.55,-.14),P(x-.6,5.55,-.14)])
        for g in(-1,1):bx(x+g*.68-.12,x+g*.68+.12,6.3,8.35,.07);bx(x+g*.70-.17,x+g*.70+.17,8.32,8.46,.12)
        ruban(s,[(x-.68*np.cos(k),8.4+.68*np.sin(k)) for k in np.linspace(0,np.pi,13)],-.02,.08,.2);bx(x-.13,x+.13,8.95,9.6,.2);bx(x-1.02,x+1.02,9.72,9.9,.28);bx(x-.92,x+.92,9.6,9.74,.17)
        fronton(x-1.05,x+1.05,9.9,.72,.3,False,.32);bosse(x,10.42,.33,.45,.22,.05);bosse(x,10.42,.2,.28,.1,.24)
        bx(x-1.08,x+1.08,6.02,6.15,.3);bx(x-1.,x+1.,5.88,6.04,.2);bx(x-.92,x+.92,6.13,6.3,.12)
        ruban(s,[(x-.72,5.68),(x+.72,5.68),(x+.72,4.28),(x-.72,4.28),(x-.72,5.68)],-.02,.09,.16)
        for g in(-1,1):
            for k in range(5):bosse(x+g*.92,5.45-.17*k,.09,.11,.1,0.,8)
        guirlande(x-.62,x+.62,4.16,.16,.1)
    # ordre colossal : piédestal, pilastres, entablement à ressauts
    pil=[(.02,1.12),(4.72,5.82),(8.95,10.02)];pil+=[(L-b,L-a) for a,b in pil]
    por=[(m-2.5,m+2.5),(6.98-.95,6.98+.95),(2*m-6.98-.95,2*m-6.98+.95)]
    x=0
    for a,b in sorted(por):bx(x,a,-.7,1.3,.10);bx(x,a,1.3,1.42,.2);bx(x,a,1.42,1.58,.14);x=b
    bx(x,L,-.7,1.3,.10);bx(x,L,1.3,1.42,.2);bx(x,L,1.42,1.58,.14)
    for a,b in pil:bx(a-.14,b+.14,-.7,1.3,.3);bx(a-.2,b+.2,1.3,1.42,.4);bx(a-.16,b+.16,1.42,1.58,.34);bx(a-.32,b+.32,1.58,10.95,.1);pilastre(a,b,1.58,11.,.24)
    for z0,z1,e in((11.,11.22,.16),(11.22,11.46,.2),(11.46,11.56,.27),(11.56,12.32,.17),(12.32,12.44,.3),(12.62,12.76,.78),(12.76,12.98,.86),(12.98,13.16,.98),(13.16,13.3,1.1)):
        bx(-.0,L,z0,z1,e)
        for a,b in((pil[0][0],pil[0][1]),(4.6,5.9),(8.8,2*m-8.8),(L-5.9,L-4.6),(L-1.12,L)):bx(a-.05,b+.05,z0,z1,e+.14)
    for k in range(int(L/.3)):bx(.08+k*.3,.24+k*.3,12.44,12.62,.52)
    # portail : colonnes, arc, fronton
    bois(m-1.2,m+1.2,dz,3.5,-.34,-.4);q=arc(m,1.14,3.4,3.45,0,16);V=np.array([P(m,3.4,-.36)]+[P(a,b,-.36) for a,b in q[2:]]);F=[[0,i,i+1] for i in range(1,len(V)-1)];s.add('proc0',V,F,np.tile([.005,.004],(len(V),1)),np.repeat([(.045,.02,.014)],len(V),0))
    for g in(-1,1):
        for z0,z1 in((.38,.98),(1.2,2.5),(2.72,3.2)):bois(m+g*.56-.44,m+g*.56+.44,z0,z1,-.29,-.36,(.075,.032,.021));bois(m+g*.56-.3,m+g*.56+.3,z0+.13,z1-.13,-.25,-.3,(.095,.038,.025))
    bois(m-.04,m+.04,dz,4.5,-.24,-.36,(.045,.02,.014));bois(m-1.14,m+1.14,3.36,3.5,-.24,-.36,(.045,.02,.014))
    bx(m-2.7,m+2.7,-.7,.2,1.15);t=np.linspace(0,np.pi,19)
    ruban(s,[(m-1.13-.14,.22),(m-1.27,3.4)],-.02,.16,.27);ruban(s,[(m+1.27,3.4),(m+1.27,.22)],-.02,.16,.27);ruban(s,[(m-1.27*np.cos(k),3.45+1.27*np.sin(k)) for k in t],-.02,.18,.28)
    for g in(-1,1):bx(m+g*1.28-.2,m+g*1.28+.2,3.36,3.5,.24)
    bosse(m,4.82,.42,.34,.3,.12);bosse(m,4.86,.24,.2,.14,.36)
    for g in(-1,1):
        for k,(a,b,r) in enumerate(((.95,.05,.3),(1.2,-.2,.26),(1.42,-.5,.22),(1.5,-.85,.17))):bosse(m+g*a,4.72+b,r,r*.8,.16,.05,10)
        bx(m+g*2.02-.5,m+g*2.02+.5,.2,1.4,.72);bx(m+g*2.02-.56,m+g*2.02+.56,1.4,1.56,.8);bx(m+g*2.02-.5,m+g*2.02+.5,1.56,5.05,.12)
        for a,e in((2.16,.5),(1.72,.3)):
            c=A+u*(m+g*a)+N*e;r=.17;tour(s,'pierre',c,[(r*1.45,G0+1.56),(r*1.45,G0+1.66),(r*1.2,G0+1.7),(r*1.3,G0+1.78),(r,G0+1.84),(r*1.02,G0+3.1),(r*.86,G0+4.72),(r*1.05,G0+4.76),(r*1.0,G0+4.8),(r*1.5,G0+5.0)],14);boite(s,'pierre',c,u,r*1.6,r*1.6,G0+4.97,G0+5.07,True)
            for sg in(-1,1):bosse(m+g*a+sg*.19,4.92,.09,.09,.09,e+.14,8)
    for z0,z1,e in((5.05,5.2,.3),(5.2,5.5,.26),(5.5,5.62,.36),(5.62,5.78,.52),(5.78,5.9,.6)):
        bx(m-2.45,m+2.45,z0,z1,e)
        for g in(-1,1):bx(m+g*2.08-.42,m+g*2.08+.42,z0,z1,e+.36)
    fronton(m-1.45,m+1.45,5.9,.62,.62);bosse(m,6.1,.2,.17,.18,.06)
    # panneau aux armes, consoles, guirlandes, petit fronton brisé, putti et vase
    for g in(-1,1):bx(m+g*2.0-.42,m+g*2.0+.42,5.9,6.6,.5);bx(m+g*2.0-.48,m+g*2.0+.48,6.6,6.7,.56);bx(m+g*1.62-.2,m+g*1.62+.2,6.6,7.15,.34);guirlande(m+g*.92-.55,m+g*.92+.55,6.98,.22,.13,.02)
    bx(m-1.95,m+1.95,5.9,9.62,.06);bx(m-.22,m+.22,6.5,7.15,.26);bx(m-.28,m+.28,7.12,7.22,.32)
    r=[(m-1.28,9.55),(m+1.28,9.55),(m+1.28,7.75),(m+.95,7.75),(m+.95,7.4),(m+.62,7.4),(m+.62,7.15),(m-.62,7.15),(m-.62,7.4),(m-.95,7.4),(m-.95,7.75),(m-1.28,7.75),(m-1.28,9.55)];ruban(s,r,.04,.2,.17);ruban(s,[(m+(a-m)*.86,8.45+(b-8.45)*.86) for a,b in r],.04,.13,.08)
    bosse(m,8.35,.62,.78,.16,.05);bosse(m,8.35,.42,.55,.18,.17);bosse(m,9.15,.24,.2,.22,.1);bosse(m,7.5,.2,.2,.2,.08)
    for g in(-1,1):
        for k in range(4):bosse(m+g*(.62+.05*k),8.95-.38*k,.17,.2,.14,.06,8)
        for k in range(6):bosse(m+g*1.42,9.05-.2*k,.1,.12,.12,.05,8)
        bx(m+g*1.66-.15,m+g*1.66+.15,7.15,7.75,.4);bx(m+g*1.66-.13,m+g*1.66+.13,7.75,9.3,.26);bosse(m+g*1.66,9.15,.19,.27,.2,.24);bosse(m+g*1.66,8.6,.15,.35,.14,.24,10);bx(m+g*1.66-.2,m+g*1.66+.2,9.3,9.62,.32)
        t=np.linspace(0,3.6*np.pi,34);ruban(s,[(m+g*(2.12+(.3-.022*k)*np.cos(k)),7.45+(.3-.022*k)*np.sin(k)) for k in t][::g],-.02,.2,.07);ruban(s,[(m+g*(1.88+.36*(1-k)**2),7.7+1.5*k) for k in np.linspace(0,1,8)][::g],-.02,.16,.1)
    for z0,z1,e in((9.62,9.76,.3),(9.76,9.92,.42),(9.92,10.02,.5)):
        bx(m-1.9,m+1.9,z0,z1,e)
        for g in(-1,1):bx(m+g*1.66-.4,m+g*1.66+.4,z0,z1,e+.2)
    fronton(m-1.25,m+1.25,10.02,.55,.42,False,.38);c=A+u*m+N*.3;tour(s,'pierre',c,[(.16,G0+10.02),(.2,G0+10.1),(.09,G0+10.22),(.24,G0+10.46),(.27,G0+10.62),(.2,G0+10.68),(.22,G0+10.8),(.12,G0+10.95),(0,G0+11.)],10)
    for g in(-1,1): # putti
        c=A+u*(m+g*1.6)+N*.42
        for sg in(-1,1):boite(s,'pierre',c+u*sg*.075,u,.055,.06,G0+10.02,G0+10.4)
        tour(s,'pierre',c,[(.13,G0+10.36),(.15,G0+10.45),(.13,G0+10.6),(.16,G0+10.75),(.06,G0+10.83)],8);tour(s,'pierre',c,[(.02,G0+10.81),(.1,G0+10.86),(.115,G0+10.94),(.08,G0+11.04),(0,G0+11.07)],8);boite(s,'pierre',c+u*g*.2+N*.03,u,.045,.05,G0+10.5,G0+10.78,True)
    # portes latérales à fronton cintré
    for x in portes:
        bois(x-.6,x+.6,.28,2.82,-.26,-.32)
        for z0,z1 in((.4,.86),(1.02,2.05),(2.2,2.66)):bois(x-.42,x+.42,z0,z1,-.21,-.27,(.075,.032,.021));bois(x-.29,x+.29,z0+.12,z1-.12,-.17,-.22,(.095,.038,.025))
        for g in(-1,1):bx(x+g*.69-.13,x+g*.69+.13,.0,2.78,.1);bx(x+g*.84-.11,x+g*.84+.11,2.35,3.02,.24)
        bx(x-.82,x+.82,2.78,2.98,.1);bx(x-.95,x+.95,3.02,3.3,.14);guirlande(x-.5,x+.5,3.2,.05,.07,.13);bx(x-1.1,x+1.1,3.3,3.44,.36);fronton(x-1.1,x+1.1,3.46,.5,.36,True);bosse(x,3.17,.13,.12,.12,.13);bx(x-.8,x+.8,-.7,.28,.45)
    # ---- étage : attique, pilastres, fenêtre cintrée, oculi, fronton
    e2=-.45;K=A+N*e2;x0,x1=3.7,L-3.4;s.clair=False
    def b2(a,b,z0,z1,e):boite(s,'pierre',K+u*(a+b)/2+N*(e-.02)/2,u,(b-a)/2,(e+.02)/2,G0+z0,G0+z1,True)
    O=[arc(m,1.12,17.1,20.7,0,16)]+[np.c_[x+.42*np.cos(t),21.6+.42*np.sin(t)] for x in(7.35,2*m-7.35) for t in[np.linspace(0,2*np.pi,20,endpoint=False)]]
    pr=np.array([[0,13.2],[L,13.2]]+[(L-a,b) for a,b in((.05,18.6),(.5,19.2),(1.3,19.35),(2.1,19.8),(2.8,20.8),(3.2,22.2),(3.4,23.6))]+[(x1,24.9),(m,28.55),(x0,24.9)]+[(a,b) for a,b in((3.7,23.6),(3.3,22.2),(2.8,20.8),(2.1,19.8),(1.3,19.35),(.5,19.2),(.05,18.6))]);pr[:,1]+=G0
    mur(s,'pierre',K,K+u*L,0,0,[np.c_[np.asarray(q)[:,0],np.asarray(q)[:,1]+G0] for q in O],ep=.45,fond='sombre',dos=True,prof=pr);s.clair=True
    b2(0,L,13.3,13.75,.3);b2(0,L,15.45,15.7,.16)
    for a,b in((4.75,5.8),(8.95,10.0),(2*m-10.,2*m-8.95),(2*m-5.8,2*m-4.75)):
        b2(a-.12,b+.12,13.3,15.45,.3);b2(a-.18,b+.18,15.45,15.7,.38);b2(a,b,15.7,23.5,.2);b2(a-.07,b+.07,15.7,15.9,.28)
        for i,o in enumerate((.05,.1,.16,.2)):b2(a-o*.7,b+o*.7,23.5+.22*i,23.72+.22*i,.2+o)
    for z0,z1,e in((24.38,24.62,.26),(24.62,24.8,.42),(24.8,24.98,.62)):b2(x0,x1,z0,z1,e)
    def r2(p,e1,l):
        q=[(a,b) for a,b in p];ruban(s,q,e2-.02,e2+e1,l)
    r2([(x0-.35,24.95),(m,28.62)],.72,.34);r2([(m,28.62),(x1+.35,24.95)],.72,.34);r2([(x0+.9,25.25),(m,28.15)],.4,.16);r2([(m,28.15),(x1-.9,25.25)],.4,.16)
    t=np.linspace(0,2*np.pi,25);r2([(m+.72*np.cos(k),26.5+.72*np.sin(k)) for k in t],.16,.12);bosse(m,26.5,.5,.5,.2,e2);[bosse(m+.62*np.cos(k),26.5+.62*np.sin(k),.1,.1,.14,e2,6) for k in t[:-1:2]]
    r2([(m-1.3,17.),(m-1.3,20.7)]+[(m-1.3*np.cos(k),20.7+1.3*np.sin(k)) for k in np.linspace(0,np.pi,17)][1:]+[(m+1.3,17.)],.14,.3);b2(m-1.6,m+1.6,16.8,17.05,.3)
    for k in(-.56,0,.56):boite(s,'pierre',K+u*(m+k)-N*.33,u,.03,.03,G0+17.1,G0+21.7 if k==0 else G0+21.5)
    for z in(18.,18.9,19.8,20.7):boite(s,'pierre',K+u*m-N*.33,u,1.1,.03,G0+z-.03,G0+z+.03,True)
    for x in(7.35,2*m-7.35):
        r2([(x+.56*np.cos(k),21.6+.56*np.sin(k)) for k in t],.14,.2);r2([(x-1.05,23.3),(x+1.05,23.3),(x+1.05,19.9),(x-1.05,19.9),(x-1.05,23.3)],.07,.12);guirlande(x-.75,x+.75,18.75,.35,.17,e2);[bosse(x+g*.78,18.8,.2,.22,.18,e2) for g in(-1,1)]
    for g,o in((1,0),(-1,L)):r2([(o+g*a,b) for a,b in((.05,18.6),(.5,19.15),(1.3,19.35),(2.1,19.8),(2.8,20.8),(3.25,22.2),(3.55,23.6))][::g],.3,.26);t2=np.linspace(0,3*np.pi,26);r2([(o+g*(1.45+(.5-.04*k)*np.cos(k)),18.2+(.5-.04*k)*np.sin(k)) for k in t2][::g],.16,.12)
    s.clair=False
    # ---- corps : nef, chapelles et contreforts, transept (LiDAR)
    W=lambda x,d,z:[*(A+u*x-N*d),z];q=lambda *p:s.quad('pierre',list(p));H=35.0;
    def pan(p):
        p=np.array(p,float);k=np.cross(p[1]-p[0],p[2]-p[0]);p=p if k[2]>0 else p[::-1];s.add('toit',p,[[0,1,2],[0,2,3]] if len(p)==4 else [[0,1,2]],p[:,:2])
    a,b,d0,d1,d2=4.75,18.75,.5,33.6,39.2
    for x,g in((a,-1),(b,1)):
        for Q in([W(x,d0,33.),W(x,d2,33.),W(x,d2,41.4),W(x,d0,41.4)],):s.quad('pierre',Q);s.quad('pierre',Q[::-1])
        pan([W(x+g*.35,d0,41.3),W(x+g*.35,d2,41.3),W((a+b)/2,d2,44.3),W((a+b)/2,d0,44.3)])
        o=0. if g<0 else L;sg=1 if g>0 else -1
        for Q in([W(o,.0,17.6),W(o,d2,17.6),W(o,d2,H-.7),W(o,.0,H-.7)],):s.quad('pierre',Q);s.quad('pierre',Q[::-1])
        pan([W(o+g*.2,d0,H-.75),W(o+g*.2,d1,H-.75),W(x,d1,H+.5),W(x,d0,H+.5)])
        for k in range(6):
            d=1.2+k*5.95 if k else 1.;Q=[[W(o,d+t,H-1.2),W(x,d+t,H-1.2),W(x,d+t,40.4),W(o,d+t,H+.6+(2.2 if k else 3.))] for t in(0,.9)]
            for f in Q:s.quad('pierre',f);s.quad('pierre',f[::-1])
            f=[Q[0][3],Q[1][3],Q[1][2],Q[0][2]];s.quad('pierre',f);s.quad('pierre',f[::-1]);f=[W(o,d,H-1.2),W(o,d+.9,H-1.2),Q[1][3],Q[0][3]];s.quad('pierre',f);s.quad('pierre',f[::-1])
            if g>0:boite(s,'pierre',A+u*(o+.12)-N*(d+.45),N,.5,.16,17.6,H-.75) # chaîne au droit de chaque contrefort
        boite(s,'pierre',A+u*(o+g*.1)-N*(d1/2),N,d1/2,.22,H-1.05,H-.72,True)
        for z0,z1 in((33.,41.5),):
            for Q in([W(o,d1,z0),W(x,d1,z0),W(x,d1,z1),W(o,d1,z1)],[W(o,d1,17.6),W(o,d2,17.6),W(o,d2,z1),W(o,d1,z1)]):s.quad('pierre',Q);s.quad('pierre',Q[::-1])
        pan([W(o,d1,41.45),W(o,d2,41.45),W(x,d2,42.2),W(x,d1,42.2)])
    Q=[W(0,d2,17.6),W(L,d2,17.6),W(L,d2,41.45),W(b,d2,41.45),W((a+b)/2,d2,44.3),W(a,d2,41.45),W(0,d2,41.45)];s.tri('pierre',np.array(Q),[[0,1,2],[0,2,6],[6,2,4],[0,2,1],[0,6,2],[6,4,2]])
    c=A+u*((a+b)/2)-N*(d2);R=6.1;t=np.linspace(-np.pi/2,np.pi/2,7);V=[c-N*R*np.cos(k)*1.35+u*R*np.sin(k) for k in t]
    for p,r in zip(V[:-1],V[1:]):Q=[[*p,17.6],[*r,17.6],[*r,41.],[*p,41.]];s.quad('pierre',Q);s.quad('pierre',Q[::-1]);pan([[*p,41.],[*r,41.],[*c,43.6]])
    print('musée lapidaire :',sum(s.ntri().values())-n0,'triangles')
