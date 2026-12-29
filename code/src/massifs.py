"""Parterres de l'hôtel de ville et grilles de la basilique Saint-Pierre, d'après photos Panoramax (référence visuelle)."""
import numpy as np
from prim import *
import verger as VG
VERTG=(.022,.070,.048)
FL=[(.60,.03,.05),(.75,.70,.66),(.62,.16,.30),(.72,.30,.05)]
def mairie(s,vit,leger,sol):
    from horloge import Fa
    f=Fa(s,(-58.72,-267.),(-59.5,-219.3),23.6,vit);L=f.L;m=L/2;g=np.random.default_rng(12);J=VG.Lot();K=VG.Lot();u3=f.u;C=[(.86,.82,.74)]
    for s0,s1 in((.4,m-6.6),(m+6.6,L-.4)):
        e0,e1=.42,2.55;za,zb=[max(sol(*f.q(x,e)) for e in(1.2,e1+.3)) for x in(s0,s1)];gz=lambda a:za+(zb-za)*np.clip((a-s0)/(s1-s0),0,1);P=lambda a,e,z:[*f.q(a,e),gz(a)+z];print('parterre : sol %.2f à %.2f, façade %.2f'%(za,zb,f.g))
        def q(Q,d):
            Q=np.asarray(Q,float);n=np.cross(Q[1]-Q[0],Q[2]-Q[0]);s.quad('taille',Q if n@np.asarray(d,float)>0 else Q[::-1],None,np.repeat(C,4,0))
        for a,b,c,d in((s0,s1,e1,e1+.22),(s0,s0+.22,e0,e1),(s1-.22,s1,e0,e1)): # bordure de pierre
            z=.17;q([P(a,c,z),P(b,c,z),P(b,d,z),P(a,d,z)],[0,0,1]);q([P(a,d,-.3),P(b,d,-.3),P(b,d,z),P(a,d,z)],[*f.N,0]);q([P(a,c,-.3),P(a,d,-.3),P(a,d,z),P(a,c,z)],[*-f.u,0]);q([P(b,c,-.3),P(b,d,-.3),P(b,d,z),P(b,c,z)],[*f.u,0])
        V=np.array([P(s0,e0,.12),P(s1,e0,.12),P(s1,e1,.12),P(s0,e1,.12)]);n=np.cross(V[1]-V[0],V[2]-V[0]);J.add(V,[[0,1,2],[0,2,3]] if n[2]>0 else [[0,2,1],[0,3,2]],(.36,.27,.18))
        a=s0+.9
        while a<s1-.7: # arbustes au mur, hauteurs inégales
            r=g.uniform(.45,.8);h=g.uniform(.75,1.45);c=f.q(a,e0+.62+g.uniform(-.1,.15));fg=gz(a);col=[(1.,1.05,.9),(.85,1.,.95),(1.1,1.05,.8),(.8,.9,.75)][g.integers(4)]
            if leger:J.boule([*c,fg+.1+h*.5],[r,r*.85,h*.55],(.30,.40,.20),False,g)
            else:J.boule([*c,fg+.1+h*.48],[r*.72,r*.6,h*.46],(.26,.36,.17),False,g);VG.feuilles([*c,fg+.12+h*.52],f.u,r,r*.8,h*.5,70+r*h*170,.20,col)
            a+=r*g.uniform(1.15,1.7)
        for _ in range(int((s1-s0)*(1.4 if leger else 4.2))): # plantes basses et fleurs, au premier plan
            x_=g.uniform(s0+.4,s1-.4);fg=gz(x_);c=f.q(x_,g.uniform(1.45,e1-.22));r=g.uniform(.16,.30)
            J.boule([*c,fg+.12+r*.4],[r,r,r*.8],np.array((.22,.31,.13))*g.uniform(.8,1.2),False,g)
            if not leger:VG.feuilles([*c,fg+.14+r*.6],f.u,r,r,r*.7,16,.13,(1.05,1.1,.9))
            k=FL[g.integers(4)]
            for _ in range(1 if leger else g.integers(4,9)):t=g.uniform(0,6.28);w=r*np.sqrt(g.random());p=c+w*np.array([np.cos(t),np.sin(t)]);K.boule([*p,fg+.12+r*1.25+g.uniform(-.03,.05)],.10 if leger else g.uniform(.03,.05),k)
    J.pose(s,'jardin');K.pose(s,'mobilier')
    return f
def retire(INST,f):
    """mobilier extrapolé posé dans les parterres"""
    n=0
    for k,v in INST.items():
        def dans(q):d=np.array(q[:2])-f.a;a,e=d@f.u,d@f.N;return .2<a<f.L-.2 and abs(a-f.L/2)>6.4 and -.1<e<3.
        w=[q for q in v if not(abs(q[0]+59)<9 and dans(q) and q[2]<f.g+2.)];n+=len(v)-len(w);INST[k]=w
    print('mobilier retiré des parterres',n)
def saint_pierre(s,leger,sol):
    """deux enclos de fer vert sur muret, de part et d'autre du portail, qui reste libre"""
    a,c=np.array([118.05,-237.4]),np.array([116.1,-249.3]);L=np.hypot(*(c-a));u=(c-a)/L;N=np.array([u[1],-u[0]]);m=L/2;K=VG.Lot();R=VG.Lot();g=np.random.default_rng(8);q=lambda x,e:a+u*x+N*e;pas=.13 if not leger else .55;S=lambda p:sol(*(p+N*.5))
    for sg in(-1,1):
        xi,xo=m+sg*3.15,m+sg*(m+2.05);ef=2.75
        # hauteur du haut de grille : basse près du portail, relevée contre l'angle
        ht=lambda x:1.55+1.25*np.clip((abs(x-m)-(m-.2))/1.7,0,1)**1.4
        pans=[(q(xi,ef),q(xo,ef),True,lambda t:ht(xi+(xo-xi)*t)),(q(xo,ef),q(xo,.9),True,lambda t:2.8),(q(xi,ef),q(xi,.75),False,lambda t:1.55-.12*t)]
        for A,B,mur_,h in pans:
            l=np.hypot(*(B-A));d=(B-A)/l;k=np.array([d[1],-d[0]]);z=lambda t:S(A+(B-A)*t);zm=.5 if mur_ else .16;lo,hi=min(z(0),z(1)),max(z(0),z(1))
            if mur_:boite(s,'taille',(A+B)/2,d,l/2+.16,.17,lo-.4,hi+zm)
            else:K.poutre([*A,hi+.08],[*B,hi+.08],.06,.18,VERTG)
            zb=hi+zm;n=max(2,int(round(l/pas)));f=lambda t:zb+.1+h(t)
            for i in range(n+1):
                p=A+(B-A)*(i/n);K.poutre([*p,zb+.02],[*p,f(i/n)],.022,.022,VERTG)
                if not leger:K.rev(p,[(.012,f(i/n)),(.030,f(i/n)+.05),(0,f(i/n)+.15)],4,VERTG)
            e=max(2,int(l/.6)) if mur_ else 1;tt=np.linspace(0,1,e+1)
            for t0,t1 in zip(tt[:-1],tt[1:]):
                for o in(.0,.16):K.poutre([*(A+(B-A)*t0),f(t0)-.08-o],[*(A+(B-A)*t1),f(t1)-.08-o],.018,.045,VERTG)
            K.poutre([*A,zb+.09],[*B,zb+.09],.018,.045,VERTG)
        for p in(q(xi,ef),q(xo,ef),q(xi+sg*.95,ef)): # poteaux à vase
            z0=S(p);h=ht((p-a)@u)+.6;K.poutre([*p,z0],[*p,z0+h+.12],.055,.055,VERTG);K.rev(p,[(.03,z0+h+.12),(.075,z0+h+.2),(.05,z0+h+.28),(.02,z0+h+.32),(.03,z0+h+.38),(0,z0+h+.5)],8 if not leger else 4,VERTG)
        p=q(xi+sg*1.35,1.65);z0=S(p);K.rev(p,[(.17,z0-.1),(.25,z0+.36),(.28,z0+.38),(.28,z0+.44),(0,z0+.42)],10 if not leger else 5,(.45,.17,.075))
        R.boule([*p,z0+.95],[.30,.30,.5] if leger else [.2,.2,.38],(.26,.36,.17),False,g)
        if not leger:VG.feuilles([*p,z0+.98],u,.32,.32,.52,60,.17,(.8,.95,.8))
    K.pose(s,'mobilier');R.pose(s,'jardin')
