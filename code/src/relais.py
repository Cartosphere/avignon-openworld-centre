"""Volumes simples des deux secteurs détaillés, montrés tant que la dalle n'est pas chargée -> site/data/loin/relais.bin"""
import sys,json,pickle,gzip,struct,numpy as np;sys.path.insert(0,'loin')
import build as B
from build import *
GR=[(-350.,-350.,100.,7),(-442.,-1134.,98.,8),(342.,-742.,98.,8),(-1134.,-442.,98.,8),(342.,-1526.,98.,8),(1126.,-742.,98.,8),(-1226.,-1226.,98.,8),(-350.,350.,98.,8),(-1134.,342.,98.,8),(342.,42.,98.,8)];S1=box(-350,-350,350,350)
def cle(x,y):
    for s in range(len(GR)):
        x0,y0,p,N=GR[s];i,j=int((x-x0)//p),int((y-y0)//p)
        if 0<=i<N and 0<=j<N:return s,i,j
if __name__=='__main__':
    o=np.asarray(Image.open('site/data/loin/sol2.jpg').convert('RGB')).astype('f4');oc=lambda x,y:o[np.clip((CY+1300-y).astype(int),0,2599),np.clip((x-CX+1300).astype(int),0,2599)]
    rng=np.random.default_rng(5);A=[];C=[];KT=[]
    for q in json.load(open('loin/batiment.json')):
        p=q['properties']
        for g in polys(make_valid(L(q))):
            c=g.representative_point();k=cle(c.x,c.y)
            if k is None or g.intersection(SECT).area<=.25*g.area or g.area<18:continue
            g=Polygon(np.asarray(g.exterior.coords)[:,:2],[np.asarray(r.coords)[:,:2] for r in g.interiors if Polygon(r).area>40]).simplify(.5)
            if g.geom_type!='Polygon' or not g.is_valid or g.area<10:continue
            zs=float(zp([c.x],[c.y])[0]);h=p['hauteur'] or 5.;ez=p['altitude_minimale_toit'];zf=p['altitude_maximale_toit'];ze=ez if ez and abs(ez-zs-h)<4 else zs+h;xy=np.asarray(g.exterior.coords)[:-1,:2];r=np.r_[xy*.55+np.array([[c.x,c.y]])*.45,[[c.x,c.y]]];co=np.median(oc(r[:,0],r[:,1]),0);rg=float(co[0]-co[2]);hh=int(rng.integers(0,256))
            rouge=rg>14 or (g.area<420 and rg>2);A.append((g,zs,max(ze,zs+2.4),zf or ze,rouge,hh));C.append((co,rouge,hh,p['nature'],g.area));KT.append(k)
    MUR=np.array([[214,197,164],[226,212,184],[205,183,148],[232,222,202],[219,190,150],[196,180,154],[222,205,178],[210,196,176]],'f4');TU=np.array([[186,122,86],[176,112,78],[196,136,98],[168,104,74],[190,140,108],[204,150,112]],'f4');T={}
    with ProcessPoolExecutor(8) as e:Rr=[x for l in e.map(lot,[A[i:i+300] for i in range(0,len(A),300)]) for x in l]
    for r,(co,rouge,hh,na,ar),k in zip(Rr,C,KT):
        if r is None:continue
        v,f,m=r;lum=np.clip(co.mean()/135,.72,1.22);ct=(TU[hh%6]*.62+co*np.array([1.06,.86,.74])*.38)*lum**.5 if rouge else np.clip(co*.9+18,60,215)*np.array([1,.985,.96]);cm=MUR[(hh>>3)%8]*(.9+.12*((hh>>5)/8));v[:,4]*=0 if na in('Eglise','Chapelle','Château','Tour, donjon','Monument') or ar>3000 else 1
        T.setdefault(k,Tas()).add(v,f,np.c_[np.clip(np.where(m[:,None]==1,cm,ct),0,255),m*(128+(hh>>1))])
    # remparts des secteurs
    for q in json.load(open('loin/construction_lineaire.json')):
        if q['properties'].get('nature_detaillee')!='Rempart':continue
        l=L(q).intersection(SECT)
        for m in getattr(l,'geoms',[l]):
            if m.geom_type!='LineString' or m.length<3:continue
            s=[*np.arange(0,m.length,6.),m.length];pt=np.array([m.interpolate(x).coords[0][:2] for x in s]);z=zp(pt[:,0],pt[:,1])
            for i in range(len(pt)-1):
                a,b=pt[i],pt[i+1];d=b-a;n=np.hypot(*d)
                if n<.1:continue
                w=np.array([-d[1],d[0]])/n*1.15;c=[a-w,b-w,b+w,a+w];k=cle(*(a+b)/2)
                if k is None:continue
                V=[];Fa=[]
                for e in range(4):u=len(V);V+=[[*c[e],z[i]-2,0,0,0],[*c[(e+1)%4],z[i]-2,0,0,0],[*c[(e+1)%4],z[i]+9,0,0,0],[*c[e],z[i]+9,0,0,0]];Fa+=[[u,u+1,u+2],[u,u+2,u+3]]
                u=len(V);V+=[[*x,z[i]+9,0,0,0] for x in c];Fa+=[[u,u+1,u+2],[u,u+2,u+3]];T.setdefault(k,Tas()).add(np.array(V),np.array(Fa),np.c_[np.tile([212,190,146.],(20,1)),np.r_[np.full(16,188),np.zeros(4)]])
    # tabliers et piles des deux ponts routiers sur le Rhône
    sys.path.append('ouest/src');import oulle as OU
    def bloc(p,q,la,z0,z1,y0,y1,col):
        p,q=np.asarray(p,float),np.asarray(q,float);d=q-p;l=np.hypot(*d);w=np.array([-d[1],d[0]])/l*la/2;c=[p-w,q-w,q+w,p+w];zb=[z0,z1,z1,z0];zh=[y0,y1,y1,y0];V=[];Fa=[]
        for e in range(4):f=(e+1)%4;u=len(V);V+=[[*c[e],zb[e],0,0,0],[*c[f],zb[f],0,0,0],[*c[f],zh[f],0,0,0],[*c[e],zh[e],0,0,0]];Fa+=[[u,u+1,u+2],[u,u+2,u+3]]
        u=len(V);V+=[[*c[e],zh[e],0,0,0] for e in range(4)];Fa+=[[u,u+1,u+2],[u,u+2,u+3]];V+=[[*c[e],zb[e],0,0,0] for e in(3,2,1,0)];Fa+=[[u+4,u+5,u+6],[u+4,u+6,u+7]]
        T.setdefault(cle(*(p+q)/2),Tas()).add(np.array(V),np.array(Fa),np.c_[np.r_[np.tile(col,(16,1)),np.tile([118,116,113.],(4,1)),np.tile(np.array(col)*.55,(4,1))],np.r_[np.full(16,188),np.zeros(8)]])
    D_,PI_=EU.tablier()
    for a,b,la,ha,hb in D_:bloc(a[:2],b[:2],la,a[2]-ha,b[2]-hb,a[2]+.3,b[2]+.3,[196,190,176.])
    for c,u,e,l,z0,z1 in PI_:bloc(c-u*e,c+u*e,2*l,z0,z0,z1,z1,[186,180,166.])
    x=np.linspace(-9,321,17);g=lambda t:OU.sous(t) or OU.zt(t)-7.
    for a,b in zip(x[:-1],x[1:]):bloc(OU.P2(a,0)-OU.DEC,OU.P2(b,0)-OU.DEC,14.4,g(a),g(b),OU.zt(a)+.25,OU.zt(b)+.25,[178,172,160.])
    bloc(OU.P2(163.,0)-OU.DEC,OU.P2(171.,0)-OU.DEC,18.,12.,12.,22.,22.,[178,172,160.])
    # sol des secteurs : maille de 10 m, hauteurs du modèle détaillé
    from scipy.spatial import cKDTree
    G={}
    for s,(d,ox,oy) in enumerate((('data',0,0),('gare/data',-50,-742),('est/data',734,-350),('ouest/data',-742,-50),('sudest/data',734,-1134),('lyon/data',1518,-350),('sudouest/data',-834,-834),('ile/data',42,742),('villeneuve/data',-742,734),('ligne/data',734,434))):
        v=pickle.load(open(d+'/terrain.pkl','rb'))['v'].astype('f8')+[ox,oy,0];t=cKDTree(v[:,:2]);x0,y0,p,N=GR[s]
        for i in range(N):
            for j in range(N):
                a=np.linspace(0,p,11);x,y=np.meshgrid(x0+i*p+a,y0+j*p+a,indexing='ij');q=np.c_[x.ravel(),y.ravel()];lim=[[-352,-352,352,352],[-446,-1138,346,-346],[338,-746,1130,46],[-1138,-446,-346,346],[338,-1530,1130,-738],[1122,-746,1914,46],[-1230,-1230,-438,-438],[-354,346,438,1138],[-1138,338,-346,1130],[338,38,1130,830]][s];q=np.c_[q[:,0].clip(lim[0],lim[2]),q[:,1].clip(lim[1],lim[3])];dd,ii=t.query(q,k=4);w=1/(dd+.5);z=(v[ii,2]*w).sum(1)/w.sum(1);u=np.arange(100)//10*11+np.arange(100)%10;G[(s,i,j)]=(np.c_[q,z-.15],np.r_[np.c_[u,u+11,u+12],np.c_[u,u+12,u+1]])
    out=[];meta={'cel':[],'c':[CX,CY]};o_=0
    def met(nom,a):
        global o_
        a=np.asarray(a);w=a.dtype.itemsize;b=a.reshape(len(a),-1);b=np.diff(b,axis=0,prepend=np.zeros((1,b.shape[1]),b.dtype)).astype(b.dtype);x=b.T.copy().view('u1').reshape(-1,w).T.tobytes() if w>1 else b.T.tobytes();meta[nom]=dict(t=a.dtype.str[1:],c=b.shape[1],n=len(b),o=o_,d=1);out.append(x);o_+=len(x)
    # plan d'eau provisoire : fleuve découpé dalle par dalle
    import triangle as tr
    zw=float(pickle.load(open('data/terrain.pkl','rb'))['zw']);FL=unary_union([g for q in json.load(open('loin/surface_hydrographique.json')) for g in polys(make_valid(L(q))) if g.area>20000]).buffer(0);WP,WF,wv,wf=[],[],0,0
    import shapely;FL_=FL.buffer(-1.5);shapely.prepare(FL_);bas=0
    V,F,Cc,SP,SF=[],[],[],[],[];nv=nf=mv=mf=0
    for k in sorted(G):
        a,b=nf,mf
        if k in T:v,f,c=map(np.concatenate,(T[k].v,T[k].f,T[k].c));V.append(v);F.append(f+nv);Cc.append(c);nv+=len(v);nf+=len(f)
        p,f=G[k];eau=shapely.contains_xy(FL_,p[:,0],p[:,1]);bas+=int((eau&(p[:,2]>zw-1.2)).sum());p[eau,2]=np.minimum(p[eau,2],zw-1.2) # le lit reste sous l'eau provisoire
        SP.append(p);SF.append(f+mv);mv+=len(p);mf+=len(f);x0,y0,pa,_=GR[k[0]];c=wf
        for g in polys(FL.intersection(box(x0+k[1]*pa,y0+k[2]*pa,x0+(k[1]+1)*pa,y0+(k[2]+1)*pa)).simplify(.6)):
            if g.area<20:continue
            R=[np.asarray(r.coords)[:-1,:2] for r in (g.exterior,*g.interiors)];S=[];n=0
            for r in R:S+=[(n+i,n+(i+1)%len(r)) for i in range(len(r))];n+=len(r)
            d=dict(vertices=np.concatenate(R),segments=np.array(S))
            if len(R)>1:d['holes']=np.array([Polygon(r).representative_point().coords[0] for r in R[1:]])
            t=tr.triangulate(d,'p');v=t['vertices'][:,:2];f=t['triangles'];a_=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]);f=np.where((a_>0)[:,None],f,f[:,::-1]);WP.append(np.c_[v,np.full(len(v),zw)]);WF.append(f+wv);wv+=len(v);wf+=len(f)
        meta['cel'].append(['%d_%d_%d'%k,a,nf-a,b,mf-b,c,wf-c])
    V,F,Cc,SP,SF=map(np.concatenate,(V,F,Cc,SP,SF));q=lambda v,s:np.round(v*s).astype('i2')
    met('bat_p',np.c_[q(V[:,:3]-[CX,CY,0],[8,8,32]),np.round(V[:,3]*32).astype('i2')]);met('bat_c',np.round(Cc).astype('u1'));met('bat_w',np.c_[np.clip(V[:,4]*4,0,255),V[:,5]].astype('u1'));met('bat_i',F.ravel().astype('i4'));met('sol_p',q(SP-[CX,CY,0],[8,8,32]));met('sol_i',SF.ravel().astype('i4'));met('eau_p',q(np.concatenate(WP)-[CX,CY,0],[8,8,32]));met('eau_i',np.concatenate(WF).ravel().astype('i4'))
    b=gzip.compress(b''.join(out),9);open('site/data/loin/relais.bin','wb').write(b);json.dump(meta,open('site/data/loin/relais.json','w'),separators=(',',':'));print('relais : bâtiments',len(A),'triangles',len(F),'sol',len(SF),'fichier',len(b)//1000,'ko')
