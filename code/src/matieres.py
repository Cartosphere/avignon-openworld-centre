"""Matières photographiques répétables : surfaces prélevées sur les photos Panoramax (mat/*.png, 500 px/m), appareils recomposés pierre par pierre."""
import numpy as np,cv2,sys
from concurrent.futures import ThreadPoolExecutor as TP
sys.path.insert(0,'src')
from tex import bruit
from scipy.spatial import cKDTree
g=np.random.default_rng(5);cv2.setNumThreads(2)
def normale(H,f):
    H=H.astype('f4');gx=(np.roll(H,-1,1)-np.roll(H,1,1))*f;gy=(np.roll(H,-1,0)-np.roll(H,1,0))*f;N=np.dstack([-gx,gy,np.ones_like(H)]);N/=np.linalg.norm(N,axis=2,keepdims=True);return ((N*.5+.5)*255).astype('u1')
def surface(L,n,ech,s,graine,plat=.75,tourne=False):
    """texture répétable n x n qui garde l'histogramme des échantillons (mélange gaussien, sans couture ni flou)"""
    r=np.random.default_rng(graine);C=[]
    for f,y0,y1,x0,x1 in L:
        a=cv2.imread(f'mat/{f}.png')[y0:y1,x0:x1,::-1].astype('f4');a=cv2.resize(a,None,fx=ech,fy=ech,interpolation=cv2.INTER_CUBIC);b=cv2.GaussianBlur(a,(0,0),30*ech);C.append(a*(1-plat+plat*a.mean((0,1))/b))
    m=np.mean([c.mean((0,1)) for c in C],0);C=[c*(m/c.mean((0,1))) for c in C];P=np.concatenate([c.reshape(-1,3) for c in C])[::7];mu=P.mean(0);_,_,V=np.linalg.svd(np.cov((P-mu).T));Q=np.sort((P-mu)@V.T,0);qs=np.linspace(0,1,len(Q));from_=__import__('scipy.stats',fromlist=['norm']).norm
    z=from_.ppf(np.clip((np.arange(len(Q))+.5)/len(Q),1e-4,1-1e-4));Gs=[np.stack([np.interp((c.reshape(-1,3)-mu)@V.T[:,k],Q[:,k],z) for k in range(3)],-1).reshape(c.shape).astype('f4') for c in C]
    A=np.zeros((n,n,3),'f4');W=np.zeros((n,n),'f4');k=0
    while W.min()<.02 or k<int(3.*n*n/(s*s)):
        c=Gs[r.integers(len(Gs))];h=min(s,c.shape[0]);w=min(int(s*1.6),c.shape[1]);y=r.integers(c.shape[0]-h+1);x=r.integers(c.shape[1]-w+1);p=c[y:y+h,x:x+w];p=p[:,::-1] if r.random()<.5 else p
        if tourne:h=w=min(h,w);p=cv2.warpAffine(p[:h,:h],cv2.getRotationMatrix2D((h/2,h/2),r.uniform(0,360),1),(h,h),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT)
        f=(np.sin((np.arange(h)+.5)/h*np.pi)[:,None]*np.sin((np.arange(w)+.5)/w*np.pi)[None])**1.5
        if k>=int(3.*n*n/(s*s)):q=np.argwhere(W<.02);Y,X=q[r.integers(len(q))]-[h//2,w//2]
        else:Y,X=r.integers(n,size=2)
        iy,ix=np.arange(Y,Y+h)%n,np.arange(X,X+w)%n;i=np.ix_(iy,ix);A[i]+=p*f[...,None];W[i]+=f*f;k+=1
    A/=np.sqrt(W)[...,None];O=np.stack([np.interp(A[...,k],z,Q[:,k]) for k in range(3)],-1)@V+mu;return (O/O.mean((0,1))).astype('f4') # moyenne 1 par canal
def chaud(r,k,e):return np.array([1.,.15,-1.1])*r.normal(0,e,(k,1)) # du blanc au blond, sans rose ni vert
def lum(a):return a@np.array([.3,.55,.15],'f4')
def appareil(n,m,ha,lo,la,rr,var=0.):
    nr=int(round(m/ha));px=n/m;h=1+rr.uniform(-var,var,nr);yb=np.round(np.r_[0,np.cumsum(h)]/h.sum()*n).astype(int);I=np.zeros((n,n),int);D=np.zeros((n,n),'f4');k=0
    for r in range(nr):
        l=[]
        while sum(l)<m-lo*.5:l.append(rr.uniform(lo,la))
        l=np.array(l)*m/sum(l);e=np.round(np.r_[0,np.cumsum(l)]*px).astype(int);of=rr.integers(n)
        for a,b in zip(e[:-1],e[1:]):
            y=np.arange(yb[r],yb[r+1]);x=(np.arange(a,b)+of)%n;d=np.minimum(np.minimum(np.arange(b-a)+.5,b-a-.5-np.arange(b-a))[None],np.minimum(y-y[0]+.5,y[-1]+.5-y)[:,None])/px;I[np.ix_(y,x)]=k;D[np.ix_(y,x)]=d;k+=1
    return I,D
def voronoi(n,m,nb,rr,ec=.55):
    k=int(np.sqrt(nb));P=(np.stack(np.meshgrid(np.arange(k),np.arange(k)),-1).reshape(-1,2)+.5+rr.uniform(-ec/2,ec/2,(k*k,2)))/k*m;Q=np.concatenate([P+[i*m,j*m] for i in(-1,0,1) for j in(-1,0,1)]);Y,X=np.mgrid[0:n,0:n];d,i=cKDTree(Q).query(np.c_[X.ravel()+.5,Y.ravel()+.5]*m/n,k=2,workers=4);return (i[:,0]%(k*k)).reshape(n,n),((d[:,1]-d[:,0])/2).reshape(n,n).astype('f4')
def dec(S,I,rr): # chaque pierre lit la surface à un endroit différent
    n=len(I);k=I.max()+1;ox,oy=rr.integers(n,size=(2,k));fl=rr.random(k)<.5;Y,X=np.mgrid[0:n,0:n];x=np.where(fl[I],-X,X)+ox[I];return S[(Y+oy[I])%n,x%n]
def B(n,o,s,gr):return bruit(n,o,s,np.random.default_rng(gr)).astype('f4')
def lisse(x):x=np.clip(x,0,1);return x*x*(3-2*x)
def ecrit(nom,I,H,f):cv2.imwrite(f'data/tex/{nom}.png',I.clip(0,255).astype('u1')[...,::-1]);cv2.imwrite(f'data/tex/{nom}_n.png',normale(H,f)[...,::-1])
n=2048
FIN=[('pierre_b',58,172,1090,1440),('pierre_b',58,168,1460,1800),('pierre_b',62,168,1825,2160),('pierre_b',62,168,2190,2470),('pierre_b',200,318,1760,2100),('pierre_b',200,310,2130,2390),('pierre_b',200,318,880,1210),('pierre_b',200,310,1240,1590)]
RUDE=[('pierre_a',320,590,130,480),('pierre_a',650,1000,140,480),('pierre_a',30,290,130,440)]
SALE=[('rempart_a',170,310,900,1880),('rempart_a',330,480,1160,1720),('rempart_a',505,680,1010,1540)]
END=[('enduit_d',20,690,60,395),('enduit_a',130,255,200,600),('enduit_a',330,490,650,860),('enduit_a',320,490,0,560)]
DAL=[('dalle_a',530,870,500,960),('dalle_a',920,1160,310,650),('dalle_a',1210,1440,520,1040),('dalle_a',920,1150,670,1030)]
ENR=[('enrobe_b',100,1400,60,850),('enrobe_a',60,1050,60,700)]
def enduit():
    S=surface(END,n,1.28,200,1);b1,b2=B(n,6,3,2),B(n,4,24,3);l=lum(S);I=S*(1+.028*b1+.012*b2)[...,None];ecrit('enduit',I*232,(l-cv2.GaussianBlur(l,(0,0),14))*2.2+.10*b2,2.2);return 'enduit'
def taille():
    r=np.random.default_rng(6);F,Ru=surface(FIN,n,1.28,140,2),surface(RUDE,n,1.28,260,3);I,D=appareil(n,3.2,.32,.42,.95,r,.06);k=I.max()+1;ru=np.clip(r.normal(.22,.25,k),0,.85)[I][...,None];S=dec(F,I,r)*(1-ru)+dec(Ru,I,r)*ru;t=(1+r.normal(0,.026,(k,1))+chaud(r,k,.007))[I];b1,b2=B(n,6,3,4),B(n,5,40,5)
    D=D+.0022*b2;j=1-lisse((D-.0015)/.0045);jf=.55+.35*np.clip(b1,-1,1);O=S*t*(1+.03*b1)[...,None];O=O*(1-.36*(j*jf))[...,None];l=lum(S);H=lisse(D/.012)*1.1+(l-cv2.GaussianBlur(l,(0,0),12))*5*.8+.10*b2+r.normal(0,.10,k)[I];ecrit('taille',O*226,H,3.4);return 'taille'
def pierre(nom,gr,sale,ha,teinte,fort):
    r=np.random.default_rng(gr);F,Ru,Sa=surface(FIN,n,1.28,140,gr+1),surface(RUDE,n,1.28,260,gr+2),surface(SALE,n,1.28,170,gr+3);I,D=appareil(n,3.2,ha,.34,.82,r,.12);k=I.max()+1;ru=np.clip(r.normal(.45,.3,k),0,1)[I][...,None];S=dec(F,I,r)*(1-ru)+dec(Ru,I,r)*ru
    c=np.array(teinte)*(1+r.normal(0,.042,(k,1)))*(1+chaud(r,k,.013));b1,b2,b3=B(n,6,3,gr+4),B(n,5,40,gr+5),B(n,6,6,gr+6);O=S*c[I]*(1+.035*b1)[...,None];li=.45*sale*(lisse((b3-.9+sale*1.6)/1.3)*min(1,sale*1.5+.35))[...,None];O=O*(1-li)+(Sa*np.array([112,110,100]))*li # lichens
    D=D+.004*b2;j=1-lisse((D-.002)/.008);O=O*(1-.42*j*(.65+.3*np.clip(b1,-1,1)))[...,None];l=lum(S)*(1-li[...,0])+lum(Sa)*li[...,0]*.6;H=lisse(D/.02)*2.+(l-cv2.GaussianBlur(l,(0,0),14))*5+.2*b2+r.normal(0,.22,k)[I];ecrit(nom,O,H,fort);return nom
def sols():
    r=np.random.default_rng(21);C,N=[],[];Fi,Da,En=surface(FIN,n,1.7,190,31),surface(DAL,n,1.14,250,32),surface(ENR,n,1.3,170,33,.9,True);b1,b2,b3=B(n,6,3,34),B(n,5,40,35),B(n,4,6,36)
    def pose(I,D,S,pal,jo,joint,arr,us,f,cr=.06):
        k=I.max()+1;c=np.array(pal,float)[r.integers(len(pal),size=k)]*(1+r.normal(0,cr,(k,1)));p=lisse((D+.0012*b2-jo)/arr);a=np.clip((D+.0012*b2)/jo,0,1)[...,None]**3;s=dec(S,I,r);O=s*c[I]*(1+.04*b1)[...,None]*(.78+.22*p)[...,None];O=np.array(joint)*(1+.12*b2)[...,None]*(1-a)+O*a;l=lum(s);H=p*(1+.10*r.normal(0,1,k)[I])+(l-cv2.GaussianBlur(l,(0,0),10))*1.3*p+us*b1*p;return O,H*f
    I,D=appareil(n,2.4,.12,.11,.17,r,.08);C.append(pose(I,D,Fi,[(148,142,131),(160,153,140),(136,132,123),(168,159,144),(128,124,117)],.007,(84,78,68),.022,.10,6.))
    I,D=appareil(n,3.6,.45,.5,1.05,r,.25);C.append(pose(I,D,Da,[(192,182,164),(200,190,172),(184,173,155),(196,183,162),(176,168,152)],.0035,(112,103,90),.006,.03,3.2,.035))
    I,D=voronoi(n,2.2,22**2,r);C.append(pose(I,D,Fi,[(158,150,136),(144,138,127),(170,161,145),(132,127,118),(154,141,125)],.006,(92,84,72),.026,.05,7.))
    gr=np.random.default_rng(37).normal(0,1,(n,n)).astype('f4');gr=cv2.GaussianBlur(gr,(0,0),1.3)*3.2;En=En*(1+.055*gr)[...,None];l=lum(En);C.append((En*np.array([118,116,112])*(1+.05*b1+.02*b3)[...,None],(l-cv2.GaussianBlur(l,(0,0),8))*2.6))
    for t,f in(('beton',(156,150,139)),('stab',(190,175,146))):
        a=cv2.resize(cv2.imread(f'ref/avant_photo/sol_{t}.png')[...,::-1],(n,n),interpolation=cv2.INTER_CUBIC).astype('f4');a=a/a.mean((0,1))*f;C.append((a,lum(a)/255*(3. if t=='beton' else 1.6)))
    c8=[c[0].clip(0,255).astype('u1') for c in C];N=[normale(cv2.resize(c[1].astype('f4'),(1024,1024),interpolation=cv2.INTER_AREA),1.) for c in C]
    cv2.imwrite('site/data/sol_c.jpg',np.concatenate(c8)[...,::-1],[1,84]);cv2.imwrite('site/data/sol_n.jpg',np.concatenate(N)[...,::-1],[1,88])
    for k,t in enumerate(('pave','dalle','calade','enrobe','beton','stab')):cv2.imwrite(f'data/tex/sol_{t}.png',cv2.resize(c8[k],(1024,1024),interpolation=cv2.INTER_AREA)[...,::-1]);cv2.imwrite(f'data/tex/sol_{t}_n.png',N[k][...,::-1])
    return 'sols'
if __name__=='__main__':
    J=dict(enduit=enduit,taille=taille,pierre=lambda:pierre('pierre',40,.10,.31,(212,194,163),3.2),rempart=lambda:pierre('rempart',60,.42,.29,(198,184,157),3.6),sols=sols)
    for x in TP(3).map(lambda k:J[k](),sys.argv[1:] or list(J)):print(x,flush=True)
