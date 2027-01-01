"""Notre-Dame des Doms, volume par volume, d'après le LiDAR HD (repère s vers l'est, d vers le nord, axe à 7°, origine au clocher).
Hauteurs relevées : porche 53-56 m, massifs du clocher 64 m, nef 60-64 m, croisée 64 m et lanterne 71 m, chapelles 55-58 m."""
import numpy as np
from prim import *
from stpierre import ruban
A0=np.radians(7.);U=np.array([np.cos(A0),np.sin(A0)]);V=np.array([-U[1],U[0]]);O=np.array([72.,11.5]);B0=43.4
P=lambda a,b:O+U*a+V*b
def face(s,mat,Q,d,uv=None):
    Q=np.asarray(Q,float);n=np.cross(Q[1]-Q[0],Q[2]-Q[0])
    if n@np.asarray(d,float)<0:Q=Q[::-1]
    s.add(mat,Q,[[0,1,2],[0,2,3]],Q[:,:2] if mat=='toit' else uvpierre(Q))
def bloc(s,s0,s1,d0,d1,z,ouv={},corn=True):
    """volume à murs droits ; ouv={'n':[...],'s':[...]} baies cintrées (position, demi-largeur, bas, haut)"""
    c={'s':((s0,d0),(s1,d0)),'e':((s1,d0),(s1,d1)),'n':((s1,d1),(s0,d1)),'o':((s0,d1),(s0,d0))}
    for k,(a,b) in c.items():
        mur(s,'pierre',P(*a),P(*b),B0,z,[arc(x,w,zb,zh-w,0,8) for x,w,zb,zh in ouv.get(k,())],ep=.55,fond=None if k=='o' else 'sombre')
        if corn:m=(np.array(a)+b)/2;l=np.hypot(b[0]-a[0],b[1]-a[1])/2;boite(s,'pierre',P(*m),(U if k in'sn' else V),l+.18,.2,z-.32,z,True)
def plat(s,s0,s1,d0,d1,z,mat='toit'):face(s,mat,[[*P(s0,d0),z],[*P(s1,d0),z],[*P(s1,d1),z],[*P(s0,d1),z]],[0,0,1])
def pente(s,s0,s1,d0,d1,z0,z1,mat='toit'):
    """un pan : z0 au bord d0, z1 au bord d1"""
    face(s,mat,[[*P(s0,d0),z0],[*P(s1,d0),z0],[*P(s1,d1),z1],[*P(s0,d1),z1]],[0,0,1])
def pignon(s,x,d0,dm,d1,z0,zm,z1,sg):
    q=np.array([[*P(x,d0),z0],[*P(x,d1),z1],[*P(x,dm),zm]]);n=np.cross(q[1]-q[0],q[2]-q[0]);s.tri('pierre',q,[[0,1,2]] if n[:2]@U*sg>0 else [[0,2,1]])
def nef(s,s0,s1,d0,d1,z,f,pig=(1,1),mat='toit'):
    m=(d0+d1)/2;pente(s,s0,s1,d0-.35,m,z-.15,f,mat);pente(s,s0,s1,d1+.35,m,z-.15,f,mat)
    if pig[0]:pignon(s,s0,d0,m,d1,z,f,z,-1)
    if pig[1]:pignon(s,s1,d0,m,d1,z,f,z,1)
def contreforts(s,X,d,sg,z,l=.55,e=.8):
    for x in X:
        c=P(x,d+sg*e/2);boite(s,'pierre',c,U,l,e/2,B0,z-1.4);Q=[[*P(x-l,d+sg*e),z-1.4],[*P(x+l,d+sg*e),z-1.4],[*P(x+l,d),z-.5],[*P(x-l,d),z-.5]];face(s,'pierre',Q,[0,0,1])
        for q in(-l,l):T=np.array([[*P(x+q,d+sg*e),z-1.4],[*P(x+q,d),z-1.4],[*P(x+q,d),z-.5]]);s.tri('pierre',T,[[0,1,2],[0,2,1]])
def cathedrale(s,leger=False):
    # porche : toit de pierre à deux pans, baie latérale (la façade à colonnes est dans horloge.porche)
    bloc(s,-11.9,-5.4,-5.4,5.4,53.4,{'s':[(3.2,1.05,45.6,49.8)],'n':[(3.3,1.05,45.6,49.8)],'o':[(3.62,2.75,44.8,52.5)]});nef(s,-12.1,-5.4,-5.4,5.4,53.5,56.6,(0,0),'pierre')
    # massifs de part et d'autre du clocher, puis étage bas
    bloc(s,-6.1,-1.2,5.7,9.3,64.2);plat(s,-6.1,-1.2,5.7,9.3,64.2,'pierre');bloc(s,-6.1,-1.2,-9.3,-5.7,64.2);plat(s,-6.1,-1.2,-9.3,-5.7,64.2,'pierre')
    for d,sg in((-9.3,-1),(9.3,1)):boite(s,'pierre',P(-3.65,d+sg*.12),U,2.6,.14,55.6,55.95,True)
    # nef et chœur
    bloc(s,4.8,27.4,-7.2,8.2,60.4,{'s':[(x,.55,56.8,59.4) for x in(4.,9.,14.,19.)],'n':[(x,.5,58.2,59.6) for x in(4.,9.,14.,19.)]});nef(s,4.8,27.4,-7.2,8.2,60.4,64.1)
    contreforts(s,(6.8,11.6,16.4,25.8),-7.2,-1,60.4);contreforts(s,(6.8,11.6,16.4,21.2,25.8),8.2,1,60.4,.5,.6)
    bloc(s,36.2,44.,-7.2,8.2,60.4,{'s':[(4.,.6,55.5,59.2)]});nef(s,36.2,44.,-7.2,8.2,60.4,64.,(1,0))
    n=7;t=np.linspace(-np.pi/2,np.pi/2,n+1);r=7.7;c=np.array([44.,.5]);R=[c+r*np.array([np.cos(x)*.86,np.sin(x)]) for x in t]
    for i in range(n):
        a,b=P(*R[i]),P(*R[i+1]);L=np.hypot(*(b-a));mur(s,'pierre',a,b,B0,60.,[arc(L/2,.55,54.,58.4,0,8)] if i%2 else [],ep=.5);boite(s,'pierre',(a+b)/2,(b-a)/L,L/2+.1,.2,59.7,60.,True)
        q=np.array([[*a,59.95],[*b,59.95],[*P(*c),64.]]);s.add('toit',q,[[0,1,2]] if np.cross(q[1]-q[0],q[2]-q[0])[2]>0 else [[0,2,1]],q[:,:2])
        if i:boite(s,'pierre',P(*(R[i]+(R[i]-c)/r*.35)),(P(*R[i])-P(*c))/r,.6,.4,B0,57.6)
    # croisée et lanterne octogonale
    bloc(s,27.4,36.2,-7.8,8.6,62.8);nef(s,27.4,36.2,-7.8,8.6,62.8,65.2)
    o=P(32.2,.6);k=reg(o,4.45,8,np.pi/8+A0)
    for i in range(8):
        a,b=k[i],k[(i+1)%8];L=np.hypot(*(b-a));mur(s,'pierre',a,b,63.,69.6,[arc(L/2,.55,65.4,67.9,0,8)],ep=.45);boite(s,'pierre',a,(a-o)/4.45,.22,.2,63.,69.6)
    tour(s,'pierre',o,[(4.5,69.4),(4.85,69.6),(4.85,69.9),(4.6,69.95),(3.1,71.3),(1.3,72.2),(.55,72.4),(.5,73.3),(0,73.8)],8,np.pi/8+A0)
    # chapelles nord : combles à un pan
    bloc(s,7.8,36.,8.2,17.4,56.4,{'n':[(x,.7,49.5,53.8) for x in(4.8,10.25,16.,22.)]});pente(s,7.8,36.,17.7,8.2,56.2,58.3);contreforts(s,(11.,17.,23.,28.5,34.),17.4,1,56.4,.6,1.1)
    bloc(s,-5.2,5.4,9.3,15.6,55.3);plat(s,-5.2,5.4,9.3,15.6,55.35)
    # côté sud : sacristie, chapelle à pans, bâtiment capitulaire
    bloc(s,-2.8,8.4,-15.,-9.2,54.2,{'s':[(3.,.55,50.,52.4),(7.6,.55,50.,52.4)]});pente(s,-2.8,8.4,-15.3,-7.2,54.1,55.6);bloc(s,-1.2,8.4,-9.2,-7.2,55.,corn=False)
    o=P(20.4,-12.2);k=reg(o,5.2,8,np.pi/8+A0)
    for i in range(8):
        a,b=k[i],k[(i+1)%8];L=np.hypot(*(b-a));mur(s,'pierre',a,b,B0,57.4,[arc(L/2,.6,52.5,55.8,0,8)],ep=.45);boite(s,'pierre',a,(a-o)/5.2,.3,.24,B0,57.4)
    tour(s,'pierre',o,[(5.2,57.2),(5.55,57.4),(5.55,57.7),(5.1,57.75),(4.2,59.6),(2.6,61.),(.9,61.6),(.4,61.7),(.35,62.3),(0,62.6)],8,np.pi/8+A0);bloc(s,16.8,24.,-9.,-7.2,56.8,corn=False)
    bloc(s,27.3,36.4,-19.6,-7.8,55.4,{'s':[(2.5,.6,49.,51.8),(6.4,.6,49.,51.8)]});nef(s,27.3,36.4,-19.6,-7.8,55.4,57.);bloc(s,36.4,45.6,-19.4,-7.2,57.2,{'s':[(2.6,.6,49.,51.8),(6.6,.6,49.,51.8)],'e':[(3.,.6,49.,51.8),(8.,.6,49.,51.8)]});nef(s,36.4,45.6,-19.4,-7.2,57.2,58.6)
