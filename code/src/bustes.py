"""Bustes et statues du square Agricol-Perdiguier, sculptés d'après photos (Panoramax) ou, pour les cinq figures antiques, d'après leur description OpenStreetMap."""
import sys,numpy as np,time,os;sys.path.insert(0,'src')
from sculpte import *
def plis(P,f,a,g=0.):return -a*np.abs(np.sin(P[...,0]*f+np.sin(P[...,1]*9+g)*1.2+g))
def habit(B,noeud=0,gilet=True,l=.225,h0=-.44,revers=1.):
    """buste habillé : redingote ouverte, revers plats, chemise ; le bas est coupé ensuite"""
    B.ell((0,-.37,-.03),(.170,.20,.098),.04);B.tube([(-.165,-.262,-.035),(-.07,-.205,-.045),(0,-.185,-.045),(.07,-.205,-.045),(.165,-.262,-.035)],[.052,.055,.056,.055,.052],.05)
    for s in SY:B.tube([(s*(l-.055),-.275,-.03),(s*(l-.038),-.42,-.03)],[.060,.058],.05);B.ell((s*.075,-.32,.030),(.078,.10,.050),.05)
    x=lambda P:np.abs(P[...,0]);o=lambda P:.016+.33*np.clip(P[...,1]+.42,0,.24)
    B.gonfle(lambda P:.009*np.clip((o(P)-x(P))/.006,0,1)*(P[...,2]>.0)*(P[...,1]<-.165)*np.clip((-.165-P[...,1])/.03,0,1),(-.14,-.60,0),(.14,-.16,.14))
    # revers : bande plate de part et d'autre de l'ouverture, cran au col
    def rv(P):w=x(P)-o(P);y=P[...,1];b=.012+.040*revers*np.clip((y+.42)/.13,0,1)*np.clip((-.182-y)/.02,0,1);b=np.where(np.abs(y+.232+.35*(w-.02))<.0028,.018,b);return -.0058*np.clip(w/.003,0,1)*np.clip((b-w)/.003,0,1)*(P[...,2]>.0)
    B.gonfle(rv,(-.17,-.60,0),(.17,-.17,.14))
    for s in SY:
        B.tube([(s*.030,-.150,-.070),(s*.058,-.160,-.040),(s*.066,-.182,.010),(s*.052,-.208,.050)],[.013,.0135,.013,.008],.008)
        B.gonfle(lambda P,s=s:-.0034*np.sin((P[...,0]*s*.9+P[...,1])*62+2.2*np.sin(P[...,1]*21+s))*np.clip((P[...,0]*s-.11)/.06,0,1),(-.27,-.60,-.13),(.27,-.2,.09))
    if gilet:[B.ell((0,-.275-.042*i,.0815+.0006*i),(.0055,.0055,.006),.001) for i in range(4)]
    B.tube([(-.043,-.152,.010),(-.022,-.170,.036),(0,-.176,.043),(.022,-.170,.036),(.043,-.152,.010)],[.011,.012,.012,.012,.011],.004)
    if noeud==1:
        B.ell((0,-.186,.060),(.011,.012,.010),.002)
        for s in SY:B.ell((s*.029,-.185,.055),(.024,.015,.008),.003,rot(0,0,s*.22));B.tube([(s*.006,-.195,.061),(s*.018,-.245,.074)],[.008,.012],.003,sc=(1.2,1,.5))
    elif noeud==2:B.tube([(0,-.18,.052),(0,-.27,.076)],[.011,.014],.003,sc=(1.3,1,.6))
def coupe(B,h0,x=.21,arc=.08):
    """bas du buste : courbe creusée et piédouche"""
    B.champ(lambda P:P[...,1]-(h0+arc*(P[...,0]/x)**2),(-.4,-1.,-.4),(.4,.1,.4),.004,-1)
def socle(B,y,a=.10,h=.05):B.boite((0,y-h/2,-.025),(a,h/2+.012,a*.82),.004,.012)
H=.0032;Z=((-.30,-.56,-.20),(.30,.18,.17))
def aubanel():
    B=Bloc(*Z,H)
    with B.pose(rot(0,.10,0)):visage(B,0,nez=1.3);barbe(B,.034);calotte(B,.86,front=.105,tempe=.05,am=.0012,fr=20)
    habit(B,2);coupe(B,-.415);B.boite((0,-.43,-.02),(.115,.03,.085),.006,.02);return B
def roumanille():
    B=Bloc(*Z,H)
    with B.pose(rot(.02,-.12,0)):visage(B,0,nez=1.1,joue=.6);barbe(B,.030);calotte(B,1.02,front=.088,am=.002,fr=13)
    habit(B,1);coupe(B,-.40,arc=.10);B.boite((0,-.425,-.02),(.095,.04,.08),.006,.02);return B
def barbiche(B):
    """moustache en croc et barbiche pointue"""
    B.gonfle(lambda P:0*P[...,0],(-.01,-.1,0),(.01,0,.1));B.tube([(0,-.070,.090),(0,-.100,.092),(0,-.140,.088)],[.017,.021,.006],.012)
    for s in SY:B.tube([(s*.002,-.0425,.103),(s*.016,-.0445,.101),(s*.034,-.052,.090),(s*.047,-.050,.082)],[.0066,.0085,.0066,.0025],.005)
    B.gonfle(lambda P:-.0011*np.sin(np.abs(P[...,0])*800+P[...,1]*160)*(P[...,1]<-.035)*(P[...,2]>.07),(-.05,-.15,.06),(.05,-.03,.13))
def perdiguier():
    B=Bloc(*Z,H)
    with B.pose(rot(-.02,-.14,0)):visage(B,0,nez=1.3);calotte(B,.90,front=.097,tempe=.045,am=.0012,fr=17);barbiche(B)
    habit(B,0,gilet=False,revers=1.5)
    # foulard croisé, jabot
    B.tube([(-.055,-.150,-.02),(-.045,-.185,.040),(.005,-.225,.070),(.050,-.275,.080)],[.017,.022,.024,.016],.008,sc=(1.2,1,.7));B.tube([(.055,-.150,-.02),(.045,-.178,.035),(.0,-.200,.062)],[.017,.020,.014],.008)
    for x in(-.018,.010):B.tube([(.012+x*.4,-.235,.082),(.018+x,-.30,.090),(.016+x*1.3,-.355,.086)],[.010,.0145,.013],.005,sc=(1.2,1,.7))
    coupe(B,-.395,arc=.13);B.rev([(.075,-.36),(.060,-.41),(.058,-.43),(.082,-.455),(.092,-.462),(.092,-.49)],(0,-.03),.02);return B
def requien():
    B=Bloc(*Z,H)
    with B.pose():visage(B,0,nez=1.2);calotte(B,1.1,front=.082,am=.003,fr=9,boucle=.0025)
    B.ell((0,-.34,-.03),(.19,.16,.095),.05);B.tube([(-.175,-.245,-.04),(0,-.195,-.05),(.175,-.245,-.04)],[.058,.052,.058],.05)
    for s in SY:B.ell((s*.075,-.29,.035),(.085,.06,.04),.04);B.tube([(s*.012,-.205,.024),(s*.10,-.19,.012),(s*.17,-.20,-.02)],[.009,.009,.007],.02)
    B.boite((0,-.50,-.03),(.205,.055,.09),.01,.03);B.champ(lambda P:np.abs(P[...,0])-.215,(-.4,-.6,-.3),(.4,-.2,.3),.01,0) if 0 else None;return B
# ---------- figures entières, 1,75 m, pieds en y=0
def main(B,p,d,n,pouce=1,ferme=.6,k=.006):
    """main : p poignet, d direction, n côté paume"""
    p,d,n=[np.asarray(q,float) for q in(p,d,n)];d/=np.linalg.norm(d);n=n-d*(n@d);n/=np.linalg.norm(n);l=np.cross(d,n);B.tube([p,p+d*.045,p+d*.085],[.024,.031,.030],.02,sc=None);
    for i in range(4):
        q=p+d*(.083-.004*abs(i-1.3))+l*(.026-.0175*i);a=ferme;e=[.034,.026,.02];L=[q];t=0
        for r in e:t+=a*1.05;L.append(L[-1]+(d*np.cos(t)+n*np.sin(t))*r)
        B.tube(L,[.0095,.0088,.008,.0068],k)
    q=p+d*.028+l*.026*pouce;B.tube([q,q+d*.028+l*.018*pouce+n*.014,q+d*.055+l*.012*pouce+n*.034],[.013,.0105,.008],.01)
def pied(B,c,a,L=.255,k=.012,nu=True):
    c=np.asarray(c,float);d=V(np.sin(a),0,np.cos(a));l=V(np.cos(a),0,-np.sin(a));B.tube([c+V(0,.075,0)-d*.01,c+V(0,.035,0)-d*.035],[.036,.034],.03);B.tube([c+V(0,.06,0)+d*.02,c+V(0,.032,0)+d*.11,c+V(0,.020,0)+d*.165],[.036,.030,.020],.025,sc=(1.1,1,1.1))
    if nu:[B.tube([c+d*(.160-.010*i)+l*(.028-.0165*i)*(1)+V(0,.018,0),c+d*(.198-.013*i)+l*(.030-.018*i)+V(0,.012,0)],[.0135-.0014*i,.011-.0011*i],.005) for i in range(5)]
def corps(B,J,f=0.,haut=True,jambes=True,bras=True,nombril=True):
    """corps : J = articulations (bassin, taille, poitrine, épaules, coudes, poignets, genoux, chevilles)"""
    P={k:np.asarray(v,float) for k,v in J.items()};b,t,p=P['bassin'],P['taille'],P['torse'];eg,ed=P['eg'],P['ed']
    if haut:
        B.ell(b,(.150+.010*f,.115,.098+.006*f),.05);B.ell(t,(.128-.014*f,.13,.088),.08);B.ell(p,(.156-.018*f,.160,.100-.004*f),.08);n=(eg+ed)/2+V(0,.055,.006);B.tube([eg+V(.012,.004,0),n+(eg-n)*.42+V(0,.006,-.004),n,n+(ed-n)*.42+V(0,.006,-.004),ed+V(-.012,.004,0)],[.042-.006*f,.046-.006*f,.050-.006*f,.046-.006*f,.042-.006*f],.045)
        for s in SY:
            if f<.5:B.ell(p+V(s*.066,.050,.060),(.074,.048,.036),.045);B.tube([p+V(s*.10,-.02,-.01),p+V(s*.085,-.14,.02)],[.045,.035],.05)
            else:B.ell(p+V(s*.062,.010,.066),(.050,.052,.044),.035)
        if f<.5:
            B.tube([p+V(0,.07,.112),p+V(0,-.10,.112),t+V(0,-.04,.104)],.004,.026,s=-1);[B.tube([t+V(-.050,y,.098),t+V(0,y-.006,.104),t+V(.050,y,.098)],.0025,.018,s=-1) for y in(.055,.005)]
        if nombril:B.ell(t+V(0,-.045,.092),(.004,.006,.008),.006,s=-1)
        for s in SY:B.ell(b+V(s*.060,-.050,-.055),(.078,.082,.062),.04)
        B.tube([p+V(0,.12,-.10),t+V(0,0,-.088)],.006,.018,s=-1)
    if jambes:
        for g,s in(('d',1),('g',-1)):
            h=b+V(s*.080,-.030,0);k,c=P['g'+g],P['c'+g];d=k-h;e=c-k;B.tube([h,h+d*.35+V(s*.008,0,.012),h+d*.75+V(0,0,.010),k+V(0,.01,.006),k+e*.10,k+e*.30+V(s*.003,0,-.014),k+e*.55+V(0,0,-.008),k+e*.85,c],[.086+.006*f,.079,.060,.0505,.047,.0525-.004*f,.043,.031,.031],.05);B.ell(k+V(0,.004,.030),(.030,.034,.026),.03);B.ell(c+V(-s*.02,.012,0),(.014,.017,.017),.014);B.ell(c+V(s*.022,.004,-.004),(.013,.016,.016),.014);pied(B,(c[0],c[1]-.075,c[2]),P.get('a'+g,np.array(s*.22)).item())
    if bras:
        for g,s in(('d',1),('g',-1)):
            e,k,c=P['e'+g],P['k'+g],P['p'+g];d=k-e;q=c-k;B.tube([e+V(0,-.012,0),e+d*.25+V(s*.004,0,0),e+d*.55,e+d*.9,k,k+q*.25,k+q*.6,c],[.050-.009*f,.0515-.011*f,.0455-.009*f,.0365-.005*f,.0345-.005*f,.0385-.007*f,.031-.005*f,.0235-.003*f],.035)
def drape(B,pts,rx,rz,n=13,a=.016,g=0.,k=.02,bas=None,tw=.5):
    """étoffe tombante : axe pts (haut->bas), demi-axes rx, rz ; n plis tuyautés qui se creusent vers le bas"""
    p=np.asarray(pts,float);rx,rz=np.asarray(rx,float),np.asarray(rz,float);y=p[:,1][::-1]
    def f(P):
        Y=P[...,1];i=lambda v:np.interp(Y,y,v[::-1]);cx,cz,ax,az=i(p[:,0]),i(p[:,2]),i(rx),i(rz);t=np.arctan2((P[...,0]-cx)/ax,(P[...,2]-cz)/az);d=np.clip((y[-1]-Y)/(y[-1]-y[0]),0,1);w=t*n+g+tw*np.sin(Y*5+t*2+g)+.6*np.sin(t*3+g*2);r=a*(.25+.95*d)*(1.35*np.abs(np.sin(w*.5))**.75-.7);q=np.sqrt(((P[...,0]-cx)/ax)**2+((P[...,2]-cz)/az)**2)+1e-6;e=(q-1)*np.minimum(ax,az)-r;return np.maximum(e*.8,np.maximum(Y-y[-1],(y[0]-Y) if bas is None else (bas(P)-Y)*.85))
    m=max(rx.max(),rz.max())+.04;B.champ(f,p.min(0)-V(m,0,m),p.max(0)+V(m,0,m),k)
def base(B,r=.26,h=.05,c=(0,0)):B.champ(lambda P:np.maximum(np.maximum(np.abs(P[...,0]-c[0]),np.abs(P[...,2]-c[1]))-r-.006*bruit(P,30.),np.maximum(P[...,1]-.004*bruit(P,40.,1),-h-P[...,1])),(-r-.03+c[0],-h,-r-.03+c[1]),(r+.03+c[0],.02,r+.03+c[1]),.008)
HS=.0052;ZS=((-.52,-.06,-.36),(.52,1.98,.40))
DEB=dict(bassin=(.015,.93,0),taille=(.0,1.08,.0),torse=(-.01,1.27,-.005),ed=(.172,1.392,-.02),eg=(-.182,1.408,-.02),gd=(.135,.50,.055),gg=(-.075,.49,.01),cd=(.17,.085,-.02),cg=(-.085,.085,-.03))
def tete(B,p,R=np.eye(3),f=0.,ch=None,e=1.):
    with B.pose(R,p,e):
        visage(B,f);ch and ch(B)
def compagnon():
    """jeune ouvrier en tablier, maillet posé à terre, billot à sa gauche (J.-P. Gras, 1903)"""
    B=Bloc(ZS[0],ZS[1],HS);J=dict(DEB,kd=(.285,1.150,-.05),pd=(.300,.925,.035),kg=(-.285,1.150,-.02),pg=(-.265,.945,.12),ad=.35,ag=-.15,gd=(.15,.50,.03));corps(B,J,0.)
    tete(B,(-.01,1.630,.012),rot(.05,-.50,0),0.15,lambda b:calotte(b,.98,front=.080,am=.0016,fr=17))
    drape(B,[(-.005,1.445,-.012),(-.005,1.39,-.005),(0,1.25,0),(0,1.08,.0),(.01,.98,.0)],[.10,.150,.170,.146,.152],[.055,.092,.117,.105,.110],9,.007,.6,.035)
    for k,e in((J['kd'],J['ed']),(J['kg'],J['eg'])):k,e=V(*k),V(*e);B.tube([e,(e+k)/2,k+(e-k)*.28],[.056,.056,.052],.04);B.tube([k+(e-k)*.33,k+(e-k)*.22],[.0555,.055],.004);B.gonfle(lambda P,k=k:-.0028*np.sin(P[...,1]*70+P[...,0]*55+2.5*np.sin(P[...,2]*33+P[...,1]*17))*(P[...,1]>k[1]+.03),np.minimum(e,k)-.07,np.maximum(e,k)+.07)
    drape(B,[(.01,1.055,.008),(.012,.98,.012),(.02,.80,.02),(.035,.40,.035)],[.152,.172,.188,.222],[.112,.130,.148,.170],9,.015,1.9,.02,tw=1.1);B.tube([(-.150,1.045,.0),(-.08,1.03,.095),(.01,1.02,.122),(.10,1.03,.10),(.160,1.045,.0),(.09,1.045,-.10),(-.08,1.045,-.10),(-.150,1.045,.0)],.010,.004)
    for s,c in((1,(.17,.085,-.02)),(-1,(-.085,.085,-.03))):c=V(*c);B.tube([c+V(-s*.01,.40,.03),c+V(0,.02,0)],[.070,.056],.03);pied(B,c-V(0,.075,0),s*.3,k=.01,nu=False);B.tube([c+V(0,-.045,-.03),c+V(s*.045,-.05,.14)],[.045,.036],.02)
    main(B,J['pg'],(-.05,-1,.12),(.6,0,.4),1,1.1);B.tube([(-.268,1.0,.13),(-.30,.16,.18)],.0145,.003);B.boite((-.303,.10,.185),(.10,.062,.062),.010,.004,rot(0,.35,0));main(B,J['pd'],(.05,-1,.15),(-1,0,.1),-1,.7)
    # billot évasé et enclume
    B.rev([(.13,0),(.095,.25),(.090,.50),(.135,.62),(.150,.68),(.135,.70)],(.315,-.10),.02);B.boite((.31,.745,-.10),(.055,.05,.045),.01,.03);B.tube([(.24,.79,-.10),(.40,.80,-.09),(.46,.81,-.09)],[.036,.034,.008],.02);base(B,.33);return B
def flutiste():
    """jeune homme déhanché, une jambe croisée devant l'autre, flûte de pan contre l'épaule (photo Fotoshi) ; pagne ajouté"""
    B=Bloc(ZS[0],ZS[1],HS);J=dict(DEB,bassin=(.03,.93,0),taille=(.012,1.08,.0),torse=(-.012,1.27,-.005),ed=(.158,1.412,-.02),eg=(-.182,1.385,-.02),kd=(.262,1.165,-.09),pd=(.185,.965,-.075),kg=(-.262,1.165,.02),pg=(-.150,1.325,.165),gd=(.105,.495,.035),cd=(.075,.085,-.02),gg=(-.030,.505,.120),cg=(-.030,.095,.130),ad=.25,ag=-.25)
    corps(B,J);tete(B,(-.015,1.645,.012),rot(.10,-.35,0),.35,lambda b:calotte(b,1.10,am=.0028,fr=11,boucle=.004))
    main(B,J['pg'],(.25,.9,.15),(.55,0,-.6),1,.95);main(B,J['pd'],(-.75,-.35,.1),(0,-.3,-1),-1,.3)
    for i in range(5):x=-.150+(i-2)*.0185;B.tube([(x,1.545-.020*i,.185),(x+.004,1.225,.195)],.0092,.002)
    B.boite((-.148,1.42,.190),(.048,.008,.013),.003,.002);B.boite((-.148,1.33,.192),(.048,.008,.013),.003,.002);tronc(B,(.17,-.15),.74);base(B,.30,c=(.02,-.01));drape(B,[(.025,.985,0),(.025,.86,.012),(.025,.76,.014)],[.162,.172,.170],[.112,.122,.118],16,.010,.3,.02);return B
def tronc(B,c,h=.86):x,z=c;B.tube([(x,0,z),(x-.01,h*.5,z+.01),(x-.03,h,z+.02)],[.105,.078,.066],.02);B.gonfle(lambda P:-.007*np.sin(np.arctan2(P[...,0]-x,P[...,2]-z)*9+3*np.sin(P[...,1]*8))*(np.hypot(P[...,0]-x,P[...,2]-z)<.13)*(P[...,1]<h),(x-.14,0,z-.14),(x+.14,h+.04,z+.14));B.ell((x+.07,h*.62,z+.03),(.05,.03,.03),.02)
def athlete():
    B=Bloc(ZS[0],ZS[1],HS);J=dict(DEB,taille=(.02,1.08,.0),torse=(.035,1.265,-.005),ed=(.205,1.375,-.02),eg=(-.142,1.415,-.02),bassin=(-.01,.93,0),kd=(.36,1.16,-.05),pd=(.315,.955,.05),kg=(-.265,1.20,-.04),pg=(-.20,.98,.02),gd=(.10,.495,.08),gg=(-.095,.49,.0),cd=(.10,.085,-.05),cg=(-.10,.085,-.02),ad=.35,ag=-.12);corps(B,J);tete(B,(.045,1.640,.01),rot(.10,-.35,0),.2,lambda b:calotte(b,1.06,am=.0025,fr=12,boucle=.004))
    tronc(B,(.32,-.03),.93);main(B,J['pd'],(-.1,-.75,.65),(0,-1,-.2),-1,.35);main(B,J['pg'],(.25,-1,.05),(.7,0,.1),1,.4);drape(B,[(.33,1.0,.0),(.335,.75,.01),(.34,.42,.0)],[.085,.10,.095],[.085,.10,.09],9,.014,1.,.015);drape(B,[(-.01,.985,0),(-.005,.86,.012),(.0,.74,.012)],[.163,.176,.178],[.112,.124,.120],14,.012,1.2,.02,tw=1.1);B.tube([(-.16,1.0,.02),(-.06,.955,.112),(.08,.965,.108),(.15,1.0,.02)],[.016,.02,.018,.016],.015);base(B,.30,c=(.08,0));return B
def femme(B,J,g,ceint=1.17,**k):
    corps(B,J,1.,jambes=False,**k);b=V(*J['bassin']);x=J['taille'][0];drape(B,[(x,1.445,-.012),(x,1.39,.0),(x,1.28,.012),(x,ceint,.006)],[.105,.150,.150,.122],[.050,.090,.120,.094],17,.007,g,.035);drape(B,[(x,ceint+.02,.005),(b[0],.98,.0),(b[0]+.015,.72,.015),(b[0]+.02,.30,.02),(b[0]+.02,.015,.02)],[.13,.180,.198,.215,.245],[.098,.128,.150,.170,.205],19,.024,g+1,.025)
    B.tube([(x-.125,ceint,.0),(x-.06,ceint-.004,.093),(x+.0,ceint-.006,.108),(x+.06,ceint-.004,.093),(x+.125,ceint,.0),(x,ceint,-.10),(x-.125,ceint,0)],.0085,.004);k_=V(*J['gd']);B.tube([b+V(.08,-.10,.08),k_+V(0,.03,.09),k_+V(.02,-.30,.07)],[.08,.066,.04],.06);[pied(B,(b[0]+s*.08,.0,.13),s*.2) for s in SY]
def himation(B,x,g):
    """manteau jeté sur l'épaule et roulé à la taille"""
    B.tube([(x-.17,1.44,-.02),(x-.10,1.30,.12),(x+.04,1.10,.145),(x+.17,.99,.06)],[.032,.034,.040,.036],.03);B.gonfle(lambda P:-.007*np.sin((P[...,0]*.75+P[...,1]*.66)*190+2*np.sin(P[...,1]*20))*np.exp(-((P[...,0]-x)*.70-(1.24-P[...,1])*.72)**2/.0035)*(P[...,2]>.02),(x-.25,.95,0),(x+.25,1.5,.24));drape(B,[(x+.02,1.06,.0),(x+.02,.80,.015),(x+.03,.30,.02)],[.172,.206,.226],[.128,.160,.186],10,.018,g,.03,tw=1.6,bas=lambda P:.50+.55*(P[...,0]-x)+.012*np.sin(P[...,0]*60+P[...,2]*40))
def antique():
    B=Bloc(ZS[0],ZS[1],HS);J=dict(DEB,kd=(.265,1.185,-.01),pd=(.255,1.03,.12),kg=(-.275,1.19,-.05),pg=(-.25,.965,.06));femme(B,J,.4);himation(B,0,.7);main(B,J['pg'],(0,-1,.15),(.8,0,.2),1,.5);B.champ(lambda P:1.535-P[...,1]+.012*bruit(P,60.)-.05*P[...,2],(-.12,1.5,-.12),(.12,1.7,.12),.004,-1) if 0 else None
    B.tube([(0,1.40,-.02),(0,1.60,-.010)],[.052,.047],.03);B.champ(lambda P:-(P[...,1]-1.515-.25*P[...,2]-.010*bruit(P,70.)),(-.12,1.44,-.12),(.12,1.70,.14),.002,-1);B.champ(lambda P:-(P[...,1]-1.525-.012*bruit(P,70.)-.12*P[...,2]),(-.12,1.50,-.12),(.12,1.70,.14),.002,-1) if 0 else None;base(B,.30);return B
def lyre():
    """femme drapée, manteau roulé à la taille, lyre au creux du bras gauche (photo Fotoshi)"""
    B=Bloc(ZS[0],ZS[1],HS);J=dict(DEB,kd=(.262,1.165,.02),pd=(.165,1.085,.205),kg=(-.268,1.165,-.03),pg=(-.215,.985,.115));femme(B,J,1.7,ceint=1.20)
    B.tube([(-.20,1.02,.02),(-.12,1.035,.115),(.0,1.075,.150),(.13,1.11,.115),(.20,1.13,.0)],[.026,.032,.036,.034,.028],.02);B.gonfle(lambda P:-.006*np.sin(P[...,1]*230+P[...,0]*70+2*np.sin(P[...,0]*22))*np.clip(1-np.abs(P[...,1]-1.075-.28*P[...,0])/.05,0,1)*(P[...,2]>.02),(-.25,.95,0),(.25,1.22,.22))
    drape(B,[(.02,1.09,.0),(.02,.80,.018),(.03,.28,.025)],[.170,.206,.224],[.128,.162,.184],10,.020,2.1,.03,tw=1.9,bas=lambda P:.40-.30*(P[...,0])+.014*np.sin(P[...,0]*60+P[...,2]*40))
    for s,k in((1,J['kd']),(-1,J['kg'])):e=V(*J['ed' if s>0 else 'eg']);k=V(*k);B.tube([e+V(0,.0,-.01),(e+k)/2+V(0,-.02,-.02),k+V(-s*.01,-.09,-.03),k+V(-s*.02,-.34,-.04)],[.052,.058,.060,.040],.03);B.gonfle(lambda P,s=s:-.005*np.sin(P[...,0]*s*120+P[...,1]*24)*np.clip((P[...,0]*s-.16)/.04,0,1),(-.36,.75,-.16),(.36,1.40,.10))
    tete(B,(-.004,1.612,.012),rot(.05,.32,0),1.,lambda b:(calotte(b,1.10,front=.070,am=.0036,fr=9),b.ell((0,.03,-.125),(.036,.034,.032),.015),b.tube([(-.076,.045,.03),(0,.100,.056),(.076,.045,.03)],.0065,.004)),.95)
    c=V(.155,1.20,.205);R=rot(0,.35,-.06)
    with B.pose(R,c):
        B.boite((0,-.02,0),(.066,.050,.026),.010,.004);B.boite((0,-.078,0),(.074,.010,.032),.003,.003)
        for s in SY:B.tube([(s*.050,.02,0),(s*.066,.11,0),(s*.046,.19,0),(s*.058,.255,0)],[.013,.011,.010,.009],.005)
        B.tube([(-.070,.215,0),(.070,.215,0)],.0085,.003);[B.tube([((i-1.5)*.020,.0,.024),((i-1.5)*.022,.215,.006)],.0040,.001) for i in range(4)]
    main(B,J['pd'],(-.55,.35,.45),(0,.8,-.6),-1,.5);main(B,J['pg'],(.15,-1,.25),(.8,0,.1),1,.7);base(B,.30);return B
def melpomene():
    B=Bloc(ZS[0],ZS[1],HS);J=dict(DEB,kd=(.275,1.175,-.02),pd=(.285,.965,.085),kg=(-.29,1.20,.01),pg=(-.235,1.17,.19));femme(B,J,2.9);himation(B,0,3.3);tete(B,(-.008,1.615,.012),rot(.05,.30,0),1.,lambda b:(calotte(b,1.08,front=.070,am=.0035,fr=8),b.tube([(.05,-.03,-.06),(.055,-.12,-.05),(.065,-.19,.0)],[.018,.016,.010],.01),b.ell((0,.0,-.118),(.040,.04,.034),.02)),.95)
    main(B,J['pd'],(0,-1,.25),(-1,0,.1),-1,1.1);p=V(.285,.885,.13);B.tube([p+V(0,.05,-.01),p+V(0,-.05,.012)],.0125,.003);B.boite(p+V(0,-.06,.014),(.055,.009,.014),.004,.003);B.boite(p+V(0,-.36,.05),(.021,.30,.006),.003,.003,rot(-.12,0,0))
    main(B,J['pg'],(.1,.35,.6),(.2,1,0),1,.6)
    with B.pose(rot(-.25,-.25,0),(-.225,1.29,.245),.80):B.ell((0,0,-.02),(.078,.105,.055),.01);B.ell((0,.075,-.01),(.085,.05,.05),.02);B.tube([(0,.03,.03),(0,-.02,.05)],[.011,.014],.01);[(B.ell((s*.030,.018,.045),(.016,.011,.03),.004,None,-1),B.tube([(s*.012,.034,.036),(s*.045,.044,.022)],.007,.006)) for s in SY];B.ell((0,-.052,.045),(.026,.017,.035),.004,None,-1)
    base(B,.30);return B
def volute():
    """console à volute d'où pend une chute de feuilles et de fruits (monument Roumanille)"""
    B=Bloc((-.10,-.30,-.20),(.22,.52,.20),.0042);B.tube([(.0,.40,0),(.045,.43,0),(.085,.415,0),(.10,.375,0),(.075,.345,0),(.05,.36,0),(.055,.385,0)],[.022,.024,.024,.022,.019,.015,.012],.006,sc=(1,1,3.6));B.tube([(-.02,.42,0),(.0,.25,0),(-.02,.05,0)],[.03,.03,.02],.02,sc=(1,1,2.6));g=np.random.default_rng(4)
    for i in range(46):
        k=i/45;y=.36-.50*k;w=.045+.040*np.sin(np.pi*min(1,k*1.1))-.02*k;a=g.uniform(-1.4,1.4);x=.035+w*np.cos(a)*.9;zz=w*1.25*np.sin(a)
        B.ell((x,y,zz),(.016,.026,.016) if i%3 else (.0165,)*3,.005,rot(0,-a,g.uniform(-.7,.7)))
    return B
def heros():
    """tête de bronze du monument aux Héros de la Résistance"""
    B=Bloc((-.20,-.34,-.20),(.20,.20,.18),.0030)
    with B.pose():visage(B,0,nez=1.25,joue=-.6);calotte(B,1.20,front=.086,tempe=.035,am=.0036,fr=8,raie=.05)
    B.tube([(0,-.12,-.03),(0,-.30,-.035)],[.060,.072],.04)
    for s in SY:B.tube([(s*.020,-.235,.022),(s*.075,-.265,.0),(s*.10,-.30,-.03)],[.012,.013,.012],.03)
    B.gonfle(lambda P:-.0014*bruit(P,75.),(-.2,-.34,-.2),(.2,.2,.18));B.champ(lambda P:P[...,1]+.285,(-.2,-.4,-.2),(.2,-.2,.2),.004,-1);return B
def khatchkar():
    """stèle à croix fleurie : arc polylobé, croix aux branches tréflées, palmes, rosace, bandes d'entrelacs"""
    B=Bloc((-.62,-.04,-.20),(.62,2.60,.26),.0085);B.boite((0,1.05,0),(.54,1.05,.14),.008);B.boite((0,2.32,.02),(.585,.225,.185),.012,.004)
    X,Y,Q=(lambda P:P[...,0]),(lambda P:P[...,1]),(lambda P:P[...,2]>.05);z=lambda f,lo=(-.6,0,.05),hi=(.6,2.56,.26):B.gonfle(lambda P:f(P)*Q(P),lo,hi)
    st=lambda v,e=.006:np.clip(v/e,-1,1)*.5+.5
    def niche(P):x,y=X(P),Y(P);r=np.hypot(x,y-1.62);t=np.arctan2(y-1.62,x);R=.295+.026*np.abs(np.sin(t*4));d=np.where(y>1.62,R-r,.30-np.abs(x));return .030*st(d)*st(y-.62)
    z(niche)
    def croix_(P):
        x,y=np.abs(X(P)),Y(P);v=np.maximum(.034-x,-1)*1.;d=np.minimum(v+.0,np.minimum(y-.72,1.84-y));d=np.maximum(d,np.minimum(.034-np.abs(y-1.42),.215-x))
        for cx,cy in((.0,1.86),(.225,1.42),(.0,.72)):
            for a in(-.8,0,.8):b=dict([((0.,1.86),np.pi/2),((.225,1.42),0.),((0.,.72),-np.pi/2)])[(cx,cy)]+a;d=np.maximum(d,.030-np.hypot(x-abs(cx+.045*np.cos(b)) if cx==0 and False else np.abs(X(P))-(cx+.045*np.cos(b)) if cx else X(P)-.045*np.cos(b),y-cy-.045*np.sin(b)))
        return -.030*st(d)+.007*st(.012-x)*st(1.80-y)*st(y-.76)
    z(croix_)
    def palmes(P):x,y=np.abs(X(P)),Y(P);d=.026-np.abs(np.hypot(x-.33,y-.98)-.24);return -.018*st(d)*st(.29-x)*st(x-.05)*st(1.16-y)*st(y-.72)
    z(palmes)
    def rosace(P):r=np.hypot(X(P),Y(P)-.36);t=np.arctan2(Y(P)-.36,X(P));return st(.245-r)*(-.022+.014*np.abs(np.sin(t*8+r*26))*st(r-.05)+.018*st(.012-np.abs(r-.21)))
    z(rosace)
    def bord(P):x,y=np.abs(X(P)),Y(P);return st(.105-np.abs(x-.425))*st(y-.05)*st(2.05-y)*(.012-.012*np.abs(np.sin(x*62+np.sin(y*31)*1.7)*np.sin(y*31+np.sin(x*50))))
    z(bord)
    def haut(P):x,y=X(P),Y(P);u=(x+.54)%.27-.135;r=np.hypot(u,y-2.24);return .016*st(.105-r)*st(y-2.17)-.020*st(.045-np.hypot(u,y-2.255))+.012*st(.012-np.abs(y-2.42))+.010*np.abs(np.sin(x*48))*st(.045-np.abs(y-2.475))
    z(haut);return B
FIG=dict(heros=(heros,7000),khatchkar=(khatchkar,22000),volute=(volute,5000),aubanel=(aubanel,9000),roumanille=(roumanille,9000),perdiguier=(perdiguier,9000),requien=(requien,8000),compagnon=(compagnon,17000),flutiste=(flutiste,15000),athlete=(athlete,15000),antique=(antique,14000),lyre=(lyre,16000),melpomene=(melpomene,16000))
if __name__=='__main__':
    import cv2;os.makedirs('sculpt',exist_ok=True)
    for n in sys.argv[1:]:
        t=time.time();B=FIG[n][0]();v,f,N,A=B.maille(FIG[n][1],.7);np.savez('sculpt/%s.npz'%n,v=v,f=f,n=N,a=A);im=B.image(2);pr=B.image(0) if 0 else None;D=B.D;B.D=np.swapaxes(D,0,2)[::-1] if 0 else D;C=Bloc.__new__(Bloc);C.h=B.h;C.D=np.swapaxes(D,0,2);p2=C.image(2);h=900;r=lambda q:cv2.resize(q,None,fx=h/q.shape[0],fy=h/q.shape[0],interpolation=cv2.INTER_AREA if q.shape[0]>h else cv2.INTER_CUBIC);cv2.imwrite('sculpt/%s.jpg'%n,np.hstack([r(im),r(p2)]));print(n,len(f),'%.0f s'%(time.time()-t))
