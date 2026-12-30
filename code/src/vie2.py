"""Vie de rue, étape 2 : trajets de passants sur les cases vérifiées contre la maquette, voitures en stationnement, clients assis aux terrasses. -> site/data/vie.json, vie.bin
Les hauteurs viennent d'essais faits dans la visite elle-même (src/vie_essai.js)."""
import json,os,numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import dijkstra,connected_components
from scipy import ndimage as nd
rng=np.random.default_rng(3);f32=lambda n:np.fromfile('pub_img/%s.png'%n,'<f4');q=np.load('vie/pied.npz');P,co=q['P'],q['cout'].astype(float);y=f32('vie_pied');assert len(y)==len(P)
R=json.load(open('site/data/repere.json'));cg,sg,k=np.cos(R['g']),np.sin(R['g']),R['k'];tr=lambda p:np.c_[(p[:,0]*cg+p[:,1]*sg)*k,(p[:,0]*sg-p[:,1]*cg)*k]
j=json.load(open('site/data/_vie1.json'));ok=(y>-6.4)
# talus et pelouses : pente mesurée sur 2 m, hors escaliers
_g=np.full((1482,792),np.nan);_a,_b=(348-P[:,1]).astype(int)+1,(P[:,0]+440).astype(int)+1;_g[_a[ok],_b[ok]]=y[ok]
def _p(u,v):
    with np.errstate(invalid='ignore'):a=np.abs(_g[_a+u,_b+v]-_g[_a-u,_b-v])/2;b=np.fmax(np.abs(_g[_a+u,_b+v]-y),np.abs(_g[_a-u,_b-v]-y));return np.where(np.isnan(a),np.nan_to_num(b),a)
_s=np.hypot(_p(0,1),_p(1,0));tal=ok&(_s>.19)&(q['esc']==0);_m=np.zeros_like(_g);_m[_a[tal],_b[tal]]=1;_n=nd.uniform_filter(_m,3)[_a,_b]>.4 # un talus fait plusieurs mètres, une bordure non
ok&=~(tal&_n)&(q['vert']==0);print('cases retirées : talus',int((tal&_n).sum()),'pelouses',int((q['vert']>0).sum()))
P,co,y=P[ok],co[ok],y[ok];ix=(P[:,0]+440).astype(int);iy=(348-P[:,1]).astype(int);G=np.full((1480,790),-1);G[iy,ix]=np.arange(len(P));I=[];J=[];C=[]
for dx,dy in((1,0),(0,1),(1,1),(1,-1)):
    a=np.arange(len(P));X,Y=ix+dx,iy+dy;m=(X<790)&(Y>=0)&(Y<1480);b=np.full(len(P),-1);b[m]=G[Y[m],X[m]];m=(b>=0)&(np.abs(y-y[b])<.62)
    if dx and dy:m&=(G[iy,np.minimum(X,789)]>=0)&(G[np.clip(Y,0,1479),ix]>=0)
    a,b=a[m],b[m];c=np.hypot(dx,dy)*(co[a]+co[b])/2*(1+.8*np.abs(y[a]-y[b]));I+=[a,b];J+=[b,a];C+=[c,c]
S=coo_matrix((np.concatenate(C),(np.concatenate(I),np.concatenate(J))),shape=(len(P),)*2).tocsr()
n,l=connected_components(S,directed=False);gr=np.bincount(l);print('cases',len(P),'plus grande composante',gr.max(),'composantes > 400',int((gr>400).sum()))
# attrait : vitrines, terrasses, lieux connus
A=np.zeros((1480,790));loc=lambda d:np.c_[d[:,0]*cg+d[:,2]*sg,d[:,0]*sg-d[:,2]*cg]/k
CH=[];TB=[]
for d in('site/data/','site/data/gare/'):
    N=json.load(open(d+'avignon_inst.json'));B=np.fromfile(d+'avignon_inst.bin','<f4').reshape(-1,8);g=lambda n:B[N[n][0]:N[n][0]+N[n][1]];CH+=[g(n) for n in('chaise','chaise_fil','fauteuil') if n in N];TB+=[g(n) for n in('table','table_ronde','table_carree') if n in N]
    for n,w in(('vitrine',1.),('table',.35),('table_ronde',.5),('table_carree',.5)):
        if n not in N:continue
        p=loc(g(n));np.add.at(A,(np.clip((348-p[:,1]).astype(int),0,1479),np.clip((p[:,0]+440).astype(int),0,789)),w)
for q in json.load(open('site/data/lieux.json',encoding='utf8')):A[int(np.clip(348-q[2],0,1479)),int(np.clip(q[1]+440,0,789))]+=9
for a,b,w in((-37,-985,420),(-20,-988,260),(-72,-1010,420),(-68,-1040,420),(-66,-960,260),(-46,-370,500),(-32,-420,500),(-48,-480,500),(-36,-540,500),(-52,-600,500),(-40,-660,500),(-68,-760,400),(-50,-820,400),(16,-52,500),(-45,-266,25),(20,60,12)):A[int(348-b),int(a+440)]+=w
A=nd.gaussian_filter(A,9);w=A[iy,ix]+.00012;w=np.sqrt(w);w[gr[l]<300]=0;w[co>3]*=.05;p=w/w.sum();T=[]
SR=rng.choice(len(P),170,replace=False,p=p);D,pr=dijkstra(S,indices=SR,return_predecessors=True,limit=230);occ=np.zeros(len(P))
for a in range(len(SR)):
    m=np.isfinite(D[a])&(D[a]>55);v=w*m/(1+2*occ)
    if m.sum()<50:continue
    for b in rng.choice(len(P),min(5,int((v>0).sum())),replace=False,p=v/v.sum()):
        c=[b]
        while c[-1]!=SR[a]:c.append(pr[a,c[-1]])
        c=np.array(c[::-1]);c=c[min(rng.integers(0,16),max(0,len(c)-24)):]
        if len(c)<8:continue
        np.add.at(occ,c,1);q=np.c_[P[c],y[c]];s=np.c_[[nd.gaussian_filter1d(q[:,i],1.8 if i<2 else .7,mode='nearest') for i in range(3)]].T
        bad=G[(348-s[:,1]).astype(int),(s[:,0]+440).astype(int)]<0;s[bad]=q[bad];T.append(s)
L=[float(np.hypot(*np.diff(t[:,:2],axis=0).T).sum()) for t in T];print('trajets',len(T),'longueur %.0f m, moyenne %.0f'%(sum(L),np.mean(L)))
def simple(t,e=.07):
    d=np.zeros(len(t),bool);d[[0,-1]]=1;st=[(0,len(t)-1)]
    while st:
        a,b=st.pop()
        if b<=a+1:continue
        u=(np.arange(a+1,b)-a)/(b-a);r=np.linalg.norm((t[a+1:b]-(t[a]+(t[b]-t[a])*u[:,None]))*[1,1,1.4],axis=1);i=r.argmax()
        if r[i]>e:i+=a+1;d[i]=1;st+=[(a,i),(i,b)]
    return t[d]
bi=[];o=0;pt=[];ro=[]
def ajoute(X):
    global o
    v=np.c_[np.round(X[:,0]*25),np.round(X[:,1]*100),np.round(X[:,2]*25)].astype('<i2');bi.append(v.tobytes());r=[o,len(v)];o+=len(v);return r
for t in T:t=simple(t);h=tr(t[:,:2]);pt.append(ajoute(np.c_[h[:,0],t[:,2],h[:,1]]))
V=f32('vie_route').reshape(-1,3);i=0;bl=0;assert len(V)==sum(len(r['p']) for r in j['R'])
for r in j['R']:
    n=len(r['p']);X=V[i:i+n].copy();i+=n;m=X[:,1]<-90;bl+=int(m.sum());lab,c=nd.label(m)
    if c and np.bincount(lab)[1:].max()>12:print('écarté : gêne continue de',np.bincount(lab)[1:].max()*2,'m');continue
    if m.any():X[m,1]=np.interp(np.flatnonzero(m),np.flatnonzero(~m),X[~m,1])
    X[:,1]=nd.gaussian_filter1d(X[:,1],1.);ro.append(ajoute(X)+[[int(v*10) for v in r['v'][::3]]])
print('itinéraires gardés',len(ro),'/',len(j['R']),'points gênés',bl)
K=f32('vie_parc').reshape(-1,9);K=K[K[:,1]>-90];pk=[]
_q=np.c_[K[:,0]*cg+K[:,2]*sg,K[:,0]*sg-K[:,2]*cg]/k;import shapely as _s;_pl=_s.union_all([_s.Polygon(np.array(p)-[50,742]).buffer(2) for p in([(149.5,-5.),(158.,-4.),(166.,-14.),(178.,-33.),(183.5,-41.),(178.5,-46.),(171.,-52.),(176.,-80.),(180.,-91.),(165.,-92.),(168.8,-124.),(148.,-126.),(141.,-124.),(142.,-108.),(144.,-90.),(147.,-66.),(151.5,-40.)],[(4,-47),(92,-55),(92,25),(41,24),(16,5),(6,-2)],[(259,108),(268,106),(274,124),(262,127)])]);_m=~_s.contains_xy(_pl,_q);print('véhicules retirés des places piétonnes',int((~_m).sum()));K=K[_m]
for c in K:
    u=c[6:9]-c[3:6];s=1 if rng.random()<.5 else -1;u=u*s;pk+=[round(float(c[0]),2),round(float((c[1]+c[4]+c[7])/3),2),round(float(c[2]),2),round(float(np.arctan2(u[0],u[2])),3),round(float(np.arctan2(u[1],np.hypot(u[0],u[2]))),3)]
as_=[];C_=np.concatenate(CH);T_=np.concatenate(TB)
for t in T_:
    d=np.hypot(C_[:,0]-t[0],C_[:,2]-t[2]);v=np.flatnonzero((d<1.)&(d>.2)&(np.abs(C_[:,1]-t[1])<.5))
    if len(v)==0 or rng.random()>.55:continue
    for c in v[:4]:
        if rng.random()<.8:as_+=[round(float(C_[c,0]),2),round(float(C_[c,1]),2),round(float(C_[c,2]),2),round(float(np.arctan2(t[0]-C_[c,0],t[2]-C_[c,2])),2)]
open('site/data/vie.bin','wb').write(b''.join(bi));json.dump(dict(pieds=pt,routes=ro,parc=pk,assis=as_),open('site/data/vie.json','w'),separators=(',',':'))
print('stationnées',len(pk)//5,'assis',len(as_)//4,{f:os.path.getsize('site/data/'+f)//1024 for f in('vie.json','vie.bin')})
