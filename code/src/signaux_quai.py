"""Feux, portiques et panneaux du boulevard, devant les portes de la Ligne et Saint-Joseph.
Positions : relèvements sur une série de photos à 360° (Panoramax, août 2025) calée sur les lampadaires de l'orthophoto IGN (voies/cameras_quai.py), erreur attendue de l'ordre de 1 à 2 m ;
portiques et feu du quai recoupés avec le LiDAR ou l'orthophoto. Textes relevés sur photo, lettrage neutre, sans logo. Les feux allumés sont dessinés par la visite (feux.json)."""
import json,os,numpy as np,shapely
import quai_ligne as Q
from bateaux import pt,lot,INO,NO
BR=(.085,.040,.036);BLC=(.80,.80,.78);ROU=(.50,.012,.016);VER=(.004,.20,.085);BLE=(.008,.075,.34);NR=(.012,.012,.014);GP=(.40,.41,.42)
sR=lambda c:[float(12.92*x if x<=.0031308 else 1.055*min(x,1.)**(1/2.4)-.055) for x in c]
class Sig:
    def __init__(g,O,ch,sol,sig):g.J=lot();g.O=O;g.ch=ch;g.sol=sol;g.sig=sig if sig is not None else [];g.F=[];g.n=0
    def ilot(g,s0,s1,e0,e1,h=.14):
        """refuge pour piétons lu sur l'orthophoto : bordure et dessus, le nez arrondi"""
        m=(s0+s1)/2;w=abs(e1-e0)/2;c=(e0+e1)/2;P=[]
        for sg,q in((1,s1-w),(-1,s0+w)):
            for a in np.linspace(-np.pi/2,np.pi/2,7):P.append(pt(q+sg*w*np.cos(a),c+sg*w*np.sin(a))-g.O)
        P=np.array(P);z=np.array([float(g.sol(*p)) for p in P]);n=len(P);k=P.mean(0);I=k+(P-k)*(1-.14/np.maximum(np.hypot(*(P-k).T),.3))[:,None];up=np.c_[P,z+h];dn=np.c_[P,z-.15];ii=np.c_[I,z+h+.004]
        for i in range(n):
            j=(i+1)%n;q=np.array([dn[i],dn[j],up[j],up[i]]);v=np.cross(q[1]-q[0],q[2]-q[0])[:2]@(P[i]+P[j]-2*k);g.J.add(q if v>0 else q[::-1],[[0,1,2],[0,2,3]],(.50,.48,.44))
        for Q_,c_ in((up,(.52,.50,.46)),(ii,(.44,.38,.31))):q=Q_ if np.cross(Q_[1]-Q_[0],Q_[2]-Q_[0])[2]>0 else Q_[::-1];g.J.add(q,[[0,i,i+1] for i in range(1,n-1)],c_)
    def pied(g,s,e,libre=False,d1=1.5):
        """point au sol ; hors de la chaussée du modèle (décalage en travers de 1,5 m au plus)"""
        for d in sorted(np.arange(-d1,d1+.01,.1),key=abs):
            p=pt(s,e+d)-g.O
            if libre or not g.ch.buffer(.25).contains(shapely.Point(p)):break
        else:p=pt(s,e)-g.O;print('sur la chaussée du modèle : s %.1f e %.1f'%(s,e))
        if abs(d)>.05:print('  décalé de %.1f m : s %.1f e %.1f'%(d,s,e))
        return p,float(g.sol(*p))
    def axes(g,s,k):
        """normale (k=+1 : vers l'amont, l'est ; -1 : vers l'aval ; 'f' : vers le fleuve ; 'v' : vers la ville) et droite du lecteur"""
        u=pt(s+.5,-5)-pt(s-.5,-5);u/=np.hypot(*u);v=np.array([-u[1],u[0]]);n={1:u,-1:-u,'f':v,'v':-v}[k];return n,np.array([-n[1],n[0]])
    def plaque(g,c,z,n,r,poly,col,dos=GP,ep=.03,av=0.):
        """panneau plan : poly (droite, haut) autour de (c, z)"""
        g.dern=tuple(col);P=np.array([[*(c+n*av+r*a),z+b] for a,b in poly]);k=np.cross(P[1]-P[0],P[2]-P[0])[:2]@n;m=len(P);F=[[0,i,i+1] for i in range(1,m-1)];g.J.add(P if k>0 else P[::-1],F,col)
        if dos is not None:
            B=P-[*(n*ep),0];g.J.add(B[::-1] if k>0 else B,F,dos)
            for i in range(m):
                q=np.array([P[i],P[(i+1)%m],B[(i+1)%m],B[i]]);w=np.cross(q[1]-q[0],q[2]-q[0]);q=q if w@(q.mean(0)-P.mean(0))>0 else q[::-1];g.J.add(q,[[0,1,2],[0,2,3]],dos)
    rect=staticmethod(lambda w,h:[(-w/2,-h/2),(w/2,-h/2),(w/2,h/2),(-w/2,h/2)])
    disq=staticmethod(lambda r,m=20:[(r*np.cos(a),r*np.sin(a)) for a in np.arange(m)*2*np.pi/m])
    def texte(g,t,c,z,n,r,h,l,col,dx=0.,av=.02,bg=None):
        p=c+n*av+r*dx;g.sig.append(dict(nom=t,g='panneau',p=[float(p[0]),float(p[1]),float(z)],an=float(np.arctan2(n[1],n[0])),l=float(l),h=float(h*1.4),ht=float(h),pol='b',col=[.5,.5,.5],fg=sR(col),bg=sR(bg or g.dern),lu=0.,fond=0))
    def fleche(g,c,z,n,r,h,ang=0.,col=NR,av=.012):
        """flèche pleine ; ang : 0 = vers le bas, 90 = vers la droite du lecteur"""
        a=np.radians(ang);R=np.array([[np.cos(a),-np.sin(a)],[np.sin(a),np.cos(a)]])
        for q in([(-.10,.5),(.10,.5),(.10,-.05),(-.10,-.05)],[(0,-.5),(.34,-.02),(.12,-.08),(-.12,-.08),(-.34,-.02)]):g.plaque(c,z,n,r,[tuple(R@np.array(p)*h) for p in q],col,None,av=av)
    def rond(g,c,z,n,r,t=None,d=.65,av=0.,ht=None):
        g.plaque(c,z,n,r,g.disq(d/2),ROU,av=av);g.plaque(c,z,n,r,g.disq(d/2*.74),BLC,None,av=av+.006)
        if t:g.texte(t,c,z,n,r,ht or d*.34,d*.68,NR,av=av+.02)
    def sens_interdit(g,c,z,n,r,d=.65):g.plaque(c,z,n,r,g.disq(d/2),ROU);g.plaque(c,z,n,r,g.rect(d*.72,d*.17),BLC,None,av=.006)
    def triangle(g,c,z,n,r,d=.8,sym='fleche'):
        T=lambda k:[(-d/2*k,-d*.289*k),(d/2*k,-d*.289*k),(0,d*.577*k)];g.plaque(c,z,n,r,T(1.),ROU);g.plaque(c,z,n,r,T(.74),BLC,None,av=.006)
        if sym=='fleche':g.fleche(c,z-.03*d,n,r,d*.40,180);g.plaque(c,z-.05*d,n,r,g.rect(d*.26,d*.045),NR,None,av=.013)
        else:g.plaque(c,z+.02*d,n,r,g.rect(d*.055,d*.24),NR,None,av=.012);g.plaque(c,z-.17*d,n,r,g.disq(d*.036,8),NR,None,av=.012)
    def mat(g,p,z,h,r=.055,c=BR):g.J.rev(p,[(r*1.7,z),(r*1.7,z+.12),(r,z+.16),(r,z+h),(0,z+h+.02)],8,c);g.n+=1
    def tete(g,p,z,n,r,gr,c=NR):
        """feu tricolore : caisson, visières, trois lentilles ; z : centre de l'orange"""
        q=p+n*.02;g.J.poutre([*q,z-.45],[*q,z+.45],.30,.24,c)
        # la barre verticale prend son repère dans x,y : on double d'une plaque avant exactement orientée
        g.plaque(q,z,n,r,g.rect(.34,.94),c,c,ep=.02,av=.135)
        for i,(dz,co,k) in enumerate(((.30,(.10,.008,.006),'r'),(0.,(.10,.05,.004),'o'),(-.30,(.004,.07,.035),'v'))):
            g.plaque(q,z+dz,n,r,g.disq(.105,14),co,None,av=.142);a=np.linspace(0,np.pi,7);P=[q+n*.14+r*.118*np.cos(t) for t in a];H=[z+dz+.118*np.sin(t) for t in a]
            for j in range(6):
                f=np.array([[*P[j],H[j]],[*P[j+1],H[j+1]],[*(P[j+1]+n*.17),H[j+1]-.01],[*(P[j]+n*.17),H[j]-.01]]);g.J.add(np.r_[f,f[::-1]],[[0,1,2],[0,2,3],[4,5,6],[4,6,7]],c)
            g.lent(q+n*.15,z+dz,n,.098,k,gr)
    def lent(g,p,z,n,ra,k,gr):p=np.asarray(p)+g.O;g.F.append([round(float(p[0]),3),round(float(p[1]),3),round(float(z),3),round(float(np.arctan2(n[1],n[0])),4),ra,k,gr])
    def pieton(g,p,z,n,r,gr):
        q=p+n*.12;g.plaque(q,z,n,r,g.rect(.27,.52),NR,NR,ep=.16,av=.04)
        for dz,k in((.12,'R'),(-.12,'V')):g.plaque(q,z+dz,n,r,g.disq(.09,12),(.05,.01,.008) if k=='R' else (.004,.035,.02),None,av=.047);g.lent(q+n*.055,z+dz,n,.085,k,gr)
        g.plaque(p+n*.075,z-1.25,n,r,g.rect(.14,.22),(.45,.33,.02),NR,ep=.07)
def portique(g,s,em,e1,pan):
    """potence de direction : mât, poutre vers la chaussée, deux ensembles de panneaux lus depuis l'aval"""
    p,z=g.pied(s,em);n,r=g.axes(s,-1);v=g.axes(s,'f')[0];h=5.75;b=p+v*(e1-em);g.J.bloc(p,v,.24,.2,z-.1,z+h+.24,GP);g.J.bloc((p+b)/2+v*.1,v,abs(e1-em)/2,.17,z+h-.24,z+h+.24,GP);g.J.bloc(p,v,.42,.36,z-.1,z+.06,(.35,.35,.34));g.n+=1
    for e,l,bas,L in pan:
        c=p+v*(e-em)+n*.24;y=z+bas
        for t,hh in reversed(L):
            f,co=dict(vert=(VER,BLC),bleu=(BLE,BLC),blanc=(BLC,NR),noir=(NR,BLC),haut=(VER,BLC))[t[0]];m=y+hh/2;g.plaque(c,m,n,r,g.rect(l,hh-.04),BLC,GP,ep=.05);g.plaque(c,m,n,r,g.rect(l-.07,hh-.11),f,None,av=.006);T=t[1:]
            if t[0]=='blanc':g.fleche(c,m,n,r,hh*.62)
            elif t[0]=='haut':
                for q,dx in zip(T,(-.42,.42)):g.plaque(c+r*dx,m,n,r,g.rect(.70,.56),BLC,None,av=.010);g.plaque(c+r*dx,m,n,r,g.rect(.64,.50),BLE,None,av=.014);g.texte(q,c+r*dx,m,n,r,.20,.6,BLC,av=.03)
            else:
                k=len(T);dx=.42 if t[0]=='noir' else 0.;ht=min(.30,hh/(k+.55)*.72)
                for i,q in enumerate(T):g.texte(q,c,m+((k-1)/2-i)*hh/(k+.35),n,r,ht,(l-.2)*(.62 if t[0]=='noir' else .92),co,dx)
                if t[0]=='noir':g.plaque(c+r*(-l*.34),m,n,r,g.rect(.62,hh-.22),VER,None,av=.010);g.texte('P+R',c+r*(-l*.34),m,n,r,.2,.56,BLC,av=.03)
            y+=hh
        yield c,y,n,r,l
def gabarit(g,s,e):
    """portique de limitation : trois disques et lanières rouges et blanches"""
    g.ilot(s-.9,s+.9,e-.55,e+.55,.18);p,z=g.pied(s,e,True);n,r=g.axes(s,-1);v=g.axes(s,'f')[0];h=4.55;L=3.5;g.J.bloc(p,v,.17,.17,z-.1,z+h+.17,BR);g.J.bloc(p+v*L/2,v,L/2,.15,z+h-.17,z+h+.17,BR);g.n+=1
    for i,t in enumerate(('3,5 t','2 m','3,2 m')):g.rond(p+v*(.75+i*1.05)+n*.2,z+h+.05,n,r,t,.85,ht=.21)
    g.J.poutre([*(p+v*.35+n*.02),z+h-.52],[*(p+v*3.3+n*.02),z+h-.52],.05,.05,NR)
    for k in np.linspace(.45,1.65,9):
        for i in range(7):q=p+v*k;g.J.poutre([*q,z+h-.56-i*.27],[*q,z+h-.56-(i+1)*.27],.085,.02,ROU if i%2==0 else BLC)
def place(s,ox,oy,ch,sol,sig=None,sortie=None):
    n0=sum(s.ntri().values());O=np.array([ox,oy],float);ch=shapely.unary_union(ch) if not hasattr(ch,'buffer') else ch;shapely.prepare(ch);g=Sig(O,ch,sol,sig)
    # --- porte de la Ligne
    p,z=g.pied(357.7,-1.55);n,r=g.axes(357.7,1);g.mat(p,z,3.35);g.tete(p+n*.10+r*-.24,z+2.85,n,r,0);g.J.poutre([*p,z+3.1],[*(p-r*.24+n*.1),z+3.1],.04,.04,NR);g.triangle(p+n*.08,z+1.95,n,r,.70);m,q=g.axes(357.7,'v');g.pieton(p+m*.02,z+2.2,m,q,0)
    g.ilot(347.8,353.3,-8.4,-9.7);g.ilot(357.1,361.4,-9.0,-10.4);p,z=g.pied(358.,-9.6,True);z+=.12;g.mat(p,z,3.35);g.tete(p+n*.10,z+2.85,n,r,0);m,q=g.axes(357.9,'f');g.pieton(p,z+2.2,m,q,0)
    p,z=g.pied(351.4,-17.3,False,2.3);g.mat(p,z,2.7);m,q=g.axes(351.4,'f');g.pieton(p,z+2.25,m,q,1);n,r=g.axes(351.4,-1);g.mat(p,z,3.35);g.tete(p+n*.10,z+2.9,n,r,1)
    R=list(portique(g,356.4,-19.,-9.9,[(-12.1,3.0,4.45,[(('haut','2,3 m','3,5 t'),.95),(('vert','TOUTES','DIRECTIONS'),1.3),(('blanc',),1.3)]),(-15.65,2.8,4.2,[(('bleu','A 7'),1.0),(('vert','ORANGE','CARPENTRAS'),1.2),(('noir','Les Italiens','Université'),.75),(('blanc',),.75)])]))
    c,y,n,r,l=R[1];[g.rond(c+r*dx,y+.42,n,r,t,.72,ht=.17) for t,dx in(('3,5 t',.95),('2 m',-.95))]
    p,z=g.pied(357.4,-17.6);n,r=g.axes(357.4,-1);g.mat(p,z,2.95,.05,NR)
    for i,(t,a) in enumerate((('Les Italiens',90),('Les Halles',-90))):
        y=z+2.72-i*.42;g.plaque(p+n*.07,y,n,r,g.rect(1.5,.36),BLC,GP);g.plaque(p+n*.07,y,n,r,g.rect(1.45,.31),(.055,.035,.03),None,av=.006);g.texte(t,p+n*.07,y,n,r,.15,1.0,BLC,.08*(1 if a<0 else -1));g.fleche(p+n*.07+r*(.60 if a>0 else -.60),y,n,r,.2,a,BLC)
    p,z=g.pied(339.4,-20.4);n,r=g.axes(339.4,'f');g.mat(p,z,2.5,.035,GP);g.sens_interdit(p+n*.05,z+2.25,n,r)
    p,z=g.pied(362.4,-21.);n,r=g.axes(362.4,1);g.mat(p,z,2.7,.035,GP);g.triangle(p+n*.05,z+2.3,n,r,.7,'point')
    gabarit(g,420.,-13.6)
    # --- porte Saint-Joseph
    p,z=g.pied(159.3,-1.6,True);n,r=g.axes(159.3,1);g.tete(p+n*.16,z+2.9,n,r,2);m,q=g.axes(159.3,'v');g.pieton(p+m*.05,z+2.2,m,q,2)
    g.ilot(145.5,155.7,-9.0,-11.2);g.ilot(159.2,171.,-7.9,-9.3);p,z=g.pied(160.,-8.6,True);z+=.12;g.mat(p,z,3.35);g.tete(p+n*.10,z+2.85,n,r,2);m,q=g.axes(159.9,'f');g.pieton(p,z+2.2,m,q,2)
    p,z=g.pied(158.,-17.2);n,r=g.axes(158.,-1);g.mat(p,z,3.35);g.tete(p+n*.10,z+2.85,n,r,3);m,q=g.axes(158.,'f');g.pieton(p,z+2.2,m,q,3)
    R=list(portique(g,196.9,-17.,-9.9,[(-11.9,3.0,4.45,[(('vert','TOUTES','DIRECTIONS'),1.2),(('blanc',),1.)]),(-15.0,2.9,4.3,[(('bleu','A 7'),1.0),(('vert','ORANGE','CARPENTRAS'),1.2),(('noir','Les Italiens','Université'),.75),(('blanc',),.75)])]))
    c,y,n,r,l=R[1];[g.rond(c+r*dx,y+.45,n,r,t,.80,ht=.18) for t,dx in(('3,5 t',.95),('2 m',-.95))]
    p,z=g.pied(163.4,-20.4);n,r=g.axes(163.4,'f');g.mat(p,z,3.0,.04,GP);g.plaque(p+n*.06,z+2.7,n,r,g.rect(1.05,.5),BLC);g.plaque(p+n*.06+r*.32,z+2.7,n,r,g.rect(.34,.36),BLE,None,av=.006);[g.texte(t,p+n*.06,z+2.80-i*.17,n,r,.10,.58,NR,-.18,bg=BLC) for i,t in enumerate(('ZONE DE','RENCONTRE'))];g.plaque(p+n*.06,z+1.62,n,r,g.rect(1.0,1.15),BLC);[g.plaque(p+n*.06,z+2.05-i*.16,n,r,g.rect(.7-.12*(i%2),.035),GP,None,av=.006) for i in range(4)];[g.rond(p+n*.066+r*dx,z+1.28,n,r,None,.24) for dx in(-.2,.2)]
    # --- arrêt de bus, limitation de vitesse, baignade
    p,z=g.pied(102.7,-.62,True);g.n+=1;g.J.rev(p,[(.05,z),(.05,z+2.85),(0,z+2.9)],8,GP)
    for k in(1,-1):
        n,r=g.axes(102.7,k);c=p+n*.06
        for w,h,y,co,av in((.82,1.95,1.72,(.55,.36,.05),0.),(.76,.55,2.38,(.012,.045,.16),.004),(.76,1.27,1.45,BLC,.004),(.76,.10,.79,(.012,.045,.16),.004)):g.plaque(c,z+y,n,r,g.rect(w,h),co,co if av==0 else None,av=av)
        g.texte('Aubanel',c,z+2.36,n,r,.17,.66,BLC);[(g.texte(t,c,z+1.83-i*.2,n,r,.095,.66,(.02,.03,.08),bg=BLC),g.plaque(c,z+1.72-i*.2,n,r,g.rect(.7,.008),GP,None,av=.01)) for i,t in enumerate(("Porte de l'Oulle",'Barthelasse'))]
        for t,co,dx in(('8',(.35,.02,.02),-.22),('23',(.12,.10,.35),.06)):g.plaque(c+r*dx,z+1.0,n,r,g.rect(.2,.2),co,None,av=.01);g.texte(t,c+r*dx,z+1.0,n,r,.13,.18,BLC,av=.026)
    p,z=g.pied(425.6,.55,True);n,r=g.axes(425.6,1);g.mat(p,z,3.0,.05,BR);c=p+n*.07;g.plaque(c,z+2.45,n,r,g.rect(.98,1.1),(.06,.045,.07));g.plaque(c,z+2.45,n,r,g.rect(.92,1.04),BLC,None,av=.006);[g.texte(t,c,z+2.84-i*.15,n,r,.12,.84,NR) for i,t in enumerate(('BAIGNADE','INTERDITE'))]
    g.rond(c,z+2.33,n,r,None,.44,.01);[g.plaque(c,z+2.33-i*.045,n,r,g.rect(.22,.014),NR,None,av=.022) for i in range(3)];g.plaque(c,z+2.33,n,r,[(-.155,.125),(-.125,.155),(.155,-.125),(.125,-.155)],ROU,None,av=.024)
    g.J.pose(s,'mobilier')
    if sortie:json.dump(g.F,open(sortie,'w'));print('lentilles',len(g.F))
    print('signaux du quai : %d supports, %d triangles'%(g.n,sum(s.ntri().values())-n0))
def limite(s,ox,oy,ch,sol,sig=None):
    """panneau de vitesse sur le lampadaire de l'abscisse 83,4 (secteur du centre)"""
    g=Sig(np.array([ox,oy],float),ch,sol,sig);p,z=g.pied(83.4,-1.55,True);n,r=g.axes(83.4,1);g.rond(p+n*.12,z+2.6,n,r,'50',.65,ht=.26);g.J.pose(s,'mobilier')
