"""Passages sous la voie ferrée : tranchée creusée dans le terrain, culées, tabliers, poutres, colonnes, arche, garde-corps.
Tracés et limites de hauteur : OpenStreetMap ; niveaux : LiDAR HD (rue et plate-forme) ; bords relevés sur l'orthophoto IGN ;
aspect d'après des photos Panoramax (référence visuelle). Le LiDAR ne voit pas sous les tabliers : épaisseurs et intérieurs sont estimés."""
import pickle,os,numpy as np,shapely
from shapely.geometry import LineString,Polygon,Point,box
from shapely.ops import unary_union
OFF=dict(gare=(-50.,-742.),est=(734.,-350.),sudest=(734.,-1134.),lyon=(1518.,-350.),sudouest=(-834.,-834.),ile=(42.,742.),villeneuve=(-742.,734.),ligne=(734.,434.))
# g, d : bords gauche et droit de la rue (repère centre, même sens) ; T : tabliers (deux arêtes, chacune de gauche à droite) ; h : gabarit libre
P=[
 dict(n='avenue Monclar',s='gare',g=[(66.9,-1073.),(62.4,-1090.4),(51.8,-1116.3),(43.,-1139.),(40.2,-1146.)],d=[(51.6,-1073.),(44.6,-1091.),(33.,-1118.4),(22.9,-1142.4),(20.8,-1147.5)],zr=17.75,h=4.1,
  T=[((67.6,-1075.2),(49.6,-1075.6)),((60.8,-1097.4),(40.8,-1097.8)),((56.4,-1108.2),(36.,-1111.8)),((42.4,-1143.),(21.,-1146.4))],mur='pierre',col=(.47,7.,.42),aile=(5.,0,0,3.),ext=46.,trot=(1.7,1.9)),
 dict(n='avenue Saint-Ruf',s='gare',g=[(239.4,-1066.),(241.6,-1076.5),(245.2,-1089.2),(249.,-1101.)],d=[(228.4,-1066.),(230.6,-1077.1),(234.6,-1090.5),(238.2,-1101.)],zr=18.1,h=4.15,
  T=[((239.9,-1068.9),(228.7,-1069.3)),((248.4,-1097.6),(237.,-1099.))],mur='pierre',aile=(7.,3.,15.,4.),zmin=22.75,trot=(1.9,1.5)),
 dict(n='tunnel du Blanchissage',s='gare',g=[(-289.6,-1077.),(-289.2,-1110.),(-288.9,-1149.)],d=[(-300.4,-1077.),(-300.,-1110.),(-299.6,-1149.)],zr=17.4,h=4.2,
  T=[((-289.4,-1079.4),(-300.6,-1079.4)),((-288.7,-1146.9),(-299.8,-1145.4))],mur='beton',aile=(9.,9.,4.,4.),prof=(9.5,4.),zmin=22.6,ext=32.,trot=(1.3,1.3)),
 dict(n='avenue de Saint-Jean, ouest',s='est',g=[(1020.6,-604.9),(1032.3,-609.8),(1046.3,-616.6)],d=[(1018.7,-609.3),(1030.4,-614.3),(1044.2,-621.2)],zr=19.1,h=4.1,
  T=[((1025.6,-607.),(1023.5,-611.4)),((1031.2,-609.4),(1029.2,-613.8)),((1036.2,-611.7),(1034.1,-616.1)),((1042.4,-614.7),(1040.3,-619.2))],mur='pierre',aile=(5.,5.,5.,5.),zmin=23.6,trot=(0,0)),
 dict(n='avenue de Saint-Jean, est',s='est',g=[(1094.4,-644.2),(1107.,-651.1),(1125.6,-661.4)],d=[(1091.4,-649.6),(1104.,-656.5),(1122.7,-666.8)],zr=18.95,h=4.6,
  T=[((1098.9,-646.7),(1099.8,-654.2)),((1105.2,-650.1),(1106.,-657.6)),((1112.9,-654.4),(1113.7,-661.8)),((1117.9,-657.1),(1118.7,-664.6))],mur='beton',aile=(4.,4.,4.,4.),zmin=24.6,trot=(0,1.6)),
 dict(n='avenue Ferdinand Bec',s='est',g=[(1105.,-707.2),(1117.4,-702.9),(1130.5,-698.6)],d=[(1107.,-712.6),(1119.2,-708.4),(1132.3,-704.)],zr=19.2,h=4.9,
  T=[((1109.7,-705.6),(1111.1,-711.2)),((1115.9,-703.4),(1117.3,-709.)),((1122.1,-701.3),(1123.4,-707.)),((1126.6,-699.9),(1127.9,-705.5))],mur='beton',arche=(0,),aile=(8.,6.,3.,3.),zmin=24.4,aussi=('lyon',),trot=(1.3,0)),
]
def cote(A,e):
    """parallèle à l'axe, e mètres à gauche (négatif : à droite)"""
    A=np.array(A,float);d=np.gradient(A,axis=0);d/=np.hypot(*d.T)[:,None];return [tuple(q) for q in A+np.c_[-d[:,1],d[:,0]]*e]
def ajoute(n,s,arr,g=None,d=None,axe=None,l=None,**k):
    """arr : arêtes des tabliers, deux points chacune ; elles sont prolongées jusqu'aux deux rives. l : largeurs à gauche et à droite de l'axe.
    Fractions de largeur (piles, voûtes) : 0 rive droite, 1 rive gauche ; la clé est le numéro du tablier."""
    if axe:g,d=cote(axe,l[0]),cote(axe,-l[1])
    def coupe(e,L):
        a,b=np.array(e,float);u=(b-a)/np.hypot(*(b-a));q=LineString([a-u*25,b+u*25]).intersection(LineString(L));q=min(getattr(q,'geoms',[q]),key=lambda t:t.distance(Point((a+b)/2)));return (q.x,q.y)
    P.append(dict(n=n,s=s,g=g,d=d,T=[(coupe(e,g),coupe(e,d)) for e in arr],**k))
tous=lambda n,*q:{i:list(q) for i in range(n)}
ajoute("avenue de l'Arrousaire",'sudest',[((349,-1066.1),(363,-1066.1)),((360,-1087.2),(371.5,-1087.2))],g=[(354.2,-1055.),(361.2,-1066.),(371.,-1087.3),(374.6,-1094.)],d=[(343.6,-1055.),(350.2,-1066.),(360.9,-1087.3),(364.8,-1094.)],
  zr=18.,h=4.1,mur='pierre',aile=(4.,2.5,5.,4.),zmin=22.2,trot=(2.2,1.))
ajoute('avenue des Sources','sudest',[((559,-1039),(579,-1033.3)),((566.5,-1064.7),(588,-1062.2))],g=[(571.5,-1026.),(574.2,-1034.5),(583.6,-1062.5),(587.6,-1072.)],d=[(561.5,-1027.),(564.,-1037.5),(572.3,-1064.5),(575.8,-1074.)],
  zr=18.4,h=4.1,mur='pierre',aile=(4.,3.,4.,5.),zmin=22.4,trot=(1.9,1.5))
ajoute('avenue de la Trillade, nord','sudest',[((664.5,-999.5),(681.5,-992)),((673,-1007.6),(686.5,-1001))],axe=[(666,-987.5),(670,-992),(681.5,-1010),(686,-1016.5)],l=(3.7,4.9),zr=18.4,h=4.1,mur='pierre',aile=(5.,3.,3.,3.),zmin=22.4,trot=(.7,1.9))
ajoute('avenue de la Trillade, sud','sudest',[((698,-1039.6),(709,-1038.4)),((702.3,-1048.6),(714,-1047.2))],axe=[(696,-1031),(699.5,-1036),(709.5,-1052),(713,-1057)],l=(5.2,4.4),zr=18.4,h=4.1,mur='pierre',aile=(4.,3.,4.,4.),zmin=22.4,trot=(2.1,.9))
ajoute('avenue Pierre Semard, nord','sudest',[((771,-940.5),(789.5,-925.5)),((775.5,-947.5),(795.5,-933))],axe=[(768.8,-916),(780,-934),(792.2,-952.5)],l=(9.4,9.4),zr=18.7,h=4.,mur='pierre',aile=(3.,3.,3.,4.),zmin=22.4,trot=(2.5,1.2),piles={0:[(.468,.532)]},feux=(.25,.75))
ajoute('avenue Pierre Semard, sud','sudest',[((834.5,-1023),(859,-1019.7)),((836.5,-1032.7),(864,-1029.5))],axe=[(838.5,-1014.5),(842,-1019),(855,-1035),(860,-1041.5)],l=(8.,6.6),zr=18.8,h=4.,zt={0:23.95},mur='pierre',aile=(4.,3.,5.,4.),zmin=22.6,trot=(2.4,1.2))
ajoute('route de Montfavet','sudest',[((946.5,-758.5),(923,-794)),((956,-762),(929,-798.5))],axe=[(922,-775.9),(937.3,-780.8),(954,-786.1)],l=(13.6,12.),zr=19.2,h=4.,zt={0:23.95},mur='pierre',aile=(4.,4.,4.,4.),zmin=22.6,trot=(5.4,4.),
  piles={0:[(.165,.215),(.44,.498),(.72,.775)]},voutes={0:[(0.,.165,2.2),(.775,1.,1.7)]},feux=(.33,.61))
ajoute('avenue de la Folie','lyon',[((1147.3,-317.4),(1142.3,-331)),((1152.4,-319.2),(1148.4,-333.2)),((1157.6,-322),(1152.4,-334.6)),((1163.3,-323.3),(1158.6,-336.3)),((1172,-325.6),(1168.2,-338.6)),((1177.6,-327.4),(1173.6,-340.8))],
  axe=[(1136,-316),(1145,-319.2),(1163,-325.5),(1176,-330.1),(1185,-333.2)],l=(2.7,12.),zr=19.3,h=(5.1,6.9,3.95),mur='beton',aile=(3.,3.,3.,3.),zmin=23.,trot=(.5,0),blanc=1.9,
  piles={0:[(0,.155),(.375,.52)],1:[(0,.155),(.375,.55),(.96,1.)],2:[(0,.155),(.375,.52)]},voutes={0:[(.155,.375,1.2)],1:[(.155,.375,1.2),(.55,.96,3.2)],2:[(.155,.375,1.2)]},feux=(.76,))
ajoute('avenue du Cimetière','lyon',[((1169.2,-261),(1167,-266.6)),((1174.1,-262.8),(1172.2,-268.6)),((1177.7,-265.4),(1175.9,-271)),((1183.3,-266.8),(1181.4,-273.5)),((1190.2,-272.2),(1188.6,-277.5)),((1196,-273.7),(1194.2,-280))],
  axe=[(1160,-260.6),(1167.5,-263),(1175,-266.7),(1203,-280.6)],l=(2.9,3.2),zr=19.4,h=(4.8,6.4,3.75),mur='beton',aile=(3.,3.,3.,3.),zmin=23.,trot=(.6,.6),blanc=1.7,piles={1:[(0,.06),(.94,1.)]},voutes={1:[(.06,.94,3.2)]},feux=(.5,))
ajoute('traverse du Chemin de fer','lyon',[((1173.8,-247),(1172.8,-254)),((1203.6,-250),(1202.8,-258))],axe=[(1166,-250.2),(1172.4,-250.3),(1205,-254.3),(1210,-254.9)],l=(1.6,1.6),zr=19.3,h=3.3,mur='beton',aile=(2.,2.,2.,2.),zmin=22.,trot=(0,0),voutes={0:[(0,1.,1.5)]},feux=(.5,))
ajoute('route de Lyon','lyon',[((1233.8,-102),(1228.1,-115)),((1239.3,-101.6),(1234.2,-114.4)),((1240.5,-101.5),(1235.4,-114.2)),((1246.3,-101),(1241.6,-113.7)),((1251.9,-100.3),(1247.2,-113)),((1259.1,-99.6),(1253.9,-112.5))],
  axe=[(1222,-109.2),(1232,-107.5),(1266,-103.3),(1271,-102.8)],l=(5.1,7.1),zr=18.9,h=(6.5,6.5,4.35),mur='beton',aile=(4.,4.,3.,3.),zmin=23.,trot=(2.2,1.6),blanc=2.2)
ajoute('avenue Eisenhower','sudouest',[((-606,-1093.4),(-585,-1093.6)),((-619,-1132),(-593,-1130)),((-619.2,-1132.4),(-593,-1130.4)),((-625.4,-1147.9),(-594.6,-1141.3)),((-625.6,-1148.3),(-594.7,-1141.7)),((-630.6,-1157.8),(-597.2,-1150.4))],
  g=[(-582.5,-1083.),(-585.8,-1093.5),(-589.4,-1111.),(-592.9,-1131.),(-594.7,-1141.5),(-597.4,-1151.),(-598.6,-1154.5)],d=[(-602.2,-1083.),(-605.3,-1093.5),(-611.5,-1112.),(-618.5,-1131.),(-626.,-1148.2),(-630.8,-1158.),(-632.2,-1161.)],
  zr=17.6,h=(3.95,4.1,4.1),mur='pierre',aile=(4.,3.,3.,3.),zmin=21.8,trot=(2.2,2.),piles={0:[(0,.32),(.60,.655)]},voutes={0:[(.32,.60,1.6)]},col=(.42,7.,.42),cold=(1,2),colf=.63,zt={2:22.6},viaduc=(((-625.6,-1148.3),(-594.7,-1141.7)),((-629.4,-1155.6),(-596.6,-1148.2)),27.35,1.5),feux=(.46,.84))
ajoute('boulevard du Quai Saint-Lazare','ligne',[((769.6,147.5),(771.4,153.)),((803.6,151.),(802.,157.))],axe=[(738,162.6),(745,159.9),(757,155.1),(768,150.9),(775,149.4),(783,149.3),(806,155.2),(830,163.2),(851,168.7)],l=(2.6,2.2),
  zr=17.8,niv=[(738,18.5),(744,18.05),(752,17.45),(759,16.9),(766,16.42),(775,16.12),(797,16.0),(805,16.12),(813,16.6),(821,17.2),(828,17.9),(836,18.5),(844,19.02),(851,19.55)],plat=3.5,h=2.95,zt={0:19.66},mur='beton',aile=(1.2,1.2,1.2,1.2),zmin=19.,trot=(.45,.45),feux=(.5,)) # trémie : bords et niveaux LiDAR HD, gabarit OpenStreetMap
BETON,PIERRE=(.66,.635,.58),(.86,.80,.69)
def pas(L,p):n=max(1,int(np.ceil(L.length/p)));return np.array([L.interpolate(t,normalized=True).coords[0] for t in np.linspace(0,1,n+1)])
class Rue:
    """couloir réglé : deux rives, abscisse s de 0 à 1"""
    def __init__(o,q,sect=None):
        ox,oy=OFF[sect or q['s']];o.q=q;f=lambda c:np.array(c,float)-[ox,oy];o.G,o.D=LineString(f(q['g'])),LineString(f(q['d']));o.L=(o.G.length+o.D.length)/2;o.T=[f(t) for t in q['T']]
        n=max(8,int(o.L/1.2));o.S=np.linspace(0,1,n+1);o.g,o.d=(np.array([l.interpolate(s,normalized=True).coords[0] for s in o.S]) for l in(o.G,o.D));o.poly=Polygon(np.r_[o.g,o.d[::-1]]).buffer(0);o.m=(o.g+o.d)/2;o.A=LineString(o.m);o.w=np.hypot(*(o.g-o.d).T)
        w=(o.g-o.d)/o.w[:,None];o.nw=w # vers la rive gauche
        o.K=[(o.A.project(Point(t[0])),o.A.project(Point(t[1]))) for t in o.T]
    def s_(o,p):return np.array([o.A.project(Point(*c)) for c in np.atleast_2d(p)])/o.A.length
    def at(o,s):return np.c_[np.interp(s,o.S,o.m[:,0]),np.interp(s,o.S,o.m[:,1])]
def niveaux(q,v,o=None):
    """niveau de la chaussée le long de l'axe, lu là où le LiDAR la voit"""
    from scipy.spatial import cKDTree
    o=o or Rue(q)
    if 'niv' in q:n=np.array(q['niv'],float);n=n[np.argsort(n[:,0])];return np.interp(o.m[:,0]+OFF[q['s']][0],n[:,0],n[:,1]) # relevé à la main dans le nuage LiDAR
    t=cKDTree(v[:,:2]);z=np.array([np.median(v[i,2]) if len(i:=t.query_ball_point(c,2.2)) else np.nan for c in o.m]);k=np.isfinite(z)&(np.abs(z-q['zr'])<q.get('tol',.75))
    if k.sum()<2:return np.full(len(o.S),q['zr'])
    z=np.interp(o.S,o.S[k],z[k]);z=np.r_[[z[0]]*3,z,[z[-1]]*3];return np.convolve(z,np.ones(7)/7,'valid')
def creuse(T,sect):
    """retire du terrain ce qui bouche les rues sous les voies"""
    from verger import triangles
    if T.get('passages') is not None:return T
    v0=T['v'].astype(float).copy();T['passages']={}
    for q in P:
        if sect not in(q['s'],*q.get('aussi',())):continue
        o=Rue(q,sect);N=niveaux(q,v0,o);T['passages'][q['n']]=N;v=T['v'].astype(float);f=np.asarray(T['f']);Z=o.poly.buffer(.02,join_style='mitre');shapely.prepare(Z)
        if q.get('plat'): # le modèle de terrain étale les murs verticaux en talus : le sol voisin reste de plain-pied
            pt=shapely.points(v[:,:2]);w=np.where((shapely.distance(o.poly,pt)<q['plat']))[0];s_=shapely.line_locate_point(o.A,pt[w])/o.A.length;c_=o.at(s_);nw_=np.c_[np.interp(s_,o.S,o.nw[:,0]),np.interp(s_,o.S,o.nw[:,1])];sg_=np.sign(np.einsum('ij,ij->i',v[w,:2]-c_,nw_));from scipy.spatial import cKDTree;kd=cKDTree(v0[:,:2]);la_=np.interp(s_,o.S,o.w)/2;R_=np.stack([v0[kd.query(c_+nw_*(sg_*(la_+e))[:,None])[1],2] for e in(3.,4.,5.)]);v[w,2]=np.maximum(v[w,2],np.median(R_,0))
        lim=[*range(0,len(o.S)-1,2),len(o.S)-1];TRN=[Polygon(np.r_[o.g[a:b+1]+o.nw[a:b+1]*.02,(o.d[a:b+1]-o.nw[a:b+1]*.02)[::-1]]).buffer(0) for a,b in zip(lim[:-1],lim[1:])];TRN+=[h_ for h_ in [Z.difference(unary_union(TRN))] if h_.area>1e-6]
        t3=shapely.polygons(v[f][:,:,:2]);tou=shapely.intersects(Z,t3);nv,nf,n=[v],[f[~tou]],len(v)
        def bas(p,ori):s=shapely.line_locate_point(o.A,shapely.points(p));z=np.interp(s/o.A.length,o.S,N)-(0. if 'Ruf' in q['n'] else .2);k=np.clip(np.minimum(s,o.A.length-s)/2.6,0,1);return np.where(ori>z,z*k+ori*(1-k),ori*(1-k)+z*k)
        for t in np.where(tou)[0]:
            c=v[f[t]];co=np.linalg.lstsq(np.c_[c[:,:2],np.ones(3)],c[:,2],rcond=None)[0];pl=lambda p:np.clip(np.c_[p,np.ones(len(p))]@co,c[:,2].min(),c[:,2].max())
            for g,b in [(t3[t].difference(Z),0)]+[(h_,1) for h_ in ([shapely.intersection(t3[t],y) for y in TRN if y.intersects(t3[t])] if t3[t].area>1.5 else [t3[t].intersection(Z)])]:
                for A in triangles(g):
                    a2=(A[1,0]-A[0,0])*(A[2,1]-A[0,1])-(A[1,1]-A[0,1])*(A[2,0]-A[0,0])
                    if abs(a2)<2e-5:continue
                    A=A if a2>0 else A[::-1];nv.append(np.c_[A,bas(A,pl(A)) if b else pl(A)]);nf.append(np.arange(n,n+3)[None]);n+=3
        V,F=np.concatenate(nv),np.concatenate(nf);us=np.unique(F);mp=np.full(len(V),-1);mp[us]=np.arange(len(us));T['v'],T['f']=V[us].astype(T['v'].dtype),mp[F].astype(f.dtype);print('%-28s %d facettes recoupées, chaussée %.2f à %.2f'%(q['n'],tou.sum(),N.min(),N.max()))
    return T
def face(s,mat,a,b,z0,z1,trous,vers,coul,u0=0.):
    """mur vertical a->b, bas z0 et haut z1 (fonctions de l'abscisse), percé ; tourné vers le point vers"""
    from verger import triangles
    a,b=np.array(a,float),np.array(b,float);L=np.hypot(*(b-a))
    if L<.05:return
    d=(b-a)/L;X=np.linspace(0,L,max(2,int(L/1.5)+1));Q=Polygon(np.r_[np.c_[X,[z0(x) for x in X]],np.c_[X,[z1(x) for x in X]][::-1]]).buffer(0)
    for t in trous:Q=Q.difference(t)
    n=np.array([d[1],-d[0]]);sg=n@(np.array(vers)-(a+b)/2)>0
    for A in triangles(Q):
        V=np.c_[a+A[:,:1]*d,A[:,1]];w=np.cross(V[1]-V[0],V[2]-V[0])[:2]@n>0;V=V if w==sg else V[::-1];A=A if w==sg else A[::-1];s.add(mat,V,[[0,1,2]],np.c_[A[:,0]+u0,A[:,1]]/2.2,np.repeat([coul],3,0))
def garde(J,p,q,z0,z1,leger):
    """garde-corps métallique"""
    p,q=np.array(p,float),np.array(q,float);L=np.hypot(*(q-p));c=(.10,.105,.10);n=max(1,int(L/(3. if leger else 1.6)));f=lambda t:[*(p+(q-p)*t)];z=lambda t:z0+(z1-z0)*t
    for h,e in((1.05,.05),(.55,.03)):J.poutre([*f(0),z(0)+h],[*f(1),z(1)+h],e,e,c)
    for t in np.linspace(0,1,n+1):J.poutre([*f(t),z(t)-.05],[*f(t),z(t)+1.05],.045,.045,c)
def place(s,sect,sol,leger=False):
    import verger as VG
    T=pickle.load(open('data/terrain.pkl','rb'))
    if T.get('passages') is None:return
    v=T['v'].astype(float);mnt=np.load('data/mnt.npy') if os.path.exists('data/mnt.npy') else None
    def alt(x,y):
        """plate-forme : raster LiDAR à 1 m, valable aussi hors du secteur"""
        i,j=int(np.clip(y+462,0,mnt.shape[0]-1)),int(np.clip(x+472,0,mnt.shape[1]-1));return float(mnt[i,j])
    for q in P:
        if q['s']!=sect:continue
        o=Rue(q);N=T['passages'][q['n']];J=VG.Lot();zmin=q.get('zmin',22.3);pie=q['mur']=='pierre';MA,CO=('rempart2' if False else 'taille',PIERRE) if pie else ('enduit',BETON);k=len(o.S);zs=lambda t:np.interp(t,o.S,N);HL=[q['h'][i] if isinstance(q['h'],tuple) else q['h'] for i in range(len(o.T)//2)]
        # niveau de la plate-forme de part et d'autre, lissé
        from scipy.ndimage import median_filter,gaussian_filter1d as gf
        def rive(b,sg):
            z=np.array([np.median([alt(*(b[i]+sg*o.nw[i]*e)) for e in((3.,4.,5.) if q.get('plat') else (1.5,2.5,3.5))]) for i in range(k)]);return gf(median_filter(z,9,mode='nearest'),1.5,mode='nearest') if q.get('plat') else z
        zg,zd=rive(o.g,1),rive(o.d,-1);K=np.array(o.K).mean(1)/o.A.length;cou=np.zeros(k,int)
        for a in range(0,len(K),2):cou[(o.S>=K[a]-1e-6)&(o.S<=K[a+1]+1e-6)]=a//2+1
        TZ={} # niveau de chaque tablier : médiane mobile des deux rives, là où la plate-forme existe
        from scipy.ndimage import median_filter,gaussian_filter1d as gf
        for a in range(0,len(K),2):
            m=cou==a//2+1;zz=[]
            for z in(zg,zd):
                y=np.where(z[m]<zmin,np.nan,z[m]);ok=np.isfinite(y)
                y=np.interp(np.arange(len(y)),np.where(ok)[0],y[ok]) if ok.any() else None;zz.append(y)
            zz=[y if y is not None else zz[1-i] if zz[1-i] is not None else np.zeros(int(m.sum())) if a//2 in q.get('zt',{}) else None for i,y in enumerate(zz)];assert zz[0] is not None,q['n'];zz=[gf(median_filter(y,5,mode='nearest'),1.2,mode='nearest') for y in zz];TZ[a//2]=[(lambda y,x:(lambda t:float(np.interp(t,x,y))))(y if a//2 not in q.get('zt',{}) else y*0+q['zt'][a//2],o.S[m]) for y in zz]
        # sol de la rue : chaussée et trottoirs (le tramway garde le sien)
        zone=None
        if sect=='gare':
            import esplanade as ESP
            if ESP.S0 is not None:zone=ESP.S0.zone
        om=np.where(cou>0,.62,.95);tg,td=q['trot'];Wc=[(('d',0),('d',td),0,1),(('d',td),('g',tg),0,0),(('g',tg),('g',0),0,1)]
        for i in range(k-1):
            for a,b,_,tr in Wc:
                if tr and max(a[1],b[1])<.01:continue
                xa=lambda j,u:o.d[j]+o.nw[j]*u[1] if u[0]=='d' else o.g[j]-o.nw[j]*u[1]
                h=.15 if tr else .02;Q=np.array([[*xa(i,a),N[i]+h],[*xa(i+1,a),N[i+1]+h],[*xa(i+1,b),N[i+1]+h],[*xa(i,b),N[i]+h]]);pl=Polygon(Q[:,:2]).buffer(0)
                if zone is not None and pl.intersection(zone).area>.02*pl.area:continue
                if np.cross(Q[1]-Q[0],Q[2]-Q[0])[2]<0:Q=Q[::-1]
                c=np.array((.60,.57,.51) if tr else (.235,.232,.228))*(om[i]+om[i+1])/2;s.add('trottoir',Q,[[0,1,2],[0,2,3]],None,np.repeat([c],4,0))
                if tr:
                    e=b if b[0]=='d' else a;B=np.array([[*xa(i,e),N[i]],[*xa(i+1,e),N[i+1]],[*xa(i+1,e),N[i+1]+h],[*xa(i,e),N[i]+h]]);nn=np.cross(B[1]-B[0],B[2]-B[0])[:2];B=B if nn@(o.m[i]-B[0,:2])>0 else B[::-1];s.add('trottoir',B,[[0,1,2],[0,2,3]],None,np.repeat([np.array((.62,.60,.56))*om[i]],4,0))
        # culées et murs de tranchée
        for b,sg,z,iz in((o.g,1,zg,0),(o.d,-1,zd,1)):
            H=np.array([9. if cou[j] else max(z[j],-9. if q.get('plat') else alt(*(b[j]+sg*o.nw[j]*.8)))-N[j] for j in range(k)]);garde_=np.maximum(H[:-1],H[1:])>=.3
            for i in range(k-1): # une suite de tronçons bas qui ne mène à aucun mur est retirée
                if garde_[i] and (i==0 or not garde_[i-1]):
                    j=i
                    while j<k-1 and garde_[j]:j+=1
                    if H[i:j+1].max()<1.2:garde_[i:j]=False
            for i in range(k-1):
                h=[]
                for j in(i,i+1):h.append(TZ[cou[j]-1][iz](o.S[j]) if cou[j] else max(z[j]+(.12 if q.get('plat') else 0),-9. if q.get('plat') else alt(*(b[j]+sg*o.nw[j]*.8))))
                if not garde_[i]:continue
                u=o.S[i]*o.L;om_=.60 if cou[i] and cou[i+1] else .98;lh=(lambda h:lambda x:h[0]+(h[1]-h[0])*x/max(1e-6,np.hypot(*(b[i+1]-b[i]))))(h);bl=q.get('blanc',0) if min(h)-N[i]>3.4 else 0
                if bl:face(s,MA,b[i],b[i+1],lambda x:N[i]-.4,lambda x:N[i]+bl,[],o.m[i],tuple(np.array((.86,.85,.81))*om_),u)
                face(s,MA,b[i],b[i+1],(lambda x:N[i]+bl) if bl else (lambda x:N[i]-.4),lh,[],o.m[i],tuple(np.array(CO)*om_),u)
                if not(cou[i] and cou[i+1]):J.poutre([*(b[i]+sg*o.nw[i]*.12),h[0]+.05],[*(b[i+1]+sg*o.nw[i+1]*.12),h[1]+.05],.42,.14,(.42,.39,.33))
        # tabliers
        for a in range(0,len(o.T),2):
            t0,t1=o.T[a],o.T[a+1];ar=a//2 in q.get('arche',());al=q['aile'];eg0,ed0=(al[0],al[1]) if a==0 else (.7,.7);eg1,ed1=(al[2],al[3]) if a==len(o.T)-2 else (.7,.7);FZ=TZ[a//2]
            def bord(t,eg,ed):
                u=(t[0]-t[1])/np.hypot(*(t[0]-t[1]));return t[1]-u*ed,t[1],t[0],t[0]+u*eg
            B0,B1=bord(t0,eg0,ed0),bord(t1,eg1,ed1);S0_,S1_=o.s_(np.mean(t0,0))[0],o.s_(np.mean(t1,0))[0];zt=lambda S,x:FZ[1](S)*(1-x)+FZ[0](S)*x # x : 0 rive droite, 1 rive gauche
            n=max(2,int((S1_-S0_)*o.L/2.5)+1);m=8;R=np.zeros((n+1,m+1,3));X=np.r_[-.0,np.linspace(0,1,m-1),1.]
            for i in range(n+1):
                f=i/n;S=S0_+(S1_-S0_)*f;c=o.at(S)[0];ga=np.array(o.G.interpolate(S,normalized=True).coords[0]);da=np.array(o.D.interpolate(S,normalized=True).coords[0])
                if i==0:da,ga=B0[1],B0[2]
                if i==n:da,ga=B1[1],B1[2]
                u=(ga-da)/np.hypot(*(ga-da));pr=q.get('prof',(3.5,3.5));lt=(S1_-S0_)*o.L;fo=float(np.clip(1-(f*lt-pr[0])/2.5,0,1)) if a==0 else 0.;fi_=float(np.clip(1-((1-f)*lt-pr[1])/2.5,0,1)) if a==len(o.T)-2 else 0.;fo=max(fo,i==0);fi_=max(fi_,i==n);wg=max(.5,eg0*fo,eg1*fi_);wd=max(.5,ed0*fo,ed1*fi_)
                for j in range(m+1):
                    x=np.clip((j-1)/(m-2),0,1);p=da+(ga-da)*x-(u*wd if j==0 else 0)+(u*wg if j==m else 0);R[i,j]=[*p,zt(S,x)+.03-(.05 if j in(0,m) else 0)]
            g=np.arange((n+1)*(m+1)).reshape(n+1,m+1);A,B,C,D=g[:-1,:-1].ravel(),g[1:,:-1].ravel(),g[1:,1:].ravel(),g[:-1,1:].ravel();F=np.r_[np.c_[A,B,C],np.c_[A,C,D]];V=R.reshape(-1,3);nz=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]])[:,2];F[nz<0]=F[nz<0][:,::-1];s.add('sol',V,F)
            zsou=lambda S:zs(S)+HL[a//2]
            # rives : bandeau au-dessus de la rue, mur de tête de chaque côté
            for bo,S,de,exg,exd in((B0,S0_,-1,eg0,ed0),(B1,S1_,1,eg1,ed1)):
                p,r=bo[0],bo[3];L=np.hypot(*(r-p));w=np.hypot(*(bo[2]-bo[1]));x0=np.hypot(*(bo[1]-p));ax=(o.at(min(1,S+.02))[0]-o.at(max(0,S-.02))[0])*de;vers=(p+r)/2+ax*9;top=lambda x:zt(S,np.clip((x-x0)/w,0,1))+.05;zr=zs(S)
                if ar:
                    cx=x0+w/2;ra=w/2-.25;zc=zr+3.3;th=np.linspace(0,np.pi,15);T_=Polygon(np.r_[[[cx+ra,zr-1]],np.c_[cx+ra*np.cos(th),zc+ra*np.sin(th)],[[cx-ra,zr-1]]])
                else:T_=box(x0,zr-1,x0+w,zsou(S))
                def pied(x):c=p+(r-p)*x/L+ax/np.hypot(*ax)*.5;return min(top(x)-.05,min(zr-.4 if x0-.01<=x<=x0+w+.01 else 99,alt(*c)-.5))
                if exg+exd>2:
                    D_=np.linspace(0,L,max(2,int(L/1.)+1));face(s,MA,p,r,pied,top,[T_],vers,tuple(np.array(CO)*.98))
                else:face(s,MA,p,r,(lambda x:zr-.4) if ar else (lambda x:zsou(S)-.02),top,[T_] if ar else [],vers,tuple(np.array(CO)*(.98 if ar else .80)))
                n_=ax/np.hypot(*ax);J.poutre([*(p+n_*.12),top(0)+.02],[*(r+n_*.12),top(L)+.02],.5,.22,(.45,.42,.36) if pie else (.44,.43,.40));garde(J,p,r,top(0)+.1,top(L)+.1,leger)
            # dessous
            SS=np.linspace(S0_,S1_,max(2,int((S1_-S0_)*o.L/(3. if leger else 1.15))+1));rivs=lambda S:(np.array(o.D.interpolate(S,normalized=True).coords[0]),np.array(o.G.interpolate(S,normalized=True).coords[0]))
            def tr(f):
                """travers biais : interpole entre les deux arêtes"""
                a_,b_=t0[1]*(1-f)+t1[1]*f,t0[0]*(1-f)+t1[0]*f;S=S0_+(S1_-S0_)*f;d_,g_=rivs(S);u=(b_-a_);k0=lambda l,c:np.array(l.interpolate(l.project(Point(c))).coords[0]);return k0(o.D,a_),k0(o.G,b_),S
            Fs=np.linspace(0,1,len(SS));TR=[tr(f) for f in Fs]
            if ar:
                th=np.linspace(0,np.pi,15)
                for (d0,g0,Sa),(d1,g1,Sb) in zip(TR[:-1],TR[1:]):
                    def sec(d_,g_,S):c=(d_+g_)/2;w=np.hypot(*(g_-d_));u=(g_-d_)/w;ra=w/2-.25;zr=zs(S);return [np.r_[c+u*ra*x,z] for x,z in [(1,zr-.3)]+[(np.cos(t),zr+3.3+ra*np.sin(t)) for t in th]+[(-1,zr-.3)]]
                    A0,A1=sec(d0,g0,Sa),sec(d1,g1,Sb);ce=np.array([*((d0+g0)/2),zs(Sa)+2.6])
                    for i in range(len(A0)-1):Q=np.array([A0[i],A0[i+1],A1[i+1],A1[i]]);nn=np.cross(Q[1]-Q[0],Q[2]-Q[0]);Q=Q if nn@(ce-Q.mean(0))>0 else Q[::-1];s.quad(MA,Q,None,np.repeat([tuple(np.array(CO)*.62)],4,0))
            else:
                for (d0,g0,Sa),(d1,g1,Sb) in zip(TR[:-1],TR[1:]):
                    Q=np.array([[*d0,zsou(Sa)+.38],[*g0,zsou(Sa)+.38],[*g1,zsou(Sb)+.38],[*d1,zsou(Sb)+.38]]);Q=Q if np.cross(Q[1]-Q[0],Q[2]-Q[0])[2]<0 else Q[::-1];s.quad('enduit',Q,None,np.repeat([(.27,.262,.245)],4,0))
                for i,(d_,g_,S) in enumerate(TR):J.poutre([*d_,zsou(S)+.2],[*g_,zsou(S)+.2],.34,.42,(.115,.110,.10) if i%2 else (.13,.125,.115))
            kd=a//2;mel=lambda d_,g_,f:d_*(1-f)+g_*f;fin=((TR[0],-1),(TR[-1],1));axe_=lambda S,de:(lambda v_:v_/np.hypot(*v_))((o.at(min(1,S+.02))[0]-o.at(max(0,S-.02))[0])*de)
            for f0,f1 in q.get('piles',{}).get(kd,()):
                for (d0,g0,Sa),(d1,g1,Sb) in zip(TR[:-1],TR[1:]):
                    for f_,sg in((f0,-1),(f1,1)):
                        if f_<.001 or f_>.999:continue
                        a_,b_=mel(d0,g0,f_),mel(d1,g1,f_);l_=max(1e-6,np.hypot(*(b_-a_)));zb=lambda x:zs(Sa)-.3+(zs(Sb)-zs(Sa))*x/l_;vers=(a_+b_)/2+(g0-d0)*sg;bl=q.get('blanc',0)
                        if bl:face(s,MA,a_,b_,zb,lambda x:zb(x)+.3+bl,[],vers,(.56,.55,.53),Sa*o.L)
                        face(s,MA,a_,b_,(lambda x:zb(x)+.3+bl) if bl else zb,lambda x:zb(x)+.3+HL[kd]+.36,[],vers,tuple(np.array(CO)*.64),Sa*o.L)
                for (d_,g_,S),de in fin:
                    n_=axe_(S,de);a_,b_=mel(d_,g_,f0),mel(d_,g_,f1);face(s,MA,a_,b_,lambda x:zs(S)-.3,lambda x:zsou(S)+.02,[],(a_+b_)/2+n_*5,tuple(np.array(CO)*.96));u=(b_-a_)/np.hypot(*(b_-a_))
                    if pie and np.hypot(*(b_-a_))<3:J.poutre([*(a_-u*.12+n_*.05),zsou(S)-.16],[*(b_+u*.12+n_*.05),zsou(S)-.16],.34,.3,(.50,.47,.41))
            for f0,f1,zn in q.get('voutes',{}).get(kd,()):
                th=np.linspace(0,np.pi,11 if leger else 19)
                def sec(d_,g_,S):a_,b_=mel(d_,g_,f0),mel(d_,g_,f1);c=(a_+b_)/2;w=np.hypot(*(b_-a_));u=(b_-a_)/w;zr=zs(S);fl=min(1.,(HL[kd]-.12-zn)/(w/2));return [np.r_[c+u*w/2*x,z] for x,z in [(1,zr-.3)]+[(np.cos(t),zr+zn+w/2*fl*np.sin(t)) for t in th]+[(-1,zr-.3)]],np.array([*c,zr+zn*.8])
                for (d0,g0,Sa),(d1,g1,Sb) in zip(TR[:-1],TR[1:]):
                    (A0,ce),(A1,_)=sec(d0,g0,Sa),sec(d1,g1,Sb);cu=0.
                    for i in range(len(A0)-1):
                        l_=np.linalg.norm(A0[i+1]-A0[i]);Q=np.array([A0[i],A0[i+1],A1[i+1],A1[i]]);uv=np.array([[Sa*o.L,cu],[Sa*o.L,cu+l_],[Sb*o.L,cu+l_],[Sb*o.L,cu]])/2.2;cu+=l_
                        if np.cross(Q[1]-Q[0],Q[2]-Q[0])@(ce-Q.mean(0))<0:Q,uv=Q[::-1],uv[::-1]
                        s.quad(MA,Q,uv,np.repeat([tuple(np.array(CO)*(.66 if 0<i<len(A0)-2 else .60))],4,0))
                for (d_,g_,S),de in fin:
                    a_,b_=mel(d_,g_,f0),mel(d_,g_,f1);w=np.hypot(*(b_-a_));zr=zs(S);fl=min(1.,(HL[kd]-.12-zn)/(w/2));T_=Polygon(np.r_[[[w,zr-1]],np.c_[w/2+w/2*np.cos(th),zr+zn+w/2*fl*np.sin(th)],[[0,zr-1]]]).buffer(0);n_=axe_(S,de);face(s,MA,a_,b_,lambda x:zr-.3,lambda x:zsou(S)+.02,[T_],(a_+b_)/2+n_*5,tuple(np.array(CO)*.96))
                    if pie or w>4: # rouleau de claveaux, léger relief
                        for t0_,t1_ in zip(th[:-1],th[1:]):f_=lambda t:[*(a_+(b_-a_)*(.5+(.5+.17/w)*np.cos(t))+n_*.03),zr+zn+(w/2*fl+.17)*np.sin(t)];J.poutre(f_(t0_),f_(t1_),.12,.34,(.52,.49,.43) if pie else (.47,.46,.43))
        if q.get('viaduc'): # tablier supérieur, au-dessus du premier niveau
            e0,e1,zv,ep=q['viaduc'];L_=[np.array(e,float)-OFF[q['s']] for e in(e0,e1)];L_=[(lambda u,e:np.array([e[0]-u*3.,e[1]+u*3.]))((e[1]-e[0])/np.hypot(*(e[1]-e[0])),e) for e in L_];Q=np.array([L_[0][0],L_[0][1],L_[1][1],L_[1][0]]);ce=Q.mean(0)
            for z,sg in((zv,1),(zv-ep,-1)):
                A=np.c_[Q,np.full(4,z)];A=A if np.cross(A[1]-A[0],A[2]-A[0])[2]*sg>0 else A[::-1];s.quad('sol' if sg>0 else 'enduit',A,None,np.repeat([(.45,.44,.41) if sg<0 else (1.,1.,1.)],4,0))
            for i in(0,2):a_,b_=Q[i],Q[(i+1)%4];n_=(a_+b_)/2-ce;n_/=np.hypot(*n_);face(s,'enduit',a_,b_,lambda x:zv-ep,lambda x:zv+.25,[],(a_+b_)/2+n_*9,tuple(np.array(BETON)*1.02));J.poutre([*a_,zv+.3],[*b_,zv+.3],.45,.14,(.50,.49,.46));garde(J,a_,b_,zv+.36,zv+.36,leger)
            for x in(.12,.5,.88):
                for e in(.25,.75):c=(L_[0][0]*(1-x)+L_[0][1]*x)*(1-e)+(L_[1][0]*(1-x)+L_[1][1]*x)*e;J.rev(c,[(.45,22.5),(.45,zv-ep-.5),(.7,zv-ep-.1),(1e-3,zv-ep)],8 if leger else 16,(.50,.49,.46))
        # luminaires sous les tabliers (disposition supposée)
        if q['n'] in FEUX_:
            for x,y,z in feux(q,o,N):
                S=o.s_((x,y))[0];u=o.nw[int(np.clip(round(S*(k-1)),0,k-1))];a_=np.array([-u[1],u[0]]);J.poutre([*(np.array([x,y])-a_*.45),z],[*(np.array([x,y])+a_*.45),z],.2,.12,(.80,.76,.66))
        # colonnes entre les deux chaussées, chevêtre continu
        if q.get('col'):
            r_,pa,_=q['col'];f=.5;L_=o.A.length;x=6.;pr=None
            while x<L_-5:
                S=x/L_;c=np.array(o.at(S)[0]) if 'colf' not in q else np.array(o.D.interpolate(S,normalized=True).coords[0])*(1-q['colf'])+np.array(o.G.interpolate(S,normalized=True).coords[0])*q['colf']
                dq=[a//2 for a in range(0,len(o.K),2) if min(o.K[a])-.2<=x<=max(o.K[a+1])+.2 and a//2 in q.get('cold',range(9))];dans=len(dq)>0
                if dans:
                    z=zs(S);zt_=z+HL[dq[0]];J.rev(c,[(r_+.12,z-.1),(r_+.12,z+.22),(r_,z+.24),(r_,zt_-1.05),(r_+.32,zt_-.98),(r_+.32,zt_-.42),(1e-3,zt_-.42)],8 if leger else 18,(.40,.38,.33))
                    if pr is not None:J.poutre([*pr[0],pr[1]-.22],[*c,zt_-.22],.8,.46,(.26,.25,.22))
                    pr=(c,zt_)
                else:pr=None
                x+=pa
        J.pose(s,'mobilier')
        if q.get('ext'):dehors(s,q,o,N,alt,zone)
        print('passage %-28s largeur %.1f m, plate-forme %.1f / %.1f m, chaussée %.2f'%(q['n'],o.w.mean(),max(zg.max(),zd.max()),np.median(np.r_[zg,zd]),N.mean()))
FEUX_={q['n'] for q in P}
def feux(q,o,N):
    """deux files (une si la rue fait moins de 7 m), un luminaire tous les 9 m environ sous chaque tablier ; repère du secteur"""
    r=[];K=np.array(o.K).mean(1);cote=q['feux'] if 'feux' in q else (.5,) if o.w.mean()<7 else (.16,.84)
    for a in range(0,len(K),2):
        n=max(1,int(round((K[a+1]-K[a])/9)))
        for i in range(n):
            S=(K[a]+(K[a+1]-K[a])*(i+.5)/n)/o.A.length;g,d=[np.array(l.interpolate(S,normalized=True).coords[0]) for l in(o.G,o.D)];h=(q['h'][a//2] if isinstance(q['h'],tuple) else q['h'])-.12
            for f in cote:
                e=abs(f-.5)*2*(o.w.mean()/2-.25);hh=3.3+np.sqrt(max(0,(o.w.mean()/2-.25)**2-e**2))-.12 if a//2 in q.get('arche',()) else h
                r.append((*(d+(g-d)*f),float(np.interp(S,o.S,N))+hh))
    return r
def sans_arbres(A,sect):
    """écarte les arbres dont le pied tombe dans une rue creusée ou sur un tablier"""
    Z=unary_union([Rue(q,sect).poly.buffer(1.6) for q in P if sect in(q['s'],*q.get('aussi',()))]);k=~shapely.contains(Z,shapely.points(A[:,:2]));print('arbres retirés des passages',(~k).sum());return A[k]
def sans_mobilier(I,sect):
    """retire bancs, bornes, lampadaires… tombés dans une rue sous les voies"""
    Z=unary_union([Rue(q,sect).poly.buffer(.6) for q in P if sect in(q['s'],*q.get('aussi',()))]);shapely.prepare(Z);n=sum(map(len,I.values()));I={k:[q for q in v if not Z.contains(Point(q[0],q[1]))] for k,v in I.items()};print('mobilier retiré des passages',n-sum(map(len,I.values())));return I
def sans_voirie(M,sect):
    """retire bordures et trottoirs calculés sur le terrain : le passage pose les siens"""
    Z=unary_union([Rue(q,sect).poly.buffer(.15) for q in P if sect in(q['s'],*q.get('aussi',()))]);shapely.prepare(Z)
    for m,V,F,C in M:
        V,F=np.asarray(V),np.asarray(F);c=V[F][:,:,:2].mean(1);k=~shapely.contains(Z,shapely.points(c))
        if k.any():yield m,V,F[k],C
def zone(q):
    """emprise (repère centre) où le pont simplifié du décor lointain laisse la place au pont modelé"""
    ox,oy=OFF[q['s']];return shapely.affinity.translate(Rue(q).poly.buffer(4.),ox,oy)
def bandes():
    """sol prolongé au débouché des passages, hors des secteurs (repère centre) : le relief lointain y est évidé"""
    R=[]
    for q in P:
        if not q.get('ext'):continue
        o=Rue(q);ox,oy=OFF[q['s']];d=o.m[-1]-o.m[-3];d/=np.hypot(*d);l=LineString([o.m[-1]-d*26,o.m[-1]+d*(q['ext']-6.)]).buffer(o.w[-1]/2+7.,cap_style='flat');b=box(-392,-1e3,392,-391.9) if q['s']=='gare' else box(391.9,-1e3,1e3,1e3);z=l.intersection(b).buffer(0)
        R.append((q,shapely.affinity.translate(z,ox,oy)))
    return R
def dehors(s,q,o,N,alt,zone):
    """terrain LiDAR à 1 m au-delà du secteur, couleur de l'orthophoto, rue prolongée"""
    from verger import triangles
    from PIL import Image;Image.MAX_IMAGE_PIXELS=None
    ox,oy=OFF[q['s']];Z=[z for r,z in bandes() if r is q][0];Z=shapely.affinity.translate(Z,-ox,-oy);O=np.asarray(Image.open('data/ortho.png').convert('RGB'));x0,y0,x1,y1=np.floor(Z.bounds);d=o.m[-1]-o.m[-3];d/=np.hypot(*d);ax=LineString(np.r_[o.m,[o.m[-1]+d*q['ext']]]);la=o.w[-1]/2;co=o.poly
    def hz(p):return np.array([alt(*c) for c in p])
    def cz(p):
        i=np.clip(((522-p[:,1])*5).astype(int),2,O.shape[0]-3);j=np.clip(((p[:,0]+472)*5).astype(int),2,O.shape[1]-3);return np.array([O[a-2:a+3,b-2:b+3].reshape(-1,3).mean(0) for a,b in zip(i,j)])/255
    # niveau de la rue après le portail : du niveau sous le pont au relief LiDAR, en 14 m
    n=np.array([-d[1],d[0]]);TT=np.arange(0,q['ext']+1,1.);w=la-1.2;br=np.array([np.median([alt(*(o.m[-1]+d*t+n*e)) for e in(-w*.6,0,w*.6)]) for t in TT]);lo=br[TT>=10].mean() if (TT>=10).sum()>3 else br[-1];br=np.where(TT<10,lo,br);br=np.convolve(np.r_[[br[0]]*3,br,[br[-1]]*3],np.ones(7)/7,'valid');kr=np.clip(TT/14,0,1);RZ=N[-1]*(1-kr)+br*kr
    def rue(p,z):
        """aplanit la bande de la rue, raccord sur 2 m de part et d'autre"""
        r=p-o.m[-1];t=r@d;e=np.abs(r@n);zr=np.interp(t,TT,RZ);k=np.where(t>=-.01,1-np.clip((e-la+.6)/2.,0,1),0.);return np.where(z>zr,z*(1-k)+zr*k,z)
    for x in np.arange(x0,x1+1,1.):
        for y in np.arange(y0,y1+1,1.):
            g=box(x,y,x+1,y+1).intersection(Z)
            if g.is_empty or g.area<1e-3:continue
            for h,bas in((g.difference(co),0),(g.intersection(co),1)):
                for A in triangles(h):
                    a2=(A[1,0]-A[0,0])*(A[2,1]-A[0,1])-(A[1,1]-A[0,1])*(A[2,0]-A[0,0])
                    if abs(a2)<1e-4:continue
                    A=A if a2>0 else A[::-1];z=np.interp(o.s_(A),o.S,N)-.02 if bas else rue(A,hz(A));G_=np.c_[A,z];nz=np.cross(G_[1]-G_[0],G_[2]-G_[0]);nz=nz[2]/np.linalg.norm(nz);ra=np.clip((.86-nz)/.2,0,1);cc=cz(A)**1.15;cc=cc*(1-.8*ra)+np.array([.21,.20,.115])*(.8+.5*cc.mean(1,keepdims=True))*.8*ra;s.add('trottoir',G_,[[0,1,2]],None,np.clip(cc,.05,.43))
    # chaussée au-delà du portail
    M=np.array([o.m[-1]+d*t for t in np.arange(0,q['ext']-6.2,1.5)]);zz=np.interp(np.arange(len(M))*1.5,TT,RZ)
    for i in range(len(M)-1):
        Q=np.array([[*(M[i]-n*w),zz[i]+.03],[*(M[i+1]-n*w),zz[i+1]+.03],[*(M[i+1]+n*w),zz[i+1]+.03],[*(M[i]+n*w),zz[i]+.03]]);Q=Q if np.cross(Q[1]-Q[0],Q[2]-Q[0])[2]>0 else Q[::-1];s.add('trottoir',Q,[[0,1,2],[0,2,3]],None,np.repeat([(.225,.222,.218)],4,0))
