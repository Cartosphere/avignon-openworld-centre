"""Rue de la Banasterie : chapelle des Pénitents Noirs de la Miséricorde et mur d'enceinte de l'ancienne prison Sainte-Anne.
Cotes et tracé : scan LiDAR de la rue (Cartosphere), au centimètre ; toits : LiDAR HD. Ordonnance et sculptures : vues Panoramax consultées, non reproduites."""
import numpy as np,os,sys
from prim import *
from stpierre import ruban
from horloge import Fa,TX
sys.path.insert(0,'gare/src') if os.path.isdir('gare/src') else sys.path.insert(0,'src')
TX.setdefault('M',[[(0,0),(0,1),(.5,.45),(1,1),(1,0)]]);TX.setdefault('N',[[(0,0),(0,1),(1,0),(1,1)]]);TX.setdefault('S',[[(1,.85),(.7,1),(.3,1),(0,.78),(.2,.55),(.8,.45),(1,.22),(.7,0),(.3,0),(0,.15)]]);TX.setdefault("'",[[(.5,1),(.4,.75)]]);TX.setdefault('^',TX['E']+[[(.2,1.12),(.5,1.32),(.8,1.12)]])
CH=521;G0=19.0;ROUGE=(.60,.25,.22);GRIS=(.40,.41,.41);BOIS=(.52,.55,.55)
MUR=[(207.3,71.2),(245.,62.),(249.8,64.4),(253.2,80.),(256.6,93.6),(258.5,102.),(260.,111.),(262.5,126.4)];NORD=[(269.1,168.1),(270.8,180.),(273.3,196.),(275.5,208.5)]
FA=((262.3,126.45),(271.9,124.45))
def poly():return [(263.35,126.2),(271.6,124.6),(275.,147.5),(276.1,167.6),(269.1,168.1)]
# ---------- sculpture de la gloire
def ange(B,x,y,m=1,e=1.):
    """ange assis sur la nuée, tourné vers le centre, une aile levée, draperie sur les cuisses"""
    with B.pose(np.diag([m,1.,1.]),(x,y,.10),e):
        B.ell((0,.02,.07),(.125,.17,.11),.05).ell((.02,-.13,.09),(.135,.12,.12),.05).ell((.02,.12,.08),(.13,.075,.09),.04).tube([(.03,.16,.09),(.05,.22,.10)],[.045,.042],.02);B.ell((.065,.275,.115),(.078,.090,.082),.02).ell((.045,.32,.095),(.088,.075,.082),.015).ell((.135,.262,.135),(.018,.016,.018),.012)
        for k in range(10):a=k*.63;B.ell((.045+.078*np.cos(a),.325+.050*np.sin(a),.10+.04*np.sin(a*2)),.030,.008)
        B.tube([(.10,.13,.13),(.21,.03,.19),(.33,-.05,.19)],[.055,.046,.034],.02);B.tube([(-.09,.12,.11),(.06,-.03,.21),(.27,-.08,.22)],[.055,.046,.032],.02)
        B.tube([(.05,-.16,.15),(.21,-.17,.22),(.20,-.40,.17)],[.088,.076,.050],.02);B.tube([(-.05,-.17,.14),(.07,-.22,.23),(.02,-.46,.17)],[.088,.076,.050],.02);B.tube([(.20,-.40,.17),(.27,-.47,.19)],[.044,.026],.015).tube([(.02,-.46,.17),(.09,-.53,.19)],[.044,.026],.015)
        for k in range(8):a=1.75+k*.17;l=.50-.034*k;B.tube([(-.08,.10,.02),(-.08+l*.55*np.cos(a),.10+l*.62*np.sin(a),.03),(-.08+l*np.cos(a+.2),.08+l*np.sin(a+.2)*.92,.0)],[.036,.044,.016],.008)
        for k in range(5):q=k*.045;B.tube([(-.17,-.05-q,.11),(.00,-.13-q,.20+q*.2),(.16,-.12-q*1.2,.235),(.23,-.19-q,.20)],[.022,.030,.028,.016],.012)
def tete_ailee(B,x,y,e=1.,inc=0.):
    from sculpte import rot
    with B.pose(rot(az=inc),(x,y,.07),e):
        B.ell((0,0,.06),(.082,.095,.085),.02).ell((0,.045,.045),(.092,.075,.08),.015).ell((.030,-.022,.125),.026,.02).ell((-.030,-.022,.125),.026,.02).ell((0,-.012,.146),(.013,.018,.014),.012)
        for k in range(8):a=.2+k*.39;B.ell((.082*np.cos(a),.045+.066*np.sin(a),.085),.027,.012)
        for m in(-1,1):
            for k in range(5):a=.42-k*.24;l=.245-.022*k;B.tube([(m*.06,-.05,.02),(m*(.06+l*.6*np.cos(a)),-.05+l*.62*np.sin(a),.03),(m*(.06+l*np.cos(a-.2)),-.05+l*np.sin(a-.2),.012)],[.026,.032,.012],.010)
def gloire():
    """panneau central de l'étage : deux anges assis tiennent le plat où repose la tête de saint Jean-Baptiste, chérubins, nuées et faisceaux de rayons ; 2,95 x 5,3 m"""
    from sculpte import Bloc
    B=Bloc((-1.55,-3.2,-.07),(1.55,2.72,.64),.0145);r=np.random.default_rng(4);cx,cy=.02,.05
    B.boite((0,-.24,-.05),(1.475,2.92,.05),.004,.002)
    n=150;am=r.uniform(.45,1.,n);gr=np.repeat(r.uniform(.62,1.,n//5),5);lo=np.clip(gr*r.uniform(.84,1.08,n),.5,1.05);v=r.uniform(.45,.80,n) # baguettes groupées par cinq, bouts coupés droit
    def rayons(P):
        x,y=P[...,0]-cx,P[...,1]-cy;d=np.hypot(x,y)+1e-6;t=(np.arctan2(x,-y)/(2*np.pi)+.5)*n;k=np.clip(t.astype(int),0,n-1);q=np.abs(t-k-.5)*2;w=np.clip((v[k]+.25-q)/.25,0,1);f=np.where(y<.3,2.95,2.1)*lo[k];return -(.030+.045*am[k])*w*np.clip((f-d)/.02,0,1)*np.clip((d-.42)/.25,0,1)*(P[...,2]>-.04)
    B.gonfle(rayons,(-1.47,-3.1,-.05),(1.47,2.6,.3))
    def nuee(x,y,l,h,k,z=.045):
        for i in range(k):
            a=r.uniform(0,2*np.pi);q=np.sqrt(r.random());u,w=x+l*q*np.cos(a),y+h*q*np.sin(a);s=r.uniform(.055,.105);B.ell((np.clip(u,-1.40,1.40),w,z+.07*(1-q)+.02*r.random()),(s*1.45,s*.85,s*.70),.006)
    for x,y,l,h,k in((-1.22,1.05,.20,.95,60),(1.24,1.05,.20,.95,60),(-.75,1.95,.55,.24,38),(.78,1.95,.55,.24,38),(.02,2.12,.55,.22,30),(-.98,-.46,.42,.28,46),(-.62,-.92,.40,.24,38),(1.05,-.62,.34,.28,38),(.12,-1.38,.55,.34,60),(.30,-1.80,.26,.18,18),(.66,-1.08,.36,.22,30),(0,.42,.62,.34,40)):nuee(x,y,l,h,k)
    for x,y,e,i in((-.72,1.46,1.25,.2),(.10,1.80,1.4,0.),(1.02,1.40,1.25,-.2),(-1.06,-.30,1.25,.35),(.68,-.92,1.25,-.25),(.06,-1.28,1.4,0.)):tete_ailee(B,x,y,e,i)
    ange(B,-.62,.40,1,1.5);ange(B,.66,.40,-1,1.5)
    B.ell((.02,.20,.27),(.42,.060,.15),.02).ell((.02,.25,.30),(.35,.05,.13),.01,None,-1)
    for k in range(9): # linge plissé sous le plat
        x=-.34+k*.09;q=1-abs(x-.02)/.42;B.tube([(x,.19,.33),(x*.9,.02-.10*q,.30),(x*.72,-.06-.26*q,.20)],[.036,.040,.018],.018)
    B.ell((.02,.33,.31),(.095,.115,.095),.015).ell((.02,.27,.375),(.055,.075,.05),.02).ell((-.02,.375,.30),(.115,.09,.085),.012).ell((.02,.325,.405),(.017,.028,.018),.012)
    for k in range(7):a=-.75+k*.25;B.tube([(.02,.41,.30),(.02+.15*np.sin(a*1.7),.32,.32),(.02+.18*np.sin(a*1.5),.21,.33)],[.03,.030,.012],.010)
    return B.maille(42000,.55)
def ecusson():
    from sculpte import Bloc
    B=Bloc((-.62,-.40,-.05),(.62,.50,.24),.012);B.ell((0,.02,.03),(.17,.24,.09),.01).ell((0,.02,.10),(.11,.17,.05),.004,None,-1).ell((0,.02,.05),(.10,.15,.06),.006)
    for m in(-1,1):
        t=np.linspace(0,4.4,13);B.tube([(m*(.22+.12*np.cos(a)*(1-a/6)),.18+.12*np.sin(a)*(1-a/6),.05) for a in t],.030,.01);B.tube([(m*(.24+.15*np.cos(a+3)*(1-a/6)),-.14+.12*np.sin(a+3)*(1-a/6),.05) for a in t],.028,.01)
        for k in range(6):a=-.5+k*.32;B.tube([(m*.24,.02,.03),(m*(.24+.17*np.cos(a)),.02+.17*np.sin(a),.05),(m*(.24+.30*np.cos(a)),.02+.27*np.sin(a),.03)],[.03,.035,.010],.01)
    tete=[(.0,.30),(.07,.33),(-.07,.33),(.13,.29),(-.13,.29)]
    for x,y in tete:B.ell((x,y,.05),(.05,.075,.045),.012)
    return B.maille(5000,.6)
def cherubin():
    """tête ailée et chutes de fruits au-dessus des fenêtres hautes"""
    from sculpte import Bloc
    B=Bloc((-.72,-.42,-.05),(.72,.24,.26),.012);tete_ailee(B,0,.02,1.05)
    for m in(-1,1):
        for k in range(12):t=k/11;x=.16+.46*t;y=-.02-.30*t**1.7;B.ell((m*x,y,.045),(.040,.034,.040)*np.array(1.15-.35*t),.012)
    return B.maille(4200,.6)
def coquille():
    from sculpte import Bloc
    B=Bloc((-.34,-.22,-.05),(.34,.26,.18),.011)
    for k in range(9):a=.1+k*.367;B.tube([(0,-.08,.03),(.13*np.cos(a),-.08+.13*np.sin(a),.07),(.21*np.cos(a),-.08+.24*np.sin(a),.05)],[.018,.028,.020],.008)
    for m in(-1,1):B.tube([(m*(.20+.07*np.cos(a)*(1-a/6)),-.08+.07*np.sin(a)*(1-a/6),.045) for a in np.linspace(0,4.4,10)],.020,.008)
    return B.maille(1800,.5)
def sculpt(nom):
    p=f'sculpt/ban_{nom}.npz';p=p if os.path.isdir('sculpt') else 'data/'+p[7:]
    if not os.path.exists(p):v,f,n,a=dict(gloire=gloire,ecusson=ecusson,cherubin=cherubin,coquille=coquille)[nom]();np.savez(p,v=v,f=f,a=a)
    q=np.load(p);return q['v'],q['f'],q['a']
def colle(f,nom,s,z,e,k=1.,seuil=-.012):
    v,F,a=sculpt(nom);xy=f.a+f.u*(s+v[:,:1]*k)+f.N*(e+v[:,2:3]*k);P=np.c_[xy,f.g+z+v[:,1]*k];q=P[F];n=np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0])
    if (n[:,:2]@f.N).sum()<0:F=F[:,::-1]
    F=F[(v[F][:,:,2]>seuil).any(1)] # dos ouvert : il touche le mur
    c=np.clip(.42+.60*a,0,1)[:,None];f.S.add('taille',P,F,np.tile([.115,.118],(len(P),1)),np.array([[1.,.90,.735]])*c*[1,.985,.955])
def contour(f,g,e0,e1,m='taille',C=None):
    """plaque découpée : contour (s,z) en saillie de e0 à e1, trous permis"""
    from shapely.geometry import MultiPolygon
    for h in getattr(g,'geoms',[g]):
        if h.is_empty or h.area<1e-4:continue
        h=orient(h);R=[np.array(h.exterior.coords)[:-1]]+[np.array(i.coords)[:-1] for i in h.interiors];V=np.concatenate(R);S=[];o=0;H=[]
        for r in R:S+=[(o+i,o+(i+1)%len(r)) for i in range(len(r))];o+=len(r)
        d=dict(vertices=V,segments=np.array(S))
        if len(R)>1:d['holes']=np.array([np.array(Polygon(r).representative_point().coords[0]) for r in R[1:]])
        t=tr.triangulate(d,'p');v=t['vertices'][:,:2];F=t['triangles'];a=np.cross(v[F[:,1]]-v[F[:,0]],v[F[:,2]]-v[F[:,0]]);F=np.where((a>0)[:,None],F,F[:,::-1]);f.S.tri(m,[f.P(*x,e1) for x in v],F)
        for r in R:
            for i in range(len(r)):j=(i+1)%len(r);f.S.quad(m,[f.P(*r[i],e0),f.P(*r[j],e0),f.P(*r[j],e1),f.P(*r[i],e1)])
def profil(f,s0,s1,pr,m='taille'):
    """moulure filante : pr = [(saillie, z)...] de bas en haut, fermée aux deux bouts"""
    p=np.array(pr,float)
    for a,b in zip(p[:-1],p[1:]):f.S.quad(m,[f.P(s0,a[1],a[0]),f.P(s1,a[1],a[0]),f.P(s1,b[1],b[0]),f.P(s0,b[1],b[0])])
    e=p[:,0].min()-.02;q=np.r_[p,[[e,p[-1,1]]],[[e,p[0,1]]]];t=tr.triangulate(dict(vertices=q,segments=[(i,(i+1)%len(q)) for i in range(len(q))]),'p');F=t['triangles'];v=t['vertices'][:,:2];a=np.cross(v[F[:,1]]-v[F[:,0]],v[F[:,2]]-v[F[:,0]]);F=np.where((a>0)[:,None],F,F[:,::-1])
    f.S.tri(m,[f.P(s0,z,e_) for e_,z in v],F[:,::-1]);f.S.tri(m,[f.P(s1,z,e_) for e_,z in v],F)
def verre(f,g,e):
    V=np.array([f.P(x,z,e) for x,z in g]);f.S.tri('sombre',V,[[0,i,i+1] for i in range(1,len(g)-1)])
def peint(f,s0,s1,z0,z1,e0,e1,col):
    P=np.array([f.P(s,z,e) for e in(e0,e1) for s,z in((s0,z0),(s1,z0),(s1,z1),(s0,z1))])
    for q in((4,5,6,7),(1,0,3,2),(0,4,7,3),(5,1,2,6),(3,7,6,2),(0,1,5,4)):f.peint(P[list(q)],col)
def trait(f,pts,l,e0,e1,col):
    for A,B in zip(pts[:-1],pts[1:]):
        A,B=np.array(A,float),np.array(B,float);d=(B-A)/max(np.hypot(*(B-A)),1e-6);n=np.array([-d[1],d[0]])*l/2;A=A-d*l*.3;B=B+d*l*.3;q=[A-n,B-n,B+n,A+n];f.peint(np.array([f.P(*v,e1) for v in q]),col)
        for i in range(4):j=(i+1)%4;f.peint(np.array([f.P(*q[i],e0),f.P(*q[j],e0),f.P(*q[j],e1),f.P(*q[i],e1)]),col)
def plein_cintre(s,w,zb,zs,n=20):return np.array(arc(s,w,zb,zs,0,n))
def surbaisse(s,w,zb,zs,h,n=9):
    t=np.linspace(1,-1,n);return np.r_[[[s-w,zb],[s+w,zb]],np.c_[s+w*t,zs+h*(1-t*t)]]
def facade(S,vit):
    f=Fa(S,*FA,G0,vit);m=5.24;D0=(2.44,8.16);U=((2.45,.52),(8.12,.52));EB,EH=-.07,-.15
    porte=plein_cintre(m,1.06,.12,3.52);bas=[surbaisse(x,.52,2.12,4.46,.14) for x in D0];hau=[plein_cintre(x,w,7.70,9.80,14) for x,w in U]
    def pan(s0,s1,z0,z1,O,e,ep=.42,prof=None):
        S.clair=True;f.mur(s0,s1,z0,z1,O,e,ep,None,prof);S.clair=False
    S.clair=True;pan(.95,9.5,-.6,5.5,[porte,*bas],EB)
    t=np.linspace(-1,1,17);AR=np.c_[m+2.05*t,11.55+1.12*(1-t*t)**.62] # fronton courbe
    pan(.95,9.5,5.5,11.75,hau,EH,prof=[[.95,5.5],[9.5,5.5],[9.5,11.75],*AR[::-1].tolist(),[.95,11.75]]);S.clair=True
    # soubassement et refends
    from shapely.geometry import box as bx,Polygon as Pg
    from shapely.ops import unary_union
    vide=unary_union([Pg(porte).buffer(.03)]+[Pg(b).buffer(.16) for b in bas]);roue=Pg(plein_cintre(m,1.62,-.1,3.52,24))
    for a,b in((1.62,3.28),(3.72,6.78),(7.22,8.92)):
        for k in range(12):z=.88+k*.345;contour(f,bx(a,z,b,min(z+.312,4.86)).difference(vide.union(roue)),EB-.02,EB+.045)
    for k in range(13): # claveaux de l'arc du portail
        a0,a1=np.pi*k/13+.012,np.pi*(k+1)/13-.012;tt=np.linspace(a0,a1,4);g=np.r_[np.c_[m+1.12*np.cos(tt),3.52+1.12*np.sin(tt)],np.c_[m+1.60*np.cos(tt[::-1]),3.52+1.60*np.sin(tt[::-1])]];contour(f,Pg(g).intersection(bx(3.72,0,6.78,4.95)),EB-.02,EB+.045)
    for k in range(8):
        z=.88+k*.33
        for sg in(-1,1):contour(f,bx(*sorted((m+sg*1.12,m+sg*1.60))[:1],z,sorted((m+sg*1.12,m+sg*1.60))[1],z+.298),EB-.02,EB+.045)
    ruban(S,f.P,[tuple(x) for x in np.r_[[[m-1.09,.12]],plein_cintre(m,1.09,3.52,3.52,24)[::-1],[[m+1.09,.12]]]],EB-.02,EB+.075,.07)
    for a,b in((.95,3.2),(3.76,4.1),(6.4,6.74),(7.28,9.5)):profil(f,a,b,[(.0,-.6),(.0,.66),(.05,.70),(.05,.80),(-.07,.86)])
    for x in D0:
        ruban(S,f.P,[(x-.60,2.12),(x-.60,4.46),*[(x+.6*q,4.46+.17*(1-q*q)) for q in np.linspace(-1,1,9)],(x+.60,4.46),(x+.60,2.12)],EB-.02,EB+.05,.16);profil(f,x-.78,x+.78,[(-.07,1.88),(.02,1.92),(.06,2.02),(.06,2.12),(-.07,2.13)]);colle(f,'coquille',x,4.86,EB+.03,.95)
    colle(f,'ecusson',m,5.02,EB+.02,1.12)
    # ordre du rez-de-chaussée : pilastres d'angle et colonnes engagées
    def chapiteau(s,w,z0,z1,e0,e1):
        h=z1-z0;k=(e1-e0);f.b(s-w*.86,s+w*.86,z0,z1-.09,e0,e1-.03);f.b(s-w*1.0,s+w*1.0,z0-.04,z0,e0,e1+.01);f.b(s-w*1.30,s+w*1.30,z1-.09,z1,e0,e1+.09)
        for r,(zz,q) in enumerate(((.02,1.0),(.17,1.08))):
            n=4 if r==0 else 3
            for i in range(n):x=s+(i-(n-1)/2)*w*1.9/n;ruban(S,f.P,[(x,z0+zz),(x,z0+zz+.15)],e1-.05,e1+.02+.02*r,w*.40);ruban(S,f.P,[(x,z0+zz+.13),(x,z0+zz+.19)],e1,e1+.065+.02*r,w*.34)
        for g in(-1,1):ruban(S,f.P,[(s+g*(w*.98+.055*np.cos(a)),z1-.16+.055*np.sin(a)) for a in np.linspace(0,5.2,9)],e1-.05,e1+.07,.028)
    for x in(1.29,9.19):
        f.b(x-.36,x+.36,-.6,.78,EB,.10);f.b(x-.39,x+.39,.78,.90,EB,.14);f.b(x-.34,x+.34,.90,1.06,EB,.09);f.b(x-.29,x+.29,1.06,4.78,EB,.02);chapiteau(x,.29,4.82,5.30,EB,.03)
    for x in(3.50,7.00):
        f.b(x-.30,x+.30,-.6,.80,EB,.46);f.b(x-.34,x+.34,.80,.92,EB,.50);c=f.q(x,.16);tour(S,'pierre',c,[(.285,G0+.92),(.285,G0+1.0),(.245,G0+1.06),(.262,G0+1.12),(.222,G0+1.18),(.222,G0+2.6),(.196,G0+4.78),(.22,G0+4.80),(.22,G0+4.84)],24)
        for r,(zz,q,h) in enumerate(((.0,.225,.17),(.13,.245,.19))):
            for k in range(8):a=k*np.pi/4+r*np.pi/8;d=np.array([np.cos(a),np.sin(a)]);n=np.array([-d[1],d[0]]);boite(S,'pierre',c+d*q,n,.062,.018,G0+4.84+zz,G0+4.84+zz+h,True);boite(S,'pierre',c+d*(q+.035),n,.050,.026,G0+4.84+zz+h-.05,G0+4.84+zz+h+.01,True)
        tour(S,'pierre',c,[(.195,G0+4.84),(.205,G0+5.15),(.27,G0+5.24)],16);boite(S,'pierre',c,f.u,.30,.30,G0+5.24,G0+5.32,True)
        for a in(-3,-1,1,3):d=(f.u*np.cos(a*np.pi/4)+f.N*np.sin(a*np.pi/4));tour(S,'pierre',c+d*.29,[(.0,G0+5.09),(.05,G0+5.12),(.05,G0+5.2),(.0,G0+5.23)],7)
    # entablement à ressaut central, corniche à modillons
    en=lambda e:[(e,5.32),(e,5.46),(e+.03,5.47),(e+.03,5.62),(e+.07,5.66),(e+.02,5.67),(e+.02,6.06),(e+.08,6.12),(e+.08,6.24),(e+.26,6.27),(e+.32,6.34),(e+.40,6.44),(e+.42,6.50),(EH-.01,6.60)]
    for a,b,e in((.93,3.18,.03),(3.18,7.32,.27),(7.32,9.55,.03)):
        profil(f,a,b,en(e));n=int((b-a)/.155)
        for k in range(n):x=a+(k+.5)*(b-a)/n;f.b(x-.045,x+.045,6.13,6.23,e+.05,e+.17)
    # étage : pilastres plats, appui, archivoltes
    for x,w in((1.33,.20),(3.56,.20),(6.92,.20),(9.18,.20)):f.b(x-w-.05,x+w+.05,6.58,7.30,EH,-.03);f.b(x-w-.03,x+w+.03,7.30,7.42,EH,.02);f.b(x-w,x+w,7.42,11.42,EH,-.06);f.b(x-w-.03,x+w+.03,11.20,11.27,EH,-.02)
    for a,b in((1.58,3.31),(7.17,8.93)):profil(f,a,b,[(EH,7.28),(EH+.07,7.31),(EH+.10,7.40),(EH,7.44)])
    for x,w in U:
        ruban(S,f.P,[tuple(q) for q in np.r_[[[x-w-.07,7.6]],plein_cintre(x,w+.07,9.8,9.8,18)[::-1],[[x+w+.07,7.6]]]],EH-.02,EH+.06,.14);profil(f,x-w-.2,x+w+.2,[(EH,7.55),(EH+.08,7.58),(EH+.11,7.70),(EH,7.71)]);colle(f,'cherubin',x,10.68,EH+.03,1.05)
    b0=-.07+EH
    f.b(m-1.50,m+1.50,6.6,6.72,EH,EH+.06);colle(f,'gloire',m,9.86,EH-.010,1.0,.008) # le fond est le mur lui-même
    # couronnement
    co=lambda e:[(e,11.42),(e+.05,11.45),(e+.05,11.58),(e+.20,11.62),(e+.27,11.74),(e+.33,11.80),(e+.33,11.86),(EH-.3,11.95)]
    for a,b in((.95,3.28),(7.20,9.55)):
        profil(f,a,b,co(-.06));n=int((b-a)/.13)
        for k in range(n):x=a+(k+.5)*(b-a)/n;f.b(x-.038,x+.038,11.48,11.58,-.03,.09)
    for d,l,e in((-.02,.12,.02),(.10,.10,.13),(.20,.11,.24)):ruban(S,f.P,[(m+(2.05+d*.4)*q,11.60+d+1.12*max(0,1-q*q)**.62) for q in np.linspace(-1,1,25)],EH-.3,EH+.12+e,l)
    # pots à feu et croix
    for x,z in((1.30,11.93),(3.50,11.95),(6.98,11.95),(9.20,11.93)):
        c=f.q(x,-.08);f.b(x-.14,x+.14,z,z+.14,-.24,.08);tour(S,'pierre',c,[(.05,G0+z+.14),(.05,G0+z+.22),(.14,G0+z+.36),(.155,G0+z+.48),(.09,G0+z+.56),(.11,G0+z+.60),(.075,G0+z+.72),(.095,G0+z+.80),(.0,G0+z+1.02)],12)
    f.b(m-.16,m+.16,12.84,13.0,-.25,.05);trait(f,[(m,13.0),(m,14.15)],.05,-.12,-.07,(.13,.13,.13));trait(f,[(m-.3,13.78),(m+.3,13.78)],.05,-.12,-.07,(.13,.13,.13))
    # portail : vantaux à panneaux, imposte à médaillon
    S.clair=False;e=EB-.32;g=plein_cintre(m,1.05,.12,3.52,22);f.S.add('enduit' if vit else 'proc0',np.array([f.P(*x,e) for x in g]),np.array([[0,i,i+1] for i in range(1,len(g)-1)]),np.tile([.005,.004],(len(g),1)),np.repeat([ROUGE],len(g),0));R2=tuple(np.array(ROUGE)*1.12);R3=tuple(np.array(ROUGE)*.80)
    peint(f,m-1.05,m+1.05,3.30,3.50,e,e+.10,R2);trait(f,[(m+.36*np.cos(a),4.0+.36*np.sin(a)) for a in np.linspace(0,2*np.pi,25)],.07,e,e+.05,R2);trait(f,[(m+.92*np.cos(a),3.56+.92*np.sin(a)) for a in np.linspace(.03,np.pi-.03,21)],.06,e,e+.04,R2)
    peint(f,m-.03,m+.03,.12,3.30,e,e+.07,R3)
    for sg in(-1,1):
        x0,x1=sorted((m+sg*.13,m+sg*.96));xm=(x0+x1)/2;w=(x1-x0)/2
        for z0,z1,ar in((.22,.98,0),(1.12,2.36,1),(2.52,3.18,0)):
            h=[(x0,z0),(x1,z0),(x1,z1-.16*ar)]+([(xm+w*q,z1-.16+.16*(1-q*q)) for q in np.linspace(1,-1,9)] if ar else [(x1,z1),(x0,z1)])+[(x0,z1-.16*ar),(x0,z0)];trait(f,h,.055,e,e+.045,R2)
        for i in range(4):
            for j in range(3):x=x0+.11+i*(x1-x0-.22)/3;z=.36+j*.24;trait(f,[(x-.07,z),(x,z+.09),(x+.07,z),(x,z-.09),(x-.07,z)],.026,e,e+.03,R2)
        peint(f,m+sg*.10-.02,m+sg*.10+.02,1.62,1.74,e,e+.09,(.55,.44,.22))
    f.b(m-1.2,m+1.2,-.4,.10,EB-.45,.30);f.b(m-1.5,m+1.5,-.5,-.03,EB-.45,.62)
    # vitrages : petits bois à l'étage, grilles au rez-de-chaussée
    for x,b in zip(D0,bas):
        verre(f,b,EB-.36);n=5
        for k in range(n):q=x-.52+1.04*(k+.5)/n;peint(f,q-.014,q+.014,2.12,4.56,EB-.17,EB-.142,(.16,.15,.14))
        for z in np.linspace(2.3,4.3,6):peint(f,x-.52,x+.52,z-.012,z+.012,EB-.175,EB-.147,(.16,.15,.14))
        for q in(-.50,0,.50):peint(f,x+q-.03,x+q+.03,2.12,4.5,EB-.35,EB-.30,BOIS)
        for z in(2.7,3.3,3.9):peint(f,x-.5,x+.5,z-.018,z+.018,EB-.35,EB-.31,BOIS)
    for x,w in U:
        verre(f,plein_cintre(x,w,7.70,9.80,14),EH-.30)
        for q in(-w+.03,0,w-.03):peint(f,x+q-.035,x+q+.035,7.7,9.8,EH-.29,EH-.23,BOIS)
        for q in(-w/2,w/2):peint(f,x+q-.013,x+q+.013,7.7,9.8,EH-.29,EH-.25,BOIS)
        for k in range(8):z=7.73+k*.292;l=.04 if k in(0,7) else .013;peint(f,x-w,x+w,z-l,z+l,EH-.29,EH-.25,BOIS)
        for a in(.63,1.05,1.57,2.09,2.51):trait(f,[(x+.18*np.cos(a),9.8+.18*np.sin(a)),(x+w*np.cos(a),9.8+w*np.sin(a))],.026,EH-.29,EH-.25,BOIS)
        trait(f,[(x+.18*np.cos(a),9.8+.18*np.sin(a)) for a in np.linspace(0,np.pi,9)],.026,EH-.29,EH-.25,BOIS)
    # retour d'angle ouest, entre la façade et le mur de la prison
    S.clair=False;f.b(.05,.98,-.6,7.3,-.6,-.30);return f
def flanc(S,vit):
    P=poly();T=lambda z:z-G0
    def ov(x,z,w,h):return np.array([(x+w*np.cos(a),z+h*np.sin(a)) for a in np.linspace(0,2*np.pi,28,endpoint=False)])
    rc=lambda x0,x1,z0,z1:np.array([[x0,z0],[x1,z0],[x1,z1],[x0,z1]],float)
    def pan(a,c,prof,O,e=0.):
        f=Fa(S,a,c,G0,vit);mur(S,'rempart2',f.q(0),f.q(f.L),G0-.6,G0+5,[np.asarray(o)+[0,G0] for o in O],.35,None,prof=np.asarray(prof)+[0,G0]);return f
    # 1 : nef, 23 m puis 9,9 m, oculi ovales et baies murées
    o1=[ov(15.2,6.85,.70,.98),ov(20.45,6.85,.70,.98)];f=pan(P[1],P[2],[[0,-.6],[23.15,-.6],[23.15,10.0],[0,10.15]],o1)
    f2=pan(P[2],P[3],[[0,-.6],[20.13,-.6],[20.13,8.2],[10.1,8.25],[10.1,10.0],[0,10.0]],[ov(2.5,6.85,.70,.98),rc(8.05,8.95,2.95,3.65),rc(8.15,8.75,5.2,6.1),rc(11.5,12.35,6.25,7.6),rc(13.45,14.3,6.25,7.6),rc(17.4,18.1,6.4,7.5),rc(12.1,13.5,3.3,5.0),rc(17.5,18.25,.25,2.55),rc(.86,1.10,3.3,4.4),rc(3.0,3.24,3.0,4.4)])
    for g,q in((f,o1),(f2,[ov(2.5,6.85,.70,.98)])):
        for o in q:
            verre(g,o,-.33);x,z=o.mean(0);ruban(S,g.P,[(x+.80*np.cos(a),z+1.09*np.sin(a)) for a in np.linspace(0,2*np.pi,29)],-.02,.045,.22)
            for k in(-.35,0,.35):peint(g,x+k-.012,x+k+.012,z-.9,z+.9,-.20,-.17,(.17,.16,.15))
            for k in(-.5,0,.5):peint(g,x-.66,x+.66,z+k-.012,z+k+.012,-.20,-.17,(.17,.16,.15))
    ruban(S,f.P,[(17.55+.80*np.cos(a),6.85+1.09*np.sin(a)) for a in np.linspace(0,2*np.pi,29)],-.02,.03,.2) # oculus muré
    for x in(3.5,6.5,8.9):ruban(S,f.P,[(x-.42,7.6),(x-.42,8.95),(x+.42,8.95),(x+.42,7.6)],-.02,.02,.16);f.b(x-.55,x+.55,7.48,7.62,-.02,.05)
    for x in(12.8,17.9):ruban(S,f.P,[(x-.62,2.7),*[(x+.62*q,4.2+.55*(1-q*q)) for q in np.linspace(-1,1,11)],(x+.62,2.7)],-.02,.02,.2)
    for g,x0,x1,z0,z1,gr in((f2,8.05,8.95,2.95,3.65,1),(f2,8.15,8.75,5.2,6.1,1),(f2,11.5,12.35,6.25,7.6,0),(f2,13.45,14.3,6.25,7.6,0),(f2,17.4,18.1,6.4,7.5,0),(f2,12.1,13.5,3.3,5.0,1),(f2,.86,1.10,3.3,4.4,0),(f2,3.0,3.24,3.0,4.4,0)):
        verre(g,rc(x0,x1,z0,z1),-.33);ruban(S,g.P,[(x0-.09,z0-.09),(x0-.09,z1+.09),(x1+.09,z1+.09),(x1+.09,z0-.09),(x0-.09,z0-.09)],-.02,.03,.18)
        if gr:
            for x in np.arange(x0+.1,x1,.16):peint(g,x-.012,x+.012,z0,z1,-.10,-.076,(.17,.16,.15))
            for z in np.arange(z0+.18,z1,.32):peint(g,x0,x1,z-.012,z+.012,-.105,-.081,(.17,.16,.15))
        elif x1-x0>.5:peint(g,(x0+x1)/2-.03,(x0+x1)/2+.03,z0,z1,-.3,-.25,BOIS)
    peint(f2,17.5,18.25,.25,2.55,-.24,-.16,(.33,.27,.20));f2.b(17.4,18.35,2.55,2.75,-.1,.04)
    # chaînes d'angle et petite génoise
    for g,x in((f,.18),(f2,19.95),(f2,9.95)):
        for k in range(27 if g is f else 22):z=-.4+k*.37;w=.30 if k%2 else .20;g.b(max(x-w,0.),min(x+w,g.L),z,z+.35,-.02,.035) if z+.35<(10 if x<10 else 8.1) else None
    # clocher-mur
    x=8.5;S.clair=False;b=plein_cintre(x,.36,11.35,12.3,10);C=[[x-1.28,9.9],[x+1.28,9.9],[x+1.20,10.7],[x+1.02,11.0],[x+1.02,13.1],[x,13.62],[x-1.02,13.1],[x-1.02,11.0],[x-1.20,10.7]]
    for a_,c_,sg in((f2.q(0,.02),f2.q(f2.L,.02),1),(f2.q(f2.L,-.62),f2.q(0,-.62),-1)):
        k=(lambda q:q) if sg>0 else (lambda q:np.c_[f2.L-np.asarray(q)[:,0],np.asarray(q)[:,1]][::-1]);mur(S,'rempart2',a_,c_,G0,G0+14,[k(b)+[0,G0]],.32,None,prof=np.asarray(k(np.array(C)))+[0,G0])
    q=np.array(C)
    for i in range(1,len(q)):
        A,B=q[i],q[(i+1)%len(q)]
        S.quad('rempart2',[f2.P(*A,.02),f2.P(*A,-.62),f2.P(*B,-.62),f2.P(*B,.02)])
    for i in(4,5):ruban(S,f2.P,[tuple(q[i]),tuple(q[i+1])],-.72,.12,.10)
    c=f2.q(x,-.3);tour(S,'mobilier',c,[(.24,G0+11.55),(.21,G0+11.62),(.15,G0+11.85),(.12,G0+12.05),(.0,G0+12.12)],14,0,(.23,.25,.20));f2.b(x-.36,x+.36,12.12,12.2,-.36,-.24)
    # pignon nord et mur ouest
    g=pan(P[3],P[4],[[0,-.6],[7.02,-.6],[7.02,10.6],[0,8.2]],[rc(4.9,5.8,6.8,8.2)]);verre(g,rc(4.9,5.8,6.8,8.2),-.33)
    for x_ in np.arange(5.05,5.8,.17):peint(g,x_-.012,x_+.012,6.8,8.2,-.1,-.076,(.17,.16,.15))
    a_=np.array(P[4]);c_=np.array(P[0]);h=Fa(S,a_,c_,G0,vit);S.quad('rempart2',[h.P(0,-.6),h.P(h.L,-.6),h.P(h.L,10.2),h.P(0,10.2)]);return f,f2
def toits(S):
    """nef à deux pans, puis appentis au nord ; tuiles canal"""
    P=[np.array(p) for p in poly()];A,B,C,D,E=P;v=(E-A)/np.hypot(*(E-A));lm=lambda p,q,t:p+(q-p)*t;r=10.15/20.13;C2=lm(C,D,r);W2=lm(A,E,.775);fa1=lm(W2,C2,.52);A,B=A+v*.62,B+v*.62;fa0=lm(A,B,.5)
    d=np.array([.985,-.17])
    def pan(q,m='toit_tuile'):
        q=np.array(q,float);n=np.cross(q[1]-q[0],q[2]-q[0]);F=[[0,i,i+1] for i in range(1,len(q)-1)];S.add('toit_tuile',q,np.array(F) if n[2]>0 else np.array(F)[:,::-1],np.c_[q[:,0],q[:,1]]/2.,np.repeat([[.80,.60,.44]],len(q),0))
        q2=q.copy();q2[:,2]-=.14;S.add('toit_tuile',q2,np.array(F)[:,::-1] if n[2]>0 else np.array(F),np.c_[q[:,0],q[:,1]]/2.,np.repeat([[.52,.40,.30]],len(q),0))
    z=lambda p,h:[*p,h];ze,zf=29.10,31.15
    pan([z(B+d*.32,ze-.1),z(C+d*.34,ze-.1),z(C2+d*.34,ze-.1),z(fa1,zf),z(fa0,zf)]);pan([z(A-d*.15,ze-.05),z(fa0,zf),z(fa1,zf),z(W2-d*.1,ze+.2)])
    S.quad('rempart2',[z(C2,27.2),z(W2,27.2),z(W2,29.3),z(C2,29.05)]);S.tri('rempart2',np.array([z(C2,29.05),z(W2,29.3),z(fa1,zf-.05)]),[[0,1,2]])
    pan([z(C2+d*.32,27.12),z(D+d*.32+[0,.25],27.12),z(E+[0,.25],29.72),z(W2,29.75)])
    for a,b in((fa0,fa1),):
        u=(b-a)/np.hypot(*(b-a));n=np.array([-u[1],u[0]])*.14;S.quad('tuile',[z(a-n,zf),z(b-n,zf),z(b,zf+.14),z(a,zf+.14)]);S.quad('tuile',[z(b+n,zf),z(a+n,zf),z(a,zf+.14),z(b,zf+.14)])
def enceinte(S,sol,vit,leger):
    """mur d'enceinte : 7,5 m de haut, soubassement en pierre de taille, chaînes, couverture en tuiles, trois portes"""
    rc=lambda x0,x1,z0,z1:np.array([[x0,z0],[x1,z0],[x1,z1],[x0,z1]],float);ACI=(.42,.43,.44);T=26.35;X=[]
    def seg(a,c,O=(),haut=T,base=1.15):
        a,c=np.array(a,float),np.array(c,float);f=Fa(S,a,c,0.,vit);n=max(2,int(f.L/3)+1);t=np.linspace(0,f.L,n);g=np.array([sol(*(f.q(x,.5))) for x in t]);pr=np.r_[np.c_[t,g-.6],[[f.L,haut]],[[0,haut]]];mur(S,'rempart2',a,c,g.min()-.6,haut,[np.asarray(o) for o in O],.55,None,True,prof=pr)
        from shapely.geometry import Polygon as Pg
        b=Pg(np.r_[np.c_[t,g-.5],np.c_[t,g+base][::-1]])
        for o in O:b=b.difference(Pg(o).buffer(.02))
        contour(f,b,-.02,.07,'pierre');contour(f,Pg(np.r_[np.c_[t,g+base],np.c_[t,g+base+.06][::-1]]).difference(Pg(O[0]).buffer(.02)) if len(O) else Pg(np.r_[np.c_[t,g+base],np.c_[t,g+base+.06][::-1]]),-.02,.045,'pierre')
        # couverture
        for e0,z0,e1,z1 in((.16,haut-.02,-.27,haut+.20),(-.27,haut+.20,-.72,haut-.02)):S.quad('tuile',[f.P(-.02,z0,e0),f.P(f.L+.02,z0,e0),f.P(f.L+.02,z1,e1),f.P(-.02,z1,e1)])
        S.quad('tuile',[f.P(f.L+.02,haut-.02,.16),f.P(-.02,haut-.02,.16),f.P(-.02,haut-.02,-.02),f.P(f.L+.02,haut-.02,-.02)]);X.append((f,t,g));return f,lambda x:float(np.interp(x,t,g))
    def chaine(f,x,z0,n=0,w=(.20,.34)):
        for k in range(int((T-.1-z0)/.36)):f.b(x-w[k%2],x+w[k%2],z0+k*.36,z0+k*.36+.335,-.02,.055)
    # ouest : ancienne entrée « MAISON D'ARRET »
    h=[surbaisse(12.75,1.75,0,24.05,.62)];f=Fa(S,MUR[0],MUR[1],0.,vit);zp=sol(*f.q(12.75,.5));h[0][:2,1]=zp+.02;f,gz=seg(MUR[0],MUR[1],h,base=1.35)
    for x in(10.35,15.05):
        for k in range(14):z=zp-.2+k*.42;w=.42 if k%2 else .52;f.b(x-w,x+w,z,min(z+.40,26.2),-.02,.16) if z<26.1 else None
    ruban(S,f.P,[(12.75+1.86*q,24.05+.66*(1-q*q)) for q in np.linspace(-1,1,15)],-.02,.14,.24);ruban(S,f.P,[(12.75+2.05*q,24.22+.74*(1-q*q)) for q in np.linspace(-1,1,15)],-.02,.22,.10)
    f.b(11.25,14.25,25.15,26.28,-.02,.12);f.b(10.0,15.5,26.28,26.42,-.02,.28);ruban(S,f.P,[(11.35,25.24),(14.15,25.24),(14.15,26.2),(11.35,26.2),(11.35,25.24)],.1,.16,.06);f.texte('MAISON',12.75,25.76,.30,.135,.045,(.24,.22,.19));f.texte("D'ARR^T",12.75,25.33,.26,.135,.04,(.24,.22,.19))
    peint(f,11.0,14.5,zp,24.7,-.62,-.50,(.62,.56,.46));peint(f,11.98,13.02,zp+.05,zp+2.2,-.50,-.43,ACI);chaine(f,37.9,gz(37.9)-.3)
    # pan coupé : grande porte métallique rouge
    g0=sol(247.4,62.7);o=rc(.55,4.75,g0+.02,22.5);f,gz=seg(MUR[1],MUR[2],[o]);peint(f,.55,4.75,g0+.02,22.5,-.42,-.32,(.58,.22,.21));peint(f,2.62,2.68,g0+.02,22.5,-.32,-.30,(.30,.10,.10))
    for x in np.arange(.85,4.7,.38):peint(f,x-.012,x+.012,g0+.1,22.4,-.32,-.305,(.50,.18,.17))
    f.b(.2,5.1,22.5,22.85,-.02,.10);f.b(.7,4.6,24.1,24.75,-.02,.05)
    # est, jusqu'à la chapelle
    seg(MUR[2],MUR[3])[0];seg(MUR[3],MUR[4]);seg(MUR[4],MUR[5]);seg(MUR[5],MUR[6]);f=Fa(S,MUR[6],MUR[7],0.,vit);L=f.L;zg=sol(*f.q(2.,.5));P1=[rc(.05,6.6,zg+.02,21.1),rc(10.6,13.25,22.2,24.7)];f,gz=seg(MUR[6],MUR[7],P1)
    peint(f,.05,6.6,zg+.02,21.1,-.40,-.30,ACI)
    for x in(2.3,4.4):peint(f,x-.02,x+.02,zg+.02,21.1,-.30,-.28,(.26,.27,.28))
    for x in np.arange(.4,6.5,.42):peint(f,x-.01,x+.01,zg+.1,21.0,-.30,-.287,(.35,.36,.37))
    f.b(-.2,6.9,21.1,21.32,-.02,.05)
    def grille(f,x0,x1,z0,z1,col=(.62,.63,.63),pas=.115):
        verre(f,rc(x0,x1,z0,z1),-.50);f.b(x0-.2,x1+.2,z1,z1+.2,-.02,.06)
        for x in np.arange(x0+.05,x1,pas):peint(f,x-.013,x+.013,z0,z1,.0,.03,col)
        for z in np.linspace(z0+.04,z1-.04,4):peint(f,x0,x1,z-.02,z+.02,-.02,.0,col)
    grille(f,10.6,13.25,22.2,24.7)
    # nord, derrière la chapelle : fenêtre barreaudée, passage couvert, portail à claire-voie
    f,gz=seg(NORD[0],NORD[1],[rc(4.0,5.0,22.3,24.35)]);grille(f,4.0,5.0,22.3,24.35,(.72,.72,.70),.12)
    zg=sol(272.,186.);o=[rc(3.55,8.0,zg+.02,22.4),rc(14.3,16.1,zg+.02,23.6)];f,gz=seg(NORD[1],NORD[2],o);verre(f,o[0],-.5);peint(f,3.55,8.,zg+.02,22.4,-.46,-.40,(.30,.29,.27));f.b(3.3,8.25,22.4,22.62,-.02,.06)
    peint(f,14.3,16.1,zg,23.6,-.46,-.40,(.58,.58,.56));f.b(14.1,16.3,23.6,23.78,-.02,.06)
    zg=sol(274.3,198.);o=[rc(.05,2.75,zg+.02,23.6)];f,gz=seg(NORD[2],NORD[3],o);peint(f,.05,2.75,zg,23.6,-.46,-.40,(.58,.58,.56));f.b(-.1,2.95,23.6,23.78,-.02,.06);chaine(f,f.L-.3,gz(f.L)-.2);f.b(8.6,f.L,26.3,28.4,-.55,.0,'rempart2')
    # chaînes en besace repérées sur le scan
    for (a,c),x in(((MUR[2],MUR[3]),.35),((MUR[3],MUR[4]),1.1),((MUR[4],MUR[5]),7.6)):f=Fa(S,a,c,0.,vit);chaine(f,x,sol(*f.q(x,.5))+1.2)
    return X
def arbres(A):
    """arbustes de la cour de la prison : gardés derrière le mur, sans le traverser"""
    from shapely.geometry import LineString,Point
    L=LineString(MUR);cour=np.array([232.,105.])
    for a in A:
        if L.distance(Point(a[:2]))<a[4]+.6 and 200<a[0]<264 and 55<a[1]<128:
            q=np.array(L.interpolate(L.project(Point(a[:2]))).coords[0]);d=cour-q;a[:2]=q+d/np.hypot(*d)*2.4;a[4]=min(a[4],1.6);a[3]=min(a[3],8.5)
    return A
def lanternes(I,sol):
    """lanternes en applique le long du mur"""
    f=lambda a,c,x:(np.array(a)+(np.array(c)-a)/np.hypot(*(np.subtract(c,a)))*x,np.array([c[1]-a[1],-(c[0]-a[0])])/np.hypot(*np.subtract(c,a)))
    n=I.get('lanterne')
    if not n:return
    for a,c,x in((MUR[2],MUR[3],5.),(MUR[4],MUR[5],1.),(MUR[6],MUR[7],7.4)):
        p,N=f(np.array(a,float),np.array(c,float),x);q=list(n[0]);q[0],q[1],q[2],q[3]=p[0]+N[0]*.1,p[1]+N[1]*.1,sol(*(p+N))+5.,float(np.arctan2(N[1],N[0]));n.append(tuple(q))
def place(S,vit,leger,sol):
    facade(S,vit);flanc(S,vit);toits(S);enceinte(S,sol,vit,leger)
if __name__=='__main__':
    import time;t=time.time()
    for n in('gloire','ecusson','cherubin','coquille'):v,f,a=sculpt(n);print(n,len(f),v.min(0).round(2),v.max(0).round(2),round(time.time()-t,1))
    S=Scene();place(S,None,False,lambda x,y:19.);print(S.ntri(),sum(S.ntri().values()))
