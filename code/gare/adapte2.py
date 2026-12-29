import re
e=open("src/export.py",encoding="utf8").read();e=e.replace("844950","845000").replace("6317858","6318600").replace("6317958","6318700").replace("def tf(P):x,y=P[:,0]*k,P[:,1]*k","def tf(P):x,y=(P[:,0]-50)*k,(P[:,1]-742)*k");open("src/export.py","w",encoding="utf8").write(e)
s=open('src/scene.py',encoding='utf8').read()
s=re.sub(r"SKIP=\{148,379\};MONU=\{2,1,891,892,893\};TOURS=\{[^}]*\}","SKIP=set();MONU=set();TOURS={i for i,b in enumerate(B) if b['nature']=='Tour, donjon'};GARE=[i for i,b in enumerate(B) if b['P'].area>3000 and -330<b['P'].centroid.y<-300 and abs(b['P'].centroid.x+40)<40]",s)
a=s.index("clamp(B[895],np");b=s.index("\n",a);s=s[:a]+"pass"+s[b:]
s=s.replace("or i in(292,43)","or i in GARE").replace("if i==895","if i==-1").replace("if i==369","if i==-1").replace("w['b']==369","w['b']==-1").replace("w['b']==895","w['b']==-1").replace("PAL={2,1,891,892,893}","PAL=TOURS").replace("|{292}","")
s=s.replace("haute=pal and (z_>zm_+4 or z_>66)","haute=True")
a=s.index("M.cathedrale(s);");b=s.index("# murs de soutènement du rocher",a)
s=s[:a]+"\nM.remparts(s,REM,np.array([18,60.]))\nimport gare_modele as GM\nGM.gare(s,float(M.sol(-20.,-309.)[0]),(lambda t,q,z,N,l,h:F3.pose(t,q,z,float(np.arctan2(N[1],N[0])),(1,l,h),1)) if F3 else None)\n"+s[b:]
a=s.index("r=RELIEF['D'];uD,ND");b=s.index("\n",a);s=s[:a]+s[b:]
s=s.replace("(v[:,0]+472)/800,(v[:,1]+462)/900","(v[:,0]+472)/884,(v[:,1]+462)/984")
_a="    if iw in CV or w['b'] in SKIP or (CENTRE and HO.remplace(w)):continue\n";assert s.count(_a)==1
s=s.replace(_a,_a+"    if w['b'] in GARE and w['N'][1]>.7 and -39<(w['a'][0]+w['c'][0])/2<-3:continue\n",1)
open('src/scene.py','w',encoding='utf8').write(s)
m=open('src/monuments.py',encoding='utf8').read();m=m.replace('+420)/.5','+462)/.5').replace('+430)/.5','+472)/.5').replace('1639','1967').replace('1599','1767').replace('+419.5','+461.5').replace('+429.5','+471.5');m=m.replace("zt=min(zt,28.2)","zt=min(zt,zb0_+9.5) if (zb0_:=float(sol(*((p+q)/2-N*4))[0])) else zt");open('src/monuments.py','w',encoding='utf8').write(m)
s=open('src/solmasque.py',encoding='utf8').read()
a=s.index("L=[['Place du Palais'");b=s.index("\n",a)
s=s[:a]+"L=[['Gare Centre',-22,-278,-21,-316,34,30],['Porte de la République',-14,-196,-17,-218,26,40],['Cours Jean-Jaurès',10,-60,14,0,27,40],['Rue de la République',18,170,22,260,26,40]]"+s[b:]
a=s.index("O.insert(1,[");b=s.index("json.dump(O",a);s=s[:a]+s[b:]
a=s.index("enc=[(");b=s.index("]",a);s=s[:a]+"enc=[(-394,-186),(-300,-196),(-218,-202),(-107,-213),(-31,-218),(-5,-221),(132,-238),(242,-229),(394,-184),(394,394),(-394,394)"+s[b:]
open('src/solmasque.py','w',encoding='utf8').write(s)
s=open('src/rue.py',encoding='utf8').read()
s=s.replace("# devantures voiturables","""# parvis de la gare (d'après les vues de référence) : oliviers en pot, bancs rouges, bornes
for x in np.arange(-66,46,7.):
    for y in(-300.,-290.):
        for q,n_,a in((np.array([x,y]),'olivier',0),(np.array([x+3.5,y]),'banc_rouge',np.pi/2)):
            if n_=='banc_rouge' and int(x)%2:continue
            if libre(q,2.5) and CH.distance(Point(q))>1.2:pose(n_,q,a,1,0)
# devantures voiturables""",1)
open('src/rue.py','w',encoding='utf8').write(s)
s=open('src/scene.py',encoding='utf8').read();s=s.replace("\nimport palais as PL","\nPL=None",1);open('src/scene.py','w',encoding='utf8').write(s)
