"""Pont ferroviaire classique sur le Rhône : treillis métallique à 8 travées, relevé sur le LiDAR HD de l'IGN.
Repère de l'ouvrage : s le long de l'axe (Avignon -> Villeneuve), t en travers (t>0 = côté aval/sud-ouest), z altitude."""
import numpy as np
C0=np.array([-1795.1,-1554.6]);C1=np.array([-2157.3,-1038.5]);U=(C1-C0)/np.hypot(*(C1-C0));N=np.array([-U[1],U[0]])
SM=340.                                   # origine des s dans le fichier
S0,S1=60.,617.;PILES=118.64+73*np.arange(7) # appuis : 58,6 m, six travées de 73 m, 60,4 m
PAS=3.655;NOEUD=118.64+1.73;MONT=118.64+3.42 # pas du treillis, phase des nœuds et des montants
ZB,ZH=23.45,31.55;TR=((-5.3,-4.1),(3.9,5.1)) # bas et haut des poutres, faces des deux poutres
DUCS=[(264.7,27.5),(410.5,27.4),(264.8,-27.5),(337.4,-27.5),(410.1,-27.3)]
FER=np.array([74,60,53.]);FER2=np.array([62,52,48.]);PIE=np.array([188,180,162.]);CHAP=np.array([204,197,180.]);BAL=np.array([128,120,110.]);GRIS=np.array([92,94,94.])
def xy(s,t):return C0+U*np.asarray(s)[...,None]+N*np.asarray(t)[...,None]
class M:
    def __init__(q):q.V,q.F,q.C,q.n=[],[],[],0;q.r=np.random.default_rng(4)
    def add(q,V,F,c,var=.06):
        V=np.asarray(V,float);q.V.append(V);q.F.append(np.asarray(F)+q.n);q.C.append(np.tile(np.clip(c*(1+q.r.uniform(-var,var)),0,255),(len(V),1)));q.n+=len(V)
    def poutre(q,a,b,l,h,c,ref=(0,0,1),bouts=True):
        """barre de section l x h entre a et b ; h est porté par la direction ref"""
        a,b=np.array(a,float),np.array(b,float);d=(b-a)/np.linalg.norm(b-a);w=np.cross(np.array(ref,float),d);w/=np.linalg.norm(w);v=np.cross(d,w);w*=l/2;v*=h/2
        V=[p+i*w+j*v for p in(a,b) for i,j in((-1,-1),(1,-1),(1,1),(-1,1))];F=[f for i in range(4) for f in((i,(i+1)%4,4+(i+1)%4),(i,4+(i+1)%4,4+i))]
        if bouts:F+=[(0,3,2),(0,2,1),(4,5,6),(4,6,7)]
        q.add(V,np.array(F),c)
    def bloc(q,s0,s1,t0,t1,z0,z1,c,fruit=0.):
        f=fruit;V=[(s0-f,t0-f,z0),(s1+f,t0-f,z0),(s1+f,t1+f,z0),(s0-f,t1+f,z0),(s0,t0,z1),(s1,t0,z1),(s1,t1,z1),(s0,t1,z1)]
        q.add(V,[(i,(i+1)%4,4+(i+1)%4) for i in range(4)]+[(i,4+(i+1)%4,4+i) for i in range(4)]+[(4,5,6),(4,6,7),(0,2,1),(0,3,2)],c)
    def prisme(q,P,z0,z1,c,fruit=0.):
        """contour convexe P (sens direct) entre z0 et z1, élargi de fruit à la base"""
        P=np.asarray(P,float);n=len(P);g=P.mean(0);e=P-g;B=g+e*(1+fruit/np.maximum(np.hypot(*e.T),.1))[:,None]
        q.add(np.r_[np.c_[B,np.full(n,z0)],np.c_[P,np.full(n,z1)]],[f for i in range(n) for f in((i,(i+1)%n,n+(i+1)%n),(i,n+(i+1)%n,n+i))]+[(n,n+i,n+i+1) for i in range(1,n-1)],c)
def oblong(s,l,t0,t1,k=5):
    """plan de pile : corps droit, avant-bec et arrière-bec arrondis"""
    a=np.linspace(0,np.pi,k+2);r=l/2;return np.r_[np.c_[s+r*np.cos(a),t1-r+r*np.sin(a)],np.c_[s-r*np.cos(a),t0+r-r*np.sin(a)]]
def modele(zsol):
    q=M();fer=lambda *a,**k:q.poutre(*a,**k)
    for k,(ta,tb) in enumerate(TR):
        tm=(ta+tb)/2;ex=1 if k else -1
        # membrures caissonnées
        q.bloc(S0,S1,ta,tb,ZB,ZB+.95,FER);q.bloc(S0,S1,ta,tb,ZH-.62,ZH,FER);q.bloc(S0,S1,ta-.12,tb+.12,ZH-.05,ZH+.03,FER2)
        # croix de Saint-André superposées : chaque diagonale franchit deux panneaux
        z0,z1=ZB+.9,ZH-.6;pente=1.
        for i in range(-60,170):
            for sens in(1,-1):
                f=lambda z:NOEUD+PAS*i+sens*(z-27.6)/pente
                a,b=(f(z0),z0),(f(z1),z1)
                if min(a[0],b[0])<S0-4 or max(a[0],b[0])>S1+4:continue
                def coupe(p,o):
                    for lim,cote in((S0+.5,-1),(S1-.5,1)):
                        if (p[0]-lim)*cote>0:p=(lim,p[1]+(o[1]-p[1])*(lim-p[0])/(o[0]-p[0]))
                    return p
                if (a[0]<S0+.5 and b[0]<S0+.5) or (a[0]>S1-.5 and b[0]>S1-.5):continue
                a,b=coupe(a,b),coupe(b,a)
                for t in((ta+.10,tb-.22) if sens>0 else (ta+.22,tb-.10)):fer((a[0],t,a[1]),(b[0],t,b[1]),.42,.10,FER if sens>0 else FER2,ref=(0,1,0),bouts=False)
        # montants en retrait
        for s in np.arange(MONT-PAS*40,S1-1,PAS):
            if s>S0+1:fer((s,tm,ZB+.9),(s,tm,ZH-.6),.7,.2,FER2,ref=(1,0,0),bouts=False)
        for s in(S0+.45,S1-.45,*[p+d for p in PILES for d in(-.55,.55)]):fer((s,tm,ZB+.9),(s,tm,ZH-.6),1.1,.7 if s in(S0+.45,S1-.45) else .3,FER,ref=(1,0,0),bouts=False)
    # tablier : dalle, ballast, rails et pièces de pont
    q.bloc(S0,S1,-4.1,3.9,ZB+.55,ZB+.7,FER2);q.bloc(S0-8,S1+20,-3.9,3.7,ZB+.7,24.42,BAL)
    for v in(-2.05,1.75):
        for d in(-.72,.72):q.bloc(S0-8,S1+20,v+d-.035,v+d+.035,24.42,24.58,GRIS)
    pan=np.arange(MONT-PAS*40,S1-1,PAS);pan=pan[pan>S0+1]
    for i,s in enumerate(pan):
        q.bloc(s-.15,s+.15,-4.1,3.9,ZB-.02,ZB+.55,FER2)
        fer((s,-4.1,ZH-.25),(s,3.9,ZH-.25),.3,.3,FER2,bouts=False);fer((s,-4.1,29.86),(s,3.9,29.86),.16,.16,FER2,bouts=False)
        for a,b in((-4.1,-.1),(3.9,-.1)):fer((s,a,29.86),(s,b,ZH-.4),.12,.12,FER2,bouts=False)
        if i+1<len(pan):  # contreventement supérieur, croisé une fois tous les deux panneaux
            j=int(round((s-MONT)/PAS))%2
            for t in(-4.1,3.9):
                a,b=((s,t,ZH-.2),(pan[i+1],-.1,ZH-.2)) if not j else ((s,-.1,ZH-.2),(pan[i+1],t,ZH-.2))
                fer(a,b,.3,.1,FER2,bouts=False)
    fer((S0,-.1,ZH-.2),(S1,-.1,ZH-.2),.25,.15,FER2,bouts=False)
    # passerelle de service et conduite, côté amont
    q.bloc(S0,S1,-6.2,-5.3,25.3,25.4,FER2)
    for z in(25.95,26.5):fer((S0,-6.15,z),(S1,-6.15,z),.06,.06,FER2,bouts=False)
    for s in np.arange(S0+1,S1,PAS):fer((s,-6.15,25.4),(s,-6.15,26.5),.06,.06,FER2,ref=(1,0,0),bouts=False);fer((s,-5.3,24.5),(s,-6.15,25.3),.1,.1,FER2,ref=(1,0,0),bouts=False)
    a=np.linspace(0,2*np.pi,8,endpoint=False);n=8;c=np.c_[-5.9+.33*np.cos(a),23.92+.33*np.sin(a)];q.add([(s,*p) for s in(S0,S1) for p in c],[f for i in range(n) for f in((i,(i+1)%n,n+(i+1)%n),(i,n+(i+1)%n,n+i))],GRIS)
    # piles en rivière : fût à fruit léger, chaperon, sommiers et appareils d'appui
    for p in PILES:
        q.prisme(oblong(p,3.1,-7.3,7.3),12.6,21.1,PIE,.35);q.prisme(oblong(p,3.7,-7.6,7.6),15.,16.9,PIE,.25)
        q.prisme(oblong(p,3.9,-7.6,7.7),21.1,21.45,CHAP);q.prisme(oblong(p,4.2,-7.75,7.85),21.45,21.8,CHAP)
        for ta,tb in TR:
            for d in(-.75,.75):q.bloc(p+d-.45,p+d+.45,ta+.1,tb-.1,21.8,22.5,CHAP);q.bloc(p+d-.3,p+d+.3,ta+.2,tb-.2,22.5,ZB,FER)
    # culée côté Avignon : massif à corniche et mur garde-grève
    q.bloc(47,60.9,-6.9,6.9,15.5,20.9,PIE,.12);q.bloc(46.8,61.5,-7.3,7.3,20.9,21.7,CHAP);q.bloc(46,58.9,-6.1,6.1,21.7,24.1,PIE)
    for t in(-1,1):q.bloc(38,58.6,*sorted((t*5.3,t*5.9)),21.,25.9,PIE);q.bloc(37.9,58.8,*sorted((t*5.15,t*6.05)),25.9,26.1,CHAP)
    # culée côté Villeneuve : deux tours de pierre encadrent les voies
    q.bloc(614.6,634,-6.,6.,15.5,24.1,PIE);q.bloc(614.2,619.2,-7.2,7.2,15.5,20.9,PIE,.12);q.bloc(613.8,619.6,-7.6,7.6,20.9,21.6,CHAP);q.bloc(617.2,619.2,-5.5,5.5,21.6,24.1,PIE)
    for t in(-1,1):
        lo=lambda a,b:sorted((t*a,t*b));e=6.9
        q.bloc(614.7,618.9,*lo(5.35,e),21.6,31.1,PIE);q.bloc(614.4,619.2,*lo(5.3,e+.25),24.6,25.05,CHAP);q.bloc(614.2,619.4,*lo(5.25,e+.4),31.1,31.75,CHAP)
        q.bloc(614.9,618.7,*lo(5.5,e-.1),31.75,32.2,PIE);q.bloc(615.5,618.1,*lo(5.7,e-.4),32.2,32.7,PIE)
        q.bloc(619,636,*lo(5.4,6.),21.,25.4,PIE);q.bloc(619,636.1,*lo(5.25,6.15),25.4,25.6,CHAP)
    for ta,tb in TR:
        for s in(S0+.6,S1-1.2):q.bloc(s-.5,s+.5,ta+.1,tb-.1,21.6,ZB,FER)
    # ducs-d'Albe devant les passes navigables
    for s,t in DUCS:
        a=np.linspace(0,2*np.pi,8,endpoint=False);q.prisme(np.c_[s+.7*np.cos(a),t+.7*np.sin(a)],12.5,22.2,GRIS);q.prisme(np.c_[s+.8*np.cos(a),t+.8*np.sin(a)],21.6,22.3,np.array([190,176,96.]))
    V,F,C=np.concatenate(q.V),np.concatenate(q.F),np.concatenate(q.C)
    return V,F,C
def est(g):
    """le trait simple « Pont » de la BD TOPO que ce modèle remplace"""
    c=g.centroid;return abs(c.x+1976)+abs(c.y+1296)<40 and g.length>500
def degage(x,y,m=11.):
    """points à moins de m mètres de l'ouvrage (arbres à retirer)"""
    p=np.c_[x,y]-C0;s=p@U;t=p@N;return (s>42)&(s<640)&(abs(t)<m)
if __name__=='__main__':
    V,F,C=modele(None);print('pont ferroviaire',len(V),'sommets',len(F),'triangles',V.min(0),V.max(0))
    # contrôle : volumes orientés vers l'extérieur (volume signé positif de chaque pièce fermée)
    A,B,D=V[F[:,0]],V[F[:,1]],V[F[:,2]];print('volume signé',round(float((np.einsum('ij,ij->i',A-V.mean(0),np.cross(B-V.mean(0),D-V.mean(0)))).sum()/6)))
