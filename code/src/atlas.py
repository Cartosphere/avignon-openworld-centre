"""Atlas des façades. usage: atlas.py vis|owf ech pages taille"""
import sys,pickle,json,numpy as np,cv2
mode,ech,T=sys.argv[1],float(sys.argv[2]),int(sys.argv[3]);M=pickle.load(open('data/fac/meta_d.pkl' if mode=='owf' else 'data/fac/meta.pkl','rb'));P=2;F_='d%s.png' if mode=='owf' else 'w%s.jpg'
I=[(i,max(6,int(round(m['w']*ech))),max(6,int(round(m['h']*ech)))) for i,m in M.items()];I=[(i,min(w,T-2*P),min(h,T-2*P)) for i,w,h in I];I.sort(key=lambda t:-t[2]);pages=[];cur=None;E={}
def neuve():pages.append(np.full((T,T,3),(150,170,185),'u1'));return dict(x=0,y=0,h=0)
et=[]
for i,w,h in I:
    W,H=w+2*P,h+2*P;pl=None
    for e in et: # étagères
        if e['x']+W<=T and H<=e['h'] and H>e['h']*.8:pl=e;break
    if pl is None:
        for k in range(len(pages)):
            if pages_y[k]+H<=T:pl=dict(p=k,x=0,y=pages_y[k],h=H);pages_y[k]+=H;et.append(pl);break
    if pl is None:
        if not pages:pages_y=[]
        neuve();pages_y.append(H);pl=dict(p=len(pages)-1,x=0,y=0,h=H);et.append(pl)
    a=cv2.resize(cv2.imread('data/fac/'+F_%i),(w,h),interpolation=cv2.INTER_AREA);pages[pl['p']][pl['y']:pl['y']+H,pl['x']:pl['x']+W]=cv2.copyMakeBorder(a,P,P,P,P,cv2.BORDER_REPLICATE)
    x0,y0=pl['x']+P,pl['y']+P;E[i]=dict(p=pl['p'],u0=(x0+.5)/T,u1=(x0+w-.5)/T,v0=1-(y0+.5)/T,v1=1-(y0+h-.5)/T,z0=M[i]['z0'],z1=M[i]['z1']);pl['x']+=W
for k,a in enumerate(pages):
    yy=pages_y[k];cv2.imwrite(f'data/fac/{mode}_{k}.png',a)
json.dump(E,open(f'data/fac/atlas_{mode}.json','w'),default=float);print(mode,len(E),'façades',len(pages),'pages, remplissage',[round(y/T,2) for y in pages_y])
