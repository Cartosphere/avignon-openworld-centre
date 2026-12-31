p='src/passages_fer.py';s=open('ref/passages_fer_avant_voies.py',encoding='utf8').read()
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:90]);s=s.replace(a,b)
r("OFF=dict(gare=(-50.,-742.),est=(734.,-350.))","OFF=dict(gare=(-50.,-742.),est=(734.,-350.),sudest=(734.,-1134.),lyon=(1518.,-350.),sudouest=(-834.,-834.))")
r("aile=(8.,6.,3.,3.),zmin=24.4,ext=14.,trot=(1.3,0)),\n]","aile=(8.,6.,3.,3.),zmin=24.4,aussi=('lyon',),trot=(1.3,0)),\n]\n"+'''def cote(A,e):
    """parallèle à l'axe, e mètres à gauche (négatif : à droite)"""
    A=np.array(A,float);d=np.gradient(A,axis=0);d/=np.hypot(*d.T)[:,None];return [tuple(q) for q in A+np.c_[-d[:,1],d[:,0]]*e]
def ajoute(n,s,arr,g=None,d=None,axe=None,l=None,**k):
    """arr : arêtes des tabliers, deux points chacune ; elles sont prolongées jusqu'aux deux rives. l : largeurs à gauche et à droite de l'axe.
    Fractions de largeur (piles, voûtes) : 0 rive droite, 1 rive gauche ; la clé est le numéro du tablier."""
    if axe:g,d=cote(axe,l[0]),cote(axe,-l[1])
    def coupe(e,L):
        a,b=np.array(e,float);u=(b-a)/np.hypot(*(b-a));q=LineString([a-u*25,b+u*25]).intersection(LineString(L));q=min(getattr(q,'geoms',[q]),key=lambda t:t.distance(Point((a+b)/2)));return (q.x,q.y)
    P.append(dict(n=n,s=s,g=g,d=d,T=[(coupe(e,g),coupe(e,d)) for e in arr],**k))
tous=lambda n,*q:{i:list(q) for i in range(n)}
ajoute("avenue de l'Arrousaire",'sudest',[((349,-1066.1),(363,-1066.1)),((360,-1087.2),(371.5,-1087.2))],g=[(354.2,-1055.),(361.2,-1066.),(371.,-1087.3),(374.6,-1094.)],d=[(343.6,-1055.),(350.2,-1066.),(360.9,-1087.3),(364.8,-1094.)],
  zr=18.,h=4.1,mur='pierre',aile=(4.,2.5,5.,4.),zmin=22.2,trot=(2.2,1.))
ajoute('avenue des Sources','sudest',[((559,-1039),(579,-1033.3)),((566.5,-1064.7),(588,-1062.2))],g=[(571.5,-1026.),(574.2,-1034.5),(583.6,-1062.5),(587.6,-1072.)],d=[(561.5,-1027.),(564.,-1037.5),(572.3,-1064.5),(575.8,-1074.)],
  zr=18.4,h=4.1,mur='pierre',aile=(4.,3.,4.,5.),zmin=22.4,trot=(1.9,1.5))
ajoute('avenue de la Trillade, nord','sudest',[((664.5,-999.5),(681.5,-992)),((673,-1007.6),(686.5,-1001))],axe=[(666,-987.5),(670,-992),(681.5,-1010),(686,-1016.5)],l=(3.7,4.9),zr=18.4,h=4.1,mur='pierre',aile=(5.,3.,3.,3.),zmin=22.4,trot=(.7,1.9))
ajoute('avenue de la Trillade, sud','sudest',[((698,-1039.6),(709,-1038.4)),((702.3,-1048.6),(714,-1047.2))],axe=[(696,-1031),(699.5,-1036),(709.5,-1052),(713,-1057)],l=(5.2,4.4),zr=18.4,h=4.1,mur='pierre',aile=(4.,3.,4.,4.),zmin=22.4,trot=(2.1,.9))
ajoute('avenue Pierre Semard, nord','sudest',[((771,-940.5),(789.5,-925.5)),((775.5,-947.5),(795.5,-933))],axe=[(768.8,-916),(780,-934),(792.2,-952.5)],l=(9.4,9.4),zr=18.7,h=4.,mur='pierre',aile=(3.,3.,3.,4.),zmin=22.4,trot=(2.5,1.2),piles={0:[(.468,.532)]},feux=(.25,.75))
ajoute('avenue Pierre Semard, sud','sudest',[((834.5,-1023),(859,-1019.7)),((836.5,-1032.7),(864,-1029.5))],axe=[(838.5,-1014.5),(842,-1019),(855,-1035),(860,-1041.5)],l=(8.,6.6),zr=18.8,h=4.,zt={0:23.95},mur='pierre',aile=(4.,3.,5.,4.),zmin=22.6,trot=(2.4,1.2))
ajoute('route de Montfavet','sudest',[((946.5,-758.5),(923,-794)),((956,-762),(929,-798.5))],axe=[(922,-775.9),(937.3,-780.8),(954,-786.1)],l=(13.6,12.),zr=19.2,h=4.,zt={0:23.95},mur='pierre',aile=(4.,4.,4.,4.),zmin=22.6,trot=(5.4,4.),
  piles={0:[(.165,.215),(.44,.498),(.72,.775)]},voutes={0:[(0.,.165,2.2),(.775,1.,1.7)]},feux=(.33,.61))
ajoute('avenue de la Folie','lyon',[((1147.3,-317.4),(1142.3,-331)),((1152.4,-319.2),(1148.4,-333.2)),((1157.6,-322),(1152.4,-334.6)),((1163.3,-323.3),(1158.6,-336.3)),((1172,-325.6),(1168.2,-338.6)),((1177.6,-327.4),(1173.6,-340.8))],
  axe=[(1136,-316),(1145,-319.2),(1163,-325.5),(1176,-330.1),(1185,-333.2)],l=(2.7,12.),zr=19.3,h=(5.1,6.9,3.95),mur='beton',aile=(3.,3.,3.,3.),zmin=23.,trot=(.5,0),blanc=1.9,
  piles={0:[(0,.155),(.375,.52)],1:[(0,.155),(.375,.55),(.96,1.)],2:[(0,.155),(.375,.52)]},voutes={0:[(.155,.375,1.2)],1:[(.155,.375,1.2),(.55,.96,3.2)],2:[(.155,.375,1.2)]},feux=(.76,))
ajoute('avenue du Cimetière','lyon',[((1169.2,-261),(1167,-266.6)),((1174.1,-262.8),(1172.2,-268.6)),((1177.7,-265.4),(1175.9,-271)),((1183.3,-266.8),(1181.4,-273.5)),((1190.2,-272.2),(1188.6,-277.5)),((1196,-273.7),(1194.2,-280))],
  axe=[(1160,-260.6),(1167.5,-263),(1175,-266.7),(1203,-280.6)],l=(2.9,3.2),zr=19.4,h=(4.8,6.4,3.75),mur='beton',aile=(3.,3.,3.,3.),zmin=23.,trot=(.6,.6),blanc=1.7,piles={1:[(0,.06),(.94,1.)]},voutes={1:[(.06,.94,3.2)]},feux=(.5,))
ajoute('traverse du Chemin de fer','lyon',[((1173.8,-247),(1172.8,-254)),((1203.6,-250),(1202.8,-258))],axe=[(1166,-250.2),(1172.4,-250.3),(1205,-254.3),(1210,-254.9)],l=(1.6,1.6),zr=19.3,h=3.3,mur='beton',aile=(2.,2.,2.,2.),zmin=22.,trot=(0,0),voutes={0:[(0,1.,1.5)]},feux=(.5,))
ajoute('route de Lyon','lyon',[((1233.8,-102),(1228.1,-115)),((1239.3,-101.6),(1234.2,-114.4)),((1240.5,-101.5),(1235.4,-114.2)),((1246.3,-101),(1241.6,-113.7)),((1251.9,-100.3),(1247.2,-113)),((1259.1,-99.6),(1253.9,-112.5))],
  axe=[(1222,-109.2),(1232,-107.5),(1266,-103.3),(1271,-102.8)],l=(5.1,7.1),zr=18.9,h=(6.5,6.5,4.35),mur='beton',aile=(4.,4.,3.,3.),zmin=23.,trot=(2.2,1.6),blanc=2.2)
ajoute('avenue Eisenhower','sudouest',[((-606,-1093.4),(-585,-1093.6)),((-619,-1132),(-593,-1130)),((-619.2,-1132.4),(-593,-1130.4)),((-625.4,-1147.9),(-594.6,-1141.3)),((-625.6,-1148.3),(-594.7,-1141.7)),((-630.6,-1157.8),(-597.2,-1150.4))],
  g=[(-582.5,-1083.),(-585.8,-1093.5),(-589.4,-1111.),(-592.9,-1131.),(-594.7,-1141.5),(-597.4,-1151.),(-598.6,-1154.5)],d=[(-602.2,-1083.),(-605.3,-1093.5),(-611.5,-1112.),(-618.5,-1131.),(-626.,-1148.2),(-630.8,-1158.),(-632.2,-1161.)],
  zr=17.6,h=(3.95,4.1,4.1),mur='pierre',aile=(4.,3.,3.,3.),zmin=21.8,trot=(2.2,2.),piles={0:[(0,.32),(.60,.655)]},voutes={0:[(.32,.60,1.6)]},col=(.42,7.,.42),cold=(1,2),colf=.63,zt={2:22.6},viaduc=(((-625.6,-1148.3),(-594.7,-1141.7)),((-629.4,-1155.6),(-596.6,-1148.2)),27.35,1.5),feux=(.46,.84))''')
r('def __init__(o,q):\n        ox,oy=OFF[q[\'s\']]','def __init__(o,q,sect=None):\n        ox,oy=OFF[sect or q[\'s\']]')
r("        if q['s']!=sect:continue\n        o=Rue(q);N=niveaux","        if sect not in(q['s'],*q.get('aussi',())):continue\n        o=Rue(q,sect);N=niveaux")
r("Z=unary_union([Rue(q).poly.buffer(1.6) for q in P if q['s']==sect])","Z=unary_union([Rue(q,sect).poly.buffer(1.6) for q in P if sect in(q['s'],*q.get('aussi',()))])")
r("def bandes():",'''def sans_mobilier(I,sect):
    """retire bancs, bornes, lampadaires… tombés dans une rue sous les voies"""
    Z=unary_union([Rue(q,sect).poly.buffer(.6) for q in P if sect in(q['s'],*q.get('aussi',()))]);shapely.prepare(Z);n=sum(map(len,I.values()));I={k:[q for q in v if not Z.contains(Point(q[0],q[1]))] for k,v in I.items()};print('mobilier retiré des passages',n-sum(map(len,I.values())));return I
def sans_voirie(M,sect):
    """retire bordures et trottoirs calculés sur le terrain : le passage pose les siens"""
    Z=unary_union([Rue(q,sect).poly.buffer(.15) for q in P if sect in(q['s'],*q.get('aussi',()))]);shapely.prepare(Z)
    for m,V,F,C in M:
        V,F=np.asarray(V),np.asarray(F);c=V[F][:,:,:2].mean(1);k=~shapely.contains(Z,shapely.points(c))
        if k.any():yield m,V,F[k],C
def zone(q):
    """emprise (repère centre) où le pont simplifié du décor lointain laisse la place au pont modelé"""
    ox,oy=OFF[q['s']];return shapely.affinity.translate(Rue(q).poly.buffer(4.),ox,oy)
def bandes():''')
# hauteurs par tablier
r("zz=[y if y is not None else zz[1-i] for i,y in enumerate(zz)];assert","zz=[y if y is not None else zz[1-i] if zz[1-i] is not None else np.zeros(int(m.sum())) if a//2 in q.get('zt',{}) else None for i,y in enumerate(zz)];assert")
r("k=len(o.S);zs=lambda t:np.interp(t,o.S,N)","k=len(o.S);zs=lambda t:np.interp(t,o.S,N);HL=[q['h'][i] if isinstance(q['h'],tuple) else q['h'] for i in range(len(o.T)//2)]")
r("zsou=lambda S:zs(S)+q['h']","zsou=lambda S:zs(S)+HL[a//2]")
r("TZ[a//2]=[(lambda y,x:(lambda t:float(np.interp(t,x,y))))(y,o.S[m]) for y in zz]","TZ[a//2]=[(lambda y,x:(lambda t:float(np.interp(t,x,y))))(y if a//2 not in q.get('zt',{}) else y*0+q['zt'][a//2],o.S[m]) for y in zz]")
r("dans=any(min(o.K[a])-.2<=x<=max(o.K[a+1])+.2 for a in range(0,len(o.K),2))","dq=[a//2 for a in range(0,len(o.K),2) if min(o.K[a])-.2<=x<=max(o.K[a+1])+.2 and a//2 in q.get('cold',range(9))];dans=len(dq)>0")
r("z=zs(S);zt_=z+q['h']","z=zs(S);zt_=z+HL[dq[0]]")
r("c=np.array(o.at(S)[0])\n","c=np.array(o.at(S)[0]) if 'colf' not in q else np.array(o.D.interpolate(S,normalized=True).coords[0])*(1-q['colf'])+np.array(o.G.interpolate(S,normalized=True).coords[0])*q['colf']\n")
r("h=q['h']-.12","h=(q['h'][a//2] if isinstance(q['h'],tuple) else q['h'])-.12")
r("cote=(.5,) if o.w.mean()<7 else (.16,.84)","cote=q['feux'] if 'feux' in q else (.5,) if o.w.mean()<7 else (.16,.84)")
r("h=(q['h'][a//2]","h=(q['h'][a//2]",1)
# bande blanche au pied des murs
i=s.index("u=o.S[i]*o.L;om_=.60");j=s.index("face(s,MA,b[i],b[i+1]",i);e=s.index("\n",j);L=s[j:e]
s=s[:j]+"lh=(lambda h:lambda x:h[0]+(h[1]-h[0])*x/max(1e-6,np.hypot(*(b[i+1]-b[i]))))(h);bl=q.get('blanc',0) if min(h)-N[i]>3.4 else 0\n                if bl:face(s,MA,b[i],b[i+1],lambda x:N[i]-.4,lambda x:N[i]+bl,[],o.m[i],tuple(np.array((.86,.85,.81))*om_),u)\n                "+L.replace("lambda x:N[i]-.4,","(lambda x:N[i]+bl) if bl else (lambda x:N[i]-.4),").replace("(lambda h:lambda x:h[0]+(h[1]-h[0])*x/max(1e-6,np.hypot(*(b[i+1]-b[i]))))(h)","lh")+s[e:]
# piles et voûtes, juste avant les luminaires
r("        # luminaires sous les tabliers (disposition supposée)",'''            kd=a//2;mel=lambda d_,g_,f:d_*(1-f)+g_*f;fin=((TR[0],-1),(TR[-1],1));axe_=lambda S,de:(lambda v_:v_/np.hypot(*v_))((o.at(min(1,S+.02))[0]-o.at(max(0,S-.02))[0])*de)
            for f0,f1 in q.get('piles',{}).get(kd,()):
                for (d0,g0,Sa),(d1,g1,Sb) in zip(TR[:-1],TR[1:]):
                    for f_,sg in((f0,-1),(f1,1)):
                        if f_<.001 or f_>.999:continue
                        a_,b_=mel(d0,g0,f_),mel(d1,g1,f_);l_=max(1e-6,np.hypot(*(b_-a_)));zb=lambda x:zs(Sa)-.3+(zs(Sb)-zs(Sa))*x/l_;vers=(a_+b_)/2+(g0-d0)*sg;bl=q.get('blanc',0)
                        if bl:face(s,MA,a_,b_,zb,lambda x:zb(x)+.3+bl,[],vers,(.56,.55,.53),Sa*o.L)
                        face(s,MA,a_,b_,(lambda x:zb(x)+.3+bl) if bl else zb,lambda x:zb(x)+.3+HL[kd]+.36,[],vers,tuple(np.array(CO)*.64),Sa*o.L)
                for (d_,g_,S),de in fin:
                    n_=axe_(S,de);a_,b_=mel(d_,g_,f0),mel(d_,g_,f1);face(s,MA,a_,b_,lambda x:zs(S)-.3,lambda x:zsou(S)+.02,[],(a_+b_)/2+n_*5,tuple(np.array(CO)*.96));u=(b_-a_)/np.hypot(*(b_-a_))
                    if pie and np.hypot(*(b_-a_))<3:J.poutre([*(a_-u*.12+n_*.05),zsou(S)-.16],[*(b_+u*.12+n_*.05),zsou(S)-.16],.34,.3,(.50,.47,.41))
            for f0,f1,zn in q.get('voutes',{}).get(kd,()):
                th=np.linspace(0,np.pi,11 if leger else 19)
                def sec(d_,g_,S):a_,b_=mel(d_,g_,f0),mel(d_,g_,f1);c=(a_+b_)/2;w=np.hypot(*(b_-a_));u=(b_-a_)/w;zr=zs(S);fl=min(1.,(HL[kd]-.12-zn)/(w/2));return [np.r_[c+u*w/2*x,z] for x,z in [(1,zr-.3)]+[(np.cos(t),zr+zn+w/2*fl*np.sin(t)) for t in th]+[(-1,zr-.3)]],np.array([*c,zr+zn*.8])
                for (d0,g0,Sa),(d1,g1,Sb) in zip(TR[:-1],TR[1:]):
                    (A0,ce),(A1,_)=sec(d0,g0,Sa),sec(d1,g1,Sb);cu=0.
                    for i in range(len(A0)-1):
                        l_=np.linalg.norm(A0[i+1]-A0[i]);Q=np.array([A0[i],A0[i+1],A1[i+1],A1[i]]);uv=np.array([[Sa*o.L,cu],[Sa*o.L,cu+l_],[Sb*o.L,cu+l_],[Sb*o.L,cu]])/2.2;cu+=l_
                        if np.cross(Q[1]-Q[0],Q[2]-Q[0])@(ce-Q.mean(0))<0:Q,uv=Q[::-1],uv[::-1]
                        s.quad(MA,Q,uv,np.repeat([tuple(np.array(CO)*(.66 if 0<i<len(A0)-2 else .60))],4,0))
                for (d_,g_,S),de in fin:
                    a_,b_=mel(d_,g_,f0),mel(d_,g_,f1);w=np.hypot(*(b_-a_));zr=zs(S);fl=min(1.,(HL[kd]-.12-zn)/(w/2));T_=Polygon(np.r_[[[w,zr-1]],np.c_[w/2+w/2*np.cos(th),zr+zn+w/2*fl*np.sin(th)],[[0,zr-1]]]).buffer(0);n_=axe_(S,de);face(s,MA,a_,b_,lambda x:zr-.3,lambda x:zsou(S)+.02,[T_],(a_+b_)/2+n_*5,tuple(np.array(CO)*.96))
                    if pie or w>4: # rouleau de claveaux, léger relief
                        for t0_,t1_ in zip(th[:-1],th[1:]):f_=lambda t:[*(a_+(b_-a_)*(.5+(.5+.17/w)*np.cos(t))+n_*.03),zr+zn+(w/2*fl+.17)*np.sin(t)];J.poutre(f_(t0_),f_(t1_),.12,.34,(.52,.49,.43) if pie else (.47,.46,.43))
        if q.get('viaduc'): # tablier supérieur, au-dessus du premier niveau
            e0,e1,zv,ep=q['viaduc'];L_=[np.array(e,float)-OFF[q['s']] for e in(e0,e1)];L_=[(lambda u,e:np.array([e[0]-u*3.,e[1]+u*3.]))((e[1]-e[0])/np.hypot(*(e[1]-e[0])),e) for e in L_];Q=np.array([L_[0][0],L_[0][1],L_[1][1],L_[1][0]]);ce=Q.mean(0)
            for z,sg in((zv,1),(zv-ep,-1)):
                A=np.c_[Q,np.full(4,z)];A=A if np.cross(A[1]-A[0],A[2]-A[0])[2]*sg>0 else A[::-1];s.quad('sol' if sg>0 else 'enduit',A,None,np.repeat([(.45,.44,.41) if sg<0 else (1.,1.,1.)],4,0))
            for i in(0,2):a_,b_=Q[i],Q[(i+1)%4];n_=(a_+b_)/2-ce;n_/=np.hypot(*n_);face(s,'enduit',a_,b_,lambda x:zv-ep,lambda x:zv+.25,[],(a_+b_)/2+n_*9,tuple(np.array(BETON)*1.02));J.poutre([*a_,zv+.3],[*b_,zv+.3],.45,.14,(.50,.49,.46));garde(J,a_,b_,zv+.36,zv+.36,leger)
            for x in(.12,.5,.88):
                for e in(.25,.75):c=(L_[0][0]*(1-x)+L_[0][1]*x)*(1-e)+(L_[1][0]*(1-x)+L_[1][1]*x)*e;J.rev(c,[(.45,22.5),(.45,zv-ep-.5),(.7,zv-ep-.1),(1e-3,zv-ep)],8 if leger else 16,(.50,.49,.46))
        # luminaires sous les tabliers (disposition supposée)''')
open(p,'w',encoding='utf8').write(s)
