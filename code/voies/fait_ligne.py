"""scene.py et solmasque.py du carré de la porte de la Ligne, à partir de ceux de l'ouest"""
import sys,json,os,re;sys.path.insert(0,'voies');from secteurs import S
k='ligne';q=S[k];X,Y=q['o'];a,b=q['d'];s=open('ouest/src/scene.py',encoding='utf8').read().replace('844258',str(X)).replace('6318550',str(Y)).replace('data/ouest/','data/ligne/')
def r(x,y):
    global s
    assert s.count(x)==1,(s.count(x),x[:80]);s=s.replace(x,y)
V=[('../data/bat.pkl',0,0),('../est/data/bat.pkl',734,-350),('../ile/data/bat.pkl',42,742)]
r("(('../data/bat.pkl',742,50),('../gare/data/bat.pkl',692,-692))",repr(tuple((d,x-a,y-b) for d,x,y in V)))
# les 8 premiers mètres à l'ouest appartiennent au centre, le coin nord-ouest à l'île
r("box(-391.5,-391.5,391.5,391.5)","box(-384,-391.5,391.5,391.5)");r('g.difference(box(300,-400,400,-300))','g')
r("RP.place(s,REM,(700,-300),B,M.sol,lambda p:\"arc\")","RP.place(s,REM,(-20,-900),B,M.sol,lambda p:\"nu\" if PL_.lisse(p[0]) else \"arc\")")
i=s.index("import portes_ville as PV_;");j=s.index('\n',i);s=s[:i]+"import porte_ligne as PL_;PL_.place(s,lambda x,y:float(np.ravel(M.sol(float(x),float(y)))[0]),GM.texte)"+s[j:]
r("print('bâtiments laissés aux secteurs voisins',len(SKIP))","import porte_ligne as PL_;SKIP|={i for i,b in enumerate(B) if PL_.est(b)};print('bâtiments laissés aux secteurs voisins',len(SKIP))")
r("if b['nature']=='Tour, donjon'}","if b['nature']=='Tour, donjon' and i not in SKIP}")
r("import oulle as OU;A=OU.arbres(A);import royaume as RY;A=RY.arbres(A)","A=PL_.arbres(A)")
r("INST=RY.mobilier(OU.mobilier(INST,_z));OU.place(s,_z,F3 is None);RY.place(s,_z,F3 is None)","INST=PL_.mobilier(INST)")
r("for h in getattr(g,'geoms',[g]) if h.length>1]\n","for h in getattr(g,'geoms',[g]) if h.length>1];import porte_ligne as PL_;REM=PL_.coupe(REM)\n")
r("v,F=T['v'].astype('f8'),T['f']\n","sys.path.append('../src');import quai_ligne as QL_;T=QL_.terrain(T,734,434);v,F=T['v'].astype('f8'),T['f']\n")
r("# --- bâti\n","QL_.place(s,734,434,'owf' in sys.argv)\n# --- bâti\n")
r("A=PL_.arbres(A)","import passages_fer as PF_;import bateaux as BX_;A=BX_.arbres(PF_.sans_arbres(PL_.arbres(A),'ligne'),734,434)")
r("for m_,V,F,C in RU['mailles']:","for m_,V,F,C in PF_.sans_voirie(RU['mailles'],'ligne'):")
r("INST=PL_.mobilier(INST)","import bateaux as BX_,signaux_quai as SX_;BX_.place(s,734,434,_z,F3.SIG if F3 else None,F3 is None);SX_.place(s,734,434,RU['ch'],_z,F3.SIG if F3 else None,'../site/data/ligne/feux.json' if F3 else None);INST=QL_.lampes(QL_.hors(PF_.sans_mobilier(PL_.mobilier(INST),'ligne'),734,434),734,434,RU['ch']);PF_.place(s,'ligne',None,F3 is None)")
open('ligne/src/scene.py','w',encoding='utf8').write(s)
m=open('ligne/src/solmasque.py',encoding='utf8').read();m=re.sub(r"^enc=.*$","enc=[(900,900),(901,900),(901,901)]",m,flags=re.M);m=re.sub(r"^L=\[.*$","L=[]",m,flags=re.M);open('ligne/src/solmasque.py','w',encoding='utf8').write(m)
open('ligne/data/halles_grappes.json','w').write('[]')
p='ligne/data/osm_rue.json';t='ligne/data/osm_rue_tout.json'
if not os.path.exists(t):os.replace(p,t)
E=json.load(open(t,encoding='utf8'));K=[e for e in E if not(e['type']=='way' and 'highway' in e.get('tags',{}) and e['tags'].get('bridge') not in(None,'no'))];json.dump(K,open(p,'w',encoding='utf8'),ensure_ascii=False);print('voies',len(E),len(K))
