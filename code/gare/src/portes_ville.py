"""Portes et poternes des remparts, percées de part en part et franchissables à pied.
Emplacements : OpenStreetMap et LiDAR HD ; largeurs, hauteurs et dessin : estimés d'après photos Panoramax (référence visuelle).
Le percement découpe réellement les maillages : ce qui se trouve dans le gabarit du passage est retiré, puis on pose piédroits et voûte."""
import pickle,numpy as np
from prim import *
from ordre import *
from eglises import Mur,contour
HORS=('sol','eau')
def percer(s,p,q,sec,sauf=HORS):
    """retire des maillages le volume convexe de section sec [(x en travers, z)...] entre p et q ; x > 0 à gauche de p->q"""
    p,q=np.array(p,float),np.array(q,float);D=np.hypot(*(q-p));u=(q-p)/D;l=np.array([-u[1],u[0]]);S=np.asarray(sec,float);a2=np.cross(S,np.roll(S,-1,0)).sum();S=S if a2>0 else S[::-1]
    P=[(np.array([*u,0.]),-(u@p)),(np.array([*-u,0.]),u@q)]
    for a,b in zip(S,np.roll(S,-1,0)):
        d=b-a;L=np.hypot(*d)
        if L<1e-6:continue
        n=np.array([-d[1],d[0]])/L;P.append((np.array([*(l*n[0]),n[1]]),-(n[0]*(l@p)+n@a))) # intérieur : n.x+d >= 0
    x,z=S[:,0],S[:,1];C=np.array([k+l*v for k in(p,q) for v in(x.min(),x.max())]);lo=np.r_[C.min(0),z.min()];hi=np.r_[C.max(0),z.max()];tot=0
    for m in list(s.m):
        if m in sauf:continue
        for i,(V,F,U,Co) in enumerate(s.m[m]):
            if not len(F):continue
            if len(V)>200:
                k=((V>=lo-40)&(V<=hi+40)).all(1)
                if not k.any():continue
            T=V[F];t=np.where(((T.min(1)<hi-1e-4)&(T.max(1)>lo+1e-4)).all(1))[0]
            if not len(t):continue
            X=np.c_[V,U] if Co is None else np.c_[V,U,Co];neuf=[];ote=[]
            for f in t:
                g=[X[j] for j in F[f]];dehors=[]
                for n,d in P:
                    h=[v[:3]@n+d for v in g]
                    if min(h)>=-1e-5:continue
                    I,O=[],[]
                    for j in range(len(g)):
                        a,b,ha,hb=g[j],g[(j+1)%len(g)],h[j],h[(j+1)%len(g)];(I if ha>=0 else O).append(a)
                        if (ha>=0)!=(hb>=0):c=a+(b-a)*(ha/(ha-hb));I.append(c);O.append(c)
                    if len(O)>2:dehors.append(O)
                    g=I
                    if len(g)<3:g=[];break
                if not g:continue
                ote.append(f)
                for O in dehors:
                    for j in range(1,len(O)-1):
                        k=np.array([O[0],O[j],O[j+1]])
                        if np.linalg.norm(np.cross(k[1,:3]-k[0,:3],k[2,:3]-k[0,:3]))>1e-5:neuf.append(k)
            if ote:
                tot+=len(ote);F2=np.delete(F,ote,0)
                if neuf:N=np.concatenate(neuf);F2=np.r_[F2,np.arange(len(N)).reshape(-1,3)+len(V)];X=np.r_[X,N]
                s.m[m][i]=(X[:,:3],F2,X[:,3:5],None if Co is None else X[:,5:])
    return tot
def quadv(s,mat,Q,vers):
    """quadrilatère tourné vers le point donné"""
    Q=np.asarray(Q,float);n=np.cross(Q[1]-Q[0],Q[2]-Q[0]);s.quad(mat,Q if n@(np.asarray(vers,float)-Q.mean(0))>0 else Q[::-1])
def faces(s,c,v,z,mats=('rempart',),R=9.):
    """parements rencontrés le long de v en passant par c : distances et normale du premier"""
    c,v=np.array(c,float),np.array(v,float);v/=np.hypot(*v);O=np.array([*(c-v*R),z]);d=np.array([*v,0.]);H=[]
    for m in mats:
        for V,F,_,_ in s.m.get(m,[]):
            T=V[F];k=(np.abs(T[:,:,:2].mean(1)-c)<60).all(1);T=T[k]
            if not len(T):continue
            e1,e2=T[:,1]-T[:,0],T[:,2]-T[:,0];h=np.cross(np.broadcast_to(d,e2.shape),e2);a=(e1*h).sum(1);ok=np.abs(a)>1e-9;f=1/np.where(ok,a,1);w=O-T[:,0];x=f*(w*h).sum(1);qq=np.cross(w,e1);y=f*(qq@d);t=f*(e2*qq).sum(1)
            for j in np.where(ok&(x>=0)&(y>=0)&(x+y<=1)&(t>0)&(t<2*R))[0]:n=np.cross(e1[j],e2[j])[:2];H.append((t[j]-R,n/max(np.hypot(*n),1e-9)))
    H.sort(key=lambda h:h[0]);return H
class Passage:
    """passage droit : c sur l'axe, v vers l'intérieur ; redressé perpendiculairement au parement rencontré"""
    def __init__(o,s,c,v,z,droit=True,R=9.,mats=('rempart',)):
        o.s=s;c,v=np.array(c,float),np.array(v,float);v/=np.hypot(*v);H=faces(s,c,v,z+1.6,mats,R)
        if not H:raise ValueError('aucun mur en %s'%c)
        n=H[0][1];n=-n if n@v<0 else n
        if droit and n@v>.8:v=n;H=faces(s,c,v,z+1.6,mats,R)
        o.c,o.v,o.z=c,v,z;o.t0,o.t1=H[0][0],H[-1][0];o.n=len(H)
    def P(o,t):return o.c+o.v*t
    def section(o,w,zs,p,bas=-.6):
        q=contour(0,w,0,zs,p,14) if p is not None else np.array([(-w,0),(-w,zs),(w,zs),(w,0)],float);q[:,1]+=o.z;q[[0,-1],1]+=bas;return q
    def ouvre(o,w,zs,p=0.,mat='rempart',t0=None,t1=None,sauf=HORS):
        """p : None = linteau droit, 0 = plein cintre, > 0 = brisé"""
        a=o.t0 if t0 is None else t0;b=o.t1 if t1 is None else t1;S=o.section(w,zs,p);n=percer(o.s,o.P(a-.9),o.P(b+.9),S,sauf);l=np.array([-o.v[1],o.v[0]]);m=np.array([*o.P((a+b)/2),o.z+1.4])
        for (x0,z0),(x1,z1) in zip(S[:-1],S[1:]):
            q=lambda x,z,t:[*(o.P(t)+l*x),z];quadv(o.s,mat,[q(x0,z0,a),q(x1,z1,a),q(x1,z1,b),q(x0,z0,b)],m)
        o.a,o.b=a,b;return n
    def face(o,dehors=True,W=6.,t=None):
        """repère de façade centré : x = W sur l'axe"""
        d=np.array([o.v[1],-o.v[0]])*(1 if dehors else -1);m=o.P((o.t0 if dehors else o.t1) if t is None else t);return Mur(o.s,m-d*W,m+d*W,o.z)
    def dalles(o,w,sol,t0,t1,teinte=(.62,.58,.52),pas=1.1,h=.02):
        l=np.array([-o.v[1],o.v[0]]);T=np.linspace(t0,t1,max(2,int((t1-t0)/pas)+1));Z=[max(sol(*(o.P(t)+l*k)) for k in(-w,0,w))+h for t in T]
        for a,b,za,zb in zip(T[:-1],T[1:],Z[:-1],Z[1:]):o.s.quad('taille',[[*(o.P(a)-l*w),za],[*(o.P(b)-l*w),zb],[*(o.P(b)+l*w),zb],[*(o.P(a)+l*w),za]],None,np.repeat([teinte],4,0)) if np.cross(o.v,l)>0 else 0
def encadre(F,x,w,zs,p,l=.42,e=.05,clefs=True,mat=None):
    """claveaux et piédroits appareillés"""
    F.ruban(contour(x,w+l/2,-.3,zs,p,14),-.03,e,l,mat);F.ruban(contour(x,w+l+.06,zs-.1,zs,p,14),-.03,e+.1,.12,mat)
def plaque(F,GT,t,x,z,h=.13,c=(.80,.80,.76)):
    w=len(t)*h*.42+.12;F.peint(x-w,x+w,z-.1,z+h+.1,.045,.0,c)
    if GT:F.texte(t,x,z,h,GT,(.03,.04,.10),.05)
def nu(s,q,v,z,cote=1.6):
    """point du parement au droit du passage et normale rentrante"""
    v=np.array(v,float);v/=np.hypot(*v);g=np.array([v[1],-v[0]])
    for e in(cote,-cote):
        H=faces(s,q+g*e,v,z+1.5,R=3.)
        if H:
            n=H[0][1];n=n if n@v>0 else -n
            if n@v>.7:return q+g*e+v*H[0][0]-g*e+v*(((g*e)@n)/(v@n)),n # le long de l'axe, jusqu'au plan du mur
    return np.array(q,float),v
def coude(s,pts,w,zf,h,mat='rempart',sauf=HORS,bouts=(None,None)):
    """couloir coudé à plafond plat : percé tronçon par tronçon, puis doublé ; zf(d) = sol à la distance d"""
    X=np.array(pts,float);n=len(X)-1;D=np.r_[0,np.cumsum(np.hypot(*np.diff(X,axis=0).T))];z0=min(zf(d) for d in np.linspace(0,D[-1],30));z1=max(zf(d) for d in np.linspace(0,D[-1],30))+h
    for i in range(n):u=(X[i+1]-X[i])/np.hypot(*(X[i+1]-X[i]));percer(s,X[i]-u*(.5 if i==0 else w),X[i+1]+u*(.5 if i==n-1 else w),[(-w,z0-.6),(w,z0-.6),(w,z1),(-w,z1)],sauf)
    U=np.diff(X,axis=0);U/=np.hypot(*U.T)[:,None];N=np.c_[-U[:,1],U[:,0]]
    def dec(e):
        bout=lambda P,m,n:P+m*e if n is None else P+np.array([-n[1],n[0]])*(e/(np.array([-n[1],n[0]])@m))
        R=[bout(X[0],N[0],bouts[0])]
        for i in range(1,n):b=N[i-1]+N[i];b/=np.hypot(*b);R.append(X[i]+b*e/(b@N[i]))
        return np.array(R+[bout(X[-1],N[-1],bouts[1])])
    A,B=dec(w),dec(-w)
    for i in range(n):
        m=np.array([*(X[i]+X[i+1])/2,z0+1.2])
        for L in(A,B):quadv(s,mat,[[*L[i],z0-.6],[*L[i+1],z0-.6],[*L[i+1],z1],[*L[i],z1]],m)
        quadv(s,mat,[[*A[i],z1],[*A[i+1],z1],[*B[i+1],z1],[*B[i],z1]],m)
        d=np.linspace(D[i],D[i+1],max(2,int((D[i+1]-D[i])/.30)+1)) # sol en marches ou en dalles
        for a,b in zip(d[:-1],d[1:]):
            q=lambda L,x:L[i]+(L[i+1]-L[i])*(x-D[i])/(D[i+1]-D[i]);z=zf((a+b)/2);s.quad('taille',[[*q(B,a),z],[*q(B,b),z],[*q(A,b),z],[*q(A,a),z]],None,np.repeat([(.60,.56,.49)],4,0))
            zp=zf((a+b)/2-(b-a)) if a>1e-6 else z-.2
            if abs(zp-z)>.02:quadv(s,'taille',[[*q(A,a),min(z,zp)],[*q(B,a),min(z,zp)],[*q(B,a),max(z,zp)],[*q(A,a),max(z,zp)]],[*q((A+B)/2,a+(-1 if z>zp else 1)),z+.5])
def rapport(n,p,k):print('porte %-12s murs %d, épaisseur %.1f m, %d facettes découpées, sol %.2f'%(n,p.n,p.t1-p.t0,k,p.z))
# ---------------------------------------------------------------- secteur centre
def rhone(s,sol,GT):
    """porte classique en avant-corps, plus haute que la courtine"""
    c=np.array([-126.0,143.6]);v=np.array([.653,-.757]);z=max(sol(*(c-v*2.5)),sol(*(c+v*2.5)));p=Passage(s,c,v,z);l=np.array([-p.v[1],p.v[0]]);W=4.7;H=11.6;t0,t1=p.t0-1.0,p.t1+.35
    S=[(-W,z-1.5),(W,z-1.5),(W,z+H+3),(-W,z+H+3)];percer(s,p.P(t0-.6),p.P(t1+.2),S) # l'avant-corps remplace la courtine
    s.clair=True;s.teinte=(.86,.80,.68);w,zs=2.05,4.15
    for deh,t in((True,t0),(False,t1)):
        F=p.face(deh,W,t);x=W;F.O.append(np.array(arc(x,w,0,zs,0,20)));F.fin(-1.2,H if deh else 9.4,ep=.1,dos=False)
        F.ruban(contour(x,w+.22,zs,zs,0,20),-.02,.1,.44);F.ruban(contour(x,w+.5,zs,zs,0,20),-.02,.17,.12);F.bx(x-.26,x+.26,zs+w-.05,zs+w+.62,.24)
        for g in(-1,1):F.bx(x+g*(w+.36)-.4,x+g*(w+.36)+.4,zs-.3,zs-.02,.2);F.bx(x+g*(w+.3)-.32,x+g*(w+.3)+.32,-.5,zs-.3,.07);F.bx(x+g*(w+.36)-.4,x+g*(w+.36)+.4,-.5,.55,.16)
        if deh:
            for g in(-1,1): # pilastres jumelés à refends
                xx=x+g*3.75
                for k in range(15):F.bx(xx-.72,xx+.72,.62+k*.5,.62+k*.5+.46,.26)
                F.bx(xx-.85,xx+.85,-1.2,.62,.4);F.bx(xx-.82,xx+.82,8.12,8.36,.36)
            F.corniche(-.12,2*W+.12,8.36,((.2,.32),(.22,.38),(.55,.28),(.16,.42),(.2,.62),(.16,.76)));F.modillons(.1,2*W-.1,9.35,9.5,.56,.62,.2);F.bx(1.2,2*W-1.2,10.2,11.1,.1);F.corniche(-.05,2*W+.05,H-.3,((.14,.12),(.16,.26)))
        else:F.corniche(-.05,2*W+.05,9.1,((.14,.14),(.16,.28)))
    for g in(-1,1):
        q=lambda t,h:[*(p.P(t)+l*g*W),z+h];m=np.array([*(p.P(0)+l*g*(W+5)),z+4]);tm=t0+1.5;quadv(s,'pierre',[q(t0,-1.2),q(tm,-1.2),q(tm,H),q(t0,H)],m);quadv(s,'pierre',[q(tm,-1.2),q(t1,-1.2),q(t1,9.4),q(tm,9.4)],m)
    tm=t0+1.5;f=lambda ta,tb,h:s.quad('pierre',[[*(p.P(ta)-l*W),z+h],[*(p.P(tb)-l*W),z+h],[*(p.P(tb)+l*W),z+h],[*(p.P(ta)+l*W),z+h]]);f(t0,tm,H);f(tm,t1,9.4);F=p.face(False,W,tm);F.fin(9.4,H)
    k=0;S=p.section(w,zs,0.);m=np.array([*p.P((t0+t1)/2),z+1.4])
    for (x0,z0),(x1,z1) in zip(S[:-1],S[1:]):q=lambda x,h,t:[*(p.P(t)+l*x),h];quadv(s,'pierre',[q(x0,z0,t0),q(x1,z1,t0),q(x1,z1,t1),q(x0,z0,t1)],m)
    s.clair=False;s.teinte=None;rapport('du Rhône',p,k)
VOIE_E=np.array([(10.3,191.5,18.30),(14.1,194.7,18.40),(17.8,199.6,18.15),(20.8,203.9,18.0),(21.9,206.,17.95),(23.6,210.,17.95),(25.4,214.1,18.1)]) # voie sortante (axe OpenStreetMap, niveaux relevés sur la chaussée libre)
def sol_rocher(T):
    """creuse la voie est de la porte du Rocher : le LiDAR ne voit que le dessus du roc, le terrain bouchait le tunnel"""
    import shapely
    from shapely.geometry import LineString
    from verger import triangles
    if T.get('rocher') is not None:return T
    L=LineString(VOIE_E[:,:2]);S=np.r_[0,np.cumsum(np.hypot(*np.diff(VOIE_E[:,:2],axis=0).T))]
    cote=lambda a,b:shapely.union_all([L.buffer(a,cap_style='flat',single_sided=True),L.buffer(b,cap_style='flat',single_sided=True)])
    R=cote(1.,-2.35).buffer(0);bout=shapely.union_all([shapely.Point(VOIE_E[i,:2]).buffer(2.9) for i in(0,-1)]);B=R.intersection(bout);R=R.difference(bout) # raccord progressif aux deux bouts
    G=L.buffer(2.35,cap_style='flat',single_sided=True).difference(shapely.union_all([R,B]));Z=shapely.union_all([R,G,B]).buffer(.001)
    v=T['v'].astype(float);f=np.asarray(T['f']);shapely.prepare(Z);t3=shapely.polygons(v[f][:,:,:2]);tou=shapely.intersects(Z,t3);nv,nf,n=[v],[f[~tou]],len(v)
    niv=lambda p:np.interp(shapely.line_locate_point(L,shapely.points(p)),S,VOIE_E[:,2])
    for t in np.where(tou)[0]:
        q=v[f[t]];co=np.linalg.inv(np.c_[q[:,:2],np.ones(3)])@q[:,2];o=lambda p:np.c_[p,np.ones(len(p))]@co
        def fondu(p):k=((shapely.distance(L,shapely.points(p))-1.)/1.35).clip(0,1);return niv(p)*(1-k)+o(p)*k
        def debut(p):x=shapely.line_locate_point(L,shapely.points(p));k=(np.minimum(x,L.length-x)/2.4).clip(0,1);return niv(p)*k+o(p)*(1-k)
        for g,h in((t3[t].difference(Z),o),(t3[t].intersection(R),niv),(t3[t].intersection(G),fondu),(t3[t].intersection(B),debut)):
            for A in triangles(g):
                a2=(A[1,0]-A[0,0])*(A[2,1]-A[0,1])-(A[1,1]-A[0,1])*(A[2,0]-A[0,0])
                if abs(a2)<2e-5:continue
                A=A if a2>0 else A[::-1];nv.append(np.c_[A,h(A)]);nf.append(np.arange(n,n+3)[None]);n+=3
    from scipy.interpolate import LinearNDInterpolator
    k=(np.abs(v[:,:2]-VOIE_E[:,:2].mean(0))<30).all(1);av=LinearNDInterpolator(v[k,:2],v[k,2]);b=shapely.union_all([R,G,B]).buffer(.002).exterior;Q=np.array([b.interpolate(d).coords[0] for d in np.arange(0,b.length,.35)]+[b.coords[0]])
    la=shapely.line_locate_point(L,shapely.points(Q));g_=L.buffer(2.36,cap_style='flat',single_sided=True).buffer(.01);fo=np.where(shapely.intersects(g_,shapely.points(Q)),((shapely.distance(L,shapely.points(Q))-1.)/1.35).clip(0,1),0.);fo=np.maximum(fo,1-(np.minimum(la,L.length-la)/2.4).clip(0,1));zo=av(Q);zi=niv(Q)*(1-fo)+zo*fo;jupe=np.c_[Q,np.minimum(zi,zo)-.06,np.maximum(zi,zo)+.03]
    V=np.concatenate(nv);c=np.array([16.3,205.6]);a_=np.array([-.39,-.92]);l_=np.array([.92,-.39]);pil=shapely.Polygon([c+l_*x+a_*y for x,y in((-2.2,-4.2),(4.85,-4.2),(4.85,4.2),(-2.2,4.2))]);V[shapely.contains(pil,shapely.points(V[:,:2])),2]=np.minimum(V[shapely.contains(pil,shapely.points(V[:,:2])),2],18.02) # pied du pilier, entre les deux voies
    F=np.concatenate(nf);us=np.unique(F);mp=np.full(len(V),-1);mp[us]=np.arange(len(us));T['v']=V[us].astype(T['v'].dtype);T['f']=mp[F].astype(f.dtype);T['rocher']=jupe;print('voie de la porte du Rocher : %d facettes'%len(F));return T
def rocher_(s,sol,GT,leger):
    """courtine assise sur le roc, traversée par deux tunnels taillés, un par sens de circulation (axes : voies OpenStreetMap ; hauteur limitée à 3,7 m)"""
    import roche
    p=Passage(s,(16.3,205.6),(-.39,-.92),18.0);l=np.array([-p.v[1],p.v[0]]);q=lambda x,t:tuple(p.P(t)+l*x)
    # rocher au pied des deux parements : haut du côté de la falaise (est), il s'abaisse vers la tour ronde ; la rue est à droite de la marche
    so=lambda x,y:float(sol(x,y))
    for t_,sg,X,H,av,gr in((p.t0+.1,-1,(-8.6,-6.2,-2.6,1.1,4.9,8.2,11.),(2.6,5.6,7.0,7.6,8.6,9.6,9.8),.85,21),(p.t1-.1,1,(-8.6,-6.2,-2.6,1.1,4.9,8.2,11.),(2.4,5.2,6.6,7.0,7.8,8.4,8.2),.8,22)):
        Q=[q(x,t_) for x in X];d=np.subtract(Q[1],Q[0]);H=[max(1.4,18.+h-max(18.,so(*(np.array(k)+sg*p.v*1.1)))) for h,k in zip(H,Q)] # crête à niveau, même où le terrain monte
        if (np.array([d[1],-d[0]])@p.v)*sg<0:Q,H=Q[::-1],H[::-1]
        roche.rocher(s,Q,so,H,leger,gr,av=av,base=.68,teinte=(.77,.73,.66),bord=False)
    # flanc est de la voie sortante, taillé dans le roc de part et d'autre du tunnel
    from shapely.geometry import LineString
    L=LineString(VOIE_E[:,:2]);pt=lambda d:np.array(L.interpolate(min(max(d,0.),L.length)).coords[0])
    def e(d,w):
        """point à w mètres à droite de la voie, à l'abscisse d"""
        a=pt(d+.4)-pt(d-.4);a/=np.hypot(*a);return tuple(pt(d)+w*np.array([a[1],-a[0]]))
    m0=L.project(__import__('shapely').Point(p.P(p.t1+.9)+l*4.85));m1=L.project(__import__('shapely').Point(p.P(p.t0-.9)+l*4.85))
    for a,b,gr in((.3,m0,31),(m1,L.length-.1,32)):
        D=np.linspace(b,a,max(3,int((b-a)/1.6)));Q=[e(d,2.3) for d in D];H=[max(.25,so(*e(d,3.3))-so(*e(d,1.2))+.35) for d in D];roche.rocher(s,Q,lambda x,y:min(so(x,y),18.6),H,leger,gr,av=.35,base=.35,teinte=(.77,.73,.66),bord=False)
    J=pickle.load(open('data/terrain.pkl','rb')).get('rocher')
    for a,b in zip(J[:-1],J[1:]): # tranche du terrain au bord de la voie
        if max(a[3]-a[2],b[3]-b[2])<.15:continue
        g=.5;m=(a[:2]+b[:2])/2;y=L.interpolate(L.project(__import__('shapely').Point(m))).coords[0]
        Q=np.array([[*a[:2],a[2]],[*b[:2],b[2]],[*b[:2],b[3]],[*a[:2],a[3]]]);n_=np.cross(Q[1]-Q[0],Q[2]-Q[0]);Q=Q if n_[:2]@(np.array(y)-m)>0 else Q[::-1];s.quad('enduit',Q,None,np.repeat([(g,g*.95,g*.86)],4,0))
    k=0;r=np.random.default_rng(6)
    for x,w,h in((-2.65,2.0,4.2),(4.85,2.0,4.1)):
        c=p.P(0)+l*x;z=max(sol(*(c-p.v*3)),sol(*(c+p.v*3)));a,b=p.t0-2.3,p.t1+2.1;n=9;t=np.linspace(0,np.pi,n);S=np.r_[[[w*.98,z-.5]],np.c_[w*np.cos(t)*(1+.05*np.sin(5*t)),z+h*.55+h*.45*np.sin(t)*(1+.03*np.cos(7*t))],[[-w*.98,z-.5]]]
        from shapely.geometry import MultiPoint
        H=np.array(MultiPoint(S).convex_hull.exterior.coords)[:-1];k+=percer(s,c+p.v*(a-.3),c+p.v*(b+.3),H)
        # parois brutes : anneaux légèrement déformés
        T=np.linspace(p.t0-.62,p.t1+.6,9);A=[]
        for i,tt in enumerate(T):
            d=r.normal(0,.05,(len(S),2));d[[0,-1]]*=.4;A.append(np.array([[*(c+p.v*tt+l*(xx+dx)),zz+dz] for (xx,zz),(dx,dz) in zip(S,d)]))
        for A0,A1 in zip(A[:-1],A[1:]):
            for i in range(len(S)-1):
                Q=np.array([A0[i],A0[i+1],A1[i+1],A1[i]]);n_=np.cross(Q[1]-Q[0],Q[2]-Q[0]);m=np.array([*(c+p.v*np.mean(T)),z+1.3]);Q=Q if n_@(m-Q.mean(0))>0 else Q[::-1];g=.52*r.uniform(.9,1.08);s.quad('enduit',Q,None,np.repeat([(g,g*.965,g*.90)],4,0))
    rapport('du Rocher',p,k)
def poterne(s,sol,GT,nom,c,v,w,h,plaq=None,corb=False,R=9.):
    c,v=np.array(c,float),np.array(v,float);v/=np.hypot(*v);z=max(sol(*(c-v*2)),sol(*(c+v*2)));p=Passage(s,c,v,z+.03,R=R);k=p.ouvre(w,h,None);F=p.face(True,3.);p.dalles(w,sol,p.t0-.5,p.t1+.5)
    s.clair=True;s.teinte=(.84,.78,.66)
    for f in(F,p.face(False,3.)):
        for i in range(int(h/.42)+1): # piédroits en besace
            z0=.0+i*.42;z1=min(z0+.4,h+.02);l=.30 if i%2 else .52
            if z1>z0+.05:
                for g in(-1,1):a,b=sorted((3+g*w,3+g*(w+l)));f.bx(a,b,z0,z1,.045)
        f.bx(3-w-.42,3+w+.42,h,h+.46,.06)
        if corb:
            for g in(-1,1):a,b=sorted((3+g*(w-.2),3+g*(w+.1)));f.bx(a,b,h-.3,h,.05,-.5);a,b=sorted((3+g*(w-.1),3+g*(w+.1)));f.bx(a,b,h-.5,h-.3,.05,-.5)
    F.bx(3-w-.3,3+w+.3,-.4,.02,.35)
    s.clair=False;s.teinte=None
    if plaq:plaque(F,GT,plaq,3-w-1.25,h-.25)
    rapport(nom,p,k)
# ---------------------------------------------------------------- secteurs gare et est
def grande(s,sol,GT,nom,c,v,w,zs,pt,plaq=None,droit=True,t=None,teinte=(.80,.73,.61),R=9.,inter=True,mats=('rempart',)):
    c,v=np.array(c,float),np.array(v,float);v/=np.hypot(*v);z=max(sol(*(c-v*3)),sol(*(c+v*3)));p=Passage(s,c,v,z,droit,R,mats);k=p.ouvre(w,zs,pt);s.clair=True;s.teinte=teinte
    ap=float(contour(0,w,0,zs,pt,14)[:,1].max())
    for d in((True,False) if inter else (True,)):
        F=p.face(d,7.);encadre(F,7.,w,zs,pt)
        for g in(-1,1):F.bx(7+g*(w+.22)-.28,7+g*(w+.22)+.28,-.4,.5,.12);F.bx(7+g*(w+.2)-.3,7+g*(w+.2)+.3,zs-.24,zs-.02,.13)
        if plaq:s.clair=False;plaque(F,GT,plaq,7+w+1.35 if d else 7-w-1.35,2.6);s.clair=True;s.teinte=teinte
    if p.t1-p.t0>4: # arcs doubleaux sous la voûte profonde
        q=contour(0,w-.14,0,zs,pt,14)
        for tt in(p.t0+.9,p.t1-.9):F=p.face(True,7.,tt);F.ruban(contour(7.,w-.12,-.3,zs,pt,14),-.3,.3,.26)
    s.clair=False;s.teinte=None;rapport(nom,p,k);return p,ap
def fente(F,x,z,h=1.1):F.plaque(R_(x-.09,x+.09,z,z+h),.02,'sombre')
def michel(s,sol,GT):
    p,ap=grande(s,sol,GT,'Saint-Michel',(197.45+50,-972.+742),(-.32,.947),2.5,3.5,.4,'PORTE SAINT-MICHEL')
    for d in(True,False):
        F=p.face(d,7.)
        for x in(5.,9.):fente(F,x,ap+1.4)
        fente(F,7.,ap+2.6,.9)
def monclar(s,sol,GT):
    o=np.array([50.,742.]);X=np.array([(81.6,-982.75),(87.45,-982.75),(87.75,-976.2)])+o;z=max(sol(*X[0]),sol(*X[-1]))+.02;(X[0],n0),(X[2],n1)=nu(s,X[0]+[.4,0],(1.,0),z),nu(s,X[2]-[0,.5],(-.04,-1.),z);D=np.hypot(*np.diff(X,axis=0).T).sum()
    za,zb=sol(*(X[0]-[.6,0]))+.02,sol(*(X[2]+[0,.6]))+.02;coude(s,X,.85,lambda d:za+(zb-za)*min(max(d/D,0),1),2.45,bouts=(n0,n1))
    s.clair=True;s.teinte=(.82,.75,.63)
    for m,n,z in((X[0],n0,za),(X[2],n1,zb)):
        d=np.array([n[1],-n[0]]);F=Fac(s,m-d*3,m+d*3,z)
        for i in range(6):
            l=.3 if i%2 else .5
            for g in(-1,1):x0,x1=sorted((3+g*.85,3+g*(.85+l)));F.bx(x0,x1,i*.41,i*.41+.39,.05)
        F.bx(3-1.3,3+1.3,2.46,2.95,.07)
        for g in(-1,1):x0,x1=sorted((3+g*.6,3+g*.95));F.bx(x0,x1,2.15,2.46,.06,-.4)
        s.clair=False;plaque(F,GT,'POTERNE MONCLAR',3-2.2,2.2);fente(F,3,4.4);s.clair=True;s.teinte=(.82,.75,.63)
    s.clair=False;s.teinte=None;print('poterne Monclar : couloir coudé de %.0f m, sol %.2f'%(D,z))
def republique(s,sol,GT):
    """tours de la porte de la République : arcades vitrées au rez-de-chaussée, baies jumelles à l'étage"""
    s.clair=True;s.teinte=(.84,.77,.65);o=np.array([50.,742.])
    for a,c,n in(((-78.7,-962.8),(-74.6,-963.2),1),((-74.6,-963.2),(-74.2,-955.5),2),((-59.6,-964.7),(-55.,-965.2),1),((-59.,-957.4),(-59.6,-964.7),2)):
        a,c=np.array(a)+o,np.array(c)+o;m=(a+c)/2;F=Fac(s,a,c);F.g=sol(*(m+F.N*1.2))
        for i in range(n):
            x=F.L*(i+.5)/n;q=np.array(arc(x,1.15,.45,2.7,.35,14));F.plaque(q,.03,'sombre');F.ruban(contour(x,1.32,0,2.7,.35,14),-.02,.14,.34);F.bx(x-1.15,x+1.15,0,.45,.1);F.peint(x-.03,x+.03,.45,4.2,.07,.03,(.10,.09,.08));F.peint(x-1.15,x+1.15,2.6,2.68,.07,.03,(.10,.09,.08))
            for g in(-1,1):xx=x+g*.52;F.plaque(np.array(arc(xx,.34,6.6,7.9,.35,10)),.03,'sombre');F.ruban(contour(xx,.41,6.6,7.9,.35,10),-.02,.1,.16);F.bx(xx-.5,xx+.5,6.42,6.6,.14)
    s.clair=False;s.teinte=None;print('porte de la République : baies des deux tours')
def chatelet(s,sol,o):
    """tour-porte ouverte à la gorge, trois murs crénelés à 33 m (LiDAR) : le relevé linéaire de la courtine la laissait incomplète"""
    import monuments as M
    q=np.array([(1004.5,-2.6),(1023.,-2.6),(1023.,-17.2),(1004.5,-17.2)])+o;percer(s,(q[0]+q[3])/2,(q[1]+q[2])/2,[(-7.3,18.),(7.3,18.),(7.3,60.),(-7.3,60.)],tuple(m for m in s.m if m not in('rempart','pierre')))
    E=[np.array(k)+o for k in((1006.2,-4.9),(1017.5,-3.3),(1019.2,-15.0),(1007.9,-16.4))];Z=31.9;zb=18.2;ep=2.0
    for i in range(3):
        a,c=E[i],E[i+1];u=(c-a)/np.hypot(*(c-a));n=np.array([-u[1],u[0]]);L=np.hypot(*(c-a));m=(a+c)/2;d=-n # l'intérieur est à droite de la marche
        boite(s,'rempart',m+d*ep/2,u,L/2,ep/2,zb,Z);M.machicoulis(s,a,c,n,Z,'rempart')
def lazare(s,sol,GT):
    o=np.array([-734.,350.]);chatelet(s,sol,o);p,ap=grande(s,sol,GT,'Saint-Lazare',np.array((1007.,7.7))+o,(-.98,-.2),2.35,3.1,.12);p,ap=grande(s,sol,GT,'tour St-Lazare',np.array((1017.6,-8.8))+o,(-.99,-.15),1.8,3.3,.4,'PORTE SAINT-LAZARE')
    F=p.face(True,7.);F.plaque(R_(6.6,7.4,ap+2.,ap+2.9),.02,'sombre');s.clair=True;s.teinte=(.82,.75,.63);F.ruban([(6.5,ap+2),(6.5,ap+3),(7.5,ap+3),(7.5,ap+2)],-.02,.07,.2);s.clair=False;s.teinte=None
def teinturiers(s,sol,GT):
    o=np.array([-734.,350.]);X=np.array([(762.5,-711.4),(768.9,-714.3),(770.9,-709.6)])+o;z=max(sol(*X[0]),sol(*X[-1]));(X[0],n0),(X[2],n1)=nu(s,X[0],X[1]-X[0],z,1.5),nu(s,X[2],X[1]-X[2],z,1.5);D=np.hypot(*np.diff(X,axis=0).T).sum()
    zf=lambda d:z+.02+.16*(min(4,int(max(0,(d-.75)/.3))+1) if .75<d<D/2 else (min(4,int(max(0,(D-.75-d)/.3))+1) if D/2<=d<D-.75 else 0));coude(s,X,.8,zf,2.5,bouts=(n0,n1))
    s.clair=True;s.teinte=(.78,.71,.60)
    for m,n in((X[0],n0),(X[2],n1)):
        d=np.array([n[1],-n[0]]);F=Fac(s,m-d*3,m+d*3,z)
        for g in(-1,1):
            for i in range(7):l=.28 if i%2 else .48;x0,x1=sorted((3+g*.86,3+g*(.86+l)));F.bx(x0,x1,i*.41,i*.41+.39,.06)
        F.bx(1.7,4.3,3.1,3.5,.08)
        s.clair=False # grille ouverte, rabattue contre le tableau
        for k in np.linspace(0,1,7):F.peint(3.98+k*.95,4.0+k*.95,.1,2.5,.13,.10,(.035,.035,.04))
        for h in(.2,1.3,2.4):F.peint(3.95,4.97,h,h+.04,.13,.10,(.035,.035,.04))
        s.clair=True;s.teinte=(.78,.71,.60)
    s.clair=False;s.teinte=None;print('poterne des Teinturiers : couloir coudé de %.0f m, quatre marches de part et d’autre'%D)
# ---------------------------------------------------------------- secteur sud-ouest
def roch(s,sol,GT):
    """tour-porte : grande arche brisée vers le boulevard, plein cintre plus haut côté rue ; bornes au nu extérieur"""
    c=np.array([293.55,-48.8]);v=np.array([5.5,8.8]);v/=np.hypot(*v);z=max(sol(*(c-v*9)),sol(*c),sol(*(c+v*7)));p=Passage(s,c,v,z,True,11.);m=p.t1-2.6;k=p.ouvre(2.85,4.15,0.,t0=m);k+=p.ouvre(2.45,3.1,.32,t1=m);teinte=(.80,.73,.61)
    l=np.array([-p.v[1],p.v[0]]);A,Q=contour(0,2.45,0,3.1,.32,14),contour(0,2.85,0,4.15,0,14);d=-p.v # ressaut entre les deux voûtes
    for i in range(len(A)-1):
        q=lambda a:[*(p.P(m)+l*a[0]),z+a[1]];quadv(s,'rempart',[q(A[i]),q(A[i+1]),q(Q[i+1]),q(Q[i])],[*(p.P(m)+p.v*3),z+2])
    s.clair=True;s.teinte=teinte
    for deh,w,zs,pt in((True,2.45,3.1,.32),(False,2.85,4.15,0.)):
        F=p.face(deh,7.);encadre(F,7.,w,zs,pt,.46)
        for g in(-1,1):F.bx(7+g*(w+.24)-.3,7+g*(w+.24)+.3,-.4,.55,.13)
        if deh:s.clair=False;plaque(F,GT,'PORTE SAINT-ROCH',7-w-1.5,2.5);s.clair=True;s.teinte=teinte
    s.clair=False;s.teinte=None;from verger import Lot;J=Lot()
    for x in(-1.25,0,1.25):J.bloc(p.P(p.t0+1.1)+l*x,p.v,.07,.07,z-.1,z+1.,(.05,.05,.055))
    J.pose(s,'mobilier')
    rapport('Saint-Roch',p,k)
def raspail(s,sol,GT):poterne(s,sol,GT,'Raspail',(189.0,70.4),(1,.06),.85,2.3,'POTERNE RASPAIL')
def relief(C,secours):
    """altitude interpolée dans les facettes du terrain, autour des portes"""
    from scipy.interpolate import LinearNDInterpolator
    V=pickle.load(open('data/terrain.pkl','rb'))['v'].astype(float);k=(np.hypot(*(V[:,None,:2]-np.array(C,float)[None]).transpose(2,0,1))<32).any(1);f=LinearNDInterpolator(V[k,:2],V[k,2])
    def g(x,y):z=float(f(x,y));return z if z==z else secours(x,y)
    return g
LIEUX=dict(centre=[(-126,143.6),(16.3,205.6),(284,209.8),(-210.5,39.2)],gare=[(247.5,-230),(137.5,-240),(-20,-222)],est=[(273,357.7),(283.3,341.5),(33,-362)],sudouest=[(293.5,-48.8),(189,70.4)])
def place(s,secteur,sol,GT=None,leger=False):
    sol=relief(LIEUX[secteur],sol)
    n=sum(s.ntri().values());d0=0
    def meme_pierre():
        """les encadrements passent dans la matière des remparts, éclairée la nuit comme le mur ; les sols restent en dalles"""
        L=s.m['taille'];g=[]
        for e in L[d0:]:
            V,F=np.asarray(e[0]),np.asarray(e[1]);N=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]])
            if (np.abs(N[:,2])>.95*np.linalg.norm(N,axis=1)).all():g.append(e)
            else:s.m['rempart'].append((e[0],e[1],e[2],None))
        L[d0:]=g
    if secteur=='centre':
        rhone(s,sol,GT);rocher_(s,sol,GT,leger);d0=len(s.m['taille']);poterne(s,sol,GT,'Banasterie',(284.05,209.8),(0,-1),.66,2.2,'POTERNE BANASTERIE');poterne(s,sol,GT,'Pompidou',(-210.5,39.2),(.79,-.6),.62,2.55,None,True);meme_pierre()
    elif secteur=='gare':d0=len(s.m.get('taille',[]));michel(s,sol,GT);monclar(s,sol,GT);republique(s,sol,GT);meme_pierre()
    elif secteur=='sudouest':d0=len(s.m.get('taille',[]));roch(s,sol,GT);raspail(s,sol,GT);meme_pierre()
    else:d0=len(s.m.get('taille',[]));lazare(s,sol,GT);teinturiers(s,sol,GT);meme_pierre()
    print('portes de ville : %+d triangles'%(sum(s.ntri().values())-n))
