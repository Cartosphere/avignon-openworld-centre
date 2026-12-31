"""Sols clairs des allées de l'Oulle et du parking de Piot : grave et stabilisé lus dans l'orthophoto IGN (retouche de pave.png, profil.png et masque.png du secteur ouest, à relancer après revet)."""
import cv2,numpy as np,pickle
from shapely.geometry import box
from shapely.ops import unary_union
D='site/data/ouest/';H=394;PV=cv2.imread(D+'pave.png');PF=cv2.imread(D+'profil.png');MA=cv2.imread(D+'masque.png');N=PV.shape[0];q=N/(2*H)
I=cv2.imread('ouest/data/ortho.png')[int((522-H)*5):int((522+H)*5),int((472-H)*5):int((472+H)*5)];L=cv2.cvtColor(cv2.resize(I,(N,N),interpolation=cv2.INTER_AREA),cv2.COLOR_BGR2LAB)
m=((L[...,0]>229)&(abs(L[...,1].astype(int)-128)<6)&(abs(L[...,2].astype(int)-129)<9)).astype('u1');k=lambda r:cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(int(2*r*q)|1,)*2)
def ras(g):
    t=np.zeros((N,N),'u1')
    for p in getattr(g,'geoms',[g]):
        if p.geom_type!='Polygon' or p.is_empty:continue
        u=np.zeros((N,N),'u1');cv2.fillPoly(u,[np.c_[(np.asarray(r.coords)[:,0]+H)*q,(H-np.asarray(r.coords)[:,1])*q].round().astype('i4') for r in[p.exterior,*p.interiors]],1);t|=u
    return t
Y,X=np.mgrid[0:N,0:N];x=(X+.5)/q-H;y=H-(Y+.5)/q;zone=((x>225)&(y<-60)&(x<392)&(y>-392))|((x<-225)&(y<-60)&(y>-330))
m&=zone.astype('u1');m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,k(2.2));m=cv2.morphologyEx(m,cv2.MORPH_OPEN,k(2.5))
B=ras(unary_union([b['P'].buffer(.3) for b in pickle.load(open('ouest/data/bat.pkl','rb'))]));C=ras(pickle.load(open('ouest/data/rue.pkl','rb'))['ch'].buffer(.4));m&=(1-B)&(1-C)
n,l,st,_=cv2.connectedComponentsWithStats(m);
for i in range(1,n):
    if st[i,4]/q**2<150:m[l==i]=0
w=m>0;PV[w,2]=150;PF[w]=(0,255,0) if False else np.array([0,255,0],'u1');cv2.imwrite(D+'pave.png',PV);cv2.imwrite(D+'profil.png',PF,[cv2.IMWRITE_PNG_COMPRESSION,9]);s=cv2.resize(m,(MA.shape[1],MA.shape[0]),interpolation=cv2.INTER_AREA)>0;MA[s]=(MA[s]*.0+np.array([0,0,0])).astype('u1') if False else MA[s];cv2.imwrite(D+'masque.png',MA);cv2.imwrite('v/stab.png',m*255);print('sol clair %.0f m²'%(m.sum()/q**2))
