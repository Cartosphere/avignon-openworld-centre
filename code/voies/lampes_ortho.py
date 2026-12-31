"""Pied des treize lampadaires du quai de la Ligne, lu à l'œil sur l'orthophoto IGN à 20 cm (départ de l'ombre et du mât) : numéro, abscisse et écart au mur du quai, en mètres. Imprime les points LiDAR voisins. -> loin/lampes_quai.json"""
import json,numpy as np,sys
sys.path[:0]=['src'];import quai_ligne as Q
from scipy.spatial import cKDTree
S=[(13,23.5,-2.1),(12,51.6,-1.7),(11,83.4,-1.55),(10,120.7,-1.55),(9,159.3,-1.6),(8,194.1,-1.75),(7,232.5,-1.4),(6,272.,-1.45),(5,299.6,-1.4),(4,327.5,-1.5),(3,363.0,-1.55),(2,394.2,-1.55),(1,429.2,-1.4)]
a=np.load('ligne/data/lhd.npy',mmap_mode='r');b=np.asarray(a);b=b[(b[:,0]<-20)&(b[:,1]<-160)&(b[:,1]>-260)];xy=b[:,:2]+[734,434];t=cKDTree(xy)
O=[]
for n,s,e in S:
    sc=min(s,Q.L);p=Q.P(sc,e)[0]
    if s>Q.L:u=Q.M[-1]-Q.M[-4];p=p+u/np.hypot(*u)*(s-Q.L)
    zh=float(np.interp(sc,Q.D,Q.ZH));i=t.query_ball_point(p,2.6);q=b[i];h=q[:,2]-zh;k=h>1.2;ss,ee=Q.se(xy[i][k]) if k.any() else (np.array([]),)*2
    print(n,s,e,'pts lidar >1,2 m:',k.sum(),[(round(x,1),round(y,1),round(float(z),1),int(c)) for x,y,z,c in zip(ss,ee,h[k],q[k][:,3])][:9]);O.append(dict(n=n,s=s,e=e))
json.dump(O,open('loin/lampes_quai.json','w'))
