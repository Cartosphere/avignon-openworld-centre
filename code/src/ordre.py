"""Vocabulaire commun des façades redessinées : un repère par façade (x le long du mur, z au-dessus du sol, e en saillie)."""
import numpy as np,triangle as tr
from prim import *
BOIS=(.060,.026,.017);VERRE='sombre'
class Fac:
    """mur de a vers c, l'extérieur à droite de a->c ; g : altitude du zéro"""
    def __init__(o,s,a,c,g=0.,mat='pierre'):
        o.s=s;o.a=np.asarray(a,float);o.c=np.asarray(c,float);o.L=float(np.hypot(*(o.c-o.a)));o.u=(o.c-o.a)/o.L;o.N=np.array([o.u[1],-o.u[0]]);o.g=g;o.m=mat;o.an=float(np.arctan2(o.N[1],o.N[0]))
    def P(o,x,z,e=0.):return [*(o.a+o.u*x+o.N*e),o.g+z]
    def bx(o,x0,x1,z0,z1,e1,e0=-.02,mat=None):boite(o.s,mat or o.m,o.a+o.u*(x0+x1)/2+o.N*(e0+e1)/2,o.u,(x1-x0)/2,(e1-e0)/2,o.g+z0,o.g+z1,True)
    def peint(o,x0,x1,z0,z1,e1,e0,c=BOIS):
        S=Scene();boite(S,'pierre',o.a+o.u*(x0+x1)/2+o.N*(e0+e1)/2,o.u,(x1-x0)/2,(e1-e0)/2,o.g+z0,o.g+z1,True)
        for V,F,U,_ in S.m['pierre']:o.s.add('proc0',V,F,np.tile([.005,.004],(len(V),1)),np.repeat([c],len(V),0))
    def plaque(o,pts,e,c=BOIS):
        """panneau plein peint de contour quelconque"""
        q=np.asarray(pts,float);n=len(q);t=tr.triangulate(dict(vertices=q,segments=[(i,(i+1)%n) for i in range(n)]),'p');v=t['vertices'][:,:2];f=t['triangles'];T=v[f];k=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]);f=np.where((k>0)[:,None],f,f[:,::-1]);V=np.array([o.P(x,z,e) for x,z in v])
        if isinstance(c,str):o.s.tri(c,V,f)
        else:o.s.add('proc0',V,f,np.tile([.005,.004],(len(V),1)),np.repeat([c],len(V),0))
    def ruban(o,pts,e0,e1,l,mat=None,c=None):
        pts=np.array(pts,float);d=np.gradient(pts,axis=0);n=np.c_[-d[:,1],d[:,0]];n/=np.maximum(np.hypot(*n.T),1e-9)[:,None];a,b=pts+n*l/2,pts-n*l/2;P=o.P
        def Q(q):
            if c is None:o.s.quad(mat or o.m,q)
            else:o.s.quad('proc0',q,np.tile([.005,.004],(4,1)),np.repeat([c],4,0))
        for i in range(len(pts)-1):
            q=lambda p,e:P(*p,e)
            Q([q(b[i],e1),q(b[i+1],e1),q(a[i+1],e1),q(a[i],e1)]);Q([q(a[i],e1),q(a[i+1],e1),q(a[i+1],e0),q(a[i],e0)]);Q([q(b[i],e0),q(b[i+1],e0),q(b[i+1],e1),q(b[i],e1)])
        for i,sg in((0,-1),(len(pts)-1,1)):Q([P(*b[i],e0),P(*b[i],e1),P(*a[i],e1),P(*a[i],e0)][::sg])
    def bosse(o,x,z,rx,rz,h,e=0.,n=12):
        t=np.linspace(0,2*np.pi,n,endpoint=False);V=[o.P(x,z,e+h)];F=[]
        for r,k in((.55,.86),(.86,.5),(1.,0.)):V+=[o.P(x+rx*r*np.cos(a),z+rz*r*np.sin(a),e+h*k) for a in t]
        for i in range(n):
            j=(i+1)%n;F.append([0,1+j,1+i])
            for q in(0,1):a=1+q*n;F+=[[a+i,a+j,a+n+j],[a+i,a+n+j,a+n+i]]
        V=np.array(V);F=np.array(F);k=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]])[:,:2]@o.N;o.s.tri(o.m,V,np.where((k>0)[:,None],F,F[:,::-1]))
    def ionique(o,x0,x1,z0,z1,e):
        """chapiteau ionique : tailloir, deux volutes, gorgerin"""
        h=z1-z0;o.bx(x0-.03,x1+.03,z0,z0+h*.14,e+.05);o.bx(x0,x1,z0+h*.14,z1-h*.2,e+.03);o.bx(x0-.12,x1+.12,z1-h*.2,z1,e+.16);r=h*.36
        for g,x in((-1,x0),(1,x1)):t=np.linspace(0,2.6*np.pi,15);o.ruban([(x+g*.02+g*r*(1-.105*k)*np.sin(k)*.9,z1-h*.2-r*.95+r*(1-.105*k)*np.cos(k)) for k in t][::g],e,e+.15,r*.3);o.bosse(x+g*.02,z1-h*.2-r*.95,r*.3,r*.3,.06,e+.12,6)
    def acanthe(o,x0,x1,z0,z1,e):
        """chapiteau composite : deux rangs de feuilles, volutes"""
        h=z1-z0;b=x1-x0;o.bx(x0-.05,x1+.05,z0,z0+h*.09,e+.07);o.bx(x0,x1,z0+h*.09,z1-h*.14,e+.05);o.bx(x0-.13,x1+.13,z1-h*.14,z1,e+.2)
        for m,zb,hh,r in((4,.09,.36,.12),(5,.3,.38,.15)):
            for q in range(m):
                x=x0+b*(q+.5)/m if m==4 else x0+b*q/4;w=b/8.4;t=np.array([0,.3,.6,.82,1.,.93]);l=w*np.array([.85,1.,.95,.75,.45,.2]);k=e+.05+r*np.array([.15,.25,.45,.8,1.25,1.5]);z=z0+h*zb
                for i in range(5):
                    for g in(-1,1):
                        Q=[o.P(x,z+hh*h*t[i],k[i]+.05),o.P(x+g*l[i],z+hh*h*t[i],k[i]-.03),o.P(x+g*l[i+1],z+hh*h*t[i+1],k[i+1]-.03),o.P(x,z+hh*h*t[i+1],k[i+1]+.05)];o.s.quad(o.m,Q);o.s.quad(o.m,Q[::-1])
        for g,x in((1,x0),(-1,x1)):t=np.linspace(0,2.6*np.pi,14);o.ruban([(x+g*.05-g*(.16-.015*k)*np.cos(k),z0+h*.72+(.16-.015*k)*np.sin(k)) for k in t][::g],e,e+.2,.05)
    def pilastre(o,x0,x1,z0,z1,e,ch=.6,ordre='ionique',cann=0):
        o.bx(x0,x1,z0,z1-ch,e);o.bx(x0-.08,x1+.08,z0,z0+.16,e+.1);o.bx(x0-.05,x1+.05,z0+.16,z0+.3,e+.06)
        if cann:
            w=(x1-x0)/cann
            for i in range(cann):o.bx(x0+w*(i+.18),x0+w*(i+.82),z0+.5,z1-ch-.15,e+.035,e-.01)
        getattr(o,ordre)(x0,x1,z1-ch,z1,e)
    def corniche(o,x0,x1,z,prof,e0=-.02):
        """empilement de moulures : [(hauteur, saillie)...]"""
        for h,e in prof:o.bx(x0,x1,z,z+h,e,e0);z+=h
        return z
    def modillons(o,x0,x1,z0,z1,e,pas=.6,l=.18):
        n=max(1,int(round((x1-x0)/pas)))
        for i in range(n+1):x=x0+(x1-x0)*i/n;o.bx(x-l/2,x+l/2,z0,z1,e)
    def perce(o,ouv,z0,z1,ep=.4,fond=None,dos=False,prof=None,mat=None):
        """nu du mur, ouvertures en (x, z au-dessus du zéro)"""
        q=[np.c_[np.asarray(v,float)[:,0],np.asarray(v,float)[:,1]+o.g] for v in ouv];p=None if prof is None else np.c_[np.asarray(prof,float)[:,0],np.asarray(prof,float)[:,1]+o.g]
        mur(o.s,mat or o.m,o.a,o.c,o.g+z0,o.g+z1,q,ep,fond,dos,p)
    def croisee(o,ouv,e=-.28,c=(.30,.29,.27),nx=2,nz=3,l=.07,verre=VERRE):
        """vitrage et menuiserie dans une ouverture de contour quelconque"""
        q=np.asarray(ouv,float);o.plaque(q,e-.03,verre);k=np.r_[q,q[:1]];o.ruban((k-q.mean(0))*[1-l/np.ptp(q[:,0]),1-l/np.ptp(q[:,1])]+q.mean(0),e-.04,e+.03,l*1.2,None,c)
        x0,x1,z0,z1=q[:,0].min(),q[:,0].max(),q[:,1].min(),q[:,1].max();from shapely.geometry import Polygon,LineString;G=Polygon(q).buffer(-.01)
        for i in range(1,nx):
            for g in(lambda g:getattr(g,'geoms',[g]))(LineString([(x0+(x1-x0)*i/nx,z0-1),(x0+(x1-x0)*i/nx,z1+1)]).intersection(G)):
                if not g.is_empty:b=g.bounds;o.peint(b[0]-l/2,b[0]+l/2,b[1],b[3],e+.02,e-.03,c)
        for i in range(1,nz):
            g=LineString([(x0-1,z0+(z1-z0)*i/nz),(x1+1,z0+(z1-z0)*i/nz)]).intersection(G)
            if not g.is_empty:b=g.bounds;o.peint(b[0],b[2],b[1]-l*.35,b[1]+l*.35,e+.01,e-.03,c)
    def texte(o,t,x,z,h,GT,c=(.05,.05,.05),e=.03):
        """lettres posées, centrées en x"""
        GT(o.s,t,lambda a,b,k:o.P(x-a,z+b,k+e-.10),h,c)
R_=lambda x0,x1,z0,z1:np.array([[x0,z0],[x1,z0],[x1,z1],[x0,z1]],float)
def surbaisse(x,w,z0,zs,f,n=8):
    """baie à arc segmentaire : demi-largeur w, naissance zs, flèche f"""
    R=(w*w+f*f)/(2*f);t=np.linspace(np.arcsin(w/R),-np.arcsin(w/R),n+1);return np.r_[[[x-w,z0],[x+w,z0]],np.c_[x+R*np.sin(t),zs+f-R+R*np.cos(t)]]
def quadri(s,mat,Q,double=False):
    s.quad(mat,Q)
    if double:s.quad(mat,Q[::-1])
def toit(s,p,mat='toit'):
    p=np.array(p,float);k=np.cross(p[1]-p[0],p[2]-p[0]);p=p if k[2]>0 else p[::-1];s.add(mat,p,[[0,i,i+1] for i in range(1,len(p)-1)],p[:,:2])
def eperon(s,mat,p,q,w,prof):
    """contrefort en éperon de p (contre le mur) vers q : prof = [(distance, altitude)...] de la crête, bas implicite"""
    p,q=np.asarray(p,float),np.asarray(q,float);D=np.hypot(*(q-p));u=(q-p)/D;v=np.array([-u[1],u[0]])*w/2;zb=prof[0][1];pr=[tuple(k) for k in prof[1:]];W=lambda d,z,g:[*(p+u*d+v*g),z]
    out=np.array([(0,zb),(pr[-1][0],zb)]+pr[::-1],float);n=len(out);t=tr.triangulate(dict(vertices=out,segments=[(i,(i+1)%n) for i in range(n)]),'p');X=t['vertices'];F=t['triangles'];T=X[F];k=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]);F=np.where((k>0)[:,None],F,F[:,::-1])
    s.tri(mat,np.array([W(d,z,-1) for d,z in X]),F);s.tri(mat,np.array([W(d,z,1) for d,z in X]),F[:,::-1])
    for i in range(1,n):a,b=out[i],out[(i+1)%n];s.quad(mat,[W(*a,-1),W(*b,-1),W(*b,1),W(*a,1)][::-1])
