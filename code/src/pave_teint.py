"""Rue des Teinturiers : pavés d'un mur à l'autre et jardins de l'autre rive, d'après les photos Panoramax d'octobre 2024.
Part des originaux joints/avant_teint/est/ et réécrit joints/brut/est/ ; relancer ensuite joints.py est."""
import sys,os,json,pickle,shutil,numpy as np,cv2
from scipy import ndimage as nd
from shapely.geometry import Polygon,LineString,Point,box
from shapely.ops import unary_union
from shapely import STRtree
sys.path.insert(0,'est/src');import teinturiers as TE
H,PM=394,4;B=[g for b in pickle.load(open('est/data/bat.pkl','rb')) for g in getattr(b['P'].buffer(0),'geoms',[b['P'].buffer(0)]) if not g.is_empty];tb=STRtree(B)
C,G,S=TE.C[:,:2],TE.G,TE.S
def mur(p,v,m):
    r=LineString([p,p+v*m]);return min([Point(p).distance(g) for i in tb.query(r) if not (g:=B[i].intersection(r)).is_empty],default=m)
def zone():
    """emprise pavée : de la ligne des façades au parapet, et jusqu'aux maisons d'en face là où le canal est couvert"""
    n=np.array([mur(p,g,16.) for p,g in zip(C,G)]);n=np.maximum(nd.median_filter(n,61,mode='nearest'),n*(n<11))+.5
    s=np.array([mur(p,-g,9.) for p,g in zip(C,G)]);s=nd.median_filter(s,41,mode='nearest')+.4;ouv=np.zeros(len(S),bool)
    for a,b in TE.OUV:ouv|=(S>=TE.st(a))&(S<=TE.st(b))
    s=np.where(ouv,TE.C[:,2]+.5,np.minimum(s,6.5));return unary_union([Polygon(np.r_[C+G*n[:,None],(C-G*s[:,None])[::-1]]).buffer(0),box(-113,-364,-98,-341)]).buffer(.3).buffer(-.3)
def jardins():
    o=[]
    for a,b,l in((-243,-225.5,15),(-213.5,-196,26)):
        q=(S>=TE.st(a))&(S<=TE.st(b));o.append(Polygon(np.r_[C[q]-G[q]*(TE.C[q,2:]+.6),(C[q]-G[q]*l)[::-1]]).buffer(0))
    return unary_union(o)
def remplir(N,g):
    m=np.zeros((N,N),'u1')
    for q in getattr(g,'geoms',[g]):cv2.fillPoly(m,[np.round(np.c_[(np.array(r.coords)[:,0]+H)*PM-.5,(H-np.array(r.coords)[:,1])*PM-.5]).astype('i4') for r in[q.exterior,*q.interiors]],1)
    return m>0
if __name__=='__main__':
    A='joints/avant_teint/est/';O='joints/brut/est/';P,F,M=[cv2.imread(A+n+'.png') for n in('pave','profil','masque')];N=P.shape[0];z=remplir(N,zone());ja=remplir(N,jardins())
    ax=np.array([LineString(C).project(Point(0,0))]) # sens de pose : celui de la rue, par tronçons droits
    th=np.unwrap(np.arctan2(*np.gradient(nd.gaussian_filter1d(C,6,axis=0),axis=0).T[::-1]));An=th.copy();i0=0
    for i in range(1,len(th)+1):
        if i==len(th) or abs(th[i]-np.median(th[i0:i]))>np.radians(13):An[i0:i]=np.median(th[i0:i]);i0=i
    from scipy.spatial import cKDTree
    y,x=np.where(z);k=cKDTree(C).query(np.c_[(x+.5)/PM-H,H-(y+.5)/PM])[1];P[z,2]=60;P[y,x,1]=np.round((An[k]%np.pi)/np.pi*255)
    F[z]=(0,255,160);F[z,0]=np.round(.02*40);F[z,1]=255 # bord de chaussée hors de portée : une seule matière de mur à mur
    P[ja,2]=0;P[ja,1]=0;F[ja]=(0,255,0);m=cv2.resize(ja.astype('f4'),(M.shape[1],M.shape[0]),interpolation=cv2.INTER_AREA);M=M.astype('f4');g=np.random.default_rng(3).normal(0,1,m.shape);g=cv2.GaussianBlur(g,(0,0),3);g/=g.std()
    v=np.clip(.72+.22*g,0,1)*255;M[...,1]=M[...,1]*(1-m)+v*m;M[...,0]*=1-m;M[...,2]*=1-m;M=M.clip(0,255).astype('u1')
    for n,i in(('pave',P),('profil',F),('masque',M)):cv2.imwrite(O+n+'.png',i,[cv2.IMWRITE_PNG_COMPRESSION,9])
    shutil.copy(O+'masque.png','site/data/est/masque.png');print('pavés %.0f m²'%(z.sum()/PM**2),'jardins %.0f m²'%(ja.sum()/PM**2))
