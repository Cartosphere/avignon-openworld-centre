"""Réunit panneaux et chevaux dans site/data/carrousel.bin ; atlas en JPEG. Positions int16 (1/5000 m), normales int8, uv uint16, indices uint16."""
import numpy as np,json,cv2
Z=np.load('carrou/panneaux.npz');H={'p':{}};B=[];o=0
def met(a):
    global o
    b=a.tobytes();b+=b'\0'*(-len(b)%4);B.append(b);r=o;o+=len(b);return r
def piece(n,X,N,F,U=None,Q=None):
    # soude les sommets inutilisés, vérifie les bornes
    assert abs(X).max()<6.5 and len(X)<65536,n;e=dict(n=len(X),t=int(F.size),p=met(np.round(X*5000).astype('<i2')),no=met(np.round(N/np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-9)*127).astype('i1')),i=met(F.astype('<u2')))
    if U is not None:e['u']=met(np.round(np.clip(U,0,1)*65535).astype('<u2'))
    if Q is not None:e['q']=met(np.round(np.clip(Q,0,255)).astype('u1'))
    H['p'][n]=e
for n in('gondole','caisse','cote','fronton','lambrequin','parapet','bandeau','panneau','colonne','peintures'):X,N,U,F=[Z[f'{n}_{i}'] for i in range(4)];piece(n,X,N,F,U)
for n,f in(('cheval','carrou/cheval.npz'),('cheval_loin','carrou/cheval_loin.npz')):c=np.load(f);piece(n,c['v'],c['n'],c['f'],Q=np.c_[c['q'],np.zeros(len(c['q']))])
H['plafond']=Z['plafond'].tolist();h=json.dumps(H).encode();h+=b' '*(-(len(h)+4)%4)
open('site/data/carrousel.bin','wb').write(np.array([len(h)],'<u4').tobytes()+h+b''.join(B))
for a,q,k in(('c',86,3072),('n',84,3072)):cv2.imwrite(f'site/data/carrousel_{a}.jpg',cv2.resize(cv2.imread(f'carrou/{a}.png'),(k,k),interpolation=cv2.INTER_AREA),[1,q])
import os;print({f:os.path.getsize('site/data/'+f)//1024 for f in('carrousel.bin','carrousel_c.jpg','carrousel_n.jpg')},'ko')
