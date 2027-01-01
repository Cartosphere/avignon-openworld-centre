"""Rue Carreterie : sol lu tronçon par tronçon sur les photos Panoramax d'octobre 2024 (SOGEFI).
Enrobé à caniveau central de pierre calcaire, trottoirs en calade puis en béton désactivé, plateaux beiges aux carrefours.
À lancer après pave_teint.py, puis joints.py est. Longueurs s en mètres depuis le Portail Matheron ; passages d'un sol à l'autre à 2 m près."""
import sys,json,pickle,numpy as np,cv2
from scipy import ndimage as nd
from shapely.geometry import LineString,Point,Polygon
from shapely import STRtree,points,line_locate_point
H,PM=394,4
# (début, fin, profil) : 18 caniveau et calade, 17 caniveau et béton clair, 19 plateau beige, 1 enrobé sans caniveau
TR=[(0,36,18),(36,85,19),(85,152,17),(152,180,19),(180,246,17),(246,301,1),(301,388,19),(388,452,17),(452,485,19),(485,519,1),(519,592,19)]
PROF={17:['enrobé à caniveau central de pierre, trottoirs clairs',1,6,.28,1,0,0],19:['plateau en béton désactivé beige, bords en béton',6,6,.3,0,0,0],18:['enrobé à caniveau central de pierre, trottoirs en calade',1,4,.28,1,0,0]}
if __name__=='__main__':
    sys.path.insert(0,'est/tc');from axe import AX
    B=[g for d,t in(('est/data/bat.pkl',0),('ligne/data/bat.pkl',784)) for b in pickle.load(open(d,'rb')) for g in getattr(__import__('shapely').affinity.translate(b['P'].buffer(0),0,t),'geoms',[__import__('shapely').affinity.translate(b['P'].buffer(0),0,t)]) if not g.is_empty and g.distance(AX)<30];tb=STRtree(B)
    S=np.arange(0,AX.length,1.);C=np.array([AX.interpolate(s).coords[0] for s in S]);T=np.gradient(nd.gaussian_filter1d(C,3,axis=0,mode='nearest'),axis=0);T/=np.hypot(*T.T)[:,None];G=np.c_[-T[:,1],T[:,0]]
    def mur(p,v,m=16.):
        r=LineString([p,p+v*m]);return min([Point(p).distance(g) for i in tb.query(r) if not (g:=B[i].intersection(r)).is_empty],default=m)
    hn,hs=(np.array([mur(p,g*k) for p,g in zip(C,G)]) for k in(1,-1));lis=lambda h:nd.gaussian_filter1d(nd.median_filter(np.minimum(h,nd.minimum_filter1d(h,9)+1.2),9,mode='nearest'),2,mode='nearest')
    n_,s_=lis(hn),lis(hs);place=(S>37)&(S<64);en=np.where(place,3.1,np.minimum(n_-1.25,3.9));es=np.minimum(s_-1.25,4.6);en,es=(nd.gaussian_filter1d(nd.median_filter(x,7,mode='nearest'),2.5,mode='nearest') for x in(en,es))
    print('largeur de façade à façade',[(int(s),round(float(a+b),1)) for s,a,b in zip(S[::30],hn[::30],hs[::30])])
    json.dump(dict(s=S.tolist(),c=C.round(3).tolist(),t=T.round(5).tolist(),hn=n_.round(3).tolist(),hs=s_.round(3).tolist()),open('est/data/carr_profil.json','w'))
    O='joints/brut/est/';P,F=[cv2.imread(O+n+'.png') for n in('pave','profil')];N=P.shape[0];m=np.zeros((N,N),'u1');cv2.polylines(m,[np.round(np.c_[(C[:,0]+H)*PM-.5,(H-C[:,1])*PM-.5]).astype('i4')],False,1,int(20*PM))
    y,x=np.where(m>0);p=np.c_[(x+.5)/PM-H,H-(y+.5)/PM];s=line_locate_point(AX,points(p));k=np.clip(s.round().astype(int),0,len(S)-1);d=((p-C[k])*G[k]).sum(1);bon=(s>.05)&(s<AX.length-.05)
    av=s<152;f=lambda a:np.interp(s,S,a);e=np.maximum(d-f(en),-f(es)-d);ID=F[y,x,2]//10
    dans=np.where(d>0,d<np.minimum(f(n_)+.5,np.where((s>37)&(s<64),3.1+.5,9.)),-d<np.minimum(f(s_)+.5,9.))&bon
    z1=dans&av&np.isin(ID,(3,9,10,1,2));z2=dans&~av&np.isin(ID,(3,9,10,1,2))
    num=np.zeros(len(s),'u1')
    for a,b,q in TR:num[(s>=a)&(s<b)]=q
    ce={1:(1,6),19:(6,6),17:(1,6),18:(1,4)}
    for z,nv in((z1,True),(z2,False)):
        yy,xx=y[z],x[z]
        ee=e[z] if nv else F[yy,xx,0]/40-3.2
        if nv:F[yy,xx,0]=((ee.clip(-3.18,3.18)+3.2)*40).round();F[yy,xx,1]=(((d-(f(en)-f(es))/2)[z].clip(-3.18,3.18)+3.2)*40).round();th=np.arctan2(T[k][:,1],T[k][:,0])[z];P[yy,xx,1]=np.round((th%np.pi)/np.pi*255)
        F[yy,xx,2]=num[z]*10;P[yy,xx,2]=np.array([ce[int(q)][int(v>=0)]*30 for q,v in zip(num[z],ee)])
    for n,i in(('pave',P),('profil',F)):cv2.imwrite(O+n+'.png',i,[cv2.IMWRITE_PNG_COMPRESSION,9])
    for u in('site/data/profils.json',):
        J=json.load(open(u,encoding='utf8'));J['profils'].update({str(a):b for a,b in PROF.items()});json.dump(J,open(u,'w',encoding='utf8'),ensure_ascii=False)
    print('sol repris %.0f m²'%((z1|z2).sum()/PM**2))
