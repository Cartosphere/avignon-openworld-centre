"""Élévations dessinées (aucune photo) pour la carte légère : mêmes ouvertures que la visite. dessin.py [px/m]"""
import pickle,numpy as np,cv2,sys,os,glob
D=pickle.load(open('data/fac/plan.pkl','rb'));E=float(sys.argv[1]) if len(sys.argv)>1 else 14.;K=2;ME={}
for f in glob.glob('data/fac/d*.png'):os.remove(f)
b=lambda c:tuple(float(np.clip(v,0,1)*255) for v in np.asarray(c)[::-1])
en,ta=[cv2.imread(f'data/tex/{n}.png').astype('f4')/255 for n in('enduit','taille')]
for iw,m in D['murs'].items():
    h,w=m['z1']-m['z0'],m['L'];e=E*K;W,H=max(8,int(w*e)),max(8,int(h*e));n=int(3.2*e);t=cv2.resize(ta if m['taille'] else en,(n,n),interpolation=cv2.INTER_AREA)[::-1];im=np.tile(t,(H//n+1,W//n+1,1))[:H,:W][::-1]*np.array(m['col'])[::-1]*255
    im*=np.linspace(1.03,.94,H)[:,None,None];im=np.ascontiguousarray(im.clip(0,255).astype('u1'));X=lambda x,e=e:int(round(x*e));Y=lambda z,e=e,H=H:int(round(H-(z-m['z0'])*e)) # échelle figée : e resservait plus bas et effaçait les fenêtres
    def R(x0,x1,z0,z1,c):cv2.rectangle(im,(X(x0),Y(z1)),(X(x1)-1,Y(z0)-1),b(c),-1)
    mu=np.array(m['col']);cl=np.clip(mu*1.12+.03,0,.97)
    for x0,x1,z0,z1,c in m['bd']:R(x0,x1,z0-.12,z0,mu*.72);R(x0,x1,z0,z1,c)
    P_=lambda pts,c:cv2.fillPoly(im,[np.array([(X(x),Y(z)) for x,z in pts])],b(c));cl=np.array(m['cl'])
    for q in m['it']:
        t,x,z,l,g,k=q[:5]+((q[5],) if len(q)>5 else (None,));a,c=x-l/2,x+l/2
        if t.startswith('cad_'):
            e=l*.12 if t not in('cad_0','cad_pm') else 0;R(a-e,c+e,z-.1,z+g+e*.9,cl);R(a-e,c+e,z-.17,z-.1,mu*.7)
            if t in('cad_h','cad_f','cad_s'):
                y=z+g*1.12;R(x-l*.76,x+l*.76,y,y+.1,cl);R(x-l*.74,x+l*.74,y-.08,y,mu*.66)
                if t=='cad_f':P_([(x-l*.76,y+.1),(x+l*.76,y+.1),(x,y+.1+g*.15)],cl*.97);P_([(x-l*.5,y+.13),(x+l*.5,y+.13),(x,y+.06+g*.12)],mu*.86)
                if t=='cad_s':h_=np.linspace(-1,1,9);P_([(x+l*.76*v,y+.1+g*.13*(1-v*v)) for v in h_],cl*.97)
            if t=='cad_arc':h_=np.linspace(-1,1,9);P_([(a-e,z+g)]+[(x+(l/2+e)*v,z+g+g*.10*(1-v*v)) for v in h_]+[(c+e,z+g)],cl)
    for q in m['it']:
        t,x,z,l,g,k=q[:5]+((q[5],) if len(q)>5 else (None,));a,c=x-l/2,x+l/2;k=np.array(k) if k is not None else None
        if t.startswith('fen_'):
            R(a,c,z,z+g,(.22,.25,.28));R(a,c,z+g*.8,z+g,(.11,.12,.14));w_=.07
            for p in((a,a+w_,z,z+g),(c-w_,c,z,z+g),(x-.045,x+.045,z,z+g),(a,c,z,z+w_),(a,c,z+g-w_,z+g)):R(*p,k)
            for y in dict(fen_c=(.23,.41,.59,.77),fen_h=(.30,.76),fen_p=(.35,.65)).get(t,()):R(a,c,z+g*y-.018,z+g*y+.018,k)
            if t=='fen_c':R(x-l*.25-.012,x-l*.25+.012,z,z+g,k);R(x+l*.25-.012,x+l*.25+.012,z,z+g,k)
        elif t.startswith('volet'):
            R(a,c,z,z+g,k*.78)
            if t=='volet_p':
                for y in np.arange(z+.05,z+g-.04,.12):R(a+.04,c-.04,y,y+.06,k)
                R(a,c,z+g*.48,z+g*.53,k)
            else:R(a+.02,c-.02,z,z+g,k*.95);R(a,c,z+g*.14,z+g*.2,k*.8);R(a,c,z+g*.8,z+g*.86,k*.8)
        elif t.startswith('porte'):
            R(a,c,z,z+g,k*.8)
            for s_ in(-1,1):
                for y0,y1 in((.06,.30),(.34,.72),(.76,.95)):R(x+s_*l*.25-l*.18,x+s_*l*.25+l*.18,z+g*y0,z+g*y1,k*1.08)
        elif t=='vitrine':
            R(a,c,z,z+g,k);R(a+.05,c-.05,z+g*.17,z+g*.75,(.25,.24,.22));R(a+.05,c-.05,z+g*.80,z+g*.95,(.42,.36,.27))
            for y in(-1/6,1/6):R(x+y*l-.03,x+y*l+.03,z+g*.16,z+g,k)
        elif t=='ens' and g>.2:R(a,c,z,z+g,k);R(a,c,z+g,z+g+.07,k*.75)
    for q in m['it']: # linteaux cintrés et arcades par-dessus les baies
        t,x,z,l,g=q[:5];a,c=x-l/2,x+l/2
        if t in('cad_arc','cad_gr'):
            h_=np.linspace(-1,1,13);y0,fl=(.90,.095) if t=='cad_arc' else (.60,.385);f=(lambda v:1-v*v) if t=='cad_arc' else (lambda v:np.sqrt(max(0,1-v*v)))
            P_([(x+l/2*v,z+g*(y0+fl*f(v))) for v in h_]+[(c,z+g*1.01),(a,z+g*1.01)],cl)
    for q in m['it']:
        t,x,z,l,g,k=q[:5]+((q[5],) if len(q)>5 else (None,));a,c=x-l/2,x+l/2
        if t.startswith('garde') or t=='grille':
            R(a,c,z+g*.93,z+g,k);R(a,c,z,z+g*.04,k)
            if t=='garde_m':
                for y in(.2,.4,.6,.8):R(a,c,z+g*y-.02,z+g*y+.02,k)
            else:
                for y in np.arange(a+.04,c,.13):R(y-.018,y+.018,z,z+g,k)
                if t=='garde_h':R(a,c,z+g*.36,z+g*.62,np.array(k)*.5+mu*.5)
        elif t=='dalle':R(a,c,z-.14,z,cl*.95);R(a,c,z-.55,z-.14,mu*.62)
        elif t=='console':R(x-.09,x+.09,z-.6,z,cl*.9)
        elif t=='modillon':R(x-.07,x+.07,z-.2,z,cl)
        elif t=='genoise':
            for v in np.arange(a+.1,c,.2):R(v-.07,v+.07,z+.02,z+.12,np.array(k)*.6);R(v-.07,v+.07,z+.17,z+.27,np.array(k)*.7)
    im=cv2.resize(im,(max(6,int(w*E)),max(6,int(h*E))),interpolation=cv2.INTER_AREA);cv2.imwrite(f'data/fac/d{iw}.png',im);ME[iw]=dict(L=w,z0=m['z0'],z1=m['z1'],w=im.shape[1],h=im.shape[0])
pickle.dump(ME,open('data/fac/meta_d.pkl','wb'));print(len(ME),'élévations',round(sum(m['w']*m['h'] for m in ME.values())/1e6,1),'Mpx')
