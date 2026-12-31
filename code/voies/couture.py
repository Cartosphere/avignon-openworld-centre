"""reprend, dans les anciens secteurs, les seules bandes de raccord recalculées avec leurs nouveaux voisins"""
import cv2,numpy as np,shutil,os,sys
B=dict(gare=[(378,-394,394,394),(-394,-394,-378,394)],est=[(-394,-394,394,-378),(378,-394,394,394)],ouest=[(-394,-394,394,-378),(378,-394,394,394)],centre=[(-352,-352,-338,352)])
for s,L in B.items():
    d='site/data/' if s=='centre' else 'site/data/%s/'%s
    for f in('profil.png','pave.png'):
        bak='ref/avant_couture_%s_%s'%(s,f)
        if not os.path.exists(bak):shutil.copy(d+f,bak)
        a=cv2.imread(bak,-1);b=cv2.imread('v/cout/%s/%s'%(s,f),-1);H=352 if s=='centre' else 394;q=a.shape[0]/(2*H);assert a.shape==b.shape,(a.shape,b.shape);M=np.zeros(a.shape[:2],bool)
        for x0,y0,x1,y1 in L:M[round((H-y1)*q):round((H-y0)*q),round((x0+H)*q):round((x1+H)*q)]=True
        D=(a!=b).any(-1);print(s,f,a.shape,'différents dehors %.0f m²'%((D&~M).sum()/q**2),'dans les bandes %.0f m²'%((D&M).sum()/q**2))
        if f=='pave.png' and (D&~M).any():
            y,x=np.where(D&~M);print('   dehors x %.0f..%.0f y %.0f..%.0f'%(x.min()/q-H,x.max()/q-H,H-y.max()/q,H-y.min()/q))
        if 'ok' in sys.argv:c=a.copy();c[M]=b[M];cv2.imwrite(d+f,c,[cv2.IMWRITE_PNG_COMPRESSION,9])
