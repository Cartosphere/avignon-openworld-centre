"""Voitures garées : rangées repérées à l'œil sur l'orthophoto IGN, puis recalées et remplies place par place selon le contraste de la photo. -> data/parc.npy (x, y, axe)"""
import numpy as np,cv2
I=cv2.imread('data/ortho.png');L=cv2.cvtColor(I,cv2.COLOR_BGR2LAB).astype('f4')
PB=lambda q:(150+q[0]/5,-180-q[1]/5);PR=lambda q:(-392+q[0]/5,-80-q[1]/5)
R=[] # (extrémités, double, en long)
for a,b,d in(((600,90),(540,230),2.5),((540,230),(330,690),2.5),((330,690),(280,800),2.5),((250,860),(175,1040),2.5),((610,250),(355,800),2.5),((325,880),(240,1045),2.5),((695,335),(430,845),0),((398,895),(310,1050),0)):R.append((PB(a),PB(b),d,0))
for a,b,d in(((165,60),(350,180),3.7),((125,150),(300,265),3.7),((90,235),(245,345),3.7),((235,5),(400,105),3.7),((65,335),(265,465),2.5),((25,408),(180,500),2.5),((5,505),(175,605),0),((0,630),(105,700),0),((270,405),(550,5),0),((240,545),(640,10),0),((5,940),(240,585),0)):R.append((PR(a),PR(b),d,0))
for a,b in(((300,615),(690,20)),((5,1065),(285,650)),((305,430),(560,40))):R.append((PR(a),PR(b),0,1))
def lit(P):return L[((522-P[...,1])*5).astype(int).clip(0,4919),((P[...,0]+472)*5).astype(int).clip(0,4419)]
O=[]
for a,b,dbl,lg in R:
    a,b=np.array(a),np.array(b);l=np.hypot(*(b-a));u=(b-a)/l;n=np.array([-u[1],u[0]]);t=np.arange(0,l,.2);e=np.arange(-9,9,.2);G=lit(a+t[:,None,None]*u+e[None,:,None]*n);h=np.bincount(G[...,0].astype(int).ravel(),minlength=256);h=np.convolve(h,np.ones(9)/9,'same');l0=130+int(h[130:].argmax());k=abs(G[...,0]-l0)<7;c0=np.median(G[k],0)
    E=(np.minimum(np.maximum(abs(G[...,0]-c0[0])-10,0)+1.6*np.maximum(np.hypot(G[...,1]-c0[1],G[...,2]-c0[2])-5,0),30)>9).astype(float);W=1.8 if lg else 4.2;La=4.4 if lg else 1.8;pas=5.4 if lg else 2.4
    for o in((-dbl,dbl) if dbl else (0,)):
        # recalage en travers : bande de la largeur d'une voiture la plus occupée
        co=np.arange(-1.6,1.61,.2);v=[E[:,abs(e-o-c)<W/2].mean()-.7*E[:,(abs(e-o-c)>W/2+.1)&(abs(e-o-c)<W/2+.8)].mean() for c in co];oo=o+co[int(np.argmax(v))]
        p=E[:,abs(e-oo)<W/2-.3].mean(1);q=np.convolve(p,np.ones(int(La*5))/int(La*5),'same');z=np.convolve(p,np.ones(3)/3,'same');sc=q.copy()
        for s in(-1,1):d=int((La/2+.3)*5);sc-=.25*np.roll(z,s*d)
        pr=np.zeros(len(t),bool);nb=0
        for i in np.argsort(-sc):
            if q[i]<.42 or pr[max(0,i-int(pas*5)+1):i+int(pas*5)].any() or t[i]<La/2 or t[i]>l-La/2:continue
            pr[i]=True;nb+=1;c=a+u*t[i]+n*oo;O.append((*c,np.arctan2(*(u if lg else n)[::-1])))
        print('rangée %4.0f m'%l,'décalage %.1f'%(oo-o),'voitures',nb)
O=np.array(O);K=[]
for r in O:
    if all(np.hypot(*(r[:2]-k[:2]))>1.9 for k in K):K.append(r)
O=np.array(K);np.save('data/parc.npy',O);print('voitures',len(O))
if __import__('sys').argv[1:]:
    for nom,(x0,y0,x1,y1) in dict(pr=(-392,-300,-230,-80),pb=(150,-392,300,-180)).items():
        V=I[int((522-y1)*5):int((522-y0)*5),int((x0+472)*5):int((x1+472)*5)].copy()
        for x,y,a in O:cv2.polylines(V,[cv2.boxPoints((((x-x0)*5,(y1-y)*5),(21,9),-np.degrees(a))).astype(int)],True,(0,0,255),1)
        cv2.imwrite(f'../v/{nom}_v.jpg',V)
