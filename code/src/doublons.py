# murs communs aux deux secteurs : choisit lequel les dessine -> data/doublons.json et gare/data/doublons.json
import pickle,sys,numpy as np
sys.path.insert(0,'gare/src');import devantures as d
L=lambda p:[w for q in pickle.load(open(p,'rb')) if isinstance(q,list) and q and 'N' in q[0] for w in q]
G,C=L('gare/data/walls.pkl'),L('data/walls.pkl');D=np.array([-50.,-742.])
mg=np.array([(w['a']+w['c'])/2+D for w in G]);mc=np.array([(w['a']+w['c'])/2 for w in C]);RC=pickle.load(open('data/fac/releve.pkl','rb'));RG=pickle.load(open('gare/data/fac/releve.pkl','rb'))
n=0
for j,w in enumerate(C):
    k=np.where((np.hypot(*(mg-mc[j]).T)<.6))[0]
    for i in k:
        if abs(G[i]['L']-w['L'])<.6 and G[i]['N']@w['N']>.9:
            n+=1
            if ('g',i) in d.FAC or ('c',j) in d.FAC or w['L']>8 and(j in RC or i in RG) and mc[j][0]>-120:print('gare',i,i in RG,'centre',j,j in RC,'L %.1f'%w['L'],'y gare %.0f'%(mc[j][1]+742),'vis',G[i].get('vis'),w.get('vis'))
print(n,'murs communs')
import json
MC,MG=({k%100000 for k in pickle.load(open(p+'data/fac/plan.pkl','rb'))['murs']} for p in('','gare/'))
MG|=set(json.load(open('gare/data/doublons.json')));MC|=set(json.load(open('data/doublons.json')))-set() if False else set()
S=dict(g=set(),c=set())
for j,w in enumerate(C):
    for i in np.where((np.hypot(*(mg-mc[j]).T)<.6))[0]:
        i=int(i)
        if abs(G[i]['L']-w['L'])<.6 and G[i]['N']@w['N']>.9:
            f=(i in MG,j in MC);g_=f[1] and not f[0] if f[0]!=f[1] else f[0] and not(('g',i) in d.FAC or (i in RG and j not in RC))
            S['g' if g_ else 'c'].add(i if g_ else j)
# mur plat d'un secteur recouvert à 85 % ou plus par des façades détaillées de l'autre, même coupées autrement
def couvert(P,dp,dessines,R,dr,vus):
    o=set();A=[(i,R[i]['a']+dr,R[i]['c']+dr,R[i]['N']) for i in vus if i<len(R)]
    Ma=np.array([(a+c)/2 for _,a,c,_ in A])
    for j,w in enumerate(P):
        if j in dessines or w['L']<.9:continue
        a0=w['a']+dp;u=(w['c']-w['a'])/w['L'];s=0.
        for k in np.where(np.hypot(*(Ma-(a0+u*w['L']/2)).T)<40)[0]:
            _,a,c,n=A[k]
            if n@w['N']<.97 or max(abs((a-a0)@w['N']),abs((c-a0)@w['N']))>.35:continue
            q=sorted(((a-a0)@u,(c-a0)@u));s+=max(0,min(q[1],w['L'])-max(q[0],0))
        if s>.85*w['L']:o.add(j)
    return o
Z=np.zeros(2);x=couvert(C,Z,MC|set(S['c']),G,D,MG-S['g']);y=couvert(G,D,MG|set(S['g']),C,Z,MC-S['c']);print('recouverts',len(x),len(y));S['c']|=x;S['g']|=y
json.dump(sorted(S['g']),open('gare/data/doublons.json','w'));json.dump(sorted(S['c']),open('data/doublons.json','w'));print({k:len(v) for k,v in S.items()},2515 in S['c'],[(round(float(mc[j][0])),round(float(mc[j][1]))) for j in sorted(S['c'],key=lambda j:-C[j]['L'])[:12]])
