"""scene.py, solmasque.py et portée des ponts pour chacun des trois secteurs, à partir de ceux de l'ouest"""
import sys,json,os,re;sys.path.insert(0,'voies');from secteurs import S
TOUS=[('data',0,0,0),('gare/data',-50,-742,1),('est/data',734,-350,2),('ouest/data',-742,-50,3)]+[(k+'/data',*q['d'],q['n']) for k,q in S.items()]
LX={k:[] for k in S}
for k,q in S.items():
    if k not in sys.argv[1:]:continue
    X,Y=q['o'];a,b=q['d'];s=open('ouest/src/scene.py',encoding='utf8').read().replace('844258',str(X)).replace('6318550',str(Y)).replace('data/ouest/','data/%s/'%k)
    def r(x,y):
        global s
        assert s.count(x)==1,(k,s.count(x),x[:60]);s=s.replace(x,y)
    vois=tuple(('../'+d+'/bat.pkl',x-a,y-b) for d,x,y,n in TOUS if n<q['n'] and abs(x-a)<900 and abs(y-b)<900)
    r("(('../data/bat.pkl',742,50),('../gare/data/bat.pkl',692,-692))",repr(vois))
    r("import oulle as OU;A=OU.arbres(A)","import passages_fer as PF_;A=PF_.sans_arbres(A,'%s')"%k)
    r("INST=OU.mobilier(INST,_z);OU.place(s,_z,F3 is None)","INST=PF_.sans_mobilier(INST,'%s');PF_.place(s,'%s',_z,F3 is None)"%(k,k))
    r("for m_,V,F,C in RU['mailles']:","for m_,V,F,C in PF_.sans_voirie(RU['mailles'],'%s'):"%k)
    r("RP.place(s,REM,(700,-300),B,M.sol,lambda p:\"arc\")","RP.place(s,REM,(700,100),B,M.sol,lambda p:\"arc\" if p[1]>0 else \"plat\")")
    if k=='sudouest': # pont de l'Europe
        r("A=PF_.sans_arbres(A,'sudouest')","A=PF_.sans_arbres(A,'sudouest');import europe as EU;A=EU.arbres(A)");r("in PF_.sans_voirie(RU['mailles'],'sudouest'):","in EU.sans_voirie(PF_.sans_voirie(RU['mailles'],'sudouest')):");r("INST=PF_.sans_mobilier(INST,'sudouest');","INST=EU.mobilier(PF_.sans_mobilier(INST,'sudouest'));EU.place(s,_z,F3 is None);")
    if 'g.difference(box(300,-400,400,-300))' in s:s=s.replace('g.difference(box(300,-400,400,-300))','g')
    open(k+'/src/scene.py','w',encoding='utf8').write(s)
    m=open(k+'/src/solmasque.py',encoding='utf8').read();m=re.sub(r"^enc=.*$","enc="+repr([(396,-99),(369,-93),(329,-70),(285,-41),(194,7),(188,69),(186,118),(201,178),(232,238),(283,296),(320,329),(345,378),(358,396),(396,396)] if k=='sudouest' else [(900,900),(901,900),(901,901)]),m,flags=re.M);m=re.sub(r"^L=\[.*$","L="+repr(LX[k]),m,flags=re.M);open(k+'/src/solmasque.py','w',encoding='utf8').write(m)
    open(k+'/data/halles_grappes.json','w').write('[]')
    p=k+'/data/osm_rue.json';t=k+'/data/osm_rue_tout.json'
    if os.path.exists(p):
        if not os.path.exists(t):os.replace(p,t)
        E=json.load(open(t,encoding='utf8'));K=[e for e in E if not(e['type']=='way' and 'highway' in e.get('tags',{}) and e['tags'].get('bridge') not in(None,'no'))];json.dump(K,open(p,'w',encoding='utf8'),ensure_ascii=False);print(k,'voies',len(E),len(K),'voisins',vois)
