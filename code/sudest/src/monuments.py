import numpy as np,json,pickle
from prim import *
from shapely.geometry import shape,box,Polygon
from shapely import affinity
from shapely.ops import unary_union
from scipy import ndimage as nd
mnt=np.load('data/mnt.npy');D=np.load('data/mns_bati.npy')
sol=lambda x,y:nd.map_coordinates(mnt,[np.atleast_1d(y)+461.5,np.atleast_1d(x)+471.5],order=1,mode='nearest')
def cathedrale(s):
    # clocher : massif, deux étages d'arcades, tambour octogonal, coupole, Vierge dorée
    c=np.array([72.,11.2]);u=np.array([1,0.]) ;a=np.radians(-4);u=np.array([np.cos(a),np.sin(a)])
    prisme(s,'pierre',rect(c,u,6.1,6.1),44,65.5)
    for r,z0,z1 in((6.35,65.3,65.9),(5.9,72.6,73.3),(5.9,79.4,80.1)):boite(s,'pierre',c,u,r,r,z0,z1,True)
    for r,z0,z1,w in((5.55,65.9,72.6,1.15),(5.2,73.3,79.4,1.05)):
        q=rect(c,u,r,r)
        for i in range(4):
            A,B=q[i],q[(i+1)%4];L=2*r;mur(s,'pierre',A,B,z0,z1,[arc(L*f,w,z0+1.,z1-w-1.1) for f in (.29,.71)],ep=1.)
            for f in(.02,.5,.98):boite(s,'pierre',A+(B-A)*f+np.array([(B-A)[1],-(B-A)[0]])/L*.12,(B-A)/L,.32,.16,z0,z1-.05)
        prisme(s,'pierre',q,z1-.05,z1)
    q=rect(c,u,5.7,5.7)
    for i in range(4):
        A,B=q[i],q[(i+1)%4];d=(B-A)/11.4
        for k in np.linspace(.3,11.1,13):boite(s,'pierre',A+d*k-np.array([d[1],-d[0]])*.2,d,.13,.13,80.1,81.)
        boite(s,'pierre',(A+B)/2-np.array([d[1],-d[0]])*.2,d,5.7,.2,81.,81.25,True)
        boite(s,'pierre',A,d,.42,.42,80.1,81.6);tour(s,'pierre',A,[(.42,81.6),(.12,82.7),(.22,82.9),(0,83.3)],8)
    o=reg(c,3.75,8,np.pi/8)
    for i in range(8):A,B=o[i],o[(i+1)%8];L=np.hypot(*(B-A));mur(s,'pierre',A,B,80.1,85.2,[arc(L/2,.55,81.1,83.3)],ep=.5)
    tour(s,'pierre',c,[(4.05,85.1),(4.05,85.5),(3.6,85.6),(3.3,86.7),(2.6,87.6),(1.6,88.2),(1.5,88.3),(1.5,89.),(1.75,89.1),(1.75,89.4),(1.2,89.5),(1.1,91.4),(1.4,91.5),(1.4,91.8),(0,91.81)],16)
    # Vierge : corps drapé, bras, tête, couronne
    z=91.8;tour(s,'or',c,[(1.0,z),(1.12,z+.25),(.98,z+1.2),(.8,z+2.5),(.72,z+3.3),(.82,z+4.0),(.86,z+4.4),(.62,z+4.75),(.24,z+4.92),(.22,z+5.05)],14)
    tour(s,'or',c,[(.05,z+4.95),(.3,z+5.15),(.37,z+5.45),(.32,z+5.75),(.36,z+5.8),(.42,z+6.15),(.3,z+6.0),(0,z+6.02)],12)
    for sg in(-1,1):
        e=c+np.array([-.25,sg*.75]);f=c+np.array([-.95,sg*.95])
        for t in np.linspace(0,1,5):p=e+(f-e)*t;tour(s,'or',p,[(.02,z+4.2-t*.9-.2),(.2,z+4.2-t*.9),(.02,z+4.2-t*.9+.22)],6)
    # croix de l'abside / lanterne octogonale
    c=np.array([104.,15.]);o=reg(c,4.1,8,np.pi/8)
    for i in range(8):A,B=o[i],o[(i+1)%8];L=np.hypot(*(B-A));mur(s,'pierre',A,B,60.5,67.6,[arc(L/2,.6,63,65.7)],ep=.5)
    tour(s,'pierre',c,[(4.5,67.5),(4.5,68.),(4.2,68.05),(2.2,70.3),(.8,71.),(.5,71.2),(.35,72),(0,72.6)],8,np.pi/8)
def beffroi(s,P):
    c=np.array(P.centroid.coords[0]);m=np.asarray(P.minimum_rotated_rectangle.exterior.coords);u=(m[1]-m[0])/np.hypot(*(m[1]-m[0]));r=4.75
    boite(s,'pierre',c,u,r+.45,r+.45,52.9,53.6,True);q=rect(c,u,r+.4,r+.4)
    for i in range(4):
        A,B=q[i],q[(i+1)%4];L=np.hypot(*(B-A));d=(B-A)/L;N=np.array([d[1],-d[0]]);creneaux(s,'pierre',A,B,53.6,N,.7,.55,.75,.3,.55);boite(s,'pierre',A-(A-c)*.05,d,.5,.5,53.6,57);tour(s,'pierre',A-(A-c)*.05,[(.62,57),(.62,57.3),(.05,60.4)],8)
        for k in np.arange(.4,L,.8):boite(s,'pierre',A+d*k,d,.15,.28,52.2,52.95,True)
    o=reg(c,3.3,8,np.pi/8+np.arctan2(u[1],u[0]))
    for i in range(8):
        A,B=o[i],o[(i+1)%8];L=np.hypot(*(B-A));mur(s,'pierre',A,B,53.6,62.2,[arc(L/2,.62,56,59.4,.6)],ep=.6);boite(s,'pierre',A,(A-c)/3.3,.35,.22,53.6,62.4);tour(s,'pierre',A,[(.36,62.4),(.36,62.7),(.02,64.9)],6)
    tour(s,'pierre',c,[(3.6,62.1),(3.6,62.6),(2.7,62.7),(2.6,64.2),(.32,71.),(.55,71.2),(0,72)],8,np.pi/8)
    for i in range(8):
        for t in np.linspace(.12,.9,8):r=2.6+(.32-2.6)*t;p=c+(o[i]-c)/3.3*r;boite(s,'pierre',p,(o[i]-c)/3.3,.16,.09,64.2+6.8*t,64.55+6.8*t)
    # Jacquemart : cloche
    tour(s,'or',c,[(1.1,57.2),(.9,57.6),(.6,58.6),(.35,58.9),(0,59)],12)
def oriente(Q,h,z):
    """retourne le quad si sa normale ne va pas vers (h, z)"""
    n=np.cross(np.subtract(Q[1],Q[0]),np.subtract(Q[2],Q[0]));return Q if n@np.array([h[0],h[1],z])>=0 else Q[::-1]
def pont(s,zw,deck):
    """Pont Saint-Bénézet : 4 arches, avant-becs, tablier, chapelle Saint-Nicolas"""
    a=np.array([-72.5,177.2]);b=np.array([-172.,315.5]);L=np.hypot(*(b-a));u=(b-a)/L;v=np.array([-u[1],u[0]]);w=2.45
    pi=[38.,83.5,125.];P0=[0]+pi+[L];zd=lambda t:deck(a+u*t)
    top=np.array([[t,zd(t)] for t in np.linspace(0,L,34)]);z0=zw-2
    pol=Polygon(np.r_[[[0,z0]],[[L,z0]],top[::-1]]);A=[]
    for i in range(4):
        e0=P0[i]+(4. if i else 8.);e1=P0[i+1]-(4. if i<3 else 6.);m=(e0+e1)/2;r=(e1-e0)/2;zs=zw+1.6;zc=min(zd(m)-1.3,zs+r*.62);t=np.linspace(0,np.pi,25);A.append(np.r_[[[e0,z0-1]],[[e1,z0-1]],np.c_[m+r*np.cos(t),zs+(zc-zs)*np.sin(t)]])
    pol=pol.difference(unary_union([Polygon(q) for q in A]))
    polys=getattr(pol,'geoms',[pol])
    for g in polys:
        r=np.asarray(orient(g).exterior.coords)[:-1];n=len(r);t=tr.triangulate(dict(vertices=r,segments=[(i,(i+1)%n) for i in range(n)]),'p');V=t['vertices'];F=t['triangles']
        for sg in(-1,1):s.tri('pierre',np.c_[a+V[:,:1]*u+v*w*sg,V[:,1]],F if sg<0 else F[:,::-1])
        for i in range(n):
            p,q=r[i],r[(i+1)%n];x=lambda k,sg:[*(a+u*k[0]+v*w*sg),k[1]];s.quad('pierre',oriente([x(p,-1),x(p,1),x(q,1),x(q,-1)],u*(q[1]-p[1]),p[0]-q[0]))
    # archivoltes en saillie + avant-becs + parapets
    for q in A:
        m=q[2:]
        for i in range(len(m)-1):
            p0,p1=m[i],m[i+1];d=p1-p0;d=d/np.hypot(*d);nn=np.array([d[1],-d[0]])*.7
            for sg in(-1,1):
                x=lambda k:[*(a+u*k[0]+v*(w+.12)*sg),k[1]];Q=[x(p0),x(p1),x(p1+nn),x(p0+nn)];s.quad('pierre',Q if sg>0 else Q[::-1]);
    for t in pi:
        c=a+u*t;z1=zd(t)-3.4
        for sg in(-1,1):
            R=np.array([c-u*4+v*w*sg*.9,c+u*4+v*w*sg*.9,c+u*2.2+v*sg*(w+3.8),c+v*sg*(w+6.2),c-u*2.2+v*sg*(w+3.8)]);R=np.asarray(orient(Polygon(R)).exterior.coords)[:-1];cc=c+v*sg*w;prisme(s,'pierre',R,z0,z1,False);prisme(s,'pierre',R,z1,z1+2.4,True,R*.25+cc*.75)
    for sg in(-1,1):
        for i in range(33):
            if 76<top[i][0]<90 and sg<0:continue
            p,q=top[i],top[i+1];o=v*(w-.18)*sg;d=np.array
            for (e0,e1,k) in((.18,.18,1),(-.18,-.18,-1)):
                x=lambda k2,h,e:[*(a+u*k2[0]+o+v*e*sg),k2[1]+h];Q=[x(p,-.05,e0),x(q,-.05,e0),x(q,.95,e0),x(p,.95,e0)];s.quad('pierre',Q if sg*k<0 else Q[::-1])
            Q=[x(p,.95,.18),x(q,.95,.18),x(q,.95,-.18),x(p,.95,-.18)];s.quad('pierre',Q if sg<0 else Q[::-1])
    # chapelle Saint-Nicolas, sur la 2e pile, côté amont/aval
    t=83.5;c=a+u*t-v*(w+1.2);zc=zd(t);h=4.6
    q=rect(c,u,h,3.1)
    for i in range(4):
        A_,B_=q[i],q[(i+1)%4];l=np.hypot(*(B_-A_));mur(s,'pierre',A_,B_,zc-8,zc+4.6,[arc(l/2,.45,zc+.9,zc+2.6)]+([arc(l/2,.5,zc-5,zc-3.2)] if i==0 else []),ep=.5)
    A_,B_=c-u*(h+.25),c+u*(h+.25);zt=zc+4.6
    for sg in(-1,1):s.quad('tuile',[[*(A_+v*sg*3.4),zt-.1],[*(B_+v*sg*3.4),zt-.1],[*B_,zt+1.6],[*A_,zt+1.6]][::-sg])
    for e in(A_+u*.25,B_-u*.25):
        T=np.array([[*(e-v*3.1),zt],[*(e+v*3.1),zt],[*e,zt+1.5]]);s.tri('pierre',np.r_[T],[[0,1,2],[0,2,1]])
    p=c-v*3.1;tour(s,'pierre',p,[(1.9,zc-8),(1.9,zc+3.4),(2.05,zc+3.45),(0,zc+4.6)],10)
def remparts(s,lignes,sortie):
    for g in lignes:
        X=np.asarray(g.coords)[:,:2]
        for p,q in zip(X[:-1],X[1:]):
            L=np.hypot(*(q-p))
            if L<.4:continue
            u=(q-p)/L;N=np.array([u[1],-u[0]]);m=(p+q)/2
            if (m-sortie)@N<0:p,q=q,p;u=-u;N=-N
            t=np.linspace(0,1,max(2,int(L/2)));xy=p+(q-p)*t[:,None];z=D[((xy[:,1]+462)/.5).astype(int).clip(0,1967),((xy[:,0]+472)/.5).astype(int).clip(0,1767)];zt=np.nanmedian(z) if np.isfinite(z).any() else 27.;zt=min(zt,zb0_+9.5) if (zb0_:=float(sol(*((p+q)/2-N*4))[0])) else zt;zb=sol(xy[:,0],xy[:,1]).min()-1
            a,b=p+N*1.2,q+N*1.2;zm=zt-1.5
            c0=dict(vertices=None)
            s.quad('rempart',[[*a,zb],[*b,zb],[*b,zm+.9],[*a,zm+.9]]);ai,bi=p-N*1.2,q-N*1.2;s.quad('rempart',[[*bi,zb],[*ai,zb],[*ai,zt],[*bi,zt]])
            s.quad('pierre',[[*(a+N*.55),zt],[*(b+N*.55),zt],[*bi,zt],[*ai,zt]]);s.quad('rempart',[[*(a+N*.55),zm+.9],[*(b+N*.55),zm+.9],[*(b+N*.55),zt],[*(a+N*.55),zt]]);s.quad('pierre',[[*a,zm+.9],[*b,zm+.9],[*(b+N*.55),zm+.9],[*(a+N*.55),zm+.9]][::-1])
            for e,o in((p,-1),(q,1)):s.quad('rempart',oriente([[*(e+N*1.2),zb],[*(e-N*1.2),zb],[*(e-N*1.2),zt],[*(e+N*1.2),zm+.9]],u*o,0));s.tri('rempart',np.array([[*(e+N*1.2),zm+.9],[*(e+N*1.75),zm+.9],[*(e-N*1.2),zt]]),[[0,1,2],[0,2,1]])
            for k in np.arange(.5,L,1.15):boite(s,'pierre',a+u*k+N*.25,u,.17,.3,zm-.1,zm+.92,True)
            creneaux(s,'pierre',a+N*.55,b+N*.55,zt,N,1.25,.8,1.1,.42,.75)
            if L>2:s.quad('pierre',[[*(ai+N*.3),zt],[*(bi+N*.3),zt],[*(bi+N*.3),zt+.02],[*(ai+N*.3),zt+.02]])

def machicoulis(s,a,c,N,z,mat='pierre',sail=.55,pas=1.0,ext=(0.,0.)):
    """couronnement de tour : consoles, arcs, parapet en encorbellement, merlons ; z = niveau de la terrasse"""
    a=np.asarray(a,'f8');c=np.asarray(c,'f8');L=np.hypot(*(c-a))
    if L<1.5:return creneaux(s,mat,a,c,z,N)
    u=(c-a)/L;n=max(2,int(round(L/pas)));p=L/n
    for i in range(n+1):
        q=a+u*min(max(i*p,.12),L-.12);boite(s,mat,q+N*sail*.3,u,.13,sail*.3,z-1.55,z-.98,True);boite(s,mat,q+N*sail*.5,u,.13,sail*.5,z-1.,z-.42,True)
    A,C=a-u*sail*.0+N*sail,c+N*sail;sens=np.array([u[1],-u[0]])@N>0
    if not sens:A,C=C,A;u=-u
    e0,e1=ext if sens else ext[::-1];prof=[[-e0,z-.42]]
    for i in range(n):
        m=(i+.5)*p;w=p/2-.13;prof.append([i*p+.13 if i else .131,z-.42])
        prof+=[[m-w*np.cos(t),z-.42+w*.62*np.sin(t)] for t in np.linspace(.35,np.pi-.35,5)]
        prof.append([(i+1)*p-.13-(0 if i<n-1 else .001),z-.42])
    prof+=[[L+e1,z-.42],[L+e1,z+.9],[-e0,z+.9]];mur(s,mat,A,C,0,0,(),prof=np.array(prof))
    m=(a+c)/2;U_=(C-A)/L;A2,C2=A-U_*e0,C+U_*e1;Q_=[[*A2,z-.05],[*C2,z-.05],[*(C2-N*(sail+.4)),z-.05],[*(A2-N*(sail+.4)),z-.05]];s.quad(mat,Q_);s.quad(mat,[[*p_[:2],z-.12] for p_ in Q_[::-1]]);u_=(c-a)/L;creneaux(s,mat,a+N*sail-u_*max(0,ext[0]-.01),c+N*sail+u_*max(0,ext[1]-.01),z+.45,N,1.35,.85,1.25,.45,.45)
def courtine(s,a,c,N,zb,zt,mat='pierre',ep=.55):
    """mur de forteresse : contreforts reliés par des arcs brisés, baies étroites"""
    a=np.asarray(a,'f8');c=np.asarray(c,'f8');L=np.hypot(*(c-a));u=(c-a)/L
    if np.array([u[1],-u[0]])@N<0:a,c=c,a;u=-u
    n=max(1,int(round((L-1.4)/5.6)));p=(L-1.4)/n;w=(p-1.4)/2;ys=zt-5.1;prof=[[0,ys]]
    for i in range(n):
        m=1.4+i*p+w;o=arc(m,w,ys,ys,.35,10)[::-1];prof+=[[q[0],q[1]] for q in o]
    prof+=[[L,ys],[L,zt],[0,zt]];mur(s,mat,a+N*ep,c+N*ep,0,0,(),prof=np.array(prof))
    for i in range(n):
        m=1.4+i*p+w;o=arc(m,w,ys,ys,.35,10)
        for q,r in zip(o[:-1],o[1:]):x=lambda k,e:[*(a+u*k[0]+N*e),k[1]];s.quad(mat,[x(r,ep),x(q,ep),x(q,0),x(r,0)])
        for z_,w_,h_ in((zt-6.6,.5,1.2),(zt-12.5,.7,1.7)):
            if z_-1>zb+3:fenetre(s,a+u*m,u,N,w_,h_,z_)
    for i in range(n+1):boite(s,mat,a+u*(.7+i*p)+N*ep/2,u,.7,ep/2,zb,ys+.02)
def fenetre(s,p,u,N,w,h,z,mat='pierre'):
    e=N*.03;s.quad('sombre',[[*(p-u*w/2+e),z],[*(p+u*w/2+e),z],[*(p+u*w/2+e),z+h],[*(p-u*w/2+e),z+h]] if np.array([u[1],-u[0]])@N>0 else [[*(p+u*w/2+e),z],[*(p-u*w/2+e),z],[*(p-u*w/2+e),z+h],[*(p+u*w/2+e),z+h]])
    for sg in(-1,1):boite(s,mat,p+u*sg*(w/2+.09)+N*.05,u,.09,.07,z-.05,z+h+.12)
    boite(s,mat,p+N*.07,u,w/2+.2,.1,z-.16,z-.02,True);boite(s,mat,p+N*.05,u,w/2+.18,.07,z+h,z+h+.18,True)
def tourelles(s,P,u,N,z):
    """porte des Champeaux : deux tourelles octogonales sur culs-de-lampe, bretèche crénelée. P(s,dep) -> xy ; z(y) -> altitude"""
    for c_ in(10.6,17.5):
        c=P(c_,.55);ph=np.pi/8+np.arctan2(u[1],u[0]);tour(s,'pierre',c,[(.12,z(16.7)),(.45,z(17.3)),(.5,z(17.6)),(.95,z(18.4)),(1.,z(18.7)),(1.45,z(19.5)),(1.5,z(19.8)),(1.78,z(20.3)),(1.78,z(20.6)),(1.68,z(20.7)),(1.68,z(26.4)),(1.78,z(26.5)),(1.78,z(26.75)),(1.66,z(26.8)),(1.66,z(33.6)),(2.02,z(34.2)),(2.02,z(35.1)),(1.7,z(35.1)),(1.7,z(35.0))],8,ph)
        o=reg(c,2.02*np.cos(np.pi/8),8,ph+np.pi/8)
        for q in o:d=(q-c)/np.hypot(*(q-c));t=np.array([-d[1],d[0]]);boite(s,'pierre',q-d*.14,t,.42,.14,z(35.05),z(35.95))
        tour(s,'pierre',c,[(1.66,z(35.)),(1.5,z(35.6)),(.12,z(41.6)),(.24,z(41.75)),(.2,z(41.95)),(0,z(42.3))],8,ph)
        for q in reg(c,1.,8,ph):
            d=q-c
            for t in np.linspace(.08,.9,8):r=1.52+(.12-1.52)*t;boite(s,'pierre',c+d*r,d,.13,.07,z(35.6+6*t),z(35.82+6*t))
        for a_ in(np.pi/2,np.pi/4,3*np.pi/4):
            d=u*np.cos(a_)+N*np.sin(a_);t=np.array([-d[1],d[0]]);q=c+d*1.68*np.cos(np.pi/8)
            for y_ in(22.8,29.2):s_=np.array([t[1],-t[0]])@d>0;tt=t if s_ else -t;s.quad('sombre',[[*(q-tt*.08+d*.03),z(y_)],[*(q+tt*.08+d*.03),z(y_)],[*(q+tt*.08+d*.03),z(y_+1.3)],[*(q-tt*.08+d*.03),z(y_+1.3)]])
    a,b=P(12.2,-.2),P(15.9,-.2);machicoulis(s,a,b,N,z(25.6),'pierre',.75,.75);boite(s,'pierre',P(14.05,-.35),u,1.9,.25,z(20),z(26.5))
