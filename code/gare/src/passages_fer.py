"""Passages sous la voie ferrée : tranchée creusée dans le terrain, culées, tabliers, poutres, colonnes, arche, garde-corps.
Tracés et limites de hauteur : OpenStreetMap ; niveaux : LiDAR HD (rue et plate-forme) ; bords relevés sur l'orthophoto IGN ;
aspect d'après des photos Panoramax (référence visuelle). Le LiDAR ne voit pas sous les tabliers : épaisseurs et intérieurs sont estimés."""
import pickle,os,numpy as np,shapely
from shapely.geometry import LineString,Polygon,Point,box
from shapely.ops import unary_union
OFF=dict(gare=(-50.,-742.),est=(734.,-350.))
# g, d : bords gauche et droit de la rue (repère centre, même sens) ; T : tabliers (deux arêtes, chacune de gauche à droite) ; h : gabarit libre
P=[
 dict(n='avenue Monclar',s='gare',g=[(66.9,-1073.),(62.4,-1090.4),(51.8,-1116.3),(43.,-1139.),(40.2,-1146.)],d=[(51.6,-1073.),(44.6,-1091.),(33.,-1118.4),(22.9,-1142.4),(20.8,-1147.5)],zr=17.75,h=4.1,
  T=[((67.6,-1075.2),(49.6,-1075.6)),((60.8,-1097.4),(40.8,-1097.8)),((56.4,-1108.2),(36.,-1111.8)),((42.4,-1143.),(21.,-1146.4))],mur='pierre',col=(.47,7.,.42),aile=(5.,0,0,3.),ext=46.,trot=(1.7,1.9)),
 dict(n='avenue Saint-Ruf',s='gare',g=[(239.4,-1066.),(241.6,-1076.5),(245.2,-1089.2),(249.,-1101.)],d=[(228.4,-1066.),(230.6,-1077.1),(234.6,-1090.5),(238.2,-1101.)],zr=18.1,h=4.15,
  T=[((239.9,-1068.9),(228.7,-1069.3)),((248.4,-1097.6),(237.,-1099.))],mur='pierre',aile=(7.,3.,15.,4.),zmin=22.75,trot=(1.9,1.5)),
 dict(n='tunnel du Blanchissage',s='gare',g=[(-289.6,-1077.),(-289.2,-1110.),(-288.9,-1149.)],d=[(-300.4,-1077.),(-300.,-1110.),(-299.6,-1149.)],zr=17.4,h=4.2,
  T=[((-289.4,-1079.4),(-300.6,-1079.4)),((-288.7,-1146.9),(-299.8,-1145.4))],mur='beton',aile=(9.,9.,4.,4.),prof=(9.5,4.),zmin=22.6,ext=32.,trot=(1.3,1.3)),
 dict(n='avenue de Saint-Jean, ouest',s='est',g=[(1020.6,-604.9),(1032.3,-609.8),(1046.3,-616.6)],d=[(1018.7,-609.3),(1030.4,-614.3),(1044.2,-621.2)],zr=19.1,h=4.1,
  T=[((1025.6,-607.),(1023.5,-611.4)),((1031.2,-609.4),(1029.2,-613.8)),((1036.2,-611.7),(1034.1,-616.1)),((1042.4,-614.7),(1040.3,-619.2))],mur='pierre',aile=(5.,5.,5.,5.),zmin=23.6,trot=(0,0)),
 dict(n='avenue de Saint-Jean, est',s='est',g=[(1094.4,-644.2),(1107.,-651.1),(1125.6,-661.4)],d=[(1091.4,-649.6),(1104.,-656.5),(1122.7,-666.8)],zr=18.95,h=4.6,
  T=[((1098.9,-646.7),(1099.8,-654.2)),((1105.2,-650.1),(1106.,-657.6)),((1112.9,-654.4),(1113.7,-661.8)),((1117.9,-657.1),(1118.7,-664.6))],mur='beton',aile=(4.,4.,4.,4.),zmin=24.6,trot=(0,1.6)),
 dict(n='avenue Ferdinand Bec',s='est',g=[(1105.,-707.2),(1117.4,-702.9),(1130.5,-698.6)],d=[(1107.,-712.6),(1119.2,-708.4),(1132.3,-704.)],zr=19.2,h=4.9,
  T=[((1109.7,-705.6),(1111.1,-711.2)),((1115.9,-703.4),(1117.3,-709.)),((1122.1,-701.3),(1123.4,-707.)),((1126.6,-699.9),(1127.9,-705.5))],mur='beton',arche=(0,),aile=(8.,6.,3.,3.),zmin=24.4,ext=14.,trot=(1.3,0)),
]
BETON,PIERRE=(.66,.635,.58),(.86,.80,.69)
def pas(L,p):n=max(1,int(np.ceil(L.length/p)));return np.array([L.interpolate(t,normalized=True).coords[0] for t in np.linspace(0,1,n+1)])
class Rue:
    """couloir réglé : deux rives, abscisse s de 0 à 1"""
    def __init__(o,q):
        ox,oy=OFF[q['s']];o.q=q;f=lambda c:np.array(c,float)-[ox,oy];o.G,o.D=LineString(f(q['g'])),LineString(f(q['d']));o.L=(o.G.length+o.D.length)/2;o.T=[f(t) for t in q['T']]
        n=max(8,int(o.L/1.2));o.S=np.linspace(0,1,n+1);o.g,o.d=(np.array([l.interpolate(s,normalized=True).coords[0] for s in o.S]) for l in(o.G,o.D));o.poly=Polygon(np.r_[o.g,o.d[::-1]]).buffer(0);o.m=(o.g+o.d)/2;o.A=LineString(o.m);o.w=np.hypot(*(o.g-o.d).T)
        w=(o.g-o.d)/o.w[:,None];o.nw=w # vers la rive gauche
        o.K=[(o.A.project(Point(t[0])),o.A.project(Point(t[1]))) for t in o.T]
    def s_(o,p):return np.array([o.A.project(Point(*c)) for c in np.atleast_2d(p)])/o.A.length
    def at(o,s):return np.c_[np.interp(s,o.S,o.m[:,0]),np.interp(s,o.S,o.m[:,1])]
def niveaux(q,v,o=None):
    """niveau de la chaussée le long de l'axe, lu là où le LiDAR la voit"""
    from scipy.spatial import cKDTree
    o=o or Rue(q);t=cKDTree(v[:,:2]);z=np.array([np.median(v[i,2]) if len(i:=t.query_ball_point(c,2.2)) else np.nan for c in o.m]);k=np.isfinite(z)&(np.abs(z-q['zr'])<.75)
    if k.sum()<2:return np.full(len(o.S),q['zr'])
    z=np.interp(o.S,o.S[k],z[k]);z=np.r_[[z[0]]*3,z,[z[-1]]*3];return np.convolve(z,np.ones(7)/7,'valid')
def creuse(T,sect):
    """retire du terrain ce qui bouche les rues sous les voies"""
    from verger import triangles
    if T.get('passages') is not None:return T
    v0=T['v'].astype(float).copy();T['passages']={}
    for q in P:
        if q['s']!=sect:continue
        o=Rue(q);N=niveaux(q,v0,o);T['passages'][q['n']]=N;v=T['v'].astype(float);f=np.asarray(T['f']);Z=o.poly.buffer(.02,join_style='mitre');shapely.prepare(Z)
        lim=[*range(0,len(o.S)-1,2),len(o.S)-1];TRN=[Polygon(np.r_[o.g[a:b+1]+o.nw[a:b+1]*.02,(o.d[a:b+1]-o.nw[a:b+1]*.02)[::-1]]).buffer(0) for a,b in zip(lim[:-1],lim[1:])];TRN+=[h_ for h_ in [Z.difference(unary_union(TRN))] if h_.area>1e-6]
        t3=shapely.polygons(v[f][:,:,:2]);tou=shapely.intersects(Z,t3);nv,nf,n=[v],[f[~tou]],len(v)
        def bas(p,ori):s=shapely.line_locate_point(o.A,shapely.points(p));z=np.interp(s/o.A.length,o.S,N)-(0. if 'Ruf' in q['n'] else .2);k=np.clip(np.minimum(s,o.A.length-s)/2.6,0,1);return np.where(ori>z,z*k+ori*(1-k),ori*(1-k)+z*k)
        for t in np.where(tou)[0]:
            c=v[f[t]];co=np.linalg.lstsq(np.c_[c[:,:2],np.ones(3)],c[:,2],rcond=None)[0];pl=lambda p:np.clip(np.c_[p,np.ones(len(p))]@co,c[:,2].min(),c[:,2].max())
            for g,b in [(t3[t].difference(Z),0)]+[(h_,1) for h_ in ([shapely.intersection(t3[t],y) for y in TRN if y.intersects(t3[t])] if t3[t].area>1.5 else [t3[t].intersection(Z)])]:
                for A in triangles(g):
                    a2=(A[1,0]-A[0,0])*(A[2,1]-A[0,1])-(A[1,1]-A[0,1])*(A[2,0]-A[0,0])
                    if abs(a2)<2e-5:continue
                    A=A if a2>0 else A[::-1];nv.append(np.c_[A,bas(A,pl(A)) if b else pl(A)]);nf.append(np.arange(n,n+3)[None]);n+=3
        V,F=np.concatenate(nv),np.concatenate(nf);us=np.unique(F);mp=np.full(len(V),-1);mp[us]=np.arange(len(us));T['v'],T['f']=V[us].astype(T['v'].dtype),mp[F].astype(f.dtype);print('%-28s %d facettes recoupées, chaussée %.2f à %.2f'%(q['n'],tou.sum(),N.min(),N.max()))
    return T
def face(s,mat,a,b,z0,z1,trous,vers,coul,u0=0.):
    """mur vertical a->b, bas z0 et haut z1 (fonctions de l'abscisse), percé ; tourné vers le point vers"""
    from verger import triangles
    a,b=np.array(a,float),np.array(b,float);L=np.hypot(*(b-a))
    if L<.05:return
    d=(b-a)/L;X=np.linspace(0,L,max(2,int(L/1.5)+1));Q=Polygon(np.r_[np.c_[X,[z0(x) for x in X]],np.c_[X,[z1(x) for x in X]][::-1]]).buffer(0)
    for t in trous:Q=Q.difference(t)
    n=np.array([d[1],-d[0]]);sg=n@(np.array(vers)-(a+b)/2)>0
    for A in triangles(Q):
        V=np.c_[a+A[:,:1]*d,A[:,1]];w=np.cross(V[1]-V[0],V[2]-V[0])[:2]@n>0;V=V if w==sg else V[::-1];A=A if w==sg else A[::-1];s.add(mat,V,[[0,1,2]],np.c_[A[:,0]+u0,A[:,1]]/2.2,np.repeat([coul],3,0))
def garde(J,p,q,z0,z1,leger):
    """garde-corps métallique"""
    p,q=np.array(p,float),np.array(q,float);L=np.hypot(*(q-p));c=(.10,.105,.10);n=max(1,int(L/(3. if leger else 1.6)));f=lambda t:[*(p+(q-p)*t)];z=lambda t:z0+(z1-z0)*t
    for h,e in((1.05,.05),(.55,.03)):J.poutre([*f(0),z(0)+h],[*f(1),z(1)+h],e,e,c)
    for t in np.linspace(0,1,n+1):J.poutre([*f(t),z(t)-.05],[*f(t),z(t)+1.05],.045,.045,c)
def place(s,sect,sol,leger=False):
    import verger as VG
    T=pickle.load(open('data/terrain.pkl','rb'))
    if T.get('passages') is None:return
    v=T['v'].astype(float);mnt=np.load('data/mnt.npy') if os.path.exists('data/mnt.npy') else None
    def alt(x,y):
        """plate-forme : raster LiDAR à 1 m, valable aussi hors du secteur"""
        i,j=int(np.clip(y+462,0,mnt.shape[0]-1)),int(np.clip(x+472,0,mnt.shape[1]-1));return float(mnt[i,j])
    for q in P:
        if q['s']!=sect:continue
        o=Rue(q);N=T['passages'][q['n']];J=VG.Lot();zmin=q.get('zmin',22.3);pie=q['mur']=='pierre';MA,CO=('rempart2' if False else 'taille',PIERRE) if pie else ('enduit',BETON);k=len(o.S);zs=lambda t:np.interp(t,o.S,N)
        # niveau de la plate-forme de part et d'autre, lissé
        def rive(b,sg):
            z=np.array([np.median([alt(*(b[i]+sg*o.nw[i]*e)) for e in(1.5,2.5,3.5)]) for i in range(k)]);return z
        zg,zd=rive(o.g,1),rive(o.d,-1);K=np.array(o.K).mean(1)/o.A.length;cou=np.zeros(k,int)
        for a in range(0,len(K),2):cou[(o.S>=K[a]-1e-6)&(o.S<=K[a+1]+1e-6)]=a//2+1
        TZ={} # niveau de chaque tablier : médiane mobile des deux rives, là où la plate-forme existe
        from scipy.ndimage import median_filter,gaussian_filter1d as gf
        for a in range(0,len(K),2):
            m=cou==a//2+1;zz=[]
            for z in(zg,zd):
                y=np.where(z[m]<zmin,np.nan,z[m]);ok=np.isfinite(y)
                y=np.interp(np.arange(len(y)),np.where(ok)[0],y[ok]) if ok.any() else None;zz.append(y)
            zz=[y if y is not None else zz[1-i] for i,y in enumerate(zz)];assert zz[0] is not None,q['n'];zz=[gf(median_filter(y,5,mode='nearest'),1.2,mode='nearest') for y in zz];TZ[a//2]=[(lambda y,x:(lambda t:float(np.interp(t,x,y))))(y,o.S[m]) for y in zz]
        # sol de la rue : chaussée et trottoirs (le tramway garde le sien)
        zone=None
        if sect=='gare':
            import esplanade as ESP
            if ESP.S0 is not None:zone=ESP.S0.zone
        om=np.where(cou>0,.62,.95);tg,td=q['trot'];Wc=[(('d',0),('d',td),0,1),(('d',td),('g',tg),0,0),(('g',tg),('g',0),0,1)]
        for i in range(k-1):
            for a,b,_,tr in Wc:
                if tr and max(a[1],b[1])<.01:continue
                xa=lambda j,u:o.d[j]+o.nw[j]*u[1] if u[0]=='d' else o.g[j]-o.nw[j]*u[1]
                h=.15 if tr else .02;Q=np.array([[*xa(i,a),N[i]+h],[*xa(i+1,a),N[i+1]+h],[*xa(i+1,b),N[i+1]+h],[*xa(i,b),N[i]+h]]);pl=Polygon(Q[:,:2]).buffer(0)
                if zone is not None and pl.intersection(zone).area>.02*pl.area:continue
                if np.cross(Q[1]-Q[0],Q[2]-Q[0])[2]<0:Q=Q[::-1]
                c=np.array((.60,.57,.51) if tr else (.235,.232,.228))*(om[i]+om[i+1])/2;s.add('trottoir',Q,[[0,1,2],[0,2,3]],None,np.repeat([c],4,0))
                if tr:
                    e=b if b[0]=='d' else a;B=np.array([[*xa(i,e),N[i]],[*xa(i+1,e),N[i+1]],[*xa(i+1,e),N[i+1]+h],[*xa(i,e),N[i]+h]]);nn=np.cross(B[1]-B[0],B[2]-B[0])[:2];B=B if nn@(o.m[i]-B[0,:2])>0 else B[::-1];s.add('trottoir',B,[[0,1,2],[0,2,3]],None,np.repeat([np.array((.62,.60,.56))*om[i]],4,0))
        # culées et murs de tranchée
        for b,sg,z,iz in((o.g,1,zg,0),(o.d,-1,zd,1)):
            H=np.array([9. if cou[j] else max(z[j],alt(*(b[j]+sg*o.nw[j]*.8)))-N[j] for j in range(k)]);garde_=np.maximum(H[:-1],H[1:])>=.3
            for i in range(k-1): # une suite de tronçons bas qui ne mène à aucun mur est retirée
                if garde_[i] and (i==0 or not garde_[i-1]):
                    j=i
                    while j<k-1 and garde_[j]:j+=1
                    if H[i:j+1].max()<1.2:garde_[i:j]=False
            for i in range(k-1):
                h=[]
                for j in(i,i+1):h.append(TZ[cou[j]-1][iz](o.S[j]) if cou[j] else max(z[j],alt(*(b[j]+sg*o.nw[j]*.8))))
                if not garde_[i]:continue
                u=o.S[i]*o.L;om_=.60 if cou[i] and cou[i+1] else .98;face(s,MA,b[i],b[i+1],lambda x:N[i]-.4,(lambda h:lambda x:h[0]+(h[1]-h[0])*x/max(1e-6,np.hypot(*(b[i+1]-b[i]))))(h),[],o.m[i],tuple(np.array(CO)*om_),u)
                if not(cou[i] and cou[i+1]):J.poutre([*(b[i]+sg*o.nw[i]*.12),h[0]+.05],[*(b[i+1]+sg*o.nw[i+1]*.12),h[1]+.05],.42,.14,(.42,.39,.33))
        # tabliers
        for a in range(0,len(o.T),2):
            t0,t1=o.T[a],o.T[a+1];ar=a//2 in q.get('arche',());al=q['aile'];eg0,ed0=(al[0],al[1]) if a==0 else (.7,.7);eg1,ed1=(al[2],al[3]) if a==len(o.T)-2 else (.7,.7);FZ=TZ[a//2]
            def bord(t,eg,ed):
                u=(t[0]-t[1])/np.hypot(*(t[0]-t[1]));return t[1]-u*ed,t[1],t[0],t[0]+u*eg
            B0,B1=bord(t0,eg0,ed0),bord(t1,eg1,ed1);S0_,S1_=o.s_(np.mean(t0,0))[0],o.s_(np.mean(t1,0))[0];zt=lambda S,x:FZ[1](S)*(1-x)+FZ[0](S)*x # x : 0 rive droite, 1 rive gauche
            n=max(2,int((S1_-S0_)*o.L/2.5)+1);m=8;R=np.zeros((n+1,m+1,3));X=np.r_[-.0,np.linspace(0,1,m-1),1.]
            for i in range(n+1):
                f=i/n;S=S0_+(S1_-S0_)*f;c=o.at(S)[0];ga=np.array(o.G.interpolate(S,normalized=True).coords[0]);da=np.array(o.D.interpolate(S,normalized=True).coords[0])
                if i==0:da,ga=B0[1],B0[2]
                if i==n:da,ga=B1[1],B1[2]
                u=(ga-da)/np.hypot(*(ga-da));pr=q.get('prof',(3.5,3.5));lt=(S1_-S0_)*o.L;fo=float(np.clip(1-(f*lt-pr[0])/2.5,0,1)) if a==0 else 0.;fi_=float(np.clip(1-((1-f)*lt-pr[1])/2.5,0,1)) if a==len(o.T)-2 else 0.;fo=max(fo,i==0);fi_=max(fi_,i==n);wg=max(.5,eg0*fo,eg1*fi_);wd=max(.5,ed0*fo,ed1*fi_)
                for j in range(m+1):
                    x=np.clip((j-1)/(m-2),0,1);p=da+(ga-da)*x-(u*wd if j==0 else 0)+(u*wg if j==m else 0);R[i,j]=[*p,zt(S,x)+.03-(.05 if j in(0,m) else 0)]
            g=np.arange((n+1)*(m+1)).reshape(n+1,m+1);A,B,C,D=g[:-1,:-1].ravel(),g[1:,:-1].ravel(),g[1:,1:].ravel(),g[:-1,1:].ravel();F=np.r_[np.c_[A,B,C],np.c_[A,C,D]];V=R.reshape(-1,3);nz=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]])[:,2];F[nz<0]=F[nz<0][:,::-1];s.add('sol',V,F)
            zsou=lambda S:zs(S)+q['h']
            # rives : bandeau au-dessus de la rue, mur de tête de chaque côté
            for bo,S,de,exg,exd in((B0,S0_,-1,eg0,ed0),(B1,S1_,1,eg1,ed1)):
                p,r=bo[0],bo[3];L=np.hypot(*(r-p));w=np.hypot(*(bo[2]-bo[1]));x0=np.hypot(*(bo[1]-p));ax=(o.at(min(1,S+.02))[0]-o.at(max(0,S-.02))[0])*de;vers=(p+r)/2+ax*9;top=lambda x:zt(S,np.clip((x-x0)/w,0,1))+.05;zr=zs(S)
                if ar:
                    cx=x0+w/2;ra=w/2-.25;zc=zr+3.3;th=np.linspace(0,np.pi,15);T_=Polygon(np.r_[[[cx+ra,zr-1]],np.c_[cx+ra*np.cos(th),zc+ra*np.sin(th)],[[cx-ra,zr-1]]])
                else:T_=box(x0,zr-1,x0+w,zsou(S))
                def pied(x):c=p+(r-p)*x/L+ax/np.hypot(*ax)*.5;return min(top(x)-.05,min(zr-.4 if x0-.01<=x<=x0+w+.01 else 99,alt(*c)-.5))
                if exg+exd>2:
                    D_=np.linspace(0,L,max(2,int(L/1.)+1));face(s,MA,p,r,pied,top,[T_],vers,tuple(np.array(CO)*.98))
                else:face(s,MA,p,r,(lambda x:zr-.4) if ar else (lambda x:zsou(S)-.02),top,[T_] if ar else [],vers,tuple(np.array(CO)*(.98 if ar else .80)))
                n_=ax/np.hypot(*ax);J.poutre([*(p+n_*.12),top(0)+.02],[*(r+n_*.12),top(L)+.02],.5,.22,(.45,.42,.36) if pie else (.44,.43,.40));garde(J,p,r,top(0)+.1,top(L)+.1,leger)
            # dessous
            SS=np.linspace(S0_,S1_,max(2,int((S1_-S0_)*o.L/(3. if leger else 1.15))+1));rivs=lambda S:(np.array(o.D.interpolate(S,normalized=True).coords[0]),np.array(o.G.interpolate(S,normalized=True).coords[0]))
            def tr(f):
                """travers biais : interpole entre les deux arêtes"""
                a_,b_=t0[1]*(1-f)+t1[1]*f,t0[0]*(1-f)+t1[0]*f;S=S0_+(S1_-S0_)*f;d_,g_=rivs(S);u=(b_-a_);k0=lambda l,c:np.array(l.interpolate(l.project(Point(c))).coords[0]);return k0(o.D,a_),k0(o.G,b_),S
            Fs=np.linspace(0,1,len(SS));TR=[tr(f) for f in Fs]
            if ar:
                th=np.linspace(0,np.pi,15)
                for (d0,g0,Sa),(d1,g1,Sb) in zip(TR[:-1],TR[1:]):
                    def sec(d_,g_,S):c=(d_+g_)/2;w=np.hypot(*(g_-d_));u=(g_-d_)/w;ra=w/2-.25;zr=zs(S);return [np.r_[c+u*ra*x,z] for x,z in [(1,zr-.3)]+[(np.cos(t),zr+3.3+ra*np.sin(t)) for t in th]+[(-1,zr-.3)]]
                    A0,A1=sec(d0,g0,Sa),sec(d1,g1,Sb);ce=np.array([*((d0+g0)/2),zs(Sa)+2.6])
                    for i in range(len(A0)-1):Q=np.array([A0[i],A0[i+1],A1[i+1],A1[i]]);nn=np.cross(Q[1]-Q[0],Q[2]-Q[0]);Q=Q if nn@(ce-Q.mean(0))>0 else Q[::-1];s.quad(MA,Q,None,np.repeat([tuple(np.array(CO)*.62)],4,0))
            else:
                for (d0,g0,Sa),(d1,g1,Sb) in zip(TR[:-1],TR[1:]):
                    Q=np.array([[*d0,zsou(Sa)+.38],[*g0,zsou(Sa)+.38],[*g1,zsou(Sb)+.38],[*d1,zsou(Sb)+.38]]);Q=Q if np.cross(Q[1]-Q[0],Q[2]-Q[0])[2]<0 else Q[::-1];s.quad('enduit',Q,None,np.repeat([(.27,.262,.245)],4,0))
                for i,(d_,g_,S) in enumerate(TR):J.poutre([*d_,zsou(S)+.2],[*g_,zsou(S)+.2],.34,.42,(.115,.110,.10) if i%2 else (.13,.125,.115))
        # luminaires sous les tabliers (disposition supposée)
        if q['n'] in FEUX_:
            for x,y,z in feux(q,o,N):
                S=o.s_((x,y))[0];u=o.nw[int(np.clip(round(S*(k-1)),0,k-1))];a_=np.array([-u[1],u[0]]);J.poutre([*(np.array([x,y])-a_*.45),z],[*(np.array([x,y])+a_*.45),z],.2,.12,(.80,.76,.66))
        # colonnes entre les deux chaussées, chevêtre continu
        if q.get('col'):
            r_,pa,_=q['col'];f=.5;L_=o.A.length;x=6.;pr=None
            while x<L_-5:
                S=x/L_;c=np.array(o.at(S)[0])
                dans=any(min(o.K[a])-.2<=x<=max(o.K[a+1])+.2 for a in range(0,len(o.K),2))
                if dans:
                    z=zs(S);zt_=z+q['h'];J.rev(c,[(r_+.12,z-.1),(r_+.12,z+.22),(r_,z+.24),(r_,zt_-1.05),(r_+.32,zt_-.98),(r_+.32,zt_-.42),(1e-3,zt_-.42)],8 if leger else 18,(.40,.38,.33))
                    if pr is not None:J.poutre([*pr[0],pr[1]-.22],[*c,zt_-.22],.8,.46,(.26,.25,.22))
                    pr=(c,zt_)
                else:pr=None
                x+=pa
        J.pose(s,'mobilier')
        if q.get('ext'):dehors(s,q,o,N,alt,zone)
        print('passage %-28s largeur %.1f m, plate-forme %.1f / %.1f m, chaussée %.2f'%(q['n'],o.w.mean(),max(zg.max(),zd.max()),np.median(np.r_[zg,zd]),N.mean()))
FEUX_={q['n'] for q in P}
def feux(q,o,N):
    """deux files (une si la rue fait moins de 7 m), un luminaire tous les 9 m environ sous chaque tablier ; repère du secteur"""
    r=[];K=np.array(o.K).mean(1);cote=(.5,) if o.w.mean()<7 else (.16,.84)
    for a in range(0,len(K),2):
        n=max(1,int(round((K[a+1]-K[a])/9)))
        for i in range(n):
            S=(K[a]+(K[a+1]-K[a])*(i+.5)/n)/o.A.length;g,d=[np.array(l.interpolate(S,normalized=True).coords[0]) for l in(o.G,o.D)];h=q['h']-.12
            for f in cote:
                e=abs(f-.5)*2*(o.w.mean()/2-.25);hh=3.3+np.sqrt(max(0,(o.w.mean()/2-.25)**2-e**2))-.12 if a//2 in q.get('arche',()) else h
                r.append((*(d+(g-d)*f),float(np.interp(S,o.S,N))+hh))
    return r
def sans_arbres(A,sect):
    """écarte les arbres dont le pied tombe dans une rue creusée ou sur un tablier"""
    Z=unary_union([Rue(q).poly.buffer(1.6) for q in P if q['s']==sect]);k=~shapely.contains(Z,shapely.points(A[:,:2]));print('arbres retirés des passages',(~k).sum());return A[k]
def bandes():
    """sol prolongé au débouché des passages, hors des secteurs (repère centre) : le relief lointain y est évidé"""
    R=[]
    for q in P:
        if not q.get('ext'):continue
        o=Rue(q);ox,oy=OFF[q['s']];d=o.m[-1]-o.m[-3];d/=np.hypot(*d);l=LineString([o.m[-1]-d*26,o.m[-1]+d*(q['ext']-6.)]).buffer(o.w[-1]/2+7.,cap_style='flat');b=box(-392,-1e3,392,-391.9) if q['s']=='gare' else box(391.9,-1e3,1e3,1e3);z=l.intersection(b).buffer(0)
        R.append((q,shapely.affinity.translate(z,ox,oy)))
    return R
def dehors(s,q,o,N,alt,zone):
    """terrain LiDAR à 1 m au-delà du secteur, couleur de l'orthophoto, rue prolongée"""
    from verger import triangles
    from PIL import Image;Image.MAX_IMAGE_PIXELS=None
    ox,oy=OFF[q['s']];Z=[z for r,z in bandes() if r is q][0];Z=shapely.affinity.translate(Z,-ox,-oy);O=np.asarray(Image.open('data/ortho.png').convert('RGB'));x0,y0,x1,y1=np.floor(Z.bounds);d=o.m[-1]-o.m[-3];d/=np.hypot(*d);ax=LineString(np.r_[o.m,[o.m[-1]+d*q['ext']]]);la=o.w[-1]/2;co=o.poly
    def hz(p):return np.array([alt(*c) for c in p])
    def cz(p):
        i=np.clip(((522-p[:,1])*5).astype(int),2,O.shape[0]-3);j=np.clip(((p[:,0]+472)*5).astype(int),2,O.shape[1]-3);return np.array([O[a-2:a+3,b-2:b+3].reshape(-1,3).mean(0) for a,b in zip(i,j)])/255
    # niveau de la rue après le portail : du niveau sous le pont au relief LiDAR, en 14 m
    n=np.array([-d[1],d[0]]);TT=np.arange(0,q['ext']+1,1.);w=la-1.2;br=np.array([np.median([alt(*(o.m[-1]+d*t+n*e)) for e in(-w*.6,0,w*.6)]) for t in TT]);lo=br[TT>=10].mean() if (TT>=10).sum()>3 else br[-1];br=np.where(TT<10,lo,br);br=np.convolve(np.r_[[br[0]]*3,br,[br[-1]]*3],np.ones(7)/7,'valid');kr=np.clip(TT/14,0,1);RZ=N[-1]*(1-kr)+br*kr
    def rue(p,z):
        """aplanit la bande de la rue, raccord sur 2 m de part et d'autre"""
        r=p-o.m[-1];t=r@d;e=np.abs(r@n);zr=np.interp(t,TT,RZ);k=np.where(t>=-.01,1-np.clip((e-la+.6)/2.,0,1),0.);return np.where(z>zr,z*(1-k)+zr*k,z)
    for x in np.arange(x0,x1+1,1.):
        for y in np.arange(y0,y1+1,1.):
            g=box(x,y,x+1,y+1).intersection(Z)
            if g.is_empty or g.area<1e-3:continue
            for h,bas in((g.difference(co),0),(g.intersection(co),1)):
                for A in triangles(h):
                    a2=(A[1,0]-A[0,0])*(A[2,1]-A[0,1])-(A[1,1]-A[0,1])*(A[2,0]-A[0,0])
                    if abs(a2)<1e-4:continue
                    A=A if a2>0 else A[::-1];z=np.interp(o.s_(A),o.S,N)-.02 if bas else rue(A,hz(A));G_=np.c_[A,z];nz=np.cross(G_[1]-G_[0],G_[2]-G_[0]);nz=nz[2]/np.linalg.norm(nz);ra=np.clip((.86-nz)/.2,0,1);cc=cz(A)**1.15;cc=cc*(1-.8*ra)+np.array([.21,.20,.115])*(.8+.5*cc.mean(1,keepdims=True))*.8*ra;s.add('trottoir',G_,[[0,1,2]],None,np.clip(cc,.05,.43))
    # chaussée au-delà du portail
    M=np.array([o.m[-1]+d*t for t in np.arange(0,q['ext']-6.2,1.5)]);zz=np.interp(np.arange(len(M))*1.5,TT,RZ)
    for i in range(len(M)-1):
        Q=np.array([[*(M[i]-n*w),zz[i]+.03],[*(M[i+1]-n*w),zz[i+1]+.03],[*(M[i+1]+n*w),zz[i+1]+.03],[*(M[i]+n*w),zz[i]+.03]]);Q=Q if np.cross(Q[1]-Q[0],Q[2]-Q[0])[2]>0 else Q[::-1];s.add('trottoir',Q,[[0,1,2],[0,2,3]],None,np.repeat([(.225,.222,.218)],4,0))
