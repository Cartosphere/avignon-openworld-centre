"""Lampadaires des rues et boulevards qui n'en avaient pas. Aucun relevé public à Avignon (OpenStreetMap : 345 lampadaires, aucun jeu sur data.gouv.fr) : positions posées par règle, pas relevées.
Règle : au bord du trottoir (bord de chaussée de profil.png), tous les 28 m environ, en quinconce sur les voies larges ; jamais à moins de 20 m d'une lumière déjà posée, ni sur un tronc, un bâtiment ou une chaussée ; hors agglomération, rien.
-> voies/lampes_voies.json [x, y, axe vers la chaussée, modèle 0 mât de boulevard 1 mât de rue]"""
import json,os,pickle,numpy as np,cv2
from shapely.geometry import LineString,Point
from shapely import STRtree,affinity
from arbres_voie import SECT,plan,J
DE=lambda s:'site/data/'+('' if s=='centre' else s+'/')
LUM=dict(lampadaire=1,candelabre=1,lanterne=1,mat_parvis=1,mat_quai=1,mat_place=1,mat_equerre=1)
E_=[];BA=[];TR=[];PF={}
for s,(ox,oy) in SECT.items():
    ix=json.load(open(DE(s)+'avignon_inst.json'));D=np.fromfile(DE(s)+'avignon_inst.bin','f4').reshape(-1,8)
    for n in LUM:
        if n in ix:a,b=ix[n];E_+=[plan(x,z) for x,z in D[a:a+b][:,[0,2]]]
    for b in pickle.load(open(('' if s=='centre' else s+'/')+'data/bat.pkl','rb')):BA.append(affinity.translate(b['P'].buffer(0),ox,oy))
    TR+=[plan(a[0],a[2]) for a in json.load(open(DE(s)+'arbres.json')) if len(a)>=5 and not(len(a)==6 and a[5]<0)];PF[s]=cv2.imread(DE(s)+'profil.png')
E_=[tuple(map(float,e)) for e in E_];TB=STRtree(BA);TA=STRtree([Point(*p) for p in TR]);HM={s:352 if s=='centre' else 394 for s in SECT}
def bord(P):
    """distance signée au bord de chaussée (m, >0 hors chaussée), nan si aucune rue décrite"""
    P=np.atleast_2d(P);o=np.full(len(P),np.nan)
    for s,c in SECT.items():
        I=PF[s];n=I.shape[0];h=HM[s];q=(np.abs(P-c)<h-2).all(1)&np.isnan(o)
        if q.any():
            u=((P[q,0]-c[0]+h)/(2*h)*n).astype(int).clip(0,n-1);v=((h-(P[q,1]-c[1]))/(2*h)*n).astype(int).clip(0,n-1);g=I[v,u];o[q]=np.where(g[:,2]>=5,g[:,0]/40-3.2,np.nan)
    return o

def libre(p):
    a=np.linspace(0,2*np.pi,8,endpoint=False);b=bord(np.r_[[p],p+.35*np.c_[np.cos(a),np.sin(a)]])
    if (np.nan_to_num(b,nan=9)<.12).any():return False
    b=bord(p+1.1*np.c_[np.cos(a),np.sin(a)])
    if (np.nan_to_num(b,nan=9)<0).sum()>4:return False   # îlot ou pointe entre deux chaussées
    q=Point(*p);return not len(TA.query(q.buffer(1.7),predicate='intersects')) and not len(TB.query(q.buffer(.45),predicate='intersects'))
if __name__=='__main__':
    L=[];R=sorted(J['rues'],key=lambda r:r[0]);lum=list(E_);G={}
    ca=lambda p:(int(p[0]//20),int(p[1]//20))
    for e in lum:G.setdefault(ca(e),[]).append(e)
    def pres(p,d):i,j=ca(p);return any((e[0]-p[0])**2+(e[1]-p[1])**2<d*d for a in(-1,0,1) for b in(-1,0,1) for e in G.get((i+a,j+b),()))
    IN=lambda p:any(max(abs(p[0]-c[0]),abs(p[1]-c[1]))<(346 if s=='centre' else 388) for s,c in SECT.items());ech=0
    for r in R:
        nom=J['noms'][r[4]]
        if r[0]>5 or nom.startswith('Pont '):continue
        q=np.cumsum(np.array(r[5:]).reshape(-1,2),0)/10
        if len(q)<2:continue
        l=LineString(q);W=max(1.3,float(r[2])/2);large=r[0]<=2;pas=14. if large and W>4 else 27.;cote=1
        for k,s in enumerate(np.arange(min(8,l.length/2),l.length,pas)):
            if large and W>4:cote=-cote
            ok=None
            for ds in(0,2,-2,4,-4,6,-6):
                if not 0<s+ds<l.length:continue
                a=np.array(l.interpolate(max(0,s+ds-1)).coords[0]);b=np.array(l.interpolate(min(l.length,s+ds+1)).coords[0]);u=(b-a)/max(1e-6,np.hypot(*(b-a)));n=np.array([-u[1],u[0]]);o=(a+b)/2
                if not IN(o) or not len(TB.query(Point(*o).buffer(150 if nom.startswith(('Boulevard','Quai','Allées')) else 70 if large else 38))):continue
                for c in(cote,-cote):
                    m=np.arange(max(1.2,W-1.5),W+5.5,.1);B_=bord(o+c*n*m[:,None]);h=np.flatnonzero(B_>.02)   # premier point hors chaussée
                    d=(m[h[0]] if len(h) else W)+.42;p=o+c*n*d
                    if pres(p,20 if not(large and W>4) else 19):continue
                    if libre(p):ok=(p,c);break
                if ok:break
            if ok is None:ech+=1;continue
            p,c=ok;v=-c*n;L.append([round(float(p[0]),2),round(float(p[1]),2),round(float(np.arctan2(v[1],v[0])),3),0 if large else 1]);G.setdefault(ca(p),[]).append(tuple(p))
    print('déjà là',len(E_),'posés',len(L),'dont boulevards',sum(x[3]==0 for x in L),'sans place ou déjà éclairé',ech,{s:sum(max(abs(x[0]-c[0]),abs(x[1]-c[1]))<390 for x in L) for s,c in SECT.items()})
    # parc relais de l'île Piot : mâts supposés dans les haies entre deux rangées
    A=[LineString(a) for a in json.load(open('voies/piot_allees.json'))]
    for a,b in((18,3),(3,7),(7,6),(6,8),(8,5),(5,4),(4,19),(17,11),(11,10),(10,9),(9,12),(12,13)):
        for f in(.25,.75):
            p=A[a].interpolate(f,True);z=A[b].interpolate(A[b].project(p));L.append([round((p.x+z.x)/2,2),round((p.y+z.y)/2,2),round(float(np.arctan2(z.y-p.y,z.x-p.x)),3),0])
    json.dump(L,open('voies/lampes_voies.json','w'));print('total',len(L))
