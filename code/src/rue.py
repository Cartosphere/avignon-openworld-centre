"""Rues : revêtements OSM, trottoirs et bordures, passages piétons, terrasses, mobilier.
-> data/rue.pkl {mailles:[(mat,V,F,C)], inst:{type:[(x,y,z,angle,echelle,origine)]}}, site/data/pave.png
origine : 1 = objet cartographié (OSM), 0 = extrapolé."""
import json,pickle,numpy as np,cv2,triangle as tr
from collections import Counter
from pyproj import Transformer
from shapely.geometry import LineString,Polygon,Point,box
from shapely.ops import unary_union,linemerge
from shapely import STRtree,points,contains_xy,get_parts,line_interpolate_point
from scipy import ndimage as nd
import matplotlib.tri as mt
TR=Transformer.from_crs(4326,2154,always_xy=True);rng=np.random.default_rng(11)
E=json.load(open('data/osm_rue.json'));B=pickle.load(open('data/bat.pkl','rb'));T=pickle.load(open('data/terrain.pkl','rb'));import sys,shapely,shapely.affinity;import quai_ligne as QL_;T=QL_.terrain(T,0,0);W,_=pickle.load(open('data/walls.pkl','rb'))
def L(e):g=np.array([[p['lon'],p['lat']] for p in e['geometry'] if p]);x,y=TR.transform(g[:,0],g[:,1]);return np.c_[x-845000,y-6318600]
def N(e):x,y=TR.transform(e['lon'],e['lat']);return np.array([x-845000,y-6318600])
CAR=box(-348,-348,348,348);bat=unary_union([b['P'].buffer(0) for b in B]);tb=STRtree([b['P'] for b in B])
it=__import__('tin').Tin(T['v'],T['f']);X_=np.arange(-349.75,350,.5);zz=it(*np.meshgrid(X_,X_));ZS=np.ma.filled(zz,np.nan);ZS=np.where(np.isnan(ZS),np.nanmedian(ZS),ZS)
zs=lambda p:nd.map_coordinates(ZS,[(np.atleast_2d(p)[:,1]+349.75)/.5,(np.atleast_2d(p)[:,0]+349.75)/.5],order=1,mode='nearest')
ways=[(e['tags'],LineString(L(e))) for e in E if e['type']=='way' and 'highway' in e['tags'] and len(e.get('geometry',[]))>1];ways=[(t,g.intersection(CAR)) for t,g in ways if g.intersects(CAR)];ways=[(t,h) for t,g in ways for h in get_parts(g) if h.geom_type=='LineString' and h.length>1]
AUTO={'primary','primary_link','secondary','tertiary','tertiary_link','residential','unclassified','living_street','service'};LG=dict(primary=7.,primary_link=4.5,secondary=6.5,tertiary=5.5,tertiary_link=4,residential=3.6,unclassified=3.6,living_street=3.1,service=3.)
surf=lambda t:{'sett':1,'paving_stones':2,'stone':2,'unhewn_cobblestone':3,'cobblestone':3,'compacted':4,'fine_gravel':4,'gravel':4,'concrete':5,'paved':5}.get(t.get('surface'),0)
# ---- carte des revêtements : voie la plus proche, avec l'angle de la rue
PM=4;S2=704*PM;px=lambda p:np.c_[(p[:,0]+352)*PM,(352-p[:,1])*PM] # 25 cm par pixel
D=np.full((S2,S2),1e9,'f4');TY=np.zeros((S2,S2),'u1');AN=np.zeros((S2,S2),'f4');DA=np.full((S2,S2),1e9,'f4');AA=AN.copy() # angle de la rue la plus proche, aussi sur les trottoirs
for t,g in ways:
    if t.get('tunnel') or t.get('bridge'):continue
    ty=surf(t);h=t['highway']
    if 'Vice' in t.get('name','') or 'Amirande' in t.get('name',''):ty=1 # pavés sur les photos de 2024
    if h=='steps' and g.length<25:continue # marches modelées en volume
    if 'surface' not in t:ty=2 if h in('pedestrian','steps') else (4 if h=='path' else 0)
    r=9. if h in('pedestrian','living_street') else (LG.get(h,2.5)/2+1.5);q=np.asarray(g.coords)[:,:2]
    if h=='path' and t.get('surface')=='asphalt':r=9. # cour de la Manutention
    for a,b in zip(q[:-1],q[1:]):
        l=np.hypot(*(b-a))
        if l<.2:continue
        P=px(np.array([a,b]));x0,y0=np.floor(P.min(0)-(r+9)*PM-2).astype(int).clip(0,S2-1);x1,y1=np.ceil(P.max(0)+(r+9)*PM+2).astype(int).clip(1,S2)
        if x1<=x0 or y1<=y0:continue
        gx,gy=np.meshgrid(np.arange(x0,x1)/PM-352+.5/PM,352-np.arange(y0,y1)/PM-.5/PM);u=(b-a)/l;s=np.clip((gx-a[0])*u[0]+(gy-a[1])*u[1],0,l);d=np.hypot(gx-a[0]-s*u[0],gy-a[1]-s*u[1]);ma=d<DA[y0:y1,x0:x1];DA[y0:y1,x0:x1][ma]=d[ma];AA[y0:y1,x0:x1][ma]=np.arctan2(u[1],u[0])%np.pi;m=(d<D[y0:y1,x0:x1])&(d<r);D[y0:y1,x0:x1][m]=d[m];TY[y0:y1,x0:x1][m]=ty+1;AN[y0:y1,x0:x1][m]=np.arctan2(u[1],u[0])%np.pi
AN=np.where(TY>0,AN,AA)
# places entièrement pavées sur les photos : aucune terre nue entre deux cheminements
for _p,_t,_g in(([(-10.8,44.8),(24.9,50.3),(17.7,97.3),(15.4,109.2),(-18.8,101.),(-17.5,90.)],1,(2,3)),([(-10.8,44.8),(-8.,9.),(3.2,13.),(1.7,-14.2),(-.6,-54.3),(-2.5,-117.),(29.5,-117.),(30.9,-66.),(32.6,-15.8),(29.15,-7.7),(25.5,26.),(24.9,50.3)],1,(2,3,4)),([(28.1,.4),(31.6,.2),(30.6,11.6),(26.75,11.2)],2,()),([(37.6,18.4),(36.4,6.6),(39.8,-3.1),(57.5,-1.),(57.5,18.6)],2,()),([(176.6,12.),(191.,8.),(191.,32.),(178.,31.),(176.6,24.)],1,(1,2,3)),([(181.,18.),(170.,21.),(160.5,28.),(157.5,36.),(162.5,37.),(166.,31.5),(173.,31.),(176.2,29.),(176.4,24.),(182.,22.5)],3,())):
    _q=np.zeros_like(TY);cv2.fillPoly(_q,[np.round(px(np.array(_p))).astype('i4')],1);TY[(_q>0)&~np.isin(TY,_g)]=_t+1;_fo=np.maximum(globals().get('_fo',np.zeros_like(TY)),_q);np.save('data/force.npy',_fo)
# limites de revêtement adoucies : la classe majoritaire à 1,2 m, sans l'escalier des pixels
_cl=[v for v in np.unique(TY) if v];_m=[cv2.GaussianBlur((TY==v).astype('f4'),(0,0),1.1*PM) for v in _cl];TY=np.where(TY>0,np.array(_cl,'u1')[np.argmax(np.stack(_m),0)],0).astype('u1');del _m
print('revêtements (m²)',{k:int((TY==v+1).sum()/PM**2) for k,v in dict(enrobé=0,pavés=1,dalles=2,calade=3,stabilisé=4,béton=5).items()})
MA=[];INST={}
def pose(t,p,a,ech=1.,o=0,dz=0.):INST.setdefault(t,[]).append((float(p[0]),float(p[1]),float(zs(p)[0])+dz,float(a),float(ech),int(o)))
def nappe(poly,mat,dz,C,pas=3.):
    for g in get_parts(poly):
        if g.geom_type!='Polygon' or g.area<.4:continue
        g=g.segmentize(pas) if hasattr(g,'segmentize') else g
        import shapely;g=shapely.segmentize(g,pas);rs=[np.array(r.coords)[:-1,:2] for r in [g.exterior,*g.interiors]];v=np.concatenate(rs);s=[];o=0
        for r in rs:s+=[(o+i,o+(i+1)%len(r)) for i in range(len(r))];o+=len(r)
        d=dict(vertices=v,segments=np.array(s))
        if len(rs)>1:d['holes']=np.array([Polygon(r).representative_point().coords[0] for r in rs[1:]])
        t=tr.triangulate(d,'pq15a9' if g.area>12 else 'p');q=t['vertices'][:,:2];F=t['triangles'];p=q[F];n=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]);F=np.where((n>0)[:,None],F,F[:,::-1]);MA.append((mat,np.c_[q,zs(q)+dz],F,np.repeat(np.array([C]),len(q),0)))
# grand axe relevé sur les photos Panoramax d'octobre 2024
GR=lambda t:t.get('name') in('Rue de la République','Cours Jean Jaurès','Cours Jean-Jaurès')
# ---- trottoirs : voies circulées en enrobé, entre chaussée et façades
ch=[];zo=[]
for t,g in ways:
    h=t['highway']
    if h not in AUTO or surf(t) or t.get('tunnel') or t.get('bridge') or t.get('sidewalk')=='no' or h=='service':continue
    try:l=float(t.get('width',0)) or LG[h]*(1 if h not in('primary','secondary') else 1)
    except ValueError:l=LG[h]
    if GR(t):l=6.4;ch.append(g.buffer(3.2,cap_style=2,join_style=1));zo.append(g.buffer(3.2+(12 if 'Cours' in t['name'] else 9),cap_style=2));continue
    ch.append(g.buffer(l/2,cap_style=2,join_style=1));zo.append(g.buffer(l/2+(2.6 if h not in('primary','secondary') else 3.2),cap_style=2))
pie=[g.buffer(2.2) for t,g in ways if t['highway'] in('pedestrian',) and surf(t)]
CH=unary_union(ch);tro=unary_union(zo).difference(CH).difference(bat.buffer(.02)).difference(unary_union(pie)).intersection(CAR)
eau=unary_union([Polygon(np.asarray(r)[:,:2]).buffer(0) for r in T['eau']]);rem=[l for l in json.load(open('data/construction_lineaire.json'))]
from shapely.geometry import shape
from shapely import affinity
RE=unary_union([affinity.translate(shape(q['geometry']),-845000,-6318600).buffer(1.6) for q in rem if 'Rempart' in str(q['properties']['nature_detaillee']) or 'sout' in str(q['properties']['nature_detaillee'])]);tro=tro.difference(eau).difference(RE);tro=tro.buffer(-.35).buffer(.35).simplify(.12);tro=unary_union([g for g in get_parts(tro) if g.area>2.5])
# pas de trottoir au milieu d'une place : 3,6 m au plus depuis la façade, sauf sur les grands axes
GA=unary_union([g.buffer(16) for t,g in ways if GR(t) or t['highway'] in('primary','secondary')]);tro=tro.intersection(unary_union([bat.buffer(3.6),GA])).buffer(-.3).buffer(.3);tro=unary_union([g for g in get_parts(tro) if g.area>2.5])
# la chaussée en enrobé suit exactement la bordure des trottoirs
import cv2 as _cv
for g in get_parts(CH.intersection(CAR)):
    if g.geom_type!='Polygon':continue
    m=np.zeros_like(TY);_cv.fillPoly(m,[np.round(px(np.asarray(k.coords)[:,:2])).astype('i4') for k in [g.exterior,*g.interiors]],1);TY[m>0]=1
# un trottoir longe une façade : on écarte les bandes en plein champ
fb=bat.buffer(1.3);tro=unary_union([g for g in get_parts(tro) if g.intersects(fb)]);print('trottoirs %.0f m²'%tro.area,len(get_parts(tro)),'tronçons')
tro=tro.simplify(.06).buffer(0);tro=tro.difference(shapely.affinity.translate(QL_.bande(-7.,lambda s:QL_.le(s)+5.),-0,-0)).union(QL_.promenade(0,0,CH).intersection(CAR))
nappe(tro,'trottoir',.13,(.50,.48,.45));CHb=CH.buffer(.12);nb=0
for g in get_parts(tro):
    for r in[g.exterior,*g.interiors]:
        q=np.array(r.coords)[:,:2]
        for a,b in zip(q[:-1],q[1:]):
            l=np.hypot(*(b-a))
            if l<.15 or bat.distance(Point((a+b)/2))<.12 or CAR.exterior.distance(Point((a+b)/2))<.02:continue
            n=max(1,int(l/3));P=a+(b-a)*np.linspace(0,1,n+1)[:,None];u=(b-a)/l;o=np.array([u[1],-u[0]])
            if g.contains(Point((a+b)/2+o*.05)):o=-o
            i=P-o*.16;z=zs(P);V=np.r_[np.c_[P,z-.12],np.c_[P,z+.135],np.c_[i,z+.135]];k=np.arange(n);m=n+1;F=np.r_[np.c_[k,k+1,k+1+m],np.c_[k,k+1+m,k+m],np.c_[k+m,k+1+m,k+1+2*m],np.c_[k+m,k+1+2*m,k+2*m]]
            e=np.cross(V[F[0][1]]-V[F[0][0]],V[F[0][2]]-V[F[0][0]])
            if e[:2]@o<0:F=F[:,::-1]
            MA.append(('trottoir',V,F,np.repeat(np.array([(.66,.63,.57)]),len(V),0)));nb+=l
print('bordures %.0f m'%nb)
# ---- rue de la République et cours Jean-Jaurès : bandes claires, ligne axiale, bornes de pierre, bacs, candélabres
from shapely import affinity as _af
AX=[g for t,g in ways if GR(t) and t['highway'] in AUTO];MU=unary_union(AX) if AX else None;MU=linemerge(MU) if MU is not None and MU.geom_type=='MultiLineString' else MU;autres=unary_union([g.buffer(LG.get(t['highway'],3)/2+.8) for t,g in ways if not GR(t) and t['highway'] in AUTO|{'pedestrian'}]);arb_=np.load('data/arbres.npy');oc_=unary_union([Point(a[0],a[1]).buffer(.9) for a in arb_ if a[3]>1.8]);nbp=0
for g in (get_parts(MU) if MU is not None else []):
    def rep(x):a,b=[np.array(g.interpolate(q).coords[0][:2]) for q in(max(0,x-1),min(g.length,x+1))];u=(b-a)/max(np.hypot(*(b-a)),1e-6);return np.array(g.interpolate(x).coords[0][:2]),u,np.array([-u[1],u[0]])
    ba=[]
    for x in np.arange(2,g.length,3.6):p,u,v=rep(x);ba.append(Polygon([p-v*16-u*.32,p+v*16-u*.32,p+v*16+u*.32,p-v*16+u*.32]))
    if ba:nappe(tro.intersection(unary_union(ba)),'trottoir',.142,(.74,.71,.65),2.5)
    for x in np.arange(3,g.length-3,4.3):
        p,u,v=rep(x);Q=np.array([p-u*.75-v*.06,p+u*.75-v*.06,p+u*.75+v*.06,p-u*.75+v*.06]);MA.append(('trottoir',np.c_[Q,zs(Q)+.03],np.array([[0,1,2],[0,2,3]]),np.repeat(np.array([(.88,.88,.86)]),4,0)))
    for k,x in enumerate(np.arange(2,g.length-1,2.2)):
        p,u,v=rep(x)
        for sg in(-1,1):
            q=p+v*sg*3.62;P_=Point(q)
            if autres.contains(P_) or bat.distance(P_)<1. or not tro.contains(P_) or not CAR.contains(P_):continue
            pose('borne_pierre',q,0,1,0,.13);nbp+=1;f=p+v*sg*5.0;F_=Point(f)
            if tro.contains(F_) and bat.distance(F_)>2. and not oc_.contains(F_):
                if k%13==(3 if sg>0 else 9):pose('candelabre',f,np.arctan2(u[1],u[0]),1.12,0,.13)
                elif k%13 in((7,8) if sg>0 else (1,2)):pose('bac_bois',f,np.arctan2(u[1],u[0]),1,0,.13)
print('grand axe : bornes',nbp)
# ---- caniveau central des rues pavées étroites (extrapolé)
cn=0
for t,g in ways:
    if t['highway'] in('pedestrian','living_street') and surf(t) in(1,2,3) and g.length>1e9:
        if any(k in t.get('name','') for k in('Peyrolerie','Amirande','Vice')):continue # caniveaux latéraux sur les photos
        q=line_interpolate_point(g,np.arange(0,g.length,2.));q=np.array([p.coords[0][:2] for p in q]);lar=np.array([bat.distance(Point(p)) for p in q])
        if len(q)<3 or not .9<np.median(lar)<3.6:continue
        d=np.gradient(q,axis=0);d/=np.maximum(np.hypot(*d.T),1e-6)[:,None];n=np.c_[-d[:,1],d[:,0]]*.2;V=np.r_[np.c_[q-n,zs(q-n)+.02],np.c_[q+n,zs(q+n)+.02]];m=len(q);k=np.arange(m-1);MA.append(('trottoir',V,np.r_[np.c_[k,k+1,k+1+m],np.c_[k,k+1+m,k+m]][:,::-1][:,::-1],np.repeat(np.array([(.55,.52,.47)]),2*m,0)));cn+=g.length
        p=MA[-1];e=np.cross(p[1][p[2][0][1]]-p[1][p[2][0][0]],p[1][p[2][0][2]]-p[1][p[2][0][0]])
        if e[2]<0:MA[-1]=(p[0],p[1],p[2][:,::-1],p[3])
print('caniveaux %.0f m'%cn)
# ---- passages piétons
wa=[(t,g) for t,g in ways if t['highway'] in AUTO and not surf(t)];tw=STRtree([g for _,g in wa]);nz=0
for e in E:
    if e['tags'].get('highway')=='crossing' and e['type']=='node' and e['tags'].get('crossing')!='unmarked':
        p=N(e)
        if not CAR.contains(Point(p)):continue
        i=tw.nearest(Point(p));t,g=wa[i]
        if g.distance(Point(p))>3:continue
        s=g.project(Point(p));a,b=[np.array(g.interpolate(x).coords[0][:2]) for x in(max(0,s-1),min(g.length,s+1))];u=(b-a)/max(np.hypot(*(b-a)),1e-6);v=np.array([-u[1],u[0]]);w=LG[t['highway']];nz+=1
        for k in np.arange(-w/2+.3,w/2-.1,1.):
            c=p+v*k;Q=np.array([c-u*1.4-v*.25,c+u*1.4-v*.25,c+u*1.4+v*.25,c-u*1.4+v*.25]);MA.append(('trottoir',np.c_[Q,zs(Q)+.025],np.array([[0,1,2],[0,2,3]]),np.repeat(np.array([(.86,.86,.84)]),4,0)))
print('passages',nz)
# ---- façades : orientation au plus près
SW=[(w['a'],w['c'],w['N'],w['L'],i) for i,w in enumerate(W) if w['vis'] and w['L']>1.5 and w['base']<w['z0']+1.2];ts=STRtree([LineString([a,c]) for a,c,*_ in SW])
def mur(p,r=14):
    i=ts.query_nearest(Point(p),max_distance=r)
    return SW[i[0]] if len(i) else None
arb=np.load('data/arbres.npy');occ=[Point(a[0],a[1]).buffer(.7) for a in arb if a[3]>1.8]
libre=lambda p,r:not(bat.distance(Point(p))<r or RE.distance(Point(p))<r)
# ---- terrasses
TE=[];
for e in E:
    if e['tags'].get('leisure')=='outdoor_seating' and e['type']=='way' and len(e['geometry'])>3:
        g=Polygon(L(e)).buffer(0)
        if CAR.contains(g) and g.area>3:TE.append((g.difference(bat.buffer(.25)),1,e['tags']))
cart=unary_union([g for g,_,_ in TE]);axes=unary_union([g.buffer(1.5) for t,g in ways if t['highway'] in AUTO]);ncree=0
for e in E:
    t=e['tags']
    if e['type']=='node' and t.get('amenity') in('restaurant','cafe','bar','pub','fast_food','ice_cream') :
        p=N(e)
        if not CAR.contains(Point(p)):continue
        w=mur(p)
        if w is None:continue
        a,c,n,l,iw=w;u=(c-a)/l;s=np.clip((p-a)@u,min(2.5,l/2),max(l-2.5,l/2));f=a+u*s;lg=min(5.,l-.4)
        # store banne au droit de l'établissement (extrapolé)
        if lg>2.2:INST.setdefault(('store_rouge','store_ecru','store_vert')[len(t.get('name','x'))%3],[]).append((*map(float,f+n*.02),float(zs(f+n*.6)[0])+2.75,float(np.arctan2(n[1],n[0])),float(lg/4.),0))
        if t.get('outdoor_seating') in(None,'no') or cart.distance(Point(p))<9:continue
        for pr in(3.4,2.4,1.5):
            Q=Polygon([f-u*lg/2+n*.35,f+u*lg/2+n*.35,f+u*lg/2+n*(.35+pr),f-u*lg/2+n*(.35+pr)])
            if Q.buffer(-.05).distance(bat)>.1 and not Q.intersects(axes) and all(Q.distance(q)>.3 for q,_,_ in TE) and min(tb.geometries[j].distance(Point(f+n*(pr+1.6))) for j in tb.query(Point(f+n*(pr+1.6)).buffer(30)))>1.:TE.append((Q,0,t));ncree+=1;break
print('terrasses',len(TE),'dont extrapolées',ncree,'surface %.0f m²'%sum(g.area for g,_,_ in TE))
for g,o,t in TE:
    if g.is_empty:continue
    g=max(get_parts(g),key=lambda q:q.area);m=np.array(g.minimum_rotated_rectangle.exterior.coords);d=m[1]-m[0];d2=m[2]-m[1];d=d if np.hypot(*d)>np.hypot(*d2) else d2;u=d/np.hypot(*d);v=np.array([-u[1],u[0]]);c=np.array(g.centroid.coords[0]);h=np.abs((np.array(g.exterior.coords)[:,:2]-c)@np.c_[u,v]).max(0);cou=rng.integers(3);pas=1.95;I=[]
    for i in np.arange(-h[0]+.95,h[0]-.6,pas):
        for j in np.arange(-h[1]+.8,h[1]-.55,1.75):
            p=c+u*i+v*j
            if g.buffer(-.55).contains(Point(p)) and all(q.distance(Point(p))>.8 for q in occ):I.append((i,j,p))
    ro=np.arctan2(u[1],u[0])
    for i,j,p in I:
        pose('table',p,ro,1,o);ph=rng.random()<.5
        for k in range(4 if rng.random()<.45 else 2):an=ro+(np.pi*k if k<2 else np.pi*k+np.pi/2)+(0 if ph else np.pi/2 if k<2 else -np.pi/2)+rng.normal(0,.12);pose('chaise',p+.62*np.array([np.cos(an),np.sin(an)]),an,1,o)
    pr=[]
    for i,j,p in I:
        if h[1]>1.2 and all(np.hypot(*(p-q))>3. for q in pr) and bat.distance(Point(p))>1.5:pr.append(p);pose(('parasol_ecru','parasol_rouge','parasol_vert')[cou],p+u*.45,ro,1,o)
    b=np.array(g.minimum_rotated_rectangle.exterior.coords)[:-1]
    if g.area>9:
        for q in b:
            q=c+(q-c)*.97
            if bat.distance(Point(q))>.7:pose('jardiniere',q,ro,1,o)
# ---- mobilier cartographié
def rue(p):
    i=tq.nearest(Point(p));g=ways[i][1];s=g.project(Point(p));a,b=[np.array(g.interpolate(x).coords[0][:2]) for x in(max(0,s-1),min(g.length,s+1))];return np.arctan2(*(b-a)[::-1]),np.array(g.interpolate(s).coords[0][:2])
tq=STRtree([g for _,g in ways]);CLE=[('amenity','bench','banc'),('barrier','bollard','borne'),('barrier','block','borne'),('amenity','waste_basket','corbeille'),('highway','street_lamp','lampadaire'),('amenity','bicycle_parking','arceau'),('man_made','planter','jardiniere'),('amenity','flowerpot','jardiniere'),('amenity','waste_disposal','conteneur'),('amenity','recycling','conteneur'),('amenity','fountain','fontaine'),('amenity','drinking_water','fontainette'),('man_made','street_cabinet','coffret'),('amenity','post_box','boite'),('highway','bus_stop','arret'),('amenity','bicycle_rental','arceau')]
for e in E:
    if e['type']!='node':continue
    p=N(e);t=e['tags']
    if not CAR.contains(Point(p)):continue
    for k,v,n in CLE:
        if t.get(k)==v:
            if n=='arret' and t.get('shelter')!='yes':break
            if not libre(p,.25):
                w=mur(p,4)
                if w is None:break
                a,c,nn,l,_=w;p=a+(c-a)/l*np.clip((p-a)@((c-a)/l),0,l)+nn*.6
            an,q=rue(p);d=t.get('direction','')
            if n=='banc':
                try:an=np.pi/2-np.radians(float(d))
                except ValueError:an=np.arctan2(*(q-p)[::-1]) if np.hypot(*(q-p))>.5 else an+np.pi/2
            if n=='arceau':
                try:k_=max(1,min(8,int(t.get('capacity','6'))//2))
                except ValueError:k_=3
                for i in range(k_):r=p+np.array([np.cos(an),np.sin(an)])*(i-(k_-1)/2)*.9;(libre(r,.3) and pose(n,r,an+np.pi/2,1,1))
            elif n=='arret' and np.hypot(*(q-p))<2.5:break
            else:pose(n,p,an,1,1)
            break
# ---- lanternes en console sur façade (extrapolé : une tous les 24 m, en quinconce) 
P=[];ntl=0
for t,g in ways:
    if t['highway'] not in('pedestrian','living_street','residential','tertiary'):continue
    for k,s in enumerate(np.arange(8,g.length,24.)):
        p=np.array(g.interpolate(s).coords[0][:2]);a,b=[np.array(g.interpolate(x).coords[0][:2]) for x in(s-1,min(g.length,s+1))];u=(b-a)/max(np.hypot(*(b-a)),1e-6);v=np.array([-u[1],u[0]])*(1 if k%2 else -1);best=None
        for a_,c_,n,l,iw in [SW[i] for i in ts.query(LineString([p,p+v*7]),predicate='intersects')]:
            if W[iw]['za']-W[iw]['z0']<5.5 or n@v>-.5:continue
            q=np.array(LineString([a_,c_]).intersection(LineString([p,p+v*7])).coords[0][:2]);d=np.hypot(*(q-p))
            if best is None or d<best[0]:best=(d,q,n)
        if best and all(np.hypot(*(best[1]-q))>14 for q in P):P.append(best[1]);INST.setdefault('lanterne',[]).append((*map(float,best[1]),float(zs(best[1]+best[2]*.8)[0])+4.1,float(np.arctan2(best[2][1],best[2][0])),1.,0))
# devantures voiturables : potelets le long des trottoirs étroits (extrapolé) — uniquement où OSM signale déjà des bornes à moins de 40 m
bo=np.array([i[:2] for i in INST.get('borne',[])]);
print({k:(len(v),sum(i[5] for i in v)) for k,v in INST.items()},'(total, cartographiés)')
TYi=np.where(TY>0,TY,0);cv2.imwrite('data/pave_base.png',np.dstack([np.zeros_like(TY),np.round(AN/np.pi*255).astype('u1'),TYi*30]))
pickle.dump(dict(mailles=MA,inst=INST,tro=tro,ch=CH),open('data/rue.pkl','wb'));print('triangles sol',sum(len(m[2]) for m in MA))
