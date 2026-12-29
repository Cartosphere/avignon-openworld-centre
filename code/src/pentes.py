"""carte des pentes du sol posé, hors bâtiments : pentes.py demi sortie.png [terrain]"""
import sys,pickle,numpy as np,matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
import matplotlib.tri as mt,shapely
from shapely.ops import unary_union
import numba as nb
@nb.njit
def rz(v,f,x0,p,n,Z):
    for t in range(len(f)):
        a,b,c=v[f[t,0]],v[f[t,1]],v[f[t,2]];de=(b[0]-a[0])*(c[1]-a[1])-(c[0]-a[0])*(b[1]-a[1])
        if abs(de)<1e-9:continue
        i0=max(0,int(np.ceil((min(a[0],b[0],c[0])-x0)/p)));i1=min(n-1,int((max(a[0],b[0],c[0])-x0)/p));j0=max(0,int(np.ceil((min(a[1],b[1],c[1])-x0)/p)));j1=min(n-1,int((max(a[1],b[1],c[1])-x0)/p))
        for j in range(j0,j1+1):
            for i in range(i0,i1+1):
                x=x0+i*p-a[0];y=x0+j*p-a[1];s=(x*(c[1]-a[1])-(c[0]-a[0])*y)/de;r=((b[0]-a[0])*y-x*(b[1]-a[1]))/de
                if s>=-1e-6 and r>=-1e-6 and s+r<=1+1e-6:Z[j,i]=a[2]+s*(b[2]-a[2])+r*(c[2]-a[2])
def ras(v,f,g):
    Z=np.full((len(g),len(g)),np.nan);rz(v,np.asarray(f).astype(np.int64),g[0],g[1]-g[0],len(g),Z);return Z
H=int(sys.argv[1]);T=pickle.load(open(sys.argv[3] if len(sys.argv)>3 else 'data/terrain.pkl','rb'));B=pickle.load(open('data/bat.pkl','rb'))
v=T['v'].astype(float);g=np.arange(-H,H,.5)+.25;X,Y=np.meshgrid(g,g);Z=ras(v,T["f"],g)
U=None
gy,gx=np.gradient(Z,.5);S=np.hypot(gx,gy);U=unary_union([b["P"] for b in B]);shapely.prepare(U);m=shapely.contains_xy(U,X,Y);S[m]=np.nan
np.savez(sys.argv[2][:-4],S=S.astype('f4'),Z=Z.astype('f4'),H=H)
plt.figure(figsize=(17,17));plt.imshow(S,origin='lower',extent=(-H,H,-H,H),vmin=0,vmax=.35,cmap='turbo');plt.xticks(range(-H,H,50));plt.yticks(range(-H,H,50));plt.grid(alpha=.3);plt.tight_layout();plt.savefig(sys.argv[2],dpi=62)
q=S[np.isfinite(S)];print('pente >8 %%: %.1f %%  >15 %%: %.1f %%'%(100*(q>.08).mean(),100*(q>.15).mean()))
