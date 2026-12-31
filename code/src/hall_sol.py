"""Sols du campus : dalles sous le hall et la cage, allée dallée bordée de stabilisé, pelouses de part et d'autre (retouche de pave.png et masque.png du secteur est, à relancer après revet)."""
import cv2,numpy as np
H=394;D='site/data/est/';I=cv2.imread(D+'pave.png',cv2.IMREAD_UNCHANGED);M=cv2.imread(D+'masque.png',cv2.IMREAD_UNCHANGED)
def pose(T,Q,c):n=T.shape[0];cv2.fillPoly(T,[np.array([[(x+H)/(2*H)*n,(H-y)/(2*H)*n] for x,y in Q]).round().astype('i4')],c)
# bleu libre, vert direction de pose, rouge matière x 30 (3 dalles, 5 stabilisé)
o=np.array([186.53,195.66]);p=np.array([204.6,133.4]);a=(o-p)/np.hypot(*(o-p));r=np.array([-a[1],a[0]]);R=lambda s0,s1,e0,e1:[p+r*s+a*e for s,e in((s0,e0),(s1,e0),(s1,e1),(s0,e1))]
for g in(-1,1):Q=R(g*6.4,g*13.5,4.4,45.5);pose(I,Q,[0,0,0]);pose(M,Q,[0,255,0])
for g in(-1,1):Q=R(g*4.2,g*6.4,3.6,49.);pose(I,Q,[0,144,150]);pose(M,Q,[0,0,255])
Q=R(-4.3,4.3,0.,52.);pose(I,Q,[0,153,90]);pose(M,Q,[0,0,255]);Q=R(-62,64,-.5,3.8);pose(I,[p+np.array([-.9723,-.2342])*s+np.array([-.2342,.9723])*e for s,e in((-60,-.6),(62,-.6),(62,4.),(-60,4.))],[0,143,90])
pose(I,[(177.,187.6),(196.,192.6),(196.5,194.),(187.,227.),(170.5,222.),(176.5,193.)],[0,153,90])
b=np.array([-.9723,-.2342]);n=np.array([-.2342,.9723]);q=np.array([264.3,148.])+b*61.4;Q=[q+b*s+n*e for s,e in((-5.1,-17.),(5.1,-17.),(5.1,.4),(-5.1,.4))];pose(I,Q,[0,143,90]);pose(M,Q,[0,0,255])
cv2.imwrite(D+'pave.png',I);cv2.imwrite(D+'masque.png',M)
