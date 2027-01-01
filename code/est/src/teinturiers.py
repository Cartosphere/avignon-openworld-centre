"""Rue des Teinturiers : canal de Vaucluse creusé dans le terrain, quais, parapets, passerelles, bancs de pierre, pompe, portail des Pénitents Gris.
Tracé, largeurs et niveau de l'eau : LiDAR HD (IGN). Aspect : vues Panoramax consultées, non reproduites. Les quatre roues tournent dans la page (roues.js)."""
import numpy as np,json,triangle as tr
from shapely.geometry import Polygon,LineString,Point
from shapely.ops import unary_union
from shapely import contains_xy,distance,points
from prim import *
ZE=16.75 # niveau de l'eau
AXE=[(-277,-258.6,2.1),(-270,-262.2,2.2),(-264,-266.5,2.2),(-250,-276.8,2.),(-237.3,-286.5,1.8),(-232,-291.5,1.8),(-227.2,-296,1.7),(-223,-300.8,1.7),(-219.7,-305.5,1.8),(-216.6,-310.6,2.1),(-213.9,-315.2,2.3),(-210.8,-320.5,2.),(-208.8,-324.8,2.),(-206.4,-329,2.2),(-203,-336,2.3),(-198,-345,2.2),(-192.4,-352.6,2.2),(-186.4,-358.4,2.2),(-178,-362.8,2.2),(-170,-365.5,2.2),(-160,-366.6,2.2),(-148,-366.2,2.2),(-140,-364.8,2.1),(-128,-361.8,1.9),(-118,-361.1,1.8),(-106,-361.6,1.8),(-97.6,-359.8,1.9),(-91,-356.4,1.95),(-85.5,-353.6,2.),(-78,-353.2,2.05),(-40,-353.2,2.05),(5,-353.4,2.1),(10,-355.5,2.),(15.5,-359.6,2.)]
# tronçons à ciel ouvert, repérés par l'abscisse x de l'axe ; entre eux : ponts, terrasses, rue Guillaume-Puy
OUV=[(-272,-265.6),(-262.4,-240.3),(-237.4,-219.8),(-214.4,-208.),(-205.8,-166),(-153,-144.4),(-128,-117.2),(-97.2,-57.),(-51.5,-40.2),(-37.9,-33.2),(-30.8,-24.6),(-23,14)]
RAIL={-166,-153,-144.4,-128,-219.8,-214.4} # garde-corps de fer plutôt que parapet
ROUES=[(-188.6,-356.2,2.05,3.4),(-94.6,-358.2,2.1,3.2),(-62.2,-353.2,2.2,3.3),(-43.9,-353.2,2.25,3.3)] # x,y,rayon,largeur
A_=np.array(AXE,float);_s=np.r_[0,np.cumsum(np.hypot(*np.diff(A_[:,:2],axis=0).T))];S=np.arange(0,_s[-1],.5);C=np.c_[[np.interp(S,_s,A_[:,k]) for k in range(3)]].T
for _ in range(3):C[1:-1]=C[1:-1]*.5+(C[:-2]+C[2:])*.25
D=np.gradient(C[:,:2],axis=0);D/=np.hypot(*D.T)[:,None];G=np.c_[-D[:,1],D[:,0]];RG=C[:,:2]+G*C[:,2:];RD=C[:,:2]-G*C[:,2:] # rive gauche = côté rue
def st(x):return float(np.interp(x,C[:,0],S))
def ent(a,s):return np.c_[[np.interp(s,S,a[:,k]) for k in range(a.shape[1])]].T
TR=[]
for a,b in OUV:
    s0,s1=st(a),st(b);n=max(2,int(np.ceil((s1-s0)/1.)));s=np.linspace(s0,s1,n+1);TR.append((s0,s1,s,ent(RG,s),ent(RD,s)))
POLY=[Polygon(np.r_[g,d[::-1]]).buffer(0) for *_,g,d in TR];CANAL=unary_union(POLY);TOUT=Polygon(np.r_[RG,RD[::-1]]).buffer(0)
_Z=None
def niveau(xy):return np.interp(np.atleast_1d(LineString(C[:,:2]).project(points(np.atleast_2d(xy)))),S,_Z)
def creuse(v,F):
    """remet le bord du quai au niveau de la rue, puis découpe le lit dans le maillage du sol"""
    global _Z
    import monuments as M
    v=v.copy();d=distance(points(v[:,:2]),TOUT);k=(d>1.2)&(d<4.5);from scipy.spatial import cKDTree
    kt=cKDTree(v[k,:2]);z=np.array([np.percentile(v[k,2][q],70) if len(q:=kt.query_ball_point(c,7)) else np.nan for c in C[:,:2]]);z=np.where(np.isnan(z),np.nanmedian(z),z);w=17;_Z=np.convolve(np.pad(z,w,mode='edge'),np.ones(2*w+1)/(2*w+1),'valid')
    q=d<2.2;p=np.clip((2.2-d[q])/1.4,0,1);n=niveau(v[q,:2]);v[q,2]=np.where(v[q,2]<n+.25,v[q,2]*(1-p)+n*p,v[q,2])
    yy,xx=np.mgrid[0:M.mnt.shape[0],0:M.mnt.shape[1]];X,Y=xx-471.5,yy-461.5;m=(Y<-235)&(X>-290)&(X<30);i,j=np.where(m);e=distance(points(X[m],Y[m]),TOUT);h=e<2.2;M.mnt[i[h],j[h]]=niveau(np.c_[X[m][h],Y[m][h]])
    ce=v[F][:,:,:2];b=CANAL.buffer(.6);bb=b.bounds;ma=(ce[:,:,0].max(1)>bb[0])&(ce[:,:,0].min(1)<bb[2])&(ce[:,:,1].max(1)>bb[1])&(ce[:,:,1].min(1)<bb[3]);ix=np.where(ma)[0]
    from shapely import polygons,intersects,prepare
    prepare(b);t=intersects(b,polygons(np.concatenate([ce[ix],ce[ix][:,:1]],1)));ix=ix[t];Fs=F[ix];reste=np.delete(F,ix,0)
    # bord exact de la zone retirée
    E=np.r_[Fs[:,[0,1]],Fs[:,[1,2]],Fs[:,[2,0]]];ke=np.sort(E,1);u,c=np.unique(ke,axis=0,return_counts=True);bo=u[c==1]
    us=np.unique(Fs);dedans=np.isin(us,np.unique(bo));keep=dedans|(distance(points(v[us,:2]),CANAL)>.35);us=us[keep];mp=-np.ones(len(v),int);mp[us]=np.arange(len(us));P=[v[us,:2]];Z=[v[us,2]];seg=[mp[bo]];o=len(us);tr_=[]
    for pl in getattr(CANAL,'geoms',[CANAL]):
        r=np.array(pl.exterior.coords)[:-1,:2];P.append(r);Z.append(niveau(r));seg.append(np.c_[np.arange(len(r)),(np.arange(len(r))+1)%len(r)]+o);o+=len(r);tr_.append(pl.representative_point().coords[0])
    P=np.concatenate(P);Z=np.concatenate(Z);T=tr.triangulate(dict(vertices=P,segments=np.concatenate(seg)),'p');q=T['vertices'];f=T['triangles'];g=q[f].mean(1);ok=~contains_xy(CANAL,g[:,0],g[:,1])
    # ne garder que l'intérieur de la zone retirée
    from matplotlib.tri import Triangulation
    zone=unary_union([Polygon(x) for x in ce[ix]]).buffer(.001);ok&=contains_xy(zone,g[:,0],g[:,1]);f=f[ok];zz=np.r_[Z,[niveau(x)[0] for x in q[len(P):]]] if len(q)>len(P) else Z
    a=q[f];f=np.where((np.cross(a[:,1]-a[:,0],a[:,2]-a[:,0])>0)[:,None],f,f[:,::-1]);print('canal : ouvert %.0f m²'%CANAL.area,'sol refait',len(ix),'->',len(f),'niveau rue',_Z.min().round(2),_Z.max().round(2))
    return np.r_[v,np.c_[q,zz]],np.r_[reste,f+len(v)]
PI=(.80,.73,.60);MOE=(.5,.3,.42) # teinte convenue : la page la remplace par des moellons (main.js, « moellons »)
SO=(.50,.47,.37);MO=(.33,.36,.24)
def bande(s,P,z0,z1,n,col,mat='taille'):
    """mur le long d'une ligne ; z0,z1 par sommet, n = côté visible"""
    P=np.asarray(P,float);z0=np.broadcast_to(z0,len(P));z1=np.broadcast_to(z1,len(P));l=np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T))]
    for i in range(len(P)-1):
        q=[[*P[i],z0[i]],[*P[i+1],z0[i+1]],[*P[i+1],z1[i+1]],[*P[i],z1[i]]];u=P[i+1]-P[i];m=np.array([u[1],-u[0]])@np.asarray(n[i] if np.ndim(n)>1 else n)>0;uv=np.array([[l[i],z0[i]],[l[i+1],z0[i+1]],[l[i+1],z1[i+1]],[l[i],z1[i]]])/E_
        s.quad(mat,q if m else [q[k] for k in(1,0,3,2)],uv if m else uv[[1,0,3,2]],np.repeat([col],4,0))
def couronne(s,P,n,z,e0,e1,h,g):
    """dalles de couronnement usées, moussues sur le dessus : longueurs, hauteurs et teintes inégales"""
    l=np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T))];L=l[-1]
    if L<.2:return
    k=max(1,int(round(L/1.45)));c=np.linspace(0,L,k+1);c[1:-1]+=g.uniform(-.2,.2,k-1)*min(1,L/k);f=lambda t,A:np.array([np.interp(t,l,A[:,i]) for i in range(A.shape[1])])
    for a,b in zip(c,c[1:]):
        m=g.uniform(-.012,.012,4);d=g.uniform(-.012,.012,2);t=g.uniform(.86,1.05);ve=g.random();co=np.array([.66,.615,.50])*t;ha=np.array([.60,.575,.44])*t*(1-ve*.25)+np.array([.44,.47,.27])*ve*.25
        ga=.004;A,B=a+ga,b-ga;pa,pb=f(A,P),f(B,P);na,nb=f(A,n),f(B,n);za,zb=float(np.interp(A,l,z)),float(np.interp(B,l,z));q=.018
        ba=[np.r_[pa-na*(e0+d[0]),za],np.r_[pb-nb*(e0+d[1]),zb],np.r_[pb+nb*(e1+d[1]),zb],np.r_[pa+na*(e1+d[0]),za]];mi=[v+[0,0,h-q+m[i]] for i,v in enumerate(ba)];x=(np.r_[pb-pa,0])/max(np.hypot(*(pb-pa)),1e-6)*q
        to=[mi[0]+np.r_[na*q,q]+x,mi[1]+np.r_[nb*q,q]-x,mi[2]+np.r_[-nb*q,q]-x,mi[3]+np.r_[-na*q,q]+x];w=np.cross(ba[1]-ba[0],ba[2]-ba[0])[2]>0
        Q=[([ba[i],ba[(i+1)%4],mi[(i+1)%4],mi[i]],co*.92) for i in range(4)]+[([mi[i],mi[(i+1)%4],to[(i+1)%4],to[i]],co) for i in range(4)]+[(to,ha),(ba[::-1],co*.6)]
        for v,c_ in Q:s.quad('taille',v if w else v[::-1],None,np.repeat([c_],4,0))
def parapet(s,P,n,z,h=.84,ep=.30):
    """muret de moellons et ses dalles ; P = nu côté canal, n = vers la rue"""
    P=np.asarray(P,float);n=np.asarray(n,float);n=np.repeat(n[None],len(P),0) if n.ndim==1 else n;Q=P+n*ep;z=np.broadcast_to(z,len(P)).astype(float);bande(s,P,z-.3,z+h,-n,MOE);bande(s,Q,z-.3,z+h,n,MOE)
    for e,w in((0,-1),(-1,1)): # abouts
        u=(P[1]-P[0] if e==0 else P[-1]-P[-2]);u=u/np.hypot(*u)*w;bande(s,[P[e],Q[e]],[z[e]-.3]*2,[z[e]+h]*2,u,MOE)
    couronne(s,P,n,z+h,.05,ep+.05,.145,np.random.default_rng(int(abs(P[0]@[131.,57.]))))
FE=(.16,.17,.16)
def AM(s,V,F,U,C):s.add('mobilier',V,F,U,np.asarray(C,float)**2.2)
def AMO(s,K,V,F,U,C):
    V=np.asarray(V,float);k=np.mean(K,0)
    if np.cross(V[1]-V[0],V[2]-V[0])@(V.mean(0)-k)<0:V=V[::-1]
    AM(s,V,F,U,C)
def grille(s,a,b,z0,z1,h=1.,pas=.13,col=FE,c=.012):
    a,b=np.asarray(a,float),np.asarray(b,float);L=np.hypot(*(b-a));u=(b-a)/L;n=np.array([-u[1],u[0]]);Z=lambda t:z0+(z1-z0)*t/L
    def bar(p,q,za,zb,e):
        d=q-p;l=np.hypot(*d)
        if l>1e-6:
            for g in(1,-1):
                w=[[*(p+n*g*e),za-e],[*(q+n*g*e),zb-e],[*(q+n*g*e),zb+e],[*(p+n*g*e),za+e]];w=w if g<0 else w[::-1];AM(s,w,[[0,1,2],[0,2,3]],None,[col]*4)
            w=[[*(p-n*e),za+e],[*(q-n*e),zb+e],[*(q+n*e),zb+e],[*(p+n*e),za+e]];AM(s,w,[[0,1,2],[0,2,3]],None,[col]*4)
    for k in(.12,h):bar(a,b,z0+k,z1+k,.022)
    for t in np.arange(0,L+.01,pas):
        p=a+u*min(t,L);e=.022 if abs((t/1.56)%1)<.05 else c;V=np.r_[np.c_[reg(p,e*1.4,4,np.pi/4),np.full(4,Z(t))],np.c_[reg(p,e*1.4,4,np.pi/4),np.full(4,Z(t)+h)]];i=np.arange(4);j=(i+1)%4;AM(s,V,np.r_[np.c_[i,j,j+4],np.c_[i,j+4,i+4]],None,np.repeat([col],8,0))
def pt(p):return Point(float(p[0]),float(p[1]))
TROU=lambda p:all(np.hypot(p[0]-x,p[1]-y)>2.9 for x,y,*_ in ROUES)
def place(s,z,texte,B,INST,pose):
    global BAT
    bat=BAT=unary_union([b['P'].buffer(0) for b in B if b['P'].distance(TOUT)<25])
    for (s0,s1,ss,g,d),(xa,xb) in zip(TR,OUV):
        zg,zd=niveau(g),niveau(d);nl=ent(G,ss)
        for P,n,zz in((g,-nl,zg),(d,nl,zd)):bande(s,P,ZE-.5,ZE+.55,n,MO);bande(s,P,ZE+.55,zz,n,SO)
        q=np.r_[g,d[::-1]];n_=len(g);V=np.r_[np.c_[g,np.full(n_,ZE)],np.c_[d,np.full(n_,ZE)]];i=np.arange(n_-1);F=np.r_[np.c_[i,i+n_,i+1+n_],np.c_[i,i+1+n_,i+1]];s.add('eau',V,F,V[:,:2]/20.)
        parapet(s,g,nl,zg)
        libre=np.array([bat.distance(pt(p))>.9 for p in d]);k=0
        while k<len(d):
            if libre[k]:
                j=k
                while j+1<len(d) and libre[j+1]:j+=1
                if j>k:parapet(s,d[k:j+1],-nl[k:j+1],zd[k:j+1])
                k=j+1
            else:k+=1
        for e,x,w in((0,xa,1),(-1,xb,-1)): # tête de pont : tablier, ombre dessous, garde-corps
            a,b=g[e],d[e];u=ent(D,ss[[e]])[0]*w;za,zb=zg[e],zd[e];bande(s,[a,b],[za-.38,zb-.38],[za,zb],u,PI);r=.9
            bande(s,[a-u*r,b-u*r],[ZE-.4]*2,[za-.2,zb-.2],u,(.05,.05,.045))
            for p,m in((a,-ent(G,ss[[e]])[0]),(b,ent(G,ss[[e]])[0])):bande(s,[p-u*r,p],[ZE-.4]*2,[za-.3]*2,m,(.22,.21,.17))
            if e==0 and x==-23 or x==14:pass
            if x in RAIL:grille(s,a-u*.12,b-u*.12,za,zb)
            else:parapet(s,[a,b],-u,np.array([za,zb]),.8,.26)
    # quatre roues : paliers de pierre et de fer, le reste tourne dans la page
    for x,y,r,l in ROUES:
        s_=float(LineString(C[:,:2]).project(Point(x,y)));u,n=ent(D,np.array([s_]))[0],ent(G,np.array([s_]))[0];c=ent(C[:,:2],np.array([s_]))[0];zr=ZE+r-.12;h=float(np.interp(s_,S,C[:,2]))
        for w in(1,-1):boite(s,'taille',c+n*w*(h+.05),u,.32,.22,ZE-.3,zr-.13);AM(s,*palier(c+n*w*(h-.05),u,zr))
    # arche d'arrivée du canal sous la maison, et entrée sous le rempart
    # bancs de pierre antiques, entre la rue et le parapet
    r=np.random.default_rng(8);x=st(-258)
    AR=[Point(a[0],a[1]) for a in TRONCS]
    while x<st(4):
        p=ent(RG,np.array([x]))[0]+ent(G,np.array([x]))[0]*r.uniform(1.05,1.45);u=ent(D,np.array([x]))[0]
        if CANAL.distance(pt(p))<2.4 and all(q.distance(pt(p))>1.5 for q in AR) and bat.distance(pt(p))>1.2 and not(st(-117)<x<st(-97)) and not(st(-221)<x<st(-212)) and TOUT.distance(pt(p))>1:
            an=r.normal(0,.09);c,s_=np.cos(an),np.sin(an);u=np.array([c*u[0]-s_*u[1],s_*u[0]+c*u[1]]);z0=z(*p);t=r.uniform(.82,1.);L=r.uniform(.50,.98);h=r.uniform(.36,.50);pierre_antique(s,p,u,L,r.uniform(.22,.30),z0-.1,z0+h,(t*.80,t*.74,t*.60),r)
        x+=r.uniform(4.4,8.5)
    for x_,y_,z_,h_,r_ in TRONCS:
        if h_<16:cage(s,(x_,y_),z(x_,y_))
    import rive_teint as RI;RI.place(s);pompe(s,(-211.2,-312.8),z(-211.2,-312.8));portail(s,z,texte)
def palier(c,u,z):
    n=np.array([-u[1],u[0]]);a=np.linspace(0,2*np.pi,11)[:-1];V=np.concatenate([np.c_[c+u*np.cos(a)[:,None]*.14+n*w*.11,z+np.sin(a)*.14] for w in(-1,1)]);i=np.arange(10);j=(i+1)%10;F=np.r_[np.c_[i,j+10,j],np.c_[i,i+10,j+10],[[0,k,k+1] for k in range(1,9)],[[10,k+11,k+10] for k in range(1,9)]];return V,np.r_[F,F[:,::-1]],None,np.repeat([(.13,.12,.11)],20,0)
def pierre_antique(s,p,u,a,b,z0,z1,col,r):
    """bloc taillé irrégulier, arêtes usées"""
    v=np.array([-u[1],u[0]]);e=.035;j=lambda:r.uniform(-.018,.018)
    base=[p+u*x*a+v*y*b for x,y in((-1,-1),(1,-1),(1,1),(-1,1))];haut=[p+u*(x*(a-e))+v*(y*(b-e)) for x,y in((-1,-1),(1,-1),(1,1),(-1,1))];zz=[z1-e+j() for _ in range(4)];zh=[z1+j() for _ in range(4)]
    for i in range(4):
        k=(i+1)%4;s.quad('taille',[[*base[i],z0],[*base[k],z0],[*base[k],zz[k]],[*base[i],zz[i]]],None,np.repeat([np.array(col)*.93],4,0));s.quad('taille',[[*base[i],zz[i]],[*base[k],zz[k]],[*haut[k],zh[k]],[*haut[i],zh[i]]],None,np.repeat([col],4,0))
    s.quad('taille',[[*haut[i],zh[i]] for i in range(4)],None,np.repeat([col],4,0))
BO=(.52,.445,.345)
def poutre(s,a,b,e,col):
    a,b=np.asarray(a,float),np.asarray(b,float);d=b-a;d/=np.linalg.norm(d);u=np.cross(d,[0,0,1.]);u=np.array([1.,0,0]) if np.linalg.norm(u)<1e-3 else u/np.linalg.norm(u);v=np.cross(d,u);K=[a+u*x*e+v*y*e for x,y in((-1,-1),(1,-1),(1,1),(-1,1))]+[b+u*x*e+v*y*e for x,y in((-1,-1),(1,-1),(1,1),(-1,1))]
    for f in((0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(3,2,1,0),(4,5,6,7)):AMO(s,K,[K[i] for i in f],[[0,1,2],[0,2,3]],None,[np.array(col)*(1.05 if f[0]==4 else .92+.05*(f[0]%2))]*4)
def cage(s,p,z):
    """carcasse de bois autour des jeunes arbres"""
    p=np.array(p);r=.62;H=1.95;K=[p+[x*r,y*r] for x,y in((-1,-1),(1,-1),(1,1),(-1,1))]
    for i in range(4):
        a,b=K[i],K[(i+1)%4];poutre(s,[*a,z-.1],[*a,z+H],.042,BO)
        for h in(.12,H-.10,H-.24):poutre(s,[*a,z+h],[*b,z+h],.034 if h<1 else .055,BO)
def pompe(s,p,z):
    V=(.10,.20,.15);tour(s,'mobilier',p,[(.17,z-.05),(.17,z+.08),(.115,z+.12),(.10,z+.72),(.14,z+.76),(.14,z+.82),(.105,z+.86),(.10,z+1.12),(.145,z+1.16),(.12,z+1.27),(.05,z+1.34),(.0,z+1.36)],10,0,tuple(c**2.2 for c in V));p=np.array(p);poutre(s,[*p,z+.62],[p[0]+.05,p[1]+.24,z+.58],.03,V);poutre(s,[p[0]-.12,p[1],z+1.0],[p[0]-.30,p[1]-.06,z+.62],.018,V)
def portail(s,z,texte):
    """portail de la chapelle des Pénitents Gris, au bout du pont : pilastres, entablement, fronton cintré ; grille de fer côté rue"""
    sm=(st(-219.8)+st(-214.4))/2;n=ent(G,np.array([sm]))[0];u=ent(D,np.array([sm]))[0];o=ent(RD,np.array([sm]))[0];o=o-n*(LineString([o+n*.5,o-n*9]).intersection(BAT).distance(Point(*(o+n*.5)))-.5-.72);z0=float(niveau(o)[0]);col=(.90,.79,.58);W=lambda x,e:o+u*x+n*e
    def bl(x0,x1,e0,e1,a,b,c=col):boite(s,'taille',W((x0+x1)/2,(e0+e1)/2),u,(x1-x0)/2,(e1-e0)/2,z0+a,z0+b,True)
    t0=getattr(s,'teinte',None);s.teinte=col
    bl(-3.1,-1.02,-.7,0,-.4,6.1);bl(1.02,3.1,-.7,0,-.4,6.1)
    A=arc(0,1.02,2.7,2.75,0,12);A=np.array(A)
    P=[(-1.02,6.1),(1.02,6.1)]+[(x,h) for x,h in A[np.argsort(-A[:,0])] if h>=2.7] # tympan au-dessus de l'arc
    P=np.array([(-1.02,2.75),*[(1.02*np.cos(t),2.75+1.02*np.sin(t)) for t in np.linspace(np.pi,0,13)][1:],(1.02,6.1),(-1.02,6.1)]);T=tr.triangulate(dict(vertices=P,segments=[(i,(i+1)%len(P)) for i in range(len(P))]),'p');V=np.array([[*W(x,0),z0+h] for x,h in T['vertices']]);f=T['triangles'];q=np.cross(V[f[0][1]]-V[f[0][0]],V[f[0][2]]-V[f[0][0]])[:2]@n;s.tri('taille',V,f if q>0 else f[:,::-1])
    for a,b in zip(np.linspace(np.pi,0,13)[:-1],np.linspace(np.pi,0,13)[1:]): # intrados et archivolte
        c=lambda t,r,e:[*W(r*np.cos(t),e),z0+2.75+r*np.sin(t)]
        s.quad('taille',[c(a,1.02,0),c(b,1.02,0),c(b,1.02,-.6),c(a,1.02,-.6)]);s.quad('taille',[c(a,1.02,.07),c(b,1.02,.07),c(b,1.24,.07),c(a,1.24,.07)][::-1]);s.quad('taille',[c(a,1.24,0),c(b,1.24,0),c(b,1.24,.07),c(a,1.24,.07)]);s.quad('taille',[c(a,1.02,.07),c(b,1.02,.07),c(b,1.02,0),c(a,1.02,0)])
    for w in(-1,1):
        x=w*1.75;bl(x-.42,x+.42,0,.30,-.3,.75);bl(x-.34,x+.34,0,.20,.75,4.35);bl(x-.40,x+.40,0,.27,.75,.92);bl(x-.40,x+.40,0,.27,4.2,4.32);bl(x-.44,x+.44,0,.31,4.32,4.46);bl(x-.38,x+.38,.0,.24,4.46,4.98)
        s.quad('taille',[[*W(w*1.02,0),z0-.3],[*W(w*1.02,-.6),z0-.3],[*W(w*1.02,-.6),z0+2.75],[*W(w*1.02,0),z0+2.75]][::1 if w<0 else -1])
    bl(-2.2,2.2,0,.16,4.46,4.98);bl(-2.42,2.42,0,.42,4.98,5.10);bl(-2.55,2.55,0,.52,5.10,5.22)
    for k in range(14): # fronton cintré interrompu
        a,b=[np.radians(28+124*q/14) for q in(k,k+1)]
        if 5<=k<=8:continue
        R=2.75;c=lambda t,r,e:[*W(r*np.cos(t),e),z0+3.85+r*np.sin(t)]
        for e0,e1,r0,r1 in((0,.46,R-.24,R),):
            s.quad('taille',[c(a,r0,e1),c(b,r0,e1),c(b,r1,e1),c(a,r1,e1)][::-1]);s.quad('taille',[c(a,r1,e0),c(b,r1,e0),c(b,r1,e1),c(a,r1,e1)][::1]);s.quad('taille',[c(a,r0,e0),c(b,r0,e0),c(b,r0,e1),c(a,r0,e1)][::-1])
            for t,g in((a,1),(b,-1)):
                if (g>0 and k in(0,9)) or (g<0 and k in(4,13)):s.quad('taille',[c(t,r0,0),c(t,r0,e1),c(t,r1,e1),c(t,r1,0)][::g])
    bl(-.42,.42,0,.24,5.22,6.35);bl(-.30,.30,.24,.34,5.45,6.05);bl(-3.2,3.2,-.75,.1,6.1,6.28) # cartouche et chaperon
    # vantaux de bois au fond
    AM(s,[[*W(-1.02,-.55),z0-.1],[*W(1.02,-.55),z0-.1],[*W(1.02,-.55),z0+3.8],[*W(-1.02,-.55),z0+3.8]],[[0,2,1],[0,3,2],[0,1,2],[0,2,3]],None,[(.25,.16,.10)]*4)
    for w in(-1,1):
        for a,b in((.25,1.25),(1.4,2.6)):
            q=[[*W(w*.5-.36,-.53),z0+a],[*W(w*.5+.36,-.53),z0+a],[*W(w*.5+.36,-.53),z0+b],[*W(w*.5-.36,-.53),z0+b]];AM(s,q,[[0,2,1],[0,3,2],[0,1,2],[0,2,3]],None,[(.31,.20,.13)]*4)
    s.teinte=t0
    g=ent(RG,np.array([sm]))[0]+n*.35;grille(s,g-u*2.3,g-u*.1,z0,z0,2.9,.12);grille(s,g+u*.1,g+u*2.3,z0,z0,2.9,.12)
    for w in(-1,1):boite(s,'taille',g+u*w*2.55,u,.24,.24,z0-.3,z0+3.1)
TRONCS=[]
# arbustes des jardins, devinés derrière les grilles (x, y, hauteur, rayon) : essences et tailles supposées
JARDIN=[(-205.6,-345.2,8.8,3.3),(-210.5,-340.,7.6,3.),(-202.6,-350.2,7.2,2.9),(-214.5,-337.,9.2,3.5),(-231.8,-299.8,9.6,4.1),(-238.2,-293.8,8.4,3.4)]
def arbres(A):
    """les platanes du quai reviennent entre le parapet et la chaussée"""
    A=A.copy();ax=LineString(C[:,:2]);n=0;TRONCS.clear()
    for a in A:
        p=Point(a[0],a[1])
        if a[3]<9 or TOUT.distance(p)>4.6 or a[0]>16:continue
        s_=ax.project(p);d=(a[:2]-ent(C[:,:2],np.array([s_]))[0])@ent(G,np.array([s_]))[0];h=float(np.interp(s_,S,C[:,2]))
        if any(np.hypot(*(ent(C[:,:2],np.array([s_]))[0]-np.array(w[:2])))<3.4 for w in ROUES):s_+=5.2
        if d<-h-1.6:continue # jardin de l'autre rive
        a[:2]=ent(RG,np.array([s_]))[0]+ent(G,np.array([s_]))[0]*(1.25 if a[3]>16 else 1.35);a[2]=niveau(a[:2])[0];n+=1;TRONCS.append(tuple(float(q) for q in a[:5]))
    A=np.r_[A,[[x,y,float(niveau((x,y))[0])+.15,h,r] for x,y,h,r in JARDIN]];print('arbres du quai',n);return A
def remplace(w):return False
def voirie(M):return M
def mobilier(INST):
    """terrasses posées sur le canal couvert"""
    r=np.random.default_rng(5)
    for xa,xb,pa in((-164.5,-154.5,'parasol_ecru'),(-141.5,-130,'parasol_ecru')):
        for s_ in np.arange(st(xa)+1,st(xb),2.05):
            for o in(-1.1,.9,2.9):
                p=ent(C[:,:2],np.array([s_]))[0]+ent(G,np.array([s_]))[0]*o;a=float(np.arctan2(*ent(D,np.array([s_]))[0][::-1]));z=float(niveau(p)[0]);f=lambda q,an,t:INST.setdefault(t,[]).append((float(q[0]),float(q[1]),z,an,1.,1.,1.,16777215.,1));f(p,a,'table')
                for k in range(2 if r.random()<.5 else 4):an=a+k*np.pi+(np.pi/2 if k>1 else 0)+r.normal(0,.1);f(p+.62*np.array([np.cos(an),np.sin(an)]),an,'chaise')
                if o==.9 and int(s_)%2==0:f(p+[.5,0],a,pa)
def roues():
    o=[]
    for x,y,r,l in ROUES:
        s_=float(LineString(C[:,:2]).project(Point(x,y)));u=ent(D,np.array([s_]))[0];c=ent(C[:,:2],np.array([s_]))[0];h=float(np.interp(s_,S,C[:,2]));o.append([round(float(v),3) for v in(c[0]+734,c[1]-350,ZE+r-.12,u[0],u[1],r,2*h-.55)])
    return o
