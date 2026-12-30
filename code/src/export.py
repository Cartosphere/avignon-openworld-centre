"""scene.pkl -> GLB. usage: export.py sortie.glb owf|visite"""
import sys,pickle,numpy as np,cv2,json,struct
from pyproj import Transformer
sys.path.insert(0,'src')
out,mode=sys.argv[1:3];S=pickle.load(open('data/scene_%s.pkl'%('owf' if mode=='owf' else 'vis'),'rb'));M=S['m'];OW=mode=='owf'
# repère : origine = centre du carré, axe est/nord vrais (convergence des méridiens)
T=Transformer.from_crs(2154,4326,always_xy=True);lon,lat=T.transform(845000,6318600);ln,la=T.transform(845000,6318700);R0=6378137.;g=np.arctan2((ln-lon)*np.cos(np.radians(lat))*1.0,(la-lat)*(1-0.0066943*(1)/(1-.0066943*np.sin(np.radians(lat))**2)*1) if False else (la-lat));mlat=111132.95-559.85*np.cos(2*np.radians(lat));mlon=111412.88*np.cos(np.radians(lat))-93.5*np.cos(3*np.radians(lat));e=(ln-lon)*mlon;n=(la-lat)*mlat;k=np.hypot(e,n)/100;g=np.arctan2(e,n);cg,sg=np.cos(g),np.sin(g);ALT=20.
print('origine',round(lat,7),round(lon,7),'convergence',np.degrees(g).round(3),'échelle',round(k,6))
def tf(P):x,y=P[:,0]*k,P[:,1]*k;return np.c_[x*cg+y*sg,P[:,2]-ALT,-(-x*sg+y*cg)]
from PIL import Image;import io
def jpg(p,w,q=82):
    a=Image.open(p).convert('RGB') if isinstance(p,str) else Image.fromarray(p)
    if a.width>w:a=a.resize((w,int(a.height*w/a.width)),Image.LANCZOS)
    b=io.BytesIO();a.save(b,'JPEG',quality=q,subsampling=2 if q<88 else 0,optimize=True,progressive=True);return b.getvalue()
import os
PC=None;_O=None
if os.path.exists('doms/sol_scan.npz'):import parc_carte as PC;M=PC.applique(S,M,OW)
def ortho():
    global _O
    if _O is None:_O=np.asarray(Image.open('data/tex/ortho2.png').convert('RGB'));_O=PC.sol(_O) if PC else _O
    return _O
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
def tex(b,rep=True,mime='image/jpeg'):
    G['images'].append(dict(bufferView=bv(b),mimeType=mime));G['textures'].append(dict(source=len(G['images'])-1,sampler=0 if rep else 1));return len(G['textures'])-1
def ortho_carte(): # sous les toits en tuiles, la photo ne sert plus : aplat, fichier plus léger
    a=ortho().copy();k_=a.shape[0]/704;q=np.round(np.stack([(TUILES[...,0]+352)*k_,(352-TUILES[...,1])*k_],-1)).astype('i4');m=np.zeros(a.shape[:2],'u1')
    for t in q:cv2.fillConvexPoly(m,t,1)
    m=cv2.erode(m,np.ones((5,5),'u1'));a[m>0]=(150,112,88);return a
MT={};TD={};ORT=None;s2=1 if OW else 2
def mat(m):
    d=dict(name=m,pbrMetallicRoughness=dict(metallicFactor=0,roughnessFactor=.95));p=d['pbrMetallicRoughness'];t=lambda b,rep=True:dict(index=tex(b,rep))
    if m=='toit':G['materials'].append(dict(G['materials'][[q['name'] for q in G['materials']].index('sol')],name='toit'));return len(G['materials'])-1
    if m=='sol':p['baseColorTexture']=t(jpg(ortho_carte() if OW else ortho(),2048 if OW else 3520,54 if OW else 88),False)
    elif m in TU: # tuile éclaircie : la teinte vient de l'orthophoto (couleurs de sommets)
        n_=m.split('_')[1];b_=np.asarray(Image.open(f'data/tex/sol_{n_}.png').convert('RGB')).astype(float)/255;b_=b_/b_.mean((0,1))*(.82 if n_=='tuile' else .70);p['baseColorTexture']=t(jpg((b_.clip(0,1)*255).astype('u1'),512,70)) if n_ not in TD else dict(index=TD[n_][0]);nt=TD[n_][1] if n_ in TD else tex(jpg(f'data/tex/sol_{n_}_n.png',512,70));d['normalTexture']=dict(index=nt,scale=.8);TD[n_]=(p['baseColorTexture']['index'],nt)
    elif m in("pierre","rempart","rempart2","tuile","enduit","taille"):
        p['baseColorTexture']=t(jpg(f'data/tex/{m}.png',512 if OW else 2048,70 if OW else 86));
        if not OW or m=='pierre':d['normalTexture']=t(jpg(f'data/tex/{m}_n.png',512 if OW else 1024,72 if OW else 88));d['normalTexture']['scale']=.8
    elif m=='taille_claire':p['baseColorTexture']=dict(index=[q for q in G['materials'] if q['name']=='taille'][0]['pbrMetallicRoughness']['baseColorTexture']['index']) if any(q['name']=='taille' for q in G['materials']) else t(jpg('data/tex/taille.png',512,80));p['baseColorFactor']=[.93**2.2,.87**2.2,.75**2.2,1]
    elif m.startswith('proc'):p['baseColorTexture']=t(jpg(f'data/tex/{m}.png',384*s2,78))
    elif m.startswith('fac'):p['baseColorTexture']=t(jpg(f'data/fac/{"owf" if OW else "vis"}_{m[3:]}.png',6200 if OW else 8192,31 if OW else 86),False)
    elif m.startswith('relief'):p['baseColorTexture']=t(jpg(f'data/tex/{m}.png',1024 if OW else 4096,80),False);d['normalTexture']=t(jpg(f'data/tex/{m}_n.png',1024 if OW else 4096,80),False)
    elif m=='or':p.update(baseColorFactor=[1,.72,.25,1],metallicFactor=1,roughnessFactor=.28)
    elif m in('eau','bassin'):p.update(baseColorFactor=[.10,.17,.15,1],roughnessFactor=.08,metallicFactor=.1)
    elif m=='sombre':p.update(baseColorFactor=[.035,.032,.03,1])
    elif m=='tronc':p.update(baseColorFactor=[.16,.12,.085,1])
    elif m.startswith('jardin'):d['doubleSided']=not OW # simple face dans la carte : pas d'ombres striées
    elif m=='mobilier':d['doubleSided']=False;p['roughnessFactor']=.7
    elif m=='feuille':
        if OW:p['baseColorTexture']=dict(index=tex(open('data/tex/feuille.png','rb').read(),True,'image/png'));d.update(alphaMode='MASK',alphaCutoff=.45,doubleSided=True)
    G['materials'].append(d);return len(G['materials'])-1
def lisse(V,F):
    n=np.zeros_like(V);f=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]])
    for i in range(3):np.add.at(n,F[:,i],f)
    return n/np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-9)
tot=0;QP=1/80. if max(np.abs(v[0][:,:2]).max() for v in M.values())<405 else 1/68.;BUD=dict(sol=33400,feuille=.55,tuile=.45) if len(M['feuille'][1])<60000 else dict(sol=59000,feuille=.7,tuile=.4)
if OW:ext.add('KHR_mesh_quantization')
TU=dict(toit_tuile=2.2,sol_pave=2.4,sol_dalle=3.6,sol_calade=2.2,trot_dalle=3.6)
def pose_uv(P,an,t):c,s_=np.cos(an),np.sin(an);return np.c_[P[:,0]*c+P[:,1]*s_,-P[:,0]*s_+P[:,1]*c]/t
def cartes(M): # allègement des monuments et revêtements réels au sol
    import fast_simplification as fs;from prim import uvn
    M=dict(M)
    for m in('pierre','taille'): # seuls les ornements de moins de 25 cm sont retirés, jamais un mur
        from scipy.sparse import coo_matrix;from scipy.sparse.csgraph import connected_components
        V,F,U,C=M[m];q,j_=np.unique(np.round(V,3),axis=0,return_inverse=True);f=j_.ravel()[F];nc,l_=connected_components(coo_matrix((np.ones(2*len(f)),(np.r_[f[:,0],f[:,1]],np.r_[f[:,1],f[:,2]])),shape=(len(q),)*2),directed=False);lo=np.full((nc,3),1e9);hi=-lo;np.minimum.at(lo,l_,q);np.maximum.at(hi,l_,q);M[m]=(V,F[((hi-lo).max(1)>=.25)[l_[f[:,0]]]],U,C)
    PV=cv2.imread('site/data/pave.png');OR_=cv2.GaussianBlur(ortho(),(0,0),7).astype(float)/255
    def lit(P):k_=PV.shape[0]/704;x_=((P[:,0]+352)*k_).astype(int).clip(0,PV.shape[1]-1);y_=((352-P[:,1])*k_).astype(int).clip(0,PV.shape[0]-1);t_=PV[y_,x_].copy();t_[(PC.zone(P)>.5) if PC else np.zeros(len(P),bool)]=0;return np.round(t_[:,2]/30).astype(int),np.round(t_[:,1]/255*12)%12*np.pi/12
    def teinte(P):k_=OR_.shape[0]/704;return OR_[((352-P[:,1])*k_).astype(int).clip(0,OR_.shape[0]-1),((P[:,0]+352)*k_).astype(int).clip(0,OR_.shape[1]-1)]
    V,F,U,C=M['sol'];q_,j_=np.unique(np.round(V,3),axis=0,return_inverse=True);f0=j_.ravel()[F];f0=f0[(f0[:,0]!=f0[:,1])&(f0[:,1]!=f0[:,2])&(f0[:,0]!=f0[:,2])];v_,f_=__import__('simplesol').simplifie(q_,f0,BUD.pop('sol'));V=v_.astype('f8')
    from scipy.interpolate import LinearNDInterpolator as LI;tz=M['trottoir'][0];tz=tz[::7];e_=LI(V[:,:2],V[:,2])(tz[:,:2])-tz[:,2];print('sol',len(F),len(f0),'->',len(f_),'trottoirs : écart au sol, centiles 5/50/95/99',np.nanpercentile(e_,[5,50,95,99]).round(2));n_=np.cross(V[f_[:,1]]-V[f_[:,0]],V[f_[:,2]]-V[f_[:,0]])[:,2];F=f_ if (n_>0).mean()>.5 else f_[:,::-1]
    M['sol']=(V,F,np.zeros((len(V),2)),None);import cache,pickle as pk
    vu=cache.invisibles(M,[m for m in M if m.startswith(('proc','fac')) or m in('sol','pierre','taille','rempart','toit','tuile','sombre','trottoir')],[b['P'] for b in pk.load(open('data/bat.pkl','rb'))]);print('faces cachées retirées',{m:int((~q).sum()) for m,q in vu.items()})
    for m,q in vu.items():M[m]=(M[m][0],M[m][1][q],*M[m][2:])
    V,F,U,C=M['sol'];ty,an=lit(V[F].mean(1));nz=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]);nz=nz[:,2]/np.linalg.norm(nz,axis=1).clip(1e-9);reste=np.ones(len(F),bool)
    for nom,k in(('sol_pave',2),('sol_dalle',3),('sol_calade',4)):
        w=(ty==k)&(nz>.95)
        if w.sum()<20:continue
        reste&=~w;P=V[F[w]].reshape(-1,3);M[nom]=(P,np.arange(len(P)).reshape(-1,3),pose_uv(P,np.repeat(an[w],3),TU[nom]),(np.clip(teinte(P)**2.2/.42,.06,1))**(1/2.2))
    V_,F_,U_,C_=M['taille'];cl=np.abs(C_[F_[:,0]]-[.93,.87,.75]).max(1)<.006
    M['taille']=(V_,F_[~cl],U_,C_);M['taille_claire']=(V_,F_[cl],U_,None) # teinte unique : portée par la matière
    M['sol']=(V,F[reste],np.zeros((len(V),2)),None)
    # toits : tuiles canal dans le sens de la pente ; la photo aérienne ne donne plus que la teinte, sans ses ombres
    V,F=M['toit'][:2];o_=ortho().astype('f4')/255;k_=o_.shape[0]/704;l_=o_@[.3,.5,.2];ro=((o_[...,0]-o_[...,2]>.045)&(l_>.20)&(l_<.86)).astype('f4');G1=lambda a,q:cv2.GaussianBlur(a,(0,0),q*k_);p1,p2=G1(ro,1.3),G1(ro,6);t1=(G1(o_*ro[...,None],1.3)+.04*G1(o_*ro[...,None],6))/(p1+.04*p2+1e-4)[...,None]
    px=lambda P:(((352-P[:,1])*k_).astype(int).clip(0,o_.shape[0]-1),((P[:,0]+352)*k_).astype(int).clip(0,o_.shape[1]-1))
    A=V[F];nt=np.cross(A[:,1]-A[:,0],A[:,2]-A[:,0]);nt/=np.linalg.norm(nt,axis=1,keepdims=True).clip(1e-9);nt*=np.sign(nt[:,2:]+1e-9);q=[px(A.mean(1)),*[px(A[:,i]*.75+A.mean(1)*.25) for i in range(3)]];w=(np.mean([p1[y] for y in q],0)>.30)&(nt[:,2]>.5)
    az=np.round(np.arctan2(nt[:,1],nt[:,0])/(np.pi/18))*(np.pi/18);az=np.where(nt[:,2]>.995,0,az);P=A[w].reshape(-1,3);a_=np.repeat(az[w],3);d_=np.c_[np.cos(a_),np.sin(a_)];U_=np.c_[-P[:,0]*d_[:,1]+P[:,1]*d_[:,0],-(P[:,:2]*d_).sum(1)*1.06]/TU['toit_tuile']
    c_=t1[px(P)];l=np.clip((c_@[.3,.5,.2]-.22)/.5,0,1)[:,None];te=np.array([.245,.112,.064])*(1-l)+np.array([.50,.255,.15])*l;te=te*.72+c_**1.6*[1.1,.95,.82]*.28;M['toit_tuile']=(P,np.arange(len(P)).reshape(-1,3),U_,np.clip(te*.86/.62,.02,1)**(1/2.2));M['toit']=(V,F[~w],*M['toit'][2:]);globals()['TUILES']=A[w];print('toits en tuiles',int(w.sum()),'autres',int((~w).sum()))
    V,F,U,C=M['trottoir'];k=C[F[:,0]].mean(1);nt=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]);w=(k<.8)&(nt[:,2]>.6*np.linalg.norm(nt,axis=1));P=V[F[w]].reshape(-1,3);ty,an=lit(V[F[w]].mean(1));M['trot_dalle']=(P,np.arange(len(P)).reshape(-1,3),pose_uv(P,np.repeat(an,3),3.6),np.clip(C[F[w]].reshape(-1,3)*1.35,0,1));M['trottoir']=(V,F[~w],U,C)
    print({m:len(q[1]) for m,q in M.items()})
    return M
if OW:M=cartes(M)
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
                nv=len(V)//(len(F)//80);vv,ff,cc,uu,o_=[],[],[],[],0
                for i_ in range(len(F)//80):
                    v0=V[i_*nv:(i_+1)*nv];c0=v0.mean(0);v_,f_=fs.simplify((v0-c0).astype('f4'),(F[i_*80:(i_+1)*80]-i_*nv).astype('i4'),target_count=int(80*kb_),agg=5);v_=v_*(1+np.random.default_rng(i_).normal(0,.09,(len(v_),1)));vv.append(v_+c0);ff.append(f_+o_)
                    e_=v_/np.abs(v0-c0).max(0);e_/=np.linalg.norm(e_,axis=1,keepdims=True).clip(1e-6);r_=float(np.abs(v0-c0)[:,:2].max());h_=float(np.abs(v0-c0)[:,2].max());nt_=max(1,round(6.28*r_/3.2));an_=np.arctan2(e_[:,1],e_[:,0])/6.2832;t_=an_[f_];t_=np.where(t_.max(1,keepdims=True)-t_>.5,t_+1,t_);tu_=np.stack([t_*nt_,np.arcsin(e_[:,2].clip(-1,1))[f_]*(r_+h_)/2/3.2],-1);pl_=np.abs(e_[f_][:,:,2].mean(1))>.55;tu_[pl_]=v_[f_[pl_]][:,:,:2]/3.2;uu.append(tu_.reshape(-1,2));cc.append(C[i_*nv:(i_+1)*nv][cKDTree(v0-c0).query(v_)[1]]);o_+=len(v_)
                V,F,C=np.concatenate(vv).astype('f8'),np.concatenate(ff),np.concatenate(cc);U=np.concatenate(uu);V=V[F].reshape(-1,3);C=C[F].reshape(-1,C.shape[1]);F=np.arange(len(V)).reshape(-1,3)
            else:ga_=np.random.default_rng(3).random(len(F))<kb_;F=F[ga_]
            if not len(F):continue
    f=F;A=V[f];ar=np.linalg.norm(np.cross(A[:,1]-A[:,0],A[:,2]-A[:,0]),axis=1);f=f[ar>1e-5];X=tf(V).astype('f4')
    if m in('sol','toit'):U=np.c_[(V[:,0]+352)/704,(V[:,1]+352)/704]
    U=np.c_[U[:,0],1-U[:,1]].astype('f4');K=[np.round(X,3),np.round(U,4)]
    if C is not None:K.append(np.round(C,2).astype('f4'))
    _,i,j=np.unique(np.concatenate(K,1),axis=0,return_index=True,return_inverse=True);X=X[i];U=U[i];C=None if C is None else C[i];f=j.ravel()[f]
    tot+=len(f);noeud=[];TX=m not in('eau','bassin','parc','jardin','jardin_feuille','mobilier','sombre','or','tronc','trottoir') and (OW or m!='feuille')
    N=lisse(X.astype('f8'),f) if m in('sol','feuille','or','sol_pave','sol_dalle','sol_calade') or m.startswith('relief') else None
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
        if TX:
            u_=U[us]
            if OW and u_.min()>=0 and u_.max()<=1:at['TEXCOORD_0']=acc(np.round(u_*65535).astype('<u2'),5123,'VEC2',norm=True)
            else:at['TEXCOORD_0']=acc(u_.astype('<f4'),5126,'VEC2')
        if N is not None:at['NORMAL']=acc(np.c_[np.round(N[us]*127).astype('i1'),np.zeros(len(us),'i1')],5120,'VEC3',norm=True,stride=4);ext.add('KHR_mesh_quantization')
        if C is not None:
            c=np.clip(C[us],0,1);c=c**2.2 if m in('feuille','parc','jardin','jardin_feuille','enduit','taille','sol_pave','sol_dalle','sol_calade','toit_tuile') else c ;at['COLOR_0']=acc(np.c_[np.round(c*255).astype('u1'),np.full(len(us),255,'u1')],5121,'VEC4',norm=True)
        pr.append(dict(attributes=at,indices=acc(ix.reshape(-1),5123,'SCALAR',t=34963),material=MI));deb=fin
    G['meshes'].append(dict(name=m,primitives=pr));G['nodes'].append(dict(mesh=len(G['meshes'])-1,name=m,**(dict(scale=[QP]*3) if OW else {})));G['scenes'][0]['nodes'].append(len(G['nodes'])-1)
if OW and os.path.exists('data/enseignes.pkl'): # enseignes réelles : lettres seules sur le bandeau dessiné, une texture commune
    _E=pickle.load(open('data/enseignes.pkl','rb'));_A=_E['A'];_h,_l=_A.shape;_a=np.asarray(Image.fromarray(_A).resize((_l//2,_h//2),Image.BOX)).astype(int);_a=(np.clip((_a-127.5)*1.7+127.5,0,255)//17*17).astype('u1');_b=io.BytesIO();Image.merge('LA',(Image.fromarray(np.full_like(_a,255)),Image.fromarray(_a))).save(_b,'PNG',optimize=True);lin_=lambda c:np.where(np.asarray(c)<=.04045,np.asarray(c)/12.92,((np.asarray(c)+.055)/1.055)**2.4)
    G['materials'].append(dict(name='enseignes',pbrMetallicRoughness=dict(metallicFactor=0,roughnessFactor=.7,baseColorTexture=dict(index=tex(_b.getvalue(),False,'image/png'))),alphaMode='BLEND'));_ml=len(G['materials'])-1;G['materials'].append(dict(name='plaques',pbrMetallicRoughness=dict(metallicFactor=0,roughnessFactor=.7)));_mf=len(G['materials'])-1;_L=[];_F=[]
    for P_q,n_q,c_q,t_q,X_q,bg,fg,pl_q,lu_q,bande in _E['Q']:
        dec=np.array([n_q[0],n_q[1],0])*(-.20 if bande and pl_q else 0)
        if not bande:_F.append((P_q,bg,None))
        if c_q>=0:
            xa,ya,ba,aa=_E['pos'][c_q];mq=P_q.mean(0);ex=(P_q[1]-P_q[0]);ex=ex/np.linalg.norm(ex) if abs(ex[2])<1e-6 else np.array([-n_q[1],n_q[0],0.]);_L.append((np.array([mq+ex*sx*t_q[0]+[0,0,sy*t_q[1]] for sx,sy in((-1,-1),(1,-1),(1,1),(-1,1))])+n_q*.012+dec,fg,[(xa/_l,(ya+aa)/_h),((xa+ba)/_l,(ya+aa)/_h),((xa+ba)/_l,ya/_h),(xa/_l,ya/_h)]))
    for D_,mt_,nom in((_L,_ml,'enseignes'),(_F,_mf,'plaques')):
        Xq=tf(np.concatenate([d[0] for d in D_])).astype('<f4');nq_=len(D_);ix=(np.arange(nq_)[:,None]*4+np.array([0,1,2,0,2,3])).astype('<u2').ravel();at_=dict(POSITION=acc(Xq,5126,'VEC3',True),COLOR_0=acc(np.c_[np.round(np.repeat(np.array([lin_(d[1]) for d in D_]),4,0)*255).astype('u1'),np.full(4*nq_,255,'u1')],5121,'VEC4',norm=True))
        if D_[0][2]:at_['TEXCOORD_0']=acc(np.round(np.array([d[2] for d in D_]).reshape(-1,2)*65535).astype('<u2'),5123,'VEC2',norm=True)
        G['meshes'].append(dict(name=nom,primitives=[dict(attributes=at_,indices=acc(ix,5123,'SCALAR',t=34963),material=mt_)]));G['nodes'].append(dict(mesh=len(G['meshes'])-1,name=nom));G['scenes'][0]['nodes'].append(len(G['nodes'])-1);tot+=2*nq_
    print('enseignes carte',len(_L),'textes',len(_F),'fonds, texture %.2f Mo'%(len(_b.getvalue())/1e6))
from proto import tous
MB=mat('mobilier');MV=mat('vitre');ti=0;PT=tous(OW);bi=[];ij={};of=0
if S.get('protos'):
    import facade3d as FD
    PT.update(FD.protos(*S['protos']))
FAC3=set(FD.protos(*S['protos'])) if S.get('protos') else set()
for t,(V,F,C) in PT.items():
    C=np.asarray(C)**2.2 if t in FAC3 else C;I=S['inst'].get(t)
    if OW and I and t=='chaise':I=[q for i_,q in enumerate(I) if i_%2==0] # carte : une chaise sur deux
    if not I:continue
    X=np.c_[V[:,0],V[:,2],-V[:,1]].astype('<f4');ref=dict(attributes=dict(POSITION=acc(X,5126,'VEC3',True),COLOR_0=acc(np.c_[np.round(np.clip(C,0,1)*255).astype('u1'),np.full(len(X),255,'u1')],5121,'VEC4',norm=True)),indices=acc(F.astype('<u2').ravel(),5123,'SCALAR',t=34963),material=MV if t.startswith('vitre') else MB);G['meshes'].append(dict(name='m_'+t,primitives=[ref]));mi=len(G['meshes'])-1;I=np.array(I,float);P_=tf(I[:,:3]);ti+=len(F)*len(I)
    if not OW: # visite : gabarit unique + positions en binaire
        G['nodes'].append(dict(mesh=mi,name='p_'+t));G['scenes'][0]['nodes'].append(len(G['nodes'])-1);D=np.c_[P_,I[:,3]-g,I[:,4:8]].astype('<f4');bi.append(D.tobytes());ij[t]=[of,len(D)];of+=len(D);continue
    for (x,y,z,a,e,e2,e3,_,o),q in zip(I,P_):
        a=a-g;d=dict(mesh=mi,name='i_'+t,translation=[round(float(v),2) for v in q],rotation=[0,round(float(np.sin(a/2)),4),0,round(float(np.cos(a/2)),4)])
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
    A=S['arbres'];q=tf(A[:,:3].astype(float));json.dump([[round(float(v),2) for v in (*q[i],A[i,3],A[i,4])] for i in range(len(A)) if A[i,3]>=1.8]+[[round(float(v),3) for v in (*tf(np.array([w[:3]]))[0],*(lambda d:(d[0],d[2]))(tf(np.array([[w[0]+w[3],w[1]+w[4],w[2]]]))[0]-tf(np.array([w[:3]]))[0]),*w[5:])] for w in S.get('verts',[])],open('site/data/arbres.json','w'))
json.dump(dict(lat=lat,lon=lon,alt=ALT,g=float(g),k=float(k)),open('data/repere.json','w'));json.dump(dict(lat=lat,lon=lon,alt=ALT,g=float(g),k=float(k)),open('site/data/repere.json','w'))
