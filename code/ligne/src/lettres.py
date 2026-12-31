"""Enseignes et plaques -> data/enseignes.pkl (quads), atlas des lettres en champ de distance ; export visite : enseignes.bin + enseignes.png
usage : lettres.py <dossier de sortie> [enseignes.json du secteur voisin, pour écarter les doublons]"""
import json,sys,pickle,numpy as np,re
from PIL import Image,ImageDraw,ImageFont
from scipy.ndimage import distance_transform_edt as edt
F='C:/Windows/Fonts/';POL=dict(serif=['GARABD.TTF','georgiab.ttf','BASKVILL.TTF','CALISTB.TTF','CENTAUR.TTF'],lin=['GIL_____.TTF','GILB____.TTF','trebucbd.ttf','bahnschrift.ttf','Candarab.ttf','ARIALNB.TTF'],bloc=['ROCK.TTF','GILB____.TTF','ARIALNB.TTF','bahnschrift.ttf'])
import os
POL={k:[f for f in v if os.path.exists(F+f)] for k,v in POL.items()}
FAM=dict(restaurant='serif lin bloc',cafe='serif bloc',bar='bloc lin',pub='bloc',fast_food='lin bloc',ice_cream='lin serif',hotel='serif',guest_house='serif',theatre='serif lin',cinema='bloc',jewelry='serif',art='serif lin',gallery='serif lin',antiques='serif',books='serif',wine='serif',alcohol='serif',deli='serif',bakery='serif bloc',pastry='serif',chocolate='serif',perfumery='serif lin')
PO=dict(b=['bahnschrift.ttf','ARIALNB.TTF'],G=['GILB____.TTF','trebucbd.ttf'],s=['GARABD.TTF','georgiab.ttf'],r=['ROCK.TTF','georgiab.ttf'],R=['ariblk.ttf','arialbd.ttf'])
H=48;MG=7;SUR=4;LAR=2048 # hauteur de cellule, marge, suréchantillonnage, largeur d'atlas
MIN={'de','du','des','la','le','les','et','à','au','aux',"l'","d'"}
def cellule(L,f):
    """lignes de texte -> champ de distance 8 bits (0,5 = bord de la lettre)"""
    n=len(L);h=(H if n==1 else 2*H)*SUR;p=ImageFont.truetype(F+f,int((H-2*MG)*SUR*(1. if n==1 else .98)));w=max(p.getbbox(t)[2]-p.getbbox(t)[0] for t in L)+2*MG*SUR;w+=-w%SUR;a=Image.new('L',(w,h));d=ImageDraw.Draw(a)
    for i,t in enumerate(L):d.text((w/2,h/2+(i-(n-1)/2)*(H-MG)*SUR),t,fill=255,font=p,anchor='mm')
    a=np.asarray(a)>127;s=(edt(a)-edt(~a))/SUR;s=s.reshape(h//SUR,SUR,w//SUR,SUR).mean((1,3));return np.clip(127.5+s*127.5/6,0,255).astype(np.uint8)
def coupe(n):
    m=n.split(' ');
    if len(m)<2:return [n]
    k=min(range(1,len(m)),key=lambda k:max(len(' '.join(m[:k])),len(' '.join(m[k:]))));return [' '.join(m[:k]),' '.join(m[k:])]
lin=lambda c:np.where(np.asarray(c)<=.04045,np.asarray(c)/12.92,((np.asarray(c)+.055)/1.055)**2.4)
def main(out,voisin=None):
    S=json.load(open('data/enseignes.json',encoding='utf8'))
    if voisin:
        V=json.load(open(voisin,encoding='utf8'));P=np.array([v['p'][:2] for v in V]);D=np.array([-50.,-742.]) # origine gare - origine centre
        S=[s for s in S if not any(v['nom']==s['nom'] for v in (V[i] for i in np.where(np.hypot(*(P-(np.array(s['p'][:2])+D)).T)<16)[0]))]
    C={};T=[]
    def cel(L,f):
        k=(tuple(L),f)
        if k not in C:C[k]=len(T);T.append(cellule(L,f))
        return C[k]
    Q=[] # (coins 4×3, normale, cellule|-1, demi-tailles texte, coord. locales 4×2, fond, lettre, plein, lueur)
    def quad(p,an,l,h,c,bg,fg,plein,lu,hmax=None,bande=0):
        n=np.array([np.cos(an),np.sin(an),0]);r=np.array([-n[1],n[0],0]);z=np.array([0,0,1.]);p=np.asarray(p,float);X=np.array([[-l/2,-h/2],[l/2,-h/2],[l/2,h/2],[-l/2,h/2]]);t=(1.,1.)
        if c>=0:
            q=T[c].shape;th=(hmax or .82*h);tw=th*q[1]/q[0]
            if tw>.94*l:th*=.94*l/tw;tw=.94*l
            t=(tw/2,th/2)
        Q.append((p+X[:,:1]*r+X[:,1:]*z,n,c,t,X,bg,fg,plein,lu,bande))
    def boite(p,an,l,h,e,bg,lu=0):
        """caisson plein centré en p : l (le long du mur), h, e (épaisseur)"""
        n=np.array([np.cos(an),np.sin(an),0]);r=np.array([-n[1],n[0],0])
        for q,a,L in((n*e/2,an,l),(-n*e/2,an+np.pi,l),(r*l/2,an+np.pi/2,e),(-r*l/2,an-np.pi/2,e)):quad(np.asarray(p)+q,a,L,h,-1,bg,bg,1,lu)
        for s in(-1,1):A=np.asarray(p)+[0,0,s*h/2];X=np.array([[-1,-1],[1,-1],[1,1],[-1,1]])*[l/2,e/2];Q.append((A+X[:,:1]*r*s+X[:,1:]*n,np.array([0,0,s*1.]),-1,(1.,1.),X,bg,bg,1,lu,0))
    FER=np.array([.10,.10,.10]);nb={}
    for s in S:
        g=s['g'];nb[g if g in('plaque','croix','carotte') else 'commerce']=nb.get(g if g in('plaque','croix','carotte') else 'commerce',0)+1;rg=np.random.default_rng(sum(map(ord,s['nom']))*131+5);p=np.array(s['p']);an=s['an'];n=np.array([np.cos(an),np.sin(an),0]);r=np.array([-n[1],n[0],0])
        if g=='plaque': # tôle émaillée bleue à filet blanc, comme sur les photos
            L=coupe(s['nom']);quad(p,an,s['l'],s['h'],-1,(.93,.94,.95),(1,1,1),1,0);quad(p+n*.006,an,s['l']-.03,s['h']-.03,cel(L,'GILB____.TTF' if os.path.exists(F+'GILB____.TTF') else 'arialbd.ttf'),(.05,.13,.36),(.95,.96,.97),1,0,(s['h']-.05)*(1. if len(L)>1 else .6));continue
        if g=='croix':
            q=p+[0,0,.1];V=(.03,.50,.20)
            boite(q,an+np.pi/2,.78,.26,.13,V,1.);boite(q,an+np.pi/2,.26,.78,.128,V,1.);boite(q-n*.5,an,.05,.05,.3,FER);continue
        if g=='carotte':
            q=p+[0,0,.1];R=(.62,.035,.035);c=cel(['TABAC'],'ARIALNB.TTF')
            for sg in(1,-1):
                m=r*sg;X=np.array([[0,-.62],[.2,0],[0,.62],[-.2,0]]);rr=np.array([-m[1],m[0],0]);Q.append((q+m*.05+X[:,:1]*rr+X[:,1:]*[0,0,1.],m,c,(.15,.15*T[c].shape[0]/T[c].shape[1]),X,R,(.95,.95,.93),1,.8,0))
            boite(q-n*.36,an,.05,.05,.3,FER);continue
        if 'fg' in s: # devantures relevées : police, teinte et corps imposés
            f=next(f for f in PO[s['pol']] if os.path.exists(F+f));bg=np.array(s['col']);lu=s['lu']
            if g=='drapeau':
                L=coupe(s['nom']) if len(s['nom'])>9 else [s['nom']];c=cel(L,f);boite(p,an+np.pi/2,s['l'],s['h'],.07,bg)
                for sg in(1,-1):quad(p+r*sg*.038,an+np.pi/2*sg,s['l']-.02,s['h']-.02,c,bg,s['fg'],1,lu,s['h']*(1.25 if len(L)<2 else .98))
                boite(p-n*.04+[0,0,s['h']/2+.03],an+np.pi/2,s['l']+.08,.03,.03,FER)
            elif 'bg' in s:quad(p,an,s['l'],s['ht']*1.25,cel([s['nom']],f),s['bg'],s['fg'],1,lu,s['ht']*2.) # panneau routier : fond opaque, lisible de loin
            else:quad(p,an,s['l'],s['ht']*1.6,cel([s['nom']],f),(.5,.5,.5),s['fg'],0,lu,s['ht']*2.)
            continue
        fam=rg.choice(FAM.get(g,'lin serif bloc').split());f=rg.choice(POL[fam]);t=s['nom'];t=t.upper() if (fam!='serif' and rg.random()<.6 and len(t)<20 and '&' not in t) else t;c=cel([t],f);bg=np.array(s['col']);y=float(bg@[.3,.59,.11])
        if s['fond']:fg=[(.95,.93,.87),(.93,.80,.52),(.97,.97,.96)][rg.integers(3)] if y<.5 else [(.13,.12,.11),(.30,.10,.09),(.09,.16,.24)][rg.integers(3)]
        else:fg=[(.12,.11,.10),(.20,.15,.11),(.10,.14,.17)][rg.integers(3)]
        lu=float(rg.uniform(.55,1.)) if rg.random()<.7 else 0.;quad(p,an,s['l'],s['h'],c,bg,fg,s['fond'],lu,min(.64,(1.08 if s['fond'] else 1.2)*s['h']),1)
        if s['fond'] and rg.random()<.25 and len(t)<=22 and s['l']>2.4: # enseigne drapeau : une sur quatre (extrapolée)
            L=coupe(t) if len(t)>9 else [t];c2=cel(L,f);q=p+r*(s['l']/2-.3)*(1 if rg.random()<.5 else -1)+n*.42+[0,0,s['h']/2+.42];l2=.72;h2=.46 if len(L)>1 else .36
            boite(q,an+np.pi/2,l2,h2,.045,bg)
            for sg in(1,-1):quad(q+r*sg*.026,an+np.pi/2*sg,l2-.02,h2-.02,c2,bg,fg,1,lu,h2*.95)
            boite(q-n*.02+[0,0,h2/2+.03],an+np.pi/2,.84,.028,.028,FER)
    # atlas
    o=sorted(range(len(T)),key=lambda i:(-T[i].shape[0],-T[i].shape[1]));x=y=h=0;pos={}
    for i in o:
        a,b=T[i].shape
        if x+b+2>LAR:x=0;y+=h+2;h=0
        pos[i]=(x,y,b,a);x+=b+2;h=max(h,a)
    HA=int(np.ceil((y+h)/64)*64);A=np.zeros((HA,LAR),np.uint8)
    for i,(x,y,b,a) in pos.items():A[y:y+a,x:x+b]=T[i]
    Image.fromarray(A).save(out+'/enseignes.png',optimize=True)
    D=[]
    for P,n,c,t,X,bg,fg,pl,lu,_ in Q:
        if c>=0:x,y,b,a=pos[c];B=(x/LAR,y/HA,(x+b)/LAR,(y+a)/HA);uv=np.c_[.5+X[:,0]/(2*t[0]),.5-X[:,1]/(2*t[1])]
        else:B=(0,0,0,0);uv=np.full((4,2),-9.)
        for k in range(4):D.append([*P[k],*n,*uv[k],*B,*lin(bg),*lin(fg),pl,lu])
    D=np.array(D,'<f4');D.tofile(out+'/enseignes.bin');pickle.dump(dict(Q=Q,pos=pos,A=A),open('data/enseignes.pkl','wb'));print('enseignes',nb,'quads',len(Q),'textes',len(T),'atlas',LAR,HA,'png %.2f Mo bin %.2f Mo'%(os.path.getsize(out+'/enseignes.png')/1e6,D.nbytes/1e6))
if __name__=='__main__':main(sys.argv[1],sys.argv[2] if len(sys.argv)>2 else None)
