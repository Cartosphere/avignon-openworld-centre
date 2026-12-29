"""Du Palais au cinéma Utopia : rampe et grille de la place de l'Amirande, mur de la rue du Vice-Légat, passage couvert du Verger
Urbain V à la cour de la Manutention. Tracés OpenStreetMap et LiDAR HD, formes d'après photos Panoramax (référence visuelle) ;
intérieur du passage extrapolé."""
import numpy as np
from prim import *
import verger as VG
P0,P1=np.array([155.62,-65.62]),np.array([162.05,-48.35]);LO=float(np.hypot(*(P1-P0)));U=(P1-P0)/LO;V=np.array([-U[1],U[0]]);DL=.98;HT=2.55
FER=(.030,.028,.026);OCRE=(.93,.84,.67)
def perce(s,a0,a1,w,zf,saute=('sol',)):
    """retire de toutes les matières ce qui se trouve dans le couloir (découpe des triangles aux bords)"""
    n=0
    for mat,L in s.m.items():
        if mat in saute:continue
        for i,(X,F,T,C) in enumerate(L):
            if not len(F):continue
            q=np.c_[(X[:,:2]-P0)@U,(X[:,:2]-P0)@V,X[:,2]];t=q[F];k=(t[:,:,0].max(1)>a0)&(t[:,:,0].min(1)<a1)&(t[:,:,1].max(1)>-w)&(t[:,:,1].min(1)<w)&(t[:,:,2].max(1)>zf(0)-.02)&(t[:,:,2].min(1)<zf(LO)+HT)
            if not k.any():continue
            k=np.where(k)[0];A=np.c_[X,q,T] if C is None else np.c_[X,q,T,C];N=[]
            for f in k:
                po=A[F[f]];fz=zf(float(np.clip(po[:,3].mean(),0,LO)));sortie=[]
                for ax,v,sg in((3,a0,-1),(3,a1,1),(4,-w,-1),(4,w,1),(5,fz+.01,-1),(5,fz+HT,1)):
                    d=(po[:,ax]-v)*sg;de,dd=[],[]
                    for j in range(len(po)):
                        x,y=po[j],po[(j+1)%len(po)];dx,dy=d[j],d[(j+1)%len(po)];(dd if dx>0 else de).append(x)
                        if dx*dy<0:c=x+(y-x)*(dx/(dx-dy));de.append(c);dd.append(c)
                    if len(dd)>2:sortie.append(np.array(dd))
                    po=np.array(de)
                    if len(po)<3:break
                for g in sortie:N+=[g[[0,j,j+1]] for j in range(1,len(g)-1)]
            n+=len(k);re=np.ones(len(F),bool);re[k]=False
            if N:
                G=np.concatenate(N);o=len(X);X=np.r_[X,G[:,:3]];T=np.r_[T,G[:,6:8]];C=None if C is None else np.r_[C,G[:,8:]];F=np.r_[F[re],np.arange(len(G)).reshape(-1,3)+o]
            else:F=F[re]
            L[i]=(X,F,T,C)
    return n
def dans(q,m=1.0):p=np.array(q[:2])-P0;return -.8<p@U<LO+1.6 and abs(p@V)<DL+(2.1 if p@U>LO-2 else m)
def tunnel(s,sol,leger):
    z0,z1=VG.ZB,sol(*(P1+U*1.2));zf=lambda a:z0+(z1-z0)*np.clip((a-.5)/(LO-1.),0,1);n=perce(s,-1.3,LO+1.1,DL,zf);p=lambda a,b,z:[*(P0+U*a+V*b),z];A=np.linspace(-.05,LO+.05,3 if leger else 9)
    def f(mat,Q,d,C=None):
        Q=np.asarray(Q,float);k=np.cross(Q[1]-Q[0],Q[2]-Q[0]);s.quad(mat,Q if k@np.asarray(d,float)>0 else Q[::-1],None,None if C is None else np.repeat([C],4,0))
    for a,b in zip(A[:-1],A[1:]):
        x,y=zf(a),zf(b)
        for g in(-1,1):f('rempart',[p(a,g*DL,x-.3),p(b,g*DL,y-.3),p(b,g*DL,y+HT),p(a,g*DL,x+HT)],[*(-V*g),0])
        f('rempart',[p(a,-DL,x+HT),p(b,-DL,y+HT),p(b,DL,y+HT),p(a,DL,x+HT)],[0,0,-1])
    A=np.linspace(-1.3,LO+1.4,4 if leger else 10)
    for a,b in zip(A[:-1],A[1:]):f('taille',[p(a,-DL,zf(a)+.02),p(b,-DL,zf(b)+.02),p(b,DL,zf(b)+.02),p(a,DL,zf(a)+.02)],[0,0,1],(.70,.68,.62))
    L=VG.Lot()
    for a,sg,z in((LO+.02,1,z1),(-.02,-1,z0)): # encadrements
        c=P0+U*(a+sg*.06)
        for e in(-1,1):boite(s,'taille',c+V*e*(DL+.12),V,.13,.09,z-.2,z+HT)
        boite(s,'taille',c,V,DL+.25,.09,z+HT,z+HT+.32,True)
    for a,z,sg in((.35,z0,1),(LO-.35,z1,-1)): # vantaux de grille, rabattus contre le mur
        for x in np.linspace(0,1.7,15 if not leger else 5):L.poutre([*(P0+U*(a+sg*x)+V*(DL-.07)),z+.08],[*(P0+U*(a+sg*x)+V*(DL-.07)),z+2.25],.02,.02,FER)
        for h in(.1,1.1,2.2):L.poutre([*(P0+U*a+V*(DL-.07)),z+h],[*(P0+U*(a+sg*1.7)+V*(DL-.07)),z+h],.03,.045,FER)
    L.pose(s,'mobilier');print('passage de la Manutention : %d triangles découpés, sol %.2f -> %.2f'%(n,z0,z1))
def mur_ligne(s,pts,sol,h,ep,mat,C,coping,leger):
    P=[np.array(p,float) for p in pts]
    for a,c in zip(P[:-1],P[1:]):
        l=np.hypot(*(c-a));u=(c-a)/l;z0=min(sol(*a),sol(*c));z=max(sol(*a),sol(*c))+h;v=np.array([-u[1],u[0]])
        for e in(-1,1):
            Q=np.array([[*(a+v*e*ep/2),z0-.5],[*(c+v*e*ep/2),z0-.5],[*(c+v*e*ep/2),z],[*(a+v*e*ep/2),z]]);n=np.cross(Q[1]-Q[0],Q[2]-Q[0]);s.quad(mat,Q if n[:2]@(v*e)>0 else Q[::-1],None if mat!='proc0' else np.tile([.005,.004],(4,1)),np.repeat([C],4,0))
        for q,o in((a,-1),(c,1)):boite(s,'taille',q,u,ep/2+.02,ep/2+.02,z0-.5,z)
        boite(s,'taille',(a+c)/2,u,l/2+.12,ep/2+.05,z,z+.13,True)
def place(s,sol,leger):
    tunnel(s,sol,leger);ste_anne(s,sol,leger);belvedere(s,sol,leger);L,J=VG.Lot(),VG.Lot();g=np.random.default_rng(21)
    # mur ocre au sud de la rue du Vice-Légat, végétation en crête, portail
    M=[(106.9,-138.8),(108.9,-136.6),(109.4,-133.4),(113.2,-130.9),(118.,-128.75),(123.6,-126.75),(130.4,-125.75)];mur_ligne(s,M,sol,3.45,.34,'proc0' if leger else 'enduit',OCRE,True,leger)
    for a,c in zip(M[2:-1],M[3:]):
        a,c=np.array(a),np.array(c);l=np.hypot(*(c-a));u=(c-a)/l;v=np.array([-u[1],u[0]]);m=(a+c)/2;z=sol(*m)+3.6
        if leger:J.boule([*(m-v*.5),z+.35],[l*.5,.7,.6],(.20,.30,.13),False,g)
        else:
            VG.feuilles([*(m-v*.55),z+.3],u,l*.52,.6,.55,int(l*70),.26,(.9,1.,.8))
            for _ in range(2):x=g.uniform(-.35,.35)*l;VG.feuilles([*(m+u*x+v*.2),z-.7],u,.55,.10,.75,46,.2,(.85,1.,.8))
    a,c=np.array([130.6,-125.75]),np.array([134.3,-125.9]);u=(c-a)/np.hypot(*(c-a));z=sol(*(a+c)/2+[0,.8]) if False else sol(*((a+c)/2+np.array([0,.8])));boite(s,'taille',c,u,.2,.2,z-.4,z+3.6);boite(s,'taille',(a+c)/2,u,2.,.2,z+3.15,z+3.6,True);boite(s,'taille',(135.6,-125.95),u,1.2,.17,z-.4,z+3.6)
    for x in np.linspace(.1,3.5,30 if not leger else 8):L.poutre([*(a+u*x),z+.05],[*(a+u*x),z+2.75],.075 if not leger else .2,.02,(.30,.30,.27))
    for h in(.35,1.5,2.6):L.poutre([*a,z+h],[*c,z+h],.05,.07,(.26,.26,.23))
    # place de l'Amirande : muret blanc et grille à frise, puis cyprès
    F=[np.array(p) for p in((90.8,-143.),(97.2,-137.),(104.2,-129.9),(103.4,-127.3))]
    for a,c in zip(F[:-1],F[1:]):
        l=np.hypot(*(c-a));u=(c-a)/l;z=max(sol(*a),sol(*c));boite(s,'taille',(a+c)/2,u,l/2+.12,.2,z-.8,z+.48,True);z+=.48
        for h,e in((.12,.04),(1.62,.045),(1.38,.03)):L.poutre([*a,z+h],[*c,z+h],.03,e,FER)
        for x in np.arange(0,l,.14 if not leger else .6):q=a+u*x;L.poutre([*q,z],[*q,z+1.78],.02,.02,FER)
        for x in np.linspace(0,l,max(2,int(l/2.4)+1)):q=a+u*x;L.rev(q,[(.05,z),(.05,z+.3),(.035,z+.34),(.035,z+1.7),(.06,z+1.75),(.02,z+1.9),(.045,z+1.98),(0,z+2.08)],6 if not leger else 4,FER)
        if not leger:v=np.array([-u[1],u[0]]);v=v if v@np.array([-1,1])>0 else -v;VG.feuilles([*((a+c)/2+v*.55),z+.35],u,l/2,.35,.5,int(l*55),.2,(.8,.85,.75))
    for c,h,r in(((87.1,-147.4),12.4,1.05),((88.6,-146.9),5.,.8),((103.2,-128.2),4.6,1.1)):
        z=sol(*c);J.rev(c,[(r*.35,z),(r*.62,z+h*.12),(r*.68,z+h*.45),(r*.4,z+h*.8),(0,z+h)],9 if not leger else 6,(.13,.19,.08))
        if not leger:
            for k in range(6):f=(k+.5)/6;VG.feuilles([*c,z+h*(.05+.93*f)],(1.,0.),r*(1.06-.72*max(0,f-.35)),r*(1.06-.72*max(0,f-.35)),h*.10,int(150*r*h/12+50),.24,(.62,.78,.6))
    L.pose(s,'mobilier');J.pose(s,'jardin')
def ste_anne(s,sol,leger):
    if leger:return
    for a,c in(((177.3,31.2),(176.4,28.)),((176.4,28.),(176.3,24.4))):
        a,c=np.array(a),np.array(c);l=np.hypot(*(c-a));u=(c-a)/l;m=(a+c)/2+np.array([.42,0]);z=sol(*(m+np.array([.8,0])));VG.feuilles([*m,z+1.9],u,l/2+.2,.28,1.8,int(l*230),.26,(.8,.98,.7));VG.feuilles([*(m-np.array([.5,0])),z+3.9],u,l/2+.2,.5,.45,int(l*90),.28,(.9,1.05,.75))
def belvedere(s,sol,leger):
    """garde-corps au bord nord de l'esplanade (bord lu dans le MNT, dessin extrapolé)"""
    from shapely.geometry import LineString
    L=VG.Lot();g=LineString([(62.,225.),(66.,227.3),(69.,231.),(72.,232.),(75.,231.3),(78.,230.2),(81.,229.3),(84.,230.6),(87.,230.7),(90.,231.),(93.,230.),(96.,227.8),(99.,226.),(102.,225.6),(105.2,224.6)]);n=int(g.length/2.);Q=[np.array(g.interpolate(g.length*i/n).coords[0]) for i in range(n+1)];Z=[sol(*q) for q in Q]
    for a,b,za,zb in zip(Q[:-1],Q[1:],Z[:-1],Z[1:]):
        for h in((.12,.55,1.02) if not leger else (.55,1.02)):L.poutre([*a,za+h],[*b,zb+h],.03,.045 if h>1 else .03,(.035,.05,.04))
        if not leger:
            for t in np.linspace(0,1,14)[:-1]:p=a+(b-a)*t;z=za+(zb-za)*t;L.poutre([*p,z+.12],[*p,z+1.],.016,.016,(.035,.05,.04))
    for q,z in zip(Q,Z):L.poutre([*q,z-.3],[*q,z+1.1],.055,.055,(.035,.05,.04))
    L.pose(s,'mobilier')
ARBRES_RETIRES=((112.5,-132.5),(122.5,-129.5),(128.5,-128.5)) # végétation de crête du mur : redessinée ici
def arbres(A):return A[np.array([min(np.hypot(a[0]-x,a[1]-y) for x,y in ARBRES_RETIRES)>.8 for a in A])]
def retire(INST):
    """mobilier extrapolé qui gêne la rue Peyrolerie, taillée dans le roc, et la sortie du passage"""
    from shapely.geometry import LineString,Point
    r=LineString([(33,-142.),(50,-145),(53,-147),(58,-155),(62,-159),(70,-161)]).buffer(3.4);n=0
    for k,v in INST.items():
        w=[q for q in v if not((r.contains(Point(q[0],q[1])) and q[2]<(60 if str(k).startswith(('tuyau','gouttiere')) else 33.4)) or (dans(q) and q[2]<VG.ZB+4.2))];n+=len(v)-len(w);INST[k]=w
    print('retirés rue Peyrolerie et passage',n)
