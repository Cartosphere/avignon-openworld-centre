"""Primitives : chaque maillage = (mat, V[n,3], F[m,3], UV[n,2], C[n,3] ou None) dans le repère local (x est, y nord, z haut)"""
import numpy as np,triangle as tr
from shapely.geometry import Polygon
from shapely.geometry.polygon import orient
class Scene:
    def __init__(s):s.trous=[];s.m={}
    def add(s,mat,V,F,UV=None,C=None):
        V=np.asarray(V,'f8').reshape(-1,3);F=np.asarray(F,int).reshape(-1,3)
        if UV is None:UV=np.zeros((len(V),2))
        if getattr(s,'clair',False) and mat=='pierre':mat='taille';C=np.repeat([getattr(s,'teinte',None) or (.93,.87,.75)],len(V),0)
        if mat in('taille','calcaire') and C is None:C=np.repeat([getattr(s,'teinte',None) or (.93,.87,.75)],len(V),0)
        s.m.setdefault(mat,[]).append((V,F,np.asarray(UV,'f8'),None if C is None else np.asarray(C,'f8')))
    def quad(s,mat,p,uv=None,C=None):
        """p: 4 coins sens trigo vus de l'extérieur"""
        p=np.asarray(p,'f8')
        if uv is None:uv=uvpierre(p)
        s.add(mat,p,[[0,1,2],[0,2,3]],uv,C)
    def tri(s,mat,V,F,C=None):
        """triangles non indexés, UV pierre par face"""
        V=np.asarray(V,'f8');F=np.asarray(F,int);P=V[F].reshape(-1,3);n=np.repeat(np.cross(P[1::3]-P[::3],P[2::3]-P[::3]),3,0)
        s.add(mat,P,np.arange(len(P)).reshape(-1,3),uvn(P,n),None if C is None else np.repeat([C],len(P),0))
    def fusion(s,mat):
        L=s.m[mat];o=0;V=[];F=[];U=[];C=[]
        for v,f,u,c in L:V.append(v);F.append(f+o);U.append(u);C.append(c);o+=len(v)
        return np.concatenate(V),np.concatenate(F),np.concatenate(U),(np.concatenate([np.ones((len(v),3)) if c is None else c for (v,_,_,_),c in zip(L,C)]) if any(c is not None for c in C) else None)
    def ntri(s):return {k:sum(len(f) for _,f,_,_ in v) for k,v in s.m.items()}
E_=3.2 # taille du motif pierre
def uvn(P,n):
    n=n/np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-9);h=np.abs(n[:,2])>.75;t=np.c_[-n[:,1],n[:,0]];l=np.linalg.norm(t,axis=1,keepdims=True);t=np.where(l>1e-6,t/np.maximum(l,1e-6),[1.,0.])
    u=np.where(h,P[:,0],(P[:,:2]*t).sum(1));v=np.where(h,P[:,1],P[:,2]);return np.c_[u,v]/E_
def uvpierre(P):
    n=np.cross(P[1]-P[0],P[2]-P[0]);return uvn(P,np.repeat(n[None],len(P),0))
def prisme(s,mat,ring,z0,z1,haut=True,ring2=None,bas=False):
    """anneau xy (trigo) extrudé ; ring2 = anneau du haut (tronc)"""
    a=np.asarray(orient(Polygon(ring)).exterior.coords)[:-1];b=a if ring2 is None else np.asarray(ring2,'f8');n=len(a)
    for i in range(n):
        j=(i+1)%n;s.quad(mat,[[*a[i],z0],[*a[j],z0],[*b[j],z1],[*b[i],z1]])
    if haut:t=tr.triangulate(dict(vertices=b,segments=[(i,(i+1)%n) for i in range(n)]),'p');s.tri(mat,np.c_[t['vertices'],np.full(len(t['vertices']),z1)],t['triangles'])
    if bas:t=tr.triangulate(dict(vertices=a,segments=[(i,(i+1)%n) for i in range(n)]),'p');s.tri(mat,np.c_[t['vertices'],np.full(len(t['vertices']),z0)],t['triangles'][:,::-1])
def reg(c,r,n,ph=0):t=np.arange(n)*2*np.pi/n+ph;return np.c_[c[0]+r*np.cos(t),c[1]+r*np.sin(t)]
def rect(c,u,a,b):
    """rectangle centré c, axe u, demi-longueurs a (le long), b"""
    c=np.asarray(c,'f8');u=np.asarray(u,'f8');v=np.array([-u[1],u[0]]);return np.array([c-u*a-v*b,c+u*a-v*b,c+u*a+v*b,c-u*a+v*b])
def boite(s,mat,c,u,a,b,z0,z1,bas=False):prisme(s,mat,rect(c,u,a,b),z0,z1,True,None,bas)
def tour(s,mat,c,prof,n=16,ph=0,C=None):
    """révolution : prof=[(r,z)...] de bas en haut"""
    P=np.array(prof,float)
    for (r0,z0),(r1,z1) in zip(P[:-1],P[1:]):
        A=reg(c,max(r0,1e-3),n,ph);B=reg(c,max(r1,1e-3),n,ph)
        V=np.r_[np.c_[A,np.full(n,z0)],np.c_[B,np.full(n,z1)]];i=np.arange(n);j=(i+1)%n;F=[]
        if r0>1e-3:F.append(np.c_[i,j,j+n])
        if r1>1e-3:F.append(np.c_[i,j+n,i+n])
        F=np.concatenate(F)
        if C is None:s.tri(mat,V,F)
        else:s.add(mat,V,F,None,np.repeat(np.array([C],float),2*n,0))
def arc(s0,w,zb,zs,pointe=0.,n=10):
    """contour d'ouverture : bas zb, naissance zs, demi-largeur w ; pointe 0=plein cintre, >0 brisé ; valeurs (s,z)"""
    if pointe<=0:t=np.linspace(0,np.pi,n+1);top=np.c_[s0+w*np.cos(t),zs+w*np.sin(t)]
    else:
        R=w*(1+pointe);t=np.linspace(0,np.arccos((R-w)/R),n//2+1);d=np.c_[s0+w-R+R*np.cos(t),zs+R*np.sin(t)];g=np.c_[2*s0-d[:,0],d[:,1]][::-1];top=np.r_[d,g[1:]]
    return np.r_[[[s0-w,zb]],[[s0+w,zb]],top] if zb<zs-1e-6 else top
def mur(s,mat,a,c,z0,z1,ouv=(),ep=.6,fond='sombre',dos=False,prof=None):
    """mur vertical a->c (extérieur à droite de a->c), ouvertures percées, tableaux, fond sombre"""
    a=np.asarray(a,'f8');c=np.asarray(c,'f8');L=np.hypot(*(c-a));u=(c-a)/L;N=np.array([u[1],-u[0]]);out=np.array(prof) if prof is not None else np.array([[0,z0],[L,z0],[L,z1],[0,z1]],float)
    V=[out];S=[(i,(i+1)%len(out)) for i in range(len(out))];o=len(out);H=[]
    for q in ouv:q=np.asarray(q);m=len(q);V.append(q);S+=[(o+i,o+(i+1)%m) for i in range(m)];o+=m;H.append(np.asarray(Polygon(q).representative_point().coords[0]))
    d=dict(vertices=np.concatenate(V),segments=np.array(S))
    if H:d['holes']=np.array(H)
    t=tr.triangulate(d,'p');v=t['vertices'][:,:2];P3=lambda q,e:np.c_[a+q[:,:1]*u-N*e,q[:,1]]
    f=t['triangles'];T=v[f];ar=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]);f=np.where((ar>0)[:,None],f,f[:,::-1])
    s.tri(mat,P3(v,0),f)
    if dos:s.tri(mat,P3(v,ep),f[:,::-1])
    for q in ouv:
        q=np.asarray(q);m=len(q);A=P3(q,0);B=P3(q,ep)
        for i in range(m):
            j=(i+1)%m;s.quad(mat,[A[i],A[j],B[j],B[i]])
        if fond:
            t=tr.triangulate(dict(vertices=q,segments=[(i,(i+1)%m) for i in range(m)]),'p');s.tri(fond,P3(t['vertices'],ep*.95),t['triangles'])
def creneaux(s,mat,a,c,z,N,plein=1.1,vide=.75,h=1.15,ep=.5,base=.5):
    """parapet + merlons au droit du nu extérieur ; N normale sortante"""
    a=np.asarray(a,'f8');c=np.asarray(c,'f8');L=np.hypot(*(c-a))
    if L<1.2:return
    u=(c-a)/L;m=(a+c)/2-N*ep/2;boite(s,mat,m,u,L/2,ep/2,z-.05,z+base,True);n=max(1,int(round((L+vide)/(plein+vide))));p=(L-(n-1)*vide)/n
    for i in range(n):boite(s,mat,a+u*(p/2+i*(p+vide))-N*ep/2,u,p/2,ep/2,z+base,z+base+h)
