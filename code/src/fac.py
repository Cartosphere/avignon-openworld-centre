"""Texture de chaque mur : Panoramax redressé, scan de l'utilisateur, ou composition. -> data/fac/w<i>.jpg + data/fac/meta/<lot>.pkl"""
import sys,pickle,numpy as np,cv2,glob,os
sys.path.insert(0,'src')
from concurrent.futures import ProcessPoolExecutor
RES=.04
def init():
    global A,S,W,facade,RO,B
    cv2.setNumThreads(1)
    import facades as F
    W=F.W;facade=F.facade;RO=pickle.load(open('data/roofs.pkl','rb'))
    class Q(F.Set):
        def __init__(s):
            from scipy.spatial import cKDTree
            s.c=[];pts=[]
            for f in sorted(glob.glob('data/sfm/*/geo.pkl')):
                n=os.path.basename(os.path.dirname(f))
                if n in('t1','palais'):continue
                for g in pickle.load(open(f,'rb')):
                    if not(g['ok']>.5):continue
                    pts.append(g['pts'])
                    for k,(R,C) in g['cams'].items():s.c.append((f"data/sfm/{n}/img/{k}",g['K'],R,C))
            s.C=np.array([c[3] for c in s.c]);s.t=cKDTree(s.C[:,:2]);s.p=np.concatenate(pts);s.pt=cKDTree(s.p[:,:2])
    A=Q()
def remplit(im,m):
    """bouche les trous (pyramide), m = couverture 0..1"""
    im=im.astype('f4');out=np.zeros_like(im);a=np.zeros(m.shape,'f4');w=(m*1.).astype('f4')
    for sg in(0,1.5,3,6,12,25,50,100):
        W_=w if sg==0 else cv2.GaussianBlur(w,(0,0),sg);C_=im*w[...,None] if sg==0 else cv2.GaussianBlur(im*w[...,None],(0,0),sg);t=np.clip(W_/(.5 if sg==0 else .08),0,1)*(1-a);out+=C_/np.maximum(W_,1e-6)[...,None]*t[...,None];a+=t
    mo=(im*w[...,None]).sum((0,1))/max(w.sum(),1e-6);return (out+mo*(1-a)[...,None]).clip(0,255).astype('u1')
def etages(im,m,res=RES):
    """étages non vus : répétition verticale de la trame réelle (période estimée), au-dessus du rez-de-chaussée"""
    h,w=m.shape;ok=m>.5
    if ok.mean()>.985 or h*res<7:return im,m
    im=im.astype('f4');g=cv2.GaussianBlur(im.mean(2),(0,0),2);g=g-cv2.GaussianBlur(g,(0,0),30);rdc=h-int(3.7/res);best=(-1,3.15)
    for P in np.arange(2.6,4.4,.1):
        p=int(P/res);a=g[:rdc-p];b=g[p:rdc]
        if rdc-p<int(1.2/res):break
        k=ok[:rdc-p]&ok[p:rdc]
        if k.sum()<4000:continue
        x,y=a[k],b[k];c=(x*y).mean()/np.sqrt((x*x).mean()*(y*y).mean()+1e-6)
        if c>best[0]:best=(c,P)
    p=int(best[1]/res);out=im.copy();cv=ok.astype('f4');Y,X=np.mgrid[0:h,0:w];
    er=cv2.erode(ok.astype('u1'),np.ones((7,7),'u1'))>0
    part=cv2.blur(er.mean(1).astype('f4')[:,None],(1,9))[:,0];bon=np.where(part[:max(1,rdc)]<.8)[0];lim=(bon.max()+1) if len(bon) else 0
    if rdc-lim>=p:er[:lim]=False
    rempli=er.copy()
    for k in range(1,8):
        yy=Y+k*p;v=(yy<rdc)&~rempli;v&=er[np.minimum(yy,h-1),X]
        out[v]=im[yy[v],X[v]];rempli|=v
    d=cv2.GaussianBlur(er.astype('f4'),(0,0),5);al=np.where(er,np.clip(d*2-1,0,1),0)[...,None];o2=out.copy();o2[~rempli]=0
    return np.where(er[...,None],out,o2),np.maximum(cv*er,rempli.astype('f4'))
def niveau(im,m):
    """exposition : médiane des clairs ramenée vers une cible commune, dominante neutre conservée"""
    p=im[m>.5].astype('f4')
    if len(p)<50:return im
    l=p.mean(1);q=np.percentile(l,70);g=np.clip((168/max(q,20))**.75,.6,1.9);im=im.astype('f4')*g;c=np.median(p,0)*g;cib=np.array([.80,.95,1.05]);cib=cib*c.mean();return im*(np.clip(cib/np.maximum(c,8),.6,1.6)**.45)
MONO=None
def pierre_(im,cv,L):
    h,w=cv.shape;p=cv2.imread('data/tex/pierre.png');k=int(3.2/RES);p=cv2.resize(p,(k,k),interpolation=cv2.INTER_AREA);T=np.tile(p,(h//k+2,w//k+2,1))[-h:,:w].astype('f4')
    e=cv2.erode((cv>.4).astype('u1'),np.ones((9,9),'u1'));a=cv2.GaussianBlur(e.astype('f4'),(0,0),6);a=np.clip(a*2-1,0,1)[...,None];v=im[e>0]
    if len(v)<200:return T.clip(0,255).astype('u1')
    c=np.clip(np.median(v,0)/T.mean((0,1)),.72,1.15);return (im*a+T*c*(1-a)).clip(0,255).astype('u1')
def un(iw):
    global MONO
    if MONO is None:
        B_=pickle.load(open('data/bat.pkl','rb'));MONO={i for i,b in enumerate(B_) if b['nature'] in('Château','Eglise','Chapelle','Monument','Tour, donjon')}|{292,43}
    w=dict(W[iw]);t,z=RO[w['b']][2][w['k'][0]];w['za']=w['zc']=float(max(z.max(),w['z0']+1));w['z1']=w['za'];H=w['z1']-w['z0']+.2
    if H<1.8 or w['L']<1:return None
    try:p=facade(w,A,RES)
    except Exception as e:return None
    sc=f'data/fac/s{iw}.npz';r=None
    if p is not None:
        im,cv,off,n=p;cv=cv.astype('f4')
        # photos rasantes : flou -> couverture réduite
        r=(niveau(im,cv),cv,'pano',cv.mean())
    if os.path.exists(sc):
        d=np.load(sc);si=cv2.imdecode(d['im'],1);sm=d['cov'].astype('f4')/255
        if r is None:r=(niveau(si,sm),sm,'scan',sm.mean())
        elif d['src']<2 and sm.mean()>r[3]*.8: # scans Banasterie/Porte : géométrie sûre au cm
            h,w_=r[1].shape;si=cv2.resize(si,(w_,h));sm=cv2.resize(sm,(w_,h));a=cv2.GaussianBlur((sm>.5).astype('f4'),(0,0),3)*(sm>.3);b=niveau(si,sm);r=(b*a[...,None]+r[0]*(1-a)[...,None],np.maximum(sm*a,r[1]*(1-a)),'mixte',np.maximum(sm,r[1]).mean())
    if r is not None and w['b'] in MONO:
        if r[3]<.38:return None
        im=pierre_(np.clip(r[0],0,255).astype('f4'),r[1],w['L']);cv2.imwrite(f'data/fac/w{iw}.jpg',im,[1,93]);return iw,dict(z0=w['z0']-.2,z1=w['z1'],L=w['L'],h=im.shape[0],w=im.shape[1],src=r[2],cov=float(r[3]))
    if r is None or r[3]<(.3 if w['L']>4 else .42):return None
    r=(*etages(np.clip(r[0],0,255),np.clip(r[1],0,1)*(r[1]>.3)),*r[2:])
    im=remplit(np.clip(r[0],0,255),np.clip(r[1],0,1)*(r[1]>.3));cv2.imwrite(f'data/fac/w{iw}.jpg',im,[1,93]);return iw,dict(z0=w['z0']-.2,z1=w['z1'],L=w['L'],h=im.shape[0],w=im.shape[1],src=r[2],cov=float(r[3]))
if __name__=='__main__':
    import time;t=time.time();W_,_=pickle.load(open('data/walls.pkl','rb'));I=[i for i,w in enumerate(W_) if w['vis'] and w['L']>=1 and (w['ph'] or os.path.exists(f'data/fac/s{i}.npz'))]
    if len(sys.argv)>1:I=I[::int(sys.argv[1])]
    with ProcessPoolExecutor(6,initializer=init) as ex:R=[r for r in ex.map(un,I,chunksize=6) if r]
    pickle.dump(dict(R),open('data/fac/meta.pkl','wb'));from collections import Counter;print(len(I),'murs essayés',len(R),'texturés',Counter(r[1]['src'] for r in R),'m2',round(sum(r[1]['L']*(r[1]['z1']-r[1]['z0']) for r in R)),round(time.time()-t),'s')
