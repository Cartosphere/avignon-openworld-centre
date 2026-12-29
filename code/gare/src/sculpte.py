"""Petit sculpteur : volumes fondus les uns dans les autres (champ de distance), maillage lissé puis allégé. Repère : x côté, y haut, z devant."""
import numpy as np
from skimage.measure import marching_cubes
from scipy import ndimage as nd
import fast_simplification as fs
V=lambda *p:np.array(p,float)
def rot(ax=0,ay=0,az=0):
    c,s=np.cos,np.sin;X=np.array([[1,0,0],[0,c(ax),-s(ax)],[0,s(ax),c(ax)]]);Y=np.array([[c(ay),0,s(ay)],[0,1,0],[-s(ay),0,c(ay)]]);Z=np.array([[c(az),-s(az),0],[s(az),c(az),0],[0,0,1]]);return Y@X@Z
class Bloc:
    def __init__(o,mi,ma,h):
        o.h=h;o.o=np.array(mi,float);o.n=np.ceil((np.array(ma)-o.o)/h).astype(int)+1;o.D=np.full(o.n,1.,'f4');o.T=[(np.eye(3),np.zeros(3),1.)]
    # repère local : tête, main… posées n'importe où
    def pose(o,R=np.eye(3),t=(0,0,0),e=1.):R0,t0,e0=o.T[-1];o.T.append((R0@R,t0+e0*(R0@np.asarray(t,float)),e0*e));return o
    def __enter__(o):return o
    def __exit__(o,*a):o.T.pop()
    def _z(o,lo,hi,m):
        R,t,e=o.T[-1];C=np.array([[x,y,z] for x in(lo[0],hi[0]) for y in(lo[1],hi[1]) for z in(lo[2],hi[2])])@R.T*e+t;a=np.clip(np.floor((C.min(0)-m-o.o)/o.h).astype(int),0,o.n);b=np.clip(np.ceil((C.max(0)+m-o.o)/o.h).astype(int)+1,0,o.n)
        if (b<=a).any():return None,None
        S=tuple(slice(i,j) for i,j in zip(a,b));G=np.stack(np.meshgrid(*[o.o[i]+np.arange(a[i],b[i])*o.h for i in range(3)],indexing='ij'),-1).astype('f4');return S,((G-t.astype('f4'))@R.astype('f4'))/e
    def op(o,f,lo,hi,k,sens=1):
        e=o.T[-1][2];k=k*e;S,P=o._z(np.asarray(lo,float),np.asarray(hi,float),max(1.6*k,.07)+3*o.h)
        if S is None:return o
        d=f(P)*e;D=o.D[S]
        if sens==1:h=np.maximum(k-np.abs(D-d),0)/max(k,1e-6);o.D[S]=np.minimum(D,d)-h*h*k*.25
        elif sens==-1:d=-d;h=np.maximum(k-np.abs(D-d),0)/max(k,1e-6);o.D[S]=np.maximum(D,d)+h*h*k*.25
        return o
    def ell(o,c,r,k=.02,R=None,s=1):
        c,r=np.asarray(c,float),np.asarray(r,float)*np.ones(3);m=r.max() if R is not None else r
        def f(P):
            q=P-c.astype('f4');q=q if R is None else q@np.asarray(R,'f4');a=np.sqrt(((q/r)**2).sum(-1))+1e-9;b=np.sqrt(((q/r**2)**2).sum(-1))+1e-9;return a*(a-1)/b
        return o.op(f,c-m,c+m,k,s)
    def tube(o,pts,ra,k=.02,s=1,sc=None):
        """boudin le long d'une ligne ; ra : rayon ou liste ; sc : aplatissement (x,y,z)"""
        p=np.asarray(pts,float);ra=np.broadcast_to(np.asarray(ra,float),len(p));q=np.ones(3) if sc is None else np.asarray(sc,float)
        def f(P):
            d=None
            for a,b,r0,r1 in zip(p[:-1],p[1:],ra[:-1],ra[1:]):
                ab=(b-a)/q;w=(P-a.astype('f4'))/q.astype('f4');t=np.clip(w@ab.astype('f4')/(ab@ab),0,1);e=np.sqrt(((w-t[...,None]*ab.astype('f4'))**2).sum(-1))-(r0+(r1-r0)*t);d=e if d is None else np.minimum(d,e)
            return d*q.min()
        m=ra.max()*q;return o.op(f,p.min(0)-m,p.max(0)+m,k,s)
    def rev(o,prof,c=(0,0),k=.004):
        """solide de révolution d'axe vertical : (rayon, hauteur)"""
        r,y=np.array(sorted(prof,key=lambda q:q[1]),float).T;f=lambda P:np.maximum((np.hypot(P[...,0]-c[0],P[...,2]-c[1])-np.interp(P[...,1],y,r))*.8,np.maximum(P[...,1]-y[-1],y[0]-P[...,1]));m=r.max();return o.op(f,(c[0]-m,y[0],c[1]-m),(c[0]+m,y[-1],c[1]+m),k)
    def boite(o,c,d,r=.004,k=.003,R=None,s=1):
        c,d=np.asarray(c,float),np.asarray(d,float)
        def f(P):q=P-c.astype('f4');q=q if R is None else q@np.asarray(R,'f4');q=np.abs(q)-(d-r);return np.sqrt((np.maximum(q,0)**2).sum(-1))+np.minimum(q.max(-1),0)-r
        m=np.linalg.norm(d) if R is not None else d;return o.op(f,c-m,c+m,k,s)
    def champ(o,f,lo,hi,k=.01,s=1):return o.op(f,lo,hi,k,s)
    def gonfle(o,f,lo,hi):
        """relief : f(P) ajouté au champ (négatif = bosse)"""
        S,P=o._z(np.asarray(lo,float),np.asarray(hi,float),0)
        if S is not None:o.D[S]+=f(P)*o.T[-1][2]
        return o
    def maille(o,n=9000,lisse=.6,ao=True):
        D=nd.gaussian_filter(o.D,lisse) if lisse else o.D;v,f,_,_=marching_cubes(D,0.,spacing=(o.h,)*3);f=f[:,::-1];g=np.stack(np.gradient(nd.gaussian_filter(o.D,max(.7,lisse))),-1)
        if len(f)>n:v,f=fs.simplify(v.astype('f4'),f.astype('i4'),target_count=int(n),agg=4)
        q=(v/o.h).T;N=np.stack([nd.map_coordinates(g[...,i],q,order=1) for i in range(3)],1);N/=np.linalg.norm(N,axis=1,keepdims=True)+1e-9;A=np.ones(len(v))
        a=v[f];n_=np.cross(a[:,1]-a[:,0],a[:,2]-a[:,0]);
        if (n_*N[f].mean(1)).sum()<0:f=f[:,::-1]
        if ao:
            for r in(.012,.03,.06):A-=.36*np.clip(1-nd.map_coordinates(D,((v+N*r)/o.h).T,order=1,mode='nearest')/r,0,1)*(.9 if r<.05 else .7)
        return v+o.o,f.astype('i4'),N,np.clip(A,.25,1)
    def image(o,ax=2,s=1):
        """aperçu : relief éclairé vu de face (ax=2) ou de profil (ax=0)"""
        D=np.moveaxis(o.D,ax,-1);D=D[...,::-1] if s>0 else D;m=(D<0).any(-1);i=(D<0).argmax(-1);z=i-np.take_along_axis(D,i[...,None],-1)[...,0]/o.h*-1. if 0 else i.astype(float);a=np.take_along_axis(D,i[...,None],-1)[...,0];b=np.take_along_axis(D,np.maximum(i-1,0)[...,None],-1)[...,0];z=np.where(i>0,i-a/(a-b-1e-9),0.) if 1 else z
        z=np.where(m,-z,-D.shape[-1]);gx,gy=np.gradient(z);n=np.stack([-gx,-gy,np.ones_like(z)],-1);n/=np.linalg.norm(n,axis=-1,keepdims=True);l=np.array([-.5,.62,.6]);l/=np.linalg.norm(l);im=np.where(m,40+200*np.clip(n@l,0,1)*.9+15*n[...,2],25)
        return np.uint8(np.clip(im.T[::-1] if ax==2 else im[::-1] if 0 else im.T[::-1] if ax==2 else im[::-1],0,255))
SY=(-1,1)
bruit=lambda P,f,g=0:np.sin(P[...,0]*f+1.7*np.sin(P[...,1]*f*.71+g)+g)*np.sin(P[...,1]*f*.93+1.3*np.sin(P[...,2]*f*.8)+g*2)*np.sin(P[...,2]*f*1.07+1.1*np.sin(P[...,0]*f*.6)+g*3)
def visage(B,f=0.,oeil=True,nez=1.,joue=0.,oreille=True,cou=True):
    """tête nue de 24 cm ; origine entre les oreilles ; f : traits féminins 0..1"""
    m=1-f;B.ell((0,.042,-.014),(.0745,.083,.096),.03);B.ell((0,-.02,.024),(.0595-.003*f,.088,.064),.03);B.ell((0,-.066,.034),(.050-.007*f,.038-.004*f,.049),.03);B.ell((0,-.096+.006*f,.070-.003*f),(.019-.004*f,.0155,.0155),.022)
    for s in SY:
        B.tube([(s*.056,-.04,.0),(s*.046,-.078,.034),(s*.018,-.098,.066)],[.014,.014-.003*f,.013],.022);B.ell((s*(.0425+joue*.004),-.012,.0605),(.0215,.0155,.017),.022);B.ell((s*.034,-.04,.063),(.020+joue*.008,.024,.018+joue*.006),.024)
        B.ell((s*.061,.03,.035),(.014,.03,.03),.02)
    B.tube([(-.040,.026,.069),(-.018,.0285,.083),(0,.026,.085),(.018,.0285,.083),(.040,.026,.069)],[.0085-.003*f]*5,.016)
    for s in SY:B.ell((s*.0325,.0095,.096),(.0195,.0105,.0155),.012,s=-1)
    if oeil:
        for s in SY:
            B.ell((s*.0315,.0095,.0735),.0128,.0008);B.tube([(s*.0475,.0075,.0735),(s*.040,.0155,.0815),(s*.031,.0178,.0862),(s*.022,.0145,.0855),(s*.0165,.0075,.0815)],[.0026,.0036,.0038,.0034,.0026],.003);B.tube([(s*.0465,.0055,.074),(s*.038,.0010,.0815),(s*.029,.0002,.0845),(s*.018,.0045,.0815)],[.002,.0026,.0027,.0022],.004)
    B.tube([(0,.024,.0865),(0,.002,.0955*1+.001*nez),(0,-.018,.1055+.002*nez)],[.0074,.0072-.001*f,.0088-.001*f],.010);B.ell((0,-.0245,.1085+.002*nez),(.0103-.0014*f,.0088,.0095),.007)
    for s in SY:B.ell((s*(.0118-.0012*f),-.0275,.0985),(.0072,.0066,.0095),.005);B.ell((s*.0058,-.0348,.104),(.0034,.0032,.0052),.002,s=-1)
    B.ell((0,-.048,.086),(.024,.018,.012),.012);e=.0008+.0012*f
    B.tube([(-.0245,-.0555,.0845),(-.012,-.0520,.0948),(-.0045,-.0500,.0985),(0,-.0512,.0985),(.0045,-.0500,.0985),(.012,-.0520,.0948),(.0245,-.0555,.0845)],[.0022,.0036+e,.0042+e,.0038+e,.0042+e,.0036+e,.0022],.004);B.tube([(-.021,-.0585,.0865),(-.009,-.0622,.0955),(0,-.0632,.0972),(.009,-.0622,.0955),(.021,-.0585,.0865)],[.0025,.0048+e,.0054+e,.0048+e,.0025],.004);B.tube([(-.0265,-.0562,.087),(-.010,-.0565,.1005),(0,-.0572,.1022),(.010,-.0565,.1005),(.0265,-.0562,.087)],.0012,.0028,s=-1)
    B.ell((0,-.0765,.0965),(.016,.0052,.0065),.009,s=-1)
    if oreille:
        for s in SY:
            R=rot(.18,s*.42,0);B.ell((s*.0785,-.002,-.012),(.0068,.0315,.0185),.006,R);B.ell((s*.0855,.001,-.0075),(.0062,.0205,.0105),.004,R,-1);B.ell((s*.0775,-.028,-.002),(.0055,.009,.0075),.006)
    if cou:
        B.tube([(0,-.05,-.022),(0,-.21,-.034)],[.051-.006*f,.055-.007*f],.03)
        for s in SY:B.tube([(s*.050,-.055,-.026),(s*.014,-.195,.016)],[.011,.010],.018)
        if m>.5:B.ell((0,-.128,.024),(.010,.012,.010),.012)
def meche(P,t,f):return np.sin(t*f+P[...,1]*34+1.6*np.sin(P[...,1]*41+t*3)+.9*np.sin(t*7.3+P[...,1]*70))
def barbe(B,l=.05,mo=True,am=.0016):
    """barbe taillée et moustache, mèches en relief"""
    def f(P):t=np.arctan2(P[...,0],P[...,2]-.01);q=(P-V(0,-.075-l*.35,.045).astype('f4'))/V(.057,.045+l*.62,.053).astype('f4');a=np.sqrt((q*q).sum(-1))+1e-6;return np.maximum((a-1)*.047-am*meche(P,t,15)-am*.6*meche(P[...,::-1],t,31),-(P[...,2]+.012-.25*(P[...,1]+.06)))
    B.champ(f,(-.075,-.16-l,-.03),(.075,-.02,.13),.010);B.tube([(-.023,-.0572,.093),(0,-.0588,.106),(.023,-.0572,.093)],[.0035,.0045,.0035],.004,s=-1)
    for s in SY:B.tube([(s*.053,-.045,.024),(s*.061,.0,.014),(s*.064,.025,.012)],[.015,.0095,.007],.014)
    if mo:
        for s in SY:B.tube([(s*.002,-.0425,.103),(s*.014,-.0455,.101),(s*.029,-.056,.090),(s*.037,-.067,.081)],[.0060,.0080,.0062,.0025],.005)
        B.gonfle(lambda P:-.0009*np.sin(np.abs(P[...,0])*760+P[...,1]*420)*(np.abs(P[...,1]+.05)<.018)*(P[...,2]>.08),(-.045,-.075,.07),(.045,-.03,.13))
def calotte(B,vol=1.,front=.075,tempe=.03,bas=-.05,am=.0022,fr=15,raie=0.,k=.007,boucle=0.):
    """cheveux courts : coque sur le crâne ; racines suivant le front, la tempe, le tour de l'oreille et la nuque ; mèches en relief"""
    def f(P):
        x,y,z=P[...,0],P[...,1],P[...,2];q=np.sqrt((x/(.0805+.006*(vol-1)))**2+((y-.046)/(.0905+.012*(vol-1)))**2+((z+.017)/(.1035+.007*(vol-1)))**2)+1e-6;t=np.arctan2(x-raie,z+.02);w=meche(P,t,fr);d=(q-1)*.085-am*w-am*.5*meche(P[...,::-1],t,fr*2.1)-boucle*bruit(P,170.)
        L=np.interp(z,[-.13,-.045,-.022,.008,.022,.040,.062,.080,.1],[bas-.012,bas,.012,-.002,.004,tempe+.008,front-.022,front,front])+.0035*w;return np.maximum(d,(L-y)*.62)
    B.champ(f,(-.1,-.09,-.14),(.1,.16,.11),k)
