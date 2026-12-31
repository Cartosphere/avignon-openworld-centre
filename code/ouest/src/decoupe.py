"""Découpe chaque mur selon ce qui le touche : partie libre (façade), partie contre un voisin plus bas (façade au-dessus), partie mitoyenne (mur plein)."""
import numpy as np
from shapely import STRtree,points
def toit_z(P,F,q):
    """plus bas niveau de toit du bâtiment au-dessus de chaque point q"""
    A=P[F];r=np.full(len(q),np.nan);a,b,c=A[:,0],A[:,1],A[:,2];d=(b[:,1]-c[:,1])*(a[:,0]-c[:,0])+(c[:,0]-b[:,0])*(a[:,1]-c[:,1]);k=np.abs(d)>1e-6;a,b,c,d=a[k],b[k],c[k],d[k]
    for i,p in enumerate(q):
        u=((b[:,1]-c[:,1])*(p[0]-c[:,0])+(c[:,0]-b[:,0])*(p[1]-c[:,1]))/d;v=((c[:,1]-a[:,1])*(p[0]-c[:,0])+(a[:,0]-c[:,0])*(p[1]-c[:,1]))/d;t=1-u-v;m=(u>-.02)&(v>-.02)&(t>-.02)
        if m.any():r[i]=(u*a[:,2]+v*b[:,2]+t*c[:,2])[m].min()
    return r
def decoupe(B,W,toits,profil,saute=()):
    """-> {iw:[(t0,t1,zlibre)]}, zlibre=-inf si le mur est libre jusqu'au sol, +inf s'il est caché"""
    T=STRtree([b['P'] for b in B]);R={};Q=[];ix=[]
    for iw,w in enumerate(W):
        n=max(3,int(np.ceil(w['L']/.3)));t=(np.arange(n)+.5)*w['L']/n;u=(w['c']-w['a'])/w['L'];Q.append(w['a']+u*t[:,None]+w['N']*.3);ix.append((iw,n))
    q=np.concatenate(Q);d=np.cumsum([0]+[n for _,n in ix]);i,j=T.query(points(q),predicate='within');mur=np.repeat([iw for iw,_ in ix],[n for _,n in ix]);nb=np.array([w['b'] for w in W]);k=(nb[mur[i]]!=j)&~np.isin(j,list(saute) or [-1]);i,j=i[k],j[k];h=np.full(len(q),-np.inf);o=np.argsort(j,kind='stable');i,j=i[o],j[o]
    for b in np.unique(j):
        s=slice(*np.searchsorted(j,[b,b+1]));P,F=toits(b);z=toit_z(P,F,q[i[s]]);z=np.where(np.isnan(z),np.median(P[:,2]) if len(P) else -np.inf,z);h[i[s]]=np.maximum(h[i[s]],z)
    for (iw,n),a in zip(ix,d[:-1]):
        w=W[iw];L=w['L'];tp,zp=profil(w);t=(np.arange(n)+.5)*L/n;z=np.interp(t,tp,zp);H=h[a:a+n];c=np.where(~np.isfinite(H),0,np.where(z-H>.7,1,2)) # 0 libre, 1 au-dessus d'un voisin, 2 caché
        g=[[0,1,c[0]]]
        for x in range(1,n):
            if c[x]==g[-1][2] and not(c[x]==1 and abs(H[x]-H[g[-1][0]:x].mean())>1.5):g[-1][1]=x+1
            else:g.append([x,x+1,c[x]])
        # un éclat de moins de 60 cm rejoint son voisin (la partie haute reste fermée par le mur plein)
        e=[]
        for x in g:
            if e and (x[1]-x[0])*L/n<.6 and len(g)>1:e[-1][1]=x[1];e[-1][2]=e[-1][2] if e[-1][2]!=0 or x[2]==0 else 0
            else:e.append(x)
        R[iw]=[(x[0]*L/n,x[1]*L/n,-np.inf if x[2]==0 else (np.inf if x[2]==2 else float(H[x[0]:x[1]][np.isfinite(H[x[0]:x[1]])].max(initial=-np.inf)))) for x in e]
    return R
def coupe(tp,zp,t0,t1):
    k=(tp>t0+1e-6)&(tp<t1-1e-6);return np.r_[0,tp[k]-t0,t1-t0],np.r_[np.interp(t0,tp,zp),zp[k],np.interp(t1,tp,zp)]
