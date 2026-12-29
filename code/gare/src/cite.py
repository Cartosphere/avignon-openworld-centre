"""Cité administrative, cours Jean-Jaurès : façades en pierre, combles de zinc à lucarnes, pavillon de l'horloge, grille et portail sur le parvis.
Plan et hauteurs : BD TOPO et LiDAR HD ; dessin : photos Panoramax (référence visuelle)."""
from zones import *
from ordre import *
ID=1411;G0=20.2;ZN=(.155,.18,.205)
def zinc(s,Q,c=ZN):s.add('proc0',Q,[[0,1,2],[0,2,3]] if len(Q)==4 else [[0,1,2]],np.tile([.005,.004],(len(Q),1)),np.repeat([c],len(Q),0))
def lucarne(F,x,z,w=.78,h=2.15,e0=.05,c=(.36,.38,.38)):
    """lucarne de pierre à fronton cintré, posée sur la corniche"""
    F.bx(x-w-.28,x-w+.12,z,z+h,e0-.1,-1.5);F.bx(x+w-.12,x+w+.28,z,z+h,e0-.1,-1.5);q=surbaisse(x,w-.12,z+.1,z+h-.25,.36,8);F.bx(x-w-.4,x+w+.4,z-.02,z+.12,e0+.05,-1.);F.croisee(q,e0-.3,c,2,3,.07)
    t=np.linspace(-1,1,9);f=[(x+(w+.36)*k,z+h+.46*(1-k*k)) for k in t];V=np.array([F.P(a,b,e0-.12) for a,b in f]+[F.P(x+w+.2,z+h-.28,e0-.12),F.P(x-w-.2,z+h-.28,e0-.12)]);k_=len(f)
    # écoinçon au-dessus de la baie
    top=q[2:];n=len(top)
    for i in range(n-1):
        a,b=top[i],top[i+1];g=lambda p:(p[0],z+h+.44*(1-((p[0]-x)/(w+.36))**2));F.s.quad('pierre',[F.P(*a,e0-.1),F.P(*g(a),e0-.1),F.P(*g(b),e0-.1),F.P(*b,e0-.1)])
    F.ruban(f,-1.3,e0+.12,.2)
def aile(s,a,c,n,mans=True,lar=0,ch=(1,1)):
    F=Fac(s,a,c,G0);L=F.L;p=L/n;w=.62;O=[];X=[p*(i+.5) for i in range(n)]
    for x in X:O+=[R_(x-w,x+w,1.45,3.95),R_(x-w,x+w,5.95,8.45),R_(x-w,x+w,10.35,12.65)]
    F.perce(O,-1.2,15.1,ep=.42);F.bx(-.02,L+.02,-1.2,1.0,.16);F.bx(-.02,L+.02,1.,1.14,.24)
    for z in(1.75,2.4,3.05,3.7,4.35):pass
    F.corniche(-.02,L+.02,4.65,((.14,.12),(.22,.2),(.08,.28)));F.corniche(-.02,L+.02,9.15,((.12,.1),(.14,.18)))
    for i,x in enumerate(X):
        for k,(z0,z1) in enumerate(((1.45,3.95),(5.95,8.45),(10.35,12.65))):
            q=R_(x-w,x+w,z0,z1);F.croisee(q,-.3,(.40,.42,.42),2,3,.075);F.ruban([(x-w-.1,z0),(x-w-.1,z1+.1),(x+w+.1,z1+.1),(x+w+.1,z0)],-.02,.07,.18);F.bx(x-w-.28,x+w+.28,z0-.2,z0,.2)
            if k==1:F.bx(x-w-.24,x+w+.24,z1+.28,z1+.42,.2);F.bx(x-w-.32,x+w+.32,z1+.42,z1+.56,.32);[F.bx(x+g*(w+.1)-.09,x+g*(w+.1)+.09,z1-.1,z1+.3,.22) for g in(-1,1)]
            if k==0:F.bx(x-.14,x+.14,z1+.05,z1+.5,.12)
            if k==2:F.bx(x-w-.22,x+w+.22,z1+.24,z1+.36,.15)
            if k and (i*7+k*3)%5==0:F.peint(x-w+.02,x+w-.02,z1-1.1,z1-.02,-.2,-.25,(.46,.46,.43))
    for g in(0,1): # chaînes d'angle
        if not ch[g]:continue
        for k in range(24):
            z=1.16+k*.55
            if z>13.3:break
            l=.62 if k%2 else .95;x0,x1=(-.1,l) if not g else (L-l,L+.1);F.bx(x0,x1,z+.03,z+.52,.1)
    F.corniche(-.1,L+.1,13.45,((.16,.12),(.14,.2)));F.corniche(-.1,L+.1,14.2,((.12,.2),));F.modillons(.1,L-.1,14.32,14.62,.62,.62,.2);F.corniche(-.35,L+.35,14.62,((.14,.68),(.18,.8),(.18,.92)));F.bx(-.3,L+.3,15.0,15.3,.45,-.5)
    if mans:
        q=lambda x,z,e:F.P(x,z,e);zinc(s,[q(-.05,15.2,.02),q(L+.05,15.2,.02),q(L-1.25 if ch[1] else L+1.25,19.4,-1.25),q(1.25 if ch[0] else -1.25,19.4,-1.25)])
        m=int(L/.55)
        for i in range(1,m):
            x=L*i/m
            if min(abs(x-v) for v in X)<1.1:continue
            J=VG.Lot();J.poutre(q(x,15.25,.04),q(x,19.38,-1.21),.045,.05,tuple(np.array(ZN)*.8));J.pose(s,'mobilier')
        F.peint(-.02 if not ch[0] else 1.2,L+.02 if not ch[1] else L-1.2,19.3,19.52,-1.1,-1.5,tuple(np.array(ZN)*.75));[lucarne(F,x,15.35) for x in X]
    return F
def place(s,vis,GT,B):
    n0=sum(s.ntri().values());s.clair=True;s.teinte=(.95,.87,.70);p=np.array(B[ID]['P'].exterior.coords)[:-1]
    i0=int(np.argmin(np.hypot(*(p-[35.9,-128.2]).T)));p=np.roll(p,-i0,0);p=p if p[1][0]>60 else np.r_[p[:1],p[1:][::-1]]
    nb=(14,22,14,5,10,0,10,5) # nord, est, sud, about sud, cour sud, fond, cour nord, about nord
    nb=(15,24,15,4,10,0,10,4);co=((1,1),(1,1),(1,1),(1,1),(0,1),(0,0),(1,0),(1,1))
    for i in range(8):
        if i==5:continue
        aile(s,p[(i+1)%8],p[i],nb[i],True,0,co[i])
    a,c=p[6],p[5];u=(c-a)/np.hypot(*(c-a));L=np.hypot(*(c-a));t0=(-a[1]-166.4)*-1 if 0 else (166.4+a[1]);t1=t0+12.8;N=np.array([u[1],-u[0]])
    aile(s,a,a+u*t0,5,True,0,(0,0));aile(s,a+u*t1,c,4 if L-t1<14 else 5,True,0,(0,0))
    # ---- pavillon de l'horloge
    F=Fac(s,a+u*t0+N*.9,a+u*t1+N*.9,G0);L=F.L;m=L/2;pz=L/3;X=[pz*(i+.5) for i in range(3)];O=[]
    for x in X:O+=[arc(x,1.25,.0,2.75,0,16),R_(x-.68,x+.68,5.95,8.5),R_(x-.68,x+.68,10.35,12.7),R_(x-.66,x+.66,15.9,18.1)]
    F.perce(O,-1.2,19.2,ep=.5)
    for g in(0,1):q=Fac(s,*((a+u*t0-N*.4,a+u*t0+N*.9) if not g else (a+u*t1+N*.9,a+u*t1-N*.4)),G0);q.perce([],-1.2,19.2);q.corniche(0,q.L,14.62,((.14,.4),(.18,.5),(.18,.6)))
    for i,x in enumerate(X):
        q=O[i*4];F.ruban([(x-1.4,.0)]+[(x-1.4*np.cos(t),2.75+1.4*np.sin(t)) for t in np.linspace(0,np.pi,17)]+[(x+1.4,.0)],-.02,.14,.28);F.bx(x-.2,x+.2,3.95,4.6,.26)
        for k in range(13):y=x-1.15+k*.19;h=2.75+np.sqrt(max(0,1.25**2-(y-x)**2));F.peint(y-.015,y+.015,.1,h,-.3,-.33,(.02,.02,.02)) # grilles
        F.plaque(q,-.48,'sombre')
        for k,(z0,z1) in enumerate(((5.95,8.5),(10.35,12.7),(15.9,18.1))):
            F.croisee(R_(x-(.68 if k<2 else .66),x+(.68 if k<2 else .66),z0,z1),-.34,(.40,.42,.42),2,3,.075);F.ruban([(x-.8,z0),(x-.8,z1+.1),(x+.8,z1+.1),(x+.8,z0)],-.02,.09,.2);F.bx(x-1.,x+1.,z0-.2,z0,.24);F.bx(x-1.,x+1.,z1+.28,z1+.44,.26)
            if k==0:F.ruban([(x-.95,z1+.52),(x,z1+.98),(x+.95,z1+.52)],-.02,.26,.14);F.bx(x-1.,x+1.,z1+.42,z1+.54,.3)
    for i in range(4): # pilastres à refends
        x=np.clip(pz*i,.42,L-.42)
        for z0,z1 in((.0,4.5),(5.05,13.4),(15.3,19.1)):
            F.bx(x-.4,x+.4,z0,z1,.14)
            for k in range(int((z1-z0)/.52)):F.bx(x-.4,x+.4,z0+k*.52+.03,z0+k*.52+.49,.22)
    F.corniche(-.02,L+.02,4.6,((.16,.22),(.2,.3),(.1,.4)));F.corniche(-.02,L+.02,9.15,((.12,.14),(.14,.22)));F.corniche(-.02,L+.02,13.45,((.16,.24),(.14,.32)));F.modillons(.1,L-.1,14.3,14.62,.66,.62,.22);F.corniche(-.1,L+.1,14.62,((.14,.72),(.18,.84),(.18,.96)))
    F.corniche(-.02,L+.02,18.75,((.14,.26),(.3,.2),(.12,.5),(.16,.64),(.14,.72)))
    # comble bombé, horloge, œils-de-bœuf, terrasson et mât
    A=F.a-F.N*.1;C_=F.c-F.N*.1;D=14.2;R0=np.array([A,C_,C_-F.N*D,A-F.N*D]);ce=R0.mean(0);lv=[(1.,19.4),(.965,20.6),(.925,22.),(.875,23.6),(.80,25.2),(.71,26.4)]
    RR=lambda k:ce+(R0-ce)*[k,k] 
    for (k0,z0),(k1,z1) in zip(lv[:-1],lv[1:]):
        U,W=RR(k0),RR(k1)
        for i in range(4):j=(i+1)%4;q=[[*U[i],G0+z0],[*U[j],G0+z0],[*W[j],G0+z1],[*W[i],G0+z1]];n_=np.cross(np.subtract(q[1],q[0]),np.subtract(q[3],q[0]))[:2];zinc(s,q if n_@(U[i]+U[j]-2*ce)>0 else q[::-1])
    W=RR(.71);J=VG.Lot()
    for i in range(4):
        j=(i+1)%4;zinc(s,(q:=[[*W[i],G0+26.4],[*W[j],G0+26.4],[*ce,G0+28.1]]) if np.cross(W[j]-W[i],ce-W[i])>0 else [[*W[j],G0+26.4],[*W[i],G0+26.4],[*ce,G0+28.1]]);J.poutre([*W[i],G0+26.45],[*W[j],G0+26.45],.3,.24,tuple(np.array(ZN)*.8))
        for t in np.linspace(.04,.96,16):
            for (k0,z0),(k1,z1) in zip(lv[:-1],lv[1:]):U,V=RR(k0*1.004),RR(k1*1.004);J.poutre([*(U[i]+(U[j]-U[i])*t),G0+z0],[*(V[i]+(V[j]-V[i])*t),G0+z1],.045,.05,tuple(np.array(ZN)*.78))
    J.rev(ce,[(.3,G0+27.9),(.35,G0+28.3),(.12,G0+28.6),(.3,G0+28.9),(.05,G0+29.2),(.04,G0+34.),(.001,G0+34.1)],8,(.2,.2,.2))
    F.bx(m-1.55,m+1.55,19.5,20.5,.35,-1.2);F.bx(m-1.25,m+1.25,20.5,22.6,.3,-1.8);t=np.linspace(0,np.pi,15);V=np.array([F.P(m-1.25*np.cos(k),22.6+1.25*np.sin(k),.3) for k in t]+[F.P(m,22.6,.3)]);s.tri('pierre',V,[[15,i+1,i] for i in range(14)]);F.ruban([(m-1.42,20.5),(m-1.42,22.6)]+[(m-1.42*np.cos(k),22.6+1.42*np.sin(k)) for k in t]+[(m+1.42,22.6),(m+1.42,20.5)],-1.8,.52,.3);F.bx(m-.2,m+.2,23.85,24.5,.6)
    for g in(-1,1):k=np.linspace(0,1,8);F.ruban([(m+g*(1.6+.9*(1-v)**2),20.5+1.5*v) for v in k][::g],-.4,.3,.24)
    t=np.linspace(0,2*np.pi,33)[:-1];F.plaque([(m+.92*np.cos(k),22.35+.92*np.sin(k)) for k in t],.34,(.82,.82,.78));t=np.r_[t,t[:1]];F.ruban([(m+.98*np.cos(k),22.35+.98*np.sin(k)) for k in t],.28,.44,.16)
    for k in range(12):q=np.pi/2-k*np.pi/6;F.ruban([(m+.66*np.cos(q),22.35+.66*np.sin(q)),(m+.84*np.cos(q),22.35+.84*np.sin(q))],.34,.36,.05,None,(.02,.02,.025))
    for q,l,w in((np.pi/2-5.2,.48,.07),(np.pi/2+.9,.72,.045)):F.ruban([(m-.12*np.cos(q),22.35-.12*np.sin(q)),(m+l*np.cos(q),22.35+l*np.sin(q))],.35,.385,w,None,(.02,.02,.025))
    for g in(-1,1):
        x=m+g*4.1;k=t;F.plaque([(x+.55*np.cos(v),22.1+.55*np.sin(v)) for v in k[:-1]],-.38,'sombre');F.ruban([(x+.68*np.cos(v),22.1+.68*np.sin(v)) for v in k],-1.1,-.22,.26,None,tuple(np.array(ZN)*1.25))
    J.poutre(F.P(m,9.5,.2),F.P(m,11.,1.9),.05,.05,(.5,.5,.5));q=[F.P(m,10.9,1.8),F.P(m,10.2,1.),F.P(m,8.9,1.1),F.P(m,9.6,1.9)]
    for i,cc in enumerate(((.02,.05,.30),(.80,.80,.80),(.55,.02,.03))):
        A_,B_,C2,D2=[np.array(v) for v in q];e=lambda k:(A_+(B_-A_)*(1-k),D2+(C2-D2)*(1-k));(a0,d0),(a1,d1)=e(i/3),e((i+1)/3);J.add([a0,a1,d1,d0],[[0,1,2],[0,2,3],[0,2,1],[0,3,2]],cc)
    J.pose(s,'mobilier')
    # ---- toits de tuiles au-dessus des brisis
    r=np.array(P(p).buffer(-1.25,join_style=2).exterior.coords)[:-1];r=np.array([r[np.argmin(np.hypot(*(r-q).T))] for q in p]);z0,z1=G0+19.45,G0+22.;c0=(r[0]+r[7])/2+[6.5,-.3];c1=(r[1]+r[6])/2;c2=(r[2]+r[5])/2;c3=(r[3]+r[4])/2+[6.5,-.3]
    for Q in((r[0],r[1],c1,c0),(r[1],r[2],c2,c1),(r[2],r[3],c3,c2),(r[4],r[5],c2,c3),(r[5],r[6],c1,c2),(r[6],r[7],c0,c1),(r[7],r[0],c0),(r[3],r[4],c3)):toit(s,[(*q,z1 if any(q is k for k in(c0,c1,c2,c3)) else z0) for q in Q])
    s.clair=False;s.teinte=None
    grilles(s,vis,GT);print('cité administrative :',sum(s.ntri().values())-n0,'triangles')
def lignes():return [[(35.6,-127.4),(18.5,-127.)],[(18.5,-127.),(16.75,-162.8)],[(16.3,-172.2),(14.5,-207.)],[(14.5,-207.),(32.,-209.)]]
def grilles(s,vis,GT):
    J=VG.Lot();N=(.012,.012,.013);h=lambda q:float(ESP.S0.lu(ESP.S0.Z,np.atleast_2d(np.asarray(q,float)))[0])
    for l in lignes():
        a,b=np.array(l,float);D=np.hypot(*(b-a));n=max(1,round(D/4.4))
        for i in range(n):q,r=a+(b-a)*i/n,a+(b-a)*(i+1)/n;muret(s,q,r,.42,min(h(q),h(r))-.6,(h(q)+.68,h(r)+.68),PIEG,.05,.16);grille(J,q,r,(h(q)+.68,h(r)+.68),1.75,.145,N,.026,4.4)
    a,b=np.array(lignes()[1][1]),np.array(lignes()[2][0]);u=(b-a)/np.hypot(*(b-a));z=h((a+b)/2)
    for q in(a,b):J.bloc(q,u,.19,.19,z-.2,z+3.,N);J.bloc(q,u,.25,.25,z+3.,z+3.12,N);J.rev(q,[(.2,z+3.12),(.05,z+3.25),(.12,z+3.4),(.001,z+3.55)],8,N)
    vantaux(J,a+u*.25,b-u*.25,z,2.6,N,1.2)
    c=np.array([18.0,-137.])+0*u;a_=np.array(lignes()[1][0]);b_=np.array(lignes()[1][1]);t=.52;c=a_+(b_-a_)*.86;d=(b_-a_)/np.hypot(*(b_-a_));n=np.array([d[1],-d[0]]);n=n if n[0]<0 else -n;zc=h(c)+1.35
    J.bloc(c+n*.09,d,1.75,.02,zc,zc+.42,(.03,.03,.035));J.pose(s,'mobilier');sg=np.cross([*n,0],[*d,0])[2];GT(s,'CITÉ  ADMINISTRATIVE',lambda x,y,k:[*(c+n*(.13+k-.12)+(-d if sg>0 else d)*x*(1 if sg>0 else 1)),zc+.12+y],.17,(.85,.85,.85))

# ---- esplanade, côté cours Jean-Jaurès : plan sur l'orthophoto IGN, bancs OpenStreetMap, dessin d'après photos Panoramax
PVE=FIN((.465,.405,.310));ESPL=P([(-8.7,-118.6),(16.8,-118.9),(16.9,-126.4),(17.6,-127.6),(16.0,-162.8),(15.5,-172.2),(13.7,-207.6),(-11.5,-207.4),(-11.2,-188.),(-10.4,-160.),(-9.5,-138.)]);KE=None
EST=[(2.9,-131.7,7.4,2.3),(3.,-141.5,10.6,3.7),(2.4,-150.4,10.8,3.9),(2.2,-157.9,7.2,2.2),(1.1,-175.6,7.6,2.4),(.5,-183.9,10.4,3.4)];OUEST=[(-6.9,-121.4,7.6,2.3),(-7.4,-130.3,8.4,2.6),(-7.8,-139.6,7.4,2.2),(-8.2,-158.2,7.2,2.2),(-8.8,-175.7,7.0,2.2),(-9.2,-184.6,8.2,2.6)]
BNC=[(3.2,-128.5),(3.,-136.9),(2.6,-146.),(2.3,-154.7),(2.3,-160.9),(1.5,-179.1)];MTS=[(4.6,-127.4,0),(4.4,-144.6,0),(3.6,-162.6,0),(3.,-171.6,0),(-7.4,-134.8,0),(-7.7,-144.,0),(-8.3,-162.4,0),(-8.7,-171.,0),(-9.5,-189.6,0),(-9.8,-203.6,0)];ABR=(-6.9,-151.)
def carre(x,y,r=1.72):return P([(x+i*r-j*.04*r,y+j*r+i*.04*r) for i,j in((-1,-1),(1,-1),(1,1),(-1,1))])
def prepare(bat):
    global KE;KE=Zone(ESPL,bat,(),2.4);return KE
def beds():return [('bac%d'%i,carre(x,y,1.8)) for i,(x,y,_,_) in enumerate(EST+OUEST)]+[('font',box(-2.9,-194.6,5.7,-186.))]+[('bb%d'%i,box(x-.45,y-1.2,x+.45,y+1.2)) for i,(x,y) in enumerate(BNC)]+[('abri',box(ABR[0]-.2,ABR[1]-5.,ABR[0]+1.3,ABR[1]+5.))]
def arbres(A):
    k=np.array([not ESPL.contains(Point(a[0],a[1])) for a in A]);N=np.zeros((len(EST+OUEST),A.shape[1]));N[:,:5]=[(x,y,KE.un(x,y)+.35,h-.35,r) for x,y,h,r in EST+OUEST];print('esplanade de la cité :',(~k).sum(),'arbres du relevé remplacés par',len(N));return np.r_[A[k],N]
def esplanade(s,INST):
    Z=KE;degage(s,Z);p=Pose(s,Z);J=VG.Lot();g=np.random.default_rng(41);z=lambda x,y,d=.02:Z.un(x,y,d);BO=np.array([.40,.235,.095]);W=16777215.
    # fontaine : deux miroirs d'eau
    for q in(P([(-2.7,-186.1),(-2.9,-194.2),(.6,-194.3),(.9,-186.2)]),P([(2.,-186.3),(1.7,-194.3),(5.2,-194.5),(5.5,-186.4)])):
        zf=z(q.centroid.x,q.centroid.y);p(q.difference(q.buffer(-.36,join_style=2)),PIEG,z=zf+.40,jupe=.7);p(q,FIN((.06,.07,.065)),z=zf+.16,jupe=0);prisme(s,'bassin',np.array(q.buffer(-.355,join_style=2).exterior.coords)[:-1],zf+.14,zf+.33)
    for x,y,h_,r in EST+OUEST: # bacs en traverses de bois
        q=carre(x,y);c=np.array(q.exterior.coords)[:-1];zb=min(z(*v) for v in c);zt=z(x,y)
        for k in range(4):
            a,b=c[k],c[(k+1)%4];u=(b-a)/np.hypot(*(b-a));L=np.hypot(*(b-a));n=np.array([-u[1],u[0]])
            for i in range(3):e=.07 if (i+k)%2 else -.07;J.bloc((a+b)/2+n*.07+u*e,u,L/2,.075,(zt+.02+.17*i) if i else zb-.15,zt+.17*(i+1),tuple(BO*g.uniform(.82,1.12)))
        i_=q.buffer(-.14,join_style=2);p.retire(q);ESP.nappe(s,i_,FIN((.20,.13,.075)),lambda v:np.full(len(v),zt+.43),30.,400.,0);
        for k in range(11): # touffes basses et graminées
            a=k*2.4+g.uniform(0,.6);d=1.25*np.sqrt((k+.8)/11.5);t=g.choice(4);hh=(.16,.30,.20,.26)[t];VG.feuilles((x+d*np.cos(a),y+d*np.sin(a),zt+.43+hh*.8),(1,0),.17,.17,hh,int(26+60*hh),.15,((1.2,1.25,.9),(1.7,1.35,1.3),(1.1,1.2,1.9),(1.45,1.45,.9))[t])
    put=lambda t,x,y,a:INST.setdefault(t,[]).append((x,y,z(x,y),a,1.,1.,1.,W,1))
    for x,y in BNC:put('banc_bois',x,y,-.04)
    for x,y,a in MTS:put('mat_equerre',x,y,(np.pi if x>0 else 0)+a)
    for x,y in((5.4,-124.4),(-7.6,-145.4),(3.2,-168.4),(-10.,-197.2),(4.8,-203.)):put('corbeille_gare',x,y,0)
    # abribus : auvent d'acier sur poteaux, banc, panneau d'information neutre
    x,y=ABR;G_=(.21,.22,.225);zz=z(x,y);u=np.array([-.045,-.999]);n=np.array([.999,-.045]);c=np.array([x,y]);J.bloc(c,u,5.1,1.35,zz+2.62,zz+2.74,(.36,.37,.37));J.bloc(c,u,5.15,1.40,zz+2.74,zz+2.79,G_)
    for t in(-4.7,-1.6,1.6,4.7):J.bloc(c+u*t+n*.95,u,.06,.06,zz-.2,zz+2.62,G_);J.bloc(c+u*t+n*-.1,u,.035,1.2,zz+2.5,zz+2.62,G_)
    for t0,t1 in((-4.7,-1.6),(1.6,4.7)):
        for h_ in(.32,1.15,2.3):J.bloc(c+u*(t0+t1)/2+n*.95,u,(t1-t0)/2,.02,zz+h_-.025,zz+h_+.025,G_)
    J.bloc(c+n*.92,u,1.5,.05,zz+.25,zz+2.45,G_);J.bloc(c+n*.86,u,.62,.02,zz+.65,zz+2.2,(.70,.72,.70));J.bloc(c+n*.55-u*3.1,u,1.2,.2,zz+.43,zz+.48,(.40,.41,.41));[J.bloc(c+n*.6-u*(3.1+e),u,.03,.12,zz,zz+.43,G_) for e in(-.9,.9)];J.bloc(c-n*.6+u*4.9,u,.04,.55,zz+.2,zz+2.35,G_);J.bloc(c-n*.6+u*4.95,u,.02,.48,zz+.35,zz+2.2,(.70,.72,.70))
    p.retire(LineString([(2.5,-171.),(2.5,-171.01)]).buffer(.001));p(ESPL,PVE);J.pose(s,'mobilier');print('esplanade de la cité :',len(EST+OUEST),'bacs,',len(BNC),'bancs,',len(MTS),'mâts')
