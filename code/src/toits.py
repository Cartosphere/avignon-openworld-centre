"""Toitures en pans plans : segmentation du MNS LiDAR, pans calés sur la direction des murs, faîtages/noues rectilignes, décrochés verticaux, souches de cheminée."""
import numpy as np,pickle,triangle as tr,sys,time
sys.path.insert(0,'src')
from scipy import ndimage as nd
from shapely.geometry import Polygon,Point,LineString,box,MultiLineString
from shapely import contains_xy,points,STRtree,get_parts,node,polygonize,make_valid
from shapely.ops import linemerge,unary_union
from concurrent.futures import ProcessPoolExecutor
import roofs as RF
BR=np.load('data/mns_bati.npy').astype('f4')
R_=.5
def plans(S,k,gx,gy,P,big,rng):
    """liste de (a,b,c) : z=a x+b y+c (repère centré)"""
    n=int(k.sum());ok=nd.binary_erosion(k,iterations=1);ok=ok if ok.sum()>12 else k
    # gradient local par moindres carrés 5x5
    w=k.astype('f4');Z=np.where(k,S,0);f=lambda a:nd.uniform_filter(a,5,mode='constant');W=np.maximum(f(w),1e-6);mx,my,mz=f(w*gx)/W,f(w*gy)/W,f(Z)/W
    cxx,cyy,cxy=f(w*gx*gx)/W-mx*mx,f(w*gy*gy)/W-my*my,f(w*gx*gy)/W-mx*my;cxz,cyz,czz=f(Z*gx)/W-mx*mz,f(Z*gy)/W-my*mz,f(Z*S*w)/W-mz*mz
    de=np.maximum(cxx*cyy-cxy**2,1e-6);ga,gb=(cxz*cyy-cyz*cxy)/de,(cyz*cxx-cxz*cxy)/de;rms=np.sqrt(np.maximum(czz-ga*cxz-gb*cyz,0))
    # directions des murs
    E=[]
    for r in [P.exterior,*P.interiors]:
        q=np.array(r.coords)[:,:2];d=np.diff(q,axis=0);l=np.hypot(*d.T);E+=[(np.arctan2(e[1],e[0]),L) for e,L in zip(d,l) if L>2.5]
    E=np.array(E) if E else np.array([[0.,1.]]);h,b=np.histogram(np.mod(E[:,0],np.pi/2),36,(0,np.pi/2),weights=E[:,1]);h=h+np.roll(h,1)+np.roll(h,-1);th=[b[np.argmax(h)]+np.pi/72];
    q=np.mod(E[:,0]-th[0]+np.pi/4,np.pi/2)-np.pi/4;m=np.abs(q)<.09;th=[th[0]+np.average(q[m],weights=E[m,1])] if m.any() else th
    q=np.abs(np.mod(E[:,0]-th[0]+np.pi/4,np.pi/2)-np.pi/4);th+=[a for (a,L),d in zip(E,q) if d>.14 and L>4]
    cand=np.array([a+i*np.pi/2 for a in th for i in range(4)])
    rest=ok.copy();out=[];mini=max(18,(.012 if big else .03)*n);mini=min(mini,140)
    for _ in range(46 if big else 16):
        I=np.argwhere(rest&(rms<.16)&(np.hypot(ga,gb)<1.4))
        if len(I)<mini*.6:break
        J=I[rng.choice(len(I),min(90,len(I)),replace=False)];best=None;H=[]
        for i,j in J:
            a,b_=ga[i,j],gb[i,j];c=mz[i,j]-a*mx[i,j]-b_*my[i,j];r=np.abs(S-a*gx-b_*gy-c)<.2;H.append((int((r&rest).sum()),a,b_,c))
        H.sort(reverse=True)
        for s,a,b_,c in H[:5]:
            r=(np.abs(S-a*gx-b_*gy-c)<.22)&rest&(np.hypot(ga-a,gb-b_)<.3);l,m=nd.label(r)
            if not m:continue
            sz=np.bincount(l.ravel());sz[0]=0;t=sz.argmax()
            if best is None or sz[t]>best[0]:best=(sz[t],l==t)
        if best is None or best[0]<mini:break
        c=best[1];X=np.c_[gx[c],gy[c],np.ones(c.sum())];a,b_,d=np.linalg.lstsq(X,S[c],rcond=None)[0];sl=np.hypot(a,b_)
        if sl<.075:a=b_=0.;d=float(np.median(S[c]))
        else:
            an=np.arctan2(b_,a);e=np.mod(cand-an+np.pi,2*np.pi)-np.pi;j=np.argmin(np.abs(e))
            if abs(e[j])<.3:
                u=np.array([np.cos(cand[j]),np.sin(cand[j])]);t=gx[c]*u[0]+gy[c]*u[1];s,d=np.polyfit(t,S[c],1);a,b_=s*u
        g=nd.binary_dilation((np.abs(S-a*gx-b_*gy-d)<.3)&nd.binary_dilation(c,iterations=2)&k);rest&=~g;out.append((a,b_,d,c))
    if not out:out=[(0.,0.,float(np.median(S[k])),k)]
    return out
def un(a):
    i,P,nat=a;P=P if P.is_valid else P.buffer(0);P=max(get_parts(P),key=lambda g:g.area);big=i in(2,1,891,892,893,895,292,369);rng=np.random.default_rng(i)
    if big:x0,y0,x1,y1=P.bounds;i0,j0=max(0,int((x0+430)/.5)-4),max(0,int((y0+420)/.5)-4);S=RF.D[j0:int((y1+420)/.5)+5,i0:int((x1+430)/.5)+5].copy()
    else:S,i0,j0=RF.nettoie(P)
    cx,cy=P.centroid.coords[0];gx,gy=np.meshgrid((np.arange(i0,i0+S.shape[1])+.5)*.5-430-cx,(np.arange(j0,j0+S.shape[0])+.5)*.5-420-cy)
    k=contains_xy(P,(gx+cx).ravel(),(gy+cy).ravel()).reshape(S.shape)
    if k.sum()<4:k=contains_xy(P.buffer(.5),(gx+cx).ravel(),(gy+cy).ravel()).reshape(S.shape)
    PL=plans(S,k,gx,gy,P,big,rng);C=np.stack([np.minimum(np.abs(S-a_*gx-b_*gy-c),1.1)+.22*(~nd.binary_dilation(m,iterations=3)) for a_,b_,c,m in PL]);w=k.astype('f4');W=np.maximum(nd.uniform_filter(w,3,mode='constant'),1e-3)
    C=np.stack([nd.uniform_filter(np.where(k,c,0),3,mode='constant')/W for c in C]);L=C.argmin(0)
    for _ in range(4):
        V=np.stack([nd.uniform_filter(((L==q)&k).astype('f4'),5,mode='constant') for q in range(len(PL))]);L=(C-.55*V/np.maximum(V.sum(0),1e-3)).argmin(0)
    mi=16 if not big else 14;bad=np.zeros_like(k)
    for q in range(len(PL)):
        l,m=nd.label((L==q)&k);s=np.bincount(l.ravel())
        for t in range(1,m+1):
            if s[t]<mi:bad|=l==t
    if bad.any() and (k&~bad).any():L=L[tuple(nd.distance_transform_edt(~(k&~bad),return_distances=False,return_indices=True))]
    else:L=L[tuple(nd.distance_transform_edt(~k,return_distances=False,return_indices=True))]
    # frontières -> arcs simplifiés
    X0,Y0=i0*.5-430,j0*.5-420;seg=[];h,wd=L.shape
    for r,c in np.argwhere(L[:,1:]!=L[:,:-1]):seg.append(((X0+(c+1)*.5,Y0+r*.5),(X0+(c+1)*.5,Y0+(r+1)*.5)))
    for r,c in np.argwhere(L[1:]!=L[:-1]):seg.append(((X0+c*.5,Y0+(r+1)*.5),(X0+(c+1)*.5,Y0+(r+1)*.5)))
    pie=[P]
    if seg:
        M=unary_union(MultiLineString(seg)).intersection(P.buffer(.8));M=linemerge(M) if M.geom_type=='MultiLineString' else M;A=[g.simplify(1.0) for g in get_parts(M) if g.geom_type=='LineString']
        N=unary_union([*A,P.exterior,*P.interiors]);pie=[g for g in get_parts(polygonize(list(get_parts(N)))) if g.area>.05 and P.buffer(.02).contains(g.representative_point())]
        if abs(sum(g.area for g in pie)-P.area)>.03*P.area+.5:pie=[P]
    # étiquette de chaque morceau : vote raster
    G=[];xx,yy=(gx+cx)[k],(gy+cy)[k];ll=L[k]
    for g in pie:
        t=contains_xy(g,xx,yy)
        if t.sum()>2:q=np.bincount(ll[t]).argmax()
        else:p=g.representative_point();q=L[min(h-1,max(0,int((p.y-Y0)/.5))),min(wd-1,max(0,int((p.x-X0)/.5)))]
        G.append((g,int(q)))
    # fusion des morceaux de même pan
    H=[]
    for q in {q for _,q in G}:
        u=unary_union([g for g,t in G if t==q])
        H+=[(g,q) for g in get_parts(u) if g.area>.05]
    zf=lambda q,x,y:PL[q][0]*(np.asarray(x)-cx)+PL[q][1]*(np.asarray(y)-cy)+PL[q][2]
    lo,hi=float(np.percentile(S[k],1))-.6,float(S[k].max())+.7
    zc=lambda q,x,y:np.clip(zf(q,x,y),lo,hi)
    V=[];F=[];n0=0;M=[];FT=[];tree=STRtree([g for g,_ in H]);bd=P.boundary
    for g,q in H:
        rs=[np.array(r.coords)[:-1,:2] for r in[g.exterior,*g.interiors]];v=np.concatenate(rs);s=[];o=0
        for r in rs:s+=[(o+t,o+(t+1)%len(r)) for t in range(len(r))];o+=len(r)
        D_=dict(vertices=v,segments=np.array(s))
        if len(rs)>1:D_['holes']=np.array([Polygon(r).representative_point().coords[0] for r in rs[1:]])
        try:t=tr.triangulate(D_,'p')
        except Exception:continue
        vv=t['vertices'];V.append(np.c_[vv,zc(q,vv[:,0],vv[:,1])]);F.append(t['triangles']+n0);n0+=len(vv)
        for r in rs:
            for a_,b_ in zip(r,np.roll(r,-1,0)):
                m=(a_+b_)/2;l=np.hypot(*(b_-a_))
                if l<.05 or bd.distance(Point(m))<.06:continue
                e=np.array([b_[1]-a_[1],a_[0]-b_[0]])/l*.1;nb=[j for s_ in(1,-1) for j in tree.query(Point(m+e*s_),predicate='within') if H[j][0] is not g]
                if not nb:continue
                q2=H[nb[0]][1];z1,z2=zc(q,[a_[0],b_[0]],[a_[1],b_[1]]),zc(q2,[a_[0],b_[0]],[a_[1],b_[1]])
                if (z1-z2).max()>.06:
                    out=np.array(H[nb[0]][0].representative_point().coords[0])-m;M.append((a_,b_,np.minimum(z1,z2),np.maximum(z1,z2),(e*(1 if H[nb[0]][0].contains(Point(m+e)) else -1))))
                if np.abs(z1-z2).max()<.35 and nb[0]>[t_ for t_,(gg,_) in enumerate(H) if gg is g][0] and l>1.2: # faîtage : les deux pans descendent de part et d'autre
                    s1=(m-e*3);s2=(m+e*3);o1=q if g.distance(Point(s1))<.05 else q2;o2=q2 if o1==q else q
                    zz=(z1+z2)/2
                    if zf(o1,*s1)<zz.mean()-.03 and zf(o2,*s2)<zz.mean()-.03:FT.append((np.r_[a_,zz[0]],np.r_[b_,zz[1]]))
    v=np.concatenate(V) if V else np.zeros((0,3));f=np.concatenate(F) if F else np.zeros((0,3),int)
    if len(f):p=v[f];nz=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0])[:,2];f=np.where((nz>=0)[:,None],f,f[:,::-1])
    # profil de chaque mur
    pr=[]
    for r in[P.exterior,*P.interiors]:
        q_=np.array(r.coords)[:-1,:2]
        for a_,b_ in zip(q_,np.roll(q_,-1,0)):
            l=np.hypot(*(b_-a_));u=(b_-a_)/max(l,1e-6);nn=np.array([-u[1],u[0]]);ts=np.arange(.05,max(l,.1),.1);ts=ts if len(ts) else np.array([l/2]);pt=a_+u*ts[:,None];lb=np.full(len(ts),-1)
            for s_ in(1,-1):
                qs=points(pt+nn*.05*s_);I=tree.query(qs,predicate='intersects')
                lb[I[0]]=np.where(lb[I[0]]<0,[H[j][1] for j in I[1]],lb[I[0]])
            if (lb<0).all():pr.append((np.array([0,l]),np.repeat(np.median(S[k]),2)));continue
            g_=np.where(lb>=0)[0];lb=lb[g_[np.abs(np.arange(len(lb))[:,None]-g_).argmin(1)]];c=np.where(np.diff(lb)!=0)[0];br=np.r_[0,(ts[c]+ts[c+1])/2,l] if len(c) else np.array([0,l]);T=[];Zz=[]
            for s0,s1,q in zip(br[:-1],br[1:],lb[np.r_[0,c+1]] if len(c) else lb[:1]):
                for s_ in(s0,s1):p=a_+u*s_;T.append(s_);Zz.append(float(zc(q,*p)))
            pr.append((np.array(T),np.array(Zz)))
    # cheminées
    CH=[]
    if not big:
        T_=BR[j0:j0+S.shape[0],i0:i0+S.shape[1]];zp=np.zeros_like(S)
        for q in range(len(PL)):zp=np.where(L==q,zf(q,gx+cx,gy+cy),zp)
        c=np.nan_to_num(T_-zp,nan=0);c=(c>.75)&(c<4.5)&nd.binary_erosion(k);l,m=nd.label(c)
        for t in range(1,m+1):
            e=l==t;ar=e.sum()*.25
            if .25<=ar<=3.5 and len(CH)<14:
                X=np.c_[(gx+cx)[e],(gy+cy)[e]];CH.append((*X.mean(0),float(np.percentile(T_[e],80)),float(zp[e].min()),min(1.5,max(.5,np.sqrt(ar)*.9))))
    return i,(v,f,pr),dict(mur=M,fait=FT,chem=CH,npl=len(H),mae=float(np.abs(S-np.take_along_axis(np.stack([zc(q,gx+cx,gy+cy) for q in range(len(PL))]),L[None],0)[0])[k].mean()))
if __name__=='__main__':
    B=pickle.load(open('data/bat.pkl','rb'));t=time.time();J=[(i,b['P'],b['nature']) for i,b in enumerate(B)]
    if len(sys.argv)>1:J=J[::int(sys.argv[1])]
    with ProcessPoolExecutor(6) as ex:R=list(ex.map(un,J,chunksize=8))
    print(len(R),'toits',sum(len(r[1][1]) for r in R),'triangles',sum(r[2]['npl'] for r in R),'pans',sum(len(r[2]['fait']) for r in R),'faîtages',sum(len(r[2]['chem']) for r in R),'cheminées; écart au LiDAR médian %.2f m p90 %.2f'%tuple(np.percentile([r[2]['mae'] for r in R],[50,90])),round(time.time()-t),'s')
    if len(sys.argv)<2:
        import os,shutil
        if not os.path.exists('data/roofs_drape.pkl'):shutil.copy('data/roofs.pkl','data/roofs_drape.pkl')
        pickle.dump({r[0]:r[1] for r in R},open('data/roofs.pkl','wb'));pickle.dump({r[0]:r[2] for r in R},open('data/toits_plus.pkl','wb'))
