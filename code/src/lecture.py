"""Lecture des façades : photo redressée (4 cm/px) -> relevé (étages, travées, volets, garde-corps, bandeaux, devantures, teintes).
Sortie data/fac/releve.pkl : {mur: dict(...)} ; x depuis a (m), z depuis le pied de la façade (m). vu=0 : ouverture complétée par régularité."""
import numpy as np,cv2,pickle,sys,time
from scipy import ndimage as nd
from concurrent.futures import ProcessPoolExecutor
R=.04
def lab(im):return cv2.cvtColor((im[...,::-1] if False else im).astype('f4')/255,cv2.COLOR_BGR2LAB)
def hexa(l):return cv2.cvtColor(np.array([[l]],'f4'),cv2.COLOR_LAB2RGB)[0,0].clip(0,1)
def groupe(v,p,tol):
    """regroupe des valeurs 1D pondérées ; -> liste (centre, indices)"""
    o=np.argsort(v);G=[];c=[]
    for i in o:
        if c and v[i]-np.average(v[c],weights=p[c])>tol:G.append(c);c=[]
        c.append(i)
    if c:G.append(c)
    return [(float(np.average(v[g],weights=p[g])),np.array(g)) for g in G]
def lit(im,L,Hm):
    h,w=im.shape[:2];A=lab(cv2.bilateralFilter(im,5,28,3));H=h*R;zr=lambda r:H-r*R
    up=A[:int(max(20,h-4.2/R))] if h*R>6 else A;q=up.reshape(-1,3);hist,e=np.histogram(q[:,0],50,(0,100));hist=nd.gaussian_filter1d(hist.astype(float),1.5);pic=e[hist.argmax()]+1;med=np.median(q[np.abs(q[:,0]-pic)<9],0)
    # fond local de mur : médiane haute large
    s=cv2.resize(A,(max(8,w//6),max(8,h//6)),interpolation=cv2.INTER_AREA);bg=np.dstack([nd.percentile_filter(s[...,k],62 if k==0 else 50,size=(15,17)) for k in range(3)]);bg=cv2.resize(bg.astype('f4'),(w,h),interpolation=cv2.INTER_LINEAR)
    D=np.clip(np.sqrt((((A-bg)*np.array([1,1.3,1.3]))**2).sum(2)),0,45)
    gx=np.abs(cv2.Sobel(A[...,0],cv2.CV_32F,1,0,ksize=3))/8;gy=np.abs(cv2.Sobel(A[...,0],cv2.CV_32F,0,1,ksize=3))/8;gx=np.minimum(gx,6);gy=np.minimum(gy,6);gx=nd.maximum_filter1d(gx,3,1);gy=nd.maximum_filter1d(gy,3,0)
    I=lambda a:np.pad(np.cumsum(np.cumsum(a.astype('f8'),0),1),((1,0),(1,0)));ID,IX,IY=I(D),I(gx),I(gy);B=[]
    ys0=np.arange(2,h-2,2);xs0=np.arange(2,w-2,2)
    for wm in(.8,1.,1.2,1.45,1.7):
        for hm in(1.1,1.5,1.9,2.3,2.7):
            if hm<wm*.95:continue
            a,b=int(wm/R),int(hm/R);m=4;ys=ys0[(ys0>m)&(ys0<h-b-m)];xs=xs0[(xs0>m)&(xs0<w-a-m)]
            if not len(ys) or not len(xs):continue
            Y,X=np.ix_(ys,xs);S=lambda J,y0,y1,x0,x1:(J[y1,x1]-J[y0,x1]-J[y1,x0]+J[y0,x0])
            din=S(ID,Y,Y+b,X,X+a)/(a*b);dl=S(ID,Y,Y+b,X-m-1,X-1)/(m*b);dr=S(ID,Y,Y+b,X+a+1,X+a+m+1)/(m*b);dt=S(ID,Y-m-1,Y-1,X,X+a)/(m*a);db=S(ID,Y+b+1,Y+b+m+1,X,X+a)/(m*a)
            el=S(IX,Y,Y+b,X-1,X+1)/(2*b);er=S(IX,Y,Y+b,X+a-1,X+a+1)/(2*b);et=S(IY,Y-1,Y+1,X,X+a)/(2*a);eb=S(IY,Y+b-1,Y+b+1,X,X+a)/(2*a)
            sc=(din-.5*(dl+dr)*.7-.25*(dt+db)*.6)*.22+1.1*np.minimum(el,er)+.5*(el+er)+.8*np.minimum(et,eb)+.3*(et+eb);sc=sc*(1+.06*np.log(a*b/600))
            M=(sc==nd.maximum_filter(sc,9))&(sc>3.6)
            for i,j in zip(*np.where(M)):B.append((sc[i,j],xs[j]*R,(xs[j]+a)*R,H-(ys[i]+b)*R,H-ys[i]*R,din[i,j]))
    out=dict(L=L,H=H,haut=Hm)
    B=sorted(B,reverse=True)[:900];K=[]
    for b in B:
        if all(min(b[2],k[2])-max(b[1],k[1])<.12 or min(b[4],k[4])-max(b[3],k[3])<.12 for k in K):K.append(b)
        if len(K)>90:break
    K=np.array(K).reshape(-1,6);et=[]
    if len(K):
        thr=max(3.6,.55*np.percentile(K[:,0],85));K=K[K[:,0]>thr]
        E=K[(K[:,3]+K[:,4])/2>3.1 if H>5.2 else np.zeros(len(K),bool)]
        if len(E):
            for c,g in groupe((E[:,3]+E[:,4])/2,E[:,0],.75):et.append([c,E[g]])
    # étages : on garde les niveaux cohérents, distants d'au moins 2,3 m
    et.sort(key=lambda t:-t[1][:,0].sum());N=[]
    for c,g in et:
        if all(abs(c-n[0])>2.2 for n in N) and g[:,0].sum()>.22*et[0][1][:,0].sum():N.append((c,g))
    N.sort();N=[n for n in N if not(n[0]<4.4 and np.average(n[1][:,3],weights=n[1][:,0])<2.95)];F=[];N2=[]
    for c,g in N:
        z0,z1=np.average(g[:,3],weights=g[:,0]),np.average(g[:,4],weights=g[:,0]);b,m=max(8,int((z1-z0)/R)),4;P=[]
        for dz in(-5,0,5):
            y=int((H-z1)/R)+dz
            if y<m+1 or y+b+m+2>h:continue
            for wm in(.8,.95,1.1,1.3,1.5):
                a=int(wm/R);x=np.arange(m+2,w-a-m-2)
                if len(x)<4:continue
                S=lambda J,y0,y1,x0,x1:(J[y1,x1]-J[y0,x1]-J[y1,x0]+J[y0,x0]);q=.22*(S(ID,y,y+b,x,x+a)/(a*b)-.6*(S(ID,y,y+b,x-m-1,x-1)+S(ID,y,y+b,x+a+1,x+a+m+1))/(2*m*b));el,er=S(IX,y,y+b,x-1,x+1)/(2*b),S(IX,y,y+b,x+a-1,x+a+1)/(2*b);et=S(IY,y-1,y+1,x,x+a)/(2*a);eb=S(IY,y+b-1,y+b+1,x,x+a)/(2*a);sc=q+1.1*np.minimum(el,er)+.5*(el+er)+.7*np.minimum(et,eb)+.3*(et+eb)
                l_=np.full(w,-9.);l_[x+a//2]=sc;P.append((l_,wm,dz))
        if not P:continue
        A_=np.array([p_[0] for p_ in P]);k=A_.argmax(0);v=A_.max(0);pk=np.where((v==nd.maximum_filter1d(v,31))&(v>-5))[0];ba=np.median(v[v>-5]);st=np.percentile(g[:,0],60);se=ba+.42*max(st-ba,1.2);pk=pk[v[pk]>max(se,1.9)];pk=pk[np.argsort(-v[pk])];Kx=[]
        for x in pk:
            if all(abs(x-y_)*R>1.45 for y_ in Kx):Kx.append(x)
        if Kx:N2.append((c,np.array([(v[x],x*R-P[k[x]][1]/2,x*R+P[k[x]][1]/2,z0-P[k[x]][2]*R,z1-P[k[x]][2]*R,0) for x in Kx])))
    N=N2
    if N:
        T=np.concatenate([g for _,g in N]);fl=np.concatenate([np.full(len(g),i) for i,(_,g) in enumerate(N)]);col=groupe((T[:,1]+T[:,2])/2,T[:,0],.55);nb=len(N);C=[(c,g) for c,g in col if len(set(fl[g]))>=max(1,.4*nb)];
        # colonnes trop proches : garder la plus forte
        C.sort(key=lambda t:-T[t[1],0].sum());Q=[]
        for c,g in C:
            if all(abs(c-k[0])>1.45 for k in Q):Q.append((c,g))
        Q.sort(key=lambda t:t[0])
        while len(Q)>3: # colonne parasite entre deux travées régulières
            d=np.diff([q[0] for q in Q]);md=np.median(d);i=int(d.argmin())
            if d[i]>.6*md:break
            Q.pop(i if T[Q[i][1],0].sum()/1<T[Q[i+1][1],0].sum() else i+1)
        # travées manquantes : prolongement régulier là où l'image montre des reliefs non classés
        EX=[]
        if len(Q)>=3 and w*R>9:
            cs=[q[0] for q in Q];d=np.diff(cs);md=float(np.median(d));en=lambda x:float(np.mean([(gx+gy)[int((H-n_)/R)-22:int((H-n_)/R)+22,max(0,int((x-.7)/R)):int((x+.7)/R)].mean() if int((H-n_)/R)>24 else np.nan for n_,_ in N if int((H-n_)/R)>24] or [0]));re=np.nanmedian([en(x) for x in cs])
            if md<5.2:
                t=[]
                for a_,b_ in zip(cs[:-1],cs[1:]):
                    k=int(round((b_-a_)/md));t+=[a_+(b_-a_)*j/k for j in range(1,k)] if k>1 else []
                x=cs[0]-md
                while x>.9:t.append(x);x-=md
                x=cs[-1]+md
                while x<w*R-.9:t.append(x);x+=md
                EX=[x for x in t if en(x)>.30*re]
        for i,(c,g) in enumerate(N):
            z0,z1=np.average(g[:,3],weights=g[:,0]),np.average(g[:,4],weights=g[:,0]);la=float(np.median(g[:,2]-g[:,1]));fen=[]
            for cx,cg in Q:
                m=[k for k in cg if fl[k]==i]
                if m:k=max(m,key=lambda k:T[k,0]);fen.append((float((cx*2+(T[k,1]+T[k,2])/2)/3),la,1))
                elif len(set(fl[cg]))>=.5*nb and len(g)>=.35*len(Q):fen.append((float(cx),la,0))
            if len(fen)>=.5*len(Q):fen=sorted(fen+[(float(x),la,0) for x in EX],key=lambda t:t[0])
            if not fen:continue
            f=dict(z0=float(z0),z1=float(z1),w=la,fen=fen);r=lambda z:int(np.clip((H-z)/R,0,h-1));sl=slice(r(z1-.15),max(r(z1-.15)+3,r(z0+.25)));wc=np.median(A[sl].reshape(-1,3),0);vol=[];gc=[];lg=[]
            for x,l,v in fen:
                if not v:continue
                a,b=int((x-l/2)/R),int((x+l/2)/R);k=int(.42*l/R)
                for p0,p1 in((a-k-1,a-2),(b+2,b+k+1)):
                    if p0>=0 and p1<w:
                        p=A[sl,p0:p1].reshape(-1,3);m=np.median(p,0);ab=A[r(z1+.62):max(r(z1+.62)+3,r(z1+.22)),max(0,a-22):b+22].reshape(-1,3);rf=np.median(ab,0) if len(ab) else wc;rf=rf if abs(rf[0]-med[0])<22 else med;vol.append((float(np.sqrt((((m-rf)*[1,1.4,1.4])**2).sum())),*m))
                p=slice(r(z0+.85),max(r(z0+.85)+2,r(z0-.02)));gc.append(float(gx[p,max(0,a):b].mean()-gx[sl,max(0,a):b].mean()*.8));e=[slice(max(0,a-22),max(1,a-6)),slice(min(w-2,b+6),min(w-1,b+22))];lg+=[float(D[p,q].mean()-D[sl,q].mean()) for q in e if q.stop-q.start>4]
            v=np.array(vol)
            if len(v)>1 and np.median(v[:,0])>14:c_=np.median(v[v[:,0]>8,1:],0);f['volet']=hexa([np.clip(c_[0],22,86),c_[1]*1.15,c_[2]*1.15]).tolist()
            if gc and (np.median(gc)>.75 or z1-z0>2.35):f['garde']=2 if lg and np.median(lg)>7 and len(fen)>1 else 1
            # balcon filant : barreaudage continu entre les fenêtres, absent plus haut
            xs=sorted(x for x,_,_ in fen);mi=[(a+b)/2 for a,b in zip(xs[:-1],xs[1:]) if 1.6<b-a<5.5]
            if len(mi)>1:
                e=lambda za,zb_:np.array([(gx+.6*gy)[r(zb_):r(za)+1,max(0,int((x-.35)/R)):int((x+.35)/R)+1].mean() for x in mi]);ba=e(z0+.05,z0+.85);ha=e(z0+1.05,z0+1.7);dn=np.array([A[r(z0+.85):r(z0+.05)+1,max(0,int((x-.35)/R)):int((x+.35)/R)+1,0].mean()-A[r(z0+1.7):r(z0+1.05)+1,max(0,int((x-.35)/R)):int((x+.35)/R)+1,0].mean() for x in mi])
                if np.median(ba)>1.45*np.median(ha)+.12 and np.median(dn)<-2.5:f['garde']=2
            F.append(f)
    fi=[f for f in F if f.get('garde')==2]
    for f in fi[1:-1]:f['garde']=1 # au plus deux balcons filants : premier et dernier relevés
    out['etages']=F
    # teinte du mur (exposition ramenée à une moyenne commune) et appareil de pierre
    c=np.array([np.clip(77+(med[0]-62)*.40,64,90),np.clip(med[1]*.7+2.,1.5,8),np.clip(med[2]*1.05+1,9,27)]);c[2]=max(c[2],c[1]*1.5+5);out['mur']=hexa(c).tolist()
    pr=gy.mean(1)-nd.gaussian_filter1d(gy.mean(1),12);ps=np.abs(np.fft.rfft(pr*np.hanning(len(pr))));fq=np.fft.rfftfreq(len(pr),R);b=(fq>2.)&(fq<4.2);out['joint']=float(ps[b].max()/np.median(ps[fq>1])) if b.any() and (fq>1).any() else 0.
    # bandeaux horizontaux
    ma=np.ones((h,w),bool)
    for f in F:
        for x,l,_ in f['fen']:ma[max(0,int((H-f['z1']-.2)/R)):int((H-f['z0']+.2)/R),max(0,int((x-l*.9)/R)):int((x+l*.9)/R)]=0
    n=ma.sum(1);p=np.where(n>w*.25,(gy*ma).sum(1)/np.maximum(n,1),0);co=np.where(n>w*.25,((gy>1.1)&ma).sum(1)/np.maximum(n,1),0);pk=(p==nd.maximum_filter1d(p,21))&(co>.5)&(np.arange(h)>12);bd=[(p[i],float(zr(i))) for i in np.where(pk)[0] if zr(i)>2.6];li=[2.6]+[(f['z0']+f['z1'])/2 for f in F]+[H+1];out['bandeaux']=[max(q)[1] for a_,b_ in zip(li[:-1],li[1:]) for q in[[t for t in bd if a_<t[1]<=b_]] if q]
    # rez-de-chaussée : intervalles d'ouvertures
    z1=min([f['z0'] for f in F],default=min(H,4.6))-.35;z1=min(z1,4.8);r=lambda z:int(np.clip((H-z)/R,0,h-1));y0,y1=r(min(2.5,H*.8)),r(.55);bz=A[y0:y1];wl=med if H>6 else np.median(A.reshape(-1,3),0);d=np.sqrt((((bz-wl)*[.8,1.3,1.3])**2).sum(2));gm=bz.reshape(-1,3);hg,eg=np.histogram(gm[:,0],40,(0,100));clair=gm[gm[:,0]>np.percentile(gm[:,0],55)];mg=np.median(clair,0);d2=np.sqrt((((bz-mg)*[.8,1.3,1.3])**2).sum(2));so=((bz[...,0]<30)|(d2>13)) if mg[0]>34 else np.ones(d.shape,bool);cv=((d>17)&so).mean(0);cv=nd.median_filter(cv,9);o=cv>.52;o=nd.binary_closing(np.pad(o,12),iterations=6)[12:-12];o=nd.binary_opening(o,iterations=7);l,k=nd.label(o);G=[]
    for i in range(1,k+1):
        xs=np.where(l==i)[0];x0,x1=xs[0]*R,(xs[-1]+1)*R;s_=slice(xs[0],xs[-1]+1);t=x1-x0;ba=A[r(.45):r(.12),s_];bas=(np.sqrt((((ba-wl)*[.8,1.3,1.3])**2).sum(2))>17).mean() if ba.size else 0;en=A[r(min(z1,3.75)):r(min(z1-.2,3.0))+1,s_].reshape(-1,3);co=np.median(en,0) if len(en) else wl;ci=np.median(A[y0:y1,s_].reshape(-1,3),0)
        G.append(dict(x0=float(x0),x1=float(x1),t='vitrine' if t>2.1 else ('porte' if bas>.5 else 'fenetre'),ens=hexa([co[0],co[1]*1.1,co[2]*1.1]).tolist() if np.sqrt((((co-wl)*[.8,1.3,1.3])**2).sum())>15 else None,col=hexa([np.clip(ci[0],14,60),ci[1]*1.2,ci[2]*1.2]).tolist()))
    out['rdc']=G;out['zr']=float(z1);return out
def un(a):
    i,m=a;im=cv2.imread(f'data/fac/w{i}.jpg')
    if im is None or min(im.shape[:2])<30:return i,None
    try:r=lit(im,float(m['L']),float(m['z1']-m['z0']));r.update(src=m['src'],cov=m['cov'],z0=float(m['z0']));return i,r
    except Exception as e:return i,repr(e)
if __name__=='__main__':
    M=pickle.load(open('data/fac/meta.pkl','rb'));t=time.time();T=[int(x) for x in sys.argv[1:]]
    J=[(i,m) for i,m in M.items() if not T or i in T]
    with ProcessPoolExecutor(5) as e:O=list(e.map(un,J,chunksize=4))
    er=[o for o in O if isinstance(o[1],str)];print('erreurs',len(er),er[:3]);O={i:r for i,r in O if isinstance(r,dict)};print(len(O),'%.0fs'%(time.time()-t),'fenêtres',sum(len(f['fen']) for r in O.values() for f in r['etages']),'dont complétées',sum(1 for r in O.values() for f in r['etages'] for q in f['fen'] if not q[2]))
    if not T:pickle.dump(O,open('data/fac/releve.pkl','wb'))
    else:
        R_=[]
        for i,r in O.items():
            a=cv2.imread(f'data/fac/w{i}.jpg');h=a.shape[0];b=np.full_like(a,0);b[:]=(np.array(r['mur'])[::-1]*255);y=lambda z:int(h-z/R);X=lambda x:int(x/R)
            for z in r['bandeaux']:cv2.line(b,(0,y(z)),(b.shape[1],y(z)),(150,190,210),2)
            for f in r['etages']:
                for x,l,v in f['fen']:
                    p=(X(x-l/2),y(f['z1'])),(X(x+l/2),y(f['z0']))
                    if 'volet' in f:
                        for q in(-1,1):cv2.rectangle(b,(X(x+q*l*.75-l/4),y(f['z1'])),(X(x+q*l*.75+l/4),y(f['z0'])),tuple(float(k*255) for k in f['volet'][::-1]),-1)
                    cv2.rectangle(b,*p,(70,60,50) if v else (70,60,130),-1);cv2.rectangle(a,*p,(0,0,255) if v else (255,0,255),2)
                    if f.get('garde'):e=l*.65 if f['garde']==1 else 9;cv2.rectangle(b,(X(max(0,x-e)),y(f['z0']+.9)),(X(x+e),y(f['z0'])),(20,20,20),1)
            for g in r['rdc']:cv2.rectangle(b,(X(g['x0']),y(2.7)),(X(g['x1']),y(.1)),tuple(float(k*255) for k in g['col'][::-1]),-1);(g['ens'] and cv2.rectangle(b,(X(g['x0']),y(3.5)),(X(g['x1']),y(2.8)),tuple(float(k*255) for k in g['ens'][::-1]),-1))
            c=np.vstack([a,b]);k=560/c.shape[0];c=cv2.resize(c,None,fx=k,fy=k,interpolation=cv2.INTER_AREA)[:,:900];cv2.putText(c,f"{i} j{r['joint']:.1f}",(3,12),0,.4,(0,0,255),1);R_.append(c)
        rows=[];row=[];w=0
        for c in R_:
            if w+c.shape[1]>1900:rows.append(row);row=[];w=0
            row.append(c);w+=c.shape[1]
        rows.append(row);o=[np.hstack(r) for r in rows];mw=max(x.shape[1] for x in o);cv2.imwrite('prev/lect1.jpg',np.vstack([np.pad(x,((0,6),(0,mw-x.shape[1]),(0,0))) for x in o]))
