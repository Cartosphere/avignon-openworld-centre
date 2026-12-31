"""scene.pkl -> GLB. usage: export.py sortie.glb owf|visite"""
import sys,pickle,numpy as np,cv2,json,struct
from pyproj import Transformer
sys.path.insert(0,'src')
out,mode=sys.argv[1:3];S=pickle.load(open('data/scene_%s.pkl'%('owf' if mode=='owf' else 'vis'),'rb'));M=S['m'];OW=mode=='owf'
# repère : origine = centre du carré, axe est/nord vrais (convergence des méridiens)
T=Transformer.from_crs(2154,4326,always_xy=True);lon,lat=T.transform(845000,6318600);ln,la=T.transform(845000,6318700);R0=6378137.;g=np.arctan2((ln-lon)*np.cos(np.radians(lat))*1.0,(la-lat)*(1-0.0066943*(1)/(1-.0066943*np.sin(np.radians(lat))**2)*1) if False else (la-lat));mlat=111132.95-559.85*np.cos(2*np.radians(lat));mlon=111412.88*np.cos(np.radians(lat))-93.5*np.cos(3*np.radians(lat));e=(ln-lon)*mlon;n=(la-lat)*mlat;k=np.hypot(e,n)/100;g=np.arctan2(e,n);cg,sg=np.cos(g),np.sin(g);ALT=20.
print('origine',round(lat,7),round(lon,7),'convergence',np.degrees(g).round(3),'échelle',round(k,6))
def tf(P):x,y=(P[:,0]+1518)*k,(P[:,1]-350)*k;return np.c_[x*cg+y*sg,P[:,2]-ALT,-(-x*sg+y*cg)]
from PIL import Image;import io
def jpg(p,w,q=82):
    a=Image.open(p).convert('RGB') if isinstance(p,str) else Image.fromarray(p)
    if a.width>w:a=a.resize((w,int(a.height*w/a.width)),Image.LANCZOS)
    b=io.BytesIO();a.save(b,'JPEG',quality=q,subsampling=2 if q<88 else 0,optimize=True);return b.getvalue()
def ortho():
    return np.asarray(Image.open('data/tex/ortho2.png').convert('RGB'))
G=dict(asset=dict(version='2.0',generator='avignon-openworld'),scene=0,scenes=[dict(nodes=[])],nodes=[],meshes=[],materials=[],textures=[],images=[],samplers=[dict(magFilter=9729,minFilter=9987,wrapS=10497,wrapT=10497),dict(magFilter=9729,minFilter=9987,wrapS=33071,wrapT=33071)],accessors=[],bufferViews=[],buffers=[]);buf=bytearray();ext=set()
def bv(b,t=None,stride=None):
    while len(buf)%4:buf.append(0)
    d=dict(buffer=0,byteOffset=len(buf),byteLength=len(b))
    if t:d['target']=t
    if stride:d['byteStride']=stride
    buf.extend(b);G['bufferViews'].append(d);return len(G['bufferViews'])-1
def acc(a,ct,ty,mm=False,norm=False,t=34962,stride=None):
    d=dict(bufferView=bv(a.tobytes(),t,stride),componentType=ct,count=len(a),type=ty)
    if norm:d['normalized']=True
    if mm:d['min'],d['max']=[float(v) for v in a[:,:3].min(0)],[float(v) for v in a[:,:3].max(0)]
    G['accessors'].append(d);return len(G['accessors'])-1
def tex(b,rep=True):
    G['images'].append(dict(bufferView=bv(b),mimeType='image/jpeg'));G['textures'].append(dict(source=len(G['images'])-1,sampler=0 if rep else 1));return len(G['textures'])-1
MT={};TD={};ORT=None;s2=1 if OW else 2
def mat(m):
    d=dict(name=m,pbrMetallicRoughness=dict(metallicFactor=0,roughnessFactor=.95));p=d['pbrMetallicRoughness'];t=lambda b,rep=True:dict(index=tex(b,rep))
    if m=='toit':G['materials'].append(dict(G['materials'][[q['name'] for q in G['materials']].index('sol')],name='toit'));return len(G['materials'])-1
    if m=='sol':p['baseColorTexture']=t(jpg(ortho(),2200 if OW else 3940,62 if OW else 88),False)
    elif m in TU: # tuile éclaircie : la teinte vient de l'orthophoto (couleurs de sommets)
        n_=m.split('_')[1];b_=np.asarray(Image.open(f'data/tex/sol_{n_}.png').convert('RGB')).astype(float)/255;b_=b_/b_.mean((0,1))*.70;p['baseColorTexture']=t(jpg((b_.clip(0,1)*255).astype('u1'),512,74)) if n_ not in TD else dict(index=TD[n_][0]);nt=TD[n_][1] if n_ in TD else tex(jpg(f'data/tex/sol_{n_}_n.png',512,70));d['normalTexture']=dict(index=nt,scale=.8);TD[n_]=(p['baseColorTexture']['index'],nt)
    elif m in('pierre','rempart','tuile','enduit','taille'):
        p['baseColorTexture']=t(jpg(f'data/tex/{m}.png',512 if OW else 2048,70 if OW else 86));
        if not OW or m=='pierre':d['normalTexture']=t(jpg(f'data/tex/{m}_n.png',512 if OW else 1024,72 if OW else 88));d['normalTexture']['scale']=.8
    elif m.startswith('proc'):p['baseColorTexture']=t(jpg(f'data/tex/{m}.png',384*s2,78))
    elif m.startswith('fac'):p['baseColorTexture']=t(jpg(f'data/fac/{"owf" if OW else "vis"}_{m[3:]}.png',8192,72 if OW else 86),False)
    elif m.startswith('relief'):p['baseColorTexture']=t(jpg(f'data/tex/{m}.png',1024 if OW else 4096,80),False);d['normalTexture']=t(jpg(f'data/tex/{m}_n.png',1024 if OW else 4096,80),False)
    elif m=='or':p.update(baseColorFactor=[1,.72,.25,1],metallicFactor=1,roughnessFactor=.28)
    elif m in('eau','bassin'):p.update(baseColorFactor=[.10,.17,.15,1],roughnessFactor=.08,metallicFactor=.1)
    elif m=='sombre':p.update(baseColorFactor=[.035,.032,.03,1])
    elif m=='tronc':p.update(baseColorFactor=[.16,.12,.085,1])
    elif m=='mobilier':d['doubleSided']=False;p['roughnessFactor']=.7
    elif m=='feuille':pass
    elif m=='bronze':p.update(metallicFactor=.35,roughnessFactor=.42)
    elif m=='statue':p['roughnessFactor']=.72
    G['materials'].append(d);return len(G['materials'])-1
def lisse(V,F):
    n=np.zeros_like(V);f=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]])
    for i in range(3):np.add.at(n,F[:,i],f)
    return n/np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-9)
tot=0;QP=1/80. if max(np.abs(v[0][:,:2]).max() for v in M.values())<405 else 1/68.;BUD=dict(sol=.38,feuille=.85,tuile=.75) if len(M['feuille'][1])<60000 else dict(sol=.22,feuille=.42,tuile=.0)
RED=dict(pierre=.45,taille=.5)
if OW:ext.add('KHR_mesh_quantization')
TU=dict(sol_pave=2.4,sol_dalle=3.6,sol_calade=2.2,trot_dalle=3.6)
def soude(V,F,C,red,agg=2):
    """simplification d'un maillage plan par plan ; les UV pierre se recalculent depuis la position"""
    import fast_simplification as fs;from scipy.spatial import cKDTree
    q,i,j=np.unique(np.round(V,3),axis=0,return_index=True,return_inverse=True);f=j.ravel()[F];f=f[(f[:,0]!=f[:,1])&(f[:,1]!=f[:,2])&(f[:,0]!=f[:,2])];o_=q.mean(0)
    v,g=fs.simplify((q-o_).astype('f4'),f.astype('i4'),target_reduction=red,agg=agg);v=v.astype('f8')+o_
    return v,g,None if C is None else C[cKDTree(V[F].mean(1)).query(v[g].mean(1))[1]*0+F[cKDTree(V[F].mean(1)).query(v[g].mean(1))[1],0]]
def pose_uv(P,an,t):c,s_=np.cos(an),np.sin(an);return np.c_[P[:,0]*c+P[:,1]*s_,-P[:,0]*s_+P[:,1]*c]/t
if OW: # allègement des monuments et revêtements réels au sol
    import fast_simplification as fs;from prim import uvn
    for m in('pierre','taille'):
        V,F,U,C=M[m];v,g,c=soude(V,F,C,RED[m]);P=v[g].reshape(-1,3);n=np.repeat(np.cross(P[1::3]-P[::3],P[2::3]-P[::3]),3,0);M[m]=(P,np.arange(len(P)).reshape(-1,3),uvn(P,n),None if c is None else np.repeat(c,3,0))
    PV=cv2.imread('site/data/pave.png');OR_=cv2.GaussianBlur(ortho(),(0,0),7).astype(float)/255
    def lit(P):k_=PV.shape[0]/788;x_=((P[:,0]+394)*k_).astype(int).clip(0,PV.shape[1]-1);y_=((394-P[:,1])*k_).astype(int).clip(0,PV.shape[0]-1);t_=PV[y_,x_];return np.round(t_[:,2]/30).astype(int),np.round(t_[:,1]/255*12)%12*np.pi/12
    def teinte(P):k_=OR_.shape[0]/788;return OR_[((394-P[:,1])*k_).astype(int).clip(0,OR_.shape[0]-1),((P[:,0]+394)*k_).astype(int).clip(0,OR_.shape[1]-1)]
    V,F,U,C=M['sol'];v_,f_=fs.simplify(V.astype('f4'),F.astype('i4'),target_reduction=1-BUD.pop('sol'),agg=3);V=v_.astype('f8');n_=np.cross(V[f_[:,1]]-V[f_[:,0]],V[f_[:,2]]-V[f_[:,0]])[:,2];F=np.where((n_>0)[:,None],f_,f_[:,::-1])
    ty,an=lit(V[F].mean(1));nz=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]);nz=nz[:,2]/np.linalg.norm(nz,axis=1).clip(1e-9);M=dict(M);reste=np.ones(len(F),bool)
    for nom,k in(('sol_pave',2),('sol_dalle',3),('sol_calade',4)):
        w=(ty==k)&(nz>.95)
        if w.sum()<20:continue
        reste&=~w;P=V[F[w]].reshape(-1,3);M[nom]=(P,np.arange(len(P)).reshape(-1,3),pose_uv(P,np.repeat(an[w],3),TU[nom]),(np.clip(teinte(P)**2.2/.42,.06,1))**(1/2.2))
    M['sol']=(V,F[reste],np.zeros((len(V),2)),None)
    V,F,U,C=M['trottoir'];k=C[F[:,0]].mean(1);w=(k<.8);P=V[F[w]].reshape(-1,3);ty,an=lit(V[F[w]].mean(1));M['trot_dalle']=(P,np.arange(len(P)).reshape(-1,3),pose_uv(P,np.repeat(an,3),3.6),np.clip(C[F[w]].reshape(-1,3)*1.35,0,1));M['trottoir']=(V,F[~w],U,C)
    print({m:len(q[1]) for m,q in M.items()})
for m,(V,F,U,C) in M.items():
    if OW and m in BUD: # budget OpenWorld : 500 000 triangles
        kb_=BUD[m]
        if m=='sol':
            import fast_simplification as fs
            v_,f_=fs.simplify(V.astype('f4'),F.astype('i4'),target_reduction=1-kb_,agg=3);V,F=v_.astype('f8'),f_;U=np.zeros((len(V),2));n_=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]])[:,2];F=np.where((n_>0)[:,None],F,F[:,::-1])
        else: # feuillage et faîtières : on retire des éléments entiers, on agrandit les feuilles restantes
            if m=='feuille': # chaque houppier (80 facettes) est simplifié séparément, il reste fermé
                import fast_simplification as fs
                from scipy.spatial import cKDTree
                nv=len(V)//(len(F)//80);vv,ff,cc,o_=[],[],[],0
                for i_ in range(len(F)//80):
                    v0=V[i_*nv:(i_+1)*nv];c0=v0.mean(0);v_,f_=fs.simplify((v0-c0).astype('f4'),(F[i_*80:(i_+1)*80]-i_*nv).astype('i4'),target_count=int(80*kb_),agg=5);vv.append(v_+c0);ff.append(f_+o_);cc.append(C[i_*nv:(i_+1)*nv][cKDTree(v0-c0).query(v_)[1]]);o_+=len(v_)
                V,F,C=np.concatenate(vv).astype('f8'),np.concatenate(ff),np.concatenate(cc);U=np.zeros((len(V),2))
            else:ga_=np.random.default_rng(3).random(len(F))<kb_;F=F[ga_]
            if not len(F):continue
    f=F;A=V[f];ar=np.linalg.norm(np.cross(A[:,1]-A[:,0],A[:,2]-A[:,0]),axis=1);f=f[ar>1e-5];X=tf(V).astype('f4')
    if m in('sol','toit'):U=np.c_[(V[:,0]+394)/788,(V[:,1]+394)/788]
    U=np.c_[U[:,0],1-U[:,1]].astype('f4');K=[np.round(X,3),np.round(U,4)]
    if C is not None:K.append(np.round(C,2).astype('f4'))
    _,i,j=np.unique(np.concatenate(K,1),axis=0,return_index=True,return_inverse=True);X=X[i];U=U[i];C=None if C is None else C[i];f=j.ravel()[f]
    tot+=len(f);noeud=[];TX=m not in('statue','bronze','eau','bassin','calcaire','jardin_halles','jardin_gare','sombre','or','tronc','feuille','trottoir') and not m.startswith('hall')
    N=lisse(X.astype('f8'),f) if m in('statue','bronze','sol','feuille','or','sol_pave','sol_dalle','sol_calade') or m.startswith('relief') else None
    # découpe en blocs <65535 sommets (tri spatial)
    ce=X[f].mean(1);cell=((ce[:,0]+400)//(175 if not OW else 900)).astype(int)*10+((ce[:,2]+400)//(175 if not OW else 900)).astype(int);o=np.argsort(cell,kind='stable');f=f[o];cell=cell[o];pr=[]
    MI=mat(m);deb=0
    while deb<len(f):
        fin=deb+int((cell[deb:]==cell[deb]).sum());fin=min(fin,deb+60000)
        while True:
            us=np.unique(f[deb:fin])
            if len(us)<65535:break
            fin=deb+int((fin-deb)*.85)
        mp=np.zeros(len(X),'u4');mp[us]=np.arange(len(us));ix=mp[f[deb:fin]].astype('<u2').ravel();at=dict(POSITION=acc(X[us].astype('<f4'),5126,'VEC3',True)) if not OW else dict(POSITION=acc(np.c_[np.round(X[us]/QP),np.zeros(len(us))].astype('<i2'),5122,'VEC3',True,stride=8))
        if TX:at['TEXCOORD_0']=acc(U[us].astype('<f4'),5126,'VEC2')
        if N is not None:at['NORMAL']=acc(np.c_[np.round(N[us]*127).astype('i1'),np.zeros(len(us),'i1')],5120,'VEC3',norm=True,stride=4);ext.add('KHR_mesh_quantization')
        if C is not None:
            c=np.clip(C[us],0,1);c=c**2.2 if m in('statue','bronze','feuille','jardin_halles','jardin_gare','enduit','taille','calcaire','sol_pave','sol_dalle','sol_calade') or m.startswith('hall') else c ;at['COLOR_0']=acc(np.c_[np.round(c*255).astype('u1'),np.full(len(us),255,'u1')],5121,'VEC4',norm=True)
        pr.append(dict(attributes=at,indices=acc(ix.reshape(-1),5123,'SCALAR',t=34963),material=MI));deb=fin
    G['meshes'].append(dict(name=m,primitives=pr));G['nodes'].append(dict(mesh=len(G['meshes'])-1,name=m,**(dict(scale=[QP]*3) if OW else {})));G['scenes'][0]['nodes'].append(len(G['nodes'])-1)
from proto import tous
MB=mat('mobilier');MV=mat('vitre');ti=0;PT=tous(OW);bi=[];ij={};of=0
if S.get('protos'):
    import facade3d as FD
    PT.update(FD.protos(*S['protos']))
FAC3=set(FD.protos(*S['protos'])) if S.get('protos') else set()
for t,(V,F,C) in PT.items():
    C=np.asarray(C)**2.2 if t in FAC3 else C;I=S['inst'].get(t)
    if not I:continue
    X=np.c_[V[:,0],V[:,2],-V[:,1]].astype('<f4');ref=dict(attributes=dict(POSITION=acc(X,5126,'VEC3',True),COLOR_0=acc(np.c_[np.round(np.clip(C,0,1)*255).astype('u1'),np.full(len(X),255,'u1')],5121,'VEC4',norm=True)),indices=acc(F.astype('<u2').ravel(),5123,'SCALAR',t=34963),material=MV if t.startswith('vitre') else MB);G['meshes'].append(dict(name='m_'+t,primitives=[ref]));mi=len(G['meshes'])-1;I=np.array(I,float);P_=tf(I[:,:3]);ti+=len(F)*len(I)
    if not OW: # visite : gabarit unique + positions en binaire
        G['nodes'].append(dict(mesh=mi,name='p_'+t));G['scenes'][0]['nodes'].append(len(G['nodes'])-1);D=np.c_[P_,I[:,3]-g,I[:,4:8]].astype('<f4');bi.append(D.tobytes());ij[t]=[of,len(D)];of+=len(D);continue
    for (x,y,z,a,e,e2,e3,_,o),q in zip(I,P_):
        a=a-g;d=dict(mesh=mi,name='i_'+t,translation=[round(float(v),3) for v in q],rotation=[0,round(float(np.sin(a/2)),5),0,round(float(np.cos(a/2)),5)])
        if max(abs(e-1),abs(e2-1),abs(e3-1))>.01:d['scale']=[round(float(e),3),round(float(e3),3),round(float(e2),3)]
        G['nodes'].append(d);G['scenes'][0]['nodes'].append(len(G['nodes'])-1)
if not OW:import os as _o;_b=sys.argv[1][:-4];open(_b+'_inst.bin','wb').write(b''.join(bi));json.dump(ij,open(_b+'_inst.json','w'))
tot+=ti;print('mobilier',ti,'triangles instanciés')
if ext:G['extensionsUsed']=sorted(ext);G['extensionsRequired']=sorted(ext)
while len(buf)%4:buf.append(0)
G['buffers']=[dict(byteLength=len(buf))];js=json.dumps(G,separators=(',',':')).encode();js+=b' '*(-len(js)%4)
with open(out,'wb') as h:h.write(struct.pack('<III',0x46546C67,2,12+8+len(js)+8+len(buf))+struct.pack('<II',len(js),0x4E4F534A)+js+struct.pack('<II',len(buf),0x004E4942)+bytes(buf))
im=sum(G['bufferViews'][i['bufferView']]['byteLength'] for i in G['images']);print(out,'%.2f Mo'%((len(buf)+len(js))/1e6),'images %.2f'%(im/1e6),'triangles',tot,'primitives',sum(len(q['primitives']) for q in G['meshes']))
if not OW:
    A=S['arbres'];q=tf(A[:,:3].astype(float));json.dump([[round(float(v),2) for v in (*q[i],A[i,3],A[i,4])] for i in range(len(A)) if A[i,3]>=1.8]+[[round(float(v),3) for v in (*tf(np.array([w['p']]))[0],*(lambda d:(d[0],d[2]))((tf(np.array([[w['p'][0]+w['ax'][0],w['p'][1]+w['ax'][1],w['p'][2]]]))-tf(np.array([w['p']])))[0]),w['l'],w['e'],w['h'],w['n'],w['t'],*w['c'])] for w in json.load(open('data/halles_grappes.json'))]+[[round(float(v),3) for v in (*tf(np.array([w[:3]]))[0],*(lambda d:(d[0],d[2]))(tf(np.array([[w[0]+w[3],w[1]+w[4],w[2]]]))[0]-tf(np.array([w[:3]]))[0]),*w[5:])] for w in S.get('verts',[])],open('site/data/arbres.json','w'))
json.dump(dict(lat=lat,lon=lon,alt=ALT,g=float(g),k=float(k)),open('data/repere.json','w'));json.dump(dict(lat=lat,lon=lon,alt=ALT,g=float(g),k=float(k)),open('site/data/repere.json','w'))
