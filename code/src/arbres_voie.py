"""Gabarit des voies : aucun feuillage bas dans une rue ouverte aux voitures. Le houppier est resserré, et l'arbre retiré s'il pousse dans la chaussée. À relancer après chaque export.
usage : arbres_voie.py [écrire]   lit auto.json et les arbres.json de chaque secteur"""
import json,sys,os,numpy as np
from shapely.geometry import LineString
from shapely import STRtree,Point
O=dict(centre=(0,0),gare=(-50,-742),est=(734,-350),ouest=(-742,-50),sudest=(734,-1134),lyon=(1518,-350),sudouest=(-834,-834),ile=(42,742),villeneuve=(-742,734),ligne=(734,434))
J=json.load(open('site/data/auto.json',encoding='utf8'));L=[];W=[]
for r in J['rues']:
    q=np.cumsum(np.array(r[5:]).reshape(-1,2),0)/10
    if len(q)>1 and r[0]!=6:L.append(LineString(q));W.append(max(1.5,min(float(r[2])/2,3.5)))
T=STRtree(L);W=np.array(W)
for s,(ox,oy) in O.items():
    f='site/data/'+('' if s=='centre' else s+'/')+'arbres.json'
    if not os.path.exists(f):continue
    A=json.load(open(f));B=[];ret=res=0
    for a in A:
        if len(a)!=5:B.append(a);continue
        x,y,h,r=a[0]+ox,-a[2]+oy,a[3],a[4];p=Point(x,y);i=T.query(p.buffer(r+3.5));d=min((L[k].distance(p)-W[k] for k in i),default=99.)
        if h>=9.5 or d>=r*1.05:B.append(a);continue   # un grand arbre a son houppier au-dessus du gabarit
        if d<.5:ret+=1;continue
        res+=1;B.append([*a[:4],round(max(.6,d*.95),2)])
    print(s,len(A),'retirés',ret,'resserrés',res)
    if len(sys.argv)>1:json.dump(B,open(f,'w'),separators=(',',':'))
