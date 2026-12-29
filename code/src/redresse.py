import pickle,numpy as np
O=pickle.load(open('data/relief_incline.pkl','rb'));co=np.load('data/recale_z.npy');dx,dy,dz,th=np.load('data/recale.npy');Rr=np.array([[np.cos(th),-np.sin(th)],[np.sin(th),np.cos(th)]]);o=np.array([20,-10.]);G=lambda p:(p-o)@Rr.T+o+[dx,dy];R=.06
for n,r in O.items():
    h,l=r['D'].shape;q=G(r['p0']+r['u']*((np.arange(l)+.5)*R)[:,None]);s=np.round(((q[:,0]-20)*co[0]+(q[:,1]+10)*co[1]+co[2])/R).astype(int);print(n,'décalage',s.min()*R,s.max()*R);H=h+s.max()
    def dec(a):
        b=np.zeros((H,l,*a.shape[2:]),a.dtype)
        for i in range(l):
            b[s[i]:s[i]+h,i]=a[:,i];b[:s[i],i]=a[0,i];b[s[i]+h:,i]=a[-1,i]
        return b
    D,C=dec(r['D']),dec(r['col']);W=dec(r['W'])
    for i in range(l):W[:s[i],i]=0;W[s[i]+h:,i]=0
    r.update(D=D,col=C,W=W)
pickle.dump(O,open('data/relief.pkl','wb'));np.save('data/recale.npy',np.array([dx,dy,0.,th]))
