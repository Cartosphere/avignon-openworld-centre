"""Cheval de bois au galop sauté, sculpté par champs de distance (sculpte.py), d'après la silhouette des chevaux de la place de l'Horloge (Panoramax 2017). x côté, y haut (0 = sabots), z devant.
Pièces : 0 corps, 1 crins, 2 tapis, 3 selle, 4 harnais, 5 sabots. aQ = pièce, distance au bord (tapis, harnais), creux. -> carrou/cheval.npz"""
import sys,numpy as np;sys.path.insert(0,'src')
from sculpte import Bloc
h=float(sys.argv[1]) if len(sys.argv)>1 else .0085
S=(1,-1);cl=np.clip
def neuf():return Bloc((-.27,.12,-.98),(.27,1.60,1.06),h)
def corps(B):
    B.ell((0,.80,-.02),(.150,.172,.44),.05).ell((0,.81,.30),(.146,.192,.19),.06).ell((0,.84,-.34),(.160,.180,.205),.06).ell((0,.70,.06),(.125,.115,.30),.06)
    B.tube([(0,.88,.34),(0,1.05,.48),(0,1.22,.565),(0,1.335,.590)],[.155,.125,.098,.078],.05,sc=(.70,1,1))
    B.tube([(0,1.345,.600),(0,1.265,.715),(0,1.165,.815),(0,1.120,.850)],[.082,.071,.050,.045],.035,sc=(.78,1,1))
    for s in S:
        B.ell((s*.036,1.262,.660),(.036,.070,.066),.02).ell((s*.030,1.330,.665),(.030,.030,.034),.018).ell((s*.026,1.118,.868),(.024,.030,.030),.012)
        B.ell((s*.030,1.132,.892),(.010,.013,.012),.006,s=-1).ell((s*.053,1.298,.690),(.012,.017,.019),.006,s=-1).ell((s*.049,1.298,.690),(.012,.0145,.0165),.002)
        B.tube([(s*.034,1.395,.575),(s*.046,1.455,.580),(s*.040,1.502,.600)],[.020,.021,.005],.012,sc=(.8,1,.9));B.ell((s*.050,1.448,.597),(.010,.030,.009),.005,s=-1)
        B.tube([(s*.040,1.30,.72),(s*.030,1.20,.80)],[.010,.008],.02) # arête de la joue
    B.ell((0,1.088,.835),(.030,.018,.034),.012);B.tube([(-.05,1.098,.868),(0,1.092,.888),(.05,1.098,.868)],.0045,.005,s=-1)
    # antérieurs : un replié, un tendu
    J=[((1,(.092,.74,.30)),(.098,.600,.455),(.092,.555,.625),(.090,.405,.640),(.088,.335,.575)),((-1,(.092,.74,.30)),(.100,.590,.430),(.094,.495,.585),(.090,.345,.690),(.088,.270,.745))]
    for (s,a),b,c,d,e in J:B.tube([(s*p[0],p[1],p[2]) for p in(a,b,c,d,e)],[.092,.066,.041,.029,.034],.035);B.ell((s*c[0],c[1],c[2]),(.040,.044,.046),.02)
    P=[((1,(.090,.78,-.36)),(.108,.605,-.360),(.098,.470,-.575),(.092,.300,-.660),(.090,.215,-.735)),((-1,(.090,.78,-.36)),(.108,.590,-.335),(.098,.440,-.520),(.092,.270,-.575),(.090,.185,-.650))]
    for (s,a),b,c,d,e in P:B.tube([(s*p[0],p[1],p[2]) for p in(a,b,c,d,e)],[.120,.090,.045,.031,.036],.04);B.ell((s*c[0],c[1]+.01,c[2]-.01),(.036,.050,.048),.02)
    # muscles
    for s in S:B.ell((s*.120,.76,.30),(.035,.10,.075),.05).ell((s*.128,.80,-.33),(.040,.12,.11),.06);B.gonfle(lambda P,s=s:.010*np.exp(-((P[...,2]-.17+.25*(P[...,1]-.75))/.022)**2)*cl(np.abs(P[...,0])/.1,0,1)*(np.abs(P[...,1]-.78)<.13),(-.27,.6,0),(.27,1.0,.35)) if s>0 else None
    return B
SAB=[((.088,.300,.545),(.0,-.55,-.85)),((-.088,.235,.780),(0,-.75,.66)),((.090,.175,-.770),(0,-.72,-.70)),((-.090,.145,-.688),(0,-.72,-.70))]
def sabots(B):
    for c,d in SAB:c=np.array(c);d=np.array(d)/np.linalg.norm(d);B.tube([c-d*.022,c+d*.045],[.036,.049],.004);B.boite(c+d*.085,(.09,.09,.09),.002,.003,None,-1) if 0 else None
    return B
def crins(B):
    r=np.random.default_rng(4);t=np.linspace(0,1,15)
    for i,u in enumerate(t):
        y,z=np.interp(u,[0,.35,.7,1],[1.415,1.33,1.17,.985]),np.interp(u,[0,.35,.7,1],[.605,.500,.395,.255])
        for s,L in((1,.21+.05*r.random()),(-1,.10)):
            w=.050+.012*np.sin(i*2.4);q=[(0,y+.012,z)]+[(s*(.045+.055*k**.6+.012*np.sin(k*6+i)),y-L*k**1.25,z+.02-.10*k+.030*np.sin(k*7+i*.9)) for k in(.25,.5,.75,1.)];B.tube(q,[.024,.030,.028,.021,.006],.010,sc=(.62,1,1.1))
    for k in range(4):B.tube([(0,1.43,.590),(.012*(k-1.5),1.425,.655),(.018*(k-1.5),1.345,.700),(.020*(k-1.5),1.285,.735)],[.020,.022,.016,.004],.008)
    for i in range(9):
        a=i*.7;e=.026*(i>0);q=[(0,.945,-.505),(0,.985,-.600),(e*np.sin(a),.900,-.735),(1.5*e*np.sin(a),.720,-.805+1.4*e*np.cos(a)),(2.*e*np.sin(a+.5),.520,-.800+2*e*np.cos(a+.5)),(1.*e*np.sin(a+1),.34,-.86-.03*np.sin(a))];B.tube(q,[.030,.036,.042,.040,.032,.006],.012)
    return B
def coque(D,e,f,B):
    """épaisseur posée sur le corps, limitée à la région f<0"""
    C=neuf();G=np.stack(np.meshgrid(*[C.o[i]+np.arange(C.n[i])*h for i in range(3)],indexing='ij'),-1).astype('f4');q=f(G);C.D=np.maximum(np.maximum(D-e,-(D+.012)),q);return C,f
def tapis(P):
    x,y,z=np.abs(P[...,0]),P[...,1],P[...,2];b=.655+.10*cl(np.abs(z+.05)/.25,0,1)**2-.035*np.abs(np.sin((z+.05)*24.));return np.maximum(np.maximum(b-y,np.abs(z+.05)-.245-.05*(y-.80)),y-1.1)
def harnais(P):
    x,y,z=np.abs(P[...,0]),P[...,1],P[...,2];b=lambda d,w:np.abs(d)-w;L=[]
    tz=(z-.60)*.76-(y-1.345)*.65;tn=(z-.60)*.65+(y-1.345)*.76 # le long / au travers de la tête
    te=(y>1.05)&(z>.52)&(y>1.0+(.95-z)*.35)
    L+=[np.where(te&(tz>.15),b(tz-.235,.012),9),np.where(te&(tn>-.09),b(tz-.052,.011),9),np.where(te,np.maximum(b(tn-.004-.12*(tz-.05),.010),np.maximum(.03-tz,tz-.24)),9),np.where(te,np.maximum(b(tz+.010+.2*tn,.011),tn-.03),9)]
    L.append(np.maximum(b(y-.835-.35*(z-.33)-.08*cl(.12-x,0,1),.030),.16-z)*1.) # collier de poitrail
    L.append(np.maximum(b(y-.86+.10*(z+.4),.024),z+.27)) # avaloire
    L.append(np.maximum(b((z-.10)+.05*(y-.7),.020),y-.72)) # sangle
    L.append(np.where((y>.9)&(z>.12)&(z<.72),np.maximum(b(y-1.165-1.02*(z-.60)+.10*x*0,.0085),.0),9)) # rênes
    return np.minimum.reduce(L)
def selle(B):
    B.ell((0,.985,-.06),(.115,.035,.155),.02).ell((0,1.03,-.205),(.105,.060,.035),.03).ell((0,1.045,.085),(.055,.055,.032),.03)
    for s in S:B.ell((s*.150,.865,-.02),(.022,.125,.085),.02);B.tube([(s*.168,.82,.0),(s*.176,.66,.02)],.006,.004);B.tube([(s*.150,.590,.02),(s*.150,.655,.02),(s*.196,.655,.02),(s*.196,.590,.02),(s*.150,.590,.02)],.007,.004)
    return B
if __name__=='__main__':
    from scipy import ndimage as nd
    B=corps(neuf());D=B.D.copy();O=[]
    def met(C,k,n,li=.6,f=None):
        v,F,N,A=C.maille(n,li)[:4];q=np.zeros(len(v)) if f is None else cl(-f(v.astype('f4'))/.05,0,1);O.append((k,v,N,F,q,np.asarray(A)));print(k,len(v),len(F))
    nx=[int(a) for a in sys.argv[2].split(',')] if len(sys.argv)>2 else (4600,2600,900,900,2200,420)
    met(B,0,nx[0]);met(crins(neuf()),1,nx[1],.5)
    for k,e,f,n in((2,.010,tapis,nx[2]),(4,.009,harnais,nx[4])):C,f=coque(D,e,f,B);met(C,k,n,.35,f)
    met(selle(neuf()),3,nx[3],.5);met(sabots(neuf()),5,nx[5],.4)
    V=[];N=[];F=[];Q=[];o=0
    for k,v,n,f,q,a in O:V.append(v);N.append(n);F.append(f+o);Q.append(np.c_[np.full(len(v),k),q*255,cl(a,0,1)*255]);o+=len(v)
    np.savez(sys.argv[3] if len(sys.argv)>3 else 'carrou/cheval.npz',v=np.concatenate(V),n=np.concatenate(N),f=np.concatenate(F),q=np.concatenate(Q))
