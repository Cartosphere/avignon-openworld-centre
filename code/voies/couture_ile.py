"""fond la limite herbe / terre entre les carrés villeneuve et ile (x = -350), à lancer après campagne.py"""
import cv2,numpy as np,os,shutil
A,B='villeneuve','ile';H=394;L=14
for s in(A,B):
    for f in('masque','pave'):
        b=f'ref/avant_couture_ile_{s}_{f}.png'
        if not os.path.exists(b):shutil.copy(f'site/data/{s}/{f}.png',b)
m={s:cv2.imread(f'ref/avant_couture_ile_{s}_masque.png').astype('f4') for s in(A,B)};q={s:cv2.imread(f'ref/avant_couture_ile_{s}_pave.png') for s in(A,B)}
OY={A:734,B:742};n=788;y=np.arange(742-392,734+392) # bande commune, en mètres
lig=lambda s:np.clip((H-(y-OY[s])).astype(int),0,n-1)
# secteur A : bord est à la colonne 786 ; secteur B : bord ouest à la colonne 2
va=m[A][lig(A),783:786].mean(1);vb=m[B][lig(B),2:5].mean(1);d=cv2.GaussianBlur((vb-va)[:,None],(0,0),1.2)[:,0]/2
for s,sg in((A,1),(B,-1)):
    o=m[s].copy()
    for k in range(L+2):
        c=(785-k) if s==A else (2+k)
        if not 0<=c<n:continue
        t=max(0,1-max(0,k)/L);t=t*t*(3-2*t);o[lig(s),c]+=sg*d*t
    for c in((786,787) if s==A else (0,1)):o[lig(s),c]=o[lig(s),785 if s==A else 2]
    o=o.clip(0,255);cv2.imwrite(f'site/data/{s}/masque.png',o.astype('u1'))
    p=q[s].copy();N=p.shape[0];g=cv2.resize(o[...,1],(N,N),interpolation=cv2.INTER_LINEAR);z=np.zeros((N,N),bool);r=N/n
    a,b=((786-L)*r,N) if s==A else (0,(2+L)*r);z[:,int(a):int(b)]=True
    k=z&np.isin(p[...,2],(0,240))&(p[...,1]<120);av=p[...,2].copy();p[...,2][k&(g<108)]=240;p[...,2][k&(g>=122)]=0
    cv2.imwrite(f'site/data/{s}/pave.png',p,[cv2.IMWRITE_PNG_COMPRESSION,9]);print(s,'écart au bord avant',round(float(np.abs(vb-va).mean()),1),'matière changée %.0f m²'%((av!=p[...,2]).sum()/r/r))
a=cv2.imread(f'site/data/{A}/masque.png').astype('f4')[lig(A),783:786].mean(1);b=cv2.imread(f'site/data/{B}/masque.png').astype('f4')[lig(B),2:5].mean(1);print('après',round(float(np.abs(a-b).mean()),1))
