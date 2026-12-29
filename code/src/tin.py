"""Altitude du sol posé. Accepte les sommets dédoublés des ruptures (marches, murs), que matplotlib refuse."""
import numpy as np,shapely
class Tin:
    def __init__(t,v,f):t.v=np.asarray(v,float);t.f=np.asarray(f);t.c=t.v[t.f];t.T=shapely.STRtree(shapely.polygons(t.c[:,:,:2]))
    def __call__(t,x,y):
        x,y=np.broadcast_arrays(np.asarray(x,float),np.asarray(y,float));q=np.c_[x.ravel(),y.ravel()];o=np.full(len(q),np.nan);i,j=t.T.query(shapely.points(q),predicate='intersects');c=t.c[j];a=c[:,1]-c[:,0];b=c[:,2]-c[:,0];d=a[:,0]*b[:,1]-a[:,1]*b[:,0];k=np.abs(d)>1e-7;i,c,a,b,d=i[k],c[k],a[k],b[k],d[k];p=q[i]-c[:,0,:2];s=(p[:,0]*b[:,1]-p[:,1]*b[:,0])/d;r=(a[:,0]*p[:,1]-a[:,1]*p[:,0])/d;z=c[:,0,2]+s*a[:,2]+r*b[:,2]
        n=np.argsort(z,kind='stable');o[i[n]]=z[n];return np.ma.masked_invalid(o.reshape(x.shape))
