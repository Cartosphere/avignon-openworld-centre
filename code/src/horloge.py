"""Façades monumentales. Place de l'Horloge : hôtel de ville (Joffroy et Feuchère, 1845-1856) et Opéra (Feuchère et Charpentier, 1847).
Implantation, largeurs et hauteurs : BD TOPO et LiDAR HD (mairie : corniche 43,6 m, fronton 45,8 m ; Opéra : fronton 46 m).
Ordonnance : photos, référence visuelle seulement."""
import numpy as np
from prim import *
from stpierre import ruban
LEGER=False
TX={'A':[[(0,0),(.5,1),(1,0)],[(.2,.4),(.8,.4)]],'D':[[(0,0),(0,1),(.6,1),(1,.7),(1,.3),(.6,0),(0,0)]],'E':[[(1,0),(0,0),(0,1),(1,1)],[(0,.5),(.8,.5)]],'H':[[(0,0),(0,1)],[(1,0),(1,1)],[(0,.5),(1,.5)]],'I':[[(.5,0),(.5,1)]],'L':[[(0,1),(0,0),(1,0)]],'O':[[(.3,0),(0,.3),(0,.7),(.3,1),(.7,1),(1,.7),(1,.3),(.7,0),(.3,0)]],'R':[[(0,0),(0,1),(.8,1),(1,.8),(.8,.5),(0,.5)],[(.5,.5),(1,0)]],'T':[[(.5,0),(.5,1)],[(0,1),(1,1)]],'V':[[(0,1),(.5,0),(1,1)]],' ':[]}
class Fa:
    """façade plane : s de gauche à droite, z depuis le sol, e saillie"""
    def __init__(f,S,a,c,g,vit):f.S=S;f.a=np.asarray(a,float);f.c=np.asarray(c,float);f.L=np.hypot(*(f.c-f.a));f.u=(f.c-f.a)/f.L;f.N=np.array([f.u[1],-f.u[0]]);f.g=g;f.v=vit;f.an=float(np.arctan2(f.N[1],f.N[0]))
    def P(f,s,z,e=0.):return [*(f.a+f.u*s+f.N*e),f.g+z]
    def q(f,s,e=0.):return f.a+f.u*s+f.N*e
    def b(f,s0,s1,z0,z1,e0,e1,m='pierre'):boite(f.S,m,f.q((s0+s1)/2,(e0+e1)/2),f.u,(s1-s0)/2,(e1-e0)/2,f.g+z0,f.g+z1,True)
    def mur(f,s0,s1,z0,z1,ouv=(),e=0.,ep=.35,fond=None,prof=None):mur(f.S,'pierre',f.q(s0,e),f.q(s1,e),f.g+z0,f.g+z1,[np.asarray(o)-[s0,0]+[0,f.g] for o in ouv],ep,fond,prof=None if prof is None else np.asarray(prof)-[s0,0]+[0,f.g])
    def plat(f,s0,s1,z0,z1,e,col):
        """petit aplat peint, visible des deux côtés"""
        Q=np.array([f.P(s0,z0,e),f.P(s1,z0,e),f.P(s1,z1,e),f.P(s0,z1,e)]);f.peint(Q,col);f.peint(Q[::-1],col)
    def peint(f,Q,col):f.S.add('enduit' if f.v else 'proc0',Q,[[0,1,2],[0,2,3]],np.tile([.005,.004],(4,1)),np.repeat([col],4,0))
    def baie(f,s,z0,z1,w,e=0.,cintre=False,bois=False):
        """vitrage et menuiserie en retrait"""
        top=z1+w if cintre else z1
        if f.v and not cintre:f.v('vitre_b' if bois else 'vitre',f.q(s,e-.26),f.g+z0,f.an,(1,2*w,z1-z0));f.v('fen_c',f.q(s,e-.24),f.g+z0,f.an,(1,2*w,z1-z0),(.86,.84,.79));return
        g=arc(s,w,z0,z1,0,12) if cintre else np.array([[s-w,z0],[s+w,z0],[s+w,z1],[s-w,z1]]);V=np.array([f.P(x,z,e-.27) for x,z in g]);f.S.tri('sombre',V,[[0,i,i+1] for i in range(1,len(g)-1)])
        for p in([(s,z0),(s,top)],[(s-w,z0+.05),(s+w,z0+.05)],[(s-w+.05,z0),(s-w+.05,z1)],[(s+w-.05,z0),(s+w-.05,z1)],[(s-w,z1),(s+w,z1)],*([[(s-w,z0+(z1-z0)*k),(s+w,z0+(z1-z0)*k)] for k in(.33,.66)])):ruban(f.S,f.P,p,e-.27,e-.2,.075)
        if cintre:ruban(f.S,f.P,[tuple(x) for x in arc(s,w-.05,z1,z1,0,12)],e-.27,e-.2,.09)
    def cadre(f,s,z0,z1,w,e=0.,l=.2,d=.1,cintre=False):
        p=[(s-w-l/2,z0),(s-w-l/2,z1)]+([tuple(x) for x in arc(s,w+l/2,z1,z1,0,12)[::-1]] if cintre else [(s-w-l/2,z1+l/2)])+([] if cintre else [(s+w+l/2,z1+l/2)])+[(s+w+l/2,z1),(s+w+l/2,z0)];ruban(f.S,f.P,p,e-.02,e+d,l)
        if cintre:f.b(s-.14,s+.14,z1+w-.05,z1+w+.42,e,e+d+.08)
    def fronton(f,s,w,z,h,e=0.,d=.3,plein=.12):
        """fronton triangulaire : base, rampants, tympan"""
        f.b(s-w,s+w,z,z+plein,e,e+d);V=[f.P(s-w+.06,z+plein,e+d*.35),f.P(s+w-.06,z+plein,e+d*.35),f.P(s,z+h-.04,e+d*.35)];f.S.tri('pierre',V,[[0,1,2]]);ruban(f.S,f.P,[(s-w,z+plein*1.4),(s,z+h)],e,e+d,plein*1.2);ruban(f.S,f.P,[(s,z+h),(s+w,z+plein*1.4)],e,e+d,plein*1.2)
    def cintre(f,s,w,z,h,e=0.,d=.3):
        t=np.linspace(-1,1,11);f.b(s-w,s+w,z,z+.12,e,e+d);ruban(f.S,f.P,[(s+w*x,z+.12+h*(1-x*x)) for x in t],e,e+d,.13)
    def colonne(f,s,e,r,z0,z1,cannel=True):
        c=f.q(s,e);h=r*2.1;n=10 if LEGER else 20;boite(f.S,'pierre',c,f.u,r*1.4,r*1.4,f.g+z0,f.g+z0+r*.45);tour(f.S,'pierre',c,[(r*1.32,f.g+z0+r*.45),(r*1.32,f.g+z0+r*.7),(r*1.05,f.g+z0+r*.95),(r,f.g+z0+r*1.1),(r,f.g+z0+(z1-z0)*.35),(r*.86,f.g+z1-h),(r*.98,f.g+z1-h),(r*.9,f.g+z1-h+.06),(r*1.0,f.g+z1-h*.55),(r*1.36,f.g+z1-h*.18)],n)
        if not LEGER:
            for k in range(8): # feuilles d'acanthe
                t=k*np.pi/4;d=np.array([np.cos(t),np.sin(t)])
                for zz,rr in((.78,1.02),(.45,1.14)):boite(f.S,'pierre',c+d*r*rr,np.array([-d[1],d[0]]),r*.22,r*.12,f.g+z1-h*zz-.02,f.g+z1-h*zz+h*.3,True)
        boite(f.S,'pierre',c,f.u,r*1.42,r*1.42,f.g+z1-h*.18,f.g+z1,True)
    def pilastre(f,s,w,z0,z1,e=0.,d=.14):
        f.b(s-w*1.2,s+w*1.2,z0,z0+.28,e,e+d+.06);f.b(s-w,s+w,z0+.28,z1-w*1.8,e,e+d);h=w*1.8
        for k,(x,y) in enumerate(((1.05,.04),(1.18,.1),(1.36,.18))):f.b(s-w*x,s+w*x,z1-h+k*h/3,z1-h+(k+1)*h/3-(.03 if k<2 else 0),e,e+d+y)
        if not LEGER:
            for k in(-.5,0,.5):f.b(s+w*k-.035,s+w*k+.035,z0+.5,z1-h-.2,e+d-.01,e+d+.025)
    def corniche(f,s0,s1,z,e,pas=.6,b=.62,h=.5):
        """architrave, denticules et larmier ; z = dessous de la corniche"""
        f.b(s0,s1,z,z+h*.28,e,e+b*.35);f.b(s0-.05,s1+.05,z+h*.55,z+h*.8,e,e+b*.9);f.b(s0-.1,s1+.1,z+h*.8,z+h,e,e+b)
        if not LEGER:
            n=max(1,int((s1-s0)/pas))
            for k in range(n):x=s0+(k+.5)*(s1-s0)/n;f.b(x-.1,x+.1,z+h*.28,z+h*.55,e,e+b*.8)
    def balustrade(f,s0,s1,z,e,h=.95):
        f.b(s0,s1,z,z+.16,e-.16,e+.16);f.b(s0,s1,z+h-.16,z+h,e-.18,e+.18);n=max(1,int((s1-s0)/(.5 if LEGER else .27)))
        for k in range(n):
            c=f.q(s0+(k+.5)*(s1-s0)/n,e)
            if LEGER:boite(f.S,'pierre',c,f.u,.07,.07,f.g+z+.16,f.g+z+h-.16)
            else:tour(f.S,'pierre',c,[(.06,f.g+z+.16),(.095,f.g+z+.3),(.05,f.g+z+.55),(.075,f.g+z+h-.16)],7)
    def texte(f,t,s,z,h,e,l=.05,col=(.22,.30,.28)):
        w=h*.62;p=h*.86;x=s-(len(t)*p-(p-w))/2
        for ch in t:
            for g in TX[ch]:
                q=np.array(g)*[w,h]+[x,z]
                for A,B in zip(q[:-1],q[1:]):d=(B-A)/max(np.hypot(*(B-A)),1e-6);n=np.array([-d[1],d[0]])*l/2;A=A-d*l*.3;B=B+d*l*.3;f.peint(np.array([f.P(*v,e) for v in(A-n,B-n,B+n,A+n)]),col)
            x+=p
    def marches(f,s0,s1,n,h,g,e0):
        """emmarchement : n marches de hauteur h et giron g, la plus haute contre e0"""
        for k in range(n):f.b(s0,s1,-.5,h*(n-k),e0,e0+g*(k+1))
def mairie(S,vit):
    f=Fa(S,(-58.72,-267.),(-59.5,-219.3),23.6,vit);L=f.L;m=L/2;X=[2.05+3.5*i for i in range(5)];X=X+[L-x for x in X]
    O=[]
    for s in X:O+=[arc(s,.74,1.9,4.05,0,12),np.array([[s-.55,6.5],[s+.55,6.5],[s+.55,8.2],[s-.55,8.2]]),np.array([[s-.66,11.5],[s+.66,11.5],[s+.66,14.3],[s-.66,14.3]])]
    f.mur(0,L,-.8,20.,O+[arc(m,1.55,.36,4.5,0,16),arc(m,1.05,10.6,14.3,0,14)])
    for s in X:
        f.baie(s,1.9,4.05,.74,cintre=True);f.cadre(s,1.9,4.05,.74,cintre=True,l=.24,d=.09);f.b(s-1.05,s+1.05,1.68,1.88,0,.2)
        f.baie(s,6.5,8.2,.55);f.cadre(s,6.5,8.2,.55,l=.16,d=.07);f.b(s-1.1,s+1.1,6.16,6.42,0,.36)
        for g in(-1,1):f.b(s+g*.9-.1,s+g*.9+.1,5.62,6.16,0,.24)
        f.baie(s,11.5,14.3,.66);f.cadre(s,11.5,14.3,.66,l=.2,d=.1);f.b(s-.95,s+.95,11.26,11.48,0,.2);f.fronton(s,1.12,14.62,.62,d=.32)
        for g in(-1,1): # drapeaux des croisées
            t=np.radians(24*g);p=np.array([s+g*.12,6.6]);w=.27;h=1.0;d=np.array([np.sin(t),np.cos(t)]);n=np.array([d[1],-d[0]])*g
            for k,cc in enumerate(((.05,.10,.42),(.92,.92,.92),(.78,.06,.09))):
                A=p+d*.35+n*w*k*.9;Q=np.array([f.P(*v,.30+.04*k) for v in(A,A+n*w*.9,A+n*w*.9+d*h*.7,A+d*h*.7)]);f.peint(Q,cc);f.peint(Q[::-1],cc)
    # refends du rez-de-chaussée et de l'entresol
    if not LEGER:
        for z in np.arange(1.45,9.5,.52):
            x=.02
            for s in sorted(X+[m]):
                w=(1.02 if 1.9-.4<z<5.1 else .8 if 5.4<z<8.5 else 0) if s!=m else 5.6
                if w==0:continue
                if s-w-x>.2:f.b(x,s-w,z+.03,z+.49,0,.045)
                x=s+w
            if L-x>.2:f.b(x,L-.02,z+.03,z+.49,0,.045)
    f.b(0,L,-.6,1.35,0,.16);f.b(0,L,1.35,1.45,0,.22);f.b(0,L,9.7,9.95,0,.22);f.corniche(0,L,9.95,0,.5,.45,.45);f.b(0,L,10.4,11.05,0,.12)
    P=[.45]+[X[i]+1.75 for i in range(4)];P=P+[L-x for x in P]
    for s in P:f.pilastre(s,.33,11.05,17.35)
    for a_,b_ in((0,m-5.5),(m+5.5,L)):f.b(a_,b_,17.35,17.9,0,.16);f.b(a_,b_,17.9,18.7,0,.08);f.corniche(a_,b_,18.7,0,.62,.85,1.2)
    # portique : colonnes jumelées, balcon, second ordre, fronton à l'horloge
    f.marches(m-6.,m+6.,2,.17,.42,3.3);f.b(m-6.,m+6.,-.5,.34,0,3.3);cs=(m-4.75,m-2.95,m+2.95,m+4.75)
    for g in(-1,1):
        f.b(m+g*3.85-1.75,m+g*3.85+1.75,.34,1.0,1.7,3.15);f.b(m+g*3.85-1.8,m+g*3.85+1.8,.9,1.05,1.65,3.2)
        for s in(2.95,4.75):f.pilastre(m+g*s,.42,1.05,8.1);f.b(m+g*s-.5,m+g*s+.5,.34,1.05,0,.3)
    for s in cs:f.colonne(s,2.42,.43,1.05,8.1)
    f.b(m-5.45,m+5.45,8.1,8.55,0,3.0);f.b(m-5.4,m+5.4,8.55,9.3,0,2.92);f.corniche(m-5.45,m+5.45,9.3,2.9,.5,.4,.6);f.b(m-5.45,m+5.45,9.3,9.9,0,2.92);f.texte('HOTEL DE VILLE',m,8.68,.5,2.945,.075)
    for g in(-1,1):f.b(m+g*3.85-1.5,m+g*3.85+1.5,9.9,10.95,2.45,3.05);f.b(m+g*5.2-.2,m+g*5.2+.2,9.9,10.9,0,2.5)
    f.balustrade(m-2.35,m+2.35,9.9,2.75,1.0);f.cadre(m,.36,4.5,1.55,l=.42,d=.2,cintre=True);f.cadre(m,10.6,14.3,1.05,l=.3,d=.16,cintre=True);f.baie(m,10.6,14.3,1.05,cintre=True)
    d=arc(m,1.55,.36,4.5,0,16);S.tri('sombre',np.array([f.P(x,z,-.3) for x,z in d]),[[0,i,i+1] for i in range(1,len(d)-1)])
    if vit:vit('porte_c',f.q(m,-.27),f.g+.36,f.an,(1,3.1,4.15),(.30,.13,.06))
    for s in(m-1.9,m+1.9):f.pilastre(s,.2,10.95,14.2)
    for s in cs:f.b(s-.55,s+.55,10.4,11.05,0,1.35);f.colonne(s,.75,.36,11.05,17.35)
    for g in(-1,1):f.b(m+g*3.85-1.55,m+g*3.85+1.55,17.35,18.7,0,1.3);f.corniche(m+g*3.85-1.6,m+g*3.85+1.6,18.7,1.25,.55,.8,1.2);f.b(m+g*3.85-1.6,m+g*3.85+1.6,18.7,19.9,0,1.26)
    f.b(m-2.3,m+2.3,17.35,18.7,0,.5);f.corniche(m-2.4,m+2.4,18.7,.45,.55,.8,1.2);f.b(m-2.4,m+2.4,18.7,19.9,0,.46);f.fronton(m,5.75,19.9,2.35,.0,1.9,.26)
    R=[f.P(m-5.75,20.2,1.9),f.P(m,22.3,1.9),f.P(m,22.3,-3.5),f.P(m-5.75,20.2,-3.5)];S.quad('tuile',R);S.quad('tuile',[f.P(m,22.3,1.9),f.P(m+5.75,20.2,1.9),f.P(m+5.75,20.2,-3.5),f.P(m,22.3,-3.5)]);S.tri('pierre',np.array([f.P(m-5.75,19.9,-3.5),f.P(m,22.3,-3.5),f.P(m+5.75,19.9,-3.5)]),[[0,1,2]])
    t=np.linspace(0,2*np.pi,25)[:-1];V=np.array([f.P(m,21.05,.98)]+[f.P(m+.52*np.cos(v),21.05+.52*np.sin(v),.98) for v in t]);F=[[0,i+1,(i+1)%24+1] for i in range(24)];S.add('enduit' if vit else 'proc0',V,F,np.tile([.005,.004],(25,1)),np.repeat([(.93,.92,.86)],25,0));ruban(S,f.P,[(m+.6*np.cos(v),21.05+.6*np.sin(v)) for v in np.r_[t,0]],.7,1.12,.16)
    for a_,l_ in((62,.42),(150,.28)):v=np.radians(a_);A=np.array([m,21.05]);B=A+l_*np.array([np.cos(v),np.sin(v)]);n=np.array([-np.sin(v),np.cos(v)])*.03;f.peint(np.array([f.P(*x,1.) for x in(A-n,B-n,B+n,A+n)]),(.08,.08,.09))
    # drapeaux du balcon
    for dx,cs_ in((-1.0,((.0,.12,.5),)),(0.,((.05,.10,.42),(.92,.92,.92),(.78,.06,.09))),(1.0,((.88,.68,.05),(.72,.05,.06),(.88,.68,.05),(.72,.05,.06),(.88,.68,.05)))):
        p0=np.array(f.P(m+dx,10.7,2.9));p1=np.array(f.P(m+dx*1.5,14.,4.3));d=(p1-p0)/np.linalg.norm(p1-p0);x=np.array([*f.u*.03,0]);S.quad('sombre',[p0-x,p0+x,p1+x,p1-x]);S.quad('sombre',[p1-x,p1+x,p0+x,p0-x]);n=len(cs_);A=p1-d*1.7
        for k,cc in enumerate(cs_):o=np.array([*(f.u*.38*k*3/n),-.10*k*3/n]);w=np.array([*(f.u*.38*3/n),-.10*3/n]);Q=np.array([A+o,A+o+w,A+o+w+d*1.55,A+o+d*1.55]);f.peint(Q,cc);f.peint(Q[::-1],cc)
def statue(f,s,e,z):
    """figure assise, drapée (Molière, Corneille)"""
    c=f.q(s,e);g=f.g+z;S=f.S;boite(S,'pierre',c-f.N*.12,f.u,.5,.52,g,g+.75);boite(S,'pierre',c-f.N*.55,f.u,.5,.12,g+.75,g+1.55);n=8 if LEGER else 14
    tour(S,'pierre',c-f.N*.2,[(.44,g+.7),(.40,g+1.1),(.44,g+1.5),(.2,g+1.72),(.13,g+1.78),(.2,g+1.92),(.21,g+2.05),(.13,g+2.2),(0,g+2.24)],n)
    for k in(-.2,.2):boite(S,'pierre',c+f.u*k+f.N*.2,f.u,.17,.42,g+.68,g+.95,True);tour(S,'pierre',c+f.u*k+f.N*.52,[(.22,g),(.16,g+.5),(.18,g+.9),(0,g+.97)],n);boite(S,'pierre',c+f.u*k*2.3-f.N*.05,f.u,.1,.3,g+1.0,g+1.2,True)
def opera(S,vit):
    f=Fa(S,(-60.9,-206.5),(-60.9,-184.2),25.2,vit);L=f.L;m=L/2;w0=4.95;R_=4.05
    for k in(0,1): # ailes
        s=2.45 if k==0 else L-2.45;s0,s1=(0,w0+.2) if k==0 else (L-w0-.2,L);f.mur(s0,s1,-.8,15.2,[np.array([[s-.6,2.],[s+.6,2.],[s+.6,4.7],[s-.6,4.7]]),np.array([[s-.6,9.7],[s+.6,9.7],[s+.6,12.2],[s-.6,12.2]])])
        for z0,z1 in((2.,4.7),(9.7,12.2)):f.baie(s,z0,z1,.6);f.cadre(s,z0,z1,.6,l=.2,d=.1);f.b(s-1.,s+1.,z0-.25,z0-.02,0,.22);[f.b(s+g*.92-.09,s+g*.92+.09,z1-.4,z1+.22,0,.22) for g in(-1,1)]
        f.fronton(s,1.2,4.95,.66,d=.36);f.cintre(s,1.2,12.45,.42,d=.34);f.b(s0,s1,-.6,1.3,0,.2);f.b(s0,s1,1.3,1.42,0,.28)
        for x in(.42,4.4):x=x if k==0 else L-x;f.pilastre(x,.36,1.42,6.5);f.pilastre(x,.33,9.0,13.3)
        f.b(s0,s1,6.5,7.6,0,.12);f.corniche(s0,s1,7.6,0,.5,.5,.55);f.b(s0,s1,8.15,9.,0,.14);f.b(s0,s1,13.3,14.4,0,.12);f.corniche(s0,s1,14.4,0,.5,.6,.65);f.b(s0,s1,15.05,15.7,-.3,.1)
    # retours latéraux de l'avant-corps
    s0,s1=w0,L-w0;sl=1.1
    f.b(s0-.05,s1+.05,-.6,sl,-.2,4.15);f.marches(m-4.3,m+4.3,6,.183,.32,4.1)
    for g in(-1,1):
        x=m+g*(m-w0-.95);f.b(x-.98,x+.98,sl,6.5,-.1,2.9);f.b(x-1.05,x+1.05,sl,sl+.75,2.4,4.25)
        for d in(-.52,.52):f.colonne(x+d,3.62,.36,sl+.75,6.5);f.pilastre(x+d,.32,sl+.75,6.5,2.9)
        f.b(x-1.1,x+1.1,-.6,1.55,4.15,6.35);f.b(x-1.17,x+1.17,1.4,1.6,4.1,6.42);statue(f,x,5.3,1.6)
        # second ordre et amortissements
        f.b(x-1.02,x+1.02,8.15,9.3,1.,3.75);f.b(x-1.,x+1.,9.3,13.3,-.1,2.2)
        for d in(-.5,.5):f.colonne(x+d,2.95,.31,9.3,13.3)
        f.b(x-1.,x+1.,13.3,14.3,0,3.4);f.corniche(x-1.,x+1.,14.3,3.35,.5,.45,.55);f.b(x-1.,x+1.,14.3,14.85,0,3.36);f.b(x-.72,x+.72,14.85,15.5,1.7,3.2);f.cintre(x,.72,15.5,.42,1.7,1.5)
    A=[];i0,i1=w0+1.95,L-w0-1.95;p=(i1-i0)/3;r=p/2-.24 # arcades sur colonnes
    pr=[[i0,5.0]]
    for k in range(3):c=i0+(k+.5)*p;pr+=[[c-r*np.cos(t),4.75+r*np.sin(t)] for t in np.linspace(0,np.pi,13)]
    pr+=[[i1,5.0],[i1,6.5],[i0,6.5]];pr=[q for i,q in enumerate(pr) if i==0 or np.hypot(*np.subtract(q,pr[i-1]))>1e-3];f.mur(i0,i1,0,0,e=3.35,prof=pr);f.mur(i0,i1,0,0,e=2.75,prof=pr);[S.quad('pierre',[f.P(*b_,3.35),f.P(*a_,3.35),f.P(*a_,2.75),f.P(*b_,2.75)]) for a_,b_ in zip(pr[:-3],pr[1:-2])]
    for k in range(3):
        c=i0+(k+.5)*p;ruban(S,f.P,[(c-(r+.1)*np.cos(t),4.75+(r+.1)*np.sin(t)) for t in np.linspace(0,np.pi,13)],3.33,3.45,.2)
        g=np.array([[c-1.05,sl],[c+1.05,sl],[c+1.05,5.2],[c-1.05,5.2]]);S.tri('sombre',np.array([f.P(*v,.06) for v in g]),[[0,1,2],[0,2,3]])
        for q in([(c-1.05,sl),(c-1.05,5.2),(c+1.05,5.2),(c+1.05,sl)],[(c,sl),(c,5.2)],[(c-1.05,3.6),(c+1.05,3.6)]):ruban(S,f.P,q,.05,.16,.11)
    for k in range(4):f.colonne(i0+k*p if 0<k<3 else (i0+.12 if k==0 else i1-.12),3.05,.27,sl,4.78)
    f.mur(i0-.1,i1+.1,sl,6.5,e=0.);f.b(s0,s1,6.5,7.55,-.1,3.95);f.corniche(s0,s1,7.55,3.9,.5,.5,.6);f.b(s0,s1,7.55,8.15,-.1,3.92);f.balustrade(i0-.1,i1+.1,8.15,3.55,1.05)
    # grand arc de la loggia
    E=1.55;h1=18.;f.mur(s0,s1,8.1,h1,[arc(m,R_,8.2,13.1,0,28)],e=E,ep=1.7);f.mur(m-R_-.2,m+R_+.2,8.1,h1-.4,[arc(m,.88,8.45,11.6,0,12)]+[np.array([[m+g-.62,9.1],[m+g+.62,9.1],[m+g+.62,11.5],[m+g-.62,11.5]]) for g in(-2.35,2.35)],e=-.12)
    f.baie(m,8.45,11.6,.88,-.12,cintre=True);f.cadre(m,8.45,11.6,.88,-.12,.22,.12,cintre=True)
    for g in(-2.35,2.35):f.baie(m+g,9.1,11.5,.62,-.12);f.cadre(m+g,9.1,11.5,.62,-.12,.16,.1)
    for g in(-3.45,-1.3,1.3,3.45):f.colonne(m+g,.12,.17,8.2,11.65)
    f.b(m-3.75,m-1.05,11.65,12.15,-.12,.35);f.b(m+1.05,m+3.75,11.65,12.15,-.12,.35)
    for l_,e_,rr in((.42,.16,.22),(.12,.22,.5),(.14,.1,.82)):ruban(S,f.P,[(m-R_-rr,9.4 if rr<.6 else 13.1)]+[(m-(R_+rr)*np.cos(t),13.1+(R_+rr)*np.sin(t)) for t in np.linspace(0,np.pi,29)]+[(m+R_+rr,9.4 if rr<.6 else 13.1)],E-.02,E+e_,l_)
    if not LEGER: # caissons de l'intrados
        for t in np.linspace(.14,np.pi-.14,13):
            c_=np.array([m-(R_-.05)*np.cos(t),13.1+(R_-.05)*np.sin(t)]);n=np.array([np.sin(t),np.cos(t)])*.3
            for e_ in(.35,1.05):ruban(S,f.P,[tuple(c_-n),tuple(c_+n)],e_-.05,e_+.05,.09)
    f.b(m-1.55,m+1.55,13.35,14.5,-.12,.3);f.b(m-1.75,m+1.75,14.5,14.68,-.12,.45);f.texte('THEATRE',m,13.65,.5,.315,.085);f.cintre(m,1.5,14.68,.75,-.1,.4)
    for g in(-1,1): # médaillons et Renommées
        c_=(m+g*2.75,13.35);ruban(S,f.P,[(c_[0]+.52*np.cos(v),c_[1]+.52*np.sin(v)) for v in np.linspace(0,2*np.pi,15)],-.12,.06,.16);tour(S,'pierre',f.q(c_[0],0),[(.12,f.g+c_[1]-.35),(.3,f.g+c_[1]-.1),(.17,f.g+c_[1]+.05),(.2,f.g+c_[1]+.25),(0,f.g+c_[1]+.4)],8)
        for k,(a_,b_) in enumerate(((.62,.0),(.95,.35),(1.3,.55),(.8,.9))):c=f.q(m+g*(R_+1.62-a_*.6),E);boite(S,'pierre',c+f.N*.08,f.u,.34-.04*k,.13,f.g+15.6+b_,f.g+16.1+b_,True)
    f.b(s0,s1,h1-.4,h1,E-.05,E+.2);f.b(s0,s1,h1,h1+.35,-.2,E+.1);f.corniche(s0,s1,h1+.35,E+.05,.55,.55,.5);z=h1+.75;f.fronton(m,(s1-s0)/2+.25,z,2.1,E-.2,.95,.24)
    for g,(a_,b_) in enumerate(((-2.6,.35),(-1.5,.6),(-.5,.95),(.5,.95),(1.5,.6),(2.6,.35))):tour(S,'pierre',f.q(m+a_,E+.2),[(.3,f.g+z+.25),(.26,f.g+z+.25+b_*.6),(.12,f.g+z+.25+b_*.85),(0,f.g+z+.3+b_)],7)
    # combles de l'avant-corps
    hb=8.;zt=z+2.1
    for g,(x0,x1,z0_,z1_) in enumerate(((s0-.25,m,z+.25,zt),(m,s1+.25,zt,z+.25))):S.quad('tuile',[f.P(x0,z0_,E+.7),f.P(x1,z1_,E+.7),f.P(x1,z1_,-hb),f.P(x0,z0_,-hb)])
    for x,g in((s0,-1),(s1,1)):Q=[f.P(x,8.1,E),f.P(x,8.1,-hb),f.P(x,z+.3,-hb),f.P(x,z+.3,E)];S.quad('pierre',Q if np.cross(np.subtract(Q[1],Q[0]),np.subtract(Q[2],Q[0]))[:2]@f.u*g>0 else Q[::-1])
    V=np.array([f.P(s0,z,-hb),f.P(s1,z,-hb),f.P(m,zt,-hb)]);S.tri('pierre',V,[[0,2,1]]);S.quad('pierre',[f.P(s1,14,-hb),f.P(s0,14,-hb),f.P(s0,z,-hb),f.P(s1,z,-hb)])
def verre(f,g,e):
    V=np.array([f.P(x,z,e) for x,z in g]);f.S.tri('sombre',V,[[0,i,i+1] for i in range(1,len(g)-1)])
def petit_palais(S,vit,sol,M):
    """Petit Palais : deux rangs de croisées de pierre, porte, gargouilles, merlons (relevé sur photo)"""
    a,c=(-23.3,108.2),(11.5,122.2);f=Fa(S,a,c,0,vit);z=np.asarray(sol(*np.array([f.q(s,2.) for s in np.linspace(1,f.L-1,9)]).T));f.g=g=float(np.median(z));T=51.-g;k=T/16.6;X=[2.5,7.,10.6,15.,19.5,24.1,28.6,31.7,35.];R=[(x,5.7*k,9.1*k,.86) for x in X]+[(x,11.3*k,13.9*k,.8) for x in X];sm=[(7.1,2.9),(11.3,2.9),(13.8,2.9),(19.,2.9),(29.5,2.9)];p=23.9
    q=lambda s,z0,z1,w:np.array([[s-w,z0],[s+w,z0],[s+w,z1],[s-w,z1]]);f.mur(0,f.L,min(-1.,float(z.min())-g-1.5),T,[q(*r) for r in R]+[q(s,z_,z_+.75,.38) for s,z_ in sm]+[q(p,.05,3.3,1.05)],ep=.55)
    for s,z0,z1,w in R:
        verre(f,q(s,z0,z1,w),-.5);h=z0+(z1-z0)*.6;f.b(s-.08,s+.08,z0,z1,-.42,-.2);f.b(s-w,s+w,h-.08,h+.08,-.42,-.2);f.b(s-w-.16,s+w+.16,z0-.2,z0,-.1,.14);f.b(s-w-.24,s+w+.24,z1+.14,z1+.28,-.05,.16)
        for d in(-1,1):f.b(s+d*(w+.17)-.07,s+d*(w+.17)+.07,z1-.35,z1+.14,-.05,.12);[f.b(s+d*w/2-.02,s+d*w/2+.02,z0,z1,-.48,-.42) for _ in(0,)]
    for s,z_ in sm:verre(f,q(s,z_,z_+.75,.38),-.5);f.b(s-.02,s+.02,z_,z_+.75,-.3,-.26);f.b(s-.38,s+.38,z_+.35,z_+.39,-.3,-.26)
    verre(f,q(p,.05,3.3,1.05),-.5)
    if vit:vit('porte_c',f.q(p,-.4),g+.05,f.an,(1,2.1,3.25),(.30,.15,.08))
    f.cadre(p,.05,3.3,1.05,l=.3,d=.14);f.b(p-1.6,p+1.6,3.55,3.8,0,.3);f.marches(p-1.6,p+1.6,2,.16,.36,.02)
    for z_ in(4.9*k,10.1*k):f.b(0,f.L,z_-.09,z_+.09,-.05,.12)
    for x in np.arange(4.7,f.L-1,4.4):
        for i in range(4):f.b(x-.13+.01*i,x+.13-.01*i,15.0*k+.06*i,15.0*k+.34+.05*i,.0+.32*i,.32*(i+1)) # gargouille
    f.b(16.6,18.4,14.3*k,16.3*k,0,.12);f.b(16.8,18.2,14.5*k,16.1*k,.1,.2)
    A,C=f.a,f.c;f.b(0,f.L,T-.55,T-.3,0,.2);M.creneaux(S,'pierre',A+f.N*.12,C+f.N*.12,g+T-.1,f.N,1.5,.8,1.3,.5,.5)
def porche(S,vit,sol):
    """porche roman de Notre-Dame des Doms : arc entre deux colonnes cannelées, entablement, fronton à oculus. Largeur et hauteur : BD TOPO ; détail interprété."""
    f=Fa(S,(58.9,17.5),(60.8,6.1),44.9,vit);L=f.L;m=L/2;T=9.6;f.mur(0,L,-1.5,T,[arc(m,2.55,.35,4.7,0,20)],ep=.8);x0,x1=m-2.9,m+2.9
    f.mur(x0,x1,-1.5,T-.6,[arc(m,2.1,.36,4.5,0,18)],e=-.8,ep=.7);f.mur(x0,x1,-1.5,T-.6,[arc(m,1.25,.38,3.9,0,14)],e=-1.5,ep=.6);verre(f,arc(m,1.25,.38,3.9,0,14),-2.0)
    if vit:vit('porte_c',f.q(m,-1.9),f.g+.38,f.an,(1,2.5,3.5),(.27,.15,.08))
    f.b(m-2.55,m+2.55,-.8,.36,-2.1,.05);f.marches(m-3.3,m+3.3,3,.12,.38,.0)
    for r,l,d in((2.72,.3,.16),(3.08,.14,.24),(3.3,.1,.12)):ruban(S,f.P,[(m-r,4.7)]+[(m-r*np.cos(t),4.7+r*np.sin(t)) for t in np.linspace(0,np.pi,25)]+[(m+r,4.7)],-.02,d,l)
    for g in(-1,1):
        f.b(m+g*2.95-.42,m+g*2.95+.42,4.45,4.72,0,.26);f.b(m+g*4.5-.85,m+g*4.5+.85,-1.,1.25,0,.72);f.b(m+g*4.5-.9,m+g*4.5+.9,1.1,1.3,0,.8);f.colonne(m+g*4.5,.34,.42,1.3,7.9)
        for k in range(9):t=np.pi*(k+.5)/9;c=f.q(m+g*4.5+.41*np.cos(t),.34+.41*np.sin(t));boite(S,'pierre',c,f.u,.022,.022,f.g+1.85,f.g+6.9) # cannelures
    f.b(0,L,7.9,8.25,0,.55);f.b(0,L,8.25,8.95,0,.42);f.corniche(0,L,8.95,.38,.5,.42,.55);z=9.5;f.b(0,L,T-.15,z+.02,-.8,.3) if T-.15<z else None
    f.mur(0,L,0,0,e=.2,prof=[[0,z],[L,z],[m,z+2.7]]);f.fronton(m,L/2+.15,z,2.75,.18,.5,.24)
    for r,d,l in((.62,.2,.18),(.42,.12,.1)):ruban(S,f.P,[(m+r*np.cos(t),z+1.15+r*np.sin(t)) for t in np.linspace(0,2*np.pi,19)],.18,.2+d,l)
    verre(f,[(m+.36*np.cos(t),z+1.15+.36*np.sin(t)) for t in np.linspace(0,2*np.pi,15)[:-1]],.22)
    for g in(-1,1):Q=[f.P(m+g*(L/2+.15),z+.2,.65),f.P(m,z+2.8,.65),f.P(m,z+2.8,-7.),f.P(m+g*(L/2+.15),z+.2,-7.)];S.quad('pierre',Q if g<0 else Q[::-1])
def remplace(w):
    """murs du relevé remplacés par ces deux façades"""
    x=(w['a'][0]+w['c'][0])/2
    return (w['b']==43 and w['N'][0]>.9 and w['L']>20) or (w['b']==370 and ((w['N'][0]>.9 and x>-62) or min(w['a'][1],w['c'][1])>-221 or max(w['a'][1],w['c'][1])<-266.9)) or w['b']==33 or (w['b']==292 and w['L']>30 and w['N'][1]<-.8) or (w['b']==895 and w['L']>11 and w['N'][0]<-.9 and x<62)
def coupe_x(P,F,x0):
    """garde la partie x <= x0 d'un maillage"""
    P=[tuple(p) for p in P];G=[];C=[]
    for t in F:
        q=[P[i] for i in t];o=[];c=[]
        for i in range(3):
            a,b=np.array(q[i]),np.array(q[(i+1)%3]);
            if a[0]<=x0:o.append(tuple(a))
            if (a[0]-x0)*(b[0]-x0)<0:o.append(tuple(a+(b-a)*(x0-a[0])/(b[0]-a[0])));c.append(o[-1])
        if len(c)==2:C.append(sorted(c,key=lambda v:v[1]))
        k=len(P);P+=o;G+=[[k,k+i,k+i+1] for i in range(1,len(o)-1)]
    return np.array(P),np.array(G,int).reshape(-1,3),C
X33=-66.5;Z33=40.75 # l'aile de façade de l'Opéra est couverte en terrasse, plus bas que la salle
def terrasse(S,C):
    for a,b in C:
        if min(a[2],b[2])>Z33:S.quad('taille',[[*a[:2],Z33-.5],[*b[:2],Z33-.5],[*b],[*a]],np.array([[a[1],Z33],[b[1],Z33],[b[1],b[2]],[a[1],a[2]]])/3.2,np.repeat([(.90,.84,.72)],4,0))
    S.quad('taille',[[X33-.2,-206.4,Z33],[-60.7,-206.4,Z33],[-60.7,-184.3,Z33],[X33-.2,-184.3,Z33]],None,np.repeat([(.72,.68,.6)],4,0))
def place(S,vit,leger,sol,M):
    global LEGER
    LEGER=leger;S.clair=True
    import monnaies,flancs
    try:mairie(S,vit);opera(S,vit);flancs.opera(Fa,S,vit,leger);flancs.mairie(Fa,S,vit,leger,44.35);monnaies.facade(S,vit,leger)
    finally:S.clair=False
    petit_palais(S,vit,sol,M);porche(S,vit,sol)
