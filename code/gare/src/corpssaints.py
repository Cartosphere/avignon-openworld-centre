"""Place des Corps-Saints : ancienne église des Célestins (façade ouest et mur nord redessinés), portail du couvent, chapelle, fontaine aux Cygnes,
bandes de pierre et terrasses. Plan : BD TOPO ; hauteurs : LiDAR HD ; terrasses : OpenStreetMap ; dessin : photos Panoramax (référence visuelle)."""
from zones import *
from ordre import *
G0=18.75;A_=np.array([164.9,-92.4]);C_=np.array([168.4,-123.8]);BOI=(.115,.052,.028);GR=(.62,.60,.56);HT=[]
PALE={637,636,875,874,634,1414,635,735,638,11,7,12,19,855,424,793,877,79,78,80,960,81,532,1120,1430,1130,435,103,102,1138,82}
def cote(w):
    x,y=(w['a']+w['c'])/2;N=w['N']
    if w['b']==863:return 'o' if x<169.3 and y>-124.2 and y<-92.6 and not(y<-122.5 and N[1]<-.5) else 'n' if y>-93.2 and N[1]>.6 and x<183. else None
    if w['b'] in(410,411):return 's' if N[1]>.6 and x<169.3 and y>-127.2 and y<-123.4 else None
    if w['b']==956:return 'c' if N[1]>.6 and y>-47.6 and 170.<x<178. else None
def remplace(w):return cote(w) is not None
def hauteurs(W,profil):
    """crête des murs remplacés, pour raccorder les façades aux toits du modèle"""
    HT.clear()
    for w in W:
        k=cote(w)
        if k:t,z=profil(w);u=(w['c']-w['a'])/w['L'];HT.append((k,w['a']+u*np.asarray(t)[:,None],np.asarray(z)))
def crete(F,k,x,defaut):
    """crête relevée le long d'une façade ; valeur de secours en essai"""
    L=[(p,z) for q,p,z in HT if q==k]
    if not L:return np.full(len(x),defaut-F.g)
    p=np.concatenate([a for a,_ in L]);z=np.concatenate([b for _,b in L]);s_=(p-F.a)@F.u;return np.array([z[np.abs(s_-v)<=max(.8,np.abs(s_-v).min()+.3)].max() for v in x])-F.g
def baie(F,x,w,zb,zs,po,e=-.42,nx=3,nz=7,cadre=.0,grille_=False):
    q=arc(x,w,zb,zs,po,12);F.croisee(q,e,(.16,.15,.14),nx,nz,.05)
    if cadre:F.ruban(q[1:],-.05,.10,cadre)
    return q
def archivolte(F,x,w,zb,zs,po,l=.26,e=.22,n=2):
    for k in range(n):q=arc(x,w+l*k,zb,zs,po*(w/(w+l*k)),18);F.ruban(q[1:],-.05,e*(1 if k==0 else .55),l*.8)
def porte(F,x,w,zb,zh,e=-.34,c=BOI,n=2):
    F.peint(x-w,x+w,zb,zh,e,e-.08,c);m=np.array(c)*.55
    for i in range(int(w*2/.17)):F.peint(x-w+.17*(i+1)-.008,x-w+.17*(i+1)+.008,zb,zh,e+.006,e,tuple(m))
    for z in(zb+.35,zh-.4):F.peint(x-w,x+w,z,z+.07,e+.025,e,(.02,.02,.02))
def eglise(s,GT):
    s.teinte=(.97,.92,.81);F=Fac(s,A_,C_,G0);X=lambda t:((113.7+(t-113.7)*.76)-92.4)*F.L/31.4;H=lambda z:z-G0
    # contour : partie ruinée, rampant, pignon de la nef, bas-côté
    T=[(93.5,26.),(94.5,26.3),(95.3,27.4),(96.6,27.2),(97.4,28.3)];pr=[(0,-1.2),(F.L,-1.2),(F.L,H(33.9)),(X(121.35),H(34.6)),(X(121.35),H(37.5)),(X(113.5),H(39.75)),(X(107.),H(37.5)),(X(107.),H(33.7)),(X(103.),H(31.9)),(X(99.),H(30.2)),(X(95.4),H(28.5)),(X(93.8),H(28.1)),(X(92.6),H(27.)),(X(90.8),H(26.7)),(X(89.4),H(25.9)),(0,H(26.2))]
    w=.76;O=[];q=lambda t,b,zb,zs,po:arc(X(t),b*w,H(zb),H(zs),po,12)
    O+=[q(96.6,1.,18.75,21.4,.15),q(103.65,1.05,22.3,25.,.55),R_(X(102.5),X(104.7),0,H(21.5)),q(113.5,.7,29.2,32.3,.7),q(113.55,.98,18.95+.45,22.1,.35),q(113.5,.16,37.6,38.2,.6),q(124.3,1.25,22.6,25.4,.55),R_(X(123.5),X(125.3),0,H(21.8)),R_(X(121.95),X(123.2),H(31.2),H(32.2))]
    O.append(np.array([(X(105.8),H(30.2)),(X(105.8),H(31.7)),(X(104.6),H(31.45)),(X(103.2),H(30.9)),(X(101.9),H(30.15)),(X(103.),H(30.25)),(X(104.4),H(30.35))]))
    F.perce(O,-1.2,20,ep=.75,dos=True,prof=pr)
    # toits et mur de couronnement : rampants moulurés
    F.ruban([(X(106.6),H(37.45)),(X(113.5),H(39.85)),(X(121.8),H(37.45))][::-1],-.75,.24,.2);F.ruban([(X(121.4),H(34.7)),(F.L,H(33.98))][::-1],-.75,.18,.16)
    # ruines du côté nord : arcature aveugle
    for t,b,zs,a_ in((91.2,2.05,21.5,.5),(96.5,2.15,21.8,.45)):archivolte(F,X(t) if t>92 else 1.35,min(b*w,1.3) if t<92 else b*w,H(19.6 if t<92 else 21.2),H(zs),a_,.24,.2)
    F.bx(.15,1.2+1.6,H(21.3),H(21.45),.14)
    for t in(94.,99.2,107.,120.4,126.8): # impostes et colonnettes engagées
        x=np.clip(X(t),.2,F.L-.2);F.bx(x-.55 if t<120 else x-.5,min(x+.5,F.L),H(24.55),H(24.85),.42) if t>99 else F.bx(x-.35,x+.35,H(21.2),H(21.5),.32)
    # contreforts : trois piles à ressauts
    def pile(x,b,zt,e,zb=None,res=None):
        F.bx(x-b,x+b,-1.,H(zt),e);Q=[F.P(x-b,H(zt),e),F.P(x+b,H(zt),e),F.P(x+b,H(zt)+e*.8,0),F.P(x-b,H(zt)+e*.8,0)];s.quad('pierre',Q);s.tri('pierre',np.array([F.P(x-b,H(zt),0),F.P(x-b,H(zt),e),F.P(x-b,H(zt)+e*.8,0)]),[[0,1,2],[0,2,1]]);s.tri('pierre',np.array([F.P(x+b,H(zt),e),F.P(x+b,H(zt),0),F.P(x+b,H(zt)+e*.8,0)]),[[0,1,2],[0,2,1]])
        F.bx(x-b-.12,x+b+.12,-1.,.55,e+.16);F.bx(x-b-.08,x+b+.08,H(24.3) if zt>25 else 3.,(H(24.3) if zt>25 else 3.)+.16,e+.12)
    pile(X(99.65),.55,28.2,.75);pile(X(107.),.72,33.6,.85);pile(X(120.4),.78,36.6,.85)
    for x0,k in((X(107.),(-.5,-.2,.2,.5)),(X(120.4),(-.5,-.2,.2,.5))):
        for d in k:c=F.a+F.u*(x0+d)+F.N*.93;tour(s,'pierre',c,[(.17,G0),(.17,G0+.5),(.12,G0+.62),(.12,H(24.2)+G0),(.19,G0+H(24.55)),(.19,G0+H(24.75)),(0.001,G0+H(24.8))],8)
    for t,b in((107.,.72),(120.4,.78)):F.bx(X(t)-b,X(t)+b,-1.,H(37.3),0,-5.) # retours de la nef
    # grande arcade de la nef, bandeaux et lancette
    archivolte(F,X(113.7),5.05*w+.35,H(24.9),H(31.6),.32,.34,.36,3)
    for t in(111.75,115.3):F.bx(X(t)-.33,X(t)+.33,H(19.),H(33.7),.13);F.bx(X(t)-.38,X(t)+.38,H(33.7),H(33.85),.17)
    baie(F,X(113.5),.7*w,H(29.2),H(32.3),.7,-.5,3,8,.16);baie(F,X(113.5),.16*w,H(37.6),H(38.2),.6,-.6,1,1)
    # travées latérales
    for t,b,zs,a_ in((103.55,2.55,24.9,.42),(124.1,2.75,25.4,.42)):archivolte(F,X(t),b*w,H(24.85),H(zs),a_,.27,.24,2)
    q=baie(F,X(103.65),1.05*w,H(22.3),H(25.),.55,-.45,5,10,.14);q=baie(F,X(124.3),1.25*w,H(22.6),H(25.4),.55,-.45,5,10,.14);baie(F,X(122.575),.62*w,H(31.2),H(32.2)-.01,0,-.4,2,2) if 0 else F.croisee(R_(X(121.95),X(123.2),H(31.2),H(32.2)),-.4,(.16,.15,.14),4,3,.04)
    for t0,t1,z in((102.5,104.7,21.5),(123.5,125.3,21.8)):porte(F,(X(t0)+X(t1))/2,(X(t1)-X(t0))/2,.0,H(z));F.bx(X(t0)-.15,X(t1)+.15,H(z),H(z)+.22,.12)
    q=arc(X(96.6),1.*w,0,H(21.4),.15,12);porte(F,X(96.6),1.*w,0,H(21.4));F.plaque([(x,z) for x,z in arc(X(96.6),1.*w,H(21.4)-.01,H(21.4),.15,12)[2:]],-.38,'sombre');F.ruban(q[1:],-.05,.16,.18)
    # petit portail en accolade, croix et marches
    x=X(113.55);b=.98*w;q=arc(x,b,.65,H(22.1),.35,14);F.plaque(q,-.36,BOI)
    for k in range(-3,4):F.peint(x+k*.21-.008,x+k*.21+.008,.65,H(22.1),-.35,-.36,(.05,.022,.012))
    F.peint(x-.01,x+.01,.65,H(22.6),-.34,-.36,(.03,.015,.01));archivolte(F,x,b+.1,.65,H(22.1),.35,.17,.2,2)
    k=np.linspace(0,1,9);g=[(x-(b+.42)*(1-v),H(21.9)+1.0*v**.6+.55*v**4) for v in k];F.ruban(g+[(2*x-a,c) for a,c in g[::-1][1:]],-.02,.24,.13);F.bx(x-b-.75,x-b-.38,H(21.75),H(21.95),.2);F.bx(x+b+.38,x+b+.75,H(21.75),H(21.95),.2);F.bx(x-.05,x+.05,H(23.75),H(24.75),.12);F.bx(x-.3,x+.3,H(24.28),H(24.4),.12)
    for i in range(4):bloc(s,F.a+F.u*x+F.N*(.45+.17*(3-i)),F.u,1.25+.16*(3-i),.62+.17*(3-i),G0-.4,G0+.16*(i+1),PIER)
    F.bx(0,F.L,-1.,.3,.10)
    # ---- mur nord : chapelles ruinées et portail Renaissance
    N=Fac(s,(182.9,-90.75),A_,18.5);x=np.linspace(0,N.L,13);zc=np.clip(crete(N,'n',x,26.),6.2,9.5);rg=np.random.default_rng(5);zc=zc+rg.uniform(-.35,.25,len(x));xp=N.L-3.65;zc[x>N.L-6.]=8.2;tw=[1.9,5.4,9.2]
    O=[arc(v,.55,2.1,3.9,.55,12) for v in tw]+[R_(xp-.78,xp+.78,.2,3.75)];N.perce(O,-1.,8,ep=.7,dos=True,prof=[(0,-1.),(N.L,-1.)]+[(a,b) for a,b in zip(x,zc)][::-1])
    for v in tw:baie(N,v,.55,2.1,3.9,.55,-.4,3,6);archivolte(N,v,.62,3.6,3.9,.55,.16,.14,1);N.bx(v-.8,v+.8,1.9,2.1,.22)
    for v in(.4,3.6,7.3,11.):N.bx(v-.32,v+.32,-1.,6.4,.55);s.quad('pierre',[N.P(v-.32,6.4,.55),N.P(v+.32,6.4,.55),N.P(v+.32,7.,0),N.P(v-.32,7.,0)])
    N.bx(0,N.L-6.,-1,.5,.14);renaissance(s,N,xp)
    couvent(s);chapelle(s)
def fronton(F,x,b,z,h,e,courbe=True,n=14):
    """fronton cintré ou triangulaire : tympan plein et rampants moulurés"""
    v=np.linspace(-1,1,n+1) if courbe else np.array([-1,0,1.]);p=[(x+b*k,z+h*((1-k*k) if courbe else 1-abs(k))) for k in v];F.plaque([(x-b,z-.001)]+[(x+b,z-.001)]+p[::-1][1:-1],e-.32,'taille');F.ruban(p[::-1],-.1,e,.2);F.ruban([(a,c+.17) for a,c in p][::-1],-.1,e+.14,.16)
def renaissance(s,F,x):
    porte(F,x,.78,.2,3.75,-.42);F.peint(x-.02,x+.02,.2,3.75,-.36,-.42,(.05,.02,.012))
    for z0,z1 in((.45,1.5),(1.7,2.7),(2.9,3.6)):
        for g in(-1,1):F.ruban([(x+g*.4-.27,z0),(x+g*.4-.27,z1),(x+g*.4+.27,z1),(x+g*.4+.27,z0),(x+g*.4-.27,z0)],-.42,-.36,.06,None,(.075,.032,.018))
    F.ruban([(x-.95,.0),(x-.95,3.95),(x+.95,3.95),(x+.95,.0)],-.05,.24,.3);F.ruban([(x-1.22,3.4),(x-1.22,4.15),(x+1.22,4.15),(x+1.22,3.4)],-.05,.18,.18);F.bx(x-1.15,x+1.15,4.2,4.85,.2);F.corniche(x-1.3,x+1.3,4.85,((.12,.3),(.1,.45),(.14,.6)));[F.bosse(x+g*.55,4.52,.3,.18,.09,.2,10) for g in(-1,1)];F.bosse(x,4.52,.2,.24,.14,.2,10)
    F.ruban([(x-1.35,5.45),(x-1.35,7.0),(x+1.35,7.),(x+1.35,5.45),(x-1.35,5.45)],-.05,.1,.12);[F.bx(x+g*1.95-.8,x+g*1.95+.8,0,7.3,.06) for g in(-1,1)];F.bx(x-1.2,x+1.2,5.3,7.3,.06)
    for g in(-1,1):
        c=F.a+F.u*(x+g*2.15)+F.N*.72;boite(s,'pierre',c,F.u,.52,.52,F.g-.6,F.g+.35,True);boite(s,'pierre',c,F.u,.43,.43,F.g+.35,F.g+1.65,True);boite(s,'pierre',c,F.u,.52,.52,F.g+1.65,F.g+1.88,True);tour(s,'pierre',c,[(.40,F.g+1.88),(.42,F.g+1.96),(.35,F.g+2.05),(.38,F.g+2.12),(.315,F.g+2.2),(.315,F.g+4.4),(.275,F.g+6.62),(.31,F.g+6.68)],20)
        for k in range(12):a=k*np.pi/6;q=c+np.array([np.cos(a),np.sin(a)])*.30;L=VG.Lot();L.poutre([*q,F.g+2.3],[*(c+(q-c)*.9),F.g+6.5],.07,.07,(1,1,1));[s.add('taille',V,f-f.min()) for V,f in zip(map(np.asarray,L.V),map(np.asarray,L.F))]
        for k in range(8):a=k*np.pi/4;d=np.array([np.cos(a),np.sin(a)]);p=np.array([-d[1],d[0]]);[s.quad('pierre',Q) for z,h,r in((6.7,.34,.12),(6.95,.36,.16)) for Q0 in([[*(c+d*.29-p*.11),F.g+z],[*(c+d*.29+p*.11),F.g+z],[*(c+d*(.31+r)+p*.05),F.g+z+h],[*(c+d*(.31+r)-p*.05),F.g+z+h]],) for Q in(Q0,Q0[::-1])]
        boite(s,'pierre',c,F.u,.44,.44,F.g+7.3,F.g+7.42,True);F.bx(x+g*2.15-.36,x+g*2.15+.36,1.9,7.3,.2)
    F.bx(x-2.62,x+2.62,7.42,7.72,1.12);F.bx(x-2.68,x+2.68,7.72,7.86,1.18);F.bx(x-2.6,x+2.6,7.86,8.42,1.1);[F.bosse(x+k*.62,8.14,.2,.17,.07,1.1,8) for k in range(-3,4)];F.modillons(x-2.6,x+2.6,8.42,8.56,1.3,.24,.12);F.corniche(x-2.85,x+2.85,8.56,((.12,1.38),(.14,1.55),(.1,1.68)));fronton(F,x,2.75,8.92,1.5,1.45);F.bosse(x,9.65,.5,.62,.3,1.13,12);F.bosse(x,10.2,.3,.22,.24,1.2,10)
    for k,z in((-2.45,8.95),(0,10.65),(2.1,9.45),(2.65,8.95)):c=F.a+F.u*(x+k)+F.N*.85;boite(s,'pierre',c,F.u,.2,.2,F.g+z-.25,F.g+z+.35,True);tour(s,'pierre',c,[(.12,F.g+z+.35),(.09,F.g+z+.45),(.22,F.g+z+.62),(.25,F.g+z+.85),(.17,F.g+z+1.1),(.001,F.g+z+1.22)],10)
    for k in range(2):bloc(s,F.a+F.u*x+F.N*(1.0-.25*k),F.u,1.6-.15*k,.62-.1*k,F.g-.4,F.g+.1*(k+1),PIER)
def couvent(s):
    """aile nord du couvent, au fond de la place : portail à fronton et baies grillées"""
    s.teinte=(.95,.90,.79);F=Fac(s,(168.7,-123.85),(148.6,-126.15),G0);L=F.L;x=np.linspace(0,L,26);z=np.clip(crete(F,'s',x,32.5),9.5,18.);m=6.4;w=[R_(a-.5,a+.5,zb,zb+h) for a,zb,h in((1.7,.9,1.35),(12.2,.95,1.4),(14.6,5.4,1.5),(14.6,8.7,1.4),(17.9,5.4,1.5),(17.9,8.7,1.4),(10.8,8.7,1.3),(3.,8.8,1.3),(17.4,1.,1.5))];p=[R_(9.95,10.85,0,2.2)];g=arc(m,1.0,.15,3.35,0,18);F.perce(w+p+[g],-1.,12,ep=.7,dos=True,prof=[(0,-1.),(L,-1.)]+list(zip(x,z))[::-1])
    for q in w:F.croisee(q,-.4,(.14,.13,.12),3,4,.045);a,b,c,d=q[:,0].min(),q[:,0].max(),q[:,1].min(),q[:,1].max();F.ruban([(a-.09,c),(a-.09,d+.09),(b+.09,d+.09),(b+.09,c),(a-.09,c)],-.05,.05,.16)
    porte(F,10.4,.45,0,2.2);F.plaque(g,-.42,(.42,.45,.47));F.bx(m-1.,m+1.,2.95,3.2,-.2,-.45);F.croisee(arc(m,.93,3.2,3.35,0,14),-.3,(.45,.46,.46),5,1,.05)
    for e in(-1,1):
        for z0,z1 in((.35,1.1),(1.25,2.75)):F.ruban([(m+e*.5-.34,z0),(m+e*.5-.34,z1),(m+e*.5+.34,z1),(m+e*.5+.34,z0),(m+e*.5-.34,z0)],-.42,-.36,.06,None,(.32,.35,.37))
    F.peint(m-.012,m+.012,.15,2.95,-.36,-.42,(.2,.22,.23));F.ruban(arc(m,1.14,.2,3.35,0,18)[1:],-.05,.2,.26);F.bosse(m,4.55,.18,.26,.16,.2,8);[F.bosse(m+e*.95,4.35,.24,.24,.09,.1,8) for e in(-1,1)]
    for e in(-1,1):
        for d in(1.65,2.2):
            c=F.a+F.u*(m+e*d)+F.N*.42;boite(s,'pierre',c,F.u,.24,.24,F.g-.5,F.g+1.25,True);tour(s,'pierre',c,[(.21,F.g+1.25),(.22,F.g+1.33),(.165,F.g+1.42),(.165,F.g+2.4),(.145,F.g+4.35),(.2,F.g+4.45),(.23,F.g+4.62),(.23,F.g+4.7)],14)
        F.bx(m+e*1.92-.62,m+e*1.92+.62,-.5,4.7,.14)
    F.bx(m-2.55,m+2.55,4.7,4.98,.62);F.bx(m-2.5,m+2.5,4.98,5.38,.56);F.corniche(m-2.7,m+2.7,5.38,((.1,.7),(.12,.84),(.1,.95)));fronton(F,m,2.55,5.7,1.05,.8,False);F.bosse(m,6.25,.4,.5,.22,.5,12);bloc(s,F.a+F.u*m+F.N*.6,F.u,1.5,.6,F.g-.4,F.g+.14,PIER);F.bx(0,L,-1.,.45,.08)
def chapelle(s):
    s.teinte=(.93,.88,.77);F=Fac(s,(177.95,-45.35),(170.1,-46.95),18.);L=F.L;x=np.linspace(0,L,11);z=crete(F,'c',x,25.5);z=np.maximum(z,6.8);m=L*.5;t=(x-m)/(L/2);pg=np.maximum(z.min(),z.max()-.55-1.2*np.abs(t)*0);z=np.where(np.isfinite(z),z,7.5);q=arc(m,1.0,0,2.35,.3,16);o=np.array([(m+.62*np.cos(k),5.45+.62*np.sin(k)) for k in np.linspace(0,2*np.pi,20,endpoint=False)]);F.perce([q,o],-1.,8,ep=.7,dos=True,prof=[(0,-1.),(L,-1.)]+list(zip(x,z))[::-1])
    F.plaque(q,-.5,(.16,.018,.018));F.peint(m-.012,m+.012,0,3.3,-.46,-.5,(.06,.01,.01));archivolte(F,m,1.1,0,2.35,.3,.24,.2,3);F.plaque(o,-.45,'sombre');k=np.linspace(0,2*np.pi,25);F.ruban([(m+.72*np.cos(v),5.45+.72*np.sin(v)) for v in k],-.05,.1,.2)
    for v in(.45,L-.45):F.bx(v-.42,v+.42,-1.,4.6,.8);s.quad('pierre',[F.P(v-.42,4.6,.8),F.P(v+.42,4.6,.8),F.P(v+.42,6.2,0),F.P(v-.42,6.2,0)]);[s.tri('pierre',np.array([F.P(v+d,4.6,0),F.P(v+d,4.6,.8),F.P(v+d,6.2,0)]),[[0,1,2],[0,2,1]]) for d in(-.42,.42)]
    F.bx(0,L,-1.,.4,.1);bloc(s,F.a+F.u*m+F.N*.5,F.u,1.5,.5,17.6,18.13,PIER)
FO=(165.3,-36.1)
def fontaine(s,h):
    c=np.array(FO);z=h(c);s.teinte=(.90,.82,.72);n=40;tour(s,'pierre',c,[(3.35,z-.3),(3.35,z+.14),(3.2,z+.2),(3.12,z+.5),(3.22,z+.62),(3.24,z+.74),(3.12,z+.82),(2.86,z+.82),(2.76,z+.74),(2.76,z+.2)],n);t=np.linspace(0,2*np.pi,n+1)[:-1];prisme(s,'bassin',c+np.c_[np.cos(t),np.sin(t)]*2.78,z+.1,z+.58);tour(s,'pierre',c,[(1.0,z+.1),(1.,z+.66),(.94,z+.72),(.001,z+.72)],8);s.teinte=None
    J=VG.Lot();V=(.008,.075,.045);D=(.42,.27,.07);b=z+.7
    J.rev(c,[(.92,b),(.92,b+.12),(.80,b+.2),(.78,b+.42),(.86,b+.5),(.84,b+.58),(.52,b+.7),(.36,b+.95),(.32,b+1.15),(.44,b+1.3),(.50,b+1.42),(.46,b+1.62),(.30,b+1.74),(.27,b+1.9),(.34,b+1.98),(.30,b+2.1),(.27,b+2.3),(.36,b+2.42),(.60,b+2.52),(.62,b+2.58),(.42,b+2.62),(.5,b+2.72)],16,V);J.rev(c,[(.5,b+2.72),(.95,b+2.92),(1.42,b+3.12),(1.52,b+3.2),(1.5,b+3.26),(1.38,b+3.2),(.3,b+3.1),(.001,b+3.1)],12,V);J.rev(c,[(.22,b+3.08),(.2,b+3.3),(.09,b+3.38),(.17,b+3.5),(.18,b+3.6),(.06,b+3.7),(.11,b+3.78),(.05,b+3.92),(.001,b+4.0)],12,V)
    for k in range(6):
        a=k*np.pi/3+.26;d=np.array([np.cos(a),np.sin(a)]);J.boule([*(c+d*1.47),b+3.17],.09,D)
    for k in range(4): # quatre cygnes, ailes repliées, bec vers le bassin
        a=k*np.pi/2+.4;d=np.array([np.cos(a),np.sin(a)]);p=np.array([-d[1],d[0]]);P_=lambda r,q,h_:[*(c+d*r+p*q),b+h_]
        J.boule(P_(.92,0,.72),1,V,2,(.34,.34,.26)) if 0 else J.rev(c+d*.94,[(.10,b+.5),(.25,b+.6),(.28,b+.74),(.20,b+.92),(.001,b+.98)],10,V)
        J.tube([P_(1.08,0,.78),P_(1.22,0,.95),P_(1.2,0,1.16),P_(1.08,0,1.3),P_(1.02,0,1.42),P_(1.1,0,1.54),P_(1.24,0,1.52),P_(1.34,0,1.42)],.058,V,7);J.poutre(P_(1.32,0,1.44),P_(1.44,0,1.34),.05,.035,D)
        for g in(-1,1):J.add([P_(1.1,g*.12,.64),P_(.66,g*.42,.7),P_(.56,g*.40,1.12),P_(.98,g*.2,1.0)],[[0,1,2],[0,2,3],[0,2,1],[0,3,2]],V)
        Lk=np.array([P_(1.44+.55*v,0,1.34-1.2*v*v) for v in np.linspace(0,1,7)]);J.tube([list(q) for q in Lk],.012,(.75,.82,.85),4)
    J.pose(s,'mobilier')
def sol(s,h):
    """bandes de pierre posées dans les pavés, fil d'eau de la rue"""
    U=unary_union(BAT);z=lambda p:h(p)+.022;DGR=FIN((.50,.47,.42));L=[[(150.6,-63.5),(171.,-58.4)],[(147.7,-79.5),(176.5,-78.8)],[(144.8,-91.5),(164.6,-91.4)],[(143.6,-101.8),(165.4,-101.6)],[(142.6,-112.3),(166.4,-112.3)],[(141.6,-122.6),(167.6,-122.4)],[(150.8,-45.5),(169.,-44.6)],[(159.6,-122.8),(158.4,-91.5),(161.,-79.),(163.4,-60.5),(165.,-45.)],[(163.6,-92.2),(166.6,-122.6)]]
    g=unary_union([LineString(l).buffer(.19 if i<8 else .3,cap_style=2,join_style=2) for i,l in enumerate(L)]).difference(U.buffer(.15)).difference(Point(FO).buffer(3.6))
    ESP.nappe(s,g,DGR,z,2.,2.,.12)
    for x,y in ARB: # fosses des platanes bordées de pierre
        f=RECT(*[(x+i*1.95,y+j*1.95+i*.12) for i,j in((-1,-1),(1,-1),(1,1),(-1,1))]).difference(U.buffer(.1))
        ESP.nappe(s,f.difference(f.buffer(-.34,join_style=2)),FIN((.56,.53,.47)),lambda p:h(p)+.034,2.,2.,.14);ESP.nappe(s,f.buffer(-.34,join_style=2),FIN((.27,.20,.125)),lambda p:h(p)+.026,2.,2.,.1)
    q=Point(FO).buffer(4.5,quad_segs=24).difference(Point(FO).buffer(4.2,quad_segs=24)).difference(U);ESP.nappe(s,q,DGR,z,2.,2.,.12)
BAT=[]
RECT=lambda *q:P(q)
# nom, contour de terrasse (OpenStreetMap), chaise, table, teintes, parasol
def terrasses(s,INST,h,g):
    from facade3d import pack
    k=lambda *c:pack(np.array(c));AN_=(.20,.21,.22);MI=(.80,.55,.27);TU=(.20,.55,.56);GP=(.52,.53,.54);TA=(.42,.36,.29);BR=(.24,.13,.08);NO=(.07,.07,.075);VP=(.60,.72,.52);EC=(.86,.81,.70);BL=(.92,.92,.90);TP=(.55,.47,.40);RO=(.50,.09,.09);JA=(.86,.62,.16)
    T=[('Ginette',RECT((163.1,-40.7),(163.9,-45.1),(177.7,-42.3),(174.5,-36.4)),'fauteuil',MI,'table_ronde',TU,'parasol_ferme',EC,1.95,.85),
     ('La Princière',RECT((169.8,-31.),(173.4,-35.2),(178.2,-33.6),(174.6,-29.2)),'chaise_tr',AN_,'table_carree',GP,'parasol_ferme',EC,1.9,.9),
     ("L'Agape",RECT((162.5,-25.9),(164.3,-30.3),(169.2,-29),(166.4,-24.4)),'chaise_tr',NO,'table_carree',BL,'parasol_ferme',TP,1.9,.9),
     ('La Fontaine',RECT((157.4,-29.6),(157.1,-36.8),(161.6,-36.5),(162.6,-31.6)),'fauteuil',TA,'table_ronde',GP,'parasol_ferme',EC,2.0,.85),
     ('Les Célestins',RECT((151.6,-17.6),(152.6,-25.6),(156.6,-25.6),(155.4,-17.2)),'chaise_fil',RO,'table_ronde',BL,'parasol_rouge',None,1.8,.9),
     ('Le Pili',RECT((150.9,-9.4),(151.6,-16.2),(154.6,-15.6),(153.6,-9.2)),'chaise_fil',NO,'table_carree',BL,'parasol_ferme',TP,1.8,.85),
     ('Les Bulleuses',RECT((152.7,-32.4),(151.5,-43.),(155.8,-43.),(156.2,-38.2),(156.,-32.6)),'chaise_fil',BR,'table_carree',BR,'parasol_ferme',(.28,.09,.07),1.85,.85),
     ('Savita',RECT((150.3,-46.6),(149.2,-55.),(154.4,-55.6),(155.6,-47.)),'chaise_fil',JA,'table_ronde',NO,'parasol_ferme',EC,1.85,.8),
     ('Le Molière',RECT((147.8,-66.4),(146.9,-73.),(152.,-73.4),(153.,-66.8)),'chaise',None,'table',None,'parasol_ecru',None,1.95,.85),
     ('Petit Grand',RECT((145.9,-79.6),(145.2,-87.4),(150.4,-87.6),(150.8,-80.)),'chaise_fil',NO,'table_carree',GP,'parasol_ferme',(.12,.16,.26),1.85,.85),
     ('Le 17',RECT((151.3,-88.4),(150.1,-96),(156.4,-96.8),(157.5,-88.9)),'chaise_fil',(.45,.10,.12),'table_ronde',BL,'parasol_ferme',(.36,.08,.11),1.85,.8),
     ('Au Chineur',RECT((146.6,-109.6),(146.,-119.4),(157.4,-119.6),(158.,-110.)),'chaise_fil',VP,'table_carree',VP,'parasol_ferme',(.72,.66,.62),1.95,.8)]
    ev=[Point(FO).buffer(3.9)]+[Point(q).buffer(.95) for q in((167.5,-28.5),(158.5,-39.5),(153.5,-62.5),(152.5,-78.5),(152.5,-94.5),(169.5,-73.5),(165.5,-84.5))];ev=unary_union(ev+BAT);po=lambda t,x,y,a,c=None,e=1.:INST.setdefault(t,[]).append((x,y,h((x,y)),a,e,e,e,16777215. if c is None else k(*c),1));n=[0,0];pz=lambda t,x,y,z,a,e=1.:INST.setdefault(t,[]).append((x,y,z,a,e,e,e,16777215.,1))
    for nom,p,ch,cc,ta,ct,pa,cp,pas,rem in T:
        c=np.array(p.minimum_rotated_rectangle.exterior.coords);e=c[1]-c[0];e2=c[2]-c[1];u=e/np.hypot(*e) if np.hypot(*e)>np.hypot(*e2) else e2/np.hypot(*e2);v=np.array([-u[1],u[0]]);o=np.array(p.centroid.coords[0]);Q=p.buffer(-.3).difference(ev.buffer(.4));ij=0
        for i in range(-9,10):
            for j in range(-9,10):
                q=o+u*(i+.5*0)*pas+v*(j+.5)*pas*.98
                if not Q.contains(Point(q)) or g.random()>rem:continue
                a=np.arctan2(u[1],u[0])+g.normal(0,.10);po(ta,*q,a,ct);n[0]+=1;ij+=1;zt=h(q)+(.733 if ta=='table' else .752);r_=g.random();r_<.62 and pz('couvert',*q,zt,g.uniform(0,6.2));g.random()<.6 and pz('photophore',*(q+g.uniform(-.05,.05,2)+np.array([.02,.0])),zt,0.)
                for b in((0,np.pi) if g.random()<.6 or pas<1.84 else (0,np.pi/2,np.pi,-np.pi/2)):
                    r=.60 if ta!='table' else .68;b+=a+g.normal(0,.12);w=q+np.array([np.cos(b),np.sin(b)])*(r+g.uniform(0,.12));po('chaise' if ch=='chaise' else 'fauteuil' if ch in('fauteuil','chaise_tr') else ch,*w,b,cc);n[1]+=1
                if ij%4==2 and pa:
                    w=q+(u+v)*pas*.5
                    if Q.buffer(.4).contains(Point(w)):po(pa,*w,g.uniform(0,3),cp,1. if pa=='parasol_ferme' else 1.15)
        B=np.array(p.exterior.coords);w=B[0]*.86+B[2]*.14+(B[1]-B[0])*.12;g.random()<.8 and not ev.contains(Point(w)) and po('ardoise',*w,g.uniform(0,6.2))
        for i in(0,2):
            a,b=B[i],B[(i+1)%len(B)]
            for f in(.12,.88) if np.hypot(*(b-a))>4 else (.5,):
                w=a+(b-a)*f
                if not ev.buffer(.4).contains(Point(w)):d_=(b-a)/np.hypot(*(b-a));po('bac_plantes',*w,np.arctan2(*(b-a)[::-1]),(.33,.36,.40) if g.random()<.7 else (.40,.36,.32));VG.feuilles((*w,h(w)+.82),tuple(d_),.54,.22,.27,210,.155,(1.25,1.3,.85) if g.random()<.6 else (.95,1.15,1.25))
    for x,y,a in((156.8,-27.6,.4),(170.6,-46.,2.4),(156.6,-58.4,.3),(155.6,-84.6,.2),(163.2,-99.6,3.0),(147.4,-104.6,.1),(158.6,-14.8,.3)):po('mat_place',x,y,a)
    guirlandes(s,pz,h)
    for x,y in((156.4,-61.),(163.6,-96.9),(170.,-58.6),(157.,-9.)):po('corbeille_fer',x,y,0)
    print('terrasses des Corps-Saints : %d tables, %d sièges'%tuple(n))
ARB=[(153.5,-62.5),(152.5,-78.5),(152.5,-94.5),(169.5,-73.5),(165.5,-84.5)]
def guirlandes(s,pz,h):
    """fils d'ampoules au-dessus des terrasses, d'un tronc ou d'un mât à l'autre (disposition interprétée)"""
    J=VG.Lot();L=[((158.5,-39.5),(156.8,-27.6)),((156.8,-27.6),(167.5,-28.5)),((158.5,-39.5),(170.6,-46.)),((167.5,-28.5),(176.4,-31.)),((153.5,-62.5),(155.6,-84.6)),((155.6,-84.6),(152.5,-94.5)),((152.5,-78.5),(153.5,-62.5)),((147.4,-104.6),(157.,-107.))];m=0
    for a,b in L:
        a,b=np.array(a),np.array(b);D=np.hypot(*(b-a));n=int(D/.62);t=np.linspace(0,1,n+1);za,zb=h(a)+4.7,h(b)+4.7;q=np.c_[a+(b-a)*t[:,None],za+(zb-za)*t-4*(.035*D+.12)*t*(1-t)];J.tube([list(v) for v in q[::2]]+([list(q[-1])] if n%2 else []),.007,(.015,.015,.016),4)
        for v in q[1:-1]:pz('ampoule',v[0],v[1],v[2]-.05,0.,.85);m+=1
    J.pose(s,'mobilier');print('guirlandes :',m,'ampoules')
def mats(s,h):
    """deux grands mâts d'éclairage en diapason devant les Célestins"""
    J=VG.Lot();C=(.10,.105,.11)
    for x,y in((157.6,-100.4),(158.6,-107.6)):
        z=h((x,y));c=np.array([x,y]);u=np.array([.12,-.99]);J.rev(c,[(.24,z),(.24,z+.05),(.2,z+.1),(.19,z+7.2)],12,C);t=np.linspace(0,np.pi,11);J.tube([[*(c-u*1.0*np.cos(k)),z+8.2-1.0*np.sin(k)] for k in t],.15,C,8)
        for g in(-1,1):J.tube([[*(c+u*g),z+8.15],[*(c+u*g),z+18.]],.15,C,10)
        for k,q in enumerate((11.4,13.,14.6,16.4)):J.tube([[*(c-u),z+q],[*(c+u),z+q]],.05,C,6);[J.poutre([*(c+u*g*.35),z+q-.05],[*(c+u*g*.35-np.array([.35,0])),z+q-.6],.24,.2,(.03,.03,.03)) for g in((-1,1) if k<3 else ())]
    J.pose(s,'mobilier')
def grilles(s,h):
    J=VG.Lot();N=(.012,.012,.013);a,b=np.array([148.2,-126.1]),np.array([118.9,-124.7]);n=7
    for i in range(n):q,r=a+(b-a)*i/n,a+(b-a)*(i+1)/n;muret(s,q,r,.42,min(h(q),h(r))-.6,(h(q)+.7,h(r)+.7),PIEG,.05,.15);grille(J,q,r,(h(q)+.7,h(r)+.7),1.6,.145,N,.026,4.2)
    J.pose(s,'mobilier')
def beds():return [('cygnes',Point(FO).buffer(3.4)),('m1',Point(157.6,-100.4).buffer(.3)),('m2',Point(158.6,-107.6).buffer(.3)),('gr',LineString([(148.2,-126.1),(118.9,-124.7)]).buffer(.25)),('mp',Point(166.3-.6,-113.7).buffer(1.6))]
AIRE=P([(149.5,-5.),(158.,-4.),(166.,-14.),(178.,-33.),(183.5,-41.),(178.5,-46.),(171.,-52.),(176.,-80.),(180.,-91.),(165.,-92.),(168.8,-124.),(148.,-126.),(141.,-124.),(142.,-108.),(144.,-90.),(147.,-66.),(151.5,-40.)])
def place(s,vis,GT,B,INST):
    n0=sum(s.ntri().values());S=ESP.S0;h=lambda p:float(S.lu(S.Z,np.atleast_2d(np.asarray(p,float)))[0]);hv=lambda p:S.lu(S.Z,np.atleast_2d(np.asarray(p,float))[:,:2]);g=np.random.default_rng(17);BAT[:]=[b['P'].buffer(0) for b in B if b['P'].distance(AIRE)<3];s.clair=True
    eglise(s,GT);s.teinte=None;s.clair=False;s_=s.clair;s.clair=True;fontaine(s,h);s.clair=False;s.teinte=None;sol(s,hv);mats(s,h);grilles(s,h)
    m=0 # mobilier supposé, remplacé par les terrasses relevées
    for t in('table','chaise','parasol_ecru','parasol_vert','parasol_rouge','jardiniere','conteneur','banc'):
        if t in INST:k=[q for q in INST[t] if not AIRE.contains(Point(q[0],q[1]))];m+=len(INST[t])-len(k);INST[t]=k
    terrasses(s,INST,h,g);x,y=171.6,-56.2;z=h((x,y));J=VG.Lot();J.rev((x,y),[(.12,z),(.1,z+.8)],6,(.12,.09,.06));J.rev((x,y),[(.3,z+.6),(.55,z+1.6),(.6,z+4.),(.36,z+7.),(.001,z+8.6)],8,(.02,.045,.018));J.pose(s,'mobilier');[VG.feuilles((x,y,z+1.6+1.2*i),(1,0),.62-.07*max(0,i-2),.62-.07*max(0,i-2),.8,130,.2,(.5,.68,.6)) for i in range(6)] # cyprès
    print('place des Corps-Saints :',sum(s.ntri().values())-n0,'triangles ; mobilier retiré',m)
def signes(SIG,W,B):
    """enseignes : retire celles des façades redessinées, ajoute les cafés absents faute de mur attribué"""
    U=unary_union([B[i]['P'].buffer(1.3) for i in(942,851,343,1411,863,411,1028,956)]);k=[q for q in SIG if q['g']=='plaque' or not U.contains(Point(q['p'][:2]))];nb=len(SIG)-len(k)
    for nom,genre,x,y,col in(('Au Chineur','restaurant',141.,-113.6,(.18,.26,.20)),('Le 17 Place aux Vins','bar',143.9,-91.2,(.30,.05,.08)),('Le St Pierre','pub',164.,-7.2,(.09,.14,.12))):
        if any(nom.lower()==q['nom'].lower() for q in k):continue
        L=[]
        for w in W:
            if w['b'] in(863,410) or not w['vis'] or w['L']<3.6:continue
            u=(w['c']-w['a'])/w['L'];s_=(np.array([x,y])-w['a'])@u;d=abs((np.array([x,y])-w['a'])@w['N'])
            if -1<s_<w['L']+1:L.append((d,s_,id(w),w,u))
        if not L:continue
        d,s_,_,w,u=min(L)
        if d>2.5:continue
        l=min(4.6,w['L']-.5);p=w['a']+u*np.clip(s_,l/2+.2,w['L']-l/2-.2)+w['N']*.06;q=dict(k[0]);q.update(nom=nom,g=genre,p=[float(p[0]),float(p[1]),float(w['z0']+3.05)],an=float(np.arctan2(w['N'][1],w['N'][0])),l=float(l),h=.55,col=list(col),fond=1,vu=1);k.append(q);print('enseigne ajoutée',nom,w['b'],round(d,2),np.round(p,1),round(l,1))
    print('enseignes : retirées',nb,'total',len(k));SIG[:]=k
def toiture(RO,TP):
    """Célestins : le bas-côté sud, lu trop haut, revient à la hauteur du LiDAR (34 m) sous le mur de la nef"""
    V,F,Pf=RO[863];V=np.asarray(V,float).copy();k=V[:,2]>40.2;V[k,2]=34.;RO[863]=(V,F,[(t,np.where(np.asarray(z)>40.2,34.,z)) for t,z in Pf]);m=[]
    for a,b,z0,z1,e in TP[863]['mur']:
        if np.mean(z1)>40.2:z0,z1=np.full(2,34.),np.asarray(z0,float)
        m.append((a,b,z0,z1,e))
    TP[863]['mur']=m
