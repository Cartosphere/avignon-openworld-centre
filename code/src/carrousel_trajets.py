"""Trajets de passants : contournent le carrousel et sa caisse. Relit la version d'origine (ref/avant_carrousel) et réécrit site/data/vie.json, vie.bin. À relancer après vie2.py."""
import json,numpy as np,sys
S=sys.argv[1] if len(sys.argv)>1 else 'ref/avant_carrousel/';D='site/data/';R=json.load(open(D+'repere.json'));cg,sg,k=np.cos(R['g']),np.sin(R['g']),R['k'];w=lambda x,y:np.array([(x*cg+y*sg)*k,(x*sg-y*cg)*k])
OB=[(w(-41.57,-210.96),6.55),(w(-42.6,-217.8),2.35)];j=json.load(open(S+'vie.json'));Q=np.fromfile(S+'vie.bin','<i2').reshape(-1,3);N=[Q];o=len(Q);n=0
def dense(p,e=.35):
    L=[p[:1]]
    for a,b in zip(p[:-1],p[1:]):m=max(1,int(np.ceil(np.linalg.norm((b-a)[[0,2]])/e)));L.append(a+(b-a)*(np.arange(1,m+1)/m)[:,None])
    return np.concatenate(L)
def dist(p):return np.min([np.hypot(*(p[:,[0,2]]-c).T)-r for c,r in OB],0)
def contourne(p):
    p=dense(p)
    if dist(p).min()>=0:return None
    for _ in range(3):
        for c,r in OB:
            d=np.hypot(*(p[:,[0,2]]-c).T)<r
            if not d.any():continue
            i=np.flatnonzero(d);
            if i[0]==0:p=p[i[-1]+1:];continue
            if i[-1]==len(p)-1:p=p[:i[0]];continue
            a,b=p[i[0]-1],p[i[-1]+1];A,B=[np.arctan2(*(q[[0,2]]-c)) for q in(a,b)];e=(B-A+np.pi)%(2*np.pi)-np.pi
            # du côté libre : pas entre le carrousel et la caisse
            best=None
            for z in(e,e-np.sign(e or 1)*2*np.pi):
                m=max(3,int(abs(z)*r/.4));t=np.linspace(0,1,m);q=np.c_[c[0]+(r+.06)*np.sin(A+z*t),a[1]+(b[1]-a[1])*t,c[1]+(r+.06)*np.cos(A+z*t)];s=abs(z)*r+200*max(0,-dist(q).min()-.02)
                if best is None or s<best[0]:best=(s,q)
            p=np.r_[p[:i[0]],best[1],p[i[-1]+1:]]
    return p
for i,(a,m) in enumerate(j['pieds']):
    p=contourne(Q[a:a+m]/[25.,100,25])
    if p is None:continue
    n+=1;q=np.round(p*[25,100,25]).astype('<i2');q=q[np.r_[True,(np.diff(q[:,[0,2]],axis=0)!=0).any(1)]];assert len(q)>1,i;j['pieds'][i]=[o,len(q)];N.append(q);o+=len(q);print(i,m,'->',len(q),'marge %.2f'%dist(q/[25.,100,25]).min(),'pente max',abs(np.diff(p[:,1])).max().round(2))
json.dump(j,open(D+'vie.json','w'),separators=(',',':'));np.concatenate(N).astype('<i2').tofile(D+'vie.bin');print(n,'trajets déviés sur',len(j['pieds']))
