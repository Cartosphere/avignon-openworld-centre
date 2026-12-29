"""Points de vue de contrôle : même position et même direction que la photo Panoramax de la rue. face.py -> site/data/_face.json ; face.py planche -> verif/face_N.jpg"""
import json,sys,glob,numpy as np,cv2,os
I=json.load(open('revet/index.json',encoding='utf8'));L=json.load(open('revet/lot.json',encoding='utf8'))
W=[52,64,99,106,158,185,238,246,70,95,210,297]
if len(sys.argv)<2:
    F=[]
    for i in W:
        o=L[i];p=np.array(o['p'],float);a=np.radians(o['photo']['az']);u=np.array([np.sin(a),np.cos(a)]);q=o['photo']['id'];h=glob.glob('revet/ph/'+q[:8]+'*.jpg');F.append(dict(i=i,nom=o['nom'],ph=h[0] if h else '',v=[o['nom'],*p.round(2).tolist(),*(p+u*30).round(2).tolist(),0]))
    json.dump(F,open('revet/face.json','w'));json.dump(F,open('site/data/_face.json','w'));print([(f['i'],f['nom'],bool(f['ph'])) for f in F])
else:
    F=json.load(open('revet/face.json'));N=[]
    for f in F:
        p=cv2.imread('pub_img/f%d.png'%f['i']);q=cv2.imread(f['ph'])
        if p is None or q is None:print('manque',f['i']);continue
        p=cv2.resize(p,(600,450),interpolation=cv2.INTER_AREA);h=int(q.shape[0]*600/q.shape[1]);q=cv2.resize(q,(600,h),interpolation=cv2.INTER_AREA);q=q[-450:] if h>=450 else cv2.copyMakeBorder(q,0,450-h,0,0,cv2.BORDER_CONSTANT)
        t=np.hstack([p,q]);cv2.putText(t,'%d %s'%(f['i'],f['nom'].encode('ascii','ignore').decode()),(8,22),0,.6,(0,0,0),4);cv2.putText(t,'%d %s'%(f['i'],f['nom'].encode('ascii','ignore').decode()),(8,22),0,.6,(255,255,255),1);N.append(t)
    for k in range(0,len(N),8):
        b=N[k:k+8]
        if len(b)%2:b.append(np.zeros_like(b[0]))
        cv2.imwrite('verif/face_%d.jpg'%(k//8),np.vstack([np.hstack(b[i:i+2]) for i in range(0,len(b),2)]),[1,86])
