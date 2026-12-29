# cale un modele SfM sur GPS puis murs LiDAR/BD TOPO + MNT. usage: georef.py nom...
import sys,json,pickle,glob,os,numpy as np,pycolmap
from scipy import ndimage as nd
from scipy.spatial import cKDTree
from scipy.optimize import least_squares
W,S=pickle.load(open("data/walls.pkl","rb"));V=[w for w in W if w["vis"]]
mnt=np.load("data/mnt.npy");sol=lambda x,y:nd.map_coordinates(mnt,[y+420-.5,x+430-.5],order=1,mode="nearest")
# murs echantillonnes 0,5 m
P=[];N=[]
for w in V:
    n=max(2,int(w["L"]/.5));t=np.linspace(0,1,n)[:,None];P.append(w["a"]+(w["c"]-w["a"])*t);N+= [w["N"]]*n
P=np.concatenate(P);N=np.array(N);kt=cKDTree(P)
HC=1.45
def umeyama(a,b):
    ma,mb=a.mean(0),b.mean(0);A,B=a-ma,b-mb;U,D,Vt=np.linalg.svd(B.T@A/len(a));s=np.eye(3)
    if np.linalg.det(U@Vt)<0:s[2,2]=-1
    R=U@s@Vt;c=(D*np.diag(s)).sum()/(A**2).sum()*len(a);return c,R,mb-c*R@ma
def caler(nom):
    out=[]
    for d in sorted(glob.glob(f"data/sfm/{nom}/[0-9]*")):
        try:r=pycolmap.Reconstruction(d)
        except Exception:continue
        G=json.load(open(f"data/sfm/{nom}/gps.json"));im=[m for m in r.images.values() if m.has_pose];cam=list(r.cameras.values())[0]
        im.sort(key=lambda m:m.name);n=len(im);k=max(1,round(n/45));bo=np.linspace(0,n,k+1).astype(int);full=im
        for ig in range(k):
            im=full[max(0,bo[ig]-6):bo[ig+1]+6];ids={m.image_id for m in im};garde={m.name for m in full[bo[ig]:bo[ig+1]]}
            C=np.array([m.projection_center() for m in im]);g=np.array([G[m.name] for m in im]);up=np.mean([-m.cam_from_world().rotation.matrix()[1] for m in im],0);up/=np.linalg.norm(up)
            if len(im)<8:continue
            # repere vertical approx puis similitude 2D
            z=up;x=np.cross([0,1,0] if abs(z[1])<.9 else [1,0,0],z);x/=np.linalg.norm(x);R0=np.array([x,np.cross(z,x),z]);C0=C@R0.T
            q=C0[:,0]+1j*C0[:,1];h=g[:,0]+1j*g[:,1];qm,hm=q.mean(),h.mean();k=((q-qm).conj()@(h-hm))/((q-qm).conj()@(q-qm)).real;s=abs(k);a=np.angle(k)
            res=np.abs(k*(q-qm)+hm-h)
            X=np.array([p.xyz for p in r.points3D.values() if p.error<1.5 and sum(e.image_id in ids for e in p.track.elements)>=3])@R0.T
            Rz=np.array([[np.cos(a),-np.sin(a),0],[np.sin(a),np.cos(a),0],[0,0,1]]);tf=lambda Y:s*(Y@Rz.T)+T0
            T0=np.zeros(3);c1=(s*(C0@Rz.T));T0[:2]=(g-c1[:,:2]).mean(0);T0[2]=np.median(sol(g[:,0],g[:,1])+HC-c1[:,2])
            X1,C1=tf(X),tf(C0);dc,_=cKDTree(C1[:,:2]).query(X1[:,:2]);X1=X1[dc<22]
            # raffinement : p=[rx,ry,rz,ls,tx,ty,tz] autour du centre
            o=C1.mean(0)
            def ap(p,Y):
                cx,cy,cz=np.cos(p[:3]/50);sx,sy,sz=np.sin(p[:3]/50);R=np.array([[cz,-sz,0],[sz,cz,0],[0,0,1]])@np.array([[cy,0,sy],[0,1,0],[-sy,0,cy]])@np.array([[1,0,0],[0,cx,-sx],[0,sx,cx]]);return np.exp(p[3]/50)*(Y-o)@R.T+o+p[4:7]
            p=np.zeros(7)
            for rad in [3,3,2,2,1.4,1.4,1,1,.8,.8,.6,.6]:
                Y=ap(p,X1);h=Y[:,2]-sol(Y[:,0],Y[:,1]);e=(h>1.5)&(h<14);dd,j=kt.query(Y[e,:2],distance_upper_bound=rad*1.3);m=np.isfinite(dd);A=X1[e][m];Q,NN=P[j[m]],N[j[m]]
                u=np.abs(((Y[e][m][:,:2]-Q)*NN).sum(1))<rad;A,Q,NN=A[u],Q[u],NN[u];gr=np.abs(h)<rad*.6;B=X1[gr]
                if len(A)<80:break
                if len(B)>4000:B=B[::len(B)//4000]
                if len(A)>12000:q2=slice(None,None,len(A)//12000);A,Q,NN=A[q2],Q[q2],NN[q2]
                def f(p):
                    a1=ap(p,A);b1=ap(p,B);c2=ap(p,C1);return np.r_[((a1[:,:2]-Q)*NN).sum(1)/np.sqrt(len(A)),(b1[:,2]-sol(b1[:,0],b1[:,1]))/np.sqrt(max(1,len(B))),4*(c2[:,2]-sol(c2[:,0],c2[:,1])-HC)/np.sqrt(len(c2)),.04*((c2[:,:2]-g)/np.sqrt(len(g))).ravel()]
                w=1/np.sqrt(len(A));p=least_squares(f,p,loss="soft_l1",f_scale=.25*w,max_nfev=25).x
            Y=ap(p,X1);h=Y[:,2]-sol(Y[:,0],Y[:,1]);e=(h>1.5)&(h<14);dd,_=kt.query(Y[e,:2]);
            # matrices finales monde->camera
            E=ap(p,tf(np.r_[np.zeros((1,3)),np.eye(3)]@R0.T));t=E[0];M=(E[1:]-t).T  # X_local=M@X_sfm+t
            sc=np.cbrt(np.linalg.det(M));RR=M/sc;cams={}
            for m in im:
                q=m.cam_from_world();Rc=q.rotation.matrix()@RR.T;ctr=M@m.projection_center()+t;cams.update({m.name:(Rc,ctr)} if m.name in garde else {})
            out.append(dict(K=np.array(cam.params),cams=cams,ok=float((dd<.5).mean()),med=float(np.median(dd)),pts=Y[(h>.8)&(h<18)].astype("f4")));cc=ap(p,C1)
            print(nom,os.path.basename(d),ig,"imgs",len(im),"pts",len(X1),"gps med %.2f"%np.median(res),"murs med %.2f <.5m %.0f%%"%(np.median(dd),100*(dd<.5).mean()),"corr",np.round(p[4:7],2),"ech %.3f"%np.exp(p[3]/50),"h cam %.2f"%np.median(cc[:,2]-sol(cc[:,0],cc[:,1])),flush=True)
    pickle.dump(out,open(f"data/sfm/{nom}/geo.pkl","wb"))
if __name__=="__main__":
    for n in sys.argv[1:]:caler(n)
