"""Porte du Rocher : un seul volume de roche (pied de courtine et falaise) où sont creusés les deux tunnels et la tranchée de la voie est.
Volume décrit par une fonction de distance, puis maillé d'un bloc : pas de nappes qui se croisent, voûtes irrégulières comme sur place."""
import os,pickle,numpy as np
from scipy.ndimage import gaussian_filter
from scipy.interpolate import LinearNDInterpolator
XO,HO=(-9.4,-7.4,-5.2,-2.6,1.1,4.9,8.2,11.,16.),(0.6,3.2,5.6,6.9,7.4,8.2,9.6,11.,14.) # crête du roc devant le parement extérieur
XI,HI=(-9.4,-7.4,-5.2,-2.6,1.1,4.9,8.2,11.,16.),(0.6,2.8,5.0,6.4,6.8,7.8,8.8,10.,13.)
TUN=((-2.75,1.95,4.15),(None,2.0,4.1)) # axe (None : voie est), demi-largeur, hauteur
def bruit(r,sh,pas,l):
    n=gaussian_filter(r.standard_normal(sh).astype('f4'),l/pas/2.2,mode='wrap');return n/n.std()
def axe_est(VO,c,v,l):
    q=VO[:,:2]-c;x,t=q@l,q@v;o=np.argsort(t);return lambda T:(np.interp(T,t[o],x[o]),np.interp(T,t[o],VO[:,2][o]))
def hull(ax,a,b,z,dw=.28):
    """gabarits à retirer du mur : le tunnel plus une marge noyée dans le roc"""
    S=[]
    for x0,w,h in TUN:
        xa=[x0,x0] if x0 is not None else [float(ax(t)[0]) for t in(a,b)]
        t=np.linspace(0,np.pi,11);S.append((np.mean(xa),np.r_[[[-(w+dw+abs(xa[1]-xa[0])/2),z-.6]],np.c_[-(w+dw+abs(xa[1]-xa[0])/2)*np.sign(np.cos(t))*np.abs(np.cos(t))**.7,z+1.7+(h+dw-1.7)*np.sin(t)**.7],[[w+dw+abs(xa[1]-xa[0])/2,z-.6]]]))
    return S
def volume(p,l,VO,pas,graine=11):
    c,v=p.c,p.v;ax=axe_est(VO,c,v,l);t0,t1=p.t0,p.t1;tm,de=(t0+t1)/2,(t1-t0)/2
    X=np.arange(-10,16.01,pas);Tt=np.arange(-14.2,17.01,pas);Z=np.arange(17.2,34.01,pas);sh=(len(X),len(Tt),len(Z));r=np.random.default_rng(graine)
    T=pickle.load(open('data/terrain_avant_rocher.pkl','rb'))['v'].astype(float);k=np.hypot(T[:,0]-c[0],T[:,1]-c[1])<45;f=LinearNDInterpolator(T[k,:2],T[k,2])
    x2,t2=np.meshgrid(X,Tt,indexing='ij');av=f(c[0]+v[0]*t2+l[0]*x2,c[1]+v[1]*t2+l[1]*x2);av=np.where(np.isfinite(av),av,18.)
    ea,ez=ax(Tt);u=X[:,None]-ea[None] # écart à l'axe de la voie est, vers la falaise
    b1,b2,b3,b4=(bruit(r,sh,pas,q) for q in(3.2,1.25,.55,.30));x3,t3,z3=X[:,None,None],Tt[None,:,None],Z[None,None]
    # bancs inclinés de la falaise
    ph=(z3+.32*x3+.12*t3+.35*b1)/.95*2*np.pi;ban=np.maximum(0,np.sin(ph))**.6
    rel=.17*b1+.13*b2+.055*b3+.028*b4+.13*ban
    # roc adossé à la courtine
    cr=np.where(Tt[None]<tm,np.interp(X,XO,HO)[:,None],np.interp(X,XI,HI)[:,None])+18.+.45*b1[:,:,len(Z)//2]
    fh=np.clip((z3-17.6)/(cr[:,:,None]-17.6),0,1.2);bout=np.clip((X+9.6)/2.2,0,1)[:,None,None]
    ep=(.12+1.35*np.clip(1-fh,0,1)**.62)*bout-.5*(1-bout);A=np.minimum(ep-(np.abs(t3-tm)-de)+rel*np.clip(1.25-fh,.15,1),(cr[:,:,None]-z3)*.8)
    # falaise : terrain LiDAR d'origine, épaissi près de la tranchée, fondu dessous plus loin
    lo=np.where(u>0,.16-.62*np.clip((u-4.2)/2.2,0,1),-.5);lo=np.where((Tt[None]<-12.2)|(Tt[None]>14.6),-.5,lo);gx,gy=np.gradient(gaussian_filter(av,1.2/pas*.5),pas);pe=1/np.sqrt(1+gx**2+gy**2)
    B=((av+lo)[:,:,None]-z3)*pe[:,:,None]+np.where(u>0,np.clip((4.8-u)/1.5,0,1),0)[:,:,None]*(rel*.8)
    k_=.5;h=np.clip(.5+.5*(A-B)/k_,0,1);D=B*(1-h)+A*h+k_*h*(1-h)
    # tranchée ouverte de la voie est
    dt=np.maximum(t0-1.0-Tt,Tt-t1-1.0);ouv=(u[:,:,None]-2.12)+.45*np.clip(rel,-.5,.35);ouv=np.where(dt[None,:,None]>0,ouv,9.);D=np.minimum(D,np.maximum(ouv,-9))
    # tunnels
    for (x0,w,h_),zz in zip(TUN,(17.95,None)):
        uu=(X[:,None]-x0)[:,:,None] if x0 is not None else u[:,:,None];z0=zz if zz else ez[None,:,None];ev=np.clip(1-(de+1.1-np.abs(Tt-tm))/.9,0,1)[None,:,None]*.28
        zr=np.maximum(z3-z0-1.7,0)/(h_-1.7+ev);R=((np.abs(uu)/(w+ev))**2.5+zr**2.5)**.4;d=(R-1)*np.where(zr>.5,(h_-1.7)*.9,w)+.62*np.clip(rel-.06,-.4,.42)
        d=np.where((np.abs(Tt-tm)<de+3.2)[None,:,None],d,9.);D=np.minimum(D,d)
    return X,Tt,Z,D,ax,av
def maille(p,l,VO,leger):
    from skimage.measure import marching_cubes
    import fast_simplification as fs
    pas=.26 if leger else .15;X,Tt,Z,D,ax,av=volume(p,l,VO,pas);V,F,_,_=marching_cubes(D.astype('f4'),0.);i=V.copy();V=V*pas+[X[0],Tt[0],Z[0]]
    T=pickle.load(open('data/terrain.pkl','rb'))['v'].astype(float);W=lambda q:p.c+q[:,1:2]*p.v+q[:,:1]*l
    k=np.hypot(T[:,0]-p.c[0],T[:,1]-p.c[1])<45;f=LinearNDInterpolator(T[k,:2],T[k,2]);b=V[F].mean(1);so=np.nan_to_num(f(W(b)),nan=18.)
    ue=b[:,0]-ax(b[:,1])[0];ca=((b[:,2]>so-.35)|((ue>0)&(ue<3.4)&(b[:,2]>17.55)))&(b[:,0]<X[-1]-.3)&(b[:,1]>Tt[0]+.3)&(b[:,1]<Tt[-1]-.3)&(b[:,2]<Z[-1]-.3) # hors sol, hors bord de boîte
    tm,de=(p.t0+p.t1)/2,(p.t1-p.t0)/2;ca&=~((np.abs(b[:,1]-tm)<de-.12)&(b[:,2]>23.2)) # dessus caché dans le mur
    F=F[ca]
    from scipy.sparse import coo_matrix;from scipy.sparse.csgraph import connected_components
    _,cc=connected_components(coo_matrix((np.ones(len(F)*2),(F[:,[0,1]].ravel(),F[:,[1,2]].ravel())),shape=(len(V),)*2));n=np.bincount(cc[F[:,0]]);F=F[n[cc[F[:,0]]]>400]
    us=np.unique(F);mp=np.zeros(len(V),int);mp[us]=np.arange(len(us));V,F=V[us],mp[F];cible=5200 if leger else 46000;n0=len(F)
    if n0>cible:V,F=fs.simplify(V.astype('f4'),F.astype('i4'),1-cible/n0,agg=4)
    N=np.zeros_like(V,dtype=float);T_=V[F];nn=np.cross(T_[:,1]-T_[:,0],T_[:,2]-T_[:,0])
    for j in range(3):np.add.at(N,F[:,j],nn)
    N/=np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-9)
    from scipy.ndimage import map_coordinates
    q=V+N*.4;g=lambda a:map_coordinates(D,((a-[X[0],Tt[0],Z[0]])/pas).T,order=1,mode='nearest')
    if g(q).mean()>g(V-N*.4).mean():F=F[:,::-1];N=-N
    # lumière ambiante : part de ciel vue, d'après le volume lui-même
    r=np.random.default_rng(2);dd=r.standard_normal((24,3));dd[:,2]=np.abs(dd[:,2])+.05;dd/=np.linalg.norm(dd,axis=1,keepdims=True);ciel=np.zeros(len(V));tot=np.zeros(len(V))
    for d in dd:
        co=np.clip(N@d,0,1)+.03;li=np.ones(len(V),bool);o=V+N*.25
        for s in np.arange(.4,9,.45):
            a=o+d*s;li&=~((g(a)>0)&(a[:,2]<Z[-1]-.2))
        # la courtine au-dessus du roc arrête aussi la lumière
        for s in np.arange(.4,14,.6):
            a=o+d*s;li&=~((np.abs(a[:,1]-tm)<de)&(a[:,2]>22.6))
        ciel+=co*li;tot+=co
    ao=.30+.70*(ciel/tot)**.7
    return np.c_[W(V),V[:,2]],F[:,::-1],ao,V,n0 # (travers, axe, z) est un repère gauche : sens des faces inversé dans le monde
def pose(s,p,l,VO,leger):
    V,F,ao,L,n0=maille(p,l,VO,leger);ocre=np.clip((L[:,0]-5.5)/4,0,1)[:,None];c=(np.array([.60,.575,.525])*(1-ocre)+np.array([.66,.60,.50])*ocre)*ao[:,None]
    if leger:G=V[F].reshape(-1,3);s.add('proc0',G,np.arange(len(G)).reshape(-1,3),np.tile([.005,.004],(len(G),1)),c[F].reshape(-1,3))
    else:s.add('roche',V,F,None,c)
    print('roc de la porte du Rocher : %d facettes (%d avant allègement), lumière %.2f à %.2f'%(len(F),n0,ao.min(),ao.max()))
