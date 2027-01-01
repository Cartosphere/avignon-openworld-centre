"""Planche photo (gauche) / maquette (droite) aux mêmes points ; statistiques d'image comparées. usage : ref_photos.py vues | compare rendu.jpg sortie.jpg"""
import json,sys,os,glob,numpy as np,cv2
sys.path.insert(0,'est/tc');from axe import *
D={f"{t['c'][:8]}_{t['rk']:05d}":t for t in json.load(open('est/tc/photos.json')) if t['who']=='sogefi sig'};I={}
for f in glob.glob('est/data/sfm/c?/img/*.jpg'):
    n=os.path.basename(f)[:-4]
    if n in D:I[n]=(f,AX.project(Point(D[n]['x'],D[n]['y'])))
S=[('c5c10773',5),('c5c10773',48),('c5c10773',91),('c5c10773',365),('c0111b10',207),('c0111b10',400)];N=[min((k for k in I if k.startswith(c)),key=lambda k:abs(I[k][1]-s)) for c,s in S]
if sys.argv[1]=='vues':
    V=[]
    for n in N:
        t=D[n];a=np.radians(t['az']);V.append([n,t['x']+734,t['y']-350,t['x']+734+20*np.sin(a),t['y']-350+20*np.cos(a),0]);print(n,round(I[n][1]),t['az'],t['d'],t['fov'],cv2.imread(I[n][0]).shape)
    json.dump(V,open('site/_vuesp.json','w'))
else:
    R=cv2.imread(sys.argv[2]);h=R.shape[0]//3;w=R.shape[1]//2;O=[]
    def st(im,nom):
        a=im.astype('f4')/255;L=a@np.array([.0722,.7152,.2126],'f4');hs=cv2.cvtColor(a,cv2.COLOR_BGR2HSV);o=[]
        for z,(y0,y1) in dict(facades=(.30,.60),sol=(.72,1.)).items():
            l=L[int(y0*h):int(y1*h)];s=hs[int(y0*h):int(y1*h),:,1];b=a[int(y0*h):int(y1*h)].reshape(-1,3).mean(0);g=cv2.GaussianBlur(l,(0,0),2);g2=cv2.GaussianBlur(l,(0,0),12);o.append(z+' p5/50/95 %.2f %.2f %.2f sat %.2f R/B %.2f fin %.3f moyen %.3f'%(*np.percentile(l,[5,50,95]),s.mean(),b[2]/b[0],(l-g).std(),(g-g2).std()))
        print(nom,' | '.join(o))
    for i,n in enumerate(N):
        p=cv2.imread(I[n][0]);p=cv2.resize(p,(w,int(p.shape[0]*w/p.shape[1])),interpolation=3);y=max(0,(p.shape[0]-h)//2);p=p[y:y+h];r=R[i//2*h:i//2*h+h,i%2*w:i%2*w+w];st(p,'photo '+n[-5:]);st(r,'rendu '+n[-5:]);O.append(np.hstack([p,r]))
    cv2.imwrite(sys.argv[3],np.vstack(O),[1,88])
