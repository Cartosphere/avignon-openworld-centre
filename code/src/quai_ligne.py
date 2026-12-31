"""Quai de la Ligne : mur entre le boulevard et le quai bas, margelle au ras du Rhône, deux escaliers doubles, garde-corps.
Tracé et hauteurs : LiDAR HD (IGN), relevés par voies/lignes_quai.py dans loin/quai.json. Garde-corps et parements : aspect d'après des photos Panoramax, consultées et non reproduites.
Partagé par les secteurs du centre (x < 350) et de la Ligne. e : écart au mur, positif vers le fleuve."""
import json,os,numpy as np,shapely
from shapely.geometry import LineString,Polygon
from shapely.ops import unary_union
from scipy.ndimage import gaussian_filter1d as gf
_q=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','loin','quai.json')))
M=np.array(_q['M']);E=np.array(_q['E']);ZH=np.array(_q['zh']);ZB=np.array(_q['zb']);BORD=gf(np.array(_q['bord'],float),2.)
BORD[M[:,0]<630]=1.
BORD[M[:,0]>632]=np.minimum(BORD[M[:,0]>632],np.clip(1-(M[M[:,0]>632][:,0]-632)/6,0,1))
D=np.r_[0,np.cumsum(np.hypot(*np.diff(M,axis=0).T))];L=D[-1]
_t=np.gradient(M,D,axis=0);_t/=np.hypot(*_t.T)[:,None];NO=np.c_[-_t[:,1],_t[:,0]];LE=np.einsum('ij,ij->i',E-M,NO)   # largeur du quai bas
FIN=np.clip(np.minimum(D,L-D)/5,0,1);AXE=LineString(M);ZW=16.07;XC=350.
COUL=dict(mur=(.66,.61,.52),marg=(.80,.75,.65),fer=(.115,.045,.035))
# escaliers doubles : bas de la volée ouest, palier, bas de la volée est (abscisse x)
ESC=[(390.2,394.6,397.6,401.7),(599.9,603.,605.9,609.)];EL=1.72
i_=lambda s,a:np.interp(s,D,a)
def P(s,e):
    """abscisse et écart -> plan (repère centre)"""
    s=np.atleast_1d(np.asarray(s,float));n=np.c_[i_(s,NO[:,0]),i_(s,NO[:,1])];return np.c_[i_(s,M[:,0]),i_(s,M[:,1])]+n*np.broadcast_to(np.asarray(e,float),s.shape)[:,None]
def se(p):
    q=shapely.points(p);s=shapely.line_locate_point(AXE,q);c=P(s,0);n=P(s,1)-c;return s,np.einsum('ij,ij->i',p-c,n)
def bande(a,b,s0=0.,s1=None,pas=2.):
    """polygone entre deux écarts (nombres ou fonctions de l'abscisse)"""
    s=np.linspace(s0,L if s1 is None else s1,int((L if s1 is None else s1-s0)/pas)+2);f=lambda x:x(s) if callable(x) else x
    return Polygon(np.r_[P(s,f(a)),P(s,f(b))[::-1]]).buffer(0)
sx=lambda x:float(np.interp(x,M[:,0],D))
le=lambda s:i_(s,LE)
def terrain(T,ox,oy):
    """remplace le talus du relevé par deux plateaux francs, de part et d'autre du mur, et un bord net sur l'eau"""
    from verger import triangles
    if T.get('quai'):return T
    O=np.array([ox,oy]);v=T['v'].astype(float).copy();v[:,:2]+=O;f=np.asarray(T['f']);v0=v.copy()
    ZO=dict(a=bande(-.05,0.),b=bande(0.,le),c=bande(le,lambda s:le(s)+.3),d=bande(lambda s:le(s)+.3,lambda s:le(s)+5.));U=unary_union(list(ZO.values()));shapely.prepare(U)
    def zone(p,z,k):
        s,e=se(p);w=i_(s,FIN);kb=i_(s,BORD);h,b,l=i_(s,ZH),i_(s,ZB),le(s);fo=15.2
        if k=='h':t=h;w=w*np.clip((7-np.abs(e))/3.5,0,1)*(e<.02)
        elif k=='a':t=h+(b-h)*np.clip((e+.05)/.05,0,1)-.02 # 2 cm d'écart : les normales du plat ne se mêlent pas à celles du mur
        elif k=='b':t=b;w=w*(kb+(1-kb)*np.clip((l-1-e)/3,0,1))
        elif k=='c':t=b+(fo-b)*np.clip((e-l)/.3,0,1)-.02;w=w*kb
        else:t=np.full(len(e),fo);w=w*kb
        return z*(1-w)+t*w
    hh=bande(-7.,-.05).buffer(.001);k=shapely.contains_xy(hh,v[:,0],v[:,1]);v[k,2]=zone(v[k,:2],v[k,2],'h')
    t3=shapely.polygons(v[f][:,:,:2]);tou=shapely.intersects(U,t3);nv,nf,n=[v],[f[~tou]],len(v)
    for t in np.where(tou)[0]:
        c=v0[f[t]];co=np.linalg.lstsq(np.c_[c[:,:2]-c[0,:2],np.ones(3)],c[:,2],rcond=None)[0];pl=lambda p:np.clip(np.c_[p-c[0,:2],np.ones(len(p))]@co,c[:,2].min(),c[:,2].max())
        for g,kk in [(t3[t].difference(U),'h')]+[(t3[t].intersection(z),q) for q,z in ZO.items() if z.intersects(t3[t])]:
            for A in triangles(shapely.get_parts(g)):
                a2=(A[1,0]-A[0,0])*(A[2,1]-A[0,1])-(A[1,1]-A[0,1])*(A[2,0]-A[0,0])
                if abs(a2)<2e-5:continue
                A=A if a2>0 else A[::-1];nv.append(np.c_[A,zone(A,pl(A),kk)]);nf.append(np.arange(n,n+3)[None]);n+=3
    V,F=np.concatenate(nv),np.concatenate(nf);us=np.unique(F);mp=np.full(len(V),-1);mp[us]=np.arange(len(us));V=V[us];V[:,:2]-=O;T=dict(T);T['v'],T['f'],T['quai']=V.astype(T['v'].dtype),mp[F].astype(f.dtype),True
    print('quai de la Ligne : %d facettes recoupées'%tou.sum());return T
def promenade(ox,oy,ch):
    """trottoir du boulevard, de la chaussée au mur (repère du secteur)"""
    k=sx(346.5);g=shapely.affinity.translate(bande(-6.,-.55,3.,k) if ox==0 else bande(-6.,-.55,k,L-3.),-ox,-oy).difference(ch).buffer(-.3).buffer(.3);return unary_union([h.simplify(.12) for h in shapely.get_parts(g) if h.area>3])
def _dans(s,o):
    """le tronçon appartient-il au secteur ?"""
    x=float(i_(s,M[:,0]));return x<XC if o[0]==0 else x>=XC
def place(s,ox,oy,leger=False):
    try:import lot as VG
    except ImportError:import verger as VG
    O=np.array([ox,oy]);J=VG.Lot();S=np.unique(np.r_[np.arange(0,L,2.),L,sx(XC),*[[sx(x) for x in e] for e in ESC]]);S=S[np.r_[True,np.diff(S)>.05]];p=lambda s_,e,z:[*(P(s_,e)[0]-O),z];ax=lambda s_:(lambda d:d/np.hypot(*d))(P(s_+.3,0)[0]-P(s_-.3,0)[0])
    def quad(Q,vers,c,m='taille',uv=None):
        Q=np.asarray(Q,float);n=np.cross(Q[1]-Q[0],Q[2]-Q[0]);o=n@np.asarray(vers,float)>0;s.quad(m,Q if o else Q[::-1],None if uv is None else (uv if o else uv[::-1]),np.repeat([tuple(c)],4,0))
    zh,zb=lambda q:float(i_(q,ZH)),lambda q:float(i_(q,ZB));pal=[(sx(e[1]),sx(e[2])) for e in ESC];n0=sum(s.ntri().values())
    h_=lambda q:max(0.,zh(q)-zb(q))
    for a,b in zip(S[:-1],S[1:]):
        m=(a+b)/2
        if not _dans(m,O):continue
        n=np.r_[P(m,1)[0]-P(m,0)[0],0];l0,l1=float(le(a)),float(le(b))
        if h_(m)>.4 or i_(m,FIN)>.99:
            uv=np.array([[a,zb(a)-.4],[b,zb(b)-.4],[b,zh(b)],[a,zh(a)]])/2.2;quad([p(a,.05,zb(a)-.4),p(b,.05,zb(b)-.4),p(b,.05,zh(b)),p(a,.05,zh(a))],n,COUL['mur'],uv=uv)
        if not any(u-.01<=m<=w+.01 for u,w in pal): # couronnement et garde-corps
            c=COUL['marg'];za,zb_=zh(a)+.17,zh(b)+.17
            quad([p(a,-.52,za),p(b,-.52,zb_),p(b,.12,zb_),p(a,.12,za)],(0,0,1),c);quad([p(a,-.52,za-.4),p(b,-.52,zb_-.4),p(b,-.52,zb_),p(a,-.52,za)],-n,np.array(c)*.9);quad([p(a,.12,za-.26),p(b,.12,zb_-.26),p(b,.12,zb_),p(a,.12,za)],n,np.array(c)*.95);quad([p(a,.05,za-.26),p(b,.05,zb_-.26),p(b,.12,zb_-.26),p(a,.12,za-.26)],(0,0,-1),np.array(c)*.6)
            for u in(a,b): # abouts
                if any(abs(u-w)<.02 for q in pal for w in q) or u in(0.,L):quad([p(u,-.52,zh(u)-.2),p(u,.12,zh(u)-.2),p(u,.12,zh(u)+.17),p(u,-.52,zh(u)+.17)],[*(ax(u)*(1 if u==b else -1)),0],np.array(c)*.9)
            for hh,ep in((.98,.055),(.52,.04)):J.poutre(p(a,-.2,za+hh),p(b,-.2,zb_+hh),ep,ep,COUL['fer'])
            for u in((a,) if b-a>1.2 or leger else (a,)):J.poutre(p(u,-.2,zh(u)+.12),p(u,-.2,zh(u)+1.22),.06,.06,COUL['fer'])
        kb=float(i_(m,BORD))
        if kb>.5: # margelle au ras du quai et parement plongeant dans l'eau
            c=np.array(COUL['marg'])*.94;g=.03;quad([p(a,l0-.45,zb(a)+g),p(b,l1-.45,zb(b)+g),p(b,l1+.34,zb(b)+g),p(a,l0+.34,zb(a)+g)],(0,0,1),c);uv=np.array([[a,15.],[b,15.],[b,zb(b)],[a,zb(a)]])/2.2
            quad([p(a,l0+.34,15.),p(b,l1+.34,15.),p(b,l1+.34,zb(b)+g),p(a,l0+.34,zb(a)+g)],n,np.array(COUL['mur'])*.86,uv=uv)
        Q=[p(a,l0+.2,ZW-.012),p(b,l1+.2,ZW-.012),p(b,l1+4.8,ZW-.012),p(a,l0+4.8,ZW-.012)]
        if kb>.3:s.quad('eau',np.array(Q),np.array(Q)[:,:2]/20.,None)
    # escaliers doubles
    for (x0,x1,x2,x3),(p0,p1) in zip(ESC,pal):
        if not _dans((p0+p1)/2,O):continue
        zt=zh((p0+p1)/2);cp=np.array(COUL['marg'])*.92;vert=np.array(COUL['mur'])*.95
        def pave(a,b,e0,e1,z1,c):
            z0=zb((a+b)/2)-.2;m=(a+b)/2;n=np.r_[P(m,1)[0]-P(m,0)[0],0];t=np.r_[ax(m),0]
            quad([p(a,e0,z1),p(b,e0,z1),p(b,e1,z1),p(a,e1,z1)],(0,0,1),c);quad([p(a,e1,z0),p(b,e1,z0),p(b,e1,z1),p(a,e1,z1)],n,vert)
            for u,sg in((a,-1),(b,1)):quad([p(u,e0,z0),p(u,e1,z0),p(u,e1,z1),p(u,e0,z1)],t*sg,np.array(c)*.82)
        pave(p0,p1,-.55,EL,zt+.015,cp);ra=EL-.12;mn=[]
        for a,b in((p0,sx(x0)),(p1,sx(x3))): # a : haut, b : bas
            H=zt-zb(b);n=max(2,int(round(H/.17)));u=np.linspace(a,b,n)
            for k in range(n-1):pave(min(u[k],u[k+1]),max(u[k],u[k+1]),.0,EL,zt-H*(k+1)/n,cp)
            q0,q1=p(a,ra,zt),p(u[-1],ra,zb(b)+H/n)
            for hh,ep in((.95,.055),(.5,.04)):J.poutre([*q0[:2],q0[2]+hh],[*q1[:2],q1[2]+hh],ep,ep,COUL['fer'])
            for t in np.linspace(0,1,4):c_=np.array(q0)*(1-t)+np.array(q1)*t;J.poutre([*c_[:2],c_[2]-.1],[*c_[:2],c_[2]+.98],.055,.055,COUL['fer'])
            mn.append(q0)
        for hh,ep in((.95,.055),(.5,.04)):J.poutre([*mn[0][:2],zt+hh],[*mn[1][:2],zt+hh],ep,ep,COUL['fer'])
        print('escalier du quai : %.2f m, %d marches'%(H,n))
    J.pose(s,'mobilier');print('quai de la Ligne : %d triangles'%(sum(s.ntri().values())-n0))
def _pt(s,e):
    from bateaux import pt
    return pt(s,e)
def lampes(I,ox,oy,ch):
    """lampadaires à crosse du quai, pied lu sur l'orthophoto IGN par voies/lampes_ortho.py ; ramenés au bord du trottoir quand la chaussée du modèle les recouvre"""
    f=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','loin','lampes_quai.json')
    if not os.path.exists(f):return I
    n=0;O=np.array([ox,oy]);shapely.prepare(ch)
    for q in json.load(open(f)):
        if (P(q['s'],0)[0][0]>=XC)!=(ox!=0):continue
        e=q['e']
        while e<-.9 and ch.buffer(.3).contains(shapely.Point(_pt(q['s'],e)-O)):e+=.05
        p=_pt(q['s'],e)-O;d=P(q['s'],-1)[0]-P(q['s'],0)[0];I.setdefault('mat_quai',[]).append((float(p[0]),float(p[1]),float(i_(q['s'],ZH)),float(np.arctan2(d[1],d[0])),1.,1.,1.,16777215.,0));n+=1
    print('lampadaires du quai',n);return I
def hors(I,ox,oy):
    """aucun objet sur le couronnement, les escaliers ni au-delà du bord"""
    k0=0;R={};Z=unary_union([bande(-.7,.5)]+[bande(-1.,2.2,sx(e[0])-1,sx(e[3])+1) for e in ESC]+[bande(lambda s:le(s)-.4,lambda s:le(s)+4.)]);shapely.prepare(Z)
    for k,q in I.items():R[k]=[o for o in q if not shapely.contains_xy(Z,float(o[0])+ox,float(o[1])+oy)];k0+=len(q)-len(R[k])
    print('objets retirés du quai',k0);return R
