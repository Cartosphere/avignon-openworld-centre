"""Parvis de la gare d'Avignon-Centre et tramway T1 : sols, emmarchement, massifs, pavillons à vélos, quais, voies, caténaire, rame.
Plan relevé sur l'orthophoto IGN actuelle, voies, quais et arbres d'après OpenStreetMap, altitudes LiDAR HD ; formes d'après des photos Panoramax
2024-2026 (référence visuelle). Extrapolé : plantes une à une, intérieur des pavillons, poteaux de caténaire hors du parvis. Rame sans publicité ni logo."""
import numpy as np,json,shapely,pickle,os
from prim import *
from shapely.geometry import Polygon,LineString,Point,box
from shapely.ops import unary_union
from shapely import get_parts
from scipy import ndimage as nd
import verger as VG
FIN=lambda c:tuple(np.array(c,float)**(1/2.2)) # couleur linéaire -> couleur de sommet de la matière jardin_gare
DAL,BET,BTF,ASP,SAB,PEL,PAI,BOR,BLA=map(FIN,((.60,.575,.53),(.42,.385,.33),(.272,.243,.208),(.085,.085,.085),(.50,.41,.27),(.070,.135,.033),(.105,.070,.042),(.64,.615,.565),(.78,.78,.77)))
MA='jardin_gare';AC=(.055,.068,.076);GRI=(.36,.38,.39);BOIS=(.33,.21,.12)
P=Polygon
ZP=P([(-84,-222),(-40,-225.4),(-24.2,-225.4),(-23.6,-212),(-10.6,-212),(-10.2,-225.6),(3,-226.5),(3,-230.2),(60,-235.6),(92,-238.2),(92,-296),(80,-297),(80,-316),(-64.5,-316),(-64.5,-250.4),(-84,-248.9)])
ANC={1281,809,1280,1282} # volumes IGN remplacés
ROW=P([(-84,-239),(-38.5,-243.9),(-42,-252.1),(-51,-251.1),(-84,-248.6)]);ROE=P([(3,-248.5),(60,-254),(92,-256.4),(92,-263.9),(69,-263),(40,-259.6),(3,-256.6)])
CAR=P([(-38.5,-243.9),(1.8,-243.2),(6,-245.5),(3,-248.5),(3,-256.6),(-10,-255.9),(-37,-253.2),(-42,-252.1)]);AXE=P([(-23.6,-212),(-10.6,-212),(-11.2,-226),(-11.6,-243.6),(-24.4,-243.8),(-24.1,-226)])
VOI=P([(-38.5,-231),(2,-234.8),(1.8,-243.2),(-38.8,-243.9)]);VOE=P([(14.8,-236.),(16,-238.5),(55,-242.3),(58,-239.9),(57.5,-248.5),(55,-248.1),(16,-244.3),(14.3,-244.5)])
HO2=P([(-84,-226.6),(-38.5,-231),(-38.8,-243.9),(-84,-239)]);HM=P([(2,-234.8),(14.8,-236),(14.3,-244.5),(1.8,-243)]);QN=P([(16,-238.5),(55,-242.3),(55,-238.9),(16,-235.1)]);QS=P([(16,-244.3),(55,-248.1),(55,-253.3),(16,-249.5)])
PLA=P([(-41,-253.4),(-37,-253.2),(-10,-255.9),(2.6,-256.7),(2.5,-259.4),(-5,-259.8),(-5,-272.3),(-9.3,-272.3),(-11,-302.4),(-4.2,-302.4),(20,-295.6),(40.5,-289.7),(61,-290.2),(66,-290),(68.5,-296.2),(92,-296.),(80,-297),(80,-316),(-64.5,-316),(-64.5,-304.2),(-43,-303.6),(-39.5,-303),(-40.3,-268),(-40.3,-262),(-41.5,-258)])
B1=P([(-40.3,-268),(-35.2,-268),(-33,-281),(-32.3,-292),(-31.3,-303),(-39.5,-303),(-40.2,-285)]);B2=P([(-30.1,-272.6),(-26.7,-272.6),(-25.2,-290),(-24.6,-302.8),(-27.5,-302.8),(-28.3,-290)]);B3=P([(-17.2,-272.4),(-14.1,-272.4),(-14.8,-302.6),(-17.9,-302.6)])
B4=P([(-9.3,-272.3),(-5.4,-272.3),(-5.4,-283.4),(38.5,-281.5),(39.2,-283),(40.5,-289.6),(20,-295.5),(-4.2,-301.8),(-4.2,-302.4),(-11,-302.4)]);PEL4=P([(-3,-285),(37.6,-284),(38.8,-288.6),(18,-294.6),(0,-299)])
B5=P([(-53,-254.3),(-50,-254.8),(-42.5,-256),(-41.6,-259),(-43,-262),(-52.5,-260.8),(-53,-257)]);B6=P([(-5,-260),(4,-259.9),(28,-261.6),(39.5,-262.9),(41.5,-266.5),(28,-267),(10,-268.3),(-5,-268.1)])
B7=P([(39.5,-271.5),(47,-272.8),(51,-274.8),(58.5,-275.6),(59.5,-277),(60.5,-289.6),(43,-292.3),(40.6,-289.5)]);B8=P([(60.8,-269.5),(80,-271.2),(92,-271.2),(92,-276.5),(76,-280.3),(64.5,-283.6),(62,-276)]);B9=P([(66,-290.6),(78,-285.2),(92,-281.2),(92,-295.7),(68.8,-295.9)])
B11=P([(-58.7,-283.4),(-51.6,-283.4),(-51.3,-303.8),(-58.7,-303.8)]);B12=P([(72.5,-302.5),(75.8,-302),(75,-311.5),(69.7,-311.5),(69.5,-306)]);SA1=P([(-50.6,-287),(-43.9,-287),(-43.4,-303.4),(-50.4,-303.6)]);SA2=P([(12,-304.4),(22,-298.6),(40,-293.8),(45,-294.2),(54,-298.6),(40,-304.6),(20,-307.6)])
G0,G1=[(-26.7,-272.6),(-25.2,-290),(-24.6,-302.8)],[(-17.2,-272.6),(-17.55,-290),(-17.9,-302.8)];ESC=P(G0+G1[::-1]);HP=P([(-43.6,-270.9),(-40.5,-270.9),(-40.2,-303.2),(-43.2,-303.4)])
BEDS=[('B1',B1,1),('B2',B2,1),('B3',B3,1),('B4',B4,1),('B5',B5,1),('B6',B6,0),('B7',B7,1),('B8',B8,0),('B9',B9,1),('B11',B11,1),('B12',B12,0)]
OSMA=[(48.5,-261.9),(-39.3,-256.4),(-2.8,-262.),(-71.1,-250.5),(86.,-271.9),(12.8,-262.1),(27.2,-260.9),(-49.1,-256.4),(-28.8,-286.5),(-63.8,-293.3),(-55.,-287.),(-55.1,-255.9),(-36.5,-287.4),(90.7,-242.7),(81.7,-242.1),(73.3,-241.2),(64.4,-240.4),(-95.1,-225.9),(-88.1,-226.9),(-80.7,-227.5),(-96.3,-235.7),(-89.,-236.3),(-81.9,-237.),(-64.1,-239.2),(-55.8,-239.9),(-48.2,-240.7),(-46.7,-230.8),(-54.5,-230.1),(-62.6,-229.3),(-37.5,-273.7)]
PINS=[(22.9,-305.2),(40.2,-303.2),(48.9,-298.5),(-34.2,-297.),(-37.2,-280.5),(5.,-287.5),(16.,-289.),(29.,-287.),(70.,-292.5),(82.,-289.),(-55.,-298.)]
# ---- voies
def voies(R=388.):
    """les deux voies, dans le sens de marche : 0 vers Saint-Chamand (est), 1 vers Saint-Roch (ouest)"""
    V=json.load(open('data/tram.json'));out=[]
    for v in V:
        l=max(get_parts(LineString(v).intersection(box(-R,-R,R,R))),key=lambda g:g.length);p=np.array(l.coords);q=np.array(shapely.segmentize(l,2.).coords)
        for _ in range(12):q[1:-1]=.25*q[:-2]+.5*q[1:-1]+.25*q[2:]
        out.append(q)
    return out
def decale(q,d):t=np.gradient(q,axis=0);t/=np.linalg.norm(t,axis=1,keepdims=True);return q+np.c_[-t[:,1],t[:,0]]*d
class Sol:
    def __init__(o,R):
        T=pickle.load(open('data/terrain.pkl','rb'));it=__import__('tin').Tin(T['v'].astype(float),T['f']);X=np.arange(-391.75,392,.5);Z=np.ma.filled(it(*np.meshgrid(X,X)),np.nan);o.Z=np.where(np.isnan(Z),np.nanmedian(Z),Z);o.L=nd.gaussian_filter(o.Z,4.5);o.zone=None
        E,W=voies(R);o.V=[E,W];m=lambda q,x0,x1:q[(q[:,0]>x0)&(q[:,0]<x1)&(q[:,1]>-262)]
        # plate-forme engazonnée : largeurs relevées de part et d'autre
        bande=lambda x0,x1,n,s_:P(np.r_[decale(m(W,x0,x1),-n),decale(m(E,x0,x1),-s_)[::1] if (m(W,x0,x1)[0,0]-m(W,x0,x1)[-1,0])*(m(E,x0,x1)[0,0]-m(E,x0,x1)[-1,0])<0 else decale(m(E,x0,x1),-s_)[::-1]]).buffer(0)
        o.HO=bande(-386,-80,3.4,4.4);o.HE=bande(57.6,226,4.6,1.45);o.BI=unary_union([LineString(q).buffer(1.75) for q in(E,W)]).buffer(.9).buffer(-.9)
        B=pickle.load(open('data/bat.pkl','rb'));bat=unary_union([b['P'].buffer(.4) for i,b in enumerate(B) if i not in ANC]);o.bat=bat;ex=unary_union([o.HO,o.HE,o.BI.buffer(.5)]).difference(bat).intersection(box(-R,-R,R,R));o.zone=unary_union([ZP,ex]).buffer(.05).buffer(-.05)
        if o.zone.geom_type!='Polygon':o.zone=max(o.zone.geoms,key=lambda g:g.area)
        o.bo=o.zone.boundary;shapely.prepare(o.bo)
    def lu(o,A,p):return nd.map_coordinates(A,[(p[:,1]+391.75)/.5,(p[:,0]+391.75)/.5],order=1,mode='nearest')
    def bord(o,p):return np.clip(shapely.distance(o.bo,shapely.points(p))/3.2,0,1)
    def __call__(o,p,dz=0.):
        p=np.atleast_2d(np.asarray(p,float))[:,:2];w=o.bord(p);return o.lu(o.Z,p)*(1-w)+o.lu(o.L,p)*w+dz*w+.012*(1-w)
    def un(o,x,y,dz=0.):return float(o([[x,y]],dz)[0])
S0=None
def rogne(V,F,U,C,Z):
    """retire d'un maillage de sol la partie couverte par la zone Z ; les facettes de rive sont recoupées"""
    if not len(F):return V,F,U,C
    t=shapely.polygons(V[F][:,:,:2]);shapely.prepare(Z);a=shapely.area(t)>1e-7;de=shapely.contains_properly(Z,t);to=shapely.intersects(Z,t)&~de
    if not (de|to).any():return V,F,U,C
    nv=[V];nu=[U];nc=[C];nf=[F[~(de|to)]];n=len(V)
    for i in np.where(to)[0]:
        if not a[i]: # face verticale
            if not Z.contains(Point(V[F[i],:2].mean(0))):nf.append(F[i][None])
            continue
        q=V[F[i]];M=np.linalg.inv(np.c_[q[:,:2],np.ones(3)])
        for A in VG.triangles(t[i].difference(Z)):
            r=(A[1,0]-A[0,0])*(A[2,1]-A[0,1])-(A[1,1]-A[0,1])*(A[2,0]-A[0,0]);s0=np.cross(q[1]-q[0],q[2]-q[0])[2]
            if abs(r)<1e-5:continue
            A=A if r*s0>0 else A[::-1];w=np.c_[A,np.ones(3)]@M;nv.append(np.c_[A,w@q[:,2]]);nu.append(None if U is None else w@U[F[i]]);nc.append(None if C is None else w@C[F[i]]);nf.append(np.arange(n,n+3)[None]);n+=3
    return np.concatenate(nv),np.concatenate(nf),None if U is None else np.concatenate(nu),None if C is None else np.concatenate(nc)
def prepare(R):
    global S0
    S0=Sol(R);return S0
def degage(s):
    n=0
    for m in('sol',):
        L=s.m.get(m,[])
        for i,(V,F,U,C) in enumerate(L):k=len(F);L[i]=rogne(np.asarray(V,float),np.asarray(F,int),None if U is None else np.asarray(U,float),None if C is None else np.asarray(C,float),S0.zone);n+=k-len(L[i][1])
    print('parvis : %d facettes de sol remplacées'%n)
def voirie(M):
    """mailles de rue (chaussées, trottoirs) privées de la zone du parvis"""
    out=[]
    for m,V,F,C in M:
        V,F,_,C=rogne(np.asarray(V,float),np.asarray(F,int),None,None if C is None else np.asarray(C,float),S0.zone);out.append((m,V,F,C))
    return out
def face(s,mat,Q,d,C):
    Q=np.asarray(Q,float);k=np.cross(Q[1]-Q[0],Q[2]-Q[0]);s.quad(mat,Q if k@np.asarray(d,float)>0 else Q[::-1],None,np.repeat([C],4,0))
def nappe(s,g0,col,zf,pas,aire,jupe=.35):
    for g in get_parts(g0):
        if g.geom_type!='Polygon' or g.area<.05:continue
        g=shapely.segmentize(g.simplify(.02),pas);rs=[np.array(r.coords)[:-1,:2] for r in(g.exterior,*g.interiors)];v=np.concatenate(rs);S=[];o=0
        for r in rs:S+=[(o+i,o+(i+1)%len(r)) for i in range(len(r))];o+=len(r)
        d=dict(vertices=v,segments=np.array(S))
        if len(rs)>1:d['holes']=np.array([P(r).representative_point().coords[0] for r in rs[1:]])
        t=tr.triangulate(d,'pq20a%.1f'%aire if g.area>aire else 'p');q=t['vertices'][:,:2];F=t['triangles'];p=q[F];n=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]);F=np.where((n>0)[:,None],F,F[:,::-1]);s.add(MA,np.c_[q,zf(q)],F,None,np.repeat([col],len(q),0))
        if jupe:
            for r in rs:
                z=zf(r);j=np.roll(np.arange(len(r)),-1);a=P(r);sg=1 if a.exterior.is_ccw else -1
                if r is not rs[0]:sg=-sg
                k=len(r);X=np.r_[np.c_[r,z],np.c_[r,z-jupe]];i=np.arange(k);f=np.r_[np.c_[i,i+k,j+k],np.c_[i,j+k,j]];s.add(MA,X,f if sg>0 else f[:,::-1],None,np.repeat([col],2*k,0))
def escalier(s,a0,a1,b0,b1,y,z0,z1,vol,g,leger):
    """volées de marches entre deux rives : y décroissant ; a,b : fonctions x(y) des rives ; vol : (départ, nombre)"""
    N=sum(n for _,n in vol);h=(z1-z0)/N;z=z0;ya=y[0];xa=lambda v:(a0(v),b0(v))
    def dalle(u,v,z):
        (p,q),(r,t)=xa(u),xa(v);face(s,MA,[[p,u,z],[q,u,z],[t,v,z],[r,v,z]],[0,0,1],DAL)
    for y0,n in vol:
        for k in range(n):
            v=y0-k*g
            if ya-v>1e-6:dalle(ya,v,z)
            p,q=xa(v);face(s,MA,[[p,v,z],[q,v,z],[q,v,z+h],[p,v,z+h]],[0,1,0],BET if not leger else BTF);z+=h;ya=v
            if not leger:face(s,MA,[[p,v+.02,z-.05],[q,v+.02,z-.05],[q,v+.02,z+.006],[p,v+.02,z+.006]],[0,1,0],BLA);face(s,MA,[[p,v+.02,z+.006],[q,v+.02,z+.006],[q,v-.06,z+.006],[p,v-.06,z+.006]],[0,0,1],BLA)
    dalle(ya,y[1],z)
def muret(s,L,zf,l,h,col,bas=.5):
    """bordure de pierre qui suit la pente"""
    L=np.array(shapely.segmentize(LineString(L),3.).coords);t=np.gradient(L,axis=0);t/=np.linalg.norm(t,axis=1,keepdims=True);n=np.c_[-t[:,1],t[:,0]]*l/2;A,B=L+n,L-n;z=zf(L)+h
    for i in range(len(L)-1):
        j=i+1;face(s,MA,[[*A[i],z[i]],[*A[j],z[j]],[*B[j],z[j]],[*B[i],z[i]]],[0,0,1],col)
        for Q,d in((A,n[i]),(B,-n[i])):face(s,MA,[[*Q[i],z[i]-h-bas],[*Q[j],z[j]-h-bas],[*Q[j],z[j]],[*Q[i],z[i]]],[*d,0],col)
    for i,d in((0,-t[0]),(-1,t[-1])):face(s,MA,[[*A[i],z[i]-h-bas],[*B[i],z[i]-h-bas],[*B[i],z[i]],[*A[i],z[i]]],[*d,0],col)
def sols(s,leger):
    Z=S0;zo=Z.zone;pris=[];pas,ai=(14.,120.) if leger else (4.,9.);z_=lambda dz:(lambda p:Z(p,dz));reste=[zo]
    def pose(g,col,dz,zf=None,jupe=.35,pas_=None,ai_=None):
        g=g.intersection(reste[0]);reste[0]=reste[0].difference(g.buffer(1e-4));nappe(s,g,col,zf or z_(dz),pas_ or pas,ai_ or ai,jupe)
    zt=lambda p:np.interp(-p[:,1],[270.9,303.4],[Z.un(-42,-268)+1.52,Z.un(-41.5,-304)+.02])
    pose(ESC,DAL,-.6,None,0) # sous les marches
    hp=P([(-43.6,-274.3),(-40.5,-274.3),(-40.2,-303.2),(-43.2,-303.4)]);pose(hp,DAL,0,zt,1.9);pose(HP,DAL,-.3,None,0)
    for n,b,f in BEDS: # bordure de pierre, puis terre
        r=b.difference(b.buffer(-.28));pose(r,BOR,.15 if n!='B6' else .10)
        if n=='B4':pose(PEL4,PEL,.05)
        pose(b,PAI if n not in('B8','B12') else PAI,.05)
    pose(LineString([(-5,-268.4),(10,-268.6),(28,-267.3),(38,-266.9)]).buffer(.27,cap_style=2),BOR,.46)
    for g in(SA1,SA2):pose(g.difference(g.buffer(-.2)),BOR,.035);pose(g,SAB,.03)
    for g,d in((QN,.20),(QS,.20)): # quais : nez de pierre, bande d'éveil, béton
        q=np.array(g.exterior.coords);a,c=(q[0],q[1]);nez=LineString([a,c]).buffer(.34).intersection(g);ev=LineString([a,c]).buffer(1.05).intersection(g).difference(LineString([a,c]).buffer(.62));pose(nez,BOR,d);pose(ev,BTF,d);pose(g,BET,d)
    pose(AXE,FIN((.345,.316,.270)),-.02);pose(VOI,BET,-.02);pose(VOE,BET,-.02);pose(HM,PEL,-.03);pose(CAR,BET,-.03);pose(ROW,ASP,-.08);pose(ROE,ASP,-.08)
    pose(PLA,DAL,.02);pose(HO2,PEL,-.03);pose(ZP.intersection(P([(54,-240),(92,-243),(92,-251.6),(54,-248.3)])).intersection(Z.HE),PEL,-.03)
    pose(Z.HO,PEL,-.03);pose(Z.HE,PEL,-.03);pose(Z.zone.difference(ZP.buffer(.01)),BET,-.02,jupe=.2);pose(reste[0],BET,.03)
    # marquage : passages piétons, bandes pointillées
    def bl(a,c,l,dz):a,c=np.array(a,float),np.array(c,float);u=(c-a)/np.hypot(*(c-a));n=np.array([-u[1],u[0]])*l/2;Q=np.array([a+n,c+n,c-n,a-n]);face(s,MA,np.c_[Q,Z(Q,dz)+.012],[0,0,1],BLA)
    for x,y0,y1 in((-44.6,-244.2,-251.2),(3.3,-249.3,-256.2)):
        for y in np.arange(y0,y1,-1.):bl((x,y),(x+2.7,y-.25),.5,-.08)
    for x in np.arange(12,90,9. if leger else 6.):y=np.interp(x,[3,60,92],[-252.6,-258.4,-260.1]);bl((x,y),(x+3,y-.3),.13,-.08)
    # grand emmarchement : quatre volées de trois marches entre deux murets
    f=lambda G:(lambda y:float(np.interp(-y,[-q[1] for q in G],[q[0] for q in G])));z0,z1=Z.un(-22,-271.8,.02),Z.un(-21,-303.6,.02);escalier(s,f(G0),None,f(G1),None,(-272.4,-303.1),z0,z1,[(-273.4,3),(-281.6,3),(-289.8,3),(-298.,3)],.42,leger)
    for G in(G0,G1):muret(s,G,z_(.0),.42,.30,BOR,.7)
    # escalier ouest le long du pavillon
    a,b=(lambda y:-43.6),(lambda y:-40.5);za=Z.un(-42,-269,.03);zb=float(zt(np.array([[0,-274.4]]))[0]);escalier(s,a,None,b,None,(-268.6,-274.4),za,zb,[(-270.9,10)],.35,leger);muret(s,[(-40.35,-270.6),(-40.35,-303)],lambda p:np.interp(-p[:,1],[270.6,274.4,303.],[za,zb,Z.un(-40,-303.)+.02]),.24,.10,BOR,1.6)
def rails(s,leger):
    J=VG.Lot()
    for q in S0.V:
        q=np.array(shapely.segmentize(LineString(q).simplify(.05 if leger else .015),30. if leger else 6.).coords)
        for g in(-1,1):
            for d,l,h,c in(((0,.09,.042,(.20,.20,.205)),) if leger else ((0,.060,.012,(.15,.15,.155)),(-.055*g,.045,.006,(.02,.02,.02)))):
                a,b=decale(q,g*.7175+d-l/2),decale(q,g*.7175+d+l/2);k=len(q);z=S0(q,-.02);X=np.r_[np.c_[b,z+h],np.c_[a,z+h]];i=np.arange(k-1);f=np.r_[np.c_[i,i+k,i+k+1],np.c_[i,i+k+1,i+1]];J.add(X,f,c)
                if not leger and l>.05:X=np.r_[np.c_[b,z+h],np.c_[b,z-.06],np.c_[a,z+h],np.c_[a,z-.06]];J.add(X,np.r_[np.c_[i,i+1,i+k+1],np.c_[i,i+k+1,i+k],np.c_[i+2*k,i+3*k+1,i+2*k+1],np.c_[i+2*k,i+3*k,i+3*k+1]],c)
    J.pose(s,'mobilier')
def sous_pont(c,r):
    """1 sous le tablier de l'avenue Saint-Ruf, décroît jusqu'à 0 à r mètres"""
    import passages_fer as PF
    if not hasattr(sous_pont,'p'):sous_pont.p=[PF.Rue(q).poly for q in PF.P if q['s']=='gare' and 'Ruf' in q['n']][0]
    return max(0.,1-sous_pont.p.distance(Point(*c[:2]))/r)
def catenaire(s,leger):
    J=VG.Lot();E,W=S0.V;lw=LineString(W);le=LineString(E);s0=lw.project(Point(-36.,-235.));PT=[]
    for k in range(-14,14):
        d=s0+k*37.
        if not 6<d<lw.length-6:continue
        p=np.array(lw.interpolate(d).coords[0]);e=np.array(lw.interpolate(d+1).coords[0]);u=e-p;u/=np.hypot(*u);n=np.array([u[1],-u[0]]);n=n if le.distance(Point(p+n))>le.distance(Point(p)) else -n # vers l'extérieur
        for o in(3.0,3.8,4.6,5.4,-6.2,-7.2):
            c=p+n*o
            if not S0.bat.buffer(.3).contains(Point(c)) and not QN.buffer(-.4).contains(Point(c)) and not AXE.buffer(.8).contains(Point(c)):break
        
        if sous_pont(p,3.):continue
        PT.append((c,p,-n if o>0 else n,u))
    for c,p,n,u in PT:
        z=float(S0([c])[0]);zr=float(S0([p])[0]);L=np.hypot(*(p-c))+3.9;b=c+n*L;t=6 if leger else 10
        J.rev(c,[(.15,z-.2),(.15,z+2.6),(.11,z+2.62),(.085,z+7.4),(1e-3,z+7.42)],t,AC);J.poutre([*c,zr+6.35],[*b,zr+6.35],.07,.10,AC)
        if not leger:
            J.poutre([*c,zr+7.3],[*(c+n*L*.75),zr+6.4],.02,.02,AC)
            for q in(p,p+n*3.):J.poutre([*q,zr+6.3],[*q,zr+5.62],.025,.025,AC)
    for q in(E,W):
        q=np.array(shapely.segmentize(LineString(q).simplify(.12 if leger else .04),40 if leger else 12).coords);q=np.array(shapely.segmentize(LineString(q),3.).coords) if any(sous_pont(c,25.) for c in q) else q;z=S0(q)+np.array([5.6-1.75*sous_pont(c,22.) for c in q])
        for i in range(len(q)-1):J.poutre([*q[i],z[i]],[*q[i+1],z[i+1]],.022 if not leger else .03,.022 if not leger else .03,(.03,.03,.03))
    J.pose(s,'mobilier');print('caténaire : %d poteaux'%len(PT))
VERRES=[]
def abri_tram(J,s,c,u,n,z,L,leger,texte):
    """abri de station : portiques d'acier, toit mince relevé, vitrages suggérés par leurs bandes sérigraphiées ; n vers les voies"""
    c,u,n=map(np.asarray,(c,u,n));m=max(2,int(round(L/3)));X=np.linspace(-L/2,L/2,m+1);D=.85
    for x in X:
        p=c+u*x;J.poutre([*(p-n*D),z-.1],[*(p-n*D),z+2.62],.10,.16,GRI);J.poutre([*(p+n*.55),z-.1],[*(p+n*.55),z+2.72],.08,.12,GRI) if x in(X[0],X[-1]) or not leger else 0;J.poutre([*(p-n*(D+.1)),z+2.62],[*(p+n*1.15),z+2.86],.08,.12,GRI)
    a,b=c-u*(L/2+.35),c+u*(L/2+.35);R=[[*(a-n*1.15),z+2.66],[*(b-n*1.15),z+2.66],[*(b+n*1.35),z+2.96],[*(a+n*1.35),z+2.96]];R=np.array(R);up=np.cross(R[1]-R[0],R[2]-R[0])[2]>0;f=np.array([[0,1,2],[0,2,3]]);f=f if up else f[:,::-1];J.add(R+[0,0,.05],f,(.30,.32,.33));J.add(R,f[:,::-1],(.42,.44,.45))
    for i in range(4):j=(i+1)%4;Q=np.array([R[i],R[j],R[j]+[0,0,.05],R[i]+[0,0,.05]]);J.add(Q,np.r_[f,f[:,::-1]],(.22,.235,.245))
    for x0,x1 in zip(X[:-1],X[1:]):
        for h,e in((.18,.05),(2.35,.05))+(() if leger else tuple((1.0+.075*k,.028) for k in range(5))):J.poutre([*(c+u*(x0+.06)-n*D),z+h],[*(c+u*(x1-.06)-n*D),z+h],.012,e,(.66,.68,.69) if e<.04 else GRI)
    for k in((-L*.28,2.2),(L*.12,2.2)):J.poutre([*(c+u*(k[0]-1)-n*.45),z+.46],[*(c+u*(k[0]+1)-n*.45),z+.46],.42,.07,(.42,.43,.43));[J.poutre([*(c+u*(k[0]+g)-n*.45),z],[*(c+u*(k[0]+g)-n*.45),z+.44],.08,.3,AC) for g in(-.8,.8)]
    if not leger:
        for x0,x1 in zip(X[:-1],X[1:]):VERRES.append([[*(c+u*(x0+.06)-n*D),z+.2],[*(c+u*(x1-.06)-n*D),z+.2],[*(c+u*(x1-.06)-n*D),z+2.36],[*(c+u*(x0+.06)-n*D),z+2.36]])
        for x in(X[0],X[-1]):VERRES.append([[*(c+u*x-n*(D-.1)),z+.2],[*(c+u*x+n*.3),z+.2],[*(c+u*x+n*.3),z+2.36],[*(c+u*x-n*(D-.1)),z+2.36]])
    if L>10:J.poutre([*(c+u*(L*.34)-n*.35),z],[*(c+u*(L*.34)-n*.35),z+1.75],.7,.55,(.50,.52,.53)) # distributeur
    if texte and not leger:
        o=c+n*1.37;texte(s,'Gare Centre',lambda q,h,e:[*(o+(u if np.cross(n,u)<0 else -u)*q+n*(e-.12)),z+2.72+h],.16,(.86,.86,.86))
def pavillon(s,J,x0,x1,y0,y1,h,leger,plein=()):
    """pavillon à vélos : claire-voie d'acier, toit de zinc à quatre pans, sous-face en bois"""
    zc=S0(np.array([[x0,y0],[x1,y0],[x1,y1],[x0,y1]]));zb=zc.min()-.3;ze=zc.max()+h;o=.75;a=np.array([[x0-o,y0-o],[x1+o,y0-o],[x1+o,y1+o],[x0-o,y1+o]]);l=(y1-y0)/2+o;zf=ze+l*.17
    if x1-x0>y1-y0+1:F=np.array([[x0-o+l*.9,(y0+y1)/2],[x1+o-l*.9,(y0+y1)/2]])
    else:F=np.array([[(x0+x1)/2-.01,(y0+y1)/2],[(x0+x1)/2+.01,(y0+y1)/2]])
    V=np.r_[np.c_[a,np.full(4,ze)],np.c_[F,[zf,zf]]];ZN=(.44,.455,.47);J.add(V,[[0,1,5],[0,5,4],[2,3,4],[2,4,5]],ZN);J.add(V,[[1,2,5],[3,0,4]],np.array(ZN)*.94);B=np.c_[a,np.full(4,ze-.16)];J.add(B,[[0,2,1],[0,3,2]],BOIS)
    for i in range(4):j=(i+1)%4;J.add([B[i],B[j],V[j],V[i]],[[0,1,2],[0,2,3]],(.30,.31,.32))
    R=[(x0,y0),(x1,y0),(x1,y1),(x0,y1)]
    for i in range(4):
        p,q=np.array(R[i],float),np.array(R[(i+1)%4],float);d=np.hypot(*(q-p));u=(q-p)/d;n=np.array([u[1],-u[0]]);nb=max(2,int(round(d/3.4)))
        for t in np.linspace(0,1,nb+1)[:-1]:c=p+(q-p)*t;J.poutre([*c,zb],[*c,ze-.1],.12,.12,GRI)
        for hh in(.25,2.35):
            J.poutre([*p,ze-h+hh],[*q,ze-h+hh],.05,.07,GRI)
        if leger:J.add([[*(p-n*.05),zb],[*(q-n*.05),zb],[*(q-n*.05),ze-.55],[*(p-n*.05),ze-.55]],[[0,1,2],[0,2,3]],(.20,.21,.215))
        else:
            for k in np.arange(.2,d,.19):
                c=p+u*k
                if not any(e==i and k0<k<k1 for e,k0,k1 in plein):J.poutre([*c,zb+.35],[*c,ze-.5],.025,.05,(.50,.52,.53))
        for e,k0,k1 in plein:
            if e==i:c=p+u*(k0+k1)/2+n*.03;J.bloc(c,u,(k1-k0)/2,.04,zb,ze-.4,(.52,.54,.55))
    face(s,MA,[[x0,y0,zc[0]+.03],[x1,y0,zc[1]+.03],[x1,y1,zc[2]+.03],[x0,y1,zc[3]+.03]],[0,0,1],BTF)
    # mur de collision invisible à distance : panneau sombre en retrait
    if not leger:
        for i in range(4):p,q=np.array(R[i],float),np.array(R[(i+1)%4],float);u=(q-p)/np.hypot(*(q-p));n=np.array([u[1],-u[0]]);p,q=p-n*.9,q-n*.9;Q=[[*p,zb],[*q,zb],[*q,ze-.9],[*p,ze-.9]];face(s,MA,Q,[*n,0],BTF)
def restaurant(s,J,leger):
    """pavillon du bar-restaurant : socle clair, halle vitrée, toit de zinc à deux pans"""
    x0,x1,y0,y1=-59.8,-47.,-282.4,-264.6;zb=float(S0([[-53,-264]])[0]);z0=zb-.6;zm=zb+3.7;ze=zb+5.9;xm=(x0+x1)/2;zf=ze+2.5;o=.7;C=(.80,.735,.62)
    def pan(mat,Q,d,C=None):
        Q=np.array(Q,float);k=np.cross(Q[1]-Q[0],Q[2]-Q[0]);Q=Q if k@np.asarray(d,float)>0 else Q[::-1];s.quad(mat,Q,uvpierre(Q) if mat=='enduit' else None,None if C is None else np.repeat([C],len(Q),0))
    c=[(x0,y0),(x1,y0),(x1,y1),(x0,y1)]
    for i in range(4):
        p,q=np.array(c[i]),np.array(c[(i+1)%4]);d=np.hypot(*(q-p));u=(q-p)/d;n=np.array([u[1],-u[0]]);pan('enduit',[[*p,z0],[*q,z0],[*q,zm],[*p,zm]],[*n,0],C);pan('sombre',[[*p,zm],[*q,zm],[*q,ze],[*p,ze]],[*n,0])
        for t in np.linspace(0,d,max(2,int(d/(2.4 if leger else 1.2)))+1):g=ze if i%2 else ze+2.5*(1-abs(t/d-.5)*2);J.poutre([*(p+u*t+n*.03),zm],[*(p+u*t+n*.03),g],.05,.07,AC)
        J.poutre([*(p+n*.05),zm],[*(q+n*.05),zm],.16,.18,(.58,.57,.54));J.poutre([*(p+n*.03),ze],[*(q+n*.03),ze],.06,.09,AC)
        if i in(0,2):T=np.array([[*p,ze],[*q,ze],[xm,p[1],zf]]);k=np.cross(T[1]-T[0],T[2]-T[0])[:2]@n>0;s.add('sombre',T,np.array([[0,1,2]] if k else [[0,2,1]]),None,None) if s.m.get('sombre') and s.m['sombre'][0][3] is None else s.quad('sombre',np.r_[T,T[2:]][[0,1,2,3] if k else [1,0,2,3]])
    for t in(-4.6,-1.6,1.4,4.4): # portes et baies du socle, au nord
        w=1.15;p=np.array([xm+t,y1+.02]);pan('sombre',[[p[0]-w,p[1],zb+.05],[p[0]+w,p[1],zb+.05],[p[0]+w,p[1],zb+2.6],[p[0]-w,p[1],zb+2.6]],[0,1,0])
        for g in(-w,0,w):J.poutre([p[0]+g,p[1]+.02,zb],[p[0]+g,p[1]+.02,zb+2.65],.07,.06,AC)
        J.poutre([p[0]-w,p[1]+.02,zb+2.65],[p[0]+w,p[1]+.02,zb+2.65],.07,.1,AC)
    ZN=(.45,.465,.48);r0,r1=[xm,y0-o,zf+.06],[xm,y1+o,zf+.06]
    for g,x in((-1,x0-o),(1,x1+o)):
        e=ze-o*2.5/((x1-x0)/2)+.06;Q=np.array([[x,y0-o,e],[x,y1+o,e],r1,r0]);k=np.cross(Q[1]-Q[0],Q[2]-Q[0])[2]>0;f=np.array([[0,1,2],[0,2,3]]);f=f if k else f[:,::-1];J.add(Q,f,ZN if g<0 else np.array(ZN)*.96);J.add(Q-[0,0,.14],f[:,::-1],BOIS)
        for i,j in((0,1),(1,2),(3,0)):J.add([Q[i],Q[j],Q[j]-[0,0,.14],Q[i]-[0,0,.14]],[[0,1,2],[0,2,3],[0,2,1],[0,3,2]],(.33,.34,.35))
        if not leger:
            for t in np.linspace(.03,.97,28):a,b=Q[0]+(Q[1]-Q[0])*t,Q[3]+(Q[2]-Q[3])*t;J.poutre(a+[0,0,.02],b+[0,0,.02],.03,.04,ZN)
def plantes(s,leger):
    g=np.random.default_rng(84);J=VG.Lot();n=0;pas=2.5 if leger else 1.12
    AR=[Point(q).buffer(.8) for q in OSMA];av=unary_union(AR)
    for nom,b,f in BEDS:
        d=b.buffer(-.75 if f else -.5);d=d.difference(PEL4.buffer(.2)).difference(av)
        if d.is_empty:continue
        x0,y0,x1,y1=d.bounds;Q=[(x+g.uniform(-.35,.35)*pas,y+g.uniform(-.35,.35)*pas) for x in np.arange(x0,x1,pas) for y in np.arange(y0,y1,pas)];Q=[q for q in Q if d.contains(Point(q))]
        for q in Q:
            z=float(S0([q],.05)[0]);t=g.random();a=g.uniform(0,6.3);k=g.uniform(.8,1.25);n+=1;sec=nom in('B8','B9','B12')
            # massif dégagé dans l'axe de l'escalier : plantes basses près des murets
            if t<.40:r,h,c,te=.46*k,.50*k,(.075,.105,.060),(1.25,1.08,2.5) # lavande, santoline
            elif t<.52:r,h,c,te=.42*k,.58*k,(.105,.080,.150),(1.5,.80,4.6) # lavande en fleur
            elif t<.80:r,h,c,te=.30*k,.85*k,(.16,.17,.065),(1.7,1.25,1.6) # graminées
            else:r,h,c,te=.62*k,(1.05 if not sec else .8)*k,(.045,.085,.028),(.80,.95,.9) # arbustes
            if leger:J.rev(q,[(r*1.35,z-.05),(r*1.15,z+h*.55),(1e-3,z+h*1.05)],4,c);continue
            if t<.80:J.rev(q,[(r*.55,z-.05),(r*.50,z+h*.22),(1e-3,z+h*.40)],6,(.045,.060,.036))
            if .52<=t<.80:
                for i in range(16):
                    e=g.uniform(0,6.3);l=g.uniform(.25,.62)*k;H=h*g.uniform(.8,1.45);p=np.array([q[0]+np.cos(e)*r*.3,q[1]+np.sin(e)*r*.3,z]);m=np.array([np.cos(e),np.sin(e),0]);w=np.array([-m[1],m[0],0])*.014;V=np.array([p-w,p+w,p+m*l*.45+[0,0,H*.72]+w*.8,p+m*l*.45+[0,0,H*.72]-w*.8,p+m*l+[0,0,H]]);v=np.array(c)*g.uniform(.8,1.5);J.add(V,[[0,1,2],[0,2,3],[3,2,4],[0,2,1],[0,3,2],[3,4,2]],v)
                VG.feuilles((*q,z+h*.38),(np.cos(a),np.sin(a)),r*.8,r*.8,h*.38,7,.26,te)
            elif t<.52: # touffes à tiges fines, épis violets pour un quart d'entre elles
                for i in range(34):
                    e=g.uniform(0,6.3);l=r*g.uniform(.15,1.05);H=h*g.uniform(.75,1.2)*(1-.35*(l/r)**2);p=np.array([q[0]+np.cos(e)*l*.35,q[1]+np.sin(e)*l*.35,z]);m=np.array([np.cos(e),np.sin(e),0]);w=np.array([-m[1],m[0],0])*.017;a_=p+m*l*.65;V=np.array([p-w,p+w,a_+[0,0,H*.72]+w,a_+[0,0,H*.72]-w,a_+m*.04+[0,0,H]]);v=np.array((.105,.135,.085) if t<.40 else (.10,.125,.085))*g.uniform(.7,1.45);J.add(V[:4],[[0,1,2],[0,2,3],[0,2,1],[0,3,2]],v);W_=V[2:]+0.;W_[0]+=w*.7;W_[1]-=w*.7;J.add(W_,[[1,0,2],[0,1,2]],v*1.2 if t<.40 else np.array((.16,.10,.27))*g.uniform(.8,1.4))
            else:VG.feuilles((*q,z+h*.5),(np.cos(a),np.sin(a)),r*.80,r*.80,h*.44,int(40+44*r),.27,te)
    # ganivelles : lattes de châtaignier
    m=0
    for nom,b,f in BEDS:
        if not f or (leger and nom not in('B1','B2','B3')):continue
        for ge in get_parts(b.buffer(-.5)):
            L=LineString(ge.exterior.coords)
            for d in np.arange(0,L.length,.9 if leger else .125):
                p=np.array(L.interpolate(d).coords[0]);e=np.array(L.interpolate(min(L.length,d+.05)).coords[0]);u=(e-p)/max(np.hypot(*(e-p)),1e-6)
                if nom=='B4' and (p[0]>-4.2 and -285.5<p[1]<-280):continue
                z=float(S0([p],.05)[0]);w=.022 if not leger else .06;h=g.uniform(.58,.76);t=g.normal(0,.05);a=np.array([*p,z]);U3=np.array([*u,0]);V=np.array([a-U3*w,a+U3*w,a+U3*(w+t)+[0,0,h],a+U3*(t-w*.4)+[0,0,h+.05]]);J.add(V,[[0,1,2],[0,2,3],[0,2,1],[0,3,2]],np.array((.33,.285,.215))*g.uniform(.75,1.2));m+=1
            if not leger:
                q=np.array(shapely.segmentize(L,2.).coords);z=S0(q,.05)
                for h in(.2,.48):
                    for i in range(len(q)-1):J.poutre([*q[i],z[i]+h],[*q[i+1],z[i+1]+h],.008,.008,(.25,.25,.25))
    J.pose(s,'mobilier');print('parvis : %d plantes, %d lattes'%(n,m))
def arbres(A,leger):
    """arbres cartographiés absents du relevé ; aucun arbre sur les voies"""
    mal=unary_union([VOI,VOE,CAR,ROW.buffer(-1),ROE.buffer(-2.2),AXE,S0.BI]);k=np.array([not mal.contains(Point(a[:2])) for a in A]);A=A[k];N=[]
    P_=[(p,6.8,1.75) for p in OSMA]+[(p,5.2,1.5) for p in PINS]
    E,W=S0.V
    for q,d in((W,-2.7),(E,-3.3)): # alignements du boulevard, par groupes de trois
        l=LineString(decale(q,d));i=0
        for s_ in np.arange(0,l.length,7.6):
            p=l.interpolate(s_);i+=1
            if i%5>2 or not(S0.HO.contains(p) or (S0.HE.contains(p) and q is W)) or p.x>-99 and p.x<92:continue
            P_.append(((p.x,p.y),5.9,1.25))
    for p,h,r in P_:
        if np.hypot(A[:,0]-p[0],A[:,1]-p[1]).min()<4.2 or (N and min(np.hypot(n[0]-p[0],n[1]-p[1]) for n in N)<4) or S0.bat.buffer(1.2).contains(Point(p)):continue
        g=np.random.default_rng(int(abs(p[0])*7+900));N.append([p[0],p[1],float(S0([p])[0]),h*g.uniform(.85,1.12),r*g.uniform(.9,1.12)])
    print('parvis : %d arbres du relevé retirés, %d ajoutés'%((~k).sum(),len(N)));return np.r_[A,np.array(N)]
def mobilier(INST,leger):
    """retire l'ancien mobilier supposé, pose celui des photos"""
    r=0;INST['olivier']=[];INST['banc_rouge']=[]
    for t in list(INST):
        if t in('lanterne','coffret') or t.startswith('store'):continue
        k=[q for q in INST[t] if not(S0.zone.contains(Point(q[0],q[1])) and not((t in('table','chaise') or t.startswith('parasol')) and q[1]<-288 and q[0]<-42) and not(t=='arceau' and q[1]<-300))];r+=len(INST[t])-len(k);INST[t]=k
    def po(t,x,y,a,dz=.02,e=1.):INST.setdefault(t,[]).append((x,y,float(S0([[x,y]],dz)[0]),a,e,e,e,16777215.,1))
    for x in np.arange(-31.,2.,2.06):po('plot_pierre',float(x),float(np.interp(x,[-37,-10,3],[-253.9,-256.5,-257.3])),-.09)
    for x,y,a in((-36.,-304.5,np.pi/2),(1.,-303.2,np.pi/2+.25),(12.,-300.,np.pi/2+.27),(-37.6,-266.6,np.pi/2),(-7.6,-263.,0.),(28.,-309.6,-np.pi/2),(46.,-306.6,-np.pi/2),(60.,-302.,-np.pi/2),(-45.,-263.6,np.pi/2)):po('banc_dalle',x,y,a)
    for x,y in((-8.5,-257.8),(-39.4,-254.9),(24.,-296.6),(-45.,-305.3),(-1.5,-304.6),(55.,-300.6),(63.,-268.2),(31.5,-268.6),(-62.6,-262.),(9.,-248.2),(62.5,-252.6),(-41.5,-228.6),(6.,-231.8)):po('mat_parvis',x,y,float(-np.pi/2 if y<-250 else np.pi/2))
    for x,y,a in((17.3,-249.0,np.pi/2),(54.3,-252.7,np.pi/2),(33.5,-251.,np.pi/2),(17.2,-235.9,-np.pi/2),(54.2,-239.6,-np.pi/2)):po('mat_parvis',x,y,a,.2)
    for x,y in((-34.,-266.4),(-6.,-266.),(-33.,-304.4),(4.,-302.6),(30.,-269.2),(26.,-237.),(49.,-239.2),(27.5,-248.6),(47.5,-250.5),(-43.,-228.4),(52.,-305.)):po('corbeille_gare',x,y,0.,.03 if y<-251 else .2 if 16<x<55 else .03)
    for i in range(8):po('arceau',32.6+.95*i%5.7,-276.8 if i<6 else -279.2,np.pi/2,.03)
    print('parvis : %d objets supposés retirés'%r)
# ---- rame : trois caisses articulées, 24 m sur 2,40 m
def caisse(L,av,ar,leger):
    """x le long, y en travers, z depuis le rail ; av/ar : cabine à l'avant / à l'arrière. -> (carrosserie Lot, vitres Lot, feux Lot)"""
    J,G,K=VG.Lot(),VG.Lot(),VG.Lot();BC,NO,VT=(.78,.79,.80),(.018,.019,.021),(.13,.52,.08);NZ=2.15
    PR=[(1.10,.17),(1.19,.42),(1.20,.92),(1.195,.96),(1.17,2.30),(1.165,2.34),(1.12,2.80),(.93,3.04),(.55,3.12),(0.,3.13)];T=[0,0,2,1,2,0,0,0,0] # 0 blanc, 1 vitre, 2 joint noir
    xa,xb=(L-NZ if av else L),(NZ if ar else 0.);xs=np.linspace(xb,xa,2 if leger else 3)
    def quad(D,Q,d,c):Q=np.array(Q,float);k=np.cross(Q[1]-Q[0],Q[2]-Q[0]);k=np.cross(Q[1]-Q[0],Q[3]-Q[0]) if np.linalg.norm(k)<1e-9 else k;D.add(Q if k@np.asarray(d,float)>0 else Q[::-1],[[0,1,2],[0,2,3]],c)
    for g in(-1,1):
        for (y0,z0),(y1,z1),t in zip(PR[:-1],PR[1:],T):
            for u,v in zip(xs[:-1],xs[1:]):quad(G if t==1 else J,[[u,g*y0,z0],[v,g*y0,z0],[v,g*y1,z1],[u,g*y1,z1]],[0,g*(z1-z0),y0-y1+1e-6],NO if t else BC)
        quad(J,[[xb+.2,g*1.158,2.50],[xa-.1,g*1.158,2.50],[xa-.1,g*1.150,2.56],[xb+.2,g*1.150,2.56]],[0,g,0],VT)
        # portes : baies noires pleine hauteur, montants clairs
        P_=[1.45,4.9] if not(av or ar) else ([3.2,6.9] if av else [L-3.2,L-6.9])
        for x in P_:
            w=.72;quad(G,[[x-w,g*1.212,.34],[x+w,g*1.212,.34],[x+w,g*1.185,2.36],[x-w,g*1.185,2.36]],[0,g,0],NO)
            for e in(-w,0,w):J.poutre([x+e,g*1.21,.34],[x+e,g*1.183,2.38],.04 if e else .02,.03,(.30,.31,.32) if e else (.10,.10,.10))
        if not leger:
            for x in np.arange(xb+.6,xa-.4,1.55):
                if min(abs(x-p) for p in P_)>.95:J.poutre([x,g*1.203,.96],[x,g*1.176,2.31],.07,.012,NO)
    nz=7 if leger else 14
    for bout,sg,x0 in((av,1,xa),(ar,-1,xb)): # nez arrondi, pare-brise très incliné
        if not bout:
            Q=[[x0,g*y,z] for g in(1,) for y,z in PR]+[[x0,-y,z] for y,z in PR[::-1]];V=np.array(Q);c=np.array([[x0,0,1.6]]);n=len(V);f=np.array([[n,i,(i+1)%n] for i in range(n)]);J.add(np.r_[V,c],np.r_[f,f[:,::-1]],(.05,.05,.052));continue
        zz=[.17,.42,.92,.96,1.5,2.05,2.42,2.62,2.80,3.04,3.12,3.13];xn=[NZ*.93,NZ,NZ*.985,NZ*.98,NZ*.86,NZ*.70,NZ*.575,NZ*.50,NZ*.42,NZ*.28,NZ*.12,0.];tt=[0,0,2,1,1,1,1,0,0,0,0];wy=np.interp(zz,[q[1] for q in PR],[q[0] for q in PR]);wy[-2]=.55;ph=np.linspace(0,np.pi/2,nz//2+1)
        X=np.array([[[x0+sg*xk*np.sin(p)**.82,w*np.cos(p)**.62 if p<1.5707 else 0.,z] for p in ph] for z,xk,w in zip(zz,xn,wy)])
        for g in(-1,1):
            Y=X*[1,g,1]
            for i,t in enumerate(tt):
                for j in range(len(ph)-1):Q=[Y[i,j],Y[i,j+1],Y[i+1,j+1],Y[i+1,j]];m=np.mean(Q,0)-[x0,0,1.5];quad(G if t==1 else J,Q,m*[1,1,.35],((.0118,)*3 if t==1 else NO) if t else BC)
            # feux : blancs à l'avant, rouges à l'arrière
            o=np.array([x0+sg*NZ*.80,g*.80,.70]);d=np.array([sg*.75,g*.62,0]);d/=np.linalg.norm(d);e=np.array([-d[1],d[0],0]);K.add([o+d*.075-e*.17-[0,0,.05],o+d*.075+e*.17-[0,0,.05],o+d*.075+e*.17+[0,0,.05],o+d*.075-e*.17+[0,0,.05]],[[0,1,2],[0,2,3],[0,2,1],[0,3,2]],(.95,.95,.90) if sg>0 else (.75,.03,.02))
    for x in([L*.52] if not(av or ar) else [L*.42 if av else L*.58]):J.bloc((x,0),(1,0),1.25,1.0,.06,.30,(.03,.03,.03)) # bogie
    J.bloc(((xa+xb)/2,0),(1,0),(xa-xb)/2-.1,1.0,.2,.3,(.03,.03,.03));J.bloc(((xa+xb)/2,0),(1,0),(xa-xb)/2*.8,.72,3.10,3.36,(.50,.51,.52))
    if not(av or ar): # pantographe
        a,b,c=[L*.3,0,3.36],[L*.75,0,4.35],[L*.38,0,5.42]
        for g in(-.35,.35):J.poutre([a[0],g,a[2]],[b[0],g*.4,b[2]],.05,.05,(.12,.12,.12));J.poutre([b[0],g*.4,b[2]],[c[0],g*.8,c[2]],.035,.035,(.12,.12,.12))
        J.poutre([c[0],-.75,c[2]+.05],[c[0],.75,c[2]+.05],.05,.04,(.10,.10,.10))
    return J,G,K
CAI=[(9.15,0,1),(5.0,0,0),(9.15,1,0)];JEU=.35 # de l'arrière vers l'avant
def soufflet(J,leger):
    n=2 if leger else 6
    for i in range(n):x=-JEU*.5+(i-(n-1)/2)*JEU/n;J.bloc((x,0),(1,0),JEU/n*.42,1.10-.03*(i%2),.36,2.96,(.035,.035,.038))
def rame(leger):
    out=[]
    for i,(L,a,b) in enumerate(CAI):
        J,G,K=caisse(L,a,b,leger)
        if i:soufflet(J,leger)
        out.append((L,J,G,K))
    return out
def a_quai(s,leger,centre=(36.,-245.)):
    """rame fixe à quai (carte seulement)"""
    l=LineString(S0.V[0]);d=l.project(Point(centre))-12.
    for L,J,G,K in rame(leger):
        a,b=[np.array(l.interpolate(v).coords[0]) for v in(d,d+L)];u=(b-a)/np.hypot(*(b-a));n=np.array([-u[1],u[0]]);za,zb=S0([a],-.01)[0],S0([b],-.01)[0]
        for D,m in((J,'mobilier'),(K,'mobilier'),(G,'sombre')):
            if not D.n:continue
            V=np.concatenate(D.V);W=np.c_[a+u*V[:,:1]+n*V[:,1:2],V[:,2]+za+(zb-za)*V[:,0]/L];F=np.concatenate(D.F)
            if m=='sombre':s.tri(m,W,F)
            else:s.add(m,W,F,None,np.concatenate(D.C))
        d+=L+JEU
def verres(dossier):
    p=dossier+'/tram.json';j=json.load(open(p));j['verres']=np.round(monde(np.array(VERRES).reshape(-1,3)),3).ravel().tolist();json.dump(j,open(p,'w'))
def monde(P):
    R=json.load(open('data/repere.json'));k,cg,sg=R['k'],np.cos(R['g']),np.sin(R['g']);return np.c_[((P[:,0]-50)*cg+(P[:,1]-742)*sg)*k,P[:,2]-R['alt'],-(-(P[:,0]-50)*sg+(P[:,1]-742)*cg)*k]
def exporte(dossier):
    """rame mobile de la visite : tram.bin + tram.json (repère monde)"""
    tf=monde;b=bytearray();j=dict(jeu=JEU,caisses=[],voies=[])
    for L,J,G,K in rame(False):
        c=dict(L=L)
        for n,D in(('corps',J),('vitre',G),('feux',K)):
            if not D.n:c[n]=[len(b),0];continue
            V=np.concatenate(D.V);F=np.concatenate(D.F);C=np.concatenate(D.C);P_=V[F].reshape(-1,3)[:,[0,2,1]]*[1,1,-1];c[n]=[len(b),len(P_)];b+=P_.astype('<f4').tobytes();b+=np.round(np.clip(C[F].reshape(-1,3),0,1)*255).astype('u1').tobytes();b+=b'\0'*(-len(b)%4)
        j['caisses'].append(c)
    for i,q in enumerate(S0.V):
        w=tf(np.c_[q,S0(q,-.01)]);l=LineString(q);j['voies'].append(dict(p=np.round(w,3).ravel().tolist(),arret=float(l.project(Point((36.,-245.) if i==0 else (36.,-242.)))+12.)))
    open(dossier+'/tram.bin','wb').write(bytes(b));json.dump(j,open(dossier+'/tram.json','w'));print('rame : %.2f Mo, %d triangles'%(len(b)/1e6,sum(c[n][1] for c in j['caisses'] for n in('corps','vitre','feux'))//3))
def place(s,vis,texte):
    leger=not vis;VG.VERTS.clear();degage(s);sols(s,leger);rails(s,leger);catenaire(s,leger);J=VG.Lot();E=np.array(S0.V[0]);i=np.argmin(np.hypot(*(E-[37,-245]).T));u=E[i+1]-E[i-1];u/=np.hypot(*u);n=np.array([-u[1],u[0]])
    for c,sg,L,t in(((37.,-236.9),-1,15.2,1),((37.2,-250.6),1,15.2,1),((63.5,-252.6),1,9.2,0)):abri_tram(J,s,c,u,n*sg,float(S0([c],.20 if t else .03)[0]),L,leger,texte if t else None)
    pavillon(s,J,-4.2,28.2,-282.3,-271.6,3.0,leger,((2,12.,19.5),(2,26.,30.)));pavillon(s,J,62.8,75.,-324.4,-313.2,3.1,leger,((2,2.,5.),));restaurant(s,J,leger);J.pose(s,'mobilier');plantes(s,leger)
    # garde-corps de l'escalier ouest
    K=VG.Lot();z0,z1=float(S0([[-42,-269]])[0]),float(S0([[-42,-268]])[0])+1.52
    for x in(-43.45,-40.65):
        P_=[(x,-270.6,z0),(x,-274.4,z1),(x,-281.,z1+.1)]
        for h in(.95,.5):
            for a,b in zip(P_[:-1],P_[1:]):K.poutre([a[0],a[1],a[2]+h],[b[0],b[1],b[2]+h],.045,.045,(.45,.46,.47))
        for t in np.linspace(0,1,3 if leger else 7):y=-270.6-t*10.4;z=np.interp(-y,[270.6,274.4,281.],[z0,z1,z1+.1]);K.poutre([x,y,z],[x,y,z+.95],.045,.045,(.45,.46,.47))
    K.pose(s,'mobilier')
    if leger:a_quai(s,True)
    else:exporte('../site/data/gare');verres('../site/data/gare')
    print('parvis :',{m:sum(len(q[1]) for q in s.m.get(m,[])) for m in(MA,'mobilier','sombre')})
