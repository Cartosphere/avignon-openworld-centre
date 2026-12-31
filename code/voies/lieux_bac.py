"""deux entrées de plus dans la liste des lieux de la visite : le bac et les péniches (à relancer si site/data/lieux.json est refait)"""
import json
p='site/data/lieux.json';L=json.load(open(p,encoding='utf8'));N=[['Bac du Rocher des Doms',181.4,273.9,176.1,302,18.3],['Péniches du quai de la Ligne',595.6,227,626.4,232.4,18.8]];L=[l for l in L if l[0] not in{n[0] for n in N}]
i=[l[0] for l in L].index('Quai de la Ligne')+1;L[i:i]=N;json.dump(L,open(p,'w',encoding='utf8'),ensure_ascii=False);print(len(L),'lieux')
