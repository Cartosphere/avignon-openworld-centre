"""Rue des Teinturiers, rive des jardins : passerelles fermées par des grilles, portail à pilastres, murs et clôtures devant les jardins.
Positions : rayons de photos Panoramax recalées (SOGEFI, 17 octobre 2024, Licence Ouverte 2.0) croisés avec le bord du canal, à 1 m près ; hauteurs recoupées au LiDAR HD. Photos non reproduites."""
import numpy as np
from shapely.geometry import LineString
import teinturiers as TE
from prim import boite,uvpierre
AXE=LineString(TE.C[:,:2]);GR=(.47,.46,.43);EN_=(.66,.62,.54);BE=(.60,.59,.55);PI=(.66,.60,.48)
sp=lambda p:float(AXE.project(TE.pt(p)))
def ligne(a,b,o,pas=1.):
    """le long du canal entre deux points relevés ; o = recul derrière le bord côté jardin"""
    s0,s1=sp(a),sp(b);n=max(2,int(np.ceil(abs(s1-s0)/pas))+1);s=np.linspace(s0,s1,n);return TE.ent(TE.RD,s)-TE.ent(TE.G,s)*o,TE.ent(TE.G,s)
def mur(s,a,b,h,col,o=.5,ep=.22,mat='enduit',chap=.06):
    P,n=ligne(a,b,o);z=TE.niveau(P);Q=P-n*ep;TE.bande(s,P,z-.4,z+h,n,col,mat);TE.bande(s,Q,z-.4,z+h,-n,col,mat);k=tuple(c*.93 for c in PI);A,B=P+n*chap,Q-n*chap
    TE.bande(s,A,z+h,z+h+.09,n,k);TE.bande(s,B,z+h,z+h+.09,-n,k)
    for i in range(len(P)-1):
        q=np.array([[*A[i],z[i]+h+.09],[*A[i+1],z[i+1]+h+.09],[*B[i+1],z[i+1]+h+.09],[*B[i],z[i]+h+.09]]);q=q if np.cross(q[1]-q[0],q[2]-q[0])[2]>0 else q[::-1];s.quad('taille',q,None,np.repeat([k],4,0))
    for e,w in((0,-1),(-1,1)):
        u=(P[1]-P[0] if e==0 else P[-1]-P[-2]);u=u/np.hypot(*u)*w;TE.bande(s,[P[e],Q[e]],[z[e]-.4]*2,[z[e]+h+.09]*2,u,col,mat)
def cloture(s,a,b,h0,h1,o=.5,pas=.125,col=(.11,.115,.11)):
    """muret et barreaudage droit"""
    mur(s,a,b,h0,PI,o,.26,'taille',.03);P,_=ligne(a,b,o+.13,2.);z=TE.niveau(P)
    for i in range(len(P)-1):TE.grille(s,P[i],P[i+1],z[i]+h0+.07,z[i+1]+h0+.07,h1-h0-.07,pas,col,.009)
def vantaux(s,a,b,z,h0,h1,col,pas=.135,bas=.95,pointe=.12):
    """deux vantaux de fer dont le haut monte en courbe vers le milieu ; traverses, barreaux plus serrés en bas"""
    a,b=np.asarray(a,float),np.asarray(b,float);L=np.hypot(*(b-a));u=(b-a)/L;n=np.array([-u[1],u[0]]);f=lambda t:h0+(h1-h0)*np.sin(np.pi*np.clip(t/L,0,1))**1.4
    def barre(t0,t1,za,zb,e,g):
        p,q=a+u*t0,a+u*t1;K=[[*(p+n*x*g+[0,0]),za+y*e] for x,y in((-1,-1),(1,-1),(1,1),(-1,1))]+[[*(q+n*x*g),zb+y*e] for x,y in((-1,-1),(1,-1),(1,1),(-1,1))]
        for k in((0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)):TE.AMO(s,K,[K[i] for i in k],[[0,1,2],[0,2,3]],None,[col]*4)
    def fer(t,z0,z1,e):
        p=a+u*t;K=[[*(p+u*x*e+n*y*e),zz] for zz in(z0,z1) for x,y in((-1,-1),(1,-1),(1,1),(-1,1))]
        for k in((0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,6,7)):TE.AMO(s,K,[K[i] for i in k],[[0,1,2],[0,2,3]],None,[col]*4)
    for t in(.03,L/2-.03,L/2+.03,L-.03):fer(t,z+.03,z+f(t)+.05,.026)
    k=int(L/pas)
    for i in range(1,k):
        t=L*i/k
        if abs(t-L/2)>.06:fer(t,z+.06,z+f(t)+pointe,.0095)
        t+=L/k/2
        if abs(t-L/2)>.06 and t<L-.05:fer(t,z+.06,z+bas+.10,.008)
    for w in(0,1):
        x0,x1=w*L/2+.03,(w+1)*L/2-.03
        for h in(.10,bas,bas+.16):barre(x0,x1,z+h,z+h,.016,.012)
        T=np.linspace(x0,x1,7)
        for p,q in zip(T,T[1:]):barre(p,q,z+f(p),z+f(q),.018,.014)
def pilastre(s,p,u,n,z,h,a=.27,col=(.56,.52,.44)):
    t=getattr(s,'teinte',None);s.teinte=col;boite(s,'taille',p,u,a+.06,a+.06,z-.3,z+.55);boite(s,'taille',p,u,a,a,z+.55,z+h-.34)
    for i,(e,z0,z1) in enumerate(((.05,.34,.24),(.13,.24,.14),(.20,.14,.0))):boite(s,'taille',p,u,a+e,a+e,z+h-z0,z+h-z1,i>0)
    s.teinte=t
def place(s):
    # rive du théâtre : tôle, mur à l'affiche, grille, mur gris, portail, mur de béton jusqu'au portail des Pénitents
    P,n=ligne((-195.3,-353.4),(-196.6,-351.5),.62,.5);z=TE.niveau(P)
    for w in(1,-1):TE.bande(s,P+n*.02*w,z+.05,z+1.95,n*w,(.60,.60,.59),'enduit')
    mur(s,(-196.7,-351.3),(-200.4,-346.2),3.2,EN_);cloture(s,(-200.5,-346.),(-207.1,-333.6),.75,2.65);mur(s,(-207.2,-333.4),(-208.4,-331.3),3.3,GR,ep=.3)
    mur(s,(-210.5,-327.),(-215.4,-317.2),3.6,BE,ep=.25)
    (a,),(na,)=[x[:1] for x in ligne((-208.6,-330.8),(-210.2,-327.5),.62,9)];(b,)=ligne((-208.6,-330.8),(-210.2,-327.5),.62,9)[0][-1:];u=(b-a)/np.hypot(*(b-a));v=np.array([u[1],-u[0]]);v=v if v@na>0 else -v;z=float(TE.niveau((a+b)/2)[0]);L=np.hypot(*(b-a))
    for p in(a,b):pilastre(s,p,u,v,z,4.2)
    A,B=a-v*.25,b-v*.25
    for w in(1,-1):TE.bande(s,[A-v*.1*(w<0),B-v*.1*(w<0)],[z-.3]*2,[z+3.1]*2,v*w,GR,'enduit')
    for x0,x1,h,c in((.36,.47,2.25,(.13,.135,.14)),(.52,.76,2.3,(.10,.10,.105))):
        q=[[*(A+u*L*x0+v*.03),z+.02],[*(A+u*L*x1+v*.03),z+.02],[*(A+u*L*x1+v*.03),z+h],[*(A+u*L*x0+v*.03),z+h]];TE.AM(s,q,[[0,1,2],[0,2,3],[0,2,1],[0,3,2]],None,[c]*4)
    TE.grille(s,A+u*L*.52+v*.06,A+u*L*.76+v*.06,z,z,2.3,.11)
    # long appentis bas derrière le mur de béton : toit sombre, rive de tôle découpée
    P,n=ligne((-208.,-332.),(-215.2,-317.6),.95,2.);z=TE.niveau(P);Q=P-n*4.6;V=np.r_[np.c_[P+n*.25,z+3.8],np.c_[Q,z+2.8]];k=len(P);i=np.arange(k-1);F=np.r_[np.c_[i,i+1,i+k+1],np.c_[i,i+k+1,i+k]];TE.AM(s,V,np.r_[F,F[:,::-1]],None,np.repeat([(.24,.225,.21)],len(V),0))
    TE.bande(s,Q+n*.3,z-.3,z+2.75,-n,EN_,'enduit')
    for e in(0,-1):
        q=np.array([[*P[e],z[e]-.3],[*(Q+n*.3)[e],z[e]-.3],[*(Q+n*.3)[e],z[e]+2.8],[*P[e],z[e]+3.75]]);s.add('enduit',q,[[0,1,2],[0,2,3],[0,2,1],[0,3,2]],uvpierre(q),np.repeat([EN_],4,0))
    for j in range(k-1):
        m=int(np.hypot(*(P[j+1]-P[j]))/.16)
        for t in range(m): # lambrequin
            p,q=[np.r_[(P+n*.26)[j],z[j]+3.8]*(1-x)+np.r_[(P+n*.26)[j+1],z[j+1]+3.8]*x for x in(t/m,(t+1)/m)];c=(p+q)/2;V=np.array([p,q,q-[0,0,.07],c-[0,0,.15],p-[0,0,.07]]);TE.AM(s,V,[[0,1,2],[0,2,3],[0,3,4],[0,2,1],[0,3,2],[0,4,3]],None,[(.80,.80,.76)]*5)
    # jardin aux magnolias, puis petit jardin avant la terrasse
    cloture(s,(-224.9,-302.1),(-236.6,-290.),.85,2.7);cloture(s,(-258.9,-273.3),(-263.,-269.9),.85,1.9)
    # grilles côté rue, aux deux passerelles
    for s0,s1,h0,h1,c,pi in((-208.,-205.8,2.1,2.75,(.40,.39,.36),0),(-240.3,-237.4,1.75,2.15,(.07,.17,.14),1)):
        a,b=[TE.ent(TE.RG,np.array([TE.st(x)]))[0]+TE.ent(TE.G,np.array([TE.st(x)]))[0]*.16 for x in(s0,s1)];u=(b-a)/np.hypot(*(b-a));n=np.array([-u[1],u[0]]);z=float(TE.niveau((a+b)/2)[0])
        if pi:
            for p in(a+u*.02,b-u*.02):pilastre(s,p,u,n,z,1.75,.24,(.60,.55,.44))
        else:
            for p in(a,b):boite(s,'taille',p,u,.17,.17,z-.3,z+1.35)
        e=.27 if pi else .19;vantaux(s,a+u*e,b-u*e,z,h0,h1,c)
