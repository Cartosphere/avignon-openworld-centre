"""Vie du pont de l'Europe : circulation dans les deux sens et passants du passage de service, ajoutés à vie.json / vie.bin (à relancer après vie_voies.py, en supprimant ref/europe_av_vie.*).
1 : itinéraires -> voies/_europe.json ; 2 : hauteurs mesurées dans la visite (voies/europe_mesures.json) -> ajout."""
import sys,json,os,shutil,pickle,heapq,numpy as np
from scipy import ndimage as nd
from scipy.spatial import cKDTree
sys.path.insert(0,'sudouest/src');import europe as E
O=-E.DEC
def ligne(P,pas=1.):
    P=np.asarray(P,float);sc=np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T))];x=np.arange(0,sc[-1],pas);return np.c_[[np.interp(x,sc,P[:,i]) for i in range(P.shape[1])]].T
if sys.argv[1]=='1':
    from pyproj import Transformer
    TR=Transformer.from_crs(4326,2154,always_xy=True);D=json.load(open('sudouest/data/osm_rue_tout.json',encoding='utf8'));D=D if isinstance(D,list) else D['elements'];G={};cle=lambda p:(round(p[0],1),round(p[1],1));VI=dict(primary=13.,primary_link=8.);W=[];deg={}
    for e in D:
        t=e.get('tags',{})
        if e['type']!='way' or t.get('highway') not in VI or not e.get('geometry'):continue
        g=np.array([[p['lon'],p['lat']] for p in e['geometry'] if p]);x,y=TR.transform(g[:,0],g[:,1]);W.append((e['id'],t,np.c_[x-844166,y-6317766]))
        for p in W[-1][2]:deg[cle(p)]=deg.get(cle(p),0)+1
    for i,t,q in W:
        a=0
        for k in range(1,len(q)):
            if k<len(q)-1 and deg[cle(q[k])]<2:continue
            r=q[a:k+1];a=k;w=(cle(r[-1]),float(np.hypot(*np.diff(r,axis=0).T).sum()),r,i,t);G.setdefault(cle(r[0]),[]).append(w)
            if t.get('oneway')!='yes':G.setdefault(cle(r[-1]),[]).append((cle(r[0]),w[1],r[::-1],i,t))
    T=pickle.load(open('sudouest/data/terrain.pkl','rb'))['v'];T=np.asarray(T,float);tk=cKDTree(T[:,:2]);B={28210153,28210155};no=set(G)|{w[0] for v in G.values() for w in v};bord=lambda n:max(abs(n[0]),abs(n[1]))>330 or n not in G
    ent={n:w for n in G for w in[None] if max(map(abs,n))>330 or not any(z[0]==n for v in G.values() for z in v)};rng=np.random.default_rng(12);R=[]
    for a in ent:
        d={a:0.};pr={};h=[(0.,a)]
        while h:
            c,n=heapq.heappop(h)
            if c>d[n]:continue
            for w in G.get(n,()):
                if c+w[1]<d.get(w[0],1e9):d[w[0]]=c+w[1];pr[w[0]]=(n,w);heapq.heappush(h,(c+w[1],w[0]))
        for b in d:
            if b==a or not bord(b):continue
            ch=[];n=b
            while n!=a:n,w=pr[n];ch.append(w)
            ch=ch[::-1]
            if B&{w[3] for w in ch} and d[b]>380:R.append((a,b,ch))
    print('trajets possibles',len(R));vu={};out=[]
    R.sort(key=lambda r:-sum(w[1] for w in r[2]))
    for a,b,ch in R:
        s=28210153 in {w[3] for w in ch};k=(s,a);m=(s,b)
        if vu.get(k,0)>=2 or vu.get(m,0)>=3 or sum(o['s']==bool(s) for o in out)>=7:continue
        vu[k]=vu.get(k,0)+1;vu[m]=vu.get(m,0)+1;f=(-1)**len(out)*1.75;P=[];V=[];L=[]
        for w in ch:c=ligne(w[2]);P.append(c);V+= [VI[w[4]['highway']]]*len(c);L+=[f if str(w[4].get('lanes'))>='2' and w[4].get('lanes') else 0.]*len(c)
        c=np.concatenate(P);v=np.array(V);l=nd.gaussian_filter1d(np.array(L),9.,mode='nearest');c=nd.gaussian_filter1d(c,2.5,axis=0,mode='nearest');t=np.gradient(c,axis=0);t/=np.maximum(np.hypot(*t.T),1e-6)[:,None];c=c+l[:,None]*np.c_[t[:,1],-t[:,0]]
        s_,e_=E.axe(c[:,0],c[:,1]);p=np.clip(np.minimum((s_+30)/25,(270-s_)/25),0,1)*(abs(e_)<11);cible=np.where(e_>0,4.1,-4.1)+np.where(np.abs(e_)>4.1,1.65,-1.75)*np.sign(e_);c+=E.N_*((cible-e_)*p)[:,None];c=nd.gaussian_filter1d(c,2.,axis=0,mode='nearest');s_,e_=E.axe(c[:,0],c[:,1]) # chaque file tient sa voie sur le tablier
        z=np.median(T[tk.query(c,k=4)[1],2],1);u=(s_>E.S0)&(s_<E.S1)&(abs(e_)<13);z[u]=[E.zt(q)+E.bomb(abs(w)) for q,w in zip(s_[u],e_[u])]
        th=np.unwrap(np.arctan2(*np.gradient(c,axis=0).T[::-1]));cr=np.abs(nd.gaussian_filter1d(np.gradient(th),2));v=np.maximum(np.minimum(v,np.sqrt(2.2/np.maximum(cr,1e-3))),2.2)
        for i in range(len(v)-2,-1,-1):v[i]=min(v[i],np.sqrt(v[i+1]**2+3.2))
        k_=(np.abs(c)<387).all(1);lb,_=nd.label(k_);g=lb==1+np.argmax(np.bincount(lb)[1:]);out.append(dict(s=bool(s),p=np.c_[c+O,z][g][::2].round(2).tolist(),v=v[g][::2].round(2).tolist()))
    json.dump(dict(P=[],np_=0,R=out,K=[]),open('voies/_europe.json','w'));print('itinéraires',[(o['s'],2*len(o['p']),o['p'][0][:2],o['p'][-1][:2]) for o in out])
else:
    J=json.load(open('voies/_europe.json'));M=json.load(open('voies/europe_mesures.json'))['R'];R=json.load(open('site/data/repere.json'));cg,sg,k=np.cos(R['g']),np.sin(R['g']),R['k']
    for f in('vie.bin','vie.json'):
        if not os.path.exists('ref/europe_av_'+f):shutil.copy('site/data/'+f,'ref/europe_av_'+f)
    j=json.load(open('ref/europe_av_vie.json'));bi=open('ref/europe_av_vie.bin','rb').read();o=len(bi)//6
    # trajets déjà en place : remis sur le tablier des deux petits ponts au lieu de plonger dans la tranchée
    V=np.frombuffer(bi,'<i2').reshape(-1,3).copy();nc=0
    def releve(o_,n,cx,cy):
        global nc
        v=V[o_:o_+n];a,b=v[:,0]/25+cx,v[:,2]/25+cy;X=(a*cg+b*sg)/k-O[0];Y=(a*sg-b*cg)/k-O[1]
        for P in E.PETITS:h=E.petit(P,X,Y)-20+.03;m=np.isfinite(h);m[m]=v[m,1]/100<h[m]-.12;v[m,1]=(h[m]*100).round();nc+=int(m.sum())
    for q in j['pieds']:
        if len(q)==4:releve(*q)
    for q in j['routes']:
        if len(q)==5:releve(q[0],q[1],q[3],q[4])
    bi=V.tobytes();print('points relevés sur les petits ponts',nc)
    def ajoute(X,h,Y):
        global bi,o
        a,b=(X*cg+Y*sg)*k,(X*sg-Y*cg)*k;c0=[int(round(np.mean(q))) for q in(a,b)];v=np.c_[(a-c0[0])*25,h*100,(b-c0[1])*25].round();assert np.abs(v).max()<32767;v=v.astype('<i2');bi+=v.tobytes();r=[o,len(v)];o+=len(v);return r,c0
    i=0
    for r in J['R']:
        q=np.array(r['p']);n=len(q);h=np.array([np.nan if a is None else a for a in M[i:i+n]],float);i+=n;m=~np.isfinite(h);lb,c=nd.label(m);long=max([int((lb==z).sum()) for z in range(1,c+1)] or[0]);print('manques',int(m.sum()),'/',n,'suite la plus longue',long);assert long<12
        if m.any():h[m]=np.interp(np.flatnonzero(m),np.flatnonzero(~m),h[~m])
        for P in E.PETITS:z_=E.petit(P,q[:,0]-O[0],q[:,1]-O[1])-20+.03;h=np.where(np.isfinite(z_),z_,h)
        h=nd.gaussian_filter1d(h,1.);a,c0=ajoute(q[:,0],h,q[:,1]);j['routes'].append(a+[[int(x*10) for x in r['v']]]+c0)
    # la hauteur du repère de la visite est celle des mesures : celle du tablier s'y ramène par l'écart médian
    P=np.concatenate([np.array(r['p']) for r in J['R']]);H=np.array([np.nan if a is None else a for a in M],float);s_,e_=E.axe(P[:,0]-O[0],P[:,1]-O[1]);g=(s_>10)&(s_<210)&np.isfinite(H);dz=float(np.median(H[g]-P[g,2]));print('écart mesuré',round(dz,3),'dispersion',round(float(np.abs(H[g]-P[g,2]-dz).max()),3))
    for sg_,a,b in((-1,-26,239),(1,239,-26),(-1,150,-26),(1,20,239),(-1,60,239),(1,-26,120)):
        x=np.arange(min(a,b),max(a,b),2.)[::1 if b>a else -1];q=np.array([E.P2(t,sg_*(9.2+E.elarg(t,sg_)))+O for t in x]);h=np.array([E.zt(t)+.14 for t in x])+dz;r,c0=ajoute(q[:,0],h,q[:,1]);j['pieds'].append(r+c0)
    open('site/data/vie.bin','wb').write(bi);json.dump(j,open('site/data/vie.json','w'),separators=(',',':'));print('routes',len(j['routes']),'pieds',len(j['pieds']))
