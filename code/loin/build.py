"""Ville hors secteurs, Rhône, relief jusqu'au Ventoux -> site/data/loin/ (repère local, L93 - (845000,6318600))"""
import json,pickle,gzip,sys,time,numpy as np,triangle as tr,rasterio,os
from PIL import Image;Image.MAX_IMAGE_PIXELS=None
from scipy.ndimage import map_coordinates as mc,uniform_filter
from shapely.geometry import shape,box,Polygon,Point,LineString
from shapely.ops import unary_union
import shapely
from shapely import affinity,contains_xy as _cx,STRtree,make_valid
def contains_xy(g,x,y):shapely.prepare(g);return _cx(g,x,y)
from concurrent.futures import ProcessPoolExecutor
OX,OY=845000,6318600;CX,CY=0,-300;D=4000            # centre du carré de 8 km dans le repère local
SECT=unary_union([box(-350,-350,350,350),box(-50-392,-742-392,-50+392,-742+392),box(734-392,-350-392,734+392,-350+392),box(-742-392,-50-392,-742+392,-50+392),box(342,-1526,1126,-742),box(1126,-742,1910,42),box(-1226,-1226,-442,-442),box(-350,350,434,1134),box(-1134,342,-350,1126),box(342,42,1126,826)])
sys.path.insert(0,'src');import passages_fer as PF
sys.path.append('sudouest/src');import europe as EU
import pont_rail as PR
import ile as IL
BANDES=[(r['s'],z) for r,z in PF.bandes()];SOL=unary_union([SECT]+[z.buffer(.01) for _,z in BANDES]) # sol prolongé au débouché des passages sous la voie ferrée
DET=unary_union([SECT.difference(box(-1226,-1226,-442,-442)),*[PF.zone(q) for q in PF.P],affinity.translate(EU.POLY.buffer(7.),-834,-834),*[affinity.translate(box(*((T[0][0],a,T[-1][0],b) if x else (a,T[0][0],b,T[-1][0]))).buffer(4.),-834,-834) for x,a,b,_,T in EU.PETITS]]) # hors des ouvrages modelés
mp=rasterio.open('loin/mnt_proche.tif').read(1).astype('f4');ml=rasterio.open('loin/mnt_large.tif').read(1).astype('f4')
def zp(x,y):return mc(mp,[(CY+D-np.asarray(y))/(2*D)*1601-.5,(np.asarray(x)-CX+D)/(2*D)*1601-.5],order=1,mode='nearest')
def zl(x,y):return mc(ml,[(CY+52000-np.asarray(y))/104000*1401-.5,(np.asarray(x)-CX+52000)/104000*1401-.5],order=1,mode='nearest')
def rot(x,y):r2=np.asarray(x)**2+np.asarray(y)**2;return r2/(2*6371000*1.16)   # courbure et réfraction
L=lambda q:affinity.translate(shape(q['geometry']),-OX,-OY)
def polys(g):
    if g.is_empty:return []
    if g.geom_type=='Polygon':return [g]
    return [p for h in getattr(g,'geoms',[]) for p in polys(h)]
def pslg(P,extra=None):
    V,S,H=[],[],[]
    for p in P:
        for r in [p.exterior,*p.interiors]:
            c=np.asarray(r.coords)[:-1,:2];n=len(V);V+=c.tolist();S+=[(n+i,n+(i+1)%len(c)) for i in range(len(c))]
    return V,S
def haut(F,P):n=np.cross(P[F][:,1]-P[F][:,0],P[F][:,2]-P[F][:,0]);return np.where((n[:,2]>0)[:,None],F,F[:,::-1])
# ---------- un bâtiment : murs + toit
def bat(a):
    P,z0,ze,zf,rouge,h=a;c=np.asarray(P.exterior.coords)[:-1,:2]
    if P.exterior.is_ccw is False:c=c[::-1]
    n=len(c);V,F,K=[],[],[]  # K : 0 toit, 1 mur ; V : x,y,z,hauteur au-dessus du sol
    for i in range(n):
        A,B=c[i],c[(i+1)%n];k=len(V);l=np.hypot(*(B-A));H=ze-z0;nb=min(int(l/2.9+.35),250) if l>2.2 else 0;V+=[[*A,z0-2,-2,H,0],[*B,z0-2,-2,H,nb],[*B,ze,H,H,nb],[*A,ze,H,H,0]];K+=[1]*4;F+=[[k,k+1,k+2],[k,k+2,k+3]]
    ar=P.area;R=P.minimum_rotated_rectangle;k=len(V)
    if R.geom_type!='Polygon':return None
    q=np.asarray(R.exterior.coords)[:4,:2];l1,l2=np.hypot(*(q[1]-q[0])),np.hypot(*(q[2]-q[1]))
    if l1<l2:q=np.roll(q,-1,0);l1,l2=l2,l1
    dz=min(max(zf-ze,.2*l2 if rouge else 0),.45*l2,5.5)
    if rouge and ar<1400 and ar/max(R.area,1)>.86 and l2>2.5 and len(P.interiors)==0:
        if not Polygon(q).exterior.is_ccw:q=q[::-1];q=np.roll(q,-1,0) if np.hypot(*(q[1]-q[0]))<np.hypot(*(q[2]-q[1])) else q
        u=(q[1]-q[0])/np.hypot(*(q[1]-q[0]));w=(q[3]-q[0])/np.hypot(*(q[3]-q[0]));m0,m1=(q[0]+q[3])/2,(q[1]+q[2])/2;cr=(l2*.5 if h&3==0 and l1>l2*1.3 else 0)
        o=.35;Q=[q[0]-w*o-u*o*(cr==0),q[1]-w*o+u*o*(cr==0),q[2]+w*o+u*o*(cr==0),q[3]+w*o-u*o*(cr==0)];r0,r1=m0+u*(cr-.0),m1-u*cr;ed=dz*o*2/l2
        V+=[[*p,ze-ed,0,0,0] for p in Q]+[[*(r0-u*o*(cr==0)),ze+dz,0,0,0],[*(r1+u*o*(cr==0)),ze+dz,0,0,0]];K+=[0]*6;F+=[[k,k+1,k+5],[k,k+5,k+4],[k+2,k+3,k+4],[k+2,k+4,k+5]]
        if cr:F+=[[k+1,k+2,k+5],[k+3,k,k+4]]
        else: # pignons
            j=len(V);V+=[[*q[1],ze,ze-z0,0,0],[*q[2],ze,ze-z0,0,0],[*m1,ze+dz,ze+dz-z0,0,0],[*q[3],ze,ze-z0,0,0],[*q[0],ze,ze-z0,0,0],[*m0,ze+dz,ze+dz-z0,0,0]];K+=[1]*6;F+=[[j,j+1,j+2],[j+3,j+4,j+5]]
        return np.array(V),np.array(F),np.array(K)
    # toit à croupes : anneaux rentrés
    rings=[(P,ze)];
    if rouge and ar<2500:
        for t in(.5,.92):
            g=P.buffer(-t*l2*.33,join_style=2) if ar/max(R.area,1)<.86 else P.buffer(-t*l2*.45,join_style=2)
            g=[p for p in polys(g) if p.area>1.5]
            if g:rings+= [(p.simplify(.15),ze+dz*t*.9) for p in g]
    try:
        VV,SS,ZZ=[],[],[]
        for p,z in rings:
            v,s=pslg([p]);SS+=[(a+len(VV),b+len(VV)) for a,b in s];VV+=v;ZZ+=[z]*len(v)
        T=dict(vertices=np.array(VV),segments=np.array(SS))
        ho=[list(Polygon(r).representative_point().coords[0]) for r in P.interiors]
        if ho:T['holes']=np.array(ho)
        t=tr.triangulate(T,'pQ')
        if 'triangles' not in t or len(t['vertices'])!=len(VV):
            v=t['vertices'];z=np.array([ze if P.exterior.distance(Point(p))<.3 else ze+dz*.5 for p in v])
        else:v=t['vertices'];z=np.array(ZZ)
        W=np.c_[v,z,np.zeros((len(v),3))];F+=(haut(t['triangles'],W[:,:3])+k).tolist();V+=W.tolist();K+=[0]*len(v)
    except Exception:return None
    return np.array(V),np.array(F),np.array(K)
def lot(A):return [bat(a) for a in A]
class Tas:
    def __init__(s):s.v,s.f,s.c,s.n=[],[],[],0
    def add(s,V,F,C):s.v.append(V);s.f.append(F+s.n);s.c.append(C);s.n+=len(V)
if __name__=='__main__':
    t0=time.time();os.makedirs('site/data/loin',exist_ok=True)
    # ---------- ortho
    o=np.zeros((8000,8000,3),'u1')
    for i in range(2):
        for j in range(2):o[(1-j)*4000:(2-j)*4000,i*4000:(i+1)*4000]=np.asarray(Image.open(f'loin/ortho_{i}{j}.jpg').convert('RGB'))
    I=Image.fromarray(o);I.resize((4096,4096),Image.LANCZOS).save('site/data/loin/sol8.jpg',quality=80)
    I.crop((4000-1300,4000-1300,4000+1300,4000+1300)).save('site/data/loin/sol2.jpg',quality=82)
    Image.open('loin/ortho_large.jpg').resize((2048,2048),Image.LANCZOS).save('site/data/loin/sol100.jpg',quality=80)
    os_=np.stack([uniform_filter(o[...,k].astype('f4'),5) for k in range(3)],-1)
    def oc(x,y):return os_[np.clip((CY+D-y).astype(int),0,7999),np.clip((x-CX+D).astype(int),0,7999)]
    # ---------- eau
    H=json.load(open('loin/surface_hydrographique.json'));cad=box(CX-D+5,CY-D+5,CX+D-5,CY+D-5);EA=[]
    for q in H:
        for p in polys(make_valid(L(q)).intersection(cad)):
            if p.area>500:
                p=p.simplify(1.2);z=np.array([c[2] for c in p.exterior.coords if len(c)>2]);c=np.asarray(p.exterior.coords)[:,:2];EA.append((p,float(np.percentile(zp(c[:,0],c[:,1]),8)),q['properties']['nature']))
    zw=pickle.load(open('data/terrain.pkl','rb'))['zw'];print('niveau secteur 1',zw,sorted([(round(p.area),round(z,1),n) for p,z,n in EA],reverse=True)[:9])
    fl=[p for p,z,n in EA if p.area>20000];FL=unary_union(fl);EA2=[(p,(zw if p.area>150000 and abs(z-zw)<3.5 else z)) for p,z,n in EA]
    hors=box(CX-D,CY-D,CX+D,CY+D).difference(SECT)
    WV,WF,n=[],[],0
    for p,z in EA2:
        for g in polys(p.difference(SECT.buffer(-.5))):
            if g.area<20:continue
            v,s=pslg([g]);d=dict(vertices=np.array(v),segments=np.array(s));h=[list(Polygon(r).representative_point().coords[0]) for r in g.interiors]
            if h:d['holes']=np.array(h)
            t=tr.triangulate(d,'pQ')
            if 'triangles' in t:WV.append(np.c_[t['vertices'],np.full(len(t['vertices']),z)]);WF.append(haut(t['triangles'],WV[-1])+n);n+=len(t['vertices'])
    WV,WF=np.concatenate(WV),np.concatenate(WF)
    # ---------- sol proche : points à pas variable, berges et bord des secteurs contraints
    def grille(p,r0,r1):
        x,y=np.meshgrid(np.arange(CX-D,CX+D+1,p),np.arange(CY-D,CY+D+1,p));x,y=x.ravel(),y.ravel();d=np.maximum(abs(x-CX),abs(y-CY)-250);k=(d>=r0)&(d<r1);return np.c_[x[k],y[k]]
    G=np.r_[grille(12,0,900),grille(25,900,2000),grille(50,2000,4001)];SB=SOL.buffer(4);G=G[~contains_xy(SB,G[:,0],G[:,1])]
    def dens(r,p,coins=False):
        l=r.length;S=set(np.round(np.arange(0,l,p),3))|(set(round(r.project(Point(c)),3) for c in r.coords[:-1]) if coins else set());return np.array([r.interpolate(t).coords[0][:2] for t in sorted(S)])
    ILE=unary_union([IL.terre([p for p,z,n in EA],cad),IL.rive([p for p,z,n in EA],cad)]);ILS=ILE.difference(SOL);RI,lr=IL.routes(ILE,SOL);print('île %.0f ha, hors carrés %.0f ha ; km enrobé, chemins, sentiers'%(ILE.area/1e4,ILS.area/1e4),{k:round(v/1e3,1) for k,v in lr.items()},round(time.time()-t0),'s')
    G=np.r_[G[~contains_xy(ILE.buffer(-3),G[:,0],G[:,1])],IL.points(ILE,zp,RI,SOL)]
    B_=dens(SOL.exterior.simplify(.05),6,True);V=[G,B_];ns=len(G);S=[(ns+i,ns+(i+1)%len(B_)) for i in range(len(B_))];n=len(G)+len(B_);rive=np.zeros(n,bool);ZW=np.full(n,np.nan)
    E=unary_union([p for p,z in EA2 if p.area>2500]);riv=[]
    for p in polys(E.difference(SOL.buffer(3))):
        for r in[p.exterior,*p.interiors]:
            q=dens(r,14)
            if len(q)>3:riv.append(q)
    VR,SR=IL.contraintes(RI);n0=sum(map(len,V+riv));S+=[(a+n0,b+n0) for a,b in SR];riv.append(VR)
    V=np.concatenate(V+riv);V,ix=np.unique(np.round(V,1),axis=0,return_inverse=True);seg=np.array([(ix[a],ix[b]) for a,b in S if ix[a]!=ix[b]])
    t=tr.triangulate(dict(vertices=V,segments=seg,holes=np.array([[0.,0.],[-50,-742.]])),'pcQ');V,F=t['vertices'],t['triangles']
    Z=zp(V[:,0],V[:,1]);idx=STRtree([p for p,z in EA2]);inn=np.zeros(len(V),bool)
    for p,z in EA2:
        if p.area>2500:g=p.buffer(-3);k=contains_xy(g,V[:,0],V[:,1]);Z[k]=z-3.5;inn|=k
    bord=shapely.dwithin(SOL.exterior,shapely.points(V),.3);Z[bord]-=.12
    P=np.c_[V,Z];F=haut(F,P);e=np.maximum(abs(V[:,0]-CX),abs(V[:,1]-CY))>D-1
    # raccord aux deux secteurs : altitude exacte du sol des secteurs
    from scipy.spatial import cKDTree
    for d,ox,oy in(('data',0,0),('gare/data',-50,-742),('est/data',734,-350),('ouest/data',-742,-50),('sudest/data',734,-1134),('lyon/data',1518,-350),('sudouest/data',-834,-834),('ile/data',42,742),('villeneuve/data',-742,734),('ligne/data',734,434)):
        v=pickle.load(open(d+'/terrain.pkl','rb'))['v'].astype('f8')+[ox,oy,0];k=cKDTree(v[:,:2]);dd,i=k.query(P[bord,:2]);b=np.where(bord)[0];m=dd<6;P[b[m],2]=v[i[m],2]-.06
    for s_,z_ in BANDES: # rive des sols prolongés : relief LiDAR à 1 m
        ox,oy=PF.OFF[s_];mn=np.load(s_+'/data/mnt.npy')
        for i in np.where(bord)[0]:
            q=Point(*P[i,:2])
            if z_.exterior.distance(q)<.3 and SECT.exterior.distance(q)>.3:P[i,2]=mn[int(np.clip(P[i,1]-oy+462,0,mn.shape[0]-1)),int(np.clip(P[i,0]-ox+472,0,mn.shape[1]-1))]-.05
    # ---------- relief lointain
    def gr(p,r0,r1):
        x,y=np.meshgrid(np.arange(-52000+p/2,52000,p),np.arange(-52000+p/2,52000,p));x,y=x.ravel()+CX,y.ravel()+CY;d=np.maximum(abs(x-CX),abs(y-CY));k=(d>=r0)&(d<r1);return np.c_[x[k],y[k]]
    a=np.arange(-D,D+1,50.);R_=np.r_[np.c_[a,np.full(len(a),-D)],np.c_[a,np.full(len(a),D)],np.c_[np.full(len(a),-D),a],np.c_[np.full(len(a),D),a]]+[CX,CY];R_=np.unique(R_,axis=0)
    Q=np.r_[R_,gr(130,4060,10000),gr(260,10000,24000),gr(420,24000,52000)];t=tr.triangulate(dict(vertices=Q),'Q');Q=t['vertices'];LF=t['triangles'];c=Q[LF].mean(1);LF=LF[np.maximum(abs(c[:,0]-CX),abs(c[:,1]-CY))>D]
    d=np.maximum(abs(Q[:,0]-CX),abs(Q[:,1]-CY));LV=np.c_[Q,np.where(d<D+2,zp(Q[:,0],Q[:,1]),zl(Q[:,0],Q[:,1]))];LV[:,2]-=rot(Q[:,0],Q[:,1]);LF=haut(LF,LV);P[:,2]-=rot(P[:,0],P[:,1])
    print('sol',len(P),len(F),'lointain',len(LV),len(LF),'eau',len(WF),round(time.time()-t0),'s')
    # ---------- bâtiments
    IDS={b['id'] for d in('data','gare/data','est/data','ouest/data','sudest/data','lyon/data','sudouest/data','ile/data','villeneuve/data','ligne/data') for b in pickle.load(open(d+'/bat.pkl','rb'))}
    SB=SECT.buffer(-2);A=[];C=[];rng=np.random.default_rng(5)
    BB=[(L(q),q['properties']) for q in json.load(open('loin/batiment.json'))];ex=0
    for g,p in BB:
        for g in polys(make_valid(g)):
            c=g.representative_point();
            if g.intersection(SECT).area>.25*g.area if g.intersects(SECT) else False:ex+=1;continue
            d=max(abs(c.x),abs(c.y+300));ar=g.area;d=min(d,900) if contains_xy(ILE,c.x,c.y) else d
            if ar<(14 if d<1000 else 28 if d<2000 else 45) or (p['construction_legere'] and d>1500):continue
            if d>3990:continue
            g=Polygon(np.asarray(g.exterior.coords)[:,:2],[np.asarray(r.coords)[:,:2] for r in g.interiors if Polygon(r).area>25] if d<2200 else []).simplify(.35 if d<1200 else .8)
            if g.geom_type!='Polygon' or not g.is_valid or g.area<10:continue
            zs=float(zp([c.x],[c.y])[0]);h=p['hauteur'] or 5.;ez=p['altitude_minimale_toit'];zf=p['altitude_maximale_toit'];ze=ez if ez and abs(ez-zs-h)<4 else zs+h
            if p['nature'] in('Tour, donjon',):h=max(h,12)
            xy=np.asarray(g.exterior.coords)[:-1,:2];q=np.r_[xy*.55+np.array([[c.x,c.y]])*.45,[[c.x,c.y]]];co=np.median(oc(q[:,0],q[:,1]),0)
            r=float(co[0]-co[2]);rouge=(r>14 or (ar<420 and r>2)) and p['nature'] not in('Industriel, agricole ou commercial','Serre') ;hh=int(rng.integers(0,256))
            dr=float(rot(c.x,c.y));A.append((g,zs-dr,max(ze,zs+2.4)-dr,(zf or ze+.0)-dr,rouge,hh));C.append((co,rouge,hh,p['nature'],p['nombre_d_etages'] or 0,ar))
    print('bâtiments',len(A),'exclus secteurs',ex,round(time.time()-t0),'s')
    with ProcessPoolExecutor(10) as e:R=[x for l in e.map(lot,[A[i:i+800] for i in range(0,len(A),800)]) for x in l]
    MUR=np.array([[214,197,164],[226,212,184],[205,183,148],[232,222,202],[219,190,150],[196,180,154],[222,205,178],[210,196,176]],'f4');TU=np.array([[186,122,86],[176,112,78],[196,136,98],[168,104,74],[190,140,108],[204,150,112]],'f4')
    K=Tas()
    for r,(co,rouge,hh,na,et,ar) in zip(R,C):
        if r is None:continue
        v,f,k=r;lum=np.clip(co.mean()/135,.72,1.22)
        ct=(TU[hh%6]*.62+co*np.array([1.06,.86,.74])*.38)*lum**.5 if rouge else np.clip(co*.9+18,60,215)*np.array([1,.985,.96])
        cm=MUR[(hh>>3)%8]*(.9+.12*((hh>>5)/8));col=np.where(k[:,None]==1,cm,ct);fen=(0 if na in('Eglise','Chapelle','Château','Tour, donjon','Monument','Arc de triomphe') or (ar>1500 and not rouge) else 1);v[:,4]*=fen;K.add(v,f,np.c_[np.clip(col,0,255),k*(128+(hh>>1))])
    # ---------- remparts hors secteurs, tours tous les ~50 m, ponts
    nr=0
    def boite(p,q,e,z0,z1,col,mur=1,base=None):
        p,q=np.asarray(p,float),np.asarray(q,float);d=q-p;l=np.hypot(*d)
        if l<.05:return
        n_=np.array([-d[1],d[0]])/l*e/2;c=[p-n_,q-n_,q+n_,p+n_];V,F=[],[]
        for i in range(4):
            a,b=c[i],c[(i+1)%4];za,zb=(z0[0] if i in(0,3) else z0[1]),(z0[0] if (i+1)%4 in(0,3) else z0[1]);ya,yb=(z1[0] if i in(0,3) else z1[1]),(z1[0] if (i+1)%4 in(0,3) else z1[1]);k=len(V);V+=[[*a,za,0,0,0],[*b,zb,0,0,0],[*b,yb,0,0,0],[*a,ya,0,0,0]];F+=[[k,k+1,k+2],[k,k+2,k+3]]
        k=len(V);V+=[[*c[0],z1[0],0,0,0],[*c[1],z1[1],0,0,0],[*c[2],z1[1],0,0,0],[*c[3],z1[0],0,0,0]];F+=[[k,k+1,k+2],[k,k+2,k+3]];kk=np.r_[np.full(16,128+60),np.zeros(4)];K.add(np.array(V),np.array(F),np.c_[np.tile(col,(20,1)),kk])
    PI=np.array([212,190,146.])
    for q in json.load(open('loin/construction_lineaire.json')):
        g=L(q);na,nd=q['properties']['nature'],q['properties'].get('nature_detaillee')
        for l in getattr(g,'geoms',[g]):
            if nd=='Rempart':
                l=l.difference(SECT)
                for m in getattr(l,'geoms',[l]):
                    if m.length<3:continue
                    s=np.arange(0,m.length,5.);pt=np.array([m.interpolate(x).coords[0][:2] for x in [*s,m.length]]);z=zp(pt[:,0],pt[:,1]);nr+=m.length
                    for i in range(len(pt)-1):
                        boite(pt[i],pt[i+1],2.2,(z[i]-2,z[i+1]-2),(z[i]+8.2,z[i+1]+8.2),PI);
                        d=pt[i+1]-pt[i];
                        for a in(.0,.36,.72):boite(pt[i]+d*a,pt[i]+d*(a+.2),2.3,(z[i]+8,z[i]+8),(z[i]+9.5,z[i]+9.5),PI)
                        if i%10==5:u=d/max(np.hypot(*d),.1);boite(pt[i]-u*3.2,pt[i]+u*3.2,7.5,(z[i]-2,z[i]-2),(z[i]+12.5,z[i]+12.5),PI);[boite(pt[i]+u*(a-3.2),pt[i]+u*(a-2.1),7.7,(z[i]+12.4,)*2,(z[i]+13.9,)*2,PI) for a in(0,2.7,5.3)]
            elif na=='Pont':
                if PR.est(l):print('pont ferroviaire : volume simple remplacé');continue
                m=l.difference(DET)
                if m.is_empty or not cad.contains(m) or l.length<12:continue
                for m in getattr(m,'geoms',[m]):
                    c=np.asarray(m.coords)
                    if c.shape[1]<3:continue
                    lg=max(4,min(q['properties'].get('largeur') or 9,24))
                    for i in range(len(c)-1):
                        a,b=c[i],c[i+1]
                        if min(a[2],b[2])<5:continue
                        boite(a[:2],b[:2],lg,(a[2]-1.6,b[2]-1.6),(a[2],b[2]),np.array([186,182,174.]))
                    if m.length>90:
                        for x in np.arange(30,m.length-20,45.):
                            p_=np.array(m.interpolate(x).coords[0]);u=np.array(m.interpolate(x+1).coords[0])[:2]-p_[:2];boite(p_[:2]-u*1.2,p_[:2]+u*1.2,lg*.8,(5,5),(p_[2]-1.5,)*2,np.array([190,186,176.]))
    for q in json.load(open('loin/construction_surfacique.json')):
        if q['properties']['nature']!='Pont':continue
        for g in polys(make_valid(L(q))):
            if not cad.contains(g) or g.intersects(DET) or any(g.intersects(z) for _,z in BANDES):continue
            c=np.asarray(g.exterior.coords)[:-1];z=c[:,2] if c.shape[1]>2 else None
            if z is None or z.min()<5:continue
            if not g.exterior.is_ccw:c=c[::-1];z=c[:,2]
            n=len(c);t=tr.triangulate(dict(vertices=c[:,:2],segments=[(i,(i+1)%n) for i in range(n)]),'pQ')
            if len(t['vertices'])!=n:continue
            T_=np.c_[c[:,:2],z,np.zeros((n,3))];Vm,Fm=[],[]
            for i in range(n):a,b=T_[i],T_[(i+1)%n];k=len(Vm);Vm+=[a-[0,0,1.8,0,0,0],b-[0,0,1.8,0,0,0],b,a];Fm+=[[k,k+1,k+2],[k,k+2,k+3]]
            K.add(T_,haut(t['triangles'],T_[:,:3]),np.c_[np.tile([150,148,144.],(n,1)),np.zeros(n)]);K.add(np.array(Vm),np.array(Fm),np.c_[np.tile([196,190,178.],(4*n,1)),np.full(4*n,128+61)])
    print('remparts hors secteurs',round(nr),'m')
    BV,BF,BC=np.concatenate(K.v),np.concatenate(K.f),np.concatenate(K.c)
    # découpe en 10×10 pavés pour ne dessiner que le visible
    c=BV[BF[:,0]];cell=(np.clip((c[:,0]-CX+D)//800,0,9)*10+np.clip((c[:,1]-CY+D)//800,0,9)).astype(int);o_=np.argsort(cell,kind='stable');BF=BF[o_];cell=cell[o_]
    # ---------- arbres
    Rg=np.random.default_rng(8);AR=[];occ=STRtree([a[0] for a in A])
    for q in json.load(open('loin/zone_de_vegetation.json')):
        na=q['properties']['nature'];p_={'Haie':7,'Verger':8,'Vigne':0,'Lande ligneuse':13,'Forêt ouverte':14}.get(na,9.5)
        if not p_:continue
        for g in polys(make_valid(L(q)).intersection(cad)):
            g=g.difference(SECT) if g.intersects(SECT) else g
            for g in polys(g):
                if g.representative_point().within(ILE): # île : haies de cyprès serrées, vergers en rangs, bois
                    if na=='Verger':xy=IL.verger(g,Rg);h=Rg.uniform(3.6,4.8,len(xy));e=h*.52
                    else:
                        pp={'Haie':5.2}.get(na,p_+3.);x0,y0,x1,y1=g.bounds;n=int((x1-x0)*(y1-y0)/pp**2)+1;xy=np.c_[Rg.uniform(x0,x1,n),Rg.uniform(y0,y1,n)];xy=xy[contains_xy(g,xy[:,0],xy[:,1])]
                        h=Rg.uniform(7.,10.5,len(xy)) if na=='Haie' else Rg.uniform(.7,1.3,len(xy))*(4.5 if na=='Lande ligneuse' else 12.);e=h*Rg.uniform(.15,.19,len(xy)) if na=='Haie' else h*Rg.uniform(.38,.52,len(xy))
                    if len(xy):co=oc(xy[:,0],xy[:,1]);AR.append(np.c_[xy,zp(xy[:,0],xy[:,1])-rot(xy[:,0],xy[:,1]),h,e,co*.75+np.array([52,70,40])*.25])
                    continue
                d=max(abs(g.centroid.x),abs(g.centroid.y+300));pp=p_*(1 if d<1500 else 1.45 if d<2600 else 1.9);x0,y0,x1,y1=g.bounds;n=int((x1-x0)*(y1-y0)/pp**2)+1
                xy=np.c_[Rg.uniform(x0,x1,n),Rg.uniform(y0,y1,n)];xy=xy[contains_xy(g,xy[:,0],xy[:,1])];co=oc(xy[:,0],xy[:,1]) if len(xy) else np.zeros((0,3));k=(co[:,1]>=co[:,0]-6)&(co.mean(1)<150);xy=xy[k];h=Rg.uniform(.7,1.25,len(xy))*(4.5 if na in('Haie','Lande ligneuse','Verger') else 9.5)
                AR.append(np.c_[xy,zp(xy[:,0],xy[:,1])-rot(xy[:,0],xy[:,1]),h,h*Rg.uniform(.34,.5,len(xy))*(1 if d<1500 else 1.35),co[k]])
    AR=np.concatenate(AR);k=occ.query([Point(*p) for p in AR[:,:2]],predicate='within')[0];m=np.ones(len(AR),bool);m[k]=False
    for p,z in EA2:m&=~contains_xy(p,AR[:,0],AR[:,1])
    m&=~PR.degage(AR[:,0],AR[:,1]);rt_=unary_union([IL.TABLIER,*RI.values()]).buffer(1.);m&=~contains_xy(rt_,AR[:,0],AR[:,1]);AR=AR[m];print('arbres',len(AR),'dont île',int(contains_xy(ILE,AR[:,0],AR[:,1]).sum()))
    # ---------- écriture : entiers, différences, octets rangés par plan, gzip
    from numpy import int16,uint8
    out=[];meta={}
    def met(nom,a,delta=True):
        a=np.asarray(a);w=a.dtype.itemsize;c=1 if a.ndim==1 else a.shape[1];b=a.reshape(-1,c)
        if delta:b=np.diff(b,axis=0,prepend=np.zeros((1,c),b.dtype)).astype(b.dtype)
        x=b.T.copy().view('u1').reshape(-1,w).T.tobytes() if w>1 else b.T.tobytes();meta[nom]=dict(t=a.dtype.str[1:],c=c,n=len(b),o=sum(map(len,out)),d=int(delta));out.append(x)
    q=lambda v,s:np.round(v*s).astype('i2')
    def ordre(V,F,*X): # sommets dans l'ordre d'emploi
        u,ix=np.unique(F.ravel(),return_index=True);r=u[np.argsort(ix)];m=np.empty(len(V),int);m[r]=np.arange(len(r));return V[r],m[F],*[x[r] for x in X]
    # île : chaussées à part, terre praticable rangée en fin de tableau
    c_=P[F].mean(1);kr=np.zeros(len(F),int)
    for k_,g_ in RI.items():kr[contains_xy(g_,c_[:,0],c_[:,1])]=k_
    di=contains_xy(ILE,c_[:,0],c_[:,1]);FR=F[kr>0];kr_=kr[kr>0];F=np.r_[F[(kr==0)&~di],F[(kr==0)&di]];s0=int(((kr==0)&~di).sum())
    o_=np.argsort(kr_,kind='stable');FR,kr_=FR[o_],kr_[o_];RP,RF=ordre(P,FR);met('rou_p',q(RP-[CX,CY,0],[8,8,32]));met('rou_i',RF.ravel().astype('i4'))
    ct=[np.round(np.asarray(g.exterior.simplify(1.5).coords)[:-1],1).tolist() for g in polys(ILE.buffer(-.6).difference(SOL.buffer(-5))) if g.area>400];meta['ile']=dict(sol=s0,rou=np.bincount(kr_,minlength=4)[1:].tolist(),c=ct);print('île : sol',int(((kr==0)&di).sum()),'chaussées',len(FR),meta['ile']['rou'],'contour',sum(map(len,ct)))
    np.savez_compressed('loin/ile_sol.npz',v=P+[0,0,0],f=np.r_[F[s0:],FR],c=np.r_[np.zeros(len(F)-s0,int),kr_])
    P,F=ordre(P,F);LV,LF=ordre(LV,LF);WV,WF=ordre(WV,WF);BV,BF,BC=ordre(BV,BF,BC)
    met('sol_p',q(P-[CX,CY,0],[8,8,32]));met('sol_i',F.ravel().astype('i4'));met('far_p',q(LV-[CX,CY,0],[.6,.6,8]));met('far_i',LF.ravel().astype('i4'));met('eau_p',q(WV-[CX,CY,0],[8,8,32]));met('eau_i',WF.ravel().astype('i4'))
    met('bat_p',np.c_[q(BV[:,:3]-[CX,CY,0],[8,8,32]),np.round(BV[:,3]*32).astype('i2')+0]);met('bat_c',np.round(BC).astype('u1'));met('bat_w',np.c_[np.clip(BV[:,4]*4,0,255),BV[:,5]].astype('u1'));met('bat_i',BF.ravel().astype('i4'))
    met('arb',np.c_[q(AR[:,:3]-[CX,CY,0],[8,8,32]),q(AR[:,3:5],100)]);met('arb_c',np.round(AR[:,5:]).astype('u1'))
    V_,F_,C_=PR.modele(None);V_,F_,C_=ordre(V_,F_,C_);met('fer_p',q(V_-[PR.SM,0,20],50));met('fer_i',F_.ravel().astype('i4'));met('fer_c',np.round(C_).astype('u1'));meta['fer']=dict(o=[float(v) for v in PR.C0+PR.U*PR.SM],u=PR.U.tolist(),n=PR.N.tolist(),z=20,e=50);print('pont ferroviaire',len(V_),len(F_))
    meta['cel']=np.bincount(cell,minlength=100).tolist();meta['c']=[CX,CY];meta['zw']=float(zw);b=gzip.compress(b''.join(out),9);open('site/data/loin/ville.bin','wb').write(b);json.dump(meta,open('site/data/loin/ville.json','w'))
    print('ville',len(BV),len(BF),'tri ; fichier',round(len(b)/1e6,1),'Mo ;',{f:round(os.path.getsize('site/data/loin/'+f)/1e6,2) for f in os.listdir('site/data/loin')},round(time.time()-t0),'s')
