"""Position et cap des photos à 360° du quai de la Ligne, calés sur les pieds des lampadaires lus sur l'orthophoto de l'IGN (loin/lampes_quai.json) et sur les deux portes ;
puis relèvement d'un objet par ses directions. -> voies/_cam.json"""
import json,sys,numpy as np
sys.path[:0]=['src','voies']
import lampes_quai as LQ,quai_ligne as Q
from scipy.optimize import least_squares
from scipy.sparse import lil_matrix
W=lambda a:(a+180)%360-180
LA={q['n']:(q['s'],q['e']) for q in json.load(open('loin/lampes_quai.json'))}
OB=[(i-8,p*LQ.k,LQ.P([LA[n][0]],[LA[n][1]])[0]) for n,q in LQ.O.items() for i,p in q.items() if n in LA]+[(i-8,p*LQ.k,np.array(LQ.PT[g])) for g,i,p in LQ.R]
N=LQ.N;ci=np.array([o[0] for o in OB]);op=np.array([o[1] for o in OB]);T=np.array([o[2] for o in OB]);sg=LQ.sg[LQ.I];nl=sum(len(q) for n,q in LQ.O.items() if n in LA)
def C(v):return LQ.P(sg+v[:N],v[N:2*N])
def f(v,brut=False):
    c=C(v);d=T-c[ci];r=np.hypot(*d.T);a=W(np.degrees(np.arctan2(d[:,0],d[:,1]))+v[2*N:3*N][ci]-op)
    if brut:return a,r
    return np.r_[a/np.hypot(.5,np.degrees(.3/np.maximum(r,.7))),(v[:N]-v[:N].mean())/2.5,np.diff(v[:N])/.3,(v[N:2*N]+.8)/.6,np.diff(v[N:2*N])/.12,v[2*N:]/2.,np.diff(v[2*N:])/.5]
m=len(OB);J=lil_matrix((m+6*N-3,3*N));
for r,i in enumerate(ci):J[r,[i,N+i,2*N+i]]=1
r=m;J[r:r+N,:N]=1;r+=N
for b in range(3):
    if b:
        for i in range(N):J[r+i,b*N+i]=1
        r+=N
    for i in range(N-1):J[r+i,[b*N+i,b*N+i+1]]=1
    r+=N-1
if __name__=='__main__':
    X=[];Y=[] # départ : au passage d'un lampadaire, sa direction bascule de l'avant à l'arrière
    for n,q in LQ.O.items():
        i=sorted(q);j=[a for a in i if q[a]*LQ.k>195][-1];b=[a for a in i if q[a]*LQ.k<=195][0];cot=lambda a:1/np.tan(np.radians(q[a]*LQ.k-190));u,w=cot(j),cot(b);t=.5
        X.append((j+b)/2);Y.append(LA[n][0]-(LQ.sg[j]+LQ.sg[b])/2)
    o=np.argsort(X);print('glissement aux passages',np.round(np.array(Y)[o],1));d0=np.interp(LQ.I,np.array(X)[o],np.array(Y)[o])
    g=least_squares(f,np.r_[d0,-.7*np.ones(N),np.zeros(N)],loss='soft_l1',x_scale='jac',max_nfev=60);v=g.x;a,d=f(v,True);k=d>4
    print(g.status,g.nfev,'glissement %.1f à %.1f'%(v[:N].min(),v[:N].max()),'| lampadaires (>4 m) médian %.2f° max %.1f° | portes médian %.2f° max %.1f°'%(np.median(abs(a[:nl][k[:nl]])),abs(a[:nl][k[:nl]]).max(),np.median(abs(a[nl:])),abs(a[nl:]).max()))
    lat=np.abs(np.radians(a))*d;print('écart en travers à la cible : médian %.2f m, 90 %% %.2f m'%(np.median(lat),np.percentile(lat,90)));c=C(v)
    n0=0
    for n,q in LQ.O.items():
        if n in LA:print(n,np.round(a[n0:n0+len(q)],1));n0+=len(q)
    json.dump({int(i):[float(c[i-8,0]),float(c[i-8,1]),float(v[2*N+i-8]),float(sg[i-8]+v[i-8]),float(v[N+i-8])] for i in LQ.I},open('voies/_cam.json','w'))
