"""Découpe les deux modèles en dalles d'environ 100 m, chargées au fil du chemin.
-> site/data[/gare]/pieces.glb (matières et objets répétés), site/data/dalles/<secteur>_<i>_<j>.bin, site/data/dalles/index.json"""
import struct,json,gzip,sys,os,numpy as np
from concurrent.futures import ThreadPoolExecutor
S=sys.argv[1] if len(sys.argv)>1 else 'site/data';D='site/data';R=json.load(open('site/data/repere.json'));cg,sg,k=np.cos(R['g']),np.sin(R['g']),R['k']
GR=[(-350.,-350.,100.,7),(-442.,-1134.,98.,8),(342.,-742.,98.,8),(-1134.,-442.,98.,8),(342.,-1526.,98.,8),(1126.,-742.,98.,8),(-1226.,-1226.,98.,8),(-350.,350.,98.,8),(-1134.,342.,98.,8),(342.,42.,98.,8)];CT={5126:'f4',5120:'i1',5121:'u1',5123:'u2',5125:'u4'};NC={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}
os.makedirs(D+'/dalles',exist_ok=True)
def ecrit(P):
    out=[];meta=[];o=0
    def met(a,delta=True):
        nonlocal o
        a=np.asarray(a);w=a.dtype.itemsize;b=a.reshape(len(a),-1)
        if delta:b=np.diff(b,axis=0,prepend=np.zeros((1,b.shape[1]),b.dtype)).astype(b.dtype)
        x=b.T.copy().view('u1').reshape(-1,w).T.tobytes() if w>1 else b.T.tobytes();out.append(x);r=[a.dtype.str[1:],b.shape[1],len(b),o];o+=len(x);return r
    for mi,ix,A in P:
        u,q=np.unique(ix,return_index=True);r=u[np.argsort(q)];m=np.empty(r.max()+1,'i4');m[r]=np.arange(len(r));ix=m[ix];d={'m':mi}
        p=A['POSITION'][r].astype('f8');a,b=p.min(0),p.max(0);e=np.maximum(b-a,1e-3);d['b']=[*a.round(4).tolist(),*e.round(5).tolist()];d['P']=met(np.round((p-d['b'][:3])/d['b'][3:]*65535).clip(0,65535).astype('u2').astype('i2'))
        if 'TEXCOORD_0' in A:d['U']=met(np.round(A['TEXCOORD_0'][r]*16384).astype('i4'))
        if 'NORMAL' in A:d['N']=met(A['NORMAL'][r])
        if 'COLOR_0' in A:d['C']=met(A['COLOR_0'][r])
        d['I']=met(ix.astype('i4'));meta.append(d)
    j=json.dumps(meta,separators=(',',':')).encode();return gzip.compress(struct.pack('<I',len(j))+j+b''.join(out),9)
SUB=('','gare/','est/','ouest/','sudest/','lyon/','sudouest/','ile/','villeneuve/','ligne/');OF=[(0,0),(-50,-742),(734,-350),(-742,-50),(734,-1134),(1518,-350),(-834,-834),(42,742),(-742,734),(734,434)];SEC=[int(x) for x in sys.argv[2].split(',')] if len(sys.argv)>2 else list(range(10))
index=[d for d in(json.load(open(D+'/dalles/index.json')) if len(SEC)<10 else []) if d['s'] not in SEC]
def interieurs(s):
    p=SUB[s]+'data/interieurs.json'
    return [dict(o,p=np.array(o['p'])+OF[s],c=[o['c'][0]+OF[s][0],o['c'][1]+OF[s][1]]) for o in json.load(open(p))] if os.path.exists(p) else []
def dedans(P,x,y):
    k=np.zeros(len(x),bool)
    for (a,b),(c,d) in zip(P,np.roll(P,-1,0)):k^=((b>y)!=(d>y))&(x<(c-a)*(y-b)/(d-b+1e-12)+a)
    return k
def coupe_eau(X,ix,x0,y0,pas,N):
    """les grands triangles du fleuve sont recoupés sur la grille : chaque dalle porte exactement l'eau qu'elle couvre"""
    cles=sorted(X);n=[X[c].shape[1] for c in cles];ty=[X[c].dtype for c in cles];Y=np.concatenate([X[c].astype('f8') for c in cles],1);i0=sum(n[:cles.index('POSITION')]);co=lambda v:((v[i0]*cg+v[i0+2]*sg)/k,(v[i0]*sg-v[i0+2]*cg)/k)
    L=[[Y[i] for i in f] for f in ix]
    for axe,o in((0,x0),(1,y0)):
        for l in o+pas*np.arange(1,N):
            R_=[]
            for P in L:
                h=[co(v)[axe]-l for v in P]
                if min(h)>=-1e-4 or max(h)<=1e-4:R_.append(P);continue
                I,O=[],[]
                for e in range(len(P)):
                    a,b,ha,hb=P[e],P[(e+1)%len(P)],h[e],h[(e+1)%len(P)];(I if ha>=0 else O).append(a)
                    if (ha>=0)!=(hb>=0):c=a+(b-a)*(ha/(ha-hb));I.append(c);O.append(c)
                R_+=[q for q in(I,O) if len(q)>2]
            L=R_
    T_=np.array([[q[0],q[e],q[e+1]] for q in L for e in range(1,len(q)-1)]).reshape(-1,Y.shape[1]);u,m=np.unique(T_.round(4),axis=0,return_inverse=True);o=0;Z={}
    for c,w,t in zip(cles,n,ty):v=u[:,o:o+w];Z[c]=(v.round() if t.kind in 'iu' else v).astype(t);o+=w
    F=m.reshape(-1,3);return Z,F[(F[:,0]!=F[:,1])&(F[:,1]!=F[:,2])&(F[:,0]!=F[:,2])].astype(ix.dtype)
for s in SEC:
    sub=SUB[s];IN=interieurs(s)
    b=open(f'{S}/{sub}avignon.glb','rb').read();n=struct.unpack('<I',b[12:16])[0];j=json.loads(b[20:20+n]);B=20+n+8;A=j['accessors'];bv=j['bufferViews'];x0,y0,pas,N=GR[s];T={}
    def lis(i):
        a=A[i];v=bv[a['bufferView']];t=np.dtype(CT[a['componentType']]);c=NC[a['type']];o=B+v.get('byteOffset',0)+a.get('byteOffset',0);st=v.get('byteStride') or t.itemsize*c
        if st==t.itemsize*c:return np.frombuffer(b,t,a['count']*c,o).reshape(-1,c)
        return np.ndarray((a['count'],c),t,b,o,(st,t.itemsize))
    garde=[]
    for q in j['nodes']:
        if q['name'].startswith('p_'):garde.append(q);continue
        for p in j['meshes'][q['mesh']]['primitives']:
            X={c:np.array(lis(i)) for c,i in p['attributes'].items()};ix=lis(p['indices']).ravel().reshape(-1,3)
            if j['materials'][p['material']]['name']=='eau':X,ix=coupe_eau(X,ix,x0,y0,pas,N)
            c=X['POSITION'][ix].mean(1);x=(c[:,0]*cg+c[:,2]*sg)/k;y=(c[:,0]*sg-c[:,2]*cg)/k
            for o in IN: # la toiture générale passe au-dessus du plafond de la cage d'escalier
                if o['n']=='escalier' and not j['materials'][p['material']]['name'].startswith('hall_'):
                    X['POSITION']=V=X['POSITION'].copy();vx=(V[:,0]*cg+V[:,2]*sg)/k;vy=(V[:,0]*sg-V[:,2]*cg)/k;c_=o['p'].mean(0);u_=np.zeros(len(V),bool)
                    m_=dedans(c_+(o['p']-c_)*1.36,vx,vy)&(V[:,1]+R['alt']>o['z'][0]+4.)&(V[:,1]+R['alt']<o['z'][1]+.05);V[m_,1]=o['z'][1]+.05-R['alt']
                    from shapely.geometry import Polygon as _P;g_=_P(o['p']).buffer(.35);b_=g_.bounds;tx=vx[ix];ty=vy[ix];za=V[ix][:,:,1]+R['alt'] # triangles à cheval : sommets dehors, surface dedans
                    for f_ in np.where((tx.max(1)>b_[0])&(tx.min(1)<b_[2])&(ty.max(1)>b_[1])&(ty.min(1)<b_[3])&(za.min(1)>o['z'][0]+4.)&(za.min(1)<o['z'][1]+.05))[0]:
                        q_=_P(np.c_[tx[f_],ty[f_]])
                        if q_.area>1e-6 and q_.intersects(g_):V[ix[f_],1]=np.maximum(V[ix[f_],1],o['z'][1]+.05-R['alt'])
                    c=V[ix].mean(1)
            t=np.clip((x-x0)//pas,0,N-1).astype(int)*N+np.clip((y-y0)//pas,0,N-1).astype(int)
            if s==2 and j['materials'][p['material']]['name'] in('sol','trottoir'):
                q3=X['POSITION'][ix];xm=((q3[:,:,0]*cg+q3[:,:,2]*sg)/k).max(1);ok=~(((xm<346.)&(y>-346))|((xm<np.where(y>-357,333.,341.))&(y<=-346)));mn_=((X['POSITION'][:,0]*cg+X['POSITION'][:,2]*sg)/k)<352.6;X['POSITION']=X['POSITION'].copy();X['POSITION'][mn_,1]-=np.asarray(.03,X['POSITION'].dtype) if X['POSITION'].dtype.kind=='f' else 0;ix,x,y,t=ix[ok],x[ok],y[ok],t[ok];c=c[ok]
            if s==3 and j['materials'][p['material']]['name'] in('sol','trottoir'): # le coin sud-est appartient au secteur de la gare
                q3=X['POSITION'][ix];xm=((q3[:,:,0]*cg+q3[:,:,2]*sg)/k).min(1);ym=((q3[:,:,0]*sg-q3[:,:,2]*cg)/k).max(1);ok=~((xm>-443.)&(ym<-349.));ix,x,y,t=ix[ok],x[ok],y[ok],t[ok];c=c[ok]
            if s==9: # le coin nord-ouest appartient au carré de l'île, la lisière ouest au centre
                q3=X['POSITION'][ix];xm=((q3[:,:,0]*cg+q3[:,:,2]*sg)/k).max(1);ym=((q3[:,:,0]*sg-q3[:,:,2]*cg)/k).min(1);so=j['materials'][p['material']]['name'] in('sol','trottoir');ok=~((x<434.)&(y>350.)) if not so else ~(((xm<434.5)&(ym>349.5))|((xm<346.)&(y<351.)));ix,x,y,t=ix[ok],x[ok],y[ok],t[ok];c=c[ok]
            for n_,o in enumerate(IN):t[dedans(o['p'],x,y)&(c[:,1]+R['alt']>o['z'][0])&(c[:,1]+R['alt']<o['z'][1])]=10000+n_
            for u in np.unique(t):T.setdefault(int(u),{}).setdefault(p['material'],[]).append((ix[t==u],X))
    def fais(u):
        P=[]
        for mi,l in sorted(T[u].items()):
            K={}
            for ix,X in l:K.setdefault(tuple(sorted(X)),[]).append((ix,X))
            for kk,g in K.items():
                o=0;I=[];Y={c:[] for c in kk}
                for ix,X in g:
                    r,m=np.unique(ix.ravel(),return_inverse=True);I.append(m.ravel()+o);o+=len(r)
                    for c in kk:Y[c].append(X[c][r])
                P.append((mi,np.concatenate(I),{c:np.concatenate(v) for c,v in Y.items()}))
        d=ecrit(P);ns=dict(o=len(d),f=int(sum(len(i)//3 for _,i,_ in P)),p=len(P));nom=f'{s}_{u//N}_{u%N}' if u<10000 else f'{s}_{IN[u-10000]["n"]}';open(f'{D}/dalles/{nom}.bin','wb').write(d)
        if u>=10000:o=IN[u-10000];return dict(n=nom,s=s,x=round(o['c'][0],1),y=round(o['c'][1],1),t=16,r=o['r'],**ns)
        return dict(n=nom,s=s,x=x0+(u//N+.5)*pas,y=y0+(u%N+.5)*pas,t=pas,o=len(d),f=int(sum(len(i)//3 for _,i,_ in P)),p=len(P))
    with ThreadPoolExecutor(8) as e:L=list(e.map(fais,sorted(T)))
    index+=L
    # pièces répétées et matières
    M=[j['meshes'][q['mesh']] for q in garde];w={};wa={};data=bytearray();nb=[];na=[]
    for q,m in zip(garde,M):
        q['mesh']=len(w);w[id(m)]=1
        for p in m['primitives']:
            for d,c in [(p['attributes'],c) for c in p['attributes']]+[(p,'indices')]:
                i=d[c]
                if i not in wa:
                    a=dict(A[i]);r=lis(i);st=-r.dtype.itemsize*r.shape[1]%4;by=r.tobytes() if not st or c=='indices' else np.pad(r.view('u1').reshape(len(r),-1),((0,0),(0,st))).tobytes();
                    while len(data)%4:data.append(0)
                    v=dict(buffer=0,byteOffset=len(data),byteLength=len(by),target=34963 if c=='indices' else 34962)
                    if st and c!='indices':v['byteStride']=r.dtype.itemsize*r.shape[1]+st
                    data+=by;a.update(bufferView=len(nb));a.pop('byteOffset',0);nb.append(v);wa[i]=len(na);na.append(a)
                d[c]=wa[i]
    while len(data)%4:data.append(0)
    j.update(meshes=M,nodes=garde,accessors=na,bufferViews=nb,buffers=[dict(byteLength=len(data))]);j['scenes']=[dict(nodes=list(range(len(garde))))];t=json.dumps(j,separators=(',',':')).encode();t+=b' '*(-len(t)%4)
    open(f'{D}/{sub}pieces.glb','wb').write(struct.pack('<4sII',b'glTF',2,28+len(t)+len(data))+struct.pack('<I4s',len(t),b'JSON')+t+struct.pack('<I4s',len(data),b'BIN\0')+data)
    print(sub or '/',len(L),'dalles',round(sum(l['o'] for l in L)/1e6,1),'Mo, max',max(l['o'] for l in L)//1000,'ko, triangles max',max(l['f'] for l in L),'total',sum(l['f'] for l in L),'morceaux max',max(l['p'] for l in L),'; pièces',len(data)//1000,'ko')
index.sort(key=lambda d:('r' in d,d['s']));json.dump(index,open(D+'/dalles/index.json','w'),separators=(',',':'))
