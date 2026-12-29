"""Tour des Anges (tour du Pape), côté est du palais : la segmentation du LiDAR n'en avait gardé qu'une lame de mur.
Cotes LiDAR HD : corps 17,5 x 16,3 m, chemin de ronde 65,1-66,4 ; étage en retrait 14,2 m de côté, merlons à 72,5 ; toit en pavillon à 76,3.
Arcs brisés et baies d'après les photos prises du verger Urbain V (Wikimedia Commons, vues consultées et non reproduites)."""
import numpy as np
from prim import *
import monuments as M
C=np.array([101.12,-109.56]);u=np.array([.9802,-.1980]);v=np.array([.1980,.9802]);U0,U1,V0,V1=-9.0,9.0,-7.75,8.5
G=lambda a,b:C+u*a+v*b
def dedans(P,m=.9):
    q=np.asarray(P)[...,:2]-C;a,b=q@u,q@v;return (a>U0-m)&(a<U1+m)&(b>V0-.25)&(b<V1+m)
def vide(s,mats=('toit','pierre','taille','tuile','proc0','sombre')):
    """retire les restes de murs et de toits à l'emplacement de la tour"""
    n=0
    for m in list(s.m):
        if m not in mats:continue
        L=[]
        for V,F,U,K in s.m[m]:
            g=V[F].mean(1);k=dedans(g,1.4)&(V[F][:,:,2].max(1)>27)|dedans(g+[*(v*0),0],2.6)&(g[:,2]>67.3)|((g[:,:2]-C)@v<-7.9)&((g[:,:2]-C)@v>-11.5)&((g[:,:2]-C)@u>4.2)&((g[:,:2]-C)@u<11.5)&(V[F][:,:,2].max(1)>40)
            if k.any():n+=int(k.sum());F=F[~k]
            if len(F):L.append((V,F,U,K))
        s.m[m]=L
    return n
def lame(s):
    """petit corps au nord de la tour : murs montés à 80 m par erreur, la terrasse relevée est à 51,4-53,2"""
    n=0
    for m in('toit','pierre','tuile'):
        for V,F,U,K in s.m.get(m,[]):
            if not len(F):continue
            q=V[F]-[*C,0];a,b,z=q[:,:,:2]@u,q[:,:,:2]@v,q[:,:,2];k=(a.min(1)>5.9)&(a.max(1)<10.7)&(b.min(1)>8.6)&(b.max(1)<16.2)&(z.max(1)>55);n+=int(k.sum())
            if k.any():
                i=np.unique(F[k]);i=i[V[i,2]>53.3]
                if m=='pierre' and U is not None:U[i,1]*=53.3/V[i,2]
                V[i,2]=53.3
    return n
def place(s):
    n=vide(s)+lame(s);pi='pierre';zr=lambda a,b:66.3 if a<-7 else 65.1
    q=[G(U0,V0),G(U1,V0),G(U1,V1),G(U0,V1)];No=[-v,u,v,-u];zs=[25.,24.6,24.6,25.]
    for i in range(4):
        a,b=q[i],q[(i+1)%4];N=No[i];L=np.hypot(*(b-a));zb=zs[i];zt=66.4 if i==3 else 65.2;uu=(b-a)/L
        if i in(1,2): # est et nord : deux grands arcs brisés jusqu'au sol, profonds d'un mètre
            w=2.05;O=[arc(L*f,w,zb+.01,59.,.45,14) for f in(.29,.71)];mur(s,pi,a,b,zb,zt,O,ep=1.,fond=None)
            s.quad(pi,[[*(a-N),zb],[*(b-N),zb],[*(b-N),zt-.4],[*(a-N),zt-.4]])
            for f in(.29,.71):
                p=a+uu*L*f-N*.98;zi=55 if i==1 else 57.5
                r=arc(L*f,.5,zi,zi+1.7,.5,8);P3=np.array([[*(a+uu*x-N*.94),z] for x,z in r]);c=P3.mean(0);nn=len(P3)
                s.tri('sombre',np.r_[P3,[c]],[[k,(k+1)%nn,nn] for k in range(nn)])
                for sg in(-1,1):boite(s,pi,p+uu*sg*.62+N*.05,uu,.11,.09,zi-.05,zi+1.9)
                boite(s,pi,p+N*.09,uu,.85,.14,zi-.2,zi-.03,True)
                if i==1:M.fenetre(s,p,uu,N,1.1,1.8,46.2);M.fenetre(s,p,uu,N,1.3,2.7,38.2)
        else:s.quad(pi,[[*a,zb],[*b,zb],[*b,zt],[*a,zt]])
        M.creneaux(s,pi,a,b,zt-.05,N,1.35,.75,1.2,.5,.9)
    # chemin de ronde puis étage en retrait
    s.quad(pi,[[*G(U0,V0),65.1],[*G(U1,V0),65.1],[*G(U1,V1),65.1],[*G(U0,V1),65.1]]);s.quad(pi,[[*G(U0,V0),66.3],[*G(-7.1,V0),66.3],[*G(-7.1,V1),66.3],[*G(U0,V1),66.3]])
    h=7.1;k=[G(-h,-h),G(h,-h),G(h,h),G(-h,h)]
    for i in range(4):
        a,b=k[i],k[(i+1)%4];s.quad(pi,[[*a,65.],[*b,65.],[*b,70.5],[*a,70.5]]);M.creneaux(s,pi,a,b,70.4,No[i],1.2,.62,1.15,.45,.95)
    s.quad(pi,[[*p,70.4] for p in k]);h=5.95;k=[G(-h,-h),G(h,-h),G(h,h),G(-h,h)];t=[*C,76.35]
    for i in range(4):
        a,b=k[i],k[(i+1)%4];s.quad(pi,[[*a,70.3],[*b,70.3],[*b,72.2],[*a,72.2]]);p=np.array([[*(a+(a-C)*.03),72.1],[*(b+(b-C)*.03),72.1],t]);s.add('toit',p,[[0,1,2]],p[:,:2])
    print('tour des Anges : %d triangles retirés, tour reconstruite'%n)
_place=place
def place(s):
    _place(s)
    L=[] # terrasse du petit corps nord : dalle de pierre à la place des éclats de toiture
    for V,F,U,K in s.m['toit']:
        q=V[F]-[*C,0];a,b,z=(q[:,:,:2]@u).mean(1),(q[:,:,:2]@v).mean(1),q[:,:,2].max(1);F=F[~((a>2.5)&(a<10.7)&(b>7.5)&(b<15.7)&(z>50)&(z<56.6))]
        if len(F):L.append((V,F,U,K))
    s.m['toit']=L;s.tri('pierre',np.array([[*G(*p),53.35] for p in((6.5,12.6),(4.8,13.3),(2.7,8.6),(9.5,8.6),(10.,15.3),(8.8,15.5))]),[[0,i,i+1] for i in range(1,5)])
    # raccords pleins entre la tour et les ailes nord et sud (niveaux LiDAR)
    for a0,a1,b0,b1,z in((2.6,9.38,8.45,10.75,52.6),(-4.3,2.7,8.45,9.3,56.),(-9.1,2.9,-10.05,-7.7,65.),(2.8,6.1,-9.85,-7.7,65.8)):boite(s,'pierre',G((a0+a1)/2,(b0+b1)/2),u,(a1-a0)/2,(b1-b0)/2,22.3,z)
