"""Remparts d'après le LiDAR HD : tracé recalé, chemin de ronde, parapet et merlons aux cotes relevées mètre par mètre.
Deux couronnements, d'après les photos : 'arc' = mâchicoulis à arcs sur consoles (Rhône, Oulle) ; 'plat' = rang de corbeaux et larges merlons (gare)."""
import numpy as np,json
from shapely.geometry import LineString,Point
from shapely.strtree import STRtree
from prim import *
def _pts():
    A=np.load('data/lhd.npy',mmap_mode='r');return A
def _mitre(P,e,n):
    """ligne brisée décalée de e vers n (normales par segment), onglets aux sommets"""
    V=[P[0]+n[0]*e]
    for i in range(1,len(P)-1):
        b=n[i-1]+n[i];b=b/np.hypot(*b);V.append(P[i]+b*e/max(b@n[i],.5))
    V.append(P[-1]+n[-1]*e);return np.array(V)
def releve(lignes,S,batis,sol,routes=(),verb=True):
    A=_pts();R=[];T=STRtree(batis);ends=[np.asarray(g.coords)[k,:2] for g in lignes for k in(0,-1)]
    for ig,g in enumerate(lignes):
        X=np.asarray(g.coords)[:,:2];X=X[np.r_[True,np.hypot(*np.diff(X,axis=0).T)>.6]]
        if len(X)<2:continue
        b=LineString(X).bounds;m=(A[:,0]>b[0]-14)&(A[:,0]<b[2]+14)&(A[:,1]>b[1]-14)&(A[:,1]<b[3]+14);q=np.array(A[m]);veg=np.isin(q[:,3],(3,4,5));q0=q[(q[:,3]!=2)&(q[:,3]!=9)&~veg];qv=q[veg]
        def bins(p,u,n,L,e0,e1,Q):
            d=Q[:,:2]-p;t=d@u;e=d@n;k=(t>=0)&(t<L)&(e>e0)&(e<e1);return t[k],e[k],Q[k,2]
        def mur_la(p,u,n,L): # part du tronçon où le LiDAR voit un mur
            t,e,z=bins(p,u,n,L,-3,3,q0);zs=float(sol(*(p+u*L/2))[0]);k=(z>zs+3.5)&(z<zs+13);return len(np.unique((t[k]).astype(int)))/max(1,np.ceil(L))
        # prolongement jusqu'à la tour ou au mur voisin
        for bout in(0,-1):
            p=X[bout];o=X[1] if bout==0 else X[-2];u=(p-o)/np.hypot(*(p-o));n=np.array([u[1],-u[0]]);best=None
            if any(batis[j].distance(Point(p))<.05 for j in T.query(Point(p).buffer(.1))):best=.8
            else:
                h=LineString([p,p+u*9])
                for j in T.query(h):
                    c=batis[j].intersection(h)
                    if not c.is_empty:d=Point(p).distance(c);best=min(best or 99,d+.9)
                for f in ends:
                    d=np.hypot(*(f-p))
                    if .05<d<9 and (f-p)@u>.7*d:best=min(best or 99,d+.4)
            if best and (best<2.6 or mur_la(p,u,n,best)>=.5):X[bout]=p+u*best
        n=[];
        for a,c in zip(X[:-1],X[1:]):
            u=(c-a)/np.hypot(*(c-a));k=np.array([u[1],-u[0]]);n.append(k if ((a+c)/2-S)@k>0 else -k)
        n=np.array(n);sg=np.sign(n@n[np.argmax(np.hypot(*np.diff(X,axis=0).T))]);n=np.where((sg<0)[:,None],-n,n)
        # recalage latéral : bord extérieur du parapet, droite robuste par segment
        D=[];
        for i,(a,c) in enumerate(zip(X[:-1],X[1:])):
            L=np.hypot(*(c-a));u=(c-a)/L;t,e,z=bins(a,u,n[i],L,-4,4.2,q0);zs=float(sol(*((a+c)/2))[0]);k=(z>zs+4)&(z<zs+9.5);t,e=t[k],e[k];Y=[]
            for s in np.arange(0,L,1.):
                k=(t>=s)&(t<s+1)
                if k.sum()>5:Y.append((s+.5,np.percentile(e[k],93)))
            Y=np.array(Y).reshape(-1,2)
            if len(Y)>=6:
                i0,i1=np.triu_indices(len(Y),1);w=abs(Y[i1,0]-Y[i0,0])>L*.3;p1=float(np.median((Y[i1,1]-Y[i0,1])[w]/(Y[i1,0]-Y[i0,0])[w])) if w.sum()>4 and L>25 else 0.;p1=np.clip(p1,-.05,.05);p0=float(np.median(Y[:,1]-p1*Y[:,0]));D.append((p0,p0+p1*L,len(Y)))
            else:D.append(None)
        me=np.median([v for d in D if d for v in d[:2]]) if any(D) else 1.1
        if abs(me)>2.6:me=1.1;D=[None]*len(D) # tracé trop confus (escarpement) : on garde la ligne BD TOPO
        D=[d if d else (me,me,0) for d in D];G=[]
        for i,(a,c) in enumerate(zip(X[:-1],X[1:])):G.append((a+n[i]*np.clip(D[i][0],-1,3.5),c+n[i]*np.clip(D[i][1],-1,3.5)))
        P=[G[0][0]]
        for (a,b_),(c,d) in zip(G[:-1],G[1:]):
            r,s=b_-a,d-c;x=r[0]*s[1]-r[1]*s[0];k=(b_+c)/2
            if abs(x)>.12*np.hypot(*r)*np.hypot(*s):
                w=a+r*(((c-a)[0]*s[1]-(c-a)[1]*s[0])/x)
                if np.hypot(*(w-k))<3:k=w
            P.append(k)
        P.append(G[-1][1]);P=np.array(P)
        n=np.array([(lambda u,k:np.array([u[1],-u[0]]) if np.array([u[1],-u[0]])@k>0 else np.array([-u[1],u[0]]))((c-a)/np.hypot(*(c-a)),n[i]) for i,(a,c) in enumerate(zip(P[:-1],P[1:]))])
        # profil au mètre (bord extérieur = 0)
        F=[]
        for i,(a,c) in enumerate(zip(P[:-1],P[1:])):
            L=np.hypot(*(c-a));u=(c-a)/L;nb=max(1,int(round(L)));w=L/nb;t,e,z=bins(a,u,n[i],L,-2.9,.5,q0);tv=bins(a,u,n[i],L,-2,1,qv)[0]
            for j in range(nb):
                x=a+u*(j+.5)*w;zs=float(sol(*(x+n[i]*1.))[0]);k=(t>=j*w)&(t<(j+1)*w)&(z>zs+3);zz=z[k];ee=e[k];cr=zz[(ee<-.55)&(ee>-2.2)&(zz<zs+12)]
                F.append([i,j/nb,(j+1)/nb,zs,np.median(cr) if len(cr)>3 else np.nan,np.percentile(zz[ee>-1.2],96) if (ee>-1.2).sum()>3 else np.nan,((tv>=j*w)&(tv<(j+1)*w)).sum(),any(batis[q_].contains(Point(x-n[i]*.8)) for q_ in T.query(Point(x-n[i]*.8)))])
        F=np.array(F,float);dans=F[:,7]>0;zw,zt=F[:,4].copy(),F[:,5].copy();zw[dans]=np.nan;zt[dans]=np.nan
        ok=np.isfinite(zw)&np.isfinite(zt)
        if ok.sum()<3:zw[:]=F[:,3]+7.4;zt[:]=F[:,3]+9.4;ok[:]=True
        # ouvertures réelles : aucun mur vu, pas d'arbre au-dessus, et une voie cartographiée la traverse
        vide=~np.isfinite(F[:,5])&(F[:,6]<2)&~dans;ouv=np.zeros(len(F),bool);j=0
        while j<len(F):
            if vide[j]:
                k=j
                while k<len(F) and vide[k]:k+=1
                pt=lambda q_:P[int(F[q_,0])]+(P[int(F[q_,0])+1]-P[int(F[q_,0])])*(F[q_,1]+F[q_,2])/2
                l=LineString([pt(j)-(pt(k-1)-pt(j))*.01-n[int(F[j,0])]*.01,pt(k-1)+n[int(F[j,0])]*.01])
                if k-j>=3 and any(r.intersects(l) for r in routes):ouv[j:k]=True
                j=k
            else:j+=1
        b0=np.median(zw[ok]);h0=np.median((zt-zw)[ok&(zt-zw<3.6)]) if (ok&(zt-zw<3.6)).any() else 2.2
        i_=np.arange(len(F));zt=np.interp(i_,i_[ok],zt[ok]);zw=np.interp(i_,i_[ok],zw[ok])
        # trous de relevé > 4 m (arbres) : niveau courant du mur
        j=0
        while j<len(F):
            if not ok[j]:
                k=j
                while k<len(F) and not ok[k]:k+=1
                if k-j>4:zw[j+1:k-1]=b0;zt[j+1:k-1]=b0+h0
                j=k
            else:j+=1
        from scipy.ndimage import median_filter as mf
        zt=mf(zt,5,mode='nearest');zw=mf(zw,5,mode='nearest');zt=np.minimum(zt,F[:,3]+17);r=[0]
        for j in range(1,len(F)):
            if abs(zt[j]-np.median(zt[r[-1]:j]))>.55 or ouv[j]!=ouv[j-1]:r.append(j)
        r.append(len(F));q_=1
        while q_<len(r)-1:
            if r[q_]-r[q_-1]<2 and not ouv[r[q_-1]]:r.pop(q_)
            else:q_+=1
        N=[]
        for a,c in zip(r[:-1],r[1:]):
            t_=float(np.median(zt[a:c]));w_=float(np.median(zw[a:c]));w_,t_=(t_-2.2,t_) if t_-w_>3.4 else (min(w_,t_),min(w_,t_)+.18) if t_-w_<.45 else (w_,t_);N.append((a,c,w_,t_,bool(ouv[a])))
        # aux deux bouts, le relevé attrape la tour voisine : on y garde le niveau du mur
        for e_,v_ in((0,1),(-1,-2)):
            while len(N)>2 and N[e_][1]-N[e_][0]<=5 and N[e_][3]>N[v_][3]+1.3:
                a,c=N[e_][:2];N[v_]=(min(a,N[v_][0]),max(c,N[v_][1]),*N[v_][2:]);N.pop(e_)
        R.append(dict(P=P,n=n,F=F,N=N))
        if verb:print('rempart',ig,'%.0f m'%LineString(P).length,'recalé de %.1f m'%me,'niveaux',[(c-a,round(w,1),round(t,1))+(('ouvert',) if o else ()) for a,c,w,t,o in N])
    return R
def pose(s,R,sol,style):
    nt0=sum(s.ntri().values());M_='pierre'
    for r in R:
        P,n,F=r['P'],r['n'],r['F'];sty=style(P.mean(0));arc_=sty=='arc';sail=.5 if arc_ else .02 if sty=='nu' else .22;ep=.45;Ei=(0,-sail,-ep,-ep-.05,-2.35,-3.15);V={e:_mitre(P,e,n) for e in Ei}
        def X(e,i,f):return V[e][i]+(V[e][i+1]-V[e][i])*f
        zsol=sol(*(P-0*P).T)
        prev=None;pieces=[]
        for a,c,zw,zt,o in r['N']:
            if o:pieces.append(None);continue
            for i in np.unique(F[a:c,0]).astype(int):
                k=np.flatnonzero(F[a:c,0]==i)+a;pieces.append((i,F[k[0],1],F[k[-1],2],zw,zt,F[k,3].min(),F[k,3].max()))
        for q,pc in enumerate(pieces):
            if pc is None:continue
            i,f0,f1,zw,zt,zs,zs1=pc;N=n[i];u=(P[i+1]-P[i])/np.hypot(*(P[i+1]-P[i]));zb=zs-1.2;sw=np.array([u[1],-u[0]])@N>0
            def Q(m_,p,nr):
                p=np.asarray(p,float);v=np.cross(p[1]-p[0],p[2]-p[0]);s.quad(m_,p if v@np.asarray(nr,float)>=0 else p[::-1])
            up=(0,0,1);out=(*N,0);inn=(*-N,0);x=lambda e,f,z:[*X(e,i,f),z]
            crenele=zt-zw>1.45;zc=zt-(1.15 if crenele else 0);
            Q('rempart',[x(-sail,f0,zb),x(-sail,f1,zb),x(-sail,f1,zw),x(-sail,f0,zw)],out)
            Q('rempart',[x(-2.35,f0,zb),x(-2.35,f1,zb),x(-2.35,f1,zw),x(-2.35,f0,zw)],inn)
            Q(M_,[x(-ep,f0,zw),x(-ep,f1,zw),x(-2.35,f1,zw),x(-2.35,f0,zw)],up)
            zq=float(np.mean(sol(*(X(-3.15,i,(f0+f1)/2)-N*.8))))+1.75
            if zq<zw-2.5:Q('rempart',[x(-3.15,f0,zb),x(-3.15,f1,zb),x(-3.15,f1,zq),x(-3.15,f0,zq)],inn);Q(M_,[x(-3.15,f0,zq),x(-3.15,f1,zq),x(-2.35,f1,zq),x(-2.35,f0,zq)],up)
            A,C=X(0,i,f0),X(0,i,f1);L=np.hypot(*(C-A))
            if L<.3:continue
            uu=(C-A)/L;zp=zw-.35;K=[]
            if arc_:
                m=max(1,int(round(L/1.05)));p=L/m;w=p/2-.17;pr=[[0,zp-.42]];zq_=zp-.42
                for k in range(m):
                    c_=(k+.5)*p;pr+=[[c_-w,zq_]]+[[c_-w*np.cos(t),zq_+w*1.15*np.sin(t)] for t in np.linspace(.4,np.pi-.4,4)]+[[c_+w,zq_]]
                pr+=[[L,zq_],[L,zc],[0,zc]];pr=np.array(pr);zf=zq_+w*1.15
                if not sw:pr=np.c_[L-pr[:,0],pr[:,1]][::-1]
                mur(s,'rempart',A if sw else C,C if sw else A,0,0,(),prof=pr)
                for k in range(m+1):
                    if k in(0,) and q and pieces[q-1] and abs(pieces[q-1][3]-zw)<.05:continue
                    b=A+uu*min(max(k*p,.17),L-.17)
                    for h0,h1,e in((zq_-1.05,zq_-.68,.17),(zq_-.7,zq_-.33,.34),(zq_-.35,zq_+.02,.5)):boite(s,M_,b-N*(sail-e/2),uu,.17,e/2,h0,h1,True)
                Q(M_,[x(0,f0,zf),x(0,f1,zf),x(-sail,f1,zf),x(-sail,f0,zf)],(0,0,-1))
            else:
                Q('rempart',[x(0,f0,zp),x(0,f1,zp),x(0,f1,zc),x(0,f0,zc)],out);Q(M_,[x(0,f0,zp),x(0,f1,zp),x(-sail,f1,zp),x(-sail,f0,zp)],(0,0,-1))
                m=0 if sty=='nu' else max(1,int(round(L/.78)))
                for k in range(m):boite(s,M_,A+uu*(k+.5)*L/m-N*(sail/2),uu,.17,sail/2,zp-.3,zp+.01,True)
            Q('rempart',[x(-ep,f0,zw),x(-ep,f1,zw),x(-ep,f1,zc),x(-ep,f0,zc)],inn);Q(M_,[x(0,f0,zc),x(0,f1,zc),x(-ep,f1,zc),x(-ep,f0,zc)],up)
            if crenele:
                pl,vd=(1.75,.62) if arc_ else (2.7,.8);m=max(1,int(round((L+vd)/(pl+vd))));vd=min(vd,L/(2*m));p=(L-(m-1)*vd)/m
                for k in range(m):boite(s,'rempart',A+uu*(p/2+k*(p+vd))-N*ep/2,uu,p/2,ep/2,zc,zt)
            # abouts : à chaque ressaut ou extrémité
            for f,sg,v in((f0,-1,pieces[q-1] if q else None),(f1,1,pieces[q+1] if q+1<len(pieces) else None)):
                if v is not None and abs(v[3]-zw)<.02 and v[4]>=zt-.02:continue
                d=(*(u*sg),0)
                if v is None or v[3]<zw-.02:Q('rempart',[x(-sail,f,zb),x(-2.35,f,zb),x(-2.35,f,zw),x(-sail,f,zw)],d)
                Q('rempart',[x(0,f,zp-.42 if arc_ else zp),x(-ep-.05,f,zp-.42 if arc_ else zp),x(-ep-.05,f,zc),x(0,f,zc)],d)
                if arc_: # joue pleine sous le dernier arc : pas de jour au ressaut
                    for d_ in(d,(*(-u*sg),0)):Q('rempart',[x(0,f,zp-.75),x(-sail,f,zp-1.45),x(-sail,f,zp-.42),x(0,f,zp-.42)],d_)
                if zq<zw-2.5:Q('rempart',[x(-2.35,f,zb),x(-3.15,f,zb),x(-3.15,f,zq),x(-2.35,f,zq)],d)
    print('remparts :',sum(s.ntri().values())-nt0,'triangles')
def tours(B,RO,ids,h):
    """terrasses des tours au niveau relevé par le LiDAR ; h = hauteur du couronnement au-dessus de la terrasse"""
    from shapely import contains_xy
    A=_pts()
    for i in sorted(ids):
        b=B[i]['P'].bounds;m=(A[:,0]>b[0])&(A[:,0]<b[2])&(A[:,1]>b[1])&(A[:,1]<b[3]);q=np.array(A[m]);q=q[contains_xy(B[i]['P'],q[:,0],q[:,1])&~np.isin(q[:,3],(2,3,4,5,9))]
        if len(q)<40:continue
        p8,p9=np.percentile(q[:,2],[80,98]);z=float(min(p8+.3,max(p9-h,p8-.6)));V=RO[i][0];z0=float(np.median(V[:,2]));V[:,2]=z;R=RO[i][2]
        for k in(R if isinstance(R,dict) else range(len(R))):t=R[k];R[k]=(t[0],np.full(len(t[1]),z))+tuple(t[2:])
        print('tour',i,'terrasse %.1f -> %.1f'%(z0,z))
def place(s,lignes,S,B,sol,style):
    from pyproj import Transformer
    O=(845734,6319034) if len(np.load('data/mnt.npy'))>900 else (845000,6318600);T_=Transformer.from_crs(4326,2154,always_xy=True);V=[]
    for e in json.load(open('data/osm_rue.json',encoding='utf8')):
        if e['type']=='way' and 'highway' in e.get('tags',{}) and len(e.get('geometry') or [])>1:x,y=T_.transform([p['lon'] for p in e['geometry']],[p['lat'] for p in e['geometry']]);V.append(LineString(np.c_[np.array(x)-O[0],np.array(y)-O[1]]))
    R=releve(lignes,np.asarray(S,float),[b['P'] for b in B],sol,V);pose(s,R,sol,style);return R
