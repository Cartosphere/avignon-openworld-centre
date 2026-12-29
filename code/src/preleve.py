"""Échantillons de matière redressés à l'échelle depuis les photos Panoramax pleine résolution (Licence Ouverte 2.0)."""
import cv2,numpy as np,os
os.makedirs('mat',exist_ok=True);F=470. # focale pour une image large de 1000
S={ # nom: (photo, 'mur', xfuite,yfuite, xloin,xpres, yhaut,ybas à xpres, distance latérale m) ou ('sol', xf,yf, hauteur, x0,x1 m, z0,z1 m)
'enduit_a':('89b70a39_00101','mur',485,325,700,990,60,440,2.1),
'enduit_b':('89b70a39_00101','mur',485,325,310,110,60,430,2.1),
'enduit_c':('89b70a39_00168','mur',470,325,690,860,40,330,2.1),
'pierre_a':('89b70a39_00168','mur',470,325,140,20,40,470,2.6),
'pierre_b':('a9d72628_00133','mur',480,300,640,990,290,440,2.6),
'enduit_d':('77d0456e_01432','mur',480,295,850,990,30,350,2.3),
'soubas':('77d0456e_01432','mur',480,295,230,20,390,500,2.4),
'rempart_a':('256bd497_00165','mur',480,300,640,985,130,450,2.6),
'moellon':('256bd497_00165','mur',480,300,620,860,-250,20,2.6),
'enrobe_a':('752823f1_00102','sol',430,305,2.2,.3,2.6,4.4,7.0),
'enrobe_b':('89b70a39_00101','sol',485,325,2.2,-.9,.9,5.2,8.2),
'dalle_a':('c5c10773_01094','sol',470,300,2.2,-2.6,-.4,5.,8.),
'dalle_b':('fd2f0d43_00025','sol',480,325,2.2,-2.6,-1.6,4.9,8.),
'pave_a':('fd2f0d43_00025','sol',480,325,2.2,-.8,1.2,5.,8.),
'pave_b':('256bd497_01549','sol',480,325,2.2,-1.,3.,4.4,8.),
'brique':('152dfa68_00050','sol',478,325,2.2,-3.,-2.,4.9,8.),
}
P=500. # px/m
for n,(f,t,*a) in S.items():
    im=cv2.imread(f'hd/{f}.jpg');k=im.shape[1]/1000
    if t=='mur':
        xf,yf,x0,x1,yh,yb,X=a;z=lambda x:F*X/abs(x-xf);zl,zp=z(x0),z(x1);y=lambda yy,x:yf+(yy-yf)*(x-xf)/(x1-xf)
        q=np.float32([[x0,y(yh,x0)],[x1,yh],[x1,yb],[x0,y(yb,x0)]]);L=zl-zp;H=(yb-yh)*zp/F
    else:
        xf,yf,h,X0,X1,z0,z1=a;p=lambda X,z:[xf+F*X/z,yf+F*h/z];q=np.float32([p(X0,z1),p(X1,z1),p(X1,z0),p(X0,z0)]);L=X1-X0;H=z1-z0
    w,hh=int(L*P),int(H*P);d=np.float32([[0,0],[w,0],[w,hh],[0,hh]]);o=cv2.warpPerspective(im,cv2.getPerspectiveTransform(q*np.float32(k),d),(w,hh),flags=cv2.INTER_AREA,borderMode=cv2.BORDER_REPLICATE);cv2.imwrite(f'mat/{n}.png',o);print(n,'%.1f x %.1f m'%(L,H),o.shape)
