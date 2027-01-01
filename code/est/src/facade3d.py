"""Façades redessinées en volume à partir du relevé (lecture.py), par famille d'architecture. Les photos ne sont jamais affichées.
Familles : H haussmannien, C classique (XVIIe-XVIIIe), A arcades de la Balance, P maison provençale enduite, M moderne (après 1945)."""
import numpy as np,pickle,os,json,triangle as tr
from shapely.geometry import LineString,Point
from shapely import STRtree
from scipy.spatial import cKDTree
import devantures as DV
hx=lambda s:np.array([int(s[i:i+2],16)/255 for i in(0,2,4)])
MURS=dict(H='E6D9BF DFD3BD D9CFBE E9DFC9 CFC3AE E3D2B0 D8CCBA'.split(),C='D8C8A6 CDBFA2 E0D0AC C6B797 D9CDB4 D2BE97'.split(),A='DCCFB2 D3C6AA E3D8BF CFC0A0'.split(),
 P='E8C98C E3B778 EBD3A6 E9BFA0 D99E78 F0E0C0 E6D6BC D8A46A EFDDB2 DDC3A8 E2A98C F1E8D6 C98F5E D9D0BE'.split(),M='ECE8DE E4DDCF F2EFE8 D8D3C8 E6D8C2 CFCBC2'.split())
VOL=dict(P='6E8CA8 8FA9A0 5D7F6B 7C8F5A A9B8BC 7A3B32 5B4334 4F7C8C B7C2B0 8A9BB0 3F5E52 9A6B45'.split(),C='C9CDC9 E4E2DA AEB8BC B9C0B4 8E9BA3 D6D2C4'.split(),H='E2DFD6 C8CAC6 B4B9B8 9AA3A3'.split(),A='B9A98C C7C6BE 8D9A98 7D6B52'.split(),M='D8D6D0 8A8D8F B5A48A'.split())
PORT=dict(H='2F4A3E 243447 5A2E22 3B3F42 6B4A2E 7A2F2A'.split(),C='6A4528 3E5A6B 54402E 2E4F45 7B5A3A 48586A'.split(),A='6E3228 5A4632 3F4E4A'.split(),P='7B4A2A 45708A 5E7F5C 8C3B2E A07A4C 4E6A78 5A3B28 93A7A0'.split(),M='8C9092 3C4043 B9B6AE'.split())
ENS='1F3A34 5B1E22 23303F 7A5A2A 2B2B2C 8C2F26 C9B58A 3D5A73 5F6B3A E2DCCB 43302A 9A7B4F'.split()
SER=dict(H=['1B1D1E','20302A','2A2C2E'],C=['1C1E1F','26323A','3A3A38'],A=['1E1F20'],P=['1E2021','39443F','4A3A2E','DAD7CE'],M=['6E7274','C9CCCC','3A3D3F'])
BOIS=dict(H='EDEAE2 E3DFD4 D9D3C6'.split(),C='E6E2D6 D8D4C8 B9B6AA 8D7B62'.split(),A='6B5236 8A7350 D9D4C6'.split(),P='F0EEE8 A98A62 7C5A3A E3DDCD 9FB0B5'.split(),M='F2F2F0 45494C 8F9496'.split())
HAUSS={'Rue de la République','Cours Jean Jaurès','Cours Jean-Jaurès',"Place de l'Horloge",'Rue Viala','Boulevard Raspail','Rue Molière','Place Pie','Boulevard Saint-Roch','Avenue du Sept Génie'}
CLASS={'Rue Joseph Vernet','Rue Joseph-Vernet','Rue Petite Fusterie','Rue Saint-Agricol','Rue Dorée','Place du Palais','Rue Violette','Rue Félicien David','Rue de Taulignan'}
pack=lambda c:float((int(np.clip(c[0],0,1)*255+.5)<<16)|(int(np.clip(c[1],0,1)*255+.5)<<8)|int(np.clip(c[2],0,1)*255+.5))
class F3:
    DV=DV
    def __init__(s,W,B,B_mono,TV,kt,rues,seed=5):
        s.R=pickle.load(open('data/fac/releve.pkl','rb')) if os.path.exists('data/fac/releve.pkl') else {};s.W=W;s.TV=TV;s.kt=kt;s.inst={};s.log={};s.cx=None;s.n=dict(lues=0,regle=0,fen=0,fen_vu=0,fam={});s.B=B;s.PV=np.zeros((1,3));s.PP=np.zeros((1,3));s.st={}
        J=json.load(open('data/batiment.json'));J=J if isinstance(J,list) else J['features'];s.date={}
        for f in J:
            d=str(f['properties'].get('date_d_apparition') or '')[:4]
            if d.isdigit():s.date[f['properties']['cleabs']]=int(d)
        s.COM={};s.PLQ={};s.SIG=[];s.V=rues or [];s.tv=STRtree([g for g,_ in s.V]) if s.V else None;s.lu={}
        for i,r in s.R.items():
            b=W[i]['b']
            if b not in s.lu or r['L']>s.R[s.lu[b]]['L']:s.lu[b]=i
        s.bati=DV.bati(W)
        for (q,i),d in DV.FAC.items(): # façades décrites à la main : base du relevé = pied du mur
            if q==DV.SEC and i<len(W):s.R[i]=dict(L=W[i]['L'],z0=W[i]['z0'],etages=[],rdc=[dict(x0=0,x1=.1,t='fenetre')],bandeaux=[],joint=6.,mur=hx(d['mur']).tolist())
    def rue(s,q):
        if s.tv is None:return ''
        j=s.tv.nearest(Point(q));return s.V[j][1] if s.V[j][0].distance(Point(q))<14 else ''
    def style(s,b,w,H):
        """un style par immeuble : tous ses murs partagent matière, teintes, menuiseries et ornements"""
        if b in s.st:return s.st[b]
        g=np.random.default_rng(b*7919+13);d=s.date.get(s.B[b]['id']);r=s.R.get(s.lu.get(b,-1));w_=s.W[s.lu[b]] if b in s.lu else w;ru=s.rue((w_['a']+w_['c'])/2+w_['N']*2)
        if d and d>=1945:f='M'
        elif ru in HAUSS and H>9:f='H'
        elif ru=='Rue de la Balance':f='A' if H>7 and (not d or d<1945) else 'P'
        elif ru in CLASS and H>9.5:f='C'
        elif d and 1855<=d<1945 and H>11.5:f='H'
        elif r and r['joint']>12 and H>9:f='C'
        elif H>13.5 and g.random()<.55:f='C' if g.random()<.6 else 'H'
        else:f='P'
        Z=s.bati.get(b)
        if Z:f=Z['f']
        c=hx(g.choice(MURS[f]));
        if r is not None: # teinte vue : gardée à parité, sauf éclairage nocturne jaune
            m=np.array(r['mur'])
            if m[0]-m[2]<.36:k=.62 if f in 'PC' else .45;y=m.mean();m=np.clip(y+(m-y)*1.35,0,1);c=c*(1-k)+m*k
        c=np.clip(c*g.uniform(.94,1.05),.3,.97);t=dict(f=f,mur=c,ref=r,g=g,taille=f in 'HA' or (f=='C' and g.random()<.75) or bool(r and r['joint']>14))
        if b in getattr(s,'pales',()): # place des Corps-Saints : enduits gris-beige passés, volets clairs
            c=np.clip(np.array([.80,.755,.675])*g.uniform(.88,1.12)*.82+c*.18,.3,.95);t['mur']=c;v0=['AEB8BC','C9CDC9','D6D2C4','9FB2BC','B4B9B8']
        if Z:c=t['mur']=Z['mur'];t['taille']=Z['taille']
        pal=[hx(x) for x in (v0 if b in getattr(s,'pales',()) else VOL[f])];v=None
        if r is not None:
            v=[e['volet'] for e in r['etages'] if 'volet' in e];v=np.median(np.array(v),0) if v else None
        t['volet']=pal[g.integers(len(pal))] if v is None else pal[int(np.argmin([((p-np.clip(v*1.12,0,1))**2).sum()+g.uniform(0,.05) for p in pal]))]
        t['bois']=hx(g.choice(BOIS[f]));t['porte']=hx(g.choice(PORT[f]));t['fer']=hx(g.choice(SER[f]));t['ens']=hx(g.choice(ENS));cl=np.clip(c*1.09+.035,0,.98);t['pierre']=cl if f in 'HCA' else (np.array([.97,.95,.90]) if g.random()<.35 else np.clip(c*.35+np.array([.84,.79,.69])*.65,0,1))
        t['fen']=dict(H='fen_h',C='fen_c',A='fen_c',P='fen_c' if g.random()<.45 else 'fen_p',M='fen_m')[f]
        t['cad']=dict(H=g.choice(['cad_h','cad_f','cad_s']),C=g.choice(['cad_arc','cad_f','cad_s','cad_arc','cad_l']),A='cad_l',P=g.choice(['cad_0','cad_0','cad_b','cad_l']),M='cad_0')[f]
        t['vt']='volet_p' if f in 'HC' or g.random()<.6 else 'volet_b';t['gt']=dict(H='garde_h',C='garde_h' if g.random()<.5 else 'garde_f',A='garde_f',P='garde_f',M='garde_m')[f];t['cad']=Z.get('cad',t['cad']) if Z else t['cad'];t.update({k:(hx(Z[k]) if k in('volet','porte') else Z[k]) for k in('volet','porte','fen') if Z and k in Z});s.st[b]=t;s.n['fam'][f]=s.n['fam'].get(f,0)+1;return t
    def pose(s,t,p,z,a,sc,o,col=None):
        k=16777215. if col is None else pack(col)
        if s.cx:s.cx[2].append((t,float((np.asarray(p)-s.cx[0])@s.cx[1]),float(z),float(sc[1]),float(sc[2]),None if col is None else np.asarray(col).tolist()))
        s.inst.setdefault(t,[]).append((float(p[0]),float(p[1]),float(z),float(a),*map(float,sc),k,int(o)))
    def regle(s,w,H,S_):
        """façade sans photo exploitable : trame propre à la famille"""
        f=S_['f'];g=np.random.default_rng(int(abs(w['a'][0]*97+w['a'][1]*31))%99991);L=w['L'];fh,pas,fw,hf0,rz=dict(H=(3.45,2.55,1.12,2.25,4.1),C=(3.5,3.05,1.12,2.1,4.0),A=(3.2,2.9,1.05,1.7,3.9),P=(2.85,3.3,.92,1.5,3.1),M=(2.8,3.3,1.7,1.35,3.2))[f];pas*=g.uniform(.92,1.12);n=max(1,int((L-.7)/pas)) if L>1.8 else 0;et=[];ns=max(0,int(round((H-rz-.3)/fh)));he=(H-rz-.35)/ns if ns else 0
        for k in range(ns):
            h_=min(hf0*(1 if k<ns-1 else (.78 if f in 'HC' else .8)),he-.95);z0=rz+k*he+(.45 if f in 'HC' and k==0 else .72)
            if h_<.7:continue
            X=[((i+.5)*L/n+(g.normal(0,.16) if f=='P' else 0),fw,0) for i in range(n) if f!='P' or g.random()>.13];
            if not X:continue
            e=dict(z0=z0,z1=z0+h_,w=fw,fen=X)
            if (f=='P' and g.random()<.85) or (f=='C' and g.random()<.5) or (f=='H' and g.random()<.12):e['volet']=1
            if f=='H':e['garde']=2 if k==0 or (k==ns-1 and ns>3) else 1
            elif f=='C' and k==0:e['garde']=2 if g.random()<.3 else 1
            elif f=='M' and L>7:e['garde']=2 if g.random()<.5 else 0
            et.append(e)
        rd=[];com=g.random()<dict(H=.25,C=.25,A=.35,P=.05,M=.2).get(f,0)
        if n and H>2.6:
            d=g.integers(n)
            for i in range(n):
                x=(i+.5)*L/n;q=min(L/n*.44,1.6) if com else .5;rd.append(dict(x0=x-(q if i!=d else .6),x1=x+(q if i!=d else .6),t='porte' if i==d else ('vitrine' if com and q>.75 else 'fenetre'),ens=None,col=[.3,.25,.2]))
        return dict(etages=et,rdc=rd,bandeaux=[rz] if ns and f in 'HC' else [],joint=6.,cov=0,src='regle')
    def commerces(s,r,C,L,lu):
        """rez-de-chaussée recomposé autour des commerces réels ; une vitrine lue sur la photo garde sa place et sa teinte"""
        rd=[dict(q) for q in r['rdc']];new=[]
        for e in C:
            a0,a1=e['x0'],e['x1'];en=None;e['vu']=0
            if lu:
                K=[(min(q['x1'],a1+1)-max(q['x0'],a0-1),q) for q in rd if q['t']=='vitrine'];K=[k for k in K if k[0]>.5*min(k[1]['x1']-k[1]['x0'],a1-a0)]
                if K:
                    q=max(K,key=lambda k:k[0])[1];en=q['ens'];e['vu']=1;v=[f for f in C if f is not e and f['x0']<q['x1'] and f['x1']>q['x0']];x0,x1=q['x0'],q['x1']
                    if v:x0,x1=max(x0,a0),min(x1,a1)
                    if x1-x0>1.6:a0,a1=x0,x1
            new.append(dict(x0=a0,x1=a1,t='vitrine',ens=en,col=[.3,.25,.2],nom=e))
        for n in new:
            o=[]
            for q in rd:
                if q['x1']<=n['x0']+.05 or q['x0']>=n['x1']-.05:o.append(q);continue
                for y0,y1 in((q['x0'],n['x0']-.1),(n['x1']+.1,q['x1'])):
                    if y1-y0>(1.5 if q['t']=='vitrine' else .85):o.append(dict(q,x0=y0,x1=y1))
            rd=o
        return dict(r,rdc=sorted(rd+new,key=lambda q:q['x0']))
    def signe(s,e,p,z,an,l,h,col,fond):s.SIG.append(dict(nom=e['nom'],g=e['g'],p=[float(p[0]),float(p[1]),float(z)],an=an,l=float(l),h=float(h),col=np.round(np.asarray(col,float),3).tolist(),fond=int(fond),vu=int(e.get('vu',0))))
    def facade(s,S,iw,w,zb,tp,zp,a,c,N,sw):
        if float(np.max(zp))-zb<.7 or len(tp)<2:return
        L=w['L'];u=(c-a)/L;b=w['b'];r=s.R.get(iw);lu=r is not None and bool(r['etages'] or r['rdc']);zref=r['z0'] if lu else w['z0'];H=float(np.median(zp))-zref;T=s.style(b,w,H);f=T['f'];g=np.random.default_rng(iw+5)
        if not lu:r=s.regle(w,H,T);s.n['regle']+=1
        else:s.n['lues']+=1
        dv=DV.FAC.get((DV.SEC,iw)) if lu else None
        if dv:r=DV.etages(dv,r)
        CO=[] if dv else s.COM.get(iw,[]);r=s.commerces(r,[e for e in CO if e['vit']],L,lu) if any(e['vit'] for e in CO) else r
        col,cl=T['mur'],T['pierre'];an=float(np.arctan2(N[1],N[0]));top=lambda x:float(np.interp(x,tp,zp));Q=lambda x,e=0.:a+u*x+N*e;pied=lambda x:float(np.median(s.TV[s.kt.query(Q(x,.8),k=3)[1],2]));O=[];s.cx=(np.asarray(a),u,[]);mat='taille' if T['taille'] else 'enduit';im=lambda x0,x1,z0,z1,m=.12:all(x1<o[0]-m or x0>o[1]+m or z1<o[2]-.12 or z0>o[3]+.12 for o in O)
        def ouvre(x0,x1,z0,z1,m=.12):
            if x0<.12 or x1>L-.12 or z1>min(top(x0),top(x1))-.18 or z0<zb+.02 or not im(x0,x1,z0,z1,m):return False
            O.append((x0,x1,z0,z1));return True
        def fen(x,z,l,h,v,cad,t=None):
            s.pose(t or T['fen'],Q(x,-.17),z,an,(1,l,h),v,T['bois']);s.pose('vitre',Q(x,-.19),z,an,(1,l,h),v,T['bois'])
            if cad:s.pose(cad,Q(x),z,an,(1,l,h),v,cl)
        if dv:DV.rdc(s,S,dv,L,u,an,Q,pied,ouvre,O,zref,cl,col,mat,f)
        E_=r['etages'];ne=len(E_)
        for i,e in enumerate(E_):
            z0,z1=e['z0']+zref,e['z1']+zref;h=z1-z0
            if h<.6:continue
            vo='volet' in e and (f!='M' or dv);gd=e.get('garde',0);X=[]
            # ornement hiérarchisé : étage noble mouluré, attique plus simple
            cad=T['cad']
            if f in 'HC' and i==ne-1 and ne>2:cad='cad_l'
            elif f=='H' and i>0 and cad in('cad_f','cad_s'):cad='cad_h'
            if cad=='cad_f' and i==0 and f=='H' and g.random()<.5:alt=True
            else:alt=False
            if h<1.2 and f!='M':cad='cad_0' if f=='P' else 'cad_l'
            for k,(x,l,v) in enumerate(e['fen']):
                l=float(np.clip(l,.65,1.6 if f!='M' else 2.2));x=float(np.clip(x,l/2+.15,L-l/2-.15)) if L>l+.3 else x
                if not ouvre(x-l/2,x+l/2,z0,z1):
                    if dv:print('fenêtre refusée',iw,round(x,2),e['z0'],e['z1'],'haut du mur',round(top(x)-zref,2))
                    continue
                v=int(v and lu);X.append(x);s.n['fen']+=1;s.n['fen_vu']+=v;fen(x,z0,l,h,v,('cad_s' if alt and k%2 else cad))
                if vo:
                    fe=e.get('clos',0) if dv else f=='P' and g.random()<.14 # volets clos
                    for q in(-1,1):
                        if fe:s.pose(T['vt'],Q(x+q*l*.25,-.06),z0,an,(1,l*.5,h),v,T['volet'])
                        elif .02<x+q*l*.77-l*.26 and x+q*l*.77+l*.26<L-.02:s.pose(T['vt'],Q(x+q*(l*.5+.05+l*.25),.035),z0,an,(1,l*.5,h),v,T['volet'])
                if gd==3:s.pose('grille',Q(x,.02),z0,an,(1,l,h),v,T['fer'])
                elif gd==1 or(gd==0 and h>2.35 and not dv):s.pose(T['gt'],Q(x,.07 if f!='H' else .10),z0,an,(1,l*1.06,min(.98,h*.5)),v,T['fer'])
            if gd==2 and len(X)>1:
                x0,x1=max(.1,min(X)-1.1),min(L-.1,max(X)+1.1)
                if f=='C' and x1-x0>8: # balcon d'apparat, centré sur trois travées
                    m=sorted(X)[len(X)//2];x0,x1=max(.1,m-3.6),min(L-.1,m+3.6)
                n=max(1,int(round((x1-x0)/1.5)));S_=(x1-x0)/n;s.pose('dalle',Q((x0+x1)/2),z0-.05,an,(1,x1-x0,1),1,cl)
                for k in range(n):s.pose(T['gt'],Q(x0+(k+.5)*S_,.78),z0-.02,an,(1,S_,.98),1,T['fer'])
                if f in 'HC':
                    for k in range(n+1):s.pose('console',Q(min(x1-.12,max(x0+.12,x0+k*S_))),z0-.2,an,(1,1,1),1,cl)
        lim=min([e['z0'] for e in E_],default=H-.4)-.25
        for q in r['rdc']:
            x0,x1=max(.15,q['x0']),min(L-.15,q['x1']);t=x1-x0
            if t<.65:continue
            zs=max(pied((x0+x1)/2),zb+.03);hm=min(zref+lim-zs,top((x0+x1)/2)-zs-.3);v=int(lu)
            if hm<1.9:continue
            if q['t']=='vitrine' or (f=='A' and t>1.2):
                en=T['ens'];ok=0;nm=q.get('nom');gn=np.random.default_rng(sum(map(ord,nm['nom']))*31+7) if nm else None
                if nm:en=hx(gn.choice(ENS))
                if q['ens'] and lu:m=np.array(q['ens']);y=m.mean();m=np.clip(y+(m-y)*1.8,.05,.92);en=m if np.ptp(m)>.10 else en*.65+m*.35
                if nm and nm.get('ens'):en=np.array(nm['ens'],float)
                n=max(1,int(np.ceil(t/(4.3 if f!='A' else 3.2))));p=t/n;hv=min(3.0 if f in 'HA' else 2.7,hm-(.62 if f!='A' else .3))
                if hv<1.8:hv=hm-.12
                if nm and hm-hv<.5 and hm-.5>=1.75:hv=hm-.5
                for k in range(n):
                    y0,y1=x0+k*p+.14,x0+(k+1)*p-.14
                    if f=='A':m=(y0+y1)/2;q_=min(y1-y0,2.7)/2;y0,y1=m-q_,m+q_
                    if ouvre(y0,y1,zs+.02,zs+hv):
                        ok+=1;s.pose('vitrine',Q((y0+y1)/2,-.14),zs,an,(1,y1-y0,hv),v,en*.55 if f!='M' else T['fer']);s.pose('vitre_b',Q((y0+y1)/2,-.18),zs,an,(1,y1-y0,hv),v,DV.genre(nm))
                        if f=='A':s.pose('cad_gr',Q((y0+y1)/2),zs,an,(1,y1-y0,hv),v,cl)
                if ok and hm-hv>.4 and f!='A':
                    e=min(.6,hm-hv-.08);X0,X1=x0,x1
                    if f=='H': # devanture en applique : coffre bois sur toute la largeur
                        for k in range(n+1):s.bloc(Q(x0+k*p,.07),an,.13,.09,zs,zs+hv+.05,en*.9)
                    s.cx[2].append(('ens',(X0+X1)/2,zs+hv+.04,t+.1,e,en.tolist()));s.boite(S,Q((X0+X1)/2,.11),u,t/2+.12,.12,zs+hv+.04,zs+hv+.04+e,en);s.boite(S,Q((X0+X1)/2,.16),u,t/2+.18,.18,zs+hv+.04+e,zs+hv+.11+e,en*.8)
                    if nm:s.signe(nm,Q((X0+X1)/2,.236),zs+hv+.04+e/2,an,t+.2,e,en,1)
                elif ok and nm and hm-hv>.2:s.signe(nm,Q((x0+x1)/2,.02),zs+hv+.06+min(.36,hm-hv-.08)/2,an,t,min(.36,hm-hv-.08),cl if T['taille'] else col,0)
                elif nm:s.n['sans_place']=s.n.get('sans_place',0)+1
                if ok and nm and (nm['g'] in('pharmacy','chemist','tobacco') or 'tabac' in nm['nom'].lower()) and nm['g']!='chemist':s.signe(dict(nm,g='croix' if nm['g']=='pharmacy' else 'carotte'),Q(min(L-.25,x1+.1),.62),zs+max(hv+.35,2.75),an,.8,.8,en,1)
            elif q['t']=='porte':
                l=float(np.clip(t,.9,1.9 if f in 'HC' else 1.15));x=(x0+x1)/2;h=min((2.9 if f in 'HC' else 2.2) if l>1. else 2.25,hm-.1)
                if ouvre(x-l/2,x+l/2,zs+.02,zs+h):
                    big=l>1.35;s.pose('porte_c' if big or f in 'HC' else ('porte_v' if f=='M' or g.random()<.25 else 'porte_s'),Q(x,-.2),zs,an,(1,l,h),v,T['porte']);s.pose('cad_gr' if f in 'CA' and big else ('cad_pp' if f!='M' else 'cad_pm'),Q(x),zs,an,(1,l,h),v,cl)
            else:
                l=float(np.clip(t,.6,1.3));x=(x0+x1)/2;h=min(1.75 if f in 'HC' else 1.25,hm-1.15)
                if h>.6 and ouvre(x-l/2,x+l/2,zs+1.,zs+1.+h):
                    fen(x,zs+1.,l,h,v,'cad_l' if f in 'HCA' else 'cad_0')
                    if f!='M' and (f!='P' or g.random()<.6):s.pose('grille',Q(x,.02),zs+1.,an,(1,l,h),v,T['fer'])
        # théâtres et hôtels : lettres posées sur le mur, entre deux rangs de fenêtres ; plaques de rue
        for e in CO:
            if e['vit']:continue
            h=.40;l=min(L-.4,h*.62*len(e['nom'])+.3);x=float(np.clip((e['x0']+e['x1'])/2,l/2+.15,max(l/2+.15,L-l/2-.15)));zg=pied(x)
            for z in np.arange(zg+3.,min(top(x)-.6,zg+7.5),.12):
                if im(x-l/2,x+l/2,z-.26,z+.26):O.append((x-l/2,x+l/2,z-.26,z+.26,1));s.signe(e,Q(x,.02),z,an,l,h,cl if T['taille'] else col,0);break
            else:s.n['sans_place']=s.n.get('sans_place',0)+1
        if dv:O+=[(e[1],e[2],e[3]+zref,e[4]+zref,1) for e in dv['e'] if e[0]=='A' and e[3]>1.9]+[(e[1]-e[8]/2,e[1]+e[8]/2,e[2]+zref-e[4]/2,e[2]+zref+e[4]/2,1) for e in dv['e'] if e[0]=='T'] # plaques de rue hors des enseignes
        for x,n in s.PLQ.get(iw,[]):
            x=float(np.clip(x,1.3,L-1.3)) if L>3.2 else x;zg=pied(x) # hors du chaînage d'angle
            for dz in(2.6,2.9,3.2,3.6,2.35):
                if .3<x<L-.3 and zg+dz+.3<top(x) and im(x-.32,x+.32,zg+dz-.2,zg+dz+.2):s.signe(dict(nom=n,g='plaque'),Q(x,.015),zg+dz,an,.62,.36,[.1,.1,.1],1);break
        O=[o for o in O if len(o)==4]
        # mur percé
        k=0;v=np.r_[np.c_[[tp[0],tp[-1]],[zb,zb]],np.c_[tp,zp][::-1]];k=np.r_[True,np.hypot(*np.diff(v,axis=0).T)>1e-4];v=v[k]
        if np.hypot(*(v[0]-v[-1]))<1e-4:v=v[:-1]
        D=s.log[iw]=dict(L=float(L),z0=float(zb),z1=float(np.max(zp)),col=col.tolist(),cl=cl.tolist(),f=f,taille=T['taille'],it=s.cx[2],bd=[]);bd=D['bd'];s.cx=None
        if len(v)<3:return
        V=[v];Sg=[(i,(i+1)%len(v)) for i in range(len(v))];o=len(v);Ho=[]
        for x0,x1,z0,z1 in O:S.trous.append([[*Q(x0),z0],[*Q(x1),z0],[*Q(x1),z1],[*Q(x0),z1]] if sw else [[*Q(x1),z0],[*Q(x0),z0],[*Q(x0),z1],[*Q(x1),z1]])
        for x0,x1,z0,z1 in O:V.append(np.array([[x0,z0],[x1,z0],[x1,z1],[x0,z1]]));Sg+=[(o+i,o+(i+1)%4) for i in range(4)];o+=4;Ho.append(((x0+x1)/2,(z0+z1)/2))
        d=dict(vertices=np.concatenate(V),segments=np.array(Sg))
        if Ho:d['holes']=np.array(Ho)
        t=tr.triangulate(d,'p');q=t['vertices'][:,:2];F=t['triangles'];p=q[F];ar=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]);F=np.where((ar>0)[:,None]==sw,F,F[:,::-1]);P=np.c_[a+q[:,:1]*u,q[:,1]];sal=np.clip((q[:,1]-w['z0'])/2.2,0,1)[:,None];Cc=np.repeat(col[None],len(P),0)*(.86+.14*sal);S.add(mat,P,F,np.c_[q[:,0],q[:,1]]/(3.2 if f!='H' else 4.),Cc)
        re_=cl if f in 'HCA' else col
        for x0,x1,z0,z1 in O:
            for (xa,za,xb,zb_),sh in(((x0,z0,x1,z0),1.),((x1,z0,x1,z1),.82),((x1,z1,x0,z1),.7),((x0,z1,x0,z0),.82)):
                A=[[*Q(xa),za],[*Q(xa,-.3),za],[*Q(xb,-.3),zb_],[*Q(xb),zb_]];S.quad(mat,A[::-1] if sw else A,np.array([[0,0],[.1,0],[.1,.1],[0,.1]]),np.repeat((re_*sh)[None],4,0))
        zmin=zp.min()
        # couronnement selon la famille
        for t0,t1,y0,y1 in zip(tp[:-1],tp[1:],zp[:-1],zp[1:]):
            if t1-t0<1.2 or abs(y1-y0)>.35 or y0-zb<3:continue
            z=min(y0,y1);m,h2=(t0+t1)/2,(t1-t0)/2;B_=lambda e,d_,q0,q1,cc=cl:(bd.append((t0,t1,q0,q1,np.asarray(cc).tolist())),s.boite(S,Q(m,e),u,h2,d_,q0,q1,cc))
            if f=='H':
                B_(.10,.13,z-.62,z-.5);B_(.30,.32,z-.22,z-.02);B_(.12,.14,z-.5,z-.4)
                n=max(1,int(2*h2/.55))
                for k in range(n):s.pose('modillon',Q(t0+(k+.5)*2*h2/n),z-.22,an,(1,1,1),1,cl)
            elif f=='C':B_(.08,.1,z-.42,z-.28);B_(.17,.19,z-.28,z-.14);B_(.26,.28,z-.14,z-.02)
            elif f=='A':B_(.10,.12,z-.26,z-.02)
            elif f=='P':
                n=max(1,int(round(2*h2)));B_(.07,.08,z-.30,z-.04,np.array([.80,.62,.48]))
                for k in range(n):s.pose('genoise',Q(t0+(k+.5)*2*h2/n),z-.34,an,(1,2*h2/n,1),1,hx(('D9A27C','C98B66','E0B492')[b%3]))
            else:B_(.03,.05,z-.10,z+.05,np.array([.80,.80,.78]))
        if f in 'HC' and L>5 and zmin-zref>8: # chaînes d'angle
            nz=int((zmin-.7-zref-.2)/.42)
            for k in range(nz):
                for x_ in(0,1):
                    l_=.62 if k%2 else .42;xa=0. if x_==0 else L-l_-.02;za=zref+.1+k*.42
                    if dv and any(xa<o[1]+.05 and xa+l_+.02>o[0]-.05 and za<o[3] and za+.4>o[2] for o in O):continue
                    s.bloc(Q(l_/2+.02 if x_==0 else L-l_/2-.02,.02),an,l_/2,.045,zref+.1+k*.42,zref+.1+k*.42+.385,cl*(.97 if k%2 else 1.))
            bd+= [(.02,.55,zref+.1,zmin-.7,cl.tolist()),(L-.55,L-.02,zref+.1,zmin-.7,cl.tolist())]
        # soubassement
        if f in 'HP' and L>2 and (f=='H' or b%3==0):
            xs=sorted([(o[0],o[1]) for o in O if o[2]<zref+1.]);x_=.02;so=cl*.93 if f=='H' else col*.78
            for p0,p1 in xs+[(L-.02,L)]:
                if p0-x_>.3:zq=pied((x_+p0)/2);s.bloc(Q((x_+p0)/2,.04),an,(p0-x_)/2-.02,.05,zb,max(zb+.1,zq+.55),so)
                x_=max(x_,p1)
        # gouttières et descentes d'eau pluviale : une par façade, à l'écart des ouvertures
        if f!='M' and L>3.5 and zmin-zref>4.5:
            q_=s.cx;s.cx=None;zc=(.60,.62,.62) if b%4 else tuple(np.clip(col*.86,0,1));eg=dict(H=.66,C=.58,A=.27,P=.36).get(f,.13)
            for t0,t1,y0,y1 in zip(tp[:-1],tp[1:],zp[:-1],zp[1:]):
                if t1-t0>1.2 and abs(y1-y0)<=.35:s.pose('gouttiere',Q((t0+t1)/2,eg),min(y0,y1)-.03,an,(1,t1-t0,1),1,zc)
            for x_ in((.22,L-.22) if b%2 else (L-.22,.22)):
                if all(x_<o[0]-.14 or x_>o[1]+.14 for o in O):
                    zp_=pied(x_);zh=top(x_)-(.32 if f!='A' else .16)
                    if zh-zp_>4:s.pose('tuyau',Q(x_,.10),zp_+1.55,an,(1,1,zh-zp_-1.55),1,zc);s.pose('tuyau',Q(x_,.10),zp_-.05,an,(1.12,1.12,1.65),1,(.20,.21,.20) if b%3 else zc)
                    break
            s.cx=q_
        for z in r['bandeaux']:
            if f in 'PM' and not(f=='P' and b%4==0):continue
            z+=zref
            if zb+2<z<zmin-.9 and all(not(o[2]-.05<z+.1 and o[3]+.05>z-.1) for o in O) and L>2.5:e=.05 if f!='H' else .08;bd.append((0,L,z-.09,z+.09,cl.tolist()));s.bloc(Q(L/2,e*.6),an,L/2,e,z-.09,z+.09,cl)
    def bloc(s,p,an,a,b,z0,z1,col):
        q=s.cx;s.cx=None;s.pose('bloc',p,z0,an,(2*b,2*a,z1-z0),1,np.clip(col,0,1));s.cx=q
    def boite(s,S,c,u,a,b,z0,z1,col):
        from prim import rect
        r=rect(c,u,a,b);C=np.repeat(np.clip(np.asarray(col),0,1)[None],4,0);uv=np.array([[0,0],[.12,0],[.12,.1],[0,.1]])
        for i in range(4):p,q=r[i],r[(i+1)%4];S.quad('enduit',[[*p,z0],[*q,z0],[*q,z1],[*p,z1]],uv,C)
        S.quad('enduit',[[*p,z1] for p in r],uv,C);S.quad('enduit',[[*p,z0] for p in r[::-1]],uv,C*.75)
def protos(*_):
    """modules unitaires (x sortant, y largeur 1, z hauteur 1), blancs : la teinte vient de chaque instance"""
    from proto import M
    P={};K=(1.,1.,1.);D=(.72,.72,.72)
    def f(m,y0,y1,z0,z1,x,e,c=K):m.box((x+e/2,(y0+y1)/2,(z0+z1)/2),(e,y1-y0,z1-z0),c,True)
    def poly(m,pts,x,e,c=K): # polygone convexe extrudé (pts en y,z)
        n=len(pts);A=[[x+e,*p] for p in pts];B=[[x,*p] for p in pts];m.add(A,[[0,i,i+1] for i in range(1,n-1)],c)
        for i in range(n):j=(i+1)%n;m.add([B[i],B[j],A[j],A[i]],[[0,1,2],[0,2,3]],np.array(c)*.93)
    def arc(m,x,e,z0,fl,y=.5,n=7,ep=None): # écoinçons d'un linteau cintré : z0 naissance, fl flèche
        t=np.linspace(-1,1,n);zz=z0+fl*np.sqrt(np.maximum(0,1-t**2)) if ep=='pc' else z0+fl*(1-t**2)
        for i in range(n-1):poly(m,[(t[i]*y,zz[i]),(t[i+1]*y,zz[i+1]),(t[i+1]*y,1.),(t[i]*y,1.)],x,e)
    def ouvrant(vm,hz,imp=None):
        m=M()
        for q in((-.5,-.43,0,1),(.43,.5,0,1),(-.43,.43,.955,1),(-.43,.43,0,.05),(-.045,.045,.05,imp or .955)):f(m,*q,0,.05)
        if imp:f(m,-.43,.43,imp-.02,imp+.02,0,.055)
        for z in hz:f(m,-.43,.43,z-.010,z+.010,0,.035)
        for y in vm:f(m,y-.011,y+.011,.05,.955,0,.035)
        return m.fin()
    P['fen_p']=ouvrant([],[.35,.65]);P['fen_c']=ouvrant([-.24,.24],[.23,.41,.59,.77]);P['fen_h']=ouvrant([],[.30],.76)
    m=M()
    for q in((-.5,-.46,0,1),(.46,.5,0,1),(-.46,.46,.95,1),(-.46,.46,0,.05),(-.02,.02,.05,.95)):f(m,*q,0,.05)
    f(m,-.5,.5,.93,1.,.03,.07);P['fen_m']=m.fin()
    for n,c in(('vitre',(.10,.12,.14)),('vitre_b',(1.,1.,1.))):m=M();m.add([[0,-.5,0],[0,.5,0],[0,.5,1],[0,-.5,1]],[[0,1,2],[0,2,3]],c);P[n]=m.fin()
    # encadrements
    m=M();f(m,-.56,.56,-.05,0,-.02,.10);P['cad_0']=m.fin()
    m=M();f(m,-.58,.58,-.05,0,-.02,.12);f(m,-.59,-.5,0,1,-.01,.022);f(m,.5,.59,0,1,-.01,.022);f(m,-.59,.59,1,1.055,-.01,.022);P['cad_b']=m.fin()
    m=M();f(m,-.60,.60,-.07,0,-.02,.15);f(m,-.62,-.5,0,1.,-.01,.05);f(m,.5,.62,0,1.,-.01,.05);f(m,-.62,.62,1.,1.07,-.01,.06);P['cad_l']=m.fin()
    def base(m,cr=True):
        f(m,-.63,.63,-.07,0,-.02,.18)
        for g in(-1,1):f(m,*sorted((g*.5,g*.63)),0,1.,-.01,.07);cr and f(m,*sorted((g*.60,g*.70)),.86,1.03,-.01,.06)
        f(m,-.63,.63,1.,1.07,-.01,.08)
    m=M();base(m)
    for g in(-1,1):f(m,*sorted((g*.54,g*.66)),1.07,1.15,-.01,.15);f(m,*sorted((g*.56,g*.64)),1.01,1.07,-.01,.11)
    f(m,-.72,.72,1.15,1.18,-.01,.26);f(m,-.76,.76,1.18,1.205,-.01,.31);P['cad_h']=m.fin()
    m=M();base(m);f(m,-.74,.74,1.11,1.14,-.01,.24);poly(m,[(-.60,1.14),(.60,1.14),(0,1.245)],-.01,.09,(.93,.93,.93))
    for g in(-1,1):poly(m,([(-.76,1.14),(0,1.27),(0,1.305),(-.76,1.175)] if g<0 else [(0,1.27),(.76,1.14),(.76,1.175),(0,1.305)]),-.01,.27)
    P['cad_f']=m.fin()
    m=M();base(m);f(m,-.74,.74,1.11,1.14,-.01,.24);t=np.linspace(-1,1,9)
    for i in range(8):a,b=t[i],t[i+1];z=lambda q:1.14+.115*(1-q*q);poly(m,[(a*.76,z(a)),(b*.76,z(b)),(b*.76,z(b)+.033),(a*.76,z(a)+.033)],-.01,.27);poly(m,[(a*.7,1.14),(b*.7,1.14),(b*.7,z(b)),(a*.7,z(a))],-.01,.08,(.93,.93,.93))
    P['cad_s']=m.fin()
    m=M();f(m,-.61,.61,-.07,0,-.02,.17);f(m,-.63,-.5,0,1.,-.01,.06);f(m,.5,.63,0,1.,-.01,.06);arc(m,-.16,.21,.90,.095)
    for i in range(8):a,b=t[i],t[i+1];z=lambda q:.99+.09*(1-q*q);poly(m,[(a*.63,z(a)-.0),(b*.63,z(b)-.0),(b*.66,z(b)+.07),(a*.66,z(a)+.07)],-.01,.08)
    poly(m,[(-.07,1.0),(.07,1.0),(.10,1.2),(-.10,1.2)],-.01,.13);P['cad_arc']=m.fin()
    m=M();f(m,-.58,-.5,0,1.,-.01,.06);f(m,.5,.58,0,1.,-.01,.06);arc(m,-.2,.25,.60,.385,ep='pc',n=11);t=np.linspace(0,np.pi,11)
    for i in range(10):q=lambda r,a_:(r*np.cos(a_),.60+(.385+(r-.5)*.62)*np.sin(a_));poly(m,[q(.5,t[i]),q(.58,t[i]),q(.58,t[i+1]),q(.5,t[i+1])],-.01,.07)
    f(m,-.58,.58,1.,1.035,-.01,.06);poly(m,[(-.045,.97),(.045,.97),(.065,1.08),(-.065,1.08)],-.01,.13);P['cad_gr']=m.fin()
    m=M();f(m,-.61,-.5,0,1.,-.01,.06);f(m,.5,.61,0,1.,-.01,.06);f(m,-.61,.61,1.,1.06,-.01,.08);f(m,-.66,.66,1.06,1.09,-.01,.18);P['cad_pp']=m.fin()
    m=M();f(m,-.7,.7,1.08,1.12,0,.75);P['cad_pm']=m.fin()
    # volets
    m=M();f(m,-.5,.5,0,1,0,.028,D)
    for q in((-.5,-.41,0,1),(.41,.5,0,1),(-.41,.41,0,.05),(-.41,.41,.95,1),(-.41,.41,.48,.53)):f(m,*q,.028,.015)
    for z in np.r_[np.linspace(.08,.44,8),np.linspace(.56,.91,8)]:m.add([[.029,-.41,z+.03],[.042,-.41,z],[.042,.41,z],[.029,.41,z+.03]],[[0,1,2],[0,2,3]],(.95,.95,.95))
    P['volet_p']=m.fin()
    m=M();f(m,-.5,.5,0,1,0,.03)
    for y in(-.25,0,.25):f(m,y-.008,y+.008,0,1,.0301,.001,(.5,.5,.5))
    for z in(.14,.80):f(m,-.47,.47,z,z+.07,.03,.022,(.93,.93,.93))
    poly(m,[(-.42,.21),(-.30,.21),(.42,.80),(.30,.80)],.03,.02,(.93,.93,.93));P['volet_b']=m.fin()
    # serrurerie
    m=M()
    for z0,z1 in((.02,.05),(.94,1.)):f(m,-.5,.5,z0,z1,0,.03)
    for y in np.linspace(-.46,.46,11):m.add([[.015,y-.008,.05],[.015,y+.008,.05],[.015,y+.008,.94],[.015,y-.008,.94]],[[0,1,2],[0,2,3]],K)
    P['garde_f']=m.fin()
    m=M()
    for z0,z1 in((0.02,.05),(.93,1.),(.78,.80),(.17,.19)):f(m,-.5,.5,z0,z1,0,.035)
    for y in np.linspace(-.5,.5,5)[:-1]+.125:
        t=np.linspace(0,2*np.pi,9)[:-1]
        for r0,r1 in((.105,.085),(.05,.0)):V=[[.02,y+r*np.cos(q),.485+2.55*r*np.sin(q)] for r in(r0,r1) for q in t];m.add(V,[g for i in range(8) for g in([i,(i+1)%8,8+(i+1)%8],[i,8+(i+1)%8,8+i])],K)
        for d in(-.125,0):f(m,y+d-.008,y+d+.008,.05 if d else .75,.93,.01,.015)
        for z in(.11,.865):V=[[.02,y+.05*np.cos(q),z+.045*np.sin(q)] for q in t];m.add(V,[[0,i,i+1] for i in range(1,7)],K)
    P['garde_h']=m.fin()
    m=M()
    for z in(.12,.30,.48,.66,.84,.98):f(m,-.5,.5,z-.012,z+.012,0,.03)
    for y in(-.48,.48):f(m,y-.02,y+.02,0,1,0,.04)
    P['garde_m']=m.fin()
    m=M();f(m,-.5,.5,-.14,0,0,.86);f(m,-.5,.5,-.2,-.14,0,.80,(.92,.92,.92));P['dalle']=m.fin()
    m=M();q=[(0,0),(.70,0),(.70,-.10),(.52,-.16),(.34,-.30),(.20,-.52),(.12,-.62),(0,-.62)]
    for y in(-.09,.09):V=[[a,y,z] for a,z in q];m.add(V,[[0,i,i+1] if y>0 else [0,i+1,i] for i in range(1,7)],(.9,.9,.9))
    for (a,z),(b,w) in zip(q[1:-1],q[2:]):m.add([[a,-.09,z],[a,.09,z],[b,.09,w],[b,-.09,w]],[[0,1,2],[0,2,3]],K)
    P['console']=m.fin()
    m=M();f(m,-.07,.07,-.16,0,0,.5);f(m,-.06,.06,-.24,-.16,0,.26,(.92,.92,.92));P['modillon']=m.fin()
    m=M()
    for r_,(x,z) in enumerate(((.13,0),(.27,.14))):
        for y in np.linspace(-.5,.5,6)[:-1]+.1:
            t=np.linspace(0,np.pi,5);V=[[x,y+.095*np.cos(q),z+.10*np.sin(q)] for q in t]+[[0,y+.095*np.cos(q),z+.10*np.sin(q)] for q in t];m.add(V,[g for i in range(4) for g in([i,i+1,6+i],[i,6+i,5+i])],K);m.add(V[:5],[[0,i,i+1] for i in range(1,4)],(.55,.5,.47))
        f(m,-.5,.5,z+.10,z+.135,0,x+.03,(1.08,1.12,1.15))
    P['genoise']=m.fin()
    m=M()
    for y in np.linspace(-.42,.42,7):f(m,y-.012,y+.012,-.02,1.02,0,.025)
    for z in(.1,.5,.9):f(m,-.5,.5,z-.01,z+.01,0,.02)
    P['grille']=m.fin()
    m=M();m.box((0,0,.5),(1,1,1),K,True);P['bloc']=m.fin()
    m=M();t_=np.arange(8)*np.pi/4;C_=lambda R,z0,z1:m.add([[R*np.cos(q),R*np.sin(q),z] for z in(z0,z1) for q in t_],[g for i in range(8) for g in([i,(i+1)%8,8+(i+1)%8],[i,8+(i+1)%8,8+i])],K);C_(.048,0,1)
    for z in(.02,.35,.68,.97):C_(.060,z,z+.006)
    P['tuyau']=m.fin()
    m=M();t_=np.linspace(np.pi,2*np.pi,7);m.add([[.075*np.cos(q),y,.075*np.sin(q)] for y in(-.5,.5) for q in t_],[g for i in range(6) for g in([i,i+1,8+i],[i,8+i,7+i])],K);m.box((.075,0,0),(.016,1,.016),K);P['gouttiere']=m.fin()
    # portes : cochère à deux vantaux et imposte, simple à panneaux, vitrée
    m=M();f(m,-.5,.5,0,1,0,.05,(.85,.85,.85))
    for y in(-.25,.25):
        for z0,z1 in((.05,.22),(.25,.50),(.53,.74)):f(m,y-.19,y+.19,z0,z1,.05,.02);f(m,y-.13,y+.13,z0+.035,z1-.035,.07,.012,(.88,.88,.88))
    f(m,-.5,.5,.765,.80,.05,.03);f(m,-.012,.012,0,.77,.05,.03,(.7,.7,.7))
    for y in np.linspace(-.36,.36,5):f(m,y-.012,y+.012,.80,.98,.05,.015,(.3,.3,.3))
    P['porte_c']=m.fin()
    m=M();f(m,-.5,.5,0,1,0,.05,(.88,.88,.88))
    for z0,z1 in((.05,.30),(.34,.60),(.64,.95)):
        for y in(-.23,.23):f(m,y-.18,y+.18,z0,z1,.05,.018)
    f(m,.36,.42,.44,.47,.05,.06,(1.6,1.3,.7));P['porte_s']=m.fin()
    m=M()
    for q in((-.5,-.38,0,1),(.38,.5,0,1),(-.38,.38,.9,1),(-.38,.38,0,.2),(-.38,.38,.50,.54)):f(m,*q,0,.05)
    f(m,-.38,.38,.2,.9,0,.015,(.13,.15,.17));P['porte_v']=m.fin()
    m=M()
    for q in((-.5,-.465,0,1),(.465,.5,0,1),(-.465,.465,.955,1),(-.465,.465,0,.16),(-.465,.465,.76,.79),(-.17,-.145,.16,.955),(.145,.17,.16,.955)):f(m,*q,0,.06)
    for y in(-.31,0,.31):f(m,y-.12,y+.12,.035,.13,.06,.015,(.85,.85,.85))
    P['vitrine']=m.fin();P.update(DV.protos(M));return P
