"""Square Agricol Perdiguier : allées de gravier, jardin en contrebas à l'emplacement du cloître, pelouse, monuments, bancs, kiosque et clôtures.
Positions : OpenStreetMap et LiDAR HD ; formes : photos Panoramax. Plantes une à une et statues : volumes simplifiés."""
from zones import *
from ordre import Fac,arc,toit
SUD=[(3.9,-47.8),(54.2,-51.8),(55.5,-52.)];OUE=[(5.8,-6.2),(4.7,-28.4),(4.4,-30.7),(3.9,-47.8)];NOR=[(40.8,25.2),(64.1,23.5),(78.4,24.8),(92.7,26.5)]
PAR=P([(6.,-1.),(5.9,-6.2),(4.85,-28.4),(4.55,-30.7),(4.05,-47.6),(54.2,-51.6),(56.,-51.6),(56.6,-48.2),(61.4,-48.8),(62.,-46.2),(72.6,-44.),(72.8,-47.3),(76.2,-48.4),(76.5,-57.6),(81.8,-58.2),(84.6,-53.8),(86.,-52.2),(86.9,-44.8),(94.6,-45.8),(95.4,-39.),(96.,-36.3),(92.2,-34.1),(90.9,-23.2),(92.3,-19.7),(93.4,-9.2),(92.6,9.6),(92.5,26.3),(78.4,24.6),(64.1,23.3),(41.,25.),(39.,24.),(37.5,19.),(21.,6.),(15.,6.5)])
CRX=P([(11.4,-6.7),(17.,-6.7),(17.,5.7),(21.5,5.6),(24.5,3.7),(50.1,1.9),(50.1,-6.4),(42.6,-8.4),(32.2,-8.4),(32.2,-24.8),(20.4,-24.8),(20.4,-23.1),(11.4,-23.1)]);ZC=18.22
EO=P([(7.4,-6.7),(17.,-6.7),(17.,-4.4),(7.4,-4.4)]) # escalier ouest
TE=P([(4.3,-26.6),(10.6,-27.2),(10.6,-31.6),(8.7,-36.4),(4.,-37.8)]) # terrasse d'entrée, quatre marches
LAWN=P([(32.9,-9.1),(42.3,-9.1),(49.8,-7.2),(49.6,-12.5),(47.6,-17.6),(33.2,-20.)])
HB=[P([(5.,-41.9),(9.6,-41.9),(9.6,-47.),(5.,-46.8)]),P([(12.8,-41.2),(27.,-42.),(27.4,-45.),(12.6,-44.)]),P([(29.5,-40.8),(29.6,-39.4),(33.7,-39.6),(33.5,-41.2)]),P([(35.7,-39.8),(39.6,-40.3),(39.4,-41.9),(35.5,-41.3)]),P([(12.,-47.2),(28.2,-48.4),(28.2,-49.2),(11.9,-48.)]),P([(33.,-48.8),(53.4,-50.4),(53.4,-51.2),(33.,-49.6)]),P([(43.,-43.),(53.,-42.6),(53.4,-46.),(43.,-46.2)]),
    P([(56.8,-36.),(63.,-33.5),(63.4,-29.),(56.6,-29.5)]),P([(76.8,-31.),(84.,-29.),(86.,-24.),(78.,-23.4)]),P([(45.,16.),(56.,15.4),(63.,16.6),(63.2,22.4),(42.,24.)]),P([(70.,13.5),(76.4,13.2),(76.6,20.8),(70.,21.)]),P([(80.4,-6.),(84.,-7.),(91.6,-8.4),(91.6,20.5),(84.2,21.),(80.6,6.)]),P([(51.4,-3.6),(57.,-4.2),(60.2,-1.4),(57.5,.4),(51.4,.9)]),P([(62.4,4.2),(66.6,2.6),(67.2,11.8),(62.9,11.)])]
IDS={812};K_=None
def prepare(bat):
    global K_;K_=Zone(PAR,bat,[(CRX,ZC),(EO,ZC)],2.4);return K_
def beds():return [('sq%d'%i,g) for i,g in enumerate(HB)]+[('bassin1',P([(23.3,-9.5),(22.9,-14.5),(27.8,-14.8),(28.2,-9.8)])),('bassin2',P([(16.1,-15.6),(15.8,-20.6),(20.7,-20.9),(21.,-15.9)])),('car1',P([(16.4,-14.),(21.,-14.3),(21.4,-9.4),(16.7,-9.1)])),('car2',P([(22.6,-20.9),(27.3,-21.2),(27.6,-16.5),(22.9,-16.1)])),('sofa',box(46.4,-11.8,49.6,-8.2)),('kiosque',P([(74.7,-18.0),(74.9,-24.8),(72.7,-28.1),(73.5,-31.3),(70.3,-31.9),(68.3,-30.1),(65.4,-23.6),(65.7,-17.3)]))]+[('mg%d'%i,Point(c).buffer(1.)) for i,c in enumerate(((55.8,-39.2),(30.4,-47.2),(10.2,-27.8),(66.2,7.2),(75.3,-33.9),(87.3,-23.7),(89.,-10.4),(41.3,-13.5)))]
def clotures():return [LineString(SUD),LineString(OUE[:2]+[(4.6,-29.)]),LineString([(4.35,-32.4),(3.9,-47.8)]),LineString(NOR[:2]+[(76.4,24.6)]),LineString([(80.4,25.),(92.7,26.5)])]
def arbres(A):
    """contreforts pris pour des arbres par le relevé ; sujets manquants du cloître"""
    faux=[(58.5,.5),(24.5,2.5),(62.5,4.5),(45.5,18.5),(30.5,-2.5)];k=np.array([min(np.hypot(a[0]-x,a[1]-y) for x,y in faux)>.8 for a in A]);return A[k]
def marches(s,X,n,g,z0,z1,sens,col=DAP):
    """emmarchement droit : X=(x0,x1,y0,y1), sens = direction de la descente ; une boîte par marche"""
    x0,x1,y0,y1=X;h=(z1-z0)/n
    for k in range(n):
        z=z1-h*(k+1)
        if sens=='+x':bloc(s,((x0+k*g+x1)/2,(y0+y1)/2),(1,0),(x1-x0-k*g)/2,(y1-y0)/2,z0-.4,z+h*.0+h*0.999 if 0 else z,col) if z>z0+.01 else None
        else:bloc(s,((x0+x1)/2,(y0+y1-k*g+0.)/2+k*g*0),(1,0),(x1-x0)/2,(y1-y0-k*g)/2,z0-.4,z,col) if z>z0+.01 else None
def place(s,vis,GT,INST):
    Z=K_;degage(s,Z);p=Pose(s,Z);J=VG.Lot();g=np.random.default_rng(28);zt=lambda x,y,dz=.02:Z.un(x,y,dz)
    # ---- jardin en contrebas : bassins, carrés plantés, dallage clair
    BA=[P([(23.6,-9.8),(23.2,-14.2),(27.5,-14.5),(27.9,-10.1)]),P([(16.4,-15.9),(16.1,-20.3),(20.4,-20.6),(20.7,-16.2)])];CA=[P([(16.7,-9.1),(16.4,-14.),(21.,-14.3),(21.4,-9.4)]),P([(22.9,-16.1),(22.6,-20.9),(27.3,-21.2),(27.6,-16.5)])]
    for b in BA:
        p(b.buffer(-.3),FIN((.10,.12,.11)),z=ZC-.42,jupe=0);p(b.difference(b.buffer(-.3)),PIER,z=ZC+.16,jupe=.7);R=np.array(b.buffer(-.29).exterior.coords)[:-1];prisme(s,'bassin',R,ZC-.3,ZC+.03)
    for c in CA:p(c.difference(c.buffer(-.22)),PIER,z=ZC+.12);p(c,TER,z=ZC+.08,jupe=0);massif(s,J,c.buffer(-.5),1.05,g,ZC+.05,('romarin','lavande','rose','gramin','buis'))
    al=unary_union([LineString(l).buffer(.95,cap_style=2,join_style=2) for l in([(13.2,-6.),(12.6,-14.3),(12.1,-22.8)],[(12.,-22.3),(21.2,-23.),(31.,-23.4)],[(31.4,-24.),(31.,-15.5),(31.3,-6.)],[(12.5,-7.2),(22.6,-7.2),(32.1,-7.2)],[(22.4,-7.),(21.9,-15.),(21.4,-23.)],[(12.6,-15.),(21.9,-15.2),(31.1,-15.6)])]).intersection(CRX);dal=P([(11.4,-5.),(11.4,-23.1),(20.4,-23.1),(20.4,-24.8),(32.2,-24.8),(32.2,-6.),(11.4,-6.)]).intersection(CRX);p(al,DLB,z=ZC+.015,jupe=.1)
    hb=box(24.,-5.6,50.,3.7).intersection(CRX);p(hb,GAZ,z=ZC+.03,jupe=.1);p(dal,GRV,z=ZC,jupe=.1);p(CRX,GRV,z=ZC,jupe=.1)
    massif(s,J,P([(25.,-3.6),(49.,-3.9),(49.,-5.3),(25.,-5.2)]),1.7,g,ZC+.05,('laurier','romarin','rose'));massif(s,J,P([(42.5,-6.),(49.5,-5.6),(49.6,-1.5),(43,-1.4)]),1.25,g,ZC+.05,('laurier','buis'))
    n=10;zh=zt(7.,-5.55);h=(zh-ZC)/n;gi=(11.7-7.5)/(n-1) # escalier ouest, vers le bas en allant à l'est
    for k in range(n-1):bloc(s,((7.4+7.5+gi*(k+1))/2,-5.55),(1,0),(7.5+gi*(k+1)-7.4)/2,1.12,ZC-.3,zh-h*(k+1),DAP)
    p(box(11.4,-6.7,17,-4.4).intersection(EO),GRV,z=ZC,jupe=0);p.retire(EO)
    ns=6;zs=zt(21.1,-27.4);hs=(zs-ZC)/ns
    for k in range(ns-1):bloc(s,(21.1,(-26.9-24.85+.0-.4*(ns-1-k-1))/2-.0),(1,0),1.5,abs((-26.9+24.85+.4*(ns-1-k-1)))/2,ZC-.3,zs-hs*(ns-1-k) if 0 else ZC+hs*(k+1),DAP)
    p.retire(box(19.6,-26.9,22.6,-24.8))
    # murs de soutènement et banquettes
    def mur_(a,b,h=.42,l=.42):muret(s,a,b,l,ZC-.4,(max(zt(*(np.array(a)*.98+np.array(b)*.02)),ZC+.25)+h,max(zt(*(np.array(b)*.98+np.array(a)*.02)),ZC+.25)+h),PIER)
    X=[(32.4,-24.9),(32.4,-8.2)];mur_(*X);mur_((32.6,-8.2),(42.6,-8.2));mur_((42.6,-8.2),(50.1,-6.2));mur_((22.8,-25.),(32.6,-25.));mur_((20.2,-23.2),(20.2,-25.));mur_((11.2,-23.3),(20.4,-23.3));mur_((11.2,-23.4),(11.2,-6.8));mur_((7.4,-6.85),(11.3,-6.85),.35);mur_((7.4,-4.25),(16.9,-4.25),.35);mur_((16.9,-4.3),(16.9,-1.),.35);mur_((19.4,-25.),(19.4,-27.),.2);mur_((22.8,-25.),(22.8,-27.),.2)
    for a,b in(((31.5,-8.6),(31.4,-10.4)),((31.4,-11.5),(31.3,-13.5)),((31.2,-14.7),(31.1,-16.5)),((31.,-18.1),(30.9,-20.)),((12.5,-7.),(12.4,-8.8)),((12.4,-9.9),(12.3,-12.)),((12.3,-13.3),(12.2,-15.3)),((12.1,-16.5),(12.,-18.6)),((12.,-19.8),(12.,-21.6))):
        a,b=np.array(a),np.array(b);d=(b-a)/np.hypot(*(b-a));bloc(s,(a+b)/2,d,np.hypot(*(b-a))/2,.24,ZC,ZC+.46,PIER)
    # galerie ruinée : arcs isolés
    s.clair=True;s.teinte=(.80,.72,.57);F=Fac(s,(14.4,-7.4),(14.1,-20.4),ZC);m=5;w=F.L/m;O=[arc(w*(i+.5),w/2-.3,-.05,1.45,.12,12) for i in range(m)];pr=[(0,-.3),(F.L,-.3),(F.L,1.75)]
    for i in range(m-1,-1,-1):pr+=[(w*(i+.5)+(w/2-.06)*np.cos(t),1.72+(1.18-.10*(i%2))*np.sin(t)) for t in np.linspace(.12,np.pi-.12,9)]+([(w*i,1.70)] if i else [])
    pr+=[(0,1.75)];F.perce(O,0,0,ep=.42,dos=True,prof=pr);[F.bx(w*i-.32,w*i+.32,1.3,1.44,.07,-.49) for i in range(m+1)];s.clair=False;s.teinte=None
    # ---- terrasse d'entrée et ses marches
    zT=zt(5.6,-31.)
    for k in(3,2,1):q=TE.buffer(.42*k,join_style=2).intersection(box(4.,-60,40,0));p.r=p.r;ESP.nappe(s,q.intersection(Z.z),DAP,(lambda v:lambda a:np.full(len(a),v))(zT-.135*k),30.,400.,.5)
    ESP.nappe(s,TE.intersection(Z.z),PAVG,lambda a:np.full(len(a),zT),30.,400.,.5);p.retire(TE.buffer(1.26,join_style=2))
    p(P([(4,-1),(7.4,-1),(7.4,-6.7),(11.,-7.),(11.,-9.),(8.4,-9.),(8.4,-26.),(4,-26.)]),PAVG,.02)
    hai=P([(8.6,-9.3),(10.8,-10.),(10.8,-23.),(8.6,-22.6)]);p(hai,TER,.05);massif(s,J,hai.buffer(-.3),.95,g,Z,('laurier','buis','laurier'),1.25)
    # ---- pelouse, massifs, gravier
    p(LAWN,GAZ,.05);b=LAWN.difference(LAWN.buffer(-.01));L=np.array(LAWN.exterior.coords)
    for a,c in zip(L[:-1],L[1:]):muret(s,a,c,.14,zt(*a)-.3,(zt(*a)+.09,zt(*c)+.09),PIEG,0,.05)
    for i,h_ in enumerate(HB):
        h_=h_.intersection(Z.z);r=h_.difference(h_.buffer(-.14));p(r,PIEG,.10);p(h_,TER,.06,jupe=0);massif(s,J,h_.buffer(-.55),1.2 if h_.area<60 else 1.75,g,Z,('laurier','rose','buis','laurier') if i<8 else ('laurier','laurier','buis'),1.1 if i<8 else 1.35)
    p(Z.z,GRV,.0)
    # ---- pots, arbustes
    for x,y in((57.6,-9.8),(60.6,-13.2),(52.4,-11.),(36.2,-24.2),(44.4,-22.4),(24.,-28.2),(33.6,-26.6),(64.2,-3.),(70.4,3.4),(50.6,-17.8),(56.8,-24.),(28.6,-37.),(41.5,-37.6)):pot(J,(x,y),zt(x,y),.5 if (x*3)%2<1 else .42,.8,g,1.05)
    # ---- mobilier : bancs de tôle perforée blanche, corbeilles
    po=lambda t,x,y,a,col=16777215.,e=1.:INST.setdefault(t,[]).append((x,y,zt(x,y),a,e,e,e,col,1))
    BN=[(33.8,-20.7,1.2),(37.3,-19.3+-1.5,1.2),(40.4,-19.6,1.15),(55.2,-21.1,2.6),(48.7,-24.7,-2.),(42.,-28.,1.4),(37.7,-39.4,1.5),(31.1,-38.9,1.5),(27.4,-41.2+.6,1.5),(23.8,-40.7,1.5),(19.5,-40.3,1.5),(14.9,-40.2,1.5),(46.9,-41.6,1.6),(43.,-41.8,1.6),(81.,22.4-1.,-1.6),(73.9,21.9,-1.6),(79.2,12.3,3.1),(68.1,21.8,-1.5),(59.5,14.4,-1.6),(61.6,13.3,-1.2),(76.,-9.6,1.4),(64.,-12.2,2.8)]
    for x,y,a in BN:po('banc_blanc',x,y,a)
    for x,y in((35.6,-21.2),(25.6,-39.9),(45.,-41.2),(59.,-25.4),(9.6,-38.6),(77.,9.),(62.4,-9.4),(30.,-26.2)):po('corbeille_fer',x,y,0.)
    # canapé rouge de la ville
    R=(.52,.012,.020);c=np.array([48.,-10.]);u=np.array([.35,-.94]);u/=np.hypot(*u);v=np.array([-u[1],u[0]]);z=zt(48,-10,.05);Lq=VG.Lot();v=-v if v[0]>0 else v
    Lq.bloc(c,u,1.75,.62,z+.02,z+.52,R);Lq.bloc(c-v*.52,u,1.75,.2,z+.5,z+1.28,R)
    for e in(-1,1):Lq.bloc(c+u*e*1.62,u,.2,.66,z+.02,z+.86,R)
    for e in(-.72,.72):Lq.bloc(c+u*e+v*.12,u,.68,.5,z+.5,z+.64,(.60,.02,.03));Lq.bloc(c+u*e-v*.32,u,.68,.09,z+.66,z+1.2,(.58,.018,.026))
    Lq.pose(s,'mobilier');sg=np.sign(np.cross([*u,0],[*v,0])[2]);GT(s,'#Avignon,',lambda a,b,k:[*(c+v*(.62+k-.10)-u*sg*a*-1-u*sg*.35),z+.27+b] if 0 else [*(c+v*(.60+k)+u*sg*(a+.5)),z+.27+b],.16,(.95,.95,.93));GT(s,"Ville d'exception",lambda a,b,k:[*(c+v*(.60+k)+u*sg*(a-.35)),z+.09+b],.12,(.95,.95,.93))
    # brumisateur bleu
    c=np.array([44.6,-4.4]);z=ZC+.03;BL=(.09,.30,.62);Lq=VG.Lot();Lq.bloc(c,(1,0),1.1,.95,z,z+.22,BL);Lq.bloc(c,(1,0),1.02,.87,z+.2,z+.235,(.20,.27,.17));t=np.linspace(0,2*np.pi,19);Lq.tube([[c[0]+.95*np.cos(k),c[1]+.8*np.sin(k),z+2.15] for k in t],.05,BL,6)
    for k in range(6):a=k*np.pi/3;q=c+[.95*np.cos(a),.8*np.sin(a)];Lq.poutre([*q,z+.2],[*q,z+2.2],.045,.045,(.85,.86,.86))
    for k in range(3):a=k*np.pi/3;Lq.tube([[c[0]+.95*np.cos(a)*np.cos(w),c[1]+.8*np.sin(a)*np.cos(w),z+2.2+.85*np.sin(w)] for w in np.linspace(0,np.pi,11)],.022,(.85,.86,.86),5)
    for e in(-1,1):Lq.bloc(c+[e*1.05,.0],(0,1),.7,.025,z+.35,z+.95,BL)
    # sculpture noire à trois pieds
    c=np.array([41.3,-13.5]);z=zt(*c,.05);N_=(.012,.012,.013)
    for k in range(3):a=.4+k*2.094;Lq.tube([[c[0]+np.cos(a)*r,c[1]+np.sin(a)*r,z+h_] for r,h_ in((1.,0),(.75,.9),(.35,1.7),(.05,2.3),(-.25,2.9))],.09,N_,7)
    # cabine rouge, boîte à livres
    c=np.array([9.4,-40.9]);z=zt(*c);RG=(.42,.012,.012);Lq.bloc(c,(1,0),.45,.45,z,z+.12,(.03,.03,.03));Lq.bloc(c,(1,0),.46,.46,z+2.12,z+2.42,RG);Lq.bloc(c,(1,0),.40,.40,z+2.42,z+2.52,RG)
    for a in(-1,1):
        for b_ in(-1,1):Lq.bloc(c+[a*.41,b_*.41],(1,0),.05,.05,z+.1,z+2.15,RG)
    for d in((1,0),(-1,0),(0,1),(0,-1)):
        d=np.array(d,float);w=np.array([-d[1],d[0]]);Lq.bloc(c+d*.4,w,.38,.02,z+.12,z+.5,RG)
        for h_ in np.linspace(.75,1.9,6):Lq.bloc(c+d*.4,w,.38,.014,z+h_-.012,z+h_+.012,RG)
        for e in(-.2,.2):Lq.bloc(c+d*.4+w*e,w,.012,.014,z+.5,z+2.12,RG)
        s.quad('sombre',[[*(c+d*.385+w*k*.36),z+h_] for k,h_ in((-1,.5),(1,.5),(1,2.1),(-1,2.1))]);GT(s,'LIVRES',lambda a,b,k:[*(c+d*(.47+k)-w*a*-1),z+2.22+b],.09,(.95,.95,.92),)
    Lq.pose(s,'mobilier')
    # ---- monuments
    buste(s,(55.8,-39.2),(-.35,1.),zt(55.8,-39.2),3.0);buste(s,(66.2,7.2),(-1.,-.4),zt(66.2,7.2),2.2);buste(s,(75.3,-33.9),(-.3,1.),zt(75.3,-33.9),1.9);buste(s,(10.2,-27.8),(.95,.3),zT,1.35,(.17,.18,.17),.75) if 0 else buste(s,(12.9,-27.4),(1.,.5),zt(12.9,-27.4),1.35,(.20,.21,.20),.75)
    statue(s,(87.3,-23.7),(-1,.3),zt(87.3,-23.7),1.1,drape=False);statue(s,(89.,-10.4),(-1,-.2),zt(89,-10.4),1.1,drape=False);statue(s,(90.2,-17.5),(-1,0),zt(90.2,-17.5),1.);statue(s,(85.3,-4.3),(-1,-.5),zt(85.3,-4.3),1.1);statue(s,(78.6,-55.4),(0,1),zt(78.6,-55.4),1.1)
    c=np.array([30.4,-47.2]);z=zt(*c);s.clair=True;s.teinte=(1.,.92,.74);A=Fac(s,c+[.58,.16],c+[-.58,.16],z) # khatchkar : stèle à croix fleurie
    boite(s,'pierre',c,(1,0),1.15,.62,z-.2,z+.36,True);boite(s,'pierre',c,(1,0),.55,.16,z+.36,z+2.55,True);boite(s,'pierre',c+[0,.03],(1,0),.60,.21,z+2.55,z+2.9,True);m=A.L/2;t=np.linspace(0,np.pi,13);A.ruban([(m-.4,.6),(m-.4,1.95)]+[(m-.4*np.cos(k),1.95+.4*np.sin(k)) for k in t]+[(m+.4,1.95),(m+.4,.6)],-.01,.035,.07);A.bx(m-.06,m+.06,1.,2.15,.04);A.bx(m-.27,m+.27,1.66,1.78,.04);A.bosse(m,.78,.2,.2,.05)
    for x,z_ in((-.3,1.72),(.3,1.72),(0,2.2),(0,.98)):A.bosse(m+x,z_,.08,.08,.04)
    for k in range(7):A.bosse(m-.42+.14*k,2.68,.055,.08,.05,.05,8)
    s.clair=False;s.teinte=None
    # ---- kiosque-buvette et sa terrasse
    R=np.array([(74.7,-18.),(74.9,-24.8),(72.7,-28.1),(73.3,-31.3),(70.3,-31.9),(68.3,-30.1),(65.4,-23.6),(65.7,-17.3)])[::-1];z=zt(63.5,-20.)
    for i in range(len(R)):
        a,b=R[i],R[(i+1)%len(R)];F=Fac(s,a,b,z);nb=max(1,int(F.L/1.7));F.peint(0,F.L,-.3,.5,.0,-.12,(.62,.60,.54));F.peint(0,F.L,2.75,3.15,.05,-.12,(.10,.16,.13));F.plaque(np.array([[0,.5],[F.L,.5],[F.L,2.8],[0,2.8]]),-.09,'sombre')
        for k in range(nb+1):x=F.L*k/nb;F.peint(max(0,x-.05),min(F.L,x+.05),.4,2.8,.02,-.1,(.10,.16,.13))
    c=R.mean(0);Q=c+(R-c)*1.12;ESP.nappe(s,P(Q),FIN((.20,.23,.23)),lambda q:np.full(len(q),z+3.27),30.,400.,.16)
    for i in range(len(Q)):toit(s,[(*Q[i],z+3.26),(*Q[(i+1)%len(Q)],z+3.26),(*c,z+4.15)]) if 0 else s.add(MA,[[*Q[i],z+3.26],[*Q[(i+1)%len(Q)],z+3.26],[*c,z+4.1]],[[0,1,2]],None,np.repeat([FIN((.20,.23,.23))],3,0))

    n0=0
    for i in range(6):
        for j in range(3):
            x,y=66.9+i*1.95,-12.6-j*1.95-.13*i
            if g.random()<.12:continue
            a=g.uniform(-.2,.2);po('table_carree',x,y,a,ESP_col(.62,.60,.55));n0+=1
            for e in(-1,1):po('chaise_fil',x+e*.62*np.cos(a),y+e*.62*np.sin(a),a+(0 if e>0 else np.pi),ESP_col(.09,.20,.13))
    for x,y in((68.8,-13.6),(72.8,-14.),(76.6,-14.6)):po('parasol_ecru',x,y,.1,16777215.,1.25)
    # ---- clôtures
    G=(.018,.048,.036)
    def cl(L,zb,hm,h,pil=0,sg=1):
        l=np.array(L,float)
        for a,b in zip(l[:-1],l[1:]):
            D=np.hypot(*(b-a));n=max(1,int(D/5.));za=lambda q:float(ESP.S0.lu(ESP.S0.Z,np.atleast_2d(q))[0])
            for i in range(n):
                q,r=a+(b-a)*i/n,a+(b-a)*(i+1)/n;muret(s,q,r,.45,min(za(q),za(r))-.6,(za(q)+hm,za(r)+hm),PIER);grille(J,q,r,(za(q)+hm,za(r)+hm),h,.15,G)
                if pil and i%pil==0:pilier(q,za(q),hm+h)
    def pilier(q,z,h):
        s.clair=True;s.teinte=(.88,.80,.64);b=lambda r,z0,z1:boite(s,'pierre',q,(1,0),r,r,z+z0,z+z1,True);b(.42,-.6,.8);b(.47,.8,.92);b(.33,.92,h-.1);b(.38,h-.1,h+.0);b(.46,h,h+.18);b(.36,h+.18,h+.28);s.clair=False;s.teinte=None
        for d in((1,0),(-1,0),(0,1),(0,-1)):
            for e in(-.18,0,.18):bloc(s,np.array(q)+np.array(d)*.335+np.array([-d[1],d[0]])*e,(-d[1],d[0]),.045,.02,z+1.05,z+h-.25,PIER)
        urne(J,q,z+h+.28,1.25)
    cl([(3.9,-47.8),(12.2,-48.46)],0,.75,1.55);cl([(20.4,-49.1),(54.2,-51.8)],0,.85,1.55,3);pilier(np.array([55.2,-52.]),19.,2.4);pilier(np.array([20.2,-49.1]),19.3,2.4);pilier(np.array([12.3,-48.5]),19.4,2.4)
    # mur sculpté de la rue Agricol-Perdiguier (panneaux, corniche)
    s.clair=True;s.teinte=(.84,.74,.56);W=Fac(s,(12.6,-48.75),(20.,-49.33),19.35);W.perce([],-.8,2.5,ep=.55,dos=True);W.bx(-.1,W.L+.1,-.8,.55,.14,-.69);W.bx(-.1,W.L+.1,.55,.68,.2,-.75);W.corniche(-.1,W.L+.1,2.42,((.12,.12),(.1,.22),(.14,.34)),-.8);W.bx(0,W.L,2.78,3.02,.0,-.5)
    for k in range(3):x=W.L*(k+.5)/3;w=W.L/6-.35;W.ruban([(x-w,1.),(x-w,2.1),(x+w,2.1),(x+w,1.),(x-w,1.)],-.02,.08,.12);[W.bosse(x+e*w*.45,1.55,.32,.28,.12,0.,10) for e in(-1,0,1)]
    for k in range(4):x=W.L*k/3;W.bx(np.clip(x-.2,0,W.L-.4),np.clip(x+.2,.4,W.L),.68,2.42,.12)
    s.clair=False;s.teinte=None;urne(J,(16.3,-48.9+.1),19.35+3.02,1.6)
    cl([OUE[0],OUE[1],(4.6,-29.)],0,.55,1.7);cl([(4.35,-32.4),(3.9,-47.8)],0,.55,1.7);z=zT
    for q in((4.6,-29.),(4.35,-32.4)):pilier(np.array(q),z,2.6)
    vantaux(J,(4.55,-29.5),(4.4,-31.9),z,2.35,G,1.35)
    cl([(40.8,25.2),(64.1,23.5),(76.2,24.6)],0,.8,1.6,0);cl([(80.6,25.05),(92.7,26.5)],0,.8,1.6,0);z=zt(78.4,24.)
    for q in((76.4,24.62),(80.4,25.02)):J.bloc(q,(1,0),.11,.11,z-.2,z+2.9,G);J.rev(np.array(q),[(.16,z+2.9),(.18,z+3.),(.05,z+3.1),(.12,z+3.25),(.001,z+3.45)],8,G)
    vantaux(J,(76.6,24.6),(80.2,25.),z,2.5,G,-1.3)
    J.pose(s,'mobilier');print('square Perdiguier :',{m:sum(len(q[1]) for q in s.m.get(m,[])) for m in(MA,'mobilier')})
from ordre import toit
def ESP_col(r,g,b):
    from facade3d import pack
    return pack(np.array([r,g,b]))
