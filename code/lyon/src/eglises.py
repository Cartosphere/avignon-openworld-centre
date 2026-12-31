"""Cinq églises redessinées : Saint-Didier, Saint-Agricol, l'Oratoire, Saint-Charles, Saint-Symphorien-les-Carmes.
Volumes, pentes et crêtes : LiDAR HD et BD TOPO. Façades : dessin d'après photos Panoramax et Wikimedia Commons (référence visuelle),
ornements simplifiés ; parties non visibles sur les photos extrapolées. Coordonnées du secteur centre, déposées avec un décalage."""
import numpy as np,triangle as tr
from prim import *
from ordre import *
from stpierre import pinacle
PIED=1.2
def contour(xm,w,z0,zs,p=.5,n=12):
    """arc d'un pied à l'autre, de gauche à droite"""
    q=np.array(arc(xm,w,z0,zs,p,n),float);h=q[q[:,1]>zs-1e-6];h=h[np.argsort(h[:,0])];return np.r_[[[xm-w,z0]],h,[[xm+w,z0]]]
class Mur(Fac):
    """façade : on note les ouvertures, on perce, puis on pose les détails"""
    def __init__(o,*a,**k):super().__init__(*a,**k);o.O=[];o.D=[]
    def baie(o,x,w,z0,zs,p=.5,nx=2,nz=5,cadre=.16,e=-.32,c=(.17,.16,.15),appui=True,verre=VERRE):
        q=np.array(arc(x,w,z0,zs,p,12));o.O.append(q)
        def d():
            o.croisee(q,e,c,nx,nz,.05,verre)
            if cadre:o.ruban(contour(x,w+cadre/2,z0,zs,p),-.02,.08,cadre)
            if appui:o.bx(x-w-.2,x+w+.2,z0-.18,z0,.14)
        o.D.append(d)
    def rectangle(o,x,w,z0,z1,nx=2,nz=3,c=(.30,.29,.27),grille=False):
        q=R_(x-w,x+w,z0,z1);o.O.append(q)
        def d():
            o.croisee(q,-.3,c,nx,nz,.06);o.ruban([(x-w-.1,z0),(x-w-.1,z1+.1),(x+w+.1,z1+.1),(x+w+.1,z0)],-.02,.08,.2);o.bx(x-w-.22,x+w+.22,z0-.18,z0,.16)
            if grille:
                for k in np.linspace(x-w,x+w,9)[1:-1]:o.peint(k-.014,k+.014,z0,z1,.03,.0,(.03,.03,.03))
                for z in np.linspace(z0,z1,6)[1:-1]:o.peint(x-w,x+w,z-.014,z+.014,.035,.005,(.03,.03,.03))
        o.D.append(d)
    def fin(o,z0,z1=0,prof=None,ep=.6,dos=False):
        o.perce(o.O,z0,z1,ep=ep,prof=prof,dos=dos);[d() for d in o.D];return o
def vantaux(F,x,w,z0,z1,e,c,nz=5,nx=2,motif='diamant',arc_=None):
    """deux vantaux de bois à caissons"""
    brun=lambda k:(max(k[0],k[2]+.085),max(k[1],k[2]+.022),k[2]) # assez brun pour ne pas passer pour une vitre éclairée la nuit
    c=np.array(c);f=brun(c*.72);h=brun(np.minimum(c*1.28,1));c=np.array(brun(c));q=R_(x-w,x+w,z0,z1) if arc_ is None else arc_;F.plaque(q,e,tuple(c))
    for g in(-1,1):
        a,b=(x-w,x) if g<0 else (x,x+w);px=(b-a-.1)/nx
        for i in range(nx):
            for j in range(nz):
                u0=a+.05+px*i+.05;u1=u0+px-.1;v0=z0+.12+(z1-z0-.2)*j/nz+.04;v1=z0+.12+(z1-z0-.2)*(j+1)/nz-.04;F.peint(u0,u1,v0,v1,e+.045,e-.01,h)
                if motif=='diamant':m,k=(u0+u1)/2,(v0+v1)/2;r=min(u1-u0,v1-v0)*.42;F.plaque([(m-r,k),(m,k-r),(m+r,k),(m,k+r)],e+.075,f)
                elif u1-u0>.3:F.peint(u0+.09,u1-.09,v0+.09,v1-.09,e+.075,e+.03,tuple(c))
    F.peint(x-.045,x+.045,z0,z1,e+.09,e-.01,f)
def statue(s,p,z,h,n=9,mat='pierre'):
    """figure drapée très simplifiée"""
    r=h*.15;tour(s,mat,p,[(r*1.05,z),(r*1.1,z+h*.06),(r*.92,z+h*.3),(r*.95,z+h*.5),(r*1.05,z+h*.68),(r*.75,z+h*.79),(r*.3,z+h*.83)],n);tour(s,mat,p,[(.01,z+h*.80),(r*.42,z+h*.86),(r*.47,z+h*.92),(r*.3,z+h*.98),(0,z+h)],n)
def portail(F,x,W,zs,p,n,pas,h,dw,dh,bois,tympan=True,niche=True,socle=.7,nz=5,diam='diamant',trumeau=False):
    """portail gothique : n voussures en retrait, piédroits à colonnettes, tympan et vantaux. À appeler avant fin()"""
    F.O.append(np.array(arc(x,W,0,zs,p,16)))
    def d():
        prof=n*h
        for k in range(n):
            w=W-pas*(k+.5);F.ruban(contour(x,w,0,zs,p,14),-prof-.1,-h*(k+1)+.02,pas+.01);F.ruban(contour(x,w+pas*.22,socle,zs,p,14),-h*(k+1)-.02,-h*(k+1)+.13,pas*.42)
            for g in(-1,1):xx=x+g*w;F.bx(xx-pas*.5,xx+pas*.5,0,socle,-h*(k+1)+.12,-prof);F.bx(xx-pas*.56,xx+pas*.56,zs-.3,zs-.02,-h*(k+1)+.16,-prof);F.bx(xx-pas*.5,xx+pas*.5,socle,socle+.12,-h*(k+1)+.16,-prof)
        wi=W-pas*n;e=-prof+.02;q=np.array(arc(x,wi+.03,dh,zs,p,14)) if dh<zs else np.array([(a,b) for a,b in arc(x,wi+.03,0,zs,p,14) if b>=zs-1e-6]);
        if tympan:F.plaque(q,e,'pierre');F.bx(x-wi-.02,x+wi+.02,dh,dh+.34,e+.12,e-.3);F.bx(x-wi-.02,x+wi+.02,dh+.34,dh+.44,e+.2,e-.3)
        for g in(-1,1):
            a,b=sorted((x+g*dw,x+g*(wi+.02)))
            if b-a>.03:F.bx(a,b,0,dh,e+.06,e-.3)
        if trumeau:
            for g in(-1,1):m=x+g*(dw/2+.13);l=dw/2-.13;vantaux(F,m,l,0,dh,e-.2,bois,nz,1,diam)
            F.bx(x-.26,x+.26,0,dh+.3,e+.16,e-.3);F.bx(x-.4,x+.4,0,1.15,e+.3,e-.3);F.bx(x-.34,x+.34,1.15,1.3,e+.36,e-.3);P=F.P(x,0,e+.2);statue(F.s,np.array(P[:2]),F.g+1.35,1.55);F.bx(x-.3,x+.3,3.05,3.4,e+.42,e-.1)
        else:vantaux(F,x,dw,0,dh,e-.2 if tympan else e-.05,bois,nz,2,diam)
        if niche:P=F.P(x,0,e+.24);F.bx(x-.26,x+.26,dh+.44,dh+.62,e+.42,e);statue(F.s,np.array(P[:2]),F.g+dh+.62,min(1.6,(zs+W*.75-dh)*.75))
        F.ruban(contour(x,W+.14,socle,zs,p,16),-.02,.16,.24);F.ruban(contour(x,W+.34,zs-.05,zs,p,16),-.02,.24,.14)
        for g in(-1,1):F.bx(x+g*(W+.14)-.16,x+g*(W+.14)+.16,-PIED,socle,.22)
        F.bx(x-W,x+W,-PIED,.05,.12,-prof-.4)
    F.D.append(d)
def oculus(F,x,z,r,ray=8,ann=3,cadre=.34,c=(.12,.12,.13)):
    t=np.linspace(0,2*np.pi,33)[:-1];q=np.c_[x+r*np.cos(t),z+r*np.sin(t)];F.O.append(q)
    def d():
        F.plaque(q,-.42,'sombre');T=np.linspace(0,2*np.pi,33);k=lambda a:[(x+a*np.cos(u),z+a*np.sin(u)) for u in T]
        F.ruban(k(r+cadre/2),-.02,.14,cadre);F.ruban(k(r+cadre+.06),-.02,.22,.14);F.ruban(k(r-.09),-.5,-.12,.2)
        for i in range(1,ann):F.ruban(k(r*i/ann),-.42,-.36,.045,None,c)
        for i in range(ray):a=np.pi*2*i/ray;F.ruban([(x+.12*np.cos(a),z+.12*np.sin(a)),(x+(r-.1)*np.cos(a),z+(r-.1)*np.sin(a))],-.42,-.36,.045,None,c)
    F.D.append(d)
def rose(F,x,z,r,n=8):
    t=np.linspace(0,2*np.pi,41)[:-1];q=np.c_[x+r*np.cos(t),z+r*np.sin(t)];F.O.append(q)
    def d():
        F.plaque(q,-.55,'sombre');T=np.linspace(0,2*np.pi,41);k=lambda a,xx=x,zz=z,TT=T:[(xx+a*np.cos(u),zz+a*np.sin(u)) for u in TT]
        for a,l,e0,e1 in((r+.17,.34,-.02,.16),(r+.42,.16,-.02,.26),(r-.08,.18,-.6,-.1),(r-.26,.14,-.6,-.28)):F.ruban(k(a),e0,e1,l)
        F.ruban(k(r*.17),-.6,-.3,.1)
        for i in range(n):
            a=2*np.pi*(i+.5)/n;b=np.pi/n;R=r-.3
            for g in(-1,1): # pétale en flamme
                l=np.linspace(0,1,8);w=np.sin(np.pi*l**.75)*b*.86;F.ruban([(x+(r*.2+(R-r*.2)*v)*np.cos(a+g*y),z+(r*.2+(R-r*.2)*v)*np.sin(a+g*y)) for v,y in zip(l,w)],-.6,-.32,.1)
            m=a+b;F.ruban(k(r*.09,x+R*.86*np.cos(m),z+R*.86*np.sin(m),np.linspace(0,2*np.pi,9)),-.6,-.34,.07)
    F.D.append(d)
def toiture(s,P,h,mat='toit'):
    P=np.asarray(P,float);n=len(P);t=tr.triangulate(dict(vertices=P,segments=[(i,(i+1)%n) for i in range(n)]),'p');v=t['vertices'][:,:2];f=t['triangles'];T=v[f];k=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]);f=np.where((k>0)[:,None],f,f[:,::-1]);V=np.c_[v,[h(*p) for p in v]]
    s.add(mat,V,f,V[:,:2]) if mat=='toit' else s.tri(mat,V,f)
def corps(s,P,zb,h,sauf=(),mat='toit',cor=((.16,.10),(.18,.2)),deb=.12,ouv={},g=0.):
    """volume : anneau trigo, h(x,y) = altitude de la couverture ; ouv = {arête: fonction(Mur)}"""
    P=np.asarray(P,float);n=len(P);h_=h if callable(h) else (lambda x,y:h)
    for i in range(n):
        if i in sauf:continue
        a,c=P[i],P[(i+1)%n]
        if np.hypot(*(c-a))<.05:continue
        F=Mur(s,a,c,g);z0,z1=h_(*a)-g,h_(*c)-g
        if i in ouv:ouv[i](F)
        F.fin(zb-g,0,[(0,zb-g),(F.L,zb-g),(F.L,z1),(0,z0)])
        if cor and abs(z1-z0)<.3:H=sum(k for k,_ in cor);F.corniche(-.05,F.L+.05,z0-H,cor)
    toiture(s,P,h_,mat)
def contreforts(s,L,w,zb,ch,mat='pierre',larmier=None):
    """L = [(pied contre le mur, bout)] ; ch(D) = profil de crête"""
    for p,q in L:
        p,q=np.array(p,float),np.array(q,float);D=np.hypot(*(q-p));u=(q-p)/D;eperon(s,mat,p-u*.2,q,w,[(0,zb)]+ch(D));
        if larmier:
            for z in larmier:boite(s,mat,p+u*D*.5,u,D*.5+.08,w/2+.07,z,z+.16,True)
def beffroi(s,c,u,b,Z,arcs,mat='pierre',zb=17.):
    """clocher carré : Z = niveaux des étages, arcs = {étage: (n, demi-largeur, hauteur appui, naissance, pointe, aveugle)}"""
    c=np.array(c,float);u=np.array(u,float);u/=np.hypot(*u);R=rect(c,u,b,b)
    for i in range(4):
        F=Mur(s,R[i],R[(i+1)%4],0.)
        for k,(z0,z1) in enumerate(zip(Z[:-1],Z[1:])):
            if k in arcs:
                n,w,a,ns,p,av=arcs[k]
                for j in range(n):
                    x=F.L*(j+1)/(n+1) if n>1 else F.L/2
                    if n==2:x=F.L/2+(j-.5)*(2*w+.75)
                    q=np.array(arc(x,w,z0+a,z0+ns,p,10));F.O.append(q)
                    def d(q=q,x=x,z0=z0,w=w,a=a,ns=ns,p=p,av=av):
                        F.plaque(q,-.3 if av else -.55,'taille' if av else 'sombre');F.ruban(contour(x,w+.1,z0+ns,z0+ns,p,10),-.02,.09,.2);F.bx(x-w-.12,x+w+.12,z0+a-.14,z0+a,.1)
                        if not av:
                            for z in np.arange(z0+a+.3,z0+ns+w*.6,.42):F.bx(x-w,x+w,z,z+.07,-.12,-.5)
                    F.D.append(d)
        F.fin(zb,Z[-1],ep=.55)
        for z in Z[1:]:F.corniche(-.1,F.L+.1,z-.32,((.12,.1),(.12,.2),(.12,.3)));F.modillons(.1,F.L-.1,z-.5,z-.32,.16,.62,.2)
    toiture(s,rect(c,u,b,b),lambda x,y:Z[-1]+.02,'pierre')
def fleche(s,c,r,z0,z1,n=8,croix=True):
    prisme(s,'pierre',reg(c,r,n,np.pi/n),z0,z1,False,reg(c,.09,n,np.pi/n));tour(s,'pierre',c,[(.09,z1-.1),(.2,z1+.05),(.08,z1+.25),(0,z1+.35)],8)
    if croix:boite(s,'metal' if 0 else 'pierre',c,[1,0],.03,.03,z1+.2,z1+1.3);boite(s,'pierre',c,[0,1],.3,.03,z1+.85,z1+.92,True)
# ================================================================ Saint-Didier
def didier(s):
    s.clair=True;PALE=(.93,.88,.76);SALE=(.66,.61,.53);s.teinte=PALE;g=19.95
    F=Mur(s,(23.,-500.),(24.3,-521.6),g);x=10.6
    portail(F,x,2.35,3.75,.45,4,.26,.24,1.27,3.55,(.17,.105,.065),nz=6);oculus(F,x,13.3,1.62,10,4)
    F.fin(-1.2,0,[(0,-1.2),(F.L,-1.2),(F.L,14.7),(17.95,17.3),(17.95,21.2),(3.,21.2),(3.,16.7),(0,15.1)],.75,True)
    F.bx(2.9,18.05,21.2,21.42,.16,-.95);F.bx(-.05,F.L+.05,-1.2,.35,.12)
    for a,b,c_,d_ in((0,3.,15.1,16.7),(17.95,F.L,17.3,14.7)):F.ruban([(a,c_+.05),(b,d_+.05)],-.9,.12,.2)
    N0=lambda x:-503.35+(x-23.)*.036;S0=lambda x:-517.75+(x-24.)*.039
    # nef, chapelles
    def hautes(F_):
        for m in np.arange(3.6,F_.L-3,6.15):F_.baie(m,.62,33.2,37.3,.5,2,6)
    corps(s,[(23.9,S0(24)),(61.6,S0(61.6)),(61.6,N0(61.6)),(23.2,N0(23))],27.,lambda x,y:41.45-.09*abs(y+510.3+(23-x)*.037),(3,),ouv={0:hautes,2:hautes})
    def sud(F_):
        m=3.1;F_.g=19.35;portail(F_,m,1.75,3.0,.4,3,.24,.2,1.05,2.85,(.20,.115,.07),nz=5)
        for m in(9.2,15.3,21.6,27.9,33.8):F_.baie(m,.55,3.9,8.0,.5,1,7)
        F_.rectangle(3.1,.6,6.6,8.3,2,3)
        F_.g=19.35
    P=[(24.3,-521.55),(61.,-520.1),(61.,S0(61)),(24.,S0(24))];s.teinte=(.88,.82,.70);corps(s,P,18.,lambda x,y:30.3 if y<-519.5 else 31.7,(2,3),ouv={0:sud},g=19.35)
    s.teinte=PALE;corps(s,[(23.2,N0(23)),(61.6,N0(61)),(61.6,-498.4),(36.6,-499.2),(36.3,-496.4),(30.5,-496.3),(30.3,-499.5),(23.,-499.9)],18.,lambda x,y:29.7 if y>-500.5 else 31.2,(0,7),ouv={2:lambda F_:[F_.baie(m,.55,23.4,27.2,.5,1,6) for m in(3,9.2,15.4,21.4)]})
    s.teinte=SALE;ch=lambda D:[(0,37.3),(D*.62,36.2),(D*.95,35.),(D,31.8)]
    X=(30.5,36.6,42.7,48.9,55.1)
    contreforts(s,[((x,S0(x)),(x+.1,-521.5+(x-24.3)*.039-.75)) for x in X+(24.75,)],.95,18.,ch,larmier=(24.6,));s.teinte=(.84,.79,.68);contreforts(s,[((x,N0(x)),(x-.1,-499.1)) for x in X],.95,18.,ch)
    # abside
    s.teinte=(.96,.92,.82);A=[(61.4,-513.6),(67.6,-513.3),(71.,-510.4),(71.2,-506.6),(67.7,-503.1),(61.4,-502.3)]
    lan=lambda F_:F_.baie(F_.L/2,.62,26.,34.2,.5,2,12,.2)
    corps(s,A,17.6,lambda x,y:37.6+.09*(71-x),(0,5),ouv={1:lan,2:lan,3:lan})
    contreforts(s,[(A[k],q) for k,q in((1,(68.6,-515.)),(2,(73.,-511.6)),(3,(73.3,-505.4)),(4,(68.9,-500.9)))],1.0,17.6,lambda D:[(0,36.9),(D*.55,36.2),(D*.9,30.),(D,29.2)],larmier=(22.,))
    # clocher : fût nu à meurtrières, baies jumelles, courte flèche octogonale
    s.teinte=(.90,.84,.72);u=np.array([1,.03]);c=(64.45,-516.75);beffroi(s,c,u,4.0,[17.6,44.6,51.],{1:(2,.72,1.2,3.6,0,False)});prisme(s,'pierre',rect(c,u/np.hypot(*u),3.95,3.95),51.,51.55)
    fleche(s,np.array(c),2.35,51.5,58.8);prisme(s,'pierre',reg(c,2.6,8,np.pi/8),51.4,52.1)
    R=rect(c,u/np.hypot(*u),4.02,4.02)
    for i,L in((0,((2.2,26.),(5.6,33.),(2.4,39.5))),(1,((5.,25.),(4.6,36.)))):
        f=Fac(s,R[i],R[(i+1)%4])
        for x_,z in L:f.plaque(R_(x_-.13,x_+.13,z,z+1.5),.012,'sombre');f.ruban([(x_-.21,z),(x_-.21,z+1.58),(x_+.21,z+1.58),(x_+.21,z)],-.02,.05,.14)
    prisme(s,'pierre',[(61.9,-522.1),(64.5,-521.9),(64.5,-520.4),(61.8,-520.4)],17.8,40.2);prisme(s,'pierre',[(61.9,-522.1),(64.5,-521.9),(64.5,-520.4),(61.8,-520.4)],40.2,41.6,True,[(62.9,-520.9),(63.4,-520.9),(64.5,-520.4),(61.8,-520.4)])
    s.teinte=None;s.clair=False
# ================================================================ Saint-Agricol
def agricol(s):
    s.clair=True;T1=(.90,.83,.69);s.teinte=T1;g=21.6
    F=Mur(s,(-165.25,-264.9),(-166.35,-273.6),g);L=F.L;m=L/2-.1
    portail(F,m,2.85,4.6,.55,5,.27,.27,1.42,3.5,(.10,.06,.042),nz=4,diam='tableau',trumeau=True,socle=1.0);F.baie(m,.85,10.9,13.1,.5,2,3)
    F.fin(-3,16.15,ep=.8,dos=True);F.corniche(-.1,L+.1,15.75,((.14,.12),(.14,.24),(.14,.34)))
    # statues sous dais dans les ébrasements et au tympan, accolade
    e=-5*.27+.2
    for dx,h in((-.72,1.05),(.72,1.05)):P=F.P(m+dx,0,e+.1);F.bx(m+dx-.2,m+dx+.2,3.94,4.1,e+.25,e-.1);statue(s,np.array(P[:2]),g+4.1,h)
    for x in(m-3.35,m+3.35):F.bx(x-.24,x+.24,-.2,7.4,.34);F.bx(x-.3,x+.3,-.2,1.0,.44);F.bx(x-.3,x+.3,3.3,3.5,.44);P=np.array(F.P(x,0,.17)[:2]);pinacle(s,P,F.u,.24,g+7.4,g+9.0,g+10.4)
    F.ruban([(m-2.4,7.3),(m-1.2,8.35),(m-.45,9.1),(m-.12,10.0),(m,10.6)],-.02,.3,.18);F.ruban([(m,10.6),(m+.12,10.0),(m+.45,9.1),(m+1.2,8.35),(m+2.4,7.3)],-.02,.3,.18)
    # contreforts de façade, larmiers en pente
    contreforts(s,[((-166.2,-273.9),(-169.,-274.35))],1.7,18.,lambda D:[(0,35.6),(D*.55,34.4),(D*.55,31.2),(D,30.)],larmier=(25.6,));contreforts(s,[((-165.2,-264.3),(-167.2,-263.6))],1.5,20.,lambda D:[(0,35.4),(D*.5,34.4),(D*.5,30.6),(D,29.6)],larmier=(25.6,))
    # nef, abside
    ha=lambda F_:[F_.baie(x,.6,33.0,35.2,.5,1,4) for x in np.arange(4,F_.L-2,6.)]
    corps(s,[(-166.35,-273.6),(-135.,-277.9),(-133.9,-268.2),(-165.25,-264.9)],28.,37.75,(1,3),mat='pierre',ouv={0:ha,2:ha})
    A=[(-135.2,-278.),(-130.4,-278.7),(-126.7,-276.4),(-126.,-272.4),(-128.3,-269.),(-134.,-268.2)];lan=lambda F_:F_.baie(F_.L/2,.78,26.2,32.4,.55,3,9,.22)
    s.teinte=(.95,.89,.76);corps(s,A,18.,37.5,(0,5),mat='pierre',ouv={1:lan,2:lan,3:lan});contreforts(s,[(A[2],(-124.6,-277.9)),(A[3],(-123.9,-271.7)),(A[4],(-127.1,-266.6))],1.0,18.,lambda D:[(0,36.4),(D*.4,35.8),(D*.4,31.),(D,30.2)],larmier=(25.,))
    for i in range(1,4):f=Fac(s,A[i],A[i+1]);f.corniche(-.1,f.L+.1,24.8,((.14,.2),(.14,.34)));f.bx(-.1,f.L+.1,18.,24.8,.12)
    # chapelles sud : mur aveugle le long de l'escalier, trois arcs brisés
    s.teinte=(.86,.79,.65)
    def ouest(F_):
        for x in(2.6,5.4,8.2):F_.O.append(np.array(arc(x,.5,25.2,26.7,.45,10)));F_.D.append(lambda x=x:(F_.plaque(np.array(arc(x,.5,25.2,26.7,.45,10)),-.3,'taille'),F_.ruban(contour(x,.58,25.2,26.7,.45),-.02,.06,.14)))
    # anneau : du nord-ouest vers le sud
    P=[(-168.4,-274.6),(-169.7,-285.9),(-154.5,-287.8),(-137.2,-289.9),(-135.8,-279.),(-135.,-277.9)];corps(s,P,17.5,lambda x,y:30.2 if x<-166 else 31.6,(4,5),mat='pierre',ouv={0:ouest,1:lambda F_:[F_.baie(x,.5,24.,27.,.4,1,4) for x in(4,10)]})
    c=np.array([-151.9,-283.9]);prisme(s,'pierre',reg(c,2.85,12),30.8,33.4);prisme(s,'pierre',reg(c,3.05,12),33.4,33.7,True,None,True);tour(s,'proc0',c,[(2.9,33.7),(2.75,34.9),(2.2,36.1),(1.3,36.95),(.35,37.3)],16,0,(.25,.28,.31));tour(s,'pierre',c,[(.35,37.2),(.35,37.9),(.45,38.),(0,38.5)],8)
    # chapelles nord
    s.teinte=(.88,.82,.69);bn=lambda F_:F_.baie(F_.L/2,.75,24.8,28.2,.5,2,5)
    corps(s,[(-165.25,-264.9),(-127.4,-268.9),(-126.2,-264.2),(-132.3,-263.2),(-131.5,-258.7),(-138.9,-257.2),(-143.9,-257.4),(-151.4,-259.8),(-162.3,-258.6),(-164.,-259.3)],19.,lambda x,y:33.6 if x<-160 else 31.3,(0,),mat='pierre',ouv={1:bn,4:bn,5:bn,7:lambda F_:[F_.baie(x,.6,24.8,28.,.5,2,5) for x in(3.,7.8)]})
    corps(s,[(-127.6,-290.8),(-121.9,-291.6),(-120.2,-279.6),(-126.3,-279.)],18.,28.4,(3,),mat='pierre')
    # clocher : trois étages d'arcs jumeaux aveugles, corniches à modillons
    s.teinte=(.89,.82,.68);u=np.array([.988,-.155]);c=(-131.6,-285.2);beffroi(s,c,u,4.45,[17.8,33.4,40.8,48.6,57.1],{1:(2,.72,1.2,4.6,0,True),2:(2,.82,1.2,4.9,0,True),3:(2,.86,1.5,5.3,0,False)});prisme(s,'pierre',rect((-134.2,-279.6),u,1.7,1.3),30.,43.8)
    s.teinte=None;s.clair=False
def parvis_agricol(s):
    """terrasse dallée, escalier en deux volées, parapet côté rue, rampant côté chapelle ; niveaux LiDAR"""
    s.clair=True;PI=(.80,.76,.68);xo=lambda y:np.interp(y,(-284.,-273.9,-259.),(-178.25,-177.2,-175.75))+.2;xe=lambda y:np.interp(y,(-285.9,-274.6),(-169.68,-168.38))
    def pas(y0,y1,z,zb,C):
        q=[[xo(y0),y0,z],[xe(y0),y0,z],[xe(y1),y1,z],[xo(y1),y1,z]];s.quad('taille',q,None,np.repeat([C],4,0));s.quad('taille',[[xo(y0),y0,zb],[xe(y0),y0,zb],[xe(y0),y0,z],[xo(y0),y0,z]],None,np.repeat([np.array(C)*.8],4,0))
    r=np.random.default_rng(8);y=-284.2;z=ZR
    for n,dz,t,fin in((7,(ZP-ZR)/7,.52,-278.05),(8,(ZT-ZP)/8,.525,None)):
        for k in range(n):
            z+=dz;y1=y+t if k<n-1 or fin is None else fin;f=r.uniform(.93,1.04);pas(y,y1,z,z-dz-.05,tuple(np.array(PI)*f));y=y1
    # dallage : grandes dalles de teintes voisines
    X=np.linspace(0,1,8);Y=np.linspace(y,-258.6,14)
    xt=lambda v,yy:xo(yy)+(xei(yy)-xo(yy))*v;xei=lambda yy:np.interp(yy,(-274.6,-273.4,-273.3,-264.,-263.9,-259.),(-168.38,-168.4,-166.3,-165.2,-164.3,-163.9))
    for a,b in zip(Y[:-1],Y[1:]):
        d=r.uniform(-.045,.045,8);d[0]=d[-1]=0
        for i in range(7):C=np.array(PI)*r.uniform(.88,1.05);s.quad('taille',[[xt(X[i]+d[i],a),a,ZT],[xt(X[i+1]+d[i+1],a),a,ZT],[xt(X[i+1]+d[i+1],b),b,ZT],[xt(X[i]+d[i],b),b,ZT]],None,np.repeat([C],4,0))
    s.teinte=(.78,.71,.58)
    def rampant(p,z,e,zb):
        for (a,za),(b,zc) in zip(zip(p[:-1],z[:-1]),zip(p[1:],z[1:])):
            a,b=np.array(a,float),np.array(b,float);u=(b-a)/np.hypot(*(b-a));n=np.array([u[1],-u[0]])*e;q=lambda k,g,h:[*(k+n*g),h]
            for g in(1,-1):Q=[q(a,g,zb),q(b,g,zb),q(b,g,zc),q(a,g,za)];s.quad('pierre',Q if g>0 else Q[::-1])
            k=1.18;s.quad('pierre',[q(a,k,za+.16),q(b,k,zc+.16),q(b,-k,zc+.16),q(a,-k,za+.16)])
            for g in(k,-k):Q=[q(a,g,za),q(b,g,zc),q(b,g,zc+.16),q(a,g,za+.16)];s.quad('pierre',Q if g>0 else Q[::-1])
        for k,h,o in((p[0],z[0],-1),(p[-1],z[-1],1)):
            k=np.array(k,float);Q=[[*(k+n),zb],[*(k-n),zb],[*(k-n),h+.16],[*(k+n),h+.16]];s.quad('pierre',Q if o>0 else Q[::-1]);
    x_=lambda y:float(xo(y)-.2);rampant([(x_(-258.8),-258.8),(x_(-273.9),-273.9),(x_(-278.),-278.),(x_(-280.6),-280.6),(x_(-284.),-284.)],[22.42,22.42,21.1,21.1,20.0],.24,18.2)
    s.teinte=(.86,.79,.65);rampant([(-168.62,-274.9),(-169.0,-278.),(-169.3,-280.6),(-169.72,-284.3)],[22.35,20.95,20.95,19.9],.2,18.4)
    s.teinte=None;s.clair=False
ZT,ZP,ZR=21.63,20.28,19.13
def sol_agricol(T):
    """retouche du terrain : terrasse plane, volées et rue reprises de part et d'autre du mur (le relevé les confondait en une bosse)"""
    from shapely.geometry import Polygon
    import shapely
    from verger import triangles
    if T.get('agricol'):return T
    v=T['v'].astype(float);f=np.asarray(T['f']);xo=lambda y:float(np.interp(y,(-284.,-273.9,-259.),(-178.25,-177.2,-175.75)))
    ter=Polygon([(xo(-273.9),-273.9),(-168.,-273.9),(-164.8,-273.9),(-163.6,-259.),(-163.6,-258.4),(xo(-259),-258.4)]);vol=Polygon([(xo(-284.2),-284.2),(-169.,-284.2),(-167.6,-273.9),(xo(-273.9),-273.9)]);rue=Polygon([(xo(-284.2),-284.2),(xo(-273.9),-273.9),(xo(-259),-258.4),(-179.4,-258.4),(-181.2,-284.2)])
    H=[(ter,lambda p:np.full(len(p),ZT-.03)),(vol,lambda p:np.interp(p[:,1],(-284.2,-280.6,-278.05,-273.9),(ZR,ZP,ZP,ZT))-.3),(rue,lambda p:np.interp(p[:,1],(-284.2,-258.4),(18.92,18.84)))]
    Z=shapely.union_all([a for a,_ in H]).buffer(.001);shapely.prepare(Z);t3=shapely.polygons(v[f][:,:,:2]);tou=shapely.intersects(Z,t3);nv,nf,n=[v],[f[~tou]],len(v)
    for t in np.where(tou)[0]:
        q=v[f[t]];co=np.linalg.inv(np.c_[q[:,:2],np.ones(3)])@q[:,2]
        for G,h in [(t3[t].difference(Z),lambda p:np.c_[p,np.ones(len(p))]@co)]+[(t3[t].intersection(a),h) for a,h in H]:
            for A in triangles(G):
                a2=(A[1,0]-A[0,0])*(A[2,1]-A[0,1])-(A[1,1]-A[0,1])*(A[2,0]-A[0,0])
                if abs(a2)<2e-5:continue
                A=A if a2>0 else A[::-1];nv.append(np.c_[A,h(A)]);nf.append(np.arange(n,n+3)[None]);n+=3
    V=np.concatenate(nv);F=np.concatenate(nf);us=np.unique(F);mp=np.full(len(V),-1);mp[us]=np.arange(len(us));T['v']=V[us].astype(T['v'].dtype);T['f']=mp[F].astype(f.dtype);T['agricol']=True;print('parvis de Saint-Agricol : %d facettes'%len(F));return T
# ================================================================ l'Oratoire
def oratoire(s):
    s.clair=True;s.teinte=(.95,.87,.70);g=18.78;BOIS_=(.135,.062,.03)
    a,c=np.array([-239.55,-308.7]),np.array([-234.35,-290.4]);D=np.hypot(*(c-a));u=(c-a)/D;N=np.array([u[1],-u[0]])
    X=[(0,-.35),(4.85,-.35),(4.95,.1),(7.55,.1),(8.35,-.75),(11.55,-.75),(12.35,.1),(14.95,.1),(15.05,-.35),(D,-.35)];P=[a+u*x+N*e for x,e in X];M=[]
    crete=lambda x:16.0-2.6*abs((x-9.95)/5.2)**1.6 if 4.9<x<15 else 11.9
    # ailes : porte à fronton, cartouche, oculus
    def aile(F_,inv):
        m=F_.L/2+(.1 if inv else -.1);q=surbaisse(m,.62,0,2.35,.16);F_.O.append(q);t=np.linspace(0,2*np.pi,25);oc=np.c_[m+.52*np.cos(t[:-1]),8.55+.68*np.sin(t[:-1])];F_.O.append(oc)
        def d():
            vantaux(F_,m,.62,0,2.5,-.28,BOIS_,4,1,'tableau',q);F_.ruban([(m-.76,0),(m-.76,2.3),(m-.4,2.6),(m,2.68),(m+.4,2.6),(m+.76,2.3),(m+.76,0)],-.02,.1,.26);F_.bx(m-.13,m+.13,2.5,3.1,.18)
            for o_ in(-1,1):F_.bx(m+o_*1.1-.17,m+o_*1.1+.17,0,3.1,.08);F_.bx(m+o_*1.1-.19,m+o_*1.1+.19,2.75,3.12,.2)
            F_.corniche(m-1.35,m+1.35,3.3,((.12,.16),(.12,.26),(.12,.42),(.08,.5)))
            # cartouche chantourné
            k=[(m-1.05,3.8),(m-1.05,4.25),(m-.86,4.75),(m-.86,5.2),(m-.5,5.62),(m,5.8),(m+.5,5.62),(m+.86,5.2),(m+.86,4.75),(m+1.05,4.25),(m+1.05,3.8)];F_.plaque(k,.07,'pierre');F_.ruban(k,-.02,.2,.16);F_.bosse(m,5.25,.22,.3,.13,.06);F_.bosse(m,4.15,.5,.2,.1,.06)
            for o_ in(-1,1):F_.bosse(m+o_*.95,4.5,.16,.26,.14,.05,8)
            F_.croisee(oc,-.3,(.2,.2,.2),2,2,.05);F_.ruban([(m+.62*np.cos(x),8.55+.78*np.sin(x)) for x in t],-.02,.12,.2)
        F_.D.append(d)
    for i,(p,q) in enumerate(zip(P[:-1],P[1:])):
        F=Mur(s,p,q,g);x0,x1=X[i][0],X[i+1][0]
        if i==0:aile(F,False)
        if i==8:aile(F,True)
        if i==4:
            m=F.L/2;q_=surbaisse(m,1.3,0,4.7,.55);F.O.append(q_);qf=surbaisse(m,1.0,8.0,9.7,.4) if False else None
            def d(F=F,m=m,q_=q_):
                vantaux(F,m,1.3,0,4.35,-.42,BOIS_,4,1,'tableau',q_);F.peint(m-1.3,m+1.3,4.05,4.22,-.28,-.42,(.09,.042,.02));t=np.linspace(0,2*np.pi,17);F.ruban([(m+.34*np.cos(k),4.72+.34*np.sin(k)) for k in t],-.42,-.34,.07,None,(.17,.085,.045))
                for o_ in(-1,1):F.ruban([(m+o_*.65+.3*np.cos(k),2.35+.42*np.sin(k)) for k in t],-.38,-.3,.06,None,(.18,.09,.05))
                F.ruban(np.r_[[(m-1.46,0)],q_[2:][::-1]*[1,1]+[0,.14],[(m+1.46,0)]],-.02,.16,.3);k=np.linspace(-1.72,1.72,11);w=[(m+x,5.72+.42*(1-(x/1.72)**2)) for x in k];F.ruban(w,-.02,.34,.16);F.ruban([(x,z+.15) for x,z in w],-.02,.5,.12);F.bosse(m,7.5,.75,.95,.16,.02);F.bosse(m,7.6,.45,.6,.14,.14);F.ruban([(m+.85*np.cos(k),7.5+1.1*np.sin(k)) for k in t],-.02,.14,.16)
            F.D.append(d)
        n=max(2,int(F.L/.7)+1);pr=[(0,-1.2),(F.L,-1.2)]+[(F.L*(1-k),crete(x1+(x0-x1)*k) if 0<i<8 else 11.9) for k in np.linspace(0,1,n)];F.fin(-1.2,0,pr,.55,True)
        # soubassement, base, entablement qui suivent le plan ondulé
        o_=i in(4,);
        for z0,z1,e in((-1.2,1.55,.14),(1.55,1.68,.26),(1.68,1.86,.2)):
            if i in(0,8):
                m=F.L/2+(.1 if i else -.1);F.bx(-.02,m-1.3,z0,z1,e);F.bx(m+1.3,F.L+.02,z0,z1,e)
            elif not o_:F.bx(-.06,F.L+.06,z0,z1,e)
        if i in(2,6):
            for x in(.62,F.L-.62):F.bx(x-.52,x+.52,-1.2,1.86,.3);F.bx(x-.58,x+.58,1.55,1.68,.42);F.bx(x-.5,x+.5,1.86,2.02,.36);F.bx(x-.46,x+.46,2.02,2.22,.3);F.bx(x-.42,x+.42,2.2,8.9,.2);F.bx(x-.46,x+.46,8.7,8.8,.26);F.ionique(x-.42,x+.42,8.95,9.45,.2)
        F.corniche(-.05,F.L+.05,9.5,((.2,.18),(.2,.24),(.1,.32),(.8,.16),(.14,.3)));F.corniche(-.12,F.L+.12,10.94,((.16,.4),(.18,.56),(.14,.7)))
        if 0<i<8:
            z=[crete(x) for x in np.linspace(x0,x1,n)];F.ruban([(F.L*k,h) for k,h in zip(np.linspace(0,1,n),z)],-.6,.3,.24)
        elif i in(0,8):F.bx(0,F.L,11.42,11.9,.3,-.5)
    for p,z in((P[2],16.),(P[7],16.)):p=p-N*1.1;boite(s,'pierre',p,u,.55,.9,g+9,g+17.4);boite(s,'pierre',p,u,.68,1.02,g+17.4,g+17.7,True)
    # volumes : tambour ovale sous toiture basse, chapelles, corps arrière
    q=lambda x,e:tuple(a+u*x+N*e);corps(s,[q(.02,-.36),q(.02,-19.),q(D-.02,-23.),q(D-.02,-.36)][::-1],17.5,29.6,(3,));
    k=np.linspace(0,2*np.pi,21)[:-1];co=np.array([-248.3,-296.6]);w=-N;ov=np.array([co+w*9.2*np.cos(x)+u*7.3*np.sin(x) for x in k])
    ov=ov if np.cross(ov[1]-ov[0],ov[2]-ov[1])>0 else ov[::-1]
    for i in range(20):
        F=Mur(s,ov[i],ov[(i+1)%20],0.)
        if i%5==2:F.baie(F.L/2,.6,33.,36.6,0,2,4)
        F.fin(28.,41.2);F.corniche(-.04,F.L+.04,40.7,((.14,.12),(.16,.26),(.2,.4)))
    V=np.r_[[[*co,43.3]],[[*p,41.2] for p in ov*1.012-co*.012]];s.add('toit',V,[[0,1+i,1+(i+1)%20] for i in range(20)],V[:,:2])
    corps(s,[(-265.1,-294.2),(-257.,-298.),(-253.6,-285.),(-261.,-282.3)],17.8,lambda x,y:40.6,ouv={})
    s.teinte=None;s.clair=False
# ================================================================ Saint-Charles
def charles(s):
    s.clair=True;s.teinte=(.86,.80,.68);g=18.0;F=Mur(s,(-219.1,-662.6),(-220.1,-638.1),g);L=F.L;a,b=8.2,21.9;m=(a+b)/2;K=.42
    for x in(1.7,4.6):F.rectangle(x,.62,2.3,5.4,2,4,grille=True)
    t=np.linspace(0,2*np.pi,21);oc=np.c_[m+.62*np.cos(t[:-1]),19.0+.45*np.sin(t[:-1])];F.O.append(oc)
    F.fin(-1.,0,[(0,-1),(L,-1),(L,10.6),(b,10.6),(b,17.9),(m,20.9),(a,17.9),(a,10.6),(6.2,10.6),(6.2,8.5),(0,8.5)],.5,True);F.croisee(oc,-.3,(.2,.2,.2),3,2,.05);F.ruban([(m+.74*np.cos(k),19.0+.57*np.sin(k)) for k in t],-.02,.12,.2)
    def refend(x0,x1,z0,z1,e):
        n=int(round((z1-z0)/K));h=(z1-z0)/n
        for i in range(n):F.bx(x0,x1,z0+h*i+.025,z0+h*(i+1)-.02,e)
    def cadre(x0,x1,z0,z1):
        q=[(x0,z0),(x0,z1),(x1,z1),(x1,z0),(x0,z0)];F.ruban(q,-.02,.16,.24);F.ruban([(x0+.32,z0+.32),(x0+.32,z1-.32),(x1-.32,z1-.32),(x1-.32,z0+.32),(x0+.32,z0+.32)],-.02,.08,.12)
    # soubassement, corps central à refends, deux grands tableaux aveugles
    F.bx(-.05,L+.05,-1.,1.05,.2);F.bx(-.08,L+.08,1.05,1.2,.28)
    for x0,x1 in((a,a+1.55),(b-1.55,b)):refend(x0,x1,1.2,8.7,.3);refend(x0+.1,x1-.0,11.5,17.0,.24)
    for x0,x1 in((a+1.55,b-1.55),):F.bx(x0,x1,1.2,1.6,.12);F.bx(x0,x1,8.2,8.7,.14)
    cadre(a+2.25,b-2.25,2.0,7.8);cadre(a+2.25,b-2.25,12.2,16.6)
    F.corniche(a-.1,b+.1,8.7,((.18,.34),(.2,.42),(.55,.32),(.14,.44)));F.modillons(a+.1,b-.1,9.77,10.02,.86,.62,.24);F.corniche(a-.35,b+.35,10.02,((.16,.95),(.2,1.1),(.14,1.2)));F.bx(a,b,10.52,11.5,.26)
    # travées latérales : tableau étroit, chaîne d'angle
    for x0,x1,ch in((22.05,24.5,1),(6.2,8.1,0)):
        F.corniche(x0-.05,x1+.05,8.7,((.18,.16),(.2,.24),(.55,.14),(.14,.24),(.16,.34),(.16,.44)));F.bx(x0,x1+.02,10.09,10.6,.1,-.6)
        if ch:refend(x1-.75,x1+.06,1.2,8.7,.14);cadre(x0+.22,x1-.95,2.2,7.6)
        else:cadre(x0+.3,x1-.25,2.2,7.6)
    F.corniche(-.05,6.2,8.1,((.12,.1),(.14,.22),(.14,.34)))
    # fronton, croix
    F.corniche(a-.15,b+.15,17.0,((.16,.3),(.2,.2),(.14,.36),(.16,.5)));k=np.array([[a-.5,17.75],[m,21.1],[b+.5,17.75]])
    for d,e,l in((0,.62,.26),(-.27,.4,.2)):F.ruban(k[:2]+[0,d],-.55,e,l);F.ruban(k[1:]+[0,d],-.55,e,l)
    p=np.array(F.P(m,0,-.2)[:2]);boite(s,'pierre',p,F.u,.3,.3,g+20.9,g+21.6);F.peint(m-.045,m+.045,21.5,23.5,-.15,-.24,(.03,.03,.03));F.peint(m-.55,m+.55,22.65,22.74,-.15,-.24,(.03,.03,.03))
    # ailerons à volute
    def aileron(q0,q1,h0,h1,ep,n=9):
        """du haut (contre le mur) vers le bas, profil concave"""
        q0,q1=np.array(q0,float),np.array(q1,float);D=np.hypot(*(q1-q0));w=np.linspace(0,1,n);eperon(s,'pierre',q0,q1,ep,[(0,h1-.6)]+[(D*x,h1+(h0-h1)*(1-np.sin(np.pi/2*x))**1.35+(.35 if x>.92 else 0)) for x in w])
    q=lambda x,e:np.array(F.P(x,0,e)[:2]);aileron(q(b-.1,-.45),q(24.3,-.45),34.4,28.7,.8);aileron(q(a+.1,-.45),q(6.3,-.45),34.4,28.7,.8)
    tour(s,'pierre',q(24.1,-.45),[(.3,28.9),(.3,29.4),(.14,29.5),(.32,30.),(.34,30.3),(.16,30.6),(.2,30.7),(0,31.)],10)
    # nef et bas-côtés
    s.teinte=(.84,.77,.64);NE=np.array([-220.4,-641.05]);NO=np.array([-256.9,-643.9]);SO=np.array([-257.,-655.2]);SE=np.array([-219.9,-654.5]);h=lambda x,y:38.6-.47*abs(y-(-647.8-(x+220)*-.048)) if False else None
    def pan(A,B,C,D_):toit(s,[(*A,35.8),(*B,35.8),(*C,38.7),(*D_,38.7)])
    ME,MO=(NE+SE)/2,(NO+SO)/2;ov=lambda F_:[F_.baie(x,.85,30.2,31.9,0,3,3) for x in np.arange(5.2,F_.L-3,7.2)]
    for A,B in((SO,SE),(NE,NO)):f=Mur(s,A,B,0.);ov(f);f.fin(25.,35.8);f.corniche(-.05,f.L+.05,35.2,((.16,.14),(.2,.28),(.24,.46)));f.bx(0,f.L,33.6,33.8,.12)
    f=Mur(s,NO,SO,0.);f.baie(f.L/2,1.1,29.,32.,0,3,4);f.fin(17.6,0,[(0,17.6),(f.L,17.6),(f.L,35.8),(f.L/2,38.7),(0,35.8)]);pan(SO,SE,ME,MO);pan(NE,NO,MO,ME)
    n_=lambda x:np.array([x,-641.05-(x+220.4)*-.078]);s_=lambda x:np.array([x,-654.5+(x+219.9)*.019])
    for x in(-229.5,-236.7,-243.9,-251.):aileron(n_(x),(x-.1,-638.9+(x+229)*.05),33.8,33.0 if x<-232 else 28.2,.7) if x>-232 else None;aileron(s_(x),(x-.1,-657.4+(x+229)*.05),33.8,28.4,.75)
    corps(s,[(-219.95,-641.),(-220.1,-638.1),(-229.,-638.55),(-229.,-641.8)],17.,lambda x,y:28.6 if y<-640 else 27.6,(0,3))
    def rue_n(F_):
        for x in(3.5,9.,14.5,20.):F_.rectangle(x,.62,24.,26.6,2,3);F_.O[-1]=F_.O[-1]
    corps(s,[(-229.,-641.8),(-229.,-638.55),(-253.1,-639.8),(-253.1,-643.7)],17.,lambda x,y:33.2 if y<-641 else 32.2,(3,),ouv={1:rue_n})
    # galerie sur la cour : quatre arcades profondes
    G=Mur(s,(-252.5,-658.3),(-229.6,-657.1),18.15);n=4
    for i in range(n):
        x=G.L*(i+.5)/n;q_=np.array(arc(x,1.25,0,4.2,0,14));G.O.append(q_);t_=np.linspace(0,2*np.pi,15);o2=np.c_[x+1.9+.24*np.cos(t_[:-1]),7.75+.24*np.sin(t_[:-1])]
        def d(x=x,i=i,o2=o2):
            G.ruban(contour(x,1.4,0,4.2,0),-.02,.1,.3);G.bx(x-.2,x+.2,5.4,6.1,.22)
            for g_ in(-1,1):G.bx(x+g_*1.42-.24,x+g_*1.42+.24,4.0,4.24,.18)
            if i<n-1:G.plaque(o2,.012,'sombre');G.ruban([(x+1.9+.3*np.cos(k),7.75+.3*np.sin(k)) for k in t_] if 0 else [(a_,b_) for a_,b_ in np.r_[o2,o2[:1]]],-.02,.06,.1)
        G.D.append(d)
    G.fin(-1,8.7,ep=.7,dos=True);G.corniche(-.05,G.L+.05,6.4,((.14,.16),(.16,.28)));G.corniche(-.05,G.L+.05,8.45,((.12,.14),(.16,.26)));s.quad('pierre',[[-252.5,-655.4,17],[-229.6,-654.9,17],[-229.6,-654.9,26.8],[-252.5,-655.4,26.8]]);toit(s,[(-252.5,-658.3,26.8),(-229.6,-657.1,26.8),(-229.6,-654.7,27.8),(-252.5,-655.2,27.8)])
    s.quad('pierre',[[-252.5,-658.3,18.17],[-229.6,-657.1,18.2],[-229.6,-654.9,18.2],[-252.5,-655.4,18.17]]);s.quad('pierre',[[-252.5,-655.4,25.2],[-229.6,-654.9,25.2],[-229.6,-657.1,25.2],[-252.5,-658.3,25.2]])
    corps(s,[(-256.1,-658.),(-252.4,-658.),(-252.4,-654.9),(-256.1,-654.9)],17.5,34.7,(2,))
    corps(s,[(-225.,-669.5),(-218.4,-669.3),(-219.1,-662.6),(-219.45,-654.5),(-229.4,-654.9),(-229.6,-657.1),(-229.4,-660.6),(-226.7,-661.4),(-225.2,-663.8)],17.,lambda x,y:26.4 if y<-656 else 27.2,(2,3),ouv={0:lambda F_:0,1:lambda F_:[F_.rectangle(x,.6,20.3,23.4,2,4) for x in(3.4,)]})
    s.teinte=None;s.clair=False
# ================================================================ Saint-Symphorien-les-Carmes
def symphorien(s):
    s.clair=True;s.teinte=(.88,.83,.73);g=19.6;A=np.array([528.1,-67.1]);C=np.array([535.6,-90.5]);F=Mur(s,A,C,g);L=F.L;x=11.45;d_=F.u;n_=-F.N
    BR=(.155,.052,.030);portail(F,x,2.3,2.75,.75,4,.2,.2,1.45,0.,BR,False,False,.35)
    F.D.pop() # vantaux en arc brisé, dessinés ici
    def port():
        W,zs,p,pas,h=2.3,2.75,.75,.2,.2
        for k in range(4):w=W-pas*(k+.5);F.ruban(contour(x,w,0,zs,p,16),-.9,-h*(k+1)+.02,pas+.01);F.ruban(contour(x,w+pas*.2,.35,zs,p,16),-h*(k+1)-.02,-h*(k+1)+.12,pas*.4);[F.bx(x+o*w-pas*.5,x+o*w+pas*.5,0,.35,-h*(k+1)+.12,-.9) for o in(-1,1)]
        wi=1.52;q=np.array(arc(x,wi,0,zs,p,16));F.plaque(q,-.85,BR);F.peint(x-.05,x+.05,0,5.1,-.74,-.86,(.10,.034,.02));hi=(.19,.066,.038)
        for o in(-1,1):
            for z0,z1 in((.15,.75),(.9,1.9),(2.0,2.75)):F.peint(x+o*.75-.55,x+o*.75+.55,z0,z1,-.79,-.86,hi);F.peint(x+o*.75-.4,x+o*.75+.4,z0+.13,z1-.13,-.75,-.8,BR)
            F.ruban([(x+o*(.2+1.05*k),2.9+1.75*(1-k**1.5)) for k in np.linspace(0,1,7)],-.86,-.77,.08,None,(.10,.034,.02));F.ruban([(x+o*(.2+.8*k),2.95+1.2*(1-k**1.5)) for k in np.linspace(0,1,7)],-.86,-.78,.05,None,hi)
        F.bx(x-1.6,x+1.6,-.6,.06,.1,-1.2);F.bx(x-1.52,x+1.52,.0,.06,-.7,-.9);F.ruban(contour(x,W+.12,.35,zs,p,16),-.02,.14,.22)
        # accolade à fleuron, pinacles grêles, claire-voie aveugle
        k=np.linspace(0,1,9)
        for o in(-1,1):F.ruban([(x+o*(2.35*(1-t)**.8),3.9+1.55*t+1.7*max(0,t-.55)**1.3*1.6) for t in k][::1 if o<0 else -1],-.02,.3,.17);[F.bosse(x+o*2.3*(1-t)**.8,4.05+1.6*t+2.7*max(0,t-.55)**1.3,.15,.15,.16,.12,7) for t in(.15,.35,.55,.75)]
        F.bx(x-.09,x+.09,5.9,7.3,.24);F.bosse(x,7.35,.3,.24,.2,.1,8);F.bx(x-.55,x+.55,7.62,7.78,.3)
        for o in(-1,1):
            q0=np.array(F.P(x+o*2.62,0,.14)[:2]);F.bx(x+o*2.62-.15,x+o*2.62+.15,-.4,8.9,.24);F.bx(x+o*2.62-.22,x+o*2.62+.22,-.4,.7,.34);F.bx(x+o*2.62-.2,x+o*2.62+.2,4.7,4.9,.34);pinacle(s,q0,F.u,.13,g+4.9,g+5.5,g+5.95) if False else None
        F.bx(x-2.95,x+2.95,8.75,9.0,.3);F.bx(x-2.85,x+2.85,8.62,8.75,.2);F.bx(x-2.45,x+2.45,5.35,5.5,.14)
        for i in range(9):xx=x-2.4+.6*i;F.bx(xx-.05,xx+.05,5.5,8.0,.15)
        for i in range(8):
            xx=x-2.1+.6*i;t=np.linspace(0,np.pi,7);F.ruban([(xx-.3*np.cos(v),8.0+.42*np.sin(v)) for v in t],-.02,.14,.08);F.ruban([(xx-.6*np.cos(v),8.0+.6*np.sin(v)) for v in np.linspace(.0,np.pi/2,5)],-.02,.12,.06) if i else None
    F.D.append(port);rose(F,x,11.45,1.72,8)
    for xx,w,h in((1.35,.72,2.95),(21.2,.86,3.05)):
        q=R_(xx-w,xx+w,0,h);F.O.append(q);F.D.append(lambda xx=xx,w=w,h=h:(vantaux(F,xx,w,0,h,-.42,(.055,.04,.032),4,1,'tableau'),F.ruban([(xx-w-.14,0),(xx-w-.14,h+.14),(xx+w+.14,h+.14),(xx+w+.14,0)],-.02,.1,.28),F.bx(xx-w-.4,xx+w+.4,h+.42,h+.62,.24)))
    F.O.append(np.array(arc(21.0,.42,10.5,11.7,0,10)));F.rectangle(21.3,.45,7.0,8.1,2,2)
    P=[(0,13.7),(2.9,14.8),(2.95,15.9),(11.3,20.75),(19.6,16.0),(20.1,15.4),(23.8,13.0),(L,13.0)];F.fin(-1.2,0,[(0,-1.2),(L,-1.2)]+P[::-1],.8,True)
    for a,b in zip(P[:-1],P[1:]):F.ruban([a,b],-.85,.12,.16) if abs(b[0]-a[0])>.2 else None
    F.bx(-.05,x-2.8,-1.2,.5,.12);F.bx(x+2.8,20.1,-1.2,.5,.12)
    # nef, chapelles, chœur
    Q=lambda x_,e:tuple(A+d_*x_+n_*e);s.teinte=(.84,.78,.67)
    def hn(x_,y_):t=(np.array([x_,y_])-A)@d_;return 40.4-abs(t-11.4)*.575
    ha=lambda F_:[F_.baie(m,.7,30.2,33.2,.5,2,5) for m in np.arange(4,F_.L-2,5.5)]
    for a,b in((Q(19.8,.4),Q(19.8,55)),(Q(3.,55),Q(3.,.4))):f=Mur(s,a,b,0.);ha(f);f.fin(26.,35.5);f.corniche(-.05,f.L+.05,35.15,((.14,.12),(.16,.26)))
    toit(s,[(*Q(20.1,.4),35.4),(*Q(20.1,55),35.4),(*Q(11.4,55),40.4),(*Q(11.4,.4),40.4)]);toit(s,[(*Q(11.4,.4),40.4),(*Q(11.4,55),40.4),(*Q(2.7,55),35.5),(*Q(2.7,.4),35.5)])
    f=Mur(s,Q(19.8,55),Q(3.,55),0.);f.fin(26.,0,[(0,26.),(f.L,26.),(f.L,35.5),(8.4,40.3),(0,35.5)])
    corps(s,[Q(19.8,.5),Q(24.5,.5),Q(24.5,56),Q(19.8,56)],17.8,lambda x_,y_:28.8 if (np.array([x_,y_])-A)@d_>22 else 30.4,(0,3),ouv={1:lambda F_:[F_.baie(m,.75,22.6,25.8,.5,2,5) for m in np.arange(17,F_.L-2,5.5)]});corps(s,[Q(3.,.5),Q(3.,51),Q(.05,51),Q(.05,.5)],17.8,lambda x_,y_:29.2 if (np.array([x_,y_])-A)@d_<1.5 else 30.6,(0,3))
    contreforts(s,[(Q(19.8,e),Q(24.6,e)) for e in np.arange(6.3,54,5.5)]+[(Q(3,e),Q(.2,e)) for e in np.arange(6.3,50,5.5)],.8,20.,lambda D:[(0,34.2),(D*.5,33.),(D,30.)])
    ab=lambda F_:F_.baie(F_.L/2,.7,24.,30.,.5,2,8) if F_.L>2.8 else 0
    corps(s,[(577.1,-51.5),(588.6,-73.4),(595.8,-72.2),(597.,-69.4),(599.2,-67.4),(598.3,-63.8),(594.7,-63.2),(591.2,-54.3),(589.1,-48.)],17.8,lambda x_,y_:34.,(0,),ouv={2:ab,4:ab,6:ab,7:ab})
    # clocher octogonal et flèche
    c=np.array([580.9,-51.7]);s.teinte=(.90,.85,.75);prisme(s,'pierre',rect(c,n_,3.0,3.0),17.8,42.2);prisme(s,'pierre',rect(c,n_,3.2,3.2),42.2,42.5,True,None,True);R=reg(c,2.75,8,np.pi/8)
    for i in range(8):
        f=Mur(s,R[i],R[(i+1)%8],0.);q=np.array(arc(f.L/2,.48,43.8,47.8,.5,10));f.O.append(q);f.fin(42.4,50.4,ep=.5);f.plaque(q,-.48,'sombre');f.ruban(contour(f.L/2,.56,43.8,47.8,.5),-.02,.08,.14)
        for z in np.arange(44.2,48.1,.5):f.bx(f.L/2-.48,f.L/2+.48,z,z+.07,-.12,-.44)
        f.corniche(-.08,f.L+.08,50.,((.14,.12),(.14,.24),(.14,.34)));f.bx(-.05,f.L+.05,50.42,51.1,.26,.08);pinacle(s,c+(R[i]-c)*1.04,(R[i]-c)/2.75,.18,50.4,51.6,52.8)
    fleche(s,c,2.35,50.4,60.4)
    s.teinte=None;s.clair=False
QUI=dict(centre=((agricol,parvis_agricol,oratoire),(0,0)),gare=((didier,charles),(-50,-742)),est=((symphorien,),(734,-350)))
IDS=dict(centre={371,372,375},gare={1034,1308},est={1539})
def place(s,secteur):
    f,o=QUI[secteur];o=np.array([*o,0.])
    for fn in f:
        S=Scene();fn(S);n=0
        for m,L in S.m.items():
            for V,F,U,C in L:s.m.setdefault(m,[]).append((V-o,F,U,C));n+=len(F)
        print('%s : %d triangles'%(fn.__name__,n))
if __name__=='__main__':
    for k in QUI:place(Scene(),k)
