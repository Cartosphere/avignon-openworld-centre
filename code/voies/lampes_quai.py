"""Lampadaires du quai de la Ligne : directions suivies sur une série de photos à 360° (Panoramax, août 2025, une tous les 2,5 m), série recalée sur les portes de la Ligne et Saint-Joseph,
puis position de chaque mât par moindres carrés. s : abscisse le long du mur du quai, e : écart au mur (négatif côté boulevard). -> loin/lampes_quai.json"""
import json,sys,numpy as np
from concurrent.futures import ProcessPoolExecutor
from math import atan2,degrees
from scipy.optimize import least_squares
from scipy.sparse import lil_matrix
sys.path[:0]=['src']
import quai_ligne as Q
S=json.load(open('v/casc.json'));k=360/1900
O={1:{8:1455,9:1358,10:834,11:672,12:631,13:619,14:609},2:{24:1523,25:1495,26:1423,27:939,28:667,29:634,30:609},3:{38:1508,39:1472,40:1393,41:737,42:605,43:579},4:{54:1502,55:1479,56:1435,57:1066,58:623,59:592,60:588},5:{62:1493,63:1483,64:1460,65:1350,66:708,67:609,68:588,69:585},6:{73:1453,74:1406,75:810,76:585,77:567,78:556},7:{84:1444,85:1431,86:1403,87:1322,88:702,89:560,90:527,91:513,92:505},8:{96:1415,97:1394,98:1364,99:1210,100:568,101:507,102:499,103:491},9:{109:1389,110:1370,111:1327,113:574,114:507,115:490,116:477,117:473},10:{126:1396,127:1362,128:1275,129:694,130:514,131:489,132:482}}
PT=dict(L=(422.8,234.05),J=(587.9,205.8));sg=np.array([q[0] for q in S]);fr=lambda s:int(np.argmin(abs(sg-s)))
R=[('L',i,p) for i,p in {104:1150,106:1085,108:1015,110:940,113:826,115:757}.items()]+[('L',fr(s),p) for s,p in((112.8,554),(127.1,608),(141.5,680),(157.0,860))]+[('J',fr(s),p) for s,p in((311.3,766),(328.6,904),(344.,1133),(358.9,1210))]
from datetime import datetime as DT
from scipy.ndimage import gaussian_filter1d as gf
tp=np.array([DT.fromisoformat(q[5]).timestamp() for q in S]);VI=-gf(np.gradient(gf(sg,1.)),1.)/np.maximum(gf(np.gradient(tp),1.),.2)   # vitesse, m/s : le retard du GPS est un temps
import os
if os.environ.get('RETARD')=='m':VI=np.full(len(S),5.)   # variante de contrôle : décalage constant en mètres
SO=(4.,.6) if os.environ.get('SOUPLE') else (2.,.25)
I=np.arange(8,len(S));N=len(I);NL=len(O);u0,u1=(Q.M[0]-Q.M[3]),(Q.M[-1]-Q.M[-4]);u0/=np.hypot(*u0);u1/=np.hypot(*u1);DX=np.r_[-60.,Q.D,Q.L+60];MX=np.vstack([Q.M[0]+60*u0,Q.M,Q.M[-1]+60*u1]);NX=np.vstack([Q.NO[0],Q.NO,Q.NO[-1]])
def P(s,e):q=lambda A:np.c_[np.interp(s,DX,A[:,0]),np.interp(s,DX,A[:,1])];return q(MX)+np.asarray(e)[:,None]*q(NX)
OB=[(n,i-8,p) for n,q in O.items() for i,p in q.items()]
def res(OB,sR=1.):
    on=np.array([o[0]-1 for o in OB]);oi=np.array([o[1] for o in OB]);op=np.array([o[2] for o in OB])*k;ri=np.array([r[1]-8 for r in R]);rp=np.array([r[2] for r in R])*k;rx=np.array([PT[r[0]] for r in R]);w=lambda a:(a+180)%360-180;cap=lambda a,b:np.degrees(np.arctan2(b[:,0]-a[:,0],b[:,1]-a[:,1]))
    def f(v,brut=False):
        lag=v[0];ds,ec,hd=v[1:1+N],v[1+N:1+2*N],v[1+2*N:1+3*N];sl,el=v[1+3*N:1+3*N+NL],v[1+3*N+NL:];C=P(sg[I]+lag*VI[I]+ds,ec);T=P(sl,el);a=w(cap(C[oi],T[on])+hd[oi]-op);d=np.hypot(*(C[oi]-T[on]).T);b=w(cap(C[ri],rx)+hd[ri]-rp)
        if brut:return a,b,d
        return np.r_[a/np.hypot(.4,4./np.maximum(d,.7)),b/.6,ds/SO[0],np.diff(ds)/SO[1],(ec+1.2)/.8,np.diff(ec)/.12,hd/2.,np.diff(hd)/.5,(el-el.mean())/.25,(el.mean()+2.6)/1.]
    return f
def ajuste(OB,v0,tours=60):
    """Gauss-Newton amorti, poids robustes (Huber) recalculés à chaque tour ; dérivées par petites différences"""
    f=res(OB);v=v0.copy();m=len(OB)+len(R);mu=1e-3;h=1e-5
    def c(r):a=abs(r[:m]);return float(np.where(a<1.5,a*a,3*a-2.25).sum()+(r[m:]**2).sum())
    r=f(v);co=c(r);fin=False
    for t in range(tours):
        J=np.empty((len(r),len(v)))
        for j in range(len(v)):w=v.copy();w[j]+=h;J[:,j]=(f(w)-r)/h
        W=np.ones(len(r));W[:m]=np.minimum(1,1.5/np.maximum(abs(r[:m]),1e-9));A=J.T@(W[:,None]*J);b=J.T@(W*r)
        for _ in range(12):
            d=np.linalg.solve(A+mu*np.diag(np.diag(A)+1e-9),-b);r2=f(v+d);c2=c(r2)
            if c2<co:mu=max(mu/5,1e-9);break
            mu*=6
        else:fin=True;break
        g=co-c2;v,r,co=v+d,r2,c2
        if g<1e-5*co:fin=True;break
    from types import SimpleNamespace as NS
    return NS(x=v,nfev=t+1,status='convergé' if fin else 'NON CONVERGÉ',cost=co,C=np.linalg.pinv(A))
def v_0():
    s0=[]
    for n,q in O.items():
        i=sorted(q);j=[a for a in i if q[a]*k>195][-1];b=[a for a in i if q[a]*k<=195][0];s0.append((sg[j]+sg[b])/2+1.2*(VI[j]+VI[b])/2)
    return np.r_[1.2,np.zeros(N),-1.2*np.ones(N),np.zeros(N),s0,-2.6*np.ones(NL)]
def sans(a):
    n,v=a;pr=sorted(O[n],key=lambda i:abs((O[n][i]*k-195)))[:2];q=[o for o in OB if not(o[0]==n and o[1]+8 in pr)];g=ajuste(q,v).x;j=1+3*N+n-1;return n,g[j]-v[j],g[j+NL]-v[j+NL]
if __name__=='__main__':
    g=ajuste(OB,v_0());v=g.x;f=res(OB);a,b,d=f(v,True);C=g.C;sd=np.sqrt(np.diag(C));print('coût %.0f'%g.cost,g.nfev,'tours',g.status,'| retard GPS %.2f s'%v[0],'glissement %.1f à %.1f'%(v[1:1+N].min(),v[1:1+N].max()),'caméra au mur %.1f à %.1f'%(v[1+N:1+2*N].min(),v[1+N:1+2*N].max()))
    lo=d>4;print('écart de direction, mâts à plus de 4 m : médian %.2f° max %.1f° ; portes : médian %.2f° max %.1f°'%(np.median(abs(a[lo])),abs(a[lo]).max(),np.median(abs(b)),abs(b).max()))
    with ProcessPoolExecutor(5) as ex:H={n:(x,y) for n,x,y in ex.map(sans,[(n,v) for n in O])}
    print('portes',[(q[0],q[1],round(float(e),1)) for q,e in zip(R,b)])
    L=[];j=1+3*N
    for n in O:
        s,e=v[j+n-1],v[j+NL+n-1];p=P(np.array([s]),np.array([e]))[0];L.append(dict(n=n,s=float(s),e=float(e),x=float(p[0]),y=float(p[1]),pm=float(np.hypot(sd[j+n-1],sd[j+NL+n-1])),vues=len(O[n])));print('mât %d s %.1f écart mur %.2f (%.1f,%.1f) ±%.2f m, %d vues, sans les 2 plus proches : %+.2f m en long, %+.2f en travers'%(n,s,e,*p,L[-1]['pm'],len(O[n]),*H[n]))
    print('espacements',np.round(np.diff(sorted(q['s'] for q in L)),1));json.dump(L,open('loin/lampes_quai%s.json'%(('_m' if os.environ.get('RETARD')=='m' else '_s')+('_souple' if os.environ.get('SOUPLE') else '')),'w'))
