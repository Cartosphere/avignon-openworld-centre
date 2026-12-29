"""Monuments du square Agricol-Perdiguier : piédestaux et inscriptions d'après photos (Panoramax), figures sculptées par bustes.py (résultat gardé dans data/sculpt)."""
import os,numpy as np,shapely
from shapely.geometry import Polygon
from shapely.ops import unary_union
from prim import *
import bustes as BU
D='data/sculpt'
def figure(n):
    p=f'{D}/{n}.npz'
    if not os.path.exists(p) or os.path.getmtime(p)<max(os.path.getmtime('src/bustes.py'),os.path.getmtime('src/sculpte.py')):
        os.makedirs(D,exist_ok=True);f,k=BU.FIG[n];v,t,N,a=f().maille(k,.7);np.savez(p,v=v,f=t,n=N,a=a)
    q=np.load(p);return q['v'],q['f'],q['a']
def rep(u):u=np.asarray(u,float);u=u/np.hypot(*u);return u,np.array([-u[1],u[0]])
def pose(s,n,c,u,z,e=1.,t=(.80,.765,.69),mat='statue'):
    """n : figure ; u : direction du regard ; z : altitude de sa base ; teinte × creux de la sculpture"""
    V,F,A=figure(n);u,v=rep(u);c=np.asarray(c,float);P=np.c_[c+(V[:,2:3]*u+V[:,:1]*v)*e,z+V[:,1]*e];s.add(mat,P,F,None,np.array(t)[None]*(.42+.58*A[:,None]))
class Socle:
    """bloc de pierre lisse d'axe u (face principale tournée vers u)"""
    def __init__(o,s,c,u,z,t):o.s=s;o.c=np.asarray(c,float);o.u,o.v=rep(u);o.z=z;o.t=np.array(t)
    def P(o,x,y,h):return np.r_[o.c+o.u*y+o.v*x,o.z+h]
    def add(o,V,F,k=1.,mat='statue'):V=np.asarray(V,float);k=np.broadcast_to(k,len(V));o.s.add(mat,V,F,None,o.t[None]*k[:,None])
    def quad(o,p,k=1.):o.add(np.array(p),[[0,1,2],[0,2,3]],k)
    def profil(o,pr,ax=1.,ay=1.,dx=0.,dy=0.,chanfrein=.0):
        """tronc à section rectangulaire : pr=[(demi-largeur,h)…] ; arêtes vives, faces séparées ; creux assombris"""
        for (r0,h0),(r1,h1) in zip(pr[:-1],pr[1:]):
            for i in range(4):
                a,b=[((1,-1),(1,1),(-1,1),(-1,-1))[(i+j)%4] for j in(0,1)];q=lambda s_,r,h:o.P(dx+s_[1]*(r+(ay-1)) if 0 else dx+s_[1]*r*ay,dy+s_[0]*r*ax,h)
                if abs(h1-h0)<1e-6 and abs(r1-r0)<1e-6:continue
                p=[q(a,r0,h0),q(b,r0,h0),q(b,r1,h1),q(a,r1,h1)];o.quad(p,(.93 if r1>r0 else 1.))
        r,h=pr[-1];o.quad([o.P(dx+y*r*ay,dy+x*r*ax,h) for x,y in((1,-1),(1,1),(-1,1),(-1,-1))])
    def texte(o,L,y,h,H,face=0,k=.42,font='serif',ital=False,gras=False,pas=1.45,penche=0.,ref=None):
        """lignes gravées : lettres sombres affleurantes ; y : avancée de la face, h : haut du texte, H : hauteur des capitales (ou liste)"""
        from matplotlib.textpath import TextPath;from matplotlib.font_manager import FontProperties
        import mapbox_earcut as EC
        fp=FontProperties(family=font,style='italic' if ital else 'normal',weight='bold' if gras else 'normal');H=[H]*len(L) if np.ndim(H)==0 else H
        for t,e in zip(L,H):
            h-=e
            if t.strip():
                tp=TextPath((0,0),t,size=100,prop=fp);tp.simplify_threshold=.4;po=[np.array(q) for q in tp.to_polygons() if len(q)>3];g=Polygon()
                for q in po:g=g.symmetric_difference(Polygon(q).buffer(0))
                f=e/72.;x0,_,x1,_=g.bounds;V=[];F=[];n=0
                for p in shapely.get_parts(g.simplify(.9)):
                    if p.area<2:continue
                    A=[np.array(r.coords)[:-1] for r in [p.exterior,*p.interiors]];W=np.concatenate(A);T=EC.triangulate_float64(W,np.cumsum([len(a) for a in A]).astype('u4')).reshape(-1,3)
                    for w in T:
                        q=W[w]
                        if np.cross(q[1]-q[0],q[2]-q[0])<0:q=q[::-1]
                        V+=list(q);F.append([n,n+1,n+2]);n+=3
                X=np.array(V);a=(X[:,0]-(x0+x1)/2)*f;b=h+X[:,1]*f;Y=y+.0022-penche*(b-(ref or 0))
                R=(o.u,o.v) if face==0 else (o.v,-o.u) if face==1 else (-o.v,o.u);o.add(np.c_[o.c+R[0]*Y[:,None]+R[1]*a[:,None],o.z+b],F,k)
            h-=e*(pas-1)*1.6
B2=(.79,.755,.68);BL=(.84,.815,.755);GR=(.60,.575,.51)
def aubanel(s,c,u,z):
    o=Socle(s,c,u,z,GR);o.profil([(.47,-.25),(.47,.50),(.45,.53),(.31,.60)]);o.profil([(.32,.60),(.32,.66),(.30,.70),(.265,.79)]);o.t=np.array((.66,.63,.55));o.profil([(.255,.79),(.245,1.93),(.24,1.95)]);o.texte(['THÉODORE AUBANEL','POÈTE PROVENÇAL','1829 - 1886'],.248,1.78,[.036,.033,.033],font='sans-serif',pas=1.7,penche=.009,ref=1.78)
    o.t=np.array(BL);o.profil([(.175,1.95),(.175,2.045),(.17,2.05)],ax=.8);pose(s,'aubanel',o.c+o.u*.02,u,z+2.05+.455,1.,BL)
def roumanille(s,c,u,z):
    o=Socle(s,c,u,z,B2);o.profil([(1.18,-.2),(1.18,.16),(1.13,.18),(1.13,.215),(1.10,.23),(.86,.42),(.68,.545),(.58,.60),(.52,.63)],ax=.86);o.profil([(.50,.63),(.50,.68),(.455,.70)],ax=.86)
    pr=[(.455,.70),(.415,.78),(.385,.90),(.368,1.05),(.360,1.30),(.362,1.98)];o.profil(pr,ax=.86);o.profil([(.362,1.98),(.40,2.0),(.40,2.03),(.43,2.05),(.43,2.24),(.46,2.255),(.485,2.29),(.485,2.33),(.44,2.35)],ax=.86)
    for i in range(22):y=-.36+.72*(i+.5)/22;o.quad([o.P(y-.009,.371,2.028),o.P(y+.009,.371,2.028),o.P(y+.009,.371,2.047),o.P(y-.009,.371,2.047)],.5) if 0 else None
    o.profil([(.44,2.35),(.36,2.41),(.29,2.50),(.265,2.58),(.265,2.60),(.29,2.61),(.29,2.68),(.27,2.70)],ax=.9)
    for i in range(9): # cannelures de l'amortissement
        x=-.2+.4*i/8;p=[o.P(x*1.18-.011,.9*.345+.012,2.425),o.P(x*1.18+.011,.9*.345+.012,2.425),o.P(x+.009,.9*.268+.012,2.575),o.P(x-.009,.9*.268+.012,2.575)];o.quad(p,.55)
    o.texte(['LI SOVNJARELLO'],.43*.86,2.185,.055,pas=1.,gras=True,k=.6)
    o.texte(['A LA MEMORI','DÓV FELIBRE CAPOVLIÉ','JÓVSÈ ROVMANILLE','AVÈN AVBOVRA','AQVESTO MOVNT-JOIO','PER SOVSCRIPCIOVN','POVPVLARI','EME L’AJVDO','DE M. LOV MENISTRE','DE L’ESTRVCIOVN PVBLICO','E A L’AFLAT','DE LA VILO D’AVIGNOVN','1894'],.362*.86+.0005,1.90,[.028,.028,.034]+[.027]*10,pas=1.66)
    # volutes et chutes de feuillage sur les côtés
    import bustes
    p='volute';V,F,A=figure(p)
    for sg in(-1,1):X=V.copy();X[:,0]*=sg;f=F if sg>0 else F[:,::-1];s.add('statue',np.c_[o.c+o.u*X[:,2:3]+o.v*(X[:,:1]+sg*.36),z+1.05+X[:,1]],f,None,o.t[None]*(.42+.58*A[:,None]))
    o.t=np.array(BL);o.profil([(.135,2.70),(.125,2.72),(.125,2.80)],ax=.9);pose(s,'roumanille',o.c+o.u*.02,u,z+2.80+.45,1.,BL)
def perdiguier(s,c,u,z):
    o=Socle(s,c,u,z,(.56,.545,.50));o.profil([(1.32,-.25),(1.32,.10),(1.28,.10),(1.28,.30),(1.25,.32)],ax=.9);o.profil([(1.03,.32),(1.03,.37),(.98,.385),(.74,.56)],ax=.9);o.profil([(.66,.56),(.66,.76),(.64,.78)],ax=.75,dy=.02)
    o.t=np.array(B2);e=-.22;d=-.22;o.profil([(.31,.78),(.31,.88),(.27,.90),(.29,.93),(.25,1.0)],ax=.9,dx=d,dy=e);o.profil([(.245,1.0),(.225,2.30)],ax=.9,dx=d,dy=e);o.profil([(.225,2.30),(.25,2.32),(.27,2.36),(.27,2.39),(.22,2.41),(.17,2.44),(.155,2.50)],ax=.9,dx=d,dy=e)
    q=Socle(s,o.c+o.v*d+o.u*e,u,z,B2);q.texte(['Agricol','Perdiguier','Avignonnais','la Vertu','1805. 1875'],.2235*.9-.001,2.18,[.060,.060,.045,.045,.040],ital=True,pas=1.62,penche=-.0,ref=2.18)
    pose(s,'perdiguier',q.c+q.u*.02,u,z+2.50+.485,1.,B2);pose(s,'compagnon',o.c+o.v*.17+o.u*.16,u,z+.83,.93,(.70,.675,.61))
    q.texte(['Pacificateur','du','Compagnonnage'],.225+.001,1.62,.043,face=2,ital=True,pas=1.7)
    for a,b in(((-.10,2.12),(0,1.78)),((.10,2.12),(0,1.78)),((-.11,1.92),(.11,1.92)),((-.11,1.92),(0,2.14)),((.11,1.92),(0,2.14))): # compas et équerre
        a,b=np.array(a),np.array(b);d=(b-a)/np.hypot(*(b-a));n=np.array([-d[1],d[0]])*.009;q.quad([np.r_[q.c-q.v*.229+q.u*w[0],z+w[1]] for w in(a-n,b-n,b+n,a+n)],.62)
    # plaques commémoratives, muettes
    for x,y,h,a,b,k in((-.42,.505,.66,.24,.085,(.72,.71,.68)),(.12,.52,.67,.28,.085,(.66,.56,.30))):o.t=np.array(k);o.quad([o.P(x-a,y,h-b),o.P(x+a,y,h-b),o.P(x+a,y,h+b),o.P(x-a,y,h+b)])
def requien(s,c,u,z,T):
    """buste de bronze sur un coffre bas"""
    o=Socle(s,c,u,z,(.52,.49,.42));o.profil([(.36,-.2),(.36,.86),(.38,.87),(.38,.93),(.35,.94)],ax=.8);n=len(s.m.get('statue',[]));pose(s,'requien',c,u,z+.94+.555,1.,(.075,.078,.075),'bronze');o.t=np.array((.30,.29,.26));o.texte(['ESPRIT REQVIEN'],.0625,.94+.072,.028,pas=1.,k=1.)
def statue(s,n,c,u,z,hp=1.15,t=B2):
    """pilier carré tout simple, plinthe et tablette à peine saillantes (photos Fotoshi)"""
    o=Socle(s,c,u,z,np.array(t)*.93);o.profil([(.300,-.2),(.300,.20),(.275,.215),(.275,hp-.11),(.290,hp-.105),(.290,hp)]);pose(s,n,c,u,z+hp+.05,.98,t)
def heros(s,c,u,z):
    """pilier blanc gravé des noms, tête de bronze (photo Fotoshi)"""
    o=Socle(s,c,u,z,(.84,.82,.77));o.profil([(.20,-.2),(.20,1.42),(.195,1.425)]);R=(.33,.10,.09);o.t=np.array(R)
    L=['Celestino ALFONSO','Espagnol','Olga BANCIC','Roumaine','Joseph BOCZOV','Roumain','Georges CLOAREC','Français','Rino DELLA NEGRA','Italien','Thomas ELEK','Hongrois','Maurice FINGERCWAJG','Polonais','Spartaco FONTANO','Italien','Emeric GLASZ','Hongrois','Jonas GEDULDIG','Polonais','Léon GOLDBERG','Polonais','','MORTS POUR','LA FRANCE']
    o.texte(L,.199,1.37,[.0205 if i%2==0 else .017 for i in range(22)]+[.02,.022,.022],pas=1.72,k=1.);o.texte(['HÉROS','DE LA','RÉSISTANCE'],.199,1.20,.034,face=1,pas=2.,k=1.);pose(s,'heros',c,u,z+1.42+.283,1.08,(.115,.085,.058),'bronze')
def khatchkar(s,c,u,z):
    o=Socle(s,c,u,z,(.72,.69,.62));o.profil([(1.12,-.2),(1.12,.34),(1.10,.36)],ax=.62);o.t=np.array((.115,.135,.125));o.quad([o.P(x*.92,y,.372) for x,y in((-1,.66),(1,.66),(1,.30),(-1,.30))]);pose(s,'khatchkar',o.c-o.u*.08,u,z+.36,1.,(.86,.80,.68))
def sculpture_noire(s,c,z,t=(.020,.022,.026)):
    """grande lame et deux pattes griffues en tôle noire (photos Fotoshi) ; plan est-ouest, vue du sud"""
    import triangle as tr
    t=np.array(t);k=3.9/328;X=lambda x,y,e=0.:np.array([c[0]+(x-285)*k,c[1]+e,z+(384-y)*k])
    q=[(310,55),(303,100),(293,160),(284,205),(281,232),(272,236),(266,240),(264,234),(256,231),(247,234),(240,242),(236,254),(238,264),(246,266),(254,261),(264,263),(276,270),(288,282),(296,298),(301,318),(304,345),(304,368),(300,378),(298,384),(325,384),(322,378),(314,374),(312,350),(312,250),(311,120)];n=len(q);f=tr.triangulate(dict(vertices=np.array(q,float),segments=[(i,(i+1)%n) for i in range(n)]),'p');v,g=f['vertices'][:,:2],f['triangles']
    for e in(-1,1):V=np.array([X(*p,e*.014) for p in v]);w=np.cross(V[g][:,1]-V[g][:,0],V[g][:,2]-V[g][:,0])[:,1]*e;h=np.where((w>0)[:,None],g,g[:,::-1]);s.add('bronze',V,h,None,np.repeat(t[None],len(V),0))
    for i in range(n):a,b=q[i],q[(i+1)%n];V=np.array([X(*a,-.014),X(*b,-.014),X(*b,.014),X(*a,.014)]);s.add('bronze',np.r_[V,V],[[0,1,2],[0,2,3],[6,5,4],[7,6,4]],None,np.repeat(t[None]*1.6,8,0))
    r=np.array([(276+r_*np.cos(a),247+r_*np.sin(a)) for a,r_ in zip(np.linspace(-2.6,3.4,22),np.linspace(15,4,22))]) # volute
    def bande(L,l,ep=.012):
        L=np.array(L);T=np.gradient(L,axis=0);T/=np.linalg.norm(T,axis=1,keepdims=True);l=np.broadcast_to(l,len(L));N=np.cross(T,[0,0,1.]);N/=np.linalg.norm(N,axis=1,keepdims=True).clip(1e-6);M=np.cross(N,T);C=[L+N*l[:,None]*a+M*ep*b for a,b in((-1,-1),(1,-1),(1,1),(-1,1))]
        for i in range(4):
            A,B=C[i],C[(i+1)%4];V=np.r_[A,B];m=len(L);j=np.arange(m-1);F=np.r_[np.c_[j,j+1,j+1+m],np.c_[j,j+1+m,j+m]];s.add('bronze',np.r_[V,V],np.r_[F,F[:,::-1]+2*m],None,np.repeat(t[None]*(1.3 if i%2 else 1.),4*m,0))
    sm=lambda P,n=14:np.array([np.interp(np.linspace(0,1,n),np.linspace(0,1,len(P)),np.array(P)[:,i]) for i in range(3)]).T
    for A,sg in(([X(241,256),X(228,285,-.10),X(214,325,-.45),X(209,352,-.75),X(204,374,-.95)],-1),([X(256,258),X(259,290,.15),X(263,325,.45),X(265,352,.62),X(266,366,.70)],1)):
        A=[np.array(p) for p in A];A[-1][2]=z+.17;A[-2][2]=z+.42;bande(sm(A),.055);p=A[-1]
        for e in(-1.5,-.5,.5,1.5):bande([p+[e*.03,0,0],p+[e*.075-.06,-.10*abs(sg),.02 if 0 else -.03],p+[e*.10-.10,-.22,-.10],p+[e*.115-.12,-.33,-.165]],.024)
