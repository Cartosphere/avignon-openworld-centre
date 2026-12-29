"""Hôtel des Monnaies (1619), place du Palais : rez-de-chaussée à bossages, étage aveugle sculpté aux emblèmes des Borghèse, balustrade.
Implantation et hauteur : BD TOPO et LiDAR HD (balustrade à 45,1 m). Rez-de-chaussée : photos Panoramax, référence visuelle seulement. Figures sculptées : interprétées."""
import numpy as np
from prim import *
from stpierre import ruban
import horloge as HO
def oeuf(f,s,z,e,rs,rz,re,a=0.,n=9,k=6):
    """ellipsoïde dans le plan de la façade, tourné de a (radians, sens trigo vu de face)"""
    t=np.arange(n)*2*np.pi/n;V=[[0,-1,0]]+[[np.cos(x)*np.cos(p),np.sin(p),np.sin(x)*np.cos(p)] for p in np.linspace(-np.pi/2,np.pi/2,k+1)[1:-1] for x in t]+[[0,1,0]];V=np.array(V)*[rs,rz,re];m=len(V)-1
    F=[[0,1+j,1+(j+1)%n] for j in range(n)]+[q for r in range(k-2) for j in range(n) for q in([1+r*n+j,1+(r+1)*n+j,1+(r+1)*n+(j+1)%n],[1+r*n+j,1+(r+1)*n+(j+1)%n,1+r*n+(j+1)%n])]+[[m,1+(k-2)*n+(j+1)%n,1+(k-2)*n+j] for j in range(n)]
    c,d=np.cos(a),np.sin(a);X=V[:,0]*c-V[:,1]*d+s;Z=V[:,0]*d+V[:,1]*c+z;P=np.array([f.P(x,y,w) for x,y,w in zip(X,Z,V[:,2]+e)]);F=np.array(F);T=P[F];o=np.array(f.P(s,z,e));g=np.einsum('ij,ij->i',np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]),T.mean(1)-o)<0;F[g]=F[g][:,::-1];f.S.tri('pierre',P,F)
def tuyau(f,Q,R,n=7):
    """boyau le long de points (s,z,e), rayons R"""
    Q=np.asarray(Q,float);R=np.broadcast_to(R,len(Q));P=np.array([f.P(*q) for q in Q]);D=np.gradient(P,axis=0);D/=np.linalg.norm(D,axis=1,keepdims=True);N=np.array([*f.N,0.]);A=[]
    for p,d,r in zip(P,D,R):x=np.cross(d,N);x/=max(np.linalg.norm(x),1e-6);y=np.cross(d,x);A.append([p+(x*np.cos(t)+y*np.sin(t))*r for t in np.arange(n)*2*np.pi/n])
    V=np.array(A).reshape(-1,3);F=[]
    for i in range(len(P)-1):
        for j in range(n):a,b=i*n+j,i*n+(j+1)%n;F+=[[a,b,b+n],[a,b+n,a+n]]
    f.S.tri('pierre',V,F)
def lame(f,A,B,C,D,e0,e1):
    """plume : quadrilatère (s,z) épais entre e0 et e1"""
    q=[A,B,C,D];ar=sum(q[i][0]*q[(i+1)%4][1]-q[(i+1)%4][0]*q[i][1] for i in range(4));q=q if ar>0 else q[::-1];F=[f.P(*p,e1) for p in q];K=[f.P(*p,e0) for p in q];f.S.quad('pierre',F);f.S.quad('pierre',K[::-1])
    if HO.LEGER and e1-e0<.1:return
    for i in range(4):j=(i+1)%4;f.S.quad('pierre',[K[i],K[j],F[j],F[i]])
def plat(f,k):
    """copie de la façade dont les saillies sont multipliées par k (bas-relief)"""
    import copy
    g=copy.copy(f);g.P=lambda s,z,e:f.P(s,z,e*k);return g
def aile(f,s,z,e,g,h,L,dragon=False):
    """aile déployée du côté g, attachée à l'épaule (s,z) : plumes le long du bras, ou doigts et membrane"""
    P=lambda x,y:(s+g*h*x*.66,z+h*y*.92)
    if dragon:
        K=P(.30,.36);D=[P(.36,.60),P(.60,.42),P(.64,.12),P(.44,-.10),P(.16,-.12)];tuyau(f,[(*P(.03,0),e),(*P(.18,.24),e+.03),(*K,e+.04)],[h*.045,h*.038,h*.03],4 if L else 7)
        for k,q in enumerate(D[:4]):tuyau(f,[(*K,e+.03),(*q,e-.01)],[h*.022,h*.008],4 if L else 5)
        for a,b in zip(D,D[1:]):m=((a[0]+b[0])/2*.88+K[0]*.12,(a[1]+b[1])/2*.88+K[1]*.12);lame(f,K,a,m,K,e-.03,e+.01);lame(f,K,m,b,K,e-.03,e+.01)
        lame(f,P(.03,.02),K,D[4],P(.04,-.10),e-.03,e+.01);return
    B=[P(.04,.02),P(.20,.17),P(.36,.22),P(.46,.14)];tuyau(f,[(*b,e+.02) for b in B],[h*.06,h*.06,h*.05,h*.03],4 if L else 7);n=5 if L else 10
    for r,(l0,l1,w,de) in enumerate(((.40,.44,.062,0),(.22,.24,.055,.045))[:1 if L else 2]):
        for i in range(n):
            t=i/(n-1);x=t*3;k=min(int(x),2);u=x-k;o=np.array(B[k])*(1-u)+np.array(B[k+1])*u;a=np.radians(-86+(62 if r==0 else 55)*t**1.5);d=np.array([g*np.cos(a),np.sin(a)]);q=np.array([-d[1],d[0]])*h*w*(1.7 if L else 1)*.62;l=h*(l0+(l1-l0)*t)*(1 if t<.8 else .9);E_=o+d*l
            lame(f,tuple(o-q),tuple(o+q),tuple(E_+q*.75),tuple(E_-q*.75),e-.05+de+.004*(i%2),e-.005+de+.012*(i%2))
def aigle(f,s,z,e,g,h,L):
    """aigle dressé, ailes ouvertes, tête tournée du côté g ; z : pattes"""
    n,k=(6,4) if L else (10,7);c=z+h*.40;oeuf(f,s,c,e+h*.03,h*.155,h*.26,h*.13,0,n,k);oeuf(f,s+g*h*.03,c+h*.29,e+h*.05,h*.095,h*.14,h*.09,-g*.25,n,k);oeuf(f,s+g*h*.07,c+h*.40,e+h*.06,h*.085,h*.065,h*.065,0,n,k);tuyau(f,[(s+g*h*.12,c+h*.41,e+h*.06),(s+g*h*.18,c+h*.40,e+h*.06),(s+g*h*.20,c+h*.345,e+h*.06)],[h*.035,h*.027,.004],5)
    for q in(-1,1):aile(f,s,c+h*.06,e-.02,q,h,L);tuyau(f,[(s+q*h*.06,c-h*.18,e+h*.04),(s+q*h*.08,z+h*.09,e+h*.05),(s+q*h*.085,z,e+h*.09)],[h*.055,h*.035,h*.04],5)
    for i in range(3 if L else 5):t=(i/(2 if L else 4)-.5);lame(f,(s-h*.02,c-h*.18),(s+h*.02,c-h*.18),(s+t*h*.26+h*.035,z-h*.02),(s+t*h*.26-h*.035,z-h*.02),e-.05,e+.01)
def dragon(f,s,z,e,g,h,L):
    """dragon ailé, cou dressé, queue enroulée"""
    m=9 if L else 26;t=np.linspace(0,1,m);x=np.where(t<.45,h*(.34*np.cos(t/.45*np.pi*1.5)),h*(.02-.26*np.sin((t-.45)/.55*np.pi*1.15)));y=np.where(t<.45,h*(.10+.09*np.sin(t/.45*np.pi*2)),h*(.12+.66*(t-.45)/.55));w=np.interp(t,[0,.25,.5,.68,.85,1],[.015,.06,.155,.155,.085,.06])*h
    tuyau(f,[(s-g*a,z+b+.05*h,e+h*.06) for a,b in zip(x,y)],w,6 if L else 9);xe,ze=s-g*x[-1],z+y[-1]+.05*h;n,k=(6,4) if L else (9,6);oeuf(f,xe+g*h*.05,ze+h*.03,e+h*.07,h*.125,h*.08,h*.075,-g*.2,n,k);tuyau(f,[(xe+g*h*.08,ze+h*.03,e+h*.07),(xe+g*h*.17,ze+h*.035,e+h*.07),(xe+g*h*.22,ze+h*.02,e+h*.07)],[h*.045,h*.032,h*.012],5);tuyau(f,[(xe+g*h*.07,ze-h*.01,e+h*.07),(xe+g*h*.18,ze-h*.045,e+h*.07)],[h*.03,h*.01],5)
    for q in(-1,1):tuyau(f,[(xe-g*h*.01,ze+h*.07,e+h*.07+q*h*.03),(xe-g*h*.08,ze+h*.15,e+h*.07+q*h*.05)],[h*.022,.004],4);aile(f,s-g*h*.04,z+h*.42,e-.02,q,h*.9,L,True);tuyau(f,[(s+q*h*.07,z+h*.24,e+h*.10),(s+q*h*.11+g*h*.05,z+h*.11,e+h*.14),(s+q*h*.10+g*h*.09,z,e+h*.15)],[h*.055,h*.035,h*.04],5)
def guirlande(f,s0,s1,z0,z1,fl,L,r):
    """chute de fruits en feston, plus lourde au centre, rubans aux attaches"""
    n=8 if L else 96;t=np.linspace(.03,.97,n);q=4*t*(1-t);s=s0+(s1-s0)*t;z=z0+(z1-z0)*t-fl*q
    for i in range(n):
        R=(.17+.15*q[i])*(1.45 if L else r.uniform(.42,.78));p=0 if L else (.09+.26*q[i]);a,b=r.uniform(-p,p),r.uniform(-p,p);oeuf(f,s[i]+a,z[i]+b,.12+(.12*q[i]+.06)*(1-(a*a+b*b)/max(p*p*2,1e-6)*.7),R,R*r.uniform(.8,1.25),R*.9,r.uniform(-1,1),5 if L else 7,4 if L else 5)
    if not L:
        for i in range(0,n,3):
            a=r.uniform(0,6.28);d=np.array([np.cos(a),np.sin(a)])*(.26+.26*q[i]);p=np.array([-d[1],d[0]])*.32;c=np.array([s[i],z[i]]);lame(f,tuple(c-p*.3),tuple(c+d*.55-p),tuple(c+d*1.15),tuple(c+d*.55+p),.03,.10)
    for x,y,g in((s0,z0,-1),(s1,z1,1)):
        for k in(-1,1):tuyau(f,[(x,y+.1,.12),(x+k*.12,y-.35,.14),(x+k*.05,y-.75,.10),(x+k*.16,y-1.15,.08)][:3 if L else 4],[.05,.07,.06,.02][:3 if L else 4],4 if L else 6)
def facade(S,vit,L):
    a,c=(-13.2,-101.8),(-12.42,-80.5);f=HO.Fa(S,a,c,27.95,vit);W=f.L;m=W/2;r=np.random.default_rng(1619);E=.12;Z0,Z1,Z2,Z3=1.28,6.55,14.75,15.72
    X=[m-7.9,m-4.05,m+4.05,m+7.9];w=.63;b0,b1=1.75,4.15;vq=lambda s:np.array([[s-w,b0],[s+w,b0],[s+w,b1],[s-w,b1]]);pd=.98;pz=3.05
    f.mur(0,W,-1.2,Z2,[vq(s) for s in X]+[arc(m,pd,.02,pz,0,16)],ep=.5,fond=None)
    for s in X:
        HO.verre(f,vq(s),-.42);f.b(s-.035,s+.035,b0,b1,-.41,-.36);f.b(s-w,s+w,b0+1.55,b0+1.62,-.41,-.36)
        if vit or not L:
            for k in np.linspace(-w+.1,w-.1,7):S.tri('sombre',*barreau(f,s+k,b0,b1,-.12,.017))
            for z in(b0+.55,b0+1.2,b0+1.85):S.tri('sombre',*traverse(f,s-w,s+w,z,-.12,.02))
        f.b(s-w-.34,s+w+.34,b0-.3,b0-.02,0,.30);f.b(s-w-.28,s+w+.28,b0-.42,b0-.3,0,.2)
        for k in range(5):x=s+(k-2)*.30;lame(f,(x-.13,b1+.02),(x+.13,b1+.02),(x*1.0+(x-s)*.22+.155,b1+.55),(x+(x-s)*.22-.155,b1+.55),0,.10+(.07 if k==2 else 0))
        f.b(s-1.0,s+1.0,b1+.60,b1+.70,0,.22);f.b(s-1.12,s+1.12,b1+.70,b1+.84,0,.38);f.b(s-1.16,s+1.16,b1+.84,b1+.92,0,.42)
    # porte : vantaux, imposte, claveaux rayonnants
    HO.verre(f,arc(m,pd,.02,pz,0,16),-.46)
    if vit:vit('porte_c',f.q(m,-.40),f.g+.03,f.an,(1,2*pd,pz-.05),(.13,.17,.16))
    f.b(m-pd,m+pd,pz-.05,pz+.13,-.45,-.22);n=11
    for k in range(n):
        t0,t1=np.pi*k/n+.018,np.pi*(k+1)/n-.018;R0,R1=pd+.06,pd+(.98 if k%2 else .74)+(.28 if k==n//2 else 0);q=lambda t,R:(m+R*np.cos(t),pz+R*np.sin(t));lame(f,q(t0,R0),q(t0,R1),q(t1,R1),q(t1,R0),0,.15+(.12 if k==n//2 else 0))
    # soubassement et bossages en pointe de diamant
    for x0,x1 in((0,m-pd-.02),(m+pd+.02,W)):f.b(x0,x1,-1.2,Z0-.14,0,.16);f.b(x0,x1,Z0-.14,Z0,0,.22)
    nc=12;h=(Z1-Z0)/nc
    def libre(x0,x1,z0,z1):
        for s in X:
            for u0,u1,v0,v1 in((s-w-.30,s+w+.30,b0-.45,b1),(s-1.18,s+1.18,b1,b1+.95)):
                if x1>u0+.02 and x0<u1-.02 and z1>v0+.05 and z0<v1-.05:
                    if x0<u0-.18 and x1<=u1:x1=u0
                    elif x1>u1+.18 and x0>=u0:x0=u1
                    else:return None
        z=(z0+z1)/2;d=pd+.04 if z<pz-.1 else np.sqrt(max((pd+.9)**2-(max(z0,pz)-pz)**2,0))
        if d>0 and x1>m-d and x0<m+d:
            if x0<m-d-.18 and x1<m:x1=m-d
            elif x1>m+d+.18 and x0>m:x0=m+d
            else:return None
        return x0,x1
    def pierre(x0,x1,z0,z1,p):
        j=.025;x0+=j;x1-=j;z0+=j;z1-=j;b=min(.085,(x1-x0)*.3);o=[f.P(x0,z0,0),f.P(x1,z0,0),f.P(x1,z1,0),f.P(x0,z1,0)];i=[f.P(x0+b,z0+b,p),f.P(x1-b,z0+b,p),f.P(x1-b,z1-b,p),f.P(x0+b,z1-b,p)];S.quad('pierre',i)
        for k in range(4):l=(k+1)%4;S.quad('pierre',[o[k],o[l],i[l],i[k]])
    for k in range(nc):
        z0,z1=Z0+k*h,Z0+(k+1)*h;x=0.;i=k%2
        while x<W-.05:
            l=(5.2 if L else (1.12 if i%2 else .58)) if 0<x<W-1.2 else (1.05 if k%2 else .72);x1=min(W,x+l);x1=W if W-x1<.4 else x1
            if L:
                cuts=sorted({x,x1,*[v for s in X for v in(s-w-.3,s+w+.3) if x<v<x1],*[v for v in(m-pd-.04,m+pd+.04) if x<v<x1]})
                for u0,u1 in zip(cuts,cuts[1:]):
                    q=libre(u0,u1,z0,z1)
                    if q and q[1]-q[0]>.3 and k%2==0:f.b(*q,z0+.04,z1-.04,0,.12)
            else:
                q=libre(x,x1,z0,z1)
                if q and q[1]-q[0]>.2:pierre(*q,z0,z1,.14 if x==0 or x1==W else .11)
            x=x1;i+=1
    f.corniche(0,W,Z1,.02,.42,.55,.72)
    # étage : table d'inscription, armes des Borghèse, aigles, dragons et festons de fruits
    z=Z1+.72;f.b(0,W,z,z+.35,0,.14);tb=2.05;t0,t1=z+.75,z+3.05;f.b(m-tb,m+tb,t0,t1,0,.10)
    ruban(S,f.P,[(m-tb-.1,t0-.1),(m+tb+.1,t0-.1),(m+tb+.1,t1+.1),(m-tb-.1,t1+.1),(m-tb-.1,t0-.2)],0,.2,.2);f.b(m-tb-.45,m+tb+.45,t1+.22,t1+.36,0,.3);f.b(m-tb-.55,m+tb+.55,t1+.36,t1+.46,0,.4)
    if not L:
        for k in range(5): # lignes gravées
            y=t1-.38-k*.4;q=1.55-.22*(k%2);x=m-q
            while x<m+q-.1:l=r.uniform(.12,.34);f.b(x,min(x+l,m+q),y-.055,y+.055,.095,.115);x+=l+.09
    for g in(-1,1):
        lame(f,(m+g*(tb+.32),t0-.1),(m+g*(tb+.62),t0-.05),(m+g*(tb+.50),t1-.2),(m+g*(tb+.32),t1+.1),0,.24)
    # écu ovale : aigle et dragon des Borghèse
    b=plat(f,.85);y=t1+1.75;oeuf(b,m,y,.02,.72,.92,.2,0,8 if L else 20,4 if L else 8);ruban(S,b.P,[(m+.80*np.cos(v),y+1.0*np.sin(v)) for v in np.linspace(0,2*np.pi,9 if L else 29)],0,.26,.14)
    if not L:aigle(b,m,y+.18,.2,1,.58,False);dragon(b,m,y-.66,.2,1,.66,False)
    for g in(-1,1):
        s0,s1,s2=m+g*2.95,m+g*6.2,m+g*(W/2-.95);ze=z+2.55
        for p0,p1 in((s0,s1),(s1,s2)):guirlande(b,p0,p1,ze,ze,1.5,L,r)
        aigle(b,(s0+s1)/2,ze+.3,.17,-g,2.15,L);dragon(b,(s1+s2)/2,ze+.3,.15,-g,2.05,L)
        for k in range(0 if L else 17):zc=z+.38+k*.42;pierre(*((0,.62) if g<0 else (W-.62,W)),zc,zc+.42,.08) if zc+.42<Z2 else None
    f.corniche(0,W,Z2,.02,.55,.85,Z3-Z2+.02)
    # balustrade et ses quatre figures : dragons aux angles, aigles au centre
    P=[.5,m-3.5,m+3.5,W-.5];f.b(0,W,Z3,Z3+.14,-.42,.42)
    for p0,p1 in zip(P,P[1:]):f.balustrade(p0+.42,p1-.42,Z3+.14,0,1.12)
    for k,x in enumerate(P):
        f.b(x-.42,x+.42,Z3+.14,Z3+1.3,-.42,.42);f.b(x-.5,x+.5,Z3+1.3,Z3+1.45,-.5,.5);(dragon if k in(0,3) else aigle)(f,x,Z3+1.46,0,1 if k<2 else -1,1.65,L)
def barreau(f,s,z0,z1,e,r):
    c=f.q(s,e);o=np.array([[1,0],[0,1],[-1,0],[0,-1]])*r;V=[[*(c+f.u*a+f.N*b),f.g+z] for z in(z0,z1) for a,b in o];return V,[q for i in range(4) for q in([i,(i+1)%4,(i+1)%4+4],[i,(i+1)%4+4,i+4])]+[q[::-1] for q in[t for i in range(4) for t in([i,(i+1)%4,(i+1)%4+4],[i,(i+1)%4+4,i+4])]]
def traverse(f,s0,s1,z,e,r):
    V=[f.P(s,z+b*r,e+a*r) for s in(s0,s1) for a,b in((1,0),(0,1),(-1,0),(0,-1))];F=[q for i in range(4) for q in([i,(i+1)%4,(i+1)%4+4],[i,(i+1)%4+4,i+4])];return V,F+[q[::-1] for q in F]
