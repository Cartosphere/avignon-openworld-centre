"""Rue des Teinturiers : câbles le long des façades, herbes au pied des platanes et des murets, griffonnages.
Présence et aspect d'après les photos Panoramax d'octobre 2024 ; tracé exact inventé. Les griffonnages sont des traits sans texte, aucun tag réel n'est repris."""
import numpy as np,teinturiers as TE
from devantures import FAC
VERT=((.16,.22,.07),(.22,.27,.09),(.27,.27,.12))
def ruban3(s,L,n,e,col,ep=0.):
    """trait plat posé sur un mur ; L = points 3D, n = normale du mur"""
    L=np.asarray(L,float);d=np.gradient(L,axis=0);d/=np.maximum(np.linalg.norm(d,axis=1),1e-6)[:,None];w=np.cross(d,np.r_[n,0.])*np.reshape(e,(-1,1))/2;k=len(L);V=np.r_[L+w,L-w];i=np.arange(k-1);F=np.r_[np.c_[i,i+1,i+k+1],np.c_[i,i+k+1,i+k]];TE.AM(s,V,np.r_[F,F[:,::-1]],None,np.repeat([col],len(V),0))
def cable(s,a,b,n,col,e=.011,fl=.035,r=None):
    a,b=np.asarray(a,float),np.asarray(b,float);L=np.linalg.norm(b-a);k=max(1,int(round(L/2.3)));P=[]
    for i in range(k):
        for t in np.linspace(0,1,5)[:-1 if i<k-1 else None]:P.append(a+(b-a)*(i+t)/k-[0,0,4*fl*t*(1-t)*r.uniform(.6,1.3)])
    P=np.array(P);u=(b-a)/L;v=np.cross(u,np.r_[n,0.]);R=[P+(np.r_[n,0.]*np.cos(t)+v*np.sin(t))*e for t in(0,2*np.pi/3,4*np.pi/3)];m=len(P);V=np.concatenate(R);i=np.arange(m-1);F=np.concatenate([np.r_[np.c_[i+m*q,i+1+m*q,i+1+m*((q+1)%3)],np.c_[i+m*q,i+1+m*((q+1)%3),i+m*((q+1)%3)]] for q in range(3)]);TE.AM(s,V,np.r_[F,F[:,::-1]],None,np.repeat([col],len(V),0))
def brins(s,p,z,k,ray,h,r):
    a=r.uniform(0,2*np.pi,k);d=ray*np.sqrt(r.uniform(.25,1,k));V=[];F=[];C=[]
    for i in range(k):
        q=np.array(p)+d[i]*np.array([np.cos(a[i]),np.sin(a[i])]);b=r.uniform(0,np.pi);u=np.array([np.cos(b),np.sin(b)])*r.uniform(.012,.028);H=h*r.uniform(.45,1.);o=len(V);V+=[[*(q-u),z-.01],[*(q+u),z-.01],[*(q+r.normal(0,.06,2)),z+H]];F+=[[o,o+1,o+2],[o,o+2,o+1]];c=np.array(VERT[r.integers(3)])*r.uniform(.8,1.15);C+=[c*.7,c*.7,c*1.15]
    TE.AM(s,V,F,None,np.sqrt(np.clip(C,0,1))**(1/1.1))
def herbes(s,sol):
    r=np.random.default_rng(21)
    for x,y,z0,h,_ in TE.TRONCS:
        if h<9:continue
        z=sol(x,y);n=16;t=np.arange(n)*2*np.pi/n;R=r.uniform(.72,1.02)*(1+r.normal(0,.09,n));V=np.r_[[[x,y,z+.07]],np.c_[x+R*np.cos(t),y+R*np.sin(t),np.full(n,z+.012)]];i=np.arange(n);s.add('jardin',V,np.c_[np.zeros(n,int),1+i,1+(i+1)%n],V[:,:2]/3.,np.repeat([(.19,.235,.085)],len(V),0));brins(s,(x,y),z+.02,110,float(R.mean())*1.02,.24,r)
    # touffes le long du muret, côté rue
    for a,b in TE.OUV:
        x=TE.st(a)+.8
        while x<TE.st(b)-.6:
            p=TE.ent(TE.RG,np.array([x]))[0]+TE.ent(TE.G,np.array([x]))[0]*.36;brins(s,p,sol(*p),int(r.integers(5,16)),.13,.17,r);x+=r.uniform(.7,3.2)
def griffe(s,w,x0,x1,z0,z1,e,col,r,traits=5,ep=.028):
    """boucles à main levée, sans lettre lisible"""
    a,n=np.array(w['a'][:2]),np.array(w['N'][:2]);u=(np.array(w['c'][:2])-a)/w['L']
    for _ in range(traits):
        m=r.integers(4,8);X=np.linspace(0,1,m)*r.uniform(.45,1.)+r.uniform(0,.25);Z=r.uniform(0,1,m);t=np.linspace(0,m-1,m*7);f=lambda Y:np.convolve(np.pad(np.interp(t,np.arange(m),Y),3,mode='edge'),np.ones(7)/7,'valid');xx=x0+(x1-x0)*np.clip(f(X)+.07*np.sin(t*3.1),0,1);zz=z0+(z1-z0)*np.clip(f(Z),0,1);ruban3(s,np.c_[a+u*xx[:,None]+n*e,zz],n,ep*r.uniform(.7,1.3),col)
def place(s,W,sol):
    r=np.random.default_rng(12)
    for (q,i),f in FAC.items():
        w=W[i];a,c=np.array(w['a'][:2]),np.array(w['c'][:2]);n=np.array(w['N'][:2]);u=(c-a)/w['L'];et=sorted(e[0] for e in f.get('et',[]) if e[0]>2.8)
        haut=max([e[4] for e in f['e'] if e[0]=='A' and e[6]>.1 and e[4]<(et[0] if et else 9)]+[e[3]+.15 for e in f['e'] if e[0] in 'PRNV']+[2.7])
        if et and et[0]-haut>.22 and not f.get('bal') and r.random()<.8:
            h=w['z0']+et[0]-min(.2,(et[0]-haut)*.35)-r.uniform(0,.05);k=(.13,.13,.125) if r.random()<.6 else tuple(v*.8 for v in(.74,.68,.56));o=n*.022
            for j in range(1+(r.random()<.45)):cable(s,[*(a+u*.05+o),h-.035*j],[*(c-u*.05+o),h-.035*j],n,k,r=r)
            if r.random()<.6: # descente vers un coffret ou une porte
                x=.10 if r.random()<.5 else w['L']-.10;L=np.array([[*(a+u*x+o),h],[*(a+u*x+o),h-.9],[*(a+u*x+o),w['z0']+1.2]]);ruban3(s,L,n,.02,k)
    for i,x0,x1,z0,z1,e,co,t in((855,1.,3.,.55,1.55,-.18,(.14,.27,.50),4),(855,4.,5.8,.5,1.4,-.18,(.14,.27,.50),3),(6163,8.2,10.4,.15,.62,.03,(.86,.86,.84),4),(8477,20.,21.6,.2,.7,.03,(.84,.84,.82),3),(8344,.6,1.9,.5,1.3,.02,(.16,.16,.17),3)):
        w=W[i];x=(x0+x1)/2;p=np.array(w['a'][:2])+(np.array(w['c'][:2])-np.array(w['a'][:2]))*x/w['L']+np.array(w['N'][:2])*.5;g=sol(*p);griffe(s,w,x0,x1,g+z0,g+z1,e,co,r,t)
    herbes(s,sol)
