"""Petits volumes regroupés (matière mobilier)"""
from prim import *
U_=(1.,0.)
class Lot:
    """petits volumes regroupés (matière mobilier, couleurs linéaires)"""
    def __init__(s):s.V=[];s.F=[];s.C=[];s.n=0
    def add(s,V,F,c):V=np.asarray(V,float);s.V.append(V);s.F.append(np.asarray(F,int).reshape(-1,3)+s.n);s.C.append(np.repeat(np.array([c],float),len(V),0) if np.ndim(c)==1 else c);s.n+=len(V)
    def poutre(s,p,q,l,h,c):
        """barre de section l (horizontale) × h, de p à q (centres)"""
        p,q=np.asarray(p,float),np.asarray(q,float);d=q-p;L=np.linalg.norm(d)
        if L<1e-6:return
        d/=L;n=np.cross([0,0,1.],d) if abs(d[2])<.98 else np.array([U_[0],U_[1],0]);n/=np.linalg.norm(n);m=np.cross(d,n);n=n*l/2;m=m*h/2;R=np.array([e+i*n+j*m for e in(p,q) for i,j in((-1,-1),(1,-1),(1,1),(-1,1))])
        for f in((0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,6,7),(3,2,1,0)):s.add(R[list(f)],[[0,1,2],[0,2,3]],c)
    def bloc(s,c,u,a,b,z0,z1,col):s.poutre([*(np.asarray(c)-np.asarray(u)*a),(z0+z1)/2],[*(np.asarray(c)+np.asarray(u)*a),(z0+z1)/2],2*b,z1-z0,col)
    def tube(s,L,r,c,n=6,ouvert=False):
        L=np.asarray(L,float);R=[]
        for i,p in enumerate(L):
            d=L[min(i+1,len(L)-1)]-L[max(i-1,0)];d/=np.linalg.norm(d);k=np.cross([0,0,1.],d);k=k/np.linalg.norm(k) if np.linalg.norm(k)>1e-3 else np.array([1.,0,0]);m=np.cross(d,k);t=np.linspace(np.pi,2*np.pi,n) if ouvert else np.arange(n)*2*np.pi/n;R.append(p+r*(np.cos(t)[:,None]*k+np.sin(t)[:,None]*m))
        V=np.concatenate(R);F=[]
        for i in range(len(L)-1):
            for j in range(n-1 if ouvert else n):a,b=i*n+j,i*n+(j+1)%n;F+=[[a,b,b+n],[a,b+n,a+n]]
        F=np.array(F)
        s.add(V,np.r_[F,F[:,::-1]] if ouvert else F,c)
    def rev(s,c,prof,n,col):
        for (r0,z0),(r1,z1) in zip(prof[:-1],prof[1:]):
            A,B_=reg(c,max(r0,1e-3),n,np.pi/n),reg(c,max(r1,1e-3),n,np.pi/n);i=np.arange(n);j=(i+1)%n;s.add(np.r_[np.c_[A,np.full(n,z0)],np.c_[B_,np.full(n,z1)]],np.r_[np.c_[i,j,j+n],np.c_[i,j+n,i+n]],col)
    def boule(s,c,r,col,fin=False,g=None):
        c=np.asarray(c,float);r=np.broadcast_to(r,3);n,m=(8,5) if fin else (5,3);th=np.linspace(0,np.pi,m+1);V=np.array([[np.sin(t)*np.cos(p),np.sin(t)*np.sin(p),np.cos(t)] for t in th for p in np.arange(n)*2*np.pi/n]);k=1 if g is None else 1+g.normal(0,.09,(len(V),1));F=[]
        for i in range(m):
            for j in range(n):a,b=i*n+j,i*n+(j+1)%n;F+=[[a,a+n,b+n],[a,b+n,b]]
        s.add(c+V*r*k,F,col)
    def pose(s,sc,mat):
        if s.n:sc.add(mat,np.concatenate(s.V),np.concatenate(s.F),None,np.concatenate(s.C))
