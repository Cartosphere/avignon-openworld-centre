"""Assemble toute la maquette -> data/scene.pkl (maillages par matériau, repère local)"""
import sys,pickle,json,numpy as np,cv2,os,glob
sys.path.insert(0,'src')
from prim import *
import monuments as M
from shapely import contains_xy,points,STRtree
import fast_simplification as fs
from scipy import ndimage as nd
rng=np.random.default_rng(3)
B=pickle.load(open('data/bat.pkl','rb'))
if os.path.exists('data/pal_A.npz'):B[890]['nature']='Monument' # pavillon de pierre du Jardin du Pape
W,_=pickle.load(open('data/walls.pkl','rb'));T=pickle.load(open('data/terrain.pkl','rb'))
s=Scene();zw=T['zw']
f=json.load(open('data/construction_lineaire.json'));L2=lambda q:affinity.translate(shape(q['geometry']),-845000,-6318600)
from shapely.geometry import shape,box
from shapely import affinity
REM=[g for q in f if q['properties']['nature_detaillee']=='Rempart' for g in [L2(q).intersection(box(-349.5,-349.5,349.5,349.5))] if not g.is_empty and g.length>3];REM=[h for g in REM for h in getattr(g,'geoms',[g])]
SOUT=[h for q in f if q['properties']['nature_detaillee']=='Mur de soutènement' or q['properties']['nature']=='Mur de soutènement' for g in [L2(q).intersection(box(-349,-349,349,349))] if not g.is_empty for h in getattr(g,'geoms',[g])]
# --- terrain
import quai_ligne as QL_;T=QL_.terrain(T,0,0);import juiverie as JU_;T=JU_.terrain(T);v,F=T['v'].astype('f8'),T['f']
import escaliers as ES;v,F=ES.creuse(v,F,B,350,.9 if 'owf' in sys.argv else .4)
o=np.lexsort((v[:,0],));UVS=lambda v:np.c_[(v[:,0]+430)/800,(v[:,1]+420)/900];s.add('sol',v,F,UVS(v))
if 'owf' not in __import__('sys').argv: # lisière du sol : bande de 60 cm légèrement plus basse, pour raccorder les deux secteurs
    e_=np.sort(np.r_[F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]],1);e_,n_=np.unique(e_,axis=0,return_counts=True);e_=e_[n_==1];bx=np.array([v[:,0].min(),v[:,1].min(),v[:,0].max(),v[:,1].max()]);v2,f2=[],[]
    for i_,j_ in e_:
        A_,B_=v[i_],v[j_]
        for ax,bo,sg in((0,bx[0],-1),(1,bx[1],-1),(0,bx[2],1),(1,bx[3],1)):
            if abs(A_[ax]-bo)<.3 and abs(B_[ax]-bo)<.3:
                d_=np.zeros(3);d_[ax]=.6*sg;d_[2]=-.04;q_=[A_,B_,B_+d_,A_+d_];nz=np.cross(q_[1]-q_[0],q_[2]-q_[0])[2];k_=len(v2);v2+=q_;f2+=[[k_,k_+1,k_+2],[k_,k_+2,k_+3]] if nz>0 else [[k_,k_+2,k_+1],[k_,k_+3,k_+2]]
    if v2:v2=np.array(v2);u2=UVS(v2);s.add('sol',v2,np.array(f2),u2);print('lisière',len(f2))

for r in T['eau']:
    r=np.asarray(r)[:-1,:2]
    if len(r)<3:continue
    t=tr.triangulate(dict(vertices=r,segments=[(i,(i+1)%len(r)) for i in range(len(r))]),'p');q=t['vertices'];F=t['triangles'];P=q[F];n=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]);F=np.where((n>0)[:,None],F,F[:,::-1]);s.add('eau',np.c_[q,np.full(len(q),zw)],F,q/20.)
QL_.place(s,0,0,'owf' in sys.argv)
# --- bâti
import eglises as EG;SKIP={148,379,895,521}|EG.IDS['centre'];import sol as SOL;from roche import contient as _ROCH;MONU={2,1,891,892,893};TOURS={142,373,376,377,378,380,791}
def clamp(b,c,r,z):
    k=np.hypot(*(b['toit_p'][:,:2]-c).T)<r;b['toit_p'][k,2]=np.minimum(b['toit_p'][k,2],z)
clamp(B[895],np.array([72,11.2]),9.5,79);k=(np.abs(B[895]['toit_p'][:,0]-72)<7.6)&(np.abs(B[895]['toit_p'][:,1]-11.2)<7.6);clamp(B[895],np.array([72,11.2]),8.6,64.5);clamp(B[895],np.array([104,15.]),5,61.5);clamp(B[369],np.array([-92,-241.]),12,53.2)
AT=sys.argv[1] if len(sys.argv)>1 else 'vis';fac=json.load(open(f'data/fac/atlas_{AT}.json')) if os.path.exists(f'data/fac/atlas_{AT}.json') else {}
teint={}
for i,b in enumerate(B):
    r=np.random.default_rng(i);teint[i]=np.array([1,1,1])*r.uniform(.86,1.02)+np.array([.03,0,-.04])*r.normal()
mono=lambda i:B[i]['nature'] in('Château','Eglise','Chapelle','Monument','Tour, donjon') or i in(292,43)
RO=pickle.load(open('data/roofs.pkl','rb'));TP=pickle.load(open('data/toits_plus.pkl','rb'))
import remparts as RP;RP.tours(B,RO,TOURS-{791},1.65)
if os.path.exists('data/pal_A.npz'):import verger as VG;VG.batiment_nord(W,RO,TP)
SP_=next((i for i,b in enumerate(B) if b['nature']=='Chapelle' and np.hypot(b['P'].centroid.x-138,b['P'].centroid.y+249)<9),-9)
def CL(i,P):
    if i==895:
        k=(np.abs(P[:,0]-72)<8.2)&(np.abs(P[:,1]-11.2)<8.2);P[k,2]=np.minimum(P[k,2],64.6);k=np.hypot(P[:,0]-104,P[:,1]-15)<5.5;P[k,2]=np.minimum(P[k,2],61.5)
    if i==369:P[:,2]=np.minimum(P[:,2],53.2)
    if i==SP_:k=(np.hypot(P[:,0]-148.5,P[:,1]+256.6)<7.)&(P[:,2]>39.6);P[k,2]=39.6
import horloge as HO
CENTRE=os.path.exists('data/pal_A.npz') # façades propres au secteur 1
def profil(w):
    b=B[w['b']];o=sum(1 for _ in ());k=w['k'][0];t,z=RO[w['b']][2][k];z=z.copy()
    if w['b']==369:z=np.minimum(z,53.2)
    if CENTRE and w['b']==33: # l'aile de façade s'arrête sous la terrasse
        x=w['a'][0]+(w['c'][0]-w['a'][0])*t/w['L'];d=(w['c'][0]-w['a'][0])/w['L']
        if x.max()>HO.X33 and x.min()<HO.X33-.05:
            tc=(HO.X33-w['a'][0])/d;zc_=np.interp(tc,t,z);k=t<tc;t=np.r_[t[k],tc-1e-3,tc+1e-3,t[~k]];z=np.r_[z[k],zc_,zc_,z[~k]];x=w['a'][0]+d*t
        z=np.where(x>HO.X33,np.minimum(z,HO.Z33+.6),z)
    if w['b']==SP_ and np.hypot(*((w['a']+w['c'])/2-[148.5,-256.6]))<8:z=np.minimum(z,39.6)
    if w['b']==895 and np.hypot(*((w['a']+w['c'])/2-[72,11.2]))<12:z=np.minimum(z,64.6)
    return t,z
def recule(Q,m=1.2):
    """toits et murs intérieurs du palais restent derrière le parement relevé de la façade ouest"""
    import palais as PL_
    if not hasattr(recule,'r'):recule.r=pickle.load(open('data/relief3.pkl','rb'))['A']
    r_=recule.r;Q=np.array(Q,float);o_=PL_.G(r_['p0'][None])[0];u_,n_=PL_.Rr@r_['u'],PL_.Rr@r_['N'];x_=(Q-o_)@u_;e_=(Q-o_)@n_;f_=float(np.median(r_['D2'][int(29/.06):int(31/.06),int(16/.06):int(44/.06)]));k=(x_>13)&(x_<r_['L']+2.2)&(e_>f_-m)&(e_<f_+3.5);Q[k]-=(e_[k]-f_+m)[:,None]*n_;return Q
for i,b in enumerate(B):
    if i in SKIP:continue
    P,F,_=RO[i];P=P.copy();CL(i,P)
    if i==SP_:g_=P[F].mean(1);F=F[~((g_[:,0]<117.6)&(g_[:,1]<-245.5))]
    if CENTRE and i==33:P,F,C_=HO.coupe_x(P,F,HO.X33);HO.terrasse(s,C_)
    if CENTRE and i in MONU:P[:,:2]=recule(P[:,:2])
    p=P[F];n=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]);F=np.where((n[:,2]>0)[:,None],F,F[:,::-1]);s.add('toit',P,F,np.c_[P[:,0],P[:,1]])
PAL={2,1,891,892,893}
for i,tp in TP.items():
    if i in SKIP:continue
    g=np.random.default_rng(i+77);ct=np.array([.93,.86,.74])*teint[i];mu='pierre' if mono(i) else 'proc0';s.clair=i==SP_
    zmed=np.median(RO[i][0][:,2]) if len(RO[i][0]) else 0
    for a,b,z0,z1,e in tp['mur']:
        if CENTRE and i in MONU:
            a,b=recule([a[:2],b[:2]])
            if np.hypot(*(b-a))<.05:continue
        if CENTRE and i==33 and max(a[0],b[0])>HO.X33-.3:continue
        if i==895:z1=np.minimum(z1,64.6);z0=np.minimum(z0,z1)
        if i==SP_ and np.hypot(*((a+b)/2-[148.5,-256.6]))<8:z1=np.minimum(z1,39.6);z0=np.minimum(z0,z1)
        if i==369:z1=np.minimum(z1,53.2);z0=np.minimum(z0,z1)
        Q=[[*a,z0[0]-.1],[*b,z0[1]-.1],[*b,z1[1]],[*a,z1[0]]];n=np.cross(np.subtract(Q[1],Q[0]),np.subtract(Q[2],Q[0]))[:2]
        if np.hypot(*n)<1e-6:n=np.cross(np.subtract(Q[2],Q[0]),np.subtract(Q[3],Q[0]))[:2]
        N_=-np.asarray(e)/np.hypot(*e) # la région haute est du côté e : la face regarde le bas
        hz=z1.mean()-z0.mean();e_=np.asarray(e)
        if n@N_<0:Q=Q[::-1]
        for Q in(Q,Q[::-1]): # deux faces : ces murs se voient aussi depuis les cours
            if mu=='pierre':s.quad(mu,Q)
            else:s.quad(mu,Q,np.tile([.005,.004],(4,1)),np.repeat(ct[None],4,0))
        if i in PAL and hz>2.6 and abs(z1[0]-z1[1])<.4 and np.hypot(*(b-a))>2.2 and z1.mean()>zmed+3:M.machicoulis(s,a,b,N_,z1.mean())
    for a,b in tp['fait']:
        if CENTRE and i==33 and max(a[0],b[0])>HO.X33-.3:continue
        u=b-a;n=np.array([-u[1],u[0]]);n=n/np.hypot(*n)*.15;up=np.array([0,0,.13]);x=lambda p,q,h:[p[0]+q[0],p[1]+q[1],p[2]+h]
        s.quad('tuile',[x(a,n*-1,.0),x(b,n*-1,.0),x(b,n*0,.13),x(a,n*0,.13)]);s.quad('tuile',[x(b,n,.0),x(a,n,.0),x(a,n*0,.13),x(b,n*0,.13)])
    if AT=='vis' or i%1==0:
        for x_,y_,z1,z0,d in tp['chem']:
            h=d/2;z1=min(z1,z0+2.6);c=np.array([[x_-h,y_-h*.7],[x_+h,y_-h*.7],[x_+h,y_+h*.7],[x_-h,y_+h*.7]])
            for k in range(4):p,q=c[k],c[(k+1)%4];s.quad('proc0',[[*p,z0-.5],[*q,z0-.5],[*q,z1],[*p,z1]],np.tile([.005,.004],(4,1)),np.repeat(ct[None]*.95,4,0))
            s.quad('tuile',[[*(p_:=[x_,y_]+(c[0]-[x_,y_])*1.2),z1],[*([x_,y_]+(c[1]-[x_,y_])*1.2),z1],[*([x_,y_]+(c[2]-[x_,y_])*1.2),z1+.12],[*([x_,y_]+(c[3]-[x_,y_])*1.2),z1+.12]])
stat=dict(fac=0,proc=0,pierre=0)
import facade3d as FD
_V3=pickle.load(open('data/terrain.pkl','rb'))['v'].astype(float);_k3=__import__('scipy.spatial',fromlist=['x']).cKDTree(_V3[:,:2])
from shapely.geometry import LineString as _LS
from pyproj import Transformer as _TR
_t=_TR.from_crs(4326,2154,always_xy=True);_VO=[];_NO=[]
for e_ in json.load(open('data/osm_rue.json')):
    if e_['type']=='way' and 'highway' in e_['tags'] and len(e_.get('geometry',[]))>1 and e_['tags'].get('tunnel') is None:x_,y_=_t.transform([p['lon'] for p in e_['geometry']],[p['lat'] for p in e_['geometry']]);_NO.append(e_['tags'].get('name') or '');_VO.append(_LS(np.c_[np.array(x_)-845000,np.array(y_)-6318600]))
_TO=STRtree(_VO);_BP=STRtree([b['P'].buffer(-.5) for b in B])
def sur_rue(w):
    if w['L']<1.6:return False
    q=(w['a']+w['c'])/2+w['N']*.8
    if w['ph']:return True
    for j in _TO.query(points(q).buffer(32)):
        g=_VO[j];p=np.array(g.interpolate(g.project(points(q))).coords[0][:2]);d=np.hypot(*(p-q))
        if d<32 and (p-q)@w['N']>.45*d and len(_BP.query(_LS([q,p]),predicate='intersects'))==0:return True
    return False
F3=FD.F3(W,B,mono,_V3,_k3,[(g_,n_) for g_,n_ in zip(_VO,_NO) if n_]) if AT=='vis' else None;
if F3:
    import enseignes as EN
    _LI=EN.lire((845000,6318600));_VN=[(g_,n_) for g_,n_ in zip(_VO,_NO) if n_];_lib=lambda w:not mono(w['b']) and sur_rue(w);F3.COM,_PE=EN.attribue(_LI,W,B,_lib,_VN);F3.PLQ=EN.plaques(W,_lib,_VN);print('commerces lus',len(_LI),'placés',sum(map(len,F3.COM.values())),'sur',len(F3.COM),'murs, perdus',len(_PE),_PE[:12],'plaques',sum(map(len,F3.PLQ.values())))
RELIEF=pickle.load(open('data/relief3.pkl','rb')) if os.path.exists('data/relief3.pkl') else {}
import palais as PL
def couvre(w):
    """mur IGN doublé par le relief scanné ?"""
    if w['b'] not in MONU:return None
    for n,r in RELIEF.items():
        p0,u,N=PL.G(r['p0'][None])[0],PL.Rr@r['u'],PL.Rr@r['N'];a,c=w['a']-p0,w['c']-p0;m=(a+c)/2;l=r['L'];t=(w['c']-w['a'])/w['L']
        if -1<min(a@u,c@u) and max(a@u,c@u)<l+1 and abs(m@N)<4.5 and w['N']@N>.8:return n,a@u,c@u,max(w['za'],w['zc']),max(a@N,c@N)
TOP={n:[] for n in RELIEF};CV=set()
for iw,w in enumerate(W):
    if not w['vis']:continue
    q=couvre(w)
    if not q and CENTRE and w['b'] in MONU and w['L']<4.5: # retours de contrefort IGN restés devant le relief de la façade ouest
        r_=RELIEF['A'];o_=PL.G(r_['p0'][None])[0];xe=[((p_-o_)@(PL.Rr@r_['u']),(p_-o_)@(PL.Rr@r_['N'])) for p_ in(w['a'],w['c'])]
        if all(13.9<x_<50 and -2.6<e_<4 for x_,e_ in xe) and max(e_ for _,e_ in xe)>.4:CV.add(iw);print('retour de contrefort retiré',iw,np.round(xe,1).tolist());continue
    if q:
        CV.add(iw);tp,zp=profil(w);a_=q[1];c_=q[2]
        for t0,t1,z0_,z1_ in zip(tp[:-1],tp[1:],zp[:-1],zp[1:]):TOP[q[0]].append((a_+(c_-a_)*t0/w['L'],a_+(c_-a_)*t1/w['L'],(z0_+z1_)/2,0))
print('murs remplacés par le relief',len(CV),{n:sum(abs(t[0]-t[1]) for t in v) for n,v in TOP.items()})
_TV=pickle.load(open('data/terrain.pkl','rb'))['v'].astype(float)
_kt=__import__('scipy.spatial',fromlist=['x']).cKDTree(_TV[:,:2])
import decoupe as DE
def _toit(i):P=RO[i][0].copy();CL(i,P);return P,RO[i][1]
DEC=DE.decoupe(B,W,_toit,profil,SKIP);TR=[]
def plein(w,a,c,sw,tp,z0,z1,i):
    """mur plein sans décor : mitoyens, soubassements, raccords. Il ferme le bâtiment jusqu'au sol."""
    z1=np.maximum(np.broadcast_to(z1,tp.shape),np.broadcast_to(z0,tp.shape));L=np.hypot(*(c-a));m=len(tp);xy=a+(c-a)*(tp/L)[:,None];V=np.r_[np.c_[xy,np.broadcast_to(z0,m)],np.c_[xy,z1]];j=np.arange(m-1);F=np.r_[np.c_[j,j+1,j+1+m],np.c_[j,j+1+m,j+m]]
    if not sw:F=F[:,::-1]
    U=np.c_[np.r_[tp,tp],V[:,2]]/3.2
    if mono(i):s.add('rempart' if i in TOURS else 'pierre',V,F,U)
    elif F3:T=F3.style(i,w,float(np.median(z1))-w['z0']);s.add('taille' if T['taille'] else 'enduit',V,F,U,np.repeat(T['mur'][None]*.97,len(V),0))
    else:s.add('proc0',V,F,np.tile([.005,.004],(len(V),1)),np.repeat((np.array([.93,.86,.74])*teint[i])[None],len(V),0))
for iw,w in enumerate(W):
    if CENTRE and w['b']==895 and HO.remplace(w): # le mur continue au-dessus du porche, jusqu'au toit
        tp,zp=profil(w);u=(w['c']-w['a'])/w['L'];plein(w,w['a'],w['c'],np.array([u[1],-u[0]])@w['N']>0,tp,54.2,zp,895)
    if iw in CV or w['b'] in SKIP or (CENTRE and HO.remplace(w)):continue
    if w['b']==SP_ and (w['a'][0]+w['c'][0])/2<118.2 and (w['a'][1]+w['c'][1])/2>-251.7:continue
    a,c,L=w['a'],w['c'],w['L'];u=(c-a)/L;tp,zp=profil(w);sol_=min(w['z0'],float(_TV[_kt.query([a,(a+c)/2,c],k=3)[1].ravel(),2].min()))-.6;D_=DEC[iw];photo=iw in F3.R if F3 else str(iw) in fac
    if w['vis'] and photo and len(D_)<=1 or (w['vis'] and photo and w['ph']):D_=[(0,L,w['base']-.4 if w['base']>w['z0']+1.2 else -np.inf)]
    for k_,(t0,t1,zl) in enumerate(D_):
        q=dict(w,a=a+u*t0,c=a+u*t1,L=t1-t0);t_,z_=(tp,zp) if len(D_)==1 else DE.coupe(tp,zp,t0,t1);TR.append((iw if len(D_)==1 or (photo and k_==0 and False) else 100000*(k_+1)+iw,q,t_,z_,sol_,zl))
DBL=set(json.load(open('data/doublons.json'))) if os.path.exists('data/doublons.json') else set()
for iw,w,tp,zp,sol_,zl in TR:
    s.clair=w['b']==SP_;i=w['b'];a,c,N,L=w['a'],w['c'],w['N'],w['L'];u=(c-a)/L;sw=np.array([u[1],-u[0]])@N>0 # a->c a l'extérieur à droite
    if L<1e-3:continue
    if zl==np.inf or zp.max()<max(zl,sol_)+.3:plein(w,a,c,sw,tp,sol_,zp,i);continue
    if CENTRE and _ROCH(w):zl=max(zl,w['z0']+5.9)
    zb=sol_ if zl==-np.inf else zl-.02;w['base']=w['z0'] if zl==-np.inf else zl
    if zl!=-np.inf:plein(w,a,c,sw,tp,sol_,np.minimum(zp,zb),i)
    za=zc=float(np.average((zp[1:]+zp[:-1])/2,weights=np.maximum(np.diff(tp),1e-6)));w['zt']=zc
    zp=np.maximum(zp,zb+.02)
    za=zc=max(za,zb+.05)
    q=np.array([[*a,zb],[*c,zb],[*c,zc],[*a,za]]);uv=None
    if F3 and iw%100000 in DBL:continue # mur dessiné par l'autre secteur
    if F3 and not mono(i) and (iw in F3.R or sur_rue(w)) and L>=.9 and zp.max()-zb>=.7 and len(tp)>1:F3.facade(s,iw,w,zb,tp,zp,a,c,N,sw);w['mat']='relevé' if iw in F3.R else 'extrapolé';stat['volume']=stat.get('volume',0)+1;continue
    if AT!='vis' and str(iw) in fac:
        e=fac[str(iw)];zt=e['z1'];h=e['z1']-e['z0'];g=lambda x,z:[e['u0']+(e['u1']-e['u0'])*x,e['v0']+(e['v1']-e['v0'])*np.clip((zt-z)/h,0,1)];uv=np.array([g(0,zb),g(1,zb),g(1,zc),g(0,za)]);mat='fac%d'%e['p'];C=np.ones((4,3));stat['fac']+=1
    elif mono(i):mat='rempart' if i in TOURS else 'pierre';uv=np.array([[0,zb],[L,zb],[L,zc],[0,za]])/E_;C=None;stat['pierre']+=1
    else:
        H=(za+zc)/2-w['z0'];nb=max(1,round(L/3.));nf=max(1,round(H/3.1));o_=rng.integers(4);p_=rng.integers(3)
        st=[0,1,2,3,0,3][i%6]
        if L<1.8 or H<2.4:uv=np.array([[0,zb],[L,zb],[L,zc],[0,za]])/E_;uv=uv*.0+np.array([.005,.004]);mat='proc%d'%st
        else:
            g=lambda x,z:[(o_+x*nb)/4,1-((p_+(z-w['z0'])/H*nf)/3)];uv=np.array([g(0,zb),g(1,zb),g(1,zc),g(0,za)]);uv[:,1]=1-uv[:,1];mat='proc%d'%st
        C=np.repeat(teint[i][None],4,0);stat['proc']+=1
    if mat.startswith('proc'):uv[:,1]=1-uv[:,1];uv[:,1]=1-uv[:,1]
    k=[0,1,2,3] if sw else [1,0,3,2]
    m_=len(tp);xy=a+(c-a)*(tp/L)[:,None];Vv=np.r_[np.c_[xy,np.full(m_,zb)],np.c_[xy,zp]];ft=np.r_[tp,tp]/L;fz=(Vv[:,2]-zb)/max(zc-zb,1e-6)
    if mat.startswith('fac'):fz=np.clip(fz,0,(e['z1']-zb)/max(zc-zb,1e-6))
    Uv=q_=uv[0]+(uv[1]-uv[0])*ft[:,None]+(uv[3]-uv[0])*fz[:,None];j_=np.arange(m_-1);Ff=np.r_[np.c_[j_,j_+1,j_+1+m_],np.c_[j_,j_+1+m_,j_+m_]];d_=np.r_[np.diff(tp)>1e-4]*1;Ff=Ff[np.r_[d_,d_]>0]
    if not sw:Ff=Ff[:,::-1]
    if mat in('pierre','rempart'):s.add(mat,Vv,Ff,Uv)
    else:s.add(mat,Vv,Ff,Uv,np.repeat(C[:1],len(Vv),0))
    w['mat']=mat
    # génoise
    if not mono(i) and L>1.5 and zp.max()-zp.min()<.9 and w['base']<w['z0']+1.2:
        e=.32;A_,C_=a-u*.05,c+u*.05;x=lambda p,d,z:[*(p+N*d),z]
        Q=[[x(A_,.0,za-.34),x(C_,.0,zc-.34),x(C_,e,zc-.12),x(A_,e,za-.12)],[x(A_,e,za-.12),x(C_,e,zc-.12),x(C_,e,zc-.02),x(A_,e,za-.02)],[x(A_,e,za-.02),x(C_,e,zc-.02),x(C_,-.1,zc+.1),x(A_,-.1,za+.1)]]
        for m_,R_ in zip(('tuile',)*3,Q):s.quad(m_,R_ if sw else R_[::-1])
    if i in MONU|TOURS|{292} and L>1.6 and w['base']<za-3:
        zm_=np.median(RO[i][0][:,2]);pal=i in PAL
        for t0,t1,z0_,z1_ in zip(tp[:-1],tp[1:],zp[:-1],zp[1:]):
            if t1-t0<1.6 or abs(z1_-z0_)>.5:continue
            A_,C_=a+u*t0,a+u*t1;z_=(z0_+z1_)/2;haute=pal and (z_>zm_+4 or z_>66)
            if haute:M.machicoulis(s,A_,C_,N,z_)
            else:
                e_=.12
                if pal and t1-t0>8 and z_-zb>15:M.courtine(s,A_,C_,N,zb,z_);e_=.55
                M.creneaux(s,'pierre',A_+N*e_,C_+N*e_,z_-.1,N,1.3,.85,1.25,.5,.5)
print(stat)
if CENTRE:import anges;anges.place(s)
import escaliers as ES;ES.pose(s,B,350,F3 is None)
if CENTRE:HO.place(s,(lambda t,q,z,a_,sc,col=None:F3.pose(t,q,z,a_,sc,1,col)) if F3 else None,F3 is None,M.sol,M)
s.clair=False;import stpierre
if CENTRE:stpierre.basilique(s,W,(lambda t,q,z,a_,sc,col=None:F3.pose(t,q,z,a_,sc,1,col)) if F3 else None);M.cathedrale(s);import cathedrale as CA,parvis,roche,massifs;CA.cathedrale(s,F3 is None);SOL.place(s,None,F3 is None);from tin import Tin;_ti=Tin(T['v'],T['f']);_z=lambda x,y:float(np.ma.filled(_ti(x,y),_TV[_kt.query([x,y])[1],2]));parvis.place(s,F3 is None,_z);roche.place(s,_z,F3 is None);M.beffroi(s,B[369]['P']);import remparts as RP;RP.place(s,REM,(60,-60),B,M.sol,lambda p:'arc')
if CENTRE:import portes_ville as PV_,gare_modele as GM_;EG.place(s,'centre');PV_.place(s,'centre',lambda x,y:float(np.ravel(M.sol(float(x),float(y)))[0]),GM_.texte,F3 is None)
if CENTRE:import banasterie as BAN;BAN.place(s,(lambda t,q,z,a_,sc,col=None:F3.pose(t,q,z,a_,sc,1,col)) if F3 else None,F3 is None,_z)
dk=lambda p:float(np.nan_to_num(M.D[int((p[1]+420)/.5),int((p[0]+430)/.5)],nan=0));X=np.linspace(0,1,40);a_,b_=np.array([-72.5,177.2]),np.array([-172.,315.5]);zz=np.array([dk(a_+(b_-a_)*t) for t in X]);k=(zz>23)&(zz<28);co=np.polyfit(X[k],zz[k],2);print('tablier',np.polyval(co,[0,.5,1]).round(1))
M.pont(s,zw,lambda p:float(np.polyval(co,np.clip(((p-a_)@(b_-a_))/((b_-a_)@(b_-a_)),0,1))-.7))
# murs de soutènement du rocher : parapet
_ZS=SOL.zone().buffer(1)
for g in SOUT:
    g=g.difference(_ZS)
    if g.is_empty:continue
    if g.geom_type!='LineString':g=max(g.geoms,key=lambda q:q.length)
    X=np.asarray(g.coords)[:,:2]
    for p,q in zip(X[:-1],X[1:]):
        l=np.hypot(*(q-p))
        if l<.5:continue
        u=(q-p)/l;m=(p+q)/2;n_=np.array([-u[1],u[0]]);h1=M.sol(*(m+n_*2.5))[0];h2=M.sol(*(m-n_*2.5))[0];hi,lo=max(h1,h2),min(h1,h2)
        if hi-lo<.8:continue
        boite(s,'rempart',m,u,l/2+.1,.22,lo-.8,hi+.85)
# --- Palais en relief
for n,r in RELIEF.items():
    R=.06;d=r['D2'].astype(float).copy();h,l=d.shape
    # mise d'aplomb du haut des murs : base ondulante du scan -> droite par pan
    y_=np.arange(h)*R;X1=np.arange(l)*R;hb={'A':32,'B':24,'D':29}[n];bs=nd.median_filter(np.median(d[int(hb/R):int((hb+1)/R)],0),31)
    for s0,s1 in {'A':[(0,13.7),(13.7,51)],'B':[(0,10.4),(10.4,23.3),(23.3,27)],'D':[(0,46.6),(46.6,66)]}[n]:
        q=(X1>=s0)&(X1<s1);c_=np.polyfit(X1[q],bs[q],1)
        for _ in range(4):e_=np.abs(bs[q]-np.polyval(c_,X1[q]));c_=np.polyfit(X1[q],bs[q],1,w=1/(e_+.08))
        w_=np.clip((y_-{'A':20,'B':17,'D':15.5}[n])/4.5,0,1);w_=w_*w_*(3-2*w_);d[:,q]+=w_[:,None]*(np.polyval(c_,X1[q])-bs[q])[None]
    st=2;x=(np.arange(0,l,st)+.5)*R;z=(np.arange(0,h,st)+.5)*R;dd=cv2.resize(d.astype('f4'),(len(x),len(z)),interpolation=cv2.INTER_AREA).astype(float);X_,Z_=np.meshgrid(x,z)
    zt=np.full(len(x),np.nan)
    for a0,a1,zz_,_ in TOP[n]:k=(x>=min(a0,a1)-.1)&(x<=max(a0,a1)+.1);zt[k]=np.fmax(zt[k],zz_-r['z0']-PL.dz)
    zf_=np.interp(x,(np.arange(l)+.5)*R,np.nan_to_num(r['zfix'],nan=-1));zt=np.where(zf_>5,zf_,zt);g_=np.isfinite(zt);zt=zt[np.where(g_)[0][np.abs(x[:,None]-x[g_][None]).argmin(1)]];zt=nd.median_filter(zt,25)
    # paliers francs : une tour s'arrête net, pas de rampe entre deux niveaux
    b_=[0]+[i for i in range(1,len(x)) if abs(zt[i]-zt[i-1])>.6 or any(abs(x[i]-q)<st*R/2+1e-6 for q in {'A':[],'B':[10.4,23.3],'D':[46.6]}[n])]+[len(x)];lv=[[i,j,float(np.median(zt[i:j]))] for i,j in zip(b_[:-1],b_[1:])]
    while len(lv)>1:
        k_=min(range(len(lv)),key=lambda q:lv[q][1]-lv[q][0])
        if x[lv[k_][1]-1]-x[lv[k_][0]]>=2.4:break
        v_=[q for q in(k_-1,k_+1) if 0<=q<len(lv)];o_=min(v_,key=lambda q:abs(lv[q][2]-lv[k_][2]));lv[o_][0]=min(lv[o_][0],lv[k_][0]);lv[o_][1]=max(lv[o_][1],lv[k_][1]);lv.pop(k_)
    if n=='A': # façade ouest : un seul couronnement au-dessus des six travées
        i_=[q for q in lv if x[q[0]]>12];m_=max(i_,key=lambda q:q[1]-q[0])[2];lv=[q for q in lv if x[q[0]]<=12]+[[i_[0][0],i_[-1][1],m_]]
    for i,j,q in lv:zt[i:j]=q
    print(n,'paliers',[(round(x[i],1),round(x[j-1],1),round(q,1)) for i,j,q in lv]);print(n,'couronnement',np.percentile(zt+r['z0'],[0,25,50,75,100]).round(1));zs=np.interp(x,(np.arange(l)+.5)*R,r['zs']);
    V=np.c_[X_.ravel()*20,dd.ravel()*20,Z_.ravel()*20];nn=np.arange(len(V)).reshape(X_.shape);k=(Z_<zt[None]+.0)&(Z_>zs[None]-.9)&~((n=='D')&(X_<47.35)&(Z_<20.0));q=np.stack([nn[:-1,:-1],nn[:-1,1:],nn[1:,1:],nn[1:,:-1]],-1);ok=(k[:-1,:-1]&k[1:,1:]&k[1:,:-1]&k[:-1,1:]);q=q[ok];F=np.r_[q[:,[0,1,2]],q[:,[0,2,3]]];us=np.unique(F);mp=np.zeros(len(V),int);mp[us]=np.arange(len(us));V,F=V[us],mp[F]
    v,f_=fs.simplify(V.astype('f4'),F.astype('i4'),target_count=int({'A':34000,'B':20000,'D':32000}[n]*(1 if AT=='vis' else .5)),agg=5);v=v.astype('f8')/20
    xy=PL.G(r['p0']+r['u']*v[:,:1]+r['N']*v[:,1:2]);P=np.c_[xy,v[:,2]+r['z0']+PL.dz];p=P[f_];nr=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]).sum(0)[:2]
    if nr@(Rn:=PL.Rr@r['N'])<0:f_=f_[:,::-1]
    s.add('relief'+n,P,f_,np.c_[v[:,0]/(l*R),v[:,2]/(h*R)]);
    # couronnement : dalle arrière + merlons
    for q_,(i,j,zm) in enumerate(lv):
        a0,a1=max(0,x[i]-R),min(l*R,x[j-1]+R);k3=max(0,min(len(z)-1,int(zm/R/st)-3));cf=np.polyfit(x[i:j],nd.median_filter(dd[k3,i:j],9),1);dm=float(np.median(dd[k3,i:j]));d0,d1=np.polyval(cf,a0),np.polyval(cf,a1);Z=zm+r['z0']+PL.dz;W3=lambda s_,e:PL.G((r['p0']+r['u']*s_+r['N']*e)[None])[0]
        A_,C_=W3(a0,d0),W3(a1,d1);tour_=(n=='A' and a1<15) or (n=='D' and a0>46)
        (M.machicoulis(s,A_,C_,Rn,Z) if tour_ else M.creneaux(s,'pierre',A_+Rn*.15,C_+Rn*.15,Z-.1,Rn,1.35,.85,1.3,.55,.6));Q=[[*A_,Z-.05],[*C_,Z-.05],[*(C_-Rn*3),Z-.05],[*(A_-Rn*3),Z-.05]];nz=np.cross(np.subtract(Q[1],Q[0]),np.subtract(Q[2],Q[0]))[2];s.quad('pierre',Q if nz>0 else Q[::-1])
        # doublure plane derrière le relief : la simplification rogne les angles des paliers
        bas=max(24.6 if n!='A' else 32.2,min([zm]+[lv[o][2] for o in(q_-1,q_+1) if 0<=o<len(lv)])-1.2);bas=min(bas,zm-.8);y0_=bas+r['z0']+PL.dz;Q=[[*W3(a0,d0-.1),y0_],[*W3(a1,d1-.1),y0_],[*W3(a1,d1-.1),Z],[*W3(a0,d0-.1),Z]];UQ=np.array([[a0/(l*R),bas/(h*R)],[a1/(l*R),bas/(h*R)],[a1/(l*R),zm/(h*R)],[a0/(l*R),zm/(h*R)]]);nq=np.cross(np.subtract(Q[1],Q[0]),np.subtract(Q[2],Q[0]))[:2];o2=[0,1,2,3] if nq@Rn>0 else [1,0,3,2];s.quad('relief'+n,[Q[i_] for i_ in o2],UQ[o2])
        for o_,s_,sg in((q_-1,a0,-1),(q_+1,a1,1)):
            if 0<=o_<len(lv) and lv[o_][2]<zm-.6:
                e0,e1=W3(s_,dm+.02),W3(s_,dm-7);z0_=lv[o_][2]+r['z0']+PL.dz-1.2;Q=[[*e0,z0_],[*e1,z0_],[*e1,Z],[*e0,Z]];nq=np.cross(np.subtract(Q[1],Q[0]),np.subtract(Q[2],Q[0]))[:2];di=(PL.Rr@r['u'])*sg;s.quad('pierre',Q if nq@di>0 else Q[::-1]);M.creneaux(s,'pierre',e0+di*.12,e1+di*.12,Z-.1,di,1.35,.85,1.3,.55,.6)
if CENTRE: # raccord entre la façade ouest relevée et l'aile voisine : le toit apparaissait dans l'angle
    r=RELIEF['A'];W4=lambda s_,e:PL.G((r['p0']+r['u']*s_+r['N']*e)[None])[0];uA=PL.Rr@r['u'];boite(s,'pierre',W4(48.9,.58),uA,2.95,.27,r['z0']+PL.dz+13.,r['z0']+PL.dz+33.7)
r=RELIEF['D'];uD,ND=PL.Rr@r['u'],PL.Rr@r['N'];fr=r['front'];M.tourelles(s,lambda s_,e:PL.G((r['p0']+r['u']*s_)[None])[0]+ND*(float(np.median(fr[int(8/.06):int(20/.06)]))+e),uD,ND,lambda y_:y_+r['z0']+PL.dz)
if CENTRE:
    import champeaux;_p,_g=(lambda s_,e:PL.G((r['p0']+r['u']*s_+r['N']*e)[None])[0]),r['zs'];champeaux.place(s,_p,lambda y_:y_+r['z0']+PL.dz,F3 is None,lambda s_:float(_g[int(s_/.06)]))
# --- arbres
A=np.load('data/arbres.npy').copy();kc=[]
if CENTRE:import verger as VG,passage;VG.place(s,AT=='vis');import bateaux as BX_;A=BX_.arbres(BAN.arbres(passage.arbres(VG.arbres(A,AT=='vis'))),0,0);FM=massifs.mairie(s,None,F3 is None,_z);massifs.saint_pierre(s,F3 is None,_z);passage.place(s,_z,F3 is None)
# le LiDAR donne le centre du houppier : un tronc tombé sur la chaussée revient au bord du trottoir
_ch=pickle.load(open('data/rue.pkl','rb'))['ch'].union(pickle.load(open('data/voies_pavees.pkl','rb'))).buffer(.75)
for _i in range(len(A)):
    _p=points(A[_i,0],A[_i,1])
    if A[_i,3]>=1.8 and _ch.contains(_p):
        _b=_ch.boundary;_q=np.array(_b.interpolate(_b.project(_p)).coords[0][:2])
        if np.hypot(*(_q-A[_i,:2]))<3.8:A[_i,:2]=_q
if CENTRE:
    import arbres_rue;print('arbres ramenés au bord',len(arbres_rue.ecarte(A,'site/data/profil.png',352,[b['P'].buffer(0) for b in pickle.load(open('data/bat.pkl','rb'))])))

import itertools
def ico(sub=1):
    t=(1+5**.5)/2;v=np.array([[-1,t,0],[1,t,0],[-1,-t,0],[1,-t,0],[0,-1,t],[0,1,t],[0,-1,-t],[0,1,-t],[t,0,-1],[t,0,1],[-t,0,-1],[-t,0,1]],float);f=np.array([[0,11,5],[0,5,1],[0,1,7],[0,7,10],[0,10,11],[1,5,9],[5,11,4],[11,10,2],[10,7,6],[7,1,8],[3,9,4],[3,4,2],[3,2,6],[3,6,8],[3,8,9],[4,9,5],[2,4,11],[6,2,10],[8,6,7],[9,8,1]])
    for _ in range(sub):
        d={};v=list(v)
        def m(a,b):
            k=(min(a,b),max(a,b))
            if k not in d:d[k]=len(v);v.append((v[a]+v[b])/2)
            return d[k]
        f=np.array([g for a,b,c in f for x,y,z in[(m(a,b),m(b,c),m(c,a))] for g in((a,x,z),(b,y,x),(c,z,y),(x,y,z))]);v=np.array(v)
    v=v/np.linalg.norm(v,axis=1,keepdims=True);return v,f
IV,IF=ico(1)
for x,y,z0,h,r in A:
    if h<1.8:continue
    g=np.random.default_rng(int((x+500)*1000+y));th=min(h*.35,4.5);r=max(r,h*.16);tour(s,'tronc',(x,y),[(.09+h*.026,z0-.3),(.06+h*.018,z0+.5),(.03+h*.012,z0+th+h*.15),(.02+h*.0075,z0+th+h*.30),(.0,z0+min(th+h*.46,h*.86))][slice(0,None) if AT=='vis' else slice(1,4)],8 if AT=='vis' else 5)
    c=np.array([x,y,z0+th*.75+(h-th*.75)/2]);R_=np.array([r,r,(h-th*.75)/2])*(.5 if AT=='vis' else 1.);V=IV*(1+g.normal(0,.13,(len(IV),1)))*R_+c;b=g.choice(3,p=[.55,.3,.15]);col=np.array([[70,98,48],[92,112,58],[50,78,50]])[b]/255*g.uniform(.85,1.15);sh=(.62+.5*(IV[:,2:]*.5+.5) if AT=='vis' else 1.12+.34*(IV[:,2:]*.5+.5))+g.normal(0,.05,(len(IV),1));s.add('feuille',V,IF,None,np.clip(col*sh,0,1))
RU=pickle.load(open('data/rue.pkl','rb'))
for m_,V,F,C in RU['mailles']:s.add(m_,V,F,None,C)
INST={k:[(*q[:4],q[4],q[4],q[4],16777215.,q[5]) for q in v] for k,v in RU['inst'].items()}
if CENTRE: # rien d'accroché ni de posé devant la façade de l'Hôtel des Monnaies : l'établissement voisin y était rabattu à tort
    dm=lambda q:-13.6<q[0]<-6. and -101.6<q[1]<-80.
    for k in [k for k in INST if k.startswith(('store','parasol','lanterne','table','chaise','jardiniere'))]:
        n_=len(INST[k]);INST[k]=[q for q in INST[k] if not dm(q)]
        if len(INST[k])<n_:print('retirés devant les Monnaies',k,n_-len(INST[k]))
if CENTRE:import bateaux as BX_,signaux_quai as SX_;BX_.place(s,0,0,_z,F3.SIG if F3 else None,F3 is None);SX_.limite(s,0,0,RU['ch'],_z,F3.SIG if F3 else None);INST=QL_.lampes(INST,0,0,RU['ch'])
if CENTRE:massifs.retire(INST,FM);passage.retire(INST);roche.lanternes(INST,_z);BAN.lanternes(INST,_z)
import enseignes as EN
if F3 or os.path.exists('data/enseignes.json'):EN.cale_stores(INST,F3.SIG if F3 else json.load(open('data/enseignes.json',encoding='utf8')))
if F3:F3.DV.degage(INST,W)
if F3:INST.update(F3.inst);PV_.degage_porche(INST) if CENTRE else None;print('façades 3D',F3.n,{k:len(v) for k,v in F3.inst.items()})
print(s.ntri(),sum(s.ntri().values()))
if F3:pickle.dump(dict(murs=F3.log,PV=F3.PV,PP=F3.PP),open('data/fac/plan.pkl','wb'))
if F3:json.dump(F3.SIG,open('data/enseignes.json','w',encoding='utf8'),ensure_ascii=False);print('enseignes',len(F3.SIG),'sans place',F3.n.get('sans_place',0))
if AT=='vis' and INST.get('olivier'):A=np.r_[A,[[q[0],q[1],q[2]+.75,2.7,.72][:A.shape[1]] for q in INST['olivier']]]
pickle.dump(dict(rem=REM,trous=s.trous,m={k:s.fusion(k) for k in s.m},zw=zw,arbres=A,verts=VG.VERTS if CENTRE and AT=='vis' else [],inst=INST,protos=(F3.PV.tolist(),F3.PP.tolist()) if F3 else None,W=[dict(b=w['b'],mat=w.get('mat')) for w in W]),open(f'data/scene_{AT}.pkl','wb'))
