"""Reporte les corrections de bosses.py dans la visite déjà construite : dalles (sol, trottoirs, pieds de murs), objets répétés, arbres, lampadaires, voitures, clients assis et trajets.
usage : bosses_dalles.py [écrire]   lit v/bo/c_<secteur>.npz ; sauvegarde les fichiers touchés dans Z:/Avignon_travail/avant_bosses"""
import sys,os,json,gzip,struct,shutil,numpy as np
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0,'src');from tin import Tin
ECR='écrire' in sys.argv;D='site/data';SAUV='Z:/Avignon_travail/avant_bosses';R=json.load(open(D+'/repere.json'));cg,sg,K,ALT=np.cos(R['g']),np.sin(R['g']),R['k'],R['alt']
NS=('centre','gare','est','ouest','sudest','lyon','sudouest','ile','villeneuve','ligne');OF=[(0,0),(-50,-742),(734,-350),(-742,-50),(734,-1134),(1518,-350),(-834,-834),(42,742),(-742,734),(734,434)]
assert not os.path.exists(SAUV+'/fait') or not ECR,'déjà reporté'
plan=lambda X,Z:((X*cg+Z*sg)/K,(X*sg-Z*cg)/K)
class Sec:
    def __init__(s,i):
        z=np.load(f'v/bo/c_{NS[i]}.npz');s.o=OF[i];v0,v1,f=z['v0'],z['v1'],z['f'];m=(np.abs(v1[:,2]-v0[:,2])>1e-4)[f].any(1);a=v0[f];s.ok=m.any();m2=m.copy()
        # triangles touchés, et leur voisinage pour les normales
        from scipy.spatial import cKDTree
        c=a[:,:,:2].mean(1);s.t=cKDTree(c[m]);m2=np.isfinite(s.t.query(c,distance_upper_bound=12.)[0])|m;s.A=Tin(v0,f[m2]);s.B=Tin(v1,f[m2]);s.T=Tin(v0,f[m])
    def ou(s,x,y):
        """indices des points posés sur un triangle modifié"""
        x,y=x-s.o[0],y-s.o[1];k=np.where(np.isfinite(s.t.query(np.c_[x,y],distance_upper_bound=12.)[0]))[0]
        if not len(k):return k,x,y,k,k
        z0=s.T(x[k],y[k]).filled(np.nan);q=np.isfinite(z0);k=k[q];a=s.A(x[k],y[k]).filled(np.nan);b=s.B(x[k],y[k]).filled(np.nan);q=np.isfinite(a)&np.isfinite(b);return k[q],x[k[q]],y[k[q]],a[q],b[q]
SE=[Sec(i) for i in range(10)]
def lit(u,o0,r):
    t,c,n,o=r;t=np.dtype('<'+t);w=t.itemsize;a=np.frombuffer(u,'u1',n*c*w,o0+o).reshape(w,-1).T.copy().view(t).reshape(c,n);return np.cumsum(a,1,dtype=t).T
def code(a):
    a=np.ascontiguousarray(a);w=a.dtype.itemsize;b=np.diff(a,axis=0,prepend=np.zeros((1,a.shape[1]),a.dtype)).astype(a.dtype);x=b.T.copy();return x.view('u1').reshape(-1,w).T.tobytes() if w>1 else x.tobytes()
PORTE=__import__('re').compile('porte_|cad_pp|cad_pm|cad_ep|vitrine|vitre_b');OUV={}
def ouvertures(i):
    """baies de plain-pied restées en l'air : (indice, x, y, demi-largeur, ancien bas, nouveau bas), dans le plan de la ville"""
    b='/' if i==0 else f'/{NS[i]}/';a=np.fromfile(D+b+'avignon_inst.bin','<f4').reshape(-1,8).astype(float);ix=json.load(open(D+b+'avignon_inst.json'));s=SE[i];O=[]
    if not s.ok:return O
    for m,(o,c) in ix.items():
        if not PORTE.match(m):continue
        w=a[o:o+c];l=np.clip(w[:,4],.6,4)/2;ux,uz=np.cos(w[:,3]),-np.sin(w[:,3]);Z=np.full((3,c),np.nan);A=Z.copy()
        for j,t in enumerate((-.9,0,.9)):
            x,y=plan(w[:,0]+ux*l*t,w[:,2]+uz*l*t);k,_,_,za,zb=s.ou(x,y)
            if len(k):A[j,k]=za;Z[j,k]=zb
        q=np.where(np.isfinite(Z).any(0))[0];x,y=plan(w[:,0],w[:,2])
        for k in q:
            h=w[k,1]+ALT;r=h-A[:,k];j=np.nanargmin(np.abs(r));z=float(np.nanmin(Z[:,k]))-.03
            if -.4<r[j]<.9 and h>z+.08 and np.nanmax(A[:,k]-Z[:,k])>.05:O.append((o+k,x[k],y[k],l[k],h,z))
    return O
for i in range(10):OUV[i]=np.array(ouvertures(i)).reshape(-1,6)
print('baies allongées',{NS[i]:len(OUV[i]) for i in OUV if len(OUV[i])})
MAT={};ST={}
for i,n in enumerate(NS):
    b=open(D+('/' if i==0 else f'/{n}/')+'pieces.glb','rb').read();l=struct.unpack('<I',b[12:16])[0];MAT[i]=[m['name'] for m in json.loads(b[20:20+l])['materials']]
def dalle(d):
    s=SE[d['s']]
    if not s.ok or 'r' in d:return None
    t=d['t']/2+14;C=s.t.data+s.o
    if not ((np.abs(C[:,0]-d['x'])<t)&(np.abs(C[:,1]-d['y'])<t)).any():return None
    p=f"{D}/dalles/{d['n']}.bin";u=gzip.open(p).read();n=struct.unpack('<I',u[:4])[0];J=json.loads(u[4:4+n]);o=4+n;corps=bytearray(u[o:]);ch={}
    for m in J:
        nom=MAT[d['s']][m['m']]
        if nom in('eau','feuille','tronc'):continue
        q=lit(u,o,m['P']).view('u2').astype('f8');B=np.array(m['b']);P=B[:3]+q/65535*B[3:];x,y=plan(P[:,0],P[:,2]);k,xl,yl,z0,z1=s.ou(x,y)
        if not len(k):continue
        h=P[k,1]/K+ALT;h=P[k,1]+ALT;rel=h-z0;dz=z1-z0;sol=nom in('sol','trottoir');g=(np.abs(rel)<.7) if sol else (rel>-.35)&(rel<.35)&(h>z1+.06);g&=np.abs(dz)>.005
        if not sol and len(OUV[d['s']]): # le bas de la baie, dans le mur, suit exactement la porte
            W=OUV[d['s']];xc,yc=x[k],y[k]
            for _,xo,yo,l,h0,h1 in W:
                e=np.where((np.hypot(xc-xo,yc-yo)<l+.22)&(np.abs(h-h0)<.13))[0]
                dz[e]=h1-h[e];g[e]=True
        if g.any():ch[nom]=ch.get(nom,0)+int(g.sum());P[k[g],1]+=dz[g]
        if 'N' in m and sol:
            N=lit(u,o,m['N']).copy();e=.4;up=(N[k,1]>70)&(np.abs(rel)<.7)
            if up.any():
                a,b=xl[up],yl[up];v=[s.B(a+i,b+j).filled(np.nan) for i,j in((-e,0),(e,0),(0,-e),(0,e))];w=[s.A(a+i,b+j).filled(np.nan) for i,j in((-e,0),(e,0),(0,-e),(0,e))]
                gx,gy=(v[1]-v[0])/(2*e),(v[3]-v[2])/(2*e);nx,ny=-gx,-gy;L=np.sqrt(nx*nx+ny*ny+1);M=np.c_[nx*cg+ny*sg,np.ones(len(nx)),nx*sg-ny*cg]/L[:,None];ok=np.isfinite(M).all(1)&(np.nanmax(np.abs(np.array(v)-np.array(w)),0)>.01);N[k[up][ok]]=np.round(M[ok]*127).astype('i1');b_=code(N);corps[m['N'][3]:m['N'][3]+len(b_)]=b_
        if g.any():
            lo,hi=P.min(0),P.max(0);e_=np.maximum(hi-lo,1e-3);B[1]=round(float(lo[1]),4);B[4]=round(float(e_[1]),5);m['b']=B.tolist();q[:,1]=np.round((P[:,1]-B[1])/B[4]*65535).clip(0,65535);b_=code(q.round().astype('u2').astype('i2'));corps[m['P'][3]:m['P'][3]+len(b_)]=b_
    if not ch:return None
    j=json.dumps(J,separators=(',',':')).encode();r=gzip.compress(struct.pack('<I',len(j))+j+bytes(corps),9);return d,p,r,ch
IX=json.load(open(D+'/dalles/index.json'))
with ThreadPoolExecutor(6) as e:RE=[r for r in e.map(dalle,IX) if r]
tot={}
for d,p,r,ch in RE:
    for a,b in ch.items():tot[a]=tot.get(a,0)+b
print('dalles',len(RE),'sommets',tot)
S={} # fichiers à écrire
for d,p,r,ch in RE:S[p]=r;d['o']=len(r)
S[D+'/dalles/index.json']=json.dumps(IX,separators=(',',':')).encode()
def bouge(X,Y,Z,s=None,tol=.5):
    """écart de hauteur des points posés sur un sol modifié (coordonnées de la page)"""
    dy=np.zeros(len(X));x,y=plan(X,Z)
    for q in SE if s is None else [s]:
        if not q.ok:continue
        k,_,_,a,b=q.ou(x,y)
        if len(k):h=Y[k]+ALT;g=np.abs(h-a)<tol;dy[k[g]]=np.where(h>=a,b-a,np.minimum(0,np.maximum(b-a,b-.03-h)))[g] # jamais plus bas que le sol corrigé
    dy[np.abs(dy)<.02]=0;return dy
for i,n in enumerate(NS):
    b='/' if i==0 else f'/{n}/';p=D+b+'avignon_inst.bin';a=np.fromfile(p,'<f4').reshape(-1,8);ix=json.load(open(p[:-3]+'json'));dy=bouge(a[:,0].astype(float),a[:,1].astype(float),a[:,2].astype(float),SE[i],.4)
    if dy.any() or len(OUV[i]):
        nb={m:int((dy[o:o+c]!=0).sum()) for m,(o,c) in ix.items() if (dy[o:o+c]!=0).any()};
        for m,(o,c) in ix.items(): # descentes et jambages : le haut ne bouge pas
            if not __import__('re').match('tuyau|bloc|volet|grille',m) and not PORTE.match(m):continue
            w=a[o:o+c];e=dy[o:o+c];g=(e!=0)&(w[:,6]>.6)
            if PORTE.match(m):g[:]=False;e[:]=0
            w[:,6]-=np.where(g,e,0);w[:,1]+=np.where(g,e,0);e[g]=0
        for k,_,_,_,h0,h1 in OUV[i]:k=int(k);a[k,6]+=h0-h1;a[k,1]-=h0-h1 # porte, cadre et vitre : le haut reste dans la baie
        a[:,1]+=dy;S[p]=a.astype('<f4').tobytes();print(n,'objets',nb)
    p=D+b+'arbres.json';A=json.load(open(p));X=np.array([w[:3] for w in A],float);dy=bouge(X[:,0],X[:,1],X[:,2],None,1.)
    if dy.any():
        for w,q in zip(A,dy):
            if q:w[1]=round(w[1]+q,2)
        S[p]=json.dumps(A,separators=(',',':')).encode();print(n,'arbres',int((dy!=0).sum()))
p=D+'/lampes.json';A=np.array(json.load(open(p))).reshape(-1,5);dy=bouge(A[:,0]/10,A[:,1]/100,A[:,2]/10)
if dy.any():A[:,1]+=np.round(dy*100).astype(int);S[p]=json.dumps(A.ravel().tolist(),separators=(',',':')).encode()
print('lampadaires',int((dy!=0).sum()))
p=D+'/vie.json';J=json.load(open(p,encoding='utf8'));n_={}
for c,w in(('parc',5),('assis',4)):
    A=np.array(J[c],float).reshape(-1,w);dy=bouge(A[:,0],A[:,1],A[:,2],None,.6);n_[c]=int((dy!=0).sum())
    for i in np.where(dy)[0]:J[c][i*w+1]=round(J[c][i*w+1]+dy[i],2)
Q=np.fromfile(D+'/vie.bin','<i2').reshape(-1,3).copy();OR=np.zeros((len(Q),2))
for r in J['pieds']+J['routes']:
    if not isinstance(r[-1],list) and len(r)>3:OR[r[0]:r[0]+r[1]]=r[-2:]
dy=bouge(Q[:,0]/25+OR[:,0],Q[:,1]/100,Q[:,2]/25+OR[:,1]);n_['trajets']=int((dy!=0).sum());Q[:,1]+=np.round(dy*100).astype('i2')
if n_['parc']+n_['assis']:S[p]=json.dumps(J,separators=(',',':'),ensure_ascii=False).encode()
if n_['trajets']:S[D+'/vie.bin']=Q.astype('<i2').tobytes()
print(n_,'fichiers',len(S),sum(map(len,S.values()))//1000,'ko')
if ECR:
    for p in S:q=SAUV+'/'+p;os.makedirs(os.path.dirname(q),exist_ok=True);shutil.copy2(p,q)
    for p,b in S.items():open(p,'wb').write(b)
    open(SAUV+'/fait','w').write('\n'.join(S));print('écrit')
