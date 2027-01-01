"""Inscrit dans vie.json les voitures relevées sur l'orthophoto (voies/parcs.json) et écrit lampes.json (voies/lampes_voies.json), avec les hauteurs de sol mesurées dans la visite (doms/hauteurs_parcs.json : 3 valeurs par voiture, 2 par lampadaire).
Part toujours de la sauvegarde ref/parcs_av_vie.json."""
import json,random,collections,numpy as np
from math import cos,sin,atan2,atan,pi
from arbres_voie import page,plan,SECT,J
from shapely.geometry import LineString,Point
from shapely import STRtree
TN={s:np.load(('' if s=='centre' else s+'/')+'data/mnt.npy',mmap_mode='r') for s in SECT}
def perche(x,y,h):
    """vrai si la hauteur mesurée dépasse de 1,3 m le terrain de l'IGN : toit, pont ou talus de la voie ferrée"""
    for s,(ox,oy) in SECT.items():
        m,a,b=(348,430,420) if s=='centre' else (390,472,462)
        if abs(x-ox)<m and abs(y-oy)<m:return h+20-float(TN[s][int(y-oy+b),int(x-ox+a)])>1.3
    return False
random.seed(84);R=json.load(open('voies/parcs.json'));K=R['K'];L=json.load(open('voies/lampes_voies.json'));H=json.load(open('doms/hauteurs_parcs.json'));H=H if isinstance(H,list) else H['h'];assert len(H)==3*len(K)+2*len(L),(len(H),len(K),len(L))
V=json.load(open('ref/parcs_av_vie.json',encoding='utf8'));ote=set(R['ote']);P=V['parc'];A=[P[i:i+5] for i in range(0,len(P),5) if i//5 not in ote];n0=len(A);rej=collections.Counter()
for i,(x,y,a) in enumerate(K):
    h=H[3*i:3*i+3]
    if None in h:rej['voiture sans sol']+=1;continue
    if max(h)-min(h)>.75 or abs(h[1]+h[2]-2*h[0])>.5:rej['voiture sur un relief']+=1;continue
    if perche(x,y,h[0]):rej['voiture perchée']+=1;continue
    p,q=page(x,y)
    if random.random()<.5:a+=pi;h=[h[0],h[2],h[1]]
    p1,q1=page(x+cos(a),y+sin(a));A.append([round(p,2),round(sum(h)/3,2),round(q,2),round(atan2(p1-p,q1-q),3),round(atan((h[2]-h[1])/3.5),3)])
AX=[LineString(np.cumsum(np.array(r[5:]).reshape(-1,2),0)/10) for r in J['rues'] if r[0]!=6 and len(r)>7];TX=STRtree(AX)
def genante(a):
    """voiture garée à moins de 2,2 m de l'axe d'une rue : elle barrerait la chaussée"""
    p=Point(*plan(a[0],a[2]));return any(AX[k].distance(p)<2.2 for k in TX.query(p.buffer(2.3)))
n1=len(A);A=[a for a in A if not genante(a)];rej['voiture sur la chaussée']=n1-len(A)
V['parc']=[v for a in A for v in a];json.dump(V,open('site/data/vie.json','w',encoding='utf8'),separators=(',',':'),ensure_ascii=False)
O=[];n=0;B=3*len(K)
for i,(x,y,a,m) in enumerate(L):
    b,c=H[B+2*i:B+2*i+2]
    if b is None or c is None:rej['mât sans sol']+=1;continue
    if abs(b-c)>.55:rej['mât sur un relief']+=1;continue
    if perche(x,y,b) or(-625<x<-580 and -1165<y<-1085 and b>2):rej['mât perché']+=1;print('perché',round(x),round(y),b);continue
    p,q=page(x,y);p1,q1=page(x+cos(a),y+sin(a));O+=[round(p*10),round((b-.03)*100),round(q*10),round(atan2(-(q1-q),p1-p)*100),m];n+=1
json.dump(O,open('site/data/lampes.json','w'),separators=(',',':'));print('voitures',n0,'->',len(A),'| mâts',n,'|',dict(rej))
