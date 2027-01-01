"""Frontières entre revêtements : lignes lissées au centimètre, petites taches absorbées, joint de pierre ou bordure là où deux matières se rencontrent.
usage : joints.py centre est ...   lit joints/brut/<secteur>/{pave,profil,masque}.png, écrit pave.webp et profil.png
pave.webp : R matière (0-9) x 18 + direction du raccord (0 aucune, 1-16), G sens de pose, B 2 bits de genre (0 rien, 1 rang de pierre, 2 bordure contre la terre ou l'herbe) et 6 bits de distance à la frontière (cm)
Le profil 12 (grande voie en enrobé) devient 15 en ville, le long des voies publiques : bordure de trottoir au bord de la chaussée relevée, absente des allées de parking."""
from PIL import Image
import sys,json,pickle,os,numpy as np,cv2
from concurrent.futures import ThreadPoolExecutor as TP
SERVICE=6;K=4;PAD=48;TT=352;PM=4;cv2.setNumThreads(2)
PR=json.load(open('site/data/profils.json',encoding='utf8'))['profils'];CE=np.zeros(64,'u1');BO=CE.copy()
for k,(n,a,b,*_) in PR.items():CE[int(k)]=a;BO[int(k)]=b
FAM=np.array([0,1,2,3,4,5,6,3,8,9,0,0,0,0,0,0],'u1');TENDRE=np.isin(np.arange(16),(0,5,8))
CAMPAGNE={'ile','villeneuve'};NV=dict(centre=(0,0),gare=(-50,-742),est=(734,-350),ouest=(-742,-50),sudest=(734,-1134),lyon=(1518,-350),sudouest=(-834,-834),ile=(42,742),villeneuve=(-742,734),ligne=(734,434));RUES=json.load(open('site/data/auto.json',encoding='utf8'))['rues']
def proche(ok,*A):
    """chaque case vide prend la valeur de la case remplie la plus proche"""
    if ok.all():return A
    _,l=cv2.distanceTransformWithLabels((~ok).astype('u1'),cv2.DIST_L2,5,labelType=cv2.DIST_LABEL_PIXEL);n=np.zeros(l.max()+1,'i8');n[l[ok]]=np.flatnonzero(ok);i=n[l];return[a.ravel()[i] for a in A]
def secteur(S):
    B='joints/brut/%s/'%S;O='site/data/'+('' if S=='centre' else S+'/');P=cv2.imread(B+'pave.png');F=cv2.imread(B+'profil.png');M=cv2.imread(B+'masque.png').astype('f4')/255;N=P.shape[0];H=N/8
    ID=(F[...,2]/10).round().astype('u1');TY=(P[...,2]/30).round().astype('u1');AN=P[...,1].copy();m=cv2.resize(M,(N,N),interpolation=cv2.INTER_CUBIC);m=cv2.GaussianBlur(m,(0,0),2.5);vert,enr,pav=m[...,1],m[...,0],m[...,2]
    if S not in CAMPAGNE: # voies publiques et allées de service : la plus proche, à largeur égale, dit s'il y a une bordure
        dv=[np.ones((N,N),'u1') for _ in range(2)]
        for r in RUES:
            q=np.cumsum(np.array(r[5:]).reshape(-1,2),0)/10-np.array(NV[S]);cv2.polylines(dv[int(r[0]==SERVICE)],[np.round(np.c_[(q[:,0]+H)*PM-.5,(H-q[:,1])*PM-.5]).astype('i4')],False,0,max(1,int(r[2]*PM)))
        dv=[cv2.distanceTransform(d,cv2.DIST_L2,5) for d in dv];ID[(ID==12)&(dv[0]<=dv[1])&(dv[0]<8*PM)]=15
    # le sol sans revêtement déclaré reçoit ici sa matière (herbe et roche restent au masque)
    lib=(ID==0)&(TY==0)&(vert<.45);TY[lib&(enr>.5)]=1;TY[lib&(enr<=.5)&(pav>.5)]=2
    bat=np.zeros((N,N),'u1');D='data/' if S=='centre' else S+'/data/'
    for b in pickle.load(open(D+'bat.pkl','rb')):
        for g in getattr(b['P'].buffer(0),'geoms',[b['P'].buffer(0)]):
            if not g.is_empty:cv2.fillPoly(bat,[np.round(np.c_[(np.array(g.exterior.coords)[:,0]+H)*PM-.5,(H-np.array(g.exterior.coords)[:,1])*PM-.5]).astype('i4')],1)
    dedans=cv2.erode(bat,np.ones((3,3),'u1'))>0;ID0,TY0=ID.copy(),TY.copy();ok=~dedans;ID,TY,AN=proche(ok,ID,TY,AN)
    e=F[...,0].astype('f4')/40-3.2;ax=F[...,1].astype('f4')/40-3.2;e,ax=proche(F[...,2]>0,e,ax)
    # étiquette : profil de rue (ou matière seule hors des rues) et sens de pose ; l'herbe, la terre et l'enrobé hors des rues n'ont pas de sens
    AN[(ID==0)&np.isin(TY,(0,1,5,6,8))]=0
    def etiq():return np.where(ID>0,ID.astype('i4')*16*256,(TY.astype('i4')+1024)*256)+AN
    def taches(L,aire):
        """une plage plus petite que `aire` m2 est absorbée par sa voisine"""
        u,l=np.unique(L,return_inverse=True);l=l.reshape(L.shape).astype('i4');pet=np.zeros(L.shape,bool)
        for k in range(len(u)):
            q=(l==k).astype('u1');y,x=np.where(q.any(1))[0],np.where(q.any(0))[0];s=(slice(y[0],y[-1]+1),slice(x[0],x[-1]+1));n,co,st,_=cv2.connectedComponentsWithStats(q[s],connectivity=4);p=st[:,4]<aire*PM*PM;p[0]=False;pet[s]|=p[co]
        return pet
    for aire in(2.,7.): # d'abord les taches de matière, puis les éclats d'orientation à l'intérieur d'une même matière
        pet=taches(np.where(ID>0,ID.astype('i4')*16,TY),aire);ID,TY,AN=proche(~pet,ID,TY,AN)
    # même soin pour le bord de chaussée : ligne adoucie, éclats de moins de 6 m2 rendus à ce qui les entoure
    e=cv2.GaussianBlur(e,(0,0),1.8);nu=cv2.dilate(bat,np.ones((3,3),'u1'))>0
    for _ in range(2):
        for sg in(-1,1):
            q=((e*sg>0)&(ID>0)&~nu).astype('u1');n,co,st,_c=cv2.connectedComponentsWithStats(q,connectivity=4);p=st[:,4]<6*PM*PM;p[0]=False;p=p[co];e[p]=-sg*np.maximum(np.abs(e[p]),.45)
    e=np.where(np.abs(e)<3.1,cv2.GaussianBlur(e,(0,0),1.),e)
    L=etiq();pet=taches(L,7.);AN=proche(~pet,AN)[0];L=etiq()
    u,l=np.unique(L,return_inverse=True);l=l.reshape(L.shape).astype('i4');sID=np.zeros(len(u),'u1');sTY=sID.copy();prem=np.unique(l,return_index=True)[1];sID=ID.ravel()[prem];sTY=TY.ravel()[prem]
    nl=l.copy();di=np.full((N,N),.36,'f4');au=l.copy()
    def tuile(ij):
        i,j=ij;y0,x0=i*TT,j*TT;y1,x1=min(N,y0+TT),min(N,x0+TT);a=l[max(0,y0-PAD):y1+PAD,max(0,x0-PAD):x1+PAD];oy,ox=y0-max(0,y0-PAD),x0-max(0,x0-PAD);v=np.unique(a)
        if len(v)==1:return
        best=sec=None
        h,w=a.shape;G=np.full((h*K,w*K),-1.,'f4');I=np.zeros((h*K,w*K),'i4')
        for k in v:
            g=cv2.GaussianBlur((a==k).astype('f4'),(0,0),2.6);g=cv2.resize(g,(w*K,h*K),interpolation=cv2.INTER_CUBIC);q=g>G;G[q]=g[q];I[q]=k
        # au centre de chaque case : étiquette, distance au plus proche point d'une autre étiquette, et laquelle
        cy=np.arange(oy,oy+y1-y0)*K+K//2;cx=np.arange(ox,ox+x1-x0)*K+K//2;cel=I[np.ix_(cy,cx)];dd=np.full(cel.shape,9.,'f4');aa=cel.copy()
        for k in np.unique(cel):
            q=(I==k).astype('u1')
            if q.all():continue
            d,lb=cv2.distanceTransformWithLabels(q,cv2.DIST_L2,5,labelType=cv2.DIST_LABEL_PIXEL);n=np.zeros(lb.max()+1,'i4');z=q==0;n[lb[z]]=I[z];d=cv2.distanceTransform(q,cv2.DIST_L2,cv2.DIST_MASK_PRECISE);s=cel==k;dd[s]=d[np.ix_(cy,cx)][s];aa[s]=n[lb[np.ix_(cy,cx)]][s]
        nl[y0:y1,x0:x1]=cel;di[y0:y1,x0:x1]=np.minimum((dd-.5)/(K*PM),.36);au[y0:y1,x0:x1]=aa
    R=range((N+TT-1)//TT)
    with TP(6) as ex:list(ex.map(tuile,[(i,j) for i in R for j in R]))
    nID,nTY=sID[nl],sTY[nl];nAN=(u[nl]%256).astype('u1');mat=lambda a,b:np.where(a>0,np.where(e<0,CE[a],BO[a]),b);m0,m1=FAM[mat(nID,nTY)],FAM[mat(sID[au],sTY[au])]
    vg=vert>.45;t0,t1=TENDRE[m0],TENDRE[m1];ec=np.abs(u[nl]%256-u[au]%256);memeA=np.minimum(ec,255-ec)<10;J=np.zeros((N,N),'u1');J[(m0!=m1)&~t0&~t1]=1;J[(m0==m1)&~memeA&np.isin(m0,(2,3,4))]=1
    if S not in CAMPAGNE:J[t0!=t1]=2
    J[(m0==1)&(m1==1)]=0
    d3=lambda T:np.where(T==7,3,np.where(T==9,3,T));nTY=np.where(nID>0,d3(np.where(e<0,CE[nID],BO[nID])),nTY).astype('u1')
    os.makedirs(O,exist_ok=True);P2=P.copy();P2[...,2]=nTY*30;P2[...,1]=nAN;F2=np.dstack([((e.clip(-3.18,3.18)+3.2)*40).round(),((ax.clip(-3.18,3.18)+3.2)*40).round(),nID*10.]).astype('u1');F2[nID==0]=(0,255,0)
    P2[dedans]=P[dedans];F2[dedans]=F[dedans];w=dedans&(cv2.erode(dedans.astype('u1'),np.ones((5,5),'u1'))==0);P2[w,2]=nTY[w]*30;P2[w,1]=nAN[w];di[cv2.erode(dedans.astype('u1'),np.ones((5,5),'u1'))>0]=.36
    F2[w]=np.where((nID[w]>0)[:,None],np.c_[((e[w].clip(-3.18,3.18)+3.2)*40).round(),((ax[w].clip(-3.18,3.18)+3.2)*40).round(),nID[w]*10.],np.array([0,255,0.])).astype('u1')
    di=np.maximum(di,0);J[di>=.35]=0;JT=(J*64+np.round(di*100)).clip(0,255).astype('u1')
    def sens(c,w):
        # direction de la ligne (tenseur de structure lissé sur 1 m), en seize crans : les joints entre pierres restent d'équerre
        c=cv2.GaussianBlur(c.astype('f4'),(0,0),1.);gx,gy=cv2.Sobel(c,cv2.CV_32F,1,0),-cv2.Sobel(c,cv2.CV_32F,0,1);b=lambda q:cv2.GaussianBlur(q*w,(0,0),4.);a=.5*np.arctan2(2*b(gx*gy),b(gx*gx)-b(gy*gy))+np.pi/2
        return (np.round((a%np.pi)/np.pi*16)%16).astype('u1')+1
    G=np.where((di<.34)&(J>0),sens(di,1.),np.where((nID>0)&(e>-.2)&(e<.6),sens(e,np.exp(-(e/.5)**2).astype('f4')),0)).astype('u1');G[dedans]=0;JT=np.dstack([np.zeros_like(JT),G*15,JT])
    cv2.imwrite(O+'profil.png',F2,[cv2.IMWRITE_PNG_COMPRESSION,9]);TYF=(P2[...,2]/30.).round().astype('u1');assert TYF.max()<10;Q=np.dstack([TYF*18+G,P2[...,1],JT[...,2]])
    Image.fromarray(Q.copy()).save(O+'pave.webp',lossless=True,quality=75,method=4,exact=True) # sans perte, deux fois plus léger que le PNG
    v=~dedans;print(S,N,'étiquettes',len(u),'| cases changées %.1f %%'%(100*((nID!=ID0)|(nTY!=TY0))[v].mean()),'| frontières m : pierre %.0f, bordure %.0f'%tuple(((J==k)&(di<.125)&v).sum()/PM/PM/.25 for k in(1,2)),'|',*(os.path.getsize(O+n)//1024 for n in('pave.webp','profil.png')),'Ko',flush=True)
if __name__=='__main__':
    for s in sys.argv[1:]:secteur(s)
