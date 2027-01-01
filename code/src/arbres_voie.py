"""Gabarit des voies : le feuillage bas est remonté au-dessus des rues ouvertes aux voitures (3,3 m) et des trottoirs (2,3 m) ; l'arbre dont le LiDAR place le houppier au-dessus de la chaussée est replanté au bord, côté le plus proche (ôté si la place manque).
Les coordonnées de arbres.json sont celles de la page (ville entière, repère tourné de la convergence des méridiens) dans tous les secteurs. À relancer après chaque export.
usage : arbres_voie.py [écrire]   lit auto.json et les arbres.json ; sixième valeur ajoutée : bas du houppier (m), ou -1 pour un arbre ôté avec son tronc"""
import json,sys,os,pickle,numpy as np
from shapely.geometry import LineString
from shapely import STRtree,Point,affinity
SECT=dict(centre=(0,0),gare=(-50,-742),est=(734,-350),ouest=(-742,-50),sudest=(734,-1134),lyon=(1518,-350),sudouest=(-834,-834),ile=(42,742),villeneuve=(-742,734),ligne=(734,434))
J=json.load(open('site/data/auto.json',encoding='utf8'));L=[];W=[];N=[];PI=[]
for r in [*J['rues'],*J.get('pietonnes',[])]:
    q=np.cumsum(np.array(r[5:]).reshape(-1,2),0)/10
    if len(q)>1 and r[0]!=6 and not J['noms'][r[4]].startswith('Pont '):L.append(LineString(q));W.append(max(1.3,min(float(r[2])/2,3.5)) if r[0]!=7 else 1.2);N.append(J['noms'][r[4]]);PI.append(r[0]==7)
CA,CB=.9997124573502831,.022875006495194558;C2=CA*CA+CB*CB
def plan(X,Z):return (CA*X+CB*Z)/C2,(CB*X-CA*Z)/C2   # page -> Lambert centré (inverse de M dans visite/main.js)
def page(x,y):return CA*x+CB*y,CB*x-CA*y
T=STRtree(L);W=np.array(W);PI=np.array(PI)
def bas(h,r,s):
    """hauteur des premières feuilles à la distance s du tronc (mêmes formules que visite/main.js et platanes.js)"""
    if 5.2<h<=11 and r>1.4 and .19<r/h<.62:return max(1.9,h*.26)*.85
    if 11<h<32 and r>3.4 and r/h>.2:return h*.3
    th=min(h*.35,4.5)*.75;a=max(r,h*.16)*1.06;y=(h-th)/2;return th+y*(1-np.sqrt(max(0,1-(s/a)**2)))
def libre(q,k0=.7):
    i=T.query(q.buffer(5));return all(PI[k] or L[k].distance(q)-W[k]>=k0 for k in i) and not len(BT.query(q.buffer(.8),predicate='intersects')) and all(q.distance(PT[j])>3.2 for j in TA.query(q.buffer(3.2)) if j not in OT)
def replante(j,p,k):
    """premier point libre à partir du bord de chaussée, du côté du tronc puis en face"""
    s=L[k].project(p);a=np.array(L[k].interpolate(max(0,s-.5)).coords[0]);b=np.array(L[k].interpolate(min(L[k].length,s+.5)).coords[0]);u=(b-a)/max(1e-6,np.hypot(*(b-a)));v=np.array([-u[1],u[0]]);o=np.array(L[k].interpolate(s).coords[0]);c=np.sign(np.dot([p.x-o[0],p.y-o[1]],v)) or 1
    for m in np.arange(.8,4.1,.4):
        for g in(c,-c):
            for e in(0,1.5,-1.5):
                q=Point(*(o+v*g*(W[k]+m)+u*e))
                if q.distance(p)<7.5 and libre(q) and all(q.distance(z)>3.2 for z in NV):return q
if __name__=='__main__':
    TOUS={};PT=[];OT=set();NV=[];BA=[];IDX={}
    for s,(ox,oy) in SECT.items():
        TOUS[s]=json.load(open('site/data/'+('' if s=='centre' else s+'/')+'arbres.json'))
        for n_,a in enumerate(TOUS[s]):
            if len(a) in(5,6) and not(len(a)==6 and a[5]<0):IDX[s,n_]=len(PT);PT.append(Point(*plan(a[0],a[2])))
        for b in pickle.load(open(('' if s=='centre' else s+'/')+'data/bat.pkl','rb')):BA.append(affinity.translate(b['P'].buffer(0),ox,oy))
    TA=STRtree(PT);BT=STRtree(BA)
    for s in SECT:
        f='site/data/'+('' if s=='centre' else s+'/')+'arbres.json'
        if not os.path.exists(f):continue
        A=TOUS[s];B=[];n=[0,0,0,0];ot=[];mv=0
        for n_,a in enumerate(A):
            if len(a) not in(5,6):B.append(a);continue
            a=a[:5];(x,y),h,r=plan(a[0],a[2]),a[3],a[4];p=Point(x,y);ra=max(r,h*.16)*1.06+.5;i=T.query(p.buffer(ra+6))
            if not len(i):B.append(a);continue
            k=min(i,key=lambda k:L[k].distance(p)-W[k]);d=L[k].distance(p)-W[k]
            if PI[k] and d<2:B.append(a);continue   # place piétonne : la voiture passe à côté du tronc
            if d<.15:
                B.append([*a,-1]);OT.add(IDX[s,n_]);q=replante(IDX[s,n_],p,k) if h>=5.2 else None
                if q is None:n[0]+=1;ot.append(N[k]);continue
                # l'arbre replanté reçoit un tronc dessiné dans la page : ses proportions entrent dans l'un des deux modèles
                h=max(h,5.3);r=min(max(r,1.5,h*.2),h*.6) if h<=11 else max(r,3.5,h*.21);g_=page(q.x,q.y);a=[round(g_[0],2),a[1],round(g_[1],2),round(h,2),round(r,2)];mv+=1;PT.append(q);x,y,p=q.x,q.y,q;d=L[k].distance(q)-W[k];ra=r*1.06+.5;NV.append(q)
            but=3.3 if d<ra else 2.3 if d<ra+2.5 else 0
            if not but or bas(h,r,d if but>3 else 0)>=but:B.append(a);continue
            if h<but+1.5: # arbuste : resserré sur son pied
                if but<3:B.append(a)
                elif d>.5:n[2]+=1;B.append([*a[:4],round(min(r,max(.35,(d-.3)/1.06)),2)])
                else:n[0]+=1;ot.append(N[k]);B.append([*a,-1])
                continue
            n[1+2*(but<3)]+=1;B.append([*a,but])
        print(s,len(A),'ôtés %d, replantés au bord '%n[0]+str(mv)+', remontés sur chaussée %d, arbustes resserrés %d, remontés sur trottoir %d'%tuple(n[1:]),sorted(set(ot))[:8])
        if len(sys.argv)>1:json.dump(B,open(f,'w'),separators=(',',':'))
