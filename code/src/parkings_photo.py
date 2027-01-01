"""Voitures garées des parkings encore vides : repérées une à une sur l'orthophoto IGN (20 cm), dans les parkings de surface d'OpenStreetMap.
-> voies/parcs.json [x, y, axe] en Lambert-93 centré (845000, 6318600). Modèle et couleur des voitures restent inventés."""
import json,sys,numpy as np,cv2
from shapely.geometry import Polygon,Point
from shapely.strtree import STRtree
S='. gare est ouest sudest lyon sudouest ile villeneuve ligne'.split();B=[(0,0),(-50,-742),(734,-350),(-742,-50),(734,-1134),(1518,-350),(-834,-834),(42,742),(-742,734),(734,434)]
CA,CB=.9997124573502831,.022875006495194558;C2=CA*CA+CB*CB
def places(V='site/data/vie.json'):P=np.array(json.load(open(V,encoding='utf8'))['parc']).reshape(-1,5);return np.c_[(CA*P[:,0]+CB*P[:,2])/C2,(CB*P[:,0]-CA*P[:,2])/C2]
IM={}
def photo(c):
    L=[i for i,o in enumerate(B) if max(abs(c.x-o[0]),abs(c.y-o[1]))<388];i=max(L);s=S[i]
    if s not in IM:IM[s]=cv2.imread((s+'/' if i else '')+'data/ortho.png')
    return IM[s],B[i][0]-(472 if i else 430),B[i][1]+(522 if i else 480)
def noyau(a,l,w):
    a=float(a)
    n=33;K=cv2.boxPoints(((n//2*16,n//2*16),(l*80,w*80),-a)).astype(int);M=np.zeros((n,n),'u1');cv2.fillPoly(M,[K],255,cv2.LINE_AA,4);return M.astype('f4')/255
def cherche(q,bord=.6,seuil=.08,angles=(0,180),pas=7.5):
    I,x0,y0=photo(q.centroid);a,b,c,e=q.bounds;m=9;u,v=max(0,int((a-m-x0)*5)),max(0,int((y0-e-m)*5));V=I[v:int((y0-b+m)*5),u:int((c+m-x0)*5)];h,w=V.shape[:2]
    L=cv2.cvtColor(V,cv2.COLOR_BGR2LAB).astype('f4');pix=lambda G:((np.array(G)[:,:2]-[x0+u/5,y0-v/5])*[5,-5]).astype(np.int32)
    Z=np.zeros((h,w),'u1');cv2.fillPoly(Z,[pix(q.buffer(bord).exterior.coords)],1);dedans=Z>0
    g=V.astype('f4');vert=(g[...,1]>g[...,2]*1.02+2)&(g[...,1]>g[...,0]*1.0);vert=cv2.morphologyEx(vert.astype('u1'),cv2.MORPH_OPEN,np.ones((5,5),'u1'));vert=cv2.dilate(vert,np.ones((3,3),'u1'))>0
    sol=dedans&~vert&(L[...,0]>70)
    if sol.sum()<200:return [],V,pix
    # clarté du sol, localement
    l0=np.median(L[sol],0);k=(0,0);p=(sol&(abs(L[...,0]-l0[0])<38)).astype('f4');G=np.stack([cv2.GaussianBlur(L[...,i]*p,k,30)/np.maximum(cv2.GaussianBlur(p,k,30),1e-3) for i in range(3)],-1)
    D=np.minimum(np.maximum(abs(L[...,0]-G[...,0])-12,0)+1.8*np.maximum(np.hypot(L[...,1]-G[...,1],L[...,2]-G[...,2])-6,0),34)/34;D[vert]=.25
    # nappes sombres plus larges qu'une voiture : ombres portées et arbres
    nap=((L[...,0]<G[...,0]-14)|vert).astype('u1');nap=cv2.dilate(cv2.morphologyEx(nap,cv2.MORPH_OPEN,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(17,17))),np.ones((5,5),'u1'))>0;D[nap]=0
    A=np.arange(*angles,pas);R=[]
    ho=cv2.filter2D(nap.astype('f4'),-1,np.ones((7,7),'f4')/49)>.3
    for an in A:
        ka=noyau(an,4.3,1.7);kb=noyau(an,5.2,2.7)-noyau(an,4.7,2.15);R.append(cv2.filter2D(D,-1,ka/ka.sum())-.85*cv2.filter2D(D,-1,np.maximum(kb,0)/np.maximum(kb,0).sum()))
    R=np.array(R);R[:,~dedans|ho]=-1
    # axes dominants du parking
    top=np.sort(R.reshape(len(A),-1),1)[:,-max(40,int(dedans.sum()*.01)):].mean(1);top=(top-top.min())/max(np.ptp(top),1e-6);R+=.06*top[:,None,None]
    O=[];F=np.ones((h,w),bool);M=R.max(0);T=.20+seuil
    while 1:
        y,x=np.unravel_index(np.argmax(np.where(F,M,-1)),M.shape)
        if M[y,x]<T or not F[y,x]:break
        an=A[int(R[:,y,x].argmax())];O.append((x0+(u+x)/5,y0-(v+y)/5,np.radians(an),float(M[y,x])))
        H=np.zeros((h,w),'u1');cv2.fillPoly(H,[cv2.boxPoints(((float(x),float(y)),(4.6*5,3.7*5),-float(an))).astype(np.int32)],1);F&=H==0;F[y,x]=False
    K=[]
    for o in O:# deux voitures ne se chevauchent pas
        r=Polygon(cv2.boxPoints((o[:2],(4.3,1.75),np.degrees(o[2]))))
        if all(r.intersection(k).area<.9 for k,_ in K):K.append((r,o))
    return [o for _,o in K],V,pix
# tri à l'oeil des détections, parking par parking (numéro du parking par surface décroissante) : détections gardées, voitures ajoutées (pixels de la planche), places redressées ou non
GARDE={0:(11,6,37,23,15),3:(199,220,203,207,200,226,215,216,210,228,208,211,209,201,204,217,221,218,227,224,229,214,206,219,223),4:(241,236,244,238,240,251,249,265,235,243,250,263,259,245,247,237,255,254,256,248,257,246,242,268,261),5:tuple(range(269,297)),6:(298,299,297,305,302,304,308,309,306,300,312,315),7:(321,324,318,328,322,319),8:(334,335,342,339,337,338,341),9:(353,344,361,354,350,363,356,358,348,352,355),11:(384,379,380,387,383,382,385),12:(400,394,404,396,395,397,408,401,390,391,398,392,402),14:(416,415,421,426,419,425,420,418,417),16:(455,456,458,459,464,460,452,453,449,448,454,461,462,450),22:tuple(range(498,510)),23:(510,512),24:(515,520,522,521,523)}
AJOUT={5:((360,430),(372,415)),6:((305-40,1535-1280-30),(206,455)),7:((160,360),(155,410),(300,275),(325,265)),8:((210,300),(226,299)),9:((312,130),(312,156),(312,181),(335,355)),11:((225,190),(225,230),(145,155)),16:((430,152),(350,365),(375,345),(400,330),(437,300),(295,410)),17:((310,247),),22:((345,365),(180,335),(235,178)),23:((410,450),(455,422),(490,400),(370,505),(345,530),(412,180),(445,222),(480,290))}
RANG={2:([(108,570),(168,475),(235,365),(330,215),(400,130),(470,78)],2.9,.8),10:([(298,75),(105,575)],2.7,.85)}
LIBRE=(5,16)
def boite(x,y,a):return Polygon(cv2.boxPoints(((float(x),float(y)),(4.3,1.75),float(np.degrees(a)))))
if __name__=='__main__':
    J=places('ref/parcs_av_vie.json');T=STRtree([Point(*p) for p in J]);d=json.load(open('v/recens.json'));E=[(Polygon(g).buffer(0),t) for g,t in d['park']]
    E=[(q,t) for q,t in E if q.area>=250 and t.get('parking') not in('underground','multi-storey','rooftop') and any(max(abs(q.centroid.x-a),abs(q.centroid.y-b))<386 for a,b in B) and len(T.query(q,predicate='contains'))<.15*q.area/27]
    E.sort(key=lambda e:-e[0].area);W=[];N=[];n0=0;TA=640;rng=np.random.default_rng(7)
    for i,(q,t) in enumerate(E):
        O,V,pix=cherche(q);O=[(n0+j,*o[:3]) for j,o in enumerate(O)];n0+=len(O);h,w=V.shape[:2];f=TA/max(h,w);o0=pix([(0,0)])[0];inv=lambda p:((p[0]/f-o0[0])/5,-(p[1]/f-o0[1])/5)
        O=[list(o[1:]) for o in O if o[0] in GARDE.get(i,())];A=np.array([o[2] for o in O]);m=np.angle(np.median(np.exp(4j*A).real)+1j*np.median(np.exp(4j*A).imag))/4 if len(A) else 0
        if i not in LIBRE:
            for o in O:k=round((o[2]-m)/(np.pi/2));o[2]=m+k*np.pi/2
        long_=np.median([((o[2]-m)/(np.pi/2))%2>.5 for o in O]) if O else 0
        for p in AJOUT.get(i,()):
            x,y=inv(p);a=min(O,key=lambda o:np.hypot(o[0]-x,o[1]-y))[2] if O else np.radians(-35);O.append([x,y,a])
        if i in RANG:
            L_,pas,pr=RANG[i];G=np.array([inv(p) for p in L_]);s=np.r_[0,np.cumsum(np.hypot(*np.diff(G,axis=0).T))]
            for u in np.arange(pas/2,s[-1],pas):
                if rng.random()<pr:c=[np.interp(u,s,G[:,k]) for k in(0,1)];c2=[np.interp(min(u+3,s[-1]),s,G[:,k])-np.interp(max(u-3,0),s,G[:,k]) for k in(0,1)];O.append([*c,np.arctan2(c2[1],c2[0])+np.pi/2])
        K=[]
        for o in O:
            r=boite(*o)
            if all(r.intersection(k).area<.4 for k in K):K.append(r);N.append(o)
        V=cv2.resize(V,None,fx=f,fy=f,interpolation=cv2.INTER_CUBIC)
        for k in K:cv2.polylines(V,[(pix(k.exterior.coords)*f).astype(int)],True,(0,0,255),1,cv2.LINE_AA)
        C=np.zeros((TA,TA,3),'u1');C[:V.shape[0],:V.shape[1]]=V;cv2.putText(C,'P%d n=%d'%(i,len(K)),(4,TA-6),0,.5,(0,255,255),1)
        if K:W.append(C);print('P%d'%i,len(K),end=' ')
    while len(W)%4:W.append(W[0]*0)
    cv2.imwrite('v/pf/park3.jpg',cv2.resize(np.vstack([np.hstack(W[b:b+4]) for b in range(0,len(W),4)]),None,fx=.75,fy=.75,interpolation=cv2.INTER_AREA),[1,90])
    # parc relais de l'île Piot : toutes les voitures visibles, orientation bornée
    from shapely.geometry import LineString
    from shapely.ops import unary_union
    AL=[LineString(l) for l in json.load(open('voies/piot_allees.json'))];h_=lambda ks:unary_union([AL[k] for k in ks]).convex_hull.buffer(2);px=lambda G:Polygon([(-1134+x/9.5,-y/9.5) for x,y in G]);co=lambda k,r:AL[k].buffer(r,cap_style=2)
    Z1=h_([0,2,3,4,5,6,7,8,18,19]).union(co(18,9)).union(co(19,9)).union(px([(640,360),(760,270),(1060,490),(1000,640),(850,560),(640,420)])).difference(px([(1060,490),(1280,650),(1220,760),(900,740),(990,635)]))
    Z3=px([(1110,1085),(1180,1060),(1290,1120),(1480,880),(1560,880),(1310,1390),(960,1900),(570,1900)])
    Z2=h_([1,9,10,11,12,13,15,17]).union(co(17,9)).union(px([(60,1740),(530,1740),(530,1900),(20,1900)])).difference(px([(880,700),(1300,560),(1140,960),(905,850)])).difference(Z3.buffer(1))
    P_=[];R_=[]
    for Z,an in((Z1,(48,80)),(Z2,(48,80)),(Z3,(24,72))):
        for g in(Z.geoms if hasattr(Z,'geoms') else [Z]):
            if g.area>80:P_+=cherche(g,0,.05,an,4)[0]
    K=[]
    for o in sorted(P_,key=lambda o:-o[3]):
        r=boite(*o[:3])
        if o[1]>-199 and all(r.intersection(k).area<.5 for k in K if k.distance(r)==0):K.append(r);R_.append(o[:3])
    print('\npetits parkings',len(N),'île Piot',len(R_))
    ote=[int(j) for j in range(len(J)) if J[j,1]>-200 and Point(*J[j]).within(unary_union([Z1,Z2,Z3]).buffer(4))];print('anciennes places de l île Piot remplacées',len(ote))
    json.dump(dict(K=[[round(float(z),3) for z in o[:3]] for o in N+R_],ote=ote),open('voies/parcs.json','w'))
    I,x0,y0=photo(Point(-1000,-45));a,b,c,e,f=-1134,-200,-910,110,1.;V=I[int((y0-e)*5):int((y0-b)*5),int((a-x0)*5):int((c-x0)*5)].copy()
    for k in K:cv2.polylines(V,[((np.array(k.exterior.coords)-[a,e])*[5,-5]).astype(int)],True,(0,0,255),1,cv2.LINE_AA)
    cv2.imwrite('v/pf/piot3.jpg',V,[1,90])
