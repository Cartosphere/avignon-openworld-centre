"""Jardin du Rocher des Doms dans la maquette modelée : sol, bassin, kiosque, statue et murets tirés du relevé 3DGS de l'auteur."""
import numpy as np,json,cv2,os
from scipy import ndimage as nd
R=json.load(open('data/repere.json'));J=json.load(open('site/data/parc.json'));Z=cv2.imread('site/data/parc_zone.png',0);cg,sg,k=np.cos(R['g']),np.sin(R['g']),R['k']
def zone(P):
    x,y=P[:,0]*k,P[:,1]*k;a=(x*cg+y*sg-J['x'])/J['c']*Z.shape[0];b=(x*sg-y*cg-J['z'])/J['c']*Z.shape[0];return nd.map_coordinates(Z.astype(float),[b,a],order=1,mode='constant')/255
b_=np.array(J['bassin']);BAS=np.c_[(b_[:,0]*cg+b_[:,1]*sg)/k,(b_[:,0]*sg-b_[:,1]*cg)/k];NIV=J['niveau']+R['alt']
def sol(a): # a : ortho 704 m ; le sol sous les arbres vient du relevé
    a=a.copy();q=a.shape[0]/704;d=np.load('doms/sol_scan.npz');C=d['C'][...,::-1].astype('f4');N=d['N'];x0,y0,x1,y1=55,60,165,175;W,H=int((x1-x0)*q),int((y1-y0)*q)
    C=cv2.medianBlur(C.astype('u1'),3).astype('f4');C=cv2.GaussianBlur(C,(0,0),.7);C=cv2.resize(C,(W,H),interpolation=cv2.INTER_AREA);N=cv2.resize(cv2.erode(N.astype('u1'),np.ones((9,9),'u1')).astype('f4'),(W,H))
    X,Y=np.meshgrid(x0+(np.arange(W)+.5)/q,y1-(np.arange(H)+.5)/q);w=zone(np.c_[X.ravel(),Y.ravel()]).reshape(H,W)*cv2.GaussianBlur(N,(0,0),3)
    C=(C/255)**.7*255*[1.0,.95,.83]*.92;p=np.zeros((H,W),'u1');cv2.fillPoly(p,[np.round((BAS-[x0,y1])*[q,-q]).astype('i4')],1);C[p>0]=(38,48,34)
    i,j=int((352-y1)*q),int((x0+352)*q);v=a[i:i+H,j:j+W];a[i:i+H,j:j+W]=(v*(1-w[...,None])+C*w[...,None]).clip(0,255).astype('u1');return a
MNT=np.load('data/mnt.npy');sz=lambda x,y:nd.map_coordinates(MNT,[np.atleast_1d(y)+419.5,np.atleast_1d(x)+429.5],order=1,mode='nearest')
KIO=np.array([[98.9,128.5],[102.9,120.7],[107.3,123.1],[105.8,125.8],[106.6,126.1],[105.3,128.4],[104.7,128.1],[103.2,131.0]])
class Ob:
    def __init__(s):s.V,s.F,s.C,s.n=[],[],[],0
    def add(s,V,F,c):V=np.asarray(V,float);V=V[np.asarray(F)].reshape(-1,3);s.V.append(V);s.F.append(np.arange(len(V)).reshape(-1,3)+s.n);s.C.append(np.tile(c,(len(V),1)) if np.ndim(c)==1 else np.repeat(c,3,0));s.n+=len(V)
    def barre(s,a,b,l,h,c): # poutre de a à b, largeur l, hauteur h centrée
        a,b=np.array(a,float),np.array(b,float);d=b-a;d/=np.linalg.norm(d);u=np.cross(d,[0,0,1.]);u=np.array([1.,0,0]) if np.linalg.norm(u)<.1 else u/np.linalg.norm(u);w=np.cross(u,d);P=[q+u*x*l/2+w*y*h/2 for q in(a,b) for x,y in((-1,-1),(1,-1),(1,1),(-1,1))];s.add(P,[(0,1,5),(0,5,4),(1,2,6),(1,6,5),(2,3,7),(2,7,6),(3,0,4),(3,4,7),(4,5,6),(4,6,7),(0,2,1),(0,3,2)],c)
    def dalle(s,P,z0,z1,c,cs=None):
        import triangle as tr
        n=len(P);t=tr.triangulate(dict(vertices=P,segments=[(i,(i+1)%n) for i in range(n)]),'p');q,f=t['vertices'],t['triangles'];a=np.cross(q[f[:,1]]-q[f[:,0]],q[f[:,2]]-q[f[:,0]]);f=np.where((a>0)[:,None],f,f[:,::-1]);m=len(q);s.add(np.r_[np.c_[q,np.full(m,z1)],np.c_[q,np.full(m,z0)]],np.r_[f,f[:,::-1]+m],c);sg=1 if np.sum(P[:,0]*np.roll(P[:,1],-1)-np.roll(P[:,0],-1)*P[:,1])>0 else -1
        A=np.r_[np.c_[P,np.full(n,z0)],np.c_[P,np.full(n,z1)]];f=np.array([(i,(i+1)%n,(i+1)%n+n) for i in range(n)]+[(i,(i+1)%n+n,i+n) for i in range(n)]);s.add(A,f if sg>0 else f[:,::-1],c if cs is None else cs)
    def tour(s,x,y,prof,n,c):
        a=np.arange(n)*2*np.pi/n;V=np.concatenate([np.c_[x+r*np.cos(a),y+r*np.sin(a),np.full(n,z)] for r,z in prof]);F=[]
        for i in range(len(prof)-1):
            for j_ in range(n):q=(j_+1)%n;F+=[(i*n+j_,i*n+q,i*n+q+n),(i*n+j_,i*n+q+n,i*n+j_+n)]
        s.add(V,F,c)
def pousse(P,d): # contour agrandi de d
    c=P.mean(0);n=len(P);o=[];sg=1 if np.sum(P[:,0]*np.roll(P[:,1],-1)-np.roll(P[:,0],-1)*P[:,1])>0 else -1
    for i in range(n):
        a,b,e=P[i-1],P[i],P[(i+1)%n];u=(b-a)/np.linalg.norm(b-a);v=(e-b)/np.linalg.norm(e-b);nu=sg*np.array([u[1],-u[0]]);nv=sg*np.array([v[1],-v[0]]);m=nu+nv;o.append(b+m*d/max(m@nu,.35))
    return np.array(o)
def objets(): # kiosque, statue, margelle, barrière et massifs redessinés aux dimensions mesurées dans le relevé
    o=Ob();r=np.random.default_rng(8);BL,AC,VI,VE,PI,RO=[np.array(q) for q in([.80,.78,.72],[.16,.18,.17],[.36,.43,.42],[.10,.24,.18],[.72,.69,.62],[.50,.45,.37])]
    o.dalle(pousse(KIO,.25),54.35,55.3,BL*.92);o.dalle(pousse(KIO,.75),57.68,58.02,BL,BL*.9);n=len(KIO)
    for i in range(n):
        a,b=KIO[i],KIO[(i+1)%n];L=np.linalg.norm(b-a);q=max(1,round(L/1.45));plein=i in(3,4,5)
        o.add([[*a,55.3],[*b,55.3],[*b,57.68],[*a,57.68]],[(0,1,2),(0,2,3),(0,2,1),(0,3,2)],np.array([.30,.40,.36]) if plein else VI)
        for t in np.arange(q)/q:p=a+(b-a)*t;o.barre([*p,55.3],[*p,57.68],.11,.11,AC)
        for z in(56.15,57.6):o.barre([*a,z],[*b,z],.09,.09,AC)
    x,y=96.8,124.5;a=np.arange(9)*2*np.pi/9
    for (cx,cy,R_,h) in((x-.6,y-.1,1.7,.75),(x+.5,y+.3,1.2,.95),(x,y,.8,1.35)):o.tour(cx,cy,[(R_*1.05,NIV-.2),(R_*.92,NIV+h*.45),(R_*.6,NIV+h*.85),(.02,NIV+h)],8,RO*r.uniform(.85,1.1))
    z=NIV+1.2;o.tour(x,y,[(.30,z),(.27,z+.12),(.15,z+.2),(.17,z+.75),(.20,z+1.0),(.14,z+1.2),(.21,z+1.5),(.09,z+1.62),(.12,z+1.75),(.12,z+1.88),(.02,z+1.98)],8,PI);o.barre([x,y,z+1.5],[x-.45,y+.15,z+1.95],.09,.09,PI);o.barre([x,y,z+1.5],[x+.4,y-.1,z+1.2],.09,.09,PI)
    d=np.r_[0,np.cumsum(np.linalg.norm(np.roll(BAS,-1,0)-BAS,axis=1))];n=int(d[-1]/1.5);t=np.arange(n)*d[-1]/n;B=np.c_[BAS,];B=np.r_[B,B[:1]];Q=np.c_[np.interp(t,d,B[:,0]),np.interp(t,d,B[:,1])];e=pousse(Q,.38);g=pousse(Q,.75);dans=cv2.pointPolygonTest;K=pousse(KIO,.4).astype('f4').reshape(-1,1,2);h1=np.maximum(sz(*e.T),NIV+.06)+.12
    for i in range(n):
        k_=(i+1)%n
        o.add([[*Q[i],NIV-.3],[*Q[k_],NIV-.3],[*Q[k_],h1[k_]],[*Q[i],h1[i]],[*e[k_],h1[k_]],[*e[i],h1[i]],[*e[k_],NIV-.3],[*e[i],NIV-.3]],[(0,1,2),(0,2,3),(0,2,1),(0,3,2),(3,2,4),(3,4,5),(3,4,2),(3,5,4),(5,4,6),(5,6,7),(5,6,4),(5,7,6)],BL*.86)
        if dans(K,(float(g[i,0]),float(g[i,1])),False)<0 and dans(K,(float(g[k_,0]),float(g[k_,1])),False)<0:
            zi,zk=sz(*g[i])[0],sz(*g[k_])[0];o.barre([*g[i],zi-.1],[*g[i],zi+.62],.05,.05,VE);o.barre([*g[i],zi+.6],[*g[k_],zk+.6],.04,.04,VE)
    return np.concatenate(o.V),np.concatenate(o.F),np.clip(np.concatenate(o.C),0,1)
def splats():
    f='data/parc_houppiers.npz'
    if not os.path.exists(f):
        T=np.load('lcc/doms1_pose.npz');h_=open('doms/point_cloud_2.ply','rb');n=0
        while True:
            q=h_.readline()
            if q.startswith(b'element vertex'):n=int(q.split()[-1])
            if q.startswith(b'end_header'):break
        a=np.fromfile(h_,'<f4',n*17).reshape(n,17);a=a[a[:,9]>0];P=a[:,:3].astype('f8')@T['R'].T+T['t'];c=np.clip(.5+.28209479*a[:,6:9],0,1);m=(P[:,2]-sz(P[:,0],P[:,1])>2.6)&(c[:,1]>=c[:,2]);np.savez(f,P=P[m][::3],C=c[m][::3])
    d=np.load(f);return d['P'],d['C']
def houppiers(M,A): # forme et teinte des houppiers mesurées
    V,F,U,C=M['feuille'];V=V.copy();C=C.copy();nv=len(V)//(len(F)//80);assert len(F)//80==len(A);P,c=splats();from scipy.spatial import cKDTree;ok=np.nonzero(zone(A[:,:3].astype(float))>.5)[0];w=cKDTree(A[:,:2]).query(P[:,:2])[1];nb=0
    for i in ok:
        s=slice(i*nv,(i+1)*nv);v=V[s];o=v.mean(0);m=(w==i)&(np.hypot(*(P[:,:2]-A[i,:2]).T)<A[i,4]*1.5)
        if m.sum()<1500:continue
        q,qc=P[m],c[m];ct=np.r_[np.median(q[:,:2],0),(np.percentile(q[:,2],12)+max(np.percentile(q[:,2],98),v[:,2].max()))/2];d=v-o;d/=np.linalg.norm(d,axis=1,keepdims=True);e=q-ct;l=np.linalg.norm(e,axis=1);e/=l[:,None].clip(1e-6);r=np.array([np.percentile(l[z],85) if (z:=(e@u)>.86).sum()>40 else np.nan for u in d]);r=np.where(np.isnan(r),np.nanmedian(r)*.75,r);haut=v[:,2].max()-ct[2];r=np.where(d[:,2]>.8,np.maximum(r,haut*.92),r).clip(1.,None);V[s]=ct+d*r[:,None];t=np.median(qc,0);t=t/max(t[1],.05);t=np.array([np.clip(t[0],.66,.86),1.,np.clip(t[2],.42,.60)])*(.40+.07*(i%3));C[s]=np.clip(t*(1.05+.36*(d[:,2:]*.5+.5)),0,1);nb+=1
    print('houppiers reformés',nb,'/',len(ok));M['feuille']=(V,F,U,C)
def applique(S,M,OW):
    M=dict(M)
    for m in M: # revêtements et bordures inventés : le relevé les remplace
        V,F,U,C=M[m]
        if m in('taille','trottoir','eau') or m.startswith('sol_'):M[m]=(V,F[zone(V[F].mean(1))<.5],U,C)
    V,F,U,C=M['sol'];V=V.copy();p=cv2.pointPolygonTest;c=BAS.astype('f4').reshape(-1,1,2);q=np.nonzero(zone(V)>.5)[0];d=np.array([p(c,(float(V[i,0]),float(V[i,1])),True) for i in q]);V[q,2]=np.where(d>0,np.minimum(V[q,2],NIV-.25-.35*np.clip(d,0,1)),V[q,2]);M['sol']=(V,F,U,C)
    import triangle as tr;n=len(BAS);t=tr.triangulate(dict(vertices=BAS,segments=[(i,(i+1)%n) for i in range(n)]),'p');P=t['vertices'];f=t['triangles'];a=np.cross(P[f[:,1]]-P[f[:,0]],P[f[:,2]]-P[f[:,0]]);f=np.where((a>0)[:,None],f,f[:,::-1])
    M['bassin']=(np.c_[P,np.full(len(P),NIV)],f,P/20,None);v,f,c=objets();M['parc']=(v,f,np.zeros((len(v),2)),c);print('jardin',len(f))
    if OW:houppiers(M,S['arbres'])
    for t,I in S['inst'].items():
        if len(I):w=zone(np.array(I,float)[:,:3])<.5;S['inst'][t]=[q for q,o in zip(I,w) if o]
    return M
