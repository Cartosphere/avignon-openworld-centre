"""Tour Philippe-le-Bel, Villeneuve-lès-Avignon (carré villeneuve).
Plan, hauteurs, partie haute et tourelle : LiDAR HD (IGN). Mâchicoulis, échauguettes, bretèche et place des ouvertures : photos libres de Wikimedia Commons, consultées et non reproduites. Faces nord et est, porte : non documentées, laissées sobres."""
import numpy as np
from prim import *
import monuments as M
from shapely.geometry import Point
SO,SE,NE,NO=[np.array(p) for p in((5.0,31.3),(20.0,34.5),(21.4,46.0),(5.0,46.9))]
HA=[np.array(p) for p in((5.0,42.6),(11.4,42.6),(11.4,46.54),(5.0,46.9))]   # partie haute, au nord-ouest
Z1,Z2=57.3,64.7;MAT='pierre'
def est(b):return b['nature']=='Tour, donjon' and b['P'].distance(Point(12,40))<8
def _n(a,c):u=(c-a)/np.hypot(*(c-a));return u,np.array([u[1],-u[0]])        # contour direct : normale sortante à droite
def fente(s,p,u,N,z,h=1.5,w=.14):e=N*.03;s.quad('sombre',[[*(p-u*w/2+e),z],[*(p+u*w/2+e),z],[*(p+u*w/2+e),z+h],[*(p-u*w/2+e),z+h]])
def echauguette(s,c,r,zb,zh,n=20):
    """tourelle d'angle ronde sur cul-de-lampe à ressauts, parapet et merlons"""
    P=[(.15,zb)]
    for i in range(5):q=.35+(r-.35)*(i+1)/5;P+=[(q-.12,zb+.42*i+.08),(q,zb+.42*i+.2),(q,zb+.42*(i+1))]
    P+=[(r,zh),(r-.4,zh),(r-.4,zh-1.6),(.01,zh-1.6)];tour(s,MAT,c,P,n)
def place(s,sol):
    g=min(float(sol(*(p+(p-np.array([13,39.5]))*.06))) for p in(SO,SE,NE,NO))-1.2;C=[SO,SE,NE,NO];n0=sum(s.ntri().values())
    for i in range(4):
        a,c=C[i],C[(i+1)%4];u,N=_n(a,c);L=np.hypot(*(c-a));ouv=[]
        if i==3:ouv=[arc(L-7.6,.42,40.2,41.7,0,2)]                          # face ouest : baie grillée
        if i==0:ouv=[arc(5.2,.3,38.5,39.8,0,2),arc(9.8,.3,47.5,48.8,0,2)]
        if i==1:ouv=[arc(6.,.3,41.,42.4,0,2)]
        ouv=[np.array([[o[:,0].min(),o[:,1].min()],[o[:,0].max(),o[:,1].min()],[o[:,0].max(),o[:,1].max()],[o[:,0].min(),o[:,1].max()]]) for o in ouv]
        mur(s,MAT,a,c,g,Z1,ouv,.7)
        for t,z in{3:((.34,46.5),(.55,49.8),(.72,44.)),0:((.3,43.),(.62,36.),(.8,52.5)),1:((.35,50.),(.7,36.5)),2:((.3,48.),(.62,40.))}[i]:fente(s,a+u*L*t,u,N,z)
        # assise en ressaut au pied, bossages espacés sur le tiers bas
        r=np.random.default_rng(i)
        for _ in range(26):t=r.uniform(.05,.93)*L;z=g+2+r.random()**1.5*15;w=r.uniform(.25,.55);boite(s,MAT,a+u*t+N*.03,u,w,.06,z,z+.16,True)
    # terrasse, chemin de ronde
    s.tri(MAT,np.array([[*p,Z1-.02] for p in C]),np.array([[0,1,2],[0,2,3]]))
    for a,c,m in((SO,SE,1),(SE,NE,1),(NE,HA[2],0),(HA[0],SO,0)):
        u,N=_n(a,c);L=np.hypot(*(c-a));a_,c_=a+u*(1.2 if a is not HA[0] else .2),c-u*(1.2 if c is not HA[2] else .1)
        if m:M.machicoulis(s,a_,c_,N,Z1,MAT,.55,.95)
        else:
            boite(s,MAT,(a_+c_)/2-N*.2,u,np.hypot(*(c_-a_))/2,.25,Z1-.1,Z1+1.25,True)
            for t in np.arange(1.2,np.hypot(*(c_-a_))-.5,1.55):boite(s,MAT,a_+u*t+N*.14,u,.17,.16,Z1-.95,Z1-.5,True)
    echauguette(s,SO+[.75,.75],1.55,54.6,59.7);echauguette(s,SE+[-.75,.6],1.6,54.9,59.4);echauguette(s,NE+[-.85,-.75],1.6,54.9,59.4)
    # bretèche de la face sud, près de l'angle
    u,N=_n(SO,SE);p=SO+u*2.6
    for e in(-.7,0,.7):boite(s,MAT,p+u*e+N*.25,u,.13,.25,52.4,53.);boite(s,MAT,p+u*e+N*.4,u,.13,.4,53.,53.6)
    boite(s,MAT,p+N*.42,u,.95,.42,53.6,56.1,True)
    # partie haute
    for i in range(4):
        a,c=HA[i],HA[(i+1)%4];u,N=_n(a,c);mur(s,MAT,a,c,Z1-.1,Z2,(),.6)
        if i in(2,3):M.machicoulis(s,a+u*.05,c-u*.05,N,Z2,MAT,.55,.9,(.55 if i==3 else 0,.55 if i==2 else 0))
        else:M.creneaux(s,MAT,a,c,Z2,N,1.2,.8,.9,.45,.75)
    s.tri(MAT,np.array([[*p,Z2-.02] for p in HA]),np.array([[0,1,2],[0,2,3]]));u,N=_n(HA[0],HA[1]);p=HA[0]+u*3.6
    s.quad('sombre',[[*(p-u*.5+N*.03),Z1],[*(p+u*.5+N*.03),Z1],[*(p+u*.5+N*.03),Z1+2.1],[*(p-u*.5+N*.03),Z1+2.1]])
    # tourelle de guet
    c=np.array([5.5,42.75]);pr=[(.12,52.8)]
    for i in range(6):q=.3+.85*(i+1)/6;pr+=[(q-.08,52.8+.32*i+.06),(q,52.8+.32*i+.16),(q,52.8+.32*(i+1))]
    pr+=[(1.12,68.2),(.8,68.2),(.8,67.6),(.01,67.6)];tour(s,MAT,c,pr,18)
    for t in np.arange(5)*2*np.pi/5+.3:d=np.array([np.cos(t),np.sin(t)]);boite(s,MAT,c+d*.96,np.array([-d[1],d[0]]),.38,.16,68.15,69.0)
    for z in(56.,59.8,63.6):fente(s,c+np.array([-1.13,0]),np.array([0.,-1.]),np.array([-1.,0.]),z,1.)
    print('tour Philippe-le-Bel',sum(s.ntri().values())-n0,'triangles, pied',round(g,1))
def arbres(A):
    A=np.asarray(A);k=(A[:,0]>2)&(A[:,0]<24)&(A[:,1]>28.5)&(A[:,1]<49.5);print('arbres retirés de la tour',int(k.sum()));return A[~k]
