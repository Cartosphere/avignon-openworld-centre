"""Recale les rues de la conduite libre sur le couloir où la voiture passe dans la maquette.
Entrée : doms/couloir.json (relevé par ref/tests/_couloir.js : tous les 2 m, positions latérales libres et hauteur du sol).
Un axe OpenStreetMap peut longer un mur ou un rebord : on suit alors, par programmation dynamique, le passage libre le plus proche, au plus bas et sans marche.
Sortie : site/data/auto.json, mêmes rues, axe recalé là où c'est utile."""
import json,sys,numpy as np
sys.path.insert(0,'voies')
def axe(r):
    x,y=r[5]/10,r[6]/10;P=[(x,y)]
    for i in range(7,len(r),2):x+=r[i]/10;y+=r[i+1]/10;P.append((x,y))
    return np.array(P)
def le_long(P,s):
    D=np.r_[0,np.hypot(*np.diff(P,axis=0).T).cumsum()];return np.c_[np.interp(s,D,P[:,0]),np.interp(s,D,P[:,1])]
def suit(E,N):
    """meilleur passage : liste de (décalage m, hauteur m) ou None par pas"""
    pas=[]
    for k in range(N+1):
        e=E.get(str(k))
        if e is None:pas.append(None);continue
        pas.append([(e[i]/10,e[i+1]/100) for i in range(0,len(e),2) if abs(e[i])<=45])
    bas=[min((h for _,h in p),default=None) if p else None for p in pas]
    out=[None]*(N+1);prev=None;hist=[]
    for k,p in enumerate(pas):
        if not p:hist.append(None);continue
        h=np.array([q[1] for q in p]);o=np.array([q[0] for q in p]);c=np.abs(o)*.55+np.minimum(h-h.min(),3)*.7
        if prev is None:hist.append((p,c,None,None));prev=(k,o,h,c);continue
        k0,o0,h0,c0=prev;g=k-k0;do=np.abs(o[:,None]-o0);dh=np.abs(h[:,None]-h0);T=c0+do*.8+np.where(do>.55*g,12,0)+np.where(dh>.35*g+.1,30,0)
        j=T.argmin(1);c=c+T[np.arange(len(o)),j];hist.append((p,c,j,k0));prev=(k,o,h,c)
    if prev is None:return out
    k=prev[0];j=int(prev[3].argmin())
    while k is not None:
        p,c,b,k0=hist[k];out[k]=p[j]
        if b is None:break
        j=int(b[j]);k=k0
    return out
def traite(J,C):
    R=[];bil=dict(rues=0,recalees=0,bouchees=[]);
    for i,r in enumerate(J['rues']):
        c=C.get(str(i))
        if not c or not c['e']:R.append(r);continue
        N=c['N'];L=c['L'];S=suit(c['e'],N);bil['rues']+=1
        vide=[k for k in range(N+1) if str(k) in c['e'] and not c['e'][str(k)]]
        # au centre, à moins d'un mètre, la voiture tient-elle au niveau de la rue ?
        mal=[k for k in range(N+1) if S[k] and not any(abs(c['e'][str(k)][q])<=10 and abs(c['e'][str(k)][q+1]/100-S[k][1])<.5 for q in range(0,len(c['e'][str(k)]),2))]
        # passages bouchés : au moins deux pas de suite sans place, ailleurs qu'aux extrémités
        run=[];
        for k in vide:
            if run and k==run[-1]+1:run.append(k)
            else:
                if len(run)>1:bil['bouchees'].append((i,run))
                run=[k]
        if len(run)>1:bil['bouchees'].append((i,run))
        if len(mal)<2 or J['noms'][r[4]].startswith('Pont '):R.append(r);continue # les ponts gardent leur axe
        P=axe(r);s=np.arange(N+1)*L/N;Q=le_long(P,s);a=le_long(P,np.clip(s-1.6,0,L));b=le_long(P,np.clip(s+1.6,0,L));u=b-a;u/=np.hypot(*u.T)[:,None]+1e-9
        ks=[k for k in range(N+1) if S[k]];o=np.interp(np.arange(N+1),ks,[S[k][0] for k in ks]);o=np.convolve(np.pad(o,1,'edge'),[.25,.5,.25],'valid')
        # là où l'axe convenait déjà, on le garde
        Z=Q+np.c_[-u[:,1],u[:,0]]*o[:,None]
        mal_=set(mal);z=3 if N>8 else 1
        # raccord en biais aux carrefours ; si l'extrémité elle-même est sur un mur, on commence sur le passage
        d0=0 in mal_ and N>8;d1=(N in mal_ or S[N] is None) and N>8
        V=([] if d0 else [P[0]])+[Z[k] for k in range(1 if d0 else z,N if d1 else N+1-z)]+([] if d1 else [P[-1]]);from shapely.geometry import LineString
        V=np.array(LineString(V).simplify(.25).coords);q=np.round(V*10).astype(int);q=q[np.r_[True,(np.diff(q,axis=0)!=0).any(1)]]
        d=np.diff(q,axis=0);R.append([*r[:5],*q[0].tolist(),*d.ravel().tolist()]);bil['recalees']+=1;bil.setdefault('noms',[]).append((J['noms'][r[4]] or '(sans nom)',r[0],round(float(np.abs(o).max()),1),len(mal)*2))
    return dict(noms=J['noms'],rues=R),bil
# tronçons relevés à la main dans la maquette : l'axe passait dans un contrefort. (rue, point de départ) -> axe libre, en mètres
MAIN={('Rue de la Banasterie',2838,2024):[[283.8,202.4],[283,196.2],[282,188.8],[274.9,125.6],[272.6,120.8],[268,115.5],[265.6,110],[263,103],[260.8,97],[259,90],[257.6,83],[256.6,77],[255,70],[253.5,62],[252.6,54.4]]}
def a_la_main(K):
    for r in K['rues']:
        q=MAIN.get((K['noms'][r[4]],r[5],r[6]))
        if q:q=np.round(np.array(q)*10).astype(int);r[5:]=[*q[0].tolist(),*np.diff(q,axis=0).ravel().tolist()];print('à la main',K['noms'][r[4]])
    return K
if __name__=='__main__':
    J=json.load(open('voies/auto_osm.json',encoding='utf8'));C=json.load(open('doms/couloir.json'))
    K,b=traite(J,C);a_la_main(K);json.dump(K,open('site/data/auto.json','w',encoding='utf8'),ensure_ascii=False,separators=(',',':'))
    print(b['rues'],'rues relevées,',b['recalees'],'recalées');print(sorted(b.get('noms',[]),key=lambda q:-q[3])[:60])
    print('bouchées',len(b['bouchees']))
    for i,run in b['bouchees']:
        r=J['rues'][i];c=C[str(i)];m=le_long(axe(r),[np.mean(run)*c['L']/c['N']])[0];print(' ',J['noms'][r[4]] or '(sans nom)','classe',r[0],m.round().astype(int).tolist(),len(run)*2,'m', 'bout' if run[0]<2 or run[-1]>c['N']-2 else '')
