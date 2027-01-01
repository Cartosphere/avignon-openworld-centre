"""Escaliers extérieurs : tracé et nombre de marches OpenStreetMap, hauteurs du terrain LiDAR, largeur bornée par les façades"""
import json,pickle,numpy as np
from pyproj import Transformer
from shapely import STRtree,points
from shapely.geometry import LineString,Point
from scipy.spatial import cKDTree
import matplotlib.tri as mt
from prim import *
CO={'concrete':(.70,.68,.64),'asphalt':(.62,.60,.57),'wood':(.62,.46,.30),'metal':(.5,.5,.5)}
_tr={}
def trace(B,demi):
    if demi in _tr:return _tr[demi]
    O=_tr[demi]=[]
    _t='data/terrain_av_verger.pkl';T=pickle.load(open(_t if __import__('os').path.exists(_t) else 'data/terrain.pkl','rb'));V=T['v'].astype(float);it=__import__('tin').Tin(V,T['f']);kt=cKDTree(V[:,:2]);TR=Transformer.from_crs(4326,2154,always_xy=True);bt=STRtree([b['P'] for b in B]);
    def zs(p):p=np.atleast_2d(p);z=np.ma.filled(it(p[:,0],p[:,1]),np.nan);k=np.isnan(z);z[k]=V[kt.query(p[k])[1],2] if k.any() else 0;return z
    for e in json.load(open('data/osm_rue.json')):
        t=e.get('tags',{})
        if e['type']!='way' or t.get('highway')!='steps' or t.get('tunnel') or t.get('indoor')=='yes' or t.get('conveying'):continue
        x,y=TR.transform([p['lon'] for p in e['geometry']],[p['lat'] for p in e['geometry']]);q=np.c_[np.array(x)-845000,np.array(y)-6318600];g=LineString(q);L=g.length
        if L<.8 or np.abs(q).max()>demi-3:continue
        if any(np.hypot(*(q.mean(0)-c_))<2.6 for c_ in((30.5,-3.6),(28.2,15.6),(32.4,-92.4))):continue # volées redessinées dans sol.py
        ns=max(8,int(L/.12));S=np.linspace(0,L,ns+1);C=np.array([g.interpolate(v).coords[0] for v in S]);D=np.gradient(C,axis=0);w=max(3,int(.5/(L/ns)));D=np.c_[[np.convolve(np.pad(D[:,k],w,mode='edge'),np.ones(2*w+1)/(2*w+1),'valid') for k in(0,1)]].T;D/=np.hypot(*D.T)[:,None];N=np.c_[-D[:,1],D[:,0]]
        if len(bt.query(points(C[::6]),predicate='within')[0])>len(C[::6])*.4:continue
        try:l=float(t.get('width',0))/2
        except ValueError:l=0
        if not l: # largeur libre entre façades, sinon 2,4 m
            d=[]
            for sg in(-1,1):
                r=[min([LineString([c,c+n*sg*5]).intersection(B[j]['P']).distance(Point(c)) for j in bt.query(LineString([c,c+n*sg*5]),predicate='intersects')],default=9.) for c,n in zip(C[::8],N[::8])];d.append(np.median(r))
            l=float(np.clip(min(d)-.04,.7,2.6)) if min(d)<4.5 else 1.25
        z=np.median([zs(C+N*l*k*.85) for k in(-1,-.5,0,.5,1)],0)
        if z[0]>z[-1]:C,N,z=C[::-1],N[::-1]*-1,z[::-1]
        H=z[-1]-z[0]
        if H<.3:continue
        z=np.maximum.accumulate(z);c=int(t['step_count']) if str(t.get('step_count','')).isdigit() else 0;c=c if c and .10<H/c<.24 else max(2,int(round(H/.165)));h=H/c
        if L/c>2.2:continue # suite de paliers : le terrain suffit
        col=np.array(CO.get(t.get('surface'),(.86,.80,.69)));lv=np.clip(np.ceil((z-z[0])/h-1e-6),1,c).astype(int);cut=np.r_[0,np.where(np.diff(lv)>0)[0]+1,len(z)-1]
        O.append((t,C,D,N,l,z,h,lv,cut,ns,L,col))
    return O
def creuse(v,F,B,demi,pas=.4):
    """affine le sol sous chaque escalier puis l'abaisse sous les marches : plus rien ne les recouvre"""
    from shapely import polygons,contains_xy,intersects,prepare;from shapely.geometry import Polygon;from shapely.ops import unary_union
    E=trace(B,demi);k0=len(v)
    if not E:return v,F
    PO=[unary_union([Polygon([C[i]+N[i]*l,C[i]-N[i]*l,C[j]-N[j]*l,C[j]+N[j]*l]).buffer(.03) for i,j in zip(range(0,len(C)-1,4),[*range(4,len(C)-1,4),len(C)-1])]) for t,C,D,N,l,*_ in E];U=unary_union(PO);prepare(U)
    for _ in range(4):
        k=np.zeros(len(F),bool);x0,y0,x1,y1=U.bounds;c=v[F][:,:,:2];q=(c[:,:,0].max(1)>x0)&(c[:,:,0].min(1)<x1)&(c[:,:,1].max(1)>y0)&(c[:,:,1].min(1)<y1);i=np.where(q)[0];k[i]=intersects(U,polygons(c[i]));lo=np.max([np.hypot(*(c[:,a]-c[:,(a+1)%3]).T) for a in range(3)],0);k&=lo>pas
        if not k.any():break
        # coupe les arêtes longues des facettes touchées ; chaque voisine suit, le maillage reste sans fente
        G=F[k];e=np.concatenate([G[:,[0,1]],G[:,[1,2]],G[:,[2,0]]]);e=np.sort(e[np.hypot(*(v[e[:,0],:2]-v[e[:,1],:2]).T)>pas],1);n=len(v);q=np.unique(e[:,0].astype(np.int64)*n+e[:,1])
        def mil(x,y):w=np.minimum(x,y).astype(np.int64)*n+np.maximum(x,y);i=np.searchsorted(q,w).clip(0,len(q)-1);return np.where(q[i]==w,n+i,-1)
        v=np.r_[v,(v[q//n]+v[q%n])/2];m=np.c_[mil(F[:,0],F[:,1]),mil(F[:,1],F[:,2]),mil(F[:,2],F[:,0])];nb=(m>=0).sum(1);O=[F[nb==0]]
        w=nb==3;a,b,c_=F[w].T;x,y,z_=m[w].T;O+=[np.c_[a,x,z_],np.c_[x,b,y],np.c_[z_,y,c_],np.c_[x,y,z_]]
        for r_ in range(3):
            f_=np.roll(F,-r_,1);g_=np.roll(m,-r_,1)
            w=(nb==1)&(g_[:,0]>=0);a,b,c_=f_[w].T;x=g_[w,0];O+=[np.c_[a,x,c_],np.c_[x,b,c_]]
            w=(nb==2)&(g_[:,2]<0);a,b,c_=f_[w].T;x,y=g_[w,0],g_[w,1];O+=[np.c_[x,b,y],np.c_[a,x,y],np.c_[a,y,c_]]
        F=np.concatenate(O)
    for (t,C,D,N,l,z,h,lv,cut,ns,L,col),P in zip(E,PO):
        if pas>.5:P=P.buffer(.5) # carte : mailles larges, on dégage aussi le bord (les limons descendent assez bas)
        i=np.where(contains_xy(P,v[:,0],v[:,1]))[0]
        if not len(i):continue
        j=cKDTree(C).query(v[i,:2])[1];cu=np.searchsorted(cut,j,'right')-1;lg=np.diff(cut)[np.clip(cu,0,len(cut)-2)]*L/ns;ok=lg<=1.3;v[i[ok],2]=np.minimum(v[i[ok],2],z[0]+h*(lv[np.minimum(j[ok],len(lv)-1)]-1)-.06)
    print('sol affiné sous',len(E),'escaliers :',len(v)-k0,'points');return v,F
def pose(s,B,demi,leger=False):
    n_=m_=0
    for t,C,D,N,l,z,h,lv,cut,ns,L,col in trace(B,demi):
        zp=z[0]-.35;P=lambda i,k,zz:[*(C[i]+N[i]*l*k),zz]
        for a,b in zip(cut[:-1],cut[1:]):
            if b<=a:continue
            zt=z[0]+h*lv[a]+.015;idx=sorted({a,b,*range(a,b,max(1,int(1.2/(L/ns))))});u=lambda d,hh:np.array([[0,0],[2*l,0],[2*l,hh],[0,hh]])/3.2
            s.quad('taille',[P(a,1,zp),P(a,-1,zp),P(a,-1,zt),P(a,1,zt)],u(0,zt-zp)+[0,.13*lv[a]],np.repeat((col*.80)[None],4,0));n_+=1
            if (b-a)*L/ns>1.3:zp=zt;continue # palier : le sol suffit
            for i,j in zip(idx[:-1],idx[1:]):
                d=np.hypot(*(C[j]-C[i]));Q=[P(i,1,zt),P(i,-1,zt),P(j,-1,zt),P(j,1,zt)];s.quad('taille',Q,u(0,d)+[.31*lv[a],.27*lv[a]],np.repeat(col[None],4,0))
                for k in(-1,1):R=[P(i,k,zt-h-1.8),P(j,k,zt-h-1.8),P(j,k,zt),P(i,k,zt)];s.quad('taille',R if k<0 else R[::-1],np.array([[0,0],[d,0],[d,1],[0,1]])/3.2,np.repeat((col*.85)[None],4,0))
            zp=zt
        m_+=1
        if t.get('handrail')=='yes' and not leger:
            m_r=max(1,int(1./(L/ns)));x_=np.arange(len(C));pe=(z[np.minimum(x_+m_r,len(C)-1)]-z[np.maximum(x_-m_r,0)])/(2*m_r*L/ns);r_=np.where(pe>.2)[0];i0,i1=(r_[0],r_[-1]) if len(r_)>2 else (0,0);k_=sorted({*range(i0,i1,max(1,int(1.5/(L/ns)))),i1}) # la rampe s'arrête avec les marches, elle ne barre pas la rue
            for sg in(-1,1):
                o=l-.07
                for i in k_:p=C[i]+N[i]*sg*o;boite(s,'sombre',p,D[i],.015,.015,z[i]-.05,z[i]+h+.92)
                for i,j in zip(k_[:-1],k_[1:]):
                    A=np.r_[C[i]+N[i]*sg*o,z[i]+h+.9];E=np.r_[C[j]+N[j]*sg*o,z[j]+h+.9];v=np.r_[N[i]*.018,0];w=np.array([0,0,.034]);R=[A-v,A+v,A+v+w,A-v+w];F=[E-v,E+v,E+v+w,E-v+w]
                    for x_ in range(4):y_=(x_+1)%4;Q=[R[x_],R[y_],F[y_],F[x_]];s.quad('sombre',Q);s.quad('sombre',Q[::-1])
    print('escaliers',m_,'marches',n_)
