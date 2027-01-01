"""Sol à ruptures nettes : le relevé au mètre arrondit marches et murs en talus. On recoupe le maillage sur les lignes de rupture ;
chaque côté reçoit son propre niveau, pris sur les points LiDAR situés du même côté, à plus d'un mètre de la ligne.
Lignes : 'marches' (emmarchement), 'mur' (soutènement), 'flanc' (bord d'escalier, déjà modelé). Dalles : plan ajusté sur le relevé.
Appel seul : pose le terrain (data/terrain.pkl) et data/ruptures.pkl. Depuis scene.py : place(s)."""
import numpy as np,pickle,os,sys,shutil,shapely,triangle as tr
from shapely.geometry import Polygon,LineString,box,Point
from shapely.ops import unary_union
from shapely import STRtree
from scipy.spatial import cKDTree
GARE=os.path.basename(os.getcwd())=='gare'
def lit(n):return pickle.load(open(n,'rb'))
def config():
    if GARE:
        from halles import P
        q=lambda s,d:tuple(P(s,d,0)[:2])
        return dict(Z=[Polygon([q(-.4,-2.),q(-.4,66.),q(-18,68.),q(-22,40.),q(-20,-2.)])],bord=.8,
            L=[dict(n='rampe',t='flanc',p=[q(-5.05,1.5),q(-5.05,64.)])],plans=[],pas=16.)
    o=lambda y,x0,x1,a,xm:[(x,y+np.tan(np.radians(a))*(x-xm)) for x in(x0,x1)]
    L=[dict(n='haut',t='marches',p=[(-10.8,44.8),(24.9,50.3)],g=.36),
       dict(n='mi1',t='marches',p=o(27.6,-8.6,28.0,9.5,10.5),g=.4),dict(n='mi2',t='marches',p=o(23.1,-8.4,25.5,9.5,10.5),g=.4),
       dict(n='ouest',t='marches',p=[(3.2,13.),(1.7,-14.2)],g=.34,h=.165),
       dict(n='bas',t='marches',p=[(1.7,-14.2),(32.6,-15.8)],g=.36)]
    for k,y in enumerate((-22.,-26.75,-32.,-37.75,-47.75)):L.append(dict(n='palier%d'%k,t='marches',p=o(y,3.4,33.4+.02*k,-3.,17.5),g=.4))
    L+=[dict(n='sud',t='marches',p=[(-.6,-54.3),(30.4,-56.)],g=.38),
        # entrée du Palais : mur, montée au nord, escalier au sud
        dict(n='entree',t='mur',p=[(30.4,-56.),(31.0,-59.4),(30.9,-61.5),(30.6,-66.),(30.62,-69.5),(30.85,-73.5),(31.0,-77.),(30.92,-79.5),(30.6,-82.5),(30.3,-85.5),(29.95,-87.9),(28.05,-96.6)],par=.08,grille=True), # tracé, fruit et volée d'après le relevé 3D de la place (22 marches de 15,5 cm)
        dict(n='entree_marches',t='marches',p=[(29.95,-87.9),(40.76,-89.92)],g=.396,n_=22,c=(.70,.68,.63)),
        # double escalier de la fontaine
        dict(n='palier_f',t='mur',p=[(29.15,-7.7),(27.8,2.7),(27.0,8.6),(25.6,19.6)],par=.0),
        dict(n='f_nord',t='marches',p=[(26.75,11.2),(30.6,11.6)],g=.45,n_=18),dict(n='f_sud',t='marches',p=[(28.05,.4),(31.6,.2)],g=.43,n_=18),
        dict(n='s1',t='mur',p=[(11.8,121.9),(13.1,121.3),(17.7,97.3),(19.1,84.1),(26.,36.9),(29.6,19.8),(30.6,11.6)],par=.95),
        dict(n='s3',t='mur',p=[(31.6,.2),(32.6,-7.6),(35.6,-48.2),(35.5,-51.)],par=.95),
        dict(n='s2',t='mur',p=[(33.5,82.4),(44.4,47.2),(52.,19.4),(39.9,18.4),(37.5,16.2),(38.3,13.),(37.2,9.8),(36.4,6.6),(37.5,3.1),(39.7,0.),(39.8,-3.1),(52.7,-4.1),(56.9,-13.4),(57.7,-29.),(57.3,-50.)],par=1.0),
        dict(n='s5',t='mur',p=[(-29.2,90.3),(-27.,90.8),(-23.8,89.6),(-19.,60.8),(-15.6,46.3),(-12.3,32.8),(-10.6,27.)],par=.95)]
    # dalles planes
    S1=Polygon([(-10.8,44.8),(24.9,50.3),(17.7,97.3),(15.4,109.2),(-18.8,101.),(-17.5,90.)]);S2=Polygon([(-10.8,44.8),(-8.6,o(27.6,-8.6,0,9.5,10.5)[0][1]),(28.,o(27.6,0,28.,9.5,10.5)[1][1]),(24.9,50.3)])
    S3=Polygon([(3.2,13.),(1.7,-14.2),(32.6,-15.8),(29.15,-7.7),(27.8,2.7),(27.,8.6),(25.6,19.6),(25.5,25.6),(5.,22.2)]);S5=Polygon([(-.6,-54.3),(30.4,-56.),(31.0,-59.4),(30.9,-61.5),(30.6,-66.),(30.62,-69.5),(30.85,-73.5),(31.0,-77.),(30.92,-79.5),(30.6,-82.5),(30.3,-85.5),(29.95,-87.9),(28.05,-96.6),(28.05,-117.),(-2.5,-117.)])
    R=Polygon([(-34,122),(-34,86),(-22,60),(-19,44),(-14,20),(-14,-126),(41,-126),(41,-62),(60,-62),(60,-10),(56,20),(48,46),(37,83),(36,123)])
    from shapely import affinity
    from shapely.geometry import shape
    import json
    f=json.load(open('data/construction_lineaire.json'));RO=Polygon([(36,123),(37,83),(48,46),(56,20),(60,24),(64,36),(112,46),(150,60),(198,40),(212,70),(232,205),(205,238),(150,246),(70,244),(-2,205),(-4,176),(34,150)]);k=0
    for q in(f['features'] if isinstance(f,dict) else f):
        if 'Mur de soutènement' not in(q['properties']['nature'],q['properties']['nature_detaillee']):continue
        for g in shapely.get_parts(affinity.translate(shape(q['geometry']),-845000,-6318600)):
            g=shapely.force_2d(g).simplify(.15)
            for h in shapely.get_parts(g.intersection(RO.buffer(2))):
                if h.geom_type=='LineString' and h.length>2 and h.difference(R.buffer(.5)).length>.6*h.length:L.append(dict(n='doms%d'%k,t='mur',p=[tuple(c[:2]) for c in h.coords],par=.9));k+=1
    L.append(dict(n='manutention',t='mur',p=[(157.6,-44.6),(160.35,-49.)],par=.95))
    L.append(dict(n='ste_anne',t='mur',p=[(177.3,31.2),(176.4,28.),(176.3,24.4)],par=.9))
    L.append(dict(n='amirande',t='mur',p=[(89.35,-126.5),(88.95,-133.),(88.3,-141.)],par=.42))
    return dict(Z=[R.union(RO),Polygon([(84.5,-126.2),(92.5,-126.2),(92.5,-143.),(82.,-143.),(82.,-140.)]),Polygon([(171.,20.),(186.,15.),(187.6,28.4),(178.4,30.6),(175.5,36.5),(172.,31.5),(166.,30.)]),Polygon([(153.5,-49.5),(154.5,-42.),(159.,-36.),(171.,-32.),(169.,-52.)])],bord=1.6,L=L,plans=[S1,S2,S3,S5],etend={2:Polygon([(28.05,.4),(31.6,.2),(32.6,-7.6),(33.,-15.8),(29.15,-7.7)]).union(Polygon([(26.75,11.2),(30.6,11.6),(29.6,19.8),(28.6,26.),(25.5,25.6),(25.6,19.6)])),3:Polygon([(30.5,-88.7),(41,-88.9),(41,-99),(30.05,-99)])},paliers=[(Polygon([(28.05,.4),(31.6,.2),(30.6,11.6),(26.75,11.2),(27.,8.6),(27.8,2.7)]),85)],pas=16.)
def prepare_():
    C=config();B=lit('data/bat.pkl');U=unary_union([b['P'] for b in B if b['P'].intersects(unary_union(C['Z']).buffer(8))]).buffer(0)
    return C,B,U
class Niveau:
    """altitude en un point, vue depuis son côté des lignes : plan pondéré sur les points relevés visibles"""
    def __init__(n,C,U,mnt,X0,Y0,emprises):
        n.bar=[LineString(l['p']) for l in C['L']];n.T=STRtree(n.bar);R=unary_union(C['Z']).buffer(9);x0,y0,x1,y1=R.bounds
        X,Y=np.meshgrid(np.arange(np.floor(x0)+.5,x1),np.arange(np.floor(y0)+.5,y1));q=np.c_[X.ravel(),Y.ravel()];pt=shapely.points(q);jj,ii=np.floor(q[:,1]-Y0).astype(int),np.floor(q[:,0]-X0).astype(int);de=(jj>=0)&(ii>=0)&(jj<mnt.shape[0])&(ii<mnt.shape[1]);z=np.full(len(q),np.nan);z[de]=mnt[jj[de],ii[de]]
        BU=U.buffer(.9);shapely.prepare(BU);BA=unary_union(n.bar);EM=unary_union(emprises) if emprises else Polygon();shapely.prepare(EM);dl=shapely.distance(BA,pt);ok=np.isfinite(z)&~shapely.contains(BU,pt)&~shapely.contains(EM,pt)
        n.S=[]
        for e in(1.25,.7,.3):k=ok&(dl>e);n.S.append((q[k],z[k],cKDTree(q[k])))
        n.pl=[]
        for P,pc in C.get('paliers',[]):k=shapely.contains(P.buffer(.6),pt)&np.isfinite(z);zz=float(np.percentile(z[k],pc));n.pl.append((P,np.array([0,0,zz])));print('palier horizontal %.2f m'%zz)
        for ip,P in enumerate(C['plans']):
            Q,Zq,_=n.S[0];k=shapely.contains(P.buffer(-.4),shapely.points(Q));A=np.c_[Q[k],np.ones(k.sum())];w=np.ones(k.sum())
            for _ in range(8):co=np.linalg.lstsq(A*w[:,None],Zq[k]*w,rcond=None)[0];r=np.abs(Zq[k]-A@co);w=1/(1+(r/.05)**2)
            n.pl.append((P.union(C['etend'][ip]) if ip in C.get('etend',{}) else P,co));print('dalle : pente %.1f %%, %.2f m en moyenne, écart médian %.0f cm'%(100*np.hypot(*co[:2]),np.average(Zq[k],weights=w),100*np.median(r)))
    def __call__(n,p,K=36):
        p=np.asarray(p,float);out=np.full(len(p),np.nan)
        for P,co in n.pl:k=np.isnan(out)&shapely.contains(P.buffer(.005),shapely.points(p));out[k]=np.c_[p[k],np.ones(k.sum())]@co
        for K,rm,(Q,Z,T) in((36,5.,n.S[0]),(36,3.,n.S[1]),(36,2.,n.S[2]),(300,16.,n.S[0]),(300,30.,n.S[1])):
            i=np.where(np.isnan(out))[0]
            if not len(i):break
            K=min(K,len(Q));d,j=T.query(p[i],k=K);sg=shapely.linestrings(np.stack([np.repeat(p[i],K,0),Q[j.ravel()]],1));vis=np.ones(len(sg),bool);vis[n.T.query(sg,predicate='intersects')[0]]=False;vis=vis.reshape(d.shape)
            r=np.where(vis,d,1e9).min(1);W=np.where(vis,np.exp(-(d/np.maximum(2.2,np.minimum(r,1e3)[:,None]*1.25))**2)+1e-9,0);ok=(vis.sum(1)>3)&(r<rm);i,j,W,r=i[ok],j[ok],W[ok],r[ok]
            if not len(i):continue
            x=Q[j]-p[i][:,None];zz=Z[j];sw=W.sum(1);c=(x*W[:,:,None]).sum(1)/sw[:,None];z0=(zz*W).sum(1)/sw;y=x-c[:,None];G=np.einsum('nk,nka,nkb->nab',W,y,y)+np.eye(2)[None]*(sw*.35)[:,None,None];g=np.linalg.solve(G,np.einsum('nk,nka->na',W*(zz-z0[:,None]),y)[:,:,None])[:,:,0];g*=np.minimum(1,np.where(r>4,.03,.13)/np.maximum(np.hypot(*g.T),1e-6))[:,None];out[i]=z0-(g*c).sum(1)
        i=np.isnan(out)
        if i.any():print('sans relevé visible',i.sum());out[i]=n.S[1][1][n.S[1][2].query(p[i])[1]]
        return out
def emprise(l):
    """surface couverte par une volée longue, du côté bas (orienté par l['c'])"""
    p=np.array(l['p'],float);d=p[-1]-p[0];n=np.array([d[1],-d[0]])/np.hypot(*d)*l.get('cote',1);w=l['g']*l['n_'];return Polygon([p[0],p[-1],p[-1]+n*w,p[0]+n*w])
COTE=dict(entree_marches=1,f_nord=-1,f_sud=1)
def terrain():
    C,B,U=prepare_();src='data/terrain_plat.pkl';T=lit(src);v=T['v'].astype(float);f=np.asarray(T['f']);mnt=np.load('data/mnt.npy').astype(float);X0,Y0=(-472,-462) if GARE else (-430,-420)
    for l in C['L']:
        if 'n_' in l:l['cote']=COTE[l['n']]
    # les emmarchements qui finissent contre un mur s'y arrêtent exactement
    mu=[l for l in C['L'] if l['t']=='mur']
    for l in C['L']:
        if l['t']!='marches':continue
        l['p']=[tuple(map(float,c)) for c in l['p']]
        for e in(0,-1):
            d_=[(LineString(m['p']).distance(Point(l['p'][e])),i) for i,m in enumerate(mu)];dm,i=min(d_) if d_ else (9,0)
            if dm<1.3:
                g=LineString(mu[i]['p']);t=g.project(Point(l['p'][e]));c=tuple(np.round(g.interpolate(t).coords[0],4));ks=[g.project(Point(q)) for q in mu[i]['p']];j=int(np.argmin(np.abs(np.array(ks)-t)))
                if abs(ks[j]-t)<.25:c=tuple(np.round(mu[i]['p'][j],4))
                else:mu[i]['p'].insert(int(np.searchsorted(ks,t)),c)
                l['p'][e]=c
    if not GARE:
        q={l['n']:l['p'] for l in C['L']};fs,fn,en=q['f_sud'],q['f_nord'],q['entree_marches'];C['paliers']=[(Polygon([fs[0],fs[-1],fn[-1],fn[0],(27.,8.6),(27.8,2.7)]),85),(Polygon([(50.,18.6),(39.9,18.4),(37.5,16.2),(38.3,13.),(37.2,9.8),(36.4,6.6),(37.5,3.1),(39.7,0.),(39.8,-3.1),(48.2,-3.75),(48.4,-.6),(57.5,-.6),(57.5,18.6)]),40)]
        C['etend']={2:Polygon([fs[0],fs[-1],(32.6,-7.6),(33.,-15.8),(29.15,-7.7)]).union(Polygon([fn[0],fn[-1],(29.6,19.8),(28.6,26.),(25.5,25.6),(25.6,19.6)])),3:Polygon([en[0],en[-1],(41,-89.97),(41,-99),(28.05,-99),(28.05,-96.6)])}
    Zt=unary_union(C['Z']);D=[box(-1e4,-1e4,1e4,1e4)]
    N=Niveau(C,U,mnt,X0,Y0,[emprise(l) for l in C['L'] if 'n_' in l])
    # maille contrainte
    G=Zt.difference(U.buffer(-.15));G=[g for g in shapely.get_parts(G) if g.geom_type=='Polygon' and g.area>1.5];pts=[];seg=[];mk=[];tr_=[]
    def ajoute(c,m,ferme):
        o=len(pts);pts.extend(map(tuple,c));k=len(c)
        for i in range(k if ferme else k-1):seg.append((o+i,o+(i+1)%k));mk.append(m)
    for g in G:
        for r in(g.exterior,*g.interiors):ajoute(np.array(shapely.segmentize(r.simplify(.02),5.).coords)[:-1],1,True)
        for r in g.interiors:tr_.append(np.array(Polygon(r).representative_point().coords[0]))
    GU=unary_union(G)
    for h in shapely.get_parts(Polygon(GU.convex_hull).difference(GU)):
        if h.area>.05:tr_.append(np.array(h.representative_point().coords[0]))
    for i,l in enumerate(C['L']):
        for h in shapely.get_parts(LineString(l['p']).intersection(GU)):
            if h.geom_type=='LineString' and h.length>.3:ajoute(np.array(shapely.segmentize(h,2.5 if l['t']=='mur' else 5.).coords),10+i,False)
    P=np.round(np.array(pts),4);q,ix=np.unique(P,axis=0,return_inverse=True);ix=ix.ravel();seg=ix[np.array(seg)];k=seg[:,0]!=seg[:,1];mk=np.array(mk)[k];seg=seg[k]
    M=tr.triangulate(dict(vertices=q,segments=seg,segment_markers=mk[:,None],holes=np.array(tr_)),'pq24a%.1fe'%C['pas']);V=M['vertices'];F=M['triangles'];p=V[F];n=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]);F=np.where((n>0)[:,None],F,F[:,::-1])
    E=M['edges'];em=M['edge_markers'].ravel();ru={tuple(sorted(e)):int(m)-10 for e,m in zip(E.tolist(),em) if m>=10}
    # dédoublement des sommets le long des ruptures
    from collections import defaultdict
    inc=defaultdict(list);ar=defaultdict(list)
    for t,a in enumerate(F):
        for i in range(3):inc[a[i]].append(t);ar[tuple(sorted((a[i],a[(i+1)%3])))].append(t)
    Fn=F.copy();ce=V[F].mean(1);sr={i for e in ru for i in e};lib=np.array([i in inc and i not in sr for i in range(len(V))]);mp_=np.full(len(V),-1);mp_[lib]=np.arange(lib.sum());Fn=mp_[F];NQ=[(a,a) for a in V[lib]]
    for i in sorted(sr):
        if i not in inc:continue
        pa={t:t for t in inc[i]}
        def R(a):
            while pa[a]!=a:a=pa[a]
            return a
        for e,ts in((e,ar[e]) for t in inc[i] for e in[tuple(sorted((i,j))) for j in F[t] if j!=i]):
            if len(ts)==2 and e not in ru:pa[R(ts[0])]=R(ts[1])
        gp=defaultdict(list);[gp[R(t)].append(t) for t in inc[i]]
        for g in gp.values():
            c=ce[g].mean(0)-V[i];c/=max(np.hypot(*c),1e-9);
            if len(g)>1: # côté sûr : le centre du triangle médian
                g_=g[len(g)//2];c=ce[g_]-V[i];c/=np.hypot(*c)
            for t in g:Fn[t,list(F[t]).index(i)]=len(NQ)
            NQ.append((V[i],V[i]+c*.06))
    xy=np.array([a for a,_ in NQ]);z=N(np.array([b for _,b in NQ]))
    for l in C['L']:
        if l['n']=='entree_marches':
            a=np.array(l['p'],float);d=a[-1]-a[0];n_=np.array([d[1],-d[0]])/np.hypot(*d);l['pied']=float(np.median(N(np.array([a[0]+d*t+n_*(l['g']*(l['n_']-1)+.35) for t in(.2,.4,.6,.8)]))));print('pied de l’escalier d’entrée %.2f'%l['pied'])
    # raccord au terrain voisin sur le bord de la zone
    def orig(p_):
        from tin import Tin
        o=np.ma.filled(Tin(v,f)(p_[:,0],p_[:,1]),np.nan)
        return np.where(np.isfinite(o),o,v[cKDTree(v[:,:2]).query(p_)[1],2])
    bd=shapely.distance(Zt.exterior if Zt.geom_type=='Polygon' else Zt.boundary,shapely.points(xy));k=bd<C['bord'];w=1-bd[k]/C['bord'];z[k]=z[k]*(1-w)+orig(xy[k])*w
    # découpe du terrain d'origine
    Z=Zt.buffer(-.12);shapely.prepare(Z);t3=shapely.polygons(v[f][:,:,:2]);ded=shapely.contains_properly(Z,t3);tou=shapely.intersects(Z,t3)&~ded
    from verger import triangles
    nv,nf,n=[v],[f[~ded&~tou]],len(v)
    for t in np.where(tou)[0]:
        q_=v[f[t]];co=np.linalg.inv(np.c_[q_[:,:2],np.ones(3)])@q_[:,2]
        for A in triangles(t3[t].difference(Z)):
            a2=(A[1,0]-A[0,0])*(A[2,1]-A[0,1])-(A[1,1]-A[0,1])*(A[2,0]-A[0,0])
            if abs(a2)<2e-5:continue
            A=A if a2>0 else A[::-1];nv.append(np.c_[A,np.c_[A,np.ones(3)]@co]);nf.append(np.arange(n,n+3)[None]);n+=3
    nv.append(np.c_[xy,z]);nf.append(Fn+n);VV=np.concatenate(nv);FF=np.concatenate(nf);us=np.unique(FF);mp=np.full(len(VV),-1);mp[us]=np.arange(len(us))
    # ruptures : niveaux des deux côtés, sommet par sommet
    RU={l['n']:dict(l,e=[]) for l in C['L']};nq=np.array([b for _,b in NQ])
    for e,i in ru.items():
        ts=ar[e]
        if len(ts)!=2:continue
        s_=[[z[Fn[t,list(F[t]).index(j)]] for j in e] for t in ts];hi=int(np.mean(s_[1])>np.mean(s_[0]));cb=ce[ts[1-hi]];RU[C['L'][i]['n']]['e'].append((V[e[0]],V[e[1]],np.array(s_[hi]),np.array(s_[1-hi]),cb))
    for k_,l in RU.items():
        if l['e']:d=np.array([(e[2]-e[3]).mean() for e in l['e']]);print('%-15s %-8s dénivelé %.2f à %.2f m'%(k_,l['t'],d.min(),d.max()))
    pickle.dump(RU,open('data/ruptures.pkl','wb'));T['v']=VV[us].astype(T['v'].dtype);T['f']=mp[FF].astype(f.dtype);pickle.dump(T,open('data/terrain.pkl','wb'));print('sol recoupé : %d facettes (%d avant)'%(len(FF),len(f)))
MARCHE=(.80,.76,.68);MUR=(.90,.84,.72)
def face(s,mat,Q,d,C=None):
    """quadrilatère tourné vers la direction d"""
    Q=np.asarray(Q,float);n=np.cross(Q[1]-Q[0],Q[2]-Q[0])+np.cross(Q[2]-Q[0],Q[3]-Q[0]);s.quad(mat,Q if n@np.asarray(d,float)>=0 else Q[::-1],None,None if C is None else np.repeat([C],4,0))
def chaine(l):
    """arêtes d'une rupture mises bout à bout : abscisse, position, haut, bas, côté bas"""
    g=LineString(l['p']);R=[]
    for a,b,hi,lo,cb in l['e']:
        sa,sb=g.project(Point(a)),g.project(Point(b));m=(a+b)/2;u=(b-a)/max(np.hypot(*(b-a)),1e-9);n=np.array([-u[1],u[0]]);n=n*(1 if (cb-m)@n>0 else -1)
        if sa>sb:sa,sb,a,b,hi,lo=sb,sa,b,a,hi[::-1],lo[::-1]
        R.append((sa,sb,a,b,hi,lo,n))
    R.sort(key=lambda r:r[0]);R=[list(r) for r in R];d=[float((r[4]-r[5]).max()) for r in R] # là où le dénivelé s'annule, le côté bas est celui du tronçon voisin
    for i,r in enumerate(R):
        if d[i]<.12:
            k=[j for j in range(len(R)) if d[j]>=.12]
            if k:
                j=min(k,key=lambda j:abs(j-i));r[6]=r[6] if r[6]@R[j][6]>0 else -r[6]
    return g,R
def marches(s,l,leger):
    g,R=chaine(l)
    if not R:return 0
    D=max(float((r[4]-r[5]).max()) for r in R)
    if 'pied' in l:D=float(np.median([h for r in R for h in r[4]]))-l['pied']
    C_=np.array(l.get('c',MARCHE))
    if D<.05:return 0
    n_=l.get('n_');h=D/n_ if n_ else l.get('h') or D/max(1,int(np.ceil(D/.18-.05)));n=n_ or max(1,int(np.ceil(D/h-1e-6)));t=l['g'];up=np.array([0,0,1.])
    X=[r[0] for r in R]+[R[-1][1]];H=[r[4][0] for r in R]+[R[-1][4][1]];P=[r[2] for r in R]+[R[-1][3]];N=R[len(R)//2][6]
    if leger or n_ or len(X)>2:
        L_=np.linspace(X[0],X[-1],2 if leger or n_ else max(2,int((X[-1]-X[0])/6)+1));H=np.interp(L_,X,H);P=np.c_[np.interp(L_,X,[p[0] for p in P]),np.interp(L_,X,[p[1] for p in P])]
    if n_:H=np.full(len(H),float(np.median([h for r in R for h in r[4]]))) # le coin contre la façade peut avoir pris le niveau du bas
    for i in range(len(P)-1):
        A,B=P[i],P[i+1];a,b=H[i],H[i+1];q=lambda p,e,z:[*(p+N*e),z]
        if not n_:face(s,'taille',[q(A,-t,a+.012),q(B,-t,b+.012),q(B,0,b+.012),q(A,0,a+.012)],up,MARCHE)
        for k in range(n):
            e=k*t;za,zb=a-k*h+.012,b-k*h+.012;bas=.03 if k<n-1 else .25
            face(s,'taille',[q(A,e,za),q(B,e,zb),q(B,e,zb-h-bas),q(A,e,za-h-bas)],[*N,0],tuple(C_*.88))
            if k<n-1:face(s,'taille',[q(A,e,za-h),q(B,e,zb-h),q(B,e+t,zb-h),q(A,e+t,za-h)],up,tuple(C_*(1-.05*(k%2))))
    for p,z,o in((P[0],H[0],P[0]-P[-1]),(P[-1],H[-1],P[-1]-P[0])):
        for k in range(n-1):face(s,'taille',[[*(p+N*k*t),z-n*h-.2],[*(p+N*(k+1)*t),z-n*h-.2],[*(p+N*(k+1)*t),z-(k+1)*h+.012],[*(p+N*k*t),z-(k+1)*h+.012]],[*o,0],tuple(C_))
    return n
def volee(RU,n,y):
    """niveau de la volée n à l'ordonnée y (escaliers droits, orientés nord-sud)"""
    l=RU[n];_,R=chaine(l);hi=float(np.median([r[4].mean() for r in R]));lo=float(np.median([r[5].mean() for r in R]));y0=np.mean([c[1] for c in l['p']]);w=l['g']*(l['n_']-1);return hi-(hi-lo)*np.clip((y-y0)*np.sign(R[0][6][1])/w,0,1)
def murs(s,l,leger,RU,mat):
    """mur de soutènement : parement, parapet et couronnement"""
    g,R=chaine(l);par=l.get('par',.9);e=.24;top=[]
    if not R:return []
    # profil en long : les hauteurs du LiDAR sont lissées, les angles raccordés en onglet
    nd_=[R[0][2]]+[r[3] for r in R];X=np.array(nd_);n_=len(X);N_=np.array([r[6] for r in R]);hi=np.array([R[0][4][0]]+[max(R[i][4][1],R[i+1][4][0]) for i in range(n_-2)]+[R[-1][4][1]]);lo=np.array([R[0][5][0]]+[min(R[i][5][1],R[i+1][5][0]) for i in range(n_-2)]+[R[-1][5][1]])
    M_=np.zeros((n_,2))
    for i in range(n_):
        u,w=N_[max(i-1,0)],N_[min(i,n_-2)];b_=u+w;k=np.hypot(*b_);M_[i]=u if k<.4 else b_/k/max(k/2,.55)
    H=hi.copy()
    if l['n'] not in('entree','palier_f') and n_>3:
        q=np.r_[H[0],H[0],H,H[-1],H[-1]];med=np.array([np.median(q[i:i+5]) for i in range(n_)]);q=np.r_[med[0],med,med[-1]];H=np.maximum((q[:-2]+2*q[1:-1]+q[2:])/4,hi-.35)
    ht_=H+par
    if l['n']=='entree':
        for i,p in enumerate(X):
            if p[1]<-87.95: # le couronnement suit le nez des marches
                m_=RU['entree_marches'];a_=np.array(m_['p'],float);d_=a_[-1]-a_[0];e_=(p-a_[0])@np.array([d_[1],-d_[0]])/np.hypot(*d_);h_=float(np.median([h for r in chaine(m_)[1] for h in r[4]]));ht_[i]=max(h_-(h_-m_['pied'])*np.clip(e_/(m_['g']*(m_['n_']-1)),0,1),lo[i])+par
    if l['n']=='palier_f':
        for i,p in enumerate(X):ht_[i]=(volee(RU,'f_nord',p[1]) if p[1]>5 else volee(RU,'f_sud',p[1]))+.92
    for i,r in enumerate(R):
        a,b,n=X[i],X[i+1],N_[i];ht=ht_[i:i+2];h_=hi[i:i+2];l_=lo[i:i+2]
        if l['n'] not in('entree','palier_f') and max(r[4]-r[5])<.18:top.append(None);continue
        m=(M_[i],M_[i+1]);zb=np.minimum(h_,l_)-.5;q=lambda j,d,z:[*((a,b)[j]+m[j]*d),z];ar=h_-.4 if l['n']!='palier_f' else zb
        f_=[e+(.10*(ht[j]-zb[j]) if l['n']=='entree' else 0) for j in(0,1)];face(s,mat,[q(0,f_[0],zb[0]),q(1,f_[1],zb[1]),q(1,e,ht[1]),q(0,e,ht[0])],[*n,0]);face(s,mat,[q(0,-e,ar[0]),q(1,-e,ar[1]),q(1,-e,ht[1]),q(0,-e,ht[0])],[*-n,0])
        k=.06 if not leger else 0;hc=.14
        face(s,mat,[q(0,e+k,ht[0]+hc),q(1,e+k,ht[1]+hc),q(1,-e-k,ht[1]+hc),q(0,-e-k,ht[0]+hc)],[0,0,1])
        for d,o in((e+k,1),(-e-k,-1)):face(s,mat,[q(0,d,ht[0]),q(1,d,ht[1]),q(1,d,ht[1]+hc),q(0,d,ht[0]+hc)],[*(n*o),0])
        if k:
            for d,o in((e,1),(-e,-1)):face(s,mat,[q(0,d,ht[0]),q(1,d,ht[1]),q(1,d+k*o,ht[1]),q(0,d+k*o,ht[0])],[0,0,-1])
        top.append((a,b,ht,n,zb))
    # abouts de chaque tronçon continu
    for i,t in enumerate(top):
        if not t:continue
        a,b,ht,n,zb=t
        if i==0 or not top[i-1]:p,j,u=a,0,(a-b);face(s,mat,[[*(p+n*e),zb[j]],[*(p-n*e),zb[j]],[*(p-n*e),ht[j]+.14],[*(p+n*e),ht[j]+.14]],[*u,0])
        if i==len(top)-1 or not top[i+1]:p,j,u=b,1,(b-a);face(s,mat,[[*(p+n*e),zb[j]],[*(p-n*e),zb[j]],[*(p-n*e),ht[j]+.14],[*(p+n*e),ht[j]+.14]],[*u,0])
    return [t for t in top if t]
def zone():return unary_union(config()['Z'])
def place(s,vit,leger):
    import verger as VG
    from prim import boite
    RU=lit('data/ruptures.pkl');n=0;L=VG.Lot()
    if not GARE:
        import juiverie;RU=juiverie.ruptures(RU)
    for l in RU.values():
        if l['t']=='marches':n+=marches(s,l,leger)
        elif l['t']=='mur':
            s.clair=l['n'] in('entree','palier_f','s1','s2','s3','amirande','manutention');T=murs(s,l,leger,RU,'pierre' if s.clair else 'rempart');s.clair=False
            if l['n'] in('s2','palier_f') and T:
                s.clair=True
                for i,(a,b,ht,nn,zb) in enumerate(T):
                    if l['n']=='s2' and not(-3.2<(a[1]+b[1])/2<18.6 and a[0]<40.5):continue
                    d=(b-a)/np.hypot(*(b-a));c=(a+b)/2;l_=np.hypot(*(b-a))/2
                    if l['n']=='s2':
                        boite(s,'pierre',c+nn*.27,d,l_+.03,.05,max(zb)+.4,max(zb)+1.05,True);boite(s,'pierre',c+nn*.29,d,l_+.05,.07,min(ht)-.62,min(ht)-.42,True)
                        if not leger or i%2==0:boite(s,'pierre',a+nn*.28,d,.3,.06,min(zb)+.4,min(ht)-.42)
                s.clair=False
            if l.get('grille'): # garde-corps de fer à arceaux, sur la montée et l'escalier de l'entrée
                F=(.055,.030,.022);pas=.16 if not leger else .8
                for a,b,ht,nn,_ in T:
                    if ht[0]-l['par']<31.15 and a[1]>-70:continue
                    d=np.hypot(*(b-a));z=lambda t,h:ht[0]+(ht[1]-ht[0])*t+.14+h
                    for h in((.12,.86) if not leger else (.9,)):L.poutre([*a,z(0,h)],[*b,z(1,h)],.03,.03,F)
                    m=max(1,int(round(d/pas)))
                    for i in range(m):
                        p=a+(b-a)*(i/m);q=a+(b-a)*((i+1)/m);L.poutre([*p,z(i/m,0)],[*p,z(i/m,.92)],.022,.022,F)
                        if not leger:c=(p+q)/2;w=[[*(c-(q-p)/2*np.cos(x)),z((i+.5)/m,.92+.09*np.sin(x))] for x in np.linspace(0,np.pi,4)];[L.poutre(w[j],w[j+1],.018,.018,F) for j in range(3)]
    if 'entree_marches' in RU: # main courante côté façade, bloc et potelets au pied, plaque de bronze du mur
        l=RU['entree_marches'];a=np.array(l['p'],float);d=(a[-1]-a[0])/np.hypot(*(a[-1]-a[0]));n_=np.array([d[1],-d[0]]);H=float(np.median([h for r in chaine(l)[1] for h in r[4]]));F=(.055,.045,.040);g=l['g']*(l['n_']-1);z=lambda e:H-(H-l['pied'])*np.clip(e/g,0,1)
        q=lambda t,e,h:[*(a[0]+d*t+n_*e),z(e)+h];E=np.linspace(-.25,g+.1,8)
        for e0,e1 in zip(E[:-1],E[1:]):L.poutre(q(6.25,e0,.95),q(6.25,e1,.95),.04,.04,F)
        for e in E:L.poutre(q(6.25,e,-.1),q(6.25,e,.95),.028,.028,F)
        s.clair=True;c=a[0]+n_*(g+.75)-d*.1;boite(s,'pierre',c,d,.34,.24,l['pied']-.2,l['pied']+.33,True);s.clair=False
        for t in(1.3,3.,4.7):p=a[0]+d*t+n_*(g+1.5);L.poutre([*p,l['pied']-.2],[*p,l['pied']+.95],.07,.07,(.05,.05,.055))
        L.poutre([30.10,-83.25,31.1],[30.17,-82.4,31.1],.1,.5,(.16,.13,.055))
    L.pose(s,'mobilier');print('sol : %d marches, %d murs'%(n,sum(l['t']=='mur' for l in RU.values())))
if __name__=='__main__':
    terrain()
    if not GARE:shutil.copy('data/terrain.pkl','data/terrain_av_verger.pkl')
