"""Un tronc tombé dans la chaussée décrite par profil.png revient au premier point libre du bord (3,8 m au plus)."""
import cv2,numpy as np
def ecarte(A,png,H,bat,PM=4,marge=.6,portee=3.8):
    p=cv2.imread(png);N=p.shape[0];ax=p[:,:,1]/40.-3.2;e=p[:,:,0]/40.-3.2;ro=(p[:,:,2]>0)&(e<marge)&~((e<-3.1)&(ax>3.1))
    b=np.zeros((N,N),'u1')
    for P in bat:
        for g in getattr(P,'geoms',[P]):
            if g.geom_type=='Polygon':cv2.fillPoly(b,[np.c_[(np.asarray(g.exterior.coords)[:,0]+H)*PM,(H-np.asarray(g.exterior.coords)[:,1])*PM].astype('i4')],1)
    ok=~ro&(cv2.dilate(b,np.ones((3,3),'u1'))==0);serre=((p[:,:,2]==0)|(e>.05)|((e<-3.1)&(ax>3.1)))&(b==0);R=int(portee*PM);n=[]
    for i in range(len(A)):
        if A[i,3]<1.8:continue
        u,w=int((A[i,0]+H)*PM),int((H-A[i,1])*PM)
        if not(R<=u<N-R and R<=w<N-R) or not ro[w,u]:continue
        for m in(ok,serre): # trottoir étroit : à défaut de marge, contre la façade
            yy,xx=np.nonzero(m[w-R:w+R+1,u-R:u+R+1])
            if len(xx)==0:continue
            d=np.hypot(xx-R,yy-R);k=d.argmin()
            if d[k]<=R:A[i,0]+=(xx[k]-R)/PM;A[i,1]-=(yy[k]-R)/PM;n.append((i,round(float(d[k]/PM),2)));break
    return n
