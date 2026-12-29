"""Côtés et arrière de l'Opéra, retours d'angle et flancs de l'hôtel de ville.
Opéra : ordonnance relevée sur photos Panoramax (rue Molière, rue Racine, angles) ; milieu de la rue Corneille extrapolé.
Mairie : angle vu sur photo ; flancs extrapolés dans l'ordonnance de la façade."""
import numpy as np
from prim import *
from stpierre import ruban
BRUN=(.55,.39,.24);BRUNF=(.44,.30,.18);ZINC=(.58,.63,.67);GRIS=(.47,.49,.51)
def trait(f,p,q,l,e,col):
    p,q=np.asarray(p,float),np.asarray(q,float);d=(q-p)/max(np.hypot(*(q-p)),1e-6);n=np.array([-d[1],d[0]])*l/2;f.peint(np.array([f.P(*v,e) for v in(p-n,q-n,q+n,p+n)]),col)
def eventail(f,g,e,col):
    V=np.array([f.P(x,z,e) for x,z in g]);f.S.add('enduit' if f.v else 'proc0',V,[[0,i,i+1] for i in range(1,len(g)-1)],np.tile([.005,.004],(len(V),1)),np.repeat([col],len(V),0))
PIE=(.93,.87,.75)
def alleger(f):
    """version carte : boîtes sans dos ni flancs cachés, encadrements et menuiseries à plat"""
    def b(s0,s1,z0,z1,e0,e1,m='pierre'):
        q=[[(s0,z0,e1),(s1,z0,e1),(s1,z1,e1),(s0,z1,e1)]]
        if e1>.1:q+=[[(s0,z1,e1),(s1,z1,e1),(s1,z1,e0),(s0,z1,e0)],[(s0,z0,e0),(s1,z0,e0),(s1,z0,e1),(s0,z0,e1)]]
        if e1>.25 or z1-z0>2:q+=[[(s0,z0,e0),(s0,z0,e1),(s0,z1,e1),(s0,z1,e0)],[(s1,z0,e1),(s1,z0,e0),(s1,z1,e0),(s1,z1,e1)]]
        for Q in q:f.S.quad(m,[f.P(*v) for v in Q])
    def baie(s,z0,z1,w,e=0.,cintre=False,bois=False):
        f.S.tri('sombre',np.array([f.P(x,z,e-.27) for x,z in((s-w,z0),(s+w,z0),(s+w,z1),(s-w,z1))]),[[0,1,2],[0,2,3]]);trait(f,(s,z0),(s,z1),.09,e-.25,(.86,.84,.79));trait(f,(s-w,z0+(z1-z0)*.62),(s+w,z0+(z1-z0)*.62),.07,e-.25,(.86,.84,.79))
    def cadre(s,z0,z1,w,e=0.,l=.2,d=.1,cintre=False):b(s-w-l,s+w+l,z1,z1+l,e,e+d)
    def pilastre(s,w,z0,z1,e=0.,d=.14):b(s-w,s+w,z0,z1-w*1.2,e,e+d);b(s-w*1.3,s+w*1.3,z1-w*1.2,z1,e,e+d+.12)
    f.b=b;f.baie=baie;f.cadre=cadre;f.pilastre=pilastre
def nz(L):return 6 if L else 14
def trou(o,L):
    s,z0,zi,w,k=o;return arc(s,w,z0,zi,0,nz(L)) if k in'DWNB' else np.array([[s-w,z0],[s+w,z0],[s+w,zi],[s-w,zi]])
def menuiserie(f,o,L):
    """D porte à panneaux et imposte, W croisée cintrée, N niche à imposte vitrée, B arcade aveugle, F croisée à fronton"""
    s,z0,zi,w,k=o;g=trou(o,L);e=-.3
    if k=='B':
        V=np.array([f.P(x,z,-.14) for x,z in g]);f.S.tri('pierre',V,[[0,i,i+1] for i in range(1,len(g)-1)]);return
    haut=arc(s,w,zi,zi,0,nz(L))
    if k=='D':
        eventail(f,g,e,BRUN);m=(z0+zi)/2
        for x in(s-w/2,s+w/2):
            for a,b in((z0+.25,m-.1),(m+.1,zi-.2)):
                n=1 if L else 2
                for i in range(n):
                    y0=a+(b-a)*i/n+.06;y1=a+(b-a)*(i+1)/n-.06;f.plat(x-w*.36,x+w*.36,y0,y1,e+.025,BRUNF)
                    if not L:f.plat(x-w*.27,x+w*.27,y0+.1,y1-.1,e+.045,BRUN)
        trait(f,(s,z0),(s,zi),.05,e+.05,BRUNF);trait(f,(s-w,zi),(s+w,zi),.16,e+.06,BRUNF)
        if not L:
            for t in(.25,.5,.75):trait(f,(s,zi+.08),(s+w*.95*np.cos(np.pi*t),zi+w*.95*np.sin(np.pi*t)),.06,e+.04,BRUNF)
        return
    if k=='F':
        f.baie(s,z0,zi,w,bois=True);f.cadre(s,z0,zi,w,l=.2,d=.1);f.b(s-w-.4,s+w+.4,z0-.25,z0-.02,0,.22);f.fronton(s,w+.6,zi+.25,.62,d=.34);return
    V=np.array([f.P(x,z,e) for x,z in g]);f.S.tri('sombre',V,[[0,i,i+1] for i in range(1,len(g)-1)])
    c=BRUN;tb=zi-.02
    if k=='N':f.plat(s-w,s+w,z0,zi-.5,e+.05,(.80,.73,.60));z0=zi-.5
    trait(f,(s-w,zi),(s+w,zi),.13,e+.06,c);trait(f,(s-w+.05,z0),(s-w+.05,zi),.1,e+.05,c);trait(f,(s+w-.05,z0),(s+w-.05,zi),.1,e+.05,c);trait(f,(s,z0),(s,zi),.1,e+.05,c)
    if k=='W':
        f.plat(s-w,s+w,z0,z0+.75,e+.03,c)
        for q in(.45,.72):trait(f,(s-w,z0+(zi-z0)*q),(s+w,z0+(zi-z0)*q),.05,e+.045,c)
    for p,q in zip(haut[:-1],haut[1:]):trait(f,(s+(p[0]-s)*.95,zi+(p[1]-zi)*.95),(s+(q[0]-s)*.95,zi+(q[1]-zi)*.95),.1,e+.05,c)
    if not L:
        for t in(.25,.5,.75):trait(f,(s,zi),(s+w*.95*np.cos(np.pi*t),zi+w*.95*np.sin(np.pi*t)),.05,e+.04,c)
def bande(f,s0,s1,z0,z1,e1,O,dedans):
    """bandeau interrompu par les baies"""
    x=s0
    for o in sorted(O):
        if not dedans(o):continue
        a,b=o[0]-o[3]-.02,o[0]+o[3]+.02
        if a-x>.05:f.b(x,a,z0,z1,0,e1)
        x=max(x,b)
    if s1-x>.05:f.b(x,s1,z0,z1,0,e1)
def descente(f,s,z0,z1):
    if f.v:tour(f.S,'pierre',f.q(s,.1),[(.055,f.g+z0),(.055,f.g+z1)],8);k=f.S.m['taille'][-1];f.S.m['taille'][-1]=(k[0],k[1],k[2],np.repeat([ZINC],len(k[0]),0))
    else:f.plat(s-.055,s+.055,z0,z1,.06,ZINC)
def flanc(f,bas,haut,L,pil=(),desc=(),zb=-1.7,soup=(),large=None):
    """élévation commune de l'Opéra : soubassement, arcades sur imposte, entablement à 6,5 m, étage, corniche haute"""
    if L:alleger(f)
    ouv=[trou(o,L) for o in bas+haut]+[np.array([[s-w,-.35],[s+w,-.35],[s+w,.85],[s-w,.85]]) for s,w in soup]
    if large:a,b,h=large;ouv.append(np.array([[a,-1.2],[b,-1.2],[b,h],[a,h]]))
    f.mur(0,f.L,zb,15.2,ouv,ep=.42);G=lambda o:o[1]<1.3;im=[o for o in bas if o[4] in'DWNB'];hi=[o for o in haut if o[4] in'WB'];lg=[((large[0]+large[1])/2,-1.2,large[2],(large[1]-large[0])/2,'L')] if large else []
    bande(f,0,f.L,zb,1.3,.13,bas+lg,lambda o:o[1]<1.3);bande(f,0,f.L,1.3,1.45,.22,bas+lg,lambda o:o[1]<1.4)
    zi=im[0][2] if im else 4.7;bande(f,0,f.L,zi-.16,zi+.02,.09,bas+lg,lambda o:o[1]<zi and o[2]>zi-.2)
    if hi:zj=hi[0][2];bande(f,0,f.L,zj-.14,zj+.02,.08,haut,lambda o:o[2]>zj-.2)
    for o in bas+haut:
        menuiserie(f,o,L)
        if o[4] in'DWNB':
            s,_,z,w,_=o;A=arc(s,w+.17,z,z,0,nz(L));[trait(f,p,q,.3,.03,PIE) for p,q in zip(A[:-1],A[1:])] if L else ruban(f.S,f.P,[tuple(p) for p in A],-.02,.11,.3)
            if o in haut:f.b(s-w-.25,s+w+.25,o[1]-.2,o[1]-.02,0,.16)
    for s,w in soup:
        V=np.array([f.P(x,z,-.3) for x,z in((s-w,-.35),(s+w,-.35),(s+w,.85),(s-w,.85))]);f.S.tri('sombre',V,[[0,1,2],[0,2,3]])
        for x in np.linspace(s-w,s+w,4 if L else 11)[1:-1]:trait(f,(x,-.35),(x,.85),.035,-.08,(.12,.12,.12))
    f.b(0,f.L,6.5,7.6,0,.10);f.corniche(-.4,f.L+.4,7.6,0,.5,.5,.55);f.b(0,f.L,8.15,9.,0,.12);f.b(0,f.L,13.3,14.4,0,.10);f.corniche(-.5,f.L+.5,14.4,0,.5,.6,.65);f.b(-.05,f.L+.05,15.05,15.75,-1.,.1)
    for s in pil:f.pilastre(s,.34,1.45,6.5,d=.12);f.pilastre(s,.31,9.,13.3,d=.11)
    for s in desc:descente(f,s,.1,7.6);descente(f,s,8.2,14.4)
def opera(Fa,S,vit,L):
    g=25.2
    # rue Molière (nord), de la place vers l'ouest
    f=Fa(S,(-60.9,-184.2),(-115.5,-185.1),g,vit);X=[12.5,18.,23.5,29.];a=4.7
    bas=[(2.45,2.,4.7,.6,'F'),(7.2,-.35,a,1.12,'D')]+[(X[0],1.5,a,.75,'N')]+[(x,1.5,a,.75,'W') for x in X[1:]]+[(34.6,1.15,a,.8,'D'),(40.5,3.7,a,.62,'B'),(46.6,-.55,a,1.25,'D')]
    haut=[(2.45,9.7,12.2,.6,'F')]+[(x,9.4,11.9,.7,k) for x,k in((7.2,'B'),(12.5,'W'),(18.,'B'),(23.5,'W'),(29.,'W'),(34.6,'W'),(40.5,'B'),(46.6,'W'))]
    flanc(f,bas,haut,L,pil=(.42,4.5,f.L-.5),desc=(9.9,20.7,31.8,43.4))
    f.b(33.,36.2,-1.4,1.13,.0,1.5) # perron de la porte haute
    n=4 if L else 8
    for i in range(n):f.b(33.-(i+1)*2.4/n,33.-i*2.4/n,-1.4,1.13-(i+1)*1.75/n,.0,1.5)
    for q in([(36.15,1.13),(36.15,2.05)],[(33.,2.05),(36.2,2.05)],[(33.,1.13),(33.,2.05)],[(30.6,.3),(33.,2.05)],[(33.,1.6),(36.2,1.6)]):trait(f,*q,.05,1.46,(.23,.25,.26))
    f.b(33.8,35.4,9.12,9.24,0,1.05,'pierre')
    for q in([(33.85,9.2),(33.85,10.2)],[(35.35,9.2),(35.35,10.2)],[(33.85,10.2),(35.35,10.2)],[(33.85,9.7),(35.35,9.7)]):trait(f,*q,.05,1.02,(.25,.24,.23))
    # arrière, rue Racine (ouest)
    f=Fa(S,(-115.5,-185.1),(-115.1,-207.5),g,vit);X=[3.3,7.25,11.2,15.15,19.1]
    flanc(f,[(x,-.6 if i==2 else 1.55,4.6,.82,'D' if i==2 else 'W') for i,x in enumerate(X)],[(x,9.4,11.9,.75,'W') for x in X],L,pil=[.45]+[(p+q)/2 for p,q in zip(X[:-1],X[1:])]+[f.L-.45],soup=[(x,.62) for i,x in enumerate(X) if i!=2])
    # rue Corneille (sud), de l'ouest vers la place
    f=Fa(S,(-115.1,-207.5),(-60.9,-206.5),g,vit);X=[10.6,16.1,21.6,27.1,32.6,38.1,43.6]
    bas=[(x,-.4 if i in(1,5) else 1.5,a,.95 if i in(1,5) else .75,'D' if i in(1,5) else 'W') for i,x in enumerate(X)]+[(f.L-2.45,2.,4.7,.6,'F')]
    haut=[(4.,9.7,12.4,.85,'F')]+[(x,9.4,11.9,.7,'W') for x in X]+[(f.L-2.45,9.7,12.2,.6,'F')]
    flanc(f,bas,haut,L,pil=(.6,7.4,f.L-4.5,f.L-.42),desc=(13.4,24.4,35.4,f.L-6.6),large=(1.35,6.55,6.05))
    s0,s1,h=1.35,6.55,6.05;m=(s0+s1)/2;e=-.4 # grande baie des décors, fermée par un panneau de métal gris
    f.plat(s0,s1,-1.2,h,e,GRIS)
    for x in np.arange(s0+.3,s1,.8 if L else .4):
        if abs(x-m)>1.05:trait(f,(x,1.),(x,h),.035,e+.02,(.24,.26,.28))
    for z in np.arange(1.2,3.6,.9 if L else .36):trait(f,(m-.95,z),(m+.95,z),.03,e+.02,(.24,.26,.28))
    for z in(.95,3.75):trait(f,(s0,z),(s1,z),.2,e+.07,(.38,.40,.42))
    A=arc(m,.95,3.9,3.9,0,nz(L))
    for p,q in zip(A[:-1],A[1:]):trait(f,p,q,.2,e+.08,(.42,.44,.46))
def mairie(Fa,S,vit,L,zt):
    """retours d'angle et flancs ; zt = arase du toit"""
    g=23.6;f=Fa(S,(-58.72,-267.),(-59.5,-219.3),g,vit);d=.6
    for a,b,k in((f.L-.55,f.L+d,1),(-d,.55,-1)): # chaînes d'angle : la dalle de façade rejoint les flancs
        f.b(a,b,-.8,zt-g,-1.6,.02);f.b(a,b+.05*(k>0),-.6,1.35,-1.6,.17);p,q=(f.L-.05,b) if k>0 else (a,.05)
        f.b(p,q,1.35,1.45,-1.,.22);f.b(p,q,9.7,9.95,-1.,.22);f.corniche(p,q,9.95,0,.5,.45,.45);f.b(p,q,10.4,11.05,-1.,.12);f.b(p,q,17.35,17.9,-1.,.16);f.b(p,q,17.9,18.7,-1.,.08);f.corniche(p,q,18.7,0,.62,.85,1.2)
        if not L:
            for z in np.arange(1.45,9.5,.52):f.b(p+.02,q-.02,z+.03,z+.49,0,.045)
    for a,c,gd in(((-59.51,-218.72),(-113.8,-219.95),1),((-113.1,-268.15),(-58.71,-267.58),0)):
        f=Fa(S,a,c,g,vit);L and alleger(f);bas=42.4 # longueur des corps hauts depuis la place
        s0,s1=(0,bas) if gd else (f.L-bas,f.L);b0,b1=(bas,f.L) if gd else (0,f.L-bas);X=np.arange(2.6,bas-1.5,4.45);X=X if gd else np.sort(f.L-X)
        R=[(x,1.9,4.3,.68) for x in X]+[(x,6.4,8.3,.55) for x in X]+[(x,11.5,14.2,.62) for x in X];q=lambda o:np.array([[o[0]-o[3],o[1]],[o[0]+o[3],o[1]],[o[0]+o[3],o[2]],[o[0]-o[3],o[2]]])
        f.mur(s0,s1,-.8,zt-g,[q(o) for o in R]);Y=np.arange(b0+2.2,b1-1,4.2);R2=[(x,1.9,4.3,.65) for x in Y]+[(x,6.3,8.2,.55) for x in Y];f.mur(b0,b1,-.8,10.95,[q(o) for o in R2])
        for o in R+R2:
            s,z0,z1,w=o;f.baie(s,z0,z1,w);f.cadre(s,z0,z1,w,l=.18,d=.07);f.b(s-w-.28,s+w+.28,z0-.2,z0-.02,0,.16)
            if o in R and o[1]>11 or o[1]<3:f.b(s-w-.32,s+w+.32,z1+.28,z1+.42,0,.2)
        f.b(s0,s1,-.8,1.35,0,.14);f.b(b0,b1,-.8,1.35,0,.14);f.b(0,f.L,1.35,1.45,0,.2);f.b(s0,s1,9.7,9.95,0,.2);f.corniche(s0-.4*gd,s1+.4*(1-gd),9.95,0,.5,.45,.45);f.b(s0,s1,10.4,11.05,0,.1)
        f.b(s0,s1,17.35,17.9,0,.14);f.corniche(s0-.7*gd,s1+.7*(1-gd),18.7,0,.62,.8,1.2);f.b(s0,s1,19.9,zt-g+.02,-1.2,.1);f.corniche(b0,b1,10.2,0,.6,.45,.55);f.b(b0,b1,10.75,11.,-1.,.1)
        k=bas if gd else f.L-bas;p0=np.array(f.q(k,0));S.quad('pierre',[[*p0,g+10.5],[*(p0-f.N*9),g+10.5],[*(p0-f.N*9),zt],[*p0,zt]][::1 if gd else -1]);f.pilastre(k-(.4 if gd else -.4),.36,1.45,17.35,d=.1)
