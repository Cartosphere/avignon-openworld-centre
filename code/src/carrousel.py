"""Carrousel de la place de l'Horloge : panneaux ornés (relief + couleur), chevaux sculptés, nacelles, caisse. -> site/data/carrousel.bin, carrousel_c.jpg, carrousel_n.jpg
Emprise : OpenStreetMap (way 234587008). Toiture : cône ajusté sur le LiDAR HD (centre -41.57 -210.96, sommet 31.90, pente 0.446). Formes, couleurs, 12 travées : d'après photos Panoramax 2017 et 2024.
Repère : y = 0 au plancher, z vers l'extérieur, x à droite vu de dehors. Les peintures de paysage sont inventées."""
import numpy as np,cv2,json,sys,triangle as tr
from PIL import Image,ImageDraw,ImageFont
sys.path.insert(0,'src');rng=np.random.default_rng(7)
CREME,OR,BRUN,TURQ,CORAIL,ROUGE,VERT,BORD=[np.array(c,float) for c in((233,211,166),(196,146,62),(96,58,30),(84,146,152),(206,120,88),(168,30,28),(138,158,120),(92,20,26))]
sm=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def bruit(h,w,o=5,s=4,r=rng):
    a=np.zeros((h,w));k=1.
    for i in range(o):n=s*2**i;a+=k*cv2.resize(r.random((n+2,int(n*w/h)+3)),(w,h),interpolation=cv2.INTER_CUBIC);k*=.5
    a-=a.min();return a/a.max()
class Plaque:
    """tableau orné : H relief (m), C couleur, M découpe ; origine en bas à gauche décalée de (x0,y0)"""
    def __init__(o,x0,x1,y0,y1,s,fond=CREME):
        o.s=s;o.x0,o.y1=x0,y1;o.w,o.h=round((x1-x0)*s),round((y1-y0)*s);o.H=np.zeros((o.h,o.w));o.C=np.tile(np.asarray(fond,float),(o.h,o.w,1));o.M=np.ones((o.h,o.w),bool);o.X,o.Y=np.meshgrid(x0+(np.arange(o.w)+.5)/s,y1-(np.arange(o.h)+.5)/s)
    def _pose(o,S,q,h,col,bord,k):
        d=np.sqrt(np.clip(1-q*q,0,1))*h;o.H[S]=np.maximum(o.H[S],np.where(q<1,k+d,-9));a=np.clip((1-q)*6,0,1)[...,None];c=np.asarray(col,float)*(.80+.26*np.clip(1-q,0,1))[...,None];b=(sm(.62,.96,q)*bord)[...,None];o.C[S]=o.C[S]*(1-a)+(c*(1-b)+BRUN*b)*a
    def _z(o,lo,hi):
        i0,i1=int(max(0,(lo[0]-o.x0)*o.s)),int(min(o.w,(hi[0]-o.x0)*o.s+2));j0,j1=int(max(0,(o.y1-hi[1])*o.s)),int(min(o.h,(o.y1-lo[1])*o.s+2));return (slice(j0,j1),slice(i0,i1)) if i1>i0 and j1>j0 else None
    def trait(o,p,w,h=.012,col=OR,bord=.7,k=0.):
        p=np.asarray(p,float);w=np.broadcast_to(np.asarray(w,float),len(p));m=w.max();S=o._z(p.min(0)-m,p.max(0)+m)
        if S is None:return o
        X,Y=o.X[S],o.Y[S];q=np.full(X.shape,9.)
        for a,b,u,v in zip(p[:-1],p[1:],w[:-1],w[1:]):
            d=b-a;t=np.clip(((X-a[0])*d[0]+(Y-a[1])*d[1])/max(d@d,1e-12),0,1);q=np.minimum(q,np.hypot(X-a[0]-t*d[0],Y-a[1]-t*d[1])/np.maximum(u+(v-u)*t,1e-5))
        o._pose(S,q,h,col,bord,k);return o
    def disque(o,c,r,h=.012,col=OR,bord=.7,k=0.,e=1.):
        S=o._z((c[0]-r,c[1]-r*e),(c[0]+r,c[1]+r*e))
        if S:o._pose(S,np.hypot(o.X[S]-c[0],(o.Y[S]-c[1])/e)/r,h,col,bord,k)
        return o
    def volute(o,c,r,a0,tours,sens=1,w=.014,h=.014,col=OR,queue=None):
        """spirale : part de l'angle a0 au rayon r et s'enroule vers c ; queue = points d'arrivée avant la spirale"""
        t=np.linspace(0,1,int(22*tours)+6);a=a0+sens*t*tours*2*np.pi;q=r*np.exp(-1.75*t);p=np.c_[c[0]+q*np.cos(a),c[1]+q*np.sin(a)];W=w*(1-.55*t)
        if queue is not None:
            Q=np.asarray(queue,float);n=len(Q);p=np.r_[Q,p];W=np.r_[w*np.linspace(.25,1,n),W]
        o.trait(p,W,h,col);return o.disque(p[-1],w*.95,h*1.15,col)
    def feuille(o,b,a,L,w,h=.013,col=OR,cb=.6,n=4):
        """acanthe : nervure courbe et lobes de part et d'autre"""
        t=np.linspace(0,1,10);A=a+cb*t*t;p=np.r_[[b],np.asarray(b)+np.cumsum(np.c_[np.cos(A),np.sin(A)][1:]*L/9,0)]
        for i in range(n):
            u=.12+.68*i/n;j=min(9,int(u*9));k=w*(1.15-u*.75)
            for s in(1,-1):e=A[j]+s*.85;q=p[j]+np.array([np.cos(e),np.sin(e)])*k*1.35;o.trait([p[j],(p[j]+q)/2+.12*k*np.array([np.cos(A[j]),np.sin(A[j])]),q],[k*.35,k*.42,k*.16],h*.8,col)
        return o.trait(p,w*.42*(1-.8*t),h,col)
    def coquille(o,c,r,a=np.pi/2,ou=1.25,n=7,h=.022,col=VERT):
        for i in range(n):e=a+ou*(2*i/(n-1)-1);l=r*(1-.12*abs(2*i/(n-1)-1));o.trait([c,(c[0]+l*np.cos(e),c[1]+l*np.sin(e))],[r*.05,r*ou*1.02/n],h,col)
        return o.disque(c,r*.2,h*1.1,OR)
    def fleur(o,c,r,col,h=.002):
        for i in range(5):a=i*1.2566+c[0]*40;o.disque((c[0]+r*.55*np.cos(a),c[1]+r*.55*np.sin(a)),r*.5,h,col,.35)
        return o.disque(c,r*.3,h*1.4,(235,190,80),.3)
    def bouquet(o,c,r,n=9,cols=((190,60,70),(222,150,160),(110,90,160),(235,225,200))):
        for i in range(n*2):a,q=rng.random()*6.28,r*(.45+.65*rng.random());o.trait([(c[0]+.3*q*np.cos(a),c[1]+.3*q*np.sin(a)*.6),(c[0]+q*np.cos(a),c[1]+q*np.sin(a)*.6)],[r*.05,r*.09],.001,(70,104,64),.3)
        for i in range(n):a,q=rng.random()*6.28,r*.75*rng.random()**.5;o.fleur((c[0]+q*np.cos(a),c[1]+q*np.sin(a)*.6),r*(.16+.13*rng.random()),cols[i%len(cols)])
        return o
    def cadre(o,x0,x1,y0,y1,r,w=.018,h=.014,col=OR,k=0.):
        t=np.linspace(0,np.pi/2,7);P=[]
        for cx,cy,a in((x1-r,y1-r,0),(x0+r,y1-r,1),(x0+r,y0+r,2),(x1-r,y0+r,3)):P+=[(cx+r*np.cos(e+a*np.pi/2),cy+r*np.sin(e+a*np.pi/2)) for e in t]
        return o.trait(P+P[:1],w,h,col,.7,k)
    def patine(o):
        """creux assombris, bosses éclaircies, usure"""
        g=cv2.GaussianBlur(o.H,(0,0),.010*o.s);d=np.clip((o.H-g)/.006,-1,1);n=bruit(o.h,o.w,5,6);o.C*=(1+.16*d-.10*np.clip(-d,0,1)+.12*(n-.5))[...,None];o.C=np.clip(o.C,0,255);return o
    def normale(o):
        G=cv2.GaussianBlur(np.where(o.M,o.H,0),(0,0),1.);gx=cv2.Sobel(G,cv2.CV_64F,1,0,ksize=3)/8*o.s;gy=-cv2.Sobel(G,cv2.CV_64F,0,1,ksize=3)/8*o.s;gx,gy=np.clip(gx,-1.4,1.4),np.clip(gy,-1.4,1.4);n=np.stack([-gx,-gy,np.ones_like(gx)],-1);n/=np.linalg.norm(n,axis=-1,keepdims=True);return (n*.5+.5)*255
    def maille(o,n=900,ep=.03,bande=None):
        """contour exact, points serrés là où le relief tourne ; rebord vers l'arrière"""
        M=o.M.astype('u1');M=cv2.copyMakeBorder(M,2,2,2,2,cv2.BORDER_CONSTANT);cs,hi=cv2.findContours(cv2.resize(M,None,fx=2,fy=2,interpolation=cv2.INTER_NEAREST),cv2.RETR_CCOMP,cv2.CHAIN_APPROX_NONE);V=[];Sg=[];T=[];k=0
        for c,q in zip(cs,hi[0]):
            if cv2.contourArea(c)<60:continue
            c=cv2.approxPolyDP(c,1.9,True)[:,0]/2.-2.+.25;m=len(c)
            if m<3:continue
            V.append(c);Sg+=[(k+i,k+(i+1)%m) for i in range(m)];k+=m
            if q[3]>=0:
                u=np.zeros(M.shape,'u1');cv2.drawContours(u,[((c+2)).round().astype('i4')],-1,1,-1);dt=cv2.distanceTransform(u,cv2.DIST_L2,3);j,i=np.unravel_index(dt.argmax(),dt.shape);T.append((i-2,j-2))
        nb=k;L=np.abs(cv2.Laplacian(cv2.GaussianBlur(o.H,(0,0),.006*o.s),cv2.CV_64F));w=L/max(L.max(),1e-9)+.02;w*=cv2.erode(o.M.astype('u1'),np.ones((7,7)));I=[];lib=np.ones(w.shape,bool);ra=max(3,int(np.sqrt(o.M.sum()/n)*.42))
        for q in rng.choice(w.size,min(n*5,int((w>0).sum())),replace=False,p=(w/w.sum()).ravel()):
            j,i=divmod(q,o.w)
            if lib[j,i]:I.append((i,j));lib[max(0,j-ra):j+ra+1,max(0,i-ra):i+ra+1]=False
            if len(I)>=n:break
        if bande:I+=[(i,j) for i in np.arange(bande*o.s,o.w-1,bande*o.s) for j in np.arange(6,o.h-3,max(8,bande*o.s)) if o.M[int(j),int(i)]]
        P=np.concatenate(V+[np.array(I,float).reshape(-1,2)]);d=dict(vertices=P,segments=Sg);
        if T:d['holes']=T
        t=tr.triangulate(d,'p');P=t['vertices'];F=t['triangles'];g=cv2.GaussianBlur(o.H,(0,0),1.5);h=g[np.clip(P[:,1].astype(int),0,o.h-1),np.clip(P[:,0].astype(int),0,o.w-1)];h=np.maximum(h,0)
        X=np.c_[o.x0+P[:,0]/o.s,o.y1-P[:,1]/o.s,h];U=np.c_[P[:,0]/o.w,P[:,1]/o.h];a=X[F];s=np.cross(a[:,1]-a[:,0],a[:,2]-a[:,0])[:,2]<0;F[s]=F[s][:,::-1];N=np.tile([0.,0,1],(len(X),1))
        if ep: # tranche
            E=np.array(Sg);A=X[E];z=np.array([0,0,-ep]);q=len(X);R=np.concatenate([A[:,0],A[:,1],A[:,1]+z*[1,1,1],A[:,0]+z]);
            c=A.mean(1);dv=A[:,1]-A[:,0];nn=np.c_[dv[:,1],-dv[:,0],0*dv[:,0]];nn/=np.linalg.norm(nn,axis=1,keepdims=True)+1e-9;pt=((c+nn*.006)[:,:2]-[o.x0,o.y1])*[o.s,-o.s];de=np.array([0<=x<o.w and 0<=y<o.h and o.M[int(y),int(x)] for x,y in pt]);nn[de]*=-1
            m=len(E);i=np.arange(m)+q;f=np.r_[np.c_[i,i+m,i+2*m],np.c_[i,i+2*m,i+3*m]];X=np.r_[X,R];N=np.r_[N,np.tile(nn,(4,1))];U=np.r_[U,np.concatenate([U[E[:,0]],U[E[:,1]],U[E[:,1]],U[E[:,0]]])];b=X[f];g=(np.cross(b[:,1]-b[:,0],b[:,2]-b[:,0])*N[f[:,0]]).sum(1)<0;f[g]=f[g][:,::-1];F=np.r_[F,f]
        return X,N,U,F
def courbe(X,N,r):
    """enroule une plaque sur le cylindre ; r = rayon ou fonction de la hauteur"""
    r=np.broadcast_to(r(X[:,1]) if callable(r) else r,len(X));a=X[:,0]/RR(r);q=r+X[:,2];c,s=np.cos(a),np.sin(a);return np.c_[q*s,X[:,1],q*c],np.c_[N[:,0]*c+N[:,2]*s,N[:,1],-N[:,0]*s+N[:,2]*c]
RR=lambda r:RREF
RREF=5.3
NB=12
# ---------- planches
def fronton(W):
    o=Plaque(-W/2,W/2,3.58,4.72,560);X,Y=o.X,o.Y;u=np.abs(X)/(W/2);haut=4.33+.17*sm(1.,.30,u)+.045*np.sin(np.clip((1-u)/.7,0,1)*np.pi)-.05*sm(.20,.10,u);o.M=(Y<haut);q=np.hypot(X,(Y-4.50))
    pt=[];xs=np.linspace(-W/2-.02,W/2+.02,60);U=np.abs(xs)/(W/2);yh=4.33+.17*sm(1.,.30,U)+.045*np.sin(np.clip((1-U)/.7,0,1)*np.pi)-.05*sm(.20,.10,U)
    o.C[:]=CREME*[1,.98,.94]
    for i in(1,-1):
        # cartouches des peintures
        cx=i*W*.262;t=np.linspace(0,2*np.pi,80);a,b=W*.178,.215;n_=5.;x_=np.sign(np.cos(t))*np.abs(np.cos(t))**(2/n_)*a;y_=np.sign(np.sin(t))*np.abs(np.sin(t))**(2/n_)*b;yc=3.995+.055*np.sin(t*2)*0+.05*(1-np.abs(x_+cx)/(W/2)*1.)*2-.05;y=yc+y_*(1+.10*np.cos(x_/a*np.pi));p=np.c_[cx+x_,y]
        v=np.zeros(o.M.shape,'u1');cv2.fillPoly(v,[np.c_[(p[:,0]-o.x0)*o.s,(o.y1-p[:,1])*o.s].round().astype('i4')],1);o.M&=v==0;o.trait(p,.022,.024,OR);o.trait(np.c_[cx+(p[:,0]-cx)*1.075,yc+(p[:,1]-yc)*1.12],.007,.010,(150,84,44))
        # volutes d'angle
        for sx,sy in((1,1),(-1,1),(1,-1),(-1,-1)):o.volute((cx+sx*a*.93,yc.mean()+sy*b*1.02),.062,np.arctan2(sy,-sx),1.25,sx*sy,.013,.022,OR);o.feuille((cx+sx*a*.80,yc.mean()+sy*b*1.12),np.pi/2*(1-sx)+0*sy,.13,.032,.018,CORAIL if sy>0 else OR,-.5*sy*sx)
        # pilastre central et joint
        o.volute((i*.135,4.36),.075,np.pi/2-i*.4,1.4,i,.017,.028,OR,queue=[(i*.055,4.02),(i*.05,4.15),(i*.075,4.30),(i*.10,4.42)]);o.volute((i*.115,3.80),.055,-np.pi/2+i*.4,1.3,-i,.014,.024,OR,queue=[(i*.05,4.06),(i*.045,3.95),(i*.06,3.82)])
        o.feuille((i*.30,4.43),np.pi*(i<0)+i*.05,.26,.05,.020,CORAIL,-i*.35);o.trait([(i*(W/2-.012),3.6),(i*(W/2-.012),4.34)],.012,.012,(150,90,50))
        for k in range(4):o.feuille((i*(W/2-.02),3.72+.155*k),np.pi/2+i*.55,.13,.034,.016,OR,i*.5)
    o.coquille((0,4.40),.20,np.pi/2,1.15,7,.040,(156,170,140));o.disque((0,4.10),.045,.03,TURQ,.6,0,1.7);o.feuille((0,3.66),np.pi/2,.30,.06,.022,CORAIL,0.)
    q=np.hypot(X,(Y-4.40)*1.);o.M|=(q<.20*(.93+.05*np.cos(np.arctan2(X,Y-4.40)*7*1.4)))&(np.abs(np.arctan2(X,Y-4.40))<1.28)
    # corniche haute sombre à perles, moulure basse
    o.trait(np.c_[xs,yh-.020],.024,.020,(104,56,34),.4,.008);o.trait(np.c_[xs,yh-.062],.009,.012,OR)
    for x in np.arange(-W/2+.03,W/2,.058):
        U=abs(x)/(W/2)
        if U>.12:o.disque((x,4.33+.17*sm(1.,.30,U)+.045*np.sin(np.clip((1-U)/.7,0,1)*np.pi)-.05*sm(.20,.10,U)-.020),.015,.022,(232,214,176),.3,.012)
    o.trait([(-W/2-.02,3.615),(W/2+.02,3.615)],.030,.026,CREME*.97,.5);o.trait([(-W/2-.02,3.665),(W/2+.02,3.665)],.010,.014,OR);return o.patine()
def feston(x,W):
    """bas du lambrequin : deux arcs par travée, pendentifs au droit des mâts et au milieu"""
    u=np.abs((np.abs(x)/(W/2))*2-1);return 3.13+.30*np.sqrt(np.clip(1-(u/.86)**2.2,0,1))+.035*sm(.86,.80,u)*sm(.60,.72,u)
def lambrequin(W):
    o=Plaque(-W/2,W/2,3.06,3.62,560);X,Y=o.X,o.Y;f=feston(X,W);u=np.abs(X)/(W/2);d=np.minimum(np.abs(X),W/2-np.abs(X));pe=(d<.052)&(Y>3.075+d*.5);o.M=(Y>f)|pe;o.C[:]=CREME*[.98,.94,.86];o.C*=(.86+.18*sm(3.1,3.6,Y))[...,None]
    xs=np.linspace(-W/2-.01,W/2+.01,220);y=feston(xs,W);g=np.gradient(y,xs);n=np.c_[-g,np.ones_like(g)];n/=np.linalg.norm(n,axis=1,keepdims=True);p=np.c_[xs,y];o.trait(p+n*.016,.016,.018,OR);o.trait(p+n*.056,.006,.009,(150,84,44))
    for i in(1,-1):
        for c in(i*W/4,):
            o.volute((c-.33,3.47),.055,-.6,1.3,1,.012,.016,OR,queue=[(c-.14,3.515),(c-.22,3.50),(c-.28,3.46)]);o.volute((c+.33,3.47),.055,np.pi+.6,1.3,-1,.012,.016,OR,queue=[(c+.14,3.515),(c+.22,3.50),(c+.28,3.46)]);o.coquille((c,3.475),.075,np.pi/2,1.3,5,.02,OR)
    for c in(-W/2,0,W/2):
        for i in(1,-1):o.volute((c+i*.075,3.44),.058,np.pi/2+i*1.2,1.35,-i,.013,.02,(140,80,40),queue=[(c+i*.02,3.24),(c+i*.028,3.31),(c+i*.045,3.38)])
        o.coquille((c,3.13),.10,np.pi/2,1.2,5,.03,TURQ);o.disque((c,3.105),.032,.03,OR)
    o.trait([(-W/2-.02,3.60),(W/2+.02,3.60)],.018,.016,OR);return o.patine()
def bandeau(W):
    o=Plaque(-W/2,W/2,-.27,.0,620,ROUGE);n=4;L=W/n
    for k in range(n):
        x=-W/2+L*(k+.5);s=1 if k%2 else -1
        for i in(1,-1):
            o.volute((x+i*.135,-.135+i*s*.012),.066,np.pi*(i>0)+i*s*.9,1.5,i*s,.014,.016,OR,queue=[(x-i*.05,-.135-i*s*.05),(x+i*.01,-.135-i*s*.062),(x+i*.055,-.135-i*s*.04)]);o.feuille((x+i*.17,-.135-i*s*.03),(0 if i>0 else np.pi)+s*.25,.155,.042,.015,OR,-s*.8);o.feuille((x+i*.04,-.135+i*s*.02),(0 if i>0 else np.pi)+i*s*.9,.10,.030,.013,OR,-i*s*.9)
        o.disque((x,-.135),.022,.018,OR)
    for y in(-.012,-.258):o.trait([(-W/2-.02,y),(W/2+.02,y)],.011,.012,OR)
    o.trait([(-W/2,-.27),(-W/2,0)],.006,.004,(60,14,14));return o.patine()
def parapet(W):
    o=Plaque(-W/2,W/2,1.94,2.44,560);X,Y=o.X,o.Y;u=np.abs(X)/(W/2);o.M=(Y<2.30+.085*np.cos(np.clip(u,0,1)*np.pi*2)*.5+.04)&(Y>2.03-.035*np.cos(u*np.pi*2));xs=np.linspace(-W/2,W/2,70);U=np.abs(xs)/(W/2)
    a,b=.40,.125;t=np.linspace(0,2*np.pi,70);x_=a*np.sign(np.cos(t))*np.abs(np.cos(t))**.75;y_=2.175+b*np.sin(t)*(1+.14*np.cos(x_/a*np.pi));v=np.zeros(o.M.shape,'u1');cv2.fillPoly(v,[np.c_[(x_-o.x0)*o.s,(o.y1-y_)*o.s].round().astype('i4')],1);v=v>0;o.C[v]=(np.array((112,136,118))*(.8+.45*bruit(o.h,o.w,4,3))[...,None])[v]
    o.bouquet((0,2.175),.13,12);o.trait(np.c_[x_,y_],.018,.022,OR)
    for i in(1,-1):
        for s in(1,-1):o.volute((i*.50,2.175+s*.075),.062,np.pi*(i>0)+0*s,1.4,-i*s,.013,.02,OR,queue=[(i*.66,2.175+s*.012),(i*.58,2.175+s*.02),(i*.47,2.175+s*.03)])
        o.feuille((i*.72,2.175),np.pi*(i>0),.20,.06,.02,CORAIL,0.)
    o.trait(np.c_[xs,2.328+.0425*np.cos(U*np.pi*2)],.013,.016,OR);o.trait(np.c_[xs,2.043-.035*np.cos(U*np.pi*2)],.013,.016,OR);return o.patine()
def panneau(W,fond=CREME,ha=1.98):
    o=Plaque(-W/2,W/2,.0,ha,460,fond);o.C*=(.92+.14*bruit(o.h,o.w,3,2))[...,None];o.cadre(-W/2+.05,W/2-.05,.08,ha-.09,.10,.017,.018);o.cadre(-W/2+.10,W/2-.10,.13,ha-.14,.08,.006,.008,(150,84,44))
    for s in(1,-1):
        for i in(1,-1):
            y=ha/2+s*(ha/2-.34);o.volute((i*.16,y),.085,np.pi/2*(1+i)-i*s*.5,1.5,-i*s,.016,.02,OR,queue=[(i*.03,y+s*.16),(i*.10,y+s*.17),(i*.20,y+s*.12)]);o.feuille((i*.08,y+s*.05),np.pi/2*s+i*s*-.5,.20,.045,.018,CORAIL if s>0 else OR,i*s*-.7);o.volute((i*.22,ha/2+s*.36),.055,-np.pi/2*s,1.3,i*s,.012,.016,OR,queue=[(i*.10,ha/2+s*.20),(i*.17,ha/2+s*.22),(i*.24,ha/2+s*.28)])
        o.coquille((0,ha/2+s*(ha/2-.20)),.10,np.pi/2*s,1.2,7,.028,TURQ)
    o.cadre(-.20,.20,ha/2-.26,ha/2+.26,.19,.015,.02);o.bouquet((0,ha/2),.16,12);return o.patine()
def colonne():
    o=Plaque(-.10,.10,2.36,3.86,520,CREME*.95);u=np.abs(o.X);y=o.Y;w=.058+.032*np.exp(-((y-2.56)/.10)**2)+.022*np.exp(-((y-2.92)/.07)**2)+.034*np.exp(-((y-3.74)/.10)**2);o.M=u<w;ys=np.linspace(2.37,3.85,60);W=.058+.032*np.exp(-((ys-2.56)/.10)**2)+.022*np.exp(-((ys-2.92)/.07)**2)+.034*np.exp(-((ys-3.74)/.10)**2)
    for i in(1,-1):o.trait(np.c_[i*(W-.010),ys],.010,.016,OR);o.volute((i*.045,2.62),.032,-np.pi/2,1.2,i,.010,.02,OR);o.volute((i*.045,3.72),.032,np.pi/2,1.2,-i,.010,.02,OR)
    o.feuille((0,2.42),np.pi/2,.24,.045,.022,CORAIL,0.);o.feuille((0,3.84),-np.pi/2,.22,.045,.022,CORAIL,0.)
    for v in(2.86,2.98):o.disque((0,v),.030,.022,TURQ,.6,0,1.5)
    return o.patine()
def plafond():
    """intrados d'une travée, déroulé : x = angle, y = rayon"""
    o=Plaque(-1.,1.,0.,1.7,380,(206,184,140));o.C*=(.86+.2*bruit(o.h,o.w,4,3))[...,None];n=bruit(o.h,o.w,5,3)
    for i in(1,-1):
        m=(np.abs(o.X-i*.49)<.36)&(np.abs(o.Y-.86)<.66);c=np.array((126,156,168))*(1-sm(.45,.75,n))[...,None]+np.array((214,206,188))*sm(.45,.75,n)[...,None];o.C[m]=c[m];o.cadre(i*.49-.37,i*.49+.37,.19,1.53,.06,.022,.02,OR);o.cadre(i*.49-.31,i*.49+.31,.25,1.47,.05,.007,.01,(150,84,44))
    for x in(-1,0,1):o.trait([(x,0),(x,1.7)],.05,.03,CREME*.9)
    return o.patine()
def gondole():
    """flanc de la nacelle aux ailes et aux dauphins (photo Panoramax, novembre 2017)"""
    o=Plaque(-1.22,1.22,.06,1.98,480,CREME);X,Y=o.X,o.Y;ax=np.abs(X);co=lambda x:.12+.02*x+.62*np.clip(x/1.12,0,1)**3.0;ouv=((ax>.34)&(ax<.93)&(Y>co(ax)+.20)&(Y<1.6));fut=(ax<.02+.30*sm(1.02,.55,Y)+.20*sm(.55,.2,Y))&(Y<1.05)&(Y>co(ax)-.012);coq=(ax<1.12)&(Y>co(ax))&(Y<co(ax)+.23+.16*sm(.86,1.08,ax));bec=np.hypot(ax-1.06,Y-.96)<.10;o.M=fut|coq|bec;garde=fut.copy()
    # montants cintrés portant les ailes
    t=np.linspace(0,1,40);ax_=np.r_[.05+.10*np.sin(t*np.pi)*0+.16*t+.0*t];A=np.c_[.06+.62*np.sin(np.clip(t*1.18,0,1.18)*np.pi/2.)**1.9*.98,1.0+.80*np.sin(t*np.pi*.62)]
    for i in(1,-1):
        p=A*[i,1];w=.10+.09*np.sin(np.clip(t*1.1,0,1)*np.pi)
        S=np.zeros(o.M.shape,'u1')
        for (a,b),r in zip(p,w):cv2.circle(S,(int((a-o.x0)*o.s),int((o.y1-b)*o.s)),int(r*o.s*.92),1,-1)
        o.M|=S>0;garde|=S>0
        for k in range(3): # plumes
            for j in range(0,39,2):
                q=p[j];d=p[min(j+1,39)]-p[max(j-1,0)];a=np.arctan2(d[1],d[0])+i*(-.55-.12*k);l=w[j]*(.55+.30*k);n=np.array([-d[1],d[0]])/np.hypot(*d);b=q+n*w[j]*(.55-.52*k)*(1 if i>0 else -1);o.trait([b,b+np.array([np.cos(a),np.sin(a)])*l*.9],[w[j]*.17,w[j]*.10],.018+.004*k,[(150,158,116),(188,186,138),(120,134,104)][k],.8)
        c=co(np.linspace(0,1.12,40));xx=np.linspace(0,1.12,40);o.trait(np.c_[i*xx,c+.018],.020,.022,OR);o.trait(np.c_[i*xx[8:],c[8:]+.205+.16*sm(.86,1.08,xx[8:])],.017,.02,OR)
        for x in np.arange(.40,1.06,.088):y=co(np.array(x))+.11;o.volute((i*x,y),.030,0,1.2,i,.008,.014,(168,92,48))
        o.volute((i*1.03,.95),.085,-np.pi/2,1.6,i,.022,.03,OR);o.feuille((i*1.0,.80),np.pi/2+i*.3,.16,.05,.02,OR,i*.6)
        o.volute((i*.70,1.70),.085,np.pi/2+i*.5,1.5,-i,.020,.034,OR,queue=[(i*.50,1.80),(i*.58,1.84),(i*.65,1.83)])
        # dauphin
        T=np.linspace(0,1,26);dx=.30+.055*np.sin(T*5.2+.4);dy=.36+.66*T;W=.075*np.sin(np.clip(T*1.05+.16,0,1)*np.pi)**.8+.012;o.trait(np.c_[i*dx,dy],W,.050,(96,166,196),.55,.01);garde|=np.min([np.hypot(X-i*a,Y-b)-e for a,b,e in zip(dx,dy,W)],0)<0;q=np.hypot(X-i*dx[-1],Y-1.07)<.10;garde|=q;o.C[q]=(70,128,158);o.trait(np.c_[i*(dx+.018),dy],W*.32,.056,(196,216,206),.2,.012)
        for s in(1,-1):o.feuille((i*(dx[-1]),1.0),np.pi/2+s*.7,.15,.05,.03,(96,166,196),s*.5)
        o.feuille((i*.36,.62),-.4 if i>0 else np.pi+.4,.13,.045,.03,(96,166,196),-i*.7);o.disque((i*.345,.435),.013,.062,(250,246,230),.9);o.trait([(i*.25,.37),(i*.31,.355),(i*.36,.375)],.012,.055,(200,110,90))
    o.coquille((0,.14),.36,np.pi/2,.75,9,.030,(168,186,140));o.disque((0,.62),.05,.03,CORAIL);o.volute((.07,.14),.05,np.pi,1.2,1,.014,.026,CORAIL);o.volute((-.07,.14),.05,0,1.2,-1,.014,.026,CORAIL);o.M|=garde;o.M&=~(ouv&~garde);return o.patine()
def police(t):
    for n in('georgiab.ttf','timesbd.ttf','DejaVuSerif-Bold.ttf'):
        try:return ImageFont.truetype(n,t)
        except OSError:pass
def texte(o,s,x,y,h,col=(120,38,34)):
    f=police(int(h*o.s*1.35));l=f.getlength(s);im=Image.new('L',(o.w,o.h),0);ImageDraw.Draw(im).text(((x-o.x0)*o.s-l/2,(o.y1-y)*o.s-h*o.s*.95),s,fill=255,font=f);a=np.asarray(im)[...,None]/255.;o.C[:]=o.C*(1-a)+np.array(col,float)*a;o.H+=a[...,0]*.003
def caisse():
    o=Plaque(-1.5,1.5,.0,2.5,440);o.C*=(.93+.12*bruit(o.h,o.w,3,2))[...,None]
    for y0,y1 in((1.30,2.34),(.12,1.16)):o.cadre(-1.40,1.40,y0,y1,.07,.022,.022,OR);o.cadre(-1.33,1.33,y0+.07,y1-.07,.05,.007,.01,(150,84,44))
    for y,s in((2.22,-1),(1.42,1),(1.04,-1)):
        for i in(1,-1):
            for k in range(3):x=i*(.17+.36*k);o.volute((x+i*.14,y),.055,np.pi*(i>0),1.4,i*s,.014,.022,OR if k%2 else CORAIL,queue=[(x-i*.06,y+s*.035),(x,y-s*.02),(x+i*.05,y-s*.03)]);o.feuille((x+i*.17,y+s*.02),0 if i>0 else np.pi,.15,.04,.018,OR,i*s*.7)
        o.coquille((0,y),.085,np.pi/2 if s>0 else -np.pi/2,1.3,7,.028,CORAIL)
    texte(o,'LA BELLE ÉPOQUE',0,1.91,.115);texte(o,'CARROUSEL',0,1.68,.115)
    for i in(1,-1):o.bouquet((i*1.10,1.80),.17,14);o.bouquet((i*.95,.58),.17,12);o.trait([(i*1.47,0),(i*1.47,2.5)],.030,.03,OR)
    o.bouquet((0,.58),.24,18);return o.patine()
def cote():
    o=Plaque(-.65,.65,.0,2.5,440);o.C*=(.93+.12*bruit(o.h,o.w,3,2))[...,None];o.cadre(-.56,.56,.12,2.34,.08,.02,.02)
    for y in(.62,1.25,1.88):o.bouquet((0,y),.20,15);[o.volute((i*.36,y),.07,np.pi*(i<0),1.4,-i,.014,.02,CORAIL,queue=[(i*.30,y-.2),(i*.42,y-.15),(i*.45,y-.05)]) for i in(1,-1)]
    return o.patine()
def onde(w,r):
    x=np.linspace(0,1,w);return np.clip(.5+sum(.27/(k+1)**.9*np.sin(x*2*np.pi*(1+k)*(.7+.6*r.random())+r.random()*6.3) for k in range(7)),0,1)
def paysage(k,w=384,h=232):
    """petite peinture inventée : ciel, relief, eau ou prairie, arbres, ruine"""
    r=np.random.default_rng(100+k);Y,X=np.mgrid[0:h,0:w]/[[[h]],[[w]]];n=bruit(h,w,5,3,r);hz=.50+.12*r.random();c=np.array((92,142,168))*(1-Y/hz)[...,None]+np.array((214,204,176))*(Y/hz)[...,None];c+=np.array((60,52,40))*sm(.52,.8,n)[...,None]*(Y<hz)[...,None]
    for j,(co,am) in enumerate(((np.array((112,134,146)),.20),(np.array((92,112,96)),.13),(np.array((98,104,62)),.07))):
        l=onde(w,r);y=hz+.03*j-am*l*(.7+.6*r.random());m=(Y>y)&(Y<1);t=(.78+.45*bruit(h,w,4,6,r));c[m]=(co*t[...,None])[m]
    m=Y>hz+.07
    if r.random()<.6:e=np.array((78,126,138))*(.75+.5*cv2.resize(r.random((h//5,w//40)),(w,h),interpolation=cv2.INTER_CUBIC))[...,None];c[m]=e[m]
    else:c[m]=(np.array((132,128,66))*(.6+.7*bruit(h,w,5,8,r))[...,None])[m]
    bord=Y>.80+.10*onde(w,r)-.06*np.cos(X*6+k);c[bord]=(np.array((92,74,40))*(.6+.8*bruit(h,w,4,9,r))[...,None])[bord];c=np.ascontiguousarray(np.clip(c,0,255))
    if k%3==0: # tour ou ruine
        x=int(w*(.25+.5*r.random()));y=int(h*(hz+.05));a=int(w*.035);H_=int(h*.26);cv2.rectangle(c,(x-a,y-H_),(x+a,y),(196,176,136),-1);cv2.rectangle(c,(x,y-H_),(x+a,y),(150,124,90),-1);[cv2.rectangle(c,(x-a+q*(a*2//5),y-H_-4),(x-a+q*(a*2//5)+a//4,y-H_),(170,148,110),-1) for q in range(5)];cv2.rectangle(c,(x+a,y-H_//2),(x+4*a,y),(178,150,108),-1)
    for _ in range(2+k%3):
        x=int(w*(r.random()*.9+.05));y=int(h*(.86+.1*r.random()));H_=int(h*(.35+.3*r.random()));cv2.line(c,(x,y),(x+int(r.normal()*6),y-H_),(64,44,28),3)
        for q in range(26):cv2.circle(c,(int(x+r.normal()*w*.035),int(y-H_+r.normal()*h*.08)),int(3+r.random()*7),tuple(float(v) for v in np.array((70,86,42))*(.6+.8*r.random())),-1)
    c=cv2.bilateralFilter(c.astype('f4'),5,30,3);return np.clip(c*(.92+.16*bruit(h,w,3,30,r))[...,None]*[1.02,.98,.88],0,255)
# ---------- assemblage de l'atlas
class Atlas:
    def __init__(o,n=4096):o.n=n;o.C=np.zeros((n,n,3),'f4')+150;o.N=np.zeros((n,n,3),'f4')+[127.5,127.5,255];o.x=o.y=o.l=0;o.R={}
    def pose(o,nom,C,N=None):
        h,w=C.shape[:2];p=10
        if o.x+w+2*p>o.n:o.x=0;o.y+=o.l;o.l=0
        assert o.y+h+2*p<=o.n,('atlas plein',nom);b=lambda a:cv2.copyMakeBorder(a.astype('f4'),p,p,p,p,cv2.BORDER_REPLICATE);S=np.s_[o.y:o.y+h+2*p,o.x:o.x+w+2*p];o.C[S]=b(C)
        if N is not None:o.N[S]=b(N)
        o.R[nom]=(o.x+p,o.y+p,w,h);o.x+=w+2*p;o.l=max(o.l,h+2*p)
    def uv(o,nom,U):x,y,w,h=o.R[nom];return np.c_[(x+U[:,0]*w)/o.n,(y+U[:,1]*h)/o.n]
if __name__=='__main__':
    from concurrent.futures import ThreadPoolExecutor
    if len(sys.argv)>1:
        o=globals()[sys.argv[1]](*map(float,sys.argv[2:]));C=o.C.copy();C[~o.M]=[90,120,160];n=o.normale();cv2.imwrite('verif/car_p.jpg',np.vstack([C[...,::-1],n[...,::-1]]));sys.exit()
    A=Atlas();G={};W=2*np.pi*5.3/NB;W3=2*np.pi*3.02/NB
    P=dict(gondole=gondole(),caisse=caisse(),cote=cote(),fronton=fronton(W),lambrequin=lambrequin(W),parapet=parapet(W3),bandeau=bandeau(W),plafond=plafond(),panneau=panneau(1.0),colonne=colonne())
    for n in sorted(P,key=lambda n:-P[n].h):
        o=P[n];C=o.C.copy();m=~o.M # la couleur déborde de la découpe : pas de liseré
        if m.any():_,l=cv2.distanceTransformWithLabels(m.astype('u1'),cv2.DIST_L2,3,labelType=cv2.DIST_LABEL_PIXEL);ix=np.zeros(l.max()+1,int);v=np.flatnonzero(~m);ix[l.ravel()[v]]=v;C=C.reshape(-1,3)[ix[l]]
        A.pose(n,C,o.normale())
    T=[paysage(k) for k in range(NB*2)]
    for k,t in enumerate(T):A.pose(f'pe{k}',t)
    nt=dict(gondole=1500,caisse=900,cote=300,fronton=1500,lambrequin=800,parapet=500,bandeau=700,panneau=350,colonne=200)
    for n,k in nt.items():
        X,N,U,F=P[n].maille(k,.028 if n not in('caisse','cote','panneau','bandeau') else 0,bande=.18 if n in('fronton','lambrequin','parapet','bandeau') else None);U=A.uv(n,U)
        RREF=3.02 if n=='parapet' else 5.3
        if n=='fronton':X,N=courbe(X,N,lambda y:5.30+.24*np.clip((y-3.6)/1.,0,1.2)**1.3)
        elif n in('lambrequin','bandeau'):X,N=courbe(X,N,5.30 if n[0]=='l' else 5.36)
        elif n=='parapet':X,N=courbe(X,N,3.02)
        G[n]=(X,N,U,F);print(n,len(X),len(F))
    # peintures : deux par travée, derrière le fronton
    q=[];RREF=5.3
    for k in range(NB*2):
        g=8;u,v=np.meshgrid(np.linspace(0,1,g),np.linspace(0,1,5));i=np.arange(4*(g-1));i=i+i//(g-1);f=np.r_[np.c_[i,i+g+1,i+1],np.c_[i,i+g,i+g+1]];U=np.c_[u.ravel(),v.ravel()];cx=W*.262*(1 if k%2 else -1);X=np.c_[cx+(U[:,0]-.5)*W*.40,4.03+(.5-U[:,1])*.56,np.full(len(U),-.012)];X,N=courbe(X,np.tile([0.,0,1],(len(X),1)),lambda y:5.30+.24*np.clip((y-3.6)/1.,0,1.2)**1.3);a=(k//2)*2*np.pi/NB;c,s=np.cos(a),np.sin(a);Q=lambda V:np.c_[V[:,0]*c+V[:,2]*s,V[:,1],-V[:,0]*s+V[:,2]*c];q.append((Q(X),Q(N),A.uv(f'pe{k}',U),f))
    o=0;Fs=[]
    for t in q:Fs.append(t[3]+o);o+=len(t[0])
    G['peintures']=tuple(np.concatenate([t[i] for t in q]) for i in range(3))+(np.concatenate(Fs),)
    np.savez('carrou/panneaux.npz',**{f'{n}_{i}':a for n,g in G.items() for i,a in enumerate(g)},plafond=np.array(A.R['plafond'])/A.n)
    cv2.imwrite('carrou/c.png',A.C[...,::-1].clip(0,255).astype('u1'));cv2.imwrite('carrou/n.png',A.N[...,::-1].clip(0,255).astype('u1'));print('atlas haut',A.y+A.l,{n:len(g[3]) for n,g in G.items()})
