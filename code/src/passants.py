"""Passants : six silhouettes imaginaires sculptées (aucune personne réelle), articulées dans le nuanceur. -> site/data/passants.bin
usage : passants.py [modèle…] sculpte dans data/passants ; passants.py pack assemble"""
import sys,os,json,numpy as np,time;sys.path.insert(0,'src')
from sculpte import *
from bustes import main as poing
from concurrent.futures import ProcessPoolExecutor
TETE=(0,1.622,.010)
def pl(P,f,g=0.):return np.sin(P[...,1]*f+1.9*np.sin(P[...,0]*f*.55+g)+1.4*np.sin(P[...,2]*f*.48+g*1.7)+g)
def cloc(P,y,l):return np.exp(-((P[...,1]-y)/l)**2)
class Corps:
    def __init__(o):o.L=[]
    def put(o,B,m,c,n,lod,w=None,lisse=.6,plus=None):
        """m membre, c matière, n triangles (près, loin), w(P) poids de pliure"""
        for k in(0,1):
            if n[k]<=0:continue
            v,f,N,a=B.maille(n[k],lisse)
            if plus is not None:a=a*plus(v)
            o.L.append((k,v,f,N,a,m,c,np.zeros(len(v)) if w is None else np.clip(w(v),0,1)))
    def sphere(o,c,r,m,mat,n=10):
        t,p=np.meshgrid(np.linspace(0,np.pi,n//2+2),np.linspace(0,2*np.pi,n+1),indexing='ij');N=np.stack([np.sin(t)*np.cos(p),np.sin(t)*np.sin(p),np.cos(t)],-1).reshape(-1,3);i=np.arange((n//2+1)*(n+1)).reshape(n//2+1,n+1)[:,:-1].ravel();F=np.r_[np.c_[i,i+n+1,i+n+2],np.c_[i,i+n+2,i+1]];o.L.append((0,np.array(c)+N*r,F,N,np.ones(len(N)),m,mat,np.zeros(len(N))))
def coude(v):return (1.165-v[:,1])/.09
def genou(v):return (.535-v[:,1])/.10
def tete(o,f,cheveux,joue=0.,nez=1.,barb=None,R=np.eye(3)):
    B=Bloc((-.11,1.40,-.15),(.11,1.80,.16),.0030)
    with B.pose(R,TETE):visage(B,f,nez=nez,joue=joue)
    o.put(B,0,0,(3400,420),0,lisse=.5)
    C=Bloc((-.24,1.05,-.24),(.24,1.84,.20),.0044)
    with C.pose(R,TETE):cheveux(C)
    o.put(C,0,4,(2300,330),0,lisse=.6)
    if barb:
        C=Bloc((-.12,1.38,-.10),(.12,1.72,.18),.0032)
        with C.pose(R,TETE):barb(C)
        o.put(C,0,4,(900,110),0)
def court(**k):return lambda b:calotte(b,**k)
def longs(l=.30,ch=1.12,raie=.03):
    def g(b):
        calotte(b,ch,front=.084,tempe=.030,bas=-.06,am=.0020,fr=12,raie=raie)
        for s in SY:
            b.tube([(s*.060,.060,.030),(s*.082,.010,.005),(s*.086,-.07,-.004),(s*.090,-.17,.012),(s*.080,-l,.050)],[.018,.022,.027,.030,.014],.02,sc=(.75,1,1.25))
            b.tube([(s*.050,.02,-.085),(s*.066,-.10,-.085),(s*.070,-l*.9,-.095)],[.045,.050,.026],.03)
        b.tube([(0,.0,-.10),(0,-.12,-.105),(0,-l,-.125)],[.055,.056,.030],.03);b.gonfle(lambda P:-.0032*meche(P*1.0,np.arctan2(P[...,0],P[...,2]+.02),11)*(P[...,1]<.02)-.0018*np.sin(P[...,0]*330+P[...,1]*30+3*np.sin(P[...,1]*22)),(-.16,-l-.06,-.20),(.16,.03,.14))
        b.ell((0,-.03,.08),(.066,.105,.062),.012,s=-1)
    return g
def carre(b):
    calotte(b,1.16,front=.078,tempe=.028,bas=-.06,am=.0022,fr=13,raie=-.03)
    for s in SY:b.tube([(s*.066,.055,.035),(s*.086,.0,.012),(s*.088,-.075,.018),(s*.074,-.115,.036)],[.019,.025,.026,.012],.02,sc=(.7,1,1.3));b.tube([(s*.055,.02,-.07),(s*.066,-.10,-.06)],[.045,.034],.03)
    b.tube([(0,.0,-.095),(0,-.105,-.085)],[.055,.036],.03);b.gonfle(lambda P:-.0022*np.sin(P[...,0]*300+P[...,2]*210+2*np.sin(P[...,1]*30)),(-.15,-.16,-.18),(.15,.03,.12));b.ell((0,-.03,.08),(.067,.10,.064),.012,s=-1)
def chignon(b):calotte(b,1.03,front=.072,tempe=.026,bas=-.052,am=.0016,fr=19);b.ell((0,.085,-.100),(.042,.040,.040),.012);b.gonfle(lambda P:-.0020*np.sin(np.arctan2(P[...,0],P[...,1]-.085)*3+np.hypot(P[...,0],P[...,1]-.085)*330),(-.06,.03,-.16),(.06,.14,-.05))
def queue(b):
    calotte(b,1.04,front=.071,tempe=.026,bas=-.052,am=.0018,fr=17);b.tube([(0,.055,-.115),(0,.035,-.150),(.006,-.05,-.165),(.010,-.17,-.150)],[.018,.028,.032,.012],.012);b.gonfle(lambda P:-.0022*np.sin(P[...,0]*330+P[...,1]*24)*(P[...,2]<-.12),(-.05,-.2,-.21),(.05,.08,-.11))
def bras(o,f,lon=True,ep=1.,mat=1,veste=False):
    """manches et mains ; ep : ampleur du tissu"""
    for s,m in((1,1),(-1,2)):
        E,K,Q=V(s*(.182-.016*f),1.412,-.008),V(s*(.214-.012*f),1.13,-.010),V(s*(.226-.012*f),.888,.012);r=(1-.13*f)*ep
        if lon:
            B=Bloc((min(s*.10,s*.31),.84,-.11),(max(s*.10,s*.31),1.51,.12),.0050);B.tube([E+V(-s*.022,-.012,0),E+V(s*.003,-.05,0),(E+K)/2,K,K+(Q-K)*.4,Q+V(0,.010,0)],[.045*r,.050*r,.047*r,.043*r,.040*r,.0315*r],.03)
            B.gonfle(lambda P:-.0040*pl(P,80,s)*(cloc(P,1.13,.09)+.75*cloc(P,.93,.06)+.25)*np.clip((1.40-P[...,1])/.08,0,1)-.0016*pl(P,150,s+2)*np.clip((1.40-P[...,1])/.08,0,1),(-.35,.84,-.12),(.35,1.46,.13));B.tube([Q+V(0,.022,0),Q+V(0,.006,0)],[.0335*r,.0335*r],.003)
            B.tube([Q+V(0,.03,0),Q+V(0,-.03,.004)],[.0265*r,.0265*r],.002,s=-1);o.put(B,m,mat,(1250,130),0,coude)
        else:
            B=Bloc((min(s*.10,s*.31),1.18,-.11),(max(s*.10,s*.31),1.51,.12),.0050);z=E+(K-E)*.50;B.tube([E+V(-s*.022,-.012,0),E+V(s*.003,-.05,0),z],[.045*r,.053*r,.0585*r],.03);B.gonfle(lambda P:-.0026*pl(P,70,s)*np.clip((1.40-P[...,1])/.08,0,1),(-.35,1.18,-.12),(.35,1.46,.13));B.tube([z+(E-z)*.12,z+(z-E)*.55],[.0465*r]*2,.002,s=-1);o.put(B,m,mat,(620,90),0)
        B=Bloc((min(s*.13,s*.30),.66,-.09),(max(s*.13,s*.30),1.42 if not lon else .95,.12),.0036 if lon else .0042)
        if not lon:B.tube([E+V(s*.006,-.085,0),(E+K)/2,K,K+(Q-K)*.28,Q],[.043-.008*f,.0405-.008*f,.034-.005*f,.0365-.007*f,.0235-.003*f],.03)
        else:B.tube([Q+V(0,.05,-.002),Q],[.0255-.003*f,.0235-.003*f],.02)
        with B.pose(np.eye(3),Q,.93-.07*f):poing(B,(0,0,0),(-s*.05,-1,.16),(-s*.9,0,-.45),s,.42)
        o.put(B,m,0,(1000 if lon else 1500,84 if lon else 130),0,coude)
def jambes(o,f,tissu=True,ep=1.,mat=2,bas_=.075,peau=False,chaus='basket',ch=(620,84)):
    for s,m in((1,5),(-1,6)):
        A=V(s*.080,.93,.0);K=V(s*.088,.49,.010);C=V(s*.088,.085,-.012);r=ep*(1+.02*f)
        if tissu:
            B=Bloc((min(-s*.03,s*.21),.03,-.15),(max(-s*.03,s*.21),1.02,.15),.0058);B.tube([A+V(0,.05,-.010),A+V(s*.002,-.02,-.012),A+V(s*.004,-.10,.0),A+(K-A)*.55,K+V(0,.02,0),K+(C-K)*.35+V(0,0,-.012),K+(C-K)*.75,V(C[0],bas_,C[2]+.004)],np.array([.080+.006*f,.092+.006*f,.086+.004*f,.073,.060,.058,.050,.049])*r,.04,sc=(1,1,1.08))
            B.gonfle(lambda P:-.0046*pl(P,62,s)*(.8*cloc(P,.48,.09)+1.1*cloc(P,.12,.07)+.7*cloc(P,.86,.07)+.18)-.0018*pl(P,125,s+1),(-.25,.03,-.16),(.25,1.0,.16));B.tube([V(C[0],bas_+.03,C[2]),V(C[0],bas_-.08,C[2])],[.040*r]*2,.002,s=-1);rentre(B);o.put(B,m,mat,(1300,150),0,genou)
        if peau:
            B=Bloc((min(-s*.03,s*.19),.05,-.13),(max(-s*.03,s*.19),.98,.13),.0050);B.tube([A,A+(K-A)*.5,K+V(0,.03,0),K+V(0,-.05,0),K+(C-K)*.32+V(0,0,-.016),K+(C-K)*.72+V(0,0,-.006),C],[.080,.066,.047,.0445,.0505,.033,.030],.04);B.ell(K+V(0,.0,.026),(.027,.032,.024),.03);[B.ell(C+V(e*.024,.006,0),(.012,.015,.015),.014) for e in SY];o.put(B,m,13,(900,110),0,genou)
        # chaussures : dessus et semelle
        c=V(C[0],0,C[2]);d=V(s*.10,0,1);d/=np.linalg.norm(d);h=.0
        B=Bloc((min(-s*.02,s*.20),-.005,-.12),(max(-s*.02,s*.20),.20,.24),.0040)
        if chaus=='basket':
            B.tube([c+V(0,.105,-.004),c+V(0,.060,-.018)],[.041,.040],.02);B.tube([c+V(0,.052,-.022),c+d*.06+V(0,.050,0),c+d*.135+V(0,.040,0),c+d*.172+V(0,.036,0)],[.040,.040,.037,.030],.025,sc=(1.04,.92,1.1));B.boite(c+d*.02+V(0,.118,0)-d*.03,(.034,.012,.036),.01,.004,s=-1)
            for i in range(4):q=c+d*(.052+.021*i)+V(0,.090-.0085*i,0);l=V(d[2],0,-d[0]);B.tube([q-l*.020,q+V(0,.004,0),q+l*.020],.0034,.002)
        elif chaus=='bottine':B.tube([c+V(0,.19,-.004),c+V(0,.10,-.008),c+V(0,.055,-.012)],[.054 if bas_>.1 else .040,.046 if bas_>.1 else .040,.040],.02);B.tube([c+V(0,.050,-.018),c+d*.07+V(0,.045,0),c+d*.15+V(0,.034,0),c+d*.185+V(0,.030,0)],[.038,.037,.032,.022],.025,sc=(1,.92,1.1))
        else: # ballerine
            B.tube([c+V(0,.040,-.024),c+d*.06+V(0,.034,0),c+d*.14+V(0,.030,0),c+d*.180+V(0,.026,0)],[.034,.035,.034,.022],.02,sc=(1,.8,1.1));B.ell(c+d*.045+V(0,.078,0),(.029,.032,.066),.006,rot(0,np.arctan2(d[0],d[2]),0),-1)
        B.champ(lambda P:P[...,1]-.022,(-.3,-.02,-.2),(.3,.03,.3),.001,-1);o.put(B,m,3,ch,0,lambda v:np.ones(len(v)))
        B=Bloc((min(-s*.02,s*.20),-.005,-.12),(max(-s*.02,s*.20),.05,.24),.0042);B.tube([c+V(0,.013,-.026),c+d*.06+V(0,.013,0),c+d*.135+V(0,.013,0),c+d*.172+V(0,.015,0)],[.0405,.0395,.0405,.0325],.02,sc=(1.05,1,1.12));B.champ(lambda P:np.maximum(P[...,1]-.026,.001-P[...,1]),(-.3,-.02,-.2),(.3,.06,.3),.001,0) if 0 else None
        B.champ(lambda P:P[...,1]-.0,(-.3,-.05,-.2),(.3,.03,.3),.001,-1);B.champ(lambda P:.027-P[...,1],(-.3,0,-.2),(.3,.08,.3),.001,-1);o.put(B,m,12 if chaus=='basket' else 8,(200,44),0,lambda v:np.ones(len(v)))
        if chaus=='ballerine':
            B=Bloc((min(-s*.02,s*.20),.01,-.10),(max(-s*.02,s*.20),.14,.22),.0045);B.tube([c+V(0,.09,-.004),c+V(0,.05,-.018)],[.031,.030],.02);B.tube([c+V(0,.075,.0),c+d*.05+V(0,.050,0),c+d*.12+V(0,.032,0)],[.029,.030,.026],.02);o.put(B,m,13,(260,40),0,lambda v:np.ones(len(v)))
def rentre(B,y=.845):B.gonfle(lambda P:.017*np.clip((P[...,1]-y)/.045,0,1),(-.3,y,-.2),(.3,1.12,.2))
def bassin(o,f,ep=1.,mat=2):
    B=Bloc((-.24,.76,-.18),(.24,1.10,.18),.0060);B.ell((0,.965,-.004),(.158+.012*f,.085,.108+.006*f),.03)
    for s in SY:B.ell((s*.066,.935,-.040),(.080,.070,.068),.04);B.tube([(s*.082,.95,0),(s*.082,.90,.0)],[.078*ep,.074*ep],.03)
    B.tube([(0,1.0,0),(0,1.055,0)],[.142-.012*f]*2,.03,sc=(1,1,.74));B.gonfle(lambda P:-.0030*pl(P,60,1.)*np.clip((.92-P[...,1])/.05,0,1)-.004*np.exp(-(P[...,0]/.006)**2)*(P[...,2]>0)*(P[...,1]<1.0)*0,(-.25,.76,-.18),(.25,1.1,.18));rentre(B);o.put(B,0,mat,(620,90),0)
def torse(B,f,ep=1.,bas=.93,cint=0.):
    """volume du haut du corps habillé"""
    B.ell((0,1.29,-.004),((.166-.018*f)*ep,.165,(.110-.006*f)*ep),.05);B.ell((0,1.10,.0),((.148-.020*f-.012*cint)*ep,.15,(.106-.012*f)*ep),.08);n=V(0,1.455,-.018);x=.168-.016*f
    B.tube([(-x,1.408,-.012),(-.09,1.447,-.018),(0,1.462,-.020),(.09,1.447,-.018),(x,1.408,-.012)],np.array([.047,.050,.054,.050,.047])*(1-.10*f)*ep,.05)
    for s in SY:
        if f>.5:B.ell((s*.060,1.292,.066),(.050,.050,.042),.035)
        else:B.ell((s*.068,1.335,.052),(.074,.050,.040),.05)
        B.ell((s*.07,1.36,-.066),(.070,.075,.035),.05)
def col(B,r=.0,h=1.492):
    """encolure dégagée autour du cou"""
    B.tube([(0,1.455+.061+r,-.020),(0,1.66,-.012)],[.061+r]*2,.010,s=-1)
def haut(o,f,sorte,n=(3900,360)):
    B=Bloc((-.27,.70 if sorte!='manteau' else .40,-.20),(.27,1.56,.21),.0060 if sorte!='manteau' else .0066)
    P_=lambda fr,amp:B.gonfle(lambda P:-amp*pl(P,fr,.7)*(.35+.9*cloc(P,1.06,.10)+.5*cloc(P,1.36,.05)*np.clip((np.abs(P[...,0])-.09)/.05,0,1)),(-.27,.7,-.2),(.27,1.5,.21))
    if sorte=='tshirt':
        torse(B,f,1.02);B.tube([(0,1.02,.002),(0,.885,.002)],[.160-.004*f,.176-.002*f],.05,sc=(1,1,.74));B.champ(lambda P:P[...,1]-.862-.012*np.sin(P[...,0]*14),(-.3,.6,-.25),(.3,1.,.25),.004,-1);P_(58,.0040);col(B,.004);B.rev([(.066,1.468),(.071,1.474),(.070,1.480),(.064,1.482)],(0,-.016),.002)
    elif sorte=='chemise':
        torse(B,f,1.05);B.tube([(0,1.02,.002),(0,.875,.004)],[.166,.184],.05,sc=(1,1,.74));B.champ(lambda P:P[...,1]-.845-.19*np.clip(np.abs(P[...,0])-.02,0,.12),(-.3,.6,-.25),(.3,1.02,.25),.004,-1);P_(52,.0046);col(B,.001)
        B.gonfle(lambda P:-.0035*np.clip((.017-np.abs(P[...,0]))/.002,0,1)*(P[...,2]>0)*(P[...,1]<1.45),(-.03,.8,0),(.03,1.47,.2));[B.ell((0,1.40-.085*i,.118-.0035*i if i<4 else .104),(.0052,.0052,.006),.001) for i in range(0)]
        for s in SY:B.tube([(s*.020,1.500,-.082),(s*.058,1.508,-.048),(s*.062,1.492,.010),(s*.040,1.462,.055),(s*.012,1.446,.074)],[.013,.0145,.015,.014,.010],.004,sc=(.75,1.5,.75))
    elif sorte=='pull':
        torse(B,f,1.09);B.tube([(0,1.02,.002),(0,.90,.002)],[.168-.008*f,.174-.002*f],.05,sc=(1,1,.76));P_(44,.0056);B.tube([(0,.915,.002),(0,.80,.002)],[.168]*2,.006,sc=(1,1,.76));B.champ(lambda P:P[...,1]-.872,(-.3,.6,-.25),(.3,1.,.25),.004,-1);col(B,.003);B.rev([(.066,1.466),(.076,1.474),(.075,1.490),(.064,1.496)],(0,-.016),.003)
        B.gonfle(lambda P:-.0016*np.sin(np.arctan2(P[...,0],P[...,2])*70)*(P[...,1]<.935),(-.27,.84,-.2),(.27,.94,.2))
    elif sorte in('blouson','manteau'):
        L=.905 if sorte=='blouson' else .58;torse(B,f,1.13);B.tube([(0,1.04,.0),(0,.93,.0)]+([(0,.62,.004)] if L<.9 else []),([.174-.012*f,.180-.008*f] if L>.9 else [.168,.184,.212]),.05,sc=(1,1,.76));B.champ(lambda P:P[...,1]-L+.035,(-.3,.4,-.25),(.3,1.0,.25),.004,-1);P_(40,.0075)
        ou=lambda P:.012+(.055 if sorte=='blouson' else .040)*np.clip((P[...,1]-(1.0 if L>.9 else 1.16))/.42,0,1)+.012*np.clip((1.0-P[...,1])/.3,0,1)*(L<.9)
        B.champ(lambda P:np.maximum(np.abs(P[...,0])-ou(P),.02-P[...,2]),(-.09,.4,.0),(.09,1.56,.24),.006,-1);B.ell((0,1.16,-.01),(.118,.34,.080),.01,s=-1) if 0 else None;col(B,.006)
        for s in SY:
            if sorte=='blouson':B.tube([(s*.012,1.515,-.088),(s*.056,1.515,-.060),(s*.072,1.500,.000),(s*.066,1.462,.060)],[.013,.0155,.016,.013],.006,sc=(.8,1.6,.8))
            else:
                B.tube([(s*.012,1.505,-.088),(s*.060,1.505,-.056),(s*.080,1.480,.010),(s*.074,1.40,.092),(s*.050,1.26,.116)],[.013,.016,.020,.024,.010],.006,sc=(1.3,1.2,.55))
            B.gonfle(lambda P,s=s:.006*np.exp(-((P[...,1]-(1.03 if L>.9 else .98)-.35*(P[...,0]*s-.10))/.004)**2)*(np.abs(P[...,0]*s-.105)<.04)*(P[...,2]>0),(-.2,.9,0),(.2,1.1,.2))
        if L>.9:B.gonfle(lambda P:-.0022*np.sin(np.arctan2(P[...,0],P[...,2])*60)*(P[...,1]<.920),(-.27,.84,-.2),(.27,.93,.2))
    elif sorte=='robe':
        torse(B,f,1.0,cint=1.);B.tube([(0,1.10,.0),(0,1.02,.0)],[.128,.136],.05,sc=(1,1,.76));B.champ(lambda P:P[...,1]-.99,(-.3,.6,-.25),(.3,1.1,.25),.004,-1);P_(56,.0040);B.tube([(0,1.075,.0),(0,1.050,.0)],[.131]*2,.004,sc=(1,1,.77))
        B.tube([(0,1.40,-.02),(0,1.62,-.012)],[.066]*2,.004,s=-1);B.ell((0,1.462,.075),(.052,.062,.060),.008,s=-1)
    o.put(B,0,1,n,0)
    if sorte in('blouson','manteau'): # maillot dessous
        C=Bloc((-.20,.86,-.14),(.20,1.52,.16),.0070);torse(C,f,.97);C.tube([(0,1.02,.002),(0,.90,.002)],[.150]*2,.05,sc=(1,1,.74));C.tube([(0,1.512,-.02),(0,1.66,-.012)],[.063]*2,.008,s=-1);C.gonfle(lambda P:-.003*pl(P,60,2.),(-.2,.86,-.14),(.2,1.45,.16));C.gonfle(lambda P:.011+0*P[...,1],(-.2,.86,-.14),(.2,1.52,.16));C.champ(lambda P:np.maximum(.02-P[...,2],np.abs(P[...,0])-.10)*-1*0+(-1.)*1. if 0 else P[...,2]*-1+.0,(-.3,.8,-.25),(.3,1.6,.25),.001,-1) if 0 else None;o.put(C,0,8 if sorte=='manteau' else 5,(700,90),0)
def jupe(o):
    B=Bloc((-.36,.42,-.32),(.36,1.06,.32),.0072)
    def f(P):
        Y=P[...,1];d=np.clip((1.05-Y)/.58,0,1);ax=.134+.030*np.clip(d*4,0,1)+.088*d;az=.103+.026*np.clip(d*4,0,1)+.082*d;t=np.arctan2(P[...,0]/ax,P[...,2]/az);r=.022*d*np.sin(t*9+1.2*np.sin(Y*6)+.8*np.sin(t*2));q=np.sqrt((P[...,0]/ax)**2+(P[...,2]/az)**2)+1e-6;return np.maximum((q-1)*np.minimum(ax,az)-r,np.maximum(Y-1.05,.475-Y))*.85
    B.champ(f,(-.32,.45,-.28),(.32,1.06,.28),.006);B.champ(lambda P:f(P)+.012+10*(P[...,1]>.52)*0+np.clip(P[...,1]-.50,0,1)*3,(-.3,.42,-.27),(.3,.60,.27),.002,-1);o.put(B,9 if 0 else 0,1,(0,0),0);o.put(B,9,1,(1500,190),0)
def echarpe(o):
    B=Bloc((-.16,1.18,-.16),(.16,1.58,.20),.0050);t=np.linspace(0,2*np.pi,15);B.tube([(.072*np.sin(a),1.482+.012*np.cos(a),-.012+.074*np.cos(a)) for a in t],.027,.01);B.tube([(.080*np.sin(a+.5),1.452+.018*np.cos(a),-.004+.086*np.cos(a+.5)) for a in t],.025,.01);B.tube([(.02,1.44,.092),(.045,1.36,.125),(.050,1.24,.128)],[.022,.028,.030],.01,sc=(1.2,1,.5));B.gonfle(lambda P:-.0042*np.sin(P[...,1]*120+np.arctan2(P[...,0],P[...,2])*5)*np.clip((P[...,1]-1.40)/.03,.15,1)-.003*np.sin(P[...,0]*170)*(P[...,1]<1.40),(-.16,1.18,-.16),(.16,1.58,.2));o.put(B,0,5,(1100,130),0)
def chapeau(o,sorte):
    B=Bloc((-.20,1.62,-.20),(.20,1.84,.26),.0046)
    with B.pose(rot(-.06,0,0),TETE):
        if sorte=='casquette':
            B.champ(lambda P:np.maximum((np.sqrt((P[...,0]/.086)**2+((P[...,1]-.052)/.092)**2+((P[...,2]+.012)/.108)**2)-1)*.085,.058-P[...,1]),(-.12,.03,-.16),(.12,.17,.14),.004);B.ell((0,.060,.118),(.072,.010,.075),.008,rot(.22,0,0));B.ell((0,.044,.112),(.068,.010,.080),.004,rot(.22,0,0),-1);B.ell((0,.146,-.012),(.008,.005,.008),.002)
        else: # canotier souple
            B.champ(lambda P:np.maximum(np.hypot(P[...,0]/.98,(P[...,2]+.012)/1.18)-.088+.02*np.clip(P[...,1]-.07,0,1),np.maximum(P[...,1]-.150+.35*np.clip(np.abs(P[...,0]),0,.02)*0,.062-P[...,1])),(-.12,.05,-.14),(.12,.17,.12),.012);B.champ(lambda P:np.maximum(np.hypot(P[...,0],(P[...,2]+.012)/1.12)-.150,np.abs(P[...,1]-.066-.9*P[...,0]**2+.35*(P[...,2])**2)-.0045),(-.17,.03,-.20),(.17,.12,.18),.006)
            B.champ(lambda P:(np.sqrt((P[...,0]/.080)**2+((P[...,1]-.045)/.085)**2+((P[...,2]+.012)/.098)**2)-1)*.08,(-.1,-.05,-.14),(.1,.14,.11),.003,-1)
    o.put(B,0,7 if sorte=='casquette' else 14,(900,130),0)
def lunettes(o):
    B=Bloc((-.10,1.59,-.03),(.10,1.67,.13),.0026)
    with B.pose(np.eye(3),TETE):
        for s in SY:
            t=np.linspace(0,2*np.pi,17);B.tube([(s*(.0325+.0225*np.cos(a)),.0085+.0175*np.sin(a),.0985-.006*abs(np.cos(a))*(np.cos(a)>0)) for a in t],.0021,.001);B.tube([(s*.055,.014,.093),(s*.079,.014,.055),(s*.083,.010,-.006)],.0020,.001)
        B.tube([(-.010,.012,.1035),(0,.014,.1075),(.010,.012,.1035)],.0020,.001)
    o.put(B,0,8,(520,0),0,lisse=.3)
MOD=dict(
 h_blouson=lambda o:(tete(o,0.,court(vol=1.02,front=.094,am=.0026,fr=12,raie=.03),nez=1.1),haut(o,0,'blouson'),bras(o,0,True,1.16),bassin(o,0),jambes(o,0)),
 h_chemise=lambda o:(tete(o,0.,court(vol=.86,front=.100,tempe=.044,am=.0011,fr=19),nez=1.3,joue=.4,barb=lambda b:barbe(b,.012,am=.0012)),haut(o,0,'chemise'),bras(o,0,True,1.04),bassin(o,0,1.02),jambes(o,0,ep=1.06,chaus='bottine'),lunettes(o)),
 h_tshirt=lambda o:(tete(o,.1,court(vol=1.0,front=.080,am=.0018,fr=15,boucle=.002),nez=.8),haut(o,0,'tshirt'),bras(o,0,False,1.04),bassin(o,0),jambes(o,0,ep=.97),chapeau(o,'casquette')),
 f_pull=lambda o:(tete(o,1.,longs(.30)),haut(o,1,'pull'),bras(o,1,True,1.12),bassin(o,1),jambes(o,1,ep=.88)),
 f_robe=lambda o:(tete(o,1.,queue,joue=.4),haut(o,1,'robe'),bras(o,1,False,.92),jupe(o),jambes(o,1,False,peau=True,chaus='ballerine',ch=(420,60)),chapeau(o,'paille')),
 f_manteau=lambda o:(tete(o,1.,carre,nez=1.1),haut(o,1,'manteau',(3200,380)),bras(o,1,True,1.16),bassin(o,1),jambes(o,1,ep=.84,chaus='bottine',bas_=.175),echarpe(o)))
def fait(n):
    t=time.time();o=Corps();MOD[n](o);out={}
    for k in(0,1):
        L=[q for q in o.L if q[0]==k];b=np.cumsum([0]+[len(q[1]) for q in L]);out['v%d'%k]=np.concatenate([q[1] for q in L]);out['n%d'%k]=np.concatenate([q[3] for q in L]);out['f%d'%k]=np.concatenate([q[2]+i for q,i in zip(L,b)]);out['a%d'%k]=np.concatenate([q[4] for q in L]);out['w%d'%k]=np.concatenate([q[7] for q in L]);out['m%d'%k]=np.concatenate([np.full(len(q[1]),q[5]) for q in L]);out['c%d'%k]=np.concatenate([np.full(len(q[1]),q[6]) for q in L])
    np.savez('data/passants/%s.npz'%n,**out);return n,len(out['f0']),len(out['f1']),round(time.time()-t,1)
def pack():
    H=[];buf=bytearray()
    def met(a):
        while len(buf)%4:buf.append(0)
        o=len(buf);buf.extend(a.tobytes());return o
    for n in MOD:
        q=np.load('data/passants/%s.npz'%n);e=dict(nom=n)
        for k in(0,1):
            v=q['v%d'%k];assert len(v)<65536;e['pl'[0] if k==0 else 'l']=dict(n=len(v),t=len(q['f%d'%k])*3,p=met(np.round(v*1e4).astype('<i2')),no=met(np.round(q['n%d'%k]*127).astype('i1')),q=met(np.c_[q['m%d'%k],q['c%d'%k],np.round(q['w%d'%k]*255),np.round(q['a%d'%k]*255)].astype('u1')),i=met(q['f%d'%k].astype('<u2')))
        H.append(e)
    h=json.dumps(H,separators=(',',':')).encode();h+=b' '*(-len(h)%4);open('site/data/passants.bin','wb').write(np.array([len(h)],'<u4').tobytes()+h+bytes(buf));print('passants.bin',(4+len(h)+len(buf))//1024,'Ko')
if __name__=='__main__':
    os.makedirs('data/passants',exist_ok=True);A=sys.argv[1:]
    if A!=['pack']:
        with ProcessPoolExecutor(3) as ex:
            for r in ex.map(fait,A or list(MOD)):print(*r)
    pack()
