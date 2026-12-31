"""Bâtiment sud du campus Hannah-Arendt, face à l'ancien hôpital : socle de calcaire à fentes, bandeau vitré, casquette, mur-rideau à montants décalés, patios sous brise-soleil.
Emprise et hauteurs : BD TOPO et LiDAR HD. Ordonnance : relevé photo 360° de l'auteur (2022), consulté et non reproduit."""
import numpy as np
from triangle import triangulate
from prim import *
from horloge import Fa
BSUD=228;N0,N1=np.array([264.3,148.]),np.array([141.4,118.4]);AXE=61.4;PAT=((AXE,5.1,6.),(82.6,2.6,4.6),(100.6,2.6,4.6));G=19.03
MET,CAD,NEZ,TOIT=(.20,.235,.26),(.155,.18,.20),(.47,.50,.525),(.135,.145,.155);Z1,Z2,ZM,Z3=4.3,6.28,9.75,13.05
RIVE=((264.3,148.),(246.3,106.4),(172.6,88.9),(173.8,84.1),(175.6,84.5),(176.9,78.7),(175.2,78.2),(176.6,72.3),(166.7,74.1),(152.7,76.1),(152.1,78.8),(169.,82.9),(167.9,87.8),(149.8,83.5),(141.4,118.4))
def toits(RO,TP):
    """la couverture reste au niveau de l'acrotère ; les patios du nord y sont découpés"""
    from shapely.geometry import Polygon,Point;from shapely.ops import unary_union
    b=RO[BSUD];u=(N1-N0)/np.hypot(*(N1-N0));n=np.array([u[1],-u[0]]);P=np.array(b[0],float);P[:,2]=np.maximum(P[:,2],G+13.02);bd=Polygon(RIVE).exterior;k=np.array([bd.distance(Point(q)) for q in P[:,:2]])<4.3;P[k,2]=G+13.02;T=np.asarray(b[1],int)
    H=unary_union([Polygon([N0+u*s-n*e for s,e in((x-w,-1),(x+w,-1),(x+w,d),(x-w,d))]) for x,w,d in PAT]);garde=[];V=[];F=[];o=len(P)
    for t in T:
        q=P[t];g=Polygon(q[:,:2])
        if g.area<1e-4 or not g.intersects(H):garde.append(t);continue
        A=np.linalg.lstsq(np.c_[q[:,:2],np.ones(3)],q[:,2],rcond=None)[0];r=g.difference(H)
        for h in getattr(r,'geoms',[r]):
            if h.geom_type!='Polygon' or h.area<1e-3:continue
            c=np.array(h.exterior.coords)[:-1];m=triangulate(dict(vertices=c,segments=[(k,(k+1)%len(c)) for k in range(len(c))]),'p');v=m['vertices'];f=m['triangles'];zv=v@A[:2]+A[2];zv[np.array([H.distance(Point(q)) for q in v])<1.2]=G+13.02;V.append(np.c_[v,zv]);F.append(f+o);o+=len(v)
    TP[BSUD]['mur']=[m for m in TP[BSUD]['mur'] if min(bd.distance(Point(m[0])),bd.distance(Point(m[1])))>4.3 and min(H.distance(Point(m[0])),H.distance(Point(m[1])))>1.3] # ressauts de rive : la couverture y est de niveau
    RO[BSUD]=(np.r_[P,np.concatenate(V)],np.r_[np.array(garde),np.concatenate(F)],*b[2:])
def place(S0,z,INST,vit,Calque):
    S=Calque(S0,(.90,.845,.715));u=(N1-N0)/np.hypot(*(N1-N0));rg=np.random.default_rng(17)
    for k in list(INST): # stores et parasols de l'ancienne façade
        if k.startswith(('store','parasol','table','chaise')):INST[k]=[q for q in INST[k] if not(-1<(np.array(q[:2])-N0)@u<128 and abs((np.array(q[:2])-N0)@np.array([u[1],-u[0]]))<5)]
    def bloc(f,a,b,c,d,e0,e1,col,m='mobilier'):
        P=rect(f.q((a+b)/2,(e0+e1)/2),f.u,(b-a)/2,(e1-e0)/2);V=np.r_[np.c_[P,np.full(4,f.g+c)],np.c_[P,np.full(4,f.g+d)]];S0.add(m,V,[[0,1,5],[0,5,4],[1,2,6],[1,6,5],[2,3,7],[2,7,6],[3,0,4],[3,4,7],[4,5,6],[4,6,7],[2,1,0],[3,2,0]],None,np.repeat([col],8,0))
    def cube(m,p,a,b,z0,z1,col):
        P=rect(p,u,a,b);V=np.r_[np.c_[P,np.full(4,z0)],np.c_[P,np.full(4,z1)]];S0.add(m,V,[[0,1,5],[0,5,4],[1,2,6],[1,6,5],[2,3,7],[2,7,6],[3,0,4],[3,4,7],[4,5,6],[4,6,7]],None,np.repeat([col],8,0))
    def verre(f,a,b,c,d,e):
        if vit:vit('vitre',f.q((a+b)/2,e),f.g+c,f.an,(1,b-a,d-c),(0.,0.,0.))
        else:S0.add('mobilier',[f.P(a,c,e),f.P(b,c,e),f.P(b,d,e),f.P(a,d,e)],[[0,1,2],[0,2,3]],None,[(.10,.15,.18)]*4)
    def rideau(f,a,b,z0,zm,z1,e,m=.98):
        """mur-rideau : montants serrés, traverses décalées d'un panneau à l'autre"""
        n=max(1,int(round((b-a)/m)));X=np.linspace(a,b,n+1)
        for x in X:bloc(f,x-.027,x+.027,z0,z1,e-.09,e+.06,MET)
        for z_,h in((z0,.09),(zm-.05,.10),(z1-.09,.09)):bloc(f,a,b,z_,z_+h,e-.09,e+.075,MET)
        for p,q in((z0+.09,zm-.05),(zm+.05,z1-.09)):
            for i,(x0,x1) in enumerate(zip(X[:-1],X[1:])):
                verre(f,x0+.02,x1-.02,p,q,e-.05);k=(i*5+int(z0+p)*3)%7
                if k in(0,2,3,5):h=p+(q-p)*(.30,.0,.62,.45,.0,.75,.0)[k] if k!=2 else p+(q-p)*.62;bloc(f,x0+.02,x1-.02,h-.03,h+.03,e-.08,e+.045,MET)
    def plein(f,a,b,c,d,e): # vitre qui arrête le visiteur
        S0.add('hall_verre',[f.P(a,c,e),f.P(b,c,e),f.P(b,d,e),f.P(a,d,e)],[[0,1,2],[0,2,3],[0,2,1],[0,3,2]],None,[(.55,.68,.70)]*4)
    def bandeau(f,a,b,z0,z1,e,pas=2.05,tr=(.52,)):
        n=max(1,int(round((b-a)/pas)));X=np.linspace(a,b,n+1);H=[z0]+[z0+(z1-z0)*t for t in tr]+[z1]
        for x in X:bloc(f,x-.04,x+.04,z0,z1,e-.12,e+.05,CAD)
        for h in H:bloc(f,a,b,h-.04,h+.04,e-.12,e+.05,CAD)
        for x0,x1 in zip(X[:-1],X[1:]):
            for h0,h1 in zip(H[:-1],H[1:]):verre(f,x0+.03,x1-.03,h0+.03,h1-.03,e-.05)
    def socle(f,a,b,fentes):
        O=[np.array([[x-.27,.42],[x+.27,.42],[x+.27,2.5],[x-.27,2.5]]) for x in fentes];f.mur(a,b,-1.2,Z1,O,ep=.45);S.quad('pierre',[f.P(a,Z1,0),f.P(b,Z1,0),f.P(b,Z1,-.75),f.P(a,Z1,-.75)])
        for x in fentes:
            verre(f,x-.27,x+.27,.42,2.5,-.36)
            for g in(-.25,.25):bloc(f,x+g-.02,x+g+.02,.42,2.5,-.40,-.30,CAD)
        for x in np.arange(a+5.6,b-1,8.4):bloc(f,x-.012,x+.012,0,Z1-.01,0,.004,(.36,.31,.23)) # joint de dilatation
        bloc(f,a,b,-.2,.10,0,.02,(.42,.38,.30))
    def casquette(f,a,b,d=.62):bloc(f,a,b,Z2,Z2+.10,-.75,d-.06,NEZ);bloc(f,a,b,Z2+.10,Z2+.30,-.75,d,NEZ)
    def acrotere(f,a,b):bloc(f,a,b,Z3,Z3+.14,-.45,.30,TOIT);bloc(f,a,b,Z3+.14,Z3+.24,-.45,.22,TOIT)
    # façade nord
    f=Fa(S,N0,N1,G,None);L=f.L;A0,A1=AXE-5.1,AXE+5.1;V=[]
    for a,b in((0,A0),(A1,L)):
        X=[x for x in np.arange(3.2,L-2,2.35) if a+1<x<b-1 and abs(x-AXE)>14.5 and int(x/2.35)%9!=4];socle(f,a,b,X);bandeau(f,a+.02,b-.02,Z1,Z2,-.62)
    casquette(f,0,L);x=0.
    for c,w,d in PAT+((L+.0,0.,0.),):
        rideau(f,x,c-w,Z2+.30,ZM,Z3,.02);acrotere(f,x,c-w);x=c+w
        if not w:break
        r=Fa(S,f.q(c+w,-d),f.q(c-w,-d),G,None);r=Fa(S,f.q(c-w,-d),f.q(c+w,-d),G,None);rideau(r,0,2*w,Z2+.30,ZM,Z3-.9,0,1.25);bloc(r,0,2*w,Z3-.9,Z3+.2,-.2,.06,TOIT)
        for sg in(-1,1): # retours vitrés du patio
            t=Fa(S,f.q(c-w,0),f.q(c-w,-d),G,None) if sg<0 else Fa(S,f.q(c+w,-d),f.q(c+w,0),G,None);rideau(t,.0,t.L,Z2+.30,ZM,Z3,0,1.15);bloc(t,0,t.L,Z3,Z3+.24,-.12,.25,TOIT)
            for q0,q1 in((Z2+.4,ZM),(ZM,Z3)):pass
        S0.add('taille',[f.P(c-w,Z2+.31,-d),f.P(c+w,Z2+.31,-d),f.P(c+w,Z2+.31,.5),f.P(c-w,Z2+.31,.5)],[[0,2,1],[0,3,2],[0,1,2],[0,2,3]],None,[(.55,.55,.54)]*4)
        for e in np.arange(.02,-d+.2,-.46):bloc(f,c-w,c+w,Z3+.02,Z3+.07,e-.13,e+.0,(.60,.63,.65)) # lames du brise-soleil
        for s in((c-w+.08,c,c+w-.08) if w>4 else (c-w+.08,c+w-.08)):bloc(f,s-.08,s+.08,Z3-.20,Z3+.02,-d,.30,TOIT)
        bloc(f,c-w,c+w,Z3-.18,Z3+.12,.06,.30,TOIT)
        if w<4: # garde-corps de verre
            for s in np.linspace(c-w,c+w,5):bloc(f,s-.02,s+.02,Z2+.3,Z2+1.35,.30,.34,MET)
            bloc(f,c-w,c+w,Z2+1.32,Z2+1.38,.29,.35,MET)
    # bandeau rouge de l'entrée
    bloc(f,A0-.05,A1+.05,Z2+.36,Z2+1.36,.38,.44,(.62,.075,.10));bloc(f,A0-.06,A0+.34,Z2+.36,Z2+1.36,.375,.446,(.86,.40,.06))
    # portique : façade de verre, cinq travées de portes dont quatre ouvertes
    e=-.42;X=np.linspace(A0,A1,6);bandeau(f,A0,A1,2.62,Z2,e,2.04,(.36,.70))
    for x in X:bloc(f,x-.05,x+.05,0,2.62,e-.12,e+.06,CAD)
    bloc(f,A0,A1,2.52,2.66,e-.14,e+.08,CAD)
    for i,(a,b) in enumerate(zip(X[:-1],X[1:])):
        if i==2:verre(f,a+.05,b-.05,.06,2.52,e);plein(f,a+.05,b-.05,.06,2.52,e-.09);bloc(f,a+.05,b-.05,.0,.08,e-.05,e+.04,CAD);[bloc(f,a+.62+.24*k,a+.76+.24*k,1.25,1.95+.1*(k==1),e+.01,e+.03,c) for k,c in enumerate(((.72,.13,.10),(.72,.13,.10),(.88,.50,.10)))];continue
        for x,sg in((a+.06,1),(b-.06,-1)):
            t=np.radians(82);q0=f.q(x,e+.05);q1=q0+(f.u*sg*np.cos(t)+f.N*np.sin(t))*.94;D=Fa(S,q0,q1,G,None)
            for x0,x1 in((0,.07),(.87,.94)):bloc(D,x0,x1,.03,2.48,-.025,.025,CAD)
            for h in(.03,1.0,2.40):bloc(D,0,.94,h,h+.08,-.025,.025,CAD)
            S0.add('hall_verre',[D.P(.07,.1,0),D.P(.87,.1,0),D.P(.87,2.4,0),D.P(.07,2.4,0)],[[0,1,2],[0,2,3],[0,2,1],[0,3,2]],None,[(.55,.68,.70)]*4)
    # vestibule : murs de calcaire, plafond de béton, écran intérieur
    D=9.2;b0,b1=A0+.02,A1-.02;zc=5.1;cl=lambda z0:(.80,.72,.60)
    for x,sg in((b0,1),(b1,-1)):
        w=Fa(S,f.q(x,-D),f.q(x,-.45),G,None) if sg<0 else Fa(S,f.q(x,-.45),f.q(x,-D),G,None)
        w=w if (w.N@f.u)*sg>0 else Fa(S,w.c,w.a,G,None);w.mur(0,w.L,-.3,3.6,[np.array([[w.L*.5-.55,.0],[w.L*.5+.55,.0],[w.L*.5+.55,2.25],[w.L*.5-.55,2.25]])],ep=.3);bandeau(w,0,w.L,3.6,zc,-.05,2.2,());bloc(w,w.L*.5-.55,w.L*.5+.55,0,2.25,-.22,-.17,(.30,.115,.08))
    S0.add('taille',[f.P(b0,.05,-D-7),f.P(b1,.05,-D-7),f.P(b1,.05,.3),f.P(b0,.05,.3)],[[0,1,2],[0,2,3]],None,[(.66,.585,.52)]*4)
    S0.add('taille',[f.P(b0,zc,-D-7),f.P(b1,zc,-D-7),f.P(b1,zc,e),f.P(b0,zc,e)],[[0,2,1],[0,3,2],[0,1,2],[0,2,3]],None,[(.60,.585,.55)]*4)
    bloc(f,b0+1.2,b1-1.2,.05,.075,-3.4,-.6,(.22,.235,.25))
    for x in np.linspace(b0+1.5,b1-1.5,4):
        for y in(-2.4,-5.,-7.6):S0.add('phare' if 0 else 'mobilier',[f.P(x+.09*np.cos(t),zc-.01,y+.09*np.sin(t)) for t in np.linspace(0,2*np.pi,9)[:-1]],[[0,i,i+1] for i in range(1,7)]+[[0,i+1,i] for i in range(1,7)],None,[(.98,.96,.90)]*8)
    w=Fa(S,f.q(b0,-D),f.q(b1,-D),G,None);bandeau(w,0,w.L,2.95,zc,0,1.7,(.45,));bloc(w,0,w.L,2.55,2.95,-.06,.05,(.62,.74,.74))
    for x0,x1 in((0,2.2),(4.2,7.9)):bandeau(w,x0,x1,.03,2.55,0,1.85,(.40,));plein(w,x0,x1,.03,2.55,-.09)
    for y in(-D-6.9,):r=Fa(S,f.q(b0,y),f.q(b1,y),G,None);bandeau(r,0,r.L,.03,zc,0,2.2,(.5,));plein(r,0,r.L,.03,2.6,-.09)
    for x in(b0,b1):
        for s_ in(1,-1):S0.add('taille',[f.P(x,0,-D),f.P(x,0,-D-7),f.P(x,zc,-D-7),f.P(x,zc,-D)][::s_],[[0,1,2],[0,2,3]],None,[(.66,.66,.63)]*4)
    for x in(b0+1.6,b0+2.2,b1-2.2,b1-1.6):tour(S0,'mobilier',f.q(x,-D-2.6),[(.20,G),(.20,G+zc)],14,0,(.33,.43,.50))
    # autres façades : même composition
    R=[np.array(p,float) for p in RIVE]
    for a,c in zip(R[:-1],R[1:]):
        w=Fa(S,c,a,G+.0,None)
        if w.L<3.2:w.mur(0,w.L,-1.2,Z3,());acrotere(w,0,w.L);continue
        X=[x for x in np.arange(2.4,w.L-1.2,2.35) if int(x/2.35)%7!=3];socle(w,0,w.L,X);bandeau(w,.02,w.L-.02,Z1,Z2,-.62);casquette(w,0,w.L,.35);rideau(w,0,w.L,Z2+.3,ZM,Z3,.02,1.22);acrotere(w,0,w.L)
    # abords : bacs de couleur, mâts de granit, corbeilles, bornes
    def bac(p,c):h=z(*p);tour(S0,'mobilier',p,[(.0,h-.05),(.33,h-.05),(.36,h+.08),(.50,h+.82),(.55,h+.84),(.55,h+.92),(.47,h+.92),(.45,h+.80),(.0,h+.80)],20,0,c);INST.setdefault('buis',[]) if 0 else None
    p1=f.q(AXE);ax=np.array([186.53,195.66])-p1;ax/=np.hypot(*ax);pp=np.array([-ax[1],ax[0]]);J=lambda s,e_:p1+ax*e_+pp*s # allée dallée, de la porte de verre au péristyle
    OR,RO=(.78,.33,.03),(.60,.05,.045);n=f.N
    for s,e_,c in((-5.9,7.5,OR),(6.1,6.4,RO),(-5.9,25.,RO),(6.1,27.,OR),(-5.8,41.,OR),(5.9,43.,RO)):bac(J(s,e_),c)
    for s,e_ in((-6.6,9.5),(6.7,8.6),(-6.6,22.),(6.7,22.),(-6.6,35.),(6.7,35.)):
        p=J(s,e_);h=z(*p);cube('taille',p,.11,.11,h-.2,h+3.5,(.66,.63,.58));cube('mobilier',p,.10,.10,h+3.5,h+3.95,(.97,.95,.86))
    for s in(-7.2,7.1,-8.3,8.2):
        p=f.q(AXE+s,1.1);h=z(*p)
        if abs(s)<8:tour(S0,'mobilier',p,[(.0,h),(.20,h),(.22,h+.75),(.20,h+.75),(.0,h+.6)],12,0,(.10,.10,.105));cube('mobilier',p,.03,.24,h,h+1.02,(.10,.10,.105))
        else:cube('mobilier',p,.05,.05,h,h+.95,(.08,.08,.085))
    print('bâtiment sud posé')
