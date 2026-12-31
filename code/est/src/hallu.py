"""Hall d'honneur de l'ancien hôpital Sainte-Marthe (université) : calcaire pâle, terrazzo poli, menuiseries brunes moulurées.
Cotes : relevé photo 360° de l'auteur (2022), mis à l'échelle sur la façade ; mur ouest recoupé avec Panoramax (17/12/2016), consulté et non reproduit.
Photos consultées comme référence, non reproduites ; pièces voisines complétées."""
import numpy as np
from prim import *
from stpierre import ruban
from horloge import Fa
import escal
MUR,SOL,BOIS,OBJ,VER='hall_mur','hall_sol','hall_mobilier','hall_mobilier_objet','hall_verre'
NO,NC=(.285,.205,.165),(.335,.245,.20);LO=8.5;PR=11.7;H=6.9;LAMPE=(1.,1.,.96);CIEL=(.99,1.,1.)
class Men:
    """menuiserie moulurée : bâti, gorge, plate-bande et table saillante"""
    def __init__(s,S0):s.S=S0
    def aplat(s,mat,Q,c,dos=False):
        dos=dos or mat==SOL
        s.S.add(mat,Q,[[0,1,2],[0,2,3]]+([[0,2,1],[0,3,2]] if dos else []),None,np.repeat([c],4,0))
    def r(s,w,a,b,c,d,e,g=True,mat=BOIS,col=NO,dos=False):s.aplat(mat,[w.P(a,c,e),w.P(b,c,e),w.P(b,d,e),w.P(a,d,e)] if g else [w.P(b,c,e),w.P(a,c,e),w.P(a,d,e),w.P(b,d,e)],col,dos)
    def bloc(s,w,a,b,c,d,e0,e1,mat=OBJ,col=NO):
        P=rect(w.q((a+b)/2,(e0+e1)/2),w.u,(b-a)/2,(e1-e0)/2);V=np.r_[np.c_[P,np.full(4,w.g+c)],np.c_[P,np.full(4,w.g+d)]];s.S.add(mat,V,[[0,1,5],[0,5,4],[1,2,6],[1,6,5],[2,3,7],[2,7,6],[3,0,4],[3,4,7],[4,5,6],[4,6,7],[2,1,0],[3,2,0]],None,np.repeat([col],8,0))
    def panneau(s,w,a,b,c,d,e,sg=1,pr=((0,0),(.022,.020),(.045,.004),(.060,-.012),(.10,-.012),(.135,.006)),col=NC):
        R=[[w.P(a+k,c+k,e+sg*h),w.P(b-k,c+k,e+sg*h),w.P(b-k,d-k,e+sg*h),w.P(a+k,d-k,e+sg*h)] for k,h in pr]
        for A,B in zip(R[:-1],R[1:]):
            for i in range(4):j=(i+1)%4;Q=[A[i],A[j],B[j],B[i]];s.aplat(BOIS,Q if sg>0 else Q[::-1],col)
        s.aplat(BOIS,R[-1] if sg>0 else R[-1][::-1],col)
    def vantail(s,w,a,b,z0,z1,e,T,sg=1,ep=.055,c=NO,cp=NC,mo=.11,deux=False):
        zs=[z0]+[v for t in T for v in t]+[z1]
        for sg_,e_ in((sg,e),(-sg,e-sg*ep)) if deux else((sg,e),):
            for x0,x1 in((a,a+mo),(b-mo,b)):s.r(w,x0,x1,z0,z1,e_,sg_>0,col=c)
            for u,v in zip(zs[0::2],zs[1::2]):s.r(w,a+mo,b-mo,u,v,e_,sg_>0,col=c)
            for u,v in T:s.panneau(w,a+mo,b-mo,u,v,e_,sg_,col=cp)
        if not deux:s.r(w,a,b,z0,z1,e-sg*ep,sg<0,col=c)
        for x in(a,b):s.aplat(BOIS,[w.P(x,z0,e-sg*ep),w.P(x,z0,e),w.P(x,z1,e),w.P(x,z1,e-sg*ep)],c,True)
        s.aplat(BOIS,[w.P(a,z1,e-sg*ep),w.P(b,z1,e-sg*ep),w.P(b,z1,e),w.P(a,z1,e)],c,True)
    def bouton(s,w,x,z,e,sg=1):
        t=np.linspace(0,2*np.pi,9)[:-1];A=[w.P(x+.03*np.cos(a),z+.03*np.sin(a),e+sg*.045) for a in t];B=[w.P(x+.012*np.cos(a),z+.012*np.sin(a),e) for a in t];s.S.add(OBJ,A+B,[[0,i,i+1] for i in range(1,7)]+[g for i in range(8) for g in([i,i+8,(i+1)%8],[(i+1)%8,i+8,(i+1)%8+8])],None,np.repeat([(.78,.62,.32)],16,0))
    def fil(s,w,P,e,l=.026,h=.03,k=(.17,.165,.165)):
        P=np.asarray(P,float)
        for (a,b),(c,d) in zip(P[:-1],P[1:]):
            u=np.array([c-a,d-b]);n_=np.hypot(*u)
            if n_<1e-5:continue
            v=np.array([-u[1],u[0]])/n_*l/2;A=[(a-v[0],b-v[1]),(c-v[0],d-v[1]),(c+v[0],d+v[1]),(a+v[0],b+v[1])];V=[w.P(*p,e+h/2) for p in A]+[w.P(*p,e-h/2) for p in A];s.S.add(OBJ,V,[[0,1,2],[0,2,3],[4,6,5],[4,7,6],[0,4,5],[0,5,1],[3,2,6],[3,6,7]],None,[k]*8)
def demi(s,w,z,n=25,h=None):return [[s+w*np.cos(t),z+(h or w)*np.sin(t)] for t in np.linspace(0,np.pi,n)]
def baie(s,w,z,h=None,z0=0.,n=25):return np.array([[s-w,z0],[s+w,z0]]+demi(s,w,z,n,h))
def entree(S,S0,f,PO,PW,PZ):
    """grands vantaux de noyer sculpté, rabattus dans l'ébrasement, tympan à oculus et sas vitré"""
    M=Men(S0);NY,NYC=(.50,.345,.225),(.55,.39,.26);e=-.42;R=PW-.02
    A=[[PO+R*np.cos(t),PZ+R*np.sin(t)] for t in np.linspace(0,np.pi,41)];ox,oz,rx,rz=PO,PZ+.86,.50,.42;B=[]
    for a,b in A: # tympan : couronne entre l'arc et l'oculus
        d=np.array([a-ox,b-oz]);t=np.arctan2(d[1]/rz,d[0]/rx);B.append([ox+rx*np.cos(t),oz+rz*np.sin(t)])
    for i in range(40):Q=[f.P(*A[i],e),f.P(*A[i+1],e),f.P(*B[i+1],e),f.P(*B[i],e)];M.aplat(BOIS,Q,NY,True)
    a0,a1=[np.arctan2((b[1]-oz)/rz,(b[0]-ox)/rx) for b in(B[-1],B[0])];a1+=2*np.pi if a1<a0 else 0;lo=[[ox+rx*np.cos(t),oz+rz*np.sin(t)] for t in np.linspace(a0,a1,17)];ba=[[PO-R+2*R*k/16,PZ] for k in range(17)]
    for i in range(16):M.aplat(BOIS,[f.P(*ba[i],e),f.P(*ba[i+1],e),f.P(*lo[i+1],e),f.P(*lo[i],e)],NY,True)
    tt=np.linspace(0,2*np.pi,33);el=lambda k,E:[(ox+(rx+k)*np.cos(t),oz+(rz+k)*np.sin(t)) for t in tt]
    for k,l,h in((.03,.06,.10),(.085,.05,.06),(.13,.03,.03)):M.fil(f,el(k,0),e+.02,l,h,NYC)
    for k in range(12): # feuillage sculpté autour de l'oculus
        t=k*np.pi/6+.26;c=(ox+(rx+.20)*np.cos(t),oz+(rz+.18)*np.sin(t))
        if c[1]>PZ+.12 and np.hypot(c[0]-PO,c[1]-PZ)<R-.1:M.fil(f,[(c[0]+.075*np.cos(a+t)*(1-a/8),c[1]+.075*np.sin(a+t)*(1-a/8)) for a in np.linspace(0,5,8)],e+.02,.035,.05,NYC)
    for k in(-.3,-.1,.1,.3):h=rz*np.sqrt(1-(k/rx)**2);M.fil(f,[(ox+k,oz-h),(ox+k,oz+h)],e-.02,.018,.02)
    for k in(-.2,0,.2):h=rx*np.sqrt(1-(k/rz)**2);M.fil(f,[(ox-h,oz+k),(ox+h,oz+k)],e-.02,.018,.02)
    M.aplat(OBJ,[f.P(ox-rx,oz-rz,e-.06),f.P(ox+rx,oz-rz,e-.06),f.P(ox+rx,oz+rz,e-.06),f.P(ox-rx,oz+rz,e-.06)],(.10,.11,.12),True)
    M.fil(f,[(PO+(R-.05)*np.cos(t),PZ+(R-.05)*np.sin(t)) for t in np.linspace(0,np.pi,33)],e+.03,.10,.08,NYC);M.bloc(f,PO-PW,PO+PW,PZ-.26,PZ-.08,-.56,-.30,BOIS,NY);M.bloc(f,PO-PW,PO+PW,PZ-.08,PZ+.05,-.60,-.25,BOIS,NYC)
    for g in(-1,1):
        x=PO+g*(PW-.05);D=Fa(S,f.q(x,-.50),f.q(x,-2.12),f.g,None);sg=1 if (D.N@f.u)*g<0 else -1
        M.vantail(D,0,1.62,.05,PZ-.27,0,((.20,1.10),(1.28,1.62),(1.80,3.42),(3.60,4.18)),sg,.08,NY,NYC,.15)
        for z0,z1 in((2.0,3.22),):M.fil(D,[(.81+.30*np.cos(t),(z0+z1)/2+.46*np.sin(t)) for t in np.linspace(0,2*np.pi,25)],sg*.02,.045,.05,NYC)
    # sas vitré : ossature sombre, portes coulissantes ouvertes, spots
    K=(.13,.14,.15);a,b,z1=PO-1.72,PO+1.72,2.95;F=[Fa(S,f.q(a,-2.35),f.q(b,-2.35),f.g,None),Fa(S,f.q(a,-4.35),f.q(b,-4.35),f.g,None)]
    for w in F:
        for x0,x1 in((0,.06),(.72,.78),(2.66,2.72),(3.38,3.44)):M.bloc(w,x0,x1,.05,z1,-.04,.04,OBJ,K)
        M.bloc(w,0,3.44,2.30,2.42,-.05,.05,OBJ,K);M.bloc(w,0,3.44,z1-.08,z1,-.05,.05,OBJ,K);M.bloc(w,0,.72,.05,.13,-.03,.03,OBJ,K);M.bloc(w,2.72,3.44,.05,.13,-.03,.03,OBJ,K)
        for x0,x1,y0,y1 in((.06,.72,.13,2.30),(2.72,3.38,.13,2.30),(.06,3.38,2.42,z1-.08)):M.r(w,x0,x1,y0,y1,0,True,VER,(.6,.7,.7),True)
    for x in(a,b):
        w=Fa(S,f.q(x,-4.35),f.q(x,-2.35),f.g,None)
        for y in(.97,):M.bloc(w,y,y+.06,.05,z1,-.03,.03,OBJ,K)
        for z in(.05,1.05,2.36,z1-.08):M.bloc(w,0,2.,z,z+.07,-.03,.03,OBJ,K)
        for x0,x1 in((.04,.97),(1.03,1.96)):M.r(w,x0,x1,.12,z1-.08,0,True,VER,(.6,.7,.7),True)
    M.bloc(F[1],0,3.44,z1,z1+.10,-.05,2.05,OBJ,K)
    for x in(.55,1.33,2.11,2.89):
        for y in(.5,1.5):c=F[1].q(x,y);S0.add(OBJ,[[*(c+.05*np.array([np.cos(t),np.sin(t)])),f.g+z1-.004] for t in np.linspace(0,2*np.pi,9)[:-1]],[[0,i+1,i] for i in range(1,7)],None,[LAMPE]*8)
def hall(S,S0,f,G0,zf,PO,PW,PZ,INTER):
    """S : calque qui rend la pierre en hall_mur ; S0 : scène ; f : façade du pavillon"""
    M=Men(S0);aplat,rr,bloc,vantail=M.aplat,M.r,M.bloc,M.vantail;s0,s1,e0=PO-LO,PO+LO,-1.;e1=e0-PR;eF=e1-15.9
    INTER.append(dict(n='escalier',p=[f.q(s,e).round(3).tolist() for s,e in((PO-8.1,e1-.05),(PO+8.1,e1-.05),(PO+8.1,eF),(PO-8.1,eF))],z=[f.g-.6,f.g+13.3],c=f.q(PO,-8.).round(2).tolist(),r=70));INTER.append(dict(n='hall',p=[f.q(s,e).round(3).tolist() for s,e in((s0-4.3,e0-.02),(PO-PW-.1,e0-.02),(PO-PW-.1,-.2),(PO+PW+.1,-.2),(PO+PW+.1,e0-.02),(s1+5.2,e0-.02),(s1+5.2,e1-.05),(s0-4.3,e1-.05))],z=[f.g-.6,f.g+7.6],c=f.q(PO,-8.).round(2).tolist(),r=70))
    g=G0+zf;N=Fa(S,f.q(s0,e1),f.q(s1,e1),g,None);E=Fa(S,f.q(s1,e1),f.q(s1,e0),g,None);Sd=Fa(S,f.q(s1,e0),f.q(s0,e0),g,None);W=Fa(S,f.q(s0,e0),f.q(s0,e1),g,None);m=N.L/2;q=lambda s,e,z:[*f.q(s,e),G0+z];mu=lambda Q:S.quad('pierre',Q)
    BO=(m-6.4,m+6.4);NI=(m-3.45,m+3.45);CE=(m,);RC,RE,ZN,ZR=1.5,1.10,3.65,4.0;PP=(1.72,PR-1.85);AX=PR/2;RD,ZD,HD=1.0,3.35,.78
    N.mur(0,N.L,0,H,[baie(x,RE,ZR) for x in BO]+[baie(x,RC,ZN) for x in CE]+[baie(x,.48,2.55,None,.95,13) for x in NI],ep=.70)
    for w in(E,W):w.mur(0,w.L,0,H,[baie(AX,RD,ZD,HD)]+[np.array([[x-.45,0],[x+.45,0],[x+.45,2.28],[x-.45,2.28]]) for x in PP],ep=.45)
    FE=[m*2-(x-s0) for x in(5.25,f.L-5.05)];Sd.mur(0,Sd.L,0,H,[baie(m,PW,PZ-zf)]+[baie(x,.80,4.60-zf,.30,0.,13) for x in FE],ep=.62) # fenêtres du midi dans leur embrasure
    for x in FE:
        z0,z1,h=1.45-zf,4.55-zf,.24;rr(Sd,x-.80,x+.80,0,z0-.06,-.50,True,MUR,(.80,.775,.71));S.quad('pierre',[Sd.P(x-.80,z0-.06,-.50),Sd.P(x+.80,z0-.06,-.50),Sd.P(x+.80,z0,-.62),Sd.P(x-.80,z0,-.62)])
        P=baie(x,.68,z1,h,z0,13);V=[Sd.P(*p,-.62) for p in P];S0.add(OBJ,V,[[0,i,i+1] for i in range(1,len(V)-1)],None,[CIEL]*len(V));k=(.50,.55,.53);el=lambda c:z1+h*np.sqrt(max(0,1-(c/.68)**2))
        for c in(-.34,.34):M.fil(Sd,[(x+c,z0),(x+c,el(c))],-.60,.022,.03,k)
        for c in(-.66,0,.66):M.fil(Sd,[(x+c,z0),(x+c,max(z1,el(c)))],-.59,.07 if c else .09,.06,k)
        for z in np.linspace(z0,3.42-zf,7)[1:-1]:M.fil(Sd,[(x-.66,z),(x+.66,z)],-.60,.022,.03,k)
        for z,l in((z0+.03,.09),(3.42-zf,.11),(3.98-zf,.022)):M.fil(Sd,[(x-.68,z),(x+.68,z)],-.59,l,.05,k)
        M.fil(Sd,[(x+.76*np.cos(t),z1+(h+.03)*np.sin(t)) for t in np.linspace(0,np.pi,13)],-.59,.09,.06,k)
        for sg in(-1,1):S.quad('pierre',[Sd.P(x+sg*.68,z0,-.615),Sd.P(x+sg*.80,z0,-.615),Sd.P(x+sg*.80,z1+.3,-.615),Sd.P(x+sg*.68,z1+.3,-.615)][::sg])
    # sol d'un seul tenant : grain, joints et poli viennent du nuanceur
    aplat(SOL,[q(s0,e1-.5,zf),q(s1,e1-.5,zf),q(s1,e0,zf),q(s0,e0,zf)],(.80,.755,.695));aplat(SOL,[q(PO-PW,-1.,zf),q(PO+PW,-1.,zf),q(PO+PW,.02,zf),q(PO-PW,.02,zf)],(.78,.735,.65))
    for x in FE:aplat(SOL,[Sd.P(x-.8,0,-.5),Sd.P(x+.8,0,-.5),Sd.P(x+.8,0,0),Sd.P(x-.8,0,0)][::-1],(.80,.755,.695),True)
    # plafond à poutres et solives sombres
    W1,W2,W3=(.31,.225,.175),(.27,.19,.145),(.37,.27,.21)
    def poutre(a,b,z0,z1,l,c):
        a,b=np.asarray(f.q(*a)),np.asarray(f.q(*b));u=(b-a)/np.hypot(*(b-a));n=np.array([-u[1],u[0]])*l/2;V=[[*p,G0+z] for z in(z0,z1) for p in(a-n,b-n,b+n,a+n)];S0.add(BOIS,V,[[0,2,1],[0,3,2],[0,1,5],[0,5,4],[2,3,7],[2,7,6]],None,np.repeat([c],8,0))
    zc=H+zf;aplat(BOIS,[q(s0,e1,zc),q(s0,e0,zc),q(s1,e0,zc),q(s1,e1,zc)],W2,True)
    for s in np.linspace(s0,s1,7)[1:-1]:poutre((s,e1),(s,e0),zc-.42,zc,.38,W1)
    for e in np.arange(e1+.25,e0,.48):poutre((s0,e),(s1,e),zc-.13,zc,.15,W3)
    # entablement à ressauts, soubassement, pilastres
    ZT=5.55
    def entab(w,a,b,o,ZT=ZT):
        for z0,z1,d in((ZT,ZT+.12,.05),(ZT+.12,ZT+.24,.075),(ZT+.24,ZT+.29,.11),(ZT+.29,ZT+.78,.04),(ZT+.78,ZT+.85,.10),(ZT+.85,ZT+.95,.17),(ZT+.95,ZT+1.07,.29),(ZT+1.07,ZT+1.12,.34)):w.b(a,b,z0,z1,0,d+o)
    def pil(w,x,l=.25,d=.12,ZT=ZT):
        w.b(x-l-.05,x+l+.05,0,.40,0,d+.05);w.b(x-l-.025,x+l+.025,.40,.47,0,d+.025);w.b(x-l,x+l,.47,ZT-.42,0,d)
        for k,(a,o) in enumerate(((.02,.02),(.0,.0),(.045,.045),(.085,.085))):z=ZT-.42+k*.105;w.b(x-l-a,x+l+a,z,z+.105,0,d+o)
        entab(w,x-l,x+l,d,ZT)
    LP={id(N):[.22,m-4.7,m-2.25,m+2.25,m+4.7,2*m-.22],id(W):[.22,3.33,PR-3.33,PR-.22],id(E):[.22,3.33,PR-3.33,PR-.22],id(Sd):[.22,m-2.35,m+2.35,m-4.9,m+4.9,2*m-.22]}
    VI={id(N):[(x-1.45,x+1.45) for x in BO]+[(x-1.87,x+1.87) for x in CE],id(W):[(AX-1.75,AX+1.75)]+[(x-.72,x+.72) for x in PP],id(E):[(AX-1.75,AX+1.75)]+[(x-.72,x+.72) for x in PP],id(Sd):[(x-.82,x+.82) for x in FE]+[(m-PW-.02,m+PW+.02)]}
    for w in(N,E,Sd,W):
        entab(w,0,w.L,0.);x=0
        for a,b in sorted(VI[id(w)])+[(w.L,w.L)]:
            if a-x>.1:w.b(x,a,0,.38,0,.05);w.b(x,a,.38,.43,0,.03)
            x=max(x,b)
        for x in LP[id(w)]:pil(w,x,.20 if x in(.22,w.L-.22) else .25)
    def porte(w,x):
        for l,d,o in((.085,.045,0),(.085,.08,.08),(.05,.115,.155)):a=.45+l/2+o;ruban(S,w.P,[(x-a,0),(x-a,2.28+l/2+o),(x+a,2.28+l/2+o),(x+a,0)],-.02,d,l)
        w.b(x-.66,x+.66,2.50,2.77,0,.05)
        for a,z,h,d in((.72,2.77,.06,.09),(.78,2.83,.05,.15),(.85,2.88,.10,.25),(.90,2.98,.05,.30)):w.b(x-a,x+a,z,z+h,0,d)
        vantail(w,x-.45,x+.45,0,2.28,-.22,((.16,.80),(.94,2.14)),mo=.10);M.bouton(w,x-.38,1.02,-.22);rr(w,x-.12,x+.12,1.42,1.49,-.205,True,OBJ,(.86,.84,.82))
    rg=np.random.default_rng(3)
    def grave(w,x,z1,L,e,h=.034,pas=.12,c=(.60,.57,.52)):
        for k,l in enumerate(L): # lignes gravées, sans texte lisible
            a=x-l
            while a<x+l-.03:b=min(x+l,a+rg.uniform(.07,.21));rr(w,a,b,z1-k*pas,z1-k*pas+h,e,True,OBJ,c);a=b+.03
    def table(w,x,z0,z1,a,L,h=.03,c=(.80,.765,.70),t=(.62,.58,.52)):
        for l,d,o in((.05,.045,0),(.03,.07,.05)):k=a+o;ruban(S,w.P,[(x-k,z0-o),(x-k,z1+o),(x+k,z1+o),(x+k,z0-o),(x-k,z0-o)],-.02,d,l)
        rr(w,x-a,x+a,z0,z1,.012,True,OBJ,c);p=(z1-z0-.2)/max(len(L),1);grave(w,x,z1-.17,L,.016,h,p,t)
    for w in(W,E):
        for x in PP:porte(w,x);table(w,x,3.98,4.80,.55,(.24,.44,.40,.46,.34,.20),.026)
    def fan(w):
        """éventail de fer sous l'anse de panier : neuf branches terminées en crosse"""
        e=-.20;zz=ZD+.02;R=lambda t,k:(AX+(RD-.06)*k*np.cos(t),zz+(HD-.06)*k*np.sin(t));T=np.linspace(0,np.pi,10);M.fil(w,[R(t,1.) for t in np.linspace(0,np.pi,29)],e,.05,.05);M.fil(w,[(AX-RD,zz),(AX+RD,zz)],e,.05,.05);M.fil(w,[(AX+.12*np.cos(t),zz+.12*np.sin(t)) for t in np.linspace(0,np.pi,9)],e,.03)
        for t in T[1:-1]:
            sg=1 if t<np.pi/2 else -1;p1=np.array(R(t,.80));p0=np.array([AX+.12*np.cos(t),zz+.12*np.sin(t)]);M.fil(w,[p0,p1],e,.024);d=(p1-p0)/np.hypot(*(p1-p0));n_=np.array([d[1],-d[0]])*sg;r_=.085
            M.fil(w,[p1+n_*r_*(1-np.cos(a)*(1-a/9))+d*r_*np.sin(a)*(1-a/9) for a in np.linspace(0,4.6,12)],e,.02)
        for g in(-1,1):M.fil(w,[(AX+g*(RD-.13)-g*.07*(1-np.cos(a)*(1-a/9)),zz+.16+.07*np.sin(a)*(1-a/9)) for a in np.linspace(0,4.6,12)],e,.02)
    def portail(w,ouv):
        x=AX;el=lambda k:[(x+(RD+k)*np.cos(t),ZD+(HD+k*.95)*np.sin(t)) for t in np.linspace(np.pi,0,29)]
        for l,d,o in((.07,.05,0),(.05,.10,.07),(.09,.075,.12),(.06,.14,.21),(.05,.18,.27)):k=l/2+o;ruban(S,w.P,[(x-RD-k,.42)]+el(k)+[(x+RD+k,.42)],-.02,d,l)
        R=1.30;z=3.80;ar_=lambda k:[(x+(R+k)*np.cos(t),z+(R+k)*.86*np.sin(t)) for t in np.linspace(np.pi,0,29)]
        for l,d,o in((.07,.07,0),(.13,.10,.07),(.07,.15,.20)):ruban(S,w.P,ar_(l/2+o),-.02,d,l)
        for sg in(-1,1):
            c=x+sg*(RD+.16);w.b(c-.17,c+.17,0,.42,0,.21);c=x+sg*1.49;w.b(c-.20,c+.20,0,.45,0,.13);w.b(c-.18,c+.18,.45,z-.30,0,.09)
            for a,z0,h,d in((.20,z-.30,.05,.12),(.18,z-.25,.08,.09),(.21,z-.17,.05,.15),(.25,z-.12,.12,.21)):w.b(c-a,c+a,z0,z0+h,0,d)
        e=-.20;rr(w,x-RD,x+RD,2.80,ZD+.02,e,True);M.panneau(w,x-RD+.07,x+RD-.07,2.86,ZD-.04,e,1,((0,0),(.018,.016),(.04,.0),(.06,.01)));bloc(w,x-RD,x+RD,ZD-.03,ZD+.04,e-.05,e+.06,BOIS,NC);fan(w);T_=((.16,.86),(1.00,1.66),(1.80,2.66))
        for sg in(-1,1):
            a,b=(x-RD,x-.01) if sg<0 else (x+.01,x+RD)
            if sg in ouv: # vantail rabattu dans la pièce voisine
                p=x+sg*(RD-.03);D=Fa(S,w.q(p,-.26),w.q(p,-1.14),w.g,None);vantail(D,0,.88,0,2.79,0,T_,1 if (D.N@w.u)*sg<0 else -1,mo=.12,deux=True)
            else:vantail(w,a,b,0,2.79,e,T_,mo=.12);M.bouton(w,x-.07 if sg<0 else x+.07,1.05,e)
        if ouv!=(-1,1):M.fil(w,[(x-.005,0),(x-.005,2.79)],e+.02,.05,.04,NC)
    portail(W,(1,));portail(E,(-1,1))
    def arche(w,x,R,z):
        for l,d,o in((.11,.05,0),(.10,.09,.11),(.06,.15,.21)):ruban(S,w.P,[(x+(R+l/2+o)*np.cos(t),z+(R+l/2+o)*np.sin(t)) for t in np.linspace(np.pi,0,29)],-.02,d,l)
        for sg in(-1,1):
            c=x+sg*(R+.14);w.b(c-.15,c+.15,0,.45,0,.11);w.b(c-.13,c+.13,.45,z-.30,0,.07)
            for a,z0,h,d in((.15,z-.30,.05,.10),(.13,z-.25,.08,.07),(.17,z-.17,.05,.13),(.21,z-.12,.12,.19)):w.b(c-a,c+a,z0,z0+h,-.70,d)
        for z0,z1,a,d in((z+R-.02,z+R+.20,.10,.20),(z+R+.20,z+R+.33,.125,.25)):w.b(x-a,x+a,z0,z1,0,d)
    for x in BO:arche(N,x,RE,ZR)
    for x in CE:arche(N,x,RC,ZN)
    def murs(w,a,b,p0,p1,z0,z1,fond=True):
        """boîte de murs derrière une ouverture : fond et deux côtés"""
        if fond:mu([w.P(a,z0,p1),w.P(b,z0,p1),w.P(b,z1,p1),w.P(a,z1,p1)])
        mu([w.P(a,z0,p0),w.P(a,z0,p1),w.P(a,z1,p1),w.P(a,z1,p0)]);mu([w.P(b,z0,p1),w.P(b,z0,p0),w.P(b,z1,p0),w.P(b,z1,p1)])
    dos=lambda w,a,b,p,z0,z1:mu([w.P(b,z0,p),w.P(a,z0,p),w.P(a,z1,p),w.P(b,z1,p)])
    def rampe(w,x,z0,z1,e0_,e1_,n,ph=.80):
        """balustrade rampante, axe x de la façade w"""
        p=lambda s,z,e:w.P(x+s,z,e)
        for o,h,l in((.0,.12,.12),(ph,.05,.095),(ph+.05,.09,.14)):
            for s_ in(-l,l):Q=[p(s_,z0+o,e0_),p(s_,z1+o,e1_),p(s_,z1+o+h,e1_),p(s_,z0+o+h,e0_)];mu(Q);mu(Q[::-1])
            for h_ in(0,h):Q=[p(-l,z0+o+h_,e0_),p(l,z0+o+h_,e0_),p(l,z1+o+h_,e1_),p(-l,z1+o+h_,e1_)];mu(Q);mu(Q[::-1])
        for k in range(n):t=(k+.5)/n;z=z0+(z1-z0)*t+.12;e=e0_+(e1_-e0_)*t;tour(S,'pierre',w.q(x,e),[(.062,w.g+z-.03),(.062,w.g+z+.05),(.04,w.g+z+.09),(.088,w.g+z+.22),(.075,w.g+z+.31),(.042,w.g+z+.45),(.055,w.g+z+.55),(.062,w.g+z+ph-.12)],9)
    def de(w,x,e,z,h=1.14,l=.155):w.b(x-l,x+l,z,z+h-.14,e-l,e+l);w.b(x-l-.03,x+l+.03,z,z+.17,e-l-.03,e+l+.03);w.b(x-l-.02,x+l+.02,z+h-.14,z+h-.09,e-l-.02,e+l+.02);w.b(x-l-.05,x+l+.05,z+h-.09,z+h,e-l-.05,e+l+.05)
    def marches(w,a,b,n,z,h,e,t,ez):
        """n marches montant vers le fond : nez à e, giron t, jusqu'à ez"""
        for k in range(n):w.b(a,b,z-.02 if not k else z+h*k-.05,z+h*(k+1)-.045,ez,e-k*t-.03);w.b(a,b,z+h*(k+1)-.045,z+h*(k+1),ez,e-k*t)
    # perrons de six marches sous les arches des extrémités
    EM=.96
    for x,sg in zip(BO,(-1,1)):
        for k in range(6):bloc(N,x-1.09,x+1.09,.16*k-.01,.16*(k+1),-.71,1.62-k*.31,SOL,escal.SL)
        for g_ in(-1,1):de(N,x+g_*1.24,1.72,0);rampe(N,x+g_*1.24,.04,.98,1.60,.02,5)
    # niches : panneau d'histoire à gauche, vide à droite ; tables de marbre au-dessus
    for x,pan in zip(NI,(1,0)):
        for l,d,o in((.09,.04,0),(.05,.075,.09)):k=.48+l/2+o;ruban(S,N.P,[(x-k,.95),(x-k,2.55)]+[(x+k*np.cos(t),2.55+k*np.sin(t)) for t in np.linspace(np.pi,0,21)]+[(x+k,.95)],-.02,d,l)
        N.b(x-.70,x+.70,.83,.95,0,.14);N.b(x-.62,x+.62,.70,.83,0,.08);N.b(x-.09,x+.09,3.08,3.36,0,.14);N.b(x-.11,x+.11,3.36,3.42,0,.17)
        t=np.linspace(0,np.pi,9) # cul-de-four
        for a,b in zip(t[:-1],t[1:]):
            A,B=[(x+.48*np.cos(v),-.42*np.sin(v)-.02) for v in(a,b)];mu([N.P(A[0],.95,A[1]),N.P(A[0],2.55,A[1]),N.P(B[0],2.55,B[1]),N.P(B[0],.95,B[1])][::-1])
            for u0,u1 in zip(np.linspace(0,np.pi/2,6)[:-1],np.linspace(0,np.pi/2,6)[1:]):
                p=lambda v,u:N.P(x+.48*np.cos(v)*np.cos(u),2.55+.48*np.sin(u),-.42*np.sin(v)*np.cos(u)-.02);mu([p(a,u0),p(b,u0),p(b,u1),p(a,u1)])
        mu([N.P(x-.48,.95,-.45),N.P(x+.48,.95,-.45),N.P(x+.48,.95,0),N.P(x-.48,.95,0)][::-1])
        if pan:
            P=baie(x,.44,2.55,None,.98,17);V=[N.P(*p,.015) for p in P];S0.add(OBJ,V,[[0,i,i+1] for i in range(1,len(V)-1)],None,[(.90,.905,.90)]*len(V));rr(N,x-.05,x+.05,2.68,2.80,.02,True,OBJ,(.25,.26,.28));grave(N,x,2.58,(.14,),.02,.018);grave(N,x,2.40,[.36]*17+[.16],.02,.02,.078,(.56,.56,.56))
        table(N,x,3.98,4.90,.78,(.10,.34,.64,.48,.62,.56,.40),.042,(.89,.87,.82),(.64,.60,.53))
    # passage et grand escalier derrière les trois arches
    escal.escalier(S,S0,N,M,dict(MUR=MUR,SOL=SOL,BOIS=BOIS,OBJ=OBJ,LAMPE=LAMPE,CIEL=CIEL,mu=mu,baie=baie,de=de,rampe=rampe,entab=entab,pil=pil,grave=grave))
    # galerie voûtée à tomettes derrière la porte de gauche
    def voute(w,a,b,p0,p1,Zs):
        ry=(p0-p1)/2;cy=(p0+p1)/2;mu([w.P(a,0,p1),w.P(b,0,p1),w.P(b,Zs,p1),w.P(a,Zs,p1)]);T=np.linspace(0,np.pi,13);dos(w,a,AX-RD,p0-.01,0,Zs);dos(w,AX+RD,b,p0-.01,0,Zs)
        for x,sg in((a,1),(b,-1)):Q=[w.P(x,0,p0),w.P(x,0,p1),w.P(x,Zs+ry,p1),w.P(x,Zs+ry,p0)];mu(Q if sg>0 else Q[::-1])
        for u,v in zip(T[:-1],T[1:]):A,B=[(cy+ry*np.cos(t),Zs+ry*np.sin(t)*.95) for t in(u,v)];Q=[w.P(a,A[1],A[0]),w.P(b,A[1],A[0]),w.P(b,B[1],B[0]),w.P(a,B[1],B[0])];mu(Q);mu(Q[::-1])
    a,b=AX-3.4,AX+3.4;aplat(SOL,[W.P(a,.0,-3.3),W.P(b,.0,-3.3),W.P(b,.0,0.),W.P(a,.0,0.)],(.60,.33,.23));voute(W,a,b,-.45,-3.3,3.1);G_=Fa(S,W.q(a,-3.3),W.q(b,-3.3),g,None)
    for x in(1.15,3.4,5.65):G_.b(x-.22,x+.22,0,2.98,0,.10);G_.b(x-.27,x+.27,2.98,3.1,0,.16);G_.b(x-.26,x+.26,0,.3,0,.14)
    for x in(2.28,4.52):vantail(G_,x-.45,x+.45,0,2.15,.03,((.15,.9),(1.05,2.0)))
    # bureau d'accueil derrière la porte de droite, restée grande ouverte
    a,b=AX-2.6,AX+2.6;p1=-4.9;aplat(SOL,[E.P(a,0,p1),E.P(b,0,p1),E.P(b,0,0),E.P(a,0,0)],(.80,.755,.695));murs(E,a,b,-.45,p1,0,3.9);dos(E,a,AX-RD,-.46,0,3.9);dos(E,AX+RD,b,-.46,0,3.9);aplat(MUR,[E.P(a,3.9,-.45),E.P(a,3.9,p1),E.P(b,3.9,p1),E.P(b,3.9,-.45)],(.90,.89,.86),True)
    bloc(E,AX-1.5,AX+1.5,0,.09,-3.02,-2.44,OBJ,(.20,.20,.21));bloc(E,AX-1.55,AX+1.55,.09,1.06,-3.05,-2.40,BOIS,(.62,.47,.33));bloc(E,AX-1.62,AX+1.62,1.06,1.11,-3.1,-2.32,OBJ,(.86,.86,.84))
    for x in(-.55,.65):bloc(E,AX+x-.26,AX+x+.26,1.22,1.55,-2.90,-2.87,OBJ,(.10,.10,.11));bloc(E,AX+x-.05,AX+x+.05,1.11,1.24,-2.92,-2.88,OBJ,(.14,.14,.15))
    for k in range(5):bloc(E,AX-1.35+k*.24,AX-1.35+k*.24+.15,1.11,1.32,-2.46+.02*(k%2),-2.44+.02*(k%2),OBJ,((.80,.24,.20),(.16,.46,.62),(.88,.86,.80),(.86,.55,.20),(.15,.42,.33))[k])
    bloc(E,AX-1.9,AX+1.9,1.9,2.6,p1,p1+.04,OBJ,(.30,.42,.55))
    for k in range(6):bloc(E,AX-1.75+k*.6,AX-1.75+k*.6+.5,.1,1.7,p1,p1+.35,OBJ,(.83,.83,.80))
    for x in(-1.4,0,1.4):bloc(E,AX+x-.45,AX+x+.45,3.86,3.89,-3.3,-2.7,OBJ,LAMPE)
    # appliques : boîtiers inclinés, comme sur les vues
    for w,X in((W,(3.33,PR-3.33)),(E,(3.33,PR-3.33)),(Sd,(m-3.6,m+3.6))):
        for x in X:
            P_=lambda k,e,z:[w.P(x-k,z,e),w.P(x+k,z,e)];A=P_(.15,.14,2.86)+P_(.15,.30,3.06)[::-1];M.aplat(OBJ,A,(.55,.58,.56),True);M.aplat(OBJ,[w.P(x-.105,2.90,.182),w.P(x+.105,2.90,.182),w.P(x+.105,3.025,.282),w.P(x-.105,3.025,.282)],LAMPE,True);bloc(w,x-.04,x+.04,2.92,3.0,.12,.22,OBJ,(.4,.42,.42))
    # présentoir sous la fenêtre, borne à piles, défibrillateur, plan, plante, grilles d'affichage, pupitre
    PA=[(.55,.12,.32),(.86,.55,.20),(.16,.46,.62),(.36,.16,.44),(.88,.86,.80),(.15,.42,.33),(.80,.24,.20)]
    x=FE[-1] if abs(Sd.q(FE[-1])@f.u-f.q(s0)@f.u)<abs(Sd.q(FE[0])@f.u-f.q(s0)@f.u) else FE[0];bloc(Sd,x-.72,x+.72,.12,1.08,-.42,-.02,OBJ,(.12,.12,.15))
    for r_ in range(2):
        for k in range(9):c=PA[(k*3+r_)%7];rr(Sd,x-.66+k*.145,x-.66+k*.145+.12,.22+r_*.40,.42+r_*.40,.0,True,OBJ,c)
        bloc(Sd,x-.70,x+.70,.18+r_*.40,.22+r_*.40,-.02,.05,OBJ,(.10,.10,.13));bloc(Sd,x-.70,x+.70,.31+r_*.40,.325+r_*.40,.02,.035,OBJ,(.10,.10,.13))
    for k in range(4):bloc(Sd,x-.60+k*.31,x-.60+k*.31+.21,1.08,1.10+.012*(k%3),-.33,-.06,OBJ,PA[(k*2+1)%7])
    y=.62;bloc(W,y-.14,y+.14,1.28,1.62,.17,.31,OBJ,(.90,.90,.89));rr(W,y-.07,y+.09,1.33,1.55,.315,True,OBJ,(.72,.12,.16));rr(W,y-.14,y+.16,1.68,2.36,.175,True,OBJ,(.86,.85,.80));grave(W,y,2.28,(.10,.11,.09,.10,.11,.10,.08),.178,.03,.09,(.62,.63,.62));tour(S0,OBJ,W.q(y,.42),[(.17,g),(.17,g+.03),(.115,g+.03),(.115,g+.92),(.0,g+.93)],14,0,(.13,.14,.13))
    c=np.asarray(W.q(2.95,.62));tour(S0,OBJ,c,[(.15,g),(.16,g+.05),(.11,g+.10),(.12,g+.14),(.25,g+.34),(.29,g+.50),(.31,g+.53),(.30,g+.58),(.0,g+.54)],18,0,(.42,.235,.165));r=np.random.default_rng(12)
    def feuille(b,d,l,o,c_): # limbe plié en deux versants
        d=np.asarray(d,float);d/=np.linalg.norm(d);k=np.cross(d,[0,0,1.]);k/=max(np.linalg.norm(k),1e-6);b=np.asarray(b);m_=b+d*l*.45+[0,0,-l*.06];p=b+d*l+[0,0,-l*.22];S0.add(OBJ,[b,m_-k*o-[0,0,.01],m_,m_+k*o-[0,0,.01],p],[[0,2,1],[1,2,4],[0,3,2],[2,3,4],[0,1,2],[1,4,2],[0,2,3],[2,4,3]],None,[c_]*5)
    for h in(1.25,1.75,2.2): # dracæna : trois têtes de lanières
        o=np.array([r.uniform(-.07,.07),r.uniform(-.07,.07)]);bx=[*(c+o),g+h];S0.add(OBJ,[[*(c+d),g+.5] for d in([-.014,0],[.014,0],[0,.02])]+[[bx[0]+d[0],bx[1]+d[1],g+h] for d in([-.012,0],[.012,0],[0,.016])],[[0,1,4],[0,4,3],[1,2,5],[1,5,4],[2,0,3],[2,3,5]],None,[(.42,.36,.27)]*6)
        for k in range(26):a=r.uniform(0,2*np.pi);z=r.uniform(-.1,1.1);feuille(bx,[np.cos(a),np.sin(a),z],r.uniform(.26,.46),.011,tuple(np.array([.36,.47,.23])*r.uniform(.75,1.2)))
    for k in range(120): # grimpante au large feuillage
        t=r.uniform(0,1);a=r.uniform(0,2*np.pi);ra=.06+.22*np.sin(np.pi*min(1,t*1.15))*r.uniform(.4,1.2);z=.45+t*1.35 if k%4 else r.uniform(.12,.55);ra=ra if k%4 else r.uniform(.28,.42);feuille([*(c+ra*np.array([np.cos(a),np.sin(a)])),g+z],[np.cos(a),np.sin(a),r.uniform(-.5,.4)],r.uniform(.09,.15),r.uniform(.026,.042),tuple(np.array([.30,.42,.22])*r.uniform(.7,1.35)))
    def aff(c,u,w,h,seed,kc=(.10,.16,.52)):
        v=np.array([-u[1],u[0]]);R_=np.random.default_rng(seed);c=np.asarray(c);P=lambda a,e,z:[*(c+u*a+v*e),g+z]
        pl=lambda a0,a1,z0,z1,e,col:aplat(OBJ,[P(a0,e,z0),P(a1,e,z0),P(a1,e,z1),P(a0,e,z1)],col,True)
        def tube(a0,a1,z0,z1,l=.035):
            for e in(-l/2,l/2):pl(a0,a1,z0,z1,e,kc)
            for a in(a0,a1):aplat(OBJ,[P(a,-l/2,z0),P(a,l/2,z0),P(a,l/2,z1),P(a,-l/2,z1)],kc,True)
        for a in(-w,w-.035):tube(a,a+.035,0,h);aplat(OBJ,[P(a+.017,-.28,.0),P(a+.017,.28,.0),P(a+.017,.28,.035),P(a+.017,-.28,.035)],kc,True)
        for z in(.42,h-.035):tube(-w,w,z,z+.035)
        for a in np.arange(-w+.08,w,.05):pl(a,a+.004,.45,h,.0,(.24,.26,.36))
        for z in np.arange(.5,h,.05):pl(-w,w,z,z+.004,0,(.24,.26,.36))
        x_=-w+.07;k=seed
        while x_<w-.3:
            z_=h-.10
            while z_>.92:
                hh=R_.choice([.42,.58]);a_,b_=PA[k%7],PA[(k*3+2)%7];cl=(.93,.92,.88) if sum(a_)<1.8 else (.16,.17,.22)
                for e,sg in((.014,1),(-.014,-1)):
                    pl(x_,x_+.36,z_-hh,z_,e,a_);pl(x_,x_+.36,z_-hh,z_-hh*.62,e+sg*.002,tuple(.55*np.array(a_)+.45*np.array(b_)));pl(x_+.04,x_+.29,z_-.085,z_-.05,e+sg*.003,cl);pl(x_+.04,x_+.20,z_-.125,z_-.10,e+sg*.003,cl)
                    for j in range(3):pl(x_+.04,x_+.04+R_.uniform(.12,.27),z_-hh+.05+j*.026,z_-hh+.062+j*.026,e+sg*.004,cl)
                k+=1;z_-=hh+.04
            x_+=.40
    aff(Sd.q(m-3.75 if Sd.q(0)@f.u>Sd.q(1)@f.u else m+3.75,.55),Sd.u,.62,1.85,4,(.12,.12,.13))
    c=np.asarray(N.q(m+3.3,1.35));w=Fa(S,c-N.u*.8,c+N.u*.8,g,None);bloc(w,.75,.85,0,1.2,-.05,.05,OBJ,(.07,.07,.08));bloc(w,.52,1.08,0,.05,-.28,.28,OBJ,(.07,.07,.08));bloc(w,.12,1.48,1.12,1.90,-.03,.04,OBJ,(.05,.05,.06)) # écran d'information, chevalets
    for x0,x1,z0,z1,cc in((.15,1.45,1.15,1.87,(.10,.24,.55)),(.15,1.45,1.71,1.87,(.80,.82,.84)),(.15,1.45,1.64,1.71,(.72,.16,.15)),(.24,.72,1.24,1.55,(.62,.72,.80))):rr(w,x0,x1,z0,z1,.042+.002*(cc[0]!=.10),True,OBJ,cc)
    grave(w,1.12,1.52,(.24,.18,.26,.14),.046,.03,.075,(.92,.93,.95))
    for x,e_,cc in((-.55,.35,(.35,.62,.78)),(.05,.72,(.90,.90,.89))):
        for sg in(-1,1):Q=[w.P(x-.32,.0,e_+sg*.26),w.P(x+.32,.0,e_+sg*.26),w.P(x+.32,1.12,e_+sg*.03),w.P(x-.32,1.12,e_+sg*.03)];aplat(OBJ,Q,(.62,.63,.64),True);o=np.array([0,0,0]);k=np.array(Q,float);n_=np.array([*(w.N*sg*.006),.002]);q_=lambda a,b:(k[0]*(1-a)+k[1]*a)*(1-b)+(k[3]*(1-a)+k[2]*a)*b+n_;aplat(OBJ,[q_(.06,.22),q_(.94,.22),q_(.94,.96),q_(.06,.96)],cc,True)
    c=np.asarray(N.q(m-3.3,.95));boite(S0,OBJ,c,N.u,.34,.20,g,g+1.0,True);S0.m[OBJ][-2:]=[(V,F,U,np.repeat([(.40,.29,.25)],len(V),0)) if C is None else (V,F,U,C) for V,F,U,C in S0.m[OBJ][-2:]]
    aplat(OBJ,[[*(c-N.u*.42+N.N*.28),g+.98],[*(c+N.u*.42+N.N*.28),g+.98],[*(c+N.u*.42-N.N*.28),g+1.18],[*(c-N.u*.42-N.N*.28),g+1.18]],(.36,.41,.40),True)
    for k,L in enumerate(S0.m[OBJ]): # tout objet porte sa couleur
        if L[3] is None:S0.m[OBJ][k]=(L[0],L[1],L[2],np.repeat([(.40,.29,.25)],len(L[0]),0))
