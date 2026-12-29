"""Rue Peyrolerie : rocher taillé au pied sud du Palais et en face, arche jetée au-dessus de la rue.
Tracé : murs BD TOPO et rayons lancés sur la maquette ; hauteur de l'arche : LiDAR HD (57 m). Relief et fissures d'après
photos Panoramax (référence visuelle), détail interprété."""
import numpy as np
from prim import *
def bruit(rng,n,m,pi,pj=None):
    pj=pj or pi;a=rng.normal(size=(int(n/pi)+3,int(m/pj)+3));i,j=np.meshgrid(np.arange(n)/pi,np.arange(m)/pj,indexing='ij');i0,j0=i.astype(int),j.astype(int);u,v=i-i0,j-j0;u,v=u*u*(3-2*u),v*v*(3-2*v);return a[i0,j0]*(1-u)*(1-v)+a[i0+1,j0]*u*(1-v)+a[i0,j0+1]*(1-u)*v+a[i0+1,j0+1]*u*v
def rocher(s,pts,sol,H,leger,seed,av=.34,base=.42,teinte=(.80,.745,.655),bord=True):
    """bandeau rocheux le long d'un mur (la rue est à droite de la marche) : H = hauteurs aux sommets de pts"""
    P=np.asarray(pts,float);d=np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T))];L=d[-1];ds,dz=(2.4,1.7) if leger else (.16,.15);rng=np.random.default_rng(seed);n=max(3,int(L/ds)+1);S=np.unique(np.r_[np.linspace(0,L,n),d].round(4));n=len(S);m=max(3,int(max(H)/dz)+1);X=np.c_[np.interp(S,d,P[:,0]),np.interp(S,d,P[:,1])]
    t=np.gradient(X,axis=0);k=max(1,int(.8/ds));t=np.stack([np.convolve(np.pad(t[:,a],k,'edge'),np.ones(2*k+1)/(2*k+1),'valid') for a in(0,1)],1);t/=np.hypot(*t.T)[:,None];N=np.c_[t[:,1],-t[:,0]];h=np.interp(S,d,H);zb=np.array([sol(*(x+k_*1.1)) for x,k_ in zip(X,N)])
    e=1/ds;f=np.linspace(0,1,m)[None];h=h*(1+.07*bruit(rng,n,2,3*e)[:,0]);Z=zb[:,None]-.35+(h[:,None]+.35)*f
    b1,b2,b3=bruit(rng,n,m,3.2*e,2.2/dz),bruit(rng,n,m,max(1.01,.9*e),max(1.01,.6/dz)),rng.normal(size=(n,m))
    # bancs inclinés : décrochements francs, et quelques fissures longues
    co=(np.arange(n)[:,None]*ds*.55+Z)/1.15+.5*b1;ban=.5+.5*np.cos(2*np.pi*co);re=ban**2*(3-2*ban)*np.clip(.6+.5*bruit(rng,n,m,2.5*e,1.6/dz),0,1.3);fi=np.zeros((n,m))
    for _ in range(max(1,int(L/5))):
        a0,p_=rng.uniform(0,L),rng.uniform(-1.1,1.1);y=np.abs(np.arange(n)[:,None]*ds-a0-p_*(Z-zb[:,None])-.22*b2);fi=np.maximum(fi,np.exp(-(y/.11)**2))
    E=base+av*(1-f)**1.6+(.11*b1+.030*b2+.005*b3+.085*re-.13*fi)*(1 if not leger else .8);E=np.maximum(E,base*.75)
    if bord:bout=np.clip(np.minimum(S,L-S)/.5,.0,1)[:,None];E=.04+(E-.04)*np.maximum(bout,.02)
    V=np.concatenate([X[:,None]+N[:,None]*E[:,:,None],Z[:,:,None]],2);haut=np.concatenate([X-N*.1,Z[:,-1:]+.12],1)[:,None];V=np.concatenate([V,haut],1);m+=1;pad=lambda q:np.concatenate([q,q[:,-1:]],1)
    b1,b2,b3,fi,re=map(pad,(b1,b2,b3,fi,re));f=np.r_[f[0],1.][None];c=np.array(teinte)*(1+.06*b1+.06*b2+.05*b3-.10*(1-re))[:,:,None]*(1-.40*fi)[:,:,None];c=c*(.80+.20*np.clip(f*5,0,1))[:,:,None];c=c*(1-.13*np.clip(bruit(rng,n,m,1.1*e,5/dz),0,1.5)*np.clip(f*2,0,1))[:,:,None]
    q=np.arange(n*m).reshape(n,m);A,B,C_,D=q[:-1,:-1].ravel(),q[1:,:-1].ravel(),q[1:,1:].ravel(),q[:-1,1:].ravel();F=np.r_[np.c_[A,B,C_],np.c_[A,C_,D]];V=V.reshape(-1,3);T=V[F];nn=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]);o=np.repeat(N[:,None],m,1).reshape(-1,2)[F[:,0]]
    if ((nn[:,:2]*o).sum(1)).sum()<0:F=F[:,::-1]
    U=np.c_[np.repeat(S,m),V[:,2]]/1.6;C=np.clip(c.reshape(-1,3),0,1);G=V[F].reshape(-1,3);s.add('proc0' if leger else 'enduit',G,np.arange(len(G)).reshape(-1,3),np.tile([.005,.004],(len(G),1)) if leger else U[F].reshape(-1,2),C[F].reshape(-1,3))
    # bordure et caniveau au pied
    j=np.arange(0,n,max(1,int(1.2/ds)));j=np.unique(np.r_[j,n-1]);o0=E[:,1][j]-.05;p0,p1=X[j]+N[j]*o0[:,None],X[j]+N[j]*(o0+.36)[:,None];z=np.array([sol(*p) for p in p1])+.05;k=len(j);i=np.arange(k-1);Q=np.r_[np.c_[p0,z],np.c_[p1,z]];K=np.r_[np.c_[i,i+1,i+1+k],np.c_[i,i+1+k,i+k]];w=Q[K[0]]
    s.add('trottoir',Q,K if np.cross(w[1]-w[0],w[2]-w[0])[2]>0 else K[:,::-1],None,np.repeat([(.60,.57,.51)],2*k,0))
PAL=[(23.4,-136.3),(34.,-138.8),(45.,-141.35),(63.,-145.5)]
SUDR=[(53.2,-158.6),(53.0,-151.6),(49.3,-150.2),(49.4,-147.),(45.2,-145.9),(36.5,-143.6)]
def contient(w):
    """murs dont le pied est dans le rocher : leur façade commence au-dessus"""
    from shapely.geometry import LineString,Point
    m=(w['a']+w['c'])/2;return w['b'] in(414,888,889) and LineString([(61.7,-160.6)]+SUDR).distance(Point(m))<1.
def place(s,sol,leger):
    rocher(s,PAL,sol,[1.2,3.6,5.8,6.6],leger,3);rocher(s,[(63.1,-145.6),(61.9,-156.4)],sol,[6.6,5.6],leger,5);rocher(s,[(61.9,-156.7),(65.1,-157.8),(78.6,-160.4)],sol,[5.6,4.4,1.4],leger,6)
    rocher(s,[(82.3,-144.),(84.2,-133.)],sol,[1.3,1.6],leger,7,.2)
    rocher(s,[(61.6,-160.5)]+SUDR[:2],sol,[3.4,5.2,5.6],leger,9);rocher(s,SUDR[1:],sol,[5.6,5.6,5.8,5.6,2.4],leger,10)
    # arche entre le Palais et la maison d'en face
    a,b=np.array([50.3,-141.6]),np.array([49.6,-148.6]);v=(b-a)/np.hypot(*(b-a));u=np.array([-v[1],v[0]]);D=np.hypot(*(b-a));w=2.5;zc=lambda x:43.2+2.9*np.sqrt(max(0,1-((x-D/2)/(D/2))**2));n=6 if leger else 14;X=np.linspace(0,D,n+1);q=lambda x,o,z:[*(a+v*x+u*o),z]
    def f(Q,d):
        Q=np.asarray(Q,float);k=np.cross(Q[1]-Q[0],Q[2]-Q[0]);s.quad('pierre',Q if k@np.asarray(d,float)>0 else Q[::-1])
    for x0,x1 in zip(X[:-1],X[1:]):
        for o in(-1,1):f([q(x0,o*w,zc(x0)),q(x1,o*w,zc(x1)),q(x1,o*w,57.4),q(x0,o*w,57.4)],[*(u*o),0])
        f([q(x0,-w,zc(x0)),q(x1,-w,zc(x1)),q(x1,w,zc(x1)),q(x0,w,zc(x0))],[0,0,-1])
    f([q(0,-w,57.4),q(D,-w,57.4),q(D,w,57.4),q(0,w,57.4)],[0,0,1])
def lanternes(I,sol):
    """trois lanternes en console sur la roche (positions extrapolées)"""
    for a,c,t,e in((SUDR[4],SUDR[5],.5,.78),(PAL[2],PAL[3],.72,.78),((65.1,-157.8),(78.6,-160.4),.35,.04)):
        a,c=np.array(a),np.array(c);p=a+(c-a)*t;u=(c-a)/np.hypot(*(c-a));n=np.array([u[1],-u[0]])
        q=p+n*e;I.setdefault('lanterne',[]).append((*map(float,q),float(sol(*(p+n*1.5)))+4.1,float(np.arctan2(n[1],n[0])),1.,1.,1.,16777215.,0))
    from passage import P0,P1,U,V
    for q,n in((P0-V*2.1-U*.06,-U),(P1+V*2.1+U*.12,U)):I['lanterne'].append((*map(float,q),float(sol(*(q+n*.9)))+3.2,float(np.arctan2(n[1],n[0])),.85,.85,.85,16777215.,0))
