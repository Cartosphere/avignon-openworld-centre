"""Stabilisé : retire de la matière les grandes taches, dont la répétition dessinait un damier sur les grandes esplanades."""
import cv2,numpy as np,os,shutil
from PIL import Image
for f in('sol_c.jpg','sol_c_l.jpg'):
    o='ref/avant_stab_'+f
    if not os.path.exists(o):shutil.copy('site/data/'+f,o)
    im=Image.open(o);q=im.quantization;a=np.asarray(im.convert('RGB')).copy();n=a.shape[1];b=a[5*n:6*n].astype('f4');s=n/40;p=int(4*s);t=cv2.copyMakeBorder(b,p,p,p,p,cv2.BORDER_WRAP);g=cv2.GaussianBlur(t,(0,0),s)[p:-p,p:-p];m=b.mean((0,1));a[5*n:6*n]=(b*(m/g)**.88).clip(0,255);Image.fromarray(a).save('site/data/'+f,qtables=q,subsampling=2 if f=='x' else 'keep' if False else 0 if im.layer[0][1]==1 else 2);print(f,n,a.shape,os.path.getsize(o)//1024,os.path.getsize('site/data/'+f)//1024,'écart grandes taches',g.std().round(1))
