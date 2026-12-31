"""Pont du Royaume, de la Barthelasse à Villeneuve-lès-Avignon (secteur ouest, déborde de 30 m sur la rive droite).
Axe : OpenStreetMap. Profil des deux extrémités, largeurs, trottoirs : LiDAR HD (IGN). Milieu du profil (parabole raccordée aux deux bouts), épaisseur du tablier et piles : aspect supposé."""
import numpy as np,shapely
DEC=np.array([742.,50.]);A_=np.array([-964.6,165.9])+DEC;B_=np.array([-1142.3,256.])+DEC;U=(B_-A_)/np.hypot(*(B_-A_));N_=np.array([-U[1],U[0]]);S0,S1=-3.,226.;PILE=(38.,91.,144.,197.)
CLAIR=np.array([.74,.72,.67]);BET=np.array([.60,.585,.55]);TA=(-10.35,-8.62,-8.58,3.38,3.42,4.95) # bords : trottoir large au sud-ouest, chaussée, trottoir étroit
def zt(s):
    if s<40:return float(np.interp(s,(-30,0,20,40),(25.61,26.21,26.72,27.22)))
    x=s-40;return float(27.22+.025*x-1.862e-4*x*x) if s<222 else 25.60-.02*(s-222)
def travers(e):return -.02 if e<-8.6 else .0 # hauteur ajoutée : voir place()
P2=lambda s,e:A_+U*s+N_*e
POLY=shapely.Polygon([P2(S0,-10.7),P2(S1,-10.7),P2(S1,5.3),P2(S0,5.3)])
def quad(s,mat,Q,vers,C):
    Q=np.asarray(Q,float);n=np.cross(Q[1]-Q[0],Q[2]-Q[0]);s.quad(mat,Q if n@np.asarray(vers,float)>0 else Q[::-1],None,np.repeat([tuple(C)],4,0))
def place(s,sol,leger=False):
    import lot as VG
    J=VG.Lot();n=np.array([*N_,0.]);P=lambda x,e,z:[*P2(x,e),z];X=np.unique(np.r_[S0,np.arange(0,S1,6. if leger else 3.),PILE,S1]);H=(0,0,1);B=(0,0,-1)
    for a,b in zip(X[:-1],X[1:]):
        za,zb=zt(a)+.03,zt(b)+.03;f=lambda e0,h0,e1,h1,v,c,mat='enduit':quad(s,mat,[P(a,e0,za+h0),P(b,e0,zb+h0),P(b,e1,zb+h1),P(a,e1,za+h1)],v,c)
        f(-10.35,.16,-8.6,.16,H,(.56,.54,.49),'trottoir');f(-8.6,.16,-8.6,-.02,n,CLAIR);f(-8.6,-.02,-2.6,.05,H,(.235,.232,.228),'trottoir');f(-2.6,.05,3.4,-.02,H,(.235,.232,.228),'trottoir');f(3.4,-.02,3.4,.14,-n,CLAIR);f(3.4,.14,4.95,.14,H,(.56,.54,.49),'trottoir')
        for e,sg,h in((-10.35,-1,.16),(4.95,1,.14)):
            w=e+sg*.28;f(e,h,e,h+.10,-n*sg,CLAIR);f(e,h+.10,w,h+.10,H,CLAIR);f(w,h+.10,w,-.55,n*sg,BET*1.05);f(w,-.55,e-sg*1.6,-.8,B,BET*.6)
            for q,l in((1.10,.07),(.78,.035),(.46,.035)):J.poutre(P(a,e+sg*.12,za+h+q),P(b,e+sg*.12,zb+h+q),l,l,(.40,.44,.45))
            for q in np.arange(a,b-.01,1.5):J.poutre(P(q,e+sg*.12,zt(q)+.03+h+.08),P(q,e+sg*.12,zt(q)+.03+h+1.12),.06,.06,(.40,.44,.45))
        f(-8.75,-.8,-8.35,-2.2,-n,BET*.9);f(3.35,-.8,2.95,-2.2,n,BET*.9);f(-8.35,-2.2,2.95,-2.2,B,BET*.6)
        for q in np.arange(a,b-.01,6.) if not leger else():
            for e in(-8.35,3.15,*((-2.66,) if int(q)%12<6 else())):quad(s,'trottoir',[P(q,e-.06,zt(q)+.045+(.05 if e==-2.66 else 0)),P(min(q+3,b),e-.06,zt(min(q+3,b))+.045+(.05 if e==-2.66 else 0)),P(min(q+3,b),e+.06,zt(min(q+3,b))+.045+(.05 if e==-2.66 else 0)),P(q,e+.06,zt(q)+.045+(.05 if e==-2.66 else 0))],H,(.86,.86,.84))
    for p in PILE: # piles en rivière, extrémités arrondies ; les deux premières et dernières posent sur les berges
        z1=zt(p)-2.17;k=5 if leger else 9;t=np.linspace(-np.pi/2,np.pi/2,k);l=4.3;q=[(-.8*np.sin(a),l+.8*np.cos(a)) for a in t]+[(.8*np.sin(a),-l-.8*np.cos(a)) for a in t];q=[(a,b-2.7) for a,b in q]
        for i in range(len(q)):
            a,b=q[i],q[(i+1)%len(q)];m=np.array([(a[0]+b[0])/2,(a[1]+b[1])/2+2.7]);v=[*(U*m[0]+N_*(m[1] if abs(m[1])>l else 0)),0];quad(s,'enduit',[P(p+a[0],a[1],11.),P(p+b[0],b[1],11.),P(p+b[0],b[1],z1),P(p+a[0],a[1],z1)],v,BET*.88)
    for p,sg in((S0+2.,1),(S1-2.5,-1)):quad(s,'enduit',[P(p,-10.6,14.),P(p,5.2,14.),P(p,5.2,zt(p)-.5),P(p,-10.6,zt(p)-.5)],[*(U*sg),0],BET*.85) # culées
    J.pose(s,'mobilier');print('pont du Royaume',s.ntri())
def arbres(A):
    k=~shapely.contains_xy(POLY.buffer(2),A[:,0],A[:,1]);print('arbres retirés sous le pont',(~k).sum());return A[k]
def mobilier(I):
    Z=POLY.buffer(.8);return {c:[q for q in v if not shapely.contains_xy(Z,q[0],q[1])] for c,v in I.items()}
