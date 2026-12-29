"""Sols redessinés : une zone remplace le sol lissé du relevé par des nappes nettes (allées, pelouses, dalles), des creux plans et de vraies marches."""
import numpy as np,shapely,pickle
from shapely.geometry import Polygon,LineString,Point,box
from shapely.ops import unary_union
from shapely import get_parts
from scipy import ndimage as nd
from prim import *
import verger as VG,esplanade as ESP
P=Polygon;FIN=ESP.FIN;MA=ESP.MA
GRV,DLB,TER,GAZ,DAP,PAVR,PAVG,BETC=map(FIN,((.475,.420,.305),(.56,.525,.46),(.13,.095,.062),(.085,.155,.042),(.60,.575,.53),(.37,.265,.205),(.30,.275,.24),(.50,.47,.405)))
PIER=FIN((.60,.54,.42));PIEG=FIN((.44,.40,.33));FER=(.022,.030,.026)
ZONES=[]
class Zone:
    def __init__(o,poly,bat,creux=(),lisse=3.):
        S=ESP.S0;x0,y0,x1,y1=poly.bounds;bat=unary_union([g for g in get_parts(bat) if g.intersects(box(x0-24,y0-24,x1+24,y1+24))]).intersection(box(x0-24,y0-24,x1+24,y1+24));o.bat=bat;b6=bat.buffer(.6);shapely.prepare(b6);o.z=max(get_parts(poly.buffer(0).difference(bat)),key=lambda g:g.area).buffer(0);o.creux=[(c.buffer(0),z) for c,z in creux];X=np.arange(-391.75,392,.5);x0,y0,x1,y1=poly.bounds;o.i=slice(max(0,int((y0-20+391.75)/.5)),int((y1+20+391.75)/.5));o.j=slice(max(0,int((x0-20+391.75)/.5)),int((x1+20+391.75)/.5));o.Z=S.Z[o.i,o.j];o.ox,o.oy=X[o.j.start],X[o.i.start]
        XX,YY=np.meshgrid(X[o.j],X[o.i]);m=~shapely.contains_xy(b6,XX,YY)
        for c,_ in o.creux:c=c.buffer(1.3);shapely.prepare(c);m&=~shapely.contains_xy(c,XX,YY)
        s=lisse/.5;w=nd.gaussian_filter(m.astype(float),s);o.L=nd.gaussian_filter(np.where(m,o.Z,0),s)/np.maximum(w,1e-6);bad=w<1e-3;o.L=np.where(bad,o.L[tuple(nd.distance_transform_edt(bad,return_distances=False,return_indices=True))],o.L);ZONES.append(o)
        o.lib=o.z.boundary.difference(bat.buffer(.3));shapely.prepare(o.lib)
    def lu(o,A,p):return nd.map_coordinates(A,[(p[:,1]-o.oy)/.5,(p[:,0]-o.ox)/.5],order=1,mode='nearest')
    def __call__(o,p,dz=0.):
        p=np.atleast_2d(np.asarray(p,float))[:,:2];w=np.clip(shapely.distance(o.lib,shapely.points(p))/2.5,0,1);return o.lu(o.Z,p)*(1-w)+o.lu(o.L,p)*w+dz*w+.012
    def un(o,x,y,dz=0.):return float(o([[x,y]],dz)[0])
def degage(s,Z):
    for m in('sol',):
        L=s.m.get(m,[]);n=0
        for i,(V,F,U,C) in enumerate(L):k=len(F);L[i]=ESP.rogne(np.asarray(V,float),np.asarray(F,int),None if U is None else np.asarray(U,float),None if C is None else np.asarray(C,float),Z.z);n+=k-len(L[i][1])
def voirie(M):
    out=[]
    for m,V,F,C in M:
        for Z in ZONES:V,F,_,C=ESP.rogne(np.asarray(V,float),np.asarray(F,int),None,None if C is None else np.asarray(C,float),Z.z)
        out.append((m,V,F,C))
    return out
def objets(INST,garde=('lanterne','coffret')):
    """retire le mobilier supposé dans les zones redessinées"""
    n=0
    for t in list(INST):
        if t in garde or t.startswith('store'):continue
        k=[q for q in INST[t] if not any(Z.z.contains(Point(q[0],q[1])) for Z in ZONES)];n+=len(INST[t])-len(k);INST[t]=k
    return n
class Pose:
    """nappes successives : chaque surface posée est retirée du reste"""
    def __init__(o,s,Z,pas=4.,aire=9.):o.s=s;o.Z=Z;o.r=Z.z;o.pas=pas;o.aire=aire
    def __call__(o,g,col,dz=0.,z=None,jupe=.35,pas=None):
        g=g.intersection(o.r);o.r=o.r.difference(g.buffer(1e-4))
        zf=(lambda p:np.full(len(p),float(z))) if np.isscalar(z) else z or (lambda p:o.Z(p,dz));ESP.nappe(o.s,g,col,zf,pas or (o.pas if z is None else 30.),o.aire if z is None else 400.,jupe)
    def retire(o,g):o.r=o.r.difference(g)
def bloc(s,c,u,a,b,z0,z1,col,mat=MA):
    S=Scene();boite(S,'pierre',c,u,a,b,z0,z1,True)
    for V,F,U,_ in S.m['pierre']:s.add(mat,V,F,None,np.repeat([col],len(V),0))
def muret(s,p,q,l,z0,z1,col,chap=.07,hc=.12):
    """mur bas droit avec couronnement débordant ; z1 : hauteur ou couple"""
    p,q=np.asarray(p,float),np.asarray(q,float);D=np.hypot(*(q-p))
    if D<.05:return
    u=(q-p)/D;n=np.array([-u[1],u[0]]);a,b=np.broadcast_to(z1,2);c_,d_=np.broadcast_to(z0,2)
    def corps(l,za,zb,h0,h1,e):
        P_=lambda t,k,z:[*(p+u*(D*t+(e if t else -e))+n*k),z];A=[P_(0,-l,za),P_(1,-l,zb),P_(1,l,zb),P_(0,l,za)];B=[P_(0,-l,h0),P_(1,-l,h1),P_(1,l,h1),P_(0,l,h0)]
        for i in range(4):j=(i+1)%4;Q=[A[i],A[j],B[j],B[i]];s.quad(MA,Q,None,np.repeat([col],4,0))
        s.quad(MA,B,None,np.repeat([col],4,0));s.quad(MA,A[::-1],None,np.repeat([col],4,0))
    corps(l/2,c_,d_,a-hc,b-hc,0);corps(l/2+chap,a-hc,b-hc,a,b,chap*.5)
def grille(J,p,q,z,h=1.5,pas=.14,col=FER,fer=.024,poteau=2.2,lance=True):
    """grille à barreaux ronds terminés en lance ; z : altitude du pied (nombre ou couple)"""
    p,q=np.asarray(p,float),np.asarray(q,float);D=np.hypot(*(q-p));u=(q-p)/D;a,b=np.broadcast_to(z,2);Z=lambda t:a+(b-a)*t/D
    for e in(.12,h-.30,h-.16):J.poutre([*p,a+e],[*q,b+e],.045,.022,col)
    n=max(1,int(round(D/pas)))
    for i in range(n):
        t=(i+.5)*D/n;w=p+u*t;J.poutre([*w,Z(t)+.04],[*w,Z(t)+h-.06],fer,fer,col)
        if lance:J.rev(w,[(.012,Z(t)+h-.08),(.030,Z(t)+h),(.001,Z(t)+h+.13)],4,col)
    m=max(1,int(round(D/poteau)))
    for i in range(m+1):t=D*i/m;w=p+u*t;J.poutre([*w,Z(t)-.05],[*w,Z(t)+h+.06],.055,.055,col);J.boule([*w,Z(t)+h+.1],.05,col)
def vantaux(J,p,q,z,h=2.3,col=FER,ouvert=1.25):
    """portail à deux vantaux, entrouverts"""
    p,q=np.asarray(p,float),np.asarray(q,float);D=np.hypot(*(q-p));u=(q-p)/D
    for c,d in((p,u),(q,-u)):
        a=ouvert*(1 if c is p else -1);r=np.array([d[0]*np.cos(a)-d[1]*np.sin(a),d[0]*np.sin(a)+d[1]*np.cos(a)]);e=c+r*(D/2-.06);grille(J,c,e,z,h-.25,.13,col,.022,D)
        J.poutre([*c,z+.9],[*e,z+.9],.04,.10,col)
def massif(s,J,g,dens,rng,Z,esp=('laurier','romarin','lavande','rose'),h=1.):
    """plantes d'un massif : volumes sombres et houppes de feuilles"""
    T=dict(laurier=(.62,1.15,(.045,.085,.028),(.80,.95,.9)),romarin=(.5,.75,(.06,.09,.045),(1.05,1.1,1.5)),lavande=(.42,.55,(.085,.085,.095),(1.4,1.0,3.2)),rose=(.45,.85,(.05,.09,.03),(1.5,.9,1.1)),gramin=(.32,.85,(.16,.17,.065),(1.7,1.25,1.6)),buis=(.5,.62,(.05,.10,.03),(.9,1.05,.8)))
    if g.is_empty:return 0
    x0,y0,x1,y1=g.bounds;n=0
    for x in np.arange(x0,x1,dens):
        for y in np.arange(y0,y1,dens):
            q=(x+rng.uniform(-.35,.35)*dens,y+rng.uniform(-.35,.35)*dens)
            if not g.contains(Point(q)):continue
            r,e,c,te=T[esp[rng.integers(len(esp))]];k=rng.uniform(.8,1.25);r*=k;e*=k*h;z=Z.un(*q,.04) if callable(Z) else Z;a=rng.uniform(0,6.3)
            J.rev(q,[(r*.50,z-.05),(r*.60,z+e*.22),(r*.42,z+e*.45),(1e-3,z+e*.56)],7,tuple(np.array(c)*.55));VG.feuilles((*q,z+e*.5),(np.cos(a),np.sin(a)),r*1.05,r,e*.55,int(170*r*e+45),.21,te);n+=1
    return n
def pot(J,c,z,r=.42,h=.72,rng=None,arb=.9,col=(.40,.155,.075)):
    """grand pot de terre cuite et son arbuste"""
    J.rev(c,[(r*.68,z),(r*.96,z+h*.86),(r*1.08,z+h*.87),(r*1.08,z+h),(r*.9,z+h),(r*.86,z+h*.88),(1e-3,z+h*.88)],14,col);J.rev(c,[(r*.5,z+h*.8),(r*.70,z+h+arb*.25),(r*.5,z+h+arb*.5),(1e-3,z+h+arb*.62)],8,(.028,.048,.018));VG.feuilles((*c,z+h+arb*.48),(1,0),r*1.35,r*1.35,arb*.56,190,.2,(.85,1.,.85))
def buste(s,c,u,z,h,t=(.88,.86,.80),tete=.62):
    """piédestal mouluré et buste ; u : direction du regard"""
    s.clair=True;s.teinte=t;u=np.asarray(u,float);u/=np.hypot(*u);v=np.array([-u[1],u[0]]);c=np.asarray(c,float);b=lambda a,d,z0,z1,k=0.:boite(s,'pierre',c+u*k,u,a,d,z+z0,z+z1,True)
    b(.95,.95,-.2,.16);prisme(s,'pierre',rect(c,u,.86,.86),z+.16,z+.55,True,rect(c,u,.5,.5));b(.42,.42,.55,.7);prisme(s,'pierre',rect(c,u,.36,.36),z+.7,z+h-.42,True,rect(c,u,.31,.31));b(.38,.38,h-.42,h-.3);b(.45,.45,h-.3,h-.18);b(.3,.3,h-.18,h-.05);b(.2,.22,h-.05,h+.06)
    k=tete/.62;p=c+u*.0;m=[(.20,0),(.27,.16),(.25,.28),(.10,.36),(.085,.44)];q=[(.02,.42),(.105,.47),(.13,.58),(.125,.68),(.08,.77),(0,.80)]
    S=Scene();tour(S,'pierre',(0,0),[(r*k,e*k) for r,e in m],14);tour(S,'pierre',(0,0),[(r*k,e*k) for r,e in q],12);tour(S,'pierre',(.10*k,0),[(0,.5*k),(.05*k,.54*k),(.02*k,.60*k)],6);tour(S,'pierre',(.055*k,0),[(.02*k,.40*k),(.075*k,.45*k),(.07*k,.52*k)],8)
    for V,F,U,_ in S.m['pierre']:V=V*[.78,1.18,1.] if V[:,2].max()<.46*k and V[:,2].min()<.4*k and np.ptp(V[:,2])<.3*k else V;s.add('pierre',np.c_[p+V[:,:1]*u+V[:,1:2]*v,V[:,2]+z+h+.05],F,U)
    s.clair=False;s.teinte=None
def statue(s,c,u,z,hp=1.1,t=(.86,.84,.78),drape=True):
    """figure debout sur socle, volumes simples"""
    s.clair=True;s.teinte=t;u=np.asarray(u,float);u/=np.hypot(*u);v=np.array([-u[1],u[0]]);c=np.asarray(c,float);boite(s,'pierre',c,u,.55,.55,z-.2,z+.14,True);boite(s,'pierre',c,u,.38,.38,z+.14,z+hp-.12,True);boite(s,'pierre',c,u,.45,.45,z+hp-.12,z+hp,True);z+=hp
    if drape:tour(s,'pierre',c,[(.27,z),(.25,z+.25),(.19,z+.8),(.21,z+.98),(.155,z+1.12)],10)
    else:
        for g,o in((-1,.03),(1,-.05)):tour(s,'pierre',c+v*g*.10+u*o,[(.07,z),(.06,z+.12),(.085,z+.36),(.07,z+.5),(.11,z+.85),(.10,z+.98)],8)
        tour(s,'pierre',c,[(.16,z+.88),(.17,z+.98),(.14,z+1.12)],10)
    tour(s,'pierre',c,[(.14,z+1.1),(.19,z+1.36),(.20,z+1.45),(.07,z+1.54),(.055,z+1.6)],10);tour(s,'pierre',c+u*.02,[(.02,z+1.57),(.085,z+1.62),(.10,z+1.72),(.07,z+1.82),(0,z+1.85)],10)
    for g,(a,b_) in((1,((.23,0.),(.27,.12))),(-1,((.24,.02),(.16,.24)))):
        p0=c+v*g*.2;p1=c+v*g*a[0]*1.12;p2=c+v*g*b_[0]+u*b_[1]
        L=VG.Lot();L.poutre([*p0,z+1.42],[*p1,z+1.13],.085,.085,(1,1,1));L.poutre([*p1,z+1.15],[*p2,z+.95 if g>0 else z+1.2],.07,.07,(1,1,1))
        for V,F in zip(L.V,L.F):s.tri('pierre',np.asarray(V),np.asarray(F)-np.asarray(F).min())
    s.clair=False;s.teinte=None
def urne(J,c,z,k=1.,col=FER):J.rev(c,[(.14*k,z),(.14*k,z+.06*k),(.05*k,z+.12*k),(.05*k,z+.2*k),(.16*k,z+.3*k),(.30*k,z+.42*k),(.36*k,z+.46*k),(.36*k,z+.49*k),(.27*k,z+.46*k),(0.001,z+.42*k)],12,col)
