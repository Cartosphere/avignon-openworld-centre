"""Gare d'Avignon-Centre : corps central à cinq travées, ailes à portiques, d'après photos (référence visuelle seulement).
Façade nord entre (-37.4,-316.2) et (-4.6,-315.2), repère local du secteur 2."""
import numpy as np,triangle as tr
from prim import *
PI=(.80,.73,.60);PC=(.86,.80,.68);BL=(.47,.51,.56);ME=(.80,.81,.80)
def bx(s,c,u,a,b,z0,z1,col):
    """boîte colorée (matériau à couleurs par sommet)"""
    r=rect(c,u,a,b)
    for i in range(4):
        p,q=r[i],r[(i+1)%4];s.quad('trottoir',[[*p,z0],[*q,z0],[*q,z1],[*p,z1]],None,np.repeat([col],4,0))
    s.quad('trottoir',[[*p,z1] for p in r],None,np.repeat([col],4,0));s.quad('trottoir',[[*p,z0] for p in r[::-1]],None,np.repeat([np.array(col)*.8],4,0))
def texte(s,t,P,h,col,prof=.12):
    """lettres en relief ; P(s,z,e)->xyz, centré"""
    from matplotlib.textpath import TextPath
    from matplotlib.font_manager import FontProperties
    pa=TextPath((0,0),t,size=1,prop=FontProperties(family='DejaVu Sans'));G=[Polygon(p) for p in pa.to_polygons() if len(p)>3];G=[g.buffer(0) for g in G];o=None
    for g in sorted(G,key=lambda g:-g.area):o=g if o is None else o.symmetric_difference(g)
    x0,y0,x1,y1=o.bounds;k=h/(y1-y0)
    for g in getattr(o,'geoms',[o]):
        g=g.simplify(.004);rs=[np.array(r.coords)[:-1] for r in[g.exterior,*g.interiors]];v=np.concatenate(rs);S=[];q=0
        for r in rs:S+=[(q+i,q+(i+1)%len(r)) for i in range(len(r))];q+=len(r)
        d=dict(vertices=v,segments=np.array(S))
        if len(rs)>1:d['holes']=np.array([Polygon(r).representative_point().coords[0] for r in rs[1:]])
        m=tr.triangulate(d,'p');q=m['vertices'];f=m['triangles'];V=np.array([P(-((a-(x0+x1)/2)*k),(b-y0)*k,prof) for a,b in q])
        s.add('trottoir',V,np.r_[f,f[:,::-1]],None,np.repeat([col],len(V),0))
def gare(s,z0,vit=None):
    # pierre claire à couleur de sommet, comme les façades redessinées
    old=s.add
    def add(m,V,F,U=None,C=None):
        if m!='pierre':return old(m,V,F,U,C)
        V=np.asarray(V,float);return old('taille',V,F,np.c_[(V[:,0]+V[:,1]*.03),V[:,2]]/3.2,np.repeat([(.95,.90,.79)],len(V),0))
    s.add=add
    try:_gare(s,z0,vit)
    finally:del s.add
def _gare(s,z0,vit=None):
    a,c=np.array([-4.6,-315.2]),np.array([-37.4,-316.2]);L=np.hypot(*(c-a));u=(c-a)/L;N=np.array([u[1],-u[0]]) # vu du nord : a (est) à gauche
    if N[1]<0:N=-N
    Q=lambda q,e=0.:a+u*q+N*e;Z=lambda y:z0+y;m=L/2;p=5.3;B=[m+(i-2)*p for i in range(5)];w=1.5
    O=[np.array([[b-w,Z(.05)],[b+w,Z(.05)],[b+w,Z(5.5)],[b-w,Z(5.5)]]) for b in B]+[np.array([[b-w,Z(6.9)],[b+w,Z(6.9)],[b+w,Z(9.1)],[b-w,Z(9.1)]]) for b in B]
    A,C=Q(0,.35),Q(L,.35);r=(C-A)/L;e=np.array([r[1],-r[0]])@N>0
    mur(s,'pierre',A if e else C,C if e else A,Z(-.5),Z(12.6),[o if e else np.c_[L-o[::-1,0],o[::-1,1]] for o in O],.7)
    P3=lambda q,z,k:[*Q(q,.35+k),z]
    for q0 in(0,L): # retours latéraux
        c_=Q(q0,-4);boite(s,'pierre',c_,N,4.3,.12,Z(-.5),Z(13.4))
    # soubassement, pilastres et chapiteaux ioniques
    pil=[m-2.5*p-1.15,m-2.5*p+.55]+[m+(i-1.5)*p for i in range(4)]+[m+2.5*p-.55,m+2.5*p+1.15]
    for q in pil:
        bx(s,Q(q,.52),u,.78,.2,Z(0),Z(1.75),BL);boite(s,'pierre',Q(q,.50),u,.62,.17,Z(1.75),Z(9.0));boite(s,'pierre',Q(q,.52),u,.7,.22,Z(1.75),Z(2.0))
        boite(s,'pierre',Q(q,.55),u,.68,.24,Z(9.0),Z(9.2),True)
        for g in(-1,1):boite(s,'pierre',Q(q+g*.55,.6),u,.2,.28,Z(9.15),Z(9.62),True)
        boite(s,'pierre',Q(q,.58),u,.8,.3,Z(9.62),Z(9.85),True)
    for b in B: # encadrements, clefs, frise à rinceaux, menuiseries
        for g in(-1,1):boite(s,'pierre',Q(b+g*(w+.14),.42),u,.14,.09,Z(0),Z(5.6));boite(s,'pierre',Q(b+g*(w+.12),.42),u,.12,.09,Z(6.8),Z(9.2))
        boite(s,'pierre',Q(b,.42),u,w+.28,.1,Z(5.5),Z(5.72),True);boite(s,'pierre',Q(b,.4),u,w+.35,.07,Z(5.95),Z(6.5),True);boite(s,'pierre',Q(b,.6),u,.32,.3,Z(9.0),Z(9.9),True)
        for k in range(11):boite(s,'pierre',Q(b-w-.1+k*.32,.49),u,.1,.05,Z(6.08+(k%2)*.1),Z(6.28+(k%2)*.1),True)
        for h in(2.55,3.75):bx(s,Q(b,-.1),u,w,.04,Z(h),Z(h+.08),ME)
        for g in(-.75,0,.75):bx(s,Q(b+g*1.,-.1),u,.03,.04,Z(0),Z(5.5),(.12,.12,.13))
        bx(s,Q(b,-.1),u,.03,.04,Z(6.9),Z(9.1),(.12,.12,.13))
    if vit:
        for b in B:vit('vitre_b',Q(b,-.16),Z(.05),N,2*w,5.45);vit('vitre',Q(b,-.16),Z(6.9),N,2*w,2.2)
    for b in B[1:4]: # marquises
        bx(s,Q(b,1.35),u,w+.35,1.05,Z(3.95),Z(4.1),ME);bx(s,Q(b,2.38),u,w+.35,.05,Z(3.85),Z(4.22),ME)
    # entablement : architrave, modillons, corniche
    boite(s,'pierre',Q(m,.45),u,L/2+.1,.3,Z(9.85),Z(10.6),True);boite(s,'pierre',Q(m,.5),u,L/2+.16,.36,Z(10.6),Z(10.8),True)
    n=44
    for i in range(n):
        q=.4+(L-.8)*i/(n-1);boite(s,'pierre',Q(q,.72),u,.14,.34,Z(11.15),Z(11.75),True);boite(s,'pierre',Q(q,.55),u,.12,.18,Z(10.85),Z(11.15),True)
    boite(s,'pierre',Q(m,.7),u,L/2+.55,.75,Z(11.75),Z(12.05),True);boite(s,'pierre',Q(m,.8),u,L/2+.75,.95,Z(12.05),Z(12.3),True)
    # attique et balustrade
    boite(s,'pierre',Q(m,.1),u,L/2-.1,.35,Z(12.3),Z(13.2));boite(s,'pierre',Q(m,.1),u,L/2-.05,.42,Z(13.2),Z(13.35),True)
    pi=[.7,3.,8.2,m-2.7,m+2.7,L-8.2,L-3.,L-.7]
    for q in pi:boite(s,'pierre',Q(q,.1),u,.55,.36,Z(13.35),Z(14.5));boite(s,'pierre',Q(q,.1),u,.62,.42,Z(14.5),Z(14.65),True)
    for q0,q1 in((3.5,7.7),(8.7,m-3.2),(m+3.2,L-8.7),(L-7.7,L-3.5)):
        boite(s,'pierre',Q((q0+q1)/2,.1),u,(q1-q0)/2,.2,Z(14.2),Z(14.45),True);k=max(2,int((q1-q0)/.42))
        for i in range(k):tour(s,'pierre',Q(q0+(q1-q0)*(i+.5)/k,.1),[(.09,Z(13.35)),(.12,Z(13.6)),(.05,Z(13.9)),(.09,Z(14.2))],5)
    for q0,q1 in((1.2,2.4),(L-2.4,L-1.2)):boite(s,'pierre',Q((q0+q1)/2,.1),u,(q1-q0)/2,.3,Z(13.35),Z(14.35))
    # édicule de l'horloge
    boite(s,'pierre',Q(m,.1),u,2.15,.45,Z(13.35),Z(14.1));boite(s,'pierre',Q(m,.15),u,1.55,.5,Z(14.1),Z(17.0));
    for g in(-1,1):
        boite(s,'pierre',Q(m+g*1.5,.35),u,.24,.4,Z(14.1),Z(16.6));boite(s,'pierre',Q(m+g*1.5,.4),u,.33,.47,Z(16.6),Z(16.95),True)
        for i,(da,h) in enumerate(((1.85,1.5),(2.2,.9),(2.5,.45))):boite(s,'pierre',Q(m+g*da,.15),u,.2,.3,Z(14.1),Z(14.1+h))
    boite(s,'pierre',Q(m,.3),u,2.05,.75,Z(16.95),Z(17.15),True)
    t=np.linspace(np.radians(35),np.radians(145),13);R=2.05/np.cos(np.radians(35));oc=np.sin(np.radians(35))*R
    for i in range(12):
        q0,q1=m+R*np.cos(t[i]),m+R*np.cos(t[i+1]);h0,h1=17.15+R*np.sin(t[i])-oc,17.15+R*np.sin(t[i+1])-oc;k0,k1=.15,1.05
        for (ea,eb) in((-.4,1.05),):
            D=[P3(q0,Z(h0+.28),ea-.0),P3(q1,Z(h1+.28),ea-.0),P3(q1,Z(h1+.28),eb),P3(q0,Z(h0+.28),eb)];nz=np.cross(np.subtract(D[1],D[0]),np.subtract(D[2],D[0]))[2];s.quad('pierre',D if nz>0 else D[::-1])
        f=lambda E:s.quad('pierre',E if np.cross(np.subtract(E[1],E[0]),np.subtract(E[2],E[0]))[:2]@N>0 else E[::-1])
        f([P3(q0,Z(h0),1.05),P3(q1,Z(h1),1.05),P3(q1,Z(h1+.28),1.05),P3(q0,Z(h0+.28),1.05)]);f([P3(q0,Z(17.1),.45),P3(q1,Z(17.1),.45),P3(q1,Z(h1),.45),P3(q0,Z(h0),.45)])
    tour(s,'pierre',Q(m,.5),[(.3,Z(18.2)),(.42,Z(18.5)),(.28,Z(18.8)),(.5,Z(19.0)),(.12,Z(19.25)),(0,Z(19.4))],8)
    # cadran
    def disque(r,k,col,n=28):
        g=np.arange(n)*2*np.pi/n;V=np.array([P3(m,Z(15.45),k)]+[P3(m+r*np.cos(x),Z(15.45)+r*np.sin(x),k) for x in g]);F=np.array([[0,i+1,(i+1)%n+1] for i in range(n)]);s.add('trottoir',V,np.r_[F,F[:,::-1]],None,np.repeat([col],len(V),0))
    disque(1.22,.32,PI);disque(1.05,.35,(.93,.94,.90))
    for i in range(12):
        x=i*np.pi/6;d=np.array([np.cos(x),np.sin(x)]);o=np.array([-d[1],d[0]])*.03;V=[P3(m+(d*r_+g*o)[0],Z(15.45)+(d*r_+g*o)[1],.37) for r_,g in((.82,-1),(.98,-1),(.98,1),(.82,1))];s.add('trottoir',V,[[0,1,2],[0,2,3],[0,2,1],[0,3,2]],None,np.repeat([(.08,.08,.08)],4,0))
    for x,l,w_ in((np.radians(60),.55,.05),(np.radians(-30),.82,.035)):
        d=np.array([-np.cos(x),np.sin(x)]);o=np.array([-d[1],d[0]])*w_;V=[P3(m+(d*r_+g*o)[0],Z(15.45)+(d*r_+g*o)[1],.39) for r_,g in((-.12,-1),(l,-1),(l,1),(-.12,1))];s.add('trottoir',V,[[0,1,2],[0,2,3],[0,2,1],[0,3,2]],None,np.repeat([(.05,.05,.05)],4,0))
    sg=-1. if u[0]<0 else 1. # u va vers l'ouest : lecture de gauche à droite vue du nord = +u
    texte(s,"GARE D'AVIGNON CENTRE",lambda x,z,k:P3(m-x,Z(12.75)+z,.95+k),.72,(.95,.95,.93));bx(s,Q(m,1.32),u,7.6,.03,Z(12.5),Z(12.58),ME)
    for g in(-1,1): # drapeaux
        for k in(-.35,0,.35):
            q=m+g*p/2+k
            for i,cc in enumerate(((.05,.12,.42),(.92,.92,.92),(.75,.06,.08))):
                V=[P3(q+k*.9+i*.13,Z(4.9),.9),P3(q+k*.9+(i+1)*.13,Z(4.9),.9),P3(q+k*.9+(i+1)*.13,Z(5.7),.9),P3(q+k*.9+i*.13,Z(5.7),.9)];s.add('trottoir',V,[[0,1,2],[0,2,3],[0,2,1],[0,3,2]],None,np.repeat([cc],4,0))
    # ailes : portiques de béton clair, baies vitrées, fenêtres hautes, corniche
    for x0,x1,yy in((-3.6,40.8,-312.4),(-72.5,-38.4,-314.2)):
        n=int(round((x1-x0)/4.9));p2=(x1-x0)/n;U=np.array([1.,.031]);U/=np.hypot(*U);NN=np.array([-U[1],U[0]]);W0=np.array([x0,yy+(0.031*0)])
        G=lambda q,e=0.:W0+U*q+NN*e
        for i in range(n):
            q=(i+.5)*p2
            for g in(-1,1):bx(s,G(q+g*1.65,.6),U,.28,1.15,Z(-.3),Z(5.5),PC)
            bx(s,G(q,.6),U,1.4,1.0,Z(5.05),Z(5.5),PC);bx(s,G(q,-.2),U,1.4,.1,Z(0),Z(5.05),(.09,.10,.11))
            bx(s,G(q,-.05),U,1.4,.05,Z(3.45),Z(3.62),ME);bx(s,G(q,-.05),U,1.4,.05,Z(2.3),Z(2.38),ME);bx(s,G(q,-.02),U,.03,.05,Z(0),Z(3.45),ME)
            bx(s,G(q,-.30),U,.62,.06,Z(5.9),Z(7.2),(.17,.21,.25));bx(s,G(q,-.27),U,.03,.06,Z(5.9),Z(7.2),(.85,.85,.82));bx(s,G(q,-.27),U,.62,.06,Z(6.52),Z(6.58),(.85,.85,.82))
        boite(s,'pierre',G(n*p2/2,-.35),U,n*p2/2,.12,Z(-.4),Z(8.2));boite(s,'pierre',G(n*p2/2,-.1),U,n*p2/2+.1,.4,Z(8.2),Z(8.6),True)
