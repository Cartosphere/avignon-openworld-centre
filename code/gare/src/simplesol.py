"""Simplifie le sol sans ronger ses bords : un rideau vertical est tendu sous chaque bord libre (dalles, murs) le temps du calcul, puis retiré."""
import numpy as np
def simplifie(q,f,cible,agg=5):
    import fast_simplification as fs
    ed=np.r_[f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]];_,i,c=np.unique(np.sort(ed,1),axis=0,return_index=True,return_counts=True);B=ed[i[c==1]];vb,k=np.unique(B,return_inverse=True);k=k.reshape(B.shape)+len(q)
    Q=np.r_[q,q[vb]-[0,0,4.]];G=np.r_[f,np.c_[B[:,1],B[:,0],k[:,0]],np.c_[B[:,1],k[:,0],k[:,1]]]
    v,g=fs.simplify(Q.astype('f4'),G.astype('i4'),target_count=int(cible+len(B)*.8),agg=agg);A=v[g].astype(float);n=np.cross(A[:,1]-A[:,0],A[:,2]-A[:,0]);g=g[n[:,2]/np.linalg.norm(n,axis=1).clip(1e-9)>.12]
    u,j=np.unique(g,return_inverse=True);return v[u],j.reshape(g.shape)
