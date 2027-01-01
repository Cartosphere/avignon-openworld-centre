"""Fontaine du double escalier et Calvaire du parvis de Notre-Dame des Doms.
Implantation : LiDAR HD et OpenStreetMap ; formes d'après photos Panoramax (référence visuelle), sculptures simplifiées."""
import numpy as np
from prim import *
import verger as VG
TER=(.80,.76,.67);FER=(.075,.028,.018);BOIS=(.10,.035,.022);IVO=(.62,.55,.42)
def demi(s,o,n,r,z0,z1,ep,eau=None,m=15):
    """bassin en demi-cercle adossé : paroi, margelle, eau"""
    u=np.array([n[1],-n[0]]);T=np.linspace(-np.pi/2,np.pi/2,m);q=lambda r_,t:o+n*r_*np.cos(t)+u*r_*np.sin(t);C=np.repeat([TER],4,0)
    def f(Q,d):
        Q=np.asarray(Q,float);k=np.cross(Q[1]-Q[0],Q[2]-Q[0]);s.quad('taille',Q if k@np.asarray(d,float)>0 else Q[::-1],None,C)
    for a,b in zip(T[:-1],T[1:]):
        w=q(1,(a+b)/2)-o
        f([[*q(r,a),z0],[*q(r,b),z0],[*q(r,b),z1-.12],[*q(r,a),z1-.12]],[*w,0]);f([[*q(r+.06,a),z1-.12],[*q(r+.06,b),z1-.12],[*q(r+.06,b),z1],[*q(r+.06,a),z1]],[*w,0]);f([[*q(r+.06,a),z1],[*q(r+.06,b),z1],[*q(r-ep,b),z1],[*q(r-ep,a),z1]],[0,0,1]);f([[*q(r-ep,a),z0],[*q(r-ep,b),z0],[*q(r-ep,b),z1],[*q(r-ep,a),z1]],[*-w,0])
        if eau:V=np.array([[*o,eau],[*q(r-ep,a),eau],[*q(r-ep,b),eau]]);s.add('bassin',V,[[0,1,2]] if np.cross(V[1]-V[0],V[2]-V[0])[2]>0 else [[0,2,1]])
def vasque(s,o,n,r,z,pied,m=11):
    """vasque godronnée en demi-coupe sur balustre"""
    u=np.array([n[1],-n[0]]);T=np.linspace(-np.pi/2,np.pi/2,m);pr=[(.16,pied),(.24,pied+.1),(.15,pied+.3),(.19,(pied+z)/2+.05),(.14,z-.34),(.34,z-.28),(r*.8,z-.14),(r,z-.05),(r,z+.04),(r-.12,z+.04),(r-.2,z-.04),(0,z-.05)]
    G=np.array([[[*(o+n*a*np.cos(t)+u*a*np.sin(t)),h] for t in T] for a,h in pr]);V=G.reshape(-1,3);k=len(T);F=[]
    for i in range(len(pr)-1):
        for j in range(k-1):
            a,b=i*k+j,i*k+j+1;Q=V[[a,b,b+k,a+k]];nn=np.cross(Q[1]-Q[0],Q[2]-Q[0])+np.cross(Q[2]-Q[0],Q[3]-Q[0]);d=np.array([*(n*np.cos(T[j])+u*np.sin(T[j])),0.])*(1 if i<8 else 0)+np.array([0,0,-.5 if 4<=i<7 else (1. if i>=8 else 0)]);F+=[[a,b,b+k],[a,b+k,a+k]] if nn@d>=0 else [[a,b+k,b],[a,a+k,b+k]]
    s.add('taille',V,F,np.c_[V[:,0]+V[:,1],V[:,2]]/3.2,np.repeat([TER],len(V),0))
def fontaine(s,zg,leger):
    a,b=np.array([27.8,2.7]),np.array([27.0,8.6]);u=(b-a)/np.hypot(*(b-a));n=np.array([-u[1],u[0]]);n=n if n[0]<0 else -n;o=(a+b)/2+n*.24;m=9 if leger else 19
    demi(s,o,n,2.55,zg-.2,zg+.42,.26,zg+.26,m);demi(s,o,n,1.35,zg-.1,zg+.78,.2,zg+.66,m-4);vasque(s,o,n,.86,zg+1.95,zg+.55,7 if leger else 13);vasque(s,o,n,.52,zg+2.95,zg+1.95,7 if leger else 11)
    s.clair=True;boite(s,'pierre',o+n*.05,u,.62,.08,zg+.7,zg+3.45,True)
    for q in(-1.1,1.1):boite(s,'pierre',o+u*q+n*.04,u,.16,.07,zg+.2,zg+3.45,True)
    s.clair=False
def statue(L,c,z,h,col,vis,ailes=None,g=None):
    """figure drapée : corps en révolution, épaules, tête ; ailes facultatives"""
    k=h/1.8;n=10 if vis else 5;L.rev(c,[(.30*k,z),(.33*k,z+.12*k),(.26*k,z+.6*k),(.22*k,z+.95*k),(.27*k,z+1.3*k),(.20*k,z+1.45*k),(.07*k,z+1.52*k)],n,col);L.boule([*c,z+1.66*k],[.11*k,.11*k,.14*k],col,vis,g)
    if ailes is not None:
        for sg in(-1,1):
            w=np.array([[*(c+ailes*sg*.12*k),z+1.4*k],[*(c+ailes*sg*.62*k),z+1.62*k],[*(c+ailes*sg*.50*k),z+.75*k],[*(c+ailes*sg*.18*k),z+.55*k]]);L.add(w,[[0,1,2],[0,2,3],[0,2,1],[0,3,2]],col)
def calvaire(s,zg,vis):
    """emmarchement rond, socle, croix, Vierge et saint Jean, quatre anges sur piliers, grille"""
    c=np.array([45.4,8.]);o=np.array([-1.,-.0]);v=np.array([0.,1.]);L=VG.Lot();g=np.random.default_rng(4);n=30 if vis else 14;h=.17;PI=(.55,.49,.38)
    for k in range(5):R=4.95-.42*k;q=reg(c,R,n);prisme(s,'taille',q,zg-.6 if k==0 else zg+h*k,zg+h*(k+1))
    z=zg+5*h
    for r,a,b in((1.35,0,.2),(1.15,.2,.4)):boite(s,'taille',c,o,r,r,z+a,z+b)
    boite(s,'taille',c,o,.92,.92,z+.4,z+.75);boite(s,'taille',c,o,.76,.76,z+.75,z+2.35);boite(s,'taille',c,o,.95,.95,z+2.35,z+2.6,True)
    t=z+2.6;L.poutre([*c,t],[*c,t+5.9],.3,.26,BOIS);L.poutre([*(c-v*1.35),t+4.75],[*(c+v*1.35),t+4.75],.26,.28,BOIS)
    f=c+o*.24;H=t+2.55 # Christ, tourné vers la place
    L.rev(f,[(.07,H),(.10,H+.45),(.12,H+.85),(.19,H+.98),(.17,H+1.12),(.15,H+1.3),(.21,H+1.6),(.08,H+1.72)],8 if vis else 5,IVO);L.boule([*(f+o*.06),H+1.86],[.1,.1,.13],IVO,vis,g)
    for sg in(-1,1):L.tube([[*(f+v*sg*.17),H+1.6],[*(f+v*sg*.55),H+1.86],[*(f+v*sg*1.0),H+2.16]],.05,IVO,5 if vis else 3)
    for sg in(-1,1):statue(L,c+v*sg*.55+o*.15,t,1.75,PI,vis,None,g)
    for a in range(4):
        t_=np.pi/4+a*np.pi/2;d=np.array([np.cos(t_),np.sin(t_)]);p=c+d*2.9;boite(s,'taille',p,d,.36,.36,z,z+.22);boite(s,'taille',p,d,.28,.28,z+.22,z+1.3);boite(s,'taille',p,d,.36,.36,z+1.3,z+1.44,True);statue(L,p,z+1.44,1.35,PI,vis,np.array([-d[1],d[0]]),g)
    # lanternes sur consoles
    for sg in(-1,1):
        p=c+v*sg*1.75;L.tube([[*(c+v*sg*.76),z+1.6],[*(c+v*sg*1.3),z+1.75],[*p,z+2.2]],.03,FER,5 if vis else 3);L.rev(p,[(.02,z+2.14),(.06,z+2.18),(.11,z+2.22),(.11,z+2.25)],6,FER);L.rev(p,[(.095,z+2.25),(.175,z+2.68)],6,(.62,.57,.46));L.rev(p,[(.21,z+2.68),(.215,z+2.71),(.14,z+2.82),(.07,z+2.88),(.07,z+2.93),(.02,z+3.0),(0,z+3.08)],6,FER)
        for q_ in range(6 if vis else 0):
            w_=np.array([np.cos(q_*np.pi/3),np.sin(q_*np.pi/3)]);L.poutre([*(p+w_*.10),z+2.24],[*(p+w_*.182),z+2.69],.016,.016,FER)
    R=2.85;m=88 if vis else 20;T=np.arange(m)*2*np.pi/m;P=[c+R*np.array([np.cos(x),np.sin(x)]) for x in T]
    for i in range(m):
        a,b=P[i],P[(i+1)%m];L.poutre([*a,z],[*a,z+1.12],.024,.024,FER)
        for q in((.1,.9,1.06) if vis else (.15,1.05)):L.poutre([*a,z+q],[*b,z+q],.03,.025,FER)
    L.pose(s,'mobilier')
def place(s,leger,sol):
    fontaine(s,sol(26.0,5.5),leger);calvaire(s,sol(40.6,10.5),not leger)
