"""Bas de la façade d'entrée du Palais des Papes (porte des Champeaux) : neuf niches, glacis, baies, portail et passage vers la cour d'honneur.
Remplace le bas du relevé 3D, où visiteurs et panneaux s'étaient fondus dans le mur. Cotes : relevé de l'auteur (plans, niches, position des baies)
et photos Panoramax (formes) ; sculptures simplifiées, voûte du passage extrapolée. s = le long du mur, y = hauteur (origine 26 m NGF)."""
import numpy as np
from prim import *
import passage as PA,verger as VG
FER=(.022,.021,.020);YH=20.;SM=47.35;SOLY=6.42
NI=[(-.2,3.55,17.5),(5.1,8.95,17.6),(10.4,15.6,18.3),(17.,20.95,17.3),(22.3,26.2,17.2),(27.7,31.6,17.1),(33.1,36.6,17.0),(38.4,42.2,16.7),(43.8,47.2,16.5)] # bords et sommet
GL=[(7.7,9.9),(7.5,9.7),None,(7.3,9.6),(6.9,9.7),(6.6,9.5),(6.7,8.9),(6.7,8.4),(8.7,9.6)] # glacis : bas, haut
C0=12.95
class Pan:
    """plan de façade : repère (s,y,e) -> xyz"""
    def __init__(q,P,z,s0,e0,s1,e1):
        q.a,q.c=P(s0,e0),P(s1,e1);q.s0=s0;q.L=np.hypot(*(q.c-q.a));q.k=q.L/(s1-s0);q.u=(q.c-q.a)/q.L;q.N=np.array([q.u[1],-q.u[0]]);q.z=z
    def xy(q,s,e):return q.a+q.u*(s-q.s0)*q.k+q.N*e
    def p(q,s,y,e):return [*q.xy(s,e),q.z(y)]
def oriente(s,mat,Q,d):
    Q=np.asarray(Q,float);n=np.cross(Q[1]-Q[0],Q[2]-Q[0]);s.quad(mat,Q if n@np.asarray(d,float)>0 else Q[::-1])
def brise(c,w,yn,ya,n=12):
    """arc brisé de demi-largeur w, naissance yn, sommet ya : points de droite à gauche"""
    h=ya-yn;R=(h*h+w*w)/(2*w);t=np.linspace(0,np.arctan2(h,R-w) if R>w else np.pi/2,n//2+1);d=np.c_[c+w-R+R*np.cos(t),yn+R*np.sin(t)];d[-1]=[c,ya];g=np.c_[2*c-d[:,0],d[:,1]][::-1];return np.r_[d,g[1:]]
def baie(c,w,yb,yn,ya,n=12):return np.r_[[[c-w,yb],[c+w,yb]],brise(c,w,yn,ya,n)]
def carre(c,w,y,h):return np.array([[c-w/2,y],[c+w/2,y],[c+w/2,y+h],[c-w/2,y+h]])
def plaque(s,f,e,y0,y1,s0,s1,ouv,ep,fond='sombre'):
    O=[np.c_[(np.asarray(o)[:,0]-s0)*f.k,f.z(np.asarray(o)[:,1])] for o in ouv];mur(s,'pierre',f.xy(s0,e),f.xy(s1,e),f.z(y0),f.z(y1),O,ep,fond)
def moulure(s,f,Q,e,r,n=6,mat='pierre'):
    """boudin de rayon r le long d'une ligne (s,y) posée à la saillie e"""
    Q=np.asarray(Q,float);m=len(Q);T=np.gradient(Q,axis=0);T/=np.linalg.norm(T,axis=1,keepdims=True).clip(1e-9);M=np.c_[-T[:,1],T[:,0]];a=np.arange(n)*2*np.pi/n;X=np.array([[f.p(*(Q[i]+M[i]*r*np.cos(t)),e+r*np.sin(t)) for t in a] for i in range(m)]);c=X.mean(1)
    for i in range(m-1):
        for j in range(n):k=(j+1)%n;oriente(s,mat,[X[i,j],X[i,k],X[i+1,k],X[i+1,j]],X[i,j]+X[i,k]-2*c[i])
def bloc(s,f,s0,s1,y0,y1,e0,e1,mat='pierre'):boite(s,mat,f.xy((s0+s1)/2,(e0+e1)/2),f.u,abs(s1-s0)*f.k/2,abs(e1-e0)/2,f.z(y0),f.z(y1),True)
def relief(s,f,Q,e0,e1,mat='pierre'):
    """polygone (s,y) en saillie de e0 à e1"""
    Q=np.asarray(Q,float);m=len(Q);c=Q.mean(0)
    for i in range(m):
        a,b=Q[i],Q[(i+1)%m];d=np.array([b[1]-a[1],a[0]-b[0]]);d=d if d@((a+b)/2-c)>0 else -d;oriente(s,mat,[f.p(*a,e0),f.p(*b,e0),f.p(*b,e1),f.p(*a,e1)],[*(f.u*d[0]),d[1]])
    t=tr.triangulate(dict(vertices=Q,segments=[(i,(i+1)%m) for i in range(m)]),'p');V=np.array([f.p(*q,e1) for q in t['vertices']]);F=t['triangles'];n=np.cross(V[F[0][1]]-V[F[0][0]],V[F[0][2]]-V[F[0][0]]);s.tri(mat,V,F if n[:2]@f.N>0 else F[:,::-1])
def cadre(s,f,c,w,y,h,e,leger):
    """encadrement d'une petite baie : piédroits, appui et larmier"""
    if leger:bloc(s,f,c-w/2-.3,c+w/2+.3,y+h+.12,y+h+.24,e-.05,e+.14);return
    for g in(-1,1):bloc(s,f,c+g*(w/2+.02),c+g*(w/2+.15),y,y+h+.1,e-.05,e+.05)
    bloc(s,f,c-w/2-.15,c+w/2+.15,y+h,y+h+.12,e-.05,e+.05);bloc(s,f,c-w/2-.32,c+w/2+.32,y+h+.14,y+h+.25,e-.05,e+.15);bloc(s,f,c-w/2-.26,c+w/2+.26,y-.13,y,e-.05,e+.11)
def grille(L,f,c,w,y,h,e,ps=.13,py=.2):
    for x in np.arange(c-w/2,c+w/2+.01,ps):L.poutre(f.p(x,y,e),f.p(x,y+h,e),.018,.018,FER)
    for v in np.arange(y,y+h+.01,py):L.poutre(f.p(c-w/2,v,e),f.p(c+w/2,v,e),.018,.018,FER)
def archere(s,f,c,y,h,e):
    for a,b,o,q in((c-.035,c+.035,y,y+h),(c-.17,c+.17,y+h*.5,y+h*.5+.07),(c-.09,c+.09,y,y+.05),(c-.09,c+.09,y+h-.05,y+h)):oriente(s,'sombre',[f.p(a,o,e+.012),f.p(b,o,e+.012),f.p(b,q,e+.012),f.p(a,q,e+.012)],[*f.N,0])
def ecu(s,f,c,y,e,leger):
    """armes de Clément VI : bande et six roses, sous une tiare et deux clés (dessin simplifié)"""
    w,h=.36,1.02;n=6 if leger else 14;A=brise(c,.52,y+1.42,y+1.95,n)
    relief(s,f,[[c-.52,y-.08],[c+.52,y-.08],[c+.52,y+.0],[c-.52,y+.0]],e-.05,e+.16)
    moulure(s,f,np.r_[[[c+.5,y]],A*[1,1]-[0,0],[[c-.5,y]]],e+.05,.065,4 if leger else 6);t=np.linspace(0,1,2 if leger else 6)
    B=[[c-w,y+h],[c+w,y+h],[c+w,y+h*.48]]+[[c+w*(1-q**1.7),y+h*.48-(h*.48-.06)*q] for q in t[1:]]+[[c-w*(1-q**1.7),y+h*.48-(h*.48-.06)*q] for q in t[::-1][1:-1]]+[[c-w,y+h*.48]];relief(s,f,B,e-.02,e+.09)
    if leger:return
    relief(s,f,[[c-w+.01,y+h-.02],[c-w+.15,y+h-.02],[c+w-.03,y+.42],[c+w-.06,y+.33]],e+.08,e+.115)
    for a,b in((.02,.86),(.22,.80),(.235,.58),(-.25,.60),(-.17,.38),(.0,.22)):
        o=np.arange(8)*np.pi/4;relief(s,f,np.c_[c+a+.062*np.cos(o),y+b+.062*np.sin(o)],e+.08,e+.12);relief(s,f,np.c_[c+a+.025*np.cos(o),y+b+.025*np.sin(o)],e+.11,e+.135)
    for g in(-1,1):moulure(s,f,[[c-g*.3,y+h+.03],[c+g*.27,y+h+.30]],e+.05,.022,5)
    relief(s,f,[[c-.15,y+h+.16],[c+.15,y+h+.16],[c+.18,y+h+.30],[c+.12,y+h+.47],[c,y+h+.56],[c-.12,y+h+.47],[c-.18,y+h+.30]],e-.02,e+.10)
    for v in(.17,.28,.40):bloc(s,f,c-.18+.1*(v-.17),c+.18-.1*(v-.17),y+h+v,y+h+v+.035,e+.08,e+.125)
def portail(s,f,e,L,leger):
    """ébrasement à voussures, grille et passage voûté jusqu'à la cour d'honneur"""
    c=C0;n=8 if leger else 20;OR=[(2.12,0.),(1.93,.16),(1.76,.40),(1.60,.66),(1.46,.95)];yn=9.35;k=1.12;Y0=5.9;O=lambda w:np.r_[[[c+w,Y0]],brise(c,w,yn,yn+w*k,n),[[c-w,Y0]]]
    for (w0,d0),(w1,d1) in zip(OR[:-1],OR[1:]):
        a,b=O(w0),O(w1)
        for i in range(len(a)-1):
            m=np.array([c,yn-1.])-(b[i]+b[i+1])/2;oriente(s,'pierre',[f.p(*a[i],e-d0-.12*(d0==0)),f.p(*a[i+1],e-d0-.12*(d0==0)),f.p(*b[i+1],e-d0-.12*(d0==0)),f.p(*b[i],e-d0-.12*(d0==0))],[*f.N,0]);oriente(s,'pierre',[f.p(*b[i],e-d0),f.p(*b[i+1],e-d0),f.p(*b[i+1],e-d1),f.p(*b[i],e-d1)],[*(f.u*m[0]),m[1]])
        if not leger:moulure(s,f,b,e-d0-.02,.055)
    moulure(s,f,O(2.2)[1:-1],e+.05,.075,4 if leger else 7)
    if not leger: # rang de feuillages entre deux boudins
        A=brise(c,2.03,yn,yn+2.03*k,60);g=np.random.default_rng(5)
        for q,t in zip(A[1:-1],np.diff(A,axis=0)):
            t=t/np.hypot(*t);m=np.array([-t[1],t[0]]);r=.052;relief(s,f,[q-t*r*1.1,q+m*r*g.uniform(.7,1.2),q+t*r*1.1,q-m*r*g.uniform(.7,1.2)],e-.13,e-.04+g.uniform(-.02,.02))
        for g_ in(-1,1):bloc(s,f,c+g_*1.44,c+g_*2.16,yn-.13,yn,e-.92,e-.02)
    # passage : l'intérieur de l'aile est évidé jusqu'au mur sur cour, 15 m plus loin
    e0,e1=e-.95,-16.9;W=1.95;hv=2.95;zf=lambda q:float(np.interp(-q,[0,2,5,8,11,14,17],[6.45,6.52,6.66,6.86,7.08,7.38,7.58]));an=np.linspace(e0,e1,3 if leger else 8);V=lambda q:np.r_[[[c+W,zf(q)-.3]],brise(c,W,zf(q)+hv,zf(q)+hv+2.05,n),[[c-W,zf(q)-.3]]]
    for a,b in zip(an[:-1],an[1:]):
        A,B=V(a),V(b)
        for i in range(len(A)-1):m=np.array([c,9.])-(A[i]+A[i+1])/2;oriente(s,'pierre',[f.p(*A[i],a),f.p(*A[i+1],a),f.p(*B[i+1],b),f.p(*B[i],b)],[*(f.u*m[0]),m[1]])
        if not leger and a!=e0: # arcs doubleaux
            A=V(a);R=np.array([c,zf(a)+hv])+(A-[c,zf(a)+hv])*[.90,.93]
            for i in range(len(A)-1):
                m=np.array([c,9.])-(A[i]+A[i+1])/2;oriente(s,'pierre',[f.p(*R[i],a-.2),f.p(*R[i+1],a-.2),f.p(*R[i+1],a+.2),f.p(*R[i],a+.2)],[*(f.u*m[0]),m[1]])
                for g in(-1,1):oriente(s,'pierre',[f.p(*R[i],a+g*.2),f.p(*R[i+1],a+g*.2),f.p(*A[i+1],a+g*.2),f.p(*A[i],a+g*.2)],[*(f.N*g),0])
    a=np.r_[[e+.35],an];oriente(s,'pierre',[f.p(c-2.05,zf(a[0])-.8,a[0]),f.p(c+2.05,zf(a[0])-.8,a[0]),f.p(c+2.05,zf(a[0]),a[0]),f.p(c-2.05,zf(a[0]),a[0])],[*f.N,0]) # contremarche du seuil
    for q,r in zip(a[:-1],a[1:]):w=2.05 if q>e0 else W;oriente(s,'taille_sol' if 0 else 'pierre',[f.p(c-w,zf(q)+.0,q),f.p(c+w,zf(q)+.0,q),f.p(c+w,zf(r),r),f.p(c-w,zf(r),r)],[0,0,1])
    # revers de la grille : raccord entre l'ébrasement (1,46) et la voûte (1,95)
    a,b=O(1.46),V(e0)
    if len(a)==len(b):
        for i in range(len(a)-1):oriente(s,'pierre',[f.p(*a[i],e0),f.p(*a[i+1],e0),f.p(*b[i+1],e0-.01),f.p(*b[i],e0-.01)],[*-f.N,0])
    # mur sur cour : encadrement plaqué autour du percement
    yf=zf(e1);q=baie(c,W-.12,yf-.4,yf+hv-.1,yf+hv+1.8,n)
    PT=lambda d:[f.xy(c+2.6,d),f.xy(c-2.6,d)];o=np.c_[(c+2.6-q[:,0])*f.k,f.z(q[:,1])];mur(s,'pierre',*PT(e1-.05),f.z(yf-.5),f.z(yf+5.6),[o],.3,None,True)
    # grille : imposte fixe, deux vantaux ouverts vers l'intérieur
    ye=9.45;eg=e-.99;p=.24 if leger else .125
    for x in np.arange(c-1.4,c+1.41,p):
        yh=yn+1.46*k*np.sqrt(max(0,1-((abs(x-c))/1.5)**1.75))
        if yh>ye+.05:L.poutre(f.p(x,ye,eg),f.p(x,yh,eg),.022,.022,FER)
    L.poutre(f.p(c-1.47,ye,eg),f.p(c+1.47,ye,eg),.05,.09,FER)
    for g in(-1,1):
        h=np.array([c+g*1.42,eg-.03]);d=np.array([-g*np.cos(np.radians(78)),-np.sin(np.radians(78))]);Q=lambda t,y:f.p(h[0]+d[0]*t,y,h[1]+d[1]*t);b=lambda t:zf(h[1]+d[1]*t)+.06
        for t in np.arange(0,1.39,p):L.poutre(Q(t,b(t)),Q(t,ye-.06),.022,.022,FER)
        for t in(0,1.38):L.poutre(Q(t,b(t)),Q(t,ye-.06),.05,.05,FER)
        for y in(b(0)+.06,b(0)+1.05,ye-.1):L.poutre(Q(0,y),Q(1.38,y),.035,.06,FER)
        L.poutre(Q(0,b(0)+.1),Q(1.38,ye-.15),.03,.05,FER)
def porte_est(s,f,e,L,leger,zs):
    """porte haute de la dernière travée et son escalier métallique"""
    c,w,yb=46.05,.56,5.2;Y=baie(c,w,yb,7.0,7.95,6 if leger else 12)
    plaque(s,f,e,0.,8.7,43.8,47.2,[Y],.4);moulure(s,f,np.r_[[[c+w+.05,yb]],brise(c,w+.05,7.,8.02,6 if leger else 12),[[c-w-.05,yb]]],e+.01,.05,4)
    y0=zs-.05;x1,x0=45.3,45.3-(yb-y0)*1.45;N=max(4,int((yb-y0)/.18));d0,d1=e+.12,e+1.25;M=lambda x,y,d:f.p(x,y,d)
    for d in(d0,d1):L.poutre(M(x0,y0+.05,d),M(x1,yb-.08,d),.05,.24,FER)
    for i in range(N if not leger else N//2):t=(i+.5)/(N if not leger else N//2);x,y=x0+(x1-x0)*t,y0+(yb-y0)*t;L.poutre(M(x,y,d0),M(x,y,d1),.27,.035,FER)
    L.poutre(M(x1,yb-.06,(d0+d1)/2),M(47.1,yb-.06,(d0+d1)/2),1.18,.1,FER)
    for x in(x1+.1,47.0):L.poutre(M(x,y0-.2,d1-.05),M(x,yb,d1-.05),.08,.08,FER)
    for h in(.95,.5):L.poutre(M(x0,y0+h,d1),M(x1,yb+h,d1),.04,.04,FER);L.poutre(M(x1,yb+h,d1),M(47.1,yb+h,d1),.04,.04,FER);L.poutre(M(47.1,yb+h,d1),M(47.1,yb+h,d0),.04,.04,FER)
    for t in np.linspace(0,1,3 if leger else 7):L.poutre(M(x0+(x1-x0)*t,y0+(yb-y0)*t,d1),M(x0+(x1-x0)*t,y0+(yb-y0)*t+.95,d1),.035,.035,FER)
def place(s,P,z,leger,zs):
    """P(s,e)->xy, z(y)->altitude, zs(s)->hauteur du sol au pied"""
    # couloir percé à travers l'aile, avant de poser quoi que ce soit
    g=(PA.P0,PA.U,PA.V,PA.LO,PA.HT);o=np.asarray(P(C0,0.));i=np.asarray(P(C0,-1.))-o;PA.P0,PA.U,PA.V,PA.LO,PA.HT=o,i,np.array([-i[1],i[0]]),17.,5.05
    try:n=PA.perce(s,-1.,17.4,1.93,lambda a:z(SOLY-.2)+1.05*np.clip((a-1)/16,0,1));PA.HT=9.;PA.perce(s,.3,16.6,1.9,lambda a:z(SOLY-4.),tuple(k for k in s.m if k!='sol'))
    finally:PA.P0,PA.U,PA.V,PA.LO,PA.HT=g
    L=VG.Lot();F1=Pan(P,z,-.45,.484,37.05,-.716);F2=Pan(P,z,36.75,.47,SM+.1,.23);ar=8 if leger else 16
    for f,ns,s0,s1 in((F1,range(0,7),-.45,37.05),(F2,(7,8),36.75,SM+.1)):
        O=[]
        for k in ns:
            a,b,ya=NI[k];w=(b-a)/2;c=(a+b)/2;yn=ya-w*1.17;yb=GL[k][0] if GL[k] else 1.
            O.append(baie(c,w,yb,yn,ya,ar))
        plaque(s,f,0.,.8,YH,s0,s1,O,.92 if f is F1 else .74,None)
        # larmier de la coursière et dessus en pente
        m0,m1=s0-.0,s1+.0;D=3.6
        for Q,d in(([f.p(m0,YH,.0),f.p(m1,YH,.0),f.p(m1,YH,.24),f.p(m0,YH,.24)],[0,0,-1]),([f.p(m0,YH,.24),f.p(m1,YH,.24),f.p(m1,YH+.14,.24),f.p(m0,YH+.14,.24)],[*f.N,0]),([f.p(m0,YH+.14,.24),f.p(m1,YH+.14,.24),f.p(m1,YH+.42,-D),f.p(m0,YH+.42,-D)],[0,0,1])):oriente(s,'pierre',Q,d)
    # doublure derrière le pied du relief conservé : la simplification y rogne le bord
    R_=np.concatenate([q[0] for q in s.m.get('reliefD',[])]) if s.m.get('reliefD') else np.zeros((0,3));o0=np.asarray(P(0.,0.));us=np.asarray(P(1.,0.))-o0;ne=np.asarray(P(0.,1.))-o0;sr=(R_[:,:2]-o0)@us;er=(R_[:,:2]-o0)@ne;yr=R_[:,2]-z(0.);sb=np.arange(-.45,SM,1.2);eb=[]
    for a_ in sb:
        k=(np.abs(sr-a_-.6)<1.4)&(yr>YH-.1)&(yr<YH+1.6);eb.append(np.percentile(er[k],12)-.12 if k.sum()>3 else np.nan)
    eb=np.array(eb);k=np.isfinite(eb);print('champeaux : doublure du relief',k.sum(),'/',len(eb),np.round(eb[k][::6],2))
    if k.any():
        eb=np.interp(sb,sb[k],eb[k])
        for i in range(len(sb)-1):
            q0,q1=P(sb[i],eb[i]),P(sb[i+1],eb[i+1]);oriente(s,'pierre',[[*q0,z(YH-.6)],[*q1,z(YH-.6)],[*q1,z(YH+1.5)],[*q0,z(YH+1.5)]],[*ne,0])
    oriente(s,'pierre',[F2.p(36.75,.8,0),F2.p(36.75,YH,0),F2.p(36.75,YH,-1.6),F2.p(36.75,.8,-1.6)],[*-F2.u,0]) # flanc du contrefort en avant
    B={0:[('c',3.0,10.8,.4,.75)],1:[('v',8.25,12.0,.8,1.55),('a',6.1,14.9,1.3),('a',7.95,14.9,1.3)],3:[('v',18.68,11.75,.85,1.75),('c',19.9,9.8,.42,.9),('a',18.3,14.75,1.3),('a',19.55,14.75,1.3)],
       4:[('v',24.6,11.8,.8,1.7),('c',25.25,9.4,.42,.9)],5:[('v',29.9,10.5,.6,1.6),('c',29.75,8.05,.32,.7),('c',30.6,14.6,.42,1.1)],7:[('c',40.,13.2,.32,.65),('c',39.95,8.05+.4,.3,.6)],8:[('v',45.3,12.4,.65,1.5)]}
    for k,(a,b,ya) in enumerate(NI):
        f=F1 if k<7 else F2;e=-.92 if k<7 else -.74;c=(a+b)/2;w=(b-a)/2;yn=ya-w*1.17;ouv=[]
        for t in B.get(k,[]):
            if t[0] in 'vc':ouv.append(carre(t[1],t[3],t[2],t[4]))
        if k==2:ouv+=[np.r_[[[C0-2.12,.9],[C0+2.12,.9]],brise(C0,2.12,9.35,9.35+2.12*1.12,8 if leger else 20)],baie(C0,.80,15.5,16.95,17.75,ar)]
        if k==6:cg=34.95;ouv.append(baie(cg,.80,9.9,12.4,13.75,ar))
        Q=[o for i,o in enumerate(ouv) if not(k==2 and i==0)]
        # fond de la niche ; le portail est un vrai vide, les autres baies sont vitrées
        if k==2:
            m=9.35+2.12*1.12+.12
            def nu(y0,y1,oo,fond):plaque(s,f,e,y0,y1,a-.02,b+.02,oo,.12 if fond is None else .3,fond)
            po=ouv[0].copy();po[:2,1]=.95;nu(.8,m,[po],None);nu(m,ya+.05,Q,'sombre')
        elif k==8:plaque(s,f,e,8.6,ya+.05,a-.02,b+.02,Q,.3)
        else:plaque(s,f,e,GL[k][0]-.3,ya+.05,a-.02,b+.02,Q,.3)
        if GL[k]:
            y0,y1=GL[k];oriente(s,'pierre',[f.p(a,y0,0),f.p(b,y0,0),f.p(b,y1,e),f.p(a,y1,e)],[*f.N,1])
        for t in B.get(k,[]):
            if t[0]=='v':
                cadre(s,f,t[1],t[3],t[2],t[4],e,leger)
                if not leger:grille(L,f,t[1],t[3]-.04,t[2]+.02,t[4]-.04,e-.12)
            if t[0]=='a':archere(s,f,t[1],t[2],t[3],e)
        for x,g in((a,-1),(b,1)): # imposte sculptée à la naissance de l'arc
            if x>.3:bloc(s,f,x-g*.13,x+g*.06,yn-.2,yn,e*.35,.05)
        if not leger:moulure(s,f,brise(c,w+.02,yn,ya+.02,ar),.0,.05,5)
        if k==2:
            portail(s,f,e,L,leger);ecu(s,f,C0,12.1,e,leger);cy=15.5
            for d in(0.,):bloc(s,f,C0-.05,C0+.05,cy,17.0,e-.24,e-.06)
            for y in(16.22,16.95):bloc(s,f,C0-.8,C0+.8,y-.045,y+.045,e-.24,e-.08)
            if not leger:
                for g in(-1,1):moulure(s,f,brise(C0+g*.40,.34,16.98,17.4,8),e-.12,.03,5);moulure(s,f,[[C0+g*.9,cy],[C0+g*.9,16.95]],e+.04,.055)
                o=np.arange(9)*np.pi/4;moulure(s,f,np.c_[C0+.13*np.cos(o),17.45+.13*np.sin(o)],e-.12,.028,5)
            moulure(s,f,brise(C0,.93,16.95,17.92,ar),e+.05,.075,4 if leger else 6);bloc(s,f,C0-1.12,C0+1.12,cy-.16,cy,e-.05,e+.16)
        if k==6:
            bloc(s,f,cg-.05,cg+.05,9.9,12.4,e-.24,e-.06);moulure(s,f,np.r_[[[cg+.88,9.9]],brise(cg,.88,12.4,13.85,ar),[[cg-.88,9.9]]],e+.04,.06,4 if leger else 6);bloc(s,f,cg-1.,cg+1.,9.72,9.9,e-.05,e+.15)
            if not leger:
                for g in(-1,1):moulure(s,f,brise(cg+g*.4,.35,12.3,12.85,8),e-.12,.03,5);t=np.linspace(0,1,9);moulure(s,f,np.c_[cg+g*1.05*(1-t)**1.6,12.5+2.15*t**1.1],e+.07,.05,5)
                o=np.arange(9)*np.pi/4;moulure(s,f,np.c_[cg+.27*np.cos(o),13.15+.27*np.sin(o)],e-.12,.03,5);relief(s,f,[[cg-.13,14.72],[cg,14.56],[cg+.13,14.72],[cg,15.]],e,e+.12);grille(L,f,cg,1.75,9.65,2.1,e+.28,.17,.19)
    oriente(s,'pierre',[F2.p(SM,.8,-.8),F2.p(SM,.8,1.75),F2.p(SM,YH+.4,1.75),F2.p(SM,YH+.4,-.8)],[*-F2.u,0]) # retour de la tour
    porte_est(s,F2,-.12,L,leger,zs(43.));L.pose(s,'mobilier');print('porte des Champeaux : passage ouvert,',n,'triangles découpés')
